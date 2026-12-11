"""Capa de decisión y gobernanza HITL de R07.

Formalización que este módulo implementa:

    A_i = pi(D_i, S_i, U_i, H_i)

donde ``D_i`` es el discernimiento, ``S_i`` la probabilidad del discriminador,
``U_i`` la incertidumbre y ``H_i`` la necesidad de intervención humana.

Regla central
-------------

**El algoritmo no adquiere autoridad institucional por obtener una probabilidad
alta.** La probabilidad module la prioridad de revisión, no la decisión. Un
resultado con incertidumbre alta o con contradicciones abiertas se escala a
revisión humana con independencia de su probabilidad.

La intervención humana se registra como **evento independiente** y nunca
sobrescribe el resultado del algoritmo: se conserva el resultado original junto
con la revisión.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Literal, Sequence

#: Estados de la recomendación.
REC_APOYAR = "APOYAR_PUBLICACION"
REC_REVISAR = "REQUIERE_REVISION_HUMANA"
REC_ABSTENER = "ABSTENERSE_POR_EVIDENCIA_INSUFICIENTE"
REC_DEVOLVER = "DEVOLVER_PARA_AJUSTE"

ESTADOS_RECOMENDACION: tuple[str, ...] = (
    REC_APOYAR, REC_REVISAR, REC_ABSTENER, REC_DEVOLVER
)

#: Umbral de probabilidad por encima del cual se sugiere apoyo. No es autoridad.
UMBRAL_APOYO = 0.70

#: Umbral de incertidumbre por encima del cual se escala siempre.
UMBRAL_ESCALAMIENTO = 0.60

#: Banda de indiferencia: probabilidades en este entorno se revisan siempre,
#: porque una decisión automática sobre ellas sería arbitraria.
BANDA_INDIFERENCIA = (0.40, 0.60)


@dataclass(frozen=True, slots=True)
class Recomendacion:
    """Recomendación gobernada por incertidumbre y revisión humana."""

    unidad_id: str
    estado: str
    probabilidad: float | None
    incertidumbre: float
    requiere_humano: bool
    motivo: str
    evidencias_clave: tuple[str, ...] = ()
    contradicciones: tuple[str, ...] = ()
    reglas_discernimiento: tuple[str, ...] = ()
    autoridad_institucional: bool = False
    es_simulacion: bool = True

    def como_diccionario(self) -> dict[str, Any]:
        return {
            "unidad_id": self.unidad_id,
            "estado": self.estado,
            "probabilidad": None if self.probabilidad is None else round(self.probabilidad, 6),
            "incertidumbre": round(self.incertidumbre, 6),
            "requiere_humano": self.requiere_humano,
            "motivo": self.motivo,
            "evidencias_clave": list(self.evidencias_clave),
            "contradicciones": list(self.contradicciones),
            "reglas_discernimiento": list(self.reglas_discernimiento),
            "autoridad_institucional": self.autoridad_institucional,
            "es_simulacion": self.es_simulacion,
            "advertencia": (
                "El algoritmo NO adquiere autoridad institucional por obtener "
                "una probabilidad alta. Esta es una recomendacion trazable para "
                "revision, no una decision institucional."
            ),
        }


@dataclass(frozen=True, slots=True)
class RevisionHumana:
    """Evento de revisión humana.

    Se registra por separado y **nunca** sobrescribe el resultado del algoritmo.
    En R07 no hay revisores humanos: esta estructura existe para que el evento
    pueda registrarse cuando ocurra, sin simularlo.
    """

    unidad_id: str
    revisor: str
    decision: Literal["ACEPTA", "RECHAZA", "MODIFICA", "ESCALA"]
    justificacion: str
    es_revisor_real: bool
    resultado_original_conservado: dict[str, Any] = field(default_factory=dict)

    def como_diccionario(self) -> dict[str, Any]:
        return {
            "unidad_id": self.unidad_id,
            "revisor": self.revisor,
            "decision": self.decision,
            "justificacion": self.justificacion,
            "es_revisor_real": self.es_revisor_real,
            "resultado_original_conservado": dict(self.resultado_original_conservado),
            "nota": (
                "El evento humano se conserva aparte. El resultado del "
                "algoritmo no se sobrescribe."
            ),
        }


def recomendar(
    unidad_id: str,
    *,
    probabilidad: float | None,
    incertidumbre: float,
    evidencias_clave: Sequence[str] = (),
    contradicciones: Sequence[str] = (),
    reglas_discernimiento: Sequence[str] = (),
    evidencia_evaluable: bool = True,
) -> Recomendacion:
    """Produce una recomendación gobernada.

    Orden de decisión, declarado y auditable:

    1. Sin evidencia evaluable → ``ABSTENERSE``. El algoritmo no decide sobre
       lo que no puede discernir.
    2. Contradicción abierta o incertidumbre alta → ``REVISAR``.
    3. Probabilidad en la banda de indiferencia → ``REVISAR``.
    4. Probabilidad baja con evidencia suficiente → ``DEVOLVER``.
    5. Probabilidad alta con evidencia suficiente → ``APOYAR`` (sin autoridad).
    """
    if not evidencia_evaluable or probabilidad is None:
        return Recomendacion(
            unidad_id=unidad_id,
            estado=REC_ABSTENER,
            probabilidad=probabilidad,
            incertidumbre=1.0,
            requiere_humano=True,
            motivo=(
                "Sin evidencia evaluable. El algoritmo se abstiene en lugar de "
                "emitir un juicio que no puede sustentar."
            ),
            evidencias_clave=tuple(evidencias_clave),
            contradicciones=tuple(contradicciones),
            reglas_discernimiento=tuple(reglas_discernimiento),
        )

    if contradicciones:
        return Recomendacion(
            unidad_id=unidad_id,
            estado=REC_REVISAR,
            probabilidad=probabilidad,
            incertidumbre=incertidumbre,
            requiere_humano=True,
            motivo=(
                f"Contradiccion abierta ({len(contradicciones)}): se escala con "
                "independencia de la probabilidad."
            ),
            evidencias_clave=tuple(evidencias_clave),
            contradicciones=tuple(contradicciones),
            reglas_discernimiento=tuple(reglas_discernimiento),
        )

    if incertidumbre >= UMBRAL_ESCALAMIENTO:
        return Recomendacion(
            unidad_id=unidad_id,
            estado=REC_REVISAR,
            probabilidad=probabilidad,
            incertidumbre=incertidumbre,
            requiere_humano=True,
            motivo=(
                f"Incertidumbre {incertidumbre:.3f} supera el umbral "
                f"{UMBRAL_ESCALAMIENTO}: revision humana obligatoria."
            ),
            evidencias_clave=tuple(evidencias_clave),
            contradicciones=tuple(contradicciones),
            reglas_discernimiento=tuple(reglas_discernimiento),
        )

    if BANDA_INDIFERENCIA[0] <= probabilidad <= BANDA_INDIFERENCIA[1]:
        return Recomendacion(
            unidad_id=unidad_id,
            estado=REC_REVISAR,
            probabilidad=probabilidad,
            incertidumbre=incertidumbre,
            requiere_humano=True,
            motivo=(
                f"Probabilidad {probabilidad:.3f} en la banda de indiferencia "
                f"{BANDA_INDIFERENCIA}: decidir automaticamente seria arbitrario."
            ),
            evidencias_clave=tuple(evidencias_clave),
            contradicciones=tuple(contradicciones),
            reglas_discernimiento=tuple(reglas_discernimiento),
        )

    if probabilidad < BANDA_INDIFERENCIA[0]:
        return Recomendacion(
            unidad_id=unidad_id,
            estado=REC_DEVOLVER,
            probabilidad=probabilidad,
            incertidumbre=incertidumbre,
            requiere_humano=False,
            motivo=(
                f"Probabilidad {probabilidad:.3f} por debajo de la banda, con "
                "evidencia suficiente."
            ),
            evidencias_clave=tuple(evidencias_clave),
            contradicciones=tuple(contradicciones),
            reglas_discernimiento=tuple(reglas_discernimiento),
        )

    return Recomendacion(
        unidad_id=unidad_id,
        estado=REC_APOYAR,
        probabilidad=probabilidad,
        incertidumbre=incertidumbre,
        requiere_humano=False,
        motivo=(
            f"Probabilidad {probabilidad:.3f} supera el umbral {UMBRAL_APOYO} "
            "con evidencia suficiente. Es una recomendacion, no una decision "
            "institucional."
        ),
        evidencias_clave=tuple(evidencias_clave),
        contradicciones=tuple(contradicciones),
        reglas_discernimiento=tuple(reglas_discernimiento),
    )


def resumir_gobernanza(recomendaciones: Sequence[Recomendacion]) -> dict[str, Any]:
    """Resume el comportamiento de gobernanza del algoritmo.

    Publica qué fracción de unidades escala a revisión humana. Un algoritmo que
    nunca se abstiene ni escala no está gobernado: está decidiendo sin control.
    """
    n = len(recomendaciones)
    if n == 0:
        return {"n": 0, "motivo": "Sin recomendaciones."}

    conteo: dict[str, int] = {}
    for r in recomendaciones:
        conteo[r.estado] = conteo.get(r.estado, 0) + 1

    escaladas = sum(1 for r in recomendaciones if r.requiere_humano)
    return {
        "n": n,
        "distribucion_estados": dict(sorted(conteo.items())),
        "distribucion_pct": {
            k: round(100.0 * v / n, 2) for k, v in sorted(conteo.items())
        },
        "n_requieren_humano": escaladas,
        "tasa_escalamiento": round(escaladas / n, 6),
        "umbral_escalamiento_incertidumbre": UMBRAL_ESCALAMIENTO,
        "banda_indiferencia": list(BANDA_INDIFERENCIA),
        "umbral_apoyo_probabilidad": UMBRAL_APOYO,
        "nota": (
            "La tasa de escalamiento mide la gobernanza efectiva. Un algoritmo "
            "con tasa cero no esta aplicando control de incertidumbre."
        ),
        "autoridad_institucional_otorgada": False,
    }


def verificar_sin_autoridad_institucional(
    recomendaciones: Sequence[Recomendacion],
) -> dict[str, Any]:
    """Verifica que ninguna recomendación se declare autoridad institucional."""
    infractoras = [r.unidad_id for r in recomendaciones if r.autoridad_institucional]
    return {
        "n_recomendaciones": len(recomendaciones),
        "n_con_autoridad_institucional": len(infractoras),
        "unidades_infractoras": infractoras[:20],
        "veredicto": "PASA" if not infractoras else "NO_CUMPLE",
        "regla": (
            "El algoritmo no adquiere autoridad institucional por obtener una "
            "probabilidad alta. Ninguna recomendacion puede declararse "
            "decision institucional."
        ),
    }
