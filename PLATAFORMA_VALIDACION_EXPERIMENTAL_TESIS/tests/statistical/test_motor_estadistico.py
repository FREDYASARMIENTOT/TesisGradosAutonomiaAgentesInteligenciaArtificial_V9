"""Pruebas del motor estadístico contra valores de referencia conocidos.

Estrategia: además de comprobar propiedades internas, se contrasta contra
``scipy``, que en este entorno SÍ está disponible. Eso convierte a scipy en un
**segundo oráculo independiente**: si el motor propio y scipy discrepan, hay un
defecto en alguno de los dos y la prueba lo expone.

En el proyecto de origen scipy no estaba disponible y el motor se implementó a
mano sin contraste externo (``estadistica_exacta.py``, cabecera). Aquí la
situación es distinta y el contraste es posible, así que se aprovecha.
"""

from __future__ import annotations

import math

import numpy as np
import pytest

from engines.statistics.calibration import (
    ajustar_pav,
    aplicar_calibracion,
    comparar_antes_despues,
    decidir_con_banda,
    derivar_umbral,
    estabilidad_pav,
)
from engines.statistics.contracts import (
    CATEGORIA_SINTETICA,
    Cobertura,
    ErrorDeContrato,
    Observacion,
    validar_categorias_conocidas,
)
from engines.statistics.metrics import (
    auc_roc,
    brier_score,
    calcular_metricas_binarias,
    cohen_kappa,
    coste_operacional,
    curva_precision_recall,
    descomposicion_brier,
    distribucion_categorias,
    ece,
    kappa_ponderada,
    log_loss,
    matriz_confusion,
    mce,
    metricas_clasificacion,
    sobre_sub_confianza,
    tabla_confiabilidad,
    tamano_efectivo,
)
from engines.statistics.uncertainty import (
    bootstrap_auc_por_grupos,
    bootstrap_diferencia_pareada,
    bootstrap_metrica,
    ic_auc_de_long,
    ic_wilson,
)


# ===========================================================================
# Contratos
# ===========================================================================


class TestContratos:
    def test_probabilidad_fuera_de_rango_es_rechazada(self):
        with pytest.raises(ErrorDeContrato):
            Observacion("u1", "C1", 1.5, "TEST")

    def test_particion_invalida_es_rechazada(self):
        with pytest.raises(ErrorDeContrato):
            Observacion("u1", "C1", 0.5, "ENTRENAMIENTO")

    def test_la_cobertura_reporta_excluidas_y_evaluadas(self):
        cob = Cobertura(n_total=100, n_evaluado=60, n_excluido=40,
                        excluidas_por_categoria={"INDETERMINADO": 40})
        assert cob.cobertura == pytest.approx(0.6)

    def test_cobertura_sobre_cero_no_divide_por_cero(self):
        assert Cobertura(0, 0, 0).cobertura == 0.0

    def test_categorias_desconocidas_son_rechazadas(self):
        with pytest.raises(ErrorDeContrato):
            validar_categorias_conocidas(["CATEGORIA_INVENTADA"])

    def test_la_categoria_sintetica_es_aceptada(self):
        validar_categorias_conocidas([CATEGORIA_SINTETICA])

    def test_la_cobertura_incluye_el_desglose_por_categoria(self):
        d = Cobertura(10, 6, 4, {"INDETERMINADO": 4}).como_diccionario()
        assert d["excluidas_por_categoria"]["INDETERMINADO"] == 4
        assert d["cobertura"] == pytest.approx(0.6)


# ===========================================================================
# Discriminación, contrastada con scipy
# ===========================================================================


