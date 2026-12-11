"""Contratos del simulador de decisiones humanas simuladas (R06).

Este módulo NO contiene nombres del dominio académico salvo en el perfil, que vive
aparte. Aquí viven los contratos: roles, evidencias, decisiones, reglas y el
registro trazable de cada decisión simulada.

Advertencia que este módulo hace cumplir en cada artefacto que produce:

    Las decisiones que aquí se construyen son **SIMULADAS**. No son decisiones de
    funcionarios reales, no se recuperaron de ningún sistema y no constituyen
    validación humana ni institucional. Se derivan de huellas observables de la
    operación registrada, mediante reglas explícitas y auditables.

Un artefacto de este módulo que omita `es_simulacion = true` es un defecto, no una
simplificación.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Literal, Sequence

# ---------------------------------------------------------------------------
# Constantes de naturaleza de la referencia
# ---------------------------------------------------------------------------

#: Etiqueta obligatoria de la referencia. Nunca se presenta como humana real.
NATURALEZA_REFERENCIA = "Y_REF_SIMULADA"

#: Estados de validación que SIEMPRE acompañan a un resultado de R06.
ESTADO_VALIDACION_HUMANA = "VALIDACION_HUMANA_REAL_PENDIENTE"
ESTADO_VALIDACION_INSTITUCIONAL = "VALIDACION_INSTITUCIONAL_PENDIENTE"

#: Versión del simulador. Se sella en cada decisión para poder reconstruirla.
VERSION_SIMULADOR = "R06-SIM-1.0.0"

# ---------------------------------------------------------------------------
# Roles simulados
# ---------------------------------------------------------------------------

#: Los cuatro roles decisores de la trayectoria, en su orden de intervención.
ROL_COORDINADOR = "COORDINADOR_ACADEMICO"
ROL_SECRETARIA = "SECRETARIA_ACADEMICA"
ROL_REGISTRO = "REGISTRO_Y_CONTROL"
ROL_AUTORIDAD = "AUTORIDAD_COMPETENTE"

ROLES_DECISORES: tuple[str, ...] = (
    ROL_COORDINADOR,
    ROL_SECRETARIA,
    ROL_REGISTRO,
    ROL_AUTORIDAD,
)

#: Quinto elemento de la trayectoria. NO es decisor: es respuesta observable.
ROL_ESTUDIANTES = "RESPUESTA_OBSERVABLE_ESTUDIANTES"

# ---------------------------------------------------------------------------
# Categorías de decisión
# ---------------------------------------------------------------------------

DEC_APROBAR = "APROBAR"
DEC_APROBAR_CON_OBSERVACIONES = "APROBAR_CON_OBSERVACIONES"
DEC_DEVOLVER = "DEVOLVER_PARA_AJUSTE"
DEC_PENDIENTE = "MANTENER_PENDIENTE"
DEC_RECHAZAR = "RECHAZAR"
DEC_INDETERMINADO = "INDETERMINADO_POR_FALTA_DE_EVIDENCIA"

CATEGORIAS_DECISION: tuple[str, ...] = (
    DEC_APROBAR,
    DEC_APROBAR_CON_OBSERVACIONES,
    DEC_DEVOLVER,
    DEC_PENDIENTE,
    DEC_RECHAZAR,
    DEC_INDETERMINADO,
)

#: Categorías que cuentan como resultado positivo de la referencia.
#:
#: La regla es explícita y se congela antes de ejecutar los jueces:
#: una unidad se considera **institucionalizable** cuando la autoridad competente
#: aprobó, con o sin observaciones. Una devolución, un rechazo, un pendiente o un
#: caso indeterminado NO cumplen la condición de referencia.
CATEGORIAS_REFERENCIA_POSITIVA: tuple[str, ...] = (
    DEC_APROBAR,
    DEC_APROBAR_CON_OBSERVACIONES,
)

CATEGORIAS_REFERENCIA_NEGATIVA: tuple[str, ...] = (
    DEC_DEVOLVER,
    DEC_PENDIENTE,
    DEC_RECHAZAR,
    DEC_INDETERMINADO,
)

# ---------------------------------------------------------------------------
# Tipos de evidencia
# ---------------------------------------------------------------------------

#: Evidencia disponible al momento de construir la oferta.
EVIDENCIA_PREVIA = "PREVIA"
#: Evidencia posterior a la publicación de la oferta.
EVIDENCIA_POSTERIOR = "POSTERIOR"
#: La fuente no informa el dato. NO es evidencia negativa.
EVIDENCIA_AUSENTE = "AUSENTE"
#: Dato derivado por una regla declarada, no leído de la fuente.
EVIDENCIA_INFERIDA = "INFERIDA"

TiposEvidencia = Literal["PREVIA", "POSTERIOR", "AUSENTE", "INFERIDA"]


@dataclass(frozen=True, slots=True)
class EvidenciaSimulada:
    """Una evidencia consultable por un rol, con su procedencia y su temporalidad.

    ``disponible_en_construccion`` es la garantía temporal: una evidencia posterior
    a la publicación de la oferta **no puede** haber sido consultada al decidir. El
    simulador la filtra por rol según este campo, de modo que no se usa información
    futura como si hubiera estado disponible.
    """

    evidencia_id: str
    nombre: str
    tipo: TiposEvidencia
    valor: Any
    disponible_en_construccion: bool
    procedencia: str
    descripcion: str = ""

    def como_diccionario(self) -> dict[str, Any]:
        return {
            "evidencia_id": self.evidencia_id,
            "nombre": self.nombre,
            "tipo": self.tipo,
            "valor": self.valor,
            "disponible_en_construccion": self.disponible_en_construccion,
            "procedencia": self.procedencia,
            "descripcion": self.descripcion,
        }


@dataclass(frozen=True, slots=True)
class DecisionSimulada:
    """Una decisión simulada de un rol sobre una unidad.

    Contrato completo exigido por el diseño de R06: identificación, evidencias,
    reglas, decisión, probabilidad, justificación, incertidumbre, semilla y
    versión. Omite deliberadamente cualquier campo que sugiera que la decisión
    proviene de una persona real.
    """

    id_unidad: str
    periodo: str
    id_asignatura: str
    grupo: str
    rol_simulado: str
    evidencias_consultadas: tuple[str, ...]
    reglas_aplicadas: tuple[str, ...]
    decision: str
    probabilidad_decision: float
    justificacion: str
    incertidumbre: float
    semilla: int
    version_simulador: str = VERSION_SIMULADOR
    orden_trayectoria: int = 0
    es_simulacion: bool = True
    nivel: str | None = None
    metadatos: dict[str, Any] = field(default_factory=dict)

    def como_diccionario(self) -> dict[str, Any]:
        return {
            "id_unidad": self.id_unidad,
            "periodo": self.periodo,
            "id_asignatura": self.id_asignatura,
            "grupo": self.grupo,
            "rol_simulado": self.rol_simulado,
            "evidencias_consultadas": list(self.evidencias_consultadas),
            "reglas_aplicadas": list(self.reglas_aplicadas),
            "decision": self.decision,
            "probabilidad_decision": self.probabilidad_decision,
            "justificacion": self.justificacion,
            "incertidumbre": self.incertidumbre,
            "semilla": self.semilla,
            "version_simulador": self.version_simulador,
            "orden_trayectoria": self.orden_trayectoria,
            "es_simulacion": self.es_simulacion,
            "nivel": self.nivel,
            "naturaleza_referencia": NATURALEZA_REFERENCIA,
            "metadatos": dict(self.metadatos),
        }


@dataclass(frozen=True, slots=True)
class ReglaSimulacion:
    """Una regla que un rol puede aplicar, con su fundamento declarado.

    ``fundamento`` distingue explícitamente entre una regla **observada** en la
    fuente, una **documentada** en un procedimiento institucional y una
    **paramétrica** fijada por configuración del experimento. Las probabilidades
    paramétricas nunca se presentan como tasas históricas reales.
    """

    regla_id: str
    rol: str
    nombre: str
    descripcion: str
    fundamento: Literal["OBSERVADA", "DOCUMENTADA", "PARAMETRICA"]
    justificacion: str
    parametros: dict[str, Any] = field(default_factory=dict)

    def como_diccionario(self) -> dict[str, Any]:
        return {
            "regla_id": self.regla_id,
            "rol": self.rol,
            "nombre": self.nombre,
            "descripcion": self.descripcion,
            "fundamento": self.fundamento,
            "justificacion": self.justificacion,
            "parametros": dict(self.parametros),
        }


@dataclass(slots=True)
class TrayectoriaUnidad:
    """La secuencia completa de decisiones simuladas de una unidad.

    Conserva la decisión final, las categorías originales y los desacuerdos
    detectados entre roles. La decisión final NO se asigna: se **deriva** de las
    reglas de adjudicación.
    """

    id_unidad: str
    periodo: str
    id_asignatura: str
    grupo: str
    nivel: str | None
    decisiones: list[DecisionSimulada] = field(default_factory=list)
    evidencias_consultadas: tuple[str, ...] = ()
    evidencias_ausentes: tuple[str, ...] = ()
    reglas_aplicadas: tuple[str, ...] = ()
    desacuerdos: list[dict[str, Any]] = field(default_factory=list)
    decision_final: str = DEC_INDETERMINADO
    probabilidad_final: float = 0.5
    incertidumbre_final: float = 1.0
    justificacion_final: str = ""
    etapa_institucionalizacion: str = ""
    respuesta_estudiantes: dict[str, Any] = field(default_factory=dict)
    contradicciones: tuple[str, ...] = ()
    es_simulacion: bool = True

    def decision_de(self, rol: str) -> DecisionSimulada | None:
        for d in self.decisiones:
            if d.rol_simulado == rol:
                return d
        return None

    def como_diccionario(self) -> dict[str, Any]:
        return {
            "id_unidad": self.id_unidad,
            "periodo": self.periodo,
            "id_asignatura": self.id_asignatura,
            "grupo": self.grupo,
            "nivel": self.nivel,
            "decision_final": self.decision_final,
            "probabilidad_final": self.probabilidad_final,
            "incertidumbre_final": self.incertidumbre_final,
            "justificacion_final": self.justificacion_final,
            "etapa_institucionalizacion": self.etapa_institucionalizacion,
            "evidencias_consultadas": list(self.evidencias_consultadas),
            "evidencias_ausentes": list(self.evidencias_ausentes),
            "reglas_aplicadas": list(self.reglas_aplicadas),
            "contradicciones": list(self.contradicciones),
            "desacuerdos": list(self.desacuerdos),
            "respuesta_estudiantes": dict(self.respuesta_estudiantes),
            "decisiones_por_rol": {
                d.rol_simulado: d.como_diccionario() for d in self.decisiones
            },
            "naturaleza_referencia": NATURALEZA_REFERENCIA,
            "estado_validacion_humana": ESTADO_VALIDACION_HUMANA,
            "estado_validacion_institucional": ESTADO_VALIDACION_INSTITUCIONAL,
            "es_simulacion": self.es_simulacion,
        }


# ---------------------------------------------------------------------------
# Etapas de institucionalización simulada
# ---------------------------------------------------------------------------

#: Etapas de la trayectoria institucional. La etapa de una unidad es la **última
#: alcanzada con evidencia de decisión**, no la programada. Una unidad cuya
#: autoridad no decidió no alcanza la etapa de aprobación.
ETAPAS_INSTITUCIONALIZACION: tuple[str, ...] = (
    "01_PROPUESTA_COORDINADOR",
    "02_VERIFICACION_SECRETARIA",
    "03_CONSISTENCIA_REGISTRO",
    "04_DECISION_AUTORIDAD",
    "05_APROBADA_PARA_PUBLICACION",
    "06_APROBADA_CON_OBSERVACIONES",
    "07_DEVUELTA_PARA_AJUSTE",
    "08_PENDIENTE_DE_DECISION",
    "09_RECHAZADA",
    "10_INDETERMINADA_POR_EVIDENCIA",
)


def etapa_desde_decision(decision: str) -> str:
    """Deriva la etapa de institucionalización de la decisión final simulada.

    La correspondencia es explícita y exhaustiva: una categoría sin etapa es un
    defecto de contrato, no un caso por defecto.
    """
    correspondencia = {
        DEC_APROBAR: "05_APROBADA_PARA_PUBLICACION",
        DEC_APROBAR_CON_OBSERVACIONES: "06_APROBADA_CON_OBSERVACIONES",
        DEC_DEVOLVER: "07_DEVUELTA_PARA_AJUSTE",
        DEC_PENDIENTE: "08_PENDIENTE_DE_DECISION",
        DEC_RECHAZAR: "09_RECHAZADA",
        DEC_INDETERMINADO: "10_INDETERMINADA_POR_EVIDENCIA",
    }
    if decision not in correspondencia:
        raise ValueError(
            f"Decisión sin etapa de institucionalización declarada: {decision!r}. "
            "Toda categoría debe mapear a una etapa o el registro queda sin "
            "trazabilidad."
        )
    return correspondencia[decision]


def referencia_binaria(decision_final: str) -> int:
    """Construye la etiqueta binaria de referencia desde la decisión final.

    Regla congelada antes de ejecutar los jueces:

        1  <=>  la autoridad competente aprobó (con o sin observaciones)
        0  <=>  devolución, pendiente, rechazo o indeterminación

    Esta función **no** consulta ninguna probabilidad de ningún juez. Es la
    garantía estructural contra la circularidad de la referencia.
    """
    if decision_final in CATEGORIAS_REFERENCIA_POSITIVA:
        return 1
    if decision_final in CATEGORIAS_REFERENCIA_NEGATIVA:
        return 0
    raise ValueError(
        f"Decisión final fuera del contrato de referencia: {decision_final!r}. "
        "No se asigna una etiqueta por defecto."
    )


# ---------------------------------------------------------------------------
# Resultado de una ejecución de simulación
# ---------------------------------------------------------------------------


@dataclass(slots=True)
class ResultadoSimulacion:
    """Resultado medido de una ejecución del simulador."""

    periodo: str
    semilla: int
    version_simulador: str
    universo_unidades: int
    unidades_simuladas: int
    trayectorias: list[TrayectoriaUnidad] = field(default_factory=list)
    decisiones_por_rol: dict[str, dict[str, int]] = field(default_factory=dict)
    probabilidades_por_rol: dict[str, list[float]] = field(default_factory=dict)
    desacuerdos_por_par: dict[str, int] = field(default_factory=dict)
    distribucion_final: dict[str, int] = field(default_factory=dict)
    etapas: dict[str, int] = field(default_factory=dict)
    n_desacuerdos_totales: int = 0
    n_indeterminados: int = 0
    reglas_aplicadas: dict[str, int] = field(default_factory=dict)
    notas: tuple[str, ...] = ()

    def como_diccionario(self) -> dict[str, Any]:
        # Se importa aquí para evitar el ciclo: `adjudicacion` importa de
        # `contratos`, y la tasa de desacuerdo necesita la definición de los pares.
        from .adjudicacion import PARES_DESACUERDO

        total = sum(self.distribucion_final.values())
        return {
            "periodo": self.periodo,
            "semilla": self.semilla,
            "version_simulador": self.version_simulador,
            "naturaleza_referencia": NATURALEZA_REFERENCIA,
            "universo_unidades": self.universo_unidades,
            "unidades_simuladas": self.unidades_simuladas,
            "decisiones_por_rol": {
                k: dict(sorted(v.items()))
                for k, v in sorted(self.decisiones_por_rol.items())
            },
            "distribucion_final": dict(sorted(self.distribucion_final.items())),
            "distribucion_final_pct": {
                k: round(100.0 * v / total, 2) if total else None
                for k, v in sorted(self.distribucion_final.items())
            },
            "etapas_institucionalizacion": dict(sorted(self.etapas.items())),
            "desacuerdos_por_par": dict(sorted(self.desacuerdos_por_par.items())),
            "n_desacuerdos_totales": self.n_desacuerdos_totales,
            # **Corrección de un defecto real (R06-D03).** La tasa se calculaba
            # dividiendo entre `unidades * 3`, pero `PARES_DESACUERDO` declara
            # **cuatro** pares. El resultado podía superar 1,0 (se midió 1,1208),
            # que es una afirmación falsa: una tasa no puede exceder la unidad.
            # El denominador correcto es el número de unidades por el número de
            # pares realmente evaluados.
            "tasa_desacuerdo": self.tasa_desacuerdo(),
            "formula_tasa_desacuerdo": (
                "n_desacuerdos_totales / (unidades_simuladas * n_pares_evaluados)"
            ),
            "n_pares_evaluados": len(PARES_DESACUERDO),
            "n_indeterminados": self.n_indeterminados,
            "reglas_aplicadas": dict(sorted(self.reglas_aplicadas.items())),
            "estado_validacion_humana": ESTADO_VALIDACION_HUMANA,
            "estado_validacion_institucional": ESTADO_VALIDACION_INSTITUCIONAL,
            "es_simulacion": True,
            "notas": list(self.notas),
        }

    def probabilidades_rol(self, rol: str) -> list[float]:
        return list(self.probabilidades_por_rol.get(rol, ()))

    def tasa_desacuerdo(self) -> float | None:
        """Tasa de desacuerdo sobre el número real de pares evaluados.

        Se acota a [0, 1]: una tasa fuera de ese rango es un defecto de cálculo,
        no un hallazgo. Se importa aquí el número de pares para que el
        denominador no pueda divergir de la definición de los pares.
        """
        from .adjudicacion import PARES_DESACUERDO

        denominador = self.unidades_simuladas * len(PARES_DESACUERDO)
        if not denominador:
            return None
        tasa = self.n_desacuerdos_totales / denominador
        return round(min(1.0, max(0.0, tasa)), 6)


def validar_trazabilidad(decisiones: Sequence[DecisionSimulada]) -> dict[str, Any]:
    """Verifica que cada decisión cumple el contrato de trazabilidad completo.

    Se ejecuta como prueba, no como revisión manual: una decisión sin evidencias,
    sin reglas, sin justificación o marcada como no simulada es un defecto.
    """
    campos_obligatorios = (
        "id_unidad", "periodo", "id_asignatura", "grupo", "rol_simulado",
        "decision", "justificacion", "version_simulador",
    )
    faltantes: list[dict[str, Any]] = []
    no_simuladas: list[str] = []
    sin_evidencias: list[str] = []
    sin_reglas: list[str] = []
    probabilidad_invalida: list[str] = []

    for d in decisiones:
        dic = d.como_diccionario()
        for campo in campos_obligatorios:
            if not dic.get(campo):
                faltantes.append({"id_unidad": d.id_unidad, "campo": campo})
        if not d.es_simulacion:
            no_simuladas.append(d.id_unidad)
        if not d.evidencias_consultadas:
            sin_evidencias.append(d.id_unidad)
        if not d.reglas_aplicadas:
            sin_reglas.append(d.id_unidad)
        if not (0.0 <= d.probabilidad_decision <= 1.0):
            probabilidad_invalida.append(d.id_unidad)

    cumple = not (
        faltantes or no_simuladas or sin_evidencias or sin_reglas
        or probabilidad_invalida
    )
    return {
        "n_decisiones": len(decisiones),
        "campos_faltantes": faltantes[:50],
        "n_campos_faltantes": len(faltantes),
        "decisiones_no_marcadas_como_simulacion": no_simuladas[:50],
        "decisiones_sin_evidencias": sin_evidencias[:50],
        "decisiones_sin_reglas": sin_reglas[:50],
        "probabilidades_fuera_de_rango": probabilidad_invalida[:50],
        "cumple_contrato_trazabilidad": cumple,
        "veredicto": "PASA" if cumple else "NO_CUMPLE",
    }
