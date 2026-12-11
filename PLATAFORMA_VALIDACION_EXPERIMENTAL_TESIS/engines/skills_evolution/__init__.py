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

from .guardas_r07 import (
    APROBACION_POR_LECCION,
    CAMPOS_EXIGIDOS_R07,
    FAMILIA_POR_LECCION,
    FAMILIAS_R07,
    PENDIENTE_EJECUCION_R07,
    PRUEBA_POR_LECCION,
    catalogo_completo,
    ficha_leccion_r07,
    validar_lecciones_r07,
    validar_procedencia_r07,
    verificar_catalogo_completo,
)
from .lecciones import FAMILIAS, lecciones_r01_r06, verificar_catalogo
from .lecciones_r07 import (
    RONDAS_CATALOGO,
    familias_r07_cubiertas,
    lecciones_r07,
)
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
    "APROBACION_POR_LECCION",
    "CAMPOS_EXIGIDOS_R07",
    "CAMPOS_LECCION",
    "CICLOS",
    "CLASIFICACIONES",
    "ESTADOS_PROPUESTA",
    "ESTADOS_QUE_REQUIEREN_HITL",
    "FAMILIAS",
    "FAMILIAS_R07",
    "FAMILIA_POR_LECCION",
    "PENDIENTE_EJECUCION_R07",
    "PRUEBA_POR_LECCION",
    "RONDAS_CATALOGO",
    "TIPOS_CRITICOS",
    "VERSION_MOTOR",
    "Leccion",
    "PropuestaMejora",
    "SkillInventariada",
    "auditar_propuesta",
    "cargar_lecciones_desde_json",
    "catalogo_completo",
    "detectar_contradicciones",
    "ejecutar_pruebas_regresion",
    "familias_r07_cubiertas",
    "ficha_leccion_r07",
    "informe_evolucion",
    "inventariar_skills",
    "lecciones_r01_r06",
    "lecciones_r07",
    "persistir_lecciones",
    "publicar",
    "promover",
    "transicionar",
    "validar_leccion",
    "validar_lecciones_r07",
    "validar_procedencia_r07",
    "verificar_catalogo",
    "verificar_catalogo_completo",
]
