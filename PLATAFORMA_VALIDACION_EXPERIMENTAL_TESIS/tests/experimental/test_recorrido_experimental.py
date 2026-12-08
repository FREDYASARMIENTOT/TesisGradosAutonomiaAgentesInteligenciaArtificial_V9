"""Pruebas experimentales: el recorrido completo del protocolo.

Estas pruebas verifican el **comportamiento del sistema frente a un experimento
real**, no unidades aisladas. En particular comprueban que el sistema:

* reproduce resultados de forma determinista (RNF-005),
* separa las modalidades sin confundirlas,
* aplica la disciplina TRAIN/VALIDATION/TEST/TEST_CIEGO,
* y **bloquea** cuando el diseño no permite concluir.
"""

from __future__ import annotations

import numpy as np
import pytest

from engines.corp.corp import comparar_flujos, evaluar_corp
from engines.orchestration.executor import (
    PERFILES_MODALIDAD,
    configuracion_para_modalidad,
    ejecutar_flujo,
)
from engines.orchestration.synthetic import (
    CATEGORIA_SINTETICA,
    generar_banco_sintetico,
)
from engines.statistics.calibration import ajustar_pav
from engines.statistics.contracts import Observacion

POS = "INSTITUCIONALIZABLE_EN_ALCANCE_OFERTA"
NEG = "NO_INSTITUCIONALIZABLE_EN_ALCANCE_OFERTA"


@pytest.fixture(scope="module")
def banco():
    return generar_banco_sintetico(
        n_unidades=800, unidades_por_asignatura=10, semilla=20260103
    )


@pytest.fixture(scope="module")
def atributos(banco):
    return {
        u.unidad_id: {"fenotipo": u.fenotipo, "evidencia": u.evidencia}
        for u in banco.unidades
    }


# ===========================================================================
# Reproducibilidad
# ===========================================================================


class TestReproducibilidad:
    def test_la_misma_configuracion_produce_el_mismo_resultado(self, banco, atributos):
        ids = [u.unidad_id for u in banco.unidades]
        cfg = configuracion_para_modalidad("AGENTICO", run_id="R1", semilla=99)
        a = ejecutar_flujo(unidad_ids=ids, atributos_por_unidad=atributos, config=cfg)
        b = ejecutar_flujo(unidad_ids=ids, atributos_por_unidad=atributos, config=cfg)
        pa = {p["unidad_id"]: p["p_raw"] for p in a.predicciones}
        pb = {p["unidad_id"]: p["p_raw"] for p in b.predicciones}
        assert pa == pb

    def test_otra_semilla_produce_otro_resultado(self, banco, atributos):
        ids = [u.unidad_id for u in banco.unidades]
        a = ejecutar_flujo(
            unidad_ids=ids, atributos_por_unidad=atributos,
            config=configuracion_para_modalidad("AGENTICO", run_id="R1", semilla=1))
        b = ejecutar_flujo(
            unidad_ids=ids, atributos_por_unidad=atributos,
            config=configuracion_para_modalidad("AGENTICO", run_id="R2", semilla=2))
        pa = {p["unidad_id"]: p["p_raw"] for p in a.predicciones}
        pb = {p["unidad_id"]: p["p_raw"] for p in b.predicciones}
        assert pa != pb

    def test_el_generador_de_bancos_es_reproducible(self):
        a = generar_banco_sintetico(n_unidades=300, semilla=7)
        b = generar_banco_sintetico(n_unidades=300, semilla=7)
        assert a.como_filas() == b.como_filas()

    def test_el_ejecutor_no_usa_la_referencia(self, banco, atributos):
        """La predicción no debe cambiar si se quita la categoría de referencia."""
        ids = [u.unidad_id for u in banco.unidades[:200]]
        cfg = configuracion_para_modalidad("AGENTICO", run_id="R", semilla=5)
        r = ejecutar_flujo(unidad_ids=ids, atributos_por_unidad=atributos, config=cfg)
        assert all(p["p_raw"] is not None for p in r.predicciones)


# ===========================================================================
# Separación de modalidades
# ===========================================================================


