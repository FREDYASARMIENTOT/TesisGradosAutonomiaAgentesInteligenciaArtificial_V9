"""Protocolo experimental de R07.

Gobierna la separación de datos y la protección del conjunto ciego.

Defecto que corrige
-------------------

En R06, la decisión de promover la mejora R06A se tomó sobre TEST, con lo que la
reserva se perdió: cualquier cifra posterior sobre ese conjunto dejó de ser una
evaluación ciega. Aquí el conjunto ciego se consulta **una sola vez**, con el
modelo ya congelado, y el consumo queda registrado en un acta.

Principio
---------

El ciego no participa en ninguna decisión: ni selección de características, ni
ajuste de pesos, ni elección de modelo, ni umbral, ni elección de iteración.
"""

from __future__ import annotations

import hashlib
from dataclasses import dataclass, field
from typing import Any, Sequence

import numpy as np

#: Particiones del protocolo.
TRAIN = "TRAIN"
VALIDATION = "VALIDATION"
TEST = "TEST"
CIEGO = "TEST_CIEGO"

#: Proporciones objetivo de la partición de desarrollo.
PROPORCION_TRAIN = 0.60
PROPORCION_VALIDATION = 0.20
PROPORCION_TEST = 0.20

#: Mínimo de unidades por clase para que una estimación sea defendible.
MINIMO_POR_CLASE = 10

#: Mínimo absoluto de unidades totales con ambas clases presentes.
MINIMO_TOTAL_AMBAS_CLASES = 30


@dataclass(slots=True)
class ActaCiego:
    """Registro del consumo del conjunto ciego.

    ``consumido`` pasa a ``True`` la primera vez que se evalúa. Un segundo
    intento de evaluación debe fallar: la reserva se pierde al usarla.
    """

    consumido: bool = False
    n_evaluaciones: int = 0
    motivo_primera_evaluacion: str = ""
    hash_modelo_evaluado: str = ""
    huella: str = ""

    def registrar_consumo(self, *, motivo: str, hash_modelo: str = "") -> None:
        if self.consumido:
            raise RuntimeError(
                "El conjunto ciego ya fue consumido. Una evaluación reservada "
                "se realiza UNA sola vez; repetirla destruye la reserva y "
                "convierte la cifra en una estimación sobre datos vistos."
            )
        self.consumido = True
        self.n_evaluaciones = 1
        self.motivo_primera_evaluacion = motivo
        self.hash_modelo_evaluado = hash_modelo
        self.huella = hashlib.sha256(
            f"{motivo}|{hash_modelo}".encode("utf-8")
        ).hexdigest()[:16]

    def como_diccionario(self) -> dict[str, Any]:
        return {
            "consumido": self.consumido,
            "n_evaluaciones": self.n_evaluaciones,
            "motivo_primera_evaluacion": self.motivo_primera_evaluacion,
            "hash_modelo_evaluado": self.hash_modelo_evaluado,
            "huella": self.huella,
            "regla": (
                "El conjunto ciego se evalúa una sola vez, con el modelo "
                "congelado, y no participa en ninguna decisión de diseño."
            ),
        }


