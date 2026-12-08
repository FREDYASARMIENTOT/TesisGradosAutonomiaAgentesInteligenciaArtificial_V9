"""Métricas de discriminación, clasificación, calibración, acuerdo y coste.

Reglas que este módulo hace cumplir:

* Ninguna métrica binaria se calcula sin declarar su :class:`Cobertura`.
* ``INDETERMINADO`` y ``EVIDENCIA_INSUFICIENTE`` se reportan como excluidas, no
  se convierten en negativas ni desaparecen.
* Una métrica no calculable devuelve ``valor=None`` con motivo explícito.
* El problema de cinco categorías NO se transforma en binario en silencio: la
  binarización exige una decisión explícita del llamador.
"""

from __future__ import annotations

from collections import Counter
from typing import Any, Callable, Iterable, Sequence

import numpy as np

from .contracts import (
    CATEGORIAS_NO_BINARIAS,
    Cobertura,
    ErrorDeContrato,
    Observacion,
    Particion,
    ResultadoMetrica,
)

# ---------------------------------------------------------------------------
# Preparación de datos
# ---------------------------------------------------------------------------


def _extraer_pares(
    observaciones: Sequence[Observacion],
    *,
    positivas: Sequence[str],
    negativas: Sequence[str],
    particion: Particion,
) -> tuple[np.ndarray, np.ndarray, Cobertura]:
    """Extrae (y, p) binarios declarando con precisión qué se excluyó.

    Una observación se excluye si:
      * pertenece a otra partición,
      * su categoría no está en ``positivas`` ni en ``negativas`` (típicamente
        ``INDETERMINADO`` o ``EVIDENCIA_INSUFICIENTE``),
      * no tiene categoría de referencia,
      * no tiene probabilidad.
    """
    total = sum(1 for o in observaciones if o.particion == particion)
    ys: list[int] = []
    ps: list[float] = []
    excluidas_categoria: Counter[str] = Counter()
    excluidas_dato = 0

    for obs in observaciones:
        if obs.particion != particion:
            continue
        if obs.categoria_referencia is None:
            excluidas_dato += 1
            continue
        if obs.probabilidad is None:
            excluidas_dato += 1
            continue
        if obs.categoria_referencia in positivas:
            ys.append(1)
        elif obs.categoria_referencia in negativas:
            ys.append(0)
        else:
            excluidas_categoria[obs.categoria_referencia] += 1
            continue
        ps.append(float(obs.probabilidad))

    cobertura = Cobertura(
        n_total=total,
        n_evaluado=len(ys),
        n_excluido=total - len(ys),
        excluidas_por_categoria=dict(excluidas_categoria),
        excluidas_por_falta_de_dato=excluidas_dato,
    )
    return np.asarray(ys, dtype=int), np.asarray(ps, dtype=float), cobertura


def _sin_calcular(
    nombre: str,
    particion: Particion,
    cobertura: Cobertura,
    motivo: str,
) -> ResultadoMetrica:
    return ResultadoMetrica(
        nombre=nombre,
        valor=None,
        particion=particion,
        n=cobertura.n_evaluado,
        cobertura=cobertura,
        motivo_no_calculable=motivo,
    )


# ---------------------------------------------------------------------------
# Discriminación
# ---------------------------------------------------------------------------


def auc_roc(y: np.ndarray, p: np.ndarray) -> float | None:
    """AUC-ROC por el estadístico de Mann-Whitney (empates a 0,5).

    Se implementa sin depender de scikit-learn para que el motor estadístico
    sea auditable línea por línea.
    """
    y = np.asarray(y)
    p = np.asarray(p, dtype=float)
    n_pos = int((y == 1).sum())
    n_neg = int((y == 0).sum())
    if n_pos == 0 or n_neg == 0:
        return None
    orden = np.argsort(p, kind="mergesort")
    p_ord = p[orden]
    rangos = np.empty(len(p), dtype=float)
    i = 0
    while i < len(p_ord):
        j = i
        while j + 1 < len(p_ord) and p_ord[j + 1] == p_ord[i]:
            j += 1
        rango_promedio = (i + j) / 2.0 + 1.0
        rangos[orden[i : j + 1]] = rango_promedio
        i = j + 1
    suma_rangos_pos = float(rangos[y == 1].sum())
    return (suma_rangos_pos - n_pos * (n_pos + 1) / 2.0) / (n_pos * n_neg)


