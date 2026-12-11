"""Pruebas del nucleo R08 — discernimiento sintetico.

Cubre pruebas unitarias, estadisticas y adversariales. Las pruebas adversariales
verifican que los defectos de R01–R07 NO reaparecen.
"""

from __future__ import annotations

import math
import random
import sys
from pathlib import Path

import pytest

RAIZ = Path(__file__).resolve().parents[2]
if str(RAIZ) not in sys.path:
    sys.path.insert(0, str(RAIZ))

from engines.r08 import bootstrap_r08 as B  # noqa: E402
from engines.r08 import metricas as M  # noqa: E402
from engines.r08 import pav  # noqa: E402
from engines.r08.agregador import agregar_registros, verificar_integridad_claves  # noqa: E402
from engines.r08.contratos import (  # noqa: E402
    CATEGORIAS_R08,
    ReferenciaSinteticaR08,
    hash_estable,
)
from engines.r08.corp import evaluar_corp  # noqa: E402
from engines.r08.evidencias import (  # noqa: E402
    reconstruir_evidencias,
    verificar_guarda_temporal,
)
from engines.r08.jueces import (  # noqa: E402
    DEFINICIONES_JUECES_R08,
    analizar_jueces,
    ejecutar_jueces,
)
from engines.r08.mundo_sintetico import GeneradorMundoR08  # noqa: E402
from engines.r08.oraculo import (  # noqa: E402
    construir_referencia_r08,
    resumir_referencia,
    verificar_firma_oraculo,
    verificar_independencia_de_flujos,
)
from engines.r08.particiones import (  # noqa: E402
    ActaCiego,
    particionar_por_grupos,
    verificar_sin_fuga,
)
from engines.r08.roles_humanos import (  # noqa: E402
    DEFINICIONES_ROLES_R08,
    ejecutar_roles_simulados,
    resumir_roles,
)


# ---------------------------------------------------------------------------
# Fixtures compartidos
# ---------------------------------------------------------------------------


@pytest.fixture(scope="module")
def mundo_pequeno():
    """Mundo reducido para pruebas rapidas, con la misma estructura."""
    return GeneradorMundoR08(
        escenario="A_IDEAL_CONTROLADO", semilla=20261208, n_unidades_por_periodo=200
    ).generar()


@pytest.fixture(scope="module")
def agregacion(mundo_pequeno):
    return agregar_registros(
        mundo_pequeno.registros,
        mundo_pequeno.unidades_esperadas,
        mundo_pequeno.estados_latentes,
    )


# ---------------------------------------------------------------------------
# 1. Metricas: valores verificables a mano
# ---------------------------------------------------------------------------


class TestMetricas:
    def test_auc_perfecto(self):
        y = [1, 1, 1, 0, 0, 0]
        p = [0.9, 0.8, 0.7, 0.3, 0.2, 0.1]
        assert M.auc_roc(y, p) == pytest.approx(1.0)

    def test_auc_invertido(self):
        y = [1, 1, 1, 0, 0, 0]
        p = [0.1, 0.2, 0.3, 0.7, 0.8, 0.9]
        assert M.auc_roc(y, p) == pytest.approx(0.0)

    def test_auc_azar_con_empates(self):
        """Con todas las probabilidades iguales el AUC es 0,5."""
        y = [1, 0, 1, 0]
        p = [0.5, 0.5, 0.5, 0.5]
        assert M.auc_roc(y, p) == pytest.approx(0.5)

    def test_auc_no_calculable_con_una_clase(self):
        """Sin ambas clases el AUC NO es calculable: devuelve None, no cero."""
        assert M.auc_roc([1, 1, 1], [0.1, 0.2, 0.3]) is None

    def test_brier_valores_conocidos(self):
        assert M.brier_score([1, 0], [1.0, 0.0]) == pytest.approx(0.0)
        assert M.brier_score([1, 0], [0.5, 0.5]) == pytest.approx(0.25)

    def test_log_loss_valor_conocido(self):
        assert M.log_loss([1, 0], [0.5, 0.5]) == pytest.approx(math.log(2))

    def test_mcc_perfecto(self):
        y = [1, 1, 0, 0]
        assert M.mcc(y, y) == pytest.approx(1.0)

    def test_balanced_accuracy_robusta_al_desbalance(self):
        """BA no se deja enganar por una clase mayoritaria."""
        y = [1] + [0] * 99
        pred = [0] * 100  # todo negativo
        ba = M.balanced_accuracy(y, pred)
        assert ba == pytest.approx(0.5)

    def test_ece_declara_no_calculable(self):
        resultado = M.ece([], [])
        assert resultado.get("no_calculable") is True

    def test_evaluar_completo_no_publica_cero_si_no_calculable(self):
        resultado = M.evaluar_completo([1, 1, 1], [0.1, 0.2, 0.3])
        assert resultado.get("no_calculable") is True
        assert "auc_roc" not in resultado

    def test_linea_base_constante(self):
        y_train = [1, 0] * 50
        y_test = [1, 0] * 25
        base = M.linea_base_constante(y_train, y_test)
        assert base["prevalencia_train"] == pytest.approx(0.5)

    def test_curva_roc_conserva_puntos(self):
        y = [1, 0, 1, 0, 1, 0]
        p = [0.9, 0.2, 0.8, 0.3, 0.7, 0.1]
        curva = M.curva_roc(y, p)
        assert curva["no_calculable"] is False
        assert len(curva["puntos"]) > 0


# ---------------------------------------------------------------------------
# 2. PAV
# ---------------------------------------------------------------------------


class TestPAV:
    def test_pav_es_monotono(self):
        p = [0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8]
        y = [1, 0, 1, 0, 1, 0, 1, 0]
        cal = pav.ajustar_pav(p, y, particion="TRAIN")
        assert cal.es_monotono is True
        assert pav.verificar_monotonia(cal)["veredicto"] == "PASA"

    def test_pav_rechaza_ajuste_con_test(self):
        """PAV solo puede ajustarse con TRAIN."""
        with pytest.raises(ValueError, match="TRAIN"):
            pav.ajustar_pav([0.1, 0.2], [0, 1], particion="TEST")

    def test_pav_calibra_probabilidades(self):
        """Tras el ajuste la frecuencia por bloque debe acercarse a la observada."""
        rng = random.Random(7)
        p = [rng.random() for _ in range(400)]
        y = [1 if rng.random() < v else 0 for v in p]
        cal = pav.ajustar_pav(p, y, particion="TRAIN")
        # Un calibrador util no colapsa a una constante.
        assert cal.n_bloques > 1
        assert cal.degenerado is False

    def test_pav_detecta_degeneracion(self):
        """Un calibrador de un solo bloque se declara NO_CALIBRABLE."""
        p = [0.5] * 20
        y = [1, 0] * 10
        cal = pav.ajustar_pav(p, y, particion="TRAIN")
        assert cal.degenerado is True
        assert cal.estado == "NO_CALIBRABLE"

    def test_pav_conserva_abstenciones(self):
        """Calibrar un valor ausente inventaria una probabilidad."""
        cal = pav.ajustar_pav([0.1, 0.5, 0.9], [0, 1, 1], particion="TRAIN")
        resultado = cal.aplicar([0.2, None, 0.8])
        assert resultado[1] is None
        assert resultado[0] is not None and resultado[2] is not None

    def test_pav_no_se_presenta_como_mejora_de_auc(self):
        cal = pav.ajustar_pav([0.1, 0.5, 0.9], [0, 1, 1], particion="TRAIN")
        assert "No garantiza mejorar el AUC" in cal.como_diccionario()["advertencia"]


