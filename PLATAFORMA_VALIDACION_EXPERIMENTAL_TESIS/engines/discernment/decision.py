"""Motor de decisión y gestor de rúbricas.

Este módulo cierra el discernimiento: convierte evidencias, contraste,
contradicciones y razonamiento en un **estado de discernimiento** y, cuando
corresponde, en una **decisión con justificación**.

Regla central —separación de las naturalezas de conclusión—. Toda conclusión se
etiqueta según lo que la respalda:

===============  ====================================================
Naturaleza       Qué la respalda
===============  ====================================================
``HECHO_OBSERVADO``                  observación directa registrada
``EVIDENCIA_DOCUMENTADA``            documento con procedencia
``INFERENCIA_ALGORITMO``             cómputo del motor
``PROBABILIDAD_ESTIMADA``            estimación numérica
``INCERTIDUMBRE``                    medida de la dispersión
``CONTRADICCION``                    conflicto entre evidencias
``INFORMACION_INSUFICIENTE``         ausencia de respaldo
``DECISION_HUMANA``                  intervención de una persona
``DECISION_INSTITUCIONAL_VERIFICADA`` acto institucional comprobado
===============  ====================================================

Un resultado producido por el motor se etiqueta ``INFERENCIA_ALGORITMO`` y
**nunca** se presenta como hecho observado ni como decisión institucional. Una
aprobación institucional que no se pudo verificar **no** se etiqueta
``DECISION_INSTITUCIONAL_VERIFICADA``: permanece como inferencia y se declara la
falta de verificación.

La revisión humana se registra como evento independiente que **nunca** sobrescribe
el resultado del agente: el estado del agente y la decisión humana conviven.
"""

from __future__ import annotations

import hashlib
from dataclasses import dataclass, field
from typing import Any, Mapping, Sequence

from .contratos import (
    CATEGORIAS_NATURALEZA_CONOCIDAS,
    Argumento,
    Contradiccion,
    ErrorDeDiscernimiento,
    Evidencia,
    NaturalezaConclusion,
    SalidaDiscernimiento,
)

__all__ = [
    "ESTADOS_DISCERNIMIENTO",
    "GestorRubricas",
    "MotorDecision",
    "ResultadoDecision",
    "Rubrica",
    "evento_revision_humana",
]


#: Estados de discernimiento del motor. Deliberadamente **no** hay un estado
#: «cumple»: el motor no declara cumplimiento institucional, declara su propio
#: grado de respaldo. La institutionalización verificada exige un acto
#: institucional comprobado, que este motor no puede fabricar.
ESTADOS_DISCERNIMIENTO: tuple[str, ...] = (
    "SOSTENIDO",
    "SOSTENIDO_CON_OBJECIONES",
    "CONTRADICTORIO",
    "INDETERMINADO",
    "EVIDENCIA_INSUFICIENTE",
    "NO_EVALUABLE",
)

#: Estados que afirman respaldo suficiente para una decisión.
_ESTADOS_CON_RESPALDO: frozenset[str] = frozenset({"SOSTENIDO", "SOSTENIDO_CON_OBJECIONES"})


# ---------------------------------------------------------------------------
# Rúbricas
# ---------------------------------------------------------------------------


