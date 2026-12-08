"""Contratos de entrada y salida de la API (Pydantic v2).

Requisito: **RNF-006** separa interfaz, lógica experimental y motor estadístico.
Estos esquemas son la frontera: la API no manipula modelos ORM directamente ni
expone estructuras internas del motor.

Motivo adicional: el proyecto de origen tenía sus contratos como JSON Schema
sueltos (``ESQUEMAS_V2.json``) sin validación ejecutable. Aquí los contratos son
código que se ejecuta en cada petición.
"""

from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, Field, field_validator

# ---------------------------------------------------------------------------
# Proyecto y experimento
# ---------------------------------------------------------------------------


class ProyectoCrear(BaseModel):
    proyecto_id: str = Field(..., min_length=1, max_length=64)
    nombre: str = Field(..., min_length=1, max_length=255)
    descripcion: str = ""
    investigador_responsable: str = ""
    modo_datos: Literal["SYNTHETIC_ONLY", "REAL_AUTORIZADO", "PRUEBA"] = (
        "SYNTHETIC_ONLY"
    )
    autorizacion_datos_reales: bool = False
    referencia_autorizacion: str | None = None

    @field_validator("modo_datos")
    @classmethod
    def _coherente(cls, v: str, info: Any) -> str:
        # Un proyecto que usa datos reales debe declararlo en ambos campos.
        if v == "REAL_AUTORIZADO":
            datos = info.data
            if not datos.get("autorizacion_datos_reales"):
                raise ValueError(
                    "modo_datos=REAL_AUTORIZADO exige "
                    "autorizacion_datos_reales=true y su referencia."
                )
        return v


class ProyectoSalida(BaseModel):
    proyecto_id: str
    nombre: str
    descripcion: str
    investigador_responsable: str
    modo_datos: str
    autorizacion_datos_reales: bool


class ExperimentoCrear(BaseModel):
    experimento_id: str = Field(..., min_length=1, max_length=64)
    proyecto_id: str = Field(..., min_length=1, max_length=64)
    nombre: str = Field(..., min_length=1, max_length=255)
    objetivo: str = ""
    responsable: str = ""
    pregunta: str = ""
    estimando: str = ""
    semilla: int = 20260103
    claves_bloqueo: list[str] = Field(default_factory=list)
    es_sintetico: bool = True


class ExperimentoSalida(BaseModel):
    experimento_id: str
    proyecto_id: str
    nombre: str
    objetivo: str
    estado: str
    version: str
    semilla: int
    claves_bloqueo: list[str]
    es_sintetico: bool
    predicciones_congeladas: bool
    etiquetas_leidas: bool


class TransicionSolicitud(BaseModel):
    destino: str
    contexto: dict[str, Any] = Field(default_factory=dict)


class CondicionSalida(BaseModel):
    codigo: str
    descripcion: str
    severidad: str
    cumple: bool
    detalle: str


class TransicionSalida(BaseModel):
    permitida: bool
    origen: str
    destino: str
    condiciones: list[CondicionSalida] = Field(default_factory=list)
    motivo: str | None = None


# ---------------------------------------------------------------------------
# Contenido y unidades
# ---------------------------------------------------------------------------


class VariableCrear(BaseModel):
    nombre: str = Field(..., min_length=1)
    tipo: str = "texto"
    descripcion: str = ""
    clasificacion: Literal[
        "identificadora", "personal", "sensible", "predictora", "auxiliar",
        "resultado",
    ] = "auxiliar"
    es_predictora: bool = False
    es_resultado: bool = False


class UnidadCrear(BaseModel):
    unidad_id: str = Field(..., min_length=1, max_length=128)
    tipo_unidad: str = "UNIDAD_OFERTA_ACADEMICA"
    claves: dict[str, str] = Field(default_factory=dict)
    grupo: str | None = None
    categoria_referencia: str | None = None
    origen_referencia: str | None = None
    atributos: dict[str, Any] = Field(default_factory=dict)


