"""Motor de evidencias: extracción con procedencia y clasificación tipada.

Este módulo implementa el requisito central del encargo:

    El sistema SHALL diferenciar la ausencia de información de la evidencia
    negativa, y MUST NOT considerar que la falta de información demuestra
    falsedad o incumplimiento.

La distinción se hace cumplir en tres puntos, no en uno:

1. **En el contrato.** ``Evidencia`` exige ``motivo_ausencia`` cuando la
   categoría es ``AUSENTE`` y exige ``valor`` cuando es ``NEGATIVA``. Una
   categoría mal puesta no se puede ni construir.
2. **En la extracción.** :func:`extraer_evidencias` compara la presencia del
   campo y, sólo si está presente, su valor contra el esperado.
3. **En los agregados.** :func:`resumir_evidencias` cuenta ausencias y
   negativas por separado y expone ``concluye_incumplimiento``, que es ``False``
   mientras la única razón sea una ausencia.

Independencia del dominio: aquí no se nombra ninguna entidad del caso
académico. Lo que significa un campo, qué valor se espera y qué se considera
contradictorio lo declara el **enunciado** que llega desde el perfil.
"""

from __future__ import annotations

import hashlib
from dataclasses import dataclass
from typing import Any, Iterable, Mapping, Sequence

from .contratos import (
    CategoriaEvidencia,
    ContenidoGenerico,
    ErrorDeDiscernimiento,
    Evidencia,
    UnidadAnalisis,
    resumen_ausencias,
)

__all__ = [
    "Enunciado",
    "MotorEvidencias",
    "comparar_valores",
    "extraer_evidencias",
    "resumir_evidencias",
]


# ---------------------------------------------------------------------------
# Enunciado: qué se afirma y con qué se contrasta
# ---------------------------------------------------------------------------


@dataclass(frozen=True, slots=True)
class Enunciado:
    """Enunciado verificable declarado por el perfil del dominio.

    Es la pieza que mantiene el núcleo genérico: el núcleo no sabe qué significa
    ``campo`` ni ``valor_esperado``; sólo sabe comparar y clasificar.

    ``obligatorio`` no cambia la clasificación —una ausencia sigue siendo una
    ausencia— pero sí el rótulo del hallazgo: un campo obligatorio que la fuente
    no informa es una **carencia de información**, nunca un incumplimiento.
    """

    enunciado_id: str
    descripcion: str
    campo: str
    valor_esperado: Any = None
    operador: str = "igual"
    obligatorio: bool = False
    tipo_evidencia: str | None = None
    peso: float = 1.0

    def __post_init__(self) -> None:
        if not self.enunciado_id:
            raise ErrorDeDiscernimiento("Enunciado exige enunciado_id")
        if not self.campo:
            raise ErrorDeDiscernimiento(
                f"El enunciado {self.enunciado_id!r} no declara el campo que "
                "verifica: sin campo no hay nada que contrastar."
            )
        if self.operador not in _OPERADORES:
            raise ErrorDeDiscernimiento(
                f"Operador desconocido en el enunciado {self.enunciado_id!r}: "
                f"{self.operador!r}. Válidos: {sorted(_OPERADORES)}."
            )
        if not 0.0 <= self.peso <= 1.0:
            raise ErrorDeDiscernimiento(
                f"El peso del enunciado {self.enunciado_id!r} debe estar en [0, 1]."
            )

    def como_diccionario(self) -> dict[str, Any]:
        return {
            "enunciado_id": self.enunciado_id,
            "descripcion": self.descripcion,
            "campo": self.campo,
            "valor_esperado": self.valor_esperado,
            "operador": self.operador,
            "obligatorio": self.obligatorio,
            "tipo_evidencia": self.tipo_evidencia,
            "peso": self.peso,
        }


#: Operadores declarativos admitidos. Prohibido ``eval``/``exec``: la condición
#: se declara como (campo, operador, valor) y se interpreta aquí.
_OPERADORES: frozenset[str] = frozenset(
    {
        "igual",
        "distinto",
        "en",
        "no_en",
        "mayor",
        "mayor_o_igual",
        "menor",
        "menor_o_igual",
        "presente",
        "ausente",
        "contiene",
        "vacio",
    }
)


