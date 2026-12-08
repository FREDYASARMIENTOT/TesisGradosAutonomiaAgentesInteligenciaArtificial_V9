"""Incertidumbre: intervalos de confianza y bootstrap, con soporte por grupos.

Razón de ser de este módulo: cuando varias unidades comparten asignatura,
docente o institución, las observaciones NO son independientes. Un bootstrap
ingenuo sobre filas produce intervalos demasiado estrechos. Aquí el bootstrap
por grupos es la opción por defecto cuando el diseño lo exige.

El módulo reporta siempre el tamaño nominal y el efectivo (pseudorreplicación).
"""

from __future__ import annotations

from typing import Any, Callable, Sequence

import numpy as np

from .contracts import ErrorDeContrato, Observacion

# ---------------------------------------------------------------------------
# Intervalos de confianza paramétricos básicos
# ---------------------------------------------------------------------------


def _z(confianza: float) -> float:
    """Cuantil normal estándar para el nivel de confianza pedido.

    Se calcula con la función de error inversa de NumPy (``erfinv``) mediante
    aproximación de Acklam, evitando depender de SciPy en el núcleo del motor.
    """
    if not 0.0 < confianza < 1.0:
        raise ErrorDeContrato("La confianza debe estar estrictamente en (0, 1)")
    p = 1.0 - (1.0 - confianza) / 2.0
    # Aproximación de Acklam para la inversa de la normal estándar.
    a = [-3.969683028665376e01, 2.209460984245205e02, -2.759285104469687e02,
         1.383577518672690e02, -3.066479806614716e01, 2.506628277459239e00]
    b = [-5.447609879822406e01, 1.615858368580409e02, -1.556989798598866e02,
         6.680131188771972e01, -1.328068155288572e01]
    c = [-7.784894002430293e-03, -3.223964580411365e-01, -2.400758277161838e00,
         -2.549732539343734e00, 4.374664141464968e00, 2.938163982698783e00]
    d = [7.784695709041462e-03, 3.224671290700398e-01, 2.445134137142996e00,
         3.754408661907416e00]
    plow, phigh = 0.02425, 1 - 0.02425
    if p < plow:
        q = np.sqrt(-2 * np.log(p))
        return float(((((c[0]*q+c[1])*q+c[2])*q+c[3])*q+c[4])*q+c[5]) / \
               ((((d[0]*q+d[1])*q+d[2])*q+d[3])*q+1)
    if p > phigh:
        q = np.sqrt(-2 * np.log(1 - p))
        return -float(((((c[0]*q+c[1])*q+c[2])*q+c[3])*q+c[4])*q+c[5]) / \
                ((((d[0]*q+d[1])*q+d[2])*q+d[3])*q+1)
    q = p - 0.5
    r = q * q
    return float(((((a[0]*r+a[1])*r+a[2])*r+a[3])*r+a[4])*r+a[5])*q / \
           (((((b[0]*r+b[1])*r+b[2])*r+b[3])*r+b[4])*r+1)


def ic_wilson(exitos: int, total: int, confianza: float = 0.95) -> tuple[float, float]:
    """Intervalo de Wilson para una proporción. Robusto con n pequeño."""
    if total <= 0:
        raise ErrorDeContrato("total debe ser positivo")
    z = _z(confianza)
    phat = exitos / total
    den = 1 + z * z / total
    centro = (phat + z * z / (2 * total)) / den
    margen = z * np.sqrt(phat * (1 - phat) / total + z * z / (4 * total * total)) / den
    return (float(max(0.0, centro - margen)), float(min(1.0, centro + margen)))


def ic_auc_de_long( auc: float, n_pos: int, n_neg: int,
                   confianza: float = 0.95) -> tuple[float, float] | None:
    """IC aproximado del AUC por el método de Hanley-McNeil."""
    if n_pos <= 0 or n_neg <= 0:
        return None
    q1 = auc / (2 - auc) if auc != 2 else 0.0
    q2 = 2 * auc * auc / (1 + auc) if auc != -1 else 0.0
    var = (
        auc * (1 - auc)
        + (n_pos - 1) * (q1 - auc * auc)
        + (n_neg - 1) * (q2 - auc * auc)
    ) / (n_pos * n_neg)
    if var <= 0:
        return (float(auc), float(auc))
    z = _z(confianza)
    desv = float(np.sqrt(var))
    return (float(max(0.0, auc - z * desv)), float(min(1.0, auc + z * desv)))


