"""Metricas de discriminacion y calibracion para R08.

Separacion conceptual irrenunciable:
    * **Discriminacion** mide si el modelo ORDENA bien. El AUC-ROC y el PR-AUC son
      medidas de orden: PAV, al ser monotono no decreciente, no las altera, de modo
      que ``AUC(p_raw) == AUC(p_calibrada)`` salvo empates.
    * **Clasificacion** (Balanced Accuracy, Macro-F1, MCC, precision, recall,
      matriz de confusion) mide la ACCION resultante de aplicar un umbral. Se
      calcula sobre la senal de decision, que por la regla ``p_decision =
      p_calibrada`` es la probabilidad calibrada, con el umbral seleccionado en
      desarrollo.
    * **Calibracion** (Brier, ECE, Log Loss) mide si las probabilidades
      corresponden a las frecuencias observadas.

PAV calibra: NO garantiza mejorar el AUC. Por eso la discriminacion se reporta
sobre la senal cruda y la calibracion sobre la calibrada, por separado.

Una metrica que no puede calcularse se declara NO_CALCULABLE con su motivo. Nunca
se publica un cero en su lugar.
"""

from __future__ import annotations

import math
from typing import Any, Sequence

NO_CALCULABLE = "NO_CALCULABLE"


def _pares(y: Sequence[int], p: Sequence[float]) -> list[tuple[int, float]]:
    """Filtra pares con etiqueta binaria y probabilidad definida."""
    return [
        (int(yi), float(pi))
        for yi, pi in zip(y, p)
        if yi in (0, 1) and pi is not None and not math.isnan(float(pi))
    ]


# ---------------------------------------------------------------------------
# Discriminacion
# ---------------------------------------------------------------------------


def auc_roc(y: Sequence[int], p: Sequence[float]) -> float | None:
    """AUC-ROC por el estadistico de Mann-Whitney, con manejo de empates.

    Devuelve ``None`` si no hay ambas clases: el AUC no es calculable y publicar
    un cero seria una afirmacion falsa.
    """
    pares = _pares(y, p)
    if not pares:
        return None
    positivos = [pi for yi, pi in pares if yi == 1]
    negativos = [pi for yi, pi in pares if yi == 0]
    if not positivos or not negativos:
        return None

    # Ordenar y asignar rangos promedio a los empates.
    ordenados = sorted(pares, key=lambda t: t[1])
    rangos: list[float] = [0.0] * len(ordenados)
    i = 0
    while i < len(ordenados):
        j = i
        while j + 1 < len(ordenados) and ordenados[j + 1][1] == ordenados[i][1]:
            j += 1
        rango_promedio = (i + j) / 2.0 + 1.0
        for k in range(i, j + 1):
            rangos[k] = rango_promedio
        i = j + 1

    suma_rangos_positivos = sum(
        rangos[idx] for idx, (yi, _) in enumerate(ordenados) if yi == 1
    )
    n1 = len(positivos)
    n0 = len(negativos)
    u = suma_rangos_positivos - n1 * (n1 + 1) / 2.0
    return u / (n1 * n0)


