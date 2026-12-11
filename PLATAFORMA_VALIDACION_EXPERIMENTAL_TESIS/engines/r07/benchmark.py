"""Benchmark sintético controlado — Escenario B de R07.

Este módulo construye un problema de discriminación **con solución conocida**,
para medir la capacidad del discriminador sin confundirla con el caso
institucional.

Por qué existe
--------------

Sobre datos institucionales, un AUC alto contra una rúbrica construida con las
mismas características que el modelo recibe es **tautológico**: mide la
capacidad de reconstruir una regla determinista, no de predecir el mundo. El
benchmark separa esa medición.

Contrato del benchmark
----------------------

1. La regla generadora se **publica antes** de ejecutar los jueces.
2. La etiqueta procede del generador, **nunca** de predicciones de jueces.
3. Las características tienen variación real y prevalencia equilibrada (~50 %).
4. El ruido es configurable en tres niveles declarados: 0,05 / 0,15 / 0,30.
5. Se verifica la **no fuga** permutando las etiquetas: el AUC medio debe caer a
   0,5 ± 0,05. Si no cae, el experimento se detiene.

Advertencia
-----------

Un AUC de 0,90 o superior con ruido bajo es un **objetivo de funcionamiento del
benchmark**, no una afirmación sobre la Universidad. Los resultados de este
módulo nunca se agregan a los del escenario institucional.
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass, field
from typing import Any

import numpy as np

from .contratos import ETIQUETA_ESCENARIO_B, VERSION_NUCLEO_R07

#: Versión del generador sintético.
VERSION_BENCHMARK = "R07-BENCH-1.0.0"

#: Niveles de ruido declarados. Se reportan los tres; no se elige el favorable.
NIVELES_RUIDO: tuple[float, ...] = (0.05, 0.15, 0.30)

#: Número de características del benchmark.
N_CARACTERISTICAS = 8

#: Tolerancia de la prueba de permutación: |AUC_medio − 0,5| ≤ tolerancia.
TOLERANCIA_PERMUTACION = 0.05

#: Semilla por defecto del generador.
SEMILLA_BENCHMARK = 20260707


@dataclass(frozen=True, slots=True)
class EspecificacionGenerador:
    """Regla generadora publicada antes de ejecutar cualquier modelo.

    Los coeficientes son **fijos y declarados**, no estimados. Publicarlos antes
    es lo que permite demostrar que la etiqueta no se derivó de las
    predicciones.
    """

    version: str
    n_muestras: int
    n_caracteristicas: int
    ruido: float
    prevalencia_objetivo: float
    coeficientes: tuple[float, ...]
    umbral: float
    semilla: int
    regla_publicada: str

    def como_diccionario(self) -> dict[str, Any]:
        return {
            "version": self.version,
            "n_muestras": self.n_muestras,
            "n_caracteristicas": self.n_caracteristicas,
            "ruido": self.ruido,
            "prevalencia_objetivo": self.prevalencia_objetivo,
            "coeficientes": list(self.coeficientes),
            "umbral": self.umbral,
            "semilla": self.semilla,
            "regla_publicada": self.regla_publicada,
            "etiqueta_escenario": ETIQUETA_ESCENARIO_B,
        }


def _coeficientes_por_defecto() -> tuple[float, ...]:
    """Coeficientes declarados de la regla generadora.

    Se eligen con magnitudes distintas para que las características tengan
    pesos diferentes y el problema no sea degenerado. Ninguno domina de forma
    absoluta: el objetivo es exigir al discriminador combinar información, no
    umbralizar una sola variable.
    """
    return (1.20, 0.95, 0.80, 0.65, 0.50, 0.40, 0.30, 0.25)


def especificacion(
    n_muestras: int = 600,
    ruido: float = 0.05,
    semilla: int = SEMILLA_BENCHMARK,
) -> EspecificacionGenerador:
    """Construye la especificación del generador para un nivel de ruido.

    Se valida que el ruido pertenezca a los niveles declarados. Un nivel no
    declarado cambiaría las condiciones del benchmark sin registrarlo.
    """
    if ruido not in NIVELES_RUIDO:
        raise ValueError(
            f"Nivel de ruido no declarado: {ruido!r}. "
            f"Los niveles publicados son {NIVELES_RUIDO}. Un nivel distinto "
            "exige declararlo antes de ejecutar."
        )
    return EspecificacionGenerador(
        version=VERSION_BENCHMARK,
        n_muestras=n_muestras,
        n_caracteristicas=N_CARACTERISTICAS,
        ruido=ruido,
        prevalencia_objetivo=0.50,
        coeficientes=_coeficientes_por_defecto(),
        umbral=0.0,
        semilla=semilla,
        regla_publicada=(
            "y = 1[ sum_k w_k * z_k + eps > 0 ], con z_k ~ N(0,1) "
            "estandarizadas y eps ~ Logistico(0, ruido). Los pesos w_k estan "
            "declarados en 'coeficientes'. La etiqueta NO depende de ninguna "
            "prediccion de juez ni de modelo alguno."
        ),
    )


@dataclass(frozen=True, slots=True)
class DatasetSintetico:
    """Dataset del benchmark, con su etiqueta y su procedencia."""

    X: np.ndarray
    y: np.ndarray
    nombres_caracteristicas: tuple[str, ...]
    especificacion: EspecificacionGenerador
    semilla: int
    hash_dataset: str = ""
    etiqueta_escenario: str = ETIQUETA_ESCENARIO_B
    version_nucleo: str = VERSION_NUCLEO_R07

    def como_diccionario(self) -> dict[str, Any]:
        return {
            "n_muestras": int(self.X.shape[0]),
            "n_caracteristicas": int(self.X.shape[1]),
            "prevalencia": round(float(np.mean(self.y)), 6),
            "n_positivos": int(np.sum(self.y == 1)),
            "n_negativos": int(np.sum(self.y == 0)),
            "nombres_caracteristicas": list(self.nombres_caracteristicas),
            "especificacion": self.especificacion.como_diccionario(),
            "semilla": self.semilla,
            "hash_dataset": self.hash_dataset,
            "etiqueta_escenario": self.etiqueta_escenario,
            "version_nucleo": self.version_nucleo,
            "advertencia": (
                "Resultado de un benchmark sintético controlado. NO es "
                "rendimiento sobre la Universidad ni resultado de investigación "
                "empírica. No se agrega con el escenario institucional."
            ),
        }


def generar_benchmark(
    n_muestras: int = 600,
    ruido: float = 0.05,
    semilla: int = SEMILLA_BENCHMARK,
) -> DatasetSintetico:
    """Genera el benchmark sintético completo.

    Procedimiento:

    1. Se sortean ``n_caracteristicas`` variables normales independientes.
    2. Se estandarizan para que los coeficientes sean comparables.
    3. Se aplica la combinación lineal declarada.
    4. Se añade ruido logístico de escala ``ruido``.
    5. La etiqueta es el signo de la señal más el ruido.

    La etiqueta depende **solo** del generador. Ningún juez, ninguna predicción y
    ninguna referencia externa intervienen.
    """
    esp = especificacion(n_muestras=n_muestras, ruido=ruido, semilla=semilla)
    rng = np.random.default_rng(semilla)

    Z = rng.standard_normal((n_muestras, esp.n_caracteristicas))
    # Estandarización: hace comparables los coeficientes declarados.
    Z = (Z - Z.mean(axis=0)) / (Z.std(axis=0) + 1e-12)

    w = np.asarray(esp.coeficientes, dtype=float)
    senal = Z @ w

    # Ruido logístico de escala declarada, centrado en cero.
    u = rng.uniform(1e-12, 1 - 1e-12, size=n_muestras)
    eps = ruido * np.log(u / (1 - u))

    y = (senal + eps > esp.umbral).astype(int)

    nombres = tuple(f"x{i + 1}" for i in range(esp.n_caracteristicas))
    ds = DatasetSintetico(
        X=Z.astype(float),
        y=y,
        nombres_caracteristicas=nombres,
        especificacion=esp,
        semilla=semilla,
    )
    return DatasetSintetico(
        X=ds.X,
        y=ds.y,
        nombres_caracteristicas=ds.nombres_caracteristicas,
        especificacion=ds.especificacion,
        semilla=ds.semilla,
        hash_dataset=_hash_arrays(ds.X, ds.y),
    )


def _hash_arrays(X: np.ndarray, y: np.ndarray) -> str:
    """Hash determinista del contenido del dataset.

    Se redondea antes de hashear para que el hash no dependa de ruido de
    representación en punto flotante entre plataformas.
    """
    h = hashlib.sha256()
    h.update(np.round(X, 10).tobytes())
    h.update(y.astype(np.int64).tobytes())
    return h.hexdigest()


def permutar_etiquetas(
    ds: DatasetSintetico,
    *,
    n_permutaciones: int = 100,
    semilla: int = 20260708,
) -> dict[str, Any]:
    """Prueba de no fuga por permutación de etiquetas.

    Se ajusta un modelo simple sobre las características con la etiqueta
    **permutada** y se mide su AUC **fuera de muestra**, mediante validación
    cruzada. Si existe fuga —si alguna característica contiene la respuesta—,
    el AUC se mantendrá alto. Si no hay fuga, debe caer a ~0,5.

    Nota metodológica. Medir el AUC de un modelo con etiquetas permutadas
    *sobre los mismos datos con los que se ajustó* mide sobreajuste, no fuga:
    con 8 características y n=600, una regresión logística ajusta una parte del
    ruido y produce un AUC en muestra de ~0,56 sin que exista ninguna fuga. Ese
    error produciría un falso positivo de fuga y detendría el experimento sin
    motivo. Por eso la medición es siempre fuera de muestra.

    Un AUC medio fuera de la tolerancia declarada **detiene el experimento**.
    """
    from sklearn.linear_model import LogisticRegression
    from sklearn.model_selection import StratifiedKFold, cross_val_predict

    rng = np.random.default_rng(semilla)
    aucs: list[float] = []
    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=semilla)

    for _ in range(n_permutaciones):
        y_perm = rng.permutation(ds.y)
        if len(np.unique(y_perm)) < 2:
            continue
        modelo = LogisticRegression(max_iter=1000, C=1.0)
        p = cross_val_predict(
            modelo, ds.X, y_perm, cv=cv, method="predict_proba"
        )[:, 1]
        a = _auc(y_perm, p)
        if a is not None:
            aucs.append(a)

    if not aucs:
        return {
            "n_permutaciones": 0,
            "auc_medio": None,
            "veredicto": "NO_CALCULABLE",
            "motivo": "Ninguna permutación produjo dos clases.",
        }

    media = float(np.mean(aucs))
    desv = float(np.std(aucs, ddof=1)) if len(aucs) > 1 else 0.0
    desviacion_de_azar = abs(media - 0.5)
    no_fuga = desviacion_de_azar <= TOLERANCIA_PERMUTACION

    return {
        "n_permutaciones": len(aucs),
        "auc_medio": round(media, 6),
        "auc_desviacion": round(desv, 6),
        "auc_minimo": round(float(np.min(aucs)), 6),
        "auc_maximo": round(float(np.max(aucs)), 6),
        "desviacion_de_azar": round(desviacion_de_azar, 6),
        "tolerancia": TOLERANCIA_PERMUTACION,
        "veredicto": "PASA" if no_fuga else "FUGA_CONFIRMADA",
        "interpretacion": (
            "El AUC con etiquetas permutadas cae al nivel del azar: no hay "
            "fuga de la etiqueta hacia las características."
            if no_fuga
            else "El AUC con etiquetas permutadas NO cae al azar: existe fuga. "
                 "El experimento debe detenerse."
        ),
    }


def _auc(y: np.ndarray, p: np.ndarray) -> float | None:
    """AUC por el estadístico de Mann-Whitney, con empates a 0,5."""
    y = np.asarray(y, dtype=int)
    p = np.asarray(p, dtype=float)
    pos = p[y == 1]
    neg = p[y == 0]
    if len(pos) == 0 or len(neg) == 0:
        return None
    comparaciones = (pos[:, None] > neg[None, :]).astype(float)
    empates = (pos[:, None] == neg[None, :]).astype(float)
    return float((comparaciones.sum() + 0.5 * empates.sum()) / (len(pos) * len(neg)))


def evaluar_benchmark_completo(
    n_muestras: int = 600,
    semilla: int = SEMILLA_BENCHMARK,
    n_permutaciones: int = 100,
) -> dict[str, Any]:
    """Ejecuta el benchmark en los tres niveles de ruido declarados.

    Reporta los tres niveles sin seleccionar el favorable. El objetivo de
    AUC ≥ 0,90 aplica al nivel de ruido bajo, y siempre que la prueba de
    permutación haya pasado.
    """
    from sklearn.linear_model import LogisticRegression
    from sklearn.model_selection import StratifiedKFold, cross_val_predict

    resultados: dict[str, Any] = {}
    for ruido in NIVELES_RUIDO:
        ds = generar_benchmark(n_muestras=n_muestras, ruido=ruido, semilla=semilla)
        cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=semilla)
        modelo = LogisticRegression(max_iter=2000, C=1.0)
        p = cross_val_predict(
            modelo, ds.X, ds.y, cv=cv, method="predict_proba"
        )[:, 1]
        auc = _auc(ds.y, p)
        resultados[f"ruido_{ruido:.2f}"] = {
            "ruido": ruido,
            "n_muestras": int(ds.X.shape[0]),
            "prevalencia": round(float(np.mean(ds.y)), 6),
            "auc_validacion_cruzada": None if auc is None else round(auc, 6),
            "hash_dataset": ds.hash_dataset,
            "alcanza_objetivo_090": bool(auc is not None and auc >= 0.90),
        }

    perm = permutar_etiquetas(
        generar_benchmark(n_muestras=n_muestras, ruido=0.05, semilla=semilla),
        n_permutaciones=n_permutaciones,
    )

    bajo = resultados["ruido_0.05"]["auc_validacion_cruzada"]
    objetivo = bool(bajo is not None and bajo >= 0.90)

    return {
        "escenario": ETIQUETA_ESCENARIO_B,
        "version_benchmark": VERSION_BENCHMARK,
        "especificacion": especificacion(
            n_muestras=n_muestras, ruido=0.05, semilla=semilla
        ).como_diccionario(),
        "resultados_por_ruido": resultados,
        "prueba_permutacion": perm,
        "objetivo_auc_090_ruido_bajo": objetivo,
        "veredicto": (
            "PASA" if (objetivo and perm["veredicto"] == "PASA") else "NO_CUMPLE"
        ),
        "advertencia": (
            "Benchmark sintético controlado. No es rendimiento sobre la "
            "Universidad. No se agrega con el escenario institucional."
        ),
    }
