"""Calibración probabilística: PAV isotónica, umbrales y banda de indiferencia.

Disciplina de datos que este módulo hace cumplir (protocolo del experimento):

* PAV se ajusta EXCLUSIVAMENTE con ``TRAIN``.
* El umbral operativo se deriva EXCLUSIVAMENTE con ``VALIDATION``.
* ``TEST`` se usa para evaluación fuera de muestra.
* ``TEST_CIEGO`` permanece intacto hasta la fase autorizada.
* Nunca se reajusta el modelo ni el umbral con los resultados de prueba.

Además, el módulo separa dos usos que el protocolo obliga a distinguir:

1. PAV como **calibrador de decisiones** (afecta la probabilidad que se usa para
   decidir). Consume ``TRAIN`` y se documenta como tal.
2. PAV como **procedimiento de diagrama de confiabilidad CORP** (diagnóstico).
   No altera ninguna decisión.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Sequence

import numpy as np

from .contracts import (
    ErrorDeContrato,
    TrazabilidadTransformacion,
)

# ---------------------------------------------------------------------------
# PAV isotónica (Pool Adjacent Violators)
# ---------------------------------------------------------------------------


@dataclass(frozen=True, slots=True)
class ModeloIsotonico:
    """Calibrador isotónico ajustado por PAV.

    Se guarda la forma funcional (los puntos de la escalera) para que un auditor
    pueda reproducir la transformación sin volver a ajustar el modelo.
    """

    x: tuple[float, ...]
    y: tuple[float, ...]
    trazabilidad: TrazabilidadTransformacion
    n_ajuste: int

    def transformar(self, p: float | Sequence[float]) -> Any:
        """Aplica la escalera isotónica por interpolación lineal."""
        escalar = np.isscalar(p)
        valores = np.atleast_1d(np.asarray(p, dtype=float))
        if len(self.x) == 1:
            salida = np.full_like(valores, self.y[0])
        else:
            salida = np.interp(valores, np.asarray(self.x), np.asarray(self.y))
        salida = np.clip(salida, 0.0, 1.0)
        return float(salida[0]) if escalar else salida

    def como_diccionario(self) -> dict[str, Any]:
        return {
            "x": list(self.x),
            "y": list(self.y),
            "n_ajuste": self.n_ajuste,
            "trazabilidad": {
                "nombre": self.trazabilidad.nombre,
                "finalidad": self.trazabilidad.finalidad,
                "particion_ajuste": self.trazabilidad.particion_ajuste,
                "afecta_decisiones": self.trazabilidad.afecta_decisiones,
                "datos_consumidos": list(self.trazabilidad.datos_consumidos),
                "notas": self.trazabilidad.notas,
            },
        }


def ajustar_pav(
    p: Sequence[float],
    y: Sequence[int],
    *,
    particion_ajuste: str,
    finalidad: str = "calibracion_decisiones",
    notas: str = "",
) -> ModeloIsotonico:
    """Ajusta un calibrador isotónico PAV.

    Reglas duras:
      * La partición de ajuste debe ser TRAIN (finalidad de decisiones) o
        VALIDATION (cuando el protocolo lo justifique explícitamente).
      * Se prohíbe ajustar con TEST o TEST_CIEGO.
    """
    if particion_ajuste not in ("TRAIN", "VALIDATION"):
        raise ErrorDeContrato(
            "PAV sólo puede ajustarse con TRAIN o VALIDATION; "
            f"se recibió {particion_ajuste!r}. Ajustar con TEST o TEST_CIEGO "
            "invalida la evaluación fuera de muestra."
        )
    afecta = finalidad == "calibracion_decisiones"
    traz = TrazabilidadTransformacion(
        nombre="PAV_isotonic",
        finalidad=finalidad,  # type: ignore[arg-type]
        particion_ajuste=particion_ajuste,  # type: ignore[arg-type]
        afecta_decisiones=afecta,
        datos_consumidos=(particion_ajuste,),  # type: ignore[arg-type]
        notas=notas,
    )

    p_arr = np.asarray(p, dtype=float)
    y_arr = np.asarray(y, dtype=int)
    if len(p_arr) != len(y_arr):
        raise ErrorDeContrato("p e y deben tener la misma longitud")
    if len(p_arr) == 0:
        raise ErrorDeContrato("No se puede ajustar PAV sin observaciones")

    orden = np.argsort(p_arr, kind="mergesort")
    x_ord = p_arr[orden]
    y_ord = y_arr[orden].astype(float)

    # Bloques del PAV: se fusionan vecinos que violan monotonía.
    valores = list(y_ord)
    pesos = [1.0] * len(y_ord)
    xs = list(x_ord)
    i = 0
    while i < len(valores) - 1:
        if valores[i] > valores[i + 1] + 1e-15:
            peso_total = pesos[i] + pesos[i + 1]
            promedio = (valores[i] * pesos[i] + valores[i + 1] * pesos[i + 1]) / peso_total
            valores[i : i + 2] = [promedio]
            pesos[i : i + 2] = [peso_total]
            xs[i : i + 2] = [(xs[i] + xs[i + 1]) / 2.0]
            if i > 0:
                i -= 1
        else:
            i += 1

    # Puntos de la escalera: promedio de x dentro de cada bloque.
    x_final: list[float] = []
    y_final: list[float] = []
    inicio = 0
    for w in pesos:
        fin = inicio + int(w)
        x_final.append(float(np.mean(x_ord[inicio:fin])))
        y_final.append(float(valores[len(x_final) - 1]))
        inicio = fin

    # Extremos para cubrir todo [0,1] en la interpolación.
    if x_final[0] > 0.0:
        x_final.insert(0, 0.0)
        y_final.insert(0, y_final[0])
    if x_final[-1] < 1.0:
        x_final.append(1.0)
        y_final.append(y_final[-1])

    return ModeloIsotonico(
        x=tuple(x_final),
        y=tuple(y_final),
        trazabilidad=traz,
        n_ajuste=len(p_arr),
    )


# ---------------------------------------------------------------------------
# Umbral operativo
# ---------------------------------------------------------------------------


@dataclass(frozen=True, slots=True)
class UmbralOperativo:
    umbral: float
    particion_derivacion: str
    criterio: str
    tasa_positivos: float | None
    alcanzable: bool
    motivo: str | None = None

    def como_diccionario(self) -> dict[str, Any]:
        return {
            "umbral": self.umbral,
            "particion_derivacion": self.particion_derivacion,
            "criterio": self.criterio,
            "tasa_positivos": self.tasa_positivos,
            "alcanzable": self.alcanzable,
            "motivo": self.motivo,
        }


def derivar_umbral(
    p: Sequence[float],
    y: Sequence[int] | None = None,
    *,
    particion: str,
    criterio: str = "youden",
    banda_indiferencia: float = 0.0,
    objetivo: float | None = None,
) -> UmbralOperativo:
    """Deriva el umbral operativo usando SOLO la partición de validación.

    Criterios disponibles:
      * ``youden``: maximiza sensibilidad + especificidad - 1 (requiere ``y``).
      * ``f1``: maximiza F1 (requiere ``y``).
      * ``tasa_objetivo``: fija el cuantil que produce la tasa de positivos
        pedida (no requiere ``y``).

    ``alcanzable=False`` señala un umbral degenerado: aquel que clasifica todo
    como positivo o todo como negativo. Ese caso debe generar alerta.
    """
    if particion != "VALIDATION":
        raise ErrorDeContrato(
            "El umbral operativo sólo puede derivarse con VALIDATION; "
            f"se recibió {particion!r}. Derivarlo con TEST o TEST_CIEGO "
            "invalida la evaluación fuera de muestra."
        )
    p_arr = np.asarray(p, dtype=float)
    if len(p_arr) == 0:
        return UmbralOperativo(
            umbral=float("nan"),
            particion_derivacion=particion,
            criterio=criterio,
            tasa_positivos=None,
            alcanzable=False,
            motivo="No hay probabilidades en la partición de validación",
        )

    candidatos = np.unique(np.concatenate([p_arr, [0.0, 1.0]]))
    if criterio == "tasa_objetivo":
        if objetivo is None or not 0.0 <= objetivo <= 1.0:
            raise ErrorDeContrato(
                "El criterio 'tasa_objetivo' exige un objetivo en [0, 1]"
            )
        umbral = float(np.quantile(p_arr, 1.0 - objetivo))
    elif criterio in ("youden", "f1"):
        if y is None:
            raise ErrorDeContrato(f"El criterio {criterio!r} exige etiquetas y")
        y_arr = np.asarray(y, dtype=int)
        if len(y_arr) != len(p_arr):
            raise ErrorDeContrato("p e y deben tener la misma longitud")
        if len(set(y_arr.tolist())) < 2:
            return UmbralOperativo(
                umbral=float("nan"),
                particion_derivacion=particion,
                criterio=criterio,
                tasa_positivos=None,
                alcanzable=False,
                motivo="La partición de validación no contiene ambas clases",
            )
        mejor_u = 0.5
        mejor_valor = -np.inf
        for u in candidatos:
            pred = p_arr >= u
            tp = int(((pred) & (y_arr == 1)).sum())
            fp = int(((pred) & (y_arr == 0)).sum())
            fn = int(((~pred) & (y_arr == 1)).sum())
            tn = int(((~pred) & (y_arr == 0)).sum())
            if criterio == "youden":
                sens = tp / (tp + fn) if (tp + fn) else 0.0
                esp = tn / (tn + fp) if (tn + fp) else 0.0
                valor = sens + esp - 1.0
            else:
                prec = tp / (tp + fp) if (tp + fp) else 0.0
                rec = tp / (tp + fn) if (tp + fn) else 0.0
                valor = 2 * prec * rec / (prec + rec) if (prec + rec) else 0.0
            if valor > mejor_valor + 1e-15:
                mejor_valor = valor
                mejor_u = float(u)
        umbral = mejor_u
    else:
        raise ErrorDeContrato(
            f"criterio de umbral desconocido: {criterio!r} "
            "(use 'youden', 'f1' o 'tasa_objetivo')"
        )

    tasa = float(np.mean(p_arr >= umbral))
    alcanzable = 0.0 < tasa < 1.0
    motivo = None
    if not alcanzable:
        motivo = (
            "Umbral degenerado: clasifica todas las unidades de validación como "
            f"{'positivas' if tasa >= 1.0 else 'negativas'} "
            f"(tasa de positivos = {tasa:.4f}). Debe evaluarse adversarialmente."
        )
    return UmbralOperativo(
        umbral=float(umbral),
        particion_derivacion=particion,
        criterio=criterio,
        tasa_positivos=tasa,
        alcanzable=alcanzable,
        motivo=motivo,
    )


# ---------------------------------------------------------------------------
# Banda de indiferencia
# ---------------------------------------------------------------------------


@dataclass(frozen=True, slots=True)
class DecisionConBanda:
    """Decisión con banda de indiferencia.

    Dentro de la banda, el sistema NO decide: la unidad se marca como
    ``INDETERMINADO_POR_BANDA``. Esto evita fabricar decisiones donde la
    evidencia no las sostiene y alimenta correctamente las categorías
    ``INDETERMINADO`` y ``EVIDENCIA_INSUFICIENTE``.
    """

    p: float
    umbral: float
    banda: float
    decision: str

    @property
    def en_banda(self) -> bool:
        return self.decision == "INDETERMINADO_POR_BANDA"


def decidir_con_banda(p: float, umbral: float, banda: float) -> DecisionConBanda:
    if banda < 0.0:
        raise ErrorDeContrato("La banda de indiferencia no puede ser negativa")
    if abs(p - umbral) <= banda:
        d = "INDETERMINADO_POR_BANDA"
    else:
        d = "POSITIVO" if p > umbral else "NEGATIVO"
    return DecisionConBanda(p=float(p), umbral=float(umbral), banda=float(banda),
                            decision=d)


# ---------------------------------------------------------------------------
# Estabilidad de PAV
# ---------------------------------------------------------------------------


def estabilidad_pav(
    modelo: ModeloIsotonico,
    p: Sequence[float],
    y: Sequence[int],
    *,
    n_replicas: int = 200,
    semilla: int = 20260101,
    fraccion: float = 0.8,
) -> dict[str, Any]:
    """Prueba de estabilidad de PAV por submuestreo.

    Si el calibrador es completamente invariante ante perturbaciones de los
    datos, eso es una señal de degeneración, no de robustez: indica que la
    transformación no está aprendiendo nada de la distribución.
    """
    p_arr = np.asarray(p, dtype=float)
    y_arr = np.asarray(y, dtype=int)
    if len(p_arr) == 0 or len(p_arr) != len(y_arr):
        return {
            "n_replicas": 0,
            "variabilidad_media": None,
            "transformacion_invariante": None,
            "motivo": "Datos insuficientes o inconsistentes para la prueba",
        }
    rng = np.random.default_rng(semilla)
    n = len(p_arr)
    tam = max(2, int(n * fraccion))
    rejilla = np.linspace(0.0, 1.0, 21)
    curvas: list[np.ndarray] = []
    for _ in range(n_replicas):
        idx = rng.choice(n, size=tam, replace=False)
        try:
            m = ajustar_pav(
                p_arr[idx],
                y_arr[idx],
                particion_ajuste=modelo.trazabilidad.particion_ajuste or "TRAIN",
                finalidad="diagnostico",
                notas="réplica de estabilidad (no afecta decisiones)",
            )
        except ErrorDeContrato:
            continue
        curvas.append(m.transformar(rejilla))
    if not curvas:
        return {
            "n_replicas": 0,
            "variabilidad_media": None,
            "transformacion_invariante": None,
            "motivo": "Ninguna réplica pudo ajustarse",
        }
    matriz = np.vstack(curvas)
    desviacion_por_punto = matriz.std(axis=0)
    invariante = bool(np.allclose(desviacion_por_punto, 0.0, atol=1e-12))
    return {
        "n_replicas": len(curvas),
        "semilla": semilla,
        "fraccion_submuestra": fraccion,
        "variabilidad_media": float(desviacion_por_punto.mean()),
        "variabilidad_maxima": float(desviacion_por_punto.max()),
        "transformacion_invariante": invariante,
        "advertencia": (
            "PAV es exactamente invariante ante el submuestreo: la "
            "transformación no está aprendiendo de la distribución. Debe "
            "evaluarse adversarialmente antes de usarse como calibrador."
            if invariante
            else None
        ),
    }


# ---------------------------------------------------------------------------
# Comparación antes / después
# ---------------------------------------------------------------------------


def comparar_antes_despues(
    p_antes: Sequence[float],
    p_despues: Sequence[float],
    y: Sequence[int],
    *,
    n_bins: int = 10,
) -> dict[str, Any]:
    """Compara calibración y desempeño antes y después de corregir.

    Reporta explícitamente que un cambio en la calibración NO implica
    necesariamente una mejora en la discriminación, y viceversa.
    """
    from .metrics import auc_roc, brier_score, ece, log_loss

    pa = np.asarray(p_antes, dtype=float)
    pd_ = np.asarray(p_despues, dtype=float)
    y_arr = np.asarray(y, dtype=int)
    if not (len(pa) == len(pd_) == len(y_arr)):
        raise ErrorDeContrato(
            "p_antes, p_despues e y deben tener la misma longitud"
        )
    if len(pa) == 0:
        return {"motivo": "Sin observaciones para comparar"}

    def bloque(p: np.ndarray) -> dict[str, float | None]:
        return {
            "auc_roc": auc_roc(y_arr, p),
            "brier": brier_score(y_arr, p),
            "log_loss": log_loss(y_arr, p),
            "ece": ece(y_arr, p, n_bins=n_bins),
            "probabilidad_media": float(p.mean()),
        }

    antes, despues = bloque(pa), bloque(pd_)
    return {
        "antes": antes,
        "despues": despues,
        "delta": {
            k: (
                None
                if antes[k] is None or despues[k] is None
                else float(despues[k] - antes[k])  # type: ignore[operator]
            )
            for k in antes
        },
        "n": len(pa),
        "advertencia_interpretacion": (
            "Un cambio en la calibración (Brier, LogLoss, ECE) no demuestra por "
            "sí solo una mejora en la capacidad de discernimiento (AUC). "
            "Interprete ambos bloques por separado."
        ),
    }


# ---------------------------------------------------------------------------
# PAV aplicado a un conjunto
# ---------------------------------------------------------------------------


def aplicar_calibracion(
    modelo: ModeloIsotonico, p: Sequence[float]
) -> list[float]:
    return [float(v) for v in modelo.transformar(np.asarray(p, dtype=float))]