class UnidadSinteticaSolicitud(BaseModel):
    """Genera un banco sintético para la demostración local (RNF-014)."""

    n_unidades: int = Field(400, ge=10, le=50000)
    n_categorias: int = Field(5, ge=2, le=5)
    n_asignaturas: int = Field(40, ge=2)
    n_docentes: int = Field(25, ge=2)
    unidades_por_asignatura: int = Field(10, ge=1)
    semilla: int = 20260103
    #: Si es True, la referencia depende del fenotipo observable (banco
    #: decidible). Sirve para DEMOSTRAR que el control lo detecta.
    generar_decidible: bool = False


class CategoriaCrear(BaseModel):
    codigo: str = Field(..., min_length=1)
    nombre: str = ""
    polaridad: Literal["positiva", "negativa", "no_clasificable"] = (
        "no_clasificable"
    )
    orden: int = 0
    requiere_evidencia_de_uso: bool = False
    descripcion: str = ""


class CategoriaSalida(BaseModel):
    codigo: str
    nombre: str
    polaridad: str
    orden: int
    requiere_evidencia_de_uso: bool


# ---------------------------------------------------------------------------
# MOD-05 / MOD-06 — Fases y reglas
# ---------------------------------------------------------------------------


class FaseCrear(BaseModel):
    fase_id: str = Field(..., min_length=1, max_length=64)
    nombre: str = ""
    orden: int = 0
    proposito: str = ""
    insumos: list[str] = Field(default_factory=list)
    salidas: list[str] = Field(default_factory=list)
    responsables: list[str] = Field(default_factory=list)
    precondiciones: list[str] = Field(default_factory=list)
    criterios_cierre: list[str] = Field(default_factory=list)
    obligatoriedad: Literal["obligatoria", "opcional", "condicional"] = "obligatoria"
    # RF-045 — quién la ejecuta.
    ejecutor: Literal["humano", "agente", "ambos"] = "ambos"


class FaseSalida(BaseModel):
    fase_id: str
    nombre: str
    orden: int
    obligatoriedad: str
    ejecutor: str
    proposito: str


class ReglaCrear(BaseModel):
    regla_id: str = Field(..., min_length=1, max_length=64)
    nombre: str = ""
    version: str = "1.0.0"
    ambito: Literal["fase", "agente", "flujo", "evaluador", "global"] = "flujo"
    precedencia: int = 0
    condicion: dict[str, Any] = Field(default_factory=dict)
    accion: dict[str, Any] = Field(default_factory=dict)
    activa: bool = True


class ReglaSalida(BaseModel):
    regla_id: str
    nombre: str
    version: str
    ambito: str
    precedencia: int
    activa: bool
    hash_contenido: str


# ---------------------------------------------------------------------------
# MOD-03 — Subagentes
# ---------------------------------------------------------------------------


class SubagenteCrear(BaseModel):
    subagente_id: str = Field(..., min_length=1, max_length=64)
    agente_coordinador: str = Field(..., min_length=1, max_length=64)
    version: str = "1.0.0"
    nombre: str = ""
    skills: list[str] = Field(default_factory=list)
    entradas: list[str] = Field(default_factory=list)
    salidas: list[str] = Field(default_factory=list)
    restricciones: list[str] = Field(default_factory=list)


class SubagenteSalida(BaseModel):
    subagente_id: str
    agente_coordinador: str
    version: str
    hash_contenido: str


# ---------------------------------------------------------------------------
# MOD-07 — Evaluación humana
# ---------------------------------------------------------------------------


class EvaluadorCrear(BaseModel):
    evaluador_id: str = Field(..., min_length=1, max_length=64)
    tipo: Literal[
        "humano_real", "humano_simulado", "agentico", "sintetico",
        "referencia_humana_adjudicada", "institucional_verificado",
    ]
    rol: Literal["A", "B", "C"] = "A"
    nombre_seudonimo: str = ""


