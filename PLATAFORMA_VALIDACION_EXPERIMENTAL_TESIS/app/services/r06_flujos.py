"""Comparación de los tres flujos y exportación de resultados por unidad (R06).

Tres flujos sobre **exactamente las mismas unidades** y **la misma referencia**:

    H-SIM  Flujo humano simulado: cuatro roles institucionales.
    A-IA   Flujo de agentes: cinco jueces y motor de discernimiento.
    H+A    Flujo híbrido: los agentes evalúan y las unidades que superan los
           umbrales de incertidumbre o contradicción se remiten a la autoridad
           simulada.

Condición de comparabilidad que este módulo hace cumplir: si los conjuntos de
unidades difieren, **no se declara ganador**. Se reporta que el diseño no permite
atribuir la diferencia al flujo. Es la disciplina que evita conclusiones falsas.

Advertencia que acompaña todo resultado de este módulo: **H-SIM no equivale a
decisiones humanas reales**. Es una simulación.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Sequence

import numpy as np

from app.services.r06_calibracion import brier_paso_a_paso, ece_paso_a_paso
from engines.simulation.contratos import (
    CATEGORIAS_REFERENCIA_POSITIVA,
    ROL_AUTORIDAD,
    referencia_binaria,
)
from engines.simulation.jueces import JUECES, PESOS_JUECES

FLUJO_HSIM = "H-SIM"
FLUJO_AIA = "A-IA"
FLUJO_HA = "H+A"

#: Umbral de incertidumbre a partir del cual el flujo híbrido remite a la autoridad.
UMBRAL_INCERTIDUMBRE_HIBRIDO = 0.45
#: Umbral de contradicción: cualquier contradicción abierta se remite siempre.
UMBRAL_CONTRADICCION = 0


@dataclass(slots=True)
class FlujoEvaluado:
    """Resultado medido de un flujo sobre un conjunto de unidades."""

    flujo: str
    particion: str
    unidades: list[str] = field(default_factory=list)
    y_ref: list[int] = field(default_factory=list)
    p: list[float] = field(default_factory=list)
    decisiones: list[str] = field(default_factory=list)
    n_revisiones: int = 0
    tiempo_segundos: float = 0.0
    n_indeterminados: int = 0
    contradicciones_remitidas: int = 0

    def metricas(self, *, umbral: float = 0.5) -> dict[str, Any]:
        y = np.asarray(self.y_ref, dtype=int)
        p = np.asarray(self.p, dtype=float)
        if len(y) == 0:
            return {"n": 0, "motivo": "Sin unidades evaluables"}
        y_hat = (p >= umbral).astype(int)
        tp = int(((y == 1) & (y_hat == 1)).sum())
        tn = int(((y == 0) & (y_hat == 0)).sum())
        fp = int(((y == 0) & (y_hat == 1)).sum())
        fn = int(((y == 1) & (y_hat == 0)).sum())
        return {
            "n": int(len(y)),
            "n_positivos_ref": int((y == 1).sum()),
            "n_negativos_ref": int((y == 0).sum()),
            "umbral_decision": umbral,
            "verdadero_positivo": tp,
            "verdadero_negativo": tn,
            "falso_positivo": fp,
            "falso_negativo": fn,
            "exactitud": round((tp + tn) / len(y), 6),
            "brier": round(float(np.mean((p - y) ** 2)), 8),
            "n_revisiones": self.n_revisiones,
            "tasa_revision": round(self.n_revisiones / len(y), 6),
            "tiempo_segundos": round(self.tiempo_segundos, 6),
            "tiempo_medio_ms": round(1000 * self.tiempo_segundos / len(y), 4),
            "n_indeterminados": self.n_indeterminados,
            "tasa_indeterminados": round(self.n_indeterminados / len(y), 6),
            "contradicciones_remitidas": self.contradicciones_remitidas,
        }


def _decision_agente(p: float, *, umbral_favorable: float = 0.65,
                     umbral_no_favorable: float = 0.35) -> str:
    if p >= umbral_favorable:
        return "FAVORABLE"
    if p <= umbral_no_favorable:
        return "NO_FAVORABLE"
    return "INDETERMINADO"


def comparar_flujos(
    *,
    unidades: Sequence[str],
    referencia_por_unidad: dict[str, str],
    trayectorias_por_unidad: dict[str, Any],
    juicios: dict[str, list[dict[str, Any]]],
    combinadas: list[dict[str, Any]],
    p_calibrada_combinada: dict[str, float] | None = None,
    particion: str = "TEST",
    umbral_decision: float = 0.5,
) -> dict[str, Any]:
    """Compara los tres flujos sobre las mismas unidades y la misma referencia."""
    idx_comb = {c["id_unidad"]: c for c in combinadas}
    comunes = [
        u for u in unidades
        if u in idx_comb and u in trayectorias_por_unidad
        and u in referencia_por_unidad
    ]

    if not comunes:
        return {
            "comparable": False,
            "motivo": (
                "Los flujos no comparten unidades: no puede construirse una "
                "comparación y no se declara ganador."
            ),
        }

    hsim = FlujoEvaluado(flujo=FLUJO_HSIM, particion=particion)
    aia = FlujoEvaluado(flujo=FLUJO_AIA, particion=particion)
    ha = FlujoEvaluado(flujo=FLUJO_HA, particion=particion)

    for u in comunes:
        t = trayectorias_por_unidad[u]
        y = referencia_binaria(referencia_por_unidad[u])
        comb = idx_comb[u]
        p_comb = float(comb["probabilidad_combinada"])
        incert = float(comb.get("incertidumbre_combinada") or 0.0)
        contradictorio = bool(t.contradicciones)

        # --- H-SIM: la probabilidad ponderada de los cuatro roles ---
        hsim.unidades.append(u)
        hsim.y_ref.append(y)
        hsim.p.append(float(t.probabilidad_final))
        hsim.decisiones.append(t.decision_final)
        if t.decision_final == "INDETERMINADO_POR_FALTA_DE_EVIDENCIA":
            hsim.n_indeterminados += 1

        # --- A-IA: los cinco jueces combinados ---
        aia.unidades.append(u)
        aia.y_ref.append(y)
        aia.p.append(p_comb)
        aia.decisiones.append(_decision_agente(p_comb))
        if _decision_agente(p_comb) == "INDETERMINADO":
            aia.n_indeterminados += 1

        # --- H+A: agente + remisión a la autoridad simulada ---
        ha.unidades.append(u)
        ha.y_ref.append(y)
        remite = (
            incert >= UMBRAL_INCERTIDUMBRE_HIBRIDO
            or contradictorio
            or _decision_agente(p_comb) == "INDETERMINADO"
        )
        if remite:
            ha.n_revisiones += 1
            if contradictorio:
                ha.contradicciones_remitidas += 1
            # La autoridad simulada decide: su probabilidad sustituye a la del
            # agente para esta unidad.
            autoridad = t.decision_de(ROL_AUTORIDAD)
            p_final = (
                float(autoridad.probabilidad_decision)
                if autoridad is not None else p_comb
            )
            dec_final = (
                autoridad.decision if autoridad is not None
                else _decision_agente(p_comb)
            )
        else:
            p_final = p_comb
            dec_final = _decision_agente(p_comb)
        ha.p.append(p_final)
        ha.decisiones.append(dec_final)
        if dec_final in ("INDETERMINADO", "INDETERMINADO_POR_FALTA_DE_EVIDENCIA"):
            ha.n_indeterminados += 1

    m_hsim, m_aia, m_ha = (
        hsim.metricas(umbral=umbral_decision),
        aia.metricas(umbral=umbral_decision),
        ha.metricas(umbral=umbral_decision),
    )

    # --- Concordancia entre flujos, sobre la dirección binaria ---
    def direccion(decision: str) -> int:
        return 1 if decision in CATEGORIAS_REFERENCIA_POSITIVA or decision == "FAVORABLE" else 0

    conc_hsim_aia = sum(
        1 for a, b in zip(hsim.decisiones, aia.decisiones)
        if direccion(a) == direccion(b)
    )
    conc_aia_ha = sum(
        1 for a, b in zip(aia.decisiones, ha.decisiones)
        if direccion(a) == direccion(b)
    )
    conc_hsim_ha = sum(
        1 for a, b in zip(hsim.decisiones, ha.decisiones)
        if direccion(a) == direccion(b)
    )
    n = len(comunes)

    return {
        "comparable": True,
        "particion": particion,
        "n_unidades_comunes": n,
        "unidad_de_comparacion": "UNIDAD_ANALITICA (misma unidad en los tres flujos)",
        "misma_referencia": True,
        "flujos": {
            FLUJO_HSIM: m_hsim,
            FLUJO_AIA: m_aia,
            FLUJO_HA: m_ha,
        },
        "concordancia": {
            "H-SIM_vs_A-IA": {
                "n_coinciden": conc_hsim_aia,
                "tasa": round(conc_hsim_aia / n, 6) if n else None,
            },
            "A-IA_vs_H+A": {
                "n_coinciden": conc_aia_ha,
                "tasa": round(conc_aia_ha / n, 6) if n else None,
            },
            "H-SIM_vs_H+A": {
                "n_coinciden": conc_hsim_ha,
                "tasa": round(conc_hsim_ha / n, 6) if n else None,
            },
        },
        "parametros_hibrido": {
            "umbral_incertidumbre": UMBRAL_INCERTIDUMBRE_HIBRIDO,
            "umbral_contradiccion": UMBRAL_CONTRADICCION,
            "criterio_remision": (
                "Se remite a la autoridad simulada cuando la incertidumbre "
                "combinada alcanza el umbral, cuando existe contradicción abierta "
                "o cuando el agente queda indeterminado."
            ),
        },
        "advertencias": [
            "H-SIM NO equivale a decisiones humanas reales: es una simulación "
            "explícita derivada de huellas observables.",
            "La comparación es pareada: las mismas unidades y la misma referencia "
            "en los tres flujos.",
            "No se declara superioridad de un flujo: las diferencias se publican "
            "con sus intervalos y su interpretación.",
        ],
        "declara_superioridad_de_flujo": False,
    }


def exportar_unidades(
    *,
    unidades: Sequence[str],
    referencia_por_unidad: dict[str, str],
    trayectorias_por_unidad: dict[str, Any],
    juicios: dict[str, list[dict[str, Any]]],
    combinadas: list[dict[str, Any]],
    contexto_por_unidad: dict[str, Any],
    particion_por_unidad: dict[str, str],
    p_calibrada_por_unidad: dict[str, float] | None = None,
    limite_ejemplo: int = 3,
) -> dict[str, Any]:
    """Construye el registro por unidad con todo lo exigido por el diseño.

    Incluye la etapa de institucionalización alcanzada, las probabilidades de cada
    agente con su ponderación, la calibración y la justificación de la
    clasificación final.
    """
    idx_comb = {c["id_unidad"]: c for c in combinadas}
    idx_jueces: dict[str, dict[str, dict[str, Any]]] = {
        j: {d["id_unidad"]: d for d in juicios[j]} for j in JUECES
    }
    registros: list[dict[str, Any]] = []

    for u in unidades:
        t = trayectorias_por_unidad.get(u)
        comb = idx_comb.get(u)
        ctx = contexto_por_unidad.get(u)
        if t is None or comb is None or ctx is None:
            continue

        reglas_por_rol = {
            d.rol_simulado: list(d.reglas_aplicadas) for d in t.decisiones
        }
        probs_por_rol = {
            d.rol_simulado: round(d.probabilidad_decision, 6)
            for d in t.decisiones
        }
        probs_jueces = {
            j: round(float(idx_jueces[j][u]["probabilidad_inicial"]), 6)
            for j in JUECES if u in idx_jueces[j]
        }
        p_cal = (
            round(float(p_calibrada_por_unidad[u]), 6)
            if p_calibrada_por_unidad and u in p_calibrada_por_unidad else None
        )

        registros.append(
            {
                "id_unidad": u,
                "periodo": t.periodo,
                "id_asignatura": t.id_asignatura,
                "grupo": t.grupo,
                "nivel": t.nivel,
                "particion": particion_por_unidad.get(u),
                # --- Simulación humana ---
                "decision_coordinador": _dec_rol(t, "COORDINADOR_ACADEMICO"),
                "decision_secretaria": _dec_rol(t, "SECRETARIA_ACADEMICA"),
                "decision_registro": _dec_rol(t, "REGISTRO_Y_CONTROL"),
                "decision_autoridad": _dec_rol(t, "AUTORIDAD_COMPETENTE"),
                "decision_final_simulada": t.decision_final,
                "etapa_institucionalizacion": t.etapa_institucionalizacion,
                "probabilidad_ponderada_hsim": round(t.probabilidad_final, 6),
                "incertidumbre_hsim": round(t.incertidumbre_final, 6),
                "n_desacuerdos": len(t.desacuerdos),
                "contradicciones": list(t.contradicciones),
                "evidencias_ausentes": list(t.evidencias_ausentes),
                "reglas_por_rol": reglas_por_rol,
                "probabilidades_por_rol": probs_por_rol,
                # --- Referencia ---
                "Y_ref_simulada": referencia_binaria(
                    referencia_por_unidad.get(u, t.decision_final)
                ),
                "naturaleza_referencia": "Y_REF_SIMULADA",
                # --- Jueces ---
                "probabilidades_jueces": probs_jueces,
                "probabilidad_combinada_aia": round(
                    float(comb["probabilidad_combinada"]), 6
                ),
                "incertidumbre_combinada": round(
                    float(comb.get("incertidumbre_combinada") or 0.0), 6
                ),
                "aportes_ponderacion": comb.get("aportes", []),
                # --- Calibración ---
                "probabilidad_calibrada": p_cal,
                # --- Respuesta observable ---
                "respuesta_estudiantes": t.respuesta_estudiantes,
                # --- Clasificación ---
                "justificacion_final": t.justificacion_final,
                "es_simulacion": True,
            }
        )

    # --- Ejemplo completo de una unidad, anonimizado ---
    ejemplo = None
    if registros:
        # Se elige una unidad con evidencia rica: con contradicción si existe,
        # para mostrar el caso más informativo.
        con_contradiccion = [r for r in registros if r["contradicciones"]]
        candidatos = con_contradiccion or sorted(
            registros, key=lambda r: (-r["n_desacuerdos"], r["id_unidad"])
        )
        base = candidatos[0]
        ctx = contexto_por_unidad[base["id_unidad"]]
        ejemplo = {
            "advertencia_anonimizacion": (
                "Los datos personales (docente, documento) NO se incorporan. La "
                "unidad se identifica por su clave académica, no por personas."
            ),
            "campos_fuente": {
                "periodo": base["periodo"],
                "id_asignatura": base["id_asignatura"],
                "grupo": base["grupo"],
                "nivel_derivado": base["nivel"],
            },
            "evidencias_disponibles": {
                k: v.valor for k, v in ctx.evidencias.items()
                if v.tipo not in ("AUSENTE",)
            },
            "evidencias_ausentes": sorted(
                k for k, v in ctx.evidencias.items() if v.tipo == "AUSENTE"
            ),
        }
        ejemplo["registro_completo"] = base
        t_obj = trayectorias_por_unidad[base["id_unidad"]]
        ejemplo["trayectoria_detallada"] = [
            d.como_diccionario() for d in t_obj.decisiones
        ]
        ejemplo["desacuerdos"] = t_obj.desacuerdos

    return {
        "n_unidades": len(registros),
        "registros": registros,
        "ejemplo_unidad": ejemplo,
        "naturaleza_referencia": "Y_REF_SIMULADA",
        "advertencia": (
            "Todos los registros provienen de una SIMULACIÓN de decisiones "
            "institucionales. No son decisiones de funcionarios reales."
        ),
    }


def _dec_rol(t: Any, rol: str) -> str | None:
    d = t.decision_de(rol)
    return d.decision if d is not None else None
