"""Bootstrap agrupado por unidad analítica (R06, paso 9).

La unidad de remuestreo es la **unidad analítica**, no la fila. Remuestrear filas
de una misma unidad como si fueran independientes produciría intervalos demasiado
estrechos —pseudorreplicación— y una confianza injustificada.

Este módulo implementa el bootstrap desde cero sobre la estructura de grupos para
que sea auditable línea por línea, y publica siempre: semilla, réplicas, unidad de
remuestreo, número de grupos independientes, distribución, intervalo y método.

Advertencia que el módulo repite: **el bootstrap no es validación externa**. Mide
la variabilidad del estimador bajo remuestreo de los datos observados; no aporta
evidencia sobre otros periodos, otras instituciones ni otros dominios.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Callable, Sequence

import numpy as np


#: Métricas que el bootstrap calcula por defecto, cuando son aplicables.
METRICAS_BOOTSTRAP: tuple[str, ...] = ("brier", "ece", "log_loss", "auc")


def _brier(y: np.ndarray, p: np.ndarray) -> float | None:
    if len(y) == 0:
        return None
    return float(np.mean((p - y) ** 2))


def _log_loss(y: np.ndarray, p: np.ndarray, eps: float = 1e-15) -> float | None:
    if len(y) == 0:
        return None
    pc = np.clip(p, eps, 1.0 - eps)
    return float(-np.mean(y * np.log(pc) + (1 - y) * np.log(1 - pc)))


def _ece(y: np.ndarray, p: np.ndarray, n_bins: int = 10) -> float | None:
    if len(y) == 0:
        return None
    bordes = np.linspace(0.0, 1.0, n_bins + 1)
    idx = np.clip(np.digitize(p, bordes[1:-1]), 0, n_bins - 1)
    total = 0.0
    n = len(y)
    for b in range(n_bins):
        sel = idx == b
        nk = int(sel.sum())
        if nk == 0:
            continue
        total += nk / n * abs(float(y[sel].mean()) - float(p[sel].mean()))
    return float(total)


def _auc(y: np.ndarray, p: np.ndarray) -> float | None:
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
        rangos[orden[i:j + 1]] = (i + j) / 2.0 + 1.0
        i = j + 1
    suma = float(rangos[y == 1].sum())
    return (suma - n_pos * (n_pos + 1) / 2.0) / (n_pos * n_neg)


CALCULADORES: dict[str, Callable[[np.ndarray, np.ndarray], float | None]] = {
    "brier": _brier,
    "ece": _ece,
    "log_loss": _log_loss,
    "auc": _auc,
}


@dataclass(slots=True)
class ResultadoBootstrap:
    """Resultado de un bootstrap agrupado."""

    metrica: str
    particion: str
    semilla: int
    n_replicas: int
    n_unidad_remuestreo: int
    n_grupos: int
    valor_puntual: float | None
    distribucion: list[float] = field(default_factory=list)
    intervalo_95: tuple[float | None, float | None] = (None, None)
    media_bootstrap: float | None = None
    desviacion_bootstrap: float | None = None
    sesgo_bootstrap: float | None = None
    n_replicas_validas: int = 0
    n_replicas_no_aplicables: int = 0
    metodo: str = ""
    advertencias: list[str] = field(default_factory=list)

    def como_diccionario(self) -> dict[str, Any]:
        return {
            "metrica": self.metrica,
            "particion": self.particion,
            "semilla": self.semilla,
            "n_replicas": self.n_replicas,
            "n_replicas_validas": self.n_replicas_validas,
            "n_replicas_no_aplicables": self.n_replicas_no_aplicables,
            "unidad_remuestreo": self.metodo,
            "n_unidad_remuestreo": self.n_unidad_remuestreo,
            "n_grupos": self.n_grupos,
            "valor_puntual": (
                round(self.valor_puntual, 8)
                if self.valor_puntual is not None else None
            ),
            "media_bootstrap": (
                round(self.media_bootstrap, 8)
                if self.media_bootstrap is not None else None
            ),
            "desviacion_bootstrap": (
                round(self.desviacion_bootstrap, 8)
                if self.desviacion_bootstrap is not None else None
            ),
            "sesgo_bootstrap": (
                round(self.sesgo_bootstrap, 8)
                if self.sesgo_bootstrap is not None else None
            ),
            "intervalo_95": {
                "inferior": (
                    round(self.intervalo_95[0], 8)
                    if self.intervalo_95[0] is not None else None
                ),
                "superior": (
                    round(self.intervalo_95[1], 8)
                    if self.intervalo_95[1] is not None else None
                ),
                "metodo": "PERCENTIL [Q2.5%, Q97.5%]",
            },
            "advertencias": self.advertencias,
        }


def bootstrap_agrupado(
    *,
    y: Sequence[int],
    p: Sequence[float],
    grupos: Sequence[str],
    metrica: str,
    particion: str,
    n_replicas: int = 1000,
    semilla: int = 20260101,
    tamano_minimo_clase: int = 1,
) -> ResultadoBootstrap:
    """Bootstrap con remuestreo de **grupos completos**.

    Al remuestrear grupos y no filas, todas las observaciones de una unidad entran
    o quedan fuera juntas. Así se respeta la estructura de dependencia y el
    intervalo refleja la variabilidad real con el tamaño efectivo correcto.

    Cuando una réplica produce una sola clase, el AUC no es aplicable en esa
    réplica: se cuenta como no aplicable y **no** se sustituye por 0,5.
    """
    y_arr = np.asarray(y, dtype=int)
    p_arr = np.asarray(p, dtype=float)
    grupos_arr = np.asarray(grupos, dtype=object)

    if len(y_arr) == 0:
        return ResultadoBootstrap(
            metrica=metrica, particion=particion, semilla=semilla,
            n_replicas=0, n_unidad_remuestreo=0, n_grupos=0,
            valor_puntual=None, metodo="NO_APLICABLE",
            advertencias=["Sin observaciones: el bootstrap no es aplicable."],
        )

    if len(y_arr) != len(p_arr) or len(y_arr) != len(grupos_arr):
        raise ValueError(
            "y, p y grupos deben tener la misma longitud "
            f"({len(y_arr)}, {len(p_arr)}, {len(grupos_arr)})"
        )

    calculadora = CALCULADORES.get(metrica)
    if calculadora is None:
        raise ValueError(
            f"métrica de bootstrap desconocida: {metrica!r} "
            f"(use una de {sorted(CALCULADORES)})"
        )

    # Índices por grupo: la unidad de remuestreo.
    idx_por_grupo: dict[str, list[int]] = {}
    for i, g in enumerate(grupos_arr):
        idx_por_grupo.setdefault(str(g), []).append(i)
    claves = sorted(idx_por_grupo)
    n_grupos = len(claves)
    indices = [np.asarray(idx_por_grupo[k], dtype=int) for k in claves]

    valor_puntual = calculadora(y_arr, p_arr)
    rng = np.random.default_rng(semilla)
    valores: list[float] = []
    no_aplicables = 0

    for _ in range(n_replicas):
        elegidos = rng.integers(0, n_grupos, size=n_grupos)
        idx = np.concatenate([indices[int(e)] for e in elegidos])
        y_r, p_r = y_arr[idx], p_arr[idx]
        if metrica == "auc":
            n_pos = int((y_r == 1).sum())
            n_neg = int((y_r == 0).sum())
            if n_pos < tamano_minimo_clase or n_neg < tamano_minimo_clase:
                no_aplicables += 1
                continue
        v = calculadora(y_r, p_r)
        if v is None or not np.isfinite(v):
            no_aplicables += 1
            continue
        valores.append(float(v))

    advertencias = [
        "El bootstrap NO es validación externa: mide variabilidad bajo "
        "remuestreo de los datos observados.",
        "La unidad de remuestreo es el grupo (unidad analítica), no la fila. "
        "Remuestrear filas habría producido intervalos demasiado estrechos.",
    ]
    if no_aplicables:
        advertencias.append(
            f"{no_aplicables} de {n_replicas} réplicas no fueron aplicables para "
            f"{metrica} y se excluyeron del intervalo: no se sustituyeron por un "
            "valor por defecto."
        )
    if len(valores) < 100:
        advertencias.append(
            f"Sólo {len(valores)} réplicas fueron válidas: el intervalo puede ser "
            "inestable."
        )
    if n_grupos < 30:
        advertencias.append(
            f"Sólo {n_grupos} grupos independientes: la muestra es pequeña y los "
            "intervalos deben presentarse como piloto, no como estimación estable."
        )

    arr = np.asarray(valores, dtype=float) if valores else np.asarray([], dtype=float)
    if len(arr):
        q = np.percentile(arr, [2.5, 97.5])
        intervalo = (float(q[0]), float(q[1]))
        media = float(arr.mean())
        desv = float(arr.std(ddof=1)) if len(arr) > 1 else 0.0
        sesgo = (
            media - float(valor_puntual)
            if valor_puntual is not None else None
        )
    else:
        intervalo = (None, None)
        media = desv = sesgo = None

    return ResultadoBootstrap(
        metrica=metrica,
        particion=particion,
        semilla=semilla,
        n_replicas=n_replicas,
        n_unidad_remuestreo=len(y_arr),
        n_grupos=n_grupos,
        valor_puntual=valor_puntual,
        distribucion=valores,
        intervalo_95=intervalo,
        media_bootstrap=media,
        desviacion_bootstrap=desv,
        sesgo_bootstrap=sesgo,
        n_replicas_validas=len(valores),
        n_replicas_no_aplicables=no_aplicables,
        metodo="BOOTSTRAP_AGRUPADO_POR_UNIDAD_ANALITICA",
        advertencias=advertencias,
    )


def bootstrap_comparacion_antes_despues(
    *,
    y: Sequence[int],
    p_antes: Sequence[float],
    p_despues: Sequence[float],
    grupos: Sequence[str],
    particion: str,
    metricas: Sequence[str] = ("brier", "ece", "log_loss"),
    n_replicas: int = 1000,
    semilla: int = 20260101,
) -> dict[str, Any]:
    """Bootstrap pareado de la diferencia antes - después, por grupo.

    Se remuestrean los **mismos grupos** para ambas condiciones, de modo que la
    diferencia se calcula dentro de cada réplica. Esto es lo que hace la
    comparación pareada y reduce la varianza de la diferencia.
    """
    y_arr = np.asarray(y, dtype=int)
    pa = np.asarray(p_antes, dtype=float)
    pd_ = np.asarray(p_despues, dtype=float)
    grupos_arr = np.asarray(grupos, dtype=object)

    if len(y_arr) == 0 or len(pa) != len(y_arr) or len(pd_) != len(y_arr):
        return {"motivo": "Series inconsistentes o vacías para el bootstrap pareado"}

    idx_por_grupo: dict[str, list[int]] = {}
    for i, g in enumerate(grupos_arr):
        idx_por_grupo.setdefault(str(g), []).append(i)
    claves = sorted(idx_por_grupo)
    indices = [np.asarray(idx_por_grupo[k], dtype=int) for k in claves]
    n_grupos = len(claves)

    rng = np.random.default_rng(semilla)
    salida: dict[str, Any] = {
        "particion": particion,
        "semilla": semilla,
        "n_replicas": n_replicas,
        "n_grupos": n_grupos,
        "metodo": "BOOTSTRAP_AGRUPADO_PAREADO_POR_UNIDAD_ANALITICA",
        "metricas": {},
        "advertencia": (
            "Un intervalo de la diferencia que contiene el cero indica que la "
            "diferencia observada no es distinguible del ruido de remuestreo. No "
            "se declara mejora en ese caso."
        ),
    }

    for m in metricas:
        calc = CALCULADORES.get(m)
        if calc is None:
            continue
        puntual_antes = calc(y_arr, pa)
        puntual_despues = calc(y_arr, pd_)
        difs: list[float] = []
        for _ in range(n_replicas):
            elegidos = rng.integers(0, n_grupos, size=n_grupos)
            idx = np.concatenate([indices[int(e)] for e in elegidos])
            ya, paa, pdd = y_arr[idx], pa[idx], pd_[idx]
            va, vd = calc(ya, paa), calc(ya, pdd)
            if va is None or vd is None:
                continue
            if not (np.isfinite(va) and np.isfinite(vd)):
                continue
            difs.append(float(vd - va))

        if difs:
            arr = np.asarray(difs, dtype=float)
            q = np.percentile(arr, [2.5, 97.5])
            ic = (float(q[0]), float(q[1]))
            contiene_cero = ic[0] <= 0.0 <= ic[1]
            dif_puntual = (
                float(puntual_despues - puntual_antes)
                if (puntual_antes is not None and puntual_despues is not None)
                else None
            )
        else:
            ic, contiene_cero, dif_puntual = (None, None), None, None

        salida["metricas"][m] = {
            "valor_antes": round(puntual_antes, 8) if puntual_antes is not None else None,
            "valor_despues": round(puntual_despues, 8) if puntual_despues is not None else None,
            "diferencia_despues_menos_antes": (
                round(dif_puntual, 8) if dif_puntual is not None else None
            ),
            "intervalo_95_diferencia": {
                "inferior": round(ic[0], 8) if ic[0] is not None else None,
                "superior": round(ic[1], 8) if ic[1] is not None else None,
            },
            "contiene_cero": contiene_cero,
            "interpretacion": (
                "El intervalo de la diferencia contiene el cero: no se declara "
                "mejora." if contiene_cero is True
                else (
                    "El intervalo no contiene el cero: la diferencia es "
                    "consistente bajo remuestreo." if contiene_cero is False
                    else "No calculable"
                )
            ),
            "n_replicas_validas": len(difs),
        }
    return salida
