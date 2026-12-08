"""Motor de contraste de evidencias y motor de contradicciones.

Dos responsabilidades separadas, en el mismo módulo porque comparten la
comparación de valores:

* **Contraste**: confronta pares de evidencias sobre el mismo enunciado y dice
  si concuerdan, discrepan o no pueden compararse.
* **Contradicciones**: convierte las discrepancias en objetos
  ``Contradiccion`` que conservan **ambas evidencias con sus referencias**.

Regla dura que este módulo hace cumplir (spec ``algorithm-discernment``,
«Contradicción detectada entre evidencias»): una contradicción **no se resuelve
por elección arbitraria de una de las dos evidencias**. Por eso el módulo no
ofrece ninguna función que devuelva «la evidencia correcta» ni que descarte una
de las dos. Sólo la decisión humana o la decisión institucional verificada
—registradas como tales en ``decision.py``— pueden cerrar una contradicción.

Una **ausencia no contradice a nada**. Si la fuente A no informa un campo y la
fuente B lo informa, no hay contradicción: hay información parcial. Tratar esa
situación como contradicción —o como incumplimiento— es exactamente el defecto
que el encargo prohíbe.
"""

from __future__ import annotations

import hashlib
from typing import Any, Mapping, Sequence

from .contratos import (
    Contradiccion,
    ErrorDeDiscernimiento,
    Evidencia,
    ResultadoContraste,
)

__all__ = [
    "MotorContradicciones",
    "MotorContraste",
    "contrastar_par",
    "detectar_contradicciones",
]


# ---------------------------------------------------------------------------
# Contraste
# ---------------------------------------------------------------------------


def _id_contraste(a: Evidencia, b: Evidencia) -> str:
    material = "|".join(sorted((a.evidencia_id, b.evidencia_id)))
    return "CT-" + hashlib.sha256(material.encode("utf-8")).hexdigest()[:12]


def _valores_equivalen(a: Any, b: Any) -> bool | None:
    """Compara dos valores informados, declarando la indeterminación."""
    if a is None or b is None:
        return None
    try:
        if isinstance(a, (int, float)) and isinstance(b, (int, float)):
            return abs(float(a) - float(b)) <= 1e-9
        if isinstance(a, str) and isinstance(b, str):
            return " ".join(a.split()).casefold() == " ".join(b.split()).casefold()
        return bool(a == b)
    except TypeError:
        return None


