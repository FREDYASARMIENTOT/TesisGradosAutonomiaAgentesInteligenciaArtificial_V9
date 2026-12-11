"""Contratos del núcleo R07.

Define el modelo de evidencias, la referencia y las constantes de escenario.
Todos los contratos son deliberadamente explícitos: un campo que falta se
declara ausente, nunca se completa con un valor inferido.

Principio rector heredado de R05/R06 y reforzado en R07:

    La ausencia de evidencia **no** equivale a evidencia negativa.

Por eso el estado de una evidencia es una dimensión propia y no un booleano.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Literal, Sequence

# ---------------------------------------------------------------------------
# Versión del núcleo y etiquetas de escenario
# ---------------------------------------------------------------------------

#: Versión del núcleo experimental. Se sella en cada artefacto producido.
VERSION_NUCLEO_R07 = "R07-CORE-1.0.0"

#: Etiqueta obligatoria del escenario sobre datos institucionales derivados.
ETIQUETA_ESCENARIO_A = "SIMULACION_SOBRE_DATOS_INSTITUCIONALES_DERIVADOS"

#: Etiqueta obligatoria del benchmark sintético controlado.
ETIQUETA_ESCENARIO_B = "SIMULACION_SINTETICA_CONTROLADA"

#: Naturaleza de la referencia de R07. Nunca se presenta como humana real.
NATURALEZA_REFERENCIA_R07 = "Y_REF_RUBRICA_DETERMINISTA_R07"

#: Estado de validación que acompaña a todo resultado. R07 no se declara validado.
ESTADO_NO_VALIDADO = "NO_VALIDADO_REFERENCIA_INDEPENDIENTE_PENDIENTE"

# ---------------------------------------------------------------------------
# Evidencias
# ---------------------------------------------------------------------------

#: Temporalidad de una evidencia respecto de la decisión institucional.
#:
#: ``PREVIA``    disponible antes de construir o publicar la oferta.
#: ``POSTERIOR`` producida después de publicar. No puede usarse como predictor
#:               de una decisión que se toma antes de publicar.
#: ``AUSENTE``   la fuente no informa el dato.
#: ``INFERIDA``  derivada por una regla declarada, no leída de la fuente.
TipoEvidencia = Literal["PREVIA", "POSTERIOR", "AUSENTE", "INFERIDA"]

TIPOS_EVIDENCIA: tuple[str, ...] = ("PREVIA", "POSTERIOR", "AUSENTE", "INFERIDA")

#: Estado epistémico de la evidencia. Seis categorías, ninguna implícita.
#:
#: ``POSITIVA``       respalda el cumplimiento o la coherencia.
#: ``NEGATIVA``       contradice el cumplimiento o la coherencia.
#: ``AUSENTE``        no hay dato. NO es negativa.
#: ``CONTRADICTORIA`` dos fuentes o reglas se oponen.
#: ``INSUFICIENTE``   hay dato, pero no alcanza para decidir.
#: ``POSTERIOR``      evidencia de uso posterior a la publicación.
EstadoEvidencia = Literal[
    "POSITIVA", "NEGATIVA", "AUSENTE", "CONTRADICTORIA", "INSUFICIENTE", "POSTERIOR"
]

ESTADOS_EVIDENCIA: tuple[str, ...] = (
    "POSITIVA",
    "NEGATIVA",
    "AUSENTE",
    "CONTRADICTORIA",
    "INSUFICIENTE",
    "POSTERIOR",
)

#: Constructo al que pertenece una evidencia o característica.
#:
#: ``C1`` cumplimiento normativo · ``C2`` coherencia del contenido ·
#: ``C3`` uso operativo posterior. ``META`` es procedencia o trazabilidad.
Constructo = Literal["C1", "C2", "C3", "META"]

CONSTRUCTOS: tuple[str, ...] = ("C1", "C2", "C3", "META")


@dataclass(frozen=True, slots=True)
class EvidenciaR07:
    """Una evidencia institucional sobre una unidad, con su procedencia.

    Contrato completo exigido por el diseño: identificador, fuente, tipo,
    contenido, procedencia, temporalidad, regla relacionada, estado de
    verificación y carácter epistémico.

    ``usada_por_referencia`` declara si el oráculo consultó esta evidencia. Ese
    registro es lo que permite auditar la independencia de la referencia sin
    inspeccionar el código.
    """

    evidencia_id: str
    nombre: str
    valor: Any
    tipo: TipoEvidencia
    estado: EstadoEvidencia
    procedencia: str
    constructo: Constructo = "META"
    regla_relacionada: str | None = None
    verificada: bool = False
    descripcion: str = ""

    def __post_init__(self) -> None:
        if self.tipo not in TIPOS_EVIDENCIA:
            raise ValueError(
                f"tipo de evidencia inválido {self.tipo!r}; válidos: {TIPOS_EVIDENCIA}"
            )
        if self.estado not in ESTADOS_EVIDENCIA:
            raise ValueError(
                f"estado de evidencia inválido {self.estado!r}; "
                f"válidos: {ESTADOS_EVIDENCIA}"
            )
        if self.constructo not in CONSTRUCTOS:
            raise ValueError(
                f"constructo inválido {self.constructo!r}; válidos: {CONSTRUCTOS}"
            )
        # Coherencia entre temporalidad y estado. Una evidencia POSTERIOR no
        # puede declararse POSITIVA o NEGATIVA sin más: su lectura es de uso.
        if self.tipo == "POSTERIOR" and self.estado not in (
            "POSTERIOR",
            "AUSENTE",
            "INSUFICIENTE",
        ):
            raise ValueError(
                f"Una evidencia POSTERIOR ({self.evidencia_id!r}) no puede "
                f"declararse {self.estado!r}. La evidencia posterior a la "
                "publicación se registra como POSTERIOR, no como juicio de "
                "cumplimiento: no estaba disponible al decidir."
            )

    @property
    def disponible_al_decidir(self) -> bool:
        """¿Pudo esta evidencia consultarse al construir la oferta?

        Una evidencia POSTERIOR no pudo. Una AUSENTE no aporta valor. Este
        predicado es la garantía temporal del núcleo.
        """
        return self.tipo == "PREVIA" and self.estado != "AUSENTE"

    def como_diccionario(self) -> dict[str, Any]:
        return {
            "evidencia_id": self.evidencia_id,
            "nombre": self.nombre,
            "valor": self.valor,
            "tipo": self.tipo,
            "estado": self.estado,
            "constructo": self.constructo,
            "procedencia": self.procedencia,
            "regla_relacionada": self.regla_relacionada,
            "verificada": self.verificada,
            "disponible_al_decidir": self.disponible_al_decidir,
            "descripcion": self.descripcion,
        }


@dataclass(frozen=True, slots=True)
class CaracteristicaDerivada:
    """Característica derivada que puede alimentar al discriminador.

    ``constructo`` es obligatorio: una característica de uso operativo (C3) no
    puede presentarse como medida de calidad institucional (C1/C2).

    ``tipo`` declara la temporalidad de la evidencia de origen. El filtro del
    discriminador comprueba **ambas** condiciones: constructo y tipo. Comprobar
    solo el constructo dejaba pasar evidencia POSTERIOR etiquetada como C2 —el
    hallazgo A-01 de la auditoría adversarial.
    """

    nombre: str
    valor: float
    constructo: Constructo
    origen: str
    varianza_observada: float | None = None
    descripcion: str = ""
    tipo: TipoEvidencia = "PREVIA"

    def __post_init__(self) -> None:
        if self.constructo not in CONSTRUCTOS:
            raise ValueError(f"constructo inválido: {self.constructo!r}")
        if self.tipo not in TIPOS_EVIDENCIA:
            raise ValueError(f"tipo inválido: {self.tipo!r}")

    @property
    def es_posterior(self) -> bool:
        """¿Proviene de evidencia posterior a la publicación?"""
        return self.tipo == "POSTERIOR"

    def como_diccionario(self) -> dict[str, Any]:
        return {
            "nombre": self.nombre,
            "valor": self.valor,
            "constructo": self.constructo,
            "origen": self.origen,
            "tipo": self.tipo,
            "es_posterior": self.es_posterior,
            "varianza_observada": self.varianza_observada,
            "descripcion": self.descripcion,
        }


@dataclass(frozen=True, slots=True)
class ReferenciaR07:
    """Resultado del oráculo independiente sobre una unidad.

    Conserva la etiqueta binaria, la categoría original, la incertidumbre, las
    reglas aplicadas, las evidencias consultadas y la versión de la rúbrica.

    La reducción a binario es una comodidad de evaluación; la categoría original
    nunca se descarta.
    """

    unidad_id: str
    valor_binario: int
    categoria: str
    incertidumbre: float
    reglas_aplicadas: tuple[str, ...]
    evidencias_usadas: tuple[str, ...]
    puntuacion: float
    version_rubrica: str
    justificacion: str = ""
    componentes: dict[str, float] = field(default_factory=dict)
    hash_rubrica: str = ""

    def __post_init__(self) -> None:
        if self.valor_binario not in (0, 1):
            raise ValueError(
                f"valor_binario debe ser 0 o 1; se recibió {self.valor_binario!r}"
            )
        if not 0.0 <= self.incertidumbre <= 1.0:
            raise ValueError(
                f"incertidumbre fuera de [0, 1]: {self.incertidumbre!r}"
            )
        if not 0.0 <= self.puntuacion <= 1.0:
            raise ValueError(f"puntuacion fuera de [0, 1]: {self.puntuacion!r}")

    def como_diccionario(self) -> dict[str, Any]:
        return {
            "unidad_id": self.unidad_id,
            "valor_binario": self.valor_binario,
            "categoria": self.categoria,
            "incertidumbre": round(self.incertidumbre, 6),
            "puntuacion": round(self.puntuacion, 6),
            "reglas_aplicadas": list(self.reglas_aplicadas),
            "evidencias_usadas": list(self.evidencias_usadas),
            "version_rubrica": self.version_rubrica,
            "hash_rubrica": self.hash_rubrica,
            "justificacion": self.justificacion,
            "componentes": {
                k: round(v, 6) for k, v in sorted(self.componentes.items())
            },
            "naturaleza_referencia": NATURALEZA_REFERENCIA_R07,
            "es_referencia_humana_real": False,
        }


def filtrar_evidencias_previas(
    evidencias: Sequence[EvidenciaR07],
) -> tuple[EvidenciaR07, ...]:
    """Conserva solo las evidencias disponibles al decidir.

    Es la función que hace cumplir la temporalidad. Cualquier componente que
    construya características predictivas debe pasar por aquí.
    """
    return tuple(e for e in evidencias if e.disponible_al_decidir)


def resumir_evidencias(
    evidencias: Sequence[EvidenciaR07],
) -> dict[str, Any]:
    """Resume el estado epistémico de un conjunto de evidencias.

    Publica el conteo por estado y, de forma explícita, cuántas evidencias son
    posteriores. Una lectura que ignore ese conteo puede introducir fuga
    temporal sin advertirlo.
    """
    por_estado: dict[str, int] = {e: 0 for e in ESTADOS_EVIDENCIA}
    por_tipo: dict[str, int] = {t: 0 for t in TIPOS_EVIDENCIA}
    por_constructo: dict[str, int] = {c: 0 for c in CONSTRUCTOS}
    for ev in evidencias:
        por_estado[ev.estado] += 1
        por_tipo[ev.tipo] += 1
        por_constructo[ev.constructo] += 1
    return {
        "n_evidencias": len(evidencias),
        "por_estado": por_estado,
        "por_tipo": por_tipo,
        "por_constructo": por_constructo,
        "n_disponibles_al_decidir": sum(
            1 for e in evidencias if e.disponible_al_decidir
        ),
        "n_posteriores": por_tipo["POSTERIOR"],
        "advertencia": (
            "La ausencia de evidencia no equivale a evidencia negativa. "
            "Las evidencias POSTERIORES no pueden usarse como predictores de "
            "una decisión previa a la publicación."
        ),
    }