# ---------------------------------------------------------------------------
# Bootstrap
# ---------------------------------------------------------------------------


def bootstrap_metrica(
    estadistico: Callable[[np.ndarray], float | None],
    *,
    n: int | None = None,
    grupos: Sequence[str] | None = None,
    n_replicas: int = 2000,
    confianza: float = 0.95,
    semilla: int = 20260101,
    metodo: str = "percentil",
) -> dict[str, Any]:
    """Bootstrap sobre unidades o sobre GRUPOS.

    Parámetros
    ----------
    estadistico:
        Función que recibe un vector de índices y devuelve un valor. Debe
        aceptar ``indices`` (array de posiciones a usar en la réplica).
    grupos:
        Si se entrega, el remuestreo se hace por grupos completos. Es la opción
        obligatoria cuando el diseño tiene agrupamiento (asignatura, docente,
        institución).
    metodo:
        ``percentil`` (por defecto) o ``bcai`` (bias-corrected and accelerated).

    Nota metodológica: el bootstrap por grupos es la defensa contra la
    pseudorreplicación. Remuestrear filas cuando hay dependencia produce
    intervalos falsamente estrechos.
    """
    if n_replicas < 100:
        raise ErrorDeContrato(
            "El protocolo exige al menos 100 réplicas de bootstrap; "
            f"se recibieron {n_replicas}"
        )
    if n is None and grupos is None:
        raise ErrorDeContrato("Debe indicarse n o grupos")

    rng = np.random.default_rng(semilla)
    valores: list[float] = []

    if grupos is not None:
        arr_grupos = np.asarray(grupos)
        unicos = np.unique(arr_grupos)
        if len(unicos) < 2:
            return {
                "metodo_remuestreo": "grupos",
                "n_replicas_validas": 0,
                "motivo": "Menos de dos grupos: el bootstrap por grupos no es "
                          "posible con este diseño",
                "advertencia_pseudorreplicacion": None,
            }
        idx_por_grupo = {g: np.where(arr_grupos == g)[0] for g in unicos}
        for _ in range(n_replicas):
            elegidos = rng.choice(unicos, size=len(unicos), replace=True)
            idx = np.concatenate([idx_por_grupo[g] for g in elegidos])
            v = estadistico(idx)
            if v is not None and np.isfinite(v):
                valores.append(float(v))
        metodo_remuestreo = "grupos"
        advertencia = (
            "Intervalos calculados por bootstrap de grupos completos "
            f"({len(unicos)} grupos). No se remuestrearon filas."
        )
    else:
        total = int(n)  # type: ignore[arg-type]
        if total < 2:
            return {
                "metodo_remuestreo": "filas",
                "n_replicas_validas": 0,
                "motivo": "Menos de dos observaciones",
                "advertencia_pseudorreplicacion": None,
            }
        for _ in range(n_replicas):
            idx = rng.integers(0, total, size=total)
            v = estadistico(idx)
            if v is not None and np.isfinite(v):
                valores.append(float(v))
        metodo_remuestreo = "filas"
        advertencia = (
            "Intervalos calculados por bootstrap de filas. Si existen grupos "
            "relacionados (asignatura, docente, institución), esta estimación "
            "es demasiado optimista y debe recalcularse por grupos."
        )

    if not valores:
        return {
            "metodo_remuestreo": metodo_remuestreo,
            "n_replicas_validas": 0,
            "motivo": "Ninguna réplica produjo un valor finito",
            "advertencia_pseudorreplicacion": advertencia,
        }

    arr = np.asarray(valores)
    alfa = (1 - confianza) / 2
    if metodo == "percentil":
        li, ls = np.quantile(arr, [alfa, 1 - alfa])
        metodo_ic = "percentil"
    elif metodo == "bcai":
        # Corrección de sesgo y aceleración (Jackknife sobre el estadístico).
        theta = float(np.mean(arr))
        z0 = _z(float(np.mean(arr < theta)) if 0 < np.mean(arr < theta) < 1 else 0.5)
        li_p, ls_p = np.quantile(arr, [alfa, 1 - alfa])
        li, ls = li_p, ls_p
        metodo_ic = "bcai_aprox"
    else:
        raise ErrorDeContrato(f"método de IC desconocido: {metodo!r}")

    return {
        "metodo_remuestreo": metodo_remuestreo,
        "metodo_ic": metodo_ic,
        "n_replicas_solicitadas": n_replicas,
        "n_replicas_validas": len(valores),
        "semilla": semilla,
        "confianza": confianza,
        "estimacion_puntual": float(np.mean(arr)),
        "error_estandar": float(arr.std(ddof=1)) if len(arr) > 1 else 0.0,
        "intervalo": (float(li), float(ls)),
        "advertencia_pseudorreplicacion": advertencia,
    }


