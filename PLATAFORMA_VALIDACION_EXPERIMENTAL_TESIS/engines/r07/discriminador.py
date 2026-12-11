"""Discriminador de R07: cuatro estrategias comparadas y seleccionadas en desarrollo.

Objetivo
--------

Separar clases de una referencia definida de forma independiente, usando
características derivadas de la evidencia y del discernimiento.

Cuatro estrategias exigidas por el diseño
-----------------------------------------

* **E1** Mejor juez individual — referencia mínima que hay que superar.
* **E2** Regresión logística regularizada L2 — maneja la correlación entre jueces.
* **E3** Combinación ponderada ajustada solo en desarrollo — comparable con R06.
* **E4** Modelo simple de una o dos características — con N pequeño suele ganar.

Selección
---------

El mejor AUC **medio en validación cruzada de desarrollo**. Los empates se
resuelven por **menor complejidad**, con el criterio declarado antes de
ejecutar. El conjunto ciego nunca participa en la selección.

Separación de constructos
-------------------------

El discriminador **rechaza** características de uso operativo (C3) cuando la
tarea es predecir una decisión previa a la publicación. La ocupación es un
resultado posterior: usarla predeciría con información que no existía al
decidir.
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass, field
from typing import Any, Sequence

import numpy as np

from .contratos import CaracteristicaDerivada, Constructo

#: Identificadores de las cuatro estrategias.
E1_MEJOR_JUEZ = "E1_MEJOR_JUEZ_INDIVIDUAL"
E2_LOGISTICA_L2 = "E2_LOGISTICA_REGULARIZADA_L2"
E3_PONDERADA = "E3_COMBINACION_PONDERADA"
E4_SIMPLE = "E4_MODELO_SIMPLE"

ESTRATEGIAS: tuple[str, ...] = (E1_MEJOR_JUEZ, E2_LOGISTICA_L2, E3_PONDERADA, E4_SIMPLE)

#: Orden de complejidad para desempatar. Menor número = más simple.
COMPLEJIDAD: dict[str, int] = {
    E1_MEJOR_JUEZ: 1,
    E4_SIMPLE: 2,
    E3_PONDERADA: 3,
    E2_LOGISTICA_L2: 4,
}

#: Constructos admitidos como predictores de una decisión previa.
#:
#: C3 (uso operativo) queda **excluido**: es posterior a la publicación.
CONSTRUCTOS_PREDICTIVOS_PERMITIDOS: tuple[Constructo, ...] = ("C1", "C2", "META")


class ErrorDeConstructo(ValueError):
    """Se lanza cuando se intenta predecir con una característica posterior."""


def _auc(y: np.ndarray, p: np.ndarray) -> float | None:
    """AUC por Mann-Whitney con empates a 0,5."""
    y = np.asarray(y, dtype=int)
    p = np.asarray(p, dtype=float)
    pos = p[y == 1]
    neg = p[y == 0]
    if len(pos) == 0 or len(neg) == 0:
        return None
    gt = (pos[:, None] > neg[None, :]).sum()
    eq = (pos[:, None] == neg[None, :]).sum()
    return float((gt + 0.5 * eq) / (len(pos) * len(neg)))


def validar_constructos(
    caracteristicas: Sequence[CaracteristicaDerivada],
    *,
    predice_decision_previa: bool = True,
) -> dict[str, Any]:
    """Verifica que ninguna característica posterior se use como predictor.

    Es la garantía temporal del discriminador. Se comprueban **dos** condiciones,
    porque en la versión anterior solo se comprobaba una y el filtro quedaba mal
    indexado:

    1. ``constructo == 'C3'`` — el uso operativo es posterior por naturaleza.
    2. ``tipo == 'POSTERIOR'`` — cualquier evidencia posterior, sea cual sea su
       constructo.

    El hallazgo A-01 de la auditoría adversarial demostró que comprobar solo el
    constructo dejaba pasar ``inscritos`` etiquetada como C2 pero de tipo
    POSTERIOR. Un filtro que no consulta la temporalidad no protege la
    temporalidad.
    """
    if not predice_decision_previa:
        return {
            "permitidas": [c.nombre for c in caracteristicas],
            "rechazadas": [],
            "veredicto": "PASA",
            "nota": "La tarea no predice una decisión previa; no aplica el filtro.",
        }

    permitidas: list[str] = []
    rechazadas: list[dict[str, str]] = []
    for c in caracteristicas:
        motivo = None
        if c.constructo == "C3":
            motivo = "CONSTRUCTO_C3_USO_OPERATIVO_POSTERIOR"
        elif getattr(c, "tipo", None) == "POSTERIOR":
            motivo = "EVIDENCIA_POSTERIOR"
        if motivo:
            rechazadas.append(
                {"nombre": c.nombre, "constructo": c.constructo, "motivo": motivo}
            )
        else:
            permitidas.append(c.nombre)

    return {
        "permitidas": permitidas,
        "rechazadas": rechazadas,
        "veredicto": "PASA",
        "condiciones_verificadas": ["constructo != C3", "tipo != POSTERIOR"],
        "advertencia": (
            "Las características de uso operativo (C3) y toda evidencia "
            "POSTERIOR quedan excluidas como predictores de una decisión previa "
            "a la publicación. Su uso introduciría información que no existía "
            "al decidir."
        ),
    }


@dataclass(slots=True)
class ResultadoEstrategia:
    """Resultado de evaluar una estrategia en desarrollo."""

    estrategia: str
    auc_medio: float | None
    auc_por_pliegue: tuple[float, ...]
    desviacion: float | None
    complejidad: int
    n_caracteristicas_usadas: int
    parametros: dict[str, Any] = field(default_factory=dict)
    nota: str = ""

    def como_diccionario(self) -> dict[str, Any]:
        return {
            "estrategia": self.estrategia,
            "auc_medio": None if self.auc_medio is None else round(self.auc_medio, 6),
            "auc_por_pliegue": [round(a, 6) for a in self.auc_por_pliegue],
            "desviacion": None if self.desviacion is None else round(self.desviacion, 6),
            "complejidad": self.complejidad,
            "n_caracteristicas_usadas": self.n_caracteristicas_usadas,
            "parametros": dict(self.parametros),
            "nota": self.nota,
        }


def _validacion_cruzada(
    X: np.ndarray,
    y: np.ndarray,
    *,
    n_pliegues: int,
    n_repeticiones: int,
    semilla: int,
) -> tuple[float | None, tuple[float, ...]]:
    """AUC medio y por pliegue con validación cruzada repetida estratificada.

    Se usa validación cruzada en lugar de una partición única porque con N=100
    una sola partición deja muy pocas unidades por clase y el AUC resultante
    tiene una varianza enorme.
    """
    from sklearn.model_selection import RepeatedStratifiedKFold

    cv = RepeatedStratifiedKFold(
        n_splits=n_pliegues, n_repeats=n_repeticiones, random_state=semilla
    )
    aucs: list[float] = []
    for idx_tr, idx_te in cv.split(X, y):
        if len(np.unique(y[idx_tr])) < 2 or len(np.unique(y[idx_te])) < 2:
            continue
        a = _ajustar_y_evaluar(X[idx_tr], y[idx_tr], X[idx_te], y[idx_te])
        if a is not None:
            aucs.append(a)
    if not aucs:
        return None, ()
    return float(np.mean(aucs)), tuple(aucs)


def _ajustar_y_evaluar(
    X_tr: np.ndarray, y_tr: np.ndarray, X_te: np.ndarray, y_te: np.ndarray
) -> float | None:
    """Ajusta una regresión logística L2 y devuelve el AUC fuera de muestra."""
    from sklearn.linear_model import LogisticRegression
    from sklearn.preprocessing import StandardScaler

    esc = StandardScaler().fit(X_tr)
    modelo = LogisticRegression(max_iter=2000, C=1.0, penalty="l2")
    modelo.fit(esc.transform(X_tr), y_tr)
    p = modelo.predict_proba(esc.transform(X_te))[:, 1]
    return _auc(y_te, p)


def comparar_estrategias(
    X: np.ndarray,
    y: np.ndarray,
    nombres: Sequence[str],
    *,
    n_pliegues: int = 5,
    n_repeticiones: int = 3,
    semilla: int = 20260707,
) -> dict[str, Any]:
    """Compara las cuatro estrategias sobre datos de desarrollo.

    Selección por mejor AUC medio; empates por menor complejidad. El criterio se
    declara aquí y se aplica mecánicamente, sin inspección del ciego.
    """
    resultados: dict[str, ResultadoEstrategia] = {}
    X = np.asarray(X, dtype=float)
    y = np.asarray(y, dtype=int)

    # --- E1: mejor juez individual -----------------------------------------
    mejor_juez: tuple[str, float, tuple[float, ...]] | None = None
    for j, nombre in enumerate(nombres):
        col = X[:, j : j + 1]
        media, pliegues = _validacion_cruzada(
            col, y, n_pliegues=n_pliegues, n_repeticiones=n_repeticiones, semilla=semilla
        )
        if media is not None and (mejor_juez is None or media > mejor_juez[1]):
            mejor_juez = (nombre, media, pliegues)
    if mejor_juez is not None:
        resultados[E1_MEJOR_JUEZ] = ResultadoEstrategia(
            estrategia=E1_MEJOR_JUEZ,
            auc_medio=mejor_juez[1],
            auc_por_pliegue=mejor_juez[2],
            desviacion=float(np.std(mejor_juez[2], ddof=1)) if len(mejor_juez[2]) > 1 else 0.0,
            complejidad=COMPLEJIDAD[E1_MEJOR_JUEZ],
            n_caracteristicas_usadas=1,
            parametros={"mejor_juez": mejor_juez[0]},
            nota="Un solo juez, sin combinación.",
        )

    # --- E2: logística regularizada L2 -------------------------------------
    media, pliegues = _validacion_cruzada(
        X, y, n_pliegues=n_pliegues, n_repeticiones=n_repeticiones, semilla=semilla
    )
    resultados[E2_LOGISTICA_L2] = ResultadoEstrategia(
        estrategia=E2_LOGISTICA_L2,
        auc_medio=media,
        auc_por_pliegue=pliegues,
        desviacion=float(np.std(pliegues, ddof=1)) if len(pliegues) > 1 else 0.0,
        complejidad=COMPLEJIDAD[E2_LOGISTICA_L2],
        n_caracteristicas_usadas=len(nombres),
        parametros={"C": 1.0, "penalty": "l2", "estandarizado": True},
        nota="Maneja la correlación entre jueces mediante regularización.",
    )

    # --- E3: combinación ponderada -----------------------------------------
    pesos = _pesos_por_aporte(X, y)
    combinada = X @ pesos
    media3, pliegues3 = _validacion_cruzada(
        combinada.reshape(-1, 1), y,
        n_pliegues=n_pliegues, n_repeticiones=n_repeticiones, semilla=semilla,
    )
    resultados[E3_PONDERADA] = ResultadoEstrategia(
        estrategia=E3_PONDERADA,
        auc_medio=media3,
        auc_por_pliegue=pliegues3,
        desviacion=float(np.std(pliegues3, ddof=1)) if len(pliegues3) > 1 else 0.0,
        complejidad=COMPLEJIDAD[E3_PONDERADA],
        n_caracteristicas_usadas=len(nombres),
        parametros={
            "pesos": {n: round(float(w), 6) for n, w in zip(nombres, pesos)},
            "criterio": "aporte individual medido en desarrollo",
        },
        nota="Pesos ajustados solo con datos de desarrollo.",
    )

    # --- E4: modelo simple (1-2 características) ---------------------------
    mejor_simple: tuple[list[int], float, tuple[float, ...]] | None = None
    for i in range(len(nombres)):
        sub = X[:, [i]]
        m, pl = _validacion_cruzada(
            sub, y, n_pliegues=n_pliegues, n_repeticiones=n_repeticiones, semilla=semilla
        )
        if m is not None and (mejor_simple is None or m > mejor_simple[1]):
            mejor_simple = ([i], m, pl)
    for i in range(len(nombres)):
        for j in range(i + 1, len(nombres)):
            sub = X[:, [i, j]]
            m, pl = _validacion_cruzada(
                sub, y, n_pliegues=n_pliegues, n_repeticiones=n_repeticiones, semilla=semilla
            )
            if m is not None and (mejor_simple is None or m > mejor_simple[1]):
                mejor_simple = ([i, j], m, pl)
    if mejor_simple is not None:
        resultados[E4_SIMPLE] = ResultadoEstrategia(
            estrategia=E4_SIMPLE,
            auc_medio=mejor_simple[1],
            auc_por_pliegue=mejor_simple[2],
            desviacion=float(np.std(mejor_simple[2], ddof=1)) if len(mejor_simple[2]) > 1 else 0.0,
            complejidad=COMPLEJIDAD[E4_SIMPLE],
            n_caracteristicas_usadas=len(mejor_simple[0]),
            parametros={
                "caracteristicas": [nombres[i] for i in mejor_simple[0]],
            },
            nota="Modelo simple con una o dos características.",
        )

    # --- Selección ----------------------------------------------------------
    candidatos = [
        (nombre, r)
        for nombre, r in resultados.items()
        if r.auc_medio is not None
    ]
    if not candidatos:
        return {
            "resultados": {k: v.como_diccionario() for k, v in resultados.items()},
            "estrategia_seleccionada": None,
            "motivo_seleccion": "Ninguna estrategia produjo un AUC calculable.",
            "criterio": "mejor AUC medio en desarrollo; empates por menor complejidad",
        }

    candidatos.sort(key=lambda par: (-par[1].auc_medio, par[1].complejidad))
    ganador, res_ganador = candidatos[0]
    empatados = [
        c for c in candidatos
        if res_ganador.auc_medio is not None
        and c[1].auc_medio is not None
        and abs(c[1].auc_medio - res_ganador.auc_medio) < 1e-9
    ]

    return {
        "resultados": {k: v.como_diccionario() for k, v in resultados.items()},
        "estrategia_seleccionada": ganador,
        "auc_desarrollo_seleccionado": round(res_ganador.auc_medio, 6),
        "empates_detectados": [c[0] for c in empatados] if len(empatados) > 1 else [],
        "motivo_seleccion": (
            f"Mejor AUC medio en desarrollo ({res_ganador.auc_medio:.4f}); "
            "sin empates que requieran desempate por complejidad."
            if len(empatados) <= 1
            else f"Empate en AUC; se elige {ganador} por menor complejidad "
                 f"({res_ganador.complejidad})."
        ),
        "criterio": "mejor AUC medio en desarrollo; empates por menor complejidad",
        "datos_usados": "SOLO desarrollo (TRAIN+VALIDATION). El ciego no se consultó.",
    }


def _pesos_por_aporte(X: np.ndarray, y: np.ndarray) -> np.ndarray:
    """Pesos proporcionales al aporte individual medido en desarrollo.

    Se usa el valor absoluto de la correlación de cada característica con la
    etiqueta. Es un criterio simple y auditable: no requiere un ajuste que pueda
    sobreajustar la muestra pequeña, y publica exactamente qué peso recibe cada
    característica.
    """
    X = np.asarray(X, dtype=float)
    y = np.asarray(y, dtype=float)
    pesos = np.zeros(X.shape[1], dtype=float)
    for j in range(X.shape[1]):
        col = X[:, j]
        if np.std(col) == 0 or np.std(y) == 0:
            continue
        pesos[j] = abs(float(np.corrcoef(col, y)[0, 1]))
    total = pesos.sum()
    if total == 0:
        return np.ones(X.shape[1]) / X.shape[1]
    return pesos / total


def ajustar_modelo_final(
    estrategia: str,
    X: np.ndarray,
    y: np.ndarray,
    nombres: Sequence[str],
    *,
    parametros: dict[str, Any],
    semilla: int = 20260707,
) -> dict[str, Any]:
    """Ajusta el modelo de la estrategia seleccionada sobre todo el desarrollo.

    Devuelve un objeto serializable con el modelo ajustado. El ciego se evalúa
    **una sola vez** con este modelo congelado.
    """
    from sklearn.linear_model import LogisticRegression
    from sklearn.preprocessing import StandardScaler

    X = np.asarray(X, dtype=float)
    y = np.asarray(y, dtype=int)

    if estrategia == E1_MEJOR_JUEZ:
        nombre = parametros.get("mejor_juez") or nombres[0]
        idx = list(nombres).index(nombre)
        esc = StandardScaler().fit(X[:, [idx]])
        modelo = LogisticRegression(max_iter=2000, C=1.0)
        modelo.fit(esc.transform(X[:, [idx]]), y)
        return {
            "estrategia": estrategia,
            "caracteristicas": [nombre],
            "escalador": esc,
            "modelo": modelo,
            "coeficientes": {"intercepto": float(modelo.intercept_[0]),
                             "pesos": [float(modelo.coef_[0][0])]},
        }

    if estrategia == E2_LOGISTICA_L2:
        esc = StandardScaler().fit(X)
        modelo = LogisticRegression(max_iter=2000, C=1.0, penalty="l2")
        modelo.fit(esc.transform(X), y)
        return {
            "estrategia": estrategia,
            "caracteristicas": list(nombres),
            "escalador": esc,
            "modelo": modelo,
            "coeficientes": {
                "intercepto": float(modelo.intercept_[0]),
                "pesos": [float(w) for w in modelo.coef_[0]],
            },
        }

    if estrategia == E3_PONDERADA:
        pesos = np.array(
            [parametros["pesos"][n] for n in nombres], dtype=float
        )
        return {
            "estrategia": estrategia,
            "caracteristicas": list(nombres),
            "pesos": pesos,
            "coeficientes": {
                "pesos": {n: float(w) for n, w in zip(nombres, pesos)}
            },
        }

    if estrategia == E4_SIMPLE:
        sub = parametros.get("caracteristicas") or list(nombres[:1])
        idx = [list(nombres).index(c) for c in sub]
        esc = StandardScaler().fit(X[:, idx])
        modelo = LogisticRegression(max_iter=2000, C=1.0)
        modelo.fit(esc.transform(X[:, idx]), y)
        return {
            "estrategia": estrategia,
            "caracteristicas": list(sub),
            "escalador": esc,
            "modelo": modelo,
            "coeficientes": {"intercepto": float(modelo.intercept_[0]),
                             "pesos": [float(w) for w in modelo.coef_[0]]},
        }

    raise ValueError(f"Estrategia desconocida: {estrategia!r}")


def predecir(modelo: dict[str, Any], X: np.ndarray, nombres: Sequence[str]) -> np.ndarray:
    """Aplica un modelo ajustado y devuelve probabilidades."""
    X = np.asarray(X, dtype=float)
    est = modelo["estrategia"]
    if est == E3_PONDERADA:
        pesos = modelo["pesos"]
        z = X @ pesos
        # Escalado logístico estable de la combinación lineal.
        return 1.0 / (1.0 + np.exp(-4.0 * (z - np.mean(z)) / (np.std(z) + 1e-12)))
    idx = [list(nombres).index(c) for c in modelo["caracteristicas"]]
    return modelo["modelo"].predict_proba(modelo["escalador"].transform(X[:, idx]))[:, 1]


def hash_modelo(modelo: dict[str, Any]) -> str:
    """Hash del modelo ajustado, para congelarlo antes de evaluar el ciego."""
    carga: dict[str, Any] = {
        "estrategia": modelo["estrategia"],
        "caracteristicas": list(modelo.get("caracteristicas", [])),
        "coeficientes": modelo.get("coeficientes", {}),
    }
    return hashlib.sha256(
        json.dumps(carga, sort_keys=True, ensure_ascii=False).encode("utf-8")
    ).hexdigest()