def contrastar_par(a: Evidencia, b: Evidencia) -> ResultadoContraste:
    """Confronta dos evidencias de la misma unidad y el mismo enunciado.

    Casos, en este orden:

    1. **Unidad o enunciado distintos** -> contraste indeterminado con motivo.
       No se comparan cosas distintas para no fabricar una contradicción.
    2. **Alguna de las dos es una ausencia** -> indeterminado. Una ausencia no
       contradice: no afirma nada. Este caso es el que impide que la falta de
       información se lea como contradicción o como incumplimiento.
    3. **Ambas informan** -> concordantes si sus valores equivalen; discrepantes
       si no. Si la equivalencia no puede establecerse (tipos incomparables), el
       contraste queda indeterminado en lugar de declararse discrepancia.
    """
    if a.unidad_id != b.unidad_id:
        return ResultadoContraste(
            contraste_id=_id_contraste(a, b),
            unidad_id=a.unidad_id,
            enunciado=a.enunciado,
            evidencia_a_id=a.evidencia_id,
            evidencia_b_id=b.evidencia_id,
            concordantes=None,
            tipo="UNIDADES_DISTINTAS",
            motivo=(
                f"Las evidencias pertenecen a unidades distintas "
                f"({a.unidad_id!r} y {b.unidad_id!r}); no se contrastan."
            ),
        )

    if a.enunciado != b.enunciado:
        return ResultadoContraste(
            contraste_id=_id_contraste(a, b),
            unidad_id=a.unidad_id,
            enunciado=a.enunciado,
            evidencia_a_id=a.evidencia_id,
            evidencia_b_id=b.evidencia_id,
            concordantes=None,
            tipo="ENUNCIADOS_DISTINTOS",
            motivo=(
                "Las evidencias responden a enunciados distintos; contrastarlas "
                "produciría una contradicción inexistente."
            ),
        )

    if a.es_ausencia or b.es_ausencia:
        ausente = a if a.es_ausencia else b
        return ResultadoContraste(
            contraste_id=_id_contraste(a, b),
            unidad_id=a.unidad_id,
            enunciado=a.enunciado,
            evidencia_a_id=a.evidencia_id,
            evidencia_b_id=b.evidencia_id,
            concordantes=None,
            tipo="AUSENCIA_NO_CONTRASTA",
            motivo=(
                f"La evidencia {ausente.evidencia_id!r} es una AUSENCIA "
                f"({ausente.motivo_ausencia}). Una ausencia no afirma nada y "
                "por tanto no puede contradecir a la otra evidencia: el "
                "resultado es información parcial, no contradicción ni "
                "incumplimiento."
            ),
        )

    equivalen = _valores_equivalen(a.valor, b.valor)
    if equivalen is None:
        return ResultadoContraste(
            contraste_id=_id_contraste(a, b),
            unidad_id=a.unidad_id,
            enunciado=a.enunciado,
            evidencia_a_id=a.evidencia_id,
            evidencia_b_id=b.evidencia_id,
            concordantes=None,
            tipo="COMPARACION_INDETERMINADA",
            motivo=(
                f"Los valores {a.valor!r} y {b.valor!r} no son comparables; la "
                "comparación queda indeterminada y no se declara discrepancia."
            ),
        )

    if equivalen:
        return ResultadoContraste(
            contraste_id=_id_contraste(a, b),
            unidad_id=a.unidad_id,
            enunciado=a.enunciado,
            evidencia_a_id=a.evidencia_id,
            evidencia_b_id=b.evidencia_id,
            concordantes=True,
            tipo="CONCORDANTES",
            motivo=None,
            genera_contradiccion=False,
        )

    return ResultadoContraste(
        contraste_id=_id_contraste(a, b),
        unidad_id=a.unidad_id,
        enunciado=a.enunciado,
        evidencia_a_id=a.evidencia_id,
        evidencia_b_id=b.evidencia_id,
        concordantes=False,
        tipo="DISCREPANTES",
        motivo=(
            f"Las dos evidencias informan valores distintos ({a.valor!r} frente "
            f"a {b.valor!r}) sobre el mismo enunciado. La contradicción se "
            "registra con ambas referencias y NO se resuelve eligiendo una."
        ),
        genera_contradiccion=True,
    )


def contraste_entre(
    evidencia: Evidencia, otras: Sequence[Evidencia]
) -> tuple[ResultadoContraste, ...]:
    """Contrasta una evidencia contra cada una de las demás."""
    return tuple(
        contrastar_par(evidencia, otra)
        for otra in otras
        if otra.evidencia_id != evidencia.evidencia_id
    )


# ---------------------------------------------------------------------------
# Contradicciones
# ---------------------------------------------------------------------------


def _id_contradiccion(a: Evidencia, b: Evidencia, enunciado: str) -> str:
    material = "|".join(sorted((a.evidencia_id, b.evidencia_id)) + [enunciado])
    return "CD-" + hashlib.sha256(material.encode("utf-8")).hexdigest()[:12]


def _severidad(a: Evidencia, b: Evidencia) -> str:
    """Severidad de una contradicción según el peso de las evidencias.

    Dos evidencias de peso alto en conflicto son más graves que dos de peso
    bajo. No decide nada: sólo ordena la revisión.
    """
    peso = min(a.peso, b.peso)
    if peso >= 0.8:
        return "ALTA"
    if peso >= 0.4:
        return "MEDIA"
    return "BAJA"


