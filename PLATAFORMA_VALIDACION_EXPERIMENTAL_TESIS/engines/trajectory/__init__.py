"""Motor de trayectoria: catálogo de etapas y derivación del avance de un registro.

Expone el catálogo de las 24 etapas del recorrido y la derivación de la etapa
alcanzada por un registro a partir de sus eventos con evidencia.
"""

from __future__ import annotations

from .etapas import (
    CATALOGO_ETAPAS,
    CODIGO_BLOQUEADO,
    CODIGO_EVIDENCIA_INSUFICIENTE,
    CODIGO_INDETERMINADO,
    CODIGO_NO_INGRESADO,
    ETAPAS_POR_CODIGO,
    ETAPAS_POR_FASE,
    ETAPAS_TERMINALES,
    DerivacionEtapa,
    Etapa,
    EventoEtapa,
    catalogo_como_diccionario,
    derivar_etapa,
    distribucion_por_etapa,
    etapa,
    etiqueta,
)

__all__ = [
    "CATALOGO_ETAPAS",
    "CODIGO_BLOQUEADO",
    "CODIGO_EVIDENCIA_INSUFICIENTE",
    "CODIGO_INDETERMINADO",
    "CODIGO_NO_INGRESADO",
    "ETAPAS_POR_CODIGO",
    "ETAPAS_POR_FASE",
    "ETAPAS_TERMINALES",
    "DerivacionEtapa",
    "Etapa",
    "EventoEtapa",
    "catalogo_como_diccionario",
    "derivar_etapa",
    "distribucion_por_etapa",
    "etapa",
    "etiqueta",
]