def curva_precision_recall(y: np.ndarray, p: np.ndarray) -> dict[str, Any]:
    """Curva Precision-Recall con umbrales decrecientes."""
    if len(y) == 0:
        return {"umbrales": [], "precision": [], "recall": [],
                "average_precision": None}
    y = np.asarray(y)
    p = np.asarray(p, dtype=float)
    umbrales = sorted(set(float(v) for v in p), reverse=True)
    precision: list[float] = []
    recall: list[float] = []
    n_pos = int((y == 1).sum())
    for u in umbrales:
        sel = p >= u
        tp = int(((sel) & (y == 1)).sum())
        fp = int(((sel) & (y == 0)).sum())
        precision.append(tp / (tp + fp) if (tp + fp) > 0 else 1.0)
        recall.append(tp / n_pos if n_pos > 0 else 0.0)
    # Área por la regla trapezoidal sobre recall ordenado.
    puntos = sorted(zip(recall, precision))
    ap = 0.0
    for (r0, p0), (r1, p1) in zip(puntos, puntos[1:]):
        ap += (r1 - r0) * (p0 + p1) / 2.0
    return {
        "umbrales": umbrales,
        "precision": precision,
        "recall": recall,
        "average_precision": ap if n_pos > 0 else None,
    }


# ---------------------------------------------------------------------------
# Clasificación
# ---------------------------------------------------------------------------


def matriz_confusion(y: np.ndarray, y_hat: np.ndarray) -> dict[str, int]:
    tp = int(((y == 1) & (y_hat == 1)).sum())
    tn = int(((y == 0) & (y_hat == 0)).sum())
    fp = int(((y == 0) & (y_hat == 1)).sum())
    fn = int(((y == 1) & (y_hat == 0)).sum())
    return {"tp": tp, "tn": tn, "fp": fp, "fn": fn}


def metricas_clasificacion(y: np.ndarray, y_hat: np.ndarray) -> dict[str, float | None]:
    if len(y) == 0:
        return {k: None for k in
                ("accuracy", "precision", "recall", "sensibilidad",
                 "especificidad", "f1")}
    mc = matriz_confusion(y, y_hat)
    tp, tn, fp, fn = mc["tp"], mc["tn"], mc["fp"], mc["fn"]
    total = tp + tn + fp + fn

    def _div(a: float, b: float) -> float | None:
        return a / b if b > 0 else None

    precision = _div(tp, tp + fp)
    recall = _div(tp, tp + fn)
    f1 = (
        None
        if precision is None or recall is None or (precision + recall) == 0
        else 2 * precision * recall / (precision + recall)
    )
    return {
        "accuracy": _div(tp + tn, total),
        "precision": precision,
        "recall": recall,
        # En un problema binario, sensibilidad y recall coinciden por
        # definición; se reportan ambos nombres porque el protocolo los pide.
        "sensibilidad": recall,
        "especificidad": _div(tn, tn + fp),
        "f1": f1,
    }


# ---------------------------------------------------------------------------
# Calibración
# ---------------------------------------------------------------------------


def brier_score(y: np.ndarray, p: np.ndarray) -> float | None:
    if len(y) == 0:
        return None
    return float(np.mean((np.asarray(p, dtype=float) - np.asarray(y)) ** 2))


def log_loss(y: np.ndarray, p: np.ndarray, eps: float = 1e-15) -> float | None:
    if len(y) == 0:
        return None
    y = np.asarray(y)
    pc = np.clip(np.asarray(p, dtype=float), eps, 1.0 - eps)
    return float(-np.mean(y * np.log(pc) + (1 - y) * np.log(1 - pc)))