def comparar_valores(observado: Any, operador: str, esperado: Any) -> bool | None:
    """Compara un valor observado contra el esperado.

    Devuelve ``None`` cuando la comparación **no puede establecerse** (tipos no
    comparables, por ejemplo). No devuelve ``False`` en ese caso: un ``False``
    significaría «la fuente contradice el enunciado», que es una afirmación
    distinta y más fuerte que «no se pudo comparar».
    """
    if operador not in _OPERADORES:
        raise ErrorDeDiscernimiento(f"Operador desconocido: {operador!r}")
    try:
        if operador == "igual":
            return observado == esperado
        if operador == "distinto":
            return observado != esperado
        if operador == "en":
            return observado in esperado
        if operador == "no_en":
            return observado not in esperado
        if operador == "mayor":
            return observado > esperado
        if operador == "mayor_o_igual":
            return observado >= esperado
        if operador == "menor":
            return observado < esperado
        if operador == "menor_o_igual":
            return observado <= esperado
        if operador == "presente":
            return observado is not None
        if operador == "ausente":
            return observado is None
        if operador == "contiene":
            return esperado in observado
        if operador == "vacio":
            return not observado
    except TypeError:
        # Tipos no comparables: la comparación no se establece. Se declara
        # como indeterminada, nunca como contradicción.
        return None
    return None


# ---------------------------------------------------------------------------
# Extracción
# ---------------------------------------------------------------------------


def _hash_enunciado(enunciado: Enunciado) -> str:
    material = "|".join(
        (
            enunciado.enunciado_id,
            enunciado.campo,
            enunciado.operador,
            repr(enunciado.valor_esperado),
        )
    )
    return hashlib.sha256(material.encode("utf-8")).hexdigest()[:16]


def clasificar_campo(
    contenido: ContenidoGenerico,
    enunciado: Enunciado,
) -> tuple[CategoriaEvidencia, Any, str | None]:
    """Clasifica un campo de un contenido respecto de un enunciado.

    Devuelve ``(categoria, valor, motivo)``.

    La lógica es deliberadamente explícita sobre el orden de las comprobaciones,
    porque invertirlo reintroduce el defecto prohibido:

    1. Si la fuente **no informa** el campo -> ``AUSENTE`` con motivo. Se
       devuelve aquí, antes de comparar nada. Una ausencia **nunca** se evalúa
       contra el valor esperado: hacerlo la convertiría en incumplimiento.
    2. Si la comparación **no se puede establecer** -> ``AMBIGUA`` con motivo.
    3. Si el valor **coincide** con lo esperado -> ``FAVORABLE``.
    4. Si el valor **difiere** y la diferencia es una afirmación positiva de la
       fuente -> ``NEGATIVA``.
    """
    if not contenido.tiene_campo(enunciado.campo):
        presente = enunciado.campo in contenido.campos
        if presente:
            motivo = (
                f"La fuente informa el campo {enunciado.campo!r} con valor nulo. "
                "Un valor nulo no es una afirmación de incumplimiento: es "
                "información ausente y así se declara."
            )
        else:
            motivo = (
                f"La fuente no informa el campo {enunciado.campo!r}. La falta "
                "de información NO demuestra falsedad ni incumplimiento; se "
                "declara como evidencia ausente."
            )
        return "AUSENTE", None, motivo

    observado = contenido.campo(enunciado.campo)
    veredicto = comparar_valores(observado, enunciado.operador, enunciado.valor_esperado)
    if veredicto is None:
        return (
            "AMBIGUA",
            observado,
            f"El valor {observado!r} del campo {enunciado.campo!r} no puede "
            f"compararse con {enunciado.valor_esperado!r} mediante el operador "
            f"{enunciado.operador!r}. La comparación queda indeterminada.",
        )
    if veredicto:
        return "FAVORABLE", observado, None
    return (
        "NEGATIVA",
        observado,
        f"La fuente informa {observado!r} en el campo {enunciado.campo!r}, lo "
        f"que contradice el enunciado ({enunciado.operador} "
        f"{enunciado.valor_esperado!r}). Es una afirmación positiva de la fuente.",
    )


