"""Contratos de entrada y salida del motor estadístico.

El motor estadístico se comunica con el resto de la plataforma exclusivamente
a través de estos contratos. Sustituir el motor por otro no debe obligar a
modificar la interfaz, la orquestación ni el dominio.

Reglas de diseño que este módulo hace explícitas:

1. La cadena probabilística conserva SEPARADOS ``p_raw``, ``p_bayes``,
   ``p_declarada`` y ``p_corregida``. El motor nunca sustituye un valor por
   otro de forma automática.
2. Toda métrica binaria declara cuántas unidades evaluó, cuántas excluyó y su
   cobertura. Las categorías ``INDETERMINADO`` y ``EVIDENCIA_INSUFICIENTE`` no
   desaparecen en silencio del cálculo.
3. Ninguna estructura de este módulo transporta particiones mezcladas: cada
   resultado declara a qué partición pertenece.
"""

from __future__ import annotations

from dataclasses import dataclass, field, asdict
from typing import Any, Literal, Sequence

# ---------------------------------------------------------------------------
# Tipos base
# ---------------------------------------------------------------------------

Particion = Literal["TRAIN", "VALIDATION", "TEST", "TEST_CIEGO"]

PARTICIONES_VALIDAS: tuple[str, ...] = ("TRAIN", "VALIDATION", "TEST", "TEST_CIEGO")

#: Categorías del resultado de discernimiento. Configurables por experimento,
#: pero estas cinco son la taxonomía inicial del protocolo.
CATEGORIAS_INICIALES: tuple[str, ...] = (
    "INSTITUCIONALIZABLE_EN_ALCANCE_OFERTA",
    "NO_INSTITUCIONALIZABLE_EN_ALCANCE_OFERTA",
    "INDETERMINADO",
    "EVIDENCIA_INSUFICIENTE",
    "INSTITUCIONALIZADO_VERIFICADO",
)

#: Etiqueta reservada para bancos sintéticos. Nunca debe confundirse con la
#: verificación institucional real.
CATEGORIA_SINTETICA: str = "SINTETICO_NO_INSTITUCIONAL"

#: Categorías que no son ni positivas ni negativas y que, por tanto, deben
#: reportarse como excluidas cuando una métrica sea binaria.
CATEGORIAS_NO_BINARIAS: tuple[str, ...] = ("INDETERMINADO", "EVIDENCIA_INSUFICIENTE")


class ErrorDeContrato(ValueError):
    """Se lanza cuando una entrada viola el contrato del motor estadístico."""


# ---------------------------------------------------------------------------
# Cadena probabilística
# ---------------------------------------------------------------------------


@dataclass(frozen=True, slots=True)
class CadenaProbabilistica:
    """Conserva separadas las cuatro probabilidades del protocolo.

    El motor estadístico no debe colapsar estos valores. Cada transformación
    tiene un responsable, un consumo de datos y una finalidad documentada.
    """

    p_raw: float
    p_bayes: float | None = None
    p_declarada: float | None = None
    p_corregida: float | None = None

    def __post_init__(self) -> None:
        for nombre, valor in (
            ("p_raw", self.p_raw),
            ("p_bayes", self.p_bayes),
            ("p_declarada", self.p_declarada),
            ("p_corregida", self.p_corregida),
        ):
            if valor is None:
                continue
            if not 0.0 <= valor <= 1.0:
                raise ErrorDeContrato(
                    f"{nombre} debe estar en [0, 1]; se recibió {valor!r}"
                )

    def como_diccionario(self) -> dict[str, float | None]:
        return asdict(self)


@dataclass(frozen=True, slots=True)
class TrazabilidadTransformacion:
    """Registra para qué se usó una transformación y qué datos consumió.

    Exigido por el protocolo: el mecanismo PAV usado como calibrador de
    decisiones debe distinguirse del procedimiento que construye diagramas de
    confiabilidad CORP.
    """

    nombre: str
    finalidad: Literal["calibracion_decisiones", "diagrama_confiabilidad", "diagnostico"]
    particion_ajuste: Particion | None
    afecta_decisiones: bool
    datos_consumidos: tuple[Particion, ...]
    notas: str = ""

    def __post_init__(self) -> None:
        if self.afecta_decisiones and self.particion_ajuste is None:
            raise ErrorDeContrato(
                "Una transformación que afecta decisiones debe declarar su "
                "partición de ajuste."
            )
        if "TEST" in self.datos_consumidos and self.afecta_decisiones:
            raise ErrorDeContrato(
                "El protocolo prohíbe ajustar una transformación que afecta "
                "decisiones usando TEST. Use TRAIN o VALIDATION."
            )


# ---------------------------------------------------------------------------
# Observaciones y predicciones
# ---------------------------------------------------------------------------


