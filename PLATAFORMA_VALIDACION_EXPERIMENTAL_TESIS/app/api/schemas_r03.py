"""Contratos Pydantic de salida para la consulta del experimento externo R03 2026-1E.

Estos esquemas constituyen la **capa 4** de la arquitectura de integración
(``design.md`` §3.1): el modelo de consulta que la API publica y que la interfaz consume.

Dos decisiones gobiernan este módulo:

1. **Todo campo que puede faltar es opcional y admite ``None``.** Un experimento externo
   no está bajo nuestro control: puede no publicar una métrica. El contrato debe poder
   decir «no está» sin dejar de ser válido, porque la alternativa —rellenar con un valor
   por omisión— convertiría una ausencia en una afirmación.

2. **Cada bloque de cifras viaja con su procedencia.** ``fuente``, ``particion`` y
   ``hash_artefacto`` acompañan a las métricas para que la trazabilidad no dependa de que
   la interfaz recuerde de dónde vinieron.
"""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field

from ..services.r03_reader import LEYENDA_SINTETICA


class Procedencia(BaseModel):
    """De dónde viene un bloque de cifras y si es confiable.

    Es el contrato que hace verificable la trazabilidad: sin él, una cifra en pantalla es
    una afirmación sin respaldo.
    """

    artefacto: str = Field(description="Ruta relativa del artefacto de origen")
    estado_verificacion: str = Field(
        description="VERIFICADO | ALTERADO | NO_REPRODUCIBLE | AUSENTE | NO_DECLARADO"
    )
    sha256_declarado: str | None = None
    sha256_real: str | None = None
    particion: str | None = Field(
        default=None, description="Partición a la que corresponden las cifras"
    )
    nota: str | None = None


class EstadoArtefacto(BaseModel):
    """Estado de disponibilidad de un artefacto del experimento."""

    ruta: str
    presente: bool
    esencial: bool


class EstadoDatosExperimentales(BaseModel):
    """Estado de los datos experimentales externos, para la pantalla de inicio.

    Se publica siempre, incluso cuando el experimento no está disponible: la pantalla de
    inicio necesita poder decir *por qué* no lo está.
    """

    experimento_id: str
    nombre: str
    periodo: str
    origen_escenario: str
    ruta_origen: str
    modo: str = Field(description="Siempre SOLO_LECTURA para el experimento externo")
    disponible: bool
    identidad_confirmada: bool
    motivo: str
    nivel_verificacion: str | None = None
    artefactos_faltantes: list[str] = Field(default_factory=list)
    artefactos_opcionales_faltantes: list[str] = Field(default_factory=list)
    integridad: dict[str, Any] | None = None
    leyenda_obligatoria: str = LEYENDA_SINTETICA
    ts_consulta_utc: str


class EstadoSistema(BaseModel):
    """Estado del sistema para la pantalla de inicio.

    Reúne backend, base de datos, datos experimentales y versión en un solo contrato para
    que la pantalla no tenga que componer el estado a partir de varias llamadas.
    """

    plataforma: str
    version: str
    backend: str = Field(description="operativo | degradado")
    base_datos: str
    estado_base_datos: str | None = None
    esquema_al_dia: bool | None = None
    detalle_esquema: dict[str, Any] | None = None
    n_proyectos: int | None = None
    n_experimentos: int | None = None
    datos_experimentales: EstadoDatosExperimentales
    ts_utc: str


class ResumenEjecucion(BaseModel):
    """Resumen de la ejecución del experimento.

    Los metadatos declaran su artefacto de origen (defecto REV-04): la fecha y la versión
    proceden del artefacto de **resultados**, no del manifiesto de integridad, que se sella
    después. Confundirlos presentaba la marca del sello como fecha de la ronda.
    """

    experimento_id: str
    documento: str | None = None
    version_documento: str | None = None
    fecha: str | None = None
    entorno: str | None = None
    origen_escenario: str | None = None
    estado_final: str | None = Field(
        default=None, description="Estado declarado por el propio experimento"
    )
    leyenda_obligatoria: str | None = None
    fecha_manifiesto: str | None = Field(
        default=None,
        description="Fecha del sello de integridad, que es posterior a los resultados",
    )
    documento_del_manifiesto: str | None = None
    fuente_metadatos: str | None = None