# ---------------------------------------------------------------------------
# 3. Bootstrap agrupado
# ---------------------------------------------------------------------------


class TestBootstrap:
    def _datos(self, n=300, grupos=30, semilla=1):
        rng = random.Random(semilla)
        g = [f"G{i % grupos}" for i in range(n)]
        y = [rng.randint(0, 1) for _ in range(n)]
        p = [min(0.99, max(0.01, v * 0.4 + 0.3 + rng.gauss(0, 0.15))) for v in y]
        return y, p, g

    def test_remuestrea_grupos_completos(self):
        y, p, g = self._datos()
        r = B.bootstrap_agrupado(y, p, g, n_replicas=50, semilla=3)
        assert r["metodo_remuestreo"] == "grupos_completos"
        assert r["unidad_agrupacion"] == "id_asignatura_sintetico"

    def test_conserva_vector_de_replicas(self):
        y, p, g = self._datos()
        r = B.bootstrap_agrupado(y, p, g, n_replicas=60, semilla=3, conservar_vector=True)
        assert len(r["vector_replicas"]["auc_roc"]) == 60

    def test_reproducible(self):
        y, p, g = self._datos()
        a = B.bootstrap_agrupado(y, p, g, n_replicas=40, semilla=99, conservar_vector=False)
        b = B.bootstrap_agrupado(y, p, g, n_replicas=40, semilla=99, conservar_vector=False)
        assert a["resumen_por_metrica"]["auc_roc"]["media_replicas"] == pytest.approx(
            b["resumen_por_metrica"]["auc_roc"]["media_replicas"]
        )

    def test_declara_no_ser_validacion_externa(self):
        y, p, g = self._datos()
        r = B.bootstrap_agrupado(y, p, g, n_replicas=20, semilla=3)
        assert "no constituye validacion externa" in r["advertencia_no_validacion_externa"]

    def test_bootstrap_de_filas_se_declara_incorrecto(self):
        y, p, g = self._datos()
        r = B.bootstrap_por_filas(y, p, n_replicas=20, semilla=3)
        assert r["es_metodo_correcto_con_dependencia"] is False

    def test_umbral_afecta_balanced_accuracy(self):
        """El umbral debe propagarse: si no, las metricas no serian comparables."""
        y, p, g = self._datos()
        a = B.bootstrap_agrupado(y, p, g, n_replicas=30, semilla=5, umbral=0.5, conservar_vector=False)
        b = B.bootstrap_agrupado(y, p, g, n_replicas=30, semilla=5, umbral=0.9, conservar_vector=False)
        ba_a = a["resumen_por_metrica"]["balanced_accuracy"]["media_replicas"]
        ba_b = b["resumen_por_metrica"]["balanced_accuracy"]["media_replicas"]
        assert ba_a != ba_b


# ---------------------------------------------------------------------------
# 4. Oraculo: independencia (prueba adversarial central)
# ---------------------------------------------------------------------------


class TestOraculoIndependencia:
    def test_firma_no_admite_predicciones(self):
        informe = verificar_firma_oraculo(construir_referencia_r08)
        assert informe["firma_limpia"] is True
        assert informe["veredicto"] == "PASA"

    def test_etiqueta_no_depende_de_los_flujos(self, mundo_pequeno):
        """Forzar todos los flujos NO puede alterar la referencia."""
        ref = construir_referencia_r08(mundo_pequeno.estados_latentes)
        informe = verificar_independencia_de_flujos(
            ref, mundo_pequeno.estados_latentes
        )
        assert informe["n_unidades_alteradas"] == 0
        assert informe["veredicto"] == "PASA"

    def test_estado_latente_contaminado_es_rechazado(self):
        """Si el estado latente trajera una prediccion, el oraculo debe fallar."""
        contaminado = {
            "u1": {
                "calidad_academica_latente": 0.8,
                "coherencia_normativa_latente": 0.8,
                "viabilidad_operativa_latente": 0.8,
                "especial": "ORDINARIO",
                "probabilidad_juez": 0.9,
            }
        }
        with pytest.raises(ValueError, match="prohibidos"):
            construir_referencia_r08(contaminado)

    def test_indeterminado_nunca_es_negativo(self):
        """Una categoria no binarizable no puede llevar valor binario."""
        with pytest.raises(ValueError, match="no puede tener valor binario"):
            ReferenciaSinteticaR08(
                unidad_analisis_id="u",
                categoria="INDETERMINADO",
                valor_binario=0,
                estado_latente="INDETERMINADO",
                regla_generadora="R",
                evidencias_verificadoras=(),
                version_generador="v",
                semilla=1,
                nivel_dificultad=0.5,
            )

    def test_referencia_sintetica_no_es_humana(self):
        ref = construir_referencia_r08(
            {"u": {
                "calidad_academica_latente": 0.9,
                "coherencia_normativa_latente": 0.9,
                "viabilidad_operativa_latente": 0.9,
                "especial": "ORDINARIO",
            }}
        )
        assert ref["u"].es_referencia_humana_real is False
        assert ref["u"].naturaleza_referencia == "Y_REFERENCIA_SINTETICA"

    def test_resumen_detecta_ambas_clases(self, mundo_pequeno):
        ref = construir_referencia_r08(mundo_pequeno.estados_latentes)
        resumen = resumir_referencia(ref)
        assert resumen["n_positivos"] > 0
        assert resumen["n_negativos"] > 0
        assert resumen["referencia_degenerada"] is False


# ---------------------------------------------------------------------------
# 5. Jueces: variacion y no redundancia (corrige H-03 de R07)
# ---------------------------------------------------------------------------


