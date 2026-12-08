"""Evaluación CORP: calibración, confiabilidad y contraste de flujos.

Requisito (sección 6.10.C): construir diagramas de confiabilidad, evaluar la
correspondencia entre probabilidades pronosticadas y frecuencias observadas,
calcular métricas de calibración, estimar incertidumbre, examinar la
descomposición del Brier, identificar sobreconfianza y subconfianza, comparar
antes y después de la corrección, y generar tablas y figuras reproducibles.

Advertencia que este módulo hace explícita y repetida: **la calibración de
probabilidades no es el desempeño de clasificación**. Un AUC alto no demuestra
calibración y un ECE bajo no demuestra capacidad de discernimiento.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Sequence

import numpy as np

from ..statistics.calibration import comparar_antes_despues
from ..statistics.contracts import Observacion, ResultadoMetrica
from ..statistics.metrics import (
    calcular_metricas_binarias,
    descomposicion_brier,
    tabla_confiabilidad,
)
from ..statistics.uncertainty import bootstrap_auc_por_grupos

#: Advertencia que acompaña todo informe CORP. No es decorativa: es la
#: interpretación correcta y su omisión ha producido conclusiones erróneas.
ADVERTENCIA_CALIBRACION_VS_DISCRIMINACION = (
    "La calibración de probabilidades NO es el desempeño de clasificación. Un "
    "AUC alto no demuestra calibración y un ECE bajo no demuestra capacidad de "
    "discernimiento. Interprete ambos bloques por separado y no declare éxito "
    "por una sola métrica."
)


@dataclass
class InformeCORP:
    """Informe CORP de una partición y un flujo."""

    particion: str
    flujo: str | None
    n: int
    metricas: dict[str, ResultadoMetrica] = field(default_factory=dict)
    tabla_confiabilidad: list[dict[str, Any]] = field(default_factory=list)
    descomposicion_brier: dict[str, float | None] = field(default_factory=dict)
    incertidumbre_auc: dict[str, Any] = field(default_factory=dict)
    comparacion_antes_despues: dict[str, Any] = field(default_factory=dict)
    coherencia_brier: dict[str, Any] = field(default_factory=dict)
    advertencias: list[str] = field(default_factory=list)
    no_calculable: list[str] = field(default_factory=list)

    def como_diccionario(self) -> dict[str, Any]:
        return {
            "particion": self.particion,
            "flujo": self.flujo,
            "n": self.n,
            "metricas": {k: v.como_diccionario() for k, v in self.metricas.items()},
            "tabla_confiabilidad": self.tabla_confiabilidad,
            "descomposicion_brier": self.descomposicion_brier,
            "coherencia_brier": self.coherencia_brier,
            "incertidumbre_auc": self.incertidumbre_auc,
            "comparacion_antes_despues": self.comparacion_antes_despues,
            "advertencias": self.advertencias,
            "no_calculable": self.no_calculable,
            "advertencia_interpretacion": ADVERTENCIA_CALIBRACION_VS_DISCRIMINACION,
        }


def _pares_binarios(
    observaciones: Sequence[Observacion],
    *,
    particion: str,
    positivas: Sequence[str],
    negativas: Sequence[str],
    flujo: str | None = None,
) -> tuple[np.ndarray, np.ndarray]:
    y: list[int] = []
    p: list[float] = []
    for o in observaciones:
        if o.particion != particion:
            continue
        if flujo is not None and o.flujo != flujo:
            continue
        if o.probabilidad is None or o.categoria_referencia is None:
            continue
        if o.categoria_referencia in positivas:
            y.append(1)
            p.append(float(o.probabilidad))
        elif o.categoria_referencia in negativas:
            y.append(0)
            p.append(float(o.probabilidad))
    return np.asarray(y, dtype=int), np.asarray(p, dtype=float)


def evaluar_corp(
    observaciones: Sequence[Observacion],
    *,
    particion: str,
    positivas: Sequence[str],
    negativas: Sequence[str],
    flujo: str | None = None,
    umbral: float = 0.5,
    n_bins: int = 10,
    n_replicas_bootstrap: int = 2000,
    semilla: int = 20260103,
    probabilidades_antes: Sequence[float] | None = None,
) -> InformeCORP:
    """Calcula el informe CORP completo de una partición.

    ``probabilidades_antes`` permite comparar la calibración antes y después de
    aplicar el calibrador, sin volver a ajustarlo. Comparar es seguro; reajustar
    con esta partición no lo sería.
    """
    metricas = calcular_metricas_binarias(
        observaciones, particion=particion, positivas=positivas,
        negativas=negativas, umbral=umbral, n_bins=n_bins, flujo=flujo,
    )
    y, p = _pares_binarios(
        observaciones, particion=particion, positivas=positivas,
        negativas=negativas, flujo=flujo,
    )

    informe = InformeCORP(
        particion=particion, flujo=flujo, n=len(y), metricas=metricas
    )
    informe.advertencias.append(ADVERTENCIA_CALIBRACION_VS_DISCRIMINACION)

    for nombre, metrica in metricas.items():
        if metrica.valor is None and metrica.motivo_no_calculable:
            informe.no_calculable.append(f"{nombre}: {metrica.motivo_no_calculable}")

    if len(y) == 0:
        informe.advertencias.append(
            "No hay observaciones evaluables en esta partición. Todas las "
            "métricas quedan marcadas como no calculables en lugar de "
            "reportarse como cero."
        )
        return informe

    informe.tabla_confiabilidad = tabla_confiabilidad(y, p, n_bins=n_bins)
    informe.descomposicion_brier = descomposicion_brier(y, p, n_bins=n_bins)

    # Incertidumbre del AUC respetando la estructura de grupos.
    informe.incertidumbre_auc = bootstrap_auc_por_grupos(
        observaciones, particion=particion, positivas=positivas,
        negativas=negativas, n_replicas=n_replicas_bootstrap, semilla=semilla,
        flujo=flujo,
    )
    if informe.incertidumbre_auc.get("usa_bootstrap_por_grupos"):
        informe.advertencias.append(
            "El intervalo del AUC se calculó por bootstrap de grupos completos, "
            "porque el diseño presenta agrupamiento. Remuestrear filas habría "
            "producido un intervalo demasiado estrecho (pseudorreplicación)."
        )

    if probabilidades_antes is not None:
        antes = np.asarray(probabilidades_antes, dtype=float)
        if len(antes) == len(y):
            informe.comparacion_antes_despues = comparar_antes_despues(
                antes, p, y, n_bins=n_bins
            )

    # Coherencia de la descomposición de Brier.
    #
    # La identidad de Murphy ``Brier = fiabilidad - resolución + incertidumbre``
    # es EXACTA sólo cuando cada bin agrupa valores idénticos de probabilidad.
    # Con bins agrupados aparece un término de agrupamiento (grouping loss). En
    # la práctica numérica ese residuo puede resultar ligeramente negativo por
    # el redondeo en los bordes de bin, de modo que NO se trata como error: lo
    # que importa es que sea pequeño frente al Brier total. Un residuo grande sí
    # indicaría un defecto de cálculo.
    des = informe.descomposicion_brier
    if all(des.get(k) is not None for k in ("fiabilidad", "resolucion", "incertidumbre")):
        reconstruido = (
            float(des["fiabilidad"]) - float(des["resolucion"])
            + float(des["incertidumbre"])
        )
        brier_directo = metricas["brier"].valor
        if brier_directo is not None:
            residuo = brier_directo - reconstruido
            importante = abs(residuo) > max(0.01, 0.05 * max(brier_directo, 1e-9))
            informe.coherencia_brier = {
                "brier_directo": round(brier_directo, 8),
                "brier_reconstruido_sin_agrupamiento": round(reconstruido, 8),
                "termino_agrupamiento": round(residuo, 8),
                "n_bins": n_bins,
                "residuo_es_importante": bool(importante),
                "interpretacion": (
                    "El término de agrupamiento es grande frente al Brier total: "
                    "revise el cálculo de la descomposición o reduzca el número "
                    "de bins."
                    if importante
                    else (
                        "El residuo es el término de agrupamiento esperado al "
                        "usar bins agrupados. La identidad de Murphy es exacta "
                        "sólo con bins no agrupados."
                    )
                ),
            }
            if importante:
                informe.advertencias.append(
                    "El término de agrupamiento de la descomposición de Brier es "
                    "grande frente al Brier total. La descomposición con este "
                    f"número de bins ({n_bins}) no es fiable."
                )
    return informe


# ---------------------------------------------------------------------------
# Comparación de flujos (MOD-11)
# ---------------------------------------------------------------------------


def comparar_flujos(
    observaciones: Sequence[Observacion],
    *,
    flujo_a: str,
    flujo_b: str,
    particion: str,
    positivas: Sequence[str],
    negativas: Sequence[str],
    n_replicas: int = 2000,
    semilla: int = 20260103,
) -> dict[str, Any]:
    """Compara dos flujos sobre las mismas unidades.

    Condición fundamental de comparabilidad (sección 6.11): cuando el objetivo
    es comparar desempeño, las unidades, la evidencia, el alcance de las
    categorías y la referencia deben ser **equivalentes**. Si los conjuntos de
    unidades difieren, el sistema **no** declara ganador: reporta que el diseño
    no permite inferirlo.
    """
    from ..statistics.uncertainty import bootstrap_diferencia_pareada

    unidades_a = {
        o.unidad_id: o for o in observaciones
        if o.flujo == flujo_a and o.particion == particion
        and o.probabilidad is not None and o.categoria_referencia is not None
    }
    unidades_b = {
        o.unidad_id: o for o in observaciones
        if o.flujo == flujo_b and o.particion == particion
        and o.probabilidad is not None and o.categoria_referencia is not None
    }

    comunes = sorted(set(unidades_a) & set(unidades_b))
    razones: list[str] = []
    comparable = True

    if not comunes:
        comparable = False
        razones.append(
            "Los flujos no comparten ninguna unidad en esta partición. Sin "
            "unidades comunes no puede construirse una comparación pareada ni "
            "atribuirse la diferencia al flujo."
        )
    elif len(comunes) < len(unidades_a) or len(comunes) < len(unidades_b):
        comparable = False
        razones.append(
            f"Sólo {len(comunes)} unidades son comunes (A tiene "
            f"{len(unidades_a)}, B tiene {len(unidades_b)}). La comparación "
            "estaría confundida por diferencias en el conjunto evaluado."
        )

    # La referencia debe coincidir unidad a unidad: si difiere, los flujos no
    # fueron evaluados contra el mismo patrón y la comparación no es válida.
    if comparable:
        discrepancias_ref = [
            u for u in comunes
            if unidades_a[u].categoria_referencia != unidades_b[u].categoria_referencia
        ]
        if discrepancias_ref:
            comparable = False
            razones.append(
                f"{len(discrepancias_ref)} unidades usan referencias distintas "
                "en cada flujo. La comparación exigiría la misma referencia."
            )

    if not comparable:
        return {
            "comparable": False,
            "flujo_a": flujo_a,
            "flujo_b": flujo_b,
            "particion": particion,
            "n_unidades_a": len(unidades_a),
            "n_unidades_b": len(unidades_b),
            "n_comunes": len(comunes),
            "razones_no_comparable": razones,
            "conclusion": (
                "El diseño NO permite declarar un ganador. Se reporta la "
                "ausencia de comparabilidad en lugar de una diferencia que no "
                "puede atribuirse al flujo."
            ),
        }

    valores_a: list[float] = []
    valores_b: list[float] = []
    grupos: list[str] = []
    for u in comunes:
        oa, ob = unidades_a[u], unidades_b[u]
        # Puntuación 0/1 correcto-incorrecto contra la referencia, recodificada.
        def _acierto(o: Observacion) -> float:
            ref_pos = o.categoria_referencia in positivas
            pred_pos = float(o.probabilidad) >= 0.5
            return 1.0 if ref_pos == pred_pos else 0.0

        valores_a.append(_acierto(oa))
        valores_b.append(_acierto(ob))
        grupos.append(oa.grupo or f"__unidad__{u}")

    usar_grupos = len(set(grupos)) < len(grupos)
    diff = bootstrap_diferencia_pareada(
        valores_a, valores_b, grupos=grupos if usar_grupos else None,
        n_replicas=n_replicas, semilla=semilla,
    )

    informe_a = evaluar_corp(
        observaciones, particion=particion, positivas=positivas,
        negativas=negativas, flujo=flujo_a, semilla=semilla,
    )
    informe_b = evaluar_corp(
        observaciones, particion=particion, positivas=positivas,
        negativas=negativas, flujo=flujo_b, semilla=semilla,
    )
    return {
        "comparable": True,
        "flujo_a": flujo_a,
        "flujo_b": flujo_b,
        "particion": particion,
        "n_comunes": len(comunes),
        "diseno": "pareado" if usar_grupos is False else "pareado_por_grupos",
        "usa_bootstrap_por_grupos": usar_grupos,
        "diferencia_accuracy": diff,
        "resumen_a": {
            "n": informe_a.n,
            "auc_roc": informe_a.metricas["auc_roc"].valor,
            "brier": informe_a.metricas["brier"].valor,
            "ece": informe_a.metricas["ece"].valor,
            "accuracy": informe_a.metricas["accuracy"].valor,
        },
        "resumen_b": {
            "n": informe_b.n,
            "auc_roc": informe_b.metricas["auc_roc"].valor,
            "brier": informe_b.metricas["brier"].valor,
            "ece": informe_b.metricas["ece"].valor,
            "accuracy": informe_b.metricas["accuracy"].valor,
        },
        "advertencias": [
            ADVERTENCIA_CALIBRACION_VS_DISCRIMINACION,
            "Compárense las métricas en su propio bloque: discriminación, "
            "calibración y coste operacional miden cosas distintas.",
        ],
    }
