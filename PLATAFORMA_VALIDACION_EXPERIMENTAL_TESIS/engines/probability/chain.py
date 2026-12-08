"""Cadena probabilística: p_raw → p_bayes → p_declarada → p_corregida.

Requisito (sección 6.10.A): el motor debe conservar **separados** los cuatro
valores. El motor no cambia automáticamente un valor por otro.

Cada transformación declara:

* su **finalidad** (calibrar decisiones, construir un diagrama de confiabilidad
  o diagnosticar),
* la **partición que consume**,
* si **afecta o no las decisiones**.

Esa trazabilidad es lo que permite distinguir el PAV usado como calibrador del
PAV usado como procedimiento de diagrama, distinción que el protocolo exige de
forma explícita.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import Any, Sequence

from ..statistics.contracts import (
    CadenaProbabilistica,
    ErrorDeContrato,
    TrazabilidadTransformacion,
)


@dataclass
class PasoTransformacion:
    """Un eslabón documentado de la cadena probabilística."""

    nombre: str
    entrada: str
    salida: str
    formula: str
    trazabilidad: TrazabilidadTransformacion
    n_afectados: int = 0

    def como_diccionario(self) -> dict[str, Any]:
        t = self.trazabilidad
        return {
            "nombre": self.nombre,
            "entrada": self.entrada,
            "salida": self.salida,
            "formula": self.formula,
            "finalidad": t.finalidad,
            "particion_ajuste": t.particion_ajuste,
            "afecta_decisiones": t.afecta_decisiones,
            "datos_consumidos": list(t.datos_consumidos),
            "notas": t.notas,
            "n_afectados": self.n_afectados,
        }


# ---------------------------------------------------------------------------
# Agregación bayesiana
# ---------------------------------------------------------------------------


def razon_verosimilitud(p: float, *, eps: float = 1e-9) -> float:
    """Convierte una probabilidad en razón de verosimilitud (odds)."""
    p_acotada = min(max(p, eps), 1.0 - eps)
    return p_acotada / (1.0 - p_acotada)


def agregar_bayes(
    probabilidades: Sequence[float],
    *,
    prior: float = 0.5,
    pesos: Sequence[float] | None = None,
    eps: float = 1e-9,
) -> float:
    """Agrega señales independientes en una probabilidad posterior.

    Fórmula: odds_posterior = odds_prior * Π (LR_i ^ w_i).

    Advertencia metodológica explícita: la agregación bayesiana de esta forma
    **supone independencia condicional** entre las señales. Cuando las fases
    comparten evidencia —lo habitual— las señales están correlacionadas y el
    posterior resulta sobreconfiado. El motor no oculta esta suposición: la
    declara en la fórmula y quien la use debe verificarla.

    Los ``pesos`` permiten atenuar señales; un peso de 1.0 no atenúa.
    """
    if not probabilidades:
        raise ErrorDeContrato("No hay señales que agregar")
    if pesos is not None and len(pesos) != len(probabilidades):
        raise ErrorDeContrato(
            "El número de pesos debe coincidir con el número de señales"
        )
    if not 0.0 < prior < 1.0:
        raise ErrorDeContrato("El prior debe estar estrictamente en (0, 1)")

    log_odds = math.log(prior / (1.0 - prior))
    for i, p in enumerate(probabilidades):
        if not 0.0 <= p <= 1.0:
            raise ErrorDeContrato(
                f"Señal {i} fuera de [0, 1]: {p!r}"
            )
        peso = 1.0 if pesos is None else pesos[i]
        p_acotada = min(max(p, eps), 1.0 - eps)
        log_odds += peso * (math.log(p_acotada) - math.log(1.0 - p_acotada))
    # Conversión estable de log-odds a probabilidad.
    if log_odds >= 0:
        return 1.0 / (1.0 + math.exp(-log_odds))
    ex = math.exp(log_odds)
    return ex / (1.0 + ex)


def agregar_promedio(
    probabilidades: Sequence[float], *, pesos: Sequence[float] | None = None
) -> float:
    """Agregación por promedio ponderado. Alternativa a la bayesiana.

    A diferencia de la bayesiana, no satura hacia 0 o 1 con muchas señales, por
    lo que es menos propensa a la sobreconfianza cuando las señales están
    correlacionadas.
    """
    if not probabilidades:
        raise ErrorDeContrato("No hay señales que agregar")
    if pesos is None:
        return sum(probabilidades) / len(probabilidades)
    if len(pesos) != len(probabilidades):
        raise ErrorDeContrato("Pesos y señales deben coincidir en longitud")
    total = sum(pesos)
    if total <= 0:
        raise ErrorDeContrato("La suma de pesos debe ser positiva")
    return sum(p * w for p, w in zip(probabilidades, pesos)) / total


# ---------------------------------------------------------------------------
# Construcción de la cadena
# ---------------------------------------------------------------------------


@dataclass
class ResultadoCadena:
    cadena: CadenaProbabilistica
    pasos: list[PasoTransformacion] = field(default_factory=list)
    advertencias: list[str] = field(default_factory=list)

    def como_diccionario(self) -> dict[str, Any]:
        return {
            "cadena": self.cadena.como_diccionario(),
            "pasos": [p.como_diccionario() for p in self.pasos],
            "advertencias": list(self.advertencias),
        }


def construir_cadena(
    p_raw: float,
    *,
    senales_fase: Sequence[float] | None = None,
    pesos: Sequence[float] | None = None,
    prior: float = 0.5,
    metodo_agregacion: str = "bayes",
    p_declarada: float | None = None,
    calibrador: Any | None = None,
    particion_calibracion: str | None = None,
) -> ResultadoCadena:
    """Construye la cadena probabilística completa con su trazabilidad.

    Parámetros
    ----------
    p_raw:
        Probabilidad inicial del sistema.
    senales_fase:
        Señales por fase que se agregan. Si se omiten, ``p_bayes`` queda vacío.
    metodo_agregacion:
        ``bayes`` (razón de verosimilitud) o ``promedio`` (ponderado). Se
        declara cuál se usó y con qué suposición.
    p_declarada:
        Probabilidad declarada por el juez o sistema evaluador. Si se omite, se
        registra como ausente en lugar de rellenarla con otro valor.
    calibrador:
        Modelo isotónico ya ajustado. Si se pasa, produce ``p_corregida``.
        El calibrador **no** se ajusta aquí: llega ajustado, y su trazabilidad
        indica con qué partición se ajustó.

    Regla dura: el motor **no** sustituye ``p_declarada`` por ``p_bayes`` ni
    ``p_corregida`` por ``p_raw``. Si un valor no existe, queda ``None``.
    """
    pasos: list[PasoTransformacion] = []
    advertencias: list[str] = []

    if not 0.0 <= p_raw <= 1.0:
        raise ErrorDeContrato(f"p_raw debe estar en [0, 1]; se recibió {p_raw!r}")

    pasos.append(
        PasoTransformacion(
            nombre="p_raw_observada",
            entrada="—",
            salida="p_raw",
            formula="Probabilidad inicial del sistema, tal como la produce el flujo.",
            trazabilidad=TrazabilidadTransformacion(
                nombre="origen_p_raw",
                finalidad="diagnostico",
                particion_ajuste=None,
                afecta_decisiones=False,
                datos_consumidos=(),
                notas=(
                    "Valor de origen. No lo produce una transformación de este "
                    "motor y el motor no lo modifica."
                ),
            ),
            n_afectados=1,
        )
    )

    p_bayes: float | None = None
    if senales_fase:
        if metodo_agregacion == "bayes":
            p_bayes = agregar_bayes(senales_fase, prior=prior, pesos=pesos)
            formula = (
                "odds(p_bayes) = odds(prior) * Π LR_i^w_i, con "
                "LR_i = p_i/(1-p_i). Supone independencia condicional entre "
                "señales."
            )
            advertencias.append(
                "La agregación bayesiana supone independencia condicional entre "
                "las señales. Si las fases comparten evidencia, el posterior "
                "estará sobreconfiado y debe verificarse."
            )
        elif metodo_agregacion == "promedio":
            p_bayes = agregar_promedio(senales_fase, pesos=pesos)
            formula = "p_bayes = Σ(w_i * p_i) / Σ(w_i). No supone independencia."
        else:
            raise ErrorDeContrato(
                f"Método de agregación desconocido: {metodo_agregacion!r}"
            )
        pasos.append(
            PasoTransformacion(
                nombre=f"agregacion_{metodo_agregacion}",
                entrada="señales de fase",
                salida="p_bayes",
                formula=formula,
                trazabilidad=TrazabilidadTransformacion(
                    nombre=f"agregacion_{metodo_agregacion}",
                    finalidad="calibracion_decisiones",
                    particion_ajuste="TRAIN",
                    afecta_decisiones=True,
                    datos_consumidos=("TRAIN",),
                    notas="Agregación de señales; afecta la decisión.",
                ),
                n_afectados=len(senales_fase),
            )
        )

    if p_declarada is not None:
        if not 0.0 <= p_declarada <= 1.0:
            raise ErrorDeContrato(
                f"p_declarada debe estar en [0, 1]; se recibió {p_declarada!r}"
            )
        pasos.append(
            PasoTransformacion(
                nombre="p_declarada_por_juez",
                entrada="—",
                salida="p_declarada",
                formula=(
                    "Probabilidad declarada explícitamente por el juez o "
                    "sistema evaluador. No se deriva de p_raw ni de p_bayes."
                ),
                trazabilidad=TrazabilidadTransformacion(
                    nombre="declaracion_juez",
                    finalidad="diagnostico",
                    particion_ajuste=None,
                    afecta_decisiones=False,
                    datos_consumidos=(),
                    notas=(
                        "Se conserva tal cual. El motor no la reemplaza por otro "
                        "valor aunque discrepe."
                    ),
                ),
                n_afectados=1,
            )
        )
    else:
        advertencias.append(
            "p_declarada no fue suministrada. Se conserva como ausente: no se "
            "imputa con p_raw ni con p_bayes."
        )

    p_corregida: float | None = None
    if calibrador is not None:
        traz = getattr(calibrador, "trazabilidad", None)
        if traz is None:
            raise ErrorDeContrato(
                "El calibrador debe exponer su trazabilidad para registrar con "
                "qué partición se ajustó y si afecta decisiones."
            )
        if traz.particion_ajuste in ("TEST", "TEST_CIEGO"):
            raise ErrorDeContrato(
                "El calibrador fue ajustado con TEST o TEST_CIEGO. Usarlo "
                "invalidaría la evaluación fuera de muestra."
            )
        base = p_bayes if p_bayes is not None else p_raw
        p_corregida = float(calibrador.transformar(base))
        pasos.append(
            PasoTransformacion(
                nombre="calibracion_pav",
                entrada="p_bayes" if p_bayes is not None else "p_raw",
                salida="p_corregida",
                formula="p_corregida = PAV(p_base), con PAV ajustado fuera de TEST.",
                trazabilidad=traz,
                n_afectados=1,
            )
        )

    cadena = CadenaProbabilistica(
        p_raw=p_raw, p_bayes=p_bayes, p_declarada=p_declarada,
        p_corregida=p_corregida,
    )
    return ResultadoCadena(cadena=cadena, pasos=pasos, advertencias=advertencias)


# ---------------------------------------------------------------------------
# Diagnóstico de degeneración de la cadena (control ADV-DEG-06)
# ---------------------------------------------------------------------------


def diagnosticar_diversidad(
    valores: Sequence[float | None], *, minimo_distintos: int = 50
) -> dict[str, Any]:
    """Comprueba que las probabilidades no sean degeneradas.

    Motivo: ``ADV-R03-05`` y el control de valores distintos de ``p_raw``. En el
    proyecto de origen R01 producía sólo 8 valores distintos de ``p_raw`` —señal
    de que el sistema no estaba generando probabilidad granular— mientras R03
    producía 1.161.
    """
    presentes = [v for v in valores if v is not None]
    distintos = len(set(presentes))
    if not presentes:
        return {
            "n": 0,
            "n_distintos": 0,
            "motivo": "No hay probabilidades",
            "veredicto": "NO_APLICA",
        }
    return {
        "n": len(presentes),
        "n_distintos": distintos,
        "minimo_requerido": minimo_distintos,
        "proporcion_distintos": round(distintos / len(presentes), 6),
        "veredicto": "PASA" if distintos >= minimo_distintos else "NO_CUMPLE",
        "advertencia": (
            None
            if distintos >= minimo_distintos
            else (
                f"Sólo {distintos} valores distintos. El sistema no está "
                "produciendo probabilidad granular; revise el mecanismo de "
                "agregación antes de interpretar la calibración."
            )
        ),
    }