class VotoCrear(BaseModel):
    evaluacion_id: str | None = None
    unidad_id: str = Field(..., min_length=1)
    evaluador_id: str = Field(..., min_length=1)
    rol: Literal["A", "B", "C"]
    categoria: str | None = None
    justificacion: str = ""
    confianza_declarada: float | None = Field(None, ge=0.0, le=1.0)
    evidencias_citadas: list[str] = Field(default_factory=list)
    es_abstencion: bool = False
    estado_verificacion: Literal["VERIFICABLE", "NO_VERIFICABLE"] = "VERIFICABLE"
    protocolo: str = ""
    version_instrumento: str = ""
    # RF-066 — separa pruebas técnicas de evaluaciones del benchmark.
    ambito: Literal["benchmark", "prueba_tecnica"] = "benchmark"


class AdjudicacionCrear(BaseModel):
    unidad_id: str = Field(..., min_length=1)
    evaluador_id: str = Field(..., min_length=1)
    categoria: str | None = None
    justificacion: str = ""
    regla_aplicada: str = ""
    forzar_sin_discrepancia: bool = False
    ambito: Literal["benchmark", "prueba_tecnica"] = "benchmark"


class ValidacionHumanaSalida(BaseModel):
    permitido: bool
    n_evaluadores_humanos_reales: int
    n_votos_de_humanos_reales: int
    n_votos_totales: int
    motivo: str | None = None
    advertencia: str | None = None


# ---------------------------------------------------------------------------
# MOD-02 — Fuentes y evidencias
# ---------------------------------------------------------------------------


class FuenteCrear(BaseModel):
    fuente_id: str = Field(..., min_length=1, max_length=64)
    nombre: str = Field(..., min_length=1)
    origen: str = ""
    formato: str = ""
    version: str = "1"
    responsable: str = ""
    hash_sha256: str = ""
    nivel_sensibilidad: Literal[
        "sintetico", "publico", "interno", "personal", "sensible"
    ] = "sintetico"


class EvidenciaCrear(BaseModel):
    evidencia_id: str = Field(..., min_length=1, max_length=64)
    unidad_id: str = Field(..., min_length=1)
    tipo: str = ""
    contenido: str = ""
    fuente_id: str | None = None
    visible_para_agentes: bool = True


# ---------------------------------------------------------------------------
# Agentes, skills y flujos
# ---------------------------------------------------------------------------


class SkillCrear(BaseModel):
    skill_id: str = Field(..., min_length=1, max_length=64)
    nombre: str = ""
    version: str = "1.0.0"
    objetivo: str = ""
    alcance: str = ""
    instrucciones: str = ""
    entradas_requeridas: list[str] = Field(default_factory=list)
    salidas_estructuradas: list[str] = Field(default_factory=list)
    reglas_comportamiento: list[str] = Field(default_factory=list)
    herramientas_autorizadas: list[str] = Field(default_factory=list)
    restricciones: list[str] = Field(default_factory=list)
    criterios_aceptacion: list[str] = Field(default_factory=list)
    requiere_probabilidad: bool = False


class AgenteCrear(BaseModel):
    agente_id: str = Field(..., min_length=1, max_length=64)
    nombre: str = ""
    version: str = "1.0.0"
    roles: list[str] = Field(default_factory=list)
    skills: list[str] = Field(default_factory=list)
    instrucciones_sistema: str = ""
    herramientas_permitidas: list[str] = Field(default_factory=list)
    restricciones: list[str] = Field(default_factory=list)
    entradas: list[str] = Field(default_factory=list)
    salidas: list[str] = Field(default_factory=list)
    dependencias: list[str] = Field(default_factory=list)
    subagentes: list[str] = Field(default_factory=list)
    coordinador: str | None = None
    proveedor: str = "simulado"
    modelo: str = "simulado-determinista"
    temperatura: float = Field(0.0, ge=0.0, le=2.0)
    interoperabilidad: list[str] = Field(default_factory=list)
    zona_datos_permitida: str = "ZONA2_SEUDONIMIZADA"


class WorkflowSalida(BaseModel):
    workflow_id: str
    nombre: str
    modalidad: str
    version: str
    n_nodos: int
    n_conexiones: int
    valido: bool
    errores: list[str] = Field(default_factory=list)
    advertencias: list[str] = Field(default_factory=list)


class CegueraSolicitud(BaseModel):
    nodos_ciegos: list[str]
    campos_prohibidos: list[str] | None = None


