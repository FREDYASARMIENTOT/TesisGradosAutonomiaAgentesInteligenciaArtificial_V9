"""Contrato de perfil de dominio: validación de obligatorios y versionado por hash.

El perfil es la frontera entre el núcleo y un caso de estudio. Todo lo que
depende del dominio —unidad de análisis, taxonomía, fuentes autorizadas, reglas,
rúbricas, umbrales, workflows— vive aquí. El núcleo no lo conoce.

Regla dura del encargo: **un perfil incompleto se RECHAZA indicando exactamente
qué falta**. No se completa con valores por omisión silenciosos. Un perfil al
que se le rellena la taxonomía «por defecto» produce un discernimiento con
categorías que nadie declaró, y la ejecución parece correcta.

El versionado es por hash de contenido: dos ejecuciones declaran el hash del
perfil que usaron, y un perfil modificado no puede pasar por el aplicado.
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass, field
from typing import Any, Mapping, Sequence

from .contratos import ErrorDeDiscernimiento, PerfilDominio

__all__ = [
    "CAMPOS_OBLIGATORIOS",
    "ErrorDePerfil",
    "PerfilIncompleto",
    "ResultadoValidacionPerfil",
    "cargar_perfil",
    "hash_de_perfil",
    "validar_perfil",
]


class ErrorDePerfil(ErrorDeDiscernimiento):
    """Se lanza cuando un perfil no satisface el contrato."""


@dataclass(frozen=True, slots=True)
class PerfilIncompleto(ErrorDePerfil):
    """Rechazo de un perfil por elementos obligatorios ausentes.

    Lleva la lista exacta de lo que falta y el detalle por elemento. No es un
    mensaje genérico: quien reciba el error debe poder decir **qué** hay que
    declarar, sin adivinar.
    """

    perfil_id: str
    elementos_faltantes: tuple[str, ...]
    descripcion: str
    detalle: Mapping[str, str] = field(default_factory=dict)

    def __str__(self) -> str:  # pragma: no cover - representación
        return (
            f"Perfil {self.perfil_id!r} rechazado: falta(n) "
            f"{list(self.elementos_faltantes)}. {self.descripcion}"
        )


#: Elementos obligatorios del perfil. El orden importa: es el orden en el que se
#: reportan las faltas.
#:
#: Se declaran como tupla de ``(campo, descripción)`` para que el mensaje de
#: rechazo explique por qué el elemento es obligatorio, en lugar de sólo
#: nombrarlo.
CAMPOS_OBLIGATORIOS: tuple[tuple[str, str], ...] = (
    (
        "perfil_id",
        "Identificador del perfil: sin él una ejecución no puede declarar qué "
        "perfil usó.",
    ),
    (
        "version",
        "Versión del perfil: sin ella no se puede distinguir una ejecución "
        "hecha con el perfil anterior de una hecha con el actual.",
    ),
    (
        "dominio_institucional",
        "Dominio institucional al que sirve el perfil.",
    ),
    (
        "tipo_contenido",
        "Tipo de contenido que el perfil procesa; determina qué adaptador de "
        "entrada se usa.",
    ),
    (
        "unidad_analisis",
        "Declaración de la unidad de análisis (identificador, componentes de la "
        "clave y tipo). Es el elemento que el núcleo NO puede suplir: sin "
        "unidad, ninguna salida es consultable ni contrastable.",
    ),
    (
        "categorias_discernimiento",
        "Categorías del discernimiento. Sin ellas el motor no puede emitir una "
        "decisión y una lista vacía se confundiría con «sin categorías "
        "aplicables».",
    ),
    (
        "fuentes_autorizadas",
        "Fuentes autorizadas. Sin esta lista no se puede validar que un "
        "contenido provenga de una fuente legítima.",
    ),
    (
        "requisitos_trazabilidad",
        "Requisitos de trazabilidad exigidos al perfil.",
    ),
)


@dataclass(frozen=True, slots=True)
class ResultadoValidacionPerfil:
    """Resultado explícito de validar un perfil.

    Cuando el perfil es válido, ``faltantes`` está vacío y ``valido`` es
    ``True``. La validación **no** modifica el perfil: devuelve un veredicto y
    los datos que usó, sin rellenar nada.
    """

    valido: bool
    perfil_id: str
    faltantes: tuple[str, ...] = ()
    detalle_faltantes: Mapping[str, str] = field(default_factory=dict)
    hash_contenido: str | None = None
    elementos_presentes: tuple[str, ...] = ()

    def como_diccionario(self) -> dict[str, Any]:
        return {
            "valido": self.valido,
            "perfil_id": self.perfil_id,
            "faltantes": list(self.faltantes),
            "detalle_faltantes": dict(self.detalle_faltantes),
            "hash_contenido": self.hash_contenido,
            "elementos_presentes": list(self.elementos_presentes),
            "declaracion": (
                "Perfil completo: todos los elementos obligatorios están "
                "declarados."
                if self.valido
                else (
                    "Perfil RECHAZADO. Faltan elementos obligatorios: "
                    f"{list(self.faltantes)}. No se completan con valores por "
                    "omisión: un valor por omisión silencioso produce un "
                    "discernimiento con parámetros que nadie declaró."
                )
            ),
        }


def _es_vacio(valor: Any) -> bool:
    """Indica si un elemento está ausente a efectos del contrato.

    ``0`` y ``False`` **no** son ausencias: son valores declarados. Sólo lo son
    ``None``, la cadena vacía o en blanco, y las colecciones sin elementos.
    """
    if valor is None:
        return True
    if isinstance(valor, str):
        return not valor.strip()
    if isinstance(valor, (tuple, list, set, frozenset, dict)):
        return len(valor) == 0
    return False


def validar_perfil(perfil: Mapping[str, Any]) -> ResultadoValidacionPerfil:
    """Valida un perfil declarado como diccionario.

    Devuelve el veredicto con la lista exacta de elementos faltantes. No lanza
    excepción: permite inspeccionar el resultado antes de decidir. Para cargar
    un perfil, use :func:`cargar_perfil`, que sí rechaza.
    """
    identificador = str(perfil.get("perfil_id") or "<sin perfil_id>")
    faltantes: list[str] = []
    detalle: dict[str, str] = {}
    presentes: list[str] = []

    for campo, motivo in CAMPOS_OBLIGATORIOS:
        if _es_vacio(perfil.get(campo)):
            faltantes.append(campo)
            detalle[campo] = motivo
        else:
            presentes.append(campo)

    # Validación adicional de la unidad de análisis: no basta con que exista,
    # debe declarar sus componentes. Una unidad declarada a medias produce
    # claves incompletas que colisionan entre unidades distintas.
    unidad = perfil.get("unidad_analisis")
    if isinstance(unidad, Mapping) and unidad:
        faltan_unidad = [
            sub
            for sub in ("unidad_id", "componentes_clave", "tipo")
            if _es_vacio(unidad.get(sub))
        ]
        for sub in faltan_unidad:
            nombre = f"unidad_analisis.{sub}"
            if nombre not in faltantes:
                faltantes.append(nombre)
                detalle[nombre] = (
                    "La unidad de análisis debe declarar este elemento: una "
                    "unidad declarada a medias produce claves incompletas y "
                    "dos unidades distintas pueden colisionar."
                )

    valido = not faltantes
    return ResultadoValidacionPerfil(
        valido=valido,
        perfil_id=identificador,
        faltantes=tuple(faltantes),
        detalle_faltantes=detalle,
        hash_contenido=hash_de_perfil(perfil) if valido else None,
        elementos_presentes=tuple(presentes),
    )


def hash_de_perfil(perfil: Mapping[str, Any]) -> str:
    """Hash SHA-256 del contenido del perfil, estable y reproducible.

    Se serializa con claves ordenadas y sin espacios para que dos diccionarios
    equivalentes produzcan el mismo hash independientemente del orden de
    inserción. Los valores no serializables se convierten a su ``repr`` en lugar
    de omitirse: omitirlos haría que dos perfiles distintos tuvieran el mismo
    hash, que es la peor falla posible en un versionado.
    """
    serializado = json.dumps(
        perfil,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
        default=repr,
    )
    return hashlib.sha256(serializado.encode("utf-8")).hexdigest()


def cargar_perfil(perfil: Mapping[str, Any]) -> PerfilDominio:
    """Valida un perfil y lo convierte en ``PerfilDominio``.

    Rechaza con :class:`PerfilIncompleto` —que lleva la lista exacta de lo que
    falta— si algún elemento obligatorio no está declarado. **No** completa
    ningún elemento con un valor por omisión.
    """
    resultado = validar_perfil(perfil)
    if not resultado.valido:
        raise PerfilIncompleto(
            perfil_id=resultado.perfil_id,
            elementos_faltantes=resultado.faltantes,
            descripcion=(
                "El perfil no declara todos los elementos obligatorios. El "
                "sistema rechaza el perfil en lugar de completarlo con valores "
                "por omisión silenciosos: un valor por omisión produce un "
                "discernimiento con parámetros que nadie declaró y la ejecución "
                "parece correcta."
            ),
            detalle=dict(resultado.detalle_faltantes),
        )

    return PerfilDominio(
        perfil_id=str(perfil["perfil_id"]),
        version=str(perfil["version"]),
        dominio_institucional=str(perfil["dominio_institucional"]),
        tipo_contenido=str(perfil["tipo_contenido"]),
        unidad_analisis=dict(perfil["unidad_analisis"]),
        fuentes_autorizadas=tuple(perfil.get("fuentes_autorizadas") or ()),
        taxonomia=tuple(perfil.get("taxonomia") or ()),
        tipos_evidencia=tuple(perfil.get("tipos_evidencia") or ()),
        reglas=tuple(perfil.get("reglas") or ()),
        rubricas=tuple(perfil.get("rubricas") or ()),
        categorias_discernimiento=tuple(perfil["categorias_discernimiento"]),
        criterios_incertidumbre=dict(perfil.get("criterios_incertidumbre") or {}),
        umbrales=dict(perfil.get("umbrales") or {}),
        politica_adjudicacion=dict(perfil.get("politica_adjudicacion") or {}),
        workflows=tuple(perfil.get("workflows") or ()),
        requisitos_trazabilidad=tuple(perfil["requisitos_trazabilidad"]),
        correspondencia_campos=dict(perfil.get("correspondencia_campos") or {}),
        hash_contenido=resultado.hash_contenido,
        metadatos=dict(perfil.get("metadatos") or {}),
    )


def componentes_de_clave(perfil: PerfilDominio) -> Sequence[str]:
    """Componentes de la clave de unidad declarados por el perfil."""
    componentes = perfil.unidad_analisis.get("componentes_clave")
    if not isinstance(componentes, (list, tuple)) or not componentes:
        raise ErrorDePerfil(
            f"El perfil {perfil.perfil_id!r} no declara componentes_clave "
            "utilizables en su unidad de análisis."
        )
    return tuple(str(c) for c in componentes)


def declarar_version_de_ejecucion(perfil: PerfilDominio) -> dict[str, Any]:
    """Declaración de versión que acompaña a toda ejecución.

    Requisito: «toda ejecución declara qué versión de perfil utilizó». Si el
    hash no se calculó, se declara ``None`` con su motivo en lugar de
    presentarse como verificado.
    """
    return {
        "perfil_id": perfil.perfil_id,
        "perfil_version": perfil.version,
        "perfil_hash": perfil.hash_contenido,
        "hash_disponible": perfil.hash_contenido is not None,
        "motivo_hash_no_disponible": (
            None
            if perfil.hash_contenido is not None
            else "El perfil no declara hash de contenido. La ejecución no puede "
            "acreditar que usó exactamente este perfil."
        ),
    }


def verificar_perfil_aplicado(
    perfil: PerfilDominio, hash_registrado: str
) -> dict[str, Any]:
    """Comprueba que el perfil actual es el que una ejecución registró.

    Detecta el caso en que un perfil se modificó después de una ejecución: la
    ejecución debe seguir declarando el perfil que aplicó, no el modificado.
    """
    actual = perfil.hash_contenido or hash_de_perfil(perfil.como_diccionario())
    coincide = actual == hash_registrado
    return {
        "coincide": coincide,
        "hash_registrado": hash_registrado,
        "hash_actual": actual,
        "declaracion": (
            "El perfil actual coincide con el registrado en la ejecución."
            if coincide
            else (
                "El perfil cambió después de la ejecución. La ejecución sigue "
                "declarando el perfil que aplicó; el contenido actual NO debe "
                "presentarse como el aplicado."
            )
        ),
    }


#: Elementos obligatorios, sólo como nombres. Atajo para consumidores.
CAMPOS_OBLIGATORIOS_NOMBRES: tuple[str, ...] = tuple(c for c, _ in CAMPOS_OBLIGATORIOS)
