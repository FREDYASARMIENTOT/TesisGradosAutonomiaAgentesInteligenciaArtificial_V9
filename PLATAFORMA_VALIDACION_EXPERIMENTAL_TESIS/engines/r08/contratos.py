"""Contratos de datos del experimento R08.

Define las estructuras que atraviesan el mundo sintético, el agregador, el oráculo, los
roles humanos simulados y los jueces artificiales.

Regla de honestidad: todo campo que no exista se declara ausente. Ningun valor
desconocido se sustituye por cero ni por un valor inferido.
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import asdict, dataclass, field
from typing import Any

# ---------------------------------------------------------------------------
# Constantes del experimento
# ---------------------------------------------------------------------------

VERSION_NUCLEO_R08 = "R08-CORE-1.0.0"
EXPERIMENT_ID = "R08_SYNTHETIC_OFFERING_WORLD"
DATASET_KIND = "SYNTHETIC"
DENOMINACION_RESULTADOS = "RESULTADOS_EXPERIMENTALES_SINTETICOS_R08"

PERIODOS_R08 = ("2026-1S", "2026-1E")
NIVELES_R08 = ("PREGRADO", "POSGRADO")
ESCENARIOS_R08 = ("A_IDEAL_CONTROLADO", "B_REALISTA_SINTETICO", "C_ADVERSARIAL")

# Categorias de clasificacion permitidas (paso 3 y paso 4).
CATEGORIAS_R08 = (
    "CONSISTENTE",
    "NO_CONSISTENTE",
    "INDETERMINADO",
    "CONTRADICTORIO",
    "FUERA_DE_COMPETENCIA",
)

# Categorias que NUNCA se convierten en negativas.
CATEGORIAS_NO_BINARIZABLES = ("INDETERMINADO", "FUERA_DE_COMPETENCIA")

# Tipos de registro de origen (paso 1 y 2). Diez circuitos de informacion.
TIPOS_FUENTE_R08 = (
    "CATALOGO_ASIGNATURAS",
    "GRUPOS",
    "OFERTA",
    "CAPACIDAD",
    "PROGRAMACION",
    "ASIGNACION_DOCENTE",
    "ESPACIOS",
    "REQUISITOS_CURRICULARES",
    "REGLAS",
    "EVENTOS_DECISIONES",
)

# Estados de evidencia.
ESTADOS_EVIDENCIA = ("POSITIVA", "AUSENTE", "POSTERIOR", "CONTRADICTORIA", "INSUFICIENTE")

# Temporalidad. POSTERIOR nunca puede ser predictora.
TEMPORALIDAD = ("PREVIA", "POSTERIOR")

# Etapas del proceso experimental (los diez pasos).
ETAPAS_R08 = (
    "PASO_01_UNIDAD_ANALITICA",
    "PASO_02_EVIDENCIAS",
    "PASO_03_DECISIONES_SIMULADAS",
    "PASO_04_REFERENCIA_SINTETICA",
    "PASO_05_JUECES_ARTIFICIALES",
    "PASO_06_PARTICIONES",
    "PASO_07_CALIBRACION_PAV",
    "PASO_08_EVALUACION_CORP",
    "PASO_09_BOOTSTRAP_AGRUPADO",
    "PASO_10_ITERACION_GOBERNANZA",
)

# Decisiones de gobernanza HITL (capa 6).
DECISIONES_HITL = (
    "APOYAR_PUBLICACION",
    "DEVOLVER_PARA_AJUSTE",
    "REQUIERE_REVISION_HUMANA",
    "DEJAR_INDETERMINADO",
    "ESCALAR_OTRA_INSTANCIA",
)

# Declaraciones prohibidas que R08 NO emite.
DECLARACIONES_PROHIBIDAS_NO_EMITIDAS = (
    "VALIDACION_HUMANA_REAL",
    "VALIDACION_INSTITUCIONAL_REAL",
    "INSTITUCIONALIZADO_VERIFICADO",
    "GENERALIZACION_EMPIRICA_ENTRE_DOMINIOS",
    "SUPERIORIDAD_DE_UN_FLUJO",
    "R08_VALIDADO",
)

# Etiquetas de etica simulada.
ETIQUETAS_ETICAS_R08 = (
    "SIMULACION_NO_OPERATIVA",
    "NO_VALIDO_PARA_PARTICIPANTES_REALES",
    "NO_EQUIVALE_A_AUTORIZACION_ETICA_INSTITUCIONAL",
    "NO_EQUIVALE_A_CONSENTIMIENTO_INFORMADO_REAL",
)


def hash_estable(objeto: Any) -> str:
    """Calcula un SHA-256 estable sobre una estructura serializable.

    Se usa ``sort_keys`` y separadores fijos para que el hash no dependa del orden
    de insercion ni del formato. Una lista y una tupla con el mismo contenido
    producen el mismo hash.
    """

    def _normalizar(valor: Any) -> Any:
        if isinstance(valor, dict):
            return {str(k): _normalizar(v) for k, v in sorted(valor.items(), key=lambda x: str(x[0]))}
        if isinstance(valor, (list, tuple)):
            return [_normalizar(v) for v in valor]
        if isinstance(valor, float):
            # Evita que -0.0 y 0.0 produzcan hashes distintos.
            return round(valor, 10) + 0.0
        return valor

    carga = json.dumps(_normalizar(objeto), ensure_ascii=False, sort_keys=True, default=str)
    return hashlib.sha256(carga.encode("utf-8")).hexdigest()


@dataclass(frozen=True)
class RegistroOrigenR08:
    """Un registro crudo de uno de los diez circuitos de informacion.

    No se elimina nunca. La tabla de unidades conserva cuantos registros la
    originaron.
    """

    registro_origen_id: str
    tipo_fuente: str
    unidad_analisis_id: str | None
    clave_natural_fuente: str
    fecha_disponibilidad: str
    fecha_registro: str
    valor: Any
    estado_evidencia: str
    procedencia: str
    version_fuente: str
    temporalidad: str = "PREVIA"
    nombre_campo: str = ""
    es_duplicado_exacto: bool = False
    es_duplicado_semantico: bool = False

    def __post_init__(self) -> None:
        if self.tipo_fuente not in TIPOS_FUENTE_R08:
            raise ValueError(f"tipo_fuente no permitido: {self.tipo_fuente}")
        if self.estado_evidencia not in ESTADOS_EVIDENCIA:
            raise ValueError(f"estado_evidencia no permitido: {self.estado_evidencia}")
        if self.temporalidad not in TEMPORALIDAD:
            raise ValueError(f"temporalidad no permitida: {self.temporalidad}")

    @property
    def hash_registro(self) -> str:
        return hash_estable(
            {
                "registro_origen_id": self.registro_origen_id,
                "tipo_fuente": self.tipo_fuente,
                "unidad_analisis_id": self.unidad_analisis_id,
                "clave_natural_fuente": self.clave_natural_fuente,
                "nombre_campo": self.nombre_campo,
                "valor": self.valor,
                "estado_evidencia": self.estado_evidencia,
                "procedencia": self.procedencia,
                "version_fuente": self.version_fuente,
                "temporalidad": self.temporalidad,
            }
        )

    def como_diccionario(self) -> dict[str, Any]:
        datos = asdict(self)
        datos["hash_registro"] = self.hash_registro
        return datos


@dataclass
class EvidenciaR08:
    """Evidencia consolidada asociada a una unidad analitica."""

    evidencia_id: str
    nombre: str
    valor: Any
    tipo: str  # PREVIA | POSTERIOR
    estado: str  # POSITIVA | AUSENTE | ...
    procedencia: str
    constructo: str
    fecha_disponibilidad: str
    fuente: str
    regla_relacionada: str
    nivel_suficiencia: float
    es_supuesto_sintetico: bool = False

    @property
    def es_previa(self) -> bool:
        return self.tipo == "PREVIA"

    @property
    def es_utilizable_como_predictor(self) -> bool:
        """Solo la evidencia previa y con valor observado puede predecir.

        La evidencia ausente no es predictora: no se convierte en cero.
        """
        return self.tipo == "PREVIA" and self.valor is not None and self.estado != "AUSENTE"

    def como_diccionario(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class UnidadAnaliticaR08:
    """Unidad analitica consolidada u_i = (periodo, asignatura, grupo)."""

    unidad_analisis_id: str
    periodo: str
    id_asignatura_sintetico: str
    grupo_sintetico: str
    nivel_formacion: str
    programa_sintetico_id: str
    plan_sintetico_id: str
    tipo_asignatura: str
    tipo_grupo: str
    docente_sintetico_id: str | None
    id_evento_oferta: str
    estado_oferta: str
    escenario: str
    # Linaje de la agregacion
    n_registros_origen: int = 0
    n_fuentes: int = 0
    n_docentes_asignados: int = 0
    n_eventos: int = 0
    n_evidencias: int = 0
    n_contradicciones: int = 0
    n_campos_ausentes: int = 0
    n_duplicados_exactos: int = 0
    n_duplicados_semanticos: int = 0
    registros_agrupados: str = ""
    regla_agrupacion_aplicada: str = ""
    hash_unidad_consolidada: str = ""
    # Estados latentes (NO observables por los jueces; solo los usa el oraculo)
    estado_latente: str = ""
    atributos: dict[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        if self.periodo not in PERIODOS_R08:
            raise ValueError(f"periodo no permitido: {self.periodo}")
        if self.nivel_formacion not in NIVELES_R08:
            raise ValueError(f"nivel_formacion no permitido: {self.nivel_formacion}")

    def como_diccionario(self) -> dict[str, Any]:
        datos = asdict(self)
        atributos = datos.pop("atributos")
        # Los atributos se aplanan con prefijo para que la tabla sea tabular.
        for clave, valor in atributos.items():
            datos[f"attr_{clave}"] = valor
        return datos


@dataclass
class JuicioJuezR08:
    """Contrato de salida de un juez artificial para una unidad."""

    judge_id: str
    judge_version: str
    unidad_analisis_id: str
    decision: str
    probability_raw: float | None
    confidence: float
    uncertainty: float
    evidence_ids: tuple[str, ...]
    rules_applied: tuple[str, ...]
    reasoning_summary: str
    abstention_reason: str = ""
    execution_hash: str = ""

    def __post_init__(self) -> None:
        if self.decision not in CATEGORIAS_R08:
            raise ValueError(f"decision no permitida: {self.decision}")
        if not 0.0 <= self.confidence <= 1.0:
            raise ValueError("confidence fuera de rango")
        if not 0.0 <= self.uncertainty <= 1.0:
            raise ValueError("uncertainty fuera de rango")
        if self.probability_raw is not None and not 0.0 <= self.probability_raw <= 1.0:
            raise ValueError("probability_raw fuera de rango")

    def como_diccionario(self) -> dict[str, Any]:
        datos = asdict(self)
        datos["evidence_ids"] = list(self.evidence_ids)
        datos["rules_applied"] = list(self.rules_applied)
        if not datos["execution_hash"]:
            datos["execution_hash"] = hash_estable(
                {
                    "judge_id": self.judge_id,
                    "judge_version": self.judge_version,
                    "unidad_analisis_id": self.unidad_analisis_id,
                    "decision": self.decision,
                    "probability_raw": self.probability_raw,
                    "rules_applied": list(self.rules_applied),
                }
            )
        return datos


@dataclass
class DecisionRolSimuladoR08:
    """Decision de un rol humano SIMULADO. Nunca es validacion humana real."""

    rol_id: str
    rol_funcional: str
    unidad_analisis_id: str
    alcance: str
    reglas_aplicables: tuple[str, ...]
    tolerancia_incertidumbre: float
    sesgo_simulado: float
    evidencias_disponibles: tuple[str, ...]
    probabilidad_estimada: float | None
    decision: str
    justificacion: str
    evidencias_citadas: tuple[str, ...]
    razon_abstencion: str = ""
    naturaleza: str = "DECISION_HUMANA_SIMULADA"
    es_evaluacion_humana_real: bool = False

    def __post_init__(self) -> None:
        if self.decision not in CATEGORIAS_R08:
            raise ValueError(f"decision no permitida: {self.decision}")
        if self.es_evaluacion_humana_real:
            raise ValueError(
                "Un rol simulado no puede declararse evaluacion humana real"
            )

    def como_diccionario(self) -> dict[str, Any]:
        datos = asdict(self)
        datos["reglas_aplicables"] = list(self.reglas_aplicables)
        datos["evidencias_disponibles"] = list(self.evidencias_disponibles)
        datos["evidencias_citadas"] = list(self.evidencias_citadas)
        return datos


@dataclass
class ReferenciaSinteticaR08:
    """Y_REF_SYNTHETIC_R08. Construida desde estados latentes, no desde registros."""

    unidad_analisis_id: str
    categoria: str
    valor_binario: int | None
    estado_latente: str
    regla_generadora: str
    evidencias_verificadoras: tuple[str, ...]
    version_generador: str
    semilla: int
    nivel_dificultad: float
    motivo_no_binario: str = ""
    naturaleza_referencia: str = "Y_REFERENCIA_SINTETICA"
    es_referencia_humana_real: bool = False

    def __post_init__(self) -> None:
        if self.categoria not in CATEGORIAS_R08:
            raise ValueError(f"categoria no permitida: {self.categoria}")
        if self.es_referencia_humana_real:
            raise ValueError("La referencia sintetica no es referencia humana real")
        if self.categoria in CATEGORIAS_NO_BINARIZABLES and self.valor_binario is not None:
            raise ValueError(
                f"La categoria {self.categoria} no puede tener valor binario "
                "(no se convierte en negativa)"
            )

    @property
    def es_evaluable_binario(self) -> bool:
        return self.valor_binario is not None

    @property
    def hash_referencia(self) -> str:
        return hash_estable(
            {
                "unidad_analisis_id": self.unidad_analisis_id,
                "categoria": self.categoria,
                "valor_binario": self.valor_binario,
                "estado_latente": self.estado_latente,
                "regla_generadora": self.regla_generadora,
                "version_generador": self.version_generador,
                "semilla": self.semilla,
            }
        )

    def como_diccionario(self) -> dict[str, Any]:
        datos = asdict(self)
        datos["evidencias_verificadoras"] = list(self.evidencias_verificadoras)
        datos["hash_referencia"] = self.hash_referencia
        datos["es_evaluable_binario"] = self.es_evaluable_binario
        return datos


@dataclass
class EventoTrayectoriaR08:
    """Una fila por etapa alcanzada. La etapa real se conserva."""

    unidad_analisis_id: str
    etapa_alcanzada: int
    nombre_etapa: str
    fecha_entrada_etapa: str
    fecha_salida_etapa: str
    estado_etapa: str  # COMPLETADA | DETENIDA | NO_ALCANZADA
    motivo_no_avance: str
    resultado_etapa: str
    hash_evento: str = ""

    def como_diccionario(self) -> dict[str, Any]:
        datos = asdict(self)
        if not datos["hash_evento"]:
            datos["hash_evento"] = hash_estable(
                {
                    "unidad_analisis_id": self.unidad_analisis_id,
                    "etapa_alcanzada": self.etapa_alcanzada,
                    "estado_etapa": self.estado_etapa,
                    "motivo_no_avance": self.motivo_no_avance,
                    "resultado_etapa": self.resultado_etapa,
                }
            )
        return datos
