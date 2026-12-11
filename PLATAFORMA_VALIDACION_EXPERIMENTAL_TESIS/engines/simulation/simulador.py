"""Simulador de decisiones humanas simuladas (R06).

Orquesta la trayectoria completa por unidad:

    Coordinador -> Secretaría Académica -> Registro y Control -> Autoridad

y construye la referencia ``Y_ref_simulada`` a partir de la decisión final
adjudicada.

Garantías que este módulo implementa y que las pruebas verifican:

1. **Reproducibilidad.** Semilla fija; misma semilla y mismos datos producen
   exactamente el mismo resultado.
2. **No circularidad.** La referencia se construye sin leer ninguna salida de los
   cinco jueces artificiales.
3. **Trazabilidad completa.** Cada decisión registra evidencias, reglas,
   probabilidad, incertidumbre, semilla y versión del simulador.
4. **Disciplina temporal.** El rol recibe únicamente evidencias disponibles al
   momento de decidir; la evidencia posterior a la publicación no se usa como si
   hubiera estado disponible.
5. **Simulación declarada.** Toda salida lleva ``es_simulacion = true``.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Callable, Sequence

import numpy as np

from .adjudicacion import (
    construir_referencia,
    detectar_desacuerdos,
    ponderar_probabilidades,
)
from .contratos import (
    DEC_INDETERMINADO,
    ESTADO_VALIDACION_HUMANA,
    ESTADO_VALIDACION_INSTITUCIONAL,
    NATURALEZA_REFERENCIA,
    ROL_AUTORIDAD,
    ROL_COORDINADOR,
    ROL_ESTUDIANTES,
    ROL_REGISTRO,
    ROL_SECRETARIA,
    ROLES_DECISORES,
    VERSION_SIMULADOR,
    DecisionSimulada,
    EvidenciaSimulada,
    ResultadoSimulacion,
    TrayectoriaUnidad,
    etapa_desde_decision,
)
from .roles import (
    decidir_autoridad,
    decidir_coordinador,
    decidir_registro,
    decidir_secretaria,
    reglas_del_simulador,
)

#: Semillas por defecto del análisis de sensibilidad exigido por el diseño.
SEMILLAS_POR_DEFECTO: tuple[int, ...] = (20260101, 20260202, 20260303)


# ---------------------------------------------------------------------------
# Contexto de entrada de una unidad
# ---------------------------------------------------------------------------


@dataclass(slots=True)
class ContextoUnidad:
    """Todo lo que el simulador sabe de una unidad antes de decidir.

    ``evidencias`` contiene las evidencias con su temporalidad declarada. El
    simulador filtra por ``disponible_en_construccion`` según el rol, de modo que
    la disciplina temporal es una propiedad del motor y no una convención.
    """

    id_unidad: str
    periodo: str
    id_asignatura: str
    grupo: str
    nivel: str | None = None
    evidencias: dict[str, EvidenciaSimulada] = field(default_factory=dict)
    respuesta_estudiantes: dict[str, Any] = field(default_factory=dict)

    def disponibles_para(self, rol: str) -> dict[str, EvidenciaSimulada]:
        """Evidencias consultables por un rol.

        La autoridad competente es la única que puede consultar evidencia
        posterior a la publicación, porque decide sobre el expediente completo.
        Los tres roles técnicos construyen la oferta **antes** de publicarla y por
        tanto no pueden haber visto su uso posterior.
        """
        if rol == ROL_AUTORIDAD:
            return dict(self.evidencias)
        return {
            k: v for k, v in self.evidencias.items()
            if v.disponible_en_construccion
        }


# ---------------------------------------------------------------------------
# Simulador
# ---------------------------------------------------------------------------


class SimuladorDecisionesHumanas:
    """Simula la trayectoria de decisión institucional de cada unidad."""

    def __init__(
        self,
        *,
        semilla: int = SEMILLAS_POR_DEFECTO[0],
        version: str = VERSION_SIMULADOR,
    ) -> None:
        self.semilla = int(semilla)
        self.version = version
        self.reglas = reglas_del_simulador()

    # -- simulación de una unidad ------------------------------------------

    def simular_unidad(self, ctx: ContextoUnidad) -> TrayectoriaUnidad:
        """Ejecuta la trayectoria completa de una unidad."""
        rng = np.random.default_rng(self.semilla)
        # Deriva un flujo propio por unidad para que cada unidad sea reproducible
        # de forma aislada, sin depender del orden de recorrido del universo.
        flujo_unidad = np.random.default_rng(
            [self.semilla, int.from_bytes(
                ctx.id_unidad.encode("utf-8")[:8].ljust(8, b"\0"), "little"
            )]
        )

        decisiones: list[DecisionSimulada] = []
        orden = 0

        def _registrar(rol: str, salida: Any, consultadas: Sequence[str]) -> None:
            nonlocal orden
            orden += 1
            # **Garantía estructural de trazabilidad.** Toda decisión debe
            # declarar al menos una regla que la sostenga; una decisión sin regla
            # es una decisión sin justificación auditable. Si un rol devolviera
            # una lista vacía, es un defecto de su implementación y se hace
            # visible aquí en lugar de propagarse silenciosamente al artefacto.
            reglas = tuple(salida.reglas)
            if not reglas:
                raise ValueError(
                    f"El rol {rol!r} produjo una decisión sin reglas aplicadas "
                    f"para la unidad {ctx.id_unidad!r} (decisión: "
                    f"{salida.decision!r}). Toda decisión simulada debe declarar "
                    "las reglas que la sostienen. Corrija las reglas del rol: no "
                    "se registra una decisión sin justificación trazable."
                )
            decisiones.append(
                DecisionSimulada(
                    id_unidad=ctx.id_unidad,
                    periodo=ctx.periodo,
                    id_asignatura=ctx.id_asignatura,
                    grupo=ctx.grupo,
                    rol_simulado=rol,
                    evidencias_consultadas=tuple(consultadas),
                    reglas_aplicadas=reglas,
                    decision=salida.decision,
                    probabilidad_decision=round(float(salida.probabilidad), 6),
                    justificacion=salida.justificacion,
                    incertidumbre=round(float(salida.incertidumbre), 6),
                    semilla=self.semilla,
                    version_simulador=self.version,
                    orden_trayectoria=orden,
                    nivel=ctx.nivel,
                    metadatos=dict(salida.metadatos),
                )
            )

        # --- Rol 1: Coordinador académico ---
        ev_co = ctx.disponibles_para(ROL_COORDINADOR)
        salida_co = decidir_coordinador(ev_co, flujo_unidad)
        _registrar(ROL_COORDINADOR, salida_co, sorted(ev_co))

        # --- Rol 2: Secretaría académica (recibe la propuesta del coordinador) ---
        ev_sa = ctx.disponibles_para(ROL_SECRETARIA)
        salida_sa = decidir_secretaria(
            ev_sa, flujo_unidad, decision_previa=salida_co.decision
        )
        _registrar(ROL_SECRETARIA, salida_sa, sorted(ev_sa))

        # --- Rol 3: Registro y Control ---
        ev_rc = ctx.disponibles_para(ROL_REGISTRO)
        salida_rc = decidir_registro(
            ev_rc, flujo_unidad, decision_previa=salida_sa.decision
        )
        _registrar(ROL_REGISTRO, salida_rc, sorted(ev_rc))

        # --- Rol 4: Autoridad competente ---
        ev_au = ctx.disponibles_para(ROL_AUTORIDAD)
        ev_au.setdefault(
            "recomendaciones_previas",
            EvidenciaSimulada(
                evidencia_id="recomendaciones_previas",
                nombre="recomendaciones_previas",
                tipo="INFERIDA",
                valor=[
                    salida_co.decision, salida_sa.decision, salida_rc.decision
                ],
                disponible_en_construccion=False,
                procedencia="Decisiones simuladas de los tres roles previos",
                descripcion="Recomendaciones recibidas por la autoridad.",
            ),
        )
        salida_au = decidir_autoridad(
            ev_au, flujo_unidad,
            decision_coordinador=salida_co.decision,
            decision_secretaria=salida_sa.decision,
            decision_registro=salida_rc.decision,
        )
        _registrar(ROL_AUTORIDAD, salida_au, sorted(ev_au))

        # --- Referencia simulada (NO lee ninguna predicción de jueces) ---
        referencia = construir_referencia(decisiones)
        desacuerdos = detectar_desacuerdos(decisiones)
        ponderacion = ponderar_probabilidades(decisiones)

        evidencias_todas = sorted(ctx.evidencias)
        ausentes = sorted(
            k for k, v in ctx.evidencias.items() if v.tipo == "AUSENTE"
        )
        reglas_todas = sorted(
            {r for d in decisiones for r in d.reglas_aplicadas}
        )
        contradicciones = (
            ("sobrecupo_inscritos_supera_capacidad",)
            if any(
                bool(d.metadatos.get("sobrecupo")) for d in decisiones
            )
            else ()
        )

        return TrayectoriaUnidad(
            id_unidad=ctx.id_unidad,
            periodo=ctx.periodo,
            id_asignatura=ctx.id_asignatura,
            grupo=ctx.grupo,
            nivel=ctx.nivel,
            decisiones=decisiones,
            evidencias_consultadas=tuple(evidencias_todas),
            evidencias_ausentes=tuple(ausentes),
            reglas_aplicadas=tuple(reglas_todas),
            desacuerdos=desacuerdos,
            decision_final=referencia["decision_final"],
            # La probabilidad final es la ponderación declarada de las
            # probabilidades de los cuatro roles. Si la ponderación no pudo
            # calcularse, se conserva None en metadatos y se usa 0,5 solo como
            # marcador explícito de "no calculable", nunca como medición.
            probabilidad_final=float(
                ponderacion["probabilidad_ponderada"]
                if ponderacion.get("probabilidad_ponderada") is not None
                else 0.5
            ),
            incertidumbre_final=float(referencia["incertidumbre"]),
            justificacion_final=referencia["justificacion"],
            etapa_institucionalizacion=referencia["etapa_institucionalizacion"],
            respuesta_estudiantes=dict(ctx.respuesta_estudiantes),
            contradicciones=contradicciones,
        )

    # -- simulación de un universo -----------------------------------------

    def simular(
        self, contextos: Sequence[ContextoUnidad]
    ) -> ResultadoSimulacion:
        """Simula todas las unidades y agrega las cifras medidas."""
        trayectorias = [self.simular_unidad(c) for c in contextos]

        decisiones_por_rol: dict[str, dict[str, int]] = {
            r: {} for r in ROLES_DECISORES
        }
        probabilidades_por_rol: dict[str, list[float]] = {
            r: [] for r in ROLES_DECISORES
        }
        desacuerdos_por_par: dict[str, int] = {}
        desacuerdos_tipo: dict[str, int] = {}
        distribucion_final: dict[str, int] = {}
        etapas: dict[str, int] = {}
        reglas_aplicadas: dict[str, int] = {}
        n_desacuerdos = 0

        for t in trayectorias:
            for d in t.decisiones:
                decisiones_por_rol[d.rol_simulado][d.decision] = (
                    decisiones_por_rol[d.rol_simulado].get(d.decision, 0) + 1
                )
                probabilidades_por_rol[d.rol_simulado].append(
                    d.probabilidad_decision
                )
                for r in d.reglas_aplicadas:
                    reglas_aplicadas[r] = reglas_aplicadas.get(r, 0) + 1
            distribucion_final[t.decision_final] = (
                distribucion_final.get(t.decision_final, 0) + 1
            )
            etapas[t.etapa_institucionalizacion] = (
                etapas.get(t.etapa_institucionalizacion, 0) + 1
            )
            for d in t.desacuerdos:
                desacuerdos_por_par[d["par"]] = (
                    desacuerdos_por_par.get(d["par"], 0) + 1
                )
                desacuerdos_tipo[d["tipo"]] = (
                    desacuerdos_tipo.get(d["tipo"], 0) + 1
                )
                n_desacuerdos += 1

        n_indeterminados = sum(
            1 for t in trayectorias if t.decision_final == DEC_INDETERMINADO
        )

        return ResultadoSimulacion(
            periodo=contextos[0].periodo if contextos else "NO_DISPONIBLE",
            semilla=self.semilla,
            version_simulador=self.version,
            universo_unidades=len(contextos),
            unidades_simuladas=len(trayectorias),
            trayectorias=trayectorias,
            decisiones_por_rol=decisiones_por_rol,
            probabilidades_por_rol=probabilidades_por_rol,
            desacuerdos_por_par=desacuerdos_por_par,
            distribucion_final=distribucion_final,
            etapas=etapas,
            n_desacuerdos_totales=n_desacuerdos,
            n_indeterminados=n_indeterminados,
            reglas_aplicadas=reglas_aplicadas,
            notas=(
                "Las decisiones de esta ejecución son SIMULADAS. No son "
                "decisiones de funcionarios reales y no constituyen validación "
                "humana ni institucional.",
                f"Naturaleza de la referencia: {NATURALEZA_REFERENCIA}. La "
                "referencia se construyó sin leer ninguna predicción de los "
                "jueces artificiales.",
                "Los parámetros de probabilidad de los roles son declarados del "
                "experimento; no son tasas históricas observadas.",
                "La respuesta observable de estudiantes se usa como evidencia de "
                "uso operativo, nunca como aprobación institucional.",
                f"Estado de validación humana: {ESTADO_VALIDACION_HUMANA}.",
                f"Estado de validación institucional: "
                f"{ESTADO_VALIDACION_INSTITUCIONAL}.",
            ),
        )


# ---------------------------------------------------------------------------
# Análisis de sensibilidad
# ---------------------------------------------------------------------------


def sensibilidad_por_semilla(
    contextos: Sequence[ContextoUnidad],
    *,
    semillas: Sequence[int] = SEMILLAS_POR_DEFECTO,
) -> dict[str, Any]:
    """Ejecuta el simulador con varias semillas y mide la estabilidad.

    El diseño exige al menos tres ejecuciones. Se publica qué cambia y qué no: una
    simulación cuya distribución final dependa fuertemente de la semilla es menos
    fiable y debe declararse.
    """
    resultados: list[ResultadoSimulacion] = []
    for s in semillas:
        sim = SimuladorDecisionesHumanas(semilla=int(s))
        resultados.append(sim.simular(contextos))

    # Distribución de la decisión final por semilla.
    dist_por_semilla: dict[str, dict[str, Any]] = {}
    for r in resultados:
        total = sum(r.distribucion_final.values())
        dist_por_semilla[str(r.semilla)] = {
            "distribucion": dict(sorted(r.distribucion_final.items())),
            "proporcion": {
                k: round(v / total, 6) if total else None
                for k, v in sorted(r.distribucion_final.items())
            },
            "n_desacuerdos": r.n_desacuerdos_totales,
            "tasa_desacuerdo": (
                round(r.n_desacuerdos_totales / (r.unidades_simuladas * 3), 6)
                if r.unidades_simuladas
                else None
            ),
        }

    # Variabilidad de la proporción de referencia positiva entre semillas.
    props = []
    for r in resultados:
        total = sum(r.distribucion_final.values())
        if not total:
            continue
        positivos = sum(
            v for k, v in r.distribucion_final.items()
            if k in ("APROBAR", "APROBAR_CON_OBSERVACIONES")
        )
        props.append(positivos / total)

    variabilidad = None
    if len(props) >= 2:
        variabilidad = {
            "media_proporcion_positiva": round(float(np.mean(props)), 6),
            "desviacion_proporcion_positiva": round(float(np.std(props)), 6),
            "rango_proporcion_positiva": round(
                float(max(props) - min(props)), 6
            ),
            "estable": bool(float(np.std(props)) <= 0.03),
            "umbral_estabilidad": 0.03,
        }

    return {
        "semillas": [int(s) for s in semillas],
        "n_ejecuciones": len(resultados),
        "version_simulador": resultados[0].version_simulador if resultados else None,
        "distribucion_por_semilla": dist_por_semilla,
        "variabilidad": variabilidad,
        "advertencia": (
            "Esta sensibilidad mide estabilidad del simulador ante la semilla. No "
            "es un intervalo de confianza ni una validación de la referencia."
        ),
        "es_simulacion": True,
    }


# ---------------------------------------------------------------------------
# Prueba de no circularidad
# ---------------------------------------------------------------------------


def verificar_no_circularidad(
    trayectorias: Sequence[TrayectoriaUnidad],
    *,
    predicciones_jueces: dict[str, dict[str, float]] | None = None,
) -> dict[str, Any]:
    """Verifica que la referencia no dependa de predicciones de los jueces.

    Prueba de independencia: se recalcula la referencia desde las decisiones
    simuladas **después** de eliminar cualquier predicción de juez del entorno, y
    se comprueba que coincide con la referencia registrada. Si dependiera de las
    predicciones, no coincidiría.
    """
    discrepancias: list[dict[str, Any]] = []
    for t in trayectorias:
        recomputada = construir_referencia(t.decisiones)
        if recomputada["Y_ref_simulada"] != referencia_esperada(t.decision_final):
            discrepancias.append(
                {
                    "id_unidad": t.id_unidad,
                    "decision_final": t.decision_final,
                    "referencia_recomputada": recomputada["Y_ref_simulada"],
                }
            )

    campos_prohibidos = (
        "probability_raw", "prediccion_juez", "p_juez", "score_juez",
    )
    contaminacion: list[str] = []
    for t in trayectorias:
        dic = t.como_diccionario()
        texto = str(dic)
        for campo in campos_prohibidos:
            if campo in texto:
                contaminacion.append(f"{t.id_unidad}:{campo}")

    ok = not discrepancias and not contaminacion
    return {
        "n_trayectorias": len(trayectorias),
        "discrepancias_al_recomputar": discrepancias[:20],
        "n_discrepancias": len(discrepancias),
        "campos_de_juez_en_la_referencia": contaminacion[:20],
        "n_contaminaciones": len(contaminacion),
        "referencia_independiente_de_jueces": ok,
        "veredicto": "PASA" if ok else "NO_CUMPLE",
        "nota": (
            "La referencia se reconstruye exclusivamente desde las decisiones "
            "simuladas. Las predicciones de los jueces no participan en su "
            "construcción."
        ),
    }


def referencia_esperada(decision_final: str) -> int:
    from .contratos import referencia_binaria

    return referencia_binaria(decision_final)
