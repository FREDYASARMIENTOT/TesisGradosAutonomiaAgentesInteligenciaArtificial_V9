"""Pruebas del protocolo, el benchmark y la gobernanza de R07.

Cubren las garantías que hacen defendible la evaluación: protección del ciego,
no fuga por permutación, viabilidad estadística y abstención ante evidencia
insuficiente.

Se evita deliberadamente el uso de `tmp_path`: el sandbox de ejecución puede
denegar la escritura en el directorio temporal, y una prueba que no puede
ejecutar su aserción no cuenta como superada.
"""

from __future__ import annotations

import pytest

from engines.r07.benchmark import (
    NIVELES_RUIDO,
    TOLERANCIA_PERMUTACION,
    especificacion,
    generar_benchmark,
    permutar_etiquetas,
)
from engines.r07.gobernanza import (
    REC_ABSTENER,
    REC_APOYAR,
    REC_REVISAR,
    recomendar,
    resumir_gobernanza,
    verificar_sin_autoridad_institucional,
)
from engines.r07.protocolo import (
    ActaCiego,
    evaluar_viabilidad,
    particionar_estratificado,
)


# ---------------------------------------------------------------------------
# Protección del conjunto ciego
# ---------------------------------------------------------------------------


class TestActaCiego:
    """El ciego se consume una sola vez. Un segundo intento debe fallar."""

    def test_el_acta_empieza_sin_consumir(self):
        a = ActaCiego()
        assert a.consumido is False
        assert a.n_evaluaciones == 0

    def test_el_primer_consumo_se_registra(self):
        a = ActaCiego()
        a.registrar_consumo(motivo="evaluacion final", hash_modelo="abc")
        assert a.consumido is True
        assert a.n_evaluaciones == 1
        assert a.hash_modelo_evaluado == "abc"
        assert a.huella

    def test_el_segundo_consumo_falla(self):
        """R06 consumió TEST; aquí un segundo uso es imposible por construcción."""
        a = ActaCiego()
        a.registrar_consumo(motivo="primera")
        with pytest.raises(RuntimeError, match="ya fue consumido"):
            a.registrar_consumo(motivo="segunda")

    def test_la_huella_es_estable_para_el_mismo_consumo(self):
        a1, a2 = ActaCiego(), ActaCiego()
        a1.registrar_consumo(motivo="m", hash_modelo="h")
        a2.registrar_consumo(motivo="m", hash_modelo="h")
        assert a1.huella == a2.huella


# ---------------------------------------------------------------------------
# Benchmark sintético
# ---------------------------------------------------------------------------


