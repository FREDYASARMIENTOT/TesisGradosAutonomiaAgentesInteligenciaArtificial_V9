"""Contratos del ejecutor de flujos.

Este módulo vive en ``engines`` y **no importa de** ``domain`` ni de ``app``
(regla de dependencia RNF-006). Declara aquí las formas que el ejecutor consume
y produce, de modo que el motor de orquestación pueda sustituirse sin tocar las
reglas del protocolo, y viceversa.

La capa de dominio adapta sus propias estructuras a estos contratos. Esa
adaptación es explícita y vive en un solo punto.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass(frozen=True, slots=True)
class ResultadoFaseMotor:
    """Resultado de una fase ejecutada por un agente.

    Contrato del motor. El dominio tiene su propia representación y la traduce;
    ninguno de los dos depende del otro.
    """

    fase_id: str
    agente_id: str
    senal: float | None
    categoria_sugerida: str | None = None
    justificacion: str = ""
    herramientas_usadas: tuple[str, ...] = ()
    error: str | None = None
    tiempo_segundos: float = 0.0
    tokens: int = 0

    def como_diccionario(self) -> dict[str, Any]:
        return {
            "fase_id": self.fase_id,
            "agente_id": self.agente_id,
            "senal": self.senal,
            "categoria_sugerida": self.categoria_sugerida,
            "justificacion": self.justificacion,
            "herramientas_usadas": list(self.herramientas_usadas),
            "error": self.error,
            "tiempo_segundos": self.tiempo_segundos,
            "tokens": self.tokens,
        }


#: Campos que un agente evaluador NUNCA debe recibir como entrada (RF-076).
#:
#: Se declara en el motor y no en el dominio a propósito: la prohibición es una
#: propiedad de la ejecución, no una convención de la interfaz. Si la referencia
#: entra al agente, la predicción es circular y el experimento no mide
#: discernimiento (precedente: ``ADV-R03-04``).
CAMPOS_PROHIBIDOS_ENTRADA: tuple[str, ...] = (
    "categoria_referencia",
    "voto_a",
    "voto_b",
    "voto_c",
    "adjudicacion",
    "verdad_referencia",
)


def verificar_entrada_limpia(datos: dict[str, Any]) -> dict[str, Any]:
    """Comprueba que la entrada no filtre la referencia al agente (RF-076)."""
    filtrados = sorted(set(datos) & set(CAMPOS_PROHIBIDOS_ENTRADA))
    return {
        "limpio": not filtrados,
        "campos_filtrados": filtrados,
        "veredicto": "PASA" if not filtrados else "NO_CUMPLE",
        "motivo": (
            None if not filtrados
            else (
                f"La entrada del agente contiene campos prohibidos: {filtrados}. "
                "Esto produciría circularidad: el agente reproduciría la "
                "referencia sin discernir."
            )
        ),
    }


@dataclass
class PerfilModalidad:
    """Perfil de ejecución de una modalidad experimental."""

    modalidad: str
    fases: tuple[str, ...]
    capacidad: float
    ruido: float
    usar_bayes: bool
    descripcion: str

    def como_diccionario(self) -> dict[str, Any]:
        return {
            "modalidad": self.modalidad,
            "fases": list(self.fases),
            "capacidad": self.capacidad,
            "ruido": self.ruido,
            "usar_bayes": self.usar_bayes,
            "descripcion": self.descripcion,
        }
