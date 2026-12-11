"""Evaluación del discriminador de R07.

Calcula discriminación, calibración e incertidumbre, y **separa** las tres
propiedades. Un modelo puede mejorar Brier, ECE o Log Loss sin mejorar el AUC:
calibrar no es discriminar.

Toda tabla publica las referencias obligatorias
-----------------------------------------------

* Azar (AUC 0,50).
* Predictor constante (la prevalencia).
* Prevalencia de la muestra.
* Mejor juez individual.
* Algoritmo combinado.
* Algoritmo mejorado.

Una métrica no aplicable se explica; **nunca** se sustituye por cero.
"""

from __future__ import annotations

from typing import Any, Sequence

import numpy as np

from .contratos import ETIQUETA_ESCENARIO_A, ETIQUETA_ESCENARIO_B

#: Referencias obligatorias que acompañan a toda tabla de métricas.
REFERENCIAS_OBLIGATORIAS: tuple[str, ...] = (
    "AZAR",
    "PREDICTOR_CONSTANTE",
    "PREVALENCIA_MUESTRA",
    "MEJOR_JUEZ_INDIVIDUAL",
    "ALGORITMO_COMBINADO",
    "ALGORITMO_MEJORADO",
)


def auc_mann_whitney(y: Sequence[int], p: Sequence[float]) -> float | None:
    """AUC por el estadístico de Mann-Whitney, con empates a 0,5.

    Devuelve ``None`` si alguna clase está ausente: no se publica un cero donde
    la métrica no es calculable.
    """
    y = np.asarray(y, dtype=int)
    p = np.asarray(p, dtype=float)
    pos, neg = p[y == 1], p[y == 0]
    if len(pos) == 0 or len(neg) == 0:
        return None
    gt = (pos[:, None] > neg[None, :]).sum()
    eq = (pos[:, None] == neg[None, :]).sum()
    return float((gt + 0.5 * eq) / (len(pos) * len(neg)))


def pr_auc(y: Sequence[int], p: Sequence[float]) -> dict[str, Any]:
    """Área bajo precision-recall, junto con su tasa base.

    El PR-AUC **debe** compararse con la tasa base (la prevalencia). Un PR-AUC de
    0,85 con prevalencia 0,85 no indica capacidad discriminativa alguna: es lo
    que produce un clasificador sin información.
    """
    y = np.asarray(y, dtype=int)
    p = np.asarray(p, dtype=float)
    if len(np.unique(y)) < 2:
        return {
            "valor": None,
            "tasa_base": None,
            "motivo": "Se requiere más de una clase para calcular PR-AUC.",
        }
    orden = np.argsort(-p)
    y_ord = y[orden]
    tp = np.cumsum(y_ord)
    fp = np.cumsum(1 - y_ord)
    precision = tp / np.maximum(tp + fp, 1)
    recall = tp / max(int(y.sum()), 1)
    # Integración por el método del trapecio sobre la curva recall-precisión.
    recall_prev = np.concatenate([[0.0], recall])
    prec_prev = np.concatenate([[precision[0]], precision])
    area = float(np.trapezoid(prec_prev, recall_prev))
    tasa_base = float(y.mean())
    return {
        "valor": round(area, 6),
        "tasa_base": round(tasa_base, 6),
        "mejora_sobre_tasa_base": round(area - tasa_base, 6),
        "interpretacion": (
            "El PR-AUC debe leerse contra la tasa base. Una diferencia pequeña "
            "indica que el modelo no aporta separación sobre la prevalencia."
        ),
    }