class TestBenchmark:
    """La etiqueta procede del generador y no hay fuga."""

    def test_los_niveles_de_ruido_son_los_declarados(self):
        assert NIVELES_RUIDO == (0.05, 0.15, 0.30)

    def test_un_ruido_no_declarado_falla(self):
        with pytest.raises(ValueError, match="ruido no declarado"):
            especificacion(ruido=0.10)

    def test_la_prevalencia_es_equilibrada(self):
        ds = generar_benchmark(n_muestras=400, ruido=0.05)
        assert abs(float(ds.y.mean()) - 0.5) < 0.08

    def test_las_caracteristicas_tienen_varianza_real(self):
        ds = generar_benchmark(n_muestras=400, ruido=0.05)
        for j in range(ds.X.shape[1]):
            assert float(ds.X[:, j].std()) > 0.1

    def test_la_etiqueta_no_depende_de_predicciones(self):
        """El mismo dataset se regenera idéntico: no hay fuente externa."""
        a = generar_benchmark(n_muestras=200, ruido=0.05, semilla=7)
        b = generar_benchmark(n_muestras=200, ruido=0.05, semilla=7)
        assert a.hash_dataset == b.hash_dataset

    def test_el_dataset_declara_su_etiqueta_de_escenario(self):
        ds = generar_benchmark(n_muestras=100, ruido=0.05)
        assert ds.etiqueta_escenario == "SIMULACION_SINTETICA_CONTROLADA"
        assert "NO es" in ds.como_diccionario()["advertencia"]

    def test_el_ruido_es_monotono(self):
        """Más ruido no debería producir una separación mayor."""
        from sklearn.linear_model import LogisticRegression
        from sklearn.model_selection import StratifiedKFold, cross_val_predict

        from engines.r07.benchmark import _auc

        aucs = []
        for ruido in (0.05, 0.30):
            ds = generar_benchmark(n_muestras=400, ruido=ruido, semilla=11)
            cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=11)
            p = cross_val_predict(
                LogisticRegression(max_iter=1000), ds.X, ds.y, cv=cv,
                method="predict_proba",
            )[:, 1]
            aucs.append(_auc(ds.y, p))
        assert aucs[0] > aucs[1]

    def test_la_permutacion_cae_al_azar(self):
        """Sin fuga, el AUC con etiquetas permutadas debe ser ~0,5."""
        ds = generar_benchmark(n_muestras=300, ruido=0.05, semilla=3)
        r = permutar_etiquetas(ds, n_permutaciones=20, semilla=5)
        assert r["veredicto"] == "PASA"
        assert abs(r["auc_medio"] - 0.5) <= TOLERANCIA_PERMUTACION

    def test_la_permutacion_mide_fuera_de_muestra(self):
        """Regresión: medir en muestra daba un falso positivo de fuga."""
        ds = generar_benchmark(n_muestras=300, ruido=0.05, semilla=3)
        r = permutar_etiquetas(ds, n_permutaciones=10, semilla=5)
        # Un AUC en muestra sería ~0,56 y dispararía FUGA_CONFIRMADA.
        assert r["auc_medio"] < 0.54


# ---------------------------------------------------------------------------
# Viabilidad estadística
# ---------------------------------------------------------------------------


class TestViabilidad:
    """Una referencia degenerada debe declararse no estimable."""

    def test_una_sola_clase_no_es_estimable(self):
        r = evaluar_viabilidad([1] * 100)
        assert r["evaluacion_estimable"] is False
        assert any("0 negativos" in p for p in r["problemas"])

    def test_una_prevalencia_extrema_advierte(self):
        r = evaluar_viabilidad([1] * 87 + [0] * 13, n_objetivo=100)
        assert r["n_negativos"] == 13
        assert r["ancho_ic95_auc_aprox"] > 0.30

    def test_un_balance_adecuado_es_estimable(self):
        r = evaluar_viabilidad([1] * 58 + [0] * 42)
        assert r["evaluacion_estimable"] is True
        assert r["problemas"] == []

    def test_declara_la_particion_propuesta(self):
        r = evaluar_viabilidad([1] * 60 + [0] * 40)
        assert r["particion_propuesta"]["TRAIN"] == 60
        assert r["particion_propuesta"]["TEST"] == 20


# ---------------------------------------------------------------------------
# Particiones
# ---------------------------------------------------------------------------


class TestParticiones:
    """La separación es por unidad y no hay fuga entre particiones."""

    def test_no_hay_solapamiento(self):
        unidades = [f"u{i}" for i in range(100)]
        etiquetas = [1] * 55 + [0] * 45
        r = particionar_estratificado(unidades, etiquetas, semilla=1)
        assert r["sin_fuga_entre_particiones"] is True
        assert r["solapamientos"] == {}

    def test_la_union_cubre_todas_las_unidades(self):
        unidades = [f"u{i}" for i in range(60)]
        etiquetas = [1] * 30 + [0] * 30
        r = particionar_estratificado(unidades, etiquetas, semilla=2)
        vistas = set()
        for b in r["particiones"].values():
            vistas.update(b["unidades"])
        assert vistas == set(unidades)

    def test_es_reproducible(self):
        unidades = [f"u{i}" for i in range(50)]
        etiquetas = [1] * 25 + [0] * 25
        a = particionar_estratificado(unidades, etiquetas, semilla=9)
        b = particionar_estratificado(unidades, etiquetas, semilla=9)
        assert a["huella"] == b["huella"]

    def test_estratifica_la_prevalencia(self):
        unidades = [f"u{i}" for i in range(100)]
        etiquetas = [1] * 60 + [0] * 40
        r = particionar_estratificado(unidades, etiquetas, semilla=4)
        for b in r["particiones"].values():
            assert abs(b["prevalencia"] - 0.6) < 0.2


