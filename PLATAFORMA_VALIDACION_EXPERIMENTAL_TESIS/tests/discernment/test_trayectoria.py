"""Pruebas de la trayectoria de discernimiento: las 23 fases.

Requisitos verificados:

* el catálogo tiene exactamente 23 fases, agrupadas en los tres bloques;
* una fase deshabilitada se registra ``NO_APLICA`` **con su justificación**;
* una fase cuyos datos faltan se registra ``NO_DISPONIBLE`` con su motivo;
* una fase omitida **nunca** se presenta como ejecutada;
* una fase ``EJECUTADA`` exige evidencia.
"""

from __future__ import annotations

import pytest

from engines.discernment.contratos import (
    ESTADOS_FASE,
    ESTADOS_OMISION,
    ErrorDeDiscernimiento,
    ResultadoFase,
)
from engines.discernment.trayectoria import (
    BLOQUES,
    FASES,
    ProgramaFases,
    TrayectoriaEjecutable,
    fases_por_bloque,
    motor_de_trayectoria,
)
from tests.discernment.ayudas import unidad

#: Datos que satisfacen los requisitos de las 23 fases.
#:
#: Se declaran aquí, en las pruebas, y no en el núcleo: qué datos existen es una
#: propiedad del caso, no del algoritmo.
DATOS_COMPLETOS: dict[str, object] = {
    "contenido": "C-1",
    "fuente": "F-1",
    "probabilidad": 0.62,
}


class TestCatalogoDeFases:
    """Las 23 fases declaradas por el diseño."""

    def test_hay_exactamente_23_fases(self):
        assert len(FASES) == 23

    def test_los_identificadores_son_unicos(self):
        ids = [f.fase_id for f in FASES]
        assert len(ids) == len(set(ids))

    def test_la_numeracion_es_continua_desde_uno(self):
        assert [f.numero for f in FASES] == list(range(1, 24))

    def test_hay_tres_bloques(self):
        assert BLOQUES == ("preparacion", "analisis", "decision_cierre")

    def test_el_bloque_de_preparacion_tiene_sus_seis_fases(self):
        """Recepción, identificación, fuente, seudonimización, calidad, unidad."""
        esperadas = {
            "recepcion",
            "identificacion_delimitacion",
            "validacion_fuente",
            "seudonimizacion",
            "perfilamiento_calidad",
            "unidad_analisis",
        }
        obtenidas = {f.fase_id for f in fases_por_bloque("preparacion")}

        assert obtenidas == esperadas

    def test_el_bloque_de_analisis_tiene_sus_seis_fases(self):
        """Contexto, evidencias, trazabilidad, contraste, contradicciones, interpretación."""
        esperadas = {
            "recuperacion_contexto",
            "extraccion_evidencias",
            "trazabilidad_fuentes",
            "contraste",
            "contradicciones",
            "interpretacion",
        }
        obtenidas = {f.fase_id for f in fases_por_bloque("analisis")}

        assert obtenidas == esperadas

    def test_el_bloque_de_decision_y_cierre_tiene_sus_once_fases(self):
        """Discernimiento, probabilidad, incertidumbre, calibración, CORP, revisión,
        dictamen, devolución, revalidación, cierre, publicación."""
        esperadas = {
            "discernimiento",
            "probabilidad",
            "incertidumbre",
            "calibracion",
            "corp",
            "revision_humana",
            "dictamen",
            "devolucion_ajuste",
            "revalidacion",
            "cierre",
            "publicacion",
        }
        obtenidas = {f.fase_id for f in fases_por_bloque("decision_cierre")}

        assert obtenidas == esperadas

    def test_la_suma_de_los_bloques_es_veintitres(self):
        total = sum(len(fases_por_bloque(b)) for b in BLOQUES)
        assert total == 23

    def test_bloque_desconocido_es_rechazado(self):
        with pytest.raises(ErrorDeDiscernimiento, match="Bloque de fases"):
            fases_por_bloque("inventado")

    def test_toda_fase_declara_sus_salidas(self):
        """Una fase sin salidas declaradas no produce nada verificable."""
        sin_salidas = [f.fase_id for f in FASES if not f.salidas]
        assert sin_salidas == []

    def test_los_estados_incluyen_no_aplica_y_no_disponible(self):
        """Los estados de omisión exigidos por el diseño."""
        assert "NO_APLICA" in ESTADOS_FASE
        assert "NO_DISPONIBLE" in ESTADOS_FASE
        assert set(ESTADOS_OMISION) == {"NO_APLICA", "NO_DISPONIBLE"}