def descomposicion_brier(
    y: np.ndarray, p: np.ndarray, n_bins: int = 10
) -> dict[str, float | None]:
    """Descomposición de Murphy: Brier = fiabilidad - resolución + incertidumbre."""
    if len(y) == 0:
        return {"fiabilidad": None, "resolucion": None,
                "incertidumbre": None, "brier": None}
    y = np.asarray(y)
    p = np.asarray(p, dtype=float)
    y_bar = float(np.mean(y))
    incertidumbre = y_bar * (1 - y_bar)
    bordes = np.linspace(0.0, 1.0, n_bins + 1)
    idx = np.clip(np.digitize(p, bordes[1:-1]), 0, n_bins - 1)
    fiabilidad = 0.0
    resolucion = 0.0
    n = len(y)
    for b in range(n_bins):
        sel = idx == b
        nk = int(sel.sum())
        if nk == 0:
            continue
        p_k = float(np.mean(p[sel]))
        y_k = float(np.mean(y[sel]))
        fiabilidad += nk / n * (p_k - y_k) ** 2
        resolucion += nk / n * (y_k - y_bar) ** 2
    return {
        "fiabilidad": fiabilidad,
        "resolucion": resolucion,
        "incertidumbre": incertidumbre,
        "brier": fiabilidad - resolucion + incertidumbre,
    }


def ece(
    y: np.ndarray, p: np.ndarray, n_bins: int = 10, estrategia: str = "uniforme"
) -> float | None:
    """Expected Calibration Error.

    ``estrategia='uniforme'`` usa anchos iguales en [0,1];
    ``estrategia='cuantiles'`` usa bins con igual número de observaciones.

    Acepta listas además de arreglos: el llamador no debería tener que
    convertir, y olvidarlo produce un fallo silencioso en la indexación booleana.
    """
    if len(y) == 0:
        return None
    y = np.asarray(y)
    p = np.asarray(p, dtype=float)
    if len(y) != len(p):
        raise ErrorDeContrato(
            f"y y p deben tener la misma longitud ({len(y)} != {len(p)})"
        )
    if estrategia == "cuantiles":
        bordes = np.unique(np.quantile(p, np.linspace(0, 1, n_bins + 1)))
        if len(bordes) < 2:
            return 0.0
        idx = np.clip(np.digitize(p, bordes[1:-1]), 0, len(bordes) - 2)
        n_grupos = len(bordes) - 1
    elif estrategia == "uniforme":
        bordes = np.linspace(0.0, 1.0, n_bins + 1)
        idx = np.clip(np.digitize(p, bordes[1:-1]), 0, n_bins - 1)
        n_grupos = n_bins
    else:
        raise ErrorDeContrato(
            f"estrategia de bins desconocida: {estrategia!r} "
            "(use 'uniforme' o 'cuantiles')"
        )

    n = len(y)
    total = 0.0
    for b in range(n_grupos):
        sel = idx == b
        nk = int(sel.sum())
        if nk == 0:
            continue
        total += nk / n * abs(float(np.mean(y[sel])) - float(np.mean(p[sel])))
    return float(total)


def mce(y: np.ndarray, p: np.ndarray, n_bins: int = 10) -> float | None:
    """Maximum Calibration Error sobre bins uniformes."""
    if len(y) == 0:
        return None
    y = np.asarray(y)
    p = np.asarray(p, dtype=float)
    bordes = np.linspace(0.0, 1.0, n_bins + 1)
    idx = np.clip(np.digitize(p, bordes[1:-1]), 0, n_bins - 1)
    peor = 0.0
    for b in range(n_bins):
        sel = idx == b
        if not sel.any():
            continue
        peor = max(peor, abs(float(np.mean(y[sel])) - float(np.mean(p[sel]))))
    return float(peor)


