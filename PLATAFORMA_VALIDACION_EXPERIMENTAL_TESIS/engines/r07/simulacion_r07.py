"""Trayectorias institucionales de R07: discernimiento, no sorteo.

Defecto que corrige
-------------------

Los roles de R06 decidían con ``rng.choice`` sobre tablas de probabilidad
constantes. La auditoría midió que **cada rol cambiaba de decisión en 30/30
unidades al cambiar solo la semilla**: la decisión no dependía de la evidencia.
La referencia resultante era un sorteo y ningún modelo podía predecirla.

Aquí cada rol aplica reglas cuyas condiciones se evalúan sobre la evidencia. La
decisión es **determinista dada la evidencia**: cambiar la semilla no cambia el
resultado, y esa propiedad se verifica como prueba.

Modulación por incertidumbre
----------------------------

La evidencia ausente **no** se convierte en incumplimiento. Cuando un rol no
puede evaluar su dimensión, emite ``INDETERMINADO`` y escala a revisión humana
en lugar de rechazar. Escalar es la respuesta honesta a la falta de evidencia.

Perfil humano del proceso
-------------------------

Los roles y sus reglas se inspiran en la reconstrucción declarada del proceso de
oferta académica (Quinta de Mutis y ECI). Se usan **roles funcionales**, sin
nombres ni datos personales.

Los umbrales contradictorios documentados —más de 10 estudiantes, 85 % del cupo
histórico, 40 % para cancelar y los valores 16/20/24/25 del consolidado— **no se
promedian ni se elige uno como vigente**. Se representan tres escenarios
declarados como supuestos y se analiza su sensibilidad.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Mapping, Sequence

from .contratos import EvidenciaR07

#: Roles funcionales de la trayectoria. Sin nombres de personas.
ROL_COORDINACION = "COORDINACION_DE_PROGRAMA"
ROL_DECANATURA = "DECANATURA"
ROL_SECRETARIA = "SECRETARIA_ACADEMICA"
ROL_REGISTRO = "REGISTRO_Y_CONTROL"
ROL_AUTORIDAD = "AUTORIDAD_ACADEMICA"

ROLES: tuple[str, ...] = (
    ROL_COORDINACION,
    ROL_DECANATURA,
    ROL_SECRETARIA,
    ROL_REGISTRO,
    ROL_AUTORIDAD,
)

#: Decisiones posibles.
DEC_PROPONE = "PROPONE_APERTURA"
DEC_APRUEBA = "APRUEBA"
DEC_APRUEBA_OBS = "APRUEBA_CON_OBSERVACIONES"
DEC_DEVUELVE = "DEVUELVE_PARA_AJUSTE"
DEC_ESCALA = "ESCALA_A_REVISION_HUMANA"
DEC_INFORMA = "INFORMA_SIN_OBJECION"

#: Los tres umbrales en conflicto, declarados como escenarios y no como hechos.
#:
#: Cada uno lleva su fuente y su estatus epistémico. Ninguno se presenta como
#: la regla institucional vigente: el corpus los declara irresueltos.
ESCENARIOS_UMBRAL: dict[str, dict[str, Any]] = {
    "UMBRAL_10_ESTUDIANTES": {
        "valor": 10,
        "unidad": "estudiantes",
        "fuente": "Sesion Quinta de Mutis, 26-oct (regla R-19)",
        "estatus_epistemico": "R",
        "es_supuesto": True,
        "nota": "Relato de la coordinadora. Contradicho por R-15 y por la practica.",
    },
    "UMBRAL_85_PORCIENTO_CUPO": {
        "valor": 0.85,
        "unidad": "fraccion del cupo historico",
        "fuente": "Sesion ECI, 21-oct (regla R-15)",
        "estatus_epistemico": "R",
        "es_supuesto": True,
        "nota": "Origen a confirmar; borrador 1/14 del instrumento.",
    },
    "UMBRAL_40_PORCIENTO_CANCELACION": {
        "valor": 0.40,
        "unidad": "fraccion de la demanda",
        "fuente": "Sesion ECI, 21-oct (regla R-16)",
        "estatus_epistemico": "R",
        "es_supuesto": True,
        "nota": "Criterio de cancelacion relatado.",
    },
}

#: Escenario de umbral por defecto. Se declara explícitamente como supuesto.
ESCENARIO_UMBRAL_POR_DEFECTO = "UMBRAL_10_ESTUDIANTES"

ADVERTENCIA_UMBRALES = (
    "El corpus humano documenta CUATRO valores incompatibles para la misma "
    "decision (mas de 10 estudiantes, 85 % del cupo historico, 40 % para "
    "cancelar, y los valores 16/20/24/25 observados en el consolidado 2025-2). "
    "No se promedian, no se elige uno como vigente y no se inventa una "
    "jerarquia. Cualquier escenario que adopte un valor unico es un SUPUESTO "
    "declarado, no un hallazgo."
)


@dataclass(frozen=True, slots=True)
class DecisionRol:
    """Decisión de un rol funcional, con reglas y evidencias trazables."""

    unidad_id: str
    rol: str
    decision: str
    reglas_aplicadas: tuple[str, ...]
    evidencias_consultadas: tuple[str, ...]
    justificacion: str
    incertidumbre: float
    es_simulacion: bool = True
    naturaleza: str = "DECISION_SIMULADA_DE_ROL_FUNCIONAL"

    def como_diccionario(self) -> dict[str, Any]:
        return {
            "unidad_id": self.unidad_id,
            "rol": self.rol,
            "decision": self.decision,
            "reglas_aplicadas": list(self.reglas_aplicadas),
            "evidencias_consultadas": list(self.evidencias_consultadas),
            "justificacion": self.justificacion,
            "incertidumbre": round(self.incertidumbre, 6),
            "es_simulacion": self.es_simulacion,
            "naturaleza": self.naturaleza,
            "advertencia": (
                "Decision SIMULADA de un rol funcional. No es la decision de "
                "ninguna persona real ni proviene de ningun sistema."
            ),
        }


def _num(ev: Mapping[str, EvidenciaR07], nombre: str) -> float | None:
    """Valor numérico evaluable, o ``None``. Ausente no es cero."""
    e = ev.get(nombre)
    if e is None or e.estado in ("AUSENTE", "CONTRADICTORIA", "INSUFICIENTE"):
        return None
    v = e.valor
    if isinstance(v, bool):
        return 1.0 if v else 0.0
    if isinstance(v, (int, float)):
        return float(v)
    return None


def decidir_coordinacion(
    unidad_id: str,
    ev: Mapping[str, EvidenciaR07],
    escenario_umbral: str = ESCENARIO_UMBRAL_POR_DEFECTO,
) -> DecisionRol:
    """Coordinación de programa: propone la apertura del grupo.

    Regla aplicada: ``SIM-CO-001``. Propone apertura cuando la demanda estimada
    alcanza el umbral del escenario declarado. Si no hay evidencia de demanda,
    **escala** en lugar de rechazar: la falta de dato no es un incumplimiento.
    """
    demanda = _num(ev, "demanda_estimada")
    umbral = ESCENARIOS_UMBRAL[escenario_umbral]["valor"]

    if demanda is None:
        return DecisionRol(
            unidad_id=unidad_id,
            rol=ROL_COORDINACION,
            decision=DEC_ESCALA,
            reglas_aplicadas=("SIM-CO-002",),
            evidencias_consultadas=("demanda_estimada",),
            justificacion=(
                "Sin evidencia de demanda estimada. No se rechaza: se escala a "
                "revision humana. Escalar es la respuesta honesta a la falta de "
                "evidencia."
            ),
            incertidumbre=1.0,
        )

    consultadas = ["demanda_estimada"]
    reglas = ["SIM-CO-001"]
    if _num(ev, "creditos") is not None:
        consultadas.append("creditos")
    if _num(ev, "capacidad") is not None:
        consultadas.append("capacidad")
        reglas.append("SIM-CO-003")

    if demanda >= umbral:
        return DecisionRol(
            unidad_id=unidad_id,
            rol=ROL_COORDINACION,
            decision=DEC_PROPONE,
            reglas_aplicadas=tuple(reglas),
            evidencias_consultadas=tuple(consultadas),
            justificacion=(
                f"Demanda estimada {demanda:g} alcanza el umbral {umbral:g} del "
                f"escenario declarado {escenario_umbral} (supuesto, no regla "
                "institucional confirmada)."
            ),
            incertidumbre=0.15,
        )
    return DecisionRol(
        unidad_id=unidad_id,
        rol=ROL_COORDINACION,
        decision=DEC_DEVUELVE,
        reglas_aplicadas=tuple(reglas),
        evidencias_consultadas=tuple(consultadas),
        justificacion=(
            f"Demanda estimada {demanda:g} no alcanza el umbral {umbral:g} del "
            f"escenario {escenario_umbral}. Se devuelve para ajuste."
        ),
        incertidumbre=0.3,
    )


def decidir_decanatura(
    unidad_id: str,
    ev: Mapping[str, EvidenciaR07],
    decision_previa: str | None = None,
) -> DecisionRol:
    """Decanatura: avala la asignación docente.

    Regla ``SIM-DE-001``. La asignación docente es conjunta y manual entre
    coordinación y decanatura (regla R-20 del corpus). Sin evidencia de docente
    asignado, no avala y escala.
    """
    docentes = _num(ev, "docentes")
    if docentes is None:
        return DecisionRol(
            unidad_id=unidad_id,
            rol=ROL_DECANATURA,
            decision=DEC_ESCALA,
            reglas_aplicadas=("SIM-DE-002",),
            evidencias_consultadas=("docentes",),
            justificacion=(
                "Sin evidencia de asignacion docente. La asignacion es conjunta "
                "y manual; sin docente no procede el aval."
            ),
            incertidumbre=1.0,
        )
    if docentes > 0:
        return DecisionRol(
            unidad_id=unidad_id,
            rol=ROL_DECANATURA,
            decision=DEC_APRUEBA,
            reglas_aplicadas=("SIM-DE-001",),
            evidencias_consultadas=("docentes",),
            justificacion=f"Asignacion docente declarada: docentes={docentes:g}.",
            incertidumbre=0.2,
        )
    return DecisionRol(
        unidad_id=unidad_id,
        rol=ROL_DECANATURA,
        decision=DEC_DEVUELVE,
        reglas_aplicadas=("SIM-DE-001",),
        evidencias_consultadas=("docentes",),
        justificacion="Docentes declarados en cero: no hay asignacion docente.",
        incertidumbre=0.25,
    )


def decidir_secretaria(
    unidad_id: str,
    ev: Mapping[str, EvidenciaR07],
) -> DecisionRol:
    """Secretaría académica: verifica correspondencia con el plan.

    Reglas ``SIM-SA-001`` y ``SIM-SA-003``. Verifica créditos y coherencia de la
    información.
    """
    creditos = _num(ev, "creditos")
    capacidad = _num(ev, "capacidad")

    reglas: list[str] = []
    consultadas: list[str] = []

    if creditos is None:
        return DecisionRol(
            unidad_id=unidad_id,
            rol=ROL_SECRETARIA,
            decision=DEC_ESCALA,
            reglas_aplicadas=("SIM-SA-002",),
            evidencias_consultadas=("creditos",),
            justificacion=(
                "Sin creditos declarados. No se presume incumplimiento: la "
                "ausencia es una condicion estructural de la fuente."
            ),
            incertidumbre=1.0,
        )

    consultadas.append("creditos")
    reglas.append("SIM-SA-001")

    if capacidad is not None:
        consultadas.append("capacidad")
        reglas.append("SIM-SA-003")

    if creditos <= 0:
        return DecisionRol(
            unidad_id=unidad_id,
            rol=ROL_SECRETARIA,
            decision=DEC_DEVUELVE,
            reglas_aplicadas=tuple(reglas),
            evidencias_consultadas=tuple(consultadas),
            justificacion="Creditos declarados en cero: no corresponde al plan.",
            incertidumbre=0.3,
        )

    return DecisionRol(
        unidad_id=unidad_id,
        rol=ROL_SECRETARIA,
        decision=DEC_INFORMA,
        reglas_aplicadas=tuple(reglas),
        evidencias_consultadas=tuple(consultadas),
        justificacion=f"Creditos={creditos:g} corresponden al plan declarado.",
        incertidumbre=0.2,
    )


def decidir_registro(
    unidad_id: str,
    ev: Mapping[str, EvidenciaR07],
) -> DecisionRol:
    """Registro y Control: consistencia administrativa.

    Reglas ``SIM-RC-001`` y ``SIM-RC-002``. Contrasta capacidad e inscritos.
    Una contradicción de sobrecupo detiene el flujo.
    """
    sobrecupo = _num(ev, "sobrecupo")
    capacidad = _num(ev, "capacidad")
    inscritos = _num(ev, "inscritos")

    reglas: list[str] = []
    consultadas: list[str] = []

    if sobrecupo is not None:
        reglas.append("SIM-RC-001")
        consultadas.append("sobrecupo")
        if sobrecupo > 0:
            return DecisionRol(
                unidad_id=unidad_id,
                rol=ROL_REGISTRO,
                decision=DEC_DEVUELVE,
                reglas_aplicadas=tuple(reglas),
                evidencias_consultadas=tuple(consultadas),
                justificacion=(
                    "Contradiccion de sobrecupo detectada: la inconsistencia "
                    "administrativa impide continuar."
                ),
                incertidumbre=0.2,
            )

    if capacidad is not None and inscritos is not None:
        reglas.append("SIM-RC-002")
        consultadas.extend(["capacidad", "inscritos"])
        if inscritos > capacidad:
            return DecisionRol(
                unidad_id=unidad_id,
                rol=ROL_REGISTRO,
                decision=DEC_DEVUELVE,
                reglas_aplicadas=tuple(reglas),
                evidencias_consultadas=tuple(consultadas),
                justificacion=(
                    f"Inscritos ({inscritos:g}) exceden la capacidad "
                    f"({capacidad:g})."
                ),
                incertidumbre=0.2,
            )

    if not reglas:
        reglas.append("SIM-RC-003")
        consultadas.append("capacidad")

    return DecisionRol(
        unidad_id=unidad_id,
        rol=ROL_REGISTRO,
        decision=DEC_INFORMA,
        reglas_aplicadas=tuple(reglas),
        evidencias_consultadas=tuple(consultadas),
        justificacion=(
            "Sin inconsistencias administrativas detectadas con la evidencia "
            "disponible."
        ),
        incertidumbre=0.25,
    )


def decidir_autoridad(
    unidad_id: str,
    ev: Mapping[str, EvidenciaR07],
    decisiones_previas: Sequence[DecisionRol] = (),
) -> DecisionRol:
    """Autoridad académica: decide sobre la oferta radicada.

    Reglas ``SIM-AU-001`` a ``SIM-AU-004``. La autoridad **no** aprueba
    automáticamente porque las demás instancias hayan informado sin objeción:
    si alguna instancia devolvió o escaló, la autoridad actúa en consecuencia.

    Esta decisión es **una evidencia más** para la referencia; no la determina.
    El oráculo la recibe, si acaso, con peso acotado.
    """
    previas = {d.rol: d.decision for d in decisiones_previas}
    reglas: list[str] = []
    consultadas: list[str] = []

    devoluciones = [
        r for r, d in previas.items() if d == DEC_DEVUELVE
    ]
    escaladas = [r for r, d in previas.items() if d == DEC_ESCALA]

    if devoluciones:
        return DecisionRol(
            unidad_id=unidad_id,
            rol=ROL_AUTORIDAD,
            decision=DEC_DEVUELVE,
            reglas_aplicadas=("SIM-AU-002",),
            evidencias_consultadas=tuple(devoluciones),
            justificacion=(
                f"Devolucion previa de {', '.join(devoluciones)}: la autoridad "
                "no aprueba sobre una objecion abierta."
            ),
            incertidumbre=0.2,
        )

    if escaladas:
        return DecisionRol(
            unidad_id=unidad_id,
            rol=ROL_AUTORIDAD,
            decision=DEC_ESCALA,
            reglas_aplicadas=("SIM-AU-003",),
            evidencias_consultadas=tuple(escaladas),
            justificacion=(
                f"Escalamiento por evidencia insuficiente en "
                f"{', '.join(escaladas)}: requiere revision humana."
            ),
            incertidumbre=0.9,
        )

    creditos = _num(ev, "creditos")
    docentes = _num(ev, "docentes")
    if creditos is not None:
        consultadas.append("creditos")
    if docentes is not None:
        consultadas.append("docentes")

    if (creditos is not None and creditos > 0) and (docentes is not None and docentes > 0):
        reglas.append("SIM-AU-001")
        observaciones = _num(ev, "sobrecupo")
        if observaciones is not None and observaciones > 0:
            reglas.append("SIM-AU-004")
            return DecisionRol(
                unidad_id=unidad_id,
                rol=ROL_AUTORIDAD,
                decision=DEC_APRUEBA_OBS,
                reglas_aplicadas=tuple(reglas),
                evidencias_consultadas=tuple(consultadas),
                justificacion=(
                    "Estructura y docencia presentes, con observacion de "
                    "sobrecupo registrada."
                ),
                incertidumbre=0.3,
            )
        return DecisionRol(
            unidad_id=unidad_id,
            rol=ROL_AUTORIDAD,
            decision=DEC_APRUEBA,
            reglas_aplicadas=tuple(reglas),
            evidencias_consultadas=tuple(consultadas),
            justificacion="Estructura academica y asignacion docente presentes.",
            incertidumbre=0.15,
        )

    return DecisionRol(
        unidad_id=unidad_id,
        rol=ROL_AUTORIDAD,
        decision=DEC_ESCALA,
        reglas_aplicadas=("SIM-AU-003",),
        evidencias_consultadas=tuple(consultadas) or ("creditos",),
        justificacion=(
            "Evidencia incompleta para decidir. Se escala en lugar de rechazar."
        ),
        incertidumbre=0.85,
    )


def ejecutar_trayectoria(
    unidad_id: str,
    evidencias: Sequence[EvidenciaR07],
    *,
    escenario_umbral: str = ESCENARIO_UMBRAL_POR_DEFECTO,
) -> dict[str, Any]:
    """Ejecuta la trayectoria completa de una unidad.

    Orden: coordinación → decanatura → secretaría → registro → autoridad.
    Cada rol recibe solo las evidencias que le corresponden.
    """
    indice = {e.nombre: e for e in evidencias}

    d1 = decidir_coordinacion(unidad_id, indice, escenario_umbral)
    d2 = decidir_decanatura(unidad_id, indice, d1.decision)
    d3 = decidir_secretaria(unidad_id, indice)
    d4 = decidir_registro(unidad_id, indice)
    d5 = decidir_autoridad(unidad_id, indice, (d1, d2, d3, d4))

    decisiones = [d1, d2, d3, d4, d5]
    desacuerdos = _detectar_desacuerdos(decisiones)

    return {
        "unidad_id": unidad_id,
        "escenario_umbral": escenario_umbral,
        "es_supuesto_umbral": True,
        "decisiones": [d.como_diccionario() for d in decisiones],
        "decision_autoridad": d5.decision,
        "n_desacuerdos": len(desacuerdos),
        "desacuerdos": desacuerdos,
        "reglas_aplicadas": sorted({r for d in decisiones for r in d.reglas_aplicadas}),
        "incertidumbre_media": round(
            sum(d.incertidumbre for d in decisiones) / len(decisiones), 6
        ),
        "advertencia_umbrales": ADVERTENCIA_UMBRALES,
    }


def _detectar_desacuerdos(decisiones: Sequence[DecisionRol]) -> list[dict[str, Any]]:
    """Detecta desacuerdos entre roles.

    Un desacuerdo es una divergencia de signo: un rol favorable frente a uno que
    devuelve o escala. No todo par distinto es desacuerdo: informar y aprobar son
    compatibles.
    """
    favorables = {DEC_PROPONE, DEC_APRUEBA, DEC_APRUEBA_OBS, DEC_INFORMA}
    desfavorables = {DEC_DEVUELVE, DEC_ESCALA}
    desacuerdos: list[dict[str, Any]] = []
    for i, a in enumerate(decisiones):
        for b in decisiones[i + 1:]:
            a_fav, b_fav = a.decision in favorables, b.decision in favorables
            a_des, b_des = a.decision in desfavorables, b.decision in desfavorables
            if (a_fav and b_des) or (a_des and b_fav):
                desacuerdos.append({
                    "rol_a": a.rol,
                    "decision_a": a.decision,
                    "rol_b": b.rol,
                    "decision_b": b.decision,
                })
    return desacuerdos


def verificar_determinismo(
    evidencias: Sequence[EvidenciaR07],
    *,
    unidad_id: str = "verificacion",
    repeticiones: int = 3,
) -> dict[str, Any]:
    """Verifica que la decisión no dependa del azar.

    Es la prueba que R06 fallaba: allí cada rol cambiaba en 30/30 unidades al
    cambiar la semilla. Aquí la trayectoria se ejecuta varias veces y debe ser
    idéntica, porque no hay ninguna fuente de aleatoriedad.
    """
    corridas = [ejecutar_trayectoria(unidad_id, evidencias) for _ in range(repeticiones)]
    firmas = [
        tuple(d["decision"] for d in c["decisiones"]) for c in corridas
    ]
    identicas = len(set(firmas)) == 1
    return {
        "n_repeticiones": repeticiones,
        "firmas": [list(f) for f in firmas],
        "determinista": identicas,
        "veredicto": "PASA" if identicas else "NO_CUMPLE",
        "explicacion": (
            "La trayectoria es determinista dada la evidencia: no interviene "
            "ningun sorteo. Cambiar la semilla no altera el resultado."
            if identicas
            else "La trayectoria varia entre corridas: existe una fuente de "
                 "aleatoriedad no declarada."
        ),
    }


def analisis_sensibilidad_umbral(
    unidades: Sequence[tuple[str, Sequence[EvidenciaR07]]],
) -> dict[str, Any]:
    """Analiza la sensibilidad al umbral de apertura, declarado como supuesto.

    Como el corpus no resuelve cuál umbral rige, se ejecutan los tres escenarios
    y se reporta cuánto cambia la decisión. Un resultado que dependa fuertemente
    del umbral elegido no es robusto y debe declararse.
    """
    resultados: dict[str, Any] = {}
    for nombre in ESCENARIOS_UMBRAL:
        conteo: dict[str, int] = {}
        for uid, evs in unidades:
            t = ejecutar_trayectoria(uid, evs, escenario_umbral=nombre)
            conteo[t["decision_autoridad"]] = conteo.get(t["decision_autoridad"], 0) + 1
        resultados[nombre] = {
            "supuesto": ESCENARIOS_UMBRAL[nombre],
            "distribucion_decision_autoridad": dict(sorted(conteo.items())),
            "n_unidades": len(unidades),
        }

    return {
        "escenarios": resultados,
        "advertencia": ADVERTENCIA_UMBRALES,
        "nota": (
            "Los tres escenarios son supuestos declarados. Ninguno se presenta "
            "como la regla institucional vigente."
        ),
    }