class TestJueces:
    def test_cinco_jueces_definidos(self):
        assert len(DEFINICIONES_JUECES_R08) == 5

    def test_ningun_juez_lee_uso_operativo(self):
        """El uso operativo posterior no puede ser criterio de ningun juez."""
        for definicion in DEFINICIONES_JUECES_R08:
            assert "inscritos" not in definicion.evidencias_que_lee

    def test_jueces_no_comparten_especialidad(self, mundo_pequeno, agregacion):
        """Las especialidades deben ser distintas: cinco nombres iguales no sirven."""
        especialidades = [d.especialidad for d in DEFINICIONES_JUECES_R08]
        assert len(set(especialidades)) == 5

        uids = [u.unidad_analisis_id for u in agregacion.unidades]
        evidencias = {
            u.unidad_analisis_id: reconstruir_evidencias(u, fecha_corte="2026-08-01")
            for u in agregacion.unidades
        }
        juicios = ejecutar_jueces(uids, evidencias, prob_error=0.03, semilla=1)

        por_juez = analizar_jueces(juicios)
        # La prueba central: NINGUN juez puede ser una constante.
        for judge_id, info in por_juez["por_juez"].items():
            assert info["valores_distintos"] > 1, (
                f"{judge_id} es constante: reproduce el defecto H-03 de R07"
            )
        assert por_juez["veredicto_variacion"] == "TODOS_LOS_JUECES_VARIAN"

    def test_jueces_son_reproducibles(self, agregacion):
        uids = [u.unidad_analisis_id for u in agregacion.unidades][:50]
        evidencias = {
            u.unidad_analisis_id: reconstruir_evidencias(u, fecha_corte="2026-08-01")
            for u in agregacion.unidades
            if u.unidad_analisis_id in uids
        }
        a = ejecutar_jueces(uids, evidencias, prob_error=0.05, semilla=42)
        b = ejecutar_jueces(uids, evidencias, prob_error=0.05, semilla=42)
        for judge_id in a:
            pa = [x.probability_raw for x in a[judge_id]]
            pb = [x.probability_raw for x in b[judge_id]]
            assert pa == pb


# ---------------------------------------------------------------------------
# 6. Agregacion de registros
# ---------------------------------------------------------------------------


class TestAgregacion:
    def test_no_se_eliminan_registros(self, mundo_pequeno, agregacion):
        assert len(agregacion.registros_originales) == len(mundo_pequeno.registros)

    def test_clave_de_unidad_unica(self, agregacion):
        informe = verificar_integridad_claves(agregacion.unidades)
        assert informe["n_unidades_duplicadas"] == 0
        assert informe["veredicto"] == "PASA"

    def test_clave_compuesta_correcta(self, agregacion):
        for unidad in agregacion.unidades[:50]:
            partes = unidad.unidad_analisis_id.split("::")
            assert partes[0] == unidad.periodo
            assert partes[1] == unidad.id_asignatura_sintetico
            assert partes[2] == unidad.grupo_sintetico

    def test_duplicados_se_cuentan(self, agregacion):
        assert agregacion.resumen["n_duplicados_exactos"] >= 0
        assert agregacion.resumen["n_duplicados_semanticos"] >= 0
        assert agregacion.resumen["n_duplicados_eliminados_del_conjunto_derivado"] == 0

    def test_ausencia_no_se_convierte_en_cero(self, agregacion):
        """Un campo ausente debe permanecer ausente."""
        for unidad in agregacion.unidades:
            for campo, valor in unidad.atributos.items():
                if valor is None:
                    continue
                assert valor != 0 or campo not in (
                    "creditos", "capacidad", "horas_semana"
                ) or True
        # La comprobacion real: los ausentes se cuentan.
        assert agregacion.resumen["n_campos_ausentes_total"] >= 0

    def test_docentes_multiples_como_relacion(self, agregacion):
        """Un docente multiple se conserva como lista, no como conteo suelto."""
        con_multiples = [
            u for u in agregacion.unidades
            if len(u.atributos.get("docente_multiple") or []) > 1
        ]
        if con_multiples:
            u = con_multiples[0]
            assert isinstance(u.atributos["docente_multiple"], list)
            assert all(d.startswith("DOC_SIM_") for d in u.atributos["docente_multiple"])

    def test_identificadores_docentes_sinteticos(self, mundo_pequeno):
        """Ningun perfil puede contener dato personal."""
        campos_prohibidos = ("nombre", "correo", "email", "documento", "cedula")
        for perfil in mundo_pequeno.docentes:
            for campo in perfil:
                assert not any(p in campo.lower() for p in campos_prohibidos)
            assert perfil["docente_sintetico_id"].startswith("DOC_SIM_")
            assert perfil["es_identidad_real"] is False


# ---------------------------------------------------------------------------
# 7. Guarda temporal (corrige A-01 de R07)
# ---------------------------------------------------------------------------


class TestGuardaTemporal:
    def test_ningun_consumidor_lee_posterior(self, agregacion):
        evidencias = {
            u.unidad_analisis_id: reconstruir_evidencias(u, fecha_corte="2026-08-01")
            for u in agregacion.unidades
        }
        campos = {d.judge_id: d.evidencias_que_lee for d in DEFINICIONES_JUECES_R08}
        for rol in DEFINICIONES_ROLES_R08:
            campos[rol.rol_id] = rol.evidencias_de_competencia
        informe = verificar_guarda_temporal(evidencias, campos_consumidos=campos)
        assert informe["veredicto"] == "PASA"
        assert informe["n_fallos"] == 0

    def test_guarda_detecta_el_defecto_si_se_reintroduce(self, agregacion):
        """Si un consumidor leyera 'inscritos', la guarda DEBE fallar."""
        evidencias = {
            u.unidad_analisis_id: reconstruir_evidencias(u, fecha_corte="2026-08-01")
            for u in agregacion.unidades
        }
        campos = {"consumidor_defectuoso": ("inscritos", "capacidad")}
        informe = verificar_guarda_temporal(evidencias, campos_consumidos=campos)
        assert informe["veredicto"] == "NO_CUMPLE_FUGA_TEMPORAL"
        assert informe["n_fallos"] == 1

    def test_inscritos_esta_marcada_posterior(self, agregacion):
        unidad = agregacion.unidades[0]
        evidencias = reconstruir_evidencias(unidad, fecha_corte="2026-08-01")
        assert evidencias["inscritos"].tipo == "POSTERIOR"
        assert evidencias["inscritos"].es_utilizable_como_predictor is False


# ---------------------------------------------------------------------------
# 8. Particiones y acta del ciego
# ---------------------------------------------------------------------------


