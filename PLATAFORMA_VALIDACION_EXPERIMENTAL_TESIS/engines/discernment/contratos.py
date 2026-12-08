"""Contratos del núcleo general de discernimiento.

Este módulo vive en ``engines`` y **no importa de** ``domain`` ni de ``app``
(regla de dependencia RNF-006, verificada por
``scripts/verificar_dependencias.py``). Declara las formas que el núcleo
consume y produce, siguiendo el precedente de
``engines/orchestration/contratos.py``.

Independencia del dominio (D-R05-02, D-R05-03). Nada de lo que aquí se declara
nombra una entidad del caso académico: no hay asignaturas, docentes, grupos
académicos, facultades, periodos universitarios, ofertas, créditos, inscritos,
sedes ni salones. Un caso de estudio entra como **perfil** (``perfil.py``), no
como código. La verificación es automática y por análisis sintáctico
(``scripts/verificar_independencia_dominio.py``), no por inspección manual.

Disciplina de datos que este módulo hace cumplir:

1. **Lo ausente se declara.** Un valor que no existe es ``None`` acompañado de
   un motivo. Nunca un cero silencioso: un cero donde no hay dato es una
   afirmación falsa.
2. **La ausencia de información no es una prueba de falsedad.** El estado de
   una fase o de una clasificación distingue ``NO_APLICA`` (la fase no
   correspondía) de ``NO_DISPONIBLE`` (la fase correspondía pero faltó el dato).
3. **Las naturalezas de conclusión no se mezclan.** Un hecho observado, una
   evidencia documentada, una inferencia del algoritmo, una probabilidad
   estimada, una incertidumbre, una contradicción, una insuficiencia, una
   decisión humana y una decisión institucional verificada son afirmaciones de
   distinto respaldo y se etiquetan por separado.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Literal, Mapping, Sequence

__all__ = [
    "CATEGORIAS_NATURALEZA_CONOCIDAS",
    "ESTADOS_FASE",
    "ESTADOS_OMISION",
    "Argumento",
    "CategoriaEvidencia",
    "ContenidoGenerico",
    "Contradiccion",
    "ErrorDeDiscernimiento",
    "EstadoFase",
    "Evidencia",
    "FaseTrayectoria",
    "NaturalezaConclusion",
    "PerfilDominio",
    "ResultadoContraste",
    "ResultadoFase",
    "SalidaDiscernimiento",
    "UnidadAnalisis",
    "resumen_ausencias",
]


# ---------------------------------------------------------------------------
# Errores
# ---------------------------------------------------------------------------


class ErrorDeDiscernimiento(ValueError):
    """Se lanza cuando una entrada viola el contrato del núcleo de discernimiento.

    Es un ``ValueError`` para que la capa que lo consuma pueda tratarlo como
    error de entrada y no como fallo interno del motor.
    """


# ---------------------------------------------------------------------------
# Estados de fase
# ---------------------------------------------------------------------------

#: Estados posibles del resultado de una fase de la trayectoria.
#:
#: ``NO_APLICA`` y ``NO_DISPONIBLE`` son estados de **omisión** y son
#: deliberadamente distintos:
#:
#: * ``NO_APLICA``: la fase no correspondía a esta unidad (el workflow la
#:   deshabilitó, o la unidad no alcanzó ese punto). No es un defecto.
#: * ``NO_DISPONIBLE``: la fase sí correspondía y no pudo ejecutarse porque
#:   faltaba un insumo. **No implica incumplimiento ni falsedad**; implica que
#:   el dato no existe y que así se declara.
ESTADOS_FASE: tuple[str, ...] = (
    "EJECUTADA",
    "PARCIAL",
    "BLOQUEADA",
    "FALLIDA",
    "NO_APLICA",
    "NO_DISPONIBLE",
)

#: Subconjunto de estados que representan una omisión registrada.
ESTADOS_OMISION: tuple[str, ...] = ("NO_APLICA", "NO_DISPONIBLE")


# ---------------------------------------------------------------------------
# Naturalezas de conclusión
# ---------------------------------------------------------------------------

NaturalezaConclusion = Literal[
    "HECHO_OBSERVADO",
    "EVIDENCIA_DOCUMENTADA",
    "INFERENCIA_ALGORITMO",
    "PROBABILIDAD_ESTIMADA",
    "INCERTIDUMBRE",
    "CONTRADICCION",
    "INFORMACION_INSUFICIENTE",
    "DECISION_HUMANA",
    "DECISION_INSTITUCIONAL_VERIFICADA",
]

#: Las nueve naturalezas que toda conclusión debe poder separar (spec
#: ``algorithm-discernment``, «Separación de las naturalezas de conclusión»).
CATEGORIAS_NATURALEZA_CONOCIDAS: tuple[str, ...] = (
    "HECHO_OBSERVADO",
    "EVIDENCIA_DOCUMENTADA",
    "INFERENCIA_ALGORITMO",
    "PROBABILIDAD_ESTIMADA",
    "INCERTIDUMBRE",
    "CONTRADICCION",
    "INFORMACION_INSUFICIENTE",
    "DECISION_HUMANA",
    "DECISION_INSTITUCIONAL_VERIFICADA",
)


#: Clasificación de una evidencia respecto de un enunciado.
#:
#: Es la distinción crítica del encargo:
#:
#: * ``AUSENTE``: la fuente **no informa** el campo o no se recuperó el
#:   documento. **No demuestra falsedad ni incumplimiento.** Exige motivo.
#: * ``NEGATIVA``: la fuente informa un valor que **contradice explícitamente**
#:   el enunciado. Es una afirmación positiva de la fuente.
#: * ``FAVORABLE``: la fuente informa un valor que sostiene el enunciado.
#: * ``AMBIGUA``: la fuente informa un valor que admite más de una lectura.
CategoriaEvidencia = Literal["FAVORABLE", "NEGATIVA", "AUSENTE", "AMBIGUA"]


# ---------------------------------------------------------------------------
# Contenido genérico y unidad de análisis
# ---------------------------------------------------------------------------


@dataclass(frozen=True, slots=True)
class ContenidoGenerico:
    """Unidad de contenido documental, independiente de todo dominio.

    Deliberadamente genérico: el núcleo no conoce columnas, hojas, esquemas ni
    entidades de ningún caso de estudio. El perfil declara qué campos son
    obligatorios y qué correspondencia tienen; el núcleo sólo los transporta.

    ``hash_contenido`` es la referencia verificable del artefacto. ``None`` es
    un valor legítimo y significa «no se calculó», no «el contenido está vacío»;
    quien lo consuma debe declararlo como ausencia.
    """

    contenido_id: str
    fuente_id: str
    campos: Mapping[str, Any] = field(default_factory=dict)
    texto: str | None = None
    hash_contenido: str | None = None
    tipo_contenido: str | None = None
    localizador: str | None = None
    metadatos: Mapping[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        if not self.contenido_id:
            raise ErrorDeDiscernimiento(
                "ContenidoGenerico exige contenido_id: sin identificador el "
                "resultado no es trazable hasta su origen."
            )
        if not self.fuente_id:
            raise ErrorDeDiscernimiento(
                "ContenidoGenerico exige fuente_id: toda evidencia debe poder "
                "rastrearse hasta la fuente que la produce."
            )

    def campo(self, nombre: str) -> Any:
        """Devuelve el valor de un campo, o ``None`` si no existe.

        Devuelve ``None`` y no un valor por omisión: quien necesite distinguir
        «no informado» de «informado vacío» debe usar :meth:`tiene_campo`.
        """
        return self.campos.get(nombre)

    def tiene_campo(self, nombre: str) -> bool:
        """Indica si la fuente informó el campo.

        Distingue «el campo no existe o vale ``None``» de «el campo trae un
        valor». Es la comprobación que impide convertir una ausencia en un
        incumplimiento.
        """
        return nombre in self.campos and self.campos[nombre] is not None

    def como_diccionario(self) -> dict[str, Any]:
        return {
            "contenido_id": self.contenido_id,
            "fuente_id": self.fuente_id,
            "campos": dict(self.campos),
            "texto": self.texto,
            "hash_contenido": self.hash_contenido,
            "tipo_contenido": self.tipo_contenido,
            "localizador": self.localizador,
            "metadatos": dict(self.metadatos),
        }


@dataclass(frozen=True, slots=True)
class UnidadAnalisis:
    """Entidad sobre la que se emite el discernimiento.

    La clave es una tupla de componentes declarada por el perfil, no un nombre
    fijo: el núcleo no sabe qué significa cada componente. ``clave`` se calcula
    de forma determinista y estable para que dos construcciones de la misma
    unidad coincidan.
    """

    unidad_id: str
    clave: tuple[str, ...]
    tipo: str
    contenidos: tuple[ContenidoGenerico, ...] = ()
    atributos: Mapping[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        if not self.unidad_id:
            raise ErrorDeDiscernimiento(
                "UnidadAnalisis exige unidad_id: sin él la salida no es "
                "referenciable ni consultable."
            )
        if not self.clave:
            raise ErrorDeDiscernimiento(
                "UnidadAnalisis exige una clave no vacía: la clave es lo que "
                "identifica la unidad dentro del perfil de dominio."
            )

    @staticmethod
    def calcular_clave(componentes: Sequence[Any]) -> tuple[str, ...]:
        """Normaliza componentes heterogéneos a una clave de texto estable.

        Se normaliza el texto para que una diferencia de mayúsculas o de
        espacios no produzca dos unidades donde hay una. Un componente ausente
        se representa con la marca explícita ``"<AUSENTE>"`` en lugar de
        desaparecer: una clave que pierde un componente silenciosamente puede
        colisionar con la de otra unidad.
        """
        normalizados: list[str] = []
        for componente in componentes:
            if componente is None:
                normalizados.append("<AUSENTE>")
            else:
                normalizados.append(" ".join(str(componente).split()).casefold())
        return tuple(normalizados)

    def contenido(self, contenido_id: str) -> ContenidoGenerico | None:
        """Devuelve el contenido pedido, o ``None`` si no pertenece a la unidad."""
        for c in self.contenidos:
            if c.contenido_id == contenido_id:
                return c
        return None

    def como_diccionario(self) -> dict[str, Any]:
        return {
            "unidad_id": self.unidad_id,
            "clave": list(self.clave),
            "tipo": self.tipo,
            "contenidos": [c.como_diccionario() for c in self.contenidos],
            "atributos": dict(self.atributos),
        }


# ---------------------------------------------------------------------------
# Evidencia
# ---------------------------------------------------------------------------


@dataclass(frozen=True, slots=True)
class Evidencia:
    """Evidencia extraída de un contenido, con su procedencia.

    ``categoria`` es la distinción crítica del encargo. Una evidencia
    ``AUSENTE`` **no** es una evidencia ``NEGATIVA``:

    * ``AUSENTE`` significa «la fuente no informa este campo». No sostiene
      ninguna conclusión sobre cumplimiento ni sobre veracidad, y por eso exige
      ``motivo_ausencia``.
    * ``NEGATIVA`` significa «la fuente informa un valor que contradice el
      enunciado». Es una afirmación de la fuente y se trata como tal.

    Confundirlas produce el defecto que el encargo prohíbe expresamente:
    considerar que la falta de información demuestra falsedad o incumplimiento.
    """

    evidencia_id: str
    unidad_id: str
    enunciado: str
    categoria: CategoriaEvidencia
    valor: Any = None
    valor_esperado: Any = None
    fuente_id: str | None = None
    contenido_id: str | None = None
    localizador: str | None = None
    tipo_evidencia: str | None = None
    motivo_ausencia: str | None = None
    peso: float = 1.0
    metadatos: Mapping[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        if not self.evidencia_id:
            raise ErrorDeDiscernimiento("Evidencia exige evidencia_id")
        if not self.unidad_id:
            raise ErrorDeDiscernimiento(
                f"Evidencia {self.evidencia_id!r} exige unidad_id: una evidencia "
                "sin unidad no es contrastable."
            )
        if not self.enunciado:
            raise ErrorDeDiscernimiento(
                f"Evidencia {self.evidencia_id!r} exige enunciado: sin él no se "
                "sabe qué afirma la evidencia."
            )
        if self.categoria not in ("FAVORABLE", "NEGATIVA", "AUSENTE", "AMBIGUA"):
            raise ErrorDeDiscernimiento(
                f"Categoría de evidencia desconocida: {self.categoria!r}. "
                "Válidas: FAVORABLE, NEGATIVA, AUSENTE, AMBIGUA."
            )
        # Regla dura: una ausencia sin motivo es un dato sin declarar.
        if self.categoria == "AUSENTE" and not self.motivo_ausencia:
            raise ErrorDeDiscernimiento(
                f"Evidencia {self.evidencia_id!r} declarada AUSENTE sin "
                "motivo_ausencia. Una ausencia debe declarar POR QUÉ falta "
                "(campo no informado, documento no recuperado, fuente sin "
                "acceso): sin motivo no se puede distinguir la falta de "
                "información de un incumplimiento."
            )
        # Regla dura: una evidencia negativa exige el valor contrario informado.
        if self.categoria == "NEGATIVA" and self.valor is None:
            raise ErrorDeDiscernimiento(
                f"Evidencia {self.evidencia_id!r} declarada NEGATIVA sin valor. "
                "Una evidencia negativa es una afirmación POSITIVA de la fuente "
                "que contradice el enunciado; si la fuente no informa nada, la "
                "categoría correcta es AUSENTE (la falta de información no "
                "demuestra falsedad)."
            )
        if self.categoria in ("FAVORABLE", "NEGATIVA") and self.valor is None:
            raise ErrorDeDiscernimiento(
                f"Evidencia {self.evidencia_id!r} ({self.categoria}) sin valor "
                "informado: no hay nada que contrastar."
            )
        if not 0.0 <= self.peso <= 1.0:
            raise ErrorDeDiscernimiento(
                f"El peso de la evidencia {self.evidencia_id!r} debe estar en "
                f"[0, 1]; se recibió {self.peso!r}."
            )

    @property
    def es_ausencia(self) -> bool:
        """``True`` sólo si la evidencia es una AUSENCIA declarada."""
        return self.categoria == "AUSENTE"

    @property
    def es_negativa(self) -> bool:
        """``True`` sólo si la fuente afirmó algo que contradice el enunciado."""
        return self.categoria == "NEGATIVA"

    @property
    def sostiene_conclusion(self) -> bool:
        """Indica si la evidencia puede sostener una conclusión sobre el enunciado.

        Una ausencia **no** la sostiene: sólo declara que el dato no existe.
        """
        return self.categoria in ("FAVORABLE", "NEGATIVA", "AMBIGUA")

    @property
    def referencia(self) -> str:
        """Referencia legible y estable de la evidencia."""
        return self.evidencia_id

    @property
    def procedencia_completa(self) -> bool:
        """Indica si la evidencia declara fuente y contenido de origen.

        Una evidencia sin procedencia completa sigue siendo válida, pero se
        reporta como tal: no se rellena con un origen inferido.
        """
        return self.fuente_id is not None and self.contenido_id is not None

    def procedencia(self) -> dict[str, Any]:
        """Procedencia de la evidencia, con las ausencias declaradas."""
        return {
            "evidencia_id": self.evidencia_id,
            "unidad_id": self.unidad_id,
            "fuente_id": self.fuente_id,
            "contenido_id": self.contenido_id,
            "localizador": self.localizador,
            "procedencia_completa": self.procedencia_completa,
            "elementos_no_disponibles": [
                nombre
                for nombre, valor in (
                    ("fuente_id", self.fuente_id),
                    ("contenido_id", self.contenido_id),
                    ("localizador", self.localizador),
                )
                if valor is None
            ],
        }

    def como_diccionario(self) -> dict[str, Any]:
        return {
            "evidencia_id": self.evidencia_id,
            "unidad_id": self.unidad_id,
            "enunciado": self.enunciado,
            "categoria": self.categoria,
            "valor": self.valor,
            "valor_esperado": self.valor_esperado,
            "fuente_id": self.fuente_id,
            "contenido_id": self.contenido_id,
            "localizador": self.localizador,
            "tipo_evidencia": self.tipo_evidencia,
            "motivo_ausencia": self.motivo_ausencia,
            "peso": self.peso,
            "es_ausencia": self.es_ausencia,
            "es_negativa": self.es_negativa,
            "sostiene_conclusion": self.sostiene_conclusion,
            "metadatos": dict(self.metadatos),
        }


# ---------------------------------------------------------------------------
# Contraste y contradicción
# ---------------------------------------------------------------------------


@dataclass(frozen=True, slots=True)
class ResultadoContraste:
    """Resultado de confrontar dos evidencias sobre el mismo enunciado.

    ``concordantes`` es ``None`` cuando el contraste no puede pronunciarse (por
    ejemplo, si una de las dos es una ausencia): un contraste que no se pudo
    establecer no se declara como concordancia ni como discrepancia.
    """

    contraste_id: str
    unidad_id: str
    enunciado: str
    evidencia_a_id: str
    evidencia_b_id: str
    concordantes: bool | None
    tipo: str
    motivo: str | None = None
    genera_contradiccion: bool = False

    def __post_init__(self) -> None:
        if self.concordantes is None and not self.motivo:
            raise ErrorDeDiscernimiento(
                f"Contraste {self.contraste_id!r} sin veredicto (concordantes="
                "None) exige motivo: un contraste indeterminado debe explicar "
                "por qué no pudo pronunciarse."
            )

    @property
    def indeterminado(self) -> bool:
        return self.concordantes is None

    def como_diccionario(self) -> dict[str, Any]:
        return {
            "contraste_id": self.contraste_id,
            "unidad_id": self.unidad_id,
            "enunciado": self.enunciado,
            "evidencia_a_id": self.evidencia_a_id,
            "evidencia_b_id": self.evidencia_b_id,
            "concordantes": self.concordantes,
            "tipo": self.tipo,
            "motivo": self.motivo,
            "genera_contradiccion": self.genera_contradiccion,
        }


@dataclass(frozen=True, slots=True)
class Contradiccion:
    """Contradicción entre dos evidencias, registrada sin resolverla.

    Requisito explícito: el sistema registra la contradicción **con ambas
    evidencias y sus referencias** y **no** la resuelve por elección arbitraria
    de una de las dos. Por eso esta estructura conserva las dos referencias
    completas y no expone ningún campo «evidencia_ganadora».

    Una contradicción se resuelve —cuando se resuelve— por decisión humana o
    institucional registrada como tal, no por preferencia del motor.
    """

    contradiccion_id: str
    unidad_id: str
    enunciado: str
    evidencia_a_id: str
    evidencia_b_id: str
    descripcion: str
    referencia_a: Mapping[str, Any] = field(default_factory=dict)
    referencia_b: Mapping[str, Any] = field(default_factory=dict)
    severidad: str = "MEDIA"
    resuelta: bool = False
    resolucion: str | None = None
    resuelta_por: str | None = None
    naturaleza_resolucion: NaturalezaConclusion | None = None

    def __post_init__(self) -> None:
        if not self.contradiccion_id:
            raise ErrorDeDiscernimiento("Contradiccion exige contradiccion_id")
        if self.evidencia_a_id == self.evidencia_b_id:
            raise ErrorDeDiscernimiento(
                f"Contradicción {self.contradiccion_id!r} enfrenta una evidencia "
                "consigo misma: no hay dos afirmaciones en conflicto."
            )
        if self.resuelta and not (self.resolucion and self.resuelta_por):
            raise ErrorDeDiscernimiento(
                f"Contradicción {self.contradiccion_id!r} marcada como resuelta "
                "sin declarar la resolución y quién la tomó. Una contradicción "
                "no se cierra de forma anónima."
            )
        if self.resuelta and self.naturaleza_resolucion is None:
            raise ErrorDeDiscernimiento(
                f"Contradicción {self.contradiccion_id!r} resuelta sin declarar "
                "la naturaleza de la resolución. Sólo una decisión humana o una "
                "decisión institucional verificada pueden cerrar una "
                "contradicción; el motor no la elige."
            )

    @property
    def referencias(self) -> tuple[str, str]:
        """Las dos referencias enfrentadas, en orden."""
        return (self.evidencia_a_id, self.evidencia_b_id)

    def como_diccionario(self) -> dict[str, Any]:
        return {
            "contradiccion_id": self.contradiccion_id,
            "unidad_id": self.unidad_id,
            "enunciado": self.enunciado,
            "evidencia_a_id": self.evidencia_a_id,
            "evidencia_b_id": self.evidencia_b_id,
            "referencias": list(self.referencias),
            "descripcion": self.descripcion,
            "referencia_a": dict(self.referencia_a),
            "referencia_b": dict(self.referencia_b),
            "severidad": self.severidad,
            "resuelta": self.resuelta,
            "resolucion": self.resolucion,
            "resuelta_por": self.resuelta_por,
            "naturaleza_resolucion": self.naturaleza_resolucion,
        }


# ---------------------------------------------------------------------------
# Razonamiento
# ---------------------------------------------------------------------------


@dataclass(frozen=True, slots=True)
class Argumento:
    """Argumento a favor o en contra de un enunciado.

    Los argumentos **en contra se conservan siempre** en la salida, incluso
    cuando no favorecen la decisión (requisito ``algorithm-discernment``).
    El motor de razonamiento no filtra por signo.
    """

    argumento_id: str
    enunciado: str
    signo: Literal["A_FAVOR", "EN_CONTRA"]
    texto: str
    evidencia_ids: tuple[str, ...] = ()
    peso: float = 1.0
    regla_id: str | None = None
    origen: str | None = None
    motivo: str | None = None

    def __post_init__(self) -> None:
        if not self.argumento_id:
            raise ErrorDeDiscernimiento("Argumento exige argumento_id")
        if self.signo not in ("A_FAVOR", "EN_CONTRA"):
            raise ErrorDeDiscernimiento(
                f"Signo de argumento desconocido: {self.signo!r}. "
                "Válidos: A_FAVOR, EN_CONTRA."
            )
        if not self.texto:
            raise ErrorDeDiscernimiento(
                f"Argumento {self.argumento_id!r} sin texto: un argumento debe "
                "poder leerse."
            )
        if not 0.0 <= self.peso <= 1.0:
            raise ErrorDeDiscernimiento(
                f"El peso del argumento {self.argumento_id!r} debe estar en "
                f"[0, 1]; se recibió {self.peso!r}."
            )

    @property
    def es_en_contra(self) -> bool:
        return self.signo == "EN_CONTRA"

    def como_diccionario(self) -> dict[str, Any]:
        return {
            "argumento_id": self.argumento_id,
            "enunciado": self.enunciado,
            "signo": self.signo,
            "texto": self.texto,
            "evidencia_ids": list(self.evidencia_ids),
            "peso": self.peso,
            "regla_id": self.regla_id,
            "origen": self.origen,
            "motivo": self.motivo,
        }


# ---------------------------------------------------------------------------
# Trayectoria
# ---------------------------------------------------------------------------


@dataclass(frozen=True, slots=True)
class FaseTrayectoria:
    """Declaración de una fase de la trayectoria de discernimiento.

    ``habilitada`` distingue «la fase está deshabilitada por configuración»
    de «la fase está habilitada pero no pudo ejecutarse». Son dos omisiones
    distintas y se registran con estados distintos.
    """

    fase_id: str
    numero: int
    nombre: str
    bloque: str
    descripcion: str
    habilitada: bool = True
    motivo_omision: str | None = None
    version: str = "1.0.0"
    insumos: tuple[str, ...] = ()
    salidas: tuple[str, ...] = ()
    requiere_datos: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        if not self.fase_id:
            raise ErrorDeDiscernimiento("FaseTrayectoria exige fase_id")
        if self.numero < 1:
            raise ErrorDeDiscernimiento(
                f"La fase {self.fase_id!r} declara un número inválido: "
                f"{self.numero!r}. Las fases se numeran desde 1."
            )
        # Regla dura: una fase deshabilitada sin motivo es una omisión sin
        # justificar, y el encargo exige justificar TODA omisión.
        if not self.habilitada and not self.motivo_omision:
            raise ErrorDeDiscernimiento(
                f"La fase {self.fase_id!r} está deshabilitada sin "
                "motivo_omision. Toda omisión debe declarar su justificación: "
                "una fase que desaparece en silencio se presenta después como "
                "no ocurrida."
            )

    def como_diccionario(self) -> dict[str, Any]:
        return {
            "fase_id": self.fase_id,
            "numero": self.numero,
            "nombre": self.nombre,
            "bloque": self.bloque,
            "descripcion": self.descripcion,
            "habilitada": self.habilitada,
            "motivo_omision": self.motivo_omision,
            "version": self.version,
            "insumos": list(self.insumos),
            "salidas": list(self.salidas),
            "requiere_datos": list(self.requiere_datos),
        }


@dataclass(frozen=True, slots=True)
class EstadoFase:
    """Auxiliar de consulta sobre los estados posibles de una fase."""

    @staticmethod
    def es_omision(estado: str) -> bool:
        """Indica si el estado representa una omisión registrada."""
        return estado in ESTADOS_OMISION

    @staticmethod
    def valido(estado: str) -> bool:
        """Indica si el estado pertenece al catálogo de estados de fase."""
        return estado in ESTADOS_FASE


@dataclass(frozen=True, slots=True)
class ResultadoFase:
    """Resultado de ejecutar (o de omitir) una fase sobre una unidad.

    Regla de evidencia: ``EJECUTADA`` exige ``evidencia_ids``. Una fase que
    afirma haberse ejecutado sin producir evidencia no es verificable, y una
    prueba que pasa sin evidencia no cuenta como superada.

    ``NO_APLICA`` y ``NO_DISPONIBLE`` exigen ``justificacion``: toda omisión se
    registra con su motivo. El sistema **no** presenta una fase omitida como
    ejecutada.
    """

    fase_id: str
    unidad_id: str
    estado: str
    justificacion: str | None = None
    evidencia_ids: tuple[str, ...] = ()
    salida: Mapping[str, Any] = field(default_factory=dict)
    motivo_no_disponible: str | None = None
    datos_faltantes: tuple[str, ...] = ()
    error: str | None = None
    orden: int | None = None
    duracion_segundos: float | None = None

    def __post_init__(self) -> None:
        if self.fase_id not in _IDS_FASES_CONOCIDAS:
            # No se rechaza —un perfil puede declarar fases propias— pero se
            # exige que el estado sea válido, que es lo comprobable aquí.
            pass
        if self.estado not in ESTADOS_FASE:
            raise ErrorDeDiscernimiento(
                f"Estado de fase desconocido: {self.estado!r}. "
                f"Válidos: {ESTADOS_FASE}."
            )
        if self.estado in ESTADOS_OMISION and not self.justificacion:
            raise ErrorDeDiscernimiento(
                f"La fase {self.fase_id!r} se registra como {self.estado} sin "
                "justificación. Toda omisión debe declararse con su motivo."
            )
        if self.estado == "NO_DISPONIBLE" and not self.motivo_no_disponible:
            raise ErrorDeDiscernimiento(
                f"La fase {self.fase_id!r} se registra como NO_DISPONIBLE sin "
                "motivo_no_disponible. Señale qué dato faltó: una fase no "
                "disponible nunca equivale a un incumplimiento."
            )
        if self.estado == "EJECUTADA" and not self.evidencia_ids:
            raise ErrorDeDiscernimiento(
                f"La fase {self.fase_id!r} se declara EJECUTADA sin evidencia "
                "asociada. Una fase sin evidencia de ejecución no es "
                "verificable; use PARCIAL, NO_DISPONIBLE o registre evidencia."
            )
        if self.estado == "FALLIDA" and not self.error:
            raise ErrorDeDiscernimiento(
                f"La fase {self.fase_id!r} se declara FALLIDA sin declarar el "
                "error."
            )

    @property
    def es_omision(self) -> bool:
        return self.estado in ESTADOS_OMISION

    @property
    def se_ejecuto(self) -> bool:
        """``True`` sólo si hay constancia de ejecución con evidencia."""
        return self.estado == "EJECUTADA" and bool(self.evidencia_ids)

    def como_diccionario(self) -> dict[str, Any]:
        return {
            "fase_id": self.fase_id,
            "unidad_id": self.unidad_id,
            "estado": self.estado,
            "justificacion": self.justificacion,
            "evidencia_ids": list(self.evidencia_ids),
            "salida": dict(self.salida),
            "motivo_no_disponible": self.motivo_no_disponible,
            "datos_faltantes": list(self.datos_faltantes),
            "error": self.error,
            "orden": self.orden,
            "duracion_segundos": self.duracion_segundos,
            "es_omision": self.es_omision,
            "se_ejecuto": self.se_ejecuto,
        }


#: Identificadores de las 23 fases canónicas. Se declara aquí —y no en
#: ``trayectoria.py``— para que ``ResultadoFase`` pueda validar contra el
#: catálogo sin crear una dependencia circular entre módulos.
_IDS_FASES_CONOCIDAS: frozenset[str] = frozenset(
    {
        "recepcion",
        "identificacion_delimitacion",
        "validacion_fuente",
        "seudonimizacion",
        "perfilamiento_calidad",
        "unidad_analisis",
        "recuperacion_contexto",
        "extraccion_evidencias",
        "trazabilidad_fuentes",
        "contraste",
        "contradicciones",
        "interpretacion",
        "discernimiento",
        "probabilidad",
        "incertidumbre",
        "calibracion",
        "corp",
        "revision_humana",
        "dictamen",
        "devolucion_ajuste",
        "revalidacion",
        "cierre",
        "publicacion",
    }
)


# ---------------------------------------------------------------------------
# Salida de discernimiento
# ---------------------------------------------------------------------------


@dataclass(frozen=True, slots=True)
class SalidaDiscernimiento:
    """Salida completa del núcleo para una unidad: resultado, razones y traza.

    Campos de procedencia (spec ``algorithm-discernment``). Cualquiera de ellos
    puede ser ``None``: en ese caso se declara **no disponible con su motivo**
    mediante :meth:`procedencia_no_disponible` y **no** se completa con un valor
    inferido.

    ``probabilidad`` e ``incertidumbre`` conviven y ninguna sobrescribe a la
    otra; ``naturaleza`` dice qué tipo de afirmación es el resultado, para que
    una inferencia del motor no se presente como hecho observado ni como
    decisión institucional.
    """

    salida_id: str
    unidad_id: str
    contenido_id: str | None
    fuente_id: str | None
    naturaleza: NaturalezaConclusion
    estado_discernimiento: str
    interpretacion: str | None = None
    argumentos_a_favor: tuple[Argumento, ...] = ()
    argumentos_en_contra: tuple[Argumento, ...] = ()
    evidencias: tuple[Evidencia, ...] = ()
    contradicciones: tuple[Contradiccion, ...] = ()
    nivel_suficiencia: str | None = None
    probabilidad: float | None = None
    incertidumbre: float | None = None
    decision: str | None = None
    justificacion: str | None = None
    regla_id: str | None = None
    regla_version: str | None = None
    regla_hash: str | None = None
    skill_id: str | None = None
    rol_ejecutor: str | None = None
    agente_id: str | None = None
    modelo_id: str | None = None
    modelo_version: str | None = None
    version_configuracion: str | None = None
    perfil_id: str | None = None
    perfil_version: str | None = None
    perfil_hash: str | None = None
    fases: tuple[ResultadoFase, ...] = ()
    hash_artefactos: Mapping[str, str] = field(default_factory=dict)
    metadatos: Mapping[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        if not self.salida_id:
            raise ErrorDeDiscernimiento("SalidaDiscernimiento exige salida_id")
        if not self.unidad_id:
            raise ErrorDeDiscernimiento(
                "SalidaDiscernimiento exige unidad_id: sin unidad no es "
                "consultable ni contrastable."
            )
        if self.naturaleza not in CATEGORIAS_NATURALEZA_CONOCIDAS:
            raise ErrorDeDiscernimiento(
                f"Naturaleza de conclusión desconocida: {self.naturaleza!r}. "
                f"Válidas: {CATEGORIAS_NATURALEZA_CONOCIDAS}."
            )
        for nombre, valor in (
            ("probabilidad", self.probabilidad),
            ("incertidumbre", self.incertidumbre),
        ):
            if valor is None:
                continue
            if not 0.0 <= valor <= 1.0:
                raise ErrorDeDiscernimiento(
                    f"{nombre} debe estar en [0, 1]; se recibió {valor!r} "
                    f"(salida {self.salida_id!r})."
                )
        # Regla dura: una decisión debe poder justificarse.
        if self.decision is not None and not self.justificacion:
            raise ErrorDeDiscernimiento(
                f"La salida {self.salida_id!r} declara la decisión "
                f"{self.decision!r} sin justificación. Una decisión sin "
                "justificación no es explicable."
            )

    @property
    def ids_evidencias(self) -> tuple[str, ...]:
        return tuple(e.evidencia_id for e in self.evidencias)

    @property
    def tiene_argumentos_en_contra(self) -> bool:
        """Indica si la salida conserva objeciones.

        Se expone como propiedad porque el requisito es explícito: los
        argumentos en contra no se omiten por no favorecer la decisión.
        """
        return len(self.argumentos_en_contra) > 0

    @property
    def tiene_contradicciones(self) -> bool:
        return len(self.contradicciones) > 0

    def procedencia_no_disponible(self) -> dict[str, str]:
        """Elementos de procedencia ausentes, con el motivo de su ausencia.

        Devuelve un diccionario ``campo -> motivo``. Un campo con valor ``None``
        aparece aquí en lugar de rellenarse con un valor inferido.
        """
        motivos: dict[str, str] = {}
        for nombre, valor in (
            ("regla_id", self.regla_id),
            ("skill_id", self.skill_id),
            ("rol_ejecutor", self.rol_ejecutor),
            ("agente_id", self.agente_id),
            ("modelo_id", self.modelo_id),
            ("modelo_version", self.modelo_version),
            ("perfil_id", self.perfil_id),
            ("perfil_version", self.perfil_version),
            ("version_configuracion", self.version_configuracion),
            ("contenido_id", self.contenido_id),
            ("fuente_id", self.fuente_id),
            ("interpretacion", self.interpretacion),
            ("nivel_suficiencia", self.nivel_suficiencia),
        ):
            if valor is None:
                motivos[nombre] = (
                    "El registro no declara este elemento. Se declara no "
                    "disponible; no se completa con un valor inferido."
                )
        if self.probabilidad is None:
            motivos["probabilidad"] = (
                "No se estimó probabilidad para esta unidad. La ausencia de "
                "estimación no equivale a probabilidad cero."
            )
        if self.incertidumbre is None:
            motivos["incertidumbre"] = (
                "No se estimó incertidumbre para esta unidad."
            )
        return motivos

    def como_diccionario(self) -> dict[str, Any]:
        return {
            "salida_id": self.salida_id,
            "unidad_id": self.unidad_id,
            "contenido_id": self.contenido_id,
            "fuente_id": self.fuente_id,
            "naturaleza": self.naturaleza,
            "estado_discernimiento": self.estado_discernimiento,
            "interpretacion": self.interpretacion,
            "argumentos_a_favor": [
                a.como_diccionario() for a in self.argumentos_a_favor
            ],
            "argumentos_en_contra": [
                a.como_diccionario() for a in self.argumentos_en_contra
            ],
            "evidencias": [e.como_diccionario() for e in self.evidencias],
            "contradicciones": [
                c.como_diccionario() for c in self.contradicciones
            ],
            "nivel_suficiencia": self.nivel_suficiencia,
            "probabilidad": self.probabilidad,
            "incertidumbre": self.incertidumbre,
            "decision": self.decision,
            "justificacion": self.justificacion,
            "regla_id": self.regla_id,
            "regla_version": self.regla_version,
            "regla_hash": self.regla_hash,
            "skill_id": self.skill_id,
            "rol_ejecutor": self.rol_ejecutor,
            "agente_id": self.agente_id,
            "modelo_id": self.modelo_id,
            "modelo_version": self.modelo_version,
            "version_configuracion": self.version_configuracion,
            "perfil_id": self.perfil_id,
            "perfil_version": self.perfil_version,
            "perfil_hash": self.perfil_hash,
            "fases": [f.como_diccionario() for f in self.fases],
            "hash_artefactos": dict(self.hash_artefactos),
            "metadatos": dict(self.metadatos),
            "procedencia_no_disponible": self.procedencia_no_disponible(),
        }


# ---------------------------------------------------------------------------
# Perfil de dominio
# ---------------------------------------------------------------------------


@dataclass(frozen=True, slots=True)
class PerfilDominio:
    """Perfil de dominio declarado por el adaptador, no por el núcleo.

    El núcleo **no** contiene reglas de ningún dominio particular. Todo lo que
    depende del caso de estudio —unidad de análisis, taxonomía, fuentes
    autorizadas, rúbricas, umbrales— viaja aquí.

    Un perfil incompleto se **rechaza** indicando exactamente qué elemento
    falta; no se completa con valores por omisión silenciosos. La validación y
    el versionado por hash viven en ``perfil.py``: este contrato sólo declara
    la forma.
    """

    perfil_id: str
    version: str
    dominio_institucional: str
    tipo_contenido: str
    unidad_analisis: Mapping[str, Any]
    fuentes_autorizadas: tuple[str, ...] = ()
    taxonomia: tuple[str, ...] = ()
    tipos_evidencia: tuple[str, ...] = ()
    reglas: tuple[Any, ...] = ()
    rubricas: tuple[Any, ...] = ()
    categorias_discernimiento: tuple[str, ...] = ()
    criterios_incertidumbre: Mapping[str, Any] = field(default_factory=dict)
    umbrales: Mapping[str, float] = field(default_factory=dict)
    politica_adjudicacion: Mapping[str, Any] = field(default_factory=dict)
    workflows: tuple[Any, ...] = ()
    requisitos_trazabilidad: tuple[str, ...] = ()
    correspondencia_campos: Mapping[str, str] = field(default_factory=dict)
    hash_contenido: str | None = None
    metadatos: Mapping[str, Any] = field(default_factory=dict)

    def como_diccionario(self) -> dict[str, Any]:
        return {
            "perfil_id": self.perfil_id,
            "version": self.version,
            "dominio_institucional": self.dominio_institucional,
            "tipo_contenido": self.tipo_contenido,
            "unidad_analisis": dict(self.unidad_analisis),
            "fuentes_autorizadas": list(self.fuentes_autorizadas),
            "taxonomia": list(self.taxonomia),
            "tipos_evidencia": list(self.tipos_evidencia),
            "categorias_discernimiento": list(self.categorias_discernimiento),
            "criterios_incertidumbre": dict(self.criterios_incertidumbre),
            "umbrales": dict(self.umbrales),
            "politica_adjudicacion": dict(self.politica_adjudicacion),
            "requisitos_trazabilidad": list(self.requisitos_trazabilidad),
            "correspondencia_campos": dict(self.correspondencia_campos),
            "hash_contenido": self.hash_contenido,
            "n_reglas": len(self.reglas),
            "n_rubricas": len(self.rubricas),
            "n_workflows": len(self.workflows),
            "metadatos": dict(self.metadatos),
        }


# ---------------------------------------------------------------------------
# Utilidades
# ---------------------------------------------------------------------------


def resumen_ausencias(
    elementos: Mapping[str, Any],
    *,
    motivos: Mapping[str, str] | None = None,
) -> dict[str, Any]:
    """Resume qué elementos faltan y por qué, sin rellenar ninguno.

    Función compartida por los módulos del núcleo para no duplicar la disciplina
    de «lo ausente se declara». No convierte ``None`` en cero ni en cadena vacía.
    """
    motivos = motivos or {}
    faltantes: dict[str, str] = {}
    for nombre, valor in elementos.items():
        if valor is None or (isinstance(valor, (tuple, list, dict)) and not valor):
            faltantes[nombre] = motivos.get(
                nombre,
                "Elemento no declarado por el registro. Se declara no "
                "disponible; no se completa con un valor inferido.",
            )
    return {
        "n_elementos": len(elementos),
        "n_ausentes": len(faltantes),
        "ausentes": faltantes,
    }