@dataclass(frozen=True, slots=True)
class Rubrica:
    """Rúbrica de decisión: los umbrales y categorías que el perfil declara.

    La rúbrica vive en el perfil, no en el núcleo: qué categorías existen y qué
    umbral separa una de otra es una decisión de dominio. El núcleo sólo aplica
    la rúbrica que recibe.

    ``umbrales`` asocia cada categoría con el **nivel ordinal mínimo** de
    suficiencia que la habilita. La escala del nivel es la de
    ``razonamiento.ESCALA_SUFICIENCIA``: ``0`` = ``EVIDENCIA_INSUFICIENTE``,
    ``1`` = ``SUFICIENCIA_BAJA``, ``2`` = ``SUFICIENCIA_MEDIA``,
    ``3`` = ``SUFICIENCIA_ALTA``. Se elige una escala ordinal y no una
    probabilidad porque el nivel de suficiencia es ordinal: convertirlo a un
    número continuo sugeriría una precisión que no tiene.

    ``version`` y ``hash_contenido`` permiten que una ejecución declare **qué**
    rúbrica aplicó. Una rúbrica modificada después de una ejecución no debe
    mostrarse como la aplicada.
    """

    rubrica_id: str
    nombre: str
    categorias: tuple[str, ...]
    umbrales: Mapping[str, int]
    descripcion: str = ""
    version: str = "1.0.0"
    criterio_suficiencia: str = "nivel_suficiencia"
    requiere_revision_humana: bool = False
    hash_contenido: str | None = None

    def __post_init__(self) -> None:
        if not self.rubrica_id:
            raise ErrorDeDiscernimiento("Rubrica exige rubrica_id")
        if not self.categorias:
            raise ErrorDeDiscernimiento(
                f"La rúbrica {self.rubrica_id!r} no declara categorías: sin "
                "categorías no hay nada que decidir."
            )
        duplicadas = _duplicados(self.categorias)
        if duplicadas:
            raise ErrorDeDiscernimiento(
                f"La rúbrica {self.rubrica_id!r} repite categorías: {duplicadas}."
            )
        for nombre, valor in self.umbrales.items():
            if not isinstance(valor, int) or isinstance(valor, bool):
                raise ErrorDeDiscernimiento(
                    f"El umbral {nombre!r} de la rúbrica {self.rubrica_id!r} "
                    "debe ser un nivel ordinal entero (0 a 3); se recibió "
                    f"{valor!r}. El nivel de suficiencia es ordinal y no se "
                    "expresa como probabilidad."
                )
            if not 0 <= valor <= 3:
                raise ErrorDeDiscernimiento(
                    f"El umbral {nombre!r} de la rúbrica {self.rubrica_id!r} "
                    f"debe estar entre 0 y 3 (niveles de suficiencia); se "
                    f"recibió {valor!r}."
                )
            if nombre not in self.categorias:
                raise ErrorDeDiscernimiento(
                    f"La rúbrica {self.rubrica_id!r} declara un umbral para "
                    f"{nombre!r}, que no está entre sus categorías. Un umbral "
                    "sin categoría no se aplicaría nunca."
                )

    def hash_calculado(self) -> str:
        """Hash de contenido de la rúbrica, estable y reproducible.

        Incluye el nombre y la descripción: aunque no cambien la decisión,
        cambiar el nombre de una rúbrica ya aplicada altera lo que la ejecución
        declara haber usado, y el hash debe detectarlo.
        """
        material = "|".join(
            (
                self.rubrica_id,
                self.version,
                self.nombre,
                self.descripcion,
                ",".join(self.categorias),
                ",".join(f"{k}={v!r}" for k, v in sorted(self.umbrales.items())),
                self.criterio_suficiencia,
                str(self.requiere_revision_humana),
            )
        )
        return hashlib.sha256(material.encode("utf-8")).hexdigest()

    def como_diccionario(self) -> dict[str, Any]:
        return {
            "rubrica_id": self.rubrica_id,
            "nombre": self.nombre,
            "categorias": list(self.categorias),
            "umbrales": dict(self.umbrales),
            "descripcion": self.descripcion,
            "version": self.version,
            "criterio_suficiencia": self.criterio_suficiencia,
            "requiere_revision_humana": self.requiere_revision_humana,
            "hash_contenido": self.hash_contenido or self.hash_calculado(),
        }


def _duplicados(valores: Sequence[str]) -> list[str]:
    vistos: set[str] = set()
    repetidos: list[str] = []
    for v in valores:
        if v in vistos and v not in repetidos:
            repetidos.append(v)
        vistos.add(v)
    return repetidos