class TestProgramaFases:
    """Habilitación y deshabilitación de fases."""

    def test_programa_completo_habilita_todas(self):
        p = ProgramaFases.completo()

        assert p.n_fases == 23
        assert len(p.habilitadas) == 23
        assert p.deshabilitadas == frozenset()

    def test_deshabilitar_exige_motivo(self):
        with pytest.raises(ErrorDeDiscernimiento, match="sin motivo"):
            ProgramaFases.desde_deshabilitadas({"calibracion": ""})

    def test_deshabilitar_fase_inexistente_es_rechazado(self):
        """Un identificador mal escrito no debe deshabilitar nada en silencio."""
        with pytest.raises(ErrorDeDiscernimiento, match="inexistentes"):
            ProgramaFases.desde_deshabilitadas({"calibracionn": "motivo"})

    def test_deshabilitar_registra_el_motivo(self):
        p = ProgramaFases.desde_deshabilitadas(
            {"revision_humana": "El workflow no configura intervención humana."}
        )

        assert p.esta_habilitada("revision_humana") is False
        assert p.motivo("revision_humana") == (
            "El workflow no configura intervención humana."
        )
        assert len(p.habilitadas) == 22


class TestRecorridoDeLaTrayectoria:
    """Ejecución fase por fase."""

    def test_el_recorrido_produce_un_resultado_por_fase(self):
        """Siempre 23 registros: la omisión es visible, no silenciosa."""
        trayectoria = motor_de_trayectoria()
        resultados = trayectoria.ejecutar(unidad())

        assert len(resultados) == 23
        assert {r.fase_id for r in resultados} == {f.fase_id for f in FASES}

    def test_fase_deshabilitada_se_registra_como_no_aplica_con_justificacion(self):
        """Requisito: la fase deshabilitada queda ``NO_APLICA`` con su motivo."""
        motivo = "El workflow no configura intervención humana."
        programa = ProgramaFases.desde_deshabilitadas({"revision_humana": motivo})
        trayectoria = motor_de_trayectoria(programa)

        resultados = trayectoria.ejecutar(unidad())
        por_id = {r.fase_id: r for r in resultados}

        assert por_id["revision_humana"].estado == "NO_APLICA"
        assert por_id["revision_humana"].justificacion == motivo
        assert por_id["revision_humana"].es_omision is True

    def test_fase_deshabilitada_no_se_presenta_como_ejecutada(self):
        """Una fase omitida no aparece como ejecutada en ningún sitio."""
        programa = ProgramaFases.desde_deshabilitadas({"corp": "no aplica aquí"})
        trayectoria = motor_de_trayectoria(programa)

        registro = trayectoria.ejecutar_con_registro(unidad())

        assert "corp" not in registro["fases_ejecutadas"]
        assert registro["por_estado"].get("NO_APLICA") == 1
        assert any(
            o["fase_id"] == "corp" for o in registro["omisiones_no_aplica"]
        )

    def test_fase_sin_datos_se_registra_como_no_disponible(self):
        """Sin el dato requerido, la fase queda ``NO_DISPONIBLE`` con su motivo."""
        trayectoria = motor_de_trayectoria()
        resultados = trayectoria.ejecutar(unidad(), disponibles={})
        por_id = {r.fase_id: r for r in resultados}

        calibracion = por_id["calibracion"]
        assert calibracion.estado == "NO_DISPONIBLE"
        assert calibracion.motivo_no_disponible is not None
        assert calibracion.datos_faltantes == ("probabilidad",)
        assert calibracion.justificacion is not None

    def test_no_disponible_no_equivale_a_incumplimiento(self):
        """El motivo de la no disponibilidad lo declara explícitamente."""
        trayectoria = motor_de_trayectoria()
        resultados = trayectoria.ejecutar(unidad(), disponibles={})
        calibracion = next(r for r in resultados if r.fase_id == "calibracion")

        assert "no equivale a incumplimiento" in (calibracion.justificacion or "")

    def test_fase_habilitada_sin_ejecutor_queda_parcial(self):
        """Habilitada y con datos, pero sin ejecutor: PARCIAL, no EJECUTADA."""
        trayectoria = motor_de_trayectoria()
        resultados = trayectoria.ejecutar(unidad(), disponibles=DATOS_COMPLETOS)
        por_id = {r.fase_id: r for r in resultados}

        assert por_id["recepcion"].estado == "PARCIAL"
        assert por_id["recepcion"].se_ejecuto is False

    def test_ejecutor_registrado_produce_fase_ejecutada_con_evidencia(self):
        """Un ejecutor que produce evidencia deja la fase EJECUTADA."""
        def ejecutor(u, entorno):
            return ResultadoFase(
                fase_id="recepcion",
                unidad_id=u.unidad_id,
                estado="EJECUTADA",
                evidencia_ids=("EV-REC-1",),
                salida={"contenido_recibido": u.unidad_id},
            )

        trayectoria = motor_de_trayectoria().con_ejecutor("recepcion", ejecutor)
        resultados = trayectoria.ejecutar(unidad(), disponibles=DATOS_COMPLETOS)
        recepcion = next(r for r in resultados if r.fase_id == "recepcion")

        assert recepcion.estado == "EJECUTADA"
        assert recepcion.se_ejecuto is True
        assert recepcion.evidencia_ids == ("EV-REC-1",)

    def test_ejecutor_con_fase_id_equivocado_es_rechazado(self):
        """Un resultado mal identificado corrompería la traza."""
        def ejecutor(u, entorno):
            return ResultadoFase(
                fase_id="cierre",
                unidad_id=u.unidad_id,
                estado="EJECUTADA",
                evidencia_ids=("EV-1",),
            )

        trayectoria = motor_de_trayectoria().con_ejecutor("recepcion", ejecutor)

        with pytest.raises(ErrorDeDiscernimiento, match="fase_id"):
            trayectoria.ejecutar(unidad(), disponibles=DATOS_COMPLETOS)

    def test_los_resultados_van_en_orden_canonico(self):
        trayectoria = motor_de_trayectoria()
        resultados = trayectoria.ejecutar(unidad(), disponibles={"probabilidad": 0.7})

        assert [r.orden for r in resultados] == list(range(1, 24))

    def test_ultima_fase_con_evidencia_es_none_sin_ejecucion(self):
        """Sin ninguna fase con evidencia, no se afirma una etapa."""
        trayectoria = motor_de_trayectoria()
        resultados = trayectoria.ejecutar(unidad())

        assert trayectoria.ultima_fase_con_evidencia(resultados) is None

    def test_ultima_fase_con_evidencia_es_la_ultima_ejecutada(self):
        """La etapa se deriva del último evento con evidencia, no del programado."""
        def ejecutor(u, entorno):
            return ResultadoFase(
                fase_id="recepcion",
                unidad_id=u.unidad_id,
                estado="EJECUTADA",
                evidencia_ids=("EV-1",),
            )

        def ejecutor_2(u, entorno):
            return ResultadoFase(
                fase_id="identificacion_delimitacion",
                unidad_id=u.unidad_id,
                estado="EJECUTADA",
                evidencia_ids=("EV-2",),
            )

        trayectoria = (
            motor_de_trayectoria()
            .con_ejecutor("recepcion", ejecutor)
            .con_ejecutor("identificacion_delimitacion", ejecutor_2)
        )
        resultados = trayectoria.ejecutar(unidad(), disponibles=DATOS_COMPLETOS)

        ultima = trayectoria.ultima_fase_con_evidencia(resultados)

        assert ultima is not None
        assert ultima.fase_id == "identificacion_delimitacion"

    def test_el_registro_separa_las_dos_omisiones(self):
        """``NO_APLICA`` y ``NO_DISPONIBLE`` se reportan por separado."""
        programa = ProgramaFases.desde_deshabilitadas({"corp": "no configurado"})
        registro = motor_de_trayectoria(programa).ejecutar_con_registro(unidad())

        assert registro["por_estado"].get("NO_APLICA", 0) == 1
        assert registro["por_estado"].get("NO_DISPONIBLE", 0) >= 1
        assert len(registro["omisiones_no_aplica"]) == 1
        assert len(registro["omisiones_no_disponible"]) >= 1
        assert registro["omision_como_registro"] is True


