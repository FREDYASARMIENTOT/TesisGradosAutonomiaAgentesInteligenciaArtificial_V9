"""CORP — evaluacion de calibracion y correspondencia para R08.

CORP es un PROCEDIMIENTO de evaluacion, no una grafica de confiabilidad renombrada.
La auditoria previa de R08 registro que en R07 no existia artefacto CORP propio.

Este modulo implementa:
    * correspondencia entre probabilidad declarada y frecuencia observada;
    * ECE, Brier, Log Loss, AUC y PR-AUC;
    * diagrama de confiabilidad por bins con su conteo;
    * descomposicion de Brier (reliability, resolution, uncertainty);
    * intervalos de variabilidad por bin;
    * **linea base de la constante trivial**, publicada junto a cada medida.

Reglas:
    * Una medida no calculable se declara NO_CALCULABLE con su motivo. Nunca un cero.
    * La curva de una particion nunca se presenta como si fuera de otra.
    * Los bloques con pocos casos se advierten: la granularidad condiciona la medida.
"""

from __future__ import annotations

import math
from typing import Any, Sequence

from .contratos import hash_estable
from .metricas import (
    auc_pr,
    auc_roc,
    brier_score,
    comparar_con_constante,
    curva_calibracion,
    descomposicion_brier,
    ece,
    linea_base_constante,
    log_loss,
    matriz_confusion,
)

VERSION_CORP_R08 = "R08-CORP-1.0.0"

# Umbral por debajo del cual un bin es estadisticamente fragil.
MIN_CASOS_POR_BIN = 20


def _wilson(positivos: int, total: int, z: float = 1.959964) -> tuple[float, float]:
    """Intervalo de Wilson para una proporcion. Robusto con pocos casos."""
    if total == 0:
        return (0.0, 1.0)
    p = positivos / total
    denominador = 1 + z * z / total
    centro = (p + z * z / (2 * total)) / denominador
    margen = (
        z
        * math.sqrt((p * (1 - p) / total) + (z * z / (4 * total * total)))
        / denominador
    )
    return (max(0.0, centro - margen), min(1.0, centro + margen))


def diagrama_confiabilidad(
    y: Sequence[int], p: Sequence[float], n_bins: int = 10
) -> dict[str, Any]:
    """Diagrama de confiabilidad con conteo e intervalo por bin."""
    pares = [
        (int(yi), float(pi))
        for yi, pi in zip(y, p)
        if yi in (0, 1) and pi is not None
    ]
    if not pares:
        return {"no_calculable": True, "motivo": "sin pares evaluables"}

    bins: list[list[tuple[int, float]]] = [[] for _ in range(n_bins)]
    for yi, pi in pares:
        idx = min(n_bins - 1, max(0, int(pi * n_bins)))
        bins[idx].append((yi, pi))

    puntos: list[dict[str, Any]] = []
    bins_fragiles = 0
    for idx, contenido in enumerate(bins):
        if not contenido:
            continue
        n = len(contenido)
        confianza = sum(pi for _, pi in contenido) / n
        positivos = sum(yi for yi, _ in contenido)
        frecuencia = positivos / n
        li, ls = _wilson(positivos, n)
        fragil = n < MIN_CASOS_POR_BIN
        if fragil:
            bins_fragiles += 1
        puntos.append(
            {
                "bin": idx,
                "rango_inferior": round(idx / n_bins, 6),
                "rango_superior": round((idx + 1) / n_bins, 6),
                "n": n,
                "confianza_media": round(confianza, 6),
                "frecuencia_observada": round(frecuencia, 6),
                "brecha": round(abs(frecuencia - confianza), 6),
                "ic95_inferior": round(li, 6),
                "ic95_superior": round(ls, 6),
                "bin_fragil": fragil,
            }
        )

    return {
        "no_calculable": False,
        "n_bins": n_bins,
        "n": len(pares),
        "puntos": puntos,
        "n_bins_fragiles": bins_fragiles,
        "umbral_casos_por_bin": MIN_CASOS_POR_BIN,
        "advertencia_granularidad": (
            "Un bin con menos de "
            f"{MIN_CASOS_POR_BIN} casos es estadisticamente fragil: su frecuencia "
            "observada no es interpretable por si sola. La granularidad de las "
            "probabilidades condiciona la medida."
        )
        if bins_fragiles
        else "Ningun bin por debajo del umbral de fragilidad declarado.",
    }


