"""Ciclo de vida del experimento: estados y puertas de aceptación.

Requisitos que este módulo hace cumplir:

* **RF-006** — los doce estados de ciclo de vida.
* **RF-007** — no se pasa de una fase a otra sin cumplir sus condiciones de
  aceptación.
* Regla 12 de la especificación: no avanzar si una puerta está incumplida.
* Regla 16 de los criterios de aceptación globales: el sistema **bloquea** la
  declaración de éxito cuando existen condiciones metodológicas críticas
  incumplidas.

Principio: una transición no se autoriza por confianza ni por conveniencia.
Se autoriza porque las condiciones verificables se cumplen.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Callable, Literal, Sequence

# ---------------------------------------------------------------------------
# Estados (RF-006)
# ---------------------------------------------------------------------------

EstadoExperimento = Literal[
    "BORRADOR",
    "EN_CONFIGURACION",
    "EN_REVISION_METODOLOGICA",
    "APROBADO_PARA_PILOTO",
    "EN_PILOTO",
    "APROBADO_PARA_EJECUCION",
    "CONGELADO",
    "EN_EJECUCION",
    "EN_EVALUACION",
    "EN_ANALISIS",
    "CERRADO",
    "BLOQUEADO",
]

ESTADOS: tuple[str, ...] = (
    "BORRADOR",
    "EN_CONFIGURACION",
    "EN_REVISION_METODOLOGICA",
    "APROBADO_PARA_PILOTO",
    "EN_PILOTO",
    "APROBADO_PARA_EJECUCION",
    "CONGELADO",
    "EN_EJECUCION",
    "EN_EVALUACION",
    "EN_ANALISIS",
    "CERRADO",
    "BLOQUEADO",
)

#: Transiciones permitidas. ``BLOQUEADO`` es alcanzable desde cualquier estado
#: no terminal; ``CERRADO`` y ``BLOQUEADO`` son terminales salvo desbloqueo
#: explícito y registrado.
TRANSICIONES: dict[str, tuple[str, ...]] = {
    "BORRADOR": ("EN_CONFIGURACION", "BLOQUEADO"),
    "EN_CONFIGURACION": ("EN_REVISION_METODOLOGICA", "BLOQUEADO"),
    "EN_REVISION_METODOLOGICA": (
        "APROBADO_PARA_PILOTO", "EN_CONFIGURACION", "BLOQUEADO",
    ),
    "APROBADO_PARA_PILOTO": ("EN_PILOTO", "BLOQUEADO"),
    "EN_PILOTO": (
        "APROBADO_PARA_EJECUCION", "EN_CONFIGURACION", "BLOQUEADO",
    ),
    "APROBADO_PARA_EJECUCION": ("CONGELADO", "BLOQUEADO"),
    "CONGELADO": ("EN_EJECUCION", "BLOQUEADO"),
    "EN_EJECUCION": ("EN_EVALUACION", "BLOQUEADO"),
    "EN_EVALUACION": ("EN_ANALISIS", "BLOQUEADO"),
    "EN_ANALISIS": ("CERRADO", "EN_EVALUACION", "BLOQUEADO"),
    "CERRADO": (),
    "BLOQUEADO": (
        "EN_CONFIGURACION", "EN_REVISION_METODOLOGICA", "APROBADO_PARA_PILOTO",
        "EN_PILOTO", "APROBADO_PARA_EJECUCION", "CONGELADO",
    ),
}

#: Estados en los que la configuración queda inmutable.
ESTADOS_INMUTABLES: frozenset[str] = frozenset(
    {"CONGELADO", "EN_EJECUCION", "EN_EVALUACION", "EN_ANALISIS", "CERRADO"}
)


class TransicionInvalida(Exception):
    """La transición solicitada no está permitida por la máquina de estados."""


class PuertaIncumplida(Exception):
    """Una o más condiciones de aceptación no se cumplen.

    Lleva el detalle de cada condición para que la interfaz pueda explicar
    exactamente qué falta, en lugar de dar un rechazo opaco.
    """

    def __init__(self, destino: str, incumplidas: Sequence["Condicion"]) -> None:
        self.destino = destino
        self.incumplidas = list(incumplidas)
        detalle = "; ".join(f"{c.codigo}: {c.descripcion}" for c in self.incumplidas)
        super().__init__(
            f"No se puede avanzar a {destino}. Condiciones incumplidas "
            f"({len(self.incumplidas)}): {detalle}"
        )


# ---------------------------------------------------------------------------
# Condiciones de aceptación
# ---------------------------------------------------------------------------


@dataclass(frozen=True, slots=True)
class Condicion:
    """Una condición de aceptación verificable.

    ``verificador`` recibe el contexto del experimento y devuelve
    ``(cumple, detalle)``. Debe ser una función pura y auditable.
    """

    codigo: str
    descripcion: str
    verificador: Callable[[dict[str, Any]], tuple[bool, str]]
    severidad: str = "critica"  # critica | advertencia

    def evaluar(self, contexto: dict[str, Any]) -> tuple[bool, str]:
        try:
            return self.verificador(contexto)
        except Exception as exc:  # noqa: BLE001
            # Un verificador que falla NO autoriza el paso: fail-closed.
            return False, f"El verificador falló: {type(exc).__name__}: {exc}"


def _c(ctx: dict[str, Any], clave: str, defecto: Any = None) -> Any:
    return ctx.get(clave, defecto)


# --- Verificadores de puerta -------------------------------------------------


def _v_tiene_objetivo(ctx: dict[str, Any]) -> tuple[bool, str]:
    v = _c(ctx, "objetivo")
    return bool(v and str(v).strip()), (
        "El experimento declara objetivo" if v else "Falta el objetivo del experimento"
    )


def _v_tiene_unidad_analisis(ctx: dict[str, Any]) -> tuple[bool, str]:
    v = _c(ctx, "unidad_analisis")
    return bool(v and str(v).strip()), (
        f"Unidad de análisis: {v}" if v else "Falta definir la unidad de análisis"
    )


def _v_tiene_categorias(ctx: dict[str, Any]) -> tuple[bool, str]:
    cats = _c(ctx, "categorias", []) or []
    n = len(cats)
    return n >= 2, f"{n} categorías configuradas (mínimo 2)"


def _v_tiene_flujos(ctx: dict[str, Any]) -> tuple[bool, str]:
    flujos = _c(ctx, "flujos", []) or []
    n = len(flujos)
    return n >= 1, f"{n} flujos configurados (mínimo 1)"


def _v_tiene_particiones(ctx: dict[str, Any]) -> tuple[bool, str]:
    partes = set(_c(ctx, "particiones", []) or [])
    requeridas = {"TRAIN", "VALIDATION", "TEST", "TEST_CIEGO"}
    faltan = sorted(requeridas - partes)
    return not faltan, (
        "Las cuatro particiones están definidas" if not faltan
        else f"Faltan particiones: {faltan}"
    )


def _v_sin_fuga(ctx: dict[str, Any]) -> tuple[bool, str]:
    """La verificación de fuga es bloqueante (ADV-R03-02)."""
    r = _c(ctx, "resultado_particiones")
    if not r:
        return False, "No se ha ejecutado la verificación de fuga entre particiones"
    veredicto = r.get("veredicto") if isinstance(r, dict) else getattr(r, "veredicto", None)
    if veredicto != "PASA":
        peor = (r.get("metricas", {}) if isinstance(r, dict) else {}) \
            .get("peor_contaminacion", {})
        frac = peor.get("fraccion_maxima")
        return False, (
            f"Fuga entre particiones: veredicto {veredicto}"
            + (f", contaminación máxima {frac:.2%}" if frac else "")
        )
    return True, "Sin fuga entre particiones por las claves de bloqueo declaradas"


def _v_decidibilidad(ctx: dict[str, Any]) -> tuple[bool, str]:
    """La decidibilidad es bloqueante (ADV-R03-03), salvo declaración explícita."""
    r = _c(ctx, "resultado_decidibilidad")
    if not r:
        return False, "No se ha evaluado la decidibilidad del banco"
    veredicto = r.get("veredicto") if isinstance(r, dict) else getattr(r, "veredicto", None)
    if veredicto == "BLOQUEA":
        return False, "El banco es decidible por construcción: veredicto BLOQUEA"
    return True, f"Decidibilidad: {veredicto}"


def _v_sin_hallazgos_criticos(ctx: dict[str, Any]) -> tuple[bool, str]:
    informe = _c(ctx, "informe_adversarial") or {}
    criticos = [
        h for h in informe.get("hallazgos", []) if h.get("severidad") == "critico"
    ]
    return not criticos, (
        "Sin hallazgos críticos abiertos" if not criticos
        else f"{len(criticos)} hallazgos críticos abiertos"
    )


def _v_sin_datos_reales_sin_autorizacion(ctx: dict[str, Any]) -> tuple[bool, str]:
    """Regla 6: no usar datos reales sin autorización explícita."""
    modo = _c(ctx, "modo_datos", "SYNTHETIC_ONLY")
    autorizado = bool(_c(ctx, "autorizacion_datos_reales", False))
    if modo == "SYNTHETIC_ONLY" or autorizado:
        return True, f"Modo de datos: {modo}"
    return False, (
        "El experimento usa datos reales sin autorización registrada. "
        "Se requiere autorización explícita del investigador (REQ-01)."
    )


def _v_evaluadores_humanos(ctx: dict[str, Any]) -> tuple[bool, str]:
    """Regla 6: no declarar validación humana con cero evaluadores reales."""
    n = int(_c(ctx, "n_evaluadores_humanos_reales", 0) or 0)
    declara = bool(_c(ctx, "declara_validacion_humana", False))
    if declara and n == 0:
        return False, (
            "Se declara validación humana con 0 evaluadores humanos reales. "
            "Está prohibido."
        )
    return True, f"{n} evaluadores humanos reales registrados"


def _v_congelacion_previa(ctx: dict[str, Any]) -> tuple[bool, str]:
    pred = _c(ctx, "predicciones_congeladas")
    lect = _c(ctx, "etiquetas_leidas")
    if pred is None:
        return False, "Las predicciones no han sido congeladas"
    if lect and not pred:
        return False, (
            "Se leyeron etiquetas de referencia antes de congelar predicciones. "
            "El protocolo lo prohíbe."
        )
    return True, "Predicciones congeladas antes de la lectura de etiquetas"


def _v_tiene_resultados(ctx: dict[str, Any]) -> tuple[bool, str]:
    n = int(_c(ctx, "n_resultados_estadisticos", 0) or 0)
    return n > 0, f"{n} resultados estadísticos calculados"


def _v_tiene_auditoria(ctx: dict[str, Any]) -> tuple[bool, str]:
    n = int(_c(ctx, "n_eventos_auditoria", 0) or 0)
    return n > 0, f"{n} eventos de auditoría registrados"


def _v_trazabilidad_skill(ctx: dict[str, Any]) -> tuple[bool, str]:
    faltan = _c(ctx, "agentes_sin_version_registrada", []) or []
    return not faltan, (
        "Todas las versiones de agente están registradas" if not faltan
        else f"{len(faltan)} agentes sin versión registrada en la ejecución"
    )


# ---------------------------------------------------------------------------
# Definición de las puertas por transición
# ---------------------------------------------------------------------------

#: Puertas de aceptación. Clave: ``(origen, destino)``.
PUERTAS: dict[tuple[str, str], tuple[Condicion, ...]] = {
    ("BORRADOR", "EN_CONFIGURACION"): (
        Condicion("G-01", "El experimento declara un objetivo", _v_tiene_objetivo),
    ),
    ("EN_CONFIGURACION", "EN_REVISION_METODOLOGICA"): (
        Condicion("G-02", "Unidad de análisis definida", _v_tiene_unidad_analisis),
        Condicion("G-03", "Taxonomía de categorías configurada", _v_tiene_categorias),
        Condicion("G-04", "Al menos un flujo configurado", _v_tiene_flujos),
        Condicion(
            "G-05", "Datos reales autorizados o modo sintético",
            _v_sin_datos_reales_sin_autorizacion,
        ),
    ),
    ("EN_REVISION_METODOLOGICA", "APROBADO_PARA_PILOTO"): (
        Condicion("G-06", "Sin hallazgos adversariales críticos", _v_sin_hallazgos_criticos),
    ),
    ("EN_PILOTO", "APROBADO_PARA_EJECUCION"): (
        Condicion("G-07", "Las cuatro particiones están definidas", _v_tiene_particiones),
        Condicion("G-08", "Sin fuga entre particiones", _v_sin_fuga),
        Condicion("G-09", "Banco no decidible por construcción", _v_decidibilidad),
        Condicion(
            "G-10", "Sin validación humana declarada sin evaluadores reales",
            _v_evaluadores_humanos,
        ),
    ),
    ("APROBADO_PARA_EJECUCION", "CONGELADO"): (
        Condicion("G-11", "Sin hallazgos adversariales críticos", _v_sin_hallazgos_criticos),
        Condicion("G-12", "Versiones de agente registradas", _v_trazabilidad_skill),
        Condicion("G-13", "Sin fuga entre particiones", _v_sin_fuga),
    ),
    ("CONGELADO", "EN_EJECUCION"): (
        Condicion(
            "G-14", "Predicciones congeladas antes de leer etiquetas",
            _v_congelacion_previa,
        ),
        Condicion("G-15", "Versiones de agente registradas", _v_trazabilidad_skill),
    ),
    ("EN_EJECUCION", "EN_EVALUACION"): (
        Condicion("G-16", "Sin validación humana declarada sin evaluadores reales",
                  _v_evaluadores_humanos),
    ),
    ("EN_EVALUACION", "EN_ANALISIS"): (
        Condicion("G-17", "Sin hallazgos adversariales críticos", _v_sin_hallazgos_criticos),
    ),
    ("EN_ANALISIS", "CERRADO"): (
        Condicion("G-18", "Resultados estadísticos calculados", _v_tiene_resultados),
        Condicion("G-19", "Auditoría registrada", _v_tiene_auditoria),
        Condicion("G-20", "Sin hallazgos adversariales críticos", _v_sin_hallazgos_criticos),
        Condicion(
            "G-21", "Sin validación humana declarada sin evaluadores reales",
            _v_evaluadores_humanos,
        ),
    ),
}


@dataclass
class ResultadoTransicion:
    permitida: bool
    origen: str
    destino: str
    condiciones: list[dict[str, Any]] = field(default_factory=list)
    motivo: str | None = None

    def como_diccionario(self) -> dict[str, Any]:
        return {
            "permitida": self.permitida,
            "origen": self.origen,
            "destino": self.destino,
            "condiciones": self.condiciones,
            "motivo": self.motivo,
        }


def evaluar_transicion(
    origen: str,
    destino: str,
    contexto: dict[str, Any],
    *,
    puertas: dict[tuple[str, str], tuple[Condicion, ...]] | None = None,
) -> ResultadoTransicion:
    """Evalúa si una transición está permitida y si sus puertas se cumplen.

    No lanza excepción: devuelve un resultado inspeccionable para que la API
    pueda explicar el rechazo. La función que aplica el cambio es
    :func:`aplicar_transicion`.
    """
    if origen not in ESTADOS:
        raise TransicionInvalida(f"Estado de origen desconocido: {origen!r}")
    if destino not in ESTADOS:
        raise TransicionInvalida(f"Estado de destino desconocido: {destino!r}")

    permitidos = TRANSICIONES.get(origen, ())
    if destino not in permitidos:
        return ResultadoTransicion(
            permitida=False,
            origen=origen,
            destino=destino,
            motivo=(
                f"Transición no permitida por la máquina de estados. Desde "
                f"{origen} sólo se puede ir a {list(permitidos)}."
            ),
        )

    tabla = puertas if puertas is not None else PUERTAS
    condiciones = tabla.get((origen, destino), ())
    detalle: list[dict[str, Any]] = []
    incumplidas: list[Condicion] = []

    for cond in condiciones:
        cumple, explicacion = cond.evaluar(contexto)
        detalle.append(
            {
                "codigo": cond.codigo,
                "descripcion": cond.descripcion,
                "severidad": cond.severidad,
                "cumple": cumple,
                "detalle": explicacion,
            }
        )
        if not cumple and cond.severidad == "critica":
            incumplidas.append(cond)

    if incumplidas:
        return ResultadoTransicion(
            permitida=False,
            origen=origen,
            destino=destino,
            condiciones=detalle,
            motivo=(
                f"{len(incumplidas)} condiciones críticas incumplidas. No se "
                "avanza: la puerta de aceptación está incompleta."
            ),
        )
    return ResultadoTransicion(
        permitida=True, origen=origen, destino=destino, condiciones=detalle
    )


def aplicar_transicion(
    origen: str,
    destino: str,
    contexto: dict[str, Any],
    *,
    puertas: dict[tuple[str, str], tuple[Condicion, ...]] | None = None,
) -> str:
    """Aplica la transición o lanza la excepción correspondiente."""
    resultado = evaluar_transicion(origen, destino, contexto, puertas=puertas)
    if not resultado.permitida:
        condiciones = [
            Condicion(c["codigo"], c["descripcion"], lambda _c: (False, ""))
            for c in resultado.condiciones
            if not c["cumple"]
        ]
        if condiciones:
            raise PuertaIncumplida(destino, condiciones)
        raise TransicionInvalida(resultado.motivo or "Transición no permitida")
    return destino


def configuracion_inmutable(estado: str) -> bool:
    """Indica si la configuración del experimento debe rechazar cambios.

    RF-030: impedir que una versión de agente cambie durante una ejecución
    congelada. RF-054: impedir cambios retroactivos de reglas.
    """
    return estado in ESTADOS_INMUTABLES


def puertas_de(origen: str, destino: str) -> tuple[Condicion, ...]:
    return PUERTAS.get((origen, destino), ())
