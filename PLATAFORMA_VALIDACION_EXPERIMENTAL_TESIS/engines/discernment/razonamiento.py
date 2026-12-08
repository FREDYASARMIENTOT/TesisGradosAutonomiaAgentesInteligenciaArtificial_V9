"""Motor de razonamiento: argumentos a favor, argumentos en contra y suficiencia.

Este módulo produce la parte explicativa del discernimiento. Dos reglas duras:

1. **Los argumentos en contra se conservan siempre.** El motor no los filtra por
   no favorecer la decisión, ni los resume, ni los degrada a una nota al pie.
   ``SalidaDiscernimiento.argumentos_en_contra`` los transporta íntegros
   (requisito ``algorithm-discernment``, «Argumentos en contra presentes»).

2. **La insuficiencia se declara, no se disimula.** Una unidad con evidencia
   insuficiente obtiene ``EVIDENCIA_INSUFICIENTE`` y **no** se presenta como una
   decisión sustentada. Regla de datos: una ausencia no cuenta como apoyo.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Mapping, Sequence

from .contratos import (
    Argumento,
    Contradiccion,
    ErrorDeDiscernimiento,
    Evidencia,
)

__all__ = [
    "ESCALA_SUFICIENCIA",
    "MotorRazonamiento",
    "NIVELES_SUFICIENCIA",
    "ResultadoRazonamiento",
    "evaluar_suficiencia",
]

#: Escala ordinal de suficiencia. ``EVIDENCIA_INSUFICIENTE`` es un nivel de
#: pleno derecho: no es un estado de error ni un valor por omisión.
ESCALA_SUFICIENCIA: Mapping[str, int] = {
    "EVIDENCIA_INSUFICIENTE": 0,
    "SUFICIENCIA_BAJA": 1,
    "SUFICIENCIA_MEDIA": 2,
    "SUFICIENCIA_ALTA": 3,
}

NIVELES_SUFICIENCIA: tuple[str, ...] = tuple(ESCALA_SUFICIENCIA)


@dataclass(frozen=True, slots=True)
class ResultadoRazonamiento:
    """Interpretación, argumentos y nivel de suficiencia de una unidad.

    ``concluye`` sólo es ``True`` si existe al menos un argumento a favor **y**
    el nivel de suficiencia no es ``EVIDENCIA_INSUFICIENTE`` **y** la naturaleza
    de información insuficiente no fue declarada. Una unidad sin argumentos a
    favor no concluye nada, por muchos argumentos en contra que tenga.
    """

    interpretacion: str
    argumentos_a_favor: tuple[Argumento, ...]
    argumentos_en_contra: tuple[Argumento, ...]
    nivel_suficiencia: str
    concluye: bool
    motivos_suficiencia: tuple[str, ...] = ()
    naturaleza_informacion_insuficiente: bool = False
    contradicciones_consideradas: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        if self.nivel_suficiencia not in ESCALA_SUFICIENCIA:
            raise ErrorDeDiscernimiento(
                f"Nivel de suficiencia desconocido: {self.nivel_suficiencia!r}. "
                f"Válidos: {NIVELES_SUFICIENCIA}."
            )

    @property
    def n_a_favor(self) -> int:
        return len(self.argumentos_a_favor)

    @property
    def n_en_contra(self) -> int:
        return len(self.argumentos_en_contra)

    @property
    def conserva_objeciones(self) -> bool:
        return len(self.argumentos_en_contra) > 0

    def como_diccionario(self) -> dict[str, Any]:
        return {
            "interpretacion": self.interpretacion,
            "argumentos_a_favor": [
                a.como_diccionario() for a in self.argumentos_a_favor
            ],
            "argumentos_en_contra": [
                a.como_diccionario() for a in self.argumentos_en_contra
            ],
            "n_argumentos_a_favor": self.n_a_favor,
            "n_argumentos_en_contra": self.n_en_contra,
            "nivel_suficiencia": self.nivel_suficiencia,
            "concluye": self.concluye,
            "motivos_suficiencia": list(self.motivos_suficiencia),
            "naturaleza_informacion_insuficiente": (
                self.naturaleza_informacion_insuficiente
            ),
            "contradicciones_consideradas": list(self.contradicciones_consideradas),
        }


# ---------------------------------------------------------------------------
# Suficiencia
# ---------------------------------------------------------------------------


def evaluar_suficiencia(
    evidencias: Sequence[Evidencia],
    argumentos_a_favor: Sequence[Argumento],
    argumentos_en_contra: Sequence[Argumento],
    *,
    contradicciones: Sequence[Contradiccion] = (),
    umbral_alta: float = 0.90,
    umbral_media: float = 0.60,
    umbral_baja: float = 0.30,
) -> tuple[str, tuple[str, ...]]:
    """Calcula el nivel de suficiencia y sus motivos.

    La suficiencia se mide sobre el **peso de la evidencia que sostiene** frente
    al peso de la que objeta, y se degrada por cada contradicción abierta. Una
    ausencia no aporta peso: no puede sostener nada.

    Los umbrales por omisión son exigentes a propósito. ``SUFICIENCIA_ALTA``
    requiere una razón de 0,90: con una penalización de 0,25 por contradicción
    abierta, la razón máxima alcanzable con una contradicción sin resolver es
    0,75, que queda **por debajo** de ``umbral_alta``. Así una unidad con una
    contradicción abierta nunca puede declararse plenamente sustentada, que es
    justamente lo que el nivel alto significa.

    Devuelve ``(nivel, motivos)``. Los motivos se devuelven siempre, incluso
    cuando el nivel es alto: un nivel sin motivo no es auditable.
    """
    for nombre, valor in (
        ("umbral_baja", umbral_baja),
        ("umbral_media", umbral_media),
        ("umbral_alta", umbral_alta),
    ):
        if not 0.0 <= valor <= 1.0:
            raise ErrorDeDiscernimiento(
                f"{nombre} debe estar en [0, 1]; se recibió {valor!r}."
            )
    if not (umbral_baja <= umbral_media <= umbral_alta):
        raise ErrorDeDiscernimiento(
            "Los umbrales de suficiencia deben ser monótonos: "
            f"baja={umbral_baja}, media={umbral_media}, alta={umbral_alta}."
        )

    motivos: list[str] = []

    peso_favor = sum(
        a.peso for a in argumentos_a_favor
    )
    peso_contra = sum(a.peso for a in argumentos_en_contra)
    sostiene = [e for e in evidencias if e.sostiene_conclusion]
    ausentes = [e for e in evidencias if e.es_ausencia]
    peso_evidencia = sum(e.peso for e in evidencias if e.categoria in ("FAVORABLE", "NEGATIVA"))

    motivos.append(
        f"Evidencia que sostiene una conclusión: {len(sostiene)} de "
        f"{len(evidencias)}. Ausencias declaradas: {len(ausentes)} (una "
        "ausencia no aporta peso)."
    )

    abiertas = [c for c in contradicciones if not c.resuelta]
    if abiertas:
        motivos.append(
            f"{len(abiertas)} contradicción(es) sin resolver: mientras una "
            "contradicción esté abierta, la unidad no puede declararse "
            "plenamente sustentada."
        )

    if not sostiene:
        motivos.append(
            "Ninguna evidencia sostiene una conclusión: sólo hay ausencias o "
            "ambigüedades. La falta de información no demuestra nada; el "
            "resultado es información insuficiente."
        )
        return "EVIDENCIA_INSUFICIENTE", tuple(motivos)

    if not argumentos_a_favor:
        motivos.append(
            "No se formuló ningún argumento a favor: hay evidencia pero no hay "
            "razonamiento que la conecte con el enunciado."
        )
        return "EVIDENCIA_INSUFICIENTE", tuple(motivos)

    denominador = peso_favor + peso_contra
    if denominador <= 0.0:
        motivos.append("El peso acumulado de los argumentos es nulo.")
        return "EVIDENCIA_INSUFICIENTE", tuple(motivos)

    ratio = peso_favor / denominador
    motivos.append(
        f"Peso a favor {peso_favor:.4f} frente a peso en contra "
        f"{peso_contra:.4f} (razón {ratio:.4f})."
    )

    # La contradicción abierta penaliza la razón: la evidencia está en conflicto.
    penalizacion = min(0.5, 0.25 * len(abiertas))
    if penalizacion:
        ratio_ajustada = max(0.0, ratio - penalizacion)
        motivos.append(
            f"Penalización por contradicciones abiertas: {penalizacion:.4f}; "
            f"razón ajustada {ratio_ajustada:.4f}."
        )
        ratio = ratio_ajustada

    if ratio >= umbral_alta:
        return "SUFICIENCIA_ALTA", tuple(motivos)
    if ratio >= umbral_media:
        return "SUFICIENCIA_MEDIA", tuple(motivos)
    if ratio >= umbral_baja:
        return "SUFICIENCIA_BAJA", tuple(motivos)
    motivos.append(
        "El peso en contra domina al peso a favor: la evidencia no sostiene el "
        "enunciado en el nivel mínimo exigido."
    )
    return "EVIDENCIA_INSUFICIENTE", tuple(motivos)


# ---------------------------------------------------------------------------
# Motor
# ---------------------------------------------------------------------------


class MotorRazonamiento:
    """Construye interpretación, argumentos y nivel de suficiencia."""

    def __init__(
        self,
        *,
        umbral_alta: float = 0.90,
        umbral_media: float = 0.60,
        umbral_baja: float = 0.30,
    ) -> None:
        self.umbral_alta = umbral_alta
        self.umbral_media = umbral_media
        self.umbral_baja = umbral_baja

    # -- argumentos ------------------------------------------------------

    def argumentos_desde_evidencias(
        self,
        evidencias: Sequence[Evidencia],
    ) -> tuple[tuple[Argumento, ...], tuple[Argumento, ...]]:
        """Deriva argumentos de las evidencias, conservando los dos signos.

        Una evidencia ``FAVORABLE`` produce un argumento a favor. Una evidencia
        ``NEGATIVA`` produce un argumento **en contra**: la fuente afirmó algo
        que contradice el enunciado, y esa objeción se conserva.

        Una evidencia ``AUSENTE`` produce un argumento en contra de la
        **conclusión**, nunca del cumplimiento: su texto lo dice explícitamente
        para que nadie lo lea como incumplimiento. Una evidencia ``AMBIGUA``
        produce también un argumento en contra, por indeterminación.
        """
        a_favor: list[Argumento] = []
        en_contra: list[Argumento] = []

        for e in evidencias:
            if e.categoria == "FAVORABLE":
                a_favor.append(
                    Argumento(
                        argumento_id=f"AR-F-{e.evidencia_id}",
                        enunciado=e.enunciado,
                        signo="A_FAVOR",
                        texto=(
                            f"La fuente {e.fuente_id or '<sin fuente declarada>'} "
                            f"informa {e.valor!r}, lo que sostiene el enunciado "
                            f"{e.enunciado!r}."
                        ),
                        evidencia_ids=(e.evidencia_id,),
                        peso=e.peso,
                        origen="evidencia_favorable",
                    )
                )
            elif e.categoria == "NEGATIVA":
                en_contra.append(
                    Argumento(
                        argumento_id=f"AR-C-{e.evidencia_id}",
                        enunciado=e.enunciado,
                        signo="EN_CONTRA",
                        texto=(
                            f"La fuente {e.fuente_id or '<sin fuente declarada>'} "
                            f"informa {e.valor!r}, que contradice el enunciado "
                            f"{e.enunciado!r}."
                        ),
                        evidencia_ids=(e.evidencia_id,),
                        peso=e.peso,
                        origen="evidencia_negativa",
                        motivo="Evidencia negativa: afirmación positiva de la fuente.",
                    )
                )
            elif e.categoria == "AUSENTE":
                en_contra.append(
                    Argumento(
                        argumento_id=f"AR-C-{e.evidencia_id}",
                        enunciado=e.enunciado,
                        signo="EN_CONTRA",
                        texto=(
                            f"No hay información para sostener el enunciado "
                            f"{e.enunciado!r}: {e.motivo_ausencia}"
                        ),
                        evidencia_ids=(e.evidencia_id,),
                        peso=e.peso,
                        origen="evidencia_ausente",
                        motivo=(
                            "Objeción por AUSENCIA de información. Esta objeción "
                            "se opone a declarar el enunciado por demostrado; "
                            "NO constituye prueba de incumplimiento ni de "
                            "falsedad."
                        ),
                    )
                )
            else:  # AMBIGUA
                en_contra.append(
                    Argumento(
                        argumento_id=f"AR-C-{e.evidencia_id}",
                        enunciado=e.enunciado,
                        signo="EN_CONTRA",
                        texto=(
                            f"El valor {e.valor!r} de la fuente "
                            f"{e.fuente_id or '<sin fuente declarada>'} admite "
                            f"más de una lectura y no permite pronunciarse sobre "
                            f"{e.enunciado!r}."
                        ),
                        evidencia_ids=(e.evidencia_id,),
                        peso=e.peso,
                        origen="evidencia_ambigua",
                        motivo="Objeción por indeterminación de la evidencia.",
                    )
                )
        return tuple(a_favor), tuple(en_contra)

    def argumentos_desde_contradicciones(
        self,
        contradicciones: Sequence[Contradiccion],
    ) -> tuple[Argumento, ...]:
        """Cada contradicción abierta produce un argumento en contra.

        Una contradicción **resuelta por decisión humana o institucional** deja
        de producir objeción, pero la contradicción misma permanece registrada
        en la salida: no se borra el conflicto, se documenta su cierre.
        """
        return tuple(
            Argumento(
                argumento_id=f"AR-C-{c.contradiccion_id}",
                enunciado=c.enunciado,
                signo="EN_CONTRA",
                texto=(
                    f"Contradicción abierta sobre {c.enunciado!r}: "
                    f"{c.descripcion}"
                ),
                evidencia_ids=tuple(c.referencias),
                peso=1.0,
                origen="contradiccion",
                motivo=(
                    "Objeción por contradicción no resuelta. El motor no elige "
                    "entre las dos evidencias."
                ),
            )
            for c in contradicciones
            if not c.resuelta
        )

    # -- interpretación --------------------------------------------------

    def interpretar(
        self,
        *,
        unidad_id: str,
        evidencias: Sequence[Evidencia],
        argumentos_a_favor: Sequence[Argumento],
        argumentos_en_contra: Sequence[Argumento],
        contradicciones: Sequence[Contradiccion] = (),
        contexto: Mapping[str, Any] | None = None,
    ) -> ResultadoRazonamiento:
        """Produce la interpretación completa con su nivel de suficiencia."""
        nivel, motivos = evaluar_suficiencia(
            evidencias,
            argumentos_a_favor,
            argumentos_en_contra,
            contradicciones=contradicciones,
            umbral_alta=self.umbral_alta,
            umbral_media=self.umbral_media,
            umbral_baja=self.umbral_baja,
        )

        insuficiente = nivel == "EVIDENCIA_INSUFICIENTE"
        concluye = bool(argumentos_a_favor) and not insuficiente

        n_ausentes = sum(1 for e in evidencias if e.es_ausencia)
        n_negativas = sum(1 for e in evidencias if e.es_negativa)
        n_abiertas = sum(1 for c in contradicciones if not c.resuelta)

        if insuficiente:
            cabecera = (
                f"La unidad {unidad_id!r} NO alcanza nivel de suficiencia: "
                f"{len(evidencias)} evidencia(s), de las cuales {n_ausentes} son "
                "ausencias declaradas y "
                f"{n_negativas} son negativas. La falta de información no "
                "demuestra falsedad ni incumplimiento; el resultado es "
                "información insuficiente y así se declara."
            )
        else:
            cabecera = (
                f"La unidad {unidad_id!r} alcanza nivel {nivel} con "
                f"{len(argumentos_a_favor)} argumento(s) a favor y "
                f"{len(argumentos_en_contra)} en contra."
            )

        if n_abiertas:
            cabecera += (
                f" Se conservan {n_abiertas} contradicción(es) sin resolver: el "
                "motor no elige entre las evidencias enfrentadas."
            )
        if argumentos_en_contra:
            cabecera += (
                f" Se conservan {len(argumentos_en_contra)} argumento(s) en "
                "contra en la salida, sin omitirlos por no favorecer la "
                "decisión."
            )
        if contexto:
            declarados = ", ".join(sorted(contexto))
            cabecera += f" Contexto considerado: {declarados}."

        return ResultadoRazonamiento(
            interpretacion=cabecera,
            argumentos_a_favor=tuple(argumentos_a_favor),
            argumentos_en_contra=tuple(argumentos_en_contra),
            nivel_suficiencia=nivel,
            concluye=concluye,
            motivos_suficiencia=motivos,
            naturaleza_informacion_insuficiente=insuficiente,
            contradicciones_consideradas=tuple(
                c.contradiccion_id for c in contradicciones
            ),
        )

    def razonar(
        self,
        *,
        unidad_id: str,
        evidencias: Sequence[Evidencia],
        contradicciones: Sequence[Contradiccion] = (),
        argumentos_adicionales_a_favor: Sequence[Argumento] = (),
        argumentos_adicionales_en_contra: Sequence[Argumento] = (),
        contexto: Mapping[str, Any] | None = None,
    ) -> ResultadoRazonamiento:
        """Razonamiento completo: deriva argumentos, añade los propios y resume.

        Los argumentos adicionales se **suman** a los derivados; nunca los
        sustituyen. Un llamador que aporte su propia objeción no pierde las que
        el motor ya había encontrado.
        """
        a_favor_ev, en_contra_ev = self.argumentos_desde_evidencias(evidencias)
        en_contra_cd = self.argumentos_desde_contradicciones(contradicciones)

        a_favor = tuple(a_favor_ev) + tuple(argumentos_adicionales_a_favor)
        en_contra = (
            tuple(en_contra_ev)
            + tuple(en_contra_cd)
            + tuple(argumentos_adicionales_en_contra)
        )

        return self.interpretar(
            unidad_id=unidad_id,
            evidencias=evidencias,
            argumentos_a_favor=a_favor,
            argumentos_en_contra=en_contra,
            contradicciones=contradicciones,
            contexto=contexto,
        )