def evaluar_corp(
    y_test: Sequence[int],
    p_test: Sequence[float],
    y_train: Sequence[int],
    *,
    particion: str = "TEST",
    senal: str = "ensemble_crudo",
    n_bins: int = 10,
    metodo_evaluado: str = "",
) -> dict[str, Any]:
    """Ejecuta la evaluacion CORP completa sobre una particion declarada.

    Parameters
    ----------
    y_test, p_test:
        Etiquetas y probabilidades de la particion evaluada.
    y_train:
        Etiquetas de TRAIN, necesarias para la linea base de la constante trivial.
    particion:
        Nombre explicito de la particion. Se publica para que ninguna curva se
        atribuya a una particion distinta de la real.
    senal:
        Que senal se evalua (cruda o calibrada). Se publica.
    """
    pares = [
        (int(yi), float(pi))
        for yi, pi in zip(y_test, p_test)
        if yi in (0, 1) and pi is not None
    ]
    if not pares:
        return {
            "version_corp": VERSION_CORP_R08,
            "no_calculable": True,
            "motivo": "No hay pares evaluables en la particion indicada.",
            "particion": particion,
        }

    y_f = [yi for yi, _ in pares]
    p_f = [pi for _, pi in pares]

    if len(set(y_f)) < 2:
        return {
            "version_corp": VERSION_CORP_R08,
            "no_calculable": True,
            "motivo": (
                "La particion tiene una sola clase; la discriminacion no es "
                "estimable. No se publica un cero."
            ),
            "particion": particion,
            "n": len(y_f),
        }

    diagrama = diagrama_confiabilidad(y_f, p_f, n_bins=n_bins)
    descomposicion = descomposicion_brier(y_f, p_f, n_bins=n_bins)
    ece_resultado = ece(y_f, p_f, n_bins=n_bins)
    constante = linea_base_constante(y_train, y_f, n_bins=n_bins)

    # Bins de decision con umbral 0.5 para la matriz de confusion.
    y_pred = [1 if pi >= 0.5 else 0 for pi in p_f]

    resultado: dict[str, Any] = {
        "version_corp": VERSION_CORP_R08,
        "no_calculable": False,
        "identificador": "CORP_R08",
        "particion": particion,
        "senal_evaluada": senal,
        "metodo_evaluado": metodo_evaluado,
        "n": len(y_f),
        "prevalencia": round(sum(y_f) / len(y_f), 6),
        "auc_roc": auc_roc(y_f, p_f),
        "auc_pr": auc_pr(y_f, p_f),
        "brier_score": brier_score(y_f, p_f),
        "log_loss": log_loss(y_f, p_f),
        "ece": ece_resultado.get("ece") if not ece_resultado.get("no_calculable") else None,
        "descomposicion_brier": descomposicion,
        "diagrama_confiabilidad": diagrama,
        "matriz_confusion_umbral_050": matriz_confusion(y_f, y_pred),
        "linea_base_constante": constante,
        "comparacion_con_constante": comparar_con_constante(
            {
                "no_calculable": False,
                "brier_score": brier_score(y_f, p_f),
                "log_loss": log_loss(y_f, p_f),
                "ece": ece_resultado.get("ece"),
            },
            constante.get("metricas_constante", {"no_calculable": True}),
        ),
        "supuestos": [
            "Las probabilidades evaluadas corresponden a la particion declarada.",
            "El ECE usa bins de igual amplitud en [0, 1].",
            "La linea base es el predictor constante que usa la prevalencia de TRAIN.",
            "Los casos no evaluables fueron excluidos antes de esta evaluacion.",
        ],
        "limitaciones": [
            "El ECE depende del numero de bins y de la granularidad de las probabilidades.",
            "CORP mide correspondencia, no causalidad ni calidad institucional.",
            "La evaluacion es sobre datos SINTETICOS y no se generaliza al dominio real.",
        ],
    }
    resultado["hash_corp"] = hash_estable(
        {
            "version": VERSION_CORP_R08,
            "particion": particion,
            "senal": senal,
            "n": len(y_f),
            "auc_roc": resultado["auc_roc"],
            "brier": resultado["brier_score"],
            "ece": resultado["ece"],
        }
    )
    return resultado