def extraer_evidencias(
    unidad: UnidadAnalisis,
    enunciados: Sequence[Enunciado],
    *,
    contenidos: Sequence[ContenidoGenerico] | None = None,
) -> tuple[Evidencia, ...]:
    """Extrae una evidencia por cada (contenido, enunciado) evaluable.

    Cuando varios contenidos declaran el mismo enunciado se producen varias
    evidencias, cada una con su procedencia: es precisamente lo que después
    permite contrastarlas y detectar contradicciones sin perder de vista de
    dónde viene cada afirmación.

    Una unidad **sin contenidos** produce evidencias ``AUSENTE`` para cada
    enunciado, con el motivo declarado. No produce cero evidencias: el silencio
    de la fuente es un hecho que debe quedar registrado como ausencia.
    """
    fuentes = tuple(contenidos) if contenidos is not None else unidad.contenidos
    evidencias: list[Evidencia] = []

    if not fuentes:
        for enunciado in enunciados:
            evidencias.append(
                Evidencia(
                    evidencia_id=f"EV-{unidad.unidad_id}-{enunciado.enunciado_id}-SINCONTENIDO",
                    unidad_id=unidad.unidad_id,
                    enunciado=enunciado.descripcion,
                    categoria="AUSENTE",
                    valor=None,
                    valor_esperado=enunciado.valor_esperado,
                    fuente_id=None,
                    contenido_id=None,
                    tipo_evidencia=enunciado.tipo_evidencia,
                    motivo_ausencia=(
                        "La unidad no tiene contenido asociado: no se recuperó "
                        "ningún documento para evaluar este enunciado. La "
                        "ausencia se declara y NO se interpreta como "
                        "incumplimiento."
                    ),
                    peso=enunciado.peso,
                    metadatos={"enunciado_id": enunciado.enunciado_id},
                )
            )
        return tuple(evidencias)

    for contenido in fuentes:
        for enunciado in enunciados:
            categoria, valor, motivo = clasificar_campo(contenido, enunciado)
            evidencia = Evidencia(
                evidencia_id=(
                    f"EV-{unidad.unidad_id}-{contenido.contenido_id}-"
                    f"{enunciado.enunciado_id}"
                ),
                unidad_id=unidad.unidad_id,
                enunciado=enunciado.descripcion,
                categoria=categoria,
                valor=valor,
                valor_esperado=enunciado.valor_esperado,
                fuente_id=contenido.fuente_id,
                contenido_id=contenido.contenido_id,
                localizador=contenido.localizador,
                tipo_evidencia=enunciado.tipo_evidencia,
                motivo_ausencia=motivo if categoria == "AUSENTE" else None,
                peso=enunciado.peso,
                metadatos={
                    "enunciado_id": enunciado.enunciado_id,
                    "campo": enunciado.campo,
                    "operador": enunciado.operador,
                    "hash_enunciado": _hash_enunciado(enunciado),
                },
            )
            evidencias.append(evidencia)
    return tuple(evidencias)


# ---------------------------------------------------------------------------
# Agregados
# ---------------------------------------------------------------------------


def resumir_evidencias(evidencias: Sequence[Evidencia]) -> dict[str, Any]:
    """Resume un conjunto de evidencias separando ausencia de contradicción.

    ``concluye_incumplimiento`` es la salvaguarda explícita del encargo: sólo es
    ``True`` cuando existe al menos una evidencia **NEGATIVA**, es decir una
    afirmación positiva de la fuente que contradice el enunciado. Las ausencias
    **nunca** lo activan, por muchas que haya y por muy obligatorio que fuera el
    campo.

    ``concluye_incumplimiento`` es ``None`` —no ``False``— cuando no hay
    ninguna evidencia capaz de sostener una conclusión: declarar ``False``
    afirmaría que se comprobó el cumplimiento, y no se comprobó nada.
    """
    por_categoria: dict[str, int] = {c: 0 for c in ("FAVORABLE", "NEGATIVA", "AUSENTE", "AMBIGUA")}
    for e in evidencias:
        por_categoria[e.categoria] = por_categoria.get(e.categoria, 0) + 1

    negativas = [e.evidencia_id for e in evidencias if e.es_negativa]
    ausentes = [e.evidencia_id for e in evidencias if e.es_ausencia]
    favorables = [e.evidencia_id for e in evidencias if e.categoria == "FAVORABLE"]
    ambiguas = [e.evidencia_id for e in evidencias if e.categoria == "AMBIGUA"]
    sostienen = [e.evidencia_id for e in evidencias if e.sostiene_conclusion]

    if negativas:
        concluye: bool | None = True
        motivo = (
            f"{len(negativas)} evidencia(s) negativa(s): la fuente afirma algo "
            "que contradice el enunciado. Esto sí sostiene una conclusión de "
            "incumplimiento."
        )
    elif sostienen:
        concluye = False
        motivo = (
            "Hay evidencia que sostiene una conclusión y ninguna la contradice. "
            "No se observó contradicción en las fuentes consultadas."
        )
    else:
        concluye = None
        motivo = (
            "No hay ninguna evidencia que pueda sostener una conclusión: sólo "
            "ausencias. La falta de información NO demuestra falsedad ni "
            "incumplimiento; el resultado es información insuficiente, no "
            "cumplimiento verificado ni incumplimiento."
        )

    return {
        "n_evidencias": len(evidencias),
        "por_categoria": por_categoria,
        "evidencias_favorables": favorables,
        "evidencias_negativas": negativas,
        "evidencias_ausentes": ausentes,
        "evidencias_ambiguas": ambiguas,
        "n_ausencias": len(ausentes),
        "n_negativas": len(negativas),
        "concluye_incumplimiento": concluye,
        "motivo": motivo,
        "advertencia": (
            "Una ausencia NO es una evidencia negativa. Confundirlas produce "
            "el defecto prohibido: tratar la falta de información como prueba "
            "de falsedad o de incumplimiento."
        ),
    }