class CegueraSalida(BaseModel):
    cumple: bool
    veredicto: str
    violaciones: list[dict[str, Any]] = Field(default_factory=list)
    campos_prohibidos: list[str] = Field(default_factory=list)


# ---------------------------------------------------------------------------
# Particiones y congelación
# ---------------------------------------------------------------------------


class ParticionSolicitud(BaseModel):
    claves_bloqueo: list[str] = Field(default_factory=lambda: ["asignatura", "docente"])
    proporciones: dict[str, float] = Field(
        default_factory=lambda: {
            "TRAIN": 0.60, "VALIDATION": 0.15, "TEST": 0.15, "TEST_CIEGO": 0.10,
        }
    )
    semilla: int = 20260103
    n_minimo_por_categoria: int = 30


class ParticionSalida(BaseModel):
    veredicto: str
    bloquea_ejecucion: bool
    motivo: str | None
    metricas: dict[str, Any]
    hallazgos: list[dict[str, Any]] = Field(default_factory=list)


class CongelacionSolicitud(BaseModel):
    run_id: str
    flujo: str
    observaciones: list[dict[str, Any]] = Field(default_factory=list)


class CongelacionSalida(BaseModel):
    run_id: str
    n_predicciones: int
    congelada_en: str
    hash_manifiesto: str
    ya_existia: bool = False


# ---------------------------------------------------------------------------
# Estadística y CORP
# ---------------------------------------------------------------------------


class MetricaSalida(BaseModel):
    nombre: str
    valor: float | None
    particion: str
    n: int
    cobertura: float
    n_total: int
    n_excluido: int
    intervalo_confianza: list[float] | None = None
    metodo_ic: str | None = None
    motivo_no_calculable: str | None = None
    metadatos: dict[str, Any] = Field(default_factory=dict)


class CORPSolicitud(BaseModel):
    experimento_id: str
    particion: Literal["TRAIN", "VALIDATION", "TEST", "TEST_CIEGO"] = "TEST"
    flujo: str | None = None
    positivas: list[str] | None = None
    negativas: list[str] | None = None
    umbral: float = 0.5
    n_bins: int = 10
    n_replicas_bootstrap: int = Field(2000, ge=100)


class ComparacionSolicitud(BaseModel):
    experimento_id: str
    flujo_a: str
    flujo_b: str
    particion: Literal["TRAIN", "VALIDATION", "TEST", "TEST_CIEGO"] = "TEST"
    n_replicas: int = Field(2000, ge=100)


# ---------------------------------------------------------------------------
# Adversarial
# ---------------------------------------------------------------------------


class DecidibilidadSolicitud(BaseModel):
    firmas: list[str]
    clases: list[str]
    umbrales: dict[str, float] | None = None


class CircularidadSolicitud(BaseModel):
    clases: list[str]
    fenotipos: list[str]
    evidencias: list[str]
    umbral_bits: float | None = None


class PermutacionSolicitud(BaseModel):
    probabilidades: list[float]
    etiquetas: list[int]
    n_replicas: int = Field(2000, ge=100)
    semilla: int = 20260103


class PrivacidadSolicitud(BaseModel):
    filas: list[dict[str, Any]]
    clasificacion: dict[str, str] = Field(default_factory=dict)


# ---------------------------------------------------------------------------
# Tesis
# ---------------------------------------------------------------------------


class TituloCandidato(BaseModel):
    titulo: str
    alcance: str
    ajuste_a_evidencia: str


class TesisSalida(BaseModel):
    experimento_id: str
    version: str
    titulo_propuesto: str
    estado_titulo: str
    secciones: dict[str, str] = Field(default_factory=dict)
    afirmaciones_sin_soporte: list[str] = Field(default_factory=list)
    vacios_de_evidencia: list[str] = Field(default_factory=list)


# ---------------------------------------------------------------------------
# Respuestas genéricas
# ---------------------------------------------------------------------------


class MensajeSalida(BaseModel):
    mensaje: str
    detalle: dict[str, Any] = Field(default_factory=dict)


class SaludSalida(BaseModel):
    estado: str
    version: str
    base_datos: str
    n_proyectos: int
    n_experimentos: int
