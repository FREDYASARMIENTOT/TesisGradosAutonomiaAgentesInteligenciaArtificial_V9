"""Nucleo experimental de la ronda R08 — discernimiento sintetico.

Este paquete contiene el mundo sintetico, el oraculo independiente, los roles
humanos simulados, los cinco jueces artificiales, el ensemble ponderado, la
calibracion PAV, CORP y el bootstrap agrupado.

INDEPENDENCIA
=============
El nucleo no importa ``app.*`` ni ``domain.*``. No depende de la oferta academica
real: opera sobre el mundo sintetico ``R08_SYNTHETIC_OFFERING_WORLD``.

ADVERTENCIA
===========
Todo resultado de este paquete es ``RESULTADOS_EXPERIMENTALES_SINTETICOS_R08``.
No es validacion institucional real, ni validacion humana real, ni calidad
academica demostrada.
"""

from __future__ import annotations

from .contratos import (
    DECLARACIONES_PROHIBIDAS_NO_EMITIDAS,
    DENOMINACION_RESULTADOS,
    EXPERIMENT_ID,
    VERSION_NUCLEO_R08,
)

__all__ = [
    "VERSION_NUCLEO_R08",
    "EXPERIMENT_ID",
    "DENOMINACION_RESULTADOS",
    "DECLARACIONES_PROHIBIDAS_NO_EMITIDAS",
]
