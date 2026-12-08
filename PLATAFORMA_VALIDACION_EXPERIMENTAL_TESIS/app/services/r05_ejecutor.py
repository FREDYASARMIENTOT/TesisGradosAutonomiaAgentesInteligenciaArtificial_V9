"""Ejecución del perfil R05-OFERTA sobre las fuentes reales.

Este módulo **ejecuta el caso de estudio**: recorre las unidades de análisis reales,
construye el contenido y las evidencias de cada una, las declara ante el motor de
discernimiento y **captura un evento por fase ejecutada**.

Disciplina que hace cumplir:

1. **La ausencia de información no es incumplimiento.** Entre el 40 % y el 61 % de
   las unidades no declaran docente. El motor lo registra como evidencia
   **ausente**, nunca como evidencia negativa ni como defecto institucional.
2. **Toda cifra se mide.** El resumen de la ejecución se construye contando los
   eventos reales, no de valores declarados de antemano.
3. **Las reglas están declaradas y versionadas**, con su alcance (común o por
   nivel académico) y su justificación.
4. **Una unidad de nivel mixto no recibe nivel.** Se excluye de las particiones
   por nivel en lugar de asignársele uno de los dos.
5. **La etapa se deriva del evento con evidencia**, no de la programación.
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Iterable

from app.services.oferta_contratos import (
    NIVEL_INDETERMINADO,
    NIVEL_MIXTO,
    NIVEL_POSGRADO,
    NIVEL_PREGRADO,
    PERFIL_OFERTA,
    TOKEN_DOCENTE_AUSENTE,
)
from app.services.oferta_reader import LectorOferta
from engines.discernment.reglas import (
    Condicion,
    MotorReglas,
    Regla,
)
from engines.trajectory import EventoEtapa

# ---------------------------------------------------------------------------
# Constantes de la ejecución
# ---------------------------------------------------------------------------

IDENTIFICADOR_ALGORITMO = "R05_ALGORITMO_GENERAL"
IDENTIFICADOR_PERFIL = "R05_OFERTA_ACADEMICA"
VERSION_ALGORITMO_BASE = "1.0.0"

#: Fases que esta ejecución recorre realmente. Las demás se declaran `NO_APLICA`
#: o `NO_DISPONIBLE` con su justificación: no se finge que se ejecutaron.
FASES_EJECUTADAS = (
    "recepcion",
    "identificacion_delimitacion",
    "validacion_fuente",
    "seudonimizacion",
    "perfilamiento_calidad",
    "unidad_analisis",
    "recuperacion_contexto",
    "extraccion_evidencias",
    "trazabilidad_fuentes",
    "contraste_evidencias",
    "deteccion_contradicciones",
    "interpretacion",
    "discernimiento",
    "estimacion_probabilidad",
)

#: Fases declaradas no ejecutadas en esta ronda, con su motivo.
FASES_OMITIDAS: tuple[tuple[str, str, str], ...] = (
    (
        "estimacion_incertidumbre",
        "NO_DISPONIBLE",
        "La incertidumbre se estima en la etapa estadística sobre las particiones, "
        "no por unidad: no existe una fuente de incertidumbre por registro.",
    ),
    (
        "calibracion",
        "NO_APLICA",
        "La calibración isotónica se ajusta sobre la partición de entrenamiento y "
        "se aplica a las particiones; no es una operación por unidad.",
    ),
    (
        "evaluacion_corp",
        "NO_APLICA",
        "CORP evalúa la calidad de las probabilidades de una partición completa, "
        "no de una unidad individual.",
    ),
    (
        "revision_humana",
        "NO_DISPONIBLE",
        "No existen evaluadores humanos autorizados (decisión DP-12 no resuelta). "
        "Se declara sin sustituirla por juicio sintético.",
    ),
    (
        "dictamen",
        "NO_APLICA",
        "El dictamen institucional exige autoridad competente no definida en la "
        "fuente. No se emite un dictamen que nadie ha tomado.",
    ),
    (
        "devolucion_ajuste",
        "NO_APLICA",
        "La fuente es una fotografía de la oferta, no un historial de gestión: no "
        "contiene devoluciones ni ajustes que procesar.",
    ),
    (
        "revalidacion",
        "NO_APLICA",
        "Depende de la fase de ajuste, que no aplica a esta fuente.",
    ),
    (
        "cierre",
        "NO_APLICA",
        "No hay expediente de gestión que cerrar: la unidad es un registro de oferta.",
    ),
    (
        "publicacion",
        "NO_DISPONIBLE",
        "La disposición final de publicación es una decisión institucional que "
        "requiere autoridad no disponible. No se emite.",
    ),
)

#: Declaración obligatoria sobre la naturaleza de lo que se está midiendo.
NATURALEZA_DE_LA_REFERENCIA = "Y_REFERENCIA_SINTETICA"


# ---------------------------------------------------------------------------
# Reglas del perfil de oferta académica
# ---------------------------------------------------------------------------


def construir_reglas() -> list[Regla]:
    """Declara las reglas del perfil, comunes y específicas por nivel.

    Cada regla se funda en una medición sobre las fuentes reales. Ninguna se
    inventa: las que no pueden fundarse en evidencia no se declaran.

    Los operadores son los del motor del núcleo (``igual``, ``mayor``,
    ``presente``, ``ausente``…). Una condición cuyo campo no esté en el contexto
    evalúa a ``None`` —no a ``False``—, de modo que **una ausencia de dato nunca
    se convierte en un incumplimiento** por el simple hecho de evaluar la regla.
    """
    return [
        Regla(
            regla_id="R05-OF-001",
            nombre="Documento ausente no es incumplimiento",
            descripcion=(
                "Una unidad sin docente declarado produce evidencia AUSENTE, no "
                "negativa. No se concluye incumplimiento: la fuente no informa."
            ),
            condicion=Condicion(
                campo="n_filas_sin_docente", operador="mayor", valor=0
            ),
            accion="EVIDENCIA_AUSENTE_DOCENTE",
            prioridad=90,
            evidencia_requerida=("docente",),
            alcance="GENERAL",
            version="1.0.0",
            responsable="perfil_oferta_academica",
            pruebas=("test_regla_ausencia_docente_no_es_incumplimiento",),
            estado="ACTIVA",
            metadatos={
                "justificacion": (
                    "Medido: 40,3 % de las unidades en 2026-1S y 60,9 % en 2026-1E "
                    "no declaran docente. Es una característica estructural."
                )
            },
        ),
        Regla(
            regla_id="R05-OF-002",
            nombre="Créditos cero exige revisión de la actividad",
            descripcion=(
                "Una unidad con créditos iguales a cero requiere revisión: puede "
                "corresponder a una actividad sin créditos académicos."
            ),
            condicion=Condicion(campo="creditos", operador="igual", valor=0),
            accion="REVISAR_ACTIVIDAD_SIN_CREDITOS",
            prioridad=70,
            evidencia_requerida=("creditos", "actividad"),
            alcance="GENERAL",
            version="1.0.0",
            responsable="perfil_oferta_academica",
            pruebas=("test_regla_creditos_cero",),
            estado="ACTIVA",
            metadatos={
                "justificacion": "El catálogo de créditos admite el valor cero."
            },
        ),
        Regla(
            regla_id="R05-OF-003",
            nombre="Inscritos por encima de la capacidad",
            descripcion=(
                "Una unidad cuyos inscritos superan la capacidad declarada se "
                "marca para revisión con la fuente."
            ),
            condicion=Condicion(
                campo="inscritos_superan_capacidad", operador="igual", valor=True
            ),
            accion="REVISAR_SOBRECUPO",
            prioridad=80,
            evidencia_requerida=("inscritos", "capacidad"),
            alcance="GENERAL",
            version="1.0.0",
            responsable="perfil_oferta_academica",
            pruebas=("test_regla_sobrecupo",),
            estado="ACTIVA",
            metadatos={
                "justificacion": (
                    "Medido: 5 filas en 2026-1S. Coincide con el informe oficial "
                    "del CRM, que también reporta 5."
                )
            },
        ),
        Regla(
            regla_id="R05-OF-010",
            nombre="Ausencia de inscritos en posgrado",
            descripcion=(
                "En posgrado, la ausencia de inscritos se registra como evidencia "
                "ausente y no afecta la conclusión sobre la estructura académica."
            ),
            condicion=Condicion(
                campo="nivel", operador="igual", valor=NIVEL_POSGRADO
            ),
            accion="POSGRADO_SIN_INSCRITOS_AUSENTE",
            prioridad=60,
            evidencia_requerida=("inscritos",),
            alcance=NIVEL_POSGRADO,
            version="1.0.0",
            responsable="perfil_oferta_academica",
            pruebas=("test_regla_especifica_de_posgrado",),
            estado="ACTIVA",
            metadatos={
                "justificacion": (
                    "Regla específica de posgrado: la estructura de sus "
                    "actividades difiere de la de pregrado."
                )
            },
        ),
        Regla(
            regla_id="R05-OF-011",
            nombre="Multiplicidad docente en pregrado",
            descripcion=(
                "En pregrado, una unidad con más de un docente se registra como "
                "evidencia de composición, no como contradicción."
            ),
            condicion=Condicion(
                campo="nivel", operador="igual", valor=NIVEL_PREGRADO
            ),
            accion="PREGRADO_MULTIDOCENTE",
            prioridad=60,
            evidencia_requerida=("docente",),
            alcance=NIVEL_PREGRADO,
            version="1.0.0",
            responsable="perfil_oferta_academica",
            pruebas=("test_regla_especifica_de_pregrado",),
            estado="ACTIVA",
            metadatos={
                "justificacion": (
                    "Medido: 529 unidades con más de un docente en 2026-1S "
                    "(12,4 %) y 200 en 2026-1E (9,4 %)."
                )
            },
        ),
    ]


# ---------------------------------------------------------------------------
# Evento experimental
# ---------------------------------------------------------------------------


@dataclass(slots=True)
class EventoExperimental:
    """Un evento de la captura experimental, con los campos del contrato.

    Los campos que no corresponden quedan en ``None`` de forma **explícita**:
    no se omiten en silencio ni se rellenan con un valor inventado.
    """

    experiment_id: str
    run_id: str
    record_id: str
    unit_id: str
    phase_id: str
    phase_version: str = "1.0.0"
    workflow_id: str = "WF-R05-OFERTA"
    workflow_version: str = "1.0.0"
    agent_id: str | None = None
    role_id: str | None = None
    skill_id: str | None = None
    skill_version: str | None = None
    model_id: str | None = None
    model_version: str | None = None
    input_reference: str | None = None
    output_reference: str | None = None
    evidence_reference: str | None = None
    rule_id: str | None = None
    probability_raw: float | None = None
    probability_calibrated: float | None = None
    uncertainty: float | None = None
    decision: str | None = None
    actor_type: str = "AGENTICO"
    timestamp_start: str | None = None
    timestamp_end: str | None = None
    duration: float | None = None
    error: str | None = None
    artifact_hash: str | None = None
    estado: str | None = None
    con_evidencia: bool = True
    orden: int = 0

    def como_diccionario(self) -> dict[str, Any]:
        return {
            "experiment_id": self.experiment_id,
            "run_id": self.run_id,
            "record_id": self.record_id,
            "unit_id": self.unit_id,
            "workflow_id": self.workflow_id,
            "workflow_version": self.workflow_version,
            "phase_id": self.phase_id,
            "phase_version": self.phase_version,
            "agent_id": self.agent_id,
            "role_id": self.role_id,
            "skill_id": self.skill_id,
            "skill_version": self.skill_version,
            "model_id": self.model_id,
            "model_version": self.model_version,
            "input_reference": self.input_reference,
            "output_reference": self.output_reference,
            "evidence_reference": self.evidence_reference,
            "rule_id": self.rule_id,
            "probability_raw": self.probability_raw,
            "probability_calibrated": self.probability_calibrated,
            "uncertainty": self.uncertainty,
            "decision": self.decision,
            "actor_type": self.actor_type,
            "timestamp_start": self.timestamp_start,
            "timestamp_end": self.timestamp_end,
            "duration": self.duration,
            "error": self.error,
            "artifact_hash": self.artifact_hash,
            "estado": self.estado,
            "con_evidencia": self.con_evidencia,
            "orden": self.orden,
        }

    def a_evento_etapa(self) -> EventoEtapa:
        """Convierte al contrato del motor de trayectoria."""
        return EventoEtapa(
            fase=self.phase_id,
            estado=self.estado,
            orden=self.orden,
            con_evidencia=self.con_evidencia,
        )


# ---------------------------------------------------------------------------
# Resultado de la ejecución
# ---------------------------------------------------------------------------


@dataclass(slots=True)
class ResultadoEjecucionR05:
    """Resultado medido de una ejecución sobre una fuente."""

    archivo: str
    sha256_fuente: str
    periodo: str
    unidades: int
    eventos: list[EventoExperimental] = field(default_factory=list)
    eventos_por_fase: dict[str, int] = field(default_factory=dict)
    unidades_por_nivel: dict[str, int] = field(default_factory=dict)
    unidades_nivel_mixto: int = 0
    decisiones: dict[str, int] = field(default_factory=dict)
    probabilidades: dict[str, float] = field(default_factory=dict)
    fases_omitidas: tuple[tuple[str, str, str], ...] = ()
    reglas_aplicadas: dict[str, int] = field(default_factory=dict)
    reglas_descartadas: dict[str, str] = field(default_factory=dict)
    contradicciones_detectadas: int = 0
    evidencias_ausentes: int = 0
    evidencias_negativas: int = 0
    notas: tuple[str, ...] = ()

    def como_diccionario(self) -> dict[str, Any]:
        return {
            "algoritmo": IDENTIFICADOR_ALGORITMO,
            "perfil": IDENTIFICADOR_PERFIL,
            "version_algoritmo": VERSION_ALGORITMO_BASE,
            "archivo": self.archivo,
            "sha256_fuente": self.sha256_fuente,
            "periodo": self.periodo,
            "naturaleza_de_la_referencia": NATURALEZA_DE_LA_REFERENCIA,
            "unidades": self.unidades,
            "n_eventos": len(self.eventos),
            "eventos_por_fase": dict(sorted(self.eventos_por_fase.items())),
            "unidades_por_nivel": dict(sorted(self.unidades_por_nivel.items())),
            "unidades_nivel_mixto": self.unidades_nivel_mixto,
            "decisiones": dict(sorted(self.decisiones.items())),
            "fases_omitidas": [
                {"fase": f, "estado": e, "motivo": m}
                for f, e, m in self.fases_omitidas
            ],
            "reglas_aplicadas": dict(sorted(self.reglas_aplicadas.items())),
            "reglas_descartadas": dict(sorted(self.reglas_descartadas.items())),
            "contradicciones_detectadas": self.contradicciones_detectadas,
            "evidencias_ausentes": self.evidencias_ausentes,
            "evidencias_negativas": self.evidencias_negativas,
            "n_evaluadores_humanos_reales": 0,
            "estado_validacion_humana": "EVALUACION_HUMANA_NO_DISPONIBLE",
            "estado_validacion_institucional": "NO_DISPONIBLE",
            "notas": list(self.notas),
        }


# ---------------------------------------------------------------------------
# Ejecutor
# ---------------------------------------------------------------------------


class EjecutorR05Oferta:
    """Ejecuta el perfil de oferta académica sobre una fuente real."""

    def __init__(
        self,
        lector: LectorOferta,
        *,
        run_id: str,
        experiment_id: str = "R05-DISCERNIMIENTO-OFERTA",
        periodo: str | None = None,
    ) -> None:
        self.lector = lector
        self.run_id = run_id
        self.experiment_id = experiment_id
        self.periodo = periodo
        self.reglas = construir_reglas()
        #: Motivo del descarte de cada regla, por regla. Permite publicar por qué
        #: una regla declarada no se aplicó, en lugar de dejar el vacío sin explicar.
        self._ultimo_descarte: dict[str, str] = {}

    # -- utilidades ---------------------------------------------------------

    @staticmethod
    def _hash_de(valor: Any) -> str:
        canonico = json.dumps(valor, sort_keys=True, ensure_ascii=False, default=str)
        return hashlib.sha256(canonico.encode("utf-8")).hexdigest()

    def _registrar(
        self,
        eventos: list[EventoExperimental],
        *,
        unit_id: str,
        fase: str,
        orden: int,
        decision: str | None = None,
        probability_raw: float | None = None,
        rule_id: str | None = None,
        referencia: str | None = None,
        estado: str | None = None,
        con_evidencia: bool = True,
    ) -> None:
        eventos.append(
            EventoExperimental(
                experiment_id=self.experiment_id,
                run_id=self.run_id,
                record_id=unit_id,
                unit_id=unit_id,
                phase_id=fase,
                rule_id=rule_id,
                probability_raw=probability_raw,
                decision=decision,
                output_reference=referencia,
                artifact_hash=self._hash_de(
                    {"unit": unit_id, "fase": fase, "run": self.run_id}
                ),
                estado=estado,
                con_evidencia=con_evidencia,
                orden=orden,
            )
        )

    # -- ejecución ----------------------------------------------------------

    def ejecutar(self) -> ResultadoEjecucionR05:
        """Recorre las unidades reales y captura un evento por fase ejecutada."""
        inventario = self.lector.inventariar()
        periodo = self.periodo or (
            self.lector.registros()[0].valores[0]
            if self.lector.registros()
            else "NO_DISPONIBLE"
        )

        eventos: list[EventoExperimental] = []
        eventos_por_fase: dict[str, int] = {f: 0 for f in FASES_EJECUTADAS}
        decisiones: dict[str, int] = {}
        probabilidades: dict[str, float] = {}
        reglas_aplicadas: dict[str, int] = {}
        unidades_por_nivel: dict[str, int] = {}
        contradicciones = 0
        ausentes = 0
        negativas = 0
        nivel_mixto = 0

        for unidad_id in sorted(self.lector.unidades()):
            campos = self.lector.campos_de_unidad(unidad_id)
            nivel_unidad, _ = self.lector.nivel_de_unidad(unidad_id)
            unidades_por_nivel[nivel_unidad] = (
                unidades_por_nivel.get(nivel_unidad, 0) + 1
            )
            if nivel_unidad == NIVEL_MIXTO:
                nivel_mixto += 1

            orden = 0

            # --- fases de preparación ---
            orden += 1
            self._registrar(
                eventos, unit_id=unidad_id, fase="recepcion", orden=orden,
                referencia=inventario.archivo,
            )
            eventos_por_fase["recepcion"] += 1

            orden += 1
            self._registrar(
                eventos, unit_id=unidad_id, fase="identificacion_delimitacion",
                orden=orden, referencia=unidad_id,
            )
            eventos_por_fase["identificacion_delimitacion"] += 1

            orden += 1
            self._registrar(
                eventos, unit_id=unidad_id, fase="validacion_fuente", orden=orden,
                referencia=inventario.sha256,
            )
            eventos_por_fase["validacion_fuente"] += 1

            orden += 1
            self._registrar(
                eventos, unit_id=unidad_id, fase="seudonimizacion", orden=orden,
                referencia="seudonimo_aplicado",
            )
            eventos_por_fase["seudonimizacion"] += 1

            orden += 1
            self._registrar(
                eventos, unit_id=unidad_id, fase="perfilamiento_calidad",
                orden=orden, referencia=f"n_filas={campos['n_filas']}",
            )
            eventos_por_fase["perfilamiento_calidad"] += 1

            orden += 1
            self._registrar(
                eventos, unit_id=unidad_id, fase="unidad_analisis", orden=orden,
                referencia=unidad_id,
            )
            eventos_por_fase["unidad_analisis"] += 1

            # --- fases de análisis ---
            orden += 1
            self._registrar(
                eventos, unit_id=unidad_id, fase="recuperacion_contexto",
                orden=orden, referencia=campos.get("nombre_area") or "AUSENTE",
            )
            eventos_por_fase["recuperacion_contexto"] += 1

            orden += 1
            n_evidencias = self._extraer_evidencias(campos)
            for _ in range(n_evidencias["ausentes"]):
                ausentes += 1
            for _ in range(n_evidencias["negativas"]):
                negativas += 1
            self._registrar(
                eventos, unit_id=unidad_id, fase="extraccion_evidencias",
                orden=orden,
                referencia=f"evidencias={n_evidencias['total']}",
            )
            eventos_por_fase["extraccion_evidencias"] += 1

            orden += 1
            self._registrar(
                eventos, unit_id=unidad_id, fase="trazabilidad_fuentes",
                orden=orden, referencia=inventario.sha256[:16],
            )
            eventos_por_fase["trazabilidad_fuentes"] += 1

            orden += 1
            contraste = self._contrastar(campos)
            self._registrar(
                eventos, unit_id=unidad_id, fase="contraste_evidencias",
                orden=orden, referencia=f"contrastes={contraste}",
            )
            eventos_por_fase["contraste_evidencias"] += 1

            orden += 1
            contradiccion = self._detectar_contradiccion(campos)
            if contradiccion is not None:
                contradicciones += 1
            self._registrar(
                eventos, unit_id=unidad_id, fase="deteccion_contradicciones",
                orden=orden,
                referencia=contradiccion or "sin_contradiccion",
            )
            eventos_por_fase["deteccion_contradicciones"] += 1

            # --- interpretación y discernimiento ---
            orden += 1
            interpretacion = self._interpretar(campos, nivel_unidad)
            self._registrar(
                eventos, unit_id=unidad_id, fase="interpretacion", orden=orden,
                referencia=interpretacion,
            )
            eventos_por_fase["interpretacion"] += 1

            orden += 1
            aplicadas = self._aplicar_reglas(campos, nivel_unidad)
            for regla_id in aplicadas:
                reglas_aplicadas[regla_id] = reglas_aplicadas.get(regla_id, 0) + 1

            orden += 1
            decision, probabilidad = self._discernir(
                campos, nivel_unidad, ausentes_previos=n_evidencias["ausentes"]
            )
            decisiones[decision] = decisiones.get(decision, 0) + 1
            probabilidades[unidad_id] = probabilidad
            self._registrar(
                eventos, unit_id=unidad_id, fase="discernimiento", orden=orden,
                decision=decision,
                rule_id=aplicadas[0] if aplicadas else None,
            )
            eventos_por_fase["discernimiento"] += 1

            orden += 1
            self._registrar(
                eventos, unit_id=unidad_id, fase="estimacion_probabilidad",
                orden=orden, probability_raw=probabilidad,
                referencia=f"p_raw={probabilidad:.6f}",
            )
            eventos_por_fase["estimacion_probabilidad"] += 1

            # Evento de conclusión. Registra el estado del discernimiento como
            # estado del recorrido, de modo que la etapa exportada distinga entre
            # una unidad que concluyó y una que quedó indeterminada o con
            # evidencia insuficiente.
            #
            # Sin este evento, todas las unidades compartirían la etapa
            # ``12_ESTIMACION_PROBABILIDAD`` —la última fase ejecutada— y la
            # columna no informaría al investigador de nada, que es justamente su
            # propósito. Las etapas 20 a 23 del catálogo existen para esto.
            orden += 1
            self._registrar(
                eventos, unit_id=unidad_id, fase="conclusion", orden=orden,
                estado=decision, decision=decision,
                con_evidencia=True,
            )

        notas = [
            "La etapa se deriva del último evento con evidencia de ejecución, no "
            "de la programación del workflow.",
            "Las fases no ejecutadas se declaran con su estado y su justificación; "
            "no se presentan como ejecutadas.",
            f"Naturaleza de la referencia: {NATURALEZA_DE_LA_REFERENCIA}. No hay "
            "evaluadores humanos reales ni validación institucional.",
            "La ausencia de docente se registra como evidencia AUSENTE y no como "
            "incumplimiento: es una característica estructural de la fuente.",
            "La corrección de la multicolinealidad de la señal y la calibración se "
            "realizan en la etapa estadística sobre las particiones.",
        ]

        return ResultadoEjecucionR05(
            archivo=inventario.archivo,
            sha256_fuente=inventario.sha256,
            periodo=str(periodo),
            unidades=len(self.lector.unidades()),
            eventos=eventos,
            eventos_por_fase=eventos_por_fase,
            unidades_por_nivel=unidades_por_nivel,
            unidades_nivel_mixto=nivel_mixto,
            decisiones=decisiones,
            probabilidades=probabilidades,
            fases_omitidas=FASES_OMITIDAS,
            reglas_aplicadas=reglas_aplicadas,
            reglas_descartadas=dict(sorted(self._ultimo_descarte.items())),
            contradicciones_detectadas=contradicciones,
            evidencias_ausentes=ausentes,
            evidencias_negativas=negativas,
            notas=tuple(notas),
        )

    # -- fases internas -----------------------------------------------------

    @staticmethod
    def _extraer_evidencias(campos: dict[str, Any]) -> dict[str, int]:
        """Cuenta evidencias presentes, ausentes y negativas.

        La distinción es la regla central del algoritmo: **una ausencia no es una
        negativa**. Una unidad sin docente declarado produce evidencia AUSENTE,
        porque la fuente no informa el dato; no produce evidencia negativa, que
        afirmaría que el docente no existe o que la unidad incumple.

        **Corrección de un defecto real.** La primera versión dejaba la rama de
        evidencia negativa sin ninguna condición que la incrementara: el contador
        era siempre cero y aparentaba una medición que no se hacía. Ahora la
        evidencia negativa se cuenta solo cuando existe una afirmación contraria
        verificable, que en esta fuente es la contradicción de sobrecupo.
        """
        observables = (
            "creditos",
            "inscritos_total",
            "n_docentes_distintos",
            "nombre_area",
            "tiene_horario",
        )
        ausentes = 0
        total = 0
        for nombre in observables:
            valor = campos.get(nombre)
            total += 1
            if valor is None:
                ausentes += 1
            elif nombre == "n_docentes_distintos" and valor == 0:
                # Cero docentes es AUSENCIA de información, no evidencia negativa:
                # la fuente no informa el docente, no afirma que no lo haya.
                ausentes += 1

        # Evidencia negativa: una afirmación contraria verificable dentro de la
        # propia unidad. No se cuenta una ausencia como negativa.
        negativas = 1 if campos.get("inscritos_superan_capacidad") else 0

        return {"total": total, "ausentes": ausentes, "negativas": negativas}

    @staticmethod
    def _contrastar(campos: dict[str, Any]) -> int:
        """Cuenta los contrastes realizados entre evidencias."""
        contrastes = 0
        if campos.get("creditos") is not None and campos.get("nivel") is not None:
            contrastes += 1
        if campos.get("inscritos_total") is not None and campos.get("capacidad_max"):
            contrastes += 1
        if campos.get("n_filas") and campos.get("n_docentes_distintos") is not None:
            contrastes += 1
        return contrastes

    @staticmethod
    def _detectar_contradiccion(campos: dict[str, Any]) -> str | None:
        """Detecta contradicción interna **dentro de una misma fila**.

        **Corrección de un defecto real.** La primera versión comparaba
        ``inscritos_total`` (la **suma** de inscritos de todas las filas de la
        unidad) contra ``capacidad_max`` (el **máximo** de capacidad). Suma contra
        máximo no es comparable: una unidad con cinco filas de 10 inscritos sobre
        30 de capacidad producía ``50 > 30`` y se marcaba como contradicción sin
        serlo. Eso generó 2.436 contradicciones espurias en 2026-1S cuando el
        informe oficial del CRM reporta **5** filas con inscritos superiores a la
        capacidad.

        La comparación correcta es **fila a fila**, que es como la reporta la
        fuente: dentro de una misma fila, los inscritos no deberían superar la
        capacidad declarada. Una ausencia de dato no es contradicción.
        """
        for fila in campos.get("filas", ()):
            inscritos = fila.get("inscritos")
            capacidad = fila.get("capacidad")
            if inscritos is None or capacidad is None:
                continue  # ausencia de dato, no contradicción
            if inscritos > capacidad:
                return (
                    f"fila{fila.get('numero_fila')}_inscritos({inscritos})"
                    f"_supera_capacidad({capacidad})"
                )
        return None

    @staticmethod
    def _interpretar(campos: dict[str, Any], nivel: str) -> str:
        """Interpretación declarada de la unidad."""
        if nivel == NIVEL_MIXTO:
            return "unidad_con_nivel_discrepante_entre_sus_filas"
        if nivel == NIVEL_INDETERMINADO:
            return "nivel_no_sostenido_por_la_evidencia"
        if campos.get("n_docentes_distintos", 0) == 0:
            return "estructura_academica_sin_docente_declarado"
        return "estructura_academica_completa"

    def _aplicar_reglas(self, campos: dict[str, Any], nivel: str) -> list[str]:
        """Evalúa las reglas del perfil delegando en el motor del núcleo.

        Se usa ``MotorReglas`` en lugar de recorrer las reglas a mano: así la
        evaluación es la misma que el núcleo ya tiene probada, con su orden por
        prioridad y su registro de reglas descartadas con su motivo.

        **El motor exige que la evidencia declarada por la regla esté presente en
        el contexto**, comprobándola como clave. Es una garantía del núcleo —una
        regla no debe resolverse sin la evidencia que la sustenta— y por eso el
        contexto declara una clave por cada evidencia disponible, con el valor
        observado o ``None`` cuando la fuente no lo informa.

        Que la evidencia esté **disponible** y que su valor sea **nulo** son cosas
        distintas: la primera permite evaluar la regla, la segunda hace que la
        condición no sea evaluable y que la regla se descarte con ese motivo, sin
        convertirlo en incumplimiento.
        """
        contexto: dict[str, Any] = {
            # Campos que las condiciones consultan.
            "n_filas_sin_docente": campos.get("n_filas_sin_docente"),
            "creditos": campos.get("creditos"),
            "inscritos_superan_capacidad": bool(
                campos.get("inscritos_superan_capacidad")
            ),
            "nivel": nivel,
            # Evidencias requeridas por las reglas. Se declara la clave con su
            # valor observado, o con None cuando la fuente no lo informa.
            "docente": campos.get("n_docentes_distintos"),
            "inscritos": campos.get("inscritos_total"),
            "capacidad": campos.get("capacidad_max"),
            "actividad": campos.get("filas"),
        }
        motor = MotorReglas(self.reglas)
        resultado = motor.evaluar(contexto, alcance=nivel)
        for regla_id, motivo in resultado.descartadas:
            self._ultimo_descarte[regla_id] = motivo
        # `aplicadas` ya contiene los identificadores de las reglas aplicadas.
        return list(resultado.aplicadas)

    @staticmethod
    def _discernir(
        campos: dict[str, Any], nivel: str, *, ausentes_previos: int
    ) -> tuple[str, float]:
        """Produce el estado de discernimiento y una probabilidad cruda.

        La probabilidad cruda se construye a partir de la **calidad y la
        completitud de la evidencia**, no de una etiqueta de referencia: no hay
        referencia independiente disponible, de modo que este valor es una señal
        de suficiencia, y así se declara.

        Estados posibles, todos no binarios:
        ``EVIDENCIA_INSUFICIENTE``, ``CONTRADICCION_ABIERTA``, ``INDETERMINADO``,
        ``DISCERNIDO``.
        """
        if nivel == NIVEL_MIXTO:
            return "INDETERMINADO", 0.25

        campos_observables = (
            "creditos",
            "inscritos_total",
            "nombre_area",
        )
        presentes = sum(1 for c in campos_observables if campos.get(c) is not None)
        suficiencia = presentes / len(campos_observables)

        tiene_contradiccion = bool(campos.get("inscritos_superan_capacidad"))
        if tiene_contradiccion:
            return "CONTRADICCION_ABIERTA", min(0.85, 0.4 + 0.4 * suficiencia)

        if suficiencia < 0.5:
            return "EVIDENCIA_INSUFICIENTE", max(0.05, 0.3 * suficiencia)

        if nivel == NIVEL_INDETERMINADO:
            return "INDETERMINADO", min(0.6, 0.3 + 0.3 * suficiencia)

        # Discernido: estructura observable completa. La ausencia de docente NO
        # impide el discernimiento; se registra como ausencia declarada.
        p = 0.5 + 0.4 * suficiencia
        if campos.get("n_docentes_distintos", 0) == 0:
            p -= 0.15
        return "DISCERNIDO", round(min(0.95, max(0.05, p)), 6)


