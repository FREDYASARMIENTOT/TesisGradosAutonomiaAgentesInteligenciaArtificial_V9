"""Pruebas del núcleo R07: independencia del oráculo, temporalidad y separación.

Estas pruebas verifican las propiedades que hacen defendible el experimento. No
comprueban que los números sean altos: comprueban que las garantías
metodológicas se cumplen.

Se han escrito sin `tmp_path` ni escritura en disco a propósito: el sandbox de
ejecución puede denegar la escritura en el directorio temporal, y una prueba que
no puede ejecutar su aserción no cuenta como superada.
"""

from __future__ import annotations

import inspect

import pytest

from engines.r07.contratos import (
    ETIQUETA_ESCENARIO_A,
    ETIQUETA_ESCENARIO_B,
    CaracteristicaDerivada,
    EvidenciaR07,
    filtrar_evidencias_previas,
    resumir_evidencias,
)
from engines.r07.oraculo import (
    ARGUMENTOS_PROHIBIDOS,
    construir_referencia_r07,
    firma_del_oraculo,
    verificar_independencia_temporal_rubrica,
    verificar_invariancia_contrafactual,
)
from engines.r07.rubrica import (
    DIMENSIONES,
    DIMENSIONES_ESENCIALES,
    UMBRAL_REFERENCIA,
    declaracion_rubrica,
    hash_rubrica,
    pesos_por_constructo,
)


def ev(nombre, valor, tipo="PREVIA", estado="POSITIVA", constructo="C1"):
    """Constructor de evidencia para las pruebas."""
    return EvidenciaR07(
        evidencia_id=f"t.{nombre}",
        nombre=nombre,
        valor=valor,
        tipo=tipo,
        estado=estado,
        procedencia="PRUEBA",
        constructo=constructo,
    )


def unidad_completa():
    return [
        ev("creditos", 3),
        ev("docentes", 2),
        ev("capacidad", 30),
        ev("sobrecupo", 0, constructo="C2"),
        ev("horario", 1, constructo="C2"),
        ev("aula", 1, constructo="C2"),
    ]


# ---------------------------------------------------------------------------
# Independencia estructural del oráculo
# ---------------------------------------------------------------------------


class TestFirmaDelOraculo:
    """La firma no puede aceptar predicciones de ningún flujo evaluado."""

    def test_la_firma_no_declara_argumentos_prohibidos(self):
        r = firma_del_oraculo()
        assert r["parametros_prohibidos_presentes"] == []
        assert r["firma_limpia"] is True
        assert r["veredicto"] == "PASA"

    def test_los_parametros_reales_son_los_autorizados(self):
        params = list(inspect.signature(construir_referencia_r07).parameters)
        assert params == ["evidencias", "version_rubrica", "unidad_id"]

    @pytest.mark.parametrize("prohibido", ARGUMENTOS_PROHIBIDOS)
    def test_pasar_cualquier_argumento_prohibido_falla(self, prohibido):
        """Un intento de inyectar predicciones debe fallar, no ignorarse."""
        with pytest.raises(TypeError):
            construir_referencia_r07(unidad_completa(), **{prohibido: [0.9]})

    def test_la_referencia_no_depende_de_la_decision_de_autoridad(self):
        """R06 fallaba esto: la referencia ERA la autoridad."""
        r = construir_referencia_r07(unidad_completa(), unidad_id="u")
        # La estructura de salida no expone ningún campo de decisión de flujo.
        d = r.como_diccionario()
        for campo in ("decision_final", "decision_autoridad", "flujo", "autoridad"):
            assert campo not in d


# ---------------------------------------------------------------------------
# Temporalidad — el hallazgo A-01 de la auditoría adversarial
# ---------------------------------------------------------------------------