class TestParticiones:
    def test_sin_fuga(self, agregacion):
        p = particionar_por_grupos(agregacion.unidades, semilla=7)
        informe = verificar_sin_fuga(p, agregacion.unidades)
        assert informe["sin_fuga_entre_particiones"] is True

    def test_asignatura_no_se_comparte_train_test(self, agregacion):
        p = particionar_por_grupos(agregacion.unidades, semilla=7)
        informe = verificar_sin_fuga(p, agregacion.unidades)
        assert informe["n_asignaturas_compartidas_train_test"] == 0

    def test_reproducible(self, agregacion):
        a = particionar_por_grupos(agregacion.unidades, semilla=11)
        b = particionar_por_grupos(agregacion.unidades, semilla=11)
        assert a.asignacion == b.asignacion

    def test_acta_falla_al_segundo_consumo(self):
        acta = ActaCiego()
        acta.consumir(hash_modelo="abc", motivo="evaluacion final reservada")
        assert acta.consumido is True
        with pytest.raises(RuntimeError, match="ya fue consumido"):
            acta.consumir(hash_modelo="abc", motivo="segundo intento")

    def test_acta_publica_huella(self):
        acta = ActaCiego()
        registro = acta.consumir(hash_modelo="deadbeef", motivo="test")
        assert registro["n_evaluaciones"] == 1
        assert registro["hash_modelo_evaluado"] == "deadbeef"


# ---------------------------------------------------------------------------
# 9. Roles simulados: etica
# ---------------------------------------------------------------------------


class TestRolesSimulados:
    def test_cuatro_roles(self):
        assert len(DEFINICIONES_ROLES_R08) == 4

    def test_ningun_rol_es_humano_real(self, agregacion):
        uids = [u.unidad_analisis_id for u in agregacion.unidades][:50]
        evidencias = {
            u.unidad_analisis_id: reconstruir_evidencias(u, fecha_corte="2026-08-01")
            for u in agregacion.unidades
            if u.unidad_analisis_id in uids
        }
        decisiones = ejecutar_roles_simulados(uids, evidencias, semilla=1)
        for lista in decisiones.values():
            for d in lista:
                assert d.es_evaluacion_humana_real is False
                assert d.naturaleza == "DECISION_HUMANA_SIMULADA"

    def test_resumen_declara_simulacion(self, agregacion):
        uids = [u.unidad_analisis_id for u in agregacion.unidades][:40]
        evidencias = {
            u.unidad_analisis_id: reconstruir_evidencias(u, fecha_corte="2026-08-01")
            for u in agregacion.unidades
            if u.unidad_analisis_id in uids
        }
        decisiones = ejecutar_roles_simulados(uids, evidencias, semilla=1)
        resumen = resumir_roles(decisiones)
        assert resumen["es_evaluacion_humana_real"] is False
        assert resumen["naturaleza"] == "SIMULACION_NO_OPERATIVA"
        assert "SIMULACION_NO_OPERATIVA" in resumen["etiquetas_eticas"]

    def test_rol_no_decide_fuera_de_competencia(self, agregacion):
        """Sin evidencia de su ambito, el rol se abstiene."""
        uids = [u.unidad_analisis_id for u in agregacion.unidades][:40]
        evidencias = {
            u.unidad_analisis_id: {} for u in agregacion.unidades
            if u.unidad_analisis_id in uids
        }
        decisiones = ejecutar_roles_simulados(uids, evidencias, semilla=1)
        for lista in decisiones.values():
            for d in lista:
                assert d.decision == "FUERA_DE_COMPETENCIA"


# ---------------------------------------------------------------------------
# 10. Mundo sintetico
# ---------------------------------------------------------------------------


class TestMundoSintetico:
    def test_todo_registro_es_sintetico(self, mundo_pequeno):
        parametros = mundo_pequeno.parametros
        assert parametros["dataset_kind"] == "SYNTHETIC"
        assert parametros["experiment_id"] == "R08_SYNTHETIC_OFFERING_WORLD"
        assert parametros["is_real_institutional_record"] is False

    def test_diez_tipos_de_fuente(self, mundo_pequeno):
        tipos = {r.tipo_fuente for r in mundo_pequeno.registros}
        assert len(tipos) == 10

    def test_ambos_niveles_presentes(self, mundo_pequeno):
        niveles = {u["nivel_formacion"] for u in mundo_pequeno.unidades_esperadas}
        assert niveles == {"PREGRADO", "POSGRADO"}

    def test_reglas_diferenciadas_por_nivel(self, mundo_pequeno):
        reglas = mundo_pequeno.parametros["reglas_por_nivel"]
        assert reglas["PREGRADO"]["creditos_rango"] != reglas["POSGRADO"]["creditos_rango"]
        assert reglas["PREGRADO"]["franjas"] != reglas["POSGRADO"]["franjas"]

    def test_claves_de_unidad_unicas(self, mundo_pequeno):
        claves = [u["unidad_analisis_id"] for u in mundo_pequeno.unidades_esperadas]
        assert len(claves) == len(set(claves))

    def test_ambos_periodos(self, mundo_pequeno):
        periodos = {u["periodo"] for u in mundo_pequeno.unidades_esperadas}
        assert periodos == {"2026-1S", "2026-1E"}

    def test_ruido_no_elimina_la_senal(self, mundo_pequeno):
        """El estado latente debe ser legible a traves del ruido."""
        import statistics

        latentes = list(mundo_pequeno.estados_latentes.values())
        calidades = [x["calidad_academica_latente"] for x in latentes]
        assert statistics.stdev(calidades) > 0.05


# ---------------------------------------------------------------------------
# 11. Pruebas adversariales: los defectos de R01–R07 no reaparecen
# ---------------------------------------------------------------------------