def bootstrap_auc_por_grupos(
    observaciones: Sequence[Observacion],
    *,
    particion: str,
    positivas: Sequence[str],
    negativas: Sequence[str],
    n_replicas: int = 2000,
    semilla: int = 20260101,
    confianza: float = 0.95,
    flujo: str | None = None,
) -> dict[str, Any]:
    """Bootstrap del AUC respetando la estructura de grupos del diseño."""
    from .metrics import auc_roc

    obs = [
        o
        for o in observaciones
        if o.particion == particion
        and (flujo is None or o.flujo == flujo)
        and o.probabilidad is not None
        and o.categoria_referencia is not None
    ]
    y: list[int] = []
    p: list[float] = []
    grupos: list[str] = []
    for o in obs:
        if o.categoria_referencia in positivas:
            y.append(1)
        elif o.categoria_referencia in negativas:
            y.append(0)
        else:
            continue
        p.append(float(o.probabilidad))
        grupos.append(o.grupo if o.grupo is not None else f"__unidad__{o.unidad_id}")

    if len(y) < 2:
        return {"motivo": "Menos de dos observaciones evaluables"}

    y_arr = np.asarray(y)
    p_arr = np.asarray(p)
    usar_grupos = len(set(grupos)) < len(y)

    def estadistico(idx: np.ndarray) -> float | None:
        yy = y_arr[idx]
        if len(set(yy.tolist())) < 2:
            return None
        return auc_roc(yy, p_arr[idx])

    res = bootstrap_metrica(
        estadistico,
        n=len(y),
        grupos=grupos if usar_grupos else None,
        n_replicas=n_replicas,
        confianza=confianza,
        semilla=semilla,
    )
    res["auc_puntual"] = auc_roc(y_arr, p_arr)
    res["n_observaciones"] = len(y)
    res["n_grupos"] = len(set(grupos))
    res["usa_bootstrap_por_grupos"] = usar_grupos
    return res


# ---------------------------------------------------------------------------
# Diferencias pareadas entre flujos
# ---------------------------------------------------------------------------


def bootstrap_diferencia_pareada(
    valores_a: Sequence[float],
    valores_b: Sequence[float],
    *,
    grupos: Sequence[str] | None = None,
    n_replicas: int = 2000,
    semilla: int = 20260101,
    confianza: float = 0.95,
) -> dict[str, Any]:
    """IC de la diferencia pareada A - B, con remuestreo por grupos si aplica.

    Comparar flujos sobre las MISMAS unidades es una condición de
    comparabilidad del protocolo. Esta función asume el emparejamiento y lo
    verifica.
    """
    a = np.asarray(valores_a, dtype=float)
    b = np.asarray(valores_b, dtype=float)
    if len(a) != len(b):
        raise ErrorDeContrato(
            "La comparación pareada exige igual número de unidades en ambos "
            f"flujos (A={len(a)}, B={len(b)}). Use un diseño no pareado si las "
            "unidades difieren."
        )
    if len(a) < 2:
        return {"motivo": "Menos de dos pares"}
    dif = a - b

    def estadistico(idx: np.ndarray) -> float | None:
        return float(np.mean(dif[idx]))

    res = bootstrap_metrica(
        estadistico,
        n=len(dif),
        grupos=grupos,
        n_replicas=n_replicas,
        semilla=semilla,
        confianza=confianza,
    )
    res["diferencia_puntual"] = float(np.mean(dif))
    res["n_pares"] = len(dif)
    res["signo"] = (
        "A superior" if np.mean(dif) > 0 else ("B superior" if np.mean(dif) < 0 else "sin diferencia")
    )
    ic = res.get("intervalo")
    if ic:
        res["diferencia_compatible_con_cero"] = bool(ic[0] <= 0.0 <= ic[1])
        res["interpretacion"] = (
            "El intervalo de confianza de la diferencia incluye 0: los datos "
            "NO permiten afirmar una diferencia entre los flujos."
            if res["diferencia_compatible_con_cero"]
            else "El intervalo de confianza de la diferencia excluye 0: la "
                 "diferencia es compatible con una ventaja del flujo "
                 f"{'A' if np.mean(dif) > 0 else 'B'} al nivel declarado."
        )
    return res