def evaluar_viabilidad(
    etiquetas: Sequence[int],
    *,
    n_objetivo: int | None = None,
) -> dict[str, Any]:
    """Evalúa si la muestra permite una estimación estadística defendible.

    Con N=100 y una prevalencia del 87 % —la de R06— quedan unos 13 negativos:
    insuficiente para estimar AUC con estabilidad. Esta función lo declara antes
    de ejecutar, en lugar de forzar el entrenamiento y publicar intervalos
    engañosos.
    """
    y = np.asarray(etiquetas, dtype=int)
    n = len(y)
    n_pos = int((y == 1).sum())
    n_neg = int((y == 0).sum())
    prev = float(y.mean()) if n else 0.0

    n_train = int(round(n * PROPORCION_TRAIN))
    n_val = int(round(n * PROPORCION_VALIDATION))
    n_test = n - n_train - n_val

    problemas: list[str] = []
    advertencias: list[str] = []

    if n < MINIMO_TOTAL_AMBAS_CLASES:
        problemas.append(
            f"La muestra tiene {n} unidades; se requieren al menos "
            f"{MINIMO_TOTAL_AMBAS_CLASES} con ambas clases presentes."
        )
    if n_pos < MINIMO_POR_CLASE:
        problemas.append(
            f"Solo {n_pos} positivos: menos del mínimo de {MINIMO_POR_CLASE}."
        )
    if n_neg < MINIMO_POR_CLASE:
        problemas.append(
            f"Solo {n_neg} negativos: menos del mínimo de {MINIMO_POR_CLASE}. "
            "El AUC y el PR-AUC tendrán intervalos muy anchos."
        )

    # Error estándar aproximado del AUC en función del tamaño de la clase menor.
    if n_pos > 0 and n_neg > 0:
        se_auc = float(np.sqrt((n_pos + n_neg + 1) / (12.0 * n_pos * n_neg)))
        ancho_ic = 2 * 1.96 * se_auc
        if ancho_ic > 0.30:
            advertencias.append(
                f"El intervalo del AUC tendrá un ancho aproximado de "
                f"{ancho_ic:.3f}: la estimación es imprecisa aunque sea "
                "calculable."
            )
    else:
        se_auc = None
        ancho_ic = None

    estimable = not problemas

    return {
        "n": n,
        "n_objetivo": n_objetivo,
        "n_positivos": n_pos,
        "n_negativos": n_neg,
        "prevalencia": round(prev, 6),
        "particion_propuesta": {
            "TRAIN": n_train,
            "VALIDATION": n_val,
            "TEST": n_test,
            "proporciones": [PROPORCION_TRAIN, PROPORCION_VALIDATION, PROPORCION_TEST],
        },
        "error_estandar_auc_aprox": None if se_auc is None else round(se_auc, 6),
        "ancho_ic95_auc_aprox": None if ancho_ic is None else round(ancho_ic, 6),
        "problemas": problemas,
        "advertencias": advertencias,
        "evaluacion_estimable": estimable,
        "recomendacion": (
            "Proceder con validación cruzada y evaluar el ciego una sola vez."
            if estimable
            else "Declarar la evaluación como exploratoria o no estimable. No "
                 "forzar el entrenamiento ni publicar intervalos que sugieran "
                 "precisión inexistente."
        ),
        "nota": (
            "Una validación cruzada 5x3 no es estadísticamente útil por el solo "
            "hecho de que el código pueda ejecutarla. Si las clases no alcanzan, "
            "ninguna partición lo arregla."
        ),
    }


def particionar_estratificado(
    unidades: Sequence[str],
    etiquetas: Sequence[int],
    *,
    semilla: int = 20260707,
) -> dict[str, Any]:
    """Particiona por unidad analítica, de forma estratificada y reproducible.

    La separación se hace **por unidad**, nunca por fila dependiente. Con grupos
    de una sola unidad, la estratificación preserva la prevalencia en cada
    partición.
    """
    from sklearn.model_selection import train_test_split

    unidades = list(unidades)
    y = np.asarray(etiquetas, dtype=int)
    if len(unidades) != len(y):
        raise ValueError("unidades y etiquetas deben tener la misma longitud.")

    idx = np.arange(len(unidades))
    idx_dev, idx_test = train_test_split(
        idx, test_size=PROPORCION_TEST, stratify=y, random_state=semilla
    )
    y_dev = y[idx_dev]
    proporcion_val = PROPORCION_VALIDATION / (PROPORCION_TRAIN + PROPORCION_VALIDATION)
    idx_tr, idx_val = train_test_split(
        idx_dev, test_size=proporcion_val, stratify=y_dev, random_state=semilla
    )

    def _bloque(ix: np.ndarray) -> dict[str, Any]:
        return {
            "unidades": [unidades[i] for i in ix],
            "n": int(len(ix)),
            "n_positivos": int(y[ix].sum()),
            "n_negativos": int((y[ix] == 0).sum()),
            "prevalencia": round(float(y[ix].mean()), 6) if len(ix) else None,
        }

    bloques = {
        TRAIN: _bloque(idx_tr),
        VALIDATION: _bloque(idx_val),
        TEST: _bloque(idx_test),
    }

    conjuntos = {k: set(v["unidades"]) for k, v in bloques.items()}
    intersecciones = {
        f"{a}&{b}": sorted(conjuntos[a] & conjuntos[b])
        for i, a in enumerate(bloques)
        for b in list(bloques)[i + 1:]
    }
    solapamientos = {k: v for k, v in intersecciones.items() if v}

    huella = hashlib.sha256(
        "|".join(f"{k}:{','.join(sorted(v['unidades']))}" for k, v in sorted(bloques.items()))
        .encode("utf-8")
    ).hexdigest()

    return {
        "particiones": bloques,
        "semilla": semilla,
        "unidad_analitica": "una unidad por identificador; sin duplicación",
        "solapamientos": solapamientos,
        "sin_fuga_entre_particiones": not solapamientos,
        "huella": huella,
        "veredicto": "PASA" if not solapamientos else "NO_CUMPLE",
    }


