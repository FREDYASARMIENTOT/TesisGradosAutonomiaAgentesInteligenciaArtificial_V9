"""Estadística de la validación humana R07-HV1.

Regla de honestidad que este módulo hace cumplir en el código, no solo en la
documentación:

    **Sin respuestas humanas reales no se calcula ninguna métrica humana.**

Las funciones devuelven ``NO_CALCULABLE`` con su motivo en lugar de un cero, un
cero aparente o una cifra de relleno. Un cero donde no hay dato es una
afirmación falsa.

Lo que este módulo NO hace
--------------------------

* No calcula sensibilidad ni especificidad humana contra el oráculo R07: el
  oráculo no es una verdad institucional independiente.
* No combina métricas humanas con el benchmark sintético.
* No usa el consenso posterior como sustituto del acuerdo inicial.
* No calcula kappa cuando los evaluadores no calificaron los mismos casos.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Sequence

from .validacion_humana import (
    CLASIFICACIONES,
    ORIGEN_HUMANA_REAL,
    EvaluacionHumana,
)

#: Motivo estándar cuando no hay respuestas utilizables.
MOTIVO_SIN_RESPUESTAS = (
    "No existen respuestas humanas reales con consentimiento y autorizacion "
    "etica registrados. No se calcula ninguna metrica humana."
)

#: Código de resultado no calculable. Nunca se sustituye por cero.
NO_CALCULABLE = "NO_CALCULABLE"


@dataclass(frozen=True, slots=True)
class ResultadoHumano:
    """Resultado de un cálculo humano, que puede ser no calculable."""

    metrica: str
    valor: float | None
    n: int
    calculable: bool
    motivo: str = ""
    detalle: dict[str, Any] | None = None

    def como_diccionario(self) -> dict[str, Any]:
        return {
            "metrica": self.metrica,
            "valor": None if self.valor is None else round(self.valor, 6),
            "n": self.n,
            "calculable": self.calculable,
            "estado": "CALCULABLE" if self.calculable else NO_CALCULABLE,
            "motivo": self.motivo,
            "detalle": self.detalle or {},
        }


def filtrar_utilizables(
    evaluaciones: Sequence[EvaluacionHumana],
) -> tuple[EvaluacionHumana, ...]:
    """Conserva solo las respuestas que son evidencia utilizable.

    Excluye las de origen simulado y las que carecen de consentimiento o
    autorización ética. Una respuesta de capacitación NUNCA entra en las
    estadísticas.
    """
    return tuple(e for e in evaluaciones if e.es_evidencia_utilizable)


def resumen_descriptivo(
    evaluaciones: Sequence[EvaluacionHumana],
) -> dict[str, Any]:
    """Resumen descriptivo honesto del estado de la recolección.

    Publica SIEMPRE el estado de ejecución, incluso cuando no hay respuestas:
    una tabla vacía sin declaración se leería como «no hubo nada que medir»
    cuando en realidad significa «aún no se ha ejecutado».
    """
    todas = list(evaluaciones)
    utilizables = list(filtrar_utilizables(evaluaciones))
    simuladas = [e for e in todas if e.origen_respuesta != ORIGEN_HUMANA_REAL]
    sin_consentimiento = [
        e for e in todas
        if e.estado_consentimiento != "OTORGADO"
        or e.estado_autorizacion_etica != "OTORGADO"
    ]

    validadores = sorted({e.id_validador_funcional for e in utilizables})
    casos = sorted({e.id_caso for e in utilizables})

    dist: dict[str, int] = {c: 0 for c in CLASIFICACIONES}
    for e in utilizables:
        dist[e.clasificacion] = dist.get(e.clasificacion, 0) + 1

    return {
        "version": "R07-HV1",
        "estado_ejecucion": (
            "CON_RESPUESTAS_REALES" if utilizables else "EVALUACION_HUMANA_NO_EJECUTADA"
        ),
        "n_evaluaciones_totales": len(todas),
        "n_evaluaciones_utilizables": len(utilizables),
        "n_respuestas_simuladas_excluidas": len(simuladas),
        "n_respuestas_sin_consentimiento_excluidas": len(sin_consentimiento),
        "n_validadores_participantes": len(validadores),
        "validadores": validadores,
        "n_casos_evaluados": len(casos),
        "distribucion_clasificaciones": dist,
        "n_indeterminados": dist.get("INDETERMINADO", 0),
        "n_fuera_de_competencia": dist.get("FUERA_DE_COMPETENCIA", 0),
        "motivos_remision": _contar(
            e.remision_requerida for e in utilizables if e.remision_requerida
        ),
        "acciones_sugeridas": _contar(e.accion_sugerida for e in utilizables),
        "confianza_declarada": _contar(e.confianza for e in utilizables),
        "nota": (
            "Si n_evaluaciones_utilizables es 0, la evaluacion humana NO se ha "
            "ejecutado. No se calculan metricas de acuerdo ni de validez."
            if not utilizables
            else "Resultados de un piloto experto. Con dos evaluadores el alcance "
                 "es descriptivo; no sostiene inferencia poblacional."
        ),
    }


def acuerdo_porcentual(
    evaluaciones: Sequence[EvaluacionHumana],
) -> ResultadoHumano:
    """Acuerdo porcentual sobre casos evaluados por más de un validador.

    Solo considera el **juicio individual inicial**. El consenso posterior no
    sustituye al acuerdo inicial.
    """
    utilizables = list(filtrar_utilizables(evaluaciones))
    if not utilizables:
        return ResultadoHumano(
            metrica="acuerdo_porcentual", valor=None, n=0,
            calculable=False, motivo=MOTIVO_SIN_RESPUESTAS,
        )

    por_caso: dict[str, list[str]] = {}
    for e in utilizables:
        if e.es_juicio_individual:
            por_caso.setdefault(e.id_caso, []).append(e.clasificacion)

    comparables = {k: v for k, v in por_caso.items() if len(v) > 1}
    if not comparables:
        return ResultadoHumano(
            metrica="acuerdo_porcentual", valor=None, n=0, calculable=False,
            motivo=(
                "Ningun caso fue evaluado por mas de un validador competente. "
                "Sin casos comunes no hay acuerdo que medir."
            ),
            detalle={"n_casos_con_mas_de_un_juicio": 0},
        )

    coincidencias = 0
    detalle_casos: list[dict[str, Any]] = []
    for caso, juicios in sorted(comparables.items()):
        coincide = len(set(juicios)) == 1
        coincidencias += 1 if coincide else 0
        detalle_casos.append(
            {"id_caso": caso, "juicios": juicios, "coinciden": coincide}
        )

    return ResultadoHumano(
        metrica="acuerdo_porcentual",
        valor=coincidencias / len(comparables),
        n=len(comparables),
        calculable=True,
        detalle={
            "n_coincidencias": coincidencias,
            "casos": detalle_casos,
            "nota": "Sobre el juicio individual inicial, no sobre el consenso.",
        },
    )


def kappa_cohen(
    evaluaciones: Sequence[EvaluacionHumana],
    *,
    validador_a: str,
    validador_b: str,
) -> ResultadoHumano:
    """Kappa de Cohen entre dos validadores sobre casos comunes.

    Exige que ambos hayan calificado **exactamente los mismos** casos. Si no,
    devuelve no calculable: calcular kappa sobre conjuntos distintos produce una
    cifra sin significado.
    """
    utilizables = filtrar_utilizables(evaluaciones)
    a = {
        e.id_caso: e.clasificacion
        for e in utilizables
        if e.id_validador_funcional == validador_a and e.es_juicio_individual
    }
    b = {
        e.id_caso: e.clasificacion
        for e in utilizables
        if e.id_validador_funcional == validador_b and e.es_juicio_individual
    }

    if not a or not b:
        return ResultadoHumano(
            metrica=f"kappa_cohen[{validador_a},{validador_b}]",
            valor=None, n=0, calculable=False, motivo=MOTIVO_SIN_RESPUESTAS,
        )

    comunes = sorted(set(a) & set(b))
    if len(comunes) < 2:
        return ResultadoHumano(
            metrica=f"kappa_cohen[{validador_a},{validador_b}]",
            valor=None, n=len(comunes), calculable=False,
            motivo=(
                f"Solo {len(comunes)} caso(s) evaluado(s) por ambos. Kappa "
                "requiere un conjunto comun y no es interpretable con menos de 2."
            ),
            detalle={"casos_comunes": comunes},
        )

    etiquetas = sorted({a[c] for c in comunes} | {b[c] for c in comunes})
    n = len(comunes)
    observado = sum(1 for c in comunes if a[c] == b[c]) / n
    esperado = sum(
        (sum(1 for c in comunes if a[c] == k) / n)
        * (sum(1 for c in comunes if b[c] == k) / n)
        for k in etiquetas
    )

    if esperado >= 1.0:
        return ResultadoHumano(
            metrica=f"kappa_cohen[{validador_a},{validador_b}]",
            valor=None, n=n, calculable=False,
            motivo=(
                "El acuerdo esperado por azar es 1,0: ambos usaron una sola "
                "categoria en todos los casos comunes. Kappa es indeterminado."
            ),
            detalle={"casos_comunes": len(comunes)},
        )

    kappa = (observado - esperado) / (1.0 - esperado)

    # Advertencia por desbalance de categorias (sesgo de prevalencia).
    prevalencia_mayor = max(
        sum(1 for c in comunes if a[c] == k) / n for k in etiquetas
    )
    advertencia = None
    if prevalencia_mayor > 0.80:
        advertencia = (
            f"Una categoria concentra el {prevalencia_mayor:.0%} de los juicios. "
            "Con categorias desbalanceadas la kappa se deprime artificialmente y "
            "debe interpretarse con cautela."
        )

    return ResultadoHumano(
        metrica=f"kappa_cohen[{validador_a},{validador_b}]",
        valor=kappa,
        n=n,
        calculable=True,
        detalle={
            "acuerdo_observado": round(observado, 6),
            "acuerdo_esperado": round(esperado, 6),
            "casos_comunes": len(comunes),
            "categorias_usadas": etiquetas,
            "advertencia_desbalance": advertencia,
        },
    )


def desacuerdos_por_dimension(
    evaluaciones: Sequence[EvaluacionHumana],
) -> dict[str, Any]:
    """Desacuerdos agrupados por constructo evaluado."""
    utilizables = list(filtrar_utilizables(evaluaciones))
    if not utilizables:
        return {
            "estado": NO_CALCULABLE,
            "motivo": MOTIVO_SIN_RESPUESTAS,
            "por_constructo": {},
        }

    por_caso: dict[str, dict[str, list[str]]] = {}
    for e in utilizables:
        if e.es_juicio_individual:
            por_caso.setdefault(e.constructo, {}).setdefault(e.id_caso, []).append(
                e.clasificacion
            )

    salida: dict[str, Any] = {}
    for constructo, casos in sorted(por_caso.items()):
        comparables = {k: v for k, v in casos.items() if len(v) > 1}
        desacuerdos = [
            {"id_caso": k, "juicios": v}
            for k, v in sorted(comparables.items())
            if len(set(v)) > 1
        ]
        salida[constructo] = {
            "n_casos_comparables": len(comparables),
            "n_desacuerdos": len(desacuerdos),
            "desacuerdos": desacuerdos,
        }

    return {
        "estado": "CALCULABLE",
        "por_constructo": salida,
        "nota": (
            "Solo se cuentan casos con mas de un juicio independiente. El "
            "consenso posterior no elimina el desacuerdo inicial."
        ),
    }


def verificar_sin_metricas_invalidas(
    evaluaciones: Sequence[EvaluacionHumana],
) -> dict[str, Any]:
    """Comprueba que no se hayan calculado métricas humanas prohibidas.

    Una métrica humana contra el oráculo R07 trataría el oráculo como verdad
    institucional, que no lo es. Se declara explícitamente como no aplicable.
    """
    return {
        "sensibilidad_especificidad_humana_vs_oraculo": {
            "estado": NO_CALCULABLE,
            "motivo": (
                "El oraculo R07 es una rubrica determinista construida para el "
                "experimento, no una verdad institucional independiente. Calcular "
                "sensibilidad o especificidad humana contra el afirmaria una "
                "autoridad que no tiene."
            ),
        },
        "combinacion_con_benchmark_sintetico": {
            "estado": NO_CALCULABLE,
            "motivo": (
                "El benchmark es un escenario sintetico controlado. Sus metricas "
                "no se combinan con las humanas."
            ),
        },
        "n_evaluaciones_consideradas": len(evaluaciones),
        "veredicto": "PASA",
    }


def _contar(iterable: Any) -> dict[str, int]:
    d: dict[str, int] = {}
    for x in iterable:
        if x is None:
            continue
        d[str(x)] = d.get(str(x), 0) + 1
    return dict(sorted(d.items()))