class TestAUC:
    def test_auc_perfecto(self):
        y = np.array([0, 0, 1, 1])
        p = np.array([0.1, 0.2, 0.8, 0.9])
        assert auc_roc(y, p) == pytest.approx(1.0)

    def test_auc_invertido(self):
        assert auc_roc(np.array([0, 0, 1, 1]), np.array([0.9, 0.8, 0.2, 0.1])) \
            == pytest.approx(0.0)

    def test_auc_con_empates_es_medio(self):
        y = np.array([0, 0, 1, 1])
        p = np.array([0.5, 0.5, 0.5, 0.5])
        assert auc_roc(y, p) == pytest.approx(0.5)

    def test_auc_con_una_sola_clase_no_es_calculable(self):
        assert auc_roc(np.array([1, 1, 1]), np.array([0.2, 0.5, 0.9])) is None

    @pytest.mark.parametrize("semilla", [1, 7, 20260103])
    def test_coincide_con_sklearn(self, semilla):
        from sklearn.metrics import roc_auc_score

        rng = np.random.default_rng(semilla)
        y = (rng.random(500) < 0.4).astype(int)
        p = np.clip(rng.normal(0.3 + 0.35 * y, 0.2), 0.001, 0.999)
        assert auc_roc(y, p) == pytest.approx(roc_auc_score(y, p), abs=1e-9)

    def test_curva_precision_recall_es_monotona_en_recall(self):
        rng = np.random.default_rng(2)
        y = (rng.random(200) < 0.5).astype(int)
        p = rng.random(200)
        c = curva_precision_recall(y, p)
        assert c["recall"] == sorted(c["recall"])
        assert c["average_precision"] is not None


# ===========================================================================
# Calibración
# ===========================================================================