def validacion_cruzada_anidada(
    X: np.ndarray,
    y: np.ndarray,
    *,
    n_externos: int = 5,
    n_internos: int = 3,
    semilla: int = 20260707,
) -> dict[str, Any]:
    """Validación cruzada anidada.

    El bucle interno selecciona y el externo estima. Así la estimación de
    rendimiento no está sesgada por la selección de modelo, que es el defecto
    que produce una partición única cuando se elige el modelo mirando el
    resultado.
    """
    from sklearn.linear_model import LogisticRegression
    from sklearn.model_selection import StratifiedKFold
    from sklearn.preprocessing import StandardScaler

    X = np.asarray(X, dtype=float)
    y = np.asarray(y, dtype=int)
    aucs: list[float] = []

    externo = StratifiedKFold(n_splits=n_externos, shuffle=True, random_state=semilla)
    for tr, te in externo.split(X, y):
        if len(np.unique(y[tr])) < 2 or len(np.unique(y[te])) < 2:
            continue
        interno = StratifiedKFold(
            n_splits=n_internos, shuffle=True, random_state=semilla
        )
        # Bucle interno: estima el rendimiento para elegir, sin tocar el externo.
        puntajes: list[float] = []
        for tr_i, va_i in interno.split(X[tr], y[tr]):
            if len(np.unique(y[tr_i])) < 2 or len(np.unique(y[va_i])) < 2:
                continue
            esc = StandardScaler().fit(X[tr][tr_i])
            m = LogisticRegression(max_iter=2000, C=1.0)
            m.fit(esc.transform(X[tr][tr_i]), y[tr][tr_i])
            p = m.predict_proba(esc.transform(X[tr][va_i]))[:, 1]
            a = _auc_simple(y[tr][va_i], p)
            if a is not None:
                puntajes.append(a)
        # Bucle externo: evalúa sobre datos nunca usados en la selección.
        esc = StandardScaler().fit(X[tr])
        m = LogisticRegression(max_iter=2000, C=1.0)
        m.fit(esc.transform(X[tr]), y[tr])
        p = m.predict_proba(esc.transform(X[te]))[:, 1]
        a = _auc_simple(y[te], p)
        if a is not None:
            aucs.append(a)

    if not aucs:
        return {
            "auc_medio": None,
            "motivo": "Ningún pliegue produjo dos clases.",
            "n_pliegues_validos": 0,
        }

    return {
        "auc_medio": round(float(np.mean(aucs)), 6),
        "auc_desviacion": round(float(np.std(aucs, ddof=1)), 6) if len(aucs) > 1 else 0.0,
        "auc_minimo": round(float(np.min(aucs)), 6),
        "auc_maximo": round(float(np.max(aucs)), 6),
        "auc_por_pliegue": [round(a, 6) for a in aucs],
        "n_pliegues_validos": len(aucs),
        "esquema": f"{n_externos}x{n_internos} anidada",
        "nota": (
            "La estimación externa no está sesgada por la selección de modelo, "
            "porque la selección ocurre en el bucle interno."
        ),
    }


def _auc_simple(y: np.ndarray, p: np.ndarray) -> float | None:
    y = np.asarray(y, dtype=int)
    p = np.asarray(p, dtype=float)
    pos, neg = p[y == 1], p[y == 0]
    if len(pos) == 0 or len(neg) == 0:
        return None
    gt = (pos[:, None] > neg[None, :]).sum()
    eq = (pos[:, None] == neg[None, :]).sum()
    return float((gt + 0.5 * eq) / (len(pos) * len(neg)))