class TestContratoResultadoFase:
    """El contrato impide declaraciones inconsistentes."""

    def test_no_aplica_sin_justificacion_es_rechazado(self):
        with pytest.raises(ErrorDeDiscernimiento, match="sin justificación"):
            ResultadoFase(fase_id="corp", unidad_id="U-1", estado="NO_APLICA")

    def test_no_disponible_sin_motivo_es_rechazado(self):
        with pytest.raises(ErrorDeDiscernimiento, match="motivo_no_disponible"):
            ResultadoFase(
                fase_id="corp",
                unidad_id="U-1",
                estado="NO_DISPONIBLE",
                justificacion="faltó el dato",
            )

    def test_ejecutada_sin_evidencia_es_rechazada(self):
        """Una fase sin evidencia de ejecución no es verificable."""
        with pytest.raises(ErrorDeDiscernimiento, match="sin evidencia"):
            ResultadoFase(fase_id="corp", unidad_id="U-1", estado="EJECUTADA")

    def test_estado_desconocido_es_rechazado(self):
        with pytest.raises(ErrorDeDiscernimiento, match="Estado de fase"):
            ResultadoFase(fase_id="corp", unidad_id="U-1", estado="EJECUTADISIMA")

    def test_fallida_sin_error_es_rechazada(self):
        with pytest.raises(ErrorDeDiscernimiento, match="declarar el error"):
            ResultadoFase(fase_id="corp", unidad_id="U-1", estado="FALLIDA")

    def test_fase_deshabilitada_sin_motivo_es_rechazada(self):
        from engines.discernment.contratos import FaseTrayectoria

        with pytest.raises(ErrorDeDiscernimiento, match="motivo_omision"):
            FaseTrayectoria(
                fase_id="x",
                numero=1,
                nombre="X",
                bloque="preparacion",
                descripcion="d",
                habilitada=False,
            )