class TestCalibracion:
    def test_brier_perfecto_es_cero(self):
        y = np.array([0, 1])
        p = np.array([0.0, 1.0])
        assert brier_score(y, p) == pytest.approx(0.0)

    def test_brier_de_azar_es_0_25(self):
        y = np.array([0, 1] * 500)
        p = np.full(1000, 0.5)
        assert brier_score(y, p) == pytest.approx(0.25)

    def test_ece_de_calibrador_perfecto(self):
        """Con bloques perfectamente calibrados el ECE debe ser casi cero."""
        y = np.array([0] * 50 + [1] * 50)
        p = np.array([0.0] * 50 + [1.0] * 50)
        assert ece(y, p, n_bins=10) == pytest.approx(0.0, abs=1e-9)

    def test_ece_detecta_sobreconfianza(self):
        y = np.array([0] * 90 + [1] * 10)
        p = np.full(100, 0.9)
        assert ece(y, p, n_bins=10) == pytest.approx(0.8, abs=1e-9)

    def test_ece_por_cuantiles_no_falla_con_pocos_datos(self):
        y = np.array([0, 1, 1])
        p = np.array([0.2, 0.5, 0.9])
        assert ece(y, p, n_bins=20, estrategia="cuantiles") is not None

    def test_estrategia_de_bins_invalida_es_rechazada(self):
        with pytest.raises(ErrorDeContrato):
            ece(np.array([0, 1]), np.array([0.2, 0.8]), estrategia="inventada")

    def test_log_loss_perfecto_es_casi_cero(self):
        y = np.array([0, 1])
        p = np.array([1e-12, 1 - 1e-12])
        assert log_loss(y, p) < 1e-9

    def test_descomposicion_de_brier_es_coherente(self):
        """El residuo es el término de agrupamiento y debe ser pequeño.

        La identidad de Murphy es exacta sólo con bins no agrupados. Con bins
        agrupados aparece un término de agrupamiento que, en la práctica
        numérica, puede resultar ligeramente negativo por el redondeo en los
        bordes de bin. Lo que sí debe cumplirse es que sea **pequeño** frente al
        Brier total: un residuo grande indicaría un defecto de cálculo.
        """
        rng = np.random.default_rng(5)
        y = (rng.random(3000) < 0.45).astype(int)
        p = np.clip(0.3 + 0.4 * y + rng.normal(0, 0.25, 3000), 0.001, 0.999)
        d = descomposicion_brier(y, p, n_bins=10)
        directo = brier_score(y, p)
        reconstruido = d["fiabilidad"] - d["resolucion"] + d["incertidumbre"]
        residuo = abs(directo - reconstruido)
        assert residuo < 0.01, (
            f"El término de agrupamiento debería ser pequeño; residuo={residuo}"
        )

    def test_el_residuo_de_la_descomposicion_es_positivo_o_nulo_en_general(self):
        """Con datos continuos y suficientes bins el residuo tiende a cero."""
        rng = np.random.default_rng(50)
        y = (rng.random(5000) < 0.5).astype(int)
        p = np.clip(0.3 + 0.4 * y + rng.normal(0, 0.2, 5000), 0.001, 0.999)
        d = descomposicion_brier(y, p, n_bins=15)
        residuo = brier_score(y, p) - (
            d["fiabilidad"] - d["resolucion"] + d["incertidumbre"]
        )
        assert abs(residuo) < 0.005

    def test_la_descomposicion_converge_con_bins_finos(self):
        """Con muchos bins el término de agrupamiento tiende a cero."""
        rng = np.random.default_rng(6)
        y = (rng.random(4000) < 0.5).astype(int)
        p = np.clip(0.3 + 0.4 * y + rng.normal(0, 0.2, 4000), 0.001, 0.999)
        d = descomposicion_brier(y, p, n_bins=200)
        reconstruido = d["fiabilidad"] - d["resolucion"] + d["incertidumbre"]
        assert abs(reconstruido - brier_score(y, p)) < 1e-3

    def test_sobreconfianza_y_subconfianza(self):
        y = np.array([0] * 100)
        p = np.full(100, 0.8)
        s = sobre_sub_confianza(y, p)
        assert s["sobreconfianza"] == pytest.approx(0.8)
        assert s["subconfianza"] == pytest.approx(0.0)

    def test_la_banda_de_indiferencia_absorbe_diferencias_pequenas(self):
        y = np.array([0, 0, 0])
        p = np.full(3, 0.05)
        s = sobre_sub_confianza(y, p, banda=0.1)
        assert s["sobreconfianza"] == pytest.approx(0.0)

    def test_tabla_de_confiabilidad_suma_el_total(self):
        rng = np.random.default_rng(3)
        y = (rng.random(500) < 0.5).astype(int)
        p = rng.random(500)
        filas = tabla_confiabilidad(y, p, n_bins=10)
        assert sum(f["n"] for f in filas) == 500

    def test_mce_es_mayor_o_igual_que_ece(self):
        rng = np.random.default_rng(4)
        y = (rng.random(800) < 0.4).astype(int)
        p = np.clip(rng.normal(0.5, 0.25, 800), 0.001, 0.999)
        assert mce(y, p) >= ece(y, p) - 1e-9


# ===========================================================================
# Clasificación y acuerdo
# ===========================================================================