def curva_roc(
    y: Sequence[int], p: Sequence[float], n_puntos: int = 200
) -> dict[str, Any]:
    """Puntos de la curva ROC. Se conservan para poder generar la figura."""
    pares = _pares(y, p)
    if not pares:
        return {"no_calculable": True, "motivo": "sin pares evaluables"}
    positivos = sum(1 for yi, _ in pares if yi == 1)
    negativos = len(pares) - positivos
    if positivos == 0 or negativos == 0:
        return {"no_calculable": True, "motivo": "falta una clase"}

    umbrales = sorted({pi for _, pi in pares}, reverse=True)
    # Submuestreo determinista para no inflar el JSON.
    paso = max(1, len(umbrales) // n_puntos)
    umbrales = umbrales[::paso]

    puntos: list[dict[str, float]] = []
    for umbral in umbrales:
        tp = sum(1 for yi, pi in pares if pi >= umbral and yi == 1)
        fp = sum(1 for yi, pi in pares if pi >= umbral and yi == 0)
        puntos.append(
            {
                "umbral": round(umbral, 6),
                "tpr": round(tp / positivos, 6),
                "fpr": round(fp / negativos, 6),
            }
        )
    puntos.append({"umbral": 0.0, "tpr": 1.0, "fpr": 1.0})
    return {
        "no_calculable": False,
        "puntos": puntos,
        "auc": auc_roc(y, p),
        "n_positivos": positivos,
        "n_negativos": negativos,
    }


def auc_pr(y: Sequence[int], p: Sequence[float]) -> float | None:
    """PR-AUC por interpolacion escalonada (average precision)."""
    pares = _pares(y, p)
    if not pares:
        return None
    positivos = sum(1 for yi, _ in pares if yi == 1)
    if positivos == 0:
        return None

    ordenados = sorted(pares, key=lambda t: t[1], reverse=True)
    tp = 0
    fp = 0
    prev_recall = 0.0
    area = 0.0
    for yi, _ in ordenados:
        if yi == 1:
            tp += 1
        else:
            fp += 1
        recall = tp / positivos
        precision = tp / (tp + fp) if (tp + fp) > 0 else 0.0
        area += precision * (recall - prev_recall)
        prev_recall = recall
    return area


def curva_pr(
    y: Sequence[int], p: Sequence[float], n_puntos: int = 200
) -> dict[str, Any]:
    """Puntos de la curva Precision-Recall, conservados para la figura."""
    pares = _pares(y, p)
    if not pares:
        return {"no_calculable": True, "motivo": "sin pares evaluables"}
    positivos = sum(1 for yi, _ in pares if yi == 1)
    if positivos == 0:
        return {"no_calculable": True, "motivo": "sin positivos"}

    ordenados = sorted(pares, key=lambda t: t[1], reverse=True)
    paso = max(1, len(ordenados) // n_puntos)
    tp = 0
    fp = 0
    puntos: list[dict[str, float]] = []
    for idx, (yi, umbral) in enumerate(ordenados):
        if yi == 1:
            tp += 1
        else:
            fp += 1
        if idx % paso == 0:
            puntos.append(
                {
                    "umbral": round(umbral, 6),
                    "recall": round(tp / positivos, 6),
                    "precision": round(tp / (tp + fp), 6) if (tp + fp) else 0.0,
                }
            )
    return {
        "no_calculable": False,
        "puntos": puntos,
        "auc_pr": auc_pr(y, p),
        "tasa_base": round(positivos / len(pares), 6),
    }


def matriz_confusion(
    y: Sequence[int], y_pred: Sequence[int]
) -> dict[str, Any]:
    """Matriz de confusion binaria."""
    tp = fp = tn = fn = 0
    for yi, pi in zip(y, y_pred):
        if yi == 1 and pi == 1:
            tp += 1
        elif yi == 0 and pi == 1:
            fp += 1
        elif yi == 0 and pi == 0:
            tn += 1
        elif yi == 1 and pi == 0:
            fn += 1
    return {
        "verdaderos_positivos": tp,
        "falsos_positivos": fp,
        "verdaderos_negativos": tn,
        "falsos_negativos": fn,
        "n": tp + fp + tn + fn,
    }


def balanced_accuracy(y: Sequence[int], y_pred: Sequence[int]) -> float | None:
    """Promedio del recall de ambas clases. Robusta al desbalance."""
    mc = matriz_confusion(y, y_pred)
    tp, fn = mc["verdaderos_positivos"], mc["falsos_negativos"]
    tn, fp = mc["verdaderos_negativos"], mc["falsos_positivos"]
    sensibilidad = tp / (tp + fn) if (tp + fn) else None
    especificidad = tn / (tn + fp) if (tn + fp) else None
    if sensibilidad is None or especificidad is None:
        return None
    return (sensibilidad + especificidad) / 2.0


def _prf(
    tp: int, fp: int, fn: int
) -> tuple[float | None, float | None, float | None]:
    precision = tp / (tp + fp) if (tp + fp) else None
    recall = tp / (tp + fn) if (tp + fn) else None
    if precision is None or recall is None or (precision + recall) == 0:
        f1 = 0.0 if (precision is not None and recall is not None) else None
    else:
        f1 = 2 * precision * recall / (precision + recall)
    return precision, recall, f1


def macro_f1(y: Sequence[int], y_pred: Sequence[int]) -> float | None:
    """Macro-F1: promedio no ponderado del F1 de cada clase."""
    mc = matriz_confusion(y, y_pred)
    tp, fp, fn, tn = (
        mc["verdaderos_positivos"],
        mc["falsos_positivos"],
        mc["falsos_negativos"],
        mc["verdaderos_negativos"],
    )
    _, _, f1_pos = _prf(tp, fp, fn)
    _, _, f1_neg = _prf(tn, fn, fp)
    if f1_pos is None or f1_neg is None:
        return None
    return (f1_pos + f1_neg) / 2.0


def mcc(y: Sequence[int], y_pred: Sequence[int]) -> float | None:
    """Coeficiente de correlacion de Matthews."""
    mc = matriz_confusion(y, y_pred)
    tp, fp, fn, tn = (
        mc["verdaderos_positivos"],
        mc["falsos_positivos"],
        mc["falsos_negativos"],
        mc["verdaderos_negativos"],
    )
    numerador = (tp * tn) - (fp * fn)
    denominador = math.sqrt((tp + fp) * (tp + fn) * (tn + fp) * (tn + fn))
    if denominador == 0:
        return None
    return numerador / denominador


# ---------------------------------------------------------------------------
# Calibracion
# ---------------------------------------------------------------------------


def brier_score(y: Sequence[int], p: Sequence[float]) -> float | None:
    """Error cuadratico medio de las probabilidades."""
    pares = _pares(y, p)
    if not pares:
        return None
    return sum((pi - yi) ** 2 for yi, pi in pares) / len(pares)


def log_loss(y: Sequence[int], p: Sequence[float]) -> float | None:
    """Entropia cruzada binaria con recorte numerico declarado."""
    pares = _pares(y, p)
    if not pares:
        return None
    eps = 1e-12
    total = 0.0
    for yi, pi in pares:
        pc = min(1.0 - eps, max(eps, pi))
        total += -(yi * math.log(pc) + (1 - yi) * math.log(1 - pc))
    return total / len(pares)


def ece(
    y: Sequence[int], p: Sequence[float], n_bins: int = 10
) -> dict[str, Any]:
    """Expected Calibration Error con bins de igual amplitud.

    Se publica tambien la descomposicion por bin para poder auditar la medida.
    """
    pares = _pares(y, p)
    if not pares:
        return {"no_calculable": True, "motivo": "sin pares evaluables"}

    bins: list[list[tuple[int, float]]] = [[] for _ in range(n_bins)]
    for yi, pi in pares:
        idx = min(n_bins - 1, int(pi * n_bins))
        bins[idx].append((yi, pi))

    total = len(pares)
    ece_valor = 0.0
    detalle: list[dict[str, Any]] = []
    for idx, contenido in enumerate(bins):
        if not contenido:
            detalle.append(
                {
                    "bin": idx,
                    "rango": [round(idx / n_bins, 4), round((idx + 1) / n_bins, 4)],
                    "n": 0,
                    "confianza_media": None,
                    "frecuencia_observada": None,
                    "brecha": None,
                }
            )
            continue
        confianza = sum(pi for _, pi in contenido) / len(contenido)
        frecuencia = sum(yi for yi, _ in contenido) / len(contenido)
        brecha = abs(frecuencia - confianza)
        ece_valor += (len(contenido) / total) * brecha
        detalle.append(
            {
                "bin": idx,
                "rango": [round(idx / n_bins, 4), round((idx + 1) / n_bins, 4)],
                "n": len(contenido),
                "confianza_media": round(confianza, 6),
                "frecuencia_observada": round(frecuencia, 6),
                "brecha": round(brecha, 6),
            }
        )

    return {
        "no_calculable": False,
        "ece": ece_valor,
        "n_bins": n_bins,
        "n": total,
        "detalle_bins": detalle,
        "advertencia": (
            "El ECE depende del numero de bins y de la granularidad de las "
            "probabilidades. Se publica el detalle para que la medida sea auditable."
        ),
    }


def descomposicion_brier(
    y: Sequence[int], p: Sequence[float], n_bins: int = 10
) -> dict[str, Any]:
    """Descomposicion de Murphy: reliability - resolution + uncertainty."""
    pares = _pares(y, p)
    if not pares:
        return {"no_calculable": True, "motivo": "sin pares evaluables"}
    total = len(pares)
    prevalencia = sum(yi for yi, _ in pares) / total

    bins: list[list[tuple[int, float]]] = [[] for _ in range(n_bins)]
    for yi, pi in pares:
        idx = min(n_bins - 1, int(pi * n_bins))
        bins[idx].append((yi, pi))

    reliability = 0.0
    resolution = 0.0
    for contenido in bins:
        if not contenido:
            continue
        peso = len(contenido) / total
        confianza = sum(pi for _, pi in contenido) / len(contenido)
        frecuencia = sum(yi for yi, _ in contenido) / len(contenido)
        reliability += peso * (confianza - frecuencia) ** 2
        resolution += peso * (frecuencia - prevalencia) ** 2

    uncertainty = prevalencia * (1 - prevalencia)
    ace = ece(y, p, n_bins=n_bins)

    return {
        "no_calculable": False,
        "brier": sum((pi - yi) ** 2 for yi, pi in pares) / total,
        "reliability": reliability,
        "resolution": resolution,
        "uncertainty": uncertainty,
        "brier_reconstruido": reliability - resolution + uncertainty,
        "prevalencia": prevalencia,
        "n_bins": n_bins,
        "ece": ace.get("ece") if not ace.get("no_calculable") else None,
        "nota": (
            "brier = reliability - resolution + uncertainty. La descomposicion usa "
            "bins; su valor exacto depende de la granularidad declarada."
        ),
    }


def curva_calibracion(
    y: Sequence[int], p: Sequence[float], n_bins: int = 10
) -> dict[str, Any]:
    """Puntos de la curva de confiabilidad, conservados para la figura."""
    resultado = ece(y, p, n_bins=n_bins)
    if resultado.get("no_calculable"):
        return resultado
    puntos = [
        {
            "confianza_media": d["confianza_media"],
            "frecuencia_observada": d["frecuencia_observada"],
            "n": d["n"],
        }
        for d in resultado["detalle_bins"]
        if d["n"] > 0
    ]
    return {"no_calculable": False, "puntos": puntos, "ece": resultado["ece"]}


# ---------------------------------------------------------------------------
# Conjunto completo
# ---------------------------------------------------------------------------


def evaluar_completo(
    y: Sequence[int],
    p: Sequence[float],
    *,
    umbral: float = 0.5,
    n_bins: int = 10,
    incluir_curvas: bool = True,
) -> dict[str, Any]:
    """Calcula el bloque completo de metricas para una senal.

    Los casos no evaluables deben haberse excluido ANTES de llamar a esta funcion.
    El conteo de exclusion se publica aparte, en las estadisticas de cobertura.
    """
    pares = _pares(y, p)
    if not pares:
        return {
            "no_calculable": True,
            "motivo": "No hay pares evaluables con ambas clases.",
            "n": 0,
        }

    y_f = [yi for yi, _ in pares]
    p_f = [pi for _, pi in pares]
    y_pred = [1 if pi >= umbral else 0 for pi in p_f]

    if len(set(y_f)) < 2:
        return {
            "no_calculable": True,
            "motivo": (
                "La particion tiene una sola clase observada; las metricas de "
                "discriminacion no son estimables. No se publica un cero."
            ),
            "n": len(y_f),
            "prevalencia": sum(y_f) / len(y_f),
        }

    mc = matriz_confusion(y_f, y_pred)
    precision, recall, f1 = _prf(
        mc["verdaderos_positivos"], mc["falsos_positivos"], mc["falsos_negativos"]
    )
    pr = curva_pr(y_f, p_f)

    resultado: dict[str, Any] = {
        "no_calculable": False,
        "n": len(y_f),
        "prevalencia": round(sum(y_f) / len(y_f), 6),
        "umbral_decision": umbral,
        # Discriminacion
        "auc_roc": auc_roc(y_f, p_f),
        "auc_pr": auc_pr(y_f, p_f),
        "tasa_base_auc_pr": pr.get("tasa_base"),
        "balanced_accuracy": balanced_accuracy(y_f, y_pred),
        "precision": precision,
        "recall": recall,
        "f1": f1,
        "macro_f1": macro_f1(y_f, y_pred),
        "mcc": mcc(y_f, y_pred),
        "matriz_confusion": mc,
        # Calibracion
        "brier_score": brier_score(y_f, p_f),
        "log_loss": log_loss(y_f, p_f),
        "ece": (ece(y_f, p_f, n_bins=n_bins) or {}).get("ece"),
        "descomposicion_brier": descomposicion_brier(y_f, p_f, n_bins=n_bins),
        "nota": (
            "La discriminacion y la calibracion son propiedades distintas. Un AUC "
            "alto no implica buena calibracion, y viceversa."
        ),
    }

    if incluir_curvas:
        resultado["curva_roc"] = curva_roc(y_f, p_f)
        resultado["curva_pr"] = pr
        resultado["curva_calibracion"] = curva_calibracion(y_f, p_f, n_bins=n_bins)

    return resultado


def linea_base_constante(
    y_train: Sequence[int], y_test: Sequence[int], *, n_bins: int = 10
) -> dict[str, Any]:
    """Metrica del predictor constante que usa la prevalencia de TRAIN.

    Se publica OBLIGATORIAMENTE junto a cada medida de calibracion, para declarar
    si el calibrador la supera.
    """
    train = [yi for yi in y_train if yi in (0, 1)]
    if not train:
        return {"no_calculable": True, "motivo": "TRAIN sin etiquetas utilizables"}
    prevalencia = sum(train) / len(train)
    p_constante = [prevalencia] * len(y_test)
    bloque = evaluar_completo(y_test, p_constante, n_bins=n_bins, incluir_curvas=False)
    return {
        "prevalencia_train": round(prevalencia, 6),
        "metricas_constante": bloque,
        "descripcion": (
            "Predictor trivial que asigna a toda unidad la prevalencia observada en "
            "TRAIN. Ninguna medida de calibracion se interpreta sin esta referencia."
        ),
    }


def comparar_con_constante(
    metricas_modelo: dict[str, Any], metricas_constante: dict[str, Any]
) -> dict[str, Any]:
    """Declara si el modelo supera a la constante trivial en cada medida."""
    if metricas_modelo.get("no_calculable") or metricas_constante.get("no_calculable"):
        return {"no_calculable": True, "motivo": "alguna de las dos partes no es calculable"}

    comparaciones: dict[str, Any] = {}
    for clave, menor_es_mejor in (
        ("brier_score", True),
        ("log_loss", True),
        ("ece", True),
    ):
        a = metricas_modelo.get(clave)
        b = metricas_constante.get(clave)
        if a is None or b is None:
            comparaciones[clave] = {"no_calculable": True}
            continue
        mejor = a < b if menor_es_mejor else a > b
        comparaciones[clave] = {
            "modelo": round(a, 6),
            "constante_trivial": round(b, 6),
            "modelo_supera_constante": mejor,
        }
    return comparaciones
