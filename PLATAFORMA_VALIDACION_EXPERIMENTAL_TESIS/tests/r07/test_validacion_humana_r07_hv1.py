"""Pruebas del protocolo de validación humana R07-HV1.

Verifican las garantías que hacen defendible la extensión humana:

1. Sin respuestas reales no se calcula ninguna métrica humana.
2. Una respuesta simulada nunca es evidencia.
3. Sin consentimiento y sin autorización ética no se usan respuestas.
4. El uso operativo (C3) no se somete a juicio de calidad.
5. El conjunto de casos no contiene datos personales ni predicciones.
6. La cobertura de estratos es completa.
7. Ningún validador está habilitado mientras falten los requisitos.

Se escriben sin `tmp_path` ni escritura en disco: el sandbox puede denegar la
escritura temporal y una prueba que no ejecuta su aserción no cuenta.
"""

from __future__ import annotations

import json
import os
import re

import pytest

from engines.r07.estadistica_humana import (
    MOTIVO_SIN_RESPUESTAS,
    acuerdo_porcentual,
    desacuerdos_por_dimension,
    filtrar_utilizables,
    kappa_cohen,
    resumen_descriptivo,
    verificar_sin_metricas_invalidas,
)
from engines.r07.validacion_humana import (
    CLAS_CONSISTENTE,
    CLAS_FUERA_COMPETENCIA,
    CLAS_INDETERMINADO,
    CONF_ALTA,
    CONS_OTORGADO,
    CONS_PENDIENTE,
    ESTADO_NO_EJECUTADA,
    ORIGEN_HUMANA_REAL,
    ORIGEN_SIMULADA,
    PANEL_VALIDADORES,
    VAL_COORD_CLAUSTRO,
    VAL_COORD_QUINTA_MUTIS,
    construir_evaluacion,
    estado_global_validacion_humana,
)

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
COMUN = os.path.abspath(os.path.join(
    RAIZ, "..", "BATCH3_1_ACTUALIZACION_V2",
    "SPRINT_04_R07_DISCRIMINACION_AVANZADA", "12_VALIDACION_HUMANA", "comun",
))
RUTA_CASOS = os.path.join(COMUN, "CONJUNTO_CASOS_VALIDACION_HUMANA_R07_HV1.json")
RUTA_SINTETICOS = os.path.join(COMUN, "BANCO_CASOS_VALIDACION_HUMANA_R07_HV1.json")


def expediente_minimo():
    return {"id_caso": "SYN-TEST", "evidencias": [{"nombre": "creditos"}]}


def evaluacion_valida(**extra):
    """Evaluación completa con consentimiento y ética otorgados."""
    base = dict(
        id_caso="SYN-TEST",
        id_validador_funcional=VAL_COORD_CLAUSTRO,
        constructo="C1",
        clasificacion=CLAS_CONSISTENTE,
        confianza=CONF_ALTA,
        justificacion="Justificación de prueba",
        expediente=expediente_minimo(),
        estado_consentimiento=CONS_OTORGADO,
        estado_autorizacion_etica=CONS_OTORGADO,
    )
    base.update(extra)
    return construir_evaluacion(**base)


# ---------------------------------------------------------------------------
# 1. Sin respuestas reales no hay métricas
# ---------------------------------------------------------------------------


class TestSinRespuestasNoHayMetricas:
    """La regla central: sin datos humanos no se calcula nada humano."""

    def test_resumen_sin_respuestas_declara_no_ejecutada(self):
        r = resumen_descriptivo([])
        assert r["estado_ejecucion"] == "EVALUACION_HUMANA_NO_EJECUTADA"
        assert r["n_evaluaciones_utilizables"] == 0

    def test_acuerdo_sin_respuestas_es_no_calculable(self):
        r = acuerdo_porcentual([])
        assert r.calculable is False
        assert r.valor is None
        assert r.motivo == MOTIVO_SIN_RESPUESTAS

    def test_kappa_sin_respuestas_es_no_calculable(self):
        r = kappa_cohen([], validador_a=VAL_COORD_CLAUSTRO, validador_b=VAL_COORD_QUINTA_MUTIS)
        assert r.calculable is False
        assert r.valor is None

    def test_desacuerdos_sin_respuestas_no_calculable(self):
        assert desacuerdos_por_dimension([])["estado"] == "NO_CALCULABLE"

    def test_ninguna_metrica_devuelve_cero_por_defecto(self):
        """Un cero donde no hay dato es una afirmación falsa."""
        for r in (acuerdo_porcentual([]),
                  kappa_cohen([], validador_a=VAL_COORD_CLAUSTRO,
                              validador_b=VAL_COORD_QUINTA_MUTIS)):
            assert r.valor is None, f"{r.metrica} devolvio un valor sin datos"


