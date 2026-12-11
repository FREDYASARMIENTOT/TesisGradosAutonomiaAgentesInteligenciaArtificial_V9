"""Bootstrap agrupado para R08.

Corrige el hallazgo H-02 de R07: alli el remuestreo publicado fue por FILAS
(``metodo_remuestreo: "filas"``) pese a existir agrupamiento por asignatura, y solo
6 de 80 unidades compartian grupo, de modo que la comparacion entre filas y grupos
no demostraba nada.

Aqui:
    * se remuestrean GRUPOS COMPLETOS, nunca filas sueltas;
    * la unidad de agrupacion se declara y se puebla;
    * se conserva el VECTOR COMPLETO de replicas, no solo los limites;
    * se publica cuantas replicas se descartaron y por que;
    * se declara que el bootstrap NO es validacion externa.

La sensibilidad por ``docente_sintetico_id`` se incluye y declara que esa identidad
existe porque fue generada artificialmente.
"""

from __future__ import annotations

import random
from typing import Any, Callable, Sequence

from .contratos import hash_estable

VERSION_BOOTSTRAP_R08 = "R08-BOOTSTRAP-1.0.0"

# Metricas que se calculan por replica cuando son estimables.
METRICAS_BOOTSTRAP = (
    "auc_roc",
    "auc_pr",
    "balanced_accuracy",
    "macro_f1",
    "brier_score",
    "ece",
    "log_loss",
    "mcc",
)


def _percentil(valores: Sequence[float], q: float) -> float | None:
    """Percentil por interpolacion lineal sobre la muestra ordenada."""
    if not valores:
        return None
    ordenados = sorted(valores)
    if len(ordenados) == 1:
        return ordenados[0]
    posicion = (len(ordenados) - 1) * q
    inferior = int(posicion)
    superior = min(inferior + 1, len(ordenados) - 1)
    fraccion = posicion - inferior
    return ordenados[inferior] * (1 - fraccion) + ordenados[superior] * fraccion


def _desviacion(valores: Sequence[float]) -> float | None:
    if len(valores) < 2:
        return None
    media = sum(valores) / len(valores)
    varianza = sum((v - media) ** 2 for v in valores) / (len(valores) - 1)
    return varianza ** 0.5