class GestorRubricas:
    """Registro de rúbricas versionadas.

    Una rúbrica usada en una ejecución **no se sobrescribe**: publicar una
    versión nueva con el mismo identificador crea una entrada distinta y la
    anterior permanece consultable, de modo que una ejecución pasada sigue
    declarando la rúbrica que realmente aplicó.
    """

    def __init__(self) -> None:
        self._por_clave: dict[tuple[str, str], Rubrica] = {}

    def registrar(self, rubrica: Rubrica) -> Rubrica:
        """Registra una rúbrica y devuelve su versión con hash fijado."""
        clave = (rubrica.rubrica_id, rubrica.version)
        registrada = Rubrica(
            rubrica_id=rubrica.rubrica_id,
            nombre=rubrica.nombre,
            categorias=rubrica.categorias,
            umbrales=dict(rubrica.umbrales),
            descripcion=rubrica.descripcion,
            version=rubrica.version,
            criterio_suficiencia=rubrica.criterio_suficiencia,
            requiere_revision_humana=rubrica.requiere_revision_humana,
            hash_contenido=rubrica.hash_calculado(),
        )
        existente = self._por_clave.get(clave)
        if existente is not None and existente.hash_contenido != registrada.hash_contenido:
            raise ErrorDeDiscernimiento(
                f"La rúbrica {rubrica.rubrica_id!r} versión "
                f"{rubrica.version!r} ya existe con otro contenido. Una rúbrica "
                "usada no se modifica en silencio: publique una versión nueva."
            )
        self._por_clave[clave] = registrada
        return registrada

    def obtener(self, rubrica_id: str, version: str | None = None) -> Rubrica:
        """Recupera una rúbrica por identificador y versión.

        Sin versión devuelve la más alta registrada. Si no existe, falla: **no**
        devuelve una rúbrica por omisión, porque aplicarla produciría una
        decisión con umbrales que nadie declaró.
        """
        candidatas = [
            r for (rid, _v), r in self._por_clave.items() if rid == rubrica_id
        ]
        if not candidatas:
            raise ErrorDeDiscernimiento(
                f"No hay rúbrica registrada con identificador {rubrica_id!r}. "
                "No se aplica ninguna rúbrica por omisión."
            )
        if version is None:
            return max(candidatas, key=lambda r: r.version)
        for r in candidatas:
            if r.version == version:
                return r
        raise ErrorDeDiscernimiento(
            f"La rúbrica {rubrica_id!r} no tiene versión {version!r}. "
            f"Versiones registradas: {sorted(r.version for r in candidatas)}."
        )

    def versiones(self, rubrica_id: str) -> tuple[str, ...]:
        """Versiones registradas de una rúbrica, ordenadas."""
        return tuple(
            sorted(v for (rid, v) in self._por_clave if rid == rubrica_id)
        )

    def como_diccionario(self) -> dict[str, Any]:
        return {
            "n_rubricas": len(self._por_clave),
            "entradas": [
                r.como_diccionario()
                for _clave, r in sorted(self._por_clave.items())
            ],
        }


# ---------------------------------------------------------------------------
# Resultado de decisión
# ---------------------------------------------------------------------------


@dataclass(frozen=True, slots=True)
class ResultadoDecision:
    """Decisión del motor con su justificación y su naturaleza declarada."""

    estado_discernimiento: str
    decision: str | None
    justificacion: str
    naturaleza: NaturalezaConclusion
    categoria: str | None = None
    rubrica_id: str | None = None
    rubrica_version: str | None = None
    rubrica_hash: str | None = None
    nivel_suficiencia: str | None = None
    contradicciones_abiertas: tuple[str, ...] = ()
    requiere_revision_humana: bool = False
    motivos: tuple[str, ...] = ()
    puede_decidir: bool = False

    def __post_init__(self) -> None:
        if self.estado_discernimiento not in ESTADOS_DISCERNIMIENTO:
            raise ErrorDeDiscernimiento(
                f"Estado de discernimiento desconocido: "
                f"{self.estado_discernimiento!r}. "
                f"Válidos: {ESTADOS_DISCERNIMIENTO}."
            )
        if self.naturaleza not in CATEGORIAS_NATURALEZA_CONOCIDAS:
            raise ErrorDeDiscernimiento(
                f"Naturaleza de conclusión desconocida: {self.naturaleza!r}."
            )
        if self.decision is not None and not self.justificacion:
            raise ErrorDeDiscernimiento(
                "Una decisión exige justificación."
            )

    @property
    def es_inferencia(self) -> bool:
        """Indica si la conclusión es una inferencia del motor.

        Es el caso normal: el motor **no** produce hechos observados ni
        decisiones institucionales verificadas.
        """
        return self.naturaleza == "INFERENCIA_ALGORITMO"

    def como_diccionario(self) -> dict[str, Any]:
        return {
            "estado_discernimiento": self.estado_discernimiento,
            "decision": self.decision,
            "justificacion": self.justificacion,
            "naturaleza": self.naturaleza,
            "categoria": self.categoria,
            "rubrica_id": self.rubrica_id,
            "rubrica_version": self.rubrica_version,
            "rubrica_hash": self.rubrica_hash,
            "nivel_suficiencia": self.nivel_suficiencia,
            "contradicciones_abiertas": list(self.contradicciones_abiertas),
            "requiere_revision_humana": self.requiere_revision_humana,
            "motivos": list(self.motivos),
            "puede_decidir": self.puede_decidir,
            "es_inferencia": self.es_inferencia,
        }