# ---------------------------------------------------------------------------
# 2. Las respuestas simuladas no son evidencia
# ---------------------------------------------------------------------------


class TestRespuestasSimuladas:
    """Una prueba de software no puede convertirse en dato experimental."""

    def test_una_respuesta_simulada_no_es_utilizable(self):
        e = evaluacion_valida(origen_respuesta=ORIGEN_SIMULADA)
        assert e.es_evidencia_utilizable is False

    def test_las_simuladas_se_excluyen_del_analisis(self):
        e = evaluacion_valida(origen_respuesta=ORIGEN_SIMULADA)
        assert len(filtrar_utilizables([e])) == 0

    def test_el_resumen_cuenta_las_simuladas_excluidas(self):
        e = evaluacion_valida(origen_respuesta=ORIGEN_SIMULADA)
        r = resumen_descriptivo([e])
        assert r["n_respuestas_simuladas_excluidas"] == 1
        assert r["n_evaluaciones_utilizables"] == 0

    def test_una_respuesta_humana_con_todo_otorgado_si_es_utilizable(self):
        e = evaluacion_valida()
        assert e.es_evidencia_utilizable is True


# ---------------------------------------------------------------------------
# 3. Consentimiento y autorización ética
# ---------------------------------------------------------------------------


class TestConsentimiento:
    """Sin consentimiento y sin ética, las respuestas no se usan."""

    def test_sin_consentimiento_no_es_utilizable(self):
        e = evaluacion_valida(
            estado_consentimiento=CONS_PENDIENTE,
            estado_autorizacion_etica=CONS_OTORGADO,
        )
        assert e.es_evidencia_utilizable is False

    def test_sin_autorizacion_etica_no_es_utilizable(self):
        e = evaluacion_valida(
            estado_consentimiento=CONS_OTORGADO,
            estado_autorizacion_etica=CONS_PENDIENTE,
        )
        assert e.es_evidencia_utilizable is False

    def test_el_resumen_cuenta_las_excluidas_por_consentimiento(self):
        e = evaluacion_valida(estado_consentimiento=CONS_PENDIENTE)
        r = resumen_descriptivo([e])
        assert r["n_respuestas_sin_consentimiento_excluidas"] == 1

    def test_ningun_validador_esta_habilitado_al_inicio(self):
        """Ni participación, ni consentimiento, ni ética están acreditados."""
        for v in PANEL_VALIDADORES:
            assert v.habilitado_para_evaluar is False

    def test_el_estado_global_no_afirma_validacion(self):
        est = estado_global_validacion_humana()
        assert est["estado_ejecucion"] == ESTADO_NO_EJECUTADA
        assert est["n_respuestas_reales_recibidas"] == 0
        assert est["n_habilitados_para_evaluar"] == 0

    def test_el_estado_global_declara_el_sesgo_de_incorporacion(self):
        est = estado_global_validacion_humana()
        assert "sesgo_de_incorporacion" in est
        assert "independiente" in est["sesgo_de_incorporacion"].lower()


# ---------------------------------------------------------------------------
# 4. C3 no se somete a juicio
# ---------------------------------------------------------------------------


