"""Motor de adjudicación y construcción de la referencia simulada (R06).

Este módulo resuelve dos cosas que el diseño exige mantener separadas:

1. **Adjudicación.** La decisión final simulada se **deriva** de las decisiones de
   los cuatro roles mediante reglas explícitas. No se asigna una etiqueta por
   conveniencia ni se copia la decisión de la autoridad sin más: la adjudicación
   incorpora la trayectoria completa, los desacuerdos y la suficiencia.

2. **Referencia.** ``Y_ref_simulada`` se construye exclusivamente desde la decisión
   final adjudicada. **No consulta ninguna probabilidad de ningún juez.** Esa
   separación es la garantía estructural contra la circularidad y se verifica por
   prueba automatizada, no por inspección.

Disciplina de desacuerdo. Los roles discrepan de forma moderada y justificada. El
desacuerdo no se penaliza ni se suaviza: se **registra**, se cuenta y se publica,
porque es el fenómeno que el experimento quiere observar.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Sequence

from .contratos import (
    CATEGORIAS_REFERENCIA_POSITIVA,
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
    DecisionSimulada,
    etapa_desde_decision,
    referencia_binaria,
)

# ---------------------------------------------------------------------------
# Pesos de la ponderación final de probabilidades
# ---------------------------------------------------------------------------

#: Ponderación de las probabilidades de los cuatro roles en la probabilidad final
#: de la trayectoria humana simulada.
#:
#: Fundamento: la autoridad competente es quien decide; los roles previos aportan
#: evidencia y criterio técnico. Los pesos NO son tasas históricas: son parámetros
#: declarados del experimento, y así se publican. Su suma es 1,0 y se verifica por
#: prueba.
PESOS_ROLES: dict[str, float] = {
    ROL_COORDINADOR: 0.15,
    ROL_SECRETARIA: 0.25,
    ROL_REGISTRO: 0.25,
    ROL_AUTORIDAD: 0.35,
}


def verificar_pesos() -> dict[str, Any]:
    """Verifica que la ponderación declarada sea válida y esté normalizada."""
    suma = sum(PESOS_ROLES.values())
    ok = abs(suma - 1.0) < 1e-9 and all(w >= 0 for w in PESOS_ROLES.values())
    return {
        "pesos": dict(PESOS_ROLES),
        "suma": round(suma, 10),
        "normalizada": abs(suma - 1.0) < 1e-9,
        "no_negativos": all(w >= 0 for w in PESOS_ROLES.values()),
        "valida": ok,
        "fundamento": "PARAMETRICA — pesos declarados del experimento, no tasas "
                      "históricas observadas.",
    }


def ponderar_probabilidades(
    decisiones: Sequence[DecisionSimulada],
) -> dict[str, Any]:
    """Calcula la probabilidad final ponderada de una trayectoria.

    Devuelve la ponderación, la contribución de cada rol y la probabilidad final.
    Un rol ausente **no** se sustituye por cero ni por 0,5: se excluye y los pesos
    restantes se renormalizan, declarándolo. Un cero donde no hay dato sería una
    afirmación falsa.
    """
    aportes: list[dict[str, Any]] = []
    peso_disponible = 0.0
    for d in decisiones:
        peso = PESOS_ROLES.get(d.rol_simulado)
        if peso is None:
            continue
        aportes.append(
            {
                "rol": d.rol_simulado,
                "probabilidad": round(d.probabilidad_decision, 6),
                "peso_declarado": peso,
                "contribucion": round(peso * d.probabilidad_decision, 6),
                "incertidumbre": round(d.incertidumbre, 6),
                "decision": d.decision,
            }
        )
        peso_disponible += peso

    if peso_disponible <= 0:
        return {
            "aportes": [],
            "probabilidad_ponderada": None,
            "motivo": "No hay decisiones con peso declarado en la trayectoria",
        }

    renormalizado = abs(peso_disponible - 1.0) > 1e-9
    p_final = sum(
        a["peso_declarado"] * a["probabilidad"] for a in aportes
    ) / peso_disponible
    for a in aportes:
        a["peso_efectivo"] = round(a["peso_declarado"] / peso_disponible, 6)
        a["contribucion_efectiva"] = round(
            a["peso_efectivo"] * a["probabilidad"], 6
        )

    return {
        "aportes": aportes,
        "peso_disponible": round(peso_disponible, 6),
        "renormalizado": renormalizado,
        "probabilidad_ponderada": round(float(p_final), 6),
        "nota_renormalizacion": (
            "Los pesos se renormalizaron porque la trayectoria no contiene los "
            "cuatro roles. No se imputó ningún valor faltante."
            if renormalizado
            else None
        ),
    }


# ---------------------------------------------------------------------------
# Desacuerdos
# ---------------------------------------------------------------------------

#: Pares de roles cuya discrepancia se mide. El par incluye siempre la autoridad,
#: porque es quien decide, y los pares entre roles técnicos.
PARES_DESACUERDO: tuple[tuple[str, str], ...] = (
    (ROL_COORDINADOR, ROL_SECRETARIA),
    (ROL_SECRETARIA, ROL_REGISTRO),
    (ROL_REGISTRO, ROL_AUTORIDAD),
    (ROL_COORDINADOR, ROL_AUTORIDAD),
)


def _favorable(decision: str) -> bool:
    """Agrupa las categorías en favorable / no favorable para medir acuerdo.

    Se mide acuerdo **sobre la dirección** de la decisión, no sobre la categoría
    exacta: dos roles que aprueban uno sin observaciones y otro con observaciones
    coinciden en dirección aunque difieran en la categoría. Ambas medidas se
    publican por separado.
    """
    return decision in CATEGORIAS_REFERENCIA_POSITIVA


def detectar_desacuerdos(
    decisiones: Sequence[DecisionSimulada],
) -> list[dict[str, Any]]:
    """Registra los desacuerdos entre pares de roles, con su naturaleza."""
    por_rol = {d.rol_simulado: d for d in decisiones}
    desacuerdos: list[dict[str, Any]] = []
    for a, b in PARES_DESACUERDO:
        da, db = por_rol.get(a), por_rol.get(b)
        if da is None or db is None:
            continue
        direccion_a, direccion_b = _favorable(da.decision), _favorable(db.decision)
        if direccion_a != direccion_b:
            desacuerdos.append(
                {
                    "par": f"{a}|{b}",
                    "rol_a": a,
                    "decision_a": da.decision,
                    "rol_b": b,
                    "decision_b": db.decision,
                    "tipo": "DIRECCION",
                    "descripcion": (
                        f"{a} decide {da.decision} y {b} decide {db.decision}: "
                        "difieren en la dirección de la decisión."
                    ),
                }
            )
        elif da.decision != db.decision:
            desacuerdos.append(
                {
                    "par": f"{a}|{b}",
                    "rol_a": a,
                    "decision_a": da.decision,
                    "rol_b": b,
                    "decision_b": db.decision,
                    "tipo": "CATEGORIA",
                    "descripcion": (
                        f"{a} y {b} coinciden en dirección pero difieren en la "
                        "categoría de decisión."
                    ),
                }
            )
    return desacuerdos


# ---------------------------------------------------------------------------
# Adjudicación
# ---------------------------------------------------------------------------


@dataclass(frozen=True, slots=True)
class ResultadoAdjudicacion:
    decision_final: str
    probabilidad_ponderada: float | None
    incertidumbre: float
    justificacion: str
    regla_adjudicacion: str
    etapa: str
    referencia: int


#: Reglas de adjudicación, en orden de prioridad. La primera que se satisface
#: determina la decisión final. Todas son explícitas y auditables.
REGLAS_ADJUDICACION: tuple[tuple[str, str], ...] = (
    ("ADJ-01", "La autoridad devolvió o rechazó -> la decisión final es la de la autoridad"),
    ("ADJ-02", "La autoridad mantuvo pendiente -> la decisión final es pendiente"),
    ("ADJ-03", "La autoridad quedó indeterminada -> la decisión final es indeterminada"),
    ("ADJ-04", "La autoridad aprobó con observaciones -> decisión final con observaciones"),
    ("ADJ-05", "La autoridad aprobó y dos roles técnicos devolvieron -> se degrada a con observaciones"),
    ("ADJ-06", "La autoridad aprobó -> decisión final aprobada"),
)


def adjudicar(
    decisiones: Sequence[DecisionSimulada],
) -> ResultadoAdjudicacion:
    """Deriva la decisión final simulada de la trayectoria completa.

    La adjudicación **no** copia sin más la decisión de la autoridad: incorpora los
    desacuerdos técnicos. Una aprobación de la autoridad que contradice a dos roles
    técnicos que devolvieron se degrada a aprobación con observaciones, que es una
    decisión final distinta y trazable, no una aprobación silenciosa.
    """
    por_rol = {d.rol_simulado: d for d in decisiones}
    autoridad = por_rol.get(ROL_AUTORIDAD)
    if autoridad is None:
        raise ValueError(
            "La trayectoria no contiene decisión de la autoridad competente: no "
            "puede adjudicarse una decisión final."
        )

    ponderacion = ponderar_probabilidades(decisiones)
    p_pond = ponderacion.get("probabilidad_ponderada")
    dec = autoridad.decision
    regla = "ADJ-06"
    just = ""

    if dec in (DEC_DEVOLVER, DEC_RECHAZAR):
        regla = "ADJ-01"
        just = (
            f"La autoridad competente decidió {dec}. La decisión final conserva "
            "esa decisión: los roles técnicos previos no la anulan."
        )
    elif dec == DEC_PENDIENTE:
        regla = "ADJ-02"
        just = (
            "La autoridad competente mantuvo la unidad pendiente de decisión; no "
            "se atribuye una aprobación que no ocurrió."
        )
    elif dec == DEC_INDETERMINADO:
        regla = "ADJ-03"
        just = (
            "La autoridad competente quedó indeterminada por falta de evidencia. "
            "No se completa la decisión con un valor por defecto."
        )
    elif dec == DEC_APROBAR_CON_OBSERVACIONES:
        regla = "ADJ-04"
        just = (
            "La autoridad aprobó con observaciones. La decisión final conserva "
            "esas observaciones en lugar de presentarlas como aprobación limpia."
        )
    elif dec == DEC_APROBAR:
        tecnicos_devolvieron = [
            r for r in (ROL_SECRETARIA, ROL_REGISTRO)
            if por_rol.get(r) is not None
            and por_rol[r].decision in (DEC_DEVOLVER, DEC_PENDIENTE)
        ]
        if len(tecnicos_devolvieron) >= 2:
            regla = "ADJ-05"
            dec = DEC_APROBAR_CON_OBSERVACIONES
            just = (
                "La autoridad aprobó, pero los dos roles técnicos devolvieron o "
                "mantuvieron pendiente la unidad. La decisión final se degrada a "
                "aprobación con observaciones: una aprobación contra el criterio "
                "técnico unánime no se registra como aprobación limpia."
            )
        else:
            regla = "ADJ-06"
            just = (
                "La autoridad competente aprobó y no hay contradicción técnica "
                "unánime que degrade la decisión."
            )

    incertidumbre = autoridad.incertidumbre
    if ponderacion.get("renormalizado"):
        incertidumbre = min(1.0, incertidumbre + 0.05)

    return ResultadoAdjudicacion(
        decision_final=dec,
        probabilidad_ponderada=p_pond,
        incertidumbre=float(incertidumbre),
        justificacion=just,
        regla_adjudicacion=regla,
        etapa=etapa_desde_decision(dec),
        referencia=referencia_binaria(dec),
    )


def construir_referencia(
    decisiones: Sequence[DecisionSimulada],
) -> dict[str, Any]:
    """Construye ``Y_ref_simulada`` con su regla, evidencias y trazabilidad.

    Contrato explícito que exige el diseño: la etiqueta debe declarar su regla de
    construcción, las evidencias utilizadas, las decisiones que la originan, su
    nivel de incertidumbre y la versión del simulador.

    Lo que esta función **no** hace, y por qué importa: no lee ninguna
    probabilidad producida por los jueces artificiales. Si la referencia se
    construyera desde las predicciones, el experimento sería circular.
    """
    adj = adjudicar(decisiones)
    evidencias: set[str] = set()
    reglas: set[str] = set()
    for d in decisiones:
        evidencias.update(d.evidencias_consultadas)
        reglas.update(d.reglas_aplicadas)

    return {
        "Y_ref_simulada": adj.referencia,
        "decision_final": adj.decision_final,
        "etapa_institucionalizacion": adj.etapa,
        "regla_adjudicacion": adj.regla_adjudicacion,
        "regla_construccion_referencia": (
            "Y_ref_simulada = 1 si la decisión final adjudicada es APROBAR o "
            "APROBAR_CON_OBSERVACIONES; 0 en caso contrario."
        ),
        "categorias_positivas": list(CATEGORIAS_REFERENCIA_POSITIVA),
        "decisiones_origen": {
            d.rol_simulado: {
                "decision": d.decision,
                "probabilidad_decision": d.probabilidad_decision,
                "incertidumbre": d.incertidumbre,
            }
            for d in decisiones
        },
        "evidencias_utilizadas": sorted(evidencias),
        "reglas_aplicadas": sorted(reglas),
        "incertidumbre": adj.incertidumbre,
        "incertidumbre_final": adj.incertidumbre,
        "version_simulador": decisiones[0].version_simulador if decisiones else None,
        "naturaleza_referencia": "Y_REF_SIMULADA",
        "depende_de_predicciones_de_jueces": False,
        "justificacion": adj.justificacion,
        "es_simulacion": True,
    }