def sobre_sub_confianza(
    y: np.ndarray, p: np.ndarray, banda: float = 0.0
) -> dict[str, float]:
    """Cuantifica sobreconfianza y subconfianza globales.

    ``banda`` es la banda de indiferencia: diferencias dentro de la banda no se
    consideran ni sobreconfianza ni subconfianza.
    """
    if len(y) == 0:
        return {"sobreconfianza": 0.0, "subconfianza": 0.0, "sesgo_neto": 0.0}
    dif = np.asarray(p, dtype=float) - np.asarray(y)
    sobre = float(np.mean(np.clip(dif - banda, 0, None)))
    sub = float(np.mean(np.clip(-dif - banda, 0, None)))
    return {
        "sobreconfianza": sobre,
        "subconfianza": sub,
        "sesgo_neto": float(np.mean(dif)),
    }


def tabla_confiabilidad(
    y: np.ndarray, p: np.ndarray, n_bins: int = 10
) -> list[dict[str, Any]]:
    """Tabla base del diagrama de confiabilidad CORP."""
    if len(y) == 0:
        return []
    y = np.asarray(y)
    p = np.asarray(p, dtype=float)
    bordes = np.linspace(0.0, 1.0, n_bins + 1)
    idx = np.clip(np.digitize(p, bordes[1:-1]), 0, n_bins - 1)
    filas: list[dict[str, Any]] = []
    for b in range(n_bins):
        sel = idx == b
        nk = int(sel.sum())
        filas.append(
            {
                "bin": b,
                "limite_inferior": float(bordes[b]),
                "limite_superior": float(bordes[b + 1]),
                "n": nk,
                "probabilidad_media": float(np.mean(p[sel])) if nk else None,
                "frecuencia_observada": float(np.mean(y[sel])) if nk else None,
                "diferencia": (
                    float(np.mean(p[sel]) - np.mean(y[sel])) if nk else None
                ),
            }
        )
    return filas


# ---------------------------------------------------------------------------
# Acuerdo entre evaluadores
# ---------------------------------------------------------------------------


def cohen_kappa(a: Sequence[Any], b: Sequence[Any]) -> float | None:
    """Kappa de Cohen para acuerdo entre dos evaluadores."""
    if len(a) != len(b):
        raise ErrorDeContrato("Las dos series de etiquetas deben tener igual longitud")
    n = len(a)
    if n == 0:
        return None
    categorias = sorted(set(a) | set(b), key=str)
    idx = {c: i for i, c in enumerate(categorias)}
    m = np.zeros((len(categorias), len(categorias)), dtype=float)
    for x, yv in zip(a, b):
        m[idx[x], idx[yv]] += 1
    po = float(np.trace(m) / n)
    fila = m.sum(axis=1) / n
    col = m.sum(axis=0) / n
    pe = float(np.sum(fila * col))
    if pe >= 1.0:
        return None  # acuerdo esperado perfecto: kappa indefinida
    return (po - pe) / (1 - pe)


def kappa_ponderada(
    a: Sequence[Any],
    b: Sequence[Any],
    orden: Sequence[Any],
    *,
    tipo: str = "cuadratica",
) -> float | None:
    """Kappa ponderada para categorías ordinales.

    ``orden`` fija el orden de las categorías. Sólo tiene sentido con
    categorías que admitan ordenamiento; la taxonomía inicial es parcialmente
    ordinal y el llamador debe justificarlo.
    """
    if len(a) != len(b):
        raise ErrorDeContrato("Las dos series de etiquetas deben tener igual longitud")
    n = len(a)
    if n == 0:
        return None
    pos = {c: i for i, c in enumerate(orden)}
    faltantes = sorted({x for x in list(a) + list(b) if x not in pos}, key=str)
    if faltantes:
        raise ErrorDeContrato(
            f"Etiquetas fuera del orden declarado: {faltantes}"
        )
    k = len(orden)

    def peso(i: int, j: int) -> float:
        d = abs(i - j) / (k - 1) if k > 1 else 0.0
        return d if tipo == "lineal" else d * d

    m = np.zeros((k, k), dtype=float)
    for x, yv in zip(a, b):
        m[pos[x], pos[yv]] += 1
    fila = m.sum(axis=1)
    col = m.sum(axis=0)
    num = sum(peso(i, j) * m[i, j] for i in range(k) for j in range(k))
    den = sum(peso(i, j) * fila[i] * col[j] / n for i in range(k) for j in range(k))
    if den == 0:
        return None
    return float(1.0 - num / den)