# ---------------------------------------------------------------------------
# Revisión humana
# ---------------------------------------------------------------------------


def evento_revision_humana(
    *,
    salida_del_agente: SalidaDiscernimiento,
    revisor_id: str,
    decision_humana: str,
    justificacion: str,
    discrepa: bool,
) -> dict[str, Any]:
    """Registra la intervención humana como evento **independiente**.

    El evento **no** modifica la salida del agente. Devuelve ambos objetos
    separados para que la capa que persiste registre el evento como una fila
    nueva y nunca como una actualización (el proyecto tiene tablas append-only
    con disparador ``ABORT`` ante ``UPDATE``).

    ``discrepa`` no decide nada: sólo declara si la persona se apartó del
    resultado del agente, para que la comparación sea posible.
    """
    if not revisor_id:
        raise ErrorDeDiscernimiento(
            "La revisión humana exige identificar al revisor: una intervención "
            "anónima no es auditable."
        )
    if not justificacion:
        raise ErrorDeDiscernimiento(
            "La revisión humana exige justificación: una decisión humana sin "
            "motivo no es explicable."
        )
    return {
        "tipo_evento": "REVISION_HUMANA",
        "salida_agente_id": salida_del_agente.salida_id,
        "unidad_id": salida_del_agente.unidad_id,
        "resultado_agente": {
            "estado_discernimiento": salida_del_agente.estado_discernimiento,
            "decision": salida_del_agente.decision,
            "naturaleza": salida_del_agente.naturaleza,
        },
        "revisor_id": revisor_id,
        "decision_humana": decision_humana,
        "justificacion": justificacion,
        "discrepa_del_agente": discrepa,
        "naturaleza": "DECISION_HUMANA",
        "sobrescribe_resultado_agente": False,
        "declaracion": (
            "La intervención humana se registra como evento independiente y NO "
            "sobrescribe el resultado del agente. Ambos resultados se "
            "conservan y se comparan; sustituir uno por otro destruiría la "
            "evidencia del desacuerdo."
        ),
    }


# ---------------------------------------------------------------------------
# Motor de decisión
# ---------------------------------------------------------------------------