# ---------------------------------------------------------------------------
# Gobernanza HITL
# ---------------------------------------------------------------------------


class TestGobernanza:
    """El algoritmo se abstiene y escala; no adquiere autoridad."""

    def test_sin_evidencia_se_abstiene(self):
        r = recomendar("u", probabilidad=None, incertidumbre=1.0, evidencia_evaluable=False)
        assert r.estado == REC_ABSTENER
        assert r.requiere_humano is True

    def test_incertidumbre_alta_escala(self):
        r = recomendar("u", probabilidad=0.95, incertidumbre=0.9)
        assert r.estado == REC_REVISAR
        assert r.requiere_humano is True

    def test_contradiccion_escala_aunque_la_probabilidad_sea_alta(self):
        r = recomendar("u", probabilidad=0.99, incertidumbre=0.1, contradicciones=("X",))
        assert r.estado == REC_REVISAR

    def test_banda_de_indiferencia_se_revisa(self):
        r = recomendar("u", probabilidad=0.50, incertidumbre=0.1)
        assert r.estado == REC_REVISAR

    def test_probabilidad_alta_con_evidencia_suficiente_apoya(self):
        r = recomendar("u", probabilidad=0.95, incertidumbre=0.1)
        assert r.estado == REC_APOYAR
        assert r.requiere_humano is False

    def test_ninguna_recomendacion_otorga_autoridad_institucional(self):
        recs = [
            recomendar("a", probabilidad=0.9, incertidumbre=0.1),
            recomendar("b", probabilidad=0.1, incertidumbre=0.1),
        ]
        assert verificar_sin_autoridad_institucional(recs)["veredicto"] == "PASA"
        assert all(r.autoridad_institucional is False for r in recs)

    def test_el_resumen_mide_la_tasa_de_escalamiento(self):
        recs = [
            recomendar("a", probabilidad=0.95, incertidumbre=0.1),
            recomendar("b", probabilidad=None, incertidumbre=1.0, evidencia_evaluable=False),
        ]
        r = resumir_gobernanza(recs)
        assert r["tasa_escalamiento"] == 0.5
        assert r["autoridad_institucional_otorgada"] is False


# ---------------------------------------------------------------------------
# Evaluación: métricas no aplicables
# ---------------------------------------------------------------------------


class TestMetricasNoAplicables:
    """Una métrica no calculable se explica; nunca se sustituye por cero."""

    def test_auc_con_una_sola_clase_es_none(self):
        from engines.r07.evaluacion import auc_mann_whitney

        assert auc_mann_whitney([1, 1, 1], [0.1, 0.2, 0.3]) is None

    def test_pr_auc_publica_su_tasa_base(self):
        from engines.r07.evaluacion import pr_auc

        r = pr_auc([1, 1, 0, 0], [0.9, 0.8, 0.2, 0.1])
        assert r["tasa_base"] == 0.5
        assert "mejora_sobre_tasa_base" in r

    def test_la_evaluacion_separa_discriminacion_de_calibracion(self):
        from engines.r07.evaluacion import evaluar_binario

        r = evaluar_binario([1, 1, 0, 0], [0.9, 0.7, 0.3, 0.1])
        assert "discriminacion" in r
        assert "calibracion" in r
        assert "auc_roc" in r["discriminacion"]
        assert "brier" in r["calibracion"]

    def test_publica_la_linea_base_constante(self):
        from engines.r07.evaluacion import evaluar_binario

        r = evaluar_binario([1, 1, 0, 0], [0.9, 0.7, 0.3, 0.1])
        assert r["calibracion"]["brier_linea_base_constante"] is not None
        assert r["calibracion"]["log_loss_linea_base_constante"] is not None

    def test_el_ece_publica_el_detalle_por_bloque(self):
        from engines.r07.evaluacion import evaluar_binario

        r = evaluar_binario([1, 0] * 10, [0.9] * 10 + [0.1] * 10)
        assert len(r["calibracion"]["detalle_ece"]) == 10
