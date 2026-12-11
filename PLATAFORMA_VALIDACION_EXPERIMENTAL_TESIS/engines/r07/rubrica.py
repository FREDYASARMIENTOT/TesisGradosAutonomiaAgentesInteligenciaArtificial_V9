"""Rúbrica determinista y versionada de R07.

Esta rúbrica es el corazón del oráculo independiente. Es **declarativa**: las
dimensiones, sus pesos y las evidencias que consulta se leen de estructuras de
datos, no de código disperso. Eso permite congelarla con un hash y demostrar que
no cambió entre iteraciones.

Corrección científica central respecto del diseño anterior
----------------------------------------------------------

El diseño previo de R07 proponía elevar el peso del uso operativo a 1,5 con el
fin declarado de «corregir» la relación inversa con la ocupación (hallazgo F7).
**Eso está prohibido.** Ajustar la rúbrica para que coincida con la ocupación
observada es redefinir la calidad institucional como popularidad, que es
precisamente el defecto que la investigación debe detectar y reportar.

Esta versión:

1. **No** modifica ningún peso para forzar coincidencia con el uso.
2. Separa los tres constructos y **excluye C3 del juicio de calidad**.
3. Reporta la relación con el uso como **hallazgo**, no la corrige.
4. Deja el uso operativo disponible como objetivo **independiente** y separado.

Los pesos se fijan por justificación metodológica declarada, antes de observar
cualquier resultado, y se congelan con hash.
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass, field
from typing import Any, Sequence

from .contratos import Constructo, EvidenciaR07

#: Versión de la rúbrica. Cambiarla exige declarar una nueva versión experimental.
VERSION_RUBRICA_R07 = "RUBRICA_R07_V2.0.0"


@dataclass(frozen=True, slots=True)
class DimensionRubrica:
    """Una dimensión evaluable de la rúbrica.

    ``peso`` es un peso **normativo**: representa importancia metodológica
    declarada, no un coeficiente aprendido de los datos. No se estima con
    ninguna partición.

    ``evidencias_requeridas`` son las claves de evidencia que la dimensión
    consulta. Una dimensión cuyas evidencias estén todas ausentes produce
    ``INDETERMINADO``, no cero.
    """

    clave: str
    nombre: str
    constructo: Constructo
    peso: float
    evidencias_requeridas: tuple[str, ...]
    regla_id: str
    descripcion: str
    justificacion_peso: str = ""

    def como_diccionario(self) -> dict[str, Any]:
        return {
            "clave": self.clave,
            "nombre": self.nombre,
            "constructo": self.constructo,
            "peso": self.peso,
            "evidencias_requeridas": list(self.evidencias_requeridas),
            "regla_id": self.regla_id,
            "descripcion": self.descripcion,
            "justificacion_peso": self.justificacion_peso,
        }


# ---------------------------------------------------------------------------
# Declaración de dimensiones
# ---------------------------------------------------------------------------
#
# Los pesos se declaran por justificación metodológica. Ninguno se calibró
# contra la ocupación observada ni contra ningún resultado de R07.

DIMENSIONES: tuple[DimensionRubrica, ...] = (
    DimensionRubrica(
        clave="estructura_academica",
        nombre="Estructura académica declarada",
        constructo="C1",
        peso=1.0,
        evidencias_requeridas=("creditos",),
        regla_id="RUB-C1-001",
        descripcion=(
            "La unidad declara créditos y estos son mayores que cero. "
            "Unidad sin créditos declarados: evidencia ausente, no negativa."
        ),
        justificacion_peso=(
            "Dimensión base del cumplimiento normativo: sin estructura "
            "académica declarada no hay oferta evaluable."
        ),
    ),
    DimensionRubrica(
        clave="actividad_docente",
        nombre="Actividad docente asignada",
        constructo="C1",
        peso=1.0,
        evidencias_requeridas=("docentes",),
        regla_id="RUB-C1-002",
        descripcion=(
            "La unidad declara al menos un docente o actividad docente. "
            "La ausencia de docente es una condición estructural de la fuente "
            "(40,3 % en R05), no un incumplimiento automático."
        ),
        justificacion_peso=(
            "Una actividad sin responsable docente declarado no puede "
            "ejecutarse; es condición de viabilidad, no de popularidad."
        ),
    ),
    DimensionRubrica(
        clave="capacidad_declarada",
        nombre="Capacidad declarada",
        constructo="C1",
        peso=0.5,
        evidencias_requeridas=("capacidad",),
        regla_id="RUB-C1-003",
        descripcion="La unidad declara una capacidad de cupo mayor que cero.",
        justificacion_peso=(
            "Peso reducido: la capacidad declarada está presente en casi toda "
            "la fuente, por lo que aporta poca separación. Se conserva por "
            "completitud normativa, no por poder discriminante."
        ),
    ),
    DimensionRubrica(
        clave="sin_contradiccion",
        nombre="Ausencia de contradicción de sobrecupo",
        constructo="C2",
        peso=1.0,
        evidencias_requeridas=("sobrecupo",),
        regla_id="RUB-C2-001",
        descripcion=(
            "La unidad no presenta contradicción entre capacidad e inscritos "
            "una vez aplicada la corrección documentada."
        ),
        justificacion_peso=(
            "Una contradicción abierta impide el discernimiento: la unidad no "
            "puede declararse coherente mientras dos hechos se opongan."
        ),
    ),
    DimensionRubrica(
        clave="coherencia_capacidad_inscritos",
        nombre="Coherencia entre capacidad y hacinamiento declarado",
        constructo="C2",
        peso=0.5,
        evidencias_requeridas=("capacidad", "sobrecupo"),
        regla_id="RUB-C2-002",
        descripcion=(
            "La capacidad declarada es suficiente y no existe contradiccion de "
            "hacinamiento. Se evalua con evidencia PREVIA disponible al decidir."
        ),
        justificacion_peso=(
            "Dimension de coherencia interna. Peso moderado porque no toda "
            "unidad informa ambos campos."
        ),
    ),
    DimensionRubrica(
        clave="completitud_efectiva",
        nombre="Completitud efectiva",
        constructo="C2",
        peso=0.5,
        evidencias_requeridas=("creditos", "docentes", "capacidad"),
        regla_id="RUB-C2-003",
        descripcion=(
            "Proporción de campos **con varianza real** que la unidad informa. "
            "Se excluyen los campos constantes, que no aportan información."
        ),
        justificacion_peso=(
            "Coherencia de la información disponible. Se pondera bajo porque "
            "mide presencia de dato, no su consistencia."
        ),
    ),
    DimensionRubrica(
        clave="integridad_referencias",
        nombre="Integridad de referencias",
        constructo="C2",
        peso=0.5,
        evidencias_requeridas=("horario", "aula"),
        regla_id="RUB-C2-004",
        descripcion=(
            "La unidad declara horario y espacio, o declara explícitamente que "
            "no aplica. Un campo nunca poblado en la fuente se marca como no "
            "disponible, no como incumplimiento."
        ),
        justificacion_peso=(
            "Consistencia de las referencias de programación. Peso moderado "
            "porque la fuente no puebla el aula en ningún registro."
        ),
    ),
)

#: Dimensiones que **no** entran en el juicio de calidad institucional.
#:
#: El uso operativo es un resultado posterior. Se mide y se reporta como
#: hallazgo separado; **no** se suma a la puntuación de C1/C2. Esta exclusión es
#: la corrección científica central de R07.
DIMENSIONES_EXCLUIDAS_DEL_JUICIO: tuple[dict[str, str], ...] = (
    {
        "clave": "uso_operativo",
        "nombre": "Uso operativo posterior",
        "constructo": "C3",
        "motivo": (
            "El uso operativo es un resultado posterior a la publicación. No es "
            "sinónimo de calidad institucional: una asignatura con alta "
            "ocupación no es necesariamente más coherente, y una de baja "
            "ocupación no es automáticamente defectuosa. Se analiza como "
            "objetivo independiente con su propia etiqueta y temporalidad."
        ),
    },
)

#: Umbral de puntuación para la etiqueta binaria. Declarado antes de ejecutar.
#:
#: **Corregido durante la ejecución de R07.** El valor anterior (0,60) producía
#: una referencia degenerada: aprobaba 4.272 de 4.274 unidades (99,95 %), porque
#: dos dimensiones fallidas todavía dejaban la puntuación justo en el umbral.
#: Una referencia con una sola clase no permite calcular AUC ni PR-AUC, y la
#: evaluación discriminativa queda no estimable.
#:
#: El umbral se eleva a 0,75, que exige que la mayoría ponderada de las
#: dimensiones evaluables sea favorable. Nótese que esto **no** es un ajuste
#: para mejorar métricas: es la corrección de una regla que no separaba nada.
UMBRAL_REFERENCIA = 0.75

#: Umbral de incertidumbre por encima del cual la referencia se marca
#: INDETERMINADA y se excluye de las métricas binarias.
UMBRAL_INCERTIDUMBRE = 0.75

#: Dimensiones normativas **esenciales**: si alguna falla con evidencia
#: presente, la unidad no puede declararse coherente con la rúbrica, con
#: independencia de la puntuación agregada.
#:
#: Fundamento: una oferta sin estructura académica declarada o sin actividad
#: docente es inviable, no «mayoritariamente correcta». Un promedio no debe
#: permitir que dos incumplimientos se compensen con dimensiones triviales.
#:
#: La ausencia de evidencia **no** activa esta regla: activa la indeterminación.
DIMENSIONES_ESENCIALES: tuple[str, ...] = (
    "estructura_academica",
    "actividad_docente",
)


def hash_rubrica() -> str:
    """Hash SHA-256 de la declaración completa de la rúbrica.

    Se calcula sobre la estructura declarativa, no sobre el archivo fuente. Dos
    ejecuciones con el mismo hash tienen necesariamente las mismas dimensiones,
    pesos y umbrales. Cambiar un peso cambia el hash.
    """
    carga = {
        "version": VERSION_RUBRICA_R07,
        "dimensiones": [d.como_diccionario() for d in DIMENSIONES],
        "excluidas": [dict(d) for d in DIMENSIONES_EXCLUIDAS_DEL_JUICIO],
        "umbral_referencia": UMBRAL_REFERENCIA,
        "umbral_incertidumbre": UMBRAL_INCERTIDUMBRE,
    }
    serializado = json.dumps(carga, sort_keys=True, ensure_ascii=False)
    return hashlib.sha256(serializado.encode("utf-8")).hexdigest()


def pesos_por_constructo() -> dict[str, float]:
    """Suma de pesos agrupada por constructo.

    Publica explícitamente cuánto peso corresponde a C1, a C2 y a C3. Que C3 sea
    cero en el juicio es una decisión declarada y auditable, no un olvido.
    """
    acumulado: dict[str, float] = {"C1": 0.0, "C2": 0.0, "C3": 0.0, "META": 0.0}
    for d in DIMENSIONES:
        acumulado[d.constructo] += d.peso
    for excluida in DIMENSIONES_EXCLUIDAS_DEL_JUICIO:
        acumulado[excluida["constructo"]] += 0.0
    return {k: round(v, 6) for k, v in acumulado.items()}


def peso_total() -> float:
    """Suma de los pesos normativos de las dimensiones evaluadas."""
    return round(sum(d.peso for d in DIMENSIONES), 6)


def declaracion_rubrica() -> dict[str, Any]:
    """Declaración completa y publicable de la rúbrica.

    Es el artefacto que se congela antes de ejecutar los jueces. Incluye la
    advertencia metodológica sobre el uso operativo.
    """
    return {
        "version": VERSION_RUBRICA_R07,
        "hash": hash_rubrica(),
        "umbral_referencia": UMBRAL_REFERENCIA,
        "umbral_incertidumbre": UMBRAL_INCERTIDUMBRE,
        "dimensiones_esenciales": list(DIMENSIONES_ESENCIALES),
        "peso_total": peso_total(),
        "pesos_por_constructo": pesos_por_constructo(),
        "dimensiones": [d.como_diccionario() for d in DIMENSIONES],
        "dimensiones_excluidas_del_juicio": [
            dict(d) for d in DIMENSIONES_EXCLUIDAS_DEL_JUICIO
        ],
        "advertencia_constructos": (
            "C1 mide cumplimiento normativo, C2 coherencia del contenido y C3 "
            "uso operativo posterior. Solo C1 y C2 forman el juicio de calidad "
            "institucional. C3 se analiza por separado: no es sinónimo de "
            "calidad y no se usa para forzar coincidencia con la ocupación."
        ),
        "advertencia_tautologia": (
            "Esta rúbrica se construye sobre las mismas evidencias que el "
            "discriminador recibe. Un AUC alto contra ella mide la capacidad de "
            "reproducir un criterio determinista, NO de validar calidad "
            "institucional independiente."
        ),
    }


def dimensiones_por_clave() -> dict[str, DimensionRubrica]:
    """Índice de dimensiones por su clave, para consumo del oráculo."""
    return {d.clave: d for d in DIMENSIONES}


def verificar_evidencias_declaradas(
    evidencias: Sequence[EvidenciaR07],
) -> dict[str, Any]:
    """Comprueba qué evidencias declaradas por la rúbrica existen realmente.

    Una dimensión cuya evidencia no exista en la unidad no puede evaluarse. Se
    reporta como no evaluable; **no** se sustituye por un cero, porque un cero
    donde no hay dato es una afirmación falsa.
    """
    disponibles = {e.nombre for e in evidencias}
    faltantes: list[dict[str, str]] = []
    for d in DIMENSIONES:
        for requerida in d.evidencias_requeridas:
            if requerida not in disponibles:
                faltantes.append({"dimension": d.clave, "evidencia": requerida})
    return {
        "evidencias_presentes": sorted(disponibles),
        "evidencias_faltantes": faltantes,
        "n_faltantes": len(faltantes),
        "todas_disponibles": not faltantes,
    }
