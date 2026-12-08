"""Motor estadístico de la Plataforma de Validación Experimental de Tesis.

Este paquete es INDEPENDIENTE de los agentes evaluadores. Expone contratos
explícitos de entrada y salida para que pueda sustituirse o ampliarse sin
modificar el resto de la aplicación (RNF-006).

Principio rector: la calibración de probabilidades NO es lo mismo que el
desempeño de clasificación. Un AUC alto no demuestra calibración y un ECE bajo
no demuestra capacidad de discernimiento.
"""

from __future__ import annotations

__all__ = [
    "metrics",
    "calibration",
    "uncertainty",
    "reliability",
    "contracts",
]
