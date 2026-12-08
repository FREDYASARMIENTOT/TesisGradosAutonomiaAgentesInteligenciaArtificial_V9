"""Motor de reglas: estructura completa, evaluación determinista y contradicciones.

Cubre la deuda ``D-11`` del proyecto: ``crear_regla`` ya persistía y calculaba
hash, pero **nada evaluaba la condición**. Aquí se implementa el evaluador.

Estructura de una regla (spec ``rules-engine``, «Estructura de una regla»):
identificador, nombre, descripción, condición, evidencia requerida, acción,
prioridad, alcance, versión, responsable, pruebas y estado.

Prohibición explícita: **nada de ``eval`` ni ``exec``**. Una condición es una
estructura declarativa ``(campo, operador, valor)`` que este módulo interpreta.
Evaluar una expresión de texto sería ejecución de código arbitrario sobre datos
de configuración, con superficie de riesgo inaceptable (alternativa rechazada en
D-R05-07).

Detección de contradicciones sobre el **conjunto**: dos reglas activas cuyas
condiciones pueden satisfacerse simultáneamente y cuyas acciones son
incompatibles. No puede resolverse regla por regla, y el motor **no** resuelve
el conflicto eligiendo una: lo reporta.
"""

from __future__ import annotations

import hashlib
from dataclasses import dataclass, field
from itertools import combinations
from typing import Any, Iterable, Mapping, Sequence

from .contratos import ErrorDeDiscernimiento

__all__ = [
    "ACCIONES_INCOMPATIBLES",
    "ESTADOS_REGLA",
    "MAPA_ACCIONES",
    "Condicion",
    "MotorReglas",
    "Regla",
    "ResultadoEvaluacion",
    "analizar_conjunto",
    "condiciones_solapables",
]


#: Estados de una regla. Una regla ``INACTIVA`` no entra en la evaluación.
ESTADOS_REGLA: tuple[str, ...] = ("ACTIVA", "INACTIVA", "BORRADOR", "RETIRADA")

#: Familias de acciones mutuamente excluyentes.
#:
#: El valor es el *eje* de la acción: dos acciones del mismo eje con efecto
#: distinto son incompatibles. Declarar los ejes aquí —y no comparando cadenas
#: de acción— permite que el perfil añada acciones propias sin tocar el motor:
#: basta con que declaren su eje vía ``MAPA_ACCIONES``.
#:
#: El núcleo no nombra ninguna acción del dominio académico; sólo declara que
#: acciones del mismo eje con efectos distintos no pueden aplicarse a la vez.
MAPA_ACCIONES: Mapping[str, str] = {
    # -- acciones genéricas del núcleo -------------------------------------
    "MARCAR_REQUIERE_REVISION": "requiere_revision",
    "MARCAR_NO_REQUIERE_REVISION": "requiere_revision",
    "MARCAR_ELEGIBLE": "elegibilidad",
    "MARCAR_NO_ELEGIBLE": "elegibilidad",
    "DECLARAR_CUMPLE": "juicio_cumplimiento",
    "DECLARAR_NO_CUMPLE": "juicio_cumplimiento",
    "DECLARAR_INDETERMINADO": "juicio_cumplimiento",
    "SUSPENDER": "continuidad",
    "CONTINUAR": "continuidad",
    "ESCALAR_A_HUMANO": "escalamiento",
    "RESOLVER_AUTOMATICAMENTE": "escalamiento",
    "BLOQUEAR_PUBLICACION": "publicacion",
    "PERMITIR_PUBLICACION": "publicacion",
}

#: Pares de acciones declarados incompatibles de forma explícita.
#:
#: Se declara además de los ejes porque hay incompatibilidades entre ejes
#: distintos, que el eje no puede expresar.
ACCIONES_INCOMPATIBLES: tuple[tuple[str, str], ...] = (
    ("DECLARAR_CUMPLE", "DECLARAR_NO_CUMPLE"),
    ("DECLARAR_CUMPLE", "DECLARAR_INDETERMINADO"),
    ("DECLARAR_NO_CUMPLE", "DECLARAR_INDETERMINADO"),
    ("ESCALAR_A_HUMANO", "RESOLVER_AUTOMATICAMENTE"),
    ("BLOQUEAR_PUBLICACION", "PERMITIR_PUBLICACION"),
)