class TestC3NoSeJuzga:
    """El uso operativo no es un juicio de calidad institucional."""

    def test_una_evaluacion_sobre_c3_se_rechaza(self):
        with pytest.raises(ValueError, match="C3"):
            evaluacion_valida(constructo="C3")

    def test_una_evaluacion_sobre_c1_o_c2_se_acepta(self):
        for c in ("C1", "C2", "PROCESO"):
            assert evaluacion_valida(constructo=c).constructo == c


# ---------------------------------------------------------------------------
# 5. Clasificaciones y escala
# ---------------------------------------------------------------------------


class TestEscala:
    """La escala permite abstenerse y declarar fuera de competencia."""

    def test_indeterminado_es_una_respuesta_valida(self):
        e = evaluacion_valida(clasificacion=CLAS_INDETERMINADO)
        assert e.clasificacion == CLAS_INDETERMINADO

    def test_fuera_de_competencia_es_una_respuesta_valida(self):
        e = evaluacion_valida(clasificacion=CLAS_FUERA_COMPETENCIA)
        assert e.clasificacion == CLAS_FUERA_COMPETENCIA

    def test_una_clasificacion_invalida_se_rechaza(self):
        with pytest.raises(ValueError, match="Clasificación"):
            evaluacion_valida(clasificacion="INVENTADA")

    def test_una_confianza_invalida_se_rechaza(self):
        with pytest.raises(ValueError, match="Confianza"):
            evaluacion_valida(confianza="MUCHISIMA")

    def test_los_estados_de_evidencia_distinguen_ausencia_de_incumplimiento(self):
        """Distinción irrenunciable del protocolo."""
        from engines.r07.validacion_humana import (
            EST_AUSENCIA_DE_EVIDENCIA,
            EST_EVIDENCIA_DE_INCUMPLIMIENTO,
        )
        assert EST_AUSENCIA_DE_EVIDENCIA != EST_EVIDENCIA_DE_INCUMPLIMIENTO
        e1 = evaluacion_valida(estado_evidencia=EST_AUSENCIA_DE_EVIDENCIA)
        e2 = evaluacion_valida(estado_evidencia=EST_EVIDENCIA_DE_INCUMPLIMIENTO)
        assert e1.estado_evidencia != e2.estado_evidencia


# ---------------------------------------------------------------------------
# 6. Trazabilidad
# ---------------------------------------------------------------------------


class TestTrazabilidad:
    """Cada respuesta queda vinculada a su expediente."""

    def test_la_evaluacion_guarda_los_dos_hashes(self):
        e = evaluacion_valida()
        assert len(e.hash_expediente) == 64
        assert len(e.hash_respuesta) == 64

    def test_dos_expedientes_distintos_producen_hashes_distintos(self):
        a = evaluacion_valida(expediente={"id_caso": "A"})
        b = evaluacion_valida(expediente={"id_caso": "B"})
        assert a.hash_expediente != b.hash_expediente

    def test_la_salida_declara_la_naturaleza_de_la_etiqueta(self):
        d = evaluacion_valida().como_diccionario()
        assert d["naturaleza_etiqueta"] == "Y_HUMAN_EXPERT"
        assert d["origen_respuesta"] == ORIGEN_HUMANA_REAL

    def test_la_salida_no_expone_nombres(self):
        d = evaluacion_valida().como_diccionario()
        texto = json.dumps(d, ensure_ascii=False).lower()
        for nombre in ("angelica", "jeimy", "rincon", "saenz", "urosario"):
            assert nombre not in texto


# ---------------------------------------------------------------------------
# 7. Métricas prohibidas
# ---------------------------------------------------------------------------


class TestMetricasProhibidas:
    """Ciertas métricas no se calculan por diseño, no por falta de datos."""

    def test_sensibilidad_humana_vs_oraculo_no_aplica(self):
        v = verificar_sin_metricas_invalidas([])
        m = v["sensibilidad_especificidad_humana_vs_oraculo"]
        assert m["estado"] == "NO_CALCULABLE"
        assert "verdad institucional" in m["motivo"]

    def test_no_se_combina_con_el_benchmark(self):
        v = verificar_sin_metricas_invalidas([])
        assert v["combinacion_con_benchmark_sintetico"]["estado"] == "NO_CALCULABLE"


