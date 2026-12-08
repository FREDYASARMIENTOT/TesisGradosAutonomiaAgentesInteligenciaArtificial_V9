"""Motores adversariales: controles de integridad metodológica.

Cada control de este paquete existe porque el defecto que vigila ocurrió de
verdad en el proyecto de origen y se detectó tarde:

* :mod:`controls` — decidibilidad, circularidad, degeneración y control negativo.
* :mod:`leakage` — fuga entre particiones por componentes conectados.
* :mod:`privacy` — compuerta de escritura de artefactos y seudonimización.
"""

from __future__ import annotations

__all__ = ["controls", "leakage", "privacy"]