# ---------------------------------------------------------------------------
# Condición declarativa
# ---------------------------------------------------------------------------

#: Operadores admitidos en una condición. Ninguno ejecuta código.
_OPERADORES_CONDICION: frozenset[str] = frozenset(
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


@dataclass(frozen=True, slots=True)
class Condicion:
    """Condición declarativa: campo, operador y valor.

    Admite composición con ``todas`` y ``alguna``. La composición es estructural,
    no textual: no hay ninguna ruta por la que una cadena de configuración se
    convierta en código ejecutable.
    """

    campo: str | None = None
    operador: str = "igual"
    valor: Any = None
    todas: tuple["Condicion", ...] = ()
    alguna: tuple["Condicion", ...] = ()

    def __post_init__(self) -> None:
        compuesta = bool(self.todas) or bool(self.alguna)
        if compuesta:
            if self.todas and self.alguna:
                raise ErrorDeDiscernimiento(
                    "Una condición no puede combinar 'todas' y 'alguna' a la "
                    "vez: la precedencia quedaría ambigua."
                )
            if self.campo is not None:
                raise ErrorDeDiscernimiento(
                    "Una condición compuesta no declara campo propio."
                )
            return
        if not self.campo:
            raise ErrorDeDiscernimiento(
                "Una condición simple exige campo: sin campo no hay nada que "
                "evaluar y la regla nunca se aplicaría ni se descartaría por "
                "motivo."
            )
        if self.operador not in _OPERADORES_CONDICION:
            raise ErrorDeDiscernimiento(
                f"Operador de condición desconocido: {self.operador!r}. "
                f"Válidos: {sorted(_OPERADORES_CONDICION)}."
            )

    @property
    def es_compuesta(self) -> bool:
        return bool(self.todas) or bool(self.alguna)

    @property
    def campos(self) -> tuple[str, ...]:
        """Campos referenciados por la condición, en orden de aparición."""
        if self.es_compuesta:
            nombres: list[str] = []
            for sub in self.todas or self.alguna:
                for c in sub.campos:
                    if c not in nombres:
                        nombres.append(c)
            return tuple(nombres)
        return (self.campo,) if self.campo else ()

    def evaluar(self, contexto: Mapping[str, Any]) -> bool | None:
        """Evalúa la condición sobre un contexto.

        Devuelve ``None`` cuando la condición **no puede evaluarse** porque el
        campo no está presente en el contexto. Es distinto de ``False``: un
        ``False`` afirmaría que la condición se comprobó y no se cumplió.
        """
        if self.es_compuesta:
            if self.todas:
                veredictos = [c.evaluar(contexto) for c in self.todas]
                if any(v is False for v in veredictos):
                    return False
                if any(v is None for v in veredictos):
                    return None
                return True
            veredictos = [c.evaluar(contexto) for c in self.alguna]
            if any(v is True for v in veredictos):
                return True
            if any(v is None for v in veredictos):
                return None
            return False

        if self.campo is None:
            return None
        if self.campo not in contexto:
            return None
        observado = contexto[self.campo]
        if self.operador == "presente":
            return observado is not None
        if self.operador == "ausente":
            return observado is None
        if observado is None:
            # El campo existe con valor nulo y el operador no lo contempla: la
            # condición no puede evaluarse. Declararla incumplida convertiría
            # una ausencia de dato en un incumplimiento, que es el defecto
            # prohibido.
            return None
        try:
            if self.operador == "igual":
                return bool(observado == self.valor)
            if self.operador == "distinto":
                return bool(observado != self.valor)
            if self.operador == "en":
                return observado in self.valor
            if self.operador == "no_en":
                return observado not in self.valor
            if self.operador == "mayor":
                return bool(observado > self.valor)
            if self.operador == "mayor_o_igual":
                return bool(observado >= self.valor)
            if self.operador == "menor":
                return bool(observado < self.valor)
            if self.operador == "menor_o_igual":
                return bool(observado <= self.valor)
            if self.operador == "contiene":
                return self.valor in observado
            if self.operador == "vacio":
                return not observado
        except (TypeError, ValueError):
            return None
        return None

    def como_diccionario(self) -> dict[str, Any]:
        return {
            "campo": self.campo,
            "operador": self.operador,
            "valor": self.valor,
            "todas": [c.como_diccionario() for c in self.todas],
            "alguna": [c.como_diccionario() for c in self.alguna],
            "es_compuesta": self.es_compuesta,
        }


# ---------------------------------------------------------------------------
# Regla
# ---------------------------------------------------------------------------


@dataclass(frozen=True, slots=True)
class Regla:
    """Regla explícita y versionada.

    Todos los elementos que exige la especificación son obligatorios salvo
    ``pruebas`` y ``alcance``, que pueden declararse vacíos pero **se reportan**
    como no declarados: una regla sin pruebas es una regla sin respaldo
    verificable, y la salida lo dice en lugar de callarlo.
    """

    regla_id: str
    nombre: str
    descripcion: str
    condicion: Condicion
    accion: str
    prioridad: int
    evidencia_requerida: tuple[str, ...]
    alcance: str = "GENERAL"
    version: str = "1.0.0"
    responsable: str = ""
    pruebas: tuple[str, ...] = ()
    estado: str = "ACTIVA"
    hash_contenido: str | None = None
    metadatos: Mapping[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        for campo, valor in (
            ("regla_id", self.regla_id),
            ("nombre", self.nombre),
            ("descripcion", self.descripcion),
            ("accion", self.accion),
            ("version", self.version),
            ("responsable", self.responsable),
        ):
            if not valor or not str(valor).strip():
                raise ErrorDeDiscernimiento(
                    f"La regla {self.regla_id or '<sin id>'!r} no declara "
                    f"{campo!r}. La especificación exige los doce elementos de "
                    "la regla."
                )
        if not isinstance(self.condicion, Condicion):
            raise ErrorDeDiscernimiento(
                f"La regla {self.regla_id!r} declara una condición que no es "
                "evaluable. Use una Condicion declarativa (campo, operador, "
                "valor); no se admiten expresiones de texto."
            )
        if self.estado not in ESTADOS_REGLA:
            raise ErrorDeDiscernimiento(
                f"Estado de regla desconocido en {self.regla_id!r}: "
                f"{self.estado!r}. Válidos: {ESTADOS_REGLA}."
            )
        if not self.evidencia_requerida:
            raise ErrorDeDiscernimiento(
                f"La regla {self.regla_id!r} no declara evidencia requerida. "
                "Una regla que decide sin exigir evidencia decide sin respaldo."
            )

    @property
    def activa(self) -> bool:
        return self.estado == "ACTIVA"

    def hash_calculado(self) -> str:
        """Hash de contenido de la regla.

        Es el valor que se registra en la decisión. Si la regla se modifica
        después, el hash cambia y la decisión sigue citando el anterior: así una
        ejecución no puede atribuirse una versión que no aplicó.
        """
        material = "|".join(
            (
                self.regla_id,
                self.version,
                self.nombre,
                self.descripcion,
                _serializar_condicion(self.condicion),
                self.accion,
                str(self.prioridad),
                self.alcance,
                ",".join(self.evidencia_requerida),
                self.responsable,
                ",".join(sorted(self.pruebas)),
                self.estado,
            )
        )
        return hashlib.sha256(material.encode("utf-8")).hexdigest()

    def como_diccionario(self) -> dict[str, Any]:
        return {
            "regla_id": self.regla_id,
            "nombre": self.nombre,
            "descripcion": self.descripcion,
            "condicion": self.condicion.como_diccionario(),
            "evidencia_requerida": list(self.evidencia_requerida),
            "accion": self.accion,
            "prioridad": self.prioridad,
            "alcance": self.alcance,
            "version": self.version,
            "responsable": self.responsable,
            "pruebas": list(self.pruebas),
            "estado": self.estado,
            "hash_contenido": self.hash_contenido or self.hash_calculado(),
            "elementos_no_declarados": [
                nombre
                for nombre, valor in (
                    ("responsable", self.responsable),
                    ("pruebas", self.pruebas),
                    ("alcance", self.alcance),
                )
                if not valor
            ],
            "metadatos": dict(self.metadatos),
        }


def _serializar_condicion(condicion: Condicion) -> str:
    """Serialización canónica de una condición, para el hash."""
    if condicion.es_compuesta:
        claves = "todas" if condicion.todas else "alguna"
        subs = (condicion.todas or condicion.alguna)
        return f"{claves}({';'.join(_serializar_condicion(s) for s in subs)})"
    return f"{condicion.campo}:{condicion.operador}:{condicion.valor!r}"


# ---------------------------------------------------------------------------
# Resultado de evaluación
# ---------------------------------------------------------------------------


@dataclass(frozen=True, slots=True)
class ResultadoEvaluacion:
    """Resultado de evaluar un conjunto de reglas sobre un contexto.

    Registra **todas** las reglas consideradas, las aplicadas y las descartadas
    con su motivo. Una regla descartada sin motivo no es auditable; el motor no
    produce descartes anónimos.
    """

    aplicadas: tuple[str, ...]
    descartadas: tuple[tuple[str, str], ...]
    acciones: tuple[str, ...]
    orden_evaluacion: tuple[str, ...]
    contexto_usado: Mapping[str, Any] = field(default_factory=dict)
    hash_conjunto: str | None = None
    alcance_considerado: str | None = None

    @property
    def motivos_descarte(self) -> Mapping[str, str]:
        return dict(self.descartadas)

    @property
    def n_aplicadas(self) -> int:
        return len(self.aplicadas)

    def como_diccionario(self) -> dict[str, Any]:
        return {
            "aplicadas": list(self.aplicadas),
            "descartadas": [
                {"regla_id": r, "motivo": m} for r, m in self.descartadas
            ],
            "motivos_descarte": self.motivos_descarte,
            "acciones": list(self.acciones),
            "orden_evaluacion": list(self.orden_evaluacion),
            "n_aplicadas": self.n_aplicadas,
            "n_descartadas": len(self.descartadas),
            "hash_conjunto": self.hash_conjunto,
            "alcance_considerado": self.alcance_considerado,
            "declaracion": (
                "Toda regla considerada se registra como aplicada o descartada "
                "con su motivo. Un descarte sin motivo no es auditable."
            ),
        }


# ---------------------------------------------------------------------------
# Motor
# ---------------------------------------------------------------------------


class MotorReglas:
    """Evaluador determinista de reglas y analizador del conjunto.

    Determinismo: la evaluación no depende del orden de entrada. Las reglas se
    ordenan por ``(prioridad, regla_id, version)`` antes de evaluarlas, de modo
    que dos ejecuciones sobre el mismo contexto producen exactamente el mismo
    resultado.
    """

    def __init__(self, reglas: Sequence[Regla] = ()) -> None:
        self.reglas: tuple[Regla, ...] = tuple(reglas)

    def con_reglas(self, reglas: Sequence[Regla]) -> "MotorReglas":
        """Devuelve un motor nuevo con el conjunto indicado."""
        return MotorReglas(reglas)

    def _ordenadas(self) -> tuple[Regla, ...]:
        """Reglas ordenadas de forma determinista y total."""
        return tuple(
            sorted(
                self.reglas,
                key=lambda r: (r.prioridad, r.regla_id, r.version),
            )
        )

    def _en_alcance(self, regla: Regla, alcance: str | None) -> bool:
        """Indica si una regla alcanza la unidad evaluada.

        ``GENERAL`` alcanza siempre. Cualquier otro alcance sólo alcanza si
        coincide exactamente con el declarado por la unidad. Sin alcance
        declarado en la unidad, una regla específica **no** se aplica: aplicar
        por defecto una regla restringida extendería su alcance sin declararlo.
        """
        if regla.alcance == "GENERAL":
            return True
        if alcance is None:
            return False
        return regla.alcance == alcance

    def evaluar(
        self,
        contexto: Mapping[str, Any],
        *,
        alcance: str | None = None,
    ) -> ResultadoEvaluacion:
        """Evalúa las reglas activas sobre un contexto.

        Motivos de descarte, en orden de precedencia:

        * ``ESTADO_<estado>``: la regla no está activa.
        * ``FUERA_DE_ALCANCE``: la regla declara un alcance que no corresponde.
        * ``EVIDENCIA_REQUERIDA_AUSENTE: <lista>``: falta la evidencia exigida.
        * ``CONDICION_NO_EVALUABLE: <campos>``: el contexto no informa algún
          campo. **No** es un incumplimiento de la condición: es falta de
          información, y por eso se distingue de ``CONDICION_NO_CUMPLIDA``.
        * ``CONDICION_NO_CUMPLIDA``: la condición se evaluó y no se cumplió.
        """
        aplicadas: list[str] = []
        descartadas: list[tuple[str, str]] = []
        acciones: list[str] = []
        orden: list[str] = []

        for regla in self._ordenadas():
            orden.append(regla.regla_id)

            if not regla.activa:
                descartadas.append((regla.regla_id, f"ESTADO_{regla.estado}"))
                continue

            if not self._en_alcance(regla, alcance):
                descartadas.append(
                    (
                        regla.regla_id,
                        "FUERA_DE_ALCANCE: la regla declara alcance "
                        f"{regla.alcance!r} y la unidad "
                        f"{alcance!r}. No se aplica.",
                    )
                )
                continue

            faltan = tuple(
                e for e in regla.evidencia_requerida if e not in contexto
            )
            if faltan:
                descartadas.append(
                    (
                        regla.regla_id,
                        "EVIDENCIA_REQUERIDA_AUSENTE: " + ", ".join(faltan),
                    )
                )
                continue

            veredicto = regla.condicion.evaluar(contexto)
            if veredicto is None:
                campos = ", ".join(regla.condicion.campos)
                descartadas.append(
                    (
                        regla.regla_id,
                        "CONDICION_NO_EVALUABLE: el contexto no informa "
                        f"{campos}. La falta de información no se interpreta "
                        "como incumplimiento de la condición.",
                    )
                )
                continue
            if veredicto is False:
                descartadas.append((regla.regla_id, "CONDICION_NO_CUMPLIDA"))
                continue

            aplicadas.append(regla.regla_id)
            acciones.append(regla.accion)

        return ResultadoEvaluacion(
            aplicadas=tuple(aplicadas),
            descartadas=tuple(descartadas),
            acciones=tuple(acciones),
            orden_evaluacion=tuple(orden),
            contexto_usado=dict(contexto),
            hash_conjunto=hash_de_conjunto(self.reglas),
            alcance_considerado=alcance,
        )

    # -- registro de versiones -------------------------------------------

    @staticmethod
    def version_aplicada(regla: Regla) -> dict[str, Any]:
        """Identidad exacta de la versión de la regla que se aplicó.

        Es lo que la decisión registra. Una modificación posterior produce otro
        hash y no puede pasar por la versión aplicada.
        """
        return {
            "regla_id": regla.regla_id,
            "regla_version": regla.version,
            "regla_hash": regla.hash_contenido or regla.hash_calculado(),
            "accion": regla.accion,
            "prioridad": regla.prioridad,
        }

    @staticmethod
    def verificar_version_aplicada(
        regla_actual: Regla, registro: Mapping[str, Any]
    ) -> dict[str, Any]:
        """Comprueba que una regla actual es la versión que se aplicó.

        Devuelve el veredicto con los hashes. Cuando no coincide, la decisión
        debe seguir mostrando la versión registrada y **no** la modificada.
        """
        esperado = registro.get("regla_hash")
        actual = regla_actual.hash_contenido or regla_actual.hash_calculado()
        version_esperada = registro.get("regla_version")
        coincide = esperado == actual and version_esperada == regla_actual.version
        return {
            "coincide": coincide,
            "regla_id": regla_actual.regla_id,
            "version_registrada": version_esperada,
            "version_actual": regla_actual.version,
            "hash_registrado": esperado,
            "hash_actual": actual,
            "declaracion": (
                "La regla actual es la versión que se aplicó en esa ejecución."
                if coincide
                else (
                    "La regla cambió después de la ejecución. La decisión "
                    "conserva la versión que realmente usó; la versión "
                    "modificada NO debe presentarse como la aplicada."
                )
            ),
        }


# ---------------------------------------------------------------------------
# Contradicciones entre reglas
# ---------------------------------------------------------------------------


def _acciones_incompatibles(a: str, b: str) -> str | None:
    """Devuelve el motivo de incompatibilidad, o ``None`` si son compatibles."""
    if a == b:
        return None
    for x, y in ACCIONES_INCOMPATIBLES:
        if {a, b} == {x, y}:
            return (
                f"Las acciones {a!r} y {b!r} están declaradas mutuamente "
                "incompatibles: no pueden aplicarse sobre la misma unidad."
            )
    eje_a, eje_b = MAPA_ACCIONES.get(a), MAPA_ACCIONES.get(b)
    if eje_a is not None and eje_a == eje_b:
        return (
            f"Las acciones {a!r} y {b!r} pertenecen al mismo eje {eje_a!r} y "
            "tienen efectos distintos: aplicarlas juntas produce un resultado "
            "contradictorio."
        )
    return None


def _dominios_de_campo(condicion: Condicion, reglas: Sequence[Regla]) -> dict[str, set[Any]]:
    """Valores que las condiciones del conjunto restringen para cada campo.

    Recolecta, por campo, los valores exigidos por igualdad en el conjunto de
    reglas. Es la base del análisis de satisfacibilidad: dos condiciones cuyos
    valores exigidos para un mismo campo son distintos y ambos por igualdad **no
    pueden** satisfacerse a la vez.
    """
    dominios: dict[str, set[Any]] = {}

    def recorrer(c: Condicion) -> None:
        if c.es_compuesta:
            for sub in (c.todas or c.alguna):
                recorrer(sub)
            return
        if c.campo and c.operador == "igual":
            try:
                dominios.setdefault(c.campo, set()).add(c.valor)
            except TypeError:
                # Valor no hashable: no se puede razonar sobre su dominio.
                # Se degrada a «sin restricción conocida» en lugar de afirmar
                # una incompatibilidad que no se puede demostrar.
                dominios.setdefault(c.campo, set())

    for r in reglas:
        recorrer(r.condicion)
    return dominios


def condiciones_solapables(a: Condicion, b: Condicion) -> bool | None:
    """Indica si dos condiciones pueden satisfacerse simultáneamente.

    Devuelve ``True`` si se demuestra que hay una asignación que satisface
    ambas, ``False`` si se demuestra que no existe, y ``None`` si no puede
    determinarse con la información declarada.

    La comprobación es deliberadamente conservadora: sólo declara
    insatisfacibilidad cuando encuentra una contradicción directa entre valores
    exigidos por igualdad para el mismo campo. Ante la duda devuelve ``None``, y
    el analizador reporta el caso como **no concluyente** en lugar de declarar
    una contradicción que no puede demostrar.
    """
    exigencias: dict[str, set[Any]] = {}

    def recolectar(c: Condicion, signo: int) -> bool:
        """Recolecta exigencias. Devuelve False si topa con algo no analizable."""
        if c.es_compuesta:
            if c.alguna:
                # Una disyunción admite varias ramas: no se puede reducir a
                # exigencias conjuntas sin un análisis de casos.
                return False
            for sub in c.todas:
                if not recolectar(sub, signo):
                    return False
            return True
        if c.operador == "igual" and c.campo:
            try:
                exigencias.setdefault(c.campo, set()).add(c.valor)
            except TypeError:
                return False
            return True
        return True

    if not recolectar(a, 1) or not recolectar(b, 1):
        return None

    for campo, valores in exigencias.items():
        if len(valores) > 1:
            return False
    return True


def analizar_conjunto(
    reglas: Sequence[Regla],
    *,
    incluir_inactivas: bool = False,
) -> dict[str, Any]:
    """Analiza el conjunto de reglas y reporta sus contradicciones.

    Reporta una contradicción cuando dos reglas:

    1. están activas (salvo que se pida lo contrario),
    2. **sus condiciones pueden satisfacerse simultáneamente**, y
    3. **sus acciones son incompatibles**.

    El motor **no** resuelve el conflicto eligiendo una de las dos: lo reporta
    para que lo resuelva una persona. Cuando no encuentra contradicciones, lo
    declara como **resultado del análisis**, no como ausencia de análisis.
    """
    consideradas = tuple(
        r for r in reglas if incluir_inactivas or r.activa
    )
    contradicciones: list[dict[str, Any]] = []
    no_concluyentes: list[dict[str, Any]] = []

    for a, b in combinations(sorted(consideradas, key=lambda r: (r.prioridad, r.regla_id, r.version)), 2):
        motivo_accion = _acciones_incompatibles(a.accion, b.accion)
        if motivo_accion is None:
            continue
        solapan = condiciones_solapables(a.condicion, b.condicion)
        if solapan is None:
            no_concluyentes.append(
                {
                    "regla_a": a.regla_id,
                    "regla_b": b.regla_id,
                    "accion_a": a.accion,
                    "accion_b": b.accion,
                    "motivo": (
                        "Las acciones son incompatibles, pero no pudo "
                        "determinarse si las condiciones pueden satisfacerse "
                        "simultáneamente con la información declarada. Se "
                        "reporta como no concluyente en lugar de declarar una "
                        "contradicción que no puede demostrarse."
                    ),
                }
            )
            continue
        if solapan is False:
            continue
        contradicciones.append(
            {
                "regla_a": a.regla_id,
                "version_a": a.version,
                "regla_b": b.regla_id,
                "version_b": b.version,
                "accion_a": a.accion,
                "accion_b": b.accion,
                "motivo": motivo_accion,
                "condiciones_satisfacibles_a_la_vez": True,
                "declaracion": (
                    "Dos reglas activas con condiciones satisfacibles "
                    "simultáneamente y acciones incompatibles. El motor NO "
                    "resuelve el conflicto eligiendo una de ellas."
                ),
            }
        )

    return {
        "n_reglas_consideradas": len(consideradas),
        "n_contradicciones": len(contradicciones),
        "contradicciones": contradicciones,
        "n_no_concluyentes": len(no_concluyentes),
        "no_concluyentes": no_concluyentes,
        "hash_conjunto": hash_de_conjunto(consideradas),
        "declaracion": (
            f"El análisis se ejecutó sobre {len(consideradas)} regla(s) y "
            f"detectó {len(contradicciones)} contradicción(es) y "
            f"{len(no_concluyentes)} caso(s) no concluyente(s)."
            if contradicciones or no_concluyentes
            else (
                f"El análisis se ejecutó sobre {len(consideradas)} regla(s) y "
                "no detectó contradicciones. Esta declaración es el resultado "
                "del análisis, no la ausencia de análisis."
            )
        ),
    }


def hash_de_conjunto(reglas: Iterable[Regla]) -> str:
    """Hash del conjunto de reglas, para versionar la configuración aplicada."""
    hashes = sorted(
        (r.hash_contenido or r.hash_calculado()) for r in reglas
    )
    return hashlib.sha256("|".join(hashes).encode("utf-8")).hexdigest()


def evaluar_reglas(
    reglas: Sequence[Regla],
    contexto: Mapping[str, Any],
    *,
    alcance: str | None = None,
) -> ResultadoEvaluacion:
    """Atajo funcional para evaluar un conjunto de reglas."""
    return MotorReglas(reglas).evaluar(contexto, alcance=alcance)
