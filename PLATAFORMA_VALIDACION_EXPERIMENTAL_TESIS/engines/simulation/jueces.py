"""Cinco jueces artificiales de discernimiento (R06).

Los cinco jueces son los definidos en R05, ahora alimentados por las evidencias
clasificadas por temporalidad del adaptador R06:

    J1  Identificación del contenido
    J2  Procedencia
    J3  Relaciones
    J4  Condiciones institucionales
    J5  Uso real y validación por autoridad

Garantía estructural que este módulo implementa:

    **Los jueces se ejecutan ANTES de conocer ``Y_ref_simulada``.** La firma de
    cada juez recibe únicamente evidencias; no existe parámetro por el que la
    referencia pueda entrar. La prueba de no fuga verifica que la referencia no
    aparece en el espacio de entrada de ningún juez.

Cada juez produce decisión, probabilidad inicial, evidencias, reglas,
justificación e incertidumbre — todo por separado y sin promediar en silencio.

Sobre la señal cruda. Las probabilidades de los jueces son **señales crudas**
construidas desde la suficiencia y la coherencia de la evidencia. No son
probabilidades calibradas: la calibración es precisamente lo que el experimento
evalúa después. Se conservan sin modificar.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Callable, Mapping, Sequence

import numpy as np

from engines.simulation.contratos import EvidenciaSimulada
from engines.simulation.simulador import ContextoUnidad

# ---------------------------------------------------------------------------
# Identificadores de los jueces
# ---------------------------------------------------------------------------

JUEZ_CONTENIDO = "J1_IDENTIFICACION_CONTENIDO"
JUEZ_PROCEDENCIA = "J2_PROCEDENCIA"
JUEZ_RELACIONES = "J3_RELACIONES"
JUEZ_CONDICIONES = "J4_CONDICIONES_INSTITUCIONALES"
JUEZ_USO = "J5_USO_REAL_Y_AUTORIDAD"

JUECES: tuple[str, ...] = (
    JUEZ_CONTENIDO,
    JUEZ_PROCEDENCIA,
    JUEZ_RELACIONES,
    JUEZ_CONDICIONES,
    JUEZ_USO,
)

DESCRIPCION_JUECES: dict[str, str] = {
    JUEZ_CONTENIDO: (
        "Evalúa si el contenido está identificado y delimitado: asignatura, "
        "grupo, créditos y estructura académica observables."
    ),
    JUEZ_PROCEDENCIA: (
        "Evalúa la procedencia de la evidencia: si proviene de la fuente "
        "institucional, si es derivada por regla declarada o si está ausente."
    ),
    JUEZ_RELACIONES: (
        "Evalúa las relaciones entre evidencias: coherencia interna, "
        "multiplicidad de actividades, correspondencia entre campos."
    ),
    JUEZ_CONDICIONES: (
        "Evalúa las condiciones institucionales: completitud de la propuesta, "
        "horario, aula, docente y consistencia administrativa."
    ),
    JUEZ_USO: (
        "Evalúa el uso real y la validación por autoridad: evidencia posterior "
        "de uso operativo y ausencia de contradicciones abiertas."
    ),
}

#: Ponderación declarada de los jueces en el algoritmo combinado.
#:
#: Parámetros del experimento, no tasas históricas. Suma 1,0 (verificado por
#: prueba). El juez de condiciones recibe el peso mayor porque mide la completitud
#: institucional, que es la condición de publicabilidad.
PESOS_JUECES: dict[str, float] = {
    JUEZ_CONTENIDO: 0.20,
    JUEZ_PROCEDENCIA: 0.15,
    JUEZ_RELACIONES: 0.20,
    JUEZ_CONDICIONES: 0.25,
    JUEZ_USO: 0.20,
}


def verificar_pesos_jueces() -> dict[str, Any]:
    suma = sum(PESOS_JUECES.values())
    return {
        "pesos": dict(PESOS_JUECES),
        "suma": round(suma, 10),
        "valida": abs(suma - 1.0) < 1e-9 and all(
            w >= 0 for w in PESOS_JUECES.values()
        ),
        "fundamento": "PARAMETRICA — ponderación declarada del experimento.",
    }


# ---------------------------------------------------------------------------
# Salida de un juez
# ---------------------------------------------------------------------------


@dataclass(frozen=True, slots=True)
class JuicioJuez:
    """Juicio de un juez artificial sobre una unidad.

    ``probabilidad_inicial`` es la señal **cruda**: se conserva sin modificar y es
    la que se calibra después. Sobrescribirla destruiría la comparación antes /
    después que el experimento necesita.
    """

    juez: str
    id_unidad: str
    decision: str
    probabilidad_inicial: float
    incertidumbre: float
    evidencias: tuple[str, ...]
    reglas: tuple[str, ...]
    justificacion: str
    componentes: dict[str, float] = field(default_factory=dict)

    def como_diccionario(self) -> dict[str, Any]:
        return {
            "juez": self.juez,
            "id_unidad": self.id_unidad,
            "decision": self.decision,
            "probabilidad_inicial": round(self.probabilidad_inicial, 6),
            "incertidumbre": round(self.incertidumbre, 6),
            "evidencias": list(self.evidencias),
            "reglas": list(self.reglas),
            "justificacion": self.justificacion,
            "componentes": {k: round(v, 6) for k, v in self.componentes.items()},
        }


def _dec(prob: float) -> str:
    """Umbral declarado de decisión del juez: 0,5 con banda de indiferencia."""
    if prob >= 0.65:
        return "FAVORABLE"
    if prob <= 0.35:
        return "NO_FAVORABLE"
    return "INDETERMINADO"


def _incert(p: float) -> float:
    return float(min(1.0, max(0.0, 1.0 - abs(2.0 * p - 1.0))))


def _v(ev: Mapping[str, EvidenciaSimulada], nombre: str) -> Any:
    e = ev.get(nombre)
    if e is None or e.tipo == "AUSENTE":
        return None
    return e.valor


def _hay(ev: Mapping[str, EvidenciaSimulada], nombre: str) -> bool:
    e = ev.get(nombre)
    return e is not None and e.tipo != "AUSENTE" and e.valor is not None


def _mapear_senal(bruto: float, *, centro: float, escala: float) -> float:
    """Mapea una señal bruta a una probabilidad centrada y con dispersión real.

    **Corrección de un defecto metodológico medido en el piloto de R06.** La
    primera versión sumaba pesos que, sobre las unidades reales, resultaban casi
    constantes: tres de los cinco jueces producían sólo **dos** valores distintos
    y saturaban todas las unidades como FAVORABLE. Un juez cuya señal no varía no
    aporta discernimiento, y además **destruye la calibración**: PAV, alimentado
    con una señal casi constante, ajusta una escalera sobre ruido y produce
    valores extremos que empeoran el Brier fuera de muestra (medido: Brier del
    combinado pasó de 0,135 a 0,211 y Log Loss de 0,44 a 4,12).

    La corrección es de **diseño**, no de ajuste de métricas: la señal de cada juez
    se centra en ``centro`` y se reescala con ``escala``, de modo que:

    * la probabilidad refleja la **evidencia** y no el peso declarado;
    * las unidades difieren entre sí (la señal tiene dispersión real);
    * ningún juez satura en 0 o 1, lo que preserva la posibilidad de corregir.

    ``centro`` y ``escala`` son parámetros declarados del experimento. No son
    tasas históricas y se publican como tales.
    """
    p = centro + escala * (bruto - centro)
    return float(min(0.98, max(0.02, p)))


def _acotar(x: float, lo: float = 0.0, hi: float = 1.0) -> float:
    return float(min(hi, max(lo, x)))


def _norm_log1p(valor: float | None, *, techo: float) -> float | None:
    """Normaliza una magnitud positiva con log1p, acotada a [0, 1].

    Se usa ``log1p`` y no una escala lineal porque las magnitudes de la fuente
    (inscritos, número de actividades) tienen cola larga: una unidad con 200
    inscritos no debe dominar la señal frente a una con 25.

    Un valor ausente devuelve ``None``: **no se completa con cero**, que sería
    afirmar que la magnitud vale cero cuando la fuente no la informa.
    """
    if valor is None:
        return None
    if valor < 0:
        return 0.0
    return _acotar(np.log1p(float(valor)) / np.log1p(techo))


def _media_disponible(pares: Sequence[tuple[float | None, float]]) -> tuple[float, float]:
    """Promedio ponderado sobre los componentes **disponibles**.

    Devuelve ``(senal, cobertura)``. ``cobertura`` es la fracción de peso que sí
    estaba disponible. Un componente ausente se **excluye y se renormaliza**, en
    lugar de tratarse como cero: es la misma disciplina que el resto del proyecto.

    **Corrección de un defecto real (R06-D08).** La renormalización, por sí sola,
    tiene un efecto perverso medido: al excluir componentes ausentes y repartir su
    peso entre los presentes, **menos evidencia produce una señal más alta**. Se
    midió que la ausencia declarada de inscritos emitía p = 0,93, **por encima**
    del uso observado (p = 0,837). Eso invierte la distinción conceptual que el
    proyecto sostiene en todo lo demás: la ausencia no es una evidencia negativa,
    pero tampoco puede ser **mejor** que la evidencia positiva.

    La corrección es de diseño y explícita: la señal se **atenúa por la cobertura**
    de la evidencia, de modo que una unidad con poca evidencia disponible tienda a
    la incertidumbre (0,5) en lugar de a la confianza. La cobertura se devuelve
    aparte para que el llamador pueda publicarla.
    """
    peso_total = sum(w for v, w in pares if v is not None)
    if peso_total <= 0:
        return 0.5, 0.0
    senal = sum(v * w for v, w in pares if v is not None) / peso_total
    peso_declarado = sum(w for _, w in pares) or 1.0
    cobertura = peso_total / peso_declarado
    # Atenuación hacia la incertidumbre cuando falta evidencia. El factor 0,5
    # limita la corrección: una unidad con la mitad de la evidencia disponible no
    # queda reducida a la incertidumbre total, sino moderada hacia ella.
    senal_atenuada = 0.5 + (senal - 0.5) * (0.5 + 0.5 * cobertura)
    return float(senal_atenuada), float(cobertura)


# ---------------------------------------------------------------------------
# J1 — Identificación del contenido
# ---------------------------------------------------------------------------


def juez_contenido(ctx_ev: Mapping[str, EvidenciaSimulada]) -> JuicioJuez:
    """Mide si el contenido está identificado, delimitado y con sustancia.

    Usa evidencia **continua**: densidad de actividades, créditos relativos a la
    mediana del periodo y completitud de campos. Los indicadores binarios se
    conservan como componentes, pero ya no dominan la señal: sobre las unidades
    reales eran constantes y anulaban la varianza.
    """
    reglas: list[str] = []
    componentes: dict[str, float] = {}

    densidad = _norm_log1p(_v(ctx_ev, "n_filas"), techo=20)
    creditos = _norm_log1p(_v(ctx_ev, "creditos"), techo=10)
    creditos_rel = _v(ctx_ev, "creditos_relativos")
    completitud = _v(ctx_ev, "completitud_campos")
    area = 1.0 if _hay(ctx_ev, "nombre_area") else None

    if _hay(ctx_ev, "creditos"):
        reglas.append("J1-R01")
    if _hay(ctx_ev, "nombre_area"):
        reglas.append("J1-R02")
    cr = _v(ctx_ev, "creditos")
    if cr is not None and cr > 0:
        reglas.append("J1-R03")
    elif cr == 0:
        reglas.append("J1-R04")
    if densidad is not None:
        reglas.append("J1-R05")

    # Aporte continuo: cuánta actividad y cuánta carga académica sostiene.
    aporte_creditos = (
        _acotar(creditos_rel / 2.0) if creditos_rel is not None else creditos
    )
    senal, cobertura = _media_disponible([
        (densidad, 0.25),
        (aporte_creditos, 0.25),
        (completitud, 0.30),
        (area, 0.20),
    ])

    componentes["densidad_actividades_norm"] = round(densidad, 6) if densidad is not None else float("nan")
    componentes["creditos_norm"] = round(creditos, 6) if creditos is not None else float("nan")
    componentes["creditos_relativos_norm"] = (
        round(_acotar(creditos_rel / 2.0), 6) if creditos_rel is not None else float("nan")
    )
    componentes["completitud_campos"] = round(completitud, 6) if completitud is not None else float("nan")
    componentes["senal_bruta"] = round(senal, 6)
    componentes["cobertura_evidencia"] = round(cobertura, 6)

    # Centro 0,55: el contenido de una unidad real rara vez es nulo; la escala
    # amplía la dispersión para que la señal discrimine.
    p = _mapear_senal(senal, centro=0.55, escala=1.55)
    p = _acotar(p, 0.02, 0.97)
    componentes["senal_mapeada"] = round(p, 6)

    if p >= 0.65:
        just = ("El contenido está identificado y delimitado: la unidad declara "
                "actividad, carga académica y campos observables suficientes.")
    elif p <= 0.35:
        just = ("El contenido no está suficientemente identificado: la unidad "
                "declara poca actividad o pocos campos observables.")
    else:
        just = ("Identificación parcial del contenido: parte de los campos está "
                "presente y parte no.")

    return JuicioJuez(
        juez=JUEZ_CONTENIDO, id_unidad="",
        decision=_dec(p), probabilidad_inicial=p, incertidumbre=_incert(p),
        evidencias=("n_filas", "creditos", "creditos_relativos",
                    "completitud_campos", "nombre_area"),
        reglas=tuple(reglas), justificacion=just, componentes=componentes,
    )


# ---------------------------------------------------------------------------
# J2 — Procedencia
# ---------------------------------------------------------------------------


def juez_procedencia(ctx_ev: Mapping[str, EvidenciaSimulada]) -> JuicioJuez:
    """Mide la calidad y la cobertura de la procedencia de la evidencia.

    Componente continuo principal: la **cobertura de evidencia** (fracción de los
    campos observables que la fuente sí informa), que varía entre unidades. La
    proporción de evidencia ausente se conserva como penalización.
    """
    reglas: list[str] = []

    total = len(ctx_ev)
    ausentes = sum(1 for e in ctx_ev.values() if e.tipo == "AUSENTE")
    previas = sum(1 for e in ctx_ev.values() if e.tipo == "PREVIA")
    inferidas = sum(1 for e in ctx_ev.values() if e.tipo == "INFERIDA")
    posteriores = sum(1 for e in ctx_ev.values() if e.tipo == "POSTERIOR")

    if previas:
        reglas.append("J2-R01")
    if ausentes:
        reglas.append("J2-R02")
    if posteriores:
        reglas.append("J2-R03")

    prop_previas = previas / total if total else None
    prop_ausentes = ausentes / total if total else None
    prop_inferidas = inferidas / total if total else None

    # Cobertura declarada por el adaptador: varía entre unidades y es la señal
    # continua que da capacidad de discriminación a este juez.
    completitud = _v(ctx_ev, "completitud_campos")
    densidad = _norm_log1p(_v(ctx_ev, "n_filas"), techo=20)
    docente = 1.0 if _hay(ctx_ev, "n_docentes") else 0.0

    senal, cobertura = _media_disponible([
        (completitud, 0.45),
        (densidad, 0.20),
        (docente, 0.15),
        (prop_previas, 0.20),
    ])
    # Penalización por evidencia ausente, aplicada sobre la señal ya calculada.
    if prop_ausentes:
        senal = _acotar(senal * (1.0 - 0.35 * prop_ausentes))

    componentes = {
        "proporcion_previas": round(prop_previas, 6) if prop_previas is not None else float("nan"),
        "proporcion_ausentes": round(prop_ausentes, 6) if prop_ausentes is not None else float("nan"),
        "proporcion_inferidas": round(prop_inferidas, 6) if prop_inferidas is not None else float("nan"),
        "completitud_campos": round(completitud, 6) if completitud is not None else float("nan"),
        "senal_bruta": round(senal, 6),
        "cobertura_evidencia": round(cobertura, 6),
    }

    p = _mapear_senal(senal, centro=0.62, escala=1.45)
    p = _acotar(p, 0.02, 0.97)
    componentes["senal_mapeada"] = round(p, 6)

    if p >= 0.65:
        just = ("La evidencia procede de la fuente institucional con cobertura "
                "suficiente y trazabilidad declarada.")
    elif p <= 0.35:
        just = ("Procedencia débil: la cobertura de evidencia es baja y predomina "
                "la ausencia declarada.")
    else:
        just = ("Procedencia parcial: conviven evidencia de fuente, derivada y "
                "ausente.")

    return JuicioJuez(
        juez=JUEZ_PROCEDENCIA, id_unidad="",
        decision=_dec(p), probabilidad_inicial=p, incertidumbre=_incert(p),
        evidencias=tuple(sorted(ctx_ev)),
        reglas=tuple(reglas), justificacion=just, componentes=componentes,
    )


# ---------------------------------------------------------------------------
# J3 — Relaciones
# ---------------------------------------------------------------------------


def juez_relaciones(ctx_ev: Mapping[str, EvidenciaSimulada]) -> JuicioJuez:
    """Mide la coherencia de las relaciones entre evidencias.

    Componente continuo: la **cobertura docente** (docentes declarados sobre
    actividades) y la **diversidad temporal**. Una contradicción verificable
    limita la probabilidad con dureza; una ausencia, no.
    """
    reglas: list[str] = []

    contrad = _v(ctx_ev, "contradicciones") or []
    if contrad:
        reglas.append("J3-R01")
    else:
        reglas.append("J3-R02")

    nivel = _v(ctx_ev, "nivel_unidad")
    if nivel in ("PREGRADO", "POSGRADO"):
        reglas.append("J3-R03")
    else:
        reglas.append("J3-R04")

    mixto = bool(_v(ctx_ev, "nivel_mixto"))
    if mixto:
        reglas.append("J3-R05")

    cobertura_doc = _v(ctx_ev, "cobertura_docente")
    diversidad = _norm_log1p(_v(ctx_ev, "diversidad_temporal"), techo=7)
    creditos_rel = _v(ctx_ev, "creditos_relativos")
    completitud = _v(ctx_ev, "completitud_campos")

    nivel_ok = 1.0 if nivel in ("PREGRADO", "POSGRADO") else 0.0
    coherencia = _acotar(cobertura_doc) if cobertura_doc is not None else None
    aporte_creditos = (
        _acotar(creditos_rel / 2.0) if creditos_rel is not None else None
    )

    senal, cobertura = _media_disponible([
        (coherencia, 0.25),
        (diversidad, 0.20),
        (aporte_creditos, 0.20),
        (completitud, 0.20),
        (nivel_ok, 0.15),
    ])

    componentes = {
        "sin_contradiccion": 0.0 if contrad else 1.0,
        "nivel_sostenido": nivel_ok,
        "nivel_coherente": 0.0 if mixto else 1.0,
        "cobertura_docente": round(cobertura_doc, 6) if cobertura_doc is not None else float("nan"),
        "diversidad_temporal_norm": round(diversidad, 6) if diversidad is not None else float("nan"),
        "senal_bruta": round(senal, 6),
        "cobertura_evidencia": round(cobertura, 6),
    }

    # Una contradicción abierta limita la señal: la relación está rota.
    if contrad:
        senal = min(senal, 0.30)
        componentes["senal_bruta_limitada_por_contradiccion"] = round(senal, 6)

    p = _mapear_senal(senal, centro=0.58, escala=1.50)
    p = _acotar(p, 0.02, 0.97)
    componentes["senal_mapeada"] = round(p, 6)

    if contrad:
        just = ("Se detecta una contradicción verificable entre inscritos y "
                "capacidad dentro de una fila de la unidad.")
    elif p >= 0.65:
        just = "Las relaciones entre evidencias son coherentes y sin contradicción."
    elif p <= 0.35:
        just = ("Las relaciones no pueden sostenerse: la evidencia no permite "
                "vincular los campos entre sí.")
    else:
        just = ("Relaciones parcialmente coherentes: existe al menos una "
                "discrepancia declarada sin contradicción abierta.")

    return JuicioJuez(
        juez=JUEZ_RELACIONES, id_unidad="",
        decision=_dec(p), probabilidad_inicial=p, incertidumbre=_incert(p),
        evidencias=("contradicciones", "nivel_unidad", "nivel_mixto",
                    "cobertura_docente", "diversidad_temporal",
                    "creditos_relativos", "completitud_campos"),
        reglas=tuple(reglas), justificacion=just, componentes=componentes,
    )


# ---------------------------------------------------------------------------
# J4 — Condiciones institucionales
# ---------------------------------------------------------------------------


def juez_condiciones(ctx_ev: Mapping[str, EvidenciaSimulada]) -> JuicioJuez:
    """Mide la completitud de las condiciones institucionales de la oferta.

    Componente continuo: **completitud de campos** y **densidad de actividades**.
    La ausencia de docente se registra como ausencia —la fuente no informa— y por
    eso entra como componente disponible/no disponible, no como incumplimiento.
    """
    reglas: list[str] = []

    if _hay(ctx_ev, "n_docentes"):
        reglas.append("J4-R01")
    else:
        reglas.append("J4-R02")

    if _v(ctx_ev, "tiene_horario"):
        reglas.append("J4-R03")
    if _v(ctx_ev, "tiene_aula"):
        reglas.append("J4-R04")

    suficiente = bool(_v(ctx_ev, "evidencia_suficiente"))
    if suficiente:
        reglas.append("J4-R05")
    else:
        reglas.append("J4-R06")

    completitud = _v(ctx_ev, "completitud_campos")
    densidad = _norm_log1p(_v(ctx_ev, "n_filas"), techo=20)
    docente = 1.0 if _hay(ctx_ev, "n_docentes") else None
    horario = 1.0 if _v(ctx_ev, "tiene_horario") else 0.0
    capacidad = 1.0 if _hay(ctx_ev, "capacidad") else None
    diversidad = _norm_log1p(_v(ctx_ev, "diversidad_temporal"), techo=7)

    senal, cobertura = _media_disponible([
        (completitud, 0.34),
        (densidad, 0.16),
        (docente, 0.18),
        (diversidad, 0.16),
        (capacidad, 0.10),
        (horario, 0.06),
    ])

    componentes = {
        "completitud_campos": round(completitud, 6) if completitud is not None else float("nan"),
        "densidad_actividades_norm": round(densidad, 6) if densidad is not None else float("nan"),
        "docente_declarado": 1.0 if _hay(ctx_ev, "n_docentes") else 0.0,
        "horario_declarado": horario,
        "aula_declarada": 1.0 if _v(ctx_ev, "tiene_aula") else 0.0,
        "capacidad_declarada": 1.0 if _hay(ctx_ev, "capacidad") else 0.0,
        "evidencia_suficiente": 1.0 if suficiente else 0.0,
        "senal_bruta": round(senal, 6),
        "cobertura_evidencia": round(cobertura, 6),
    }

    p = _mapear_senal(senal, centro=0.55, escala=1.55)
    p = _acotar(p, 0.02, 0.97)
    componentes["senal_mapeada"] = round(p, 6)

    if p >= 0.65:
        just = ("Las condiciones institucionales están satisfechas: la propuesta "
                "declara los elementos requeridos para publicarse.")
    elif p <= 0.35:
        just = ("Condiciones institucionales incompletas: faltan elementos que la "
                "propuesta requiere para sostener la publicación.")
    else:
        just = ("Condiciones institucionales parciales: la propuesta es "
                "verificable en parte de sus elementos.")

    return JuicioJuez(
        juez=JUEZ_CONDICIONES, id_unidad="",
        decision=_dec(p), probabilidad_inicial=p, incertidumbre=_incert(p),
        evidencias=("completitud_campos", "n_filas", "n_docentes",
                    "tiene_horario", "tiene_aula", "capacidad",
                    "diversidad_temporal", "evidencia_suficiente"),
        reglas=tuple(reglas), justificacion=just, componentes=componentes,
    )


# ---------------------------------------------------------------------------
# J5 — Uso real y validación por autoridad
# ---------------------------------------------------------------------------


def juez_uso(ctx_ev: Mapping[str, EvidenciaSimulada]) -> JuicioJuez:
    """Mide el uso operativo observado y la ausencia de contradicción abierta.

    La evidencia de uso es **posterior** a la publicación: aquí sí corresponde
    consultarla, porque este juez evalúa el uso real y no la construcción. Se
    declara explícitamente para que no se confunda con evidencia previa.

    Componente continuo principal: la **ocupación** (inscritos sobre capacidad),
    que varía entre unidades y es la señal con más contenido del conjunto.
    """
    reglas: list[str] = []

    inscritos = _v(ctx_ev, "inscritos")
    tiene_uso = inscritos is not None and inscritos > 0
    if tiene_uso:
        reglas.append("J5-R01")
    elif inscritos is None:
        reglas.append("J5-R02")  # ausencia declarada, no negativa
    else:
        reglas.append("J5-R03")  # cero inscritos: ausencia de uso en el corte

    contrad = _v(ctx_ev, "contradicciones") or []
    if contrad:
        reglas.append("J5-R04")
    if _v(ctx_ev, "ocupacion") is not None:
        reglas.append("J5-R05")

    ocupacion = _v(ctx_ev, "ocupacion")
    # La ocupación se acota a [0,1] para la señal: por encima de 1 indica
    # sobrecupo, que ya se registra como contradicción, no como más calidad.
    #
    # Medido sobre las unidades reales: la ocupación de la fuente es **alta y
    # comprimida** (la mayoría entre 0,6 y 1,4). Mapearla linealmente saturaba el
    # juez en el techo (207 de 240 unidades en 0,95), lo que anula su capacidad de
    # discriminar. Se usa una escala de referencia declarada —ocupación 1,5 como
    # techo— porque la distribución real no cubre [0,1].
    ocupacion_norm = _acotar(ocupacion / 1.5) if ocupacion is not None else None
    volumen = _norm_log1p(inscritos, techo=60)
    sin_contrad = 0.0 if contrad else 1.0
    capacidad = 1.0 if _hay(ctx_ev, "capacidad") else None

    senal, cobertura = _media_disponible([
        (ocupacion_norm, 0.40),
        (volumen, 0.25),
        (sin_contrad, 0.25),
        (capacidad, 0.10),
    ])

    componentes = {
        "ocupacion": round(ocupacion, 6) if ocupacion is not None else float("nan"),
        "ocupacion_norm": round(ocupacion_norm, 6) if ocupacion_norm is not None else float("nan"),
        "volumen_uso_norm": round(volumen, 6) if volumen is not None else float("nan"),
        "sin_contradiccion_abierta": sin_contrad,
        "capacidad_declarada": 1.0 if _hay(ctx_ev, "capacidad") else 0.0,
        "senal_bruta": round(senal, 6),
        "cobertura_evidencia": round(cobertura, 6),
    }

    p = _mapear_senal(senal, centro=0.58, escala=1.35)
    # La ausencia de uso no equivale a falta de calidad: se acota el suelo.
    p = _acotar(p, 0.10, 0.93)
    componentes["senal_mapeada"] = round(p, 6)

    if tiene_uso:
        just = ("Se observa uso operativo de la oferta: los estudiantes se "
                "inscribieron. Es evidencia de uso, no aprobación institucional.")
    elif inscritos is None:
        just = ("No se dispone de evidencia de uso: la fuente no informa "
                "inscritos. La ausencia se declara y no se convierte en cero.")
    else:
        just = ("No se observa uso en el corte: la unidad no registra inscritos. "
                "No se interpreta como falta de calidad.")

    return JuicioJuez(
        juez=JUEZ_USO, id_unidad="",
        decision=_dec(p), probabilidad_inicial=p, incertidumbre=_incert(p),
        evidencias=("ocupacion", "inscritos", "contradicciones", "capacidad"),
        reglas=tuple(reglas), justificacion=just, componentes=componentes,
    )


# ---------------------------------------------------------------------------
# Ejecución de los cinco jueces
# ---------------------------------------------------------------------------

#: Registro de las funciones de juez. La clave es el identificador del juez.
FUNCIONES_JUEZ: dict[
    str, Callable[[Mapping[str, EvidenciaSimulada]], JuicioJuez]
] = {
    JUEZ_CONTENIDO: juez_contenido,
    JUEZ_PROCEDENCIA: juez_procedencia,
    JUEZ_RELACIONES: juez_relaciones,
    JUEZ_CONDICIONES: juez_condiciones,
    JUEZ_USO: juez_uso,
}


def ejecutar_jueces(ctx: ContextoUnidad) -> list[JuicioJuez]:
    """Ejecuta los cinco jueces sobre una unidad.

    La firma **solo** recibe el contexto con sus evidencias. No existe parámetro
    por el que la referencia ``Y_ref_simulada`` pueda entrar: los jueces no pueden
    conocerla porque no se les pasa.
    """
    return [
        FUNCIONES_JUEZ[juez](ctx.evidencias) for juez in JUECES
    ]


def combinacion_ponderada(juicios: Sequence[JuicioJuez]) -> dict[str, Any]:
    """Combina los cinco juicios en el algoritmo combinado.

    Conserva **cada** probabilidad individual: el promedio no sustituye a las
    partes. La incertidumbre combinada se propaga por la regla de la varianza de
    una suma ponderada con independencia declarada como supuesto.
    """
    aportes: list[dict[str, Any]] = []
    peso_total = 0.0
    for j in juicios:
        peso = PESOS_JUECES.get(j.juez)
        if peso is None:
            continue
        aportes.append(
            {
                "juez": j.juez,
                "probabilidad_inicial": round(j.probabilidad_inicial, 6),
                "peso": peso,
                "contribucion": round(peso * j.probabilidad_inicial, 6),
                "decision": j.decision,
                "incertidumbre": round(j.incertidumbre, 6),
            }
        )
        peso_total += peso

    if peso_total <= 0:
        return {"aportes": [], "probabilidad_combinada": None}

    p = sum(a["peso"] * a["probabilidad_inicial"] for a in aportes) / peso_total
    var = sum(
        (a["peso"] / peso_total) ** 2 * (a["probabilidad_inicial"] * (1 - a["probabilidad_inicial"]))
        for a in aportes
    )
    return {
        "aportes": aportes,
        "peso_total": round(peso_total, 6),
        "probabilidad_combinada": round(float(p), 6),
        "varianza_combinada": round(float(var), 8),
        "incertidumbre_combinada": round(float(np.sqrt(var)), 6),
        "supuesto": ("La varianza combinada supone independencia entre jueces; "
                     "es un supuesto declarado, no una propiedad demostrada."),
    }