# ---------------------------------------------------------------------------
# 8. Conjunto de casos (requiere que el artefacto exista)
# ---------------------------------------------------------------------------


@pytest.mark.skipif(
    not os.path.exists(RUTA_CASOS), reason="El conjunto de casos aún no se construyó."
)
class TestConjuntoDeCasos:
    """El conjunto debe cubrir los siete estratos y no exponer datos personales."""

    @pytest.fixture(scope="class")
    def datos(self):
        with open(RUTA_CASOS, encoding="utf-8") as f:
            return json.load(f)

    def test_cubre_los_siete_estratos(self, datos):
        assert datos["manifiesto"]["estratos_sin_cubrir"] == []
        assert datos["manifiesto"]["cobertura_de_estratos"] == "7/7"

    def test_no_reutiliza_el_ciego_de_r07(self, datos):
        assert datos["manifiesto"]["no_reutiliza_ciego_r07"] is True

    def test_no_contiene_datos_personales(self, datos):
        texto = json.dumps(datos, ensure_ascii=False).lower()
        for pat in (
            r"[\w.+-]+@[\w-]+\.[\w.]+",
            r"angelica|rincon|espitia|jeimy|saenz|urosario",
        ):
            assert not re.findall(pat, texto), f"Coincidencia de {pat}"

    def test_las_evidencias_usan_las_claves_del_nucleo(self, datos):
        claves = {"creditos", "docentes", "capacidad", "sobrecupo", "inscritos",
                  "horario", "aula", "tipo_actividad", "actividades"}
        for e in datos["expedientes"]:
            for ev in e["evidencias"]:
                assert ev["nombre"] in claves

    def test_ninguna_evidencia_posterior_se_marca_como_juicio(self, datos):
        """Una evidencia POSTERIOR no puede declararse POSITIVA o NEGATIVA."""
        for e in datos["expedientes"]:
            for ev in e["evidencias"]:
                if ev["tipo"] == "POSTERIOR":
                    assert ev["estado"] in ("POSTERIOR", "AUSENTE", "INSUFICIENTE")

    def test_cada_expediente_tiene_hash_unico(self, datos):
        hashes = [e["hash_expediente"] for e in datos["expedientes"]]
        assert len(set(hashes)) == len(hashes)

    def test_los_expedientes_no_contienen_predicciones(self, datos):
        solo_datos = json.dumps(
            [{"id": e["id_caso"], "ev": e["evidencias"]} for e in datos["expedientes"]],
            ensure_ascii=False,
        ).lower()
        for termino in ("probabilidad", "prediccion", "auc", "oraculo", "brier"):
            assert termino not in solo_datos, f"Fuga: {termino} en los datos"

    def test_hay_al_menos_un_caso_por_estrato_exigido(self, datos):
        comp = datos["manifiesto"]["composicion_seleccion"]
        for estrato in datos["manifiesto"]["estratos_definidos"]:
            assert comp.get(estrato, 0) > 0, f"Estrato sin cubrir: {estrato}"


@pytest.mark.skipif(
    not os.path.exists(RUTA_SINTETICOS),
    reason="El banco de casos sintéticos aún no se construyó.",
)
class TestCasosSinteticos:
    """Los casos de capacitación no pueden confundirse con observaciones."""

    @pytest.fixture(scope="class")
    def banco(self):
        with open(RUTA_SINTETICOS, encoding="utf-8") as f:
            return json.load(f)

    def test_todos_estan_marcados_como_no_evaluables(self, banco):
        texto = json.dumps(banco, ensure_ascii=False)
        assert "CASO_SINTETICO_DE_CAPACITACION_NO_EVALUABLE" in texto

    def test_no_contienen_datos_personales(self, banco):
        texto = json.dumps(banco, ensure_ascii=False).lower()
        for pat in (r"[\w.+-]+@[\w-]+\.[\w.]+", r"angelica|rincon|jeimy|urosario"):
            assert not re.findall(pat, texto)