# ---------------------------------------------------------------------------
# Cálculo agregado por partición
# ---------------------------------------------------------------------------


def calcular_metricas_binarias(
    observaciones: Sequence[Observacion],
    *,
    particion: Particion,
    positivas: Sequence[str],
    negativas: Sequence[str],
    umbral: float = 0.5,
    n_bins: int = 10,
    flujo: str | None = None,
) -> dict[str, ResultadoMetrica]:
    """Calcula el bloque binario completo para una partición.

    La binarización es SIEMPRE explícita: el llamador declara qué categorías
    cuentan como positivas y cuáles como negativas. Todo lo demás queda
    registrado como excluido y visible en la cobertura.
    """
    if set(positivas) & set(negativas):
        raise ErrorDeContrato(
            "Una categoría no puede ser positiva y negativa a la vez: "
            f"{sorted(set(positivas) & set(negativas))}"
        )
    obs = [o for o in observaciones if flujo is None or o.flujo == flujo]
    y, p, cob = _extraer_pares(
        obs, positivas=positivas, negativas=negativas, particion=particion
    )
    resultados: dict[str, ResultadoMetrica] = {}

    def _reg(nombre: str, valor: float | None, motivo: str, **meta: Any) -> None:
        resultados[nombre] = ResultadoMetrica(
            nombre=nombre,
            valor=valor,
            particion=particion,
            n=cob.n_evaluado,
            cobertura=cob,
            motivo_no_calculable=None if valor is not None else motivo,
            metadatos=meta,
        )

    if len(y) == 0:
        for nombre in (
            "auc_roc", "brier", "log_loss", "ece", "mce",
            "accuracy", "precision", "recall", "sensibilidad",
            "especificidad", "f1", "fiabilidad", "resolucion", "incertidumbre",
        ):
            _reg(nombre, None, "No hay observaciones evaluables en la partición")
        return resultados

    # Discriminación
    valor_auc = auc_roc(y, p)
    _reg(
        "auc_roc",
        valor_auc,
        "La partición no contiene ambas clases (se requiere al menos un "
        "positivo y un negativo)",
    )

    pr = curva_precision_recall(y, p)
    _reg(
        "average_precision",
        pr["average_precision"],
        "La partición no contiene positivos",
    )

    # Calibración
    _reg("brier", brier_score(y, p), "Sin observaciones")
    _reg("log_loss", log_loss(y, p), "Sin observaciones")
    _reg("ece", ece(y, p, n_bins=n_bins), "Sin observaciones")
    _reg("mce", mce(y, p, n_bins=n_bins), "Sin observaciones")

    des = descomposicion_brier(y, p, n_bins=n_bins)
    for k in ("fiabilidad", "resolucion", "incertidumbre"):
        _reg(k, des[k], "Sin observaciones")

    # Clasificación
    y_hat = (p >= umbral).astype(int)
    cls = metricas_clasificacion(y, y_hat)
    for k, v in cls.items():
        _reg(k, v, f"No calculable con los datos de la partición ({k})")
    mc = matriz_confusion(y, y_hat)
    resultados["matriz_confusion"] = ResultadoMetrica(
        nombre="matriz_confusion",
        valor=None,
        particion=particion,
        n=cob.n_evaluado,
        cobertura=cob,
        metadatos=mc,
    )

    sesgo = sobre_sub_confianza(y, p)
    resultados["sesgo_calibracion"] = ResultadoMetrica(
        nombre="sesgo_calibracion",
        valor=sesgo["sesgo_neto"],
        particion=particion,
        n=cob.n_evaluado,
        cobertura=cob,
        metadatos=sesgo,
    )
    return resultados