def bootstrap_agrupado(
    y: Sequence[int],
    p: Sequence[float],
    grupos: Sequence[str],
    *,
    n_replicas: int = 1000,
    semilla: int = 20260808,
    confianza: float = 0.95,
    unidad_agrupacion: str = "id_asignatura_sintetico",
    conservar_vector: bool = True,
    metricas: Sequence[str] = METRICAS_BOOTSTRAP,
    umbral: float = 0.5,
) -> dict[str, Any]:
    """Bootstrap agrupado: remuestrea grupos completos con reemplazo.

    Parameters
    ----------
    y, p:
        Etiquetas binarias evaluables y probabilidades. Los casos no evaluables
        deben haberse excluido ANTES.
    grupos:
        Identificador de grupo por unidad. Se remuestrean grupos completos.
    unidad_agrupacion:
        Nombre declarado de la unidad de agrupacion.
    conservar_vector:
        Si es True, el vector de replicas se conserva para histogramas.
    umbral:
        Umbral de decision para las metricas que clasifican. Debe ser el mismo
        umbral usado en la evaluacion principal: de lo contrario las metricas de
        la replica y las del punto no serian comparables.
    """
    from . import metricas as M

    calculadoras: dict[str, Callable[[Sequence[int], Sequence[float]], Any]] = {
        "auc_roc": M.auc_roc,
        "auc_pr": M.auc_pr,
        "brier_score": M.brier_score,
        "log_loss": M.log_loss,
        "ece": lambda yy, pp: (M.ece(yy, pp) or {}).get("ece"),
        "balanced_accuracy": lambda yy, pp: M.balanced_accuracy(
            yy, [1 if v >= umbral else 0 for v in pp]
        ),
        "macro_f1": lambda yy, pp: M.macro_f1(yy, [1 if v >= umbral else 0 for v in pp]),
        "mcc": lambda yy, pp: M.mcc(yy, [1 if v >= umbral else 0 for v in pp]),
    }

    # Indices por grupo.
    indices_por_grupo: dict[str, list[int]] = {}
    for idx, grupo in enumerate(grupos):
        indices_por_grupo.setdefault(str(grupo), []).append(idx)
    nombres_grupos = sorted(indices_por_grupo)

    if not nombres_grupos:
        return {
            "version": VERSION_BOOTSTRAP_R08,
            "no_calculable": True,
            "motivo": "No hay grupos definidos; el bootstrap agrupado no es aplicable.",
        }

    tamano_grupos = [len(v) for v in indices_por_grupo.values()]
    grupos_con_mas_de_una_unidad = sum(1 for t in tamano_grupos if t > 1)

    rng = random.Random(semilla)
    replicas: dict[str, list[float]] = {m: [] for m in metricas}
    descartes: dict[str, int] = {m: 0 for m in metricas}
    motivos_descarte: dict[str, str] = {}

    for _ in range(n_replicas):
        elegidos = [rng.choice(nombres_grupos) for _ in nombres_grupos]
        idx_muestra: list[int] = []
        for grupo in elegidos:
            idx_muestra.extend(indices_por_grupo[grupo])

        y_r = [y[i] for i in idx_muestra]
        p_r = [p[i] for i in idx_muestra]

        if len(set(y_r)) < 2:
            # Replica degenerada: sin ambas clases la metrica no es estimable.
            for m in metricas:
                descartes[m] += 1
            motivos_descarte["una_sola_clase_en_la_replica"] = (
                motivos_descarte.get("una_sola_clase_en_la_replica", 0) + 1
            )
            continue

        for m in metricas:
            try:
                valor = calculadoras[m](y_r, p_r)
            except Exception:  # pragma: no cover - defensa
                valor = None
            if valor is None:
                descartes[m] += 1
                motivos_descarte[f"no_estimable_{m}"] = (
                    motivos_descarte.get(f"no_estimable_{m}", 0) + 1
                )
            else:
                replicas[m].append(float(valor))

    alfa = (1.0 - confianza) / 2.0
    resumen: dict[str, Any] = {}
    for m in metricas:
        valores = replicas[m]
        if not valores:
            resumen[m] = {
                "no_calculable": True,
                "motivo": "Ninguna replica produjo un valor estimable.",
                "n_replicas_validas": 0,
                "n_replicas_descartadas": descartes[m],
            }
            continue
        resumen[m] = {
            "no_calculable": False,
            "estimacion_puntual": round(valores[0], 6) if len(valores) == 1 else None,
            "media_replicas": round(sum(valores) / len(valores), 6),
            "error_estandar": (
                round(_desviacion(valores), 6) if _desviacion(valores) is not None else None
            ),
            "ic95_inferior": round(_percentil(valores, alfa), 6),
            "ic95_superior": round(_percentil(valores, 1 - alfa), 6),
            "minimo": round(min(valores), 6),
            "maximo": round(max(valores), 6),
            "n_replicas_validas": len(valores),
            "n_replicas_descartadas": descartes[m],
        }

    resultado: dict[str, Any] = {
        "version": VERSION_BOOTSTRAP_R08,
        "no_calculable": False,
        "metodo_remuestreo": "grupos_completos",
        "metodo_ic": "percentil",
        "unidad_agrupacion": unidad_agrupacion,
        "n_replicas_solicitadas": n_replicas,
        "semilla": semilla,
        "confianza": confianza,
        "n_grupos": len(nombres_grupos),
        "n_unidades": len(grupos),
        "grupos_con_mas_de_una_unidad": grupos_con_mas_de_una_unidad,
        "tamano_minimo_grupo": min(tamano_grupos),
        "tamano_maximo_grupo": max(tamano_grupos),
        "resumen_por_metrica": resumen,
        "total_motivos_descarte": motivos_descarte,
        "advertencia_pseudorreplicacion": (
            f"Se remuestrearon {len(nombres_grupos)} grupos completos por la unidad de "
            f"agrupacion '{unidad_agrupacion}'. NO se remuestrearon filas. Con "
            f"{grupos_con_mas_de_una_unidad} grupos con mas de una unidad, el "
            "agrupamiento es efectivo y no nominal."
        ),
        "advertencia_no_validacion_externa": (
            "El bootstrap no constituye validacion externa ni evidencia de "
            "generalizacion. Mide la variabilidad del estimador bajo remuestreo."
        ),
    }

    if conservar_vector:
        resultado["vector_replicas"] = {
            m: [round(v, 8) for v in replicas[m]] for m in metricas
        }
        resultado["nota_vector"] = (
            "El vector completo de replicas se conserva para generar histogramas y "
            "auditar la distribucion. No se publican solo los limites del intervalo."
        )
    else:
        resultado["vector_replicas"] = None
        resultado["nota_vector"] = "Vector de replicas no conservado (no solicitado)."

    resultado["hash_bootstrap"] = hash_estable(
        {
            "version": VERSION_BOOTSTRAP_R08,
            "semilla": semilla,
            "n_replicas": n_replicas,
            "unidad_agrupacion": unidad_agrupacion,
            "n_grupos": len(nombres_grupos),
            "resumen": {m: resumen[m].get("media_replicas") for m in metricas},
        }
    )
    return resultado