class Particion(BaseModel):
    """Una partición del experimento y su relación con las demás."""

    nombre: str
    n: int | None = None
    uso: str | None = None
    subconjunto_de: str | None = Field(
        default=None,
        description="Partición de la que ésta es subconjunto, si aplica",
    )


class MetricasParticion(BaseModel):
    """Métricas de una partición, leídas tal como fueron publicadas.

    Ninguna cifra se recalcula: se transporta el valor publicado para que coincida
    exactamente con el artefacto de origen.

    Sobre la procedencia (defecto AUD-06 de la auditoría adversarial): la primera versión de
    este contrato no tenía campos de procedencia, aunque el docstring del módulo afirmaba
    que «cada bloque de cifras viaja con su procedencia». El auditor lo demostró leyendo las
    claves reales de la respuesta. Ahora cada métrica declara su artefacto de origen, su
    partición, el corte declarado por el experimento y la fuente que el propio artefacto
    publica por partición.
    """

    particion: str
    n: int | None = None
    auc: float | None = None
    sensibilidad: float | None = None
    especificidad: float | None = None
    precision: float | None = None
    brier: float | None = None
    brier_antes: float | None = None
    ece: float | None = None
    ece_antes: float | None = None
    log_loss: float | None = None
    matriz_confusion: dict[str, Any] | None = None
    descomposicion_murphy: dict[str, Any] | None = None
    advertencia: str | None = None
    # -- Procedencia por cifra, exigida por el requisito «Trazabilidad de cada cifra» --
    artefacto_origen: str | None = Field(
        default=None, description="Artefacto del que provienen estas cifras"
    )
    corte: str | None = Field(
        default=None, description="Definición del corte declarada por el experimento"
    )
    fuente_declarada: str | None = Field(
        default=None,
        description="Fuente que el artefacto declara para esta partición",
    )


class MetricaConIntervalo(BaseModel):
    """Una métrica acompañada de sus intervalos de confianza declarados."""

    nombre: str
    valor: float | None = None
    ic_wilson: list[float] | None = None
    ic_clopper_pearson: list[float] | None = None
    particion: str | None = None
    metodo: str | None = None
    n_rep: int | None = None
    semilla: int | None = None


class ObjetivoMedido(BaseModel):
    """Un objetivo declarado antes de ejecutar, con su umbral y su resultado."""

    id: str
    umbral: str | None = None
    valor_medido: Any = None
    alcanzado: bool | None = None
    estado: str | None = None
    particion: str | None = None


class MetricaAusente(BaseModel):
    """Una métrica que el experimento no publica.

    Existe como contrato propio, y no como ``None`` suelto, para que la interfaz tenga algo
    explícito que rotular y la prueba de «métrica ausente» tenga un objeto que afirmar.
    """

    nombre: str
    estado: str = "NO_DISPONIBLE_EN_R03"
    motivo: str


class PuntoCurva(BaseModel):
    """Un bloque de la curva de confiabilidad."""

    p_min: float | None = None
    p_max: float | None = None
    n_bloque: int | None = None
    frecuencia_observada: float | None = None
    eventos: int | None = None
    ic_clopper_pearson: list[float] | None = None
    ic_wilson: list[float] | None = None