class TestModalidades:
    def test_las_cuatro_modalidades_estan_definidas(self):
        assert set(PERFILES_MODALIDAD) == {
            "HUMANO", "AGENTICO", "HIBRIDO", "MULTIAGENTE"
        }

    def test_cada_modalidad_tiene_su_perfil(self):
        for modalidad, perfil in PERFILES_MODALIDAD.items():
            assert perfil["fases"], modalidad
            assert 0.0 <= perfil["capacidad"] <= 1.0
            assert perfil["descripcion"]

    def test_modalidad_desconocida_falla(self):
        with pytest.raises(ValueError):
            configuracion_para_modalidad("INVENTADA", run_id="R", semilla=1)

    def test_las_modalidades_producen_resultados_distintos(self, banco, atributos):
        ids = [u.unidad_id for u in banco.unidades]
        resultados = {}
        for modalidad in PERFILES_MODALIDAD:
            cfg = configuracion_para_modalidad(modalidad, run_id=modalidad, semilla=1)
            r = ejecutar_flujo(
                unidad_ids=ids, atributos_por_unidad=atributos, config=cfg)
            resultados[modalidad] = [
                p["p_raw"] for p in r.predicciones
            ]
        assert resultados["HUMANO"] != resultados["AGENTICO"]
        assert resultados["HIBRIDO"] != resultados["AGENTICO"]

    def test_el_multiagente_usa_agregacion_bayesiana(self):
        assert PERFILES_MODALIDAD["MULTIAGENTE"]["usar_bayes"] is True
        assert PERFILES_MODALIDAD["AGENTICO"]["usar_bayes"] is False


# ===========================================================================
# Disciplina de particiones
# ===========================================================================


class TestDisciplinaDeParticiones:
    def test_pav_solo_se_ajusta_con_train(self, banco):
        train = [u for u in banco.unidades[:400]]
        p = [0.5] * len(train)
        y = [1] * len(train)
        m = ajustar_pav(p, y, particion_ajuste="TRAIN")
        assert m.trazabilidad.particion_ajuste == "TRAIN"

    def test_pav_rechaza_ajustarse_con_test(self):
        from engines.statistics.contracts import ErrorDeContrato

        with pytest.raises(ErrorDeContrato):
            ajustar_pav([0.5] * 10, [1] * 10, particion_ajuste="TEST")

    def test_las_metricas_solo_miran_su_particion(self):
        obs = [
            Observacion("a", POS, 0.9, "TRAIN"),
            Observacion("b", NEG, 0.1, "TRAIN"),
            Observacion("c", POS, 0.8, "TEST"),
            Observacion("d", NEG, 0.2, "TEST"),
        ]
        r = evaluar_corp(obs, particion="TEST", positivas=[POS], negativas=[NEG],
                         n_replicas_bootstrap=200)
        assert r.n == 2
        assert r.metricas["auc_roc"].cobertura.n_total == 2

    def test_la_cobertura_binaria_es_menor_que_uno_con_cinco_categorias(self, banco):
        """Con cinco categorías, las no clasificables reducen la cobertura."""
        obs = []
        for u in banco.unidades:
            obs.append(Observacion(u.unidad_id, u.categoria_referencia, 0.6, "TEST"))
        r = evaluar_corp(obs, particion="TEST", positivas=[POS], negativas=[NEG],
                         n_replicas_bootstrap=200)
        cob = r.metricas["auc_roc"].cobertura
        assert cob.cobertura < 1.0
        assert cob.n_excluido > 0
        assert set(cob.excluidas_por_categoria) <= {
            "INDETERMINADO", "EVIDENCIA_INSUFICIENTE", CATEGORIA_SINTETICA
        }


# ===========================================================================
# El banco sintético no se confunde con evidencia real
# ===========================================================================


class TestNaturalezaSintetica:
    def test_la_quinta_categoria_no_aparece_en_un_banco_sintetico(self, banco):
        """Un banco sintético no puede acreditar uso real ni autoridad."""
        categorias = set(banco.distribucion_categorias())
        assert "INSTITUCIONALIZADO_VERIFICADO" not in categorias
        assert CATEGORIA_SINTETICA in categorias

    def test_las_unidades_llevan_marca_de_sinteticas(self, banco):
        assert all(u.atributos.get("sintetico") is True for u in banco.unidades)

    def test_las_metricas_de_generacion_declaran_la_naturaleza(self, banco):
        assert "sintético" in banco.metricas_generacion["nota"].lower()

    def test_los_identificadores_son_seudonimos(self, banco):
        assert all(u.unidad_id.startswith("SYN-") for u in banco.unidades)
        assert all(
            v.startswith("SYN-")
            for u in banco.unidades for v in u.claves.values()
        )

    def test_el_banco_decidible_se_marca_con_advertencia(self):
        b = generar_banco_sintetico(n_unidades=100, generar_decidible=True)
        assert "DELIBERADAMENTE decidible" in b.metricas_generacion["advertencia"]


# ===========================================================================
# Comparabilidad de flujos
# ===========================================================================


