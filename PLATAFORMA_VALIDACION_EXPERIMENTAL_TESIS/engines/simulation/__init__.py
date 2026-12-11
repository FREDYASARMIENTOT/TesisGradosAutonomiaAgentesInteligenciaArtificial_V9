"""Simulador de decisiones humanas simuladas (R06).

Este paquete simula la trayectoria de decisión institucional de una unidad
analítica y construye una referencia experimental explícitamente rotulada como
simulada.

Advertencia que todo consumidor de este paquete debe respetar:

    Las decisiones que aquí se producen son **SIMULADAS**. Se derivan de huellas
    observables de la operación institucional registrada, mediante reglas
    explícitas y parámetros declarados. **No** son decisiones de funcionarios
    reales, **no** se recuperaron de ningún sistema y **no** constituyen
    validación humana ni institucional.

El paquete no contiene nombres del dominio académico salvo en el perfil, que vive
en ``app.services``.
"""

from __future__ import annotations

from .adjudicacion import (
    PESOS_ROLES,
    REGLAS_ADJUDICACION,
    ResultadoAdjudicacion,
    adjudicar,
    construir_referencia,
    detectar_desacuerdos,
    ponderar_probabilidades,
    verificar_pesos,
)
from .contratos import (
    CATEGORIAS_DECISION,
    CATEGORIAS_REFERENCIA_NEGATIVA,
    CATEGORIAS_REFERENCIA_POSITIVA,
    DEC_APROBAR,
    DEC_APROBAR_CON_OBSERVACIONES,
    DEC_DEVOLVER,
    DEC_INDETERMINADO,
    DEC_PENDIENTE,
    DEC_RECHAZAR,
    ESTADO_VALIDACION_HUMANA,
    ESTADO_VALIDACION_INSTITUCIONAL,
    ETAPAS_INSTITUCIONALIZACION,
    NATURALEZA_REFERENCIA,
    ROL_AUTORIDAD,
    ROL_COORDINADOR,
    ROL_ESTUDIANTES,
    ROL_REGISTRO,
    ROL_SECRETARIA,
    ROLES_DECISORES,
    VERSION_SIMULADOR,
    DecisionSimulada,
    EvidenciaSimulada,
    ReglaSimulacion,
    ResultadoSimulacion,
    TrayectoriaUnidad,
    etapa_desde_decision,
    referencia_binaria,
    validar_trazabilidad,
)
from .jueces import (
    DESCRIPCION_JUECES,
    FUNCIONES_JUEZ,
    JUECES,
    JUEZ_CONDICIONES,
    JUEZ_CONTENIDO,
    JUEZ_PROCEDENCIA,
    JUEZ_RELACIONES,
    JUEZ_USO,
    PESOS_JUECES,
    JuicioJuez,
    combinacion_ponderada,
    ejecutar_jueces,
    verificar_pesos_jueces,
)
from .roles import (
    decidir_autoridad,
    decidir_coordinador,
    decidir_registro,
    decidir_secretaria,
    reglas_del_simulador,
)
from .simulador import (
    SEMILLAS_POR_DEFECTO,
    ContextoUnidad,
    SimuladorDecisionesHumanas,
    sensibilidad_por_semilla,
    verificar_no_circularidad,
)

__all__ = [
    "CATEGORIAS_DECISION",
    "CATEGORIAS_REFERENCIA_NEGATIVA",
    "CATEGORIAS_REFERENCIA_POSITIVA",
    "DEC_APROBAR",
    "DEC_APROBAR_CON_OBSERVACIONES",
    "DEC_DEVOLVER",
    "DEC_INDETERMINADO",
    "DEC_PENDIENTE",
    "DEC_RECHAZAR",
    "DESCRIPCION_JUECES",
    "ESTADO_VALIDACION_HUMANA",
    "ESTADO_VALIDACION_INSTITUCIONAL",
    "ETAPAS_INSTITUCIONALIZACION",
    "FUNCIONES_JUEZ",
    "JUECES",
    "JUEZ_CONDICIONES",
    "JUEZ_CONTENIDO",
    "JUEZ_PROCEDENCIA",
    "JUEZ_RELACIONES",
    "JUEZ_USO",
    "JuicioJuez",
    "NATURALEZA_REFERENCIA",
    "PESOS_JUECES",
    "PESOS_ROLES",
    "REGLAS_ADJUDICACION",
    "ROL_AUTORIDAD",
    "ROL_COORDINADOR",
    "ROL_ESTUDIANTES",
    "ROL_REGISTRO",
    "ROL_SECRETARIA",
    "ROLES_DECISORES",
    "SEMILLAS_POR_DEFECTO",
    "VERSION_SIMULADOR",
    "ContextoUnidad",
    "DecisionSimulada",
    "EvidenciaSimulada",
    "ReglaSimulacion",
    "ResultadoAdjudicacion",
    "ResultadoSimulacion",
    "SimuladorDecisionesHumanas",
    "TrayectoriaUnidad",
    "adjudicar",
    "combinacion_ponderada",
    "construir_referencia",
    "decidir_autoridad",
    "decidir_coordinador",
    "decidir_registro",
    "decidir_secretaria",
    "detectar_desacuerdos",
    "ejecutar_jueces",
    "etapa_desde_decision",
    "ponderar_probabilidades",
    "referencia_binaria",
    "reglas_del_simulador",
    "sensibilidad_por_semilla",
    "validar_trazabilidad",
    "verificar_no_circularidad",
    "verificar_pesos",
    "verificar_pesos_jueces",
]