@dataclass(frozen=True, slots=True)
class Observacion:
    """Una unidad de análisis evaluada por un flujo concreto.

    ``categoria_referencia`` es la referencia independiente. Nunca debe ser
    una función de los mismos predictores que usa el agente (control de
    circularidad).
    """

    unidad_id: str
    categoria_referencia: str | None
    probabilidad: float | None
    particion: Particion
    flujo: str = "desconocido"
    grupo: str | None = None
    #: Coste operacional observado, cuando el flujo lo reporta.
    tiempo_segundos: float | None = None
    tokens: int | None = None
    llamadas: int | None = None
    intervencion_humana: bool | None = None

    def __post_init__(self) -> None:
        if self.particion not in PARTICIONES_VALIDAS:
            raise ErrorDeContrato(
                f"partición inválida {self.particion!r}; "
                f"válidas: {PARTICIONES_VALIDAS}"
            )
        if self.probabilidad is not None and not 0.0 <= self.probabilidad <= 1.0:
            raise ErrorDeContrato(
                f"probabilidad fuera de [0, 1]: {self.probabilidad!r} "
                f"(unidad {self.unidad_id!r})"
            )


@dataclass(frozen=True, slots=True)
class Cobertura:
    """Declara explícitamente qué se evaluó y qué se excluyó.

    Requisito del protocolo: cuando una métrica binaria excluye categorías, el
    sistema debe mostrar simultáneamente el tamaño evaluado, el tamaño excluido
    y la cobertura.
    """

    n_total: int
    n_evaluado: int
    n_excluido: int
    excluidas_por_categoria: dict[str, int] = field(default_factory=dict)
    excluidas_por_falta_de_dato: int = 0

    @property
    def cobertura(self) -> float:
        if self.n_total == 0:
            return 0.0
        return self.n_evaluado / self.n_total

    def como_diccionario(self) -> dict[str, Any]:
        return {
            "n_total": self.n_total,
            "n_evaluado": self.n_evaluado,
            "n_excluido": self.n_excluido,
            "cobertura": round(self.cobertura, 6),
            "excluidas_por_categoria": dict(self.excluidas_por_categoria),
            "excluidas_por_falta_de_dato": self.excluidas_por_falta_de_dato,
        }


@dataclass(frozen=True, slots=True)
class ResultadoMetrica:
    """Contenedor uniforme para cualquier métrica calculada.

    ``valor`` puede ser ``None`` cuando la métrica no es calculable; en ese caso
    ``motivo_no_calculable`` debe explicar por qué. El motor nunca devuelve un
    número inventado ni un cero que aparente ser un resultado.
    """

    nombre: str
    valor: float | None
    particion: Particion
    n: int
    cobertura: Cobertura
    intervalo_confianza: tuple[float, float] | None = None
    metodo_ic: str | None = None
    motivo_no_calculable: str | None = None
    metadatos: dict[str, Any] = field(default_factory=dict)

    def como_diccionario(self) -> dict[str, Any]:
        return {
            "nombre": self.nombre,
            "valor": None if self.valor is None else round(self.valor, 6),
            "particion": self.particion,
            "n": self.n,
            "cobertura": self.cobertura.como_diccionario(),
            "intervalo_confianza": (
                None
                if self.intervalo_confianza is None
                else [round(self.intervalo_confianza[0], 6),
                      round(self.intervalo_confianza[1], 6)]
            ),
            "metodo_ic": self.metodo_ic,
            "motivo_no_calculable": self.motivo_no_calculable,
            "metadatos": dict(self.metadatos),
        }


@dataclass(frozen=True, slots=True)
class AlertaDegeneracion:
    """Alerta de resultado sospechosamente perfecto.

    Una alerta NO modifica los datos ni corrige los resultados. Marca el
    resultado, explica la causa posible y exige evaluación adversarial.
    """

    codigo: str
    severidad: Literal["informativa", "advertencia", "critica"]
    mensaje: str
    valor_observado: float | None
    umbral: float | None
    causa_posible: str
    accion_requerida: str

    def como_diccionario(self) -> dict[str, Any]:
        return asdict(self)


def validar_categorias_conocidas(
    categorias: Sequence[str],
    *,
    permitir_sintetica: bool = True,
) -> None:
    """Valida que un banco no mezcle la etiqueta sintética con la real."""
    conocidas = set(CATEGORIAS_INICIALES)
    if permitir_sintetica:
        conocidas.add(CATEGORIA_SINTETICA)
    desconocidas = sorted(set(categorias) - conocidas)
    if desconocidas:
        raise ErrorDeContrato(
            "Categorías no reconocidas por el protocolo inicial: "
            f"{desconocidas}. Configure la taxonomía del experimento antes de "
            "calcular métricas."
        )
