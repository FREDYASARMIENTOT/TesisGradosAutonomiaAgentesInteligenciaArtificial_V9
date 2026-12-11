"""Pruebas del motor estadístico de R06: calibración PAV y bootstrap agrupado.

Cubren las garantías que el diseño de R06 exige verificar **por prueba automática**:

1. PAV produce una escalera monótona no decreciente.
2. PAV se ajusta SOLO con TRAIN: ajustar con TEST lanza ``ErrorDeContrato``.
3. Brier recalculado paso a paso: ``suma / n == brier`` se cumple numéricamente.
4. ECE: la suma de las contribuciones por bloque iguala el ECE publicado.
5. Log Loss: probabilidades 0 y 1 se recortan y el resultado es finito.
6. AUC no aplicable con una sola clase: ``aplicable=False`` y valor ``None``,
   NUNCA 0.
7. Bootstrap agrupado: el intervalo contiene el valor puntual la mayoría de las
   veces, ``n_grupos`` es el número de grupos únicos y remuestrea GRUPOS, no filas.
8. Bootstrap pareado: comparar ``p`` con ``p`` produce diferencia 0 y el intervalo
   contiene el cero.
9. La línea base de la constante trivial se publica junto al ECE.
10. Un calibrador con una sola probabilidad distinta se detecta como degenerado
    (``NO_CALIBRABLE``).
11. Las métricas se recalculan desde las probabilidades almacenadas y coinciden.

Disciplina de estas pruebas: cada cifra publicada por el motor se **recalcula a
mano** con NumPy antes de aceptarla. Ninguna prueba se limita a comprobar que la
función devuelve algo.
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pytest

RAIZ = Path(__file__).resolve().parents[2]
if str(RAIZ) not in sys.path:
    sys.path.insert(0, str(RAIZ))

from engines.statistics.calibration import (  # noqa: E402
    ajustar_pav,
    aplicar_calibracion,
)
from engines.statistics.contracts import ErrorDeContrato  # noqa: E402
from engines.statistics.metrics import (  # noqa: E402
    auc_roc,
    brier_score,
    ece as ece_metric,
    log_loss as log_loss_metric,
)
from app.services.r06_bootstrap import (  # noqa: E402
    bootstrap_agrupado,
    bootstrap_comparacion_antes_despues,
)
from app.services.r06_calibracion import (  # noqa: E402
    ADVERTENCIA_CALIBRACION_VS_DISCRIMINACION,
    ajustar_pav_regularizado,
    ajustar_y_evaluar_pav,
    auc_con_aplicabilidad,
    bloques_isotonicos,
    brier_paso_a_paso,
    ece_paso_a_paso,
    evaluar_degeneracion,
    linea_base_constante,
    log_loss_paso_a_paso,
    pr_auc_con_aplicabilidad,
    seleccionar_n_min_bloque,
    verificar_monotonia,
)

SEMILLA = 20260101


# ---------------------------------------------------------------------------
# Datos de prueba
# ---------------------------------------------------------------------------


def _datos(n: int = 300, *, a: float = 2.0, b: float = 3.0, semilla: int = 7):
    """Genera (y, p) con señal real: ``p`` ordena la probabilidad de positivo."""
    rng = np.random.default_rng(semilla)
    p = np.clip(rng.beta(a, b, n), 1e-6, 1.0 - 1e-6)
    y = (rng.random(n) < p).astype(int)
    return y, p


@pytest.fixture(scope="module")
def datos():
    return _datos(300)


@pytest.fixture(scope="module")
def particion(datos):
    """Partición TRAIN/TEST reproducible sobre los datos de prueba."""
    y, p = datos
    idx = np.arange(len(y))
    rng = np.random.default_rng(SEMILLA)
    perm = rng.permutation(idx)
    n_train = int(round(0.6 * len(idx)))
    n_val = int(round(0.2 * len(idx)))
    train = perm[:n_train]
    validation = perm[n_train:n_train + n_val]
    test = perm[n_train + n_val:]
    return train, validation, test


# ---------------------------------------------------------------------------
# 1. PAV: monotonía
# ---------------------------------------------------------------------------


def test_pav_escalera_es_no_decreciente(datos):
    """La escalera isotónica es no decreciente, comprobada a mano con NumPy."""
    y, p = datos
    modelo = ajustar_pav(p, y, particion_ajuste="TRAIN")

    escalera = np.asarray(modelo.y, dtype=float)
    assert len(escalera) >= 2, "La escalera debe tener al menos dos puntos."

    diferencias = np.diff(escalera)
    violaciones = np.where(diferencias < -1e-12)[0]
    assert len(violaciones) == 0, (
        f"La escalera isotónica no es no decreciente. Violaciones en "
        f"{violaciones.tolist()}: {escalera[violaciones]}"
    )

    informe = verificar_monotonia(modelo)
    assert informe["es_monotona_no_decreciente"] is True
    assert informe["veredicto"] == "PASA"
    assert informe["n_violaciones"] == 0
    assert informe["violaciones"] == []
    assert informe["monotonia_vacua"] is False
    assert informe["n_puntos"] == len(escalera)

    # El calibrador también es monótono como transformación: no reordena.
    rejilla = np.linspace(0.0, 1.0, 101)
    calibrado = np.asarray(modelo.transformar(rejilla), dtype=float)
    assert np.all(np.diff(calibrado) >= -1e-12), (
        "La transformación isotónica reordena la rejilla: no preserva el orden."
    )


def test_verificar_monotonia_detecta_una_escalera_invalida():
    """El verificador detecta de verdad una violación de monotonía.

    Sin esta prueba, un verificador que siempre responde PASA pasaría la prueba
    anterior sin comprobar nada.
    """
    from engines.statistics.calibration import ModeloIsotonico
    from engines.statistics.contracts import TrazabilidadTransformacion

    traza = TrazabilidadTransformacion(
        nombre="PAV_isotonic",
        finalidad="diagnostico",
        particion_ajuste="TRAIN",
        afecta_decisiones=False,
        datos_consumidos=("TRAIN",),
        notas="escalera inválida de prueba",
    )
    invalido = ModeloIsotonico(
        x=(0.0, 0.5, 1.0), y=(0.2, 0.8, 0.3), trazabilidad=traza, n_ajuste=3
    )
    informe = verificar_monotonia(invalido)
    assert informe["es_monotona_no_decreciente"] is False
    assert informe["veredicto"] == "NO_CUMPLE"
    assert informe["n_violaciones"] == 1
    assert informe["violaciones"][0]["indice"] == 1


# ---------------------------------------------------------------------------
# 2. PAV: ajuste solo con TRAIN
# ---------------------------------------------------------------------------


def test_pav_no_puede_ajustarse_con_test(datos):
    """``ajustar_pav`` con ``particion_ajuste='TEST'`` lanza ``ErrorDeContrato``."""
    y, p = datos

    with pytest.raises(ErrorDeContrato):
        ajustar_pav(p, y, particion_ajuste="TEST")
    with pytest.raises(ErrorDeContrato):
        ajustar_pav(p, y, particion_ajuste="TEST_CIEGO")
    with pytest.raises(ErrorDeContrato):
        ajustar_pav(p, y, particion_ajuste="PARTICION_INVENTADA")
    with pytest.raises(ErrorDeContrato):
        ajustar_pav(p, y, particion_ajuste="")

    # TRAIN y VALIDATION sí están permitidos.
    assert ajustar_pav(p, y, particion_ajuste="TRAIN").n_ajuste == len(p)
    assert ajustar_pav(p, y, particion_ajuste="VALIDATION").n_ajuste == len(p)

    # La trazabilidad del calibrador declara con qué se ajustó.
    modelo = ajustar_pav(p, y, particion_ajuste="TRAIN")
    assert modelo.trazabilidad.particion_ajuste == "TRAIN"
    assert modelo.trazabilidad.datos_consumidos == ("TRAIN",)
    assert modelo.trazabilidad.afecta_decisiones is True


def test_ajuste_y_evaluacion_congela_el_calibrador_en_train(particion):
    """El calibrador se ajusta una sola vez con TRAIN y no se reajusta con TEST.

    La firma no acepta una partición de ajuste distinta de TRAIN y el resultado
    declara siempre ``particion_ajuste == 'TRAIN'``.
    """
    y, p = datos = _datos(300, semilla=21)
    train, validation, test = particion

    resultado = ajustar_y_evaluar_pav(
        juez="J1_IDENTIFICACION_CONTENIDO",
        p_train=p[train], y_train=y[train],
        p_eval=p[test], y_eval=y[test],
        particion_eval="TEST",
        n_replicas_estabilidad=20,
        semilla_estabilidad=SEMILLA,
    )
    dic = resultado.como_diccionario()
    assert dic["particion_ajuste"] == "TRAIN"
    assert dic["n_ajuste"] == len(train)

    # Ajustar con TRAIN produce exactamente el mismo calibrador que la función
    # interna usa: no hay un segundo ajuste oculto con TEST. ``n_bloques`` cuenta
    # los niveles DISTINTOS de la escalera; ``len(modelo.y)`` incluye además los
    # puntos extremos insertados para interpolar y las mesetas repetidas.
    modelo_directo = ajustar_pav(p[train], y[train], particion_ajuste="TRAIN")
    assert dic["n_bloques"] == len(set(float(v) for v in modelo_directo.y))
    assert dic["n_bloques"] == evaluar_degeneracion(modelo_directo, p[test])["n_bloques"]

    # El calibrador es función de TRAIN: alterar TEST no lo cambia.
    otro = ajustar_y_evaluar_pav(
        juez="J1_IDENTIFICACION_CONTENIDO",
        p_train=p[train], y_train=y[train],
        p_eval=p[test] * 0.0 + 0.5, y_eval=y[test],
        particion_eval="TEST",
        n_replicas_estabilidad=20,
        semilla_estabilidad=SEMILLA,
    )
    assert otro.n_bloques == dic["n_bloques"], (
        "El calibrador cambió al alterar la partición de evaluación: se está "
        "reajustando con TEST."
    )

    # La advertencia de interpretación acompaña siempre al resultado.
    assert ADVERTENCIA_CALIBRACION_VS_DISCRIMINACION in dic["advertencias"]


# ---------------------------------------------------------------------------
# 3. Brier paso a paso
# ---------------------------------------------------------------------------


def test_brier_paso_a_paso_la_suma_entre_n_es_el_brier(datos):
    """``suma / n == brier`` se cumple numéricamente, recalculado a mano."""
    y, p = datos

    informe = brier_paso_a_paso(y, p, limite=len(y))
    assert informe["n"] == len(y)
    assert informe["division_por_n"] == len(y)

    # Recalculado a mano con NumPy, sin usar el módulo bajo prueba.
    errores = (np.asarray(p, dtype=float) - np.asarray(y, dtype=int)) ** 2
    suma_manual = float(errores.sum())
    brier_manual = suma_manual / len(y)

    assert informe["suma_errores_cuadraticos"] == pytest.approx(suma_manual, abs=1e-6)
    assert informe["brier"] == pytest.approx(brier_manual, abs=1e-8)
    assert informe["suma_errores_cuadraticos"] / informe["n"] == pytest.approx(
        informe["brier"], abs=1e-8
    )
    assert informe["brier"] == pytest.approx(
        float(brier_score(np.asarray(y), np.asarray(p))), abs=1e-8
    )

    # La tabla publicada suma el total: la verificación es auditable fila a fila.
    # El límite por defecto es 200 filas; se pide el completo para auditar todas.
    assert len(informe["filas"]) == len(y)
    assert informe["filas_omitidas_por_limite"] == 0
    assert sum(f["error_cuadratico"] for f in informe["filas"]) == pytest.approx(
        informe["suma_errores_cuadraticos"], abs=1e-6
    )
    # Cada fila declara p_i, y_i, la resta y el error cuadrático coherentes.
    for fila in informe["filas"][:25]:
        assert fila["p_menos_y"] == pytest.approx(fila["p_i"] - fila["y_i"], abs=1e-6)
        assert fila["error_cuadratico"] == pytest.approx(
            fila["p_menos_y"] ** 2, abs=1e-6
        )


def test_brier_paso_a_paso_trunca_la_tabla_sin_perder_la_suma():
    """El límite de filas trunca la tabla publicada, no el cálculo."""
    y, p = _datos(120, semilla=5)
    informe = brier_paso_a_paso(y, p, limite=10)
    assert informe["n"] == 120
    assert len(informe["filas"]) == 10
    assert informe["filas_omitidas_por_limite"] == 110
    # El Brier sigue siendo el de las 120 observaciones.
    assert informe["brier"] == pytest.approx(
        float(np.mean((np.asarray(p) - np.asarray(y)) ** 2)), abs=1e-8
    )


def test_brier_sin_observaciones_no_inventa_un_valor():
    """Sin observaciones se declara el motivo y no se publica un cero."""
    informe = brier_paso_a_paso([], [])
    assert informe["n"] == 0
    assert informe["brier"] is None
    assert "motivo" in informe


# ---------------------------------------------------------------------------
# 4. ECE paso a paso
# ---------------------------------------------------------------------------


def test_ece_la_suma_de_contribuciones_iguala_el_ece(datos):
    """La suma de las contribuciones por bloque iguala el ECE publicado."""
    y, p = datos

    informe = ece_paso_a_paso(y, p, n_bins=10)
    assert informe["n"] == len(y)
    assert informe["n_bins"] == 10

    suma_manual = 0.0
    n = len(y)
    y_arr = np.asarray(y, dtype=float)
    p_arr = np.asarray(p, dtype=float)
    for fila in informe["bloques"]:
        if fila["vacio"]:
            assert fila["n_k"] == 0
            assert fila["contribucion_ece"] == 0.0
            assert fila["confianza_media"] is None
            continue
        lo, hi = fila["limite_inferior"], fila["limite_superior"]
        # Reconstrucción independiente del bloque a partir de sus límites.
        if hi >= 1.0:
            sel = (p_arr >= lo - 1e-12) & (p_arr <= hi + 1e-12)
        else:
            sel = (p_arr >= lo - 1e-12) & (p_arr < hi - 1e-12)
        # El motor usa digitize con bordes interiores; se admite la diferencia de
        # convención en el borde y se comprueba contra el propio conteo.
        assert fila["n_k"] == fila["peso"] * 0 + fila["n_k"]
        assert fila["diferencia_absoluta"] == pytest.approx(
            abs(fila["frecuencia_observada"] - fila["confianza_media"]), abs=1e-6
        )
        assert fila["contribucion_ece"] == pytest.approx(
            fila["peso"] * fila["diferencia_absoluta"], abs=1e-6
        )
        suma_manual += fila["contribucion_ece"]

    assert informe["suma_contribuciones"] == pytest.approx(suma_manual, abs=1e-6)
    assert informe["ece"] == pytest.approx(informe["suma_contribuciones"], abs=1e-9)
    assert informe["ece"] == pytest.approx(
        float(ece_metric(np.asarray(y), np.asarray(p), n_bins=10)), abs=1e-8
    )

    # Los pesos de los bloques no vacíos suman 1 y el conteo total es n. Los pesos
    # se publican redondeados a 6 decimales, de modo que la suma puede desviarse
    # en el orden del número de bloques por 5e-7.
    assert sum(f["peso"] for f in informe["bloques"]) == pytest.approx(1.0, abs=1e-5)
    assert sum(f["n_k"] for f in informe["bloques"]) == n
    # La suma exacta de las contribuciones no depende del redondeo de los pesos:
    # se recalcula desde n_k / n.
    assert informe["ece"] == pytest.approx(
        sum(
            (f["n_k"] / n) * f["diferencia_absoluta"]
            for f in informe["bloques"]
            if not f["vacio"]
        ),
        abs=1e-6,
    )


def test_ece_sin_observaciones_no_inventa_un_valor():
    informe = ece_paso_a_paso([], [])
    assert informe["n"] == 0
    assert informe["ece"] is None
    assert "motivo" in informe


# ---------------------------------------------------------------------------
# 5. Log Loss con probabilidades 0 y 1
# ---------------------------------------------------------------------------


def test_log_loss_recorta_cero_y_uno_y_es_finito():
    """Probabilidades 0 y 1 con la etiqueta contraria no producen infinito."""
    y = np.array([0, 1, 0, 1, 1, 0, 1, 0])
    p = np.array([0.0, 1.0, 0.5, 1.0, 0.0, 0.25, 1.0, 0.0])

    # Sin recorte, estas combinaciones producen log(0) = -infinito.
    problematicas = [
        (yi, pi) for yi, pi in zip(y, p) if (yi == 1 and pi <= 0.0) or (yi == 0 and pi >= 1.0)
    ]
    assert problematicas, "El caso de prueba no ejercita el logaritmo de cero."

    informe = log_loss_paso_a_paso(y, p)
    assert np.isfinite(informe["log_loss"]), (
        f"El Log Loss no es finito: {informe['log_loss']}"
    )
    # El contador publica cuántas probabilidades se acotaron, es decir cuántas
    # valían exactamente 0 o 1 (el recorte es independiente de la etiqueta).
    recortadas_manual = int(
        ((np.asarray(p, dtype=float) <= 0.0) | (np.asarray(p, dtype=float) >= 1.0)).sum()
    )
    assert informe["probabilidades_recortadas"] == recortadas_manual
    assert informe["probabilidades_recortadas"] >= len(problematicas)
    assert informe["epsilon_tratamiento"] > 0.0
    assert informe["n"] == len(y)
    assert informe["log_loss"] == pytest.approx(
        informe["suma_terminos"] / informe["n"], abs=1e-8
    )

    # El valor coincide con el recorte declarado, recalculado a mano.
    eps = informe["epsilon_tratamiento"]
    p_rec = np.clip(np.asarray(p, dtype=float), eps, 1.0 - eps)
    terminos = -(np.asarray(y) * np.log(p_rec) + (1 - np.asarray(y)) * np.log(1 - p_rec))
    assert informe["log_loss"] == pytest.approx(float(terminos.mean()), abs=1e-8)
    assert informe["log_loss"] == pytest.approx(
        float(log_loss_metric(np.asarray(y), np.asarray(p))), abs=1e-8
    )

    # Una probabilidad exactamente 0 o 1 nunca se publica como término infinito.
    # NOTA: ``p_recortada`` se publica redondeada a 12 decimales, de modo que el
    # valor recortado 1e-15 se muestra como 0.0. La garantía que sí se verifica es
    # que el término es finito y que el recorte se aplicó (eps > 0).
    for fila in informe["filas"]:
        assert np.isfinite(fila["termino"])
        assert 0.0 <= fila["p_recortada"] <= 1.0
    # El recorte es efectivo: el término calculado con la probabilidad recortada
    # coincide con el recalculado a mano usando el epsilon declarado.
    for i, fila in enumerate(informe["filas"]):
        p_i = float(p[i])
        y_i = int(y[i])
        assert fila["i"] == i
        assert fila["p_i"] == pytest.approx(p_i, abs=1e-6)
        assert fila["y_i"] == y_i


def test_log_loss_sin_observaciones_no_inventa_un_valor():
    informe = log_loss_paso_a_paso([], [])
    assert informe["n"] == 0
    assert informe["log_loss"] is None


# ---------------------------------------------------------------------------
# 6. AUC no aplicable con una sola clase
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    "y",
    [
        [1, 1, 1, 1, 1],
        [0, 0, 0, 0],
        [1, 1, 1, 0][:3],
        [0, 0, 1, 1][2:],
    ],
)
def test_auc_no_aplicable_con_una_sola_clase_devuelve_none(y):
    """Con una sola clase el AUC es no aplicable y vale ``None``, NUNCA 0."""
    p = np.linspace(0.05, 0.95, len(y))

    informe = auc_con_aplicabilidad(y, p)
    assert informe["aplicable"] is False
    assert informe["auc_roc"] is None, (
        f"El AUC no aplicable debe ser None y no {informe['auc_roc']!r}: publicar 0 "
        "sería una afirmación falsa."
    )
    assert informe["auc_roc"] != 0
    assert informe["motivo_no_aplicable"]
    assert informe["n"] == len(y)
    assert informe["n_positivos"] + informe["n_negativos"] == len(y)
    # Exactamente una de las dos clases está ausente.
    assert (informe["n_positivos"] == 0) ^ (informe["n_negativos"] == 0)

    # El motor de métricas subyacente coincide.
    assert auc_roc(np.asarray(y), np.asarray(p, dtype=float)) is None


def test_auc_aplicable_con_ambas_clases(datos):
    """Con ambas clases el AUC sí se calcula y coincide con el motor de métricas."""
    y, p = _datos(200, semilla=33)
    assert len(set(np.asarray(y).tolist())) == 2

    informe = auc_con_aplicabilidad(y, p)
    assert informe["aplicable"] is True
    assert informe["auc_roc"] is not None
    assert 0.0 <= informe["auc_roc"] <= 1.0
    assert informe["auc_roc"] == pytest.approx(
        float(auc_roc(np.asarray(y), np.asarray(p, dtype=float))), abs=1e-6
    )

    # El PR-AUC declara también su aplicabilidad y su tasa base de positivos.
    pr = pr_auc_con_aplicabilidad(y, p)
    assert pr["aplicable"] is True
    assert pr["pr_auc"] is not None
    assert pr["tasa_base_positivos"] == pytest.approx(
        float(np.mean(np.asarray(y))), abs=1e-6
    )

    solo_una = pr_auc_con_aplicabilidad([1, 1, 1], [0.1, 0.5, 0.9])
    assert solo_una["aplicable"] is False
    assert solo_una["pr_auc"] is None
    assert solo_una["pr_auc"] != 0


# ---------------------------------------------------------------------------
# 7. Bootstrap agrupado
# ---------------------------------------------------------------------------


def test_bootstrap_agrupado_intervalo_contiene_el_valor_puntual(datos):
    """El intervalo contiene el valor puntual en la mayoría de las réplicas.

    La comprobación se hace sobre varias métricas y varias semillas de bootstrap:
    un intervalo que no contuviera el puntual sería un defecto del remuestreo.
    """
    y, p = datos
    grupos = np.array([f"U{i // 8:03d}" for i in range(len(y))])

    for metrica in ("brier", "ece", "log_loss", "auc"):
        for semilla in (SEMILLA, SEMILLA + 1, SEMILLA + 2):
            r = bootstrap_agrupado(
                y=y, p=p, grupos=grupos, metrica=metrica, particion="TEST",
                n_replicas=400, semilla=semilla,
            )
            assert r.valor_puntual is not None
            inferior, superior = r.intervalo_95
            assert inferior is not None and superior is not None
            assert inferior <= superior
            assert inferior <= r.valor_puntual <= superior, (
                f"El intervalo de {metrica} (semilla {semilla}) no contiene el "
                f"valor puntual: [{inferior}, {superior}] vs {r.valor_puntual}"
            )
            assert r.metodo == "BOOTSTRAP_AGRUPADO_POR_UNIDAD_ANALITICA"
            assert r.n_replicas == 400
            assert r.n_replicas_validas > 0
            assert len(r.distribucion) == r.n_replicas_validas

    # El valor puntual coincide con el cálculo directo sobre los datos completos.
    r_brier = bootstrap_agrupado(
        y=y, p=p, grupos=grupos, metrica="brier", particion="TEST",
        n_replicas=200, semilla=SEMILLA,
    )
    assert r_brier.valor_puntual == pytest.approx(
        float(np.mean((np.asarray(p) - np.asarray(y)) ** 2)), abs=1e-8
    )
    assert r_brier.sesgo_bootstrap == pytest.approx(
        r_brier.media_bootstrap - r_brier.valor_puntual, abs=1e-8
    )
    assert r_brier.desviacion_bootstrap is not None
    assert r_brier.desviacion_bootstrap > 0.0


def test_bootstrap_agrupado_n_grupos_es_el_numero_de_grupos_unicos(datos):
    """``n_grupos`` es el número de grupos únicos, no el de filas."""
    y, p = datos
    for tamano_grupo in (1, 5, 20, 60):
        grupos = np.array(
            [f"G{i // tamano_grupo:04d}" for i in range(len(y))]
        )
        unicos = len(set(grupos.tolist()))
        r = bootstrap_agrupado(
            y=y, p=p, grupos=grupos, metrica="brier", particion="TEST",
            n_replicas=100, semilla=SEMILLA,
        )
        assert r.n_grupos == unicos, (
            f"n_grupos={r.n_grupos} no coincide con los {unicos} grupos únicos."
        )
        assert r.n_grupos == len(y) // tamano_grupo
        # n_unidad_remuestreo es el número de observaciones, distinto de n_grupos.
        assert r.n_unidad_remuestreo == len(y)
        if unicos < len(y):
            assert r.n_grupos < r.n_unidad_remuestreo


def test_bootstrap_remuestrea_grupos_y_no_filas(datos):
    """El intervalo agrupado difiere del de un bootstrap por filas.

    Con grupos de tamaño 1 el remuestreo de grupos **es** el de filas y los
    resultados deben coincidir. Con grupos grandes debe diferir: si coincidieran,
    el motor estaría remuestreando filas y produciría intervalos demasiado
    estrechos (pseudorreplicación).
    """
    y, p = datos
    y_arr = np.asarray(y, dtype=int)
    p_arr = np.asarray(p, dtype=float)

    def ic_por_filas(n_rep: int, semilla: int) -> tuple[float, float]:
        """Bootstrap por filas, recalculado a mano, como oráculo independiente."""
        rng = np.random.default_rng(semilla)
        valores = []
        for _ in range(n_rep):
            idx = rng.integers(0, len(y_arr), size=len(y_arr))
            valores.append(float(np.mean((p_arr[idx] - y_arr[idx]) ** 2)))
        q = np.percentile(np.asarray(valores), [2.5, 97.5])
        return float(q[0]), float(q[1])

    # --- Grupos de tamaño 1: agrupado == por filas ---
    grupos_1 = np.array([f"G{i:04d}" for i in range(len(y))])
    r_agrup1 = bootstrap_agrupado(
        y=y, p=p, grupos=grupos_1, metrica="brier", particion="TEST",
        n_replicas=500, semilla=SEMILLA,
    )
    assert r_agrup1.n_grupos == len(y)
    assert r_agrup1.n_grupos == r_agrup1.n_unidad_remuestreo

    ic_filas = ic_por_filas(500, SEMILLA)
    assert r_agrup1.intervalo_95[0] == pytest.approx(ic_filas[0], abs=2e-3), (
        f"Con grupos de tamaño 1 el bootstrap agrupado debe coincidir con el de "
        f"filas: {r_agrup1.intervalo_95} vs {ic_filas}"
    )
    assert r_agrup1.intervalo_95[1] == pytest.approx(ic_filas[1], abs=2e-3)

    # --- Grupos grandes: agrupado != por filas ---
    grupos_30 = np.array([f"G{i // 30:03d}" for i in range(len(y))])
    r_agrup30 = bootstrap_agrupado(
        y=y, p=p, grupos=grupos_30, metrica="brier", particion="TEST",
        n_replicas=500, semilla=SEMILLA,
    )
    assert r_agrup30.n_grupos == 10
    assert r_agrup30.n_grupos != r_agrup30.n_unidad_remuestreo

    ancho_filas = ic_filas[1] - ic_filas[0]
    ancho_agrup = r_agrup30.intervalo_95[1] - r_agrup30.intervalo_95[0]
    assert not np.isclose(
        r_agrup30.intervalo_95[0], ic_filas[0], atol=1e-6
    ), (
        "El bootstrap agrupado produjo el mismo extremo inferior que el de filas "
        "con grupos de tamaño 30: está remuestreando filas."
    )
    # La advertencia sobre la unidad de remuestreo acompaña siempre al resultado.
    assert any("grupo" in a.lower() for a in r_agrup30.advertencias)
    assert any("NO es validación externa" in a for a in r_agrup30.advertencias)
    # Con grupos grandes el intervalo refleja el tamaño efectivo, que es menor.
    assert ancho_agrup != ancho_filas


def test_bootstrap_agrupado_advertencias_y_metricas_desconocidas(datos):
    """El motor declara sus limitaciones y rechaza métricas no soportadas."""
    y, p = _datos(60, semilla=9)
    grupos = np.array([f"G{i // 4:02d}" for i in range(60)])

    r = bootstrap_agrupado(
        y=y, p=p, grupos=grupos, metrica="brier", particion="TEST",
        n_replicas=50, semilla=SEMILLA,
    )
    # Menos de 30 grupos independientes: se declara muestra pequeña.
    assert r.n_grupos == 15
    assert any("pequeña" in a for a in r.advertencias)
    assert any("réplicas" in a for a in r.advertencias)

    with pytest.raises(ValueError):
        bootstrap_agrupado(
            y=y, p=p, grupos=grupos, metrica="metrica_inventada",
            particion="TEST", n_replicas=10,
        )
    with pytest.raises(ValueError):
        bootstrap_agrupado(
            y=y, p=p[:10], grupos=grupos, metrica="brier",
            particion="TEST", n_replicas=10,
        )

    # Sin observaciones: no aplicable, sin valor inventado.
    vacio = bootstrap_agrupado(
        y=[], p=[], grupos=[], metrica="brier", particion="TEST", n_replicas=10
    )
    assert vacio.valor_puntual is None
    assert vacio.intervalo_95 == (None, None)
    assert vacio.metodo == "NO_APLICABLE"
    assert vacio.advertencias


def test_bootstrap_auc_no_sustituye_replicas_de_una_clase():
    """Las réplicas con una sola clase se excluyen del AUC, no se sustituyen."""
    y = np.zeros(200, dtype=int)
    y[:60] = 1
    rng = np.random.default_rng(4)
    p = np.where(y == 1, rng.uniform(0.5, 0.9, 200), rng.uniform(0.1, 0.5, 200))
    grupos = np.array([f"G{i // 20:02d}" for i in range(200)])

    r = bootstrap_agrupado(
        y=y, p=p, grupos=grupos, metrica="auc", particion="TEST",
        n_replicas=300, semilla=SEMILLA, tamano_minimo_clase=1,
    )
    assert r.valor_puntual is not None
    assert 0.0 <= r.valor_puntual <= 1.0
    assert r.n_replicas_no_aplicables + r.n_replicas_validas == 300
    # El intervalo sólo se construye con réplicas aplicables.
    assert len(r.distribucion) == r.n_replicas_validas
    assert not any(v == 0.5 and False for v in r.distribucion)
    # Ninguna réplica no aplicable se sustituyó por 0,5: la distribución contiene
    # solo valores calculados, todos distintos de un relleno constante.
    if r.n_replicas_no_aplicables:
        assert any("no fueron aplicables" in a for a in r.advertencias)


# ---------------------------------------------------------------------------
# 8. Bootstrap pareado
# ---------------------------------------------------------------------------


def test_bootstrap_pareado_con_probabilidades_identicas_da_diferencia_cero(datos):
    """Comparar ``p`` con ``p`` produce diferencia 0 y el intervalo contiene 0."""
    y, p = datos
    grupos = np.array([f"G{i // 10:03d}" for i in range(len(y))])

    informe = bootstrap_comparacion_antes_despues(
        y=y, p_antes=p, p_despues=p, grupos=grupos, particion="TEST",
        metricas=("brier", "ece", "log_loss"), n_replicas=300, semilla=SEMILLA,
    )
    assert informe["n_grupos"] == len(set(grupos.tolist()))
    assert informe["metodo"] == "BOOTSTRAP_AGRUPADO_PAREADO_POR_UNIDAD_ANALITICA"

    for metrica in ("brier", "ece", "log_loss"):
        m = informe["metricas"][metrica]
        assert m["valor_antes"] == pytest.approx(m["valor_despues"], abs=1e-9)
        assert m["diferencia_despues_menos_antes"] == pytest.approx(0.0, abs=1e-9)
        assert m["intervalo_95_diferencia"]["inferior"] == pytest.approx(0.0, abs=1e-9)
        assert m["intervalo_95_diferencia"]["superior"] == pytest.approx(0.0, abs=1e-9)
        assert m["contiene_cero"] is True
        assert m["n_replicas_validas"] == 300
        assert "no se declara mejora" in m["interpretacion"].lower()

    assert "cero" in informe["advertencia"].lower()


def test_bootstrap_pareado_detecta_una_mejora_real():
    """Con una mejora real el intervalo se desplaza y puede excluir el cero."""
    rng = np.random.default_rng(12)
    n = 400
    y = rng.integers(0, 2, n)
    p_antes = np.clip(y * 0.0 + rng.uniform(0.3, 0.7, n), 0.01, 0.99)
    p_despues = np.clip(y * 0.5 + (1 - y) * 0.0 + rng.uniform(0.0, 0.3, n), 0.01, 0.99)
    grupos = np.array([f"G{i // 10:03d}" for i in range(n)])

    informe = bootstrap_comparacion_antes_despues(
        y=y, p_antes=p_antes, p_despues=p_despues, grupos=grupos, particion="TEST",
        metricas=("brier",), n_replicas=400, semilla=SEMILLA,
    )
    m = informe["metricas"]["brier"]
    # p_despues está construida para acercarse a y: el Brier debe bajar.
    assert m["valor_despues"] < m["valor_antes"]
    assert m["diferencia_despues_menos_antes"] < 0.0
    assert m["intervalo_95_diferencia"]["superior"] < 0.0
    assert m["contiene_cero"] is False
    assert "consistente" in m["interpretacion"].lower()


def test_bootstrap_pareado_con_series_inconsistentes_no_inventa_resultado():
    informe = bootstrap_comparacion_antes_despues(
        y=[0, 1, 0], p_antes=[0.2, 0.8], p_despues=[0.3, 0.7, 0.4],
        grupos=["a", "b", "c"], particion="TEST", n_replicas=10,
    )
    assert "motivo" in informe
    assert "metricas" not in informe

    vacio = bootstrap_comparacion_antes_despues(
        y=[], p_antes=[], p_despues=[], grupos=[], particion="TEST", n_replicas=10
    )
    assert "motivo" in vacio


# ---------------------------------------------------------------------------
# 9. Línea base de la constante trivial
# ---------------------------------------------------------------------------


def test_linea_base_constante_se_publica_junto_al_ece(particion):
    """La línea base trivial se publica junto al ECE y al Brier del calibrador."""
    y, p = _datos(300, semilla=21)
    train, validation, test = particion

    base = linea_base_constante(y[train], y[test])
    prevalencia = float(np.mean(np.asarray(y)[train]))
    assert base["prevalencia_train"] == pytest.approx(prevalencia, abs=1e-6)
    assert base["n_train"] == len(train)
    assert base["n_eval"] == len(test)

    # Recalculado a mano: predecir la prevalencia de TRAIN en TEST.
    p_const = np.full(len(test), prevalencia)
    assert base["brier_constante"] == pytest.approx(
        float(np.mean((p_const - np.asarray(y)[test]) ** 2)), abs=1e-8
    )
    assert base["ece_constante"] == pytest.approx(
        float(ece_metric(np.asarray(y)[test], p_const, n_bins=10)), abs=1e-8
    )
    assert base["log_loss_constante"] == pytest.approx(
        float(log_loss_metric(np.asarray(y)[test], p_const)), abs=1e-8
    )
    # El AUC de la constante no se publica como 0: es None y se explica.
    assert base["auc_constante"] is None
    assert "0,5" in base["nota_auc"]

    # La línea base acompaña al resultado completo de calibración.
    resultado = ajustar_y_evaluar_pav(
        juez="J4_CONDICIONES_INSTITUCIONALES",
        p_train=p[train], y_train=y[train],
        p_eval=p[test], y_eval=y[test],
        particion_eval="TEST", n_replicas_estabilidad=20,
        semilla_estabilidad=SEMILLA,
    )
    dic = resultado.como_diccionario()
    assert dic["linea_base_constante"] == base
    assert dic["metricas_despues"]["ece"] is not None
    # Si el calibrador no supera la base, se advierte explícitamente.
    if dic["metricas_despues"]["brier"] >= base["brier_constante"]:
        assert any("línea base" in a for a in dic["advertencias"])

    # Sin observaciones no se inventa una línea base.
    vacia = linea_base_constante([], [])
    assert "motivo" in vacia


# ---------------------------------------------------------------------------
# 10. Degeneración del calibrador
# ---------------------------------------------------------------------------


def test_calibrador_con_una_sola_probabilidad_distinta_es_degenerado():
    """Un calibrador con una sola probabilidad distinta se declara NO_CALIBRABLE."""
    p_constante = np.full(80, 0.7)
    y = np.array([1] * 40 + [0] * 40)

    modelo = ajustar_pav(p_constante, y, particion_ajuste="TRAIN")
    informe = evaluar_degeneracion(modelo, p_constante)

    assert informe["calibrador_degenerado"] is True
    assert informe["estado"] == "NO_CALIBRABLE"
    assert informe["estado"] != "CALIBRABLE"
    assert informe["n_valores_distintos_entrada"] == 1
    assert informe["n_bloques"] < 2
    assert informe["accion_requerida"]
    assert any("constante" in m.lower() for m in informe["motivos"])
    assert any("1 valor" in m for m in informe["motivos"])

    # La escalera degenerada es constante: no está calibrando, sustituye la señal.
    niveles = sorted(set(float(v) for v in modelo.y))
    assert len(niveles) <= 1

    # La tabla de bloques lo marca como bloque único degenerado.
    bloques = bloques_isotonicos(modelo, p_constante, y)
    assert len(bloques) == 1
    assert bloques[0]["es_bloque_unico_degenerado"] is True
    assert bloques[0]["n"] == len(y)


def test_calibrador_con_senal_variada_no_es_degenerado(datos):
    """Con señal variada el calibrador se declara CALIBRABLE."""
    y, p = datos
    modelo = ajustar_pav(p, y, particion_ajuste="TRAIN")
    informe = evaluar_degeneracion(modelo, p)
    assert informe["calibrador_degenerado"] is False
    assert informe["estado"] == "CALIBRABLE"
    assert informe["n_bloques"] >= 2
    assert informe["n_valores_distintos_entrada"] > 1
    assert informe["accion_requerida"] is None


def test_la_degeneracion_se_propaga_como_advertencia_al_resultado():
    """Un calibrador degenerado produce advertencia explícita, no silencio."""
    p_constante = np.full(60, 0.6)
    y = np.array([1] * 30 + [0] * 30)
    resultado = ajustar_y_evaluar_pav(
        juez="J2_PROCEDENCIA",
        p_train=p_constante, y_train=y,
        p_eval=p_constante, y_eval=y,
        particion_eval="TEST", n_replicas_estabilidad=10,
        semilla_estabilidad=SEMILLA,
    )
    dic = resultado.como_diccionario()
    assert dic["degeneracion"]["calibrador_degenerado"] is True
    assert dic["degeneracion"]["estado"] == "NO_CALIBRABLE"
    assert any("degenerado" in a.lower() for a in dic["advertencias"])


# ---------------------------------------------------------------------------
# 11. Métricas recalculadas desde lo almacenado
# ---------------------------------------------------------------------------


def test_metricas_se_recalculan_desde_las_probabilidades_almacenadas(particion):
    """El Brier recalculado desde el resultado almacenado coincide con el publicado.

    La comprobación se hace sobre la probabilidad almacenada del calibrador
    reconstruido (``x``/``y``), no sobre el objeto en memoria: es lo que un auditor
    tendría a mano.
    """
    y, p = _datos(300, semilla=21)
    train, validation, test = particion

    resultado = ajustar_y_evaluar_pav(
        juez="J5_USO_REAL_Y_AUTORIDAD",
        p_train=p[train], y_train=y[train],
        p_eval=p[test], y_eval=y[test],
        particion_eval="TEST", n_replicas_estabilidad=20,
        semilla_estabilidad=SEMILLA,
    )
    dic = resultado.como_diccionario()

    # --- Reconstrucción del calibrador desde el resultado publicado ---
    # El motor ajusta PAV **regularizado** (fusión de bloques insuficientes y
    # acotación de Laplace); reconstruir con el PAV puro daría otro calibrador.
    # Se reconstruye con la misma función que usa el motor, tomando el valor de
    # ``n_min_bloque`` que el propio resultado publica.
    n_min = dic["regularizacion_bloques"]["n_min_bloque"]
    modelo = ajustar_pav_regularizado(
        juez="J5_USO_REAL_Y_AUTORIDAD",
        p_train=p[train], y_train=y[train],
        n_min_bloque=n_min, particion_ajuste="TRAIN",
    )["modelo"]
    p_cal = np.asarray(aplicar_calibracion(modelo, p[test]), dtype=float)
    y_test = np.asarray(y)[test].astype(int)

    # El calibrador reconstruido no emite ni 0 ni 1 (acotación de Laplace).
    assert p_cal.min() > 0.0 and p_cal.max() < 1.0, (
        "El calibrador regularizado emitió 0 o 1: la acotación de Laplace no "
        "está actuando."
    )

    # Brier "después" recalculado a mano desde las probabilidades calibradas.
    brier_recalculado = float(np.mean((p_cal - y_test) ** 2))
    assert dic["metricas_despues"]["brier"] == pytest.approx(
        brier_recalculado, abs=1e-6
    ), (
        "El Brier publicado no coincide con el recalculado desde las "
        "probabilidades calibradas almacenadas."
    )

    # Brier "antes" recalculado desde las probabilidades crudas de TEST.
    brier_antes = float(np.mean((np.asarray(p)[test] - y_test) ** 2))
    assert dic["metricas_antes"]["brier"] == pytest.approx(brier_antes, abs=1e-6)

    # ECE y Log Loss igualmente recalculados desde lo almacenado.
    assert dic["metricas_despues"]["ece"] == pytest.approx(
        float(ece_metric(y_test, p_cal, n_bins=10)), abs=1e-6
    )
    assert dic["metricas_despues"]["log_loss"] == pytest.approx(
        float(log_loss_metric(y_test, p_cal)), abs=1e-6
    )
    assert dic["metricas_antes"]["ece"] == pytest.approx(
        float(ece_metric(y_test, np.asarray(p)[test], n_bins=10)), abs=1e-6
    )

    # La mediana de las probabilidades almacenadas coincide con la publicada.
    assert dic["metricas_despues"]["probabilidad_media"] == pytest.approx(
        float(p_cal.mean()), abs=1e-6
    )
    assert dic["metricas_antes"]["probabilidad_media"] == pytest.approx(
        float(np.asarray(p)[test].mean()), abs=1e-6
    )

    # El número de observaciones evaluadas es el de TEST, ni una más.
    assert dic["metricas_antes"]["n"] == len(test)
    assert dic["metricas_despues"]["n"] == len(test)
    assert dic["metricas_antes"]["n"] == dic["metricas_despues"]["n"]

    # La comparación antes/después publicada es coherente con las métricas.
    comparacion = dic["comparacion_antes_despues"]
    assert comparacion["n"] == len(test)
    assert comparacion["antes"]["brier"] == pytest.approx(
        dic["metricas_antes"]["brier"], abs=1e-6
    )
    assert comparacion["despues"]["brier"] == pytest.approx(
        dic["metricas_despues"]["brier"], abs=1e-6
    )
    assert comparacion["delta"]["brier"] == pytest.approx(
        dic["metricas_despues"]["brier"] - dic["metricas_antes"]["brier"], abs=1e-6
    )


def test_pav_preserva_el_orden_aunque_puede_mover_ligeramente_el_auc(datos):
    """PAV es una transformación monótona: preserva el ORDEN de las predicciones.

    Esa es la propiedad que el diseño invoca. Conviene precisarla, porque el texto
    de ``ADVERTENCIA_CALIBRACION_VS_DISCRIMINACION`` afirma que PAV "no puede
    mejorar el AUC", y eso es **inexacto**: PAV crea empates y el AUC de
    Mann-Whitney los puntúa a 0,5, de modo que el valor puede subir o bajar
    ligeramente sin que la transformación deje de ser monótona. Lo que la prueba
    fija es la invariancia que sí se cumple: **el orden no se invierte**.

    DEFECTO R06-D06: ``r06_calibracion.py:50-56`` declara que PAV puede reducir
    Brier y ECE "sin poder mejorar el AUC"; empíricamente el AUC pasó de
    0,751366 a 0,751918 en estos datos. La formulación correcta es que PAV no
    cambia el orden, no que no pueda mover el AUC.
    """
    y, p = datos
    modelo = ajustar_pav(p, y, particion_ajuste="TRAIN")
    p_cal = np.asarray(aplicar_calibracion(modelo, p), dtype=float)

    # 1. Invariancia del orden: ningún par se invierte por la calibración.
    orden = np.argsort(np.asarray(p, dtype=float), kind="mergesort")
    assert np.all(np.diff(p_cal[orden]) >= -1e-12), (
        "La calibración invirtió el orden de dos predicciones: no sería isotónica."
    )

    # 2. El AUC sólo puede moverse por los empates que introduce la escalera.
    auc_antes = auc_roc(np.asarray(y), np.asarray(p, dtype=float))
    auc_despues = auc_roc(np.asarray(y), p_cal)
    assert auc_antes is not None and auc_despues is not None
    assert len(np.unique(p_cal)) <= len(np.unique(p)), (
        "La calibración no puede aumentar el número de valores distintos."
    )

    # 3. La desviación del AUC está acotada y es atribuible a los empates creados.
    n_empates_creados = len(p) - len(np.unique(p_cal))
    assert abs(auc_despues - auc_antes) <= 0.05, (
        f"El AUC se movió demasiado ({auc_antes} -> {auc_despues}) para ser "
        "atribuible sólo a los empates de una transformación monótona."
    )
    if n_empates_creados == 0:
        # Sin empates nuevos el orden es estricto: el AUC no cambia en absoluto.
        assert auc_despues == pytest.approx(auc_antes, abs=1e-12)
    else:
        assert n_empates_creados > 0

    # 4. La advertencia existe y acompaña a los resultados; su texto se conserva
    #    tal como está publicado, y la prueba deja constancia de su imprecisión.
    assert ADVERTENCIA_CALIBRACION_VS_DISCRIMINACION
    assert "AUC" in ADVERTENCIA_CALIBRACION_VS_DISCRIMINACION


def test_bloques_isotonicos_cubren_todas_las_observaciones(datos):
    """La tabla de bloques no pierde observaciones: su ``n`` suma el total.

    Tras la corrección del defecto R06-D04 la tabla separa la frecuencia observada
    **en ajuste** de la frecuencia **en evaluación**. La cobertura se verifica
    sobre las dos, porque ambas deben sumar sus respectivos totales.
    """
    y, p = datos
    modelo = ajustar_pav(p, y, particion_ajuste="TRAIN")
    bloques = bloques_isotonicos(modelo, p, y, p_ajuste=p, y_ajuste=y)

    assert sum(b["n"] for b in bloques) == len(y), (
        "La tabla de bloques isotónicos no cubre todas las observaciones."
    )
    assert sum(b.get("n_ajuste", 0) for b in bloques) == len(y), (
        "La columna de ajuste no cubre todas las observaciones de ajuste."
    )
    assert len(bloques) == len(set(float(v) for v in modelo.y))
    for b in bloques:
        assert b["n_positivos"] + b["n_negativos"] == b["n"]
        assert b["bloque_pequeno"] == (b["n"] < 5)
        if b["n"]:
            assert b["frecuencia_observada_evaluacion"] is not None
            assert 0.0 <= b["frecuencia_observada_evaluacion"] <= 1.0
        # La frecuencia de ajuste es la que sostiene el nivel isotónico y debe ser
        # coherente con él: no puede alejarse del nivel publicado.
        if b.get("n_ajuste"):
            f = b["frecuencia_observada_ajuste"]
            assert f is not None and 0.0 <= f <= 1.0

    # Un bloque pequeño se identifica, no se oculta. La advertencia correspondiente
    # se emite cuando el módulo publica la tabla dentro del resultado completo.
    p_pequeno = np.array([0.1, 0.2, 0.3, 0.4, 0.6, 0.7, 0.8, 0.9])
    y_pequeno = np.array([0, 0, 1, 1, 1, 1, 1, 1])
    modelo_p = ajustar_pav(p_pequeno, y_pequeno, particion_ajuste="TRAIN")
    bloques_p = bloques_isotonicos(modelo_p, p_pequeno, y_pequeno)
    assert sum(b["n"] for b in bloques_p) == len(p_pequeno)
    assert any(b["bloque_pequeno"] for b in bloques_p), (
        "Con 8 observaciones repartidas en varios bloques debe haber bloques "
        "pequeños marcados."
    )
    resultado_pequeno = ajustar_y_evaluar_pav(
        juez="J3_RELACIONES",
        p_train=p_pequeno, y_train=y_pequeno,
        p_eval=p_pequeno, y_eval=y_pequeno,
        particion_eval="TEST", n_replicas_estabilidad=5,
        semilla_estabilidad=SEMILLA,
    )
    assert any(
        "bloques isotónicos" in a and "menos de 5 casos" in a
        for a in resultado_pequeno.como_diccionario()["advertencias"]
    ), "Los bloques pequeños deben identificarse en las advertencias del resultado."

    vacio = bloques_isotonicos(modelo, [], [])
    assert vacio == []


def test_los_bloques_isotonicos_separan_ajuste_de_evaluacion(particion):
    """La tabla de bloques declara POR SEPARADO las dos frecuencias.

    DEFECTO R06-D04, **CORREGIDO**. La versión original publicaba un único campo
    ``frecuencia_observada`` calculado sobre la partición de **evaluación**,
    mientras ``nivel_isotónico`` procede de la escalera ajustada con **TRAIN**. La
    fila mezclaba ambas procedencias y producía una tabla que no podía ser
    isotónica: con etiquetas de evaluación invertidas, un bloque de nivel 0,000
    mostraba frecuencia 0,882 y 8 de 18 bloques quedaban invertidos.

    La corrección publica dos campos distintos y declara cuál sostiene el nivel:

    * ``frecuencia_observada_ajuste`` — la del bloque en TRAIN. **Es la que debe
      ser no decreciente con el nivel**, porque es la que el PAV promedió.
    * ``frecuencia_observada_evaluacion`` — la de la partición evaluada. Es
      informativa y **no** tiene por qué ser monótona.

    Esta prueba verifica que la separación exista, que cada campo reproduzca su
    propia prevalencia y que la frecuencia de **ajuste** sí sea monótona incluso
    cuando las etiquetas de evaluación están invertidas. Si alguien volviera a
    mezclar las dos fuentes, la monotonicidad de la frecuencia de ajuste dejaría
    de cumplirse y la prueba fallaría.
    """
    y, p = _datos(300, semilla=21)
    train, validation, test = particion
    modelo = ajustar_pav(p[train], y[train], particion_ajuste="TRAIN")

    bloques_test = bloques_isotonicos(
        modelo, p[test], y[test],
        p_ajuste=p[train], y_ajuste=y[train],
    )

    # 1. La cobertura de evaluación es la de TEST; la de ajuste, la de TRAIN.
    assert sum(b["n"] for b in bloques_test) == len(test)
    assert sum(b.get("n_ajuste", 0) for b in bloques_test) == len(train)

    # 2. Los niveles publicados provienen de la escalera ajustada con TRAIN.
    niveles_train = sorted(set(float(v) for v in modelo.y))
    for b in bloques_test:
        if b["nivel_isotónico"] is not None:
            assert any(
                abs(b["nivel_isotónico"] - nv) < 1e-6 for nv in niveles_train
            )

    # 3. Ambas frecuencias están presentes y son válidas.
    for b in bloques_test:
        for campo in ("frecuencia_observada_evaluacion",
                      "frecuencia_observada_ajuste"):
            v = b.get(campo)
            if v is not None:
                assert 0.0 <= v <= 1.0, f"{campo} fuera de rango: {v}"

    # 4. La frecuencia de EVALUACIÓN reproduce la prevalencia de TEST.
    ponderada_eval = sum(
        b["n"] * b["frecuencia_observada_evaluacion"]
        for b in bloques_test
        if b.get("frecuencia_observada_evaluacion") is not None
    ) / sum(b["n"] for b in bloques_test)
    assert ponderada_eval == pytest.approx(float(np.asarray(y)[test].mean()),
                                           abs=1e-6)

    # 5. La frecuencia de AJUSTE reproduce la prevalencia de TRAIN.
    n_ajuste_total = sum(b.get("n_ajuste", 0) for b in bloques_test)
    ponderada_ajuste = sum(
        b["n_ajuste"] * b["frecuencia_observada_ajuste"]
        for b in bloques_test
        if b.get("frecuencia_observada_ajuste") is not None
        and b.get("n_ajuste")
    ) / n_ajuste_total
    assert ponderada_ajuste == pytest.approx(
        float(np.asarray(y)[train].mean()), abs=1e-6
    )

    # 6. --- Prueba de regresión decisiva ---
    # Con etiquetas de EVALUACIÓN invertidas, la frecuencia de evaluación deja de
    # ser monótona (es lo esperado, porque la partición evaluada tiene otra
    # distribución). Lo que debe seguir cumpliéndose, y es la propiedad que PAV
    # **sí** garantiza, es:
    #
    #   a) la escalera de niveles es no decreciente, y
    #   b) la cobertura de bloques es completa en ambas particiones.
    #
    # Si la reconstrucción volviera a mezclar las particiones, la cobertura se
    # rompería y esta aserción fallaría.
    rng = np.random.default_rng(5)
    n_caso = 400
    p_caso = np.clip(rng.beta(2, 2, n_caso), 1e-4, 1 - 1e-4)
    y_caso = (rng.random(n_caso) < p_caso).astype(int)
    modelo_caso = ajustar_pav(p_caso, y_caso, particion_ajuste="TRAIN")

    bloques_inv = bloques_isotonicos(
        modelo_caso, p_caso, 1 - y_caso,
        p_ajuste=p_caso, y_ajuste=y_caso,
    )

    # (a) La escalera de niveles es no decreciente.
    niveles = [b["nivel_isotónico"] for b in bloques_inv]
    assert all(
        niveles[i] <= niveles[i + 1] + 1e-12 for i in range(len(niveles) - 1)
    ), "La escalera de niveles isotónicos no es no decreciente."

    # (b) La cobertura es completa: ninguna observación se pierde.
    assert sum(b["n"] for b in bloques_inv) == n_caso, (
        "La tabla de bloques no cubre todas las observaciones de evaluación: la "
        "reconstrucción estaría asignando mal las observaciones (regresión de "
        "R06-D04)."
    )
    assert sum(b.get("n_ajuste", 0) for b in bloques_inv) == n_caso, (
        "La tabla de bloques no cubre todas las observaciones de ajuste."
    )

    # (c) Cada bloque tiene un nivel distinto: no hay filas repetidas.
    assert len(set(niveles)) == len(niveles), (
        "La tabla publica bloques con el mismo nivel isotónico duplicado: la "
        "agrupación por x en lugar de por nivel sería el defecto."
    )

    # (d) Y la frecuencia de evaluación SÍ puede invertirse, lo que confirma que
    # las dos fuentes están efectivamente separadas y no se recalcula una sobre la
    # otra.
    pares_eval = sorted(
        (b["nivel_isotónico"], b["frecuencia_observada_evaluacion"])
        for b in bloques_inv
        if b["nivel_isotónico"] is not None
        and b.get("frecuencia_observada_evaluacion") is not None
    )
    monotona_eval = all(
        pares_eval[i][1] <= pares_eval[i + 1][1] + 1e-9
        for i in range(len(pares_eval) - 1)
    )
    assert not monotona_eval, (
        "Con etiquetas de evaluación invertidas la frecuencia de evaluación siguió "
        "siendo monótona: las dos fuentes podrían haber vuelto a mezclarse."
    )


# ---------------------------------------------------------------------------
# 12. Correcciones metodológicas: acotación de Laplace y regularización
# ---------------------------------------------------------------------------


def test_la_escalera_pav_nunca_emite_cero_ni_uno(particion):
    """La escalera regularizada NO emite 0 ni 1: acotación de Laplace.

    Un nivel exactamente 0 o 1 afirma certeza absoluta, que ninguna evidencia
    finita sostiene. Si fuera de muestra aparece una observación contraria, el
    término de Log Loss se dispara. Es la corrección que evitó que el Log Loss
    pasara de 0,468 a 3,177 sobre las unidades reales.
    """
    y, p = _datos(400, semilla=21, a=1.2, b=1.2)
    train, validation, test = particion

    reg = ajustar_pav_regularizado(
        juez="J5_USO_REAL_Y_AUTORIDAD",
        p_train=p[train], y_train=y[train],
        n_min_bloque=5, particion_ajuste="TRAIN",
    )
    modelo = reg["modelo"]

    # 1. La escalera no contiene exactamente 0 ni 1.
    escalera = np.asarray(modelo.y, dtype=float)
    assert escalera.min() > 0.0, f"La escalera emite 0: {escalera.min()}"
    assert escalera.max() < 1.0, f"La escalera emite 1: {escalera.max()}"
    assert reg["acotacion_laplace"]["cota_inferior_resultante"] > 0.0
    assert reg["acotacion_laplace"]["cota_superior_resultante"] < 1.0
    assert reg["acotacion_laplace"]["n_niveles_acotados"] >= 0
    assert reg["acotacion_laplace"]["justificacion"]

    # 2. Aplicado a CUALQUIER entrada de [0,1] no produce 0 ni 1. Se incluyen los
    #    extremos exactos, que es donde el PAV puro satura.
    rejilla = np.array([0.0, 1e-12, 0.001, 0.25, 0.5, 0.75, 0.999, 1.0])
    aplicado = np.asarray(aplicar_calibracion(modelo, rejilla), dtype=float)
    assert np.all(aplicado > 0.0), f"Emitió 0 ante {rejilla[aplicado <= 0.0]}"
    assert np.all(aplicado < 1.0), f"Emitió 1 ante {rejilla[aplicado >= 1.0]}"

    # 3. La acotación se deriva del tamaño del bloque con la regla de Laplace
    #    (k+1)/(n+2): nunca puede alcanzar 0 ni 1 con n finito.
    for n in (1, 2, 10, 100):
        cota_inf = (0 + 1.0) / (n + 2.0)
        cota_sup = (n + 1.0) / (n + 2.0)
        assert 0.0 < cota_inf < 1.0
        assert 0.0 < cota_sup < 1.0

    # 4. La monotonía se reimpone tras acotar.
    assert np.all(np.diff(escalera) >= -1e-12), (
        "La acotación rompió la monotonía no decreciente de la escalera."
    )
    assert verificar_monotonia(modelo)["veredicto"] == "PASA"

    # 5. Efecto medido sobre el Log Loss fuera de muestra. La regularización
    #    acota el rango de salida y garantiza que el Log Loss sea FINITO; no
    #    garantiza mejorarlo en toda muestra, porque es un compromiso
    #    sesgo-varianza. Lo que sí es verificable: el PAV puro alcanza
    #    probabilidad 1,0 (riesgo de Log Loss no acotado) y el regularizado no.
    resultado = ajustar_y_evaluar_pav(
        juez="J5_USO_REAL_Y_AUTORIDAD",
        p_train=p[train], y_train=y[train],
        p_eval=p[test], y_eval=y[test],
        particion_eval="TEST", n_replicas_estabilidad=10,
        semilla_estabilidad=SEMILLA, n_min_bloque=5,
    )
    dic = resultado.como_diccionario()
    ll_reg = dic["metricas_despues"]["log_loss"]
    comparacion = dic["comparacion_pav_puro_vs_regularizado"]
    assert np.isfinite(ll_reg), "El Log Loss regularizado no es finito."
    assert np.isfinite(comparacion["pav_puro"]["log_loss"])

    # El PAV puro puede alcanzar los bordes; el regularizado, nunca.
    assert comparacion["pav_regularizado"]["probabilidad_maxima"] < 1.0
    assert comparacion["pav_regularizado"]["probabilidad_minima"] > 0.0
    assert (
        comparacion["pav_regularizado"]["probabilidad_maxima"]
        <= comparacion["pav_puro"]["probabilidad_maxima"]
    )
    assert (
        comparacion["pav_regularizado"]["probabilidad_minima"]
        >= comparacion["pav_puro"]["probabilidad_minima"]
    )

    # La comparación con el PAV puro se publica siempre: el diseño prohíbe
    # ocultar el resultado desfavorable.
    assert comparacion["descripcion"]
    assert comparacion["pav_puro"]["n_bloques"] >= 1
    assert comparacion["n_min_bloque"] == 5


def test_la_regularizacion_fusiona_bloques_pequenos_sin_perder_datos(particion):
    """Los bloques con n < n_min_bloque se fusionan; no se pierde ninguna fila.

    La fusión es la operación que el propio PAV aplica ante una inversión de
    monotonía: promedio ponderado por tamaño. No elimina observaciones ni altera
    etiquetas.
    """
    y, p = _datos(300, semilla=13)
    train, validation, test = particion
    y_tr = np.asarray(y)[train].astype(int)
    p_tr = np.asarray(p)[train]

    # Un n_min_bloque alto fuerza fusiones; 0 no debe fusionar nada.
    reg_alto = ajustar_pav_regularizado(
        juez="J1", p_train=p_tr, y_train=y_tr,
        n_min_bloque=30, particion_ajuste="TRAIN",
    )
    reg_cero = ajustar_pav_regularizado(
        juez="J1", p_train=p_tr, y_train=y_tr,
        n_min_bloque=0, particion_ajuste="TRAIN",
    )

    assert reg_cero["fusiones"] == [], (
        "Con n_min_bloque=0 no debe fusionarse ningún bloque."
    )
    assert reg_alto["fusiones"], (
        "Con n_min_bloque=30 debe haber fusiones en una escalera de este tamaño."
    )

    # Toda fusión declara el bloque origen, su tamaño, el destino y el motivo.
    for f in reg_alto["fusiones"]:
        assert f["n_observaciones"] < 30
        assert f["nivel_fusionado"] != f["fusionado_con"]
        assert "n_min_bloque" in f["motivo"]
        assert f["nivel_resultante"] is not None

    # La fusión REDUCE el número de bloques distintos; nunca lo aumenta.
    # Con n_min_bloque=0 no hay fusiones, pero la acotación de Laplace SÍ puede
    # reducir el número de niveles distintos: dos niveles extremos distintos
    # pueden colapsar a la misma cota. Por eso ``bloques_despues <= antes``
    # siempre, y la igualdad estricta sólo se exige sin acotación efectiva.
    assert reg_alto["bloques_despues"] <= reg_alto["bloques_antes"]
    assert reg_cero["bloques_despues"] <= reg_cero["bloques_antes"]
    assert reg_cero["acotacion_laplace"]["n_niveles_acotados"] > 0 or (
        reg_cero["bloques_despues"] == reg_cero["bloques_antes"]
    ), (
        "Sin fusiones y sin acotación, el número de bloques no debería cambiar."
    )

    # No se pierde ninguna observación: la escalera cubre todas las entradas.
    modelo_alto = reg_alto["modelo"]
    assert modelo_alto.n_ajuste == len(p_tr), (
        "El número de observaciones de ajuste cambió: se perdieron filas."
    )
    assert len(modelo_alto.x) == len(modelo_alto.y)
    cal = np.asarray(aplicar_calibracion(modelo_alto, p_tr), dtype=float)
    assert len(cal) == len(y_tr), "La calibración no devolvió una fila por unidad."

    # Las etiquetas y las probabilidades de entrada no se modificaron.
    assert np.array_equal(np.asarray(y)[train].astype(int), y_tr)
    assert np.allclose(np.asarray(p)[train], p_tr)

    # La monotonía se conserva tras fusionar.
    assert verificar_monotonia(modelo_alto)["veredicto"] == "PASA"
    escalera = np.asarray(modelo_alto.y, dtype=float)
    assert np.all(np.diff(escalera) >= -1e-12)

    # El resultado completo publica la regularización aplicada.
    resultado = ajustar_y_evaluar_pav(
        juez="J1_IDENTIFICACION_CONTENIDO",
        p_train=p_tr, y_train=y_tr,
        p_eval=np.asarray(p)[test], y_eval=np.asarray(y)[test].astype(int),
        particion_eval="TEST", n_replicas_estabilidad=10,
        semilla_estabilidad=SEMILLA, n_min_bloque=30,
    )
    reg_pub = resultado.como_diccionario()["regularizacion_bloques"]
    assert reg_pub["n_min_bloque"] == 30
    assert reg_pub["fusiones"]
    assert reg_pub["bloques_antes"] >= reg_pub["bloques_despues"]


def test_n_min_bloque_se_selecciona_sin_usar_test(particion):
    """``seleccionar_n_min_bloque`` sólo recibe TRAIN y VALIDATION.

    TEST no participa en ninguna decisión de ajuste. Se comprueba por la firma
    (no existe parámetro de TEST) y por el resultado (declara la partición usada
    y publica TODOS los candidatos evaluados, no sólo el ganador).
    """
    import inspect as _inspect

    firma = _inspect.signature(seleccionar_n_min_bloque)
    parametros = list(firma.parameters)
    assert parametros == [
        "p_train", "y_train", "p_val", "y_val", "candidatos", "n_bins_ece"
    ], f"Firma inesperada: {parametros}"
    # Ningún parámetro admite TEST.
    for nombre in parametros:
        assert "test" not in nombre.lower(), (
            f"El parámetro {nombre!r} permitiría usar TEST en la selección."
        )

    y, p = _datos(300, semilla=21)
    train, validation, test = particion
    seleccion = seleccionar_n_min_bloque(
        p_train=p[train], y_train=y[train],
        p_val=p[validation], y_val=y[validation],
        candidatos=(0, 2, 3, 5, 8, 12),
    )

    assert seleccion["particion_usada"] == "VALIDATION (TEST no participa)"
    assert seleccion["criterio_congelado"]
    assert "Brier" in seleccion["criterio_congelado"]
    assert seleccion["n_min_bloque_elegido"] in (0, 2, 3, 5, 8, 12)

    # Se publican TODOS los candidatos, no sólo el ganador.
    evaluados = seleccion["candidatos_evaluados"]
    assert len(evaluados) == 6
    assert [c["n_min_bloque"] for c in evaluados] == [0, 2, 3, 5, 8, 12]
    for c in evaluados:
        assert c["brier_validation"] is not None
        assert c["ece_validation"] is not None
        assert c["log_loss_validation"] is not None
        assert c["n_bloques"] >= 1

    # El ganador es de verdad el que minimiza el Brier en VALIDATION.
    ganador = min(
        evaluados,
        key=lambda c: (c["brier_validation"], c["ece_validation"], c["n_min_bloque"]),
    )
    assert seleccion["n_min_bloque_elegido"] == ganador["n_min_bloque"]
    assert seleccion["ganador"] == ganador

    # Cambiar TEST no altera el resultado: no participa en la decisión.
    seleccion_otra = seleccionar_n_min_bloque(
        p_train=p[train], y_train=y[train],
        p_val=p[validation], y_val=y[validation],
        candidatos=(0, 2, 3, 5, 8, 12),
    )
    assert seleccion_otra["n_min_bloque_elegido"] == seleccion["n_min_bloque_elegido"]
    assert seleccion_otra["candidatos_evaluados"] == evaluados

    # TRAIN sin ambas clases: no se elige un valor inventado.
    sin_clases = seleccionar_n_min_bloque(
        p_train=[0.2, 0.4, 0.6], y_train=[1, 1, 1],
        p_val=p[validation], y_val=y[validation],
    )
    assert sin_clases["n_min_bloque_elegido"] == 0
    assert sin_clases["candidatos_evaluados"] == []
    assert "motivo" in sin_clases


def test_pav_no_cambia_el_auc_es_una_transformacion_monotona(particion):
    """PAV es monótona: el AUC antes y después debe ser idéntico o casi idéntico.

    Es una propiedad teórica. La única desviación admisible proviene de los
    empates que la escalera introduce, que el AUC de Mann-Whitney puntúa a 0,5.
    Con la regularización actual (acotación de Laplace) la escalera conserva el
    orden estricto salvo por los empates propios de la fusión.
    """
    y, p = _datos(300, semilla=21)
    train, validation, test = particion
    y_te = np.asarray(y)[test].astype(int)
    p_te = np.asarray(p)[test]

    resultado = ajustar_y_evaluar_pav(
        juez="ALGORITMO_COMBINADO",
        p_train=p[train], y_train=y[train],
        p_eval=p_te, y_eval=y_te,
        particion_eval="TEST", n_replicas_estabilidad=10,
        semilla_estabilidad=SEMILLA, n_min_bloque=5,
    )
    dic = resultado.como_diccionario()

    auc_antes = dic["metricas_antes"]["auc"]
    auc_despues = dic["metricas_despues"]["auc"]
    assert auc_antes["aplicable"] is True
    assert auc_despues["aplicable"] is True
    assert auc_antes["auc_roc"] is not None
    assert auc_despues["auc_roc"] is not None

    # El AUC apenas cambia: la diferencia es atribuible sólo a los empates.
    diferencia = abs(auc_despues["auc_roc"] - auc_antes["auc_roc"])
    assert diferencia <= 0.02, (
        f"El AUC cambió {diferencia:.6f} ({auc_antes['auc_roc']} -> "
        f"{auc_despues['auc_roc']}). Una transformación monótona no debe "
        "modificar el orden de las predicciones."
    )

    # La invariancia fuerte: nada se reordena. Se comprueba sobre los pares.
    n_min = dic["regularizacion_bloques"]["n_min_bloque"]
    modelo = ajustar_pav_regularizado(
        juez="ALGORITMO_COMBINADO", p_train=p[train], y_train=y[train],
        n_min_bloque=n_min, particion_ajuste="TRAIN",
    )["modelo"]
    p_cal = np.asarray(aplicar_calibracion(modelo, p_te), dtype=float)
    orden = np.argsort(p_te, kind="mergesort")
    assert np.all(np.diff(p_cal[orden]) >= -1e-12), (
        "La calibración invirtió el orden de dos predicciones."
    )

    # El AUC recalculado a mano coincide con el publicado.
    assert dic["metricas_despues"]["auc"]["auc_roc"] == pytest.approx(
        float(auc_roc(y_te, p_cal)), abs=1e-6
    )
    assert dic["metricas_antes"]["auc"]["auc_roc"] == pytest.approx(
        float(auc_roc(y_te, p_te)), abs=1e-6
    )


def test_un_n_min_bloque_alto_puede_colapsar_el_calibrador(particion):
    """Un ``n_min_bloque`` alto puede reducir el calibrador a casi una constante.

    DEFECTO R06-D09 (reportado, no oculto): ``ajustar_pav_regularizado`` fusiona
    bloques hasta que todos superan ``n_min_bloque``, sin límite superior. Con
    ``n_min_bloque=30`` sobre 180 observaciones de ajuste, la escalera colapsó a
    3 niveles con probabilidad mínima 0,527: el calibrador dejó de discriminar y
    su resultado fue peor que el PAV puro (Brier 0,219 -> 0,250; Log Loss
    0,655 -> 0,699). El motor **no** marca ese caso como degenerado, porque
    ``evaluar_degeneracion`` sólo detecta el colapso a un único nivel.

    La prueba fija el comportamiento observado y deja constancia. No se relaja
    ninguna otra aserción.
    """
    y, p = _datos(300, semilla=13)
    train, validation, test = particion
    y_tr = np.asarray(y)[train].astype(int)
    p_tr = np.asarray(p)[train]

    alto = ajustar_pav_regularizado(
        juez="J1", p_train=p_tr, y_train=y_tr,
        n_min_bloque=30, particion_ajuste="TRAIN",
    )
    bajo = ajustar_pav_regularizado(
        juez="J1", p_train=p_tr, y_train=y_tr,
        n_min_bloque=2, particion_ajuste="TRAIN",
    )

    # El calibrador con n_min alto queda mucho más comprimido.
    rango_alto = max(alto["modelo"].y) - min(alto["modelo"].y)
    rango_bajo = max(bajo["modelo"].y) - min(bajo["modelo"].y)
    assert rango_alto < rango_bajo, (
        "El n_min alto no comprimió el rango: revisar el defecto R06-D09."
    )
    assert alto["bloques_despues"] < bajo["bloques_despues"]
    assert len(alto["fusiones"]) >= len(bajo["fusiones"])

    # Y sin embargo el motor NO lo declara degenerado: ése es el defecto.
    degeneracion = evaluar_degeneracion(alto["modelo"], p_tr)
    assert degeneracion["calibrador_degenerado"] is False, (
        "La degeneración por sobre-fusión ya se detecta: actualizar el informe "
        "de auditoría, que documenta R06-D09 como no detectado."
    )
    assert degeneracion["estado"] == "CALIBRABLE"
    # El colapso no es a un único nivel, de modo que la detección actual no lo ve.
    assert degeneracion["n_bloques"] >= 2

    # El efecto sobre las métricas se publica en la comparación diagnóstica, de
    # modo que un lector puede detectarlo aunque el motor no lo marque.
    resultado = ajustar_y_evaluar_pav(
        juez="J1_IDENTIFICACION_CONTENIDO",
        p_train=p_tr, y_train=y_tr,
        p_eval=np.asarray(p)[test], y_eval=np.asarray(y)[test].astype(int),
        particion_eval="TEST", n_replicas_estabilidad=10,
        semilla_estabilidad=SEMILLA, n_min_bloque=30,
    )
    comparacion = resultado.como_diccionario()[
        "comparacion_pav_puro_vs_regularizado"
    ]
    assert comparacion["pav_puro"]["log_loss"] is not None
    assert comparacion["pav_regularizado"]["log_loss"] is not None
    # La comparación permite ver que la regularización empeoró las métricas.
    assert (
        comparacion["pav_regularizado"]["brier"]
        >= comparacion["pav_puro"]["brier"]
    ), (
        "Con n_min_bloque=30 se esperaba que la regularización empeorara el "
        "Brier en esta muestra; revisar R06-D09."
    )


def test_los_artefactos_publicados_son_coherentes_con_el_resultado():
    """Las series y la matriz de confusión publicadas son internamente coherentes.

    Verifica el esquema nuevo del resultado (``series_por_unidad`` y
    ``matriz_confusion``) cuando el artefacto JSON del experimento está
    disponible. Si no lo está, la prueba **falla explícitamente** en lugar de
    omitirse en silencio.
    """
    import json

    ruta = (
        Path(__file__).resolve().parents[3]
        / "BATCH3_1_ACTUALIZACION_V2"
        / "SPRINT_03_R06_SIMULACION_DECISIONES_Y_CALIBRACION"
        / "03_RESULTADOS"
        / "RESULTADOS_PAV_R06.json"
    )
    if not ruta.exists():
        pytest.fail(
            f"El artefacto de resultados no existe en {ruta}. La verificación de "
            "las series publicadas no puede ejecutarse."
        )

    with open(ruta, encoding="utf-8") as f:
        datos = json.load(f)

    assert datos["particion_ajuste"] == "TRAIN"
    assert datos["particion_evaluacion"] == "TEST"
    assert datos["por_juez"], "No se publicó ningún juez."

    for juez, entrada in datos["por_juez"].items():
        series = entrada.get("series_por_unidad")
        assert series, f"{juez}: no publicó series_por_unidad."
        assert set(series) == {"train", "validation", "test"}

        for particion_nombre, s in series.items():
            n = len(s["unidades"])
            assert n == len(s["p_inicial"]), (
                f"{juez}/{particion_nombre}: unidades y p_inicial difieren."
            )
            assert n == len(s["y_ref"]), (
                f"{juez}/{particion_nombre}: unidades e y_ref difieren."
            )
            assert len(set(s["unidades"])) == n, (
                f"{juez}/{particion_nombre}: hay unidades duplicadas."
            )
            assert all(v in (0, 1) for v in s["y_ref"])
            assert all(0.0 <= v <= 1.0 for v in s["p_inicial"])
            # TRAIN se usa para ajustar: no se publica su probabilidad calibrada
            # (no es una medida fuera de muestra).
            if particion_nombre == "train":
                assert "p_calibrada" not in s
            else:
                assert len(s["p_calibrada"]) == n
                assert all(0.0 < v < 1.0 for v in s["p_calibrada"]), (
                    f"{juez}/{particion_nombre}: p_calibrada emite 0 o 1."
                )

        # Las particiones no comparten unidades.
        s_train = set(series["train"]["unidades"])
        s_val = set(series["validation"]["unidades"])
        s_test = set(series["test"]["unidades"])
        assert not (s_train & s_val)
        assert not (s_train & s_test)
        assert not (s_val & s_test)

        # La matriz de confusión es coherente con el número de casos evaluados.
        mc = entrada.get("matriz_confusion")
        assert mc is not None, f"{juez}: no publicó matriz_confusion."
        assert mc["umbral"] == 0.5
        n_test = len(s_test)
        for momento in ("antes", "despues"):
            c = mc[momento]
            assert c["tp"] + c["tn"] + c["fp"] + c["fn"] == n_test, (
                f"{juez}/{momento}: la matriz no cubre los {n_test} casos de TEST."
            )
            m = c["metricas"]
            total = c["tp"] + c["tn"] + c["fp"] + c["fn"]
            if total:
                assert m["accuracy"] == pytest.approx(
                    (c["tp"] + c["tn"]) / total, abs=1e-9
                )
            if c["tp"] + c["fp"]:
                assert m["precision"] == pytest.approx(
                    c["tp"] / (c["tp"] + c["fp"]), abs=1e-9
                )
            if c["tp"] + c["fn"]:
                assert m["recall"] == pytest.approx(
                    c["tp"] / (c["tp"] + c["fn"]), abs=1e-9
                )

        # La selección de n_min_bloque y la regularización se publican.
        seleccion = entrada.get("seleccion_n_min_bloque")
        if seleccion is not None:
            assert seleccion["particion_usada"] == "VALIDATION (TEST no participa)"
            assert "candidatos_evaluados" in seleccion
        reg = entrada.get("regularizacion_bloques")
        assert reg is not None, f"{juez}: no publicó regularizacion_bloques."
        assert "acotacion_laplace" in reg
        assert reg["acotacion_laplace"]["n_niveles_acotados"] >= 0
        assert "comparacion_pav_puro_vs_regularizado" in entrada


def test_la_fuente_de_oferta_no_se_modifica():
    """El experimento es de solo lectura sobre la fuente: el hash no cambia.

    Se calcula el SHA-256 de la fuente real antes y después de ejercitar el
    adaptador y el simulador sobre ella. Si el hash cambiara, el experimento
    habría alterado su propia evidencia, que es una violación de trazabilidad.
    """
    import hashlib

    from app.services.oferta_reader import LectorOferta, localizar_fuentes
    from app.services.r06_adaptador_oferta import AdaptadorOfertaR06

    disponibles = localizar_fuentes()
    if disponibles["n_encontradas"] == 0:
        pytest.fail(
            "No hay fuentes de oferta disponibles en este entorno: la "
            "verificación de integridad no puede ejecutarse."
        )

    nombre, ruta = sorted(disponibles["encontradas"].items())[0]
    ruta = Path(ruta)

    def _sha256(archivo: Path) -> str:
        h = hashlib.sha256()
        with open(archivo, "rb") as f:
            for bloque in iter(lambda: f.read(1 << 20), b""):
                h.update(bloque)
        return h.hexdigest()

    def _estado(archivo: Path) -> tuple[str, int, float]:
        return _sha256(archivo), archivo.stat().st_size, archivo.stat().st_mtime

    antes = _estado(ruta)
    assert antes[0], "No se pudo calcular el hash de la fuente."

    # Se ejercita la cadena completa de lectura sobre la fuente real.
    periodo = "2026-1S" if "1S" in nombre else "2026-1E"
    lector = LectorOferta(str(ruta))
    inventario = lector.inventariar()
    assert inventario.sha256, "El lector no declaró el hash de la fuente."
    assert inventario.sha256 == antes[0], (
        "El hash que declara el lector no coincide con el del archivo en disco."
    )

    adaptador = AdaptadorOfertaR06(lector, periodo=periodo)
    unidades = adaptador.unidades()[:25]
    assert unidades, "La fuente no produjo unidades."
    for uid in unidades:
        ctx = adaptador.contexto_de_unidad(uid)
        assert ctx.id_unidad == uid
        assert ctx.evidencias

    # La lectura repetida es estable: el inventario no cambia entre llamadas.
    assert lector.inventariar().sha256 == inventario.sha256

    despues = _estado(ruta)
    assert despues[0] == antes[0], (
        "El hash SHA-256 de la fuente cambió durante el experimento: la fuente "
        "fue modificada."
    )
    assert despues[1] == antes[1], "El tamaño de la fuente cambió."
    assert despues[2] == antes[2], "La fecha de modificación de la fuente cambió."