def detectar_contradicciones(
    evidencias: Sequence[Evidencia],
    *,
    contrastes: Sequence[ResultadoContraste] | None = None,
) -> tuple[Contradiccion, ...]:
    """Detecta las contradicciones de un conjunto de evidencias.

    Recorre los pares una sola vez (``i < j``) para no registrar dos veces la
    misma contradicción invertida. Cada contradicción conserva:

    * el identificador de **ambas** evidencias,
    * la **procedencia completa** de ambas (fuente, contenido, localizador),
    * los valores enfrentados y su peso.

    No ordena las evidencias por peso para elegir una: el orden es el de
    aparición, y ninguna queda marcada como ganadora.
    """
    if contrastes is None:
        contrastes = tuple(
            contrastar_par(evidencias[i], evidencias[j])
            for i in range(len(evidencias))
            for j in range(i + 1, len(evidencias))
        )

    por_id = {e.evidencia_id: e for e in evidencias}
    contradicciones: list[Contradiccion] = []
    vistas: set[frozenset[str]] = set()

    for contraste in contrastes:
        if not contraste.genera_contradiccion:
            continue
        a = por_id.get(contraste.evidencia_a_id)
        b = por_id.get(contraste.evidencia_b_id)
        if a is None or b is None:
            continue
        clave = frozenset((a.evidencia_id, b.evidencia_id))
        if clave in vistas:
            continue
        vistas.add(clave)
        contradicciones.append(
            Contradiccion(
                contradiccion_id=_id_contradiccion(a, b, a.enunciado),
                unidad_id=a.unidad_id,
                enunciado=a.enunciado,
                evidencia_a_id=a.evidencia_id,
                evidencia_b_id=b.evidencia_id,
                descripcion=(
                    f"Contradicción sobre {a.enunciado!r}: la evidencia "
                    f"{a.evidencia_id!r} informa {a.valor!r} y la evidencia "
                    f"{b.evidencia_id!r} informa {b.valor!r}. Ambas se "
                    "conservan con su procedencia; el motor no elige cuál vale."
                ),
                referencia_a=_referencia(a),
                referencia_b=_referencia(b),
                severidad=_severidad(a, b),
                resuelta=False,
                resolucion=None,
                resuelta_por=None,
                naturaleza_resolucion=None,
            )
        )
    return tuple(contradicciones)


def _referencia(e: Evidencia) -> Mapping[str, Any]:
    """Procedencia de una evidencia, tal como se adjunta a una contradicción."""
    return {
        "evidencia_id": e.evidencia_id,
        "contenido_id": e.contenido_id,
        "fuente_id": e.fuente_id,
        "localizador": e.localizador,
        "categoria": e.categoria,
        "valor": e.valor,
        "peso": e.peso,
        "procedencia_completa": e.procedencia_completa,
    }


# ---------------------------------------------------------------------------
# Motores
# ---------------------------------------------------------------------------


class MotorContraste:
    """Contraste de evidencias de una unidad."""

    @staticmethod
    def contrastar(a: Evidencia, b: Evidencia) -> ResultadoContraste:
        return contrastar_par(a, b)

    @staticmethod
    def todos_los_pares(
        evidencias: Sequence[Evidencia],
    ) -> tuple[ResultadoContraste, ...]:
        """Todos los pares de un conjunto, sin repetir el par invertido."""
        return tuple(
            contrastar_par(evidencias[i], evidencias[j])
            for i in range(len(evidencias))
            for j in range(i + 1, len(evidencias))
        )

    @staticmethod
    def resumir(contrastes: Sequence[ResultadoContraste]) -> dict[str, Any]:
        """Resume los contrastes declarando por separado lo indeterminado.

        ``n_indeterminados`` no se pliega dentro de ``n_concordantes``: un
        contraste que no pudo establecerse no es una concordancia.
        """
        concordantes = [c for c in contrastes if c.concordantes is True]
        discrepantes = [c for c in contrastes if c.concordantes is False]
        indeterminados = [c for c in contrastes if c.concordantes is None]
        return {
            "n_contrastes": len(contrastes),
            "n_concordantes": len(concordantes),
            "n_discrepantes": len(discrepantes),
            "n_indeterminados": len(indeterminados),
            "discrepancias": [c.contraste_id for c in discrepantes],
            "indeterminados": [
                {"contraste_id": c.contraste_id, "tipo": c.tipo, "motivo": c.motivo}
                for c in indeterminados
            ],
            "motivo_sin_contrastes": (
                None
                if contrastes
                else "No hay contrastes: el conjunto de evidencias tiene menos "
                "de dos elementos comparables. Esto es ausencia de análisis, "
                "no ausencia de discrepancia."
            ),
        }


