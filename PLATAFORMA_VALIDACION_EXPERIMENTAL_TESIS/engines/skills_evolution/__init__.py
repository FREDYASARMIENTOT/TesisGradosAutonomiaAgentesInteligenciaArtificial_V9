"""Motor de mejora autorrecursiva de skills — SKILL_RECURSIVE_IMPROVEMENT_ENGINE.

Este paquete convierte las lecciones aprendidas en cada ronda experimental en
mejoras **trazables, probadas y versionadas** de las skills metodológicas.

Advertencia de alcance que el paquete repite porque su omisión produce resultados
falsos:

    Ninguna mejora se incorpora a la skill canónica sólo porque un agente la
    proponga. Debe superar las pruebas de regresión, la auditoría adversarial y,
    cuando la instrucción sea metodológicamente crítica, la aprobación explícita
    del investigador.

La generación de propuestas es automática; la promoción de reglas metodológicas
críticas es una decisión humana.
"""

from __future__ import annotations

from .lecciones import FAMILIAS, lecciones_r01_r06, verificar_catalogo
from .motor import (
    CAMPOS_LECCION,
    CICLOS,
    CLASIFICACIONES,
    ESTADOS_PROPUESTA,
    ESTADOS_QUE_REQUIEREN_HITL,
    TIPOS_CRITICOS,
    VERSION_MOTOR,
    Leccion,
    PropuestaMejora,
    SkillInventariada,
    auditar_propuesta,
    cargar_lecciones_desde_json,
    detectar_contradicciones,
    ejecutar_pruebas_regresion,
    informe_evolucion,
    inventariar_skills,
    persistir_lecciones,
    publicar,
    promover,
    transicionar,
    validar_leccion,
)

__all__ = [
    "CAMPOS_LECCION",
    "CICLOS",
    "CLASIFICACIONES",
    "ESTADOS_PROPUESTA",
    "ESTADOS_QUE_REQUIEREN_HITL",
    "FAMILIAS",
    "TIPOS_CRITICOS",
    "VERSION_MOTOR",
    "Leccion",
    "PropuestaMejora",
    "SkillInventariada",
    "auditar_propuesta",
    "cargar_lecciones_desde_json",
    "detectar_contradicciones",
    "ejecutar_pruebas_regresion",
    "informe_evolucion",
    "inventariar_skills",
    "lecciones_r01_r06",
    "persistir_lecciones",
    "publicar",
    "promover",
    "transicionar",
    "validar_leccion",
    "verificar_catalogo",
]