# ---------------------------------------------------------------------------
# Motor
# ---------------------------------------------------------------------------


class MotorEvidencias:
    """Motor de evidencias con extracción, procedencia y clasificación tipada.

    Agrupa la extracción y la consulta para que el resto del núcleo no tenga que
    repetir la disciplina de categorías. No mantiene estado mutante compartido:
    cada llamada recibe lo que necesita.
    """

    def __init__(self, enunciados: Sequence[Enunciado] = ()) -> None:
        self.enunciados: tuple[Enunciado, ...] = tuple(enunciados)

    def con_enunciados(self, enunciados: Sequence[Enunciado]) -> "MotorEvidencias":
        """Devuelve un motor nuevo con los enunciados indicados.

        Devuelve una instancia nueva en lugar de mutar: dos unidades evaluadas
        con enunciados distintos no deben compartir configuración por accidente.
        """
        return MotorEvidencias(enunciados)

    def extraer(
        self,
        unidad: UnidadAnalisis,
        enunciados: Sequence[Enunciado] | None = None,
    ) -> tuple[Evidencia, ...]:
        """Extrae las evidencias de la unidad."""
        usados = tuple(enunciados) if enunciados is not None else self.enunciados
        if not usados:
            raise ErrorDeDiscernimiento(
                "El motor de evidencias no tiene enunciados que evaluar. "
                "Declare al menos un enunciado: sin enunciado no hay nada que "
                "verificar y una lista vacía de evidencias se confundiría con "
                "«todo correcto»."
            )
        return extraer_evidencias(unidad, usados)

    @staticmethod
    def separar_ausencias_y_negativas(
        evidencias: Sequence[Evidencia],
    ) -> dict[str, tuple[str, ...]]:
        """Separa las referencias de evidencias ausentes y negativas.

        Es la consulta que usa la capa de presentación para no mostrar las dos
        cosas bajo el mismo rótulo.
        """
        return {
            "ausentes": tuple(e.evidencia_id for e in evidencias if e.es_ausencia),
            "negativas": tuple(e.evidencia_id for e in evidencias if e.es_negativa),
            "favorables": tuple(
                e.evidencia_id for e in evidencias if e.categoria == "FAVORABLE"
            ),
            "ambiguas": tuple(
                e.evidencia_id for e in evidencias if e.categoria == "AMBIGUA"
            ),
        }

    @staticmethod
    def sin_procedencia(evidencias: Iterable[Evidencia]) -> tuple[str, ...]:
        """Referencias de evidencias cuya procedencia está incompleta."""
        return tuple(e.evidencia_id for e in evidencias if not e.procedencia_completa)

    @staticmethod
    def ausencias_declaradas(evidencias: Sequence[Evidencia]) -> dict[str, Any]:
        """Resume las ausencias con su motivo, sin rellenar ningún valor."""
        motivos = {
            e.evidencia_id: e.motivo_ausencia
            for e in evidencias
            if e.es_ausencia
        }
        resumen = resumen_ausencias(
            {e.evidencia_id: e.motivo_ausencia for e in evidencias if e.es_ausencia}
        )
        return {
            "n_ausencias": len(motivos),
            "motivos": motivos,
            "detalle": resumen,
        }