class MotorContradicciones:
    """Detección y consulta de contradicciones.

    No expone ninguna operación de resolución automática. Un intento de resolver
    una contradicción sin declarar quién la resuelve y con qué naturaleza de
    conclusión se rechaza.
    """

    @staticmethod
    def detectar(
        evidencias: Sequence[Evidencia],
    ) -> tuple[Contradiccion, ...]:
        return detectar_contradicciones(evidencias)

    @staticmethod
    def resolver(
        contradiccion: Contradiccion,
        *,
        resolucion: str,
        resuelta_por: str,
        naturaleza: str,
    ) -> Contradiccion:
        """Cierra una contradicción con una decisión **humana o institucional**.

        Se rechaza cualquier otra naturaleza: el motor no puede cerrar una
        contradicción que él mismo detectó, porque eso sería resolverla por
        elección arbitraria. Sólo ``DECISION_HUMANA`` y
        ``DECISION_INSTITUCIONAL_VERIFICADA`` se admiten.
        """
        validas = ("DECISION_HUMANA", "DECISION_INSTITUCIONAL_VERIFICADA")
        if naturaleza not in validas:
            raise ErrorDeDiscernimiento(
                f"Naturaleza de resolución inválida: {naturaleza!r}. Una "
                "contradicción sólo puede cerrarla una decisión humana o una "
                f"decisión institucional verificada ({validas}); el motor no "
                "resuelve contradicciones por elección arbitraria."
            )
        if not resolucion or not resuelta_por:
            raise ErrorDeDiscernimiento(
                "Cerrar una contradicción exige declarar la resolución y quién "
                "la tomó."
            )
        return Contradiccion(
            contradiccion_id=contradiccion.contradiccion_id,
            unidad_id=contradiccion.unidad_id,
            enunciado=contradiccion.enunciado,
            evidencia_a_id=contradiccion.evidencia_a_id,
            evidencia_b_id=contradiccion.evidencia_b_id,
            descripcion=contradiccion.descripcion,
            referencia_a=dict(contradiccion.referencia_a),
            referencia_b=dict(contradiccion.referencia_b),
            severidad=contradiccion.severidad,
            resuelta=True,
            resolucion=resolucion,
            resuelta_por=resuelta_por,
            naturaleza_resolucion=naturaleza,  # type: ignore[arg-type]
        )

    @staticmethod
    def sin_resolver(
        contradicciones: Sequence[Contradiccion],
    ) -> tuple[Contradiccion, ...]:
        """Contradicciones abiertas, que el dictamen debe declarar."""
        return tuple(c for c in contradicciones if not c.resuelta)

    @staticmethod
    def resumir(contradicciones: Sequence[Contradiccion]) -> dict[str, Any]:
        """Resume las contradicciones y declara explícitamente la ausencia.

        Cuando no hay contradicciones, el resumen lo declara como **resultado
        del análisis**, no como ausencia de análisis (spec ``rules-engine``
        aplicada por analogía: «lo declara como resultado del análisis, no como
        ausencia de análisis»).
        """
        abiertas = [c for c in contradicciones if not c.resuelta]
        return {
            "n_contradicciones": len(contradicciones),
            "n_abiertas": len(abiertas),
            "abiertas": [c.contradiccion_id for c in abiertas],
            "referencias": {
                c.contradiccion_id: list(c.referencias) for c in contradicciones
            },
            "severidad_maxima": (
                max((c.severidad for c in contradicciones), key=_orden_severidad)
                if contradicciones
                else None
            ),
            "declaracion": (
                "El análisis se ejecutó y detectó "
                f"{len(contradicciones)} contradicción(es)."
                if contradicciones
                else "El análisis se ejecutó completo y no detectó "
                "contradicciones. Esta declaración es el resultado del "
                "análisis, no la ausencia de análisis."
            ),
        }


_ORDEN_SEVERIDAD: Mapping[str, int] = {"BAJA": 0, "MEDIA": 1, "ALTA": 2}


def _orden_severidad(severidad: str) -> int:
    """Clave de ordenación por severidad, para ``max``."""
    return _ORDEN_SEVERIDAD.get(severidad, -1)
