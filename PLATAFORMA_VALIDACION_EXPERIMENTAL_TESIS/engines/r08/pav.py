"""PAV — Pool Adjacent Violators (regresion isotonica) para R08.

Implementacion paso a paso del algoritmo declarado en la especificacion:

    1. Ordenar las predicciones.
    2. Inicializar bloques.
    3. Calcular frecuencias observadas.
    4. Identificar inversiones de monotonia.
    5. Fusionar bloques adyacentes.
    6. Calcular promedios ponderados.
    7. Repetir hasta obtener monotonia.
    8. Construir el calibrador.
    9. Congelar el calibrador.
   10. Evaluarlo en TEST una sola vez.

REGLAS
======
* El calibrador se ajusta EXCLUSIVAMENTE con TRAIN. Nunca con TEST.
* Se prefieren probabilidades OUT-OF-FOLD de TRAIN para reducir el optimismo por
  ajustar sobre predicciones de entrenamiento.
* **PAV calibra probabilidades. NO garantiza mejorar el AUC.** Presentarlo como
  mejora de discriminacion seria un error conceptual. Ademas, al ser PAV monotono
  no decreciente, el AUC-ROC y el PR-AUC de la senal cruda y de la calibrada
  **coinciden**: es una comprobacion de coherencia, no un resultado.
* La decision se toma sobre ``p_calibrada`` (``p_decision = p_calibrada``), de modo
  que el umbral se selecciona sobre la senal calibrada y solo con desarrollo.
* Si el calibrador colapsa a una constante se declara ``calibrador_degenerado`` y
  estado ``NO_CALIBRABLE``, y la discriminacion se publica sobre la senal cruda.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Sequence

from .contratos import hash_estable

VERSION_PAV_R08 = "R08-PAV-1.0.0"


@dataclass
class BloqueIsotonico:
    """Un bloque del calibrador isotonico."""

    indice: int
    valor_min: float
    valor_max: float
    n: int
    n_positivos: int
    n_negativos: int
    frecuencia_observada: float
    suma_probabilidades: float

    @property
    def valor_calibrado(self) -> float:
        return self.frecuencia_observada

    def como_diccionario(self) -> dict[str, Any]:
        return {
            "bloque": self.indice,
            "corte_inferior": round(self.valor_min, 8),
            "corte_superior": round(self.valor_max, 8),
            "n": self.n,
            "n_positivos": self.n_positivos,
            "n_negativos": self.n_negativos,
            "frecuencia_observada": round(self.frecuencia_observada, 8),
            "valor_calibrado": round(self.valor_calibrado, 8),
            "probabilidad_media_original": round(
                self.suma_probabilidades / self.n, 8
            )
            if self.n
            else None,
        }


@dataclass
class CalibradorPAV:
    """Calibrador isotonico congelado.

    Se aplica por interpolacion escalonada: todas las probabilidades dentro del
    rango de un bloque reciben la frecuencia observada de ese bloque.
    """

    bloques: list[BloqueIsotonico]
    version: str
    particion_ajuste: str
    n_ajuste: int
    semilla: int
    degenerado: bool = False
    estado: str = "CALIBRABLE"
    notas: list[str] = field(default_factory=list)

    @property
    def n_bloques(self) -> int:
        return len(self.bloques)

    @property
    def es_monotono(self) -> bool:
        valores = [b.frecuencia_observada for b in self.bloques]
        return all(valores[i] <= valores[i + 1] for i in range(len(valores) - 1))

    @property
    def hash_calibrador(self) -> str:
        return hash_estable(
            {
                "version": self.version,
                "particion_ajuste": self.particion_ajuste,
                "n_ajuste": self.n_ajuste,
                "degenerado": self.degenerado,
                "bloques": [b.como_diccionario() for b in self.bloques],
            }
        )

    def predecir(self, probabilidad: float) -> float:
        """Aplica el calibrador a una probabilidad.

        Fuera del rango ajustado se saturan los extremos: extrapolar seria afirmar
        algo que el ajuste no respalda.
        """
        if not self.bloques:
            return probabilidad
        if probabilidad <= self.bloques[0].valor_min:
            return self.bloques[0].frecuencia_observada
        if probabilidad >= self.bloques[-1].valor_max:
            return self.bloques[-1].frecuencia_observada
        for bloque in self.bloques:
            if bloque.valor_min <= probabilidad <= bloque.valor_max:
                return bloque.frecuencia_observada
        # Entre bloques (hueco): se adopta el bloque precedente.
        anterior = self.bloques[0]
        for bloque in self.bloques:
            if bloque.valor_min > probabilidad:
                break
            anterior = bloque
        return anterior.frecuencia_observada

    def aplicar(
        self, probabilidades: Sequence[float | None]
    ) -> list[float | None]:
        """Aplica el calibrador conservando las abstenciones.

        Una abstencion (``None``) NO se convierte en una probabilidad calibrada:
        se conserva como ``None``. Calibrar un valor ausente inventaria una
        probabilidad que no existe.
        """
        return [
            None if p is None else self.predecir(float(p)) for p in probabilidades
        ]

    def como_diccionario(self) -> dict[str, Any]:
        return {
            "version": self.version,
            "particion_ajuste": self.particion_ajuste,
            "n_ajuste": self.n_ajuste,
            "semilla": self.semilla,
            "n_bloques": self.n_bloques,
            "es_monotono": self.es_monotono,
            "degenerado": self.degenerado,
            "estado": self.estado,
            "hash_calibrador": self.hash_calibrador,
            "tamanos_de_bloque": [b.n for b in self.bloques],
            "valores_de_corte": [
                [round(b.valor_min, 8), round(b.valor_max, 8)] for b in self.bloques
            ],
            "frecuencias_observadas": [round(b.frecuencia_observada, 8) for b in self.bloques],
            "bloques": [b.como_diccionario() for b in self.bloques],
            "notas": self.notas,
            "advertencia": (
                "PAV calibra probabilidades. No garantiza mejorar el AUC: la "
                "discriminacion se reporta sobre la senal cruda."
            ),
        }


def _bloque_inicial(
    indice: int, valor: float, etiqueta: int, probabilidad: float
) -> BloqueIsotonico:
    return BloqueIsotonico(
        indice=indice,
        valor_min=valor,
        valor_max=valor,
        n=1,
        n_positivos=1 if etiqueta == 1 else 0,
        n_negativos=0 if etiqueta == 1 else 1,
        frecuencia_observada=float(etiqueta),
        suma_probabilidades=probabilidad,
    )


def _fusionar(a: BloqueIsotonico, b: BloqueIsotonico) -> BloqueIsotonico:
    """Fusiona dos bloques adyacentes con promedio PONDERADO por tamano.

    El promedio ponderado es lo que hace correcto al PAV: un bloque con mas casos
    pesa mas en la frecuencia resultante.
    """
    n = a.n + b.n
    n_pos = a.n_positivos + b.n_positivos
    return BloqueIsotonico(
        indice=a.indice,
        valor_min=min(a.valor_min, b.valor_min),
        valor_max=max(a.valor_max, b.valor_max),
        n=n,
        n_positivos=n_pos,
        n_negativos=a.n_negativos + b.n_negativos,
        frecuencia_observada=n_pos / n if n else 0.0,
        suma_probabilidades=a.suma_probabilidades + b.suma_probabilidades,
    )


def ajustar_pav(
    probabilidades: Sequence[float],
    etiquetas: Sequence[int],
    *,
    particion: str = "TRAIN",
    semilla: int = 20261208,
) -> CalibradorPAV:
    """Ajusta el calibrador isotonico mediante PAV.

    Parameters
    ----------
    probabilidades:
        Probabilidades del modelo. Deben ser de TRAIN (idealmente out-of-fold).
    etiquetas:
        Etiquetas binarias observadas en TRAIN.
    particion:
        Nombre de la particion de ajuste. Debe ser TRAIN.
    """
    if particion != "TRAIN":
        raise ValueError(
            "PAV solo puede ajustarse con TRAIN. Ajustar con otra particion "
            f"invalida el experimento (recibido: {particion})."
        )

    pares = [
        (float(p), int(y))
        for p, y in zip(probabilidades, etiquetas)
        if y in (0, 1) and p is not None
    ]
    if not pares:
        return CalibradorPAV(
            bloques=[],
            version=VERSION_PAV_R08,
            particion_ajuste=particion,
            n_ajuste=0,
            semilla=semilla,
            degenerado=True,
            estado="NO_CALIBRABLE",
            notas=["No hay pares evaluables en TRAIN; el calibrador no es ajustable."],
        )

    # Paso 1: ordenar las predicciones de forma estable.
    pares.sort(key=lambda t: (t[0], t[1]))

    # Paso 2: inicializar un bloque por observacion.
    bloques: list[BloqueIsotonico] = [
        _bloque_inicial(i, p, y, p) for i, (p, y) in enumerate(pares)
    ]

    # Pasos 3 a 7: identificar inversiones y fusionar hasta obtener monotonia.
    #
    # Se fusionan dos casos:
    #   1. Inversion de monotonia (frecuencia decreciente): el caso clasico de PAV.
    #   2. Valores de prediccion IGUALES: pertenecen al mismo bloque por definicion.
    #      Sin esta segunda regla, probabilidades empatadas producen un bloque por
    #      observacion y el calibrador no detecta su propia degeneracion.
    n_fusiones = 0
    cambio = True
    while cambio:
        cambio = False
        for i in range(len(bloques) - 1):
            misma_prediccion = bloques[i].valor_max == bloques[i + 1].valor_min
            inversion = bloques[i].frecuencia_observada > bloques[i + 1].frecuencia_observada
            if inversion or misma_prediccion:
                fusionado = _fusionar(bloques[i], bloques[i + 1])
                bloques[i : i + 2] = [fusionado]
                n_fusiones += 1
                cambio = True
                break

    # Reindexar.
    for i, bloque in enumerate(bloques):
        bloque.indice = i

    notas = [
        f"Fusiones aplicadas hasta obtener monotonia: {n_fusiones}.",
        f"Bloques resultantes: {len(bloques)} de {len(pares)} observaciones.",
    ]

    calibrador = CalibradorPAV(
        bloques=bloques,
        version=VERSION_PAV_R08,
        particion_ajuste=particion,
        n_ajuste=len(pares),
        semilla=semilla,
        notas=notas,
    )

    # Paso 8 y 9: construir y congelar. Se detecta degeneracion.
    if len(bloques) <= 1:
        calibrador.degenerado = True
        calibrador.estado = "NO_CALIBRABLE"
        calibrador.notas.append(
            "El calibrador colapso a un unico bloque: la probabilidad calibrada es "
            "una constante. Se declara NO_CALIBRABLE y la discriminacion se publica "
            "sobre la senal cruda."
        )
    elif len(bloques) < 3:
        calibrador.notas.append(
            "Menos de tres bloques: la granularidad del calibrador es muy baja. "
            "La medida de calibracion debe interpretarse con cautela."
        )

    return calibrador


def verificar_monotonia(calibrador: CalibradorPAV) -> dict[str, Any]:
    """Verifica la monotonia no decreciente del calibrador."""
    valores = [b.frecuencia_observada for b in calibrador.bloques]
    inversiones = [
        i for i in range(len(valores) - 1) if valores[i] > valores[i + 1]
    ]
    return {
        "n_bloques": len(valores),
        "monotono_no_decreciente": len(inversiones) == 0,
        "n_inversiones": len(inversiones),
        "posiciones_invertidas": inversiones,
        "veredicto": "PASA" if not inversiones else "NO_CUMPLE",
    }


def evaluar_pav_en_test(
    calibrador: CalibradorPAV,
    probabilidades_test: Sequence[float],
    etiquetas_test: Sequence[int],
    probabilidades_train: Sequence[float],
    etiquetas_train: Sequence[int],
    *,
    n_bins: int = 10,
) -> dict[str, Any]:
    """Evalua el calibrador congelado en TEST, comparando antes y despues.

    Se conserva la distincion entre discriminacion (senal cruda) y calibracion
    (senal calibrada). NO se presenta PAV como mejora de AUC.
    """
    from .metricas import (
        auc_roc,
        brier_score,
        curva_calibracion,
        ece,
        log_loss,
        linea_base_constante,
        comparar_con_constante,
    )

    p_cal = calibrador.aplicar(probabilidades_test)

    antes = {
        "auc_roc": auc_roc(etiquetas_test, probabilidades_test),
        "brier_score": brier_score(etiquetas_test, probabilidades_test),
        "log_loss": log_loss(etiquetas_test, probabilidades_test),
        "ece": (ece(etiquetas_test, probabilidades_test, n_bins=n_bins) or {}).get("ece"),
    }
    despues = {
        "auc_roc": auc_roc(etiquetas_test, p_cal),
        "brier_score": brier_score(etiquetas_test, p_cal),
        "log_loss": log_loss(etiquetas_test, p_cal),
        "ece": (ece(etiquetas_test, p_cal, n_bins=n_bins) or {}).get("ece"),
    }

    constante = linea_base_constante(etiquetas_train, etiquetas_test, n_bins=n_bins)

    def _mejora(clave: str, menor_es_mejor: bool) -> Any:
        a, b = antes.get(clave), despues.get(clave)
        if a is None or b is None:
            return None
        return round((a - b) if menor_es_mejor else (b - a), 6)

    return {
        "version_pav": calibrador.version,
        "hash_calibrador": calibrador.hash_calibrador,
        "particion_ajuste": calibrador.particion_ajuste,
        "particion_evaluacion": "TEST",
        "n_test": len([y for y in etiquetas_test if y in (0, 1)]),
        "n_bloques": calibrador.n_bloques,
        "calibrador_degenerado": calibrador.degenerado,
        "estado": calibrador.estado,
        "antes_pav": antes,
        "despues_pav": despues,
        "mejora_brier": _mejora("brier_score", True),
        "mejora_ece": _mejora("ece", True),
        "mejora_log_loss": _mejora("log_loss", True),
        "delta_auc": _mejora("auc_roc", False),
        "linea_base_constante": constante,
        "comparacion_con_constante": comparar_con_constante(
            {"no_calculable": False, **despues},
            constante.get("metricas_constante", {"no_calculable": True}),
        ),
        "curva_calibracion_original": curva_calibracion(
            etiquetas_test, probabilidades_test, n_bins=n_bins
        ),
        "curva_calibracion_pav": curva_calibracion(etiquetas_test, p_cal, n_bins=n_bins),
        "advertencia": (
            "PAV calibra probabilidades. Un cambio en el AUC no es su objetivo y no "
            "debe presentarse como mejora de discriminacion. La discriminacion se "
            "reporta sobre la senal cruda."
        ),
    }


def probabilidades_out_of_fold(
    probabilidades: Sequence[float],
    etiquetas: Sequence[int],
    grupos: Sequence[str],
    *,
    n_pliegues: int = 5,
    semilla: int = 20261208,
) -> dict[str, Any]:
    """Genera probabilidades out-of-fold por grupos para reducir el optimismo.

    Ajustar el calibrador sobre las predicciones de entrenamiento del propio
    modelo produce un optimismo conocido. El uso out-of-fold lo reduce.

    La particion se hace por GRUPOS, no por filas: de lo contrario la dependencia
    interna rompe la independencia de los pliegues.
    """
    import random

    grupos_unicos = sorted(set(grupos))
    if len(grupos_unicos) < n_pliegues:
        return {
            "disponible": False,
            "motivo": (
                f"Solo {len(grupos_unicos)} grupos para {n_pliegues} pliegues. No es "
                "posible construir pliegues por grupos."
            ),
            "n_grupos": len(grupos_unicos),
        }

    rng = random.Random(semilla)
    mezclados = list(grupos_unicos)
    rng.shuffle(mezclados)
    asignacion = {
        grupo: i % n_pliegues for i, grupo in enumerate(mezclados)
    }

    pliegues: dict[int, dict[str, Any]] = {
        k: {"indices": [], "grupos": []} for k in range(n_pliegues)
    }
    for idx, grupo in enumerate(grupos):
        k = asignacion[grupo]
        pliegues[k]["indices"].append(idx)
        pliegues[k]["grupos"].append(grupo)

    return {
        "disponible": True,
        "n_pliegues": n_pliegues,
        "semilla": semilla,
        "unidad_de_agrupacion": "grupo de dependencia",
        "n_grupos": len(grupos_unicos),
        "tamano_pliegues": {k: len(v["indices"]) for k, v in pliegues.items()},
        "pliegues": {k: v["indices"] for k, v in pliegues.items()},
        "nota": (
            "Los pliegues se construyen agrupando por la unidad de dependencia. Un "
            "pliegue nunca comparte grupo con otro."
        ),
    }