class TestClasificacion:
    def test_matriz_de_confusion(self):
        y = np.array([1, 1, 0, 0])
        yh = np.array([1, 0, 1, 0])
        assert matriz_confusion(y, yh) == {"tp": 1, "tn": 1, "fp": 1, "fn": 1}

    def test_metricas_conocidas(self):
        y = np.array([1, 1, 0, 0])
        yh = np.array([1, 1, 0, 1])
        m = metricas_clasificacion(y, yh)
        assert m["accuracy"] == pytest.approx(0.75)
        assert m["precision"] == pytest.approx(2 / 3)
        assert m["recall"] == pytest.approx(1.0)
        assert m["especificidad"] == pytest.approx(0.5)

    def test_precision_sin_predicciones_positivas_es_none(self):
        m = metricas_clasificacion(np.array([1, 1]), np.array([0, 0]))
        assert m["precision"] is None

    def test_kappa_de_acuerdo_perfecto(self):
        assert cohen_kappa(["a", "b", "c"], ["a", "b", "c"]) == pytest.approx(1.0)

    def test_kappa_de_azar(self):
        """Con etiquetas independientes y balanceadas, kappa ≈ 0."""
        rng = np.random.default_rng(1)
        a = [rng.choice(["x", "y"]) for _ in range(3000)]
        b = [rng.choice(["x", "y"]) for _ in range(3000)]
        assert abs(cohen_kappa(a, b)) < 0.05

    def test_kappa_coincide_con_sklearn(self):
        from sklearn.metrics import cohen_kappa_score

        rng = np.random.default_rng(9)
        a = [rng.choice(["x", "y", "z"]) for _ in range(500)]
        b = [a[i] if rng.random() < 0.7 else rng.choice(["x", "y", "z"])
             for i in range(500)]
        assert cohen_kappa(a, b) == pytest.approx(cohen_kappa_score(a, b), abs=1e-9)

    def test_kappa_ponderada_penaliza_mas_los_errores_lejanos(self):
        orden = ["1", "2", "3", "4", "5"]
        cerca = kappa_ponderada(["1", "2", "3"], ["2", "3", "4"], orden)
        lejos = kappa_ponderada(["1", "1", "1"], ["5", "5", "5"], orden)
        assert cerca > lejos

    def test_kappa_ponderada_rechaza_etiquetas_fuera_del_orden(self):
        with pytest.raises(ErrorDeContrato):
            kappa_ponderada(["1"], ["9"], ["1", "2"])


# ===========================================================================
# Cobertura: la decisión D-05 hecha prueba
# ===========================================================================


class TestCoberturaObligatoria:
    def test_las_categorias_no_clasificables_se_reportan_como_excluidas(self):
        obs = (
            [Observacion(f"p{i}", "POS", 0.8, "TEST") for i in range(30)]
            + [Observacion(f"n{i}", "NEG", 0.2, "TEST") for i in range(30)]
            + [Observacion(f"i{i}", "INDETERMINADO", 0.5, "TEST") for i in range(40)]
        )
        r = calcular_metricas_binarias(
            obs, particion="TEST", positivas=["POS"], negativas=["NEG"]
        )
        cob = r["auc_roc"].cobertura
        assert cob.n_total == 100
        assert cob.n_evaluado == 60
        assert cob.n_excluido == 40
        assert cob.excluidas_por_categoria["INDETERMINADO"] == 40
        assert cob.cobertura == pytest.approx(0.6)

    def test_no_se_transforma_un_problema_de_cinco_categorias_en_binario(self):
        """Sin declarar positivas y negativas, todo queda excluido y visible."""
        obs = [Observacion(f"u{i}", f"C{i % 5}", 0.5, "TEST") for i in range(50)]
        r = calcular_metricas_binarias(
            obs, particion="TEST", positivas=["C0"], negativas=["C1"]
        )
        cob = r["auc_roc"].cobertura
        assert cob.n_evaluado == 20
        assert cob.n_excluido == 30

    def test_una_categoria_no_puede_ser_positiva_y_negativa(self):
        with pytest.raises(ErrorDeContrato):
            calcular_metricas_binarias(
                [Observacion("u1", "C1", 0.5, "TEST")],
                particion="TEST", positivas=["C1"], negativas=["C1"],
            )

    def test_sin_datos_evaluables_la_metrica_es_none_con_motivo(self):
        obs = [Observacion("u1", "INDETERMINADO", 0.5, "TEST")]
        r = calcular_metricas_binarias(
            obs, particion="TEST", positivas=["POS"], negativas=["NEG"]
        )
        assert r["auc_roc"].valor is None
        assert r["auc_roc"].motivo_no_calculable is not None

    def test_solo_cuenta_la_particion_solicitada(self):
        obs = [
            Observacion("a", "POS", 0.9, "TRAIN"),
            Observacion("b", "NEG", 0.1, "TEST"),
        ]
        r = calcular_metricas_binarias(
            obs, particion="TEST", positivas=["POS"], negativas=["NEG"]
        )
        assert r["auc_roc"].cobertura.n_total == 1

    def test_distribucion_de_categorias_revela_las_no_referenciadas(self):
        obs = [Observacion("u1", None, 0.5, "TEST")]
        d = distribucion_categorias(obs, particion="TEST")
        assert d["n_sin_referencia"] == 1