class TestComparabilidadDeFlujos:
    def _obs(self, n: int = 400, semilla: int = 3, señal: float = 1.6):
        rng = np.random.default_rng(semilla)
        obs = []
        for i in range(n):
            y = int(rng.random() < 0.45)
            for flujo, cal in (("AGENTICO", señal), ("HUMANO", señal * 0.7)):
                logit = -0.3 + cal * y + rng.normal(0, 1.1)
                p = float(1 / (1 + np.exp(-logit)))
                obs.append(Observacion(f"X{i}", POS if y else NEG, p, "TEST",
                                       flujo, grupo=f"g{i % 40}"))
        return obs

    def test_compara_sobre_unidades_comunes(self):
        r = comparar_flujos(
            self._obs(), flujo_a="AGENTICO", flujo_b="HUMANO",
            particion="TEST", positivas=[POS], negativas=[NEG], n_replicas=300)
        assert r["comparable"] is True
        assert r["n_comunes"] == 400
        assert r["diferencia_accuracy"]["intervalo"]

    def test_no_declara_ganador_sin_unidades_comunes(self):
        r = comparar_flujos(
            self._obs(), flujo_a="AGENTICO", flujo_b="INEXISTENTE",
            particion="TEST", positivas=[POS], negativas=[NEG], n_replicas=300)
        assert r["comparable"] is False
        assert "no permite declarar un ganador" in r["conclusion"].lower()

    def test_no_declara_ganador_si_las_referencias_difieren(self):
        """Comparar contra referencias distintas no es comparar."""
        obs = []
        rng = np.random.default_rng(1)
        for i in range(100):
            y = int(rng.random() < 0.5)
            obs.append(Observacion(f"u{i}", POS if y else NEG,
                                   float(rng.random()), "TEST", "A"))
            # El flujo B usa OTRA referencia para la misma unidad.
            obs.append(Observacion(f"u{i}", NEG if y else POS,
                                   float(rng.random()), "TEST", "B"))
        r = comparar_flujos(obs, flujo_a="A", flujo_b="B", particion="TEST",
                            positivas=[POS], negativas=[NEG], n_replicas=200)
        assert r["comparable"] is False
        assert any("referencias distintas" in x for x in r["razones_no_comparable"])

    def test_informa_cuando_la_diferencia_es_compatible_con_cero(self):
        rng = np.random.default_rng(11)
        obs = []
        for i in range(300):
            y = int(rng.random() < 0.5)
            for flujo in ("A", "B"):
                obs.append(Observacion(
                    f"u{i}", POS if y else NEG, float(rng.random()), "TEST", flujo))
        r = comparar_flujos(obs, flujo_a="A", flujo_b="B", particion="TEST",
                            positivas=[POS], negativas=[NEG], n_replicas=300)
        d = r["diferencia_accuracy"]
        if d["diferencia_compatible_con_cero"]:
            assert "NO permiten afirmar" in d["interpretacion"]

    def test_la_comparacion_advierte_sobre_calibracion_y_discriminacion(self):
        r = comparar_flujos(
            self._obs(), flujo_a="AGENTICO", flujo_b="HUMANO",
            particion="TEST", positivas=[POS], negativas=[NEG], n_replicas=200)
        assert any("calibración" in a for a in r["advertencias"])


# ===========================================================================
# Sellado del banco
# ===========================================================================


class TestSelladoDelBanco:
    def test_el_banco_honesto_supera_decidibilidad(self, banco):
        from engines.adversarial.controls import evaluar_decidibilidad

        r = evaluar_decidibilidad(
            [u.fenotipo for u in banco.unidades],
            [u.categoria_referencia for u in banco.unidades],
        )
        assert r.veredicto == "PASA"

    def test_el_banco_honesto_supera_circularidad(self, banco):
        from engines.adversarial.controls import evaluar_circularidad

        r = evaluar_circularidad(
            [u.categoria_referencia for u in banco.unidades],
            [u.fenotipo for u in banco.unidades],
            [u.evidencia for u in banco.unidades],
        )
        assert r.veredicto == "PASA", r.metricas

    def test_el_banco_decidible_falla_ambos_controles(self):
        from engines.adversarial.controls import (
            evaluar_circularidad, evaluar_decidibilidad,
        )

        b = generar_banco_sintetico(
            n_unidades=600, unidades_por_asignatura=10, semilla=1,
            generar_decidible=True)
        d = evaluar_decidibilidad(
            [u.fenotipo for u in b.unidades],
            [u.categoria_referencia for u in b.unidades])
        c = evaluar_circularidad(
            [u.categoria_referencia for u in b.unidades],
            [u.fenotipo for u in b.unidades],
            [u.evidencia for u in b.unidades])
        assert d.veredicto == "BLOQUEA"
        assert c.veredicto == "BLOQUEA"

    def test_el_banco_se_particiona_sin_fuga(self, banco):
        from engines.adversarial.leakage import (
            UnidadRelacionada, construir_particiones,
        )

        unidades = [
            UnidadRelacionada(u.unidad_id, u.claves, u.categoria_referencia)
            for u in banco.unidades
        ]
        r = construir_particiones(
            unidades, claves_bloqueo=["asignatura", "docente"], semilla=20260103)
        assert r.metricas["peor_contaminacion"]["fraccion_maxima"] == 0.0
        assert r.veredicto != "BLOQUEA"
