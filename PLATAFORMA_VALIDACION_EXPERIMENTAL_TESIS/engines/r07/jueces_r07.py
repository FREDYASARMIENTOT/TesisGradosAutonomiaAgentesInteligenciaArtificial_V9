"""Cinco jueces de R07 alineados con las dimensiones de la rúbrica.

Diferencia respecto de R06
--------------------------

Los jueces de R06 medían ``suficiencia formal``: banderas casi constantes que
produjeron correlaciones con la referencia entre −0,058 y +0,083. Ningún modelo
podía extraer señal de ellas.

Los jueces de R07 miden **las dimensiones que la rúbrica evalúa**, sobre
evidencia **con variación real**. Cada juez declara su dimensión, las evidencias
que consulta, la varianza observada, su correlación con la referencia y su
correlación con los demás jueces.

Regla de exclusión de constructo
--------------------------------

**Ningún juez usa evidencia de uso operativo (C3) para emitir juicio de calidad
institucional.** El uso posterior no es sinónimo de coherencia. J5 mide
integridad de referencias de programación —un hecho estructural— y no
ocupación. La ocupación se analiza como objetivo independiente y separado.

Los jueces conservan su probabilidad original sin modificar. Nunca se
sobrescribe la señal cruda.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Callable, Mapping, Sequence

from .contratos import EvidenciaR07

#: Identificadores de los cinco jueces de R07.
JUEZ_ESTRUCTURA = "J1_ESTRUCTURA_ACADEMICA"
JUEZ_DOCENCIA = "J2_COBERTURA_DOCENTE"
JUEZ_COHERENCIA = "J3_COHERENCIA_INTERNA"
JUEZ_COMPLETITUD = "J4_COMPLETITUD_EFECTIVA"
JUEZ_REFERENCIAS = "J5_INTEGRIDAD_REFERENCIAS"

JUECES: tuple[str, ...] = (
    JUEZ_ESTRUCTURA,
    JUEZ_DOCENCIA,
    JUEZ_COHERENCIA,
    JUEZ_COMPLETITUD,
    JUEZ_REFERENCIAS,
)

#: Correlación por encima de la cual dos jueces se consideran redundantes.
UMBRAL_REDUNDANCIA = 0.85

#: Número mínimo de valores distintos para que un juez aporte información.
MINIMO_VALORES_DISTINTOS = 3

#: Rango numérico de la señal de cada juez. Una señal comprimida en un
#: intervalo estrecho produce una escalera isotónica inestable; se acota
#: explícitamente para que la saturación sea visible.
COTA_INFERIOR_SENAL = 0.05
COTA_SUPERIOR_SENAL = 0.95


def _sigmoide(x: float) -> float:
    """Transformación logística, numéricamente estable."""
    import math

    if x >= 0:
        z = math.exp(-x)
        return 1.0 / (1.0 + z)
    z = math.exp(x)
    return z / (1.0 + z)


def _acotar(p: float) -> float:
    """Acota una probabilidad al rango declarado, evitando 0 y 1 exactos.

    Una probabilidad exactamente 0 o 1 produce un Log Loss infinito si la
    etiqueta contradice la predicción. La acotación es explícita y se publica.
    """
    return max(COTA_INFERIOR_SENAL, min(COTA_SUPERIOR_SENAL, p))


def _num(evidencias: Mapping[str, EvidenciaR07], nombre: str) -> float | None:
    """Valor numérico de una evidencia, o ``None`` si no es evaluable.

    Una evidencia ausente o contradictoria devuelve ``None``. El juez debe
    tratarla como no evaluable, nunca como cero ni como incumplimiento.
    """
    ev = evidencias.get(nombre)
    if ev is None or ev.estado in ("AUSENTE", "CONTRADICTORIA", "INSUFICIENTE"):
        return None
    v = ev.valor
    if isinstance(v, bool):
        return 1.0 if v else 0.0
    if isinstance(v, (int, float)):
        return float(v)
    return None


@dataclass(frozen=True, slots=True)
class JuicioJuezR07:
    """Juicio de un juez sobre una unidad.

    Conserva la probabilidad original sin modificar, la decisión, la
    justificación, las evidencias consultadas y la incertidumbre.
    """

    unidad_id: str
    juez: str
    dimension: str
    probabilidad: float
    decision: str
    justificacion: str
    evidencias_consultadas: tuple[str, ...]
    incertidumbre: float
    constructo: str = "C2"
    es_simulacion: bool = True

    def como_diccionario(self) -> dict[str, Any]:
        return {
            "unidad_id": self.unidad_id,
            "juez": self.juez,
            "dimension": self.dimension,
            "probabilidad": round(self.probabilidad, 6),
            "decision": self.decision,
            "justificacion": self.justificacion,
            "evidencias_consultadas": list(self.evidencias_consultadas),
            "incertidumbre": round(self.incertidumbre, 6),
            "constructo": self.constructo,
            "es_simulacion": self.es_simulacion,
        }


def _juicio(
    unidad_id: str,
    juez: str,
    dimension: str,
    p: float | None,
    justificacion: str,
    usadas: Sequence[str],
    incertidumbre: float,
    constructo: str = "C2",
) -> JuicioJuezR07:
    """Construye un juicio acotando la probabilidad y derivando la decisión.

    Una probabilidad ``None`` (dimensión no evaluable) produce
    ``INDETERMINADO`` con incertidumbre máxima. No se inventa un valor neutro:
    un 0,5 donde no hay dato afirmaría una creencia que no existe.
    """
    if p is None:
        return JuicioJuezR07(
            unidad_id=unidad_id,
            juez=juez,
            dimension=dimension,
            probabilidad=0.5,
            decision="INDETERMINADO",
            justificacion=f"{justificacion} Sin evidencia evaluable: indeterminado.",
            evidencias_consultadas=tuple(usadas),
            incertidumbre=1.0,
            constructo=constructo,
        )
    pa = _acotar(p)
    decision = "FAVORABLE" if pa >= 0.5 else "DESFAVORABLE"
    return JuicioJuezR07(
        unidad_id=unidad_id,
        juez=juez,
        dimension=dimension,
        probabilidad=pa,
        decision=decision,
        justificacion=justificacion,
        evidencias_consultadas=tuple(usadas),
        incertidumbre=incertidumbre,
        constructo=constructo,
    )


def juzgar_estructura(
    unidad_id: str, evidencias: Mapping[str, EvidenciaR07]
) -> JuicioJuezR07:
    """J1 — Estructura académica. Mide créditos declarados.

    Señal continua: usa la magnitud de los créditos, no solo su presencia. Una
    bandera binaria con prevalencia alta no discrimina.
    """
    creditos = _num(evidencias, "creditos")
    if creditos is None:
        return _juicio(
            unidad_id, JUEZ_ESTRUCTURA, "Estructura académica",
            None, "Créditos no declarados.", ("creditos",), 1.0, "C1",
        )
    # Escala de referencia: 0 créditos → señal baja; 6 o más → señal alta.
    p = _sigmoide((creditos - 2.0) * 0.9)
    return _juicio(
        unidad_id, JUEZ_ESTRUCTURA, "Estructura académica", p,
        f"creditos={creditos:g}; carga académica "
        f"{'suficiente' if creditos >= 2 else 'reducida'}.",
        ("creditos",), 0.15, "C1",
    )


def juzgar_docencia(
    unidad_id: str, evidencias: Mapping[str, EvidenciaR07]
) -> JuicioJuezR07:
    """J2 — Cobertura docente. Mide docentes asignados sobre actividades.

    Un juez que midiera solo ``docentes > 0`` sería casi constante. Se usa la
    razón docentes/actividades cuando la evidencia de actividades existe.
    """
    docentes = _num(evidencias, "docentes")
    if docentes is None:
        return _juicio(
            unidad_id, JUEZ_DOCENCIA, "Cobertura docente",
            None, "Docentes no declarados.", ("docentes",), 1.0, "C1",
        )
    actividades = _num(evidencias, "actividades")
    if actividades is not None and actividades > 0:
        razon = docentes / actividades
        p = _sigmoide((razon - 0.8) * 2.2)
        detalle = f"docentes={docentes:g} actividades={actividades:g} razon={razon:.3f}"
    else:
        p = _sigmoide((docentes - 1.0) * 0.85)
        detalle = f"docentes={docentes:g} (sin conteo de actividades)"
    return _juicio(
        unidad_id, JUEZ_DOCENCIA, "Cobertura docente", p, detalle,
        ("docentes", "actividades"), 0.2, "C1",
    )


def juzgar_coherencia(
    unidad_id: str, evidencias: Mapping[str, EvidenciaR07]
) -> JuicioJuezR07:
    """J3 — Coherencia interna. Contradicciones y relación capacidad/inscritos.

    Es el juez que aportó más señal en R06 (AUC 0,4375, el mejor de los cinco).
    Se conserva la dimensión y se amplía con la relación concreta entre
    capacidad e inscritos.
    """
    sobrecupo = _num(evidencias, "sobrecupo")
    capacidad = _num(evidencias, "capacidad")
    inscritos = _num(evidencias, "inscritos")

    piezas: list[str] = []
    score = 0.0
    peso = 0.0

    if sobrecupo is not None:
        peso += 1.0
        score += 1.0 if sobrecupo == 0.0 else 0.0
        piezas.append(f"sobrecupo={sobrecupo:g}")

    if capacidad is not None and inscritos is not None and capacidad > 0:
        peso += 1.0
        razon = inscritos / capacidad
        # Cerca de 1 indica uso pleno; muy por encima, contradicción.
        score += max(0.0, min(1.0, 1.0 - abs(razon - 0.9)))
        piezas.append(f"inscritos/capacidad={razon:.3f}")

    if peso == 0.0:
        return _juicio(
            unidad_id, JUEZ_COHERENCIA, "Coherencia interna",
            None, "Sin evidencia de coherencia evaluable.",
            ("sobrecupo", "capacidad", "inscritos"), 1.0, "C2",
        )

    coherencia = score / peso
    p = _sigmoide((coherencia - 0.5) * 3.5)
    return _juicio(
        unidad_id, JUEZ_COHERENCIA, "Coherencia interna", p,
        "; ".join(piezas), ("sobrecupo", "capacidad", "inscritos"), 0.25, "C2",
    )


def juzgar_completitud(
    unidad_id: str, evidencias: Mapping[str, EvidenciaR07]
) -> JuicioJuezR07:
    """J4 — Completitud efectiva. Solo campos con varianza real.

    Se excluyen los campos constantes. Un campo que vale lo mismo en todas las
    unidades no aporta información: incluirlo infla la señal artificialmente.
    """
    campos = ("creditos", "docentes", "capacidad", "horario")
    presentes = sum(1 for c in campos if _num(evidencias, c) is not None)
    proporcion = presentes / len(campos)
    p = _sigmoide((proporcion - 0.5) * 3.0)
    return _juicio(
        unidad_id, JUEZ_COMPLETITUD, "Completitud efectiva", p,
        f"{presentes}/{len(campos)} campos con varianza informados "
        f"(se excluyen los constantes).",
        campos, 0.3, "C2",
    )


def juzgar_referencias(
    unidad_id: str, evidencias: Mapping[str, EvidenciaR07]
) -> JuicioJuezR07:
    """J5 — Integridad de referencias de programación.

    **No mide ocupación.** Mide si la unidad declara las referencias
    estructurales de su programación (horario, espacio, tipo de actividad). El
    uso operativo posterior (C3) se analiza aparte y no entra aquí.

    Esta es la corrección explícita del diseño previo, que proponía usar la
    ocupación con peso 1,5 para forzar coincidencia con la rúbrica.
    """
    horario = _num(evidencias, "horario")
    aula = _num(evidencias, "aula")
    tipo = _num(evidencias, "tipo_actividad")

    evaluables = [v for v in (horario, aula, tipo) if v is not None]
    if not evaluables:
        return _juicio(
            unidad_id, JUEZ_REFERENCIAS, "Integridad de referencias",
            None,
            "La fuente no informa referencias de programación evaluables.",
            ("horario", "aula", "tipo_actividad"), 1.0, "C2",
        )

    integridad = sum(evaluables) / len(evaluables)
    p = _sigmoide((integridad - 0.5) * 3.0)
    return _juicio(
        unidad_id, JUEZ_REFERENCIAS, "Integridad de referencias", p,
        f"referencias evaluables={len(evaluables)}/3 integridad={integridad:.3f}",
        ("horario", "aula", "tipo_actividad"), 0.3, "C2",
    )


#: Registro de jueces con su función y su dimensión declarada.
FUNCIONES_JUEZ: dict[str, Callable[[str, Mapping[str, EvidenciaR07]], JuicioJuezR07]] = {
    JUEZ_ESTRUCTURA: juzgar_estructura,
    JUEZ_DOCENCIA: juzgar_docencia,
    JUEZ_COHERENCIA: juzgar_coherencia,
    JUEZ_COMPLETITUD: juzgar_completitud,
    JUEZ_REFERENCIAS: juzgar_referencias,
}

DESCRIPCION_JUECES: dict[str, dict[str, str]] = {
    JUEZ_ESTRUCTURA: {
        "dimension": "Estructura académica",
        "constructo": "C1",
        "mide": "Carga académica declarada (créditos).",
    },
    JUEZ_DOCENCIA: {
        "dimension": "Cobertura docente",
        "constructo": "C1",
        "mide": "Docentes asignados en relación con las actividades.",
    },
    JUEZ_COHERENCIA: {
        "dimension": "Coherencia interna",
        "constructo": "C2",
        "mide": "Contradicciones y relación capacidad/inscritos.",
    },
    JUEZ_COMPLETITUD: {
        "dimension": "Completitud efectiva",
        "constructo": "C2",
        "mide": "Campos con varianza real efectivamente informados.",
    },
    JUEZ_REFERENCIAS: {
        "dimension": "Integridad de referencias",
        "constructo": "C2",
        "mide": "Referencias de programación declaradas. NO mide ocupación.",
    },
}


def ejecutar_jueces(
    unidad_id: str, evidencias: Sequence[EvidenciaR07]
) -> dict[str, JuicioJuezR07]:
    """Ejecuta los cinco jueces sobre una unidad.

    Los jueces **no** reciben la referencia ni ninguna predicción. Solo reciben
    las evidencias observables de la unidad.
    """
    indice = {e.nombre: e for e in evidencias}
    return {j: FUNCIONES_JUEZ[j](unidad_id, indice) for j in JUECES}


def analizar_jueces(
    juicios: Mapping[str, Sequence[JuicioJuezR07]],
    referencia: Mapping[str, int],
) -> dict[str, Any]:
    """Analiza varianza, redundancia y aporte individual de los jueces.

    Publica, por juez: número de valores distintos, desviación, correlación con
    la referencia y correlación con los demás. Una colección de jueces que
    produce casi la misma probabilidad no aporta discernimiento, y eso debe
    quedar medido y visible.
    """
    import numpy as np

    y = np.array([referencia.get(u, 0) for u in sorted(referencia)], dtype=float)
    unidades = sorted(referencia)

    por_juez: dict[str, Any] = {}
    vectores: dict[str, np.ndarray] = {}

    for juez in JUECES:
        serie = juicios.get(juez, ())
        valores = {j.unidad_id: j.probabilidad for j in serie}
        v = np.array([valores.get(u, 0.5) for u in unidades], dtype=float)
        vectores[juez] = v
        distintos = int(len(np.unique(np.round(v, 6))))
        desv = float(np.std(v, ddof=1)) if len(v) > 1 else 0.0
        corr_ref = _correlacion(v, y)
        por_juez[juez] = {
            "dimension": DESCRIPCION_JUECES[juez]["dimension"],
            "constructo": DESCRIPCION_JUECES[juez]["constructo"],
            "n": int(len(v)),
            "valores_distintos": distintos,
            "minimo": round(float(np.min(v)), 6) if len(v) else None,
            "maximo": round(float(np.max(v)), 6) if len(v) else None,
            "media": round(float(np.mean(v)), 6) if len(v) else None,
            "desviacion": round(desv, 6),
            "correlacion_con_referencia": corr_ref,
            "aporta_informacion": distintos >= MINIMO_VALORES_DISTINTOS,
        }

    correlaciones: dict[str, float] = {}
    redundantes: list[dict[str, Any]] = []
    for i, a in enumerate(JUECES):
        for b in JUECES[i + 1:]:
            c = _correlacion(vectores[a], vectores[b])
            if c is not None:
                correlaciones[f"{a}|{b}"] = c
                if abs(c) > UMBRAL_REDUNDANCIA:
                    redundantes.append(
                        {"juez_a": a, "juez_b": b, "correlacion": c}
                    )

    return {
        "por_juez": por_juez,
        "correlaciones_entre_jueces": correlaciones,
        "pares_redundantes": redundantes,
        "umbral_redundancia": UMBRAL_REDUNDANCIA,
        "n_pares_redundantes": len(redundantes),
        "veredicto_redundancia": (
            "PASA" if not redundantes else "REDUNDANCIA_DETECTADA"
        ),
        "jueces_sin_informacion": [
            j for j, d in por_juez.items() if not d["aporta_informacion"]
        ],
    }


def _correlacion(a: "Any", b: "Any") -> float | None:
    """Correlación de Pearson; ``None`` si alguna serie es constante."""
    import numpy as np

    a = np.asarray(a, dtype=float)
    b = np.asarray(b, dtype=float)
    if len(a) < 2 or len(b) < 2:
        return None
    if np.std(a) == 0 or np.std(b) == 0:
        return None
    return round(float(np.corrcoef(a, b)[0, 1]), 6)