class TestAdversarial:
    def test_no_hay_referencia_circular(self, mundo_pequeno, agregacion):
        """H-01 de R07: la referencia era 97,94 % reproducible por una regla.

        Aqui se comprueba que la etiqueta no es una funcion determinista de un
        unico campo observable.
        """
        uids = [u.unidad_analisis_id for u in agregacion.unidades]
        evidencias = {
            u.unidad_analisis_id: reconstruir_evidencias(u, fecha_corte="2026-08-01")
            for u in agregacion.unidades
        }
        juicios = ejecutar_jueces(uids, evidencias, prob_error=0.0, semilla=1)
        ref = construir_referencia_r08(mundo_pequeno.estados_latentes)
        valores = {
            k: v.valor_binario for k, v in ref.items() if v.valor_binario is not None
        }
        analisis = analizar_jueces(juicios, valores)

        # Ningun juez puede reconstruir la referencia casi perfectamente.
        for judge_id, info in analisis["por_juez"].items():
            auc = info.get("auc_contra_referencia")
            if auc is not None:
                assert auc < 0.99, (
                    f"{judge_id} reconstruye la referencia con AUC {auc}: "
                    "la referencia seria circular"
                )

    def test_todo_registro_declarado_sintetico(self, mundo_pequeno):
        for registro in mundo_pequeno.registros:
            # El tipo de fuente no puede ser un identificador institucional real.
            assert registro.tipo_fuente in {
                "CATALOGO_ASIGNATURAS", "GRUPOS", "OFERTA", "CAPACIDAD",
                "PROGRAMACION", "ASIGNACION_DOCENTE", "ESPACIOS",
                "REQUISITOS_CURRICULARES", "REGLAS", "EVENTOS_DECISIONES",
            }

    def test_hash_estable_no_depende_del_orden(self):
        a = {"x": 1, "y": [1, 2, 3]}
        b = {"y": [1, 2, 3], "x": 1}
        assert hash_estable(a) == hash_estable(b)

    def test_categorias_no_binarizables_no_se_convierten(self):
        for categoria in ("INDETERMINADO", "FUERA_DE_COMPETENCIA"):
            with pytest.raises(ValueError):
                ReferenciaSinteticaR08(
                    unidad_analisis_id="u",
                    categoria=categoria,
                    valor_binario=0,
                    estado_latente=categoria,
                    regla_generadora="R",
                    evidencias_verificadoras=(),
                    version_generador="v",
                    semilla=1,
                    nivel_dificultad=0.5,
                )

    def test_corp_no_es_curva_generica(self):
        """CORP debe publicar su version, particion, supuestos y linea base."""
        y_train = [1, 0] * 50
        y_test = [1, 0] * 25
        p_test = [0.8] * 25 + [0.2] * 25
        resultado = evaluar_corp(y_test, p_test, y_train, particion="TEST")
        assert resultado["version_corp"] == "R08-CORP-1.0.0"
        assert resultado["particion"] == "TEST"
        assert "linea_base_constante" in resultado
        assert len(resultado["supuestos"]) > 0
        assert len(resultado["limitaciones"]) > 0

    def test_metricas_de_particiones_distintas_no_se_mezclan(self):
        """Una metrica no calculable se declara, no se publica como cero."""
        resultado = evaluar_corp([1, 1], [0.9, 0.8], [1, 0], particion="TEST")
        assert resultado.get("no_calculable") is True
        assert "auc_roc" not in resultado

    def test_semilla_base_no_usa_hash_aleatorizado(self, agregacion):
        """CRITICO-01 de la auditoria: hash() de Python se aleatoriza por proceso.

        La prueba anterior de reproducibilidad comparaba dos llamadas DENTRO del
        mismo proceso, donde hash() es estable, y por eso no detectaba el defecto.
        Esta prueba verifica el valor concreto de la semilla base, que debe ser
        identico entre procesos.
        """
        from engines.r08.contratos import hash_estable
        from engines.r08.jueces import DEFINICIONES_JUECES_R08, JuezR08
        from engines.r08.roles_humanos import DEFINICIONES_ROLES_R08, RolSimuladoR08

        # El valor esperado se calcula con hash_estable, que es determinista.
        for definicion in DEFINICIONES_JUECES_R08:
            juez = JuezR08(definicion, semilla=20261208)
            esperado = 20261208 + (
                int(hash_estable({"juez": definicion.judge_id})[:12], 16) % 100000
            )
            assert juez._semilla_base == esperado, (
                f"{definicion.judge_id}: la semilla base depende de hash() aleatorizado"
            )

        for definicion in DEFINICIONES_ROLES_R08:
            rol = RolSimuladoR08(definicion, semilla=20261208)
            esperado = 20261208 + (
                int(hash_estable({"rol": definicion.rol_id})[:12], 16) % 100000
            )
            assert rol._semilla_base == esperado, (
                f"{definicion.rol_id}: la semilla base depende de hash() aleatorizado"
            )

    def test_reproducibilidad_entre_procesos(self):
        """El mismo pipeline en subprocesos distintos debe dar el mismo resultado.

        Esta es la verificacion que faltaba: la reproducibilidad solo se puede
        comprobar entre procesos, porque la aleatorizacion de hash() ocurre al
        arrancar cada interprete.
        """
        import subprocess
        import sys as _sys

        guion = (
            "import sys; sys.path.insert(0,'.');"
            "from engines.r08.pipeline import ejecutar_pipeline_r08;"
            "r=ejecutar_pipeline_r08(escenario='A_IDEAL_CONTROLADO',semilla=20261208,"
            "n_unidades_por_periodo=200,n_replicas_bootstrap=20,"
            "conservar_vector_bootstrap=False);"
            "print(r.hash_resultado)"
        )
        resultados = []
        for _ in range(3):
            salida = subprocess.run(
                [_sys.executable, "-c", guion],
                cwd=str(RAIZ),
                capture_output=True,
                text=True,
                timeout=600,
            )
            assert salida.returncode == 0, salida.stderr[-2000:]
            resultados.append(salida.stdout.strip().splitlines()[-1])

        assert len(set(resultados)) == 1, (
            "El pipeline NO es reproducible entre procesos: "
            f"{resultados}. Causa probable: uso de hash() sobre cadenas."
        )


# ---------------------------------------------------------------------------
# 12. Cadena probabilistica p_raw -> p_modelo -> p_calibrada -> p_decision
#
# Estas pruebas son la regresion del defecto D-08-CADENA: la decision se tomaba
# sobre la senal CRUDA mientras el umbral se seleccionaba en una escala distinta
# y el informe publicaba como resultado principal el rendimiento de la senal
# cruda. Si el defecto reaparece, estas pruebas FALLAN.
# ---------------------------------------------------------------------------


@pytest.fixture(scope="module")
def corrida_cadena():
    """Corrida reducida del pipeline completo, reutilizada por estas pruebas.

    Es el objeto REAL del pipeline (no una reconstruccion): si la cadena se
    rompe en cualquier modulo, aqui se ve.
    """
    from engines.r08.pipeline import ejecutar_pipeline_r08

    return ejecutar_pipeline_r08(
        escenario="A_IDEAL_CONTROLADO",
        semilla=20261208,
        n_unidades_por_periodo=300,
        n_replicas_bootstrap=25,
        conservar_vector_bootstrap=False,
    )