class CurvaConfiabilidad(BaseModel):
    """Curva de confiabilidad de una partición, con su método declarado.

    ``disponible`` existe por el defecto REV-01: el artefacto CORP publica para las tres
    particiones la **misma** lista de bloques, que corresponde a `train`. Una curva que no
    cuadra con su partición no se publica bajo esa etiqueta; se declara no disponible con su
    motivo en lugar de mostrar la curva de una partición como si fuera la de otra.
    """

    particion: str
    metodo: str | None = None
    puntos: list[PuntoCurva] = Field(default_factory=list)
    n_bloques: int | None = None
    n_eventos: int | None = None
    disponible: bool = True
    motivo: str | None = Field(
        default=None,
        description="Motivo por el que la curva no se publica, cuando no es coherente",
    )


class DefinicionBinaria(BaseModel):
    """Definición binaria empleada por el CORP."""

    positivo: list[str] = Field(default_factory=list)
    negativo: list[str] = Field(default_factory=list)
    no_clasificables: list[str] = Field(default_factory=list)
    nota: str | None = None


class PanelCorp(BaseModel):
    """Panel CORP completo del experimento.

    Incluye la declaración de validez de cada elemento, exigida por el requisito
    «Declaración de validez de cada figura»: experimento, partición, variable objetivo,
    fuente, estado y fecha.
    """

    experimento: str
    variable_objetivo: str
    particion_de_las_claves_planas: str | None = None
    definicion_binaria: DefinicionBinaria | None = None
    cobertura_no_clasificables: int | None = Field(
        default=None,
        description=(
            "Unidades excluidas del binario por ser no clasificables. El artefacto CORP "
            "promete reportarlas y no las publica; el dato se toma del artefacto de "
            "fiabilidad y se declara su fuente."
        ),
    )
    particiones: dict[str, int] = Field(default_factory=dict)
    metricas_por_particion: list[MetricasParticion] = Field(default_factory=list)
    curvas: list[CurvaConfiabilidad] = Field(default_factory=list)
    curvas_descartadas: list[dict[str, Any]] = Field(
        default_factory=list,
        description=(
            "Curvas que el artefacto publica pero que no cuadran con su partición. Se "
            "declaran en lugar de mostrarse bajo una etiqueta que no les corresponde."
        ),
    )
    comparacion_antes_despues: list[dict[str, Any]] = Field(default_factory=list)
    advertencias: list[str] = Field(default_factory=list)
    procedencia: Procedencia
    estado_validez: str = "DEMOSTRACION_SINTETICA"
    # La leyenda viaja en toda respuesta que exponga cifras del experimento. El panel CORP
    # es precisamente donde un lector podría tomar una curva por evidencia empírica, de
    # modo que su ausencia aquí sería la más grave de todas.
    leyenda_obligatoria: str = LEYENDA_SINTETICA
    fecha: str | None = None
    version: str | None = None


class FilaInventario(BaseModel):
    """Una fila del inventario de artefactos."""

    ruta: str
    tipo: str
    bytes: int | None = None
    fecha_utc: str | None = None
    sha256: str | None = None
    hash_declarado: str | None = None
    estado: str
    esencial: bool
    uso: str
    limitaciones: str


class EstadoAuditoria(BaseModel):
    """Estado de auditoría y de pruebas del experimento."""

    auditoria_disponible: bool = False
    auditoria: dict[str, Any] | None = None
    pruebas_disponibles: bool = False
    pruebas: dict[str, Any] | None = None
    no_degeneracion: dict[str, Any] | None = None
    secuencia_congelacion: dict[str, Any] | None = None
    advertencia: str | None = None