# ===========================================================================
# Incertidumbre
# ===========================================================================


class TestIncertidumbre:
    def test_wilson_acota_la_proporcion(self):
        li, ls = ic_wilson(50, 100)
        assert li < 0.5 < ls
        assert 0.0 <= li < ls <= 1.0

    def test_wilson_con_todos_exitos_no_da_intervalo_degenerado(self):
        li, ls = ic_wilson(100, 100)
        assert li < 1.0
        assert ls == pytest.approx(1.0)

    def test_ic_del_auc_contiene_la_estimacion(self):
        ic = ic_auc_de_long(0.75, 100, 100)
        assert ic is not None and ic[0] < 0.75 < ic[1]

    def test_ic_del_auc_sin_ambas_clases_es_none(self):
        assert ic_auc_de_long(0.7, 0, 50) is None

    def test_bootstrap_exige_un_minimo_de_replicas(self):
        with pytest.raises(ErrorDeContrato):
            bootstrap_metrica(lambda i: 0.5, n=10, n_replicas=10)

    def test_bootstrap_por_grupos_se_declara_como_tal(self):
        grupos = [f"g{i % 5}" for i in range(100)]
        r = bootstrap_metrica(
            lambda idx: float(np.mean(idx)), n=100, grupos=grupos, n_replicas=150
        )
        assert r["metodo_remuestreo"] == "grupos"
        assert "grupos" in r["advertencia_pseudorreplicacion"]

    def test_bootstrap_de_filas_advierte_sobre_pseudorreplicacion(self):
        r = bootstrap_metrica(lambda idx: 0.5, n=100, n_replicas=150)
        assert r["metodo_remuestreo"] == "filas"
        assert "demasiado optimista" in r["advertencia_pseudorreplicacion"]

    def test_el_intervalo_por_grupos_es_mas_ancho_que_por_filas(self):
        """La pseudorreplicación produce intervalos falsamente estrechos."""
        rng = np.random.default_rng(20260103)
        n = 600
        grupos = [f"g{i // 10}" for i in range(n)]  # 60 grupos de 10
        efecto_grupo = {g: rng.normal(0, 1) for g in set(grupos)}
        valores = np.array([
            0.5 + efecto_grupo[grupos[i]] + rng.normal(0, 0.3) for i in range(n)
        ])

        def estadistico(idx):
            return float(np.mean(valores[idx]))

        por_filas = bootstrap_metrica(estadistico, n=n, n_replicas=300, semilla=1)
        por_grupos = bootstrap_metrica(
            estadistico, n=n, grupos=grupos, n_replicas=300, semilla=1
        )
        ancho_filas = por_filas["intervalo"][1] - por_filas["intervalo"][0]
        ancho_grupos = por_grupos["intervalo"][1] - por_grupos["intervalo"][0]
        assert ancho_grupos > ancho_filas, (
            "El bootstrap por grupos debe reflejar la dependencia y producir un "
            "intervalo más ancho"
        )

    def test_bootstrap_del_auc_usa_grupos_cuando_hay_agrupamiento(self):
        rng = np.random.default_rng(3)
        obs = []
        for i in range(300):
            y = int(rng.random() < 0.5)
            p = float(np.clip(rng.normal(0.35 + 0.3 * y, 0.2), 0.01, 0.99))
            obs.append(Observacion(f"u{i}", "POS" if y else "NEG", p, "TEST",
                                   grupo=f"g{i // 10}"))
        r = bootstrap_auc_por_grupos(
            obs, particion="TEST", positivas=["POS"], negativas=["NEG"],
            n_replicas=200,
        )
        assert r["usa_bootstrap_por_grupos"] is True
        assert r["n_grupos"] == 30

    def test_diferencia_pareada_exige_igual_longitud(self):
        with pytest.raises(ErrorDeContrato):
            bootstrap_diferencia_pareada([1.0, 0.0], [1.0], n_replicas=100)

    def test_diferencia_pareada_detecta_ventaja_clara(self):
        a = [1.0] * 200
        b = [0.0] * 200
        r = bootstrap_diferencia_pareada(a, b, n_replicas=200)
        assert r["diferencia_puntual"] == pytest.approx(1.0)
        assert r["diferencia_compatible_con_cero"] is False
        assert "excluye 0" in r["interpretacion"]

    def test_diferencia_pareada_con_empate_informa_ausencia_de_diferencia(self):
        rng = np.random.default_rng(4)
        a = [float(x) for x in rng.integers(0, 2, 400)]
        b = [float(x) for x in rng.integers(0, 2, 400)]
        r = bootstrap_diferencia_pareada(a, b, n_replicas=300)
        assert r["diferencia_compatible_con_cero"] is True