def evaluar_binario(
    y: Sequence[int],
    p: Sequence[float],
    *,
    umbral: float = 0.5,
    n_bins: int = 10,
) -> dict[str, Any]:
    """Calcula el bloque completo de métricas para una lista de predicciones.

    Discriminación y calibración se devuelven en bloques **separados** para que
    no puedan confundirse.
    """
    y = np.asarray(y, dtype=int)
    p = np.asarray(p, dtype=float)
    n = len(y)

    if n == 0:
        return {"no_calculable": "No hay observaciones."}

    auc = auc_mann_whitney(y, p)
    prauc = pr_auc(y, p)

    y_hat = (p >= umbral).astype(int)
    tp = int(((y == 1) & (y_hat == 1)).sum())
    tn = int(((y == 0) & (y_hat == 0)).sum())
    fp = int(((y == 0) & (y_hat == 1)).sum())
    fn = int(((y == 1) & (y_hat == 0)).sum())

    sens = tp / (tp + fn) if (tp + fn) else None
    espec = tn / (tn + fp) if (tn + fp) else None
    prec = tp / (tp + fp) if (tp + fp) else None
    bal = (sens + espec) / 2 if (sens is not None and espec is not None) else None
    f1 = (
        2 * prec * sens / (prec + sens)
        if (prec is not None and sens is not None and (prec + sens) > 0)
        else None
    )
    den = np.sqrt(float((tp + fp) * (tp + fn) * (tn + fp) * (tn + fn)))
    mcc = ((tp * tn - fp * fn) / den) if den > 0 else None

    brier = float(np.mean((p - y) ** 2))
    pc = np.clip(p, 1e-15, 1 - 1e-15)
    logloss = float(-np.mean(y * np.log(pc) + (1 - y) * np.log(1 - pc)))
    ece_val, ece_detalle = _ece(y, p, n_bins=n_bins)

    # Línea base constante: predecir siempre la prevalencia observada.
    prev = float(y.mean())
    brier_const = float(np.mean((prev - y) ** 2))
    pc2 = min(max(prev, 1e-15), 1 - 1e-15)
    logloss_const = float(-np.mean(y * np.log(pc2) + (1 - y) * np.log(1 - pc2)))

    return {
        "n": n,
        "n_positivos": int((y == 1).sum()),
        "n_negativos": int((y == 0).sum()),
        "prevalencia": round(prev, 6),
        "discriminacion": {
            "auc_roc": None if auc is None else round(auc, 6),
            "auc_azar": 0.5,
            "auc_sobre_azar": None if auc is None else round(auc - 0.5, 6),
            "pr_auc": prauc,
            "balanced_accuracy": None if bal is None else round(bal, 6),
            "precision": None if prec is None else round(prec, 6),
            "recall": None if sens is None else round(sens, 6),
            "f1": None if f1 is None else round(f1, 6),
            "mcc": None if mcc is None else round(mcc, 6),
            "matriz_confusion": {"tp": tp, "tn": tn, "fp": fp, "fn": fn},
        },
        "calibracion": {
            "brier": round(brier, 6),
            "brier_linea_base_constante": round(brier_const, 6),
            "mejora_sobre_constante": round(brier_const - brier, 6),
            "log_loss": round(logloss, 6),
            "log_loss_linea_base_constante": round(logloss_const, 6),
            "ece": None if ece_val is None else round(ece_val, 6),
            "n_bins": n_bins,
            "detalle_ece": ece_detalle,
        },
        "advertencia": (
            "Discriminación y calibración son propiedades distintas. Un AUC "
            "alto no implica buena calibración, ni un ECE bajo implica "
            "capacidad discriminativa."
        ),
    }


def _ece(
    y: np.ndarray, p: np.ndarray, *, n_bins: int = 10
) -> tuple[float | None, list[dict[str, Any]]]:
    """Expected Calibration Error con bins uniformes.

    Publica el detalle por bloque: tamaño, confianza media, precisión observada,
    diferencia y contribución. No se ocultan bloques pequeños: se identifican.
    """
    if len(y) == 0:
        return None, []
    bordes = np.linspace(0.0, 1.0, n_bins + 1)
    idx = np.clip(np.digitize(p, bordes[1:-1]), 0, n_bins - 1)
    total = 0.0
    detalle: list[dict[str, Any]] = []
    for b in range(n_bins):
        m = idx == b
        nk = int(m.sum())
        if nk == 0:
            detalle.append({
                "bloque": b, "n": 0, "confianza_media": None,
                "frecuencia_observada": None, "diferencia_absoluta": None,
                "peso": 0.0, "contribucion": 0.0,
            })
            continue
        conf = float(p[m].mean())
        frec = float(y[m].mean())
        dif = abs(frec - conf)
        peso = nk / len(y)
        contrib = peso * dif
        total += contrib
        detalle.append({
            "bloque": b,
            "n": nk,
            "confianza_media": round(conf, 6),
            "frecuencia_observada": round(frec, 6),
            "diferencia_absoluta": round(dif, 6),
            "peso": round(peso, 6),
            "contribucion": round(contrib, 6),
        })
    return float(total), detalle


