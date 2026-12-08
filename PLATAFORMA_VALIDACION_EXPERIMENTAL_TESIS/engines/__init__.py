"""Motores de orquestación, probabilidad, calibración, CORP y estadística.

La separación entre ``app`` (interfaz y API), ``domain`` (entidades) y
``engines`` (cálculo) es un requisito no funcional (RNF-006): el motor
estadístico debe poder sustituirse sin tocar la aplicación.
"""

from __future__ import annotations

__all__ = ["statistics", "adversarial"]