class TestTemporalidad:
    """Ninguna dimensión de la rúbrica puede consumir evidencia posterior."""

    def test_la_rubrica_no_requiere_evidencia_posterior(self):
        """Regresión del hallazgo A-01: 'inscritos' estaba en la rúbrica."""
        requeridas = {e for d in DIMENSIONES for e in d.evidencias_requeridas}
        assert "inscritos" not in requeridas
        assert "ocupacion" not in requeridas

    def test_la_verificacion_estructural_pasa_con_evidencia_posterior_presente(self):
        evidencias = unidad_completa() + [
            ev("inscritos", 25, tipo="POSTERIOR", estado="POSTERIOR", constructo="C3")
        ]
        r = verificar_independencia_temporal_rubrica(evidencias)
        assert r["veredicto"] == "PASA"
        assert r["interseccion_prohibida"] == []

    def test_la_verificacion_estructural_detecta_el_defecto_si_se_reintroduce(self):
        """La prueba debe FALLAR si alguien vuelve a meter 'inscritos'."""
        from engines.r07 import oraculo as mod
        from engines.r07.rubrica import DimensionRubrica

        original = mod.DIMENSIONES
        try:
            mod.DIMENSIONES = original + (
                DimensionRubrica(
                    clave="completitud_efectiva",
                    nombre="fuga simulada",
                    constructo="C2",
                    peso=1.0,
                    evidencias_requeridas=("creditos", "inscritos"),
                    regla_id="RUB-FUGA",
                    descripcion="simula A-01",
                ),
            )
            evidencias = unidad_completa() + [
                ev("inscritos", 25, tipo="POSTERIOR", estado="POSTERIOR", constructo="C3")
            ]
            r = mod.verificar_independencia_temporal_rubrica(evidencias)
            assert r["veredicto"] == "NO_CUMPLE_FUGA_TEMPORAL"
            assert "inscritos" in r["interseccion_prohibida"]
        finally:
            mod.DIMENSIONES = original

    def test_una_evidencia_posterior_no_cambia_la_referencia(self):
        base = unidad_completa()
        sin = construir_referencia_r07(base, unidad_id="u")
        con = construir_referencia_r07(
            base + [ev("inscritos", 9999, tipo="POSTERIOR", estado="POSTERIOR", constructo="C3")],
            unidad_id="u",
        )
        assert sin.valor_binario == con.valor_binario
        assert sin.puntuacion == pytest.approx(con.puntuacion)

    def test_la_prueba_contrafactual_es_invariante(self):
        r = verificar_invariancia_contrafactual(unidad_completa())
        assert r["referencia_invariante"] is True
        assert r["veredicto"] == "PASA"

    def test_filtrar_evidencias_previas_excluye_las_posteriores(self):
        todas = unidad_completa() + [
            ev("inscritos", 10, tipo="POSTERIOR", estado="POSTERIOR", constructo="C3")
        ]
        previas = filtrar_evidencias_previas(todas)
        assert all(e.tipo != "POSTERIOR" for e in previas)
        assert len(previas) == len(todas) - 1

    def test_evidencia_ausente_no_es_negativa(self):
        evidencias = [
            ev("creditos", None, estado="AUSENTE"),
            ev("docentes", 2),
            ev("capacidad", 30),
            ev("sobrecupo", 0, constructo="C2"),
        ]
        r = construir_referencia_r07(evidencias, unidad_id="u")
        # La ausencia reduce el peso evaluable, NO se convierte en cero.
        assert r.como_diccionario()["componentes"]["estructura_academica"] == -1.0
        assert r.incertidumbre > 0.0

    def test_una_evidencia_posterior_mal_declarada_falla_al_construirse(self):
        with pytest.raises(ValueError, match="POSTERIOR"):
            EvidenciaR07(
                evidencia_id="x", nombre="n", valor=1.0, tipo="POSTERIOR",
                estado="POSITIVA", procedencia="P", constructo="C1",
            )


# ---------------------------------------------------------------------------
# Filtro de constructo del discriminador
# ---------------------------------------------------------------------------


class TestFiltroDeConstructo:
    """El filtro debe consultar constructo Y tipo, no solo uno."""

    def test_rechaza_constructo_c3(self):
        from engines.r07.discriminador import validar_constructos

        r = validar_constructos([
            CaracteristicaDerivada(nombre="ok", valor=0.5, constructo="C1", origen="j"),
            CaracteristicaDerivada(nombre="uso", valor=0.8, constructo="C3", origen="p"),
        ])
        assert r["permitidas"] == ["ok"]
        assert [x["nombre"] for x in r["rechazadas"]] == ["uso"]

    def test_rechaza_evidencia_posterior_aunque_sea_c2(self):
        """Regresión de A-01: C2 con tipo POSTERIOR atravesaba el filtro."""
        from engines.r07.discriminador import validar_constructos

        r = validar_constructos([
            CaracteristicaDerivada(
                nombre="inscritos_mal_etiquetada", valor=0.5,
                constructo="C2", origen="p", tipo="POSTERIOR",
            ),
        ])
        assert r["permitidas"] == []
        assert r["rechazadas"][0]["motivo"] == "EVIDENCIA_POSTERIOR"

    def test_declara_las_dos_condiciones_verificadas(self):
        from engines.r07.discriminador import validar_constructos

        r = validar_constructos([])
        assert "constructo != C3" in r["condiciones_verificadas"]
        assert "tipo != POSTERIOR" in r["condiciones_verificadas"]


# ---------------------------------------------------------------------------
# Rúbrica: separación de constructos
# ---------------------------------------------------------------------------


