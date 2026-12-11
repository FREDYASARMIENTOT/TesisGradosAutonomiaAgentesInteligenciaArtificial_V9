"""Reglas de los cuatro roles institucionales simulados (R06).

Cada rol tiene responsabilidad, evidencias consultables, reglas aplicables,
decisiones posibles, condiciones de devolución o escalamiento, probabilidad,
justificación y registro de incertidumbre — todo declarado por separado.

Principio que este módulo hace cumplir: **los cuatro roles no deciden lo mismo**.
Cada uno consulta evidencias distintas, aplica reglas distintas y puede discrepar
del anterior. Un desacuerdo no es un fallo del simulador: es el fenómeno que se
quiere observar.

Fundamento de las probabilidades. Cada parámetro declara su origen:

* ``OBSERVADA`` — medido directamente sobre la fuente real.
* ``DOCUMENTADA`` — proviene de un procedimiento institucional descrito en los
  informes del CRM disponibles en ``10_RefeConten``.
* ``PARAMETRICA`` — fijado por configuración del experimento. **Nunca** se presenta
  como una tasa histórica real.

Todas las probabilidades son parámetros declarados, no tasas observadas. Se
publican como tales en todo artefacto.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Sequence

import numpy as np

from .contratos import (
    DEC_APROBAR,
    DEC_APROBAR_CON_OBSERVACIONES,
    DEC_DEVOLVER,
    DEC_INDETERMINADO,
    DEC_PENDIENTE,
    DEC_RECHAZAR,
    ROL_AUTORIDAD,
    ROL_COORDINADOR,
    ROL_REGISTRO,
    ROL_SECRETARIA,
    EvidenciaSimulada,
    ReglaSimulacion,
)

# ---------------------------------------------------------------------------
# Declaración de reglas por rol
# ---------------------------------------------------------------------------


def reglas_del_simulador() -> list[ReglaSimulacion]:
    """Declara todas las reglas de los cuatro roles, con su fundamento."""
    return [
        # --- Coordinador académico ---
        ReglaSimulacion(
            regla_id="SIM-CO-001",
            rol=ROL_COORDINADOR,
            nombre="Propuesta sin docente declarado",
            descripcion=(
                "La unidad no declara docente. El coordinador propone con "
                "observación de completitud: la ausencia no es incumplimiento."
            ),
            fundamento="OBSERVADA",
            justificacion=(
                "Medido: 40,27 % de las unidades de 2026-1S y 60,86 % de 2026-1E "
                "no declaran docente. Es una condición estructural de la fuente."
            ),
            parametros={"p_observacion": 0.72},
        ),
        ReglaSimulacion(
            regla_id="SIM-CO-002",
            rol=ROL_COORDINADOR,
            nombre="Estructura académica completa",
            descripcion=(
                "La unidad declara créditos, inscritos, área y docente. El "
                "coordinador propone sin observaciones."
            ),
            fundamento="OBSERVADA",
            justificacion="Estructura observable completa en la fuente.",
            parametros={"p_limpia": 0.88},
        ),
        ReglaSimulacion(
            regla_id="SIM-CO-003",
            rol=ROL_COORDINADOR,
            nombre="Créditos iguales a cero",
            descripcion=(
                "La unidad declara cero créditos: puede ser una actividad sin "
                "créditos académicos. El coordinador solicita ajuste."
            ),
            fundamento="DOCUMENTADA",
            justificacion=(
                "El catálogo de créditos admite el valor cero; una actividad sin "
                "créditos requiere revisión de su naturaleza."
            ),
            parametros={"p_devolucion": 0.55},
        ),
        ReglaSimulacion(
            regla_id="SIM-CO-004",
            rol=ROL_COORDINADOR,
            nombre="Multiplicidad docente",
            descripcion=(
                "Más de un docente en la unidad: composición declarada, no "
                "contradicción."
            ),
            fundamento="OBSERVADA",
            justificacion=(
                "Medido: 529 unidades multidocente en 2026-1S (12,4 %) y 200 en "
                "2026-1E (9,4 %)."
            ),
            parametros={"p_observacion": 0.65},
        ),
        ReglaSimulacion(
            regla_id="SIM-CO-005",
            rol=ROL_COORDINADOR,
            nombre="Sin horario ni aula declarados",
            descripcion=(
                "La unidad no declara horario ni aula. La propuesta de oferta "
                "queda incompleta para publicación."
            ),
            fundamento="OBSERVADA",
            justificacion="La fuente informa horario y aula por fila de actividad.",
            parametros={"p_observacion": 0.70},
        ),
        # --- Secretaría académica ---
        ReglaSimulacion(
            regla_id="SIM-SA-001",
            rol=ROL_SECRETARIA,
            nombre="Correspondencia con el plan de estudios",
            descripcion=(
                "La unidad declara créditos y área: se verifica correspondencia "
                "con la estructura académica."
            ),
            fundamento="DOCUMENTADA",
            justificacion=(
                "El procedimiento de oferta exige verificar la correspondencia "
                "con el plan de estudios antes de recomendar aprobación."
            ),
            parametros={"p_favorable": 0.86},
        ),
        ReglaSimulacion(
            regla_id="SIM-SA-002",
            rol=ROL_SECRETARIA,
            nombre="Nivel académico no sostenido por la evidencia",
            descripcion=(
                "La fuente no permite sostener el nivel académico. Secretaría "
                "solicita aclaración."
            ),
            fundamento="OBSERVADA",
            justificacion=(
                "Medido: 4.030 de 4.274 unidades de 2026-1S quedan "
                "INDETERMINADO por nivel. No hay columna de nivel fiable."
            ),
            parametros={"p_aclaracion": 0.42},
        ),
        ReglaSimulacion(
            regla_id="SIM-SA-003",
            rol=ROL_SECRETARIA,
            nombre="Nivel académico mixto entre filas",
            descripcion=(
                "Las filas de la unidad declaran niveles distintos. Secretaría "
                "no puede recomendar aprobación sin resolver la discrepancia."
            ),
            fundamento="OBSERVADA",
            justificacion=(
                "Medido: 3 unidades de nivel mixto en 2026-1S y 8 en 2026-1E."
            ),
            parametros={"p_devolucion": 0.90},
        ),
        ReglaSimulacion(
            regla_id="SIM-SA-004",
            rol=ROL_SECRETARIA,
            nombre="Estructura de créditos coherente",
            descripcion=(
                "Créditos presentes y mayores que cero: la estructura académica "
                "es verificable."
            ),
            fundamento="DOCUMENTADA",
            justificacion="Verificación de créditos y estructura académica.",
            parametros={"p_favorable": 0.90},
        ),
        ReglaSimulacion(
            regla_id="SIM-SA-005",
            rol=ROL_SECRETARIA,
            nombre="Créditos en cero con nivel identificado",
            descripcion=(
                "La unidad declara cero créditos. La estructura es verificable "
                "pero la carga académica no: Secretaría recomienda con reserva."
            ),
            fundamento="DOCUMENTADA",
            justificacion=(
                "El catálogo admite créditos en cero para actividades sin carga "
                "académica, lo que exige verificar la naturaleza de la actividad "
                "antes de recomendar."
            ),
            parametros={"p_favorable": 0.48},
        ),
        ReglaSimulacion(
            regla_id="SIM-SA-006",
            rol=ROL_SECRETARIA,
            nombre="Créditos no informados por la fuente",
            descripcion=(
                "La fuente no informa créditos. La ausencia se declara y no "
                "permite verificar la estructura académica."
            ),
            fundamento="OBSERVADA",
            justificacion=(
                "La ausencia de un dato no es un incumplimiento: es ausencia de "
                "información, y así se registra."
            ),
            parametros={"p_favorable": 0.45},
        ),
        # --- Registro y Control ---
        ReglaSimulacion(
            regla_id="SIM-RC-001",
            rol=ROL_REGISTRO,
            nombre="Inscritos por encima de la capacidad",
            descripcion=(
                "Dentro de una fila, los inscritos superan la capacidad "
                "declarada. Es una inconsistencia administrativa verificable."
            ),
            fundamento="OBSERVADA",
            justificacion=(
                "Medido: 5 filas con inscritos > capacidad en 2026-1S, "
                "coincidente con el informe oficial del CRM."
            ),
            parametros={"p_observacion": 0.95, "p_devolucion": 0.80},
        ),
        ReglaSimulacion(
            regla_id="SIM-RC-002",
            rol=ROL_REGISTRO,
            nombre="Consistencia de los registros publicados",
            descripcion=(
                "Los campos obligatorios del registro están presentes y son "
                "coherentes entre sí."
            ),
            fundamento="DOCUMENTADA",
            justificacion=(
                "Verificación de la coherencia de los datos publicados antes de "
                "su consolidación."
            ),
            parametros={"p_favorable": 0.84},
        ),
        ReglaSimulacion(
            regla_id="SIM-RC-003",
            rol=ROL_REGISTRO,
            nombre="Inscritos ausentes en posgrado",
            descripcion=(
                "La unidad de posgrado no declara inscritos. Se registra como "
                "evidencia ausente, no como inconsistencia."
            ),
            fundamento="DOCUMENTADA",
            justificacion=(
                "La estructura de actividades de posgrado difiere de la de "
                "pregrado y la ausencia de inscritos no es una inconsistencia."
            ),
            parametros={"p_favorable": 0.78},
        ),
        ReglaSimulacion(
            regla_id="SIM-RC-004",
            rol=ROL_REGISTRO,
            nombre="Sin inscritos declarados en pregrado",
            descripcion=(
                "La unidad de pregrado no declara inscritos: la oferta no "
                "registra uso operativo en el momento del corte."
            ),
            fundamento="PARAMETRICA",
            justificacion=(
                "Parámetro del experimento. Registro y Control observa la "
                "ausencia de inscritos sin calificarla de incumplimiento."
            ),
            parametros={"p_observacion": 0.55},
        ),
        # --- Autoridad competente ---
        ReglaSimulacion(
            regla_id="SIM-AU-001",
            rol=ROL_AUTORIDAD,
            nombre="Dos recomendaciones favorables concordantes",
            descripcion=(
                "Secretaría y Registro recomiendan sin observaciones. La "
                "autoridad aprueba."
            ),
            fundamento="DOCUMENTADA",
            justificacion=(
                "La autoridad decide sobre las recomendaciones recibidas, pero "
                "no aprueba de forma automática."
            ),
            parametros={"p_aprobar": 0.90, "p_observaciones": 0.08},
        ),
        ReglaSimulacion(
            regla_id="SIM-AU-002",
            rol=ROL_AUTORIDAD,
            nombre="Recomendaciones favorables con observaciones",
            descripcion=(
                "Los roles previos recomiendan con observaciones. La autoridad "
                "aprueba con observaciones o devuelve."
            ),
            fundamento="DOCUMENTADA",
            justificacion=(
                "Una observación no resuelta puede motivar devolución para ajuste."
            ),
            parametros={"p_observaciones": 0.62, "p_devolucion": 0.24},
        ),
        ReglaSimulacion(
            regla_id="SIM-AU-003",
            rol=ROL_AUTORIDAD,
            nombre="Inconsistencia administrativa verificable",
            descripcion=(
                "Existe una inconsistencia de sobrecupo verificada. La autoridad "
                "devuelve para ajuste."
            ),
            fundamento="OBSERVADA",
            justificacion=(
                "El sobrecupo es una afirmación contraria verificable dentro de la "
                "propia unidad."
            ),
            parametros={"p_devolucion": 0.78, "p_rechazo": 0.10},
        ),
        ReglaSimulacion(
            regla_id="SIM-AU-004",
            rol=ROL_AUTORIDAD,
            nombre="Recomendación de devolución de un rol previo",
            descripcion=(
                "Al menos un rol previo devolvió la unidad. La autoridad devuelve "
                "o mantiene pendiente: no aprueba contra el criterio técnico."
            ),
            fundamento="DOCUMENTADA",
            justificacion=(
                "La autoridad no debe aprobar automáticamente porque los demás "
                "actores hayan recomendado aprobar."
            ),
            parametros={"p_devolucion": 0.58, "p_pendiente": 0.30},
        ),
        ReglaSimulacion(
            regla_id="SIM-AU-005",
            rol=ROL_AUTORIDAD,
            nombre="Expediente sin evidencia suficiente",
            descripcion=(
                "La unidad no reúne evidencia para sostener una decisión. La "
                "autoridad mantiene pendiente."
            ),
            fundamento="PARAMETRICA",
            justificacion=(
                "No se emite una decisión que la evidencia no sostiene: se "
                "mantiene pendiente de información."
            ),
            parametros={"p_pendiente": 0.70},
        ),
        ReglaSimulacion(
            regla_id="SIM-AU-006",
            rol=ROL_AUTORIDAD,
            nombre="Desacuerdo entre roles previos",
            descripcion=(
                "Secretaría y Registro no coinciden. La autoridad ejerce criterio "
                "propio y puede apartarse de la recomendación mayoritaria."
            ),
            fundamento="PARAMETRICA",
            justificacion=(
                "El desacuerdo moderado entre roles es el fenómeno observado; se "
                "modela con probabilidad propia de la autoridad."
            ),
            parametros={"p_aprobar": 0.48, "p_observaciones": 0.24,
                        "p_devolucion": 0.18, "p_pendiente": 0.10},
        ),
    ]


# ---------------------------------------------------------------------------
# Helpers de decisión
# ---------------------------------------------------------------------------


@dataclass(frozen=True, slots=True)
class SalidaRol:
    """Resultado interno de evaluar un rol: decisión, probabilidad e incertidumbre."""

    decision: str
    probabilidad: float
    incertidumbre: float
    justificacion: str
    reglas: tuple[str, ...]
    evidencias: tuple[str, ...]
    metadatos: dict[str, Any]


def _elegir(
    rng: np.random.Generator, opciones: Sequence[tuple[str, float]]
) -> tuple[str, float]:
    """Elige una categoría según pesos declarados y devuelve (categoría, prob.).

    ``probabilidad_decision`` es la probabilidad **de la categoría elegida**, no
    una probabilidad de éxito. Se publica como tal y así se interpreta.
    """
    total = sum(max(0.0, w) for _, w in opciones)
    if total <= 0:
        raise ValueError("Las opciones de decisión deben sumar un peso positivo")
    cats = [c for c, _ in opciones]
    pesos = np.asarray([max(0.0, w) / total for _, w in opciones], dtype=float)
    idx = int(rng.choice(len(cats), p=pesos))
    return cats[idx], float(pesos[idx])


def _incertidumbre(p: float) -> float:
    """Incertidumbre normalizada de una decisión.

    Se define como ``1 - max(p, 1-p)`` escalada: una decisión tomada con
    probabilidad 0,5 sobre dos alternativas es la más incierta. Se acota a [0, 1]
    y se publica junto a la probabilidad, nunca en su lugar.
    """
    return float(min(1.0, max(0.0, 1.0 - abs(2.0 * p - 1.0))))


def _valor(evidencias: dict[str, EvidenciaSimulada], nombre: str) -> Any:
    ev = evidencias.get(nombre)
    if ev is None or ev.tipo == "AUSENTE":
        return None
    return ev.valor


def _presente(evidencias: dict[str, EvidenciaSimulada], nombre: str) -> bool:
    ev = evidencias.get(nombre)
    return ev is not None and ev.tipo != "AUSENTE" and ev.valor is not None


# ---------------------------------------------------------------------------
# Rol 1: Coordinador académico
# ---------------------------------------------------------------------------


def decidir_coordinador(
    evidencias: dict[str, EvidenciaSimulada], rng: np.random.Generator
) -> SalidaRol:
    """Propone la asignatura, confirma grupo, propone profesor, revisa consistencia.

    Decisión posible: proponer sin observaciones o proponer con observación. El
    coordinador **no** aprueba: solo propone. Escala a Secretaría siempre.
    """
    reglas: list[str] = []
    consultadas = [
        "creditos", "n_docentes", "nombre_area", "tiene_horario",
        "tiene_aula", "n_filas",
    ]
    observaciones: list[str] = []

    if not _presente(evidencias, "n_docentes"):
        reglas.append("SIM-CO-001")
        observaciones.append("sin docente declarado")
    elif (_valor(evidencias, "n_docentes") or 0) > 1:
        reglas.append("SIM-CO-004")
        observaciones.append("unidad multidocente")

    creditos = _valor(evidencias, "creditos")
    if creditos == 0:
        reglas.append("SIM-CO-003")
        observaciones.append("créditos en cero")

    if not _presente(evidencias, "tiene_horario") or not _presente(
        evidencias, "tiene_aula"
    ):
        reglas.append("SIM-CO-005")
        observaciones.append("horario o aula no declarados")

    if not observaciones:
        reglas.append("SIM-CO-002")

    p_limpia = 0.88 if not observaciones else 0.72
    if len(observaciones) >= 2:
        p_limpia = 0.60

    decision, prob = _elegir(
        rng,
        [
            (DEC_APROBAR, p_limpia),
            (DEC_APROBAR_CON_OBSERVACIONES, 1.0 - p_limpia),
        ],
    )
    justificacion = (
        "Propuesta de oferta sin observaciones: la estructura académica "
        "observable está completa."
        if decision == DEC_APROBAR
        else "Propuesta de oferta con observaciones de completitud: "
        + ", ".join(observaciones)
    )
    return SalidaRol(
        decision=decision,
        probabilidad=prob,
        incertidumbre=_incertidumbre(prob),
        justificacion=justificacion,
        reglas=tuple(reglas),
        evidencias=tuple(consultadas),
        metadatos={"observaciones": observaciones},
    )


# ---------------------------------------------------------------------------
# Rol 2: Secretaría académica
# ---------------------------------------------------------------------------


def decidir_secretaria(
    evidencias: dict[str, EvidenciaSimulada],
    rng: np.random.Generator,
    *,
    decision_previa: str,
) -> SalidaRol:
    """Verifica plan de estudios, créditos, coherencia; recomienda o devuelve.

    La Secretaría recibe la propuesta del coordinador y puede apartarse de ella.
    Consulta evidencias que el coordinador no consultó (nivel académico resuelto,
    correspondencia con estructura).
    """
    reglas: list[str] = []
    consultadas = [
        "creditos", "nombre_area", "nivel_unidad", "nivel_mixto",
        "n_docentes", "inscritos",
    ]

    nivel = _valor(evidencias, "nivel_unidad")
    mixto = bool(_valor(evidencias, "nivel_mixto"))
    creditos = _valor(evidencias, "creditos")

    if mixto:
        reglas.append("SIM-SA-003")
        decision, prob = _elegir(rng, [(DEC_DEVOLVER, 0.90),
                                       (DEC_PENDIENTE, 0.10)])
        return SalidaRol(
            decision=decision, probabilidad=prob,
            incertidumbre=_incertidumbre(prob),
            justificacion=(
                "Se solicita aclaración: las filas de la unidad declaran niveles "
                "académicos discrepantes y no puede verificarse la correspondencia "
                "con el plan de estudios."
            ),
            reglas=tuple(reglas), evidencias=tuple(consultadas),
            metadatos={"nivel": nivel, "nivel_mixto": True},
        )

    if nivel == "INDETERMINADO":
        reglas.append("SIM-SA-002")

    if creditos is not None and creditos > 0:
        reglas.append("SIM-SA-004")
        p_favorable = 0.86 if nivel != "INDETERMINADO" else 0.58
    elif creditos == 0:
        # **Corrección de un defecto de trazabilidad medido.** Sin esta rama, una
        # unidad con créditos exactamente cero y nivel identificado terminaba la
        # decisión de Secretaría **sin ninguna regla registrada**. El contrato de
        # trazabilidad exige que toda decisión declare las reglas que la
        # sostienen; una decisión sin regla es una decisión sin justificación
        # auditable. Se detectó en la unidad 11210150::1 durante la consolidación
        # de R06: `validar_trazabilidad` devolvía NO_CUMPLE con 1 decisión sin
        # reglas de 960.
        reglas.append("SIM-SA-005")
        p_favorable = 0.48
    else:
        # Créditos ausentes: la fuente no informa. No es incumplimiento, pero
        # tampoco permite verificar la estructura. La regla lo declara.
        reglas.append("SIM-SA-006")
        p_favorable = 0.45

    # La Secretaría puede apartarse de la propuesta recibida.
    if decision_previa == DEC_APROBAR_CON_OBSERVACIONES:
        p_favorable -= 0.08

    p_favorable = float(min(0.95, max(0.10, p_favorable)))
    decision, prob = _elegir(
        rng,
        [
            (DEC_APROBAR, p_favorable),
            (DEC_APROBAR_CON_OBSERVACIONES, (1.0 - p_favorable) * 0.62),
            (DEC_PENDIENTE, (1.0 - p_favorable) * 0.38),
        ],
    )

    if decision == DEC_APROBAR:
        just = (
            "Se recomienda aprobación: créditos y estructura académica "
            "verificables y correspondencia sostenida con el plan de estudios."
        )
    elif decision == DEC_APROBAR_CON_OBSERVACIONES:
        just = (
            "Se recomienda aprobación con observaciones: la estructura es "
            "verificable pero el nivel académico no está sostenido por la fuente."
        )
    else:
        just = (
            "Se solicita aclaración antes de recomendar: la evidencia no permite "
            "verificar la correspondencia con el plan de estudios."
        )
    return SalidaRol(
        decision=decision, probabilidad=prob,
        incertidumbre=_incertidumbre(prob), justificacion=just,
        reglas=tuple(reglas), evidencias=tuple(consultadas),
        metadatos={"nivel": nivel, "nivel_mixto": False},
    )


# ---------------------------------------------------------------------------
# Rol 3: Registro y Control
# ---------------------------------------------------------------------------


def decidir_registro(
    evidencias: dict[str, EvidenciaSimulada],
    rng: np.random.Generator,
    *,
    decision_previa: str,
) -> SalidaRol:
    """Verifica consistencia de registros, capacidad e inscritos, coherencia.

    Consulta evidencia administrativa que los roles previos no consultaron: la
    comparación fila a fila entre inscritos y capacidad declarada.
    """
    reglas: list[str] = []
    consultadas = [
        "inscritos", "capacidad", "sobrecupo", "nivel_unidad", "n_filas",
        "activo",
    ]

    sobrecupo = bool(_valor(evidencias, "sobrecupo"))
    nivel = _valor(evidencias, "nivel_unidad")
    inscritos = _valor(evidencias, "inscritos")

    if sobrecupo:
        reglas.append("SIM-RC-001")
        decision, prob = _elegir(
            rng,
            [(DEC_DEVOLVER, 0.80), (DEC_APROBAR_CON_OBSERVACIONES, 0.12),
             (DEC_PENDIENTE, 0.08)],
        )
        return SalidaRol(
            decision=decision, probabilidad=prob,
            incertidumbre=_incertidumbre(prob),
            justificacion=(
                "Se registra inconsistencia administrativa: dentro de una fila de "
                "la unidad los inscritos superan la capacidad declarada."
            ),
            reglas=tuple(reglas), evidencias=tuple(consultadas),
            metadatos={"sobrecupo": True},
        )

    if nivel == "POSGRADO" and inscritos is None:
        reglas.append("SIM-RC-003")
        p_favorable = 0.78
    elif nivel == "PREGRADO" and inscritos is None:
        reglas.append("SIM-RC-004")
        p_favorable = 0.55
    else:
        reglas.append("SIM-RC-002")
        p_favorable = 0.84

    if decision_previa in (DEC_DEVOLVER, DEC_PENDIENTE):
        p_favorable -= 0.10

    p_favorable = float(min(0.95, max(0.10, p_favorable)))
    decision, prob = _elegir(
        rng,
        [
            (DEC_APROBAR, p_favorable),
            (DEC_APROBAR_CON_OBSERVACIONES, (1.0 - p_favorable) * 0.66),
            (DEC_PENDIENTE, (1.0 - p_favorable) * 0.34),
        ],
    )
    just = {
        DEC_APROBAR: (
            "Los registros son consistentes: capacidad e inscritos son "
            "coherentes y los campos publicados están completos."
        ),
        DEC_APROBAR_CON_OBSERVACIONES: (
            "Se registran observaciones: la coherencia administrativa se "
            "sostiene, con campos ausentes que se declaran."
        ),
        DEC_PENDIENTE: (
            "Se mantiene pendiente: la coherencia de los datos publicados no "
            "puede verificarse con la evidencia disponible."
        ),
    }[decision]
    return SalidaRol(
        decision=decision, probabilidad=prob,
        incertidumbre=_incertidumbre(prob), justificacion=just,
        reglas=tuple(reglas), evidencias=tuple(consultadas),
        metadatos={"sobrecupo": False},
    )


# ---------------------------------------------------------------------------
# Rol 4: Autoridad competente
# ---------------------------------------------------------------------------


def decidir_autoridad(
    evidencias: dict[str, EvidenciaSimulada],
    rng: np.random.Generator,
    *,
    decision_coordinador: str,
    decision_secretaria: str,
    decision_registro: str,
) -> SalidaRol:
    """Aprueba, aprueba con observaciones, devuelve, mantiene pendiente o rechaza.

    Decisión de diseño explícita: la autoridad **no** aprueba automáticamente
    porque los roles previos hayan recomendado aprobar. Recibe las tres
    recomendaciones con su incertidumbre y ejerce criterio propio, incluido el
    apartarse de una recomendación mayoritaria.
    """
    reglas: list[str] = []
    consultadas = [
        "recomendaciones_previas", "sobrecupo", "evidencia_suficiente",
        "nivel_unidad", "contradicciones",
    ]

    favorables = sum(
        1
        for d in (decision_coordinador, decision_secretaria, decision_registro)
        if d == DEC_APROBAR
    )
    con_obs = sum(
        1
        for d in (decision_coordinador, decision_secretaria, decision_registro)
        if d == DEC_APROBAR_CON_OBSERVACIONES
    )
    devoluciones = sum(
        1
        for d in (decision_secretaria, decision_registro)
        if d in (DEC_DEVOLVER, DEC_PENDIENTE)
    )
    desacuerdo = devoluciones > 0 and favorables > 0
    sobrecupo = bool(_valor(evidencias, "sobrecupo"))
    suficiente = bool(_valor(evidencias, "evidencia_suficiente"))

    # --- Prioridad 1: inconsistencia verificable ---
    if sobrecupo:
        reglas.append("SIM-AU-003")
        decision, prob = _elegir(
            rng,
            [(DEC_DEVOLVER, 0.78), (DEC_RECHAZAR, 0.10),
             (DEC_PENDIENTE, 0.12)],
        )
    # --- Prioridad 2: evidencia insuficiente ---
    elif not suficiente:
        reglas.append("SIM-AU-005")
        decision, prob = _elegir(
            rng,
            [(DEC_PENDIENTE, 0.70), (DEC_INDETERMINADO, 0.22),
             (DEC_DEVOLVER, 0.08)],
        )
    # --- Prioridad 3: desacuerdo entre roles previos ---
    elif desacuerdo:
        reglas.append("SIM-AU-006")
        decision, prob = _elegir(
            rng,
            [(DEC_APROBAR, 0.48), (DEC_APROBAR_CON_OBSERVACIONES, 0.24),
             (DEC_DEVOLVER, 0.18), (DEC_PENDIENTE, 0.10)],
        )
    # --- Prioridad 4: un rol previo devolvió ---
    elif devoluciones > 0:
        reglas.append("SIM-AU-004")
        decision, prob = _elegir(
            rng,
            [(DEC_DEVOLVER, 0.58), (DEC_PENDIENTE, 0.30),
             (DEC_APROBAR_CON_OBSERVACIONES, 0.12)],
        )
    # --- Prioridad 5: recomendaciones favorables concordantes ---
    elif favorables >= 2 and con_obs == 0:
        reglas.append("SIM-AU-001")
        decision, prob = _elegir(
            rng,
            [(DEC_APROBAR, 0.90), (DEC_APROBAR_CON_OBSERVACIONES, 0.08),
             (DEC_PENDIENTE, 0.02)],
        )
    # --- Prioridad 6: favorables con observaciones ---
    else:
        reglas.append("SIM-AU-002")
        decision, prob = _elegir(
            rng,
            [(DEC_APROBAR_CON_OBSERVACIONES, 0.62), (DEC_APROBAR, 0.14),
             (DEC_DEVOLVER, 0.24)],
        )

    just = {
        DEC_APROBAR: (
            "Se aprueba: las recomendaciones técnicas son concordantes y no se "
            "identificó inconsistencia administrativa."
        ),
        DEC_APROBAR_CON_OBSERVACIONES: (
            "Se aprueba con observaciones: la oferta puede publicarse dejando "
            "constancia de las condiciones identificadas."
        ),
        DEC_DEVOLVER: (
            "Se devuelve para ajuste: existe una condición técnica o "
            "administrativa que debe resolverse antes de publicar."
        ),
        DEC_PENDIENTE: (
            "Se mantiene pendiente: la evidencia disponible no sostiene todavía "
            "una decisión de aprobación ni de devolución."
        ),
        DEC_RECHAZAR: (
            "Se rechaza: la inconsistencia verificada impide sostener la oferta "
            "en su forma actual."
        ),
        DEC_INDETERMINADO: (
            "Queda indeterminada por falta de evidencia: no se emite una decisión "
            "que la fuente no permite sostener."
        ),
    }[decision]

    return SalidaRol(
        decision=decision, probabilidad=prob,
        incertidumbre=_incertidumbre(prob), justificacion=just,
        reglas=tuple(reglas), evidencias=tuple(consultadas),
        metadatos={
            "favorables": favorables,
            "con_observaciones": con_obs,
            "devoluciones_previas": devoluciones,
            "desacuerdo": desacuerdo,
            "sobrecupo": sobrecupo,
            "evidencia_suficiente": suficiente,
        },
    )