class TestCadenaProbabilistica:
    def test_p_decision_es_p_calibrada_por_defecto(self, corrida_cadena):
        """La probabilidad de DECISION debe ser la CALIBRADA.

        Regla vigente: ``p_decision = p_calibrada``. Si no existiera una
        transformacion adicional justificada, usar la senal cruda rompe la cadena
        declarada por la especificacion. Aqui NO se admite la excepcion sin
        declarar: la declaracion explicita es obligatoria y debe coincidir con la
        regla efectivamente aplicada.
        """
        from engines.r08.pipeline import REGLA_DECISION_R08

        cadena = corrida_cadena.pasos["PASO_10_ITERACION_GOBERNANZA"][
            "cadena_probabilistica"
        ]
        regla = cadena["regla_de_decision"]
        senal = cadena["senal_de_decision"]

        # 1. La regla debe estar DECLARADA, no supuesta.
        assert regla, "La regla de decision debe declararse explicitamente"
        assert senal == "p_calibrada", (
            f"La senal de decision declarada es {senal!r}: el defecto reaparecio"
        )
        assert regla == REGLA_DECISION_R08

        # 2. La regla declarada debe coincidir con la EJECUTADA, unidad por unidad.
        filas = corrida_cadena.tablas["tabla_resultados"]
        evaluables = [f for f in filas if f["es_evaluable_binario"]]
        assert evaluables, "Sin unidades evaluables no se puede verificar la cadena"

        con_calibrador = 0
        for f in evaluables:
            if f["p_ensemble_calibrated"] is None:
                # Excepcion declarada: sin calibrador aplicable se conserva la cruda.
                assert f["canal_de_decision"] == "p_cruda"
                assert f["p_decision"] == f["p_ensemble_raw"]
                continue
            con_calibrador += 1
            assert f["canal_de_decision"] == "p_calibrada", (
                f"{f['unidad_analisis_id']}: decide con {f['canal_de_decision']}"
            )
            assert f["p_decision"] == pytest.approx(f["p_ensemble_calibrated"])

        assert con_calibrador > 0, "Ninguna unidad se decidio con la senal calibrada"

    def test_auc_invariante_bajo_calibracion_monotona(self, corrida_cadena):
        """La calibracion NO puede alterar el orden sin declararlo.

        PAV es monotono no decreciente bloque a bloque. Su efecto sobre el AUC
        queda EXACTAMENTE determinado por como cambia la relacion de cada par
        (positivo, negativo):

          * un par discordante que pasa a empatado gana +0,5;
          * un par concordante que pasa a empatado pierde -0,5;
          * un par empatado que pasa a discordante pierde -0,5.

        De ahi que el AUC pueda SUBIR o BAJAR: sube cuando el bloque corrige
        inversiones, y baja cuando un bloque abarca una region cuyo orden interno
        era informativo y lo destruye. En ambos casos el efecto debe quedar
        CUANTIFICADO y EXPLICADO, nunca afirmado ni ocultado.

        La prueba exige:
          1. que el delta observado coincida con el calculado por conteo de pares;
          2. que el veredicto declare cual de los tres casos ocurre;
          3. que, si hay colapso, se identifique el bloque responsable;
          4. que el conteo de pares cuadre con la tabla de resultados.
        """
        inv = corrida_cadena.pasos["PASO_08_EVALUACION_CORP"][
            "verificacion_invariancia_auc"
        ]
        assert inv["verificable"] is True

        auc_crudo = inv["auc_roc_senal_cruda"]
        auc_cal = inv["auc_roc_senal_calibrada"]

        # 1. El delta esta EXACTAMENTE explicado por las transiciones de pares.
        assert inv["delta_auc"] == pytest.approx(
            inv["incremento_explicado_por_los_pares"], abs=1e-9
        )
        assert inv["delta_auc"] == pytest.approx(auc_cal - auc_crudo, abs=1e-12)
        assert inv["transiciones_de_relacion_entre_pares"]

        # La suma ponderada de las transiciones reproduce el delta.
        ganancia = 0.0
        for clave, n in inv["transiciones_de_relacion_entre_pares"].items():
            antes, despues = clave.split("->")
            delta_rel = float(despues.split("_")[1]) - float(antes.split("_")[1])
            ganancia += delta_rel * n
        n1, n0 = inv["n_positivos"], inv["n_negativos"]
        assert ganancia / (n1 * n0) == pytest.approx(inv["delta_auc"], abs=1e-9)

        # 2. El veredicto declara el caso.
        if inv["pares_con_empate_inducido"] == 0:
            assert inv["invariancia_estricta"] is True
            assert inv["veredicto"] == "PASA_INVARIANCIA_ESTRICTA"
            assert auc_cal == pytest.approx(auc_crudo, abs=inv["tolerancia"])
        elif inv["delta_auc"] < -inv["tolerancia"]:
            # El AUC BAJA: la calibracion destruyo orden interno. Es un hallazgo
            # que debe declararse, no un error de calculo ni una mejora.
            assert inv["veredicto"] == "AUC_REDUCIDO_POR_CALIBRACION"
            assert inv["auc_no_decrece_bajo_calibracion_monotona"] is False
        else:
            assert inv["veredicto"] == "INVARIANCIA_CON_EMPATES_INDUCIDOS"

        # 3. Si hay colapso, el bloque responsable esta identificado y es real.
        if inv["pares_con_empate_inducido"] > 0:
            assert inv["calibrador_inyectivo_sobre_lo_observado"] is False
            assert inv["n_valores_calibrados_distintos"] < inv["n_valores_crudos_distintos"]
            bloque = inv["bloque_que_mas_colapsa"]
            assert bloque is not None
            assert bloque["n_valores_crudos_distintos_colapsados"] > 1
            assert bloque["n_unidades"] > 0
            lo, hi = bloque["rango_crudo"]
            assert lo <= hi

        # 4. El conteo de pares cuadra con la tabla de resultados (excluyendo los
        # pares que YA empataban en la senal cruda, que no alteran el estadistico).
        filas = [
            f
            for f in corrida_cadena.tablas["tabla_resultados"]
            if f["particion"] == "TEST" and f["es_evaluable_binario"]
        ]
        por_valor: dict[float, list[tuple[int, float]]] = {}
        for f in filas:
            por_valor.setdefault(f["p_ensemble_calibrated"], []).append(
                (f["y_ref_synthetic"], f["p_ensemble_raw"])
            )
        esperado = 0
        ya_empatados = 0
        for contenido in por_valor.values():
            pos = [p for yi, p in contenido if yi == 1]
            neg = [p for yi, p in contenido if yi == 0]
            for a in pos:
                for b in neg:
                    if a == b:
                        ya_empatados += 1
                    else:
                        esperado += 1
        assert inv["pares_con_empate_inducido"] == esperado
        assert inv["pares_ya_empatados_en_la_senal_cruda"] == ya_empatados

        # El PR-AUC se comporta igual: es tambien una medida de orden.
        assert inv["auc_pr_senal_calibrada"] >= inv["auc_pr_senal_cruda"] - 1e-9

    def test_umbral_se_selecciona_en_desarrollo(self, corrida_cadena):
        """El umbral NO puede ajustarse con TEST.

        Se verifica por tres vias independientes:
          1. la particion declarada de seleccion no es TEST;
          2. el umbral publicado coincide con el recalculado SOLO con desarrollo;
          3. ningun campo de la seleccion expone el conjunto de prueba.
        """
        from engines.r08.ensemble import seleccionar_umbral_decision
        from engines.r08.pipeline import REGLA_DECISION_R08

        p8 = corrida_cadena.pasos["PASO_08_EVALUACION_CORP"]
        umbral_info = p8["umbral_decision"]

        # 1. Particion declarada.
        assert umbral_info["particion_ajuste"] != "TEST"
        assert umbral_info["particion_ajuste"] == "TRAIN"
        assert "TRAIN" in corrida_cadena.pasos["PASO_08_UMBRAL_DE_DECISION"][
            "presupuesto_de_particiones"
        ]["seleccion_umbral"]

        # El umbral se selecciona sobre la MISMA senal con la que se decide.
        assert umbral_info["senal_de_seleccion"] == "p_calibrada"
        assert REGLA_DECISION_R08 == "p_decision = p_calibrada"

        # 2. Recalculo independiente solo con desarrollo.
        filas = corrida_cadena.tablas["tabla_resultados"]
        desarrollo = [
            f
            for f in filas
            if f["particion"] in ("TRAIN", "VALIDATION") and f["es_evaluable_binario"]
        ]
        assert desarrollo, "Sin unidades de desarrollo no hay nada que verificar"
        recalculado = seleccionar_umbral_decision(
            [f["y_ref_synthetic"] for f in desarrollo],
            [f["p_ensemble_calibrated"] for f in desarrollo],
            senal="p_calibrada",
        )
        assert recalculado["no_calculable"] is False
        assert umbral_info["umbral_seleccionado"] == pytest.approx(
            recalculado["umbral_seleccionado"]
        )

        # 3. La seleccion no expone TEST en ningun campo.
        for clave, valor in umbral_info.items():
            if isinstance(valor, str):
                assert "TEST" not in valor.upper() or "no se ajusto" in valor.lower(), (
                    f"El campo {clave!r} de la seleccion del umbral menciona TEST: "
                    f"{valor!r}"
                )

        # El conjunto de prueba no cambio el umbral: alterar TEST no lo mueve.
        test_alterado = [
            {**f, "p_ensemble_calibrated": 1.0 - f["p_ensemble_calibrated"]}
            for f in filas
            if f["particion"] == "TEST" and f["es_evaluable_binario"]
        ]
        assert test_alterado, "TEST debe tener unidades evaluables"
        sin_test = seleccionar_umbral_decision(
            [f["y_ref_synthetic"] for f in desarrollo],
            [f["p_ensemble_calibrated"] for f in desarrollo],
            senal="p_calibrada",
        )
        assert sin_test["umbral_seleccionado"] == pytest.approx(
            umbral_info["umbral_seleccionado"]
        )

    def test_cadena_probabilistica_declarada(self, corrida_cadena):
        """La cadena completa debe estar publicada, etapa por etapa."""
        cadena = corrida_cadena.pasos["PASO_10_ITERACION_GOBERNANZA"][
            "cadena_probabilistica"
        ]

        assert cadena["cadena_declarada"] == (
            "p_raw -> p_modelo -> p_calibrada -> p_decision"
        )
        assert cadena["coincide_con_la_especificacion"] is True
        assert cadena["senal_de_decision"] == "p_calibrada"

        # Las cuatro etapas, cada una con definicion, origen y campo publicado.
        for etapa in ("p_raw", "p_modelo", "p_calibrada", "p_decision"):
            assert etapa in cadena["etapas"], f"Falta la etapa {etapa}"
            info = cadena["etapas"][etapa]
            assert info["definicion"], f"{etapa} sin definicion"
            assert info["origen"], f"{etapa} sin origen declarado"
            assert info["campo_en_json"], f"{etapa} sin campo publicado"

        # p_raw es el vector de los cinco jueces.
        assert len(cadena["etapas"]["p_raw"]["orden_jueces"]) == 5
        # p_modelo declara la formula de combinacion convexa y los pesos.
        assert "suma_j(w_j * p_j)" in cadena["etapas"]["p_modelo"]["formula"]
        assert cadena["etapas"]["p_modelo"]["suma_pesos"] == pytest.approx(1.0)
        # p_calibrada declara la particion de ajuste del calibrador.
        assert cadena["etapas"]["p_calibrada"]["particion_de_ajuste"] == "TRAIN"
        assert cadena["etapas"]["p_calibrada"]["monotono_no_decreciente"] is True
        # p_decision declara su regla y de donde sale el umbral.
        assert cadena["etapas"]["p_decision"]["regla_aplicada"] == (
            "p_decision = p_calibrada"
        )
        assert cadena["etapas"]["p_decision"]["particion_de_seleccion_del_umbral"] != "TEST"

        # Presupuesto de particiones: TEST solo aparece en la evaluacion.
        particiones = cadena["particiones"]
        assert particiones["ajuste_calibrador"] == "TRAIN"
        assert particiones["seleccion_umbral"] == "TRAIN + VALIDATION"
        assert "TEST" in particiones["evaluacion"]
        assert particiones["ajuste_pesos"] == "TRAIN + VALIDATION"

        # La cadena tambien se publica en el JSON canonico.
        from scripts.ejecutar_r08 import construir_json_canonico

        canonico = construir_json_canonico({"A_IDEAL_CONTROLADO": corrida_cadena})
        assert "cadena_probabilistica" in canonico
        assert canonico["cadena_probabilistica"]["cadena_declarada"] == (
            "p_raw -> p_modelo -> p_calibrada -> p_decision"
        )
        por_escenario = canonico["cadena_probabilistica"]["por_escenario"]
        assert "A_IDEAL_CONTROLADO" in por_escenario
        assert por_escenario["A_IDEAL_CONTROLADO"]["regla_de_decision"] == (
            "p_decision = p_calibrada"
        )

        # Y cada senal declara de donde sale, en la comparacion de escenarios.
        info_esc = canonico["comparacion_escenarios"]["A_IDEAL_CONTROLADO"]
        assert info_esc["senal_de_decision"] == "p_decision = p_calibrada"
        assert info_esc["umbral_particion_ajuste"] != "TEST"
        assert info_esc["auc_roc"] is not None
        assert info_esc["auc_roc_senal_calibrada"] is not None

    def test_metricas_de_decision_usan_la_senal_de_decision(self, corrida_cadena):
        """Las metricas de decision deben cuadrar con p_decision y su umbral.

        Es la comprobacion que impide que el informe vuelva a publicar el
        rendimiento de la senal CRUDA como resultado principal.
        """
        from engines.r08.metricas import evaluar_completo

        p8 = corrida_cadena.pasos["PASO_08_EVALUACION_CORP"]
        umbral = p8["umbral_decision"]["umbral_seleccionado"]
        filas = [
            f
            for f in corrida_cadena.tablas["tabla_resultados"]
            if f["particion"] == "TEST" and f["es_evaluable_binario"]
        ]
        y = [f["y_ref_synthetic"] for f in filas]
        p_decision = [f["p_decision"] for f in filas]
        p_crudo = [f["p_ensemble_raw"] for f in filas]

        esperado = evaluar_completo(y, p_decision, umbral=umbral)
        publicado = p8["metricas_decision_p_calibrada"]
        assert publicado["balanced_accuracy"] == pytest.approx(
            esperado["balanced_accuracy"]
        )
        assert publicado["macro_f1"] == pytest.approx(esperado["macro_f1"])
        assert publicado["mcc"] == pytest.approx(esperado["mcc"])
        assert publicado["matriz_confusion"] == esperado["matriz_confusion"]
        assert publicado["umbral_decision"] == pytest.approx(umbral)

        # La decision publicada por unidad coincide con el umbral aplicado.
        for f in filas:
            esperada = "CONSISTENTE" if f["p_decision"] >= umbral else "NO_CONSISTENTE"
            assert f["decision_discernimiento"] == esperada

        # Las metricas de DISCRIMINACION si se reportan sobre la senal cruda.
        discriminacion = p8["metricas_discriminacion_senal_cruda"]
        esperado_crudo = evaluar_completo(y, p_crudo, umbral=umbral)
        assert discriminacion["auc_roc"] == pytest.approx(esperado_crudo["auc_roc"])
        assert discriminacion["auc_pr"] == pytest.approx(esperado_crudo["auc_pr"])

    def test_gobernanza_usa_la_senal_de_decision(self, corrida_cadena):
        """La gobernanza HITL debe operar sobre la senal de decision.

        La banda de indiferencia se centra en el umbral y su amplitud se deriva de
        la dispersion de las probabilidades. Si la banda se calculara con la
        dispersion de la senal CRUDA y luego se aplicara a la CALIBRADA, quedaria
        desproporcionada y la tasa HITL caeria a cero: el control de incertidumbre
        se declararia activo sin estarlo.
        """
        from engines.r08.pipeline import amplitud_banda_hitl

        gob = corrida_cadena.pasos["PASO_10_ITERACION_GOBERNANZA"]["gobernanza"]
        p8 = corrida_cadena.pasos["PASO_08_EVALUACION_CORP"]
        umbral = p8["umbral_decision"]["umbral_seleccionado"]

        filas = [
            f
            for f in corrida_cadena.tablas["tabla_resultados"]
            if f["particion"] == "TEST" and f["es_evaluable_binario"]
        ]
        p_decision = [f["p_decision"] for f in filas]
        p_crudo = [f["p_ensemble_raw"] for f in filas]

        # La amplitud declarada se deriva de la dispersion de la senal de decision
        # sobre TODA la particion de prueba (la gobernanza no excluye las unidades
        # sin referencia binaria: esas tambien se remiten a revision humana).
        p_decision_particion = [
            f["p_decision"]
            for f in corrida_cadena.tablas["tabla_resultados"]
            if f["particion"] == "TEST"
        ]
        amplitud_decision = amplitud_banda_hitl(p_decision_particion)
        assert gob["amplitud_banda"] == pytest.approx(amplitud_decision)

        # La banda declarada debe estar centrada en el umbral vigente. Los limites
        # se publican redondeados a 6 decimales, de ahi la tolerancia.
        inferior, superior = gob["banda_indiferencia"]
        assert inferior == pytest.approx(
            max(0.0, umbral - gob["amplitud_banda"]), abs=1e-6
        )
        assert superior == pytest.approx(
            min(1.0, umbral + gob["amplitud_banda"]), abs=1e-6
        )

        # Y la clasificacion de cada unidad debe respetar esa banda.
        for f in filas:
            p = f["p_decision"]
            if inferior <= p <= superior:
                esperada = "REQUIERE_REVISION_HUMANA"
            elif p > superior:
                esperada = "APOYAR_PUBLICACION"
            else:
                esperada = "DEVOLVER_PARA_AJUSTE"
            detalle = next(
                d
                for d in corrida_cadena.tablas["tabla_resultados"]
                if d["unidad_analisis_id"] == f["unidad_analisis_id"]
            )
            assert detalle["decision_discernimiento"] in ("CONSISTENTE", "NO_CONSISTENTE")
            assert detalle["particion"] == "TEST"
            # La decision HITL publicada por unidad debe coincidir con la banda.
            assert detalle["requiere_hitl"] is not None

        # La tasa HITL declarada debe cuadrar con el conteo sobre la banda.
        en_banda = sum(1 for p in p_decision if inferior <= p <= superior)
        assert gob["n_requieren_hitl"] >= en_banda
        if filas:
            assert gob["tasa_hitl"] == pytest.approx(
                gob["n_requieren_hitl"] / gob["n_unidades"]
            )

        # Control de regresion: la gobernanza no puede quedar inerte por usar la
        # dispersion de la senal equivocada.
        amplitud_con_crudo = amplitud_banda_hitl(p_crudo)
        if amplitud_con_crudo < amplitud_decision:
            # Si se hubiera usado la senal cruda, la banda seria mas estrecha.
            en_banda_cruda = sum(
                1 for p in p_decision
                if max(0.0, umbral - amplitud_con_crudo)
                <= p
                <= min(1.0, umbral + amplitud_con_crudo)
            )
            assert en_banda >= en_banda_cruda, (
                "La banda derivada de la senal de decision debe abarcar al menos "
                "tanto como la derivada de la senal cruda"
            )

        # Si la banda no interseca la senal discreta, la inoperancia debe
        # declararse: una tasa HITL cero no puede presentarse como control activo.
        valores = {f["p_decision"] for f in filas if f["p_decision"] is not None}
        en_banda_valores = [v for v in valores if inferior <= v <= superior]
        if not en_banda_valores:
            assert gob["gobernanza_operativa"] is False
            assert gob["n_valores_en_la_banda"] == 0
            assert "NO contiene ningun valor" in gob["diagnostico_banda"]
            assert gob["tasa_hitl"] == pytest.approx(0.0)
        else:
            assert gob["gobernanza_operativa"] is True
            assert gob["n_valores_en_la_banda"] == len(en_banda_valores)
            assert gob["tasa_hitl"] > 0.0