# ---------------------------------------------------------------------------
# Coste operacional
# ---------------------------------------------------------------------------


def coste_operacional(
    observaciones: Sequence[Observacion], *, flujo: str | None = None
) -> dict[str, Any]:
    obs = [o for o in observaciones if flujo is None or o.flujo == flujo]
    tiempos = [o.tiempo_segundos for o in obs if o.tiempo_segundos is not None]
    tokens = [o.tokens for o in obs if o.tokens is not None]
    llamadas = [o.llamadas for o in obs if o.llamadas is not None]
    intervenciones = [o.intervencion_humana for o in obs
                      if o.intervencion_humana is not None]
    return {
        "n": len(obs),
        "tiempo_total_segundos": sum(tiempos) if tiempos else None,
        "tiempo_medio_segundos": (sum(tiempos) / len(tiempos)) if tiempos else None,
        "tokens_totales": sum(tokens) if tokens else None,
        "llamadas_totales": sum(llamadas) if llamadas else None,
        "n_con_dato_de_intervencion": len(intervenciones),
        "tasa_intervencion_humana": (
            sum(1 for v in intervenciones if v) / len(intervenciones)
            if intervenciones
            else None
        ),
    }


# ---------------------------------------------------------------------------
# Distribución y prevalencia
# ---------------------------------------------------------------------------


def distribucion_categorias(
    observaciones: Sequence[Observacion],
    *,
    particion: Particion,
    flujo: str | None = None,
) -> dict[str, Any]:
    obs = [
        o
        for o in observaciones
        if o.particion == particion and (flujo is None or o.flujo == flujo)
    ]
    conteo = Counter(
        o.categoria_referencia if o.categoria_referencia is not None else "<sin_referencia>"
        for o in obs
    )
    n = len(obs)
    return {
        "particion": particion,
        "flujo": flujo,
        "n": n,
        "conteo": dict(sorted(conteo.items())),
        "proporcion": {
            k: (v / n if n else 0.0) for k, v in sorted(conteo.items())
        },
        "n_sin_referencia": conteo.get("<sin_referencia>", 0),
    }


def tamano_efectivo(
    observaciones: Sequence[Observacion], *, particion: Particion
) -> dict[str, Any]:
    """Reporta tamaño nominal frente a tamaño efectivo.

    El protocolo prohíbe tratar múltiples registros de una misma unidad o de un
    mismo grupo como observaciones independientes. Este cálculo es deliberada y
    visiblemente conservador: el tamaño efectivo es el número de GRUPOS
    distintos, no el número de filas. Nunca se presenta como una estimación
    fina de un modelo de efectos aleatorios.
    """
    obs = [o for o in observaciones if o.particion == particion]
    unidades = {o.unidad_id for o in obs}
    grupos = {o.grupo for o in obs if o.grupo is not None}
    sin_grupo = sum(1 for o in obs if o.grupo is None)
    nominal = len(obs)
    efectivo = len(grupos) if grupos else len(unidades)
    return {
        "particion": particion,
        "n_nominal_filas": nominal,
        "n_unidades_distintas": len(unidades),
        "n_grupos_distintos": len(grupos),
        "n_filas_sin_grupo": sin_grupo,
        "n_efectivo": efectivo,
        "inflacion_por_pseudorreplicacion": (
            round(nominal / efectivo, 4) if efectivo else None
        ),
        "advertencia": (
            "El tamaño efectivo se reporta como número de grupos distintos. "
            "Si la inflación supera 1.0, los intervalos de confianza deben "
            "calcularse con bootstrap por grupos."
            if efectivo and nominal > efectivo
            else None
        ),
    }