class PanelExperimento(BaseModel):
    """Panel completo del experimento R03 2026-1E.

    Es el contrato que alimenta las pestañas Resumen, Métricas y Trazabilidad. El CORP
    viaja en su propio endpoint para no obligar a cargar todo el panel cuando sólo se
    quiere la curva.
    """

    experimento_id: str
    periodo: str
    resumen: ResumenEjecucion
    unidades_evaluadas: int | None = None
    origen_unidades_evaluadas: str | None = Field(
        default=None,
        description=(
            "De dónde sale el valor de unidades evaluadas. Se declara porque puede ser un "
            "dato publicado por el experimento o un valor derivado por la plataforma, y "
            "presentar un derivado como publicado sería una pérdida de procedencia."
        ),
    )
    tamano_efectivo: dict[str, Any] | None = None
    particiones: list[Particion] = Field(default_factory=list)
    roles_y_agentes: dict[str, Any] | None = None
    metricas_por_particion: list[MetricasParticion] = Field(default_factory=list)
    intervalos: list[MetricaConIntervalo] = Field(default_factory=list)
    objetivos: list[ObjetivoMedido] = Field(default_factory=list)
    fiabilidad: dict[str, Any] | None = None
    concordancia: dict[str, Any] | None = None
    controles_negativos: dict[str, Any] | None = None
    auditoria: EstadoAuditoria
    metricas_ausentes: list[MetricaAusente] = Field(default_factory=list)
    hashes_artefactos: list[dict[str, Any]] = Field(default_factory=list)
    procedencia: list[Procedencia] = Field(default_factory=list)
    leyenda_obligatoria: str = LEYENDA_SINTETICA
    ts_consulta_utc: str


class ExperimentoDisponible(BaseModel):
    """Una entrada del listado de experimentos disponibles."""

    experimento_id: str
    nombre: str
    periodo: str
    origen: str
    estado: str
    manifiesto: str | None = None
    nivel_verificacion: str
    disponible: bool
    ruta_origen: str
    motivo: str | None = None
    artefactos_faltantes: list[str] = Field(default_factory=list)
    # Se publica el detalle de integridad para que «CON_DISCREPANCIAS» sea accionable y no
    # una etiqueta sin causa.
    artefactos_alterados: list[str] = Field(default_factory=list)
    artefactos_ausentes: list[str] = Field(default_factory=list)


class ListadoExperimentos(BaseModel):
    """Listado de experimentos consultables, con los candidatos descartados.

    Los descartados se publican a propósito: si el sistema hubiera confundido una ronda del
    periodo 2026-1S con R03 2026-1E, el usuario debe poder ver que se evaluó y por qué se
    rechazó. Ocultarlos convertiría la identificación en un acto de fe.
    """

    experimentos: list[ExperimentoDisponible] = Field(default_factory=list)
    candidatos_evaluados: list[dict[str, Any]] = Field(default_factory=list)
    candidatos_descartados: list[dict[str, Any]] = Field(default_factory=list)
    ts_consulta_utc: str


class VerificacionIntegridadSalida(BaseModel):
    """Resultado de la verificación de integridad."""

    experimento_id: str
    ruta_origen: str
    integridad: dict[str, Any]
    intacto: bool
    ts_utc: str


class Trazabilidad(BaseModel):
    """Trazabilidad completa: manifiesto, archivos, hashes y estados."""

    experimento_id: str
    manifiesto: dict[str, Any] | None = None
    inventario: list[FilaInventario] = Field(default_factory=list)
    resumen_inventario: dict[str, Any] = Field(default_factory=dict)
    verificacion: dict[str, Any] = Field(default_factory=dict)
    pruebas: dict[str, Any] | None = None
    auditoria: dict[str, Any] | None = None
    limitaciones: list[str] = Field(default_factory=list)
    enlaces_informes: list[dict[str, str]] = Field(default_factory=list)
    solo_lectura: bool = True
    # La leyenda viaja en toda respuesta que exponga cifras del experimento, incluida la
    # de trazabilidad: su inventario lista rutas y hashes del origen sintético y debe
    # declararlo igual que el panel.
    leyenda_obligatoria: str = LEYENDA_SINTETICA
    ts_utc: str


class Manifiesto(BaseModel):
    """Manifiesto de integridad del experimento, tal como se publica."""

    experimento_id: str
    manifiesto: dict[str, Any] | None = None
    hashes: dict[str, str] = Field(default_factory=dict)
    resumen: dict[str, Any] = Field(default_factory=dict)
    ts_utc: str