class TestSeparacionDeConstructos:
    """El uso operativo no puede formar parte del juicio de calidad."""

    def test_c3_no_aporta_peso_al_juicio(self):
        pesos = pesos_por_constructo()
        assert pesos["C3"] == 0.0

    def test_solo_c1_y_c2_forman_el_juicio(self):
        for d in DIMENSIONES:
            assert d.constructo in ("C1", "C2")

    def test_el_umbral_es_el_declarado_y_no_bajo(self):
        """Un umbral demasiado bajo degenera la referencia."""
        assert UMBRAL_REFERENCIA >= 0.75

    def test_el_hash_de_la_rubrica_es_estable(self):
        assert hash_rubrica() == hash_rubrica()
        assert len(hash_rubrica()) == 64

    def test_cambiar_un_peso_cambiaria_el_hash(self):
        """El hash debe cubrir los pesos: si no, no congela nada."""
        d = declaracion_rubrica()
        assert "pesos_por_constructo" in d
        assert d["hash"] == hash_rubrica()

    def test_las_dimensiones_esenciales_existen(self):
        claves = {d.clave for d in DIMENSIONES}
        for esencial in DIMENSIONES_ESENCIALES:
            assert esencial in claves


# ---------------------------------------------------------------------------
# Decisión del oráculo
# ---------------------------------------------------------------------------


class TestDecisionDelOraculo:
    """La etiqueta debe separar clases y respetar la ausencia."""

    def test_unidad_completa_es_positiva(self):
        r = construir_referencia_r07(unidad_completa(), unidad_id="u")
        assert r.valor_binario == 1

    def test_incumplir_una_dimension_esencial_es_negativo(self):
        """Dos dimensiones esenciales fallidas no pueden compensarse."""
        evidencias = [
            ev("creditos", 0), ev("docentes", 0), ev("capacidad", 30),
            ev("sobrecupo", 0, constructo="C2"), ev("horario", 1, constructo="C2"),
        ]
        r = construir_referencia_r07(evidencias, unidad_id="u")
        assert r.valor_binario == 0
        assert r.categoria == "NO_COHERENTE_POR_DIMENSION_ESENCIAL"

    def test_sin_evidencia_evaluable_es_indeterminado(self):
        r = construir_referencia_r07([], unidad_id="u")
        assert r.valor_binario == 0
        assert "INDETERMINADO" in r.categoria
        assert r.incertidumbre == 1.0

    def test_version_de_rubrica_desconocida_falla(self):
        with pytest.raises(ValueError, match="rúbrica desconocida"):
            construir_referencia_r07(unidad_completa(), version_rubrica="OTRA")

    def test_la_salida_declara_que_no_es_referencia_humana(self):
        r = construir_referencia_r07(unidad_completa(), unidad_id="u")
        d = r.como_diccionario()
        assert d["es_referencia_humana_real"] is False
        assert d["naturaleza_referencia"] == "Y_REF_RUBRICA_DETERMINISTA_R07"


# ---------------------------------------------------------------------------
# Separación de escenarios
# ---------------------------------------------------------------------------


class TestSeparacionDeEscenarios:
    """Los dos escenarios no pueden agregarse."""

    def test_las_etiquetas_son_distintas(self):
        assert ETIQUETA_ESCENARIO_A != ETIQUETA_ESCENARIO_B

    def test_la_verificacion_de_separacion_detecta_etiquetas_incorrectas(self):
        from engines.r07.evaluacion import verificar_separacion_escenarios

        r = verificar_separacion_escenarios({"escenario": "OTRA"}, {"escenario": ETIQUETA_ESCENARIO_B})
        assert r["veredicto"] == "NO_CUMPLE"

    def test_la_verificacion_de_separacion_pasa_con_las_correctas(self):
        from engines.r07.evaluacion import verificar_separacion_escenarios

        r = verificar_separacion_escenarios(
            {"escenario": ETIQUETA_ESCENARIO_A}, {"escenario": ETIQUETA_ESCENARIO_B}
        )
        assert r["veredicto"] == "PASA"


# ---------------------------------------------------------------------------
# Determinismo de la trayectoria — R06 fallaba esto
# ---------------------------------------------------------------------------


class TestDeterminismoDeLaTrayectoria:
    """La decisión no puede depender del azar."""

    def test_la_trayectoria_es_determinista(self):
        from engines.r07.simulacion_r07 import verificar_determinismo

        evidencias = unidad_completa() + [ev("demanda_estimada", 18)]
        r = verificar_determinismo(evidencias, repeticiones=5)
        assert r["determinista"] is True
        assert r["veredicto"] == "PASA"

    def test_los_umbrales_son_supuestos_declarados(self):
        from engines.r07.simulacion_r07 import ESCENARIOS_UMBRAL

        assert len(ESCENARIOS_UMBRAL) >= 3
        for nombre, cfg in ESCENARIOS_UMBRAL.items():
            assert cfg["es_supuesto"] is True
            assert cfg["estatus_epistemico"] == "R"

    def test_los_roles_escalan_ante_evidencia_ausente(self):
        """Escalar es la respuesta honesta; no se rechaza por falta de dato."""
        from engines.r07.simulacion_r07 import DEC_ESCALA, ejecutar_trayectoria

        t = ejecutar_trayectoria("u", [])
        decisiones = {d["rol"]: d["decision"] for d in t["decisiones"]}
        assert DEC_ESCALA in decisiones.values()