class MotorDecision:
    """Produce el estado de discernimiento, la decisión y su justificación."""

    def __init__(self, rubricas: GestorRubricas | None = None) -> None:
        self.rubricas = rubricas or GestorRubricas()

    # -- estado ----------------------------------------------------------

    @staticmethod
    def determinar_estado(
        *,
        evidencias: Sequence[Evidencia],
        argumentos_a_favor: Sequence[Argumento],
        argumentos_en_contra: Sequence[Argumento],
        contradicciones: Sequence[Contradiccion] = (),
        nivel_suficiencia: str | None = None,
        es_evaluable: bool = True,
    ) -> tuple[str, tuple[str, ...]]:
        """Determina el estado de discernimiento y sus motivos.

        Precedencia, de más restrictiva a menos:

        1. ``NO_EVALUABLE``: la unidad no es evaluable (sin contenido, sin
           enunciados, fuera de alcance). No se confunde con insuficiencia.
        2. ``EVIDENCIA_INSUFICIENTE``: no hay evidencia que sostenga conclusión.
        3. ``CONTRADICTORIO``: hay contradicciones abiertas.
        4. ``SOSTENIDO_CON_OBJECIONES``: hay respaldo y también objeciones
           conservadas.
        5. ``SOSTENIDO``: hay respaldo y ninguna objeción.
        """
        motivos: list[str] = []

        if not es_evaluable:
            motivos.append(
                "La unidad no es evaluable con los datos disponibles. Se "
                "declara NO_EVALUABLE, que no es lo mismo que insuficiencia de "
                "evidencia: aquí el motor no pudo siquiera evaluar."
            )
            return "NO_EVALUABLE", tuple(motivos)

        abiertas = [c for c in contradicciones if not c.resuelta]
        sostiene = [e for e in evidencias if e.sostiene_conclusion]
        ausentes = [e for e in evidencias if e.es_ausencia]

        if nivel_suficiencia == "EVIDENCIA_INSUFICIENTE" or not sostiene:
            motivos.append(
                f"Evidencia que sostiene conclusión: {len(sostiene)}. "
                f"Ausencias declaradas: {len(ausentes)}. La falta de "
                "información no demuestra falsedad ni incumplimiento; el "
                "resultado es información insuficiente y así se declara."
            )
            return "EVIDENCIA_INSUFICIENTE", tuple(motivos)

        if not argumentos_a_favor:
            motivos.append(
                "Hay evidencia que sostiene una conclusión, pero ningún "
                "argumento la conecta con el enunciado."
            )
            return "EVIDENCIA_INSUFICIENTE", tuple(motivos)

        if abiertas:
            motivos.append(
                f"{len(abiertas)} contradicción(es) sin resolver. El motor no "
                "elige entre las evidencias enfrentadas; la decisión queda "
                "marcada como contradictoria."
            )
            return "CONTRADICTORIO", tuple(motivos)

        if argumentos_en_contra:
            motivos.append(
                f"Hay respaldo suficiente y {len(argumentos_en_contra)} "
                "argumento(s) en contra conservados en la salida."
            )
            return "SOSTENIDO_CON_OBJECIONES", tuple(motivos)

        motivos.append(
            "La evidencia sostiene la conclusión y no se registraron objeciones "
            "ni contradicciones."
        )
        return "SOSTENIDO", tuple(motivos)

    # -- decisión --------------------------------------------------------

    def decidir(
        self,
        *,
        unidad_id: str,
        evidencias: Sequence[Evidencia],
        argumentos_a_favor: Sequence[Argumento],
        argumentos_en_contra: Sequence[Argumento],
        contradicciones: Sequence[Contradiccion] = (),
        nivel_suficiencia: str | None = None,
        rubrica_id: str | None = None,
        rubrica_version: str | None = None,
        categoria_declarada: str | None = None,
        es_evaluable: bool = True,
        verificacion_institucional: Mapping[str, Any] | None = None,
    ) -> ResultadoDecision:
        """Produce la decisión con su justificación y su naturaleza.

        Regla de naturaleza: el motor etiqueta su resultado como
        ``INFERENCIA_ALGORITMO``. Sólo se etiqueta
        ``DECISION_INSTITUCIONAL_VERIFICADA`` cuando llega una
        ``verificacion_institucional`` que **declara haber sido comprobada** y
        trae su referencia. Una aprobación sin verificación se queda como
        inferencia y el motivo lo dice.
        """
        estado, motivos_estado = self.determinar_estado(
            evidencias=evidencias,
            argumentos_a_favor=argumentos_a_favor,
            argumentos_en_contra=argumentos_en_contra,
            contradicciones=contradicciones,
            nivel_suficiencia=nivel_suficiencia,
            es_evaluable=es_evaluable,
        )
        motivos: list[str] = list(motivos_estado)

        rubrica: Rubrica | None = None
        if rubrica_id is not None:
            rubrica = self.rubricas.obtener(rubrica_id, rubrica_version)

        categoria = categoria_declarada
        if categoria is None and rubrica is not None:
            categoria = self._categoria_por_umbral(
                rubrica=rubrica, nivel_suficiencia=nivel_suficiencia, contexto=motivos
            )

        abiertas = tuple(c.contradiccion_id for c in contradicciones if not c.resuelta)
        puede_decidir = estado in _ESTADOS_CON_RESPALDO

        decision: str | None
        if not puede_decidir:
            decision = None
            motivos.append(
                "No se emite decisión: el estado de discernimiento no alcanza "
                "el respaldo mínimo. Emitirla produciría una decisión no "
                "sustentada."
            )
        elif categoria is None:
            decision = None
            motivos.append(
                "No se emite decisión: no hay categoría declarada y ninguna "
                "rúbrica la produjo. No se aplica una categoría por omisión."
            )
        else:
            decision = categoria

        naturaleza: NaturalezaConclusion
        verificada = bool(
            verificacion_institucional
            and verificacion_institucional.get("verificada") is True
            and verificacion_institucional.get("referencia")
        )
        if verificada and decision is not None:
            naturaleza = "DECISION_INSTITUCIONAL_VERIFICADA"
        elif estado == "EVIDENCIA_INSUFICIENTE":
            naturaleza = "INFORMACION_INSUFICIENTE"
        elif estado == "CONTRADICTORIO":
            naturaleza = "CONTRADICCION"
        else:
            naturaleza = "INFERENCIA_ALGORITMO"

        if verificacion_institucional and not verificada:
            motivos.append(
                "Se recibió una alegación de decisión institucional sin "
                "verificación comprobable. NO se etiqueta como decisión "
                "institucional verificada: permanece como inferencia del "
                "algoritmo."
            )

        justificacion = self._redactar_justificacion(
            unidad_id=unidad_id,
            estado=estado,
            decision=decision,
            categoria=categoria,
            rubrica=rubrica,
            naturaleza=naturaleza,
            motivos=motivos,
            n_favor=len(argumentos_a_favor),
            n_contra=len(argumentos_en_contra),
            abiertas=abiertas,
            nivel_suficiencia=nivel_suficiencia,
        )

        return ResultadoDecision(
            estado_discernimiento=estado,
            decision=decision,
            justificacion=justificacion,
            naturaleza=naturaleza,
            categoria=categoria,
            rubrica_id=rubrica.rubrica_id if rubrica else None,
            rubrica_version=rubrica.version if rubrica else None,
            rubrica_hash=(rubrica.hash_contenido or rubrica.hash_calculado())
            if rubrica
            else None,
            nivel_suficiencia=nivel_suficiencia,
            contradicciones_abiertas=abiertas,
            requiere_revision_humana=bool(rubrica and rubrica.requiere_revision_humana),
            motivos=tuple(motivos),
            puede_decidir=puede_decidir and decision is not None,
        )

    @staticmethod
    def _categoria_por_umbral(
        *,
        rubrica: Rubrica,
        nivel_suficiencia: str | None,
        contexto: Sequence[str],
    ) -> str | None:
        """Aplica los umbrales declarados por la rúbrica.

        Devuelve la categoría con el **umbral más exigente** que el nivel
        alcanzado satisface. El desempate se resuelve por el orden declarado en
        ``rubrica.categorias``, no por el orden del diccionario de umbrales: así
        el resultado no depende de cómo se escribió el perfil.

        Sin un criterio aplicable devuelve ``None``: **no** elige la primera
        categoría. Una categoría elegida por omisión sería una decisión que
        nadie declaró.
        """
        criterio = rubrica.criterio_suficiencia
        if criterio != "nivel_suficiencia":
            return None
        if nivel_suficiencia is None:
            return None
        orden = (
            "EVIDENCIA_INSUFICIENTE",
            "SUFICIENCIA_BAJA",
            "SUFICIENCIA_MEDIA",
            "SUFICIENCIA_ALTA",
        )
        if nivel_suficiencia not in orden:
            return None
        indice = orden.index(nivel_suficiencia)

        candidatas = [
            (rubrica.umbrales[nombre], posicion, nombre)
            for posicion, nombre in enumerate(rubrica.categorias)
            if nombre in rubrica.umbrales and indice >= rubrica.umbrales[nombre]
        ]
        if not candidatas:
            return None
        # El umbral más alto; a igualdad, la categoría declarada primero.
        return max(candidatas, key=lambda c: (c[0], -c[1]))[2]

    @staticmethod
    def _redactar_justificacion(
        *,
        unidad_id: str,
        estado: str,
        decision: str | None,
        categoria: str | None,
        rubrica: Rubrica | None,
        naturaleza: str,
        motivos: Sequence[str],
        n_favor: int,
        n_contra: int,
        abiertas: Sequence[str],
        nivel_suficiencia: str | None,
    ) -> str:
        partes = [
            f"Unidad {unidad_id!r}: estado de discernimiento {estado}.",
            f"Naturaleza de la conclusión: {naturaleza}.",
            f"Suficiencia: {nivel_suficiencia or 'no declarada'}.",
            f"Argumentos a favor: {n_favor}; en contra conservados: {n_contra}.",
        ]
        if abiertas:
            partes.append(
                f"Contradicciones abiertas: {list(abiertas)}. No se resolvieron "
                "por elección del motor."
            )
        if rubrica is not None:
            partes.append(
                f"Rúbrica aplicada: {rubrica.rubrica_id!r} versión "
                f"{rubrica.version!r} (hash "
                f"{(rubrica.hash_contenido or rubrica.hash_calculado())[:16]})."
            )
        else:
            partes.append(
                "No se aplicó rúbrica: la decisión no declara umbrales de "
                "rúbrica."
            )
        if decision is None:
            partes.append(
                "No se emitió decisión."
                + (
                    f" La categoría declarada era {categoria!r}."
                    if categoria
                    else ""
                )
            )
        else:
            partes.append(f"Decisión emitida: {decision!r}.")
        partes.extend(motivos)
        return " ".join(partes)

    # -- salida ----------------------------------------------------------

    def construir_salida(
        self,
        *,
        salida_id: str,
        unidad_id: str,
        contenido_id: str | None,
        fuente_id: str | None,
        resultado: ResultadoDecision,
        evidencias: Sequence[Evidencia] = (),
        argumentos_a_favor: Sequence[Argumento] = (),
        argumentos_en_contra: Sequence[Argumento] = (),
        contradicciones: Sequence[Contradiccion] = (),
        interpretacion: str | None = None,
        fases: Sequence[Any] = (),
        procedencia: Mapping[str, Any] | None = None,
        probabilidad: float | None = None,
        incertidumbre: float | None = None,
        hash_artefactos: Mapping[str, str] | None = None,
        metadatos: Mapping[str, Any] | None = None,
    ) -> SalidaDiscernimiento:
        """Ensambla la salida completa del núcleo.

        ``procedencia`` aporta regla, skill, rol, agente, modelo y versión de
        configuración. Los elementos que no lleguen quedan en ``None`` y la
        salida los declara no disponibles con su motivo; no se completan con
        valores inferidos.
        """
        proc = dict(procedencia or {})
        return SalidaDiscernimiento(
            salida_id=salida_id,
            unidad_id=unidad_id,
            contenido_id=contenido_id,
            fuente_id=fuente_id,
            naturaleza=resultado.naturaleza,
            estado_discernimiento=resultado.estado_discernimiento,
            interpretacion=interpretacion,
            argumentos_a_favor=tuple(argumentos_a_favor),
            argumentos_en_contra=tuple(argumentos_en_contra),
            evidencias=tuple(evidencias),
            contradicciones=tuple(contradicciones),
            nivel_suficiencia=resultado.nivel_suficiencia,
            probabilidad=probabilidad,
            incertidumbre=incertidumbre,
            decision=resultado.decision,
            justificacion=resultado.justificacion,
            regla_id=proc.get("regla_id"),
            regla_version=proc.get("regla_version"),
            regla_hash=proc.get("regla_hash"),
            skill_id=proc.get("skill_id"),
            rol_ejecutor=proc.get("rol_ejecutor"),
            agente_id=proc.get("agente_id"),
            modelo_id=proc.get("modelo_id"),
            modelo_version=proc.get("modelo_version"),
            version_configuracion=proc.get("version_configuracion"),
            perfil_id=proc.get("perfil_id"),
            perfil_version=proc.get("perfil_version"),
            perfil_hash=proc.get("perfil_hash"),
            fases=tuple(fases),
            hash_artefactos=dict(hash_artefactos or {}),
            metadatos=dict(metadatos or {}),
        )