def comparar_senales_corp(
    y_train: Sequence[int],
    y_test: Sequence[int],
    senales: dict[str, Sequence[float]],
    *,
    particion: str = "TEST",
    n_bins: int = 10,
) -> dict[str, Any]:
    """Ejecuta CORP sobre varias senales y las compara contra la constante trivial.

    Util para contrastar: cada juez, el ensemble crudo, el ensemble calibrado y el
    flujo de decisiones simuladas, todos sobre la MISMA particion.
    """
    resultados: dict[str, Any] = {}
    for nombre, valores in senales.items():
        resultados[nombre] = evaluar_corp(
            y_test,
            valores,
            y_train,
            particion=particion,
            senal=nombre,
            n_bins=n_bins,
        )

    # Tabla comparativa compacta.
    tabla: list[dict[str, Any]] = []
    for nombre, res in resultados.items():
        if res.get("no_calculable"):
            tabla.append({"senal": nombre, "no_calculable": True, "motivo": res.get("motivo")})
            continue
        comparacion = res.get("comparacion_con_constante", {})
        tabla.append(
            {
                "senal": nombre,
                "auc_roc": res.get("auc_roc"),
                "auc_pr": res.get("auc_pr"),
                "brier_score": res.get("brier_score"),
                "ece": res.get("ece"),
                "log_loss": res.get("log_loss"),
                "supera_constante_brier": (
                    comparacion.get("brier_score", {}).get("modelo_supera_constante")
                    if isinstance(comparacion.get("brier_score"), dict)
                    else None
                ),
                "supera_constante_ece": (
                    comparacion.get("ece", {}).get("modelo_supera_constante")
                    if isinstance(comparacion.get("ece"), dict)
                    else None
                ),
            }
        )

    return {
        "version_corp": VERSION_CORP_R08,
        "particion": particion,
        "n_senales": len(senales),
        "por_senal": resultados,
        "tabla_comparativa": tabla,
        "advertencia": (
            "Todas las senales se evaluaron sobre la misma particion declarada. No se "
            "comparan resultados de particiones distintas."
        ),
    }


def curva_corp_independiente(
    y: Sequence[int], p: Sequence[float], n_bins: int = 10
) -> dict[str, Any]:
    """Serie propia de CORP para la figura independiente.

    No reutiliza la curva de calibracion generica: expone la brecha y su intervalo
    por bin, que es lo que CORP mide.
    """
    diagrama = diagrama_confiabilidad(y, p, n_bins=n_bins)
    if diagrama.get("no_calculable"):
        return diagrama
    return {
        "no_calculable": False,
        "version_corp": VERSION_CORP_R08,
        "puntos": [
            {
                "confianza_media": pt["confianza_media"],
                "frecuencia_observada": pt["frecuencia_observada"],
                "brecha": pt["brecha"],
                "ic95_inferior": pt["ic95_inferior"],
                "ic95_superior": pt["ic95_superior"],
                "n": pt["n"],
            }
            for pt in diagrama["puntos"]
        ],
        "ece": (ece(y, p, n_bins=n_bins) or {}).get("ece"),
        "n_bins_fragiles": diagrama["n_bins_fragiles"],
    }