def comparar_recall_at_k(
    y: Sequence[int], p: Sequence[float], *, k: float = 0.10
) -> dict[str, Any]:
    """Recall en el decil de mayor probabilidad.

    Medida operativa útil cuando el uso previsto es priorizar revisión humana:
    indica qué fracción de los positivos se captura revisando solo el k por
    ciento de mayor riesgo.
    """
    y = np.asarray(y, dtype=int)
    p = np.asarray(p, dtype=float)
    if len(y) == 0 or y.sum() == 0:
        return {"k": k, "recall_at_k": None, "motivo": "No hay positivos."}
    n_top = max(1, int(round(k * len(y))))
    orden = np.argsort(-p)[:n_top]
    capturados = int(y[orden].sum())
    return {
        "k": k,
        "n_revisadas": n_top,
        "positivos_capturados": capturados,
        "positivos_totales": int(y.sum()),
        "recall_at_k": round(capturados / int(y.sum()), 6),
        "precision_at_k": round(capturados / n_top, 6),
    }


def tabla_referencias(
    y: Sequence[int],
    predicciones: dict[str, Sequence[float]],
    *,
    escenario: str,
) -> dict[str, Any]:
    """Construye la tabla comparativa con las referencias obligatorias.

    Añade automáticamente la línea base aleatoria y la constante, para que
    ninguna tabla pueda publicarse sin término de comparación.
    """
    y = np.asarray(y, dtype=int)
    n = len(y)
    azar = np.full(n, 0.5)
    prev = float(y.mean()) if n else 0.5
    constante = np.full(n, prev)

    completo = dict(predicciones)
    completo.setdefault("AZAR", azar)
    completo.setdefault("PREDICTOR_CONSTANTE", constante)

    filas: dict[str, Any] = {}
    for nombre, p in completo.items():
        filas[nombre] = evaluar_binario(y, p)

    return {
        "escenario": escenario,
        "n": n,
        "prevalencia": round(prev, 6),
        "referencias_obligatorias": list(REFERENCIAS_OBLIGATORIAS),
        "resultados": filas,
        "nota": (
            "Toda fila se compara con el azar (AUC 0,50) y con el predictor "
            "constante (prevalencia). Un AUC cercano a 0,50 indica ausencia de "
            "capacidad discriminativa, con independencia de la calibración."
        ),
    }


def verificar_separacion_escenarios(
    resultados_a: dict[str, Any], resultados_b: dict[str, Any]
) -> dict[str, Any]:
    """Comprueba que los dos escenarios no se agregaron.

    Los resultados del escenario institucional derivado y del benchmark
    sintético **nunca** se suman ni se promedian. Un artefacto que los mezcle es
    un defecto metodológico.
    """
    etiqueta_a = resultados_a.get("escenario")
    etiqueta_b = resultados_b.get("escenario")

    problemas: list[str] = []
    if etiqueta_a != ETIQUETA_ESCENARIO_A:
        problemas.append(f"Escenario A sin etiqueta correcta: {etiqueta_a!r}")
    if etiqueta_b != ETIQUETA_ESCENARIO_B:
        problemas.append(f"Escenario B sin etiqueta correcta: {etiqueta_b!r}")

    return {
        "etiqueta_a": etiqueta_a,
        "etiqueta_b": etiqueta_b,
        "separados": not problemas,
        "problemas": problemas,
        "veredicto": "PASA" if not problemas else "NO_CUMPLE",
        "regla": (
            "Prohibido agregar las métricas de los dos escenarios o presentar "
            "el benchmark sintético como rendimiento sobre la institución."
        ),
    }