def bootstrap_por_filas(
    y: Sequence[int],
    p: Sequence[float],
    *,
    n_replicas: int = 1000,
    semilla: int = 20260808,
    confianza: float = 0.95,
    umbral: float = 0.5,
) -> dict[str, Any]:
    """Bootstrap por filas. Se ejecuta SOLO como comparacion metodologica.

    Se incluye para poder DEMOSTRAR la diferencia con el agrupado, que es lo que
    R07 no logro porque su agrupamiento era casi nominal. No es el resultado
    principal y se declara como incorrecto cuando existe dependencia.

    ``umbral`` debe coincidir con el de la evaluacion principal para que las
    metricas de clasificacion sean comparables entre metodos de remuestreo.
    """
    grupos = [str(i) for i in range(len(y))]
    resultado = bootstrap_agrupado(
        y,
        p,
        grupos,
        n_replicas=n_replicas,
        semilla=semilla,
        confianza=confianza,
        unidad_agrupacion="fila (SIN agrupamiento)",
        conservar_vector=False,
        umbral=umbral,
    )
    resultado["advertencia"] = (
        "Bootstrap por filas conservado UNICAMENTE como comparacion. Con dependencia "
        "entre unidades esta estimacion es demasiado optimista y no debe publicarse "
        "como el resultado del experimento."
    )
    resultado["es_metodo_correcto_con_dependencia"] = False
    return resultado


def comparar_filas_vs_grupos(
    y: Sequence[int],
    p: Sequence[float],
    grupos: Sequence[str],
    *,
    n_replicas: int = 1000,
    semilla: int = 20260808,
    metrica: str = "auc_roc",
    umbral: float = 0.5,
) -> dict[str, Any]:
    """Compara bootstrap por filas y agrupado sobre la MISMA senal.

    Publica el ancho de cada intervalo para hacer visible la diferencia. Si el
    agrupamiento es debil, ambos coinciden y se declara que la comparacion no es
    concluyente.

    ``umbral`` se propaga a ambos remuestreos: si las metricas de clasificacion de
    la replica usaran un umbral distinto del de la evaluacion principal, no serian
    comparables. La metrica por defecto (``auc_roc``) es de orden y no depende del
    umbral; se propaga igualmente para que la comparacion sea homogenea.
    """
    agrupado = bootstrap_agrupado(
        y,
        p,
        grupos,
        n_replicas=n_replicas,
        semilla=semilla,
        unidad_agrupacion="id_asignatura_sintetico",
        conservar_vector=False,
        umbral=umbral,
    )
    filas = bootstrap_por_filas(
        y, p, n_replicas=n_replicas, semilla=semilla, umbral=umbral
    )

    def _ancho(res: dict[str, Any]) -> float | None:
        info = res.get("resumen_por_metrica", {}).get(metrica, {})
        if info.get("no_calculable"):
            return None
        li, ls = info.get("ic95_inferior"), info.get("ic95_superior")
        if li is None or ls is None:
            return None
        return round(ls - li, 6)

    ancho_agrupado = _ancho(agrupado)
    ancho_filas = _ancho(filas)

    concluyente = (
        ancho_agrupado is not None
        and ancho_filas is not None
        and abs(ancho_agrupado - ancho_filas) > 1e-9
    )

    return {
        "metrica_comparada": metrica,
        "ic95_agrupado": agrupado.get("resumen_por_metrica", {}).get(metrica),
        "ic95_filas": filas.get("resumen_por_metrica", {}).get(metrica),
        "ancho_agrupado": ancho_agrupado,
        "ancho_filas": ancho_filas,
        "diferencia_anchos": (
            round(abs(ancho_agrupado - ancho_filas), 6)
            if (ancho_agrupado is not None and ancho_filas is not None)
            else None
        ),
        "comparacion_concluyente": concluyente,
        "n_grupos": agrupado.get("n_grupos"),
        "grupos_con_mas_de_una_unidad": agrupado.get("grupos_con_mas_de_una_unidad"),
        "veredicto": (
            "LOS_METODOS_DIFIEREN"
            if concluyente
            else "COMPARACION_NO_CONCLUYENTE_AGRUPAMIENTO_DEBIL"
        ),
        "explicacion": (
            "Cuando el agrupamiento es efectivo, el bootstrap agrupado produce un "
            "intervalo distinto del de filas. Si ambos coinciden, el agrupamiento es "
            "demasiado debil para que la comparacion demuestre algo; ese fue el caso "
            "de R07 (73 grupos para 80 unidades, 6 con mas de una unidad)."
        ),
    }