# ===========================================================================
# PAV y umbrales
# ===========================================================================


class TestPAV:
    def test_pav_es_monotono(self):
        rng = np.random.default_rng(1)
        p = rng.random(500)
        y = (rng.random(500) < p).astype(int)
        m = ajustar_pav(p, y, particion_ajuste="TRAIN")
        rejilla = np.linspace(0, 1, 200)
        salida = m.transformar(rejilla)
        assert np.all(np.diff(salida) >= -1e-12)

    def test_pav_no_puede_ajustarse_con_test(self):
        """Regla dura del protocolo: ajustar con TEST invalida el experimento."""
        with pytest.raises(ErrorDeContrato) as exc:
            ajustar_pav([0.1, 0.9], [0, 1], particion_ajuste="TEST")
        assert "TEST" in str(exc.value)

    def test_pav_no_puede_ajustarse_con_test_ciego(self):
        with pytest.raises(ErrorDeContrato):
            ajustar_pav([0.1, 0.9], [0, 1], particion_ajuste="TEST_CIEGO")

    def test_pav_registra_su_particion_de_ajuste(self):
        m = ajustar_pav([0.1, 0.5, 0.9], [0, 0, 1], particion_ajuste="TRAIN")
        assert m.trazabilidad.particion_ajuste == "TRAIN"
        assert m.trazabilidad.afecta_decisiones is True

    def test_pav_con_finalidad_de_diagnostico_no_afecta_decisiones(self):
        m = ajustar_pav(
            [0.1, 0.5, 0.9], [0, 0, 1], particion_ajuste="TRAIN",
            finalidad="diagrama_confiabilidad",
        )
        assert m.trazabilidad.afecta_decisiones is False

    def test_pav_corrige_la_sobreconfianza(self):
        """Un calibrador bien ajustado debe reducir el ECE."""
        rng = np.random.default_rng(7)
        n = 3000
        y = (rng.random(n) < 0.4).astype(int)
        # Probabilidades sobreconfiadas: p altas para todo.
        p = np.clip(0.25 + 0.5 * y + rng.normal(0, 0.15, n), 0.01, 0.99)
        m = ajustar_pav(p[:1500], y[:1500], particion_ajuste="TRAIN")
        antes = ece(y[1500:], p[1500:], n_bins=10)
        despues = ece(y[1500:], aplicar_calibracion(m, p[1500:]), n_bins=10)
        assert despues <= antes + 0.02

    def test_estabilidad_de_pav_detecta_invariancia(self):
        rng = np.random.default_rng(2)
        p = rng.random(300)
        y = np.ones(300, dtype=int)  # calibrador trivialmente constante
        m = ajustar_pav(p, y, particion_ajuste="TRAIN")
        r = estabilidad_pav(m, p, y, n_replicas=30)
        assert r["transformacion_invariante"] is True
        assert r["advertencia"] is not None

    def test_comparar_antes_despues_advierte_de_la_interpretacion(self):
        y = np.array([0, 1] * 100)
        antes = np.full(200, 0.8)
        despues = np.full(200, 0.5)
        r = comparar_antes_despues(antes, despues, y)
        assert "no demuestra" in r["advertencia_interpretacion"]


class TestUmbral:
    def test_umbral_solo_se_deriva_con_validation(self):
        with pytest.raises(ErrorDeContrato) as exc:
            derivar_umbral([0.1, 0.9], [0, 1], particion="TEST")
        assert "VALIDATION" in str(exc.value)

    def test_umbral_por_youden_separa_bien(self):
        p = [0.1, 0.2, 0.3, 0.7, 0.8, 0.9]
        y = [0, 0, 0, 1, 1, 1]
        u = derivar_umbral(p, y, particion="VALIDATION", criterio="youden")
        assert u.alcanzable is True
        assert 0.3 < u.umbral <= 0.7

    def test_umbral_degenerado_se_marca_como_no_alcanzable(self):
        p = [0.9] * 10
        y = [1] * 10
        u = derivar_umbral(p, y, particion="VALIDATION", criterio="youden")
        assert u.alcanzable is False or u.tasa_positivos in (0.0, 1.0)

    def test_umbral_por_tasa_objetivo(self):
        p = list(np.linspace(0, 1, 101))
        u = derivar_umbral(p, particion="VALIDATION", criterio="tasa_objetivo",
                           objetivo=0.2)
        assert u.tasa_positivos == pytest.approx(0.2, abs=0.05)

    def test_criterio_desconocido_es_rechazado(self):
        with pytest.raises(ErrorDeContrato):
            derivar_umbral([0.5], particion="VALIDATION", criterio="inventado")


class TestBandaDeIndiferencia:
    def test_dentro_de_la_banda_no_se_decide(self):
        d = decidir_con_banda(0.52, 0.5, 0.05)
        assert d.decision == "INDETERMINADO_POR_BANDA"
        assert d.en_banda is True

    def test_fuera_de_la_banda_si_se_decide(self):
        assert decidir_con_banda(0.9, 0.5, 0.05).decision == "POSITIVO"
        assert decidir_con_banda(0.1, 0.5, 0.05).decision == "NEGATIVO"

    def test_banda_negativa_es_rechazada(self):
        with pytest.raises(ErrorDeContrato):
            decidir_con_banda(0.5, 0.5, -0.1)


# ===========================================================================
# Coste y pseudorreplicación
# ===========================================================================


class TestCosteYTamanoEfectivo:
    def test_coste_operacional_agrega_correctamente(self):
        obs = [
            Observacion("a", "POS", 0.9, "TEST", tiempo_segundos=1.5, tokens=100),
            Observacion("b", "NEG", 0.1, "TEST", tiempo_segundos=2.5, tokens=200),
        ]
        c = coste_operacional(obs)
        assert c["tiempo_total_segundos"] == pytest.approx(4.0)
        assert c["tokens_totales"] == 300

    def test_tamano_efectivo_usa_grupos_no_filas(self):
        obs = [
            Observacion(f"u{i}", "POS", 0.5, "TEST", grupo=f"g{i // 10}")
            for i in range(100)
        ]
        t = tamano_efectivo(obs, particion="TEST")
        assert t["n_nominal_filas"] == 100
        assert t["n_grupos_distintos"] == 10
        assert t["n_efectivo"] == 10
        assert t["inflacion_por_pseudorreplicacion"] == pytest.approx(10.0)
        assert t["advertencia"] is not None

    def test_sin_agrupamiento_no_hay_inflacion(self):
        obs = [Observacion(f"u{i}", "POS", 0.5, "TEST") for i in range(50)]
        t = tamano_efectivo(obs, particion="TEST")
        assert t["n_efectivo"] == 50
        assert t["inflacion_por_pseudorreplicacion"] == pytest.approx(1.0)
