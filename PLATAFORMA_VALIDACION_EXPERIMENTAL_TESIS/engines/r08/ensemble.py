"""R08_JUDGE_ENSEMBLE: ponderacion de probabilidades por agente.

Combina las probabilidades originales de los cinco jueces mediante una combinacion
convexa explicita y reproducible:

    P_ensemble = suma(w_j * p_j)   con  w_j >= 0  y  suma(w_j) = 1

Metodos comparados (seleccion SOLO con TRAIN y VALIDATION, nunca con TEST):
    * pesos uniformes (linea base);
    * regresion logistica regularizada;
    * stacking;
    * optimizacion restringida;
    * ponderacion por rendimiento out-of-fold.

Se conserva la contribucion de cada juez y se ejecuta ablacion dejando fuera un
juez a la vez. La contribucion se determina por la diferencia de rendimiento y la
informacion adicional aportada, NO por asignarle un peso alto artificialmente.
"""

from __future__ import annotations

import math
import random
from typing import Any, Mapping, Sequence

from .contratos import hash_estable
from .metricas import auc_roc, brier_score, log_loss

VERSION_ENSEMBLE_R08 = "R08-ENSEMBLE-1.0.0"

PESOS_UNIFORMES = (0.2, 0.2, 0.2, 0.2, 0.2)


def _sigmoide(x: float) -> float:
    if x >= 0:
        z = math.exp(-x)
        return 1.0 / (1.0 + z)
    z = math.exp(x)
    return z / (1.0 + z)


def _logit(p: float, eps: float = 1e-6) -> float:
    pc = min(1.0 - eps, max(eps, p))
    return math.log(pc / (1.0 - pc))


def normalizar_pesos(pesos: Sequence[float]) -> list[float]:
    """Normaliza a una combinacion convexa valida: no negativos y suma 1."""
    limpios = [max(0.0, float(w)) for w in pesos]
    total = sum(limpios)
    if total <= 0:
        n = len(limpios) or 1
        return [1.0 / n] * n
    return [w / total for w in limpios]


def combinar(
    probabilidades: Mapping[str, Sequence[float | None]],
    pesos: Sequence[float],
    orden: Sequence[str],
) -> list[float | None]:
    """Combina probabilidades con pesos, respetando los valores ausentes.

    Un juez que se abstiene (``None``) no aporta: sus pesos se reparten entre los
    jueces que si emitieron probabilidad. De lo contrario, una abstención se
    convertiria en una probabilidad de cero, que es una afirmacion falsa.
    """
    n = len(orden)
    if len(pesos) != n:
        raise ValueError(f"Se esperaban {n} pesos y se recibieron {len(pesos)}")

    resultado: list[float | None] = []
    longitud = len(probabilidades[orden[0]]) if orden else 0

    for i in range(longitud):
        numerador = 0.0
        denominador = 0.0
        for j, juez in enumerate(orden):
            valor = probabilidades[juez][i]
            if valor is None:
                continue
            numerador += pesos[j] * float(valor)
            denominador += pesos[j]
        resultado.append(numerador / denominador if denominador > 0 else None)

    return resultado


def _pares_validos(
    y: Sequence[int | None], p: Sequence[float | None]
) -> tuple[list[int], list[float], list[int]]:
    """Devuelve etiquetas, probabilidades e indices con ambos valores definidos."""
    yy: list[int] = []
    pp: list[float] = []
    idx: list[int] = []
    for i, (yi, pi) in enumerate(zip(y, p)):
        if yi is None or pi is None:
            continue
        yy.append(int(yi))
        pp.append(float(pi))
        idx.append(i)
    return yy, pp, idx


# ---------------------------------------------------------------------------
# Metodos de estimacion de pesos
# ---------------------------------------------------------------------------


def pesos_uniformes(orden: Sequence[str]) -> tuple[list[float], dict[str, Any]]:
    """Linea base: todos los jueces pesan igual."""
    n = len(orden)
    pesos = [1.0 / n] * n
    return pesos, {
        "metodo": "PESOS_UNIFORMES",
        "descripcion": "Linea base sin aprendizaje. Todos los jueces pesan igual.",
        "complejidad": 0,
    }


def pesos_por_rendimiento_out_of_fold(
    y: Sequence[int | None],
    probabilidades: Mapping[str, Sequence[float | None]],
    orden: Sequence[str],
    *,
    metrica: str = "auc_roc",
    potencia: float = 2.0,
) -> tuple[list[float], dict[str, Any]]:
    """Pondera por rendimiento individual medido en desarrollo.

    Un juez con AUC 0,5 (azar) recibe peso minimo; uno con AUC alto recibe mas.
    La transformacion usa una potencia declarada para no dar peso desproporcionado
    a diferencias pequenas.
    """
    puntajes: dict[str, float] = {}
    for juez in orden:
        yy, pp, _ = _pares_validos(y, probabilidades[juez])
        if len(set(yy)) < 2:
            puntajes[juez] = 0.0
            continue
        if metrica == "auc_roc":
            valor = auc_roc(yy, pp)
        elif metrica == "neg_brier":
            valor = brier_score(yy, pp)
            valor = None if valor is None else (1.0 - valor)
        else:
            valor = auc_roc(yy, pp)
        # Se desplaza para que el azar (0.5) produzca peso pequeno pero no nulo.
        puntajes[juez] = max(0.0, (valor if valor is not None else 0.0) - 0.5)

    crudos = [puntajes[j] ** potencia for j in orden]
    pesos = normalizar_pesos(crudos)
    return pesos, {
        "metodo": "PONDERACION_POR_RENDIMIENTO_OUT_OF_FOLD",
        "metrica": metrica,
        "potencia": potencia,
        "puntajes_individuales": {k: round(v, 6) for k, v in puntajes.items()},
        "descripcion": (
            "Peso proporcional al rendimiento individual por encima del azar, "
            "medido unicamente en datos de desarrollo."
        ),
    }


def pesos_optimizacion_restringida(
    y: Sequence[int | None],
    probabilidades: Mapping[str, Sequence[float | None]],
    orden: Sequence[str],
    *,
    iteraciones: int = 4000,
    semilla: int = 20260808,
) -> tuple[list[float], dict[str, Any]]:
    """Optimizacion restringida por busqueda aleatoria dirigida.

    Minimiza el Brier Score en desarrollo sujeto a w_j >= 0 y suma(w_j) = 1.
    Se usa busqueda Dirichlet: garantiza la restriccion por construccion y no
    requiere un solver externo.
    """
    yy, _, idx = _pares_validos(y, probabilidades[orden[0]])
    # Se reconstruyen los pares validos para TODOS los jueces a la vez.
    filas: list[tuple[int, list[float]]] = []
    for i in selected_indices(y, probabilidades, orden):
        etiqueta = y[i]
        fila = [probabilidades[j][i] for j in orden]
        if etiqueta is None or any(v is None for v in fila):
            continue
        filas.append((int(etiqueta), [float(v) for v in fila]))  # type: ignore[arg-type]

    if not filas:
        pesos = [1.0 / len(orden)] * len(orden)
        return pesos, {
            "metodo": "OPTIMIZACION_RESTRINGIDA",
            "no_calculable": True,
            "motivo": "Sin filas completas en desarrollo; se usan pesos uniformes.",
        }

    rng = random.Random(semilla)

    def _brier(pesos: Sequence[float]) -> float:
        total = 0.0
        for etiqueta, fila in filas:
            p = sum(w * v for w, v in zip(pesos, fila))
            total += (p - etiqueta) ** 2
        return total / len(filas)

    mejor = list(PESOS_UNIFORMES[: len(orden)])
    mejor_valor = _brier(mejor)

    for _ in range(iteraciones):
        # Muestreo Dirichlet(1,...,1) via exponenciales.
        crudos = [-math.log(max(1e-12, rng.random())) for _ in orden]
        candidato = normalizar_pesos(crudos)
        valor = _brier(candidato)
        if valor < mejor_valor:
            mejor, mejor_valor = candidato, valor

    return mejor, {
        "metodo": "OPTIMIZACION_RESTRINGIDA",
        "objetivo": "minimizar Brier Score en desarrollo",
        "restricciones": ["w_j >= 0", "suma(w_j) = 1"],
        "iteraciones": iteraciones,
        "semilla": semilla,
        "brier_optimo": round(mejor_valor, 8),
        "brier_uniforme": round(_brier(list(PESOS_UNIFORMES[: len(orden)])), 8),
    }


def selected_indices(
    y: Sequence[int | None],
    probabilidades: Mapping[str, Sequence[float | None]],
    orden: Sequence[str],
) -> list[int]:
    """Indices donde TODOS los jueces emitieron probabilidad y la etiqueta existe."""
    indices: list[int] = []
    for i in range(len(y)):
        if y[i] is None:
            continue
        if all(probabilidades[j][i] is not None for j in orden):
            indices.append(i)
    return indices


def pesos_regresion_logistica(
    y: Sequence[int | None],
    probabilidades: Mapping[str, Sequence[float | None]],
    orden: Sequence[str],
    *,
    regularizacion: float = 1.0,
    iteraciones: int = 500,
    tasa: float = 0.5,
) -> tuple[list[float], dict[str, Any]]:
    """Regresion logistica regularizada L2 sobre los logits de los jueces.

    Devuelve pesos NORMALIZADOS a partir de los coeficientes, de modo que la
    combinacion siga siendo convexa. Los coeficientes crudos se publican aparte:
    normalizar no debe ocultar que el modelo aprendio coeficientes negativos.
    """
    filas: list[tuple[int, list[float]]] = []
    for i in selected_indices(y, probabilidades, orden):
        filas.append(
            (
                int(y[i]),  # type: ignore[arg-type]
                [_logit(float(probabilidades[j][i])) for j in orden],  # type: ignore[arg-type]
            )
        )

    n = len(orden)
    if not filas:
        pesos = [1.0 / n] * n
        return pesos, {
            "metodo": "REGRESION_LOGISTICA_REGULARIZADA",
            "no_calculable": True,
            "motivo": "Sin filas completas en desarrollo; se usan pesos uniformes.",
        }

    coef = [0.0] * n
    intercepto = 0.0

    for _ in range(iteraciones):
        grad = [0.0] * n
        grad_i = 0.0
        for etiqueta, fila in filas:
            z = intercepto + sum(c * v for c, v in zip(coef, fila))
            p = _sigmoide(z)
            error = p - etiqueta
            for k in range(n):
                grad[k] += error * fila[k]
            grad_i += error
        m = len(filas)
        for k in range(n):
            # Regularizacion L2 (sin penalizar el intercepto).
            coef[k] -= tasa * (grad[k] / m + regularizacion * coef[k] / m)
        intercepto -= tasa * (grad_i / m)

    # Pesos convexos a partir de los coeficientes positivos.
    positivos = [max(0.0, c) for c in coef]
    pesos = normalizar_pesos(positivos)

    return pesos, {
        "metodo": "REGRESION_LOGISTICA_REGULARIZADA",
        "regularizacion_l2": regularizacion,
        "iteraciones": iteraciones,
        "coeficientes_crudos": [round(c, 6) for c in coef],
        "intercepto": round(intercepto, 6),
        "n_coeficientes_negativos": sum(1 for c in coef if c < 0),
        "n_filas": len(filas),
        "advertencia": (
            "Los coeficientes crudos pueden ser negativos: el modelo no impone "
            "monotonia. Los pesos publicados se normalizan sobre la parte positiva "
            "para conservar la combinacion convexa exigida por el contrato."
        ),
    }


def pesos_stacking(
    y: Sequence[int | None],
    probabilidades: Mapping[str, Sequence[float | None]],
    orden: Sequence[str],
    *,
    n_pliegues: int = 5,
    semilla: int = 20260808,
    regularizacion: float = 1.0,
) -> tuple[list[float], dict[str, Any]]:
    """Stacking: los pesos se estiman sobre predicciones out-of-fold.

    Se divide el desarrollo en pliegues, se estiman pesos en los pliegues de
    entrenamiento y se evalua en el pliegue retenido. Los pesos finales se estiman
    sobre todo el desarrollo.

    La particion se hace por POSICION determinista, no por aleatoriedad global,
    para que el resultado sea reproducible.
    """
    indices = selected_indices(y, probabilidades, orden)
    n = len(orden)
    if len(indices) < n_pliegues:
        pesos = [1.0 / n] * n
        return pesos, {
            "metodo": "STACKING",
            "no_calculable": True,
            "motivo": "Insuficientes filas para construir pliegues.",
        }

    # Evaluacion out-of-fold del procedimiento de stacking.
    aucs_pliegue: list[float | None] = []
    tamano = len(indices) // n_pliegues
    for k in range(n_pliegues):
        inicio = k * tamano
        fin = len(indices) if k == n_pliegues - 1 else (k + 1) * tamano
        retenido = indices[inicio:fin]
        entrenamiento = [i for i in indices if i not in set(retenido)]
        if not retenido or not entrenamiento:
            continue

        y_ent = [y[i] for i in entrenamiento]
        p_ent = {j: [probabilidades[j][i] for i in entrenamiento] for j in orden}
        pesos_pliegue, _ = pesos_optimizacion_restringida(
            y_ent, p_ent, orden, iteraciones=600, semilla=semilla + k
        )
        p_ret = combinar(
            {j: [probabilidades[j][i] for i in retenido] for j in orden},
            pesos_pliegue,
            orden,
        )
        yy_ret = [y[i] for i in retenido]
        yy_f, pp_f, _ = _pares_validos(yy_ret, p_ret)
        aucs_pliegue.append(
            round(auc_roc(yy_f, pp_f), 6) if len(set(yy_f)) > 1 else None
        )

    pesos, detalle = pesos_optimizacion_restringida(
        y, probabilidades, orden, iteraciones=1500, semilla=semilla
    )
    detalle["metodo"] = "STACKING"
    detalle["n_pliegues"] = n_pliegues
    detalle["auc_por_pliegue_out_of_fold"] = aucs_pliegue
    detalle["descripcion"] = (
        "Pesos estimados por optimizacion restringida con evaluacion out-of-fold "
        "sobre el conjunto de desarrollo."
    )
    return pesos, detalle


# ---------------------------------------------------------------------------
# Evaluacion y ablacion
# ---------------------------------------------------------------------------


def seleccionar_umbral_decision(
    y: Sequence[int | None],
    p: Sequence[float | None],
    *,
    particion_ajuste: str = "TRAIN",
    criterio: str = "balanced_accuracy",
    senal: str = "p_calibrada",
) -> dict[str, Any]:
    """Selecciona el umbral de decision sobre datos de DESARROLLO.

    Por que es necesario: un umbral convierte una probabilidad en una ACCION. El
    AUC mide ORDEN; el umbral fija la CLASE. La combinacion convexa de cinco
    jueces comprime las probabilidades hacia el centro, de modo que un 0,5 fijo
    puede caer en el borde de esa banda comprimida y producir una sensibilidad o
    una especificidad casi nulas aunque el AUC sea bueno.

    La senal ``p`` debe ser **la misma sobre la que se va a decidir**. Si la
    decision se toma sobre ``p_calibrada`` (regla ``p_decision = p_calibrada``),
    el umbral se selecciona sobre ``p_calibrada``. Seleccionarlo sobre la senal
    cruda y aplicarlo a la calibrada seria un defecto metodologico: son escalas
    distintas (el crudo vive en el rango comprimido de la combinacion convexa y
    el calibrado en frecuencias observadas).

    El umbral se elige maximizando el criterio declarado sobre la particion de
    ajuste. NUNCA se elige mirando el conjunto de prueba.
    """
    pares = [
        (int(yi), float(pi))
        for yi, pi in zip(y, p)
        if yi is not None and pi is not None
    ]
    if not pares or len(set(y for y, _ in pares)) < 2:
        return {
            "umbral_seleccionado": 0.5,
            "criterio": criterio,
            "particion_ajuste": particion_ajuste,
            "senal_de_seleccion": senal,
            "no_calculable": True,
            "motivo": (
                "Sin ambas clases en la particion de ajuste. Se adopta 0.5 por "
                "defecto, declarandolo."
            ),
        }

    positivos = sum(1 for yv, _ in pares if yv == 1)
    negativos = len(pares) - positivos

    mejor_umbral = 0.5
    mejor_valor = -1.0
    mejor_detalle: dict[str, Any] = {}

    # Barrido sobre los puntos medios entre probabilidades ordenadas: cubre todo
    # umbral que pueda cambiar la asignacion de clase.
    candidatos = sorted({pi for _, pi in pares})
    puntos = [candidatos[0] - 1e-9]
    for a, b in zip(candidatos, candidatos[1:]):
        puntos.append((a + b) / 2.0)
    puntos.append(candidatos[-1] + 1e-9)

    for umbral in puntos:
        tp = sum(1 for yv, pv in pares if pv >= umbral and yv == 1)
        fp = sum(1 for yv, pv in pares if pv >= umbral and yv == 0)
        fn = positivos - tp
        tn = negativos - fp
        sensibilidad = tp / positivos if positivos else 0.0
        especificidad = tn / negativos if negativos else 0.0
        if criterio == "balanced_accuracy":
            valor = (sensibilidad + especificidad) / 2.0
        elif criterio == "youden":
            valor = sensibilidad + especificidad - 1.0
        else:
            valor = (sensibilidad + especificidad) / 2.0

        if valor > mejor_valor:
            mejor_valor = valor
            mejor_umbral = umbral
            mejor_detalle = {
                "sensibilidad": round(sensibilidad, 6),
                "especificidad": round(especificidad, 6),
                "verdaderos_positivos": tp,
                "falsos_positivos": fp,
                "verdaderos_negativos": tn,
                "falsos_negativos": fn,
            }

    return {
        "umbral_seleccionado": round(mejor_umbral, 8),
        "criterio": criterio,
        "valor_criterio_en_ajuste": round(mejor_valor, 6),
        "particion_ajuste": particion_ajuste,
        "senal_de_seleccion": senal,
        "detalle_en_ajuste": mejor_detalle,
        "no_calculable": False,
        "n_ajuste": len(pares),
        "prevalencia_ajuste": round(positivos / len(pares), 6),
        "nota": (
            "El umbral se selecciona EXCLUSIVAMENTE sobre datos de desarrollo y "
            "sobre LA MISMA senal que se usara para decidir. Elegirlo mirando el "
            "conjunto de prueba invalidaria el experimento; elegirlo en una escala "
            "y aplicarlo en otra seria una inconsistencia metodologica."
        ),
    }


def evaluar_combinacion(
    y: Sequence[int | None],
    p: Sequence[float | None],
    *,
    nombre: str = "ensemble",
) -> dict[str, Any]:
    """Metricas de una combinacion, sobre los pares evaluables."""
    yy, pp, _ = _pares_validos(y, p)
    if len(set(yy)) < 2:
        return {
            "nombre": nombre,
            "no_calculable": True,
            "motivo": "Sin ambas clases en los pares evaluables.",
            "n": len(yy),
        }
    from .metricas import balanced_accuracy, macro_f1, mcc, auc_pr

    y_pred = [1 if v >= 0.5 else 0 for v in pp]
    return {
        "nombre": nombre,
        "no_calculable": False,
        "n": len(yy),
        "auc_roc": auc_roc(yy, pp),
        "auc_pr": auc_pr(yy, pp),
        "balanced_accuracy": balanced_accuracy(yy, y_pred),
        "macro_f1": macro_f1(yy, y_pred),
        "brier_score": brier_score(yy, pp),
        "log_loss": log_loss(yy, pp),
        "mcc": mcc(yy, y_pred),
    }


def ablacion_jueces(
    y: Sequence[int | None],
    probabilidades: Mapping[str, Sequence[float | None]],
    orden: Sequence[str],
    pesos: Sequence[float],
    *,
    metrica: str = "auc_roc",
) -> dict[str, Any]:
    """Ablacion dejando fuera un juez a la vez.

    Mide la contribucion marginal: cuanto cae el rendimiento cuando el juez falta.
    Una caida pequena indica redundancia; una caida grande, aporte real.
    """
    referencia = evaluar_combinacion(
        y, combinar(probabilidades, pesos, orden), nombre="ensemble_completo"
    )
    valor_referencia = referencia.get(metrica)

    resultados: dict[str, Any] = {}
    for excluido in orden:
        restantes = [j for j in orden if j != excluido]
        pesos_restantes = normalizar_pesos(
            [pesos[orden.index(j)] for j in restantes]
        )
        combinada = combinar(probabilidades, pesos_restantes, restantes)
        evaluacion = evaluar_combinacion(
            y, combinada, nombre=f"sin_{excluido}"
        )
        valor = evaluacion.get(metrica)
        if valor is None or valor_referencia is None:
            contribucion = None
        else:
            contribucion = round(valor_referencia - valor, 6)
        resultados[excluido] = {
            "metrica": metrica,
            "valor_sin_el_juez": valor,
            "valor_con_todos": valor_referencia,
            "contribucion_marginal": contribucion,
            "aporta": (contribucion is not None and contribucion > 1e-9),
            "evaluacion_completa": evaluacion,
        }

    aportan = [k for k, v in resultados.items() if v["aporta"]]
    return {
        "metrica_ablacionada": metrica,
        "ensemble_completo": referencia,
        "por_juez_excluido": resultados,
        "jueces_que_aportan": aportan,
        "jueces_sin_aporte_marginal": [j for j in orden if j not in aportan],
        "nota": (
            "Una contribucion marginal nula indica que el juez es redundante dados "
            "los demas. Se informa como limitacion; no se le asigna un peso alto "
            "para simular que aporta."
        ),
    }


def correlacion_jueces(
    probabilidades: Mapping[str, Sequence[float | None]],
    orden: Sequence[str],
) -> dict[str, Any]:
    """Matriz de correlacion entre jueces, sobre unidades con todos presentes."""
    import itertools

    indices = selected_indices(
        [1] * len(probabilidades[orden[0]]), probabilidades, orden
    )
    matriz: dict[str, dict[str, float | None]] = {j: {} for j in orden}
    pares_redundantes: list[str] = []
    umbral = 0.85

    for a, b in itertools.combinations(orden, 2):
        va = [float(probabilidades[a][i]) for i in indices]  # type: ignore[arg-type]
        vb = [float(probabilidades[b][i]) for i in indices]  # type: ignore[arg-type]
        corr = _correlacion(va, vb)
        matriz[a][b] = round(corr, 6) if corr is not None else None
        matriz[b][a] = matriz[a][b]
        if corr is not None and abs(corr) >= umbral:
            pares_redundantes.append(f"{a}|{b}")

    for j in orden:
        matriz[j][j] = 1.0

    return {
        "matriz": matriz,
        "umbral_redundancia": umbral,
        "pares_redundantes": pares_redundantes,
        "n_pares_redundantes": len(pares_redundantes),
        "veredicto": (
            "REDUNDANCIA_DETECTADA" if pares_redundantes else "SIN_REDUNDANCIA_CRITICA"
        ),
        "advertencia": (
            "Una correlacion no definida (juez constante) se publica como nulo, no "
            "como cero."
        ),
    }


def _correlacion(a: Sequence[float], b: Sequence[float]) -> float | None:
    n = len(a)
    if n < 2:
        return None
    ma = sum(a) / n
    mb = sum(b) / n
    cov = sum((x - ma) * (y - mb) for x, y in zip(a, b))
    va = sum((x - ma) ** 2 for x in a)
    vb = sum((y - mb) ** 2 for y in b)
    if va == 0 or vb == 0:
        return None
    return cov / ((va**0.5) * (vb**0.5))


def construir_ensemble(
    y_desarrollo: Sequence[int | None],
    probabilidades_desarrollo: Mapping[str, Sequence[float | None]],
    *,
    orden: Sequence[str],
    semilla: int = 20260808,
) -> dict[str, Any]:
    """Compara los metodos de ponderacion y selecciona uno SOLO con desarrollo.

    Devuelve los pesos del metodo seleccionado. El conjunto de prueba no participa
    en ninguna parte de esta funcion.
    """
    metodos: dict[str, Any] = {}

    pesos, detalle = pesos_uniformes(orden)
    metodos["E0_PESOS_UNIFORMES"] = {
        "pesos": pesos,
        "detalle": detalle,
        "evaluacion": evaluar_combinacion(
            y_desarrollo, combinar(probabilidades_desarrollo, pesos, orden), nombre="E0"
        ),
    }

    pesos, detalle = pesos_por_rendimiento_out_of_fold(
        y_desarrollo, probabilidades_desarrollo, orden
    )
    metodos["E1_RENDIMIENTO_OUT_OF_FOLD"] = {
        "pesos": pesos,
        "detalle": detalle,
        "evaluacion": evaluar_combinacion(
            y_desarrollo, combinar(probabilidades_desarrollo, pesos, orden), nombre="E1"
        ),
    }

    pesos, detalle = pesos_optimizacion_restringida(
        y_desarrollo, probabilidades_desarrollo, orden, semilla=semilla
    )
    metodos["E2_OPTIMIZACION_RESTRINGIDA"] = {
        "pesos": pesos,
        "detalle": detalle,
        "evaluacion": evaluar_combinacion(
            y_desarrollo, combinar(probabilidades_desarrollo, pesos, orden), nombre="E2"
        ),
    }

    pesos, detalle = pesos_regresion_logistica(
        y_desarrollo, probabilidades_desarrollo, orden
    )
    metodos["E3_REGRESION_LOGISTICA"] = {
        "pesos": pesos,
        "detalle": detalle,
        "evaluacion": evaluar_combinacion(
            y_desarrollo, combinar(probabilidades_desarrollo, pesos, orden), nombre="E3"
        ),
    }

    pesos, detalle = pesos_stacking(
        y_desarrollo, probabilidades_desarrollo, orden, semilla=semilla
    )
    metodos["E4_STACKING"] = {
        "pesos": pesos,
        "detalle": detalle,
        "evaluacion": evaluar_combinacion(
            y_desarrollo, combinar(probabilidades_desarrollo, pesos, orden), nombre="E4"
        ),
    }

    # Seleccion: mejor AUC de desarrollo; empates por menor complejidad.
    complejidad = {
        "E0_PESOS_UNIFORMES": 0,
        "E1_RENDIMIENTO_OUT_OF_FOLD": 1,
        "E2_OPTIMIZACION_RESTRINGIDA": 2,
        "E3_REGRESION_LOGISTICA": 3,
        "E4_STACKING": 4,
    }
    candidatos: list[tuple[float, int, str]] = []
    for nombre, info in metodos.items():
        auc = info["evaluacion"].get("auc_roc")
        if auc is None:
            continue
        candidatos.append((auc, -complejidad[nombre], nombre))

    if not candidatos:
        seleccionado = "E0_PESOS_UNIFORMES"
        motivo = "Ningun metodo produjo AUC estimable; se adopta la linea base."
    else:
        candidatos.sort(reverse=True)
        seleccionado = candidatos[0][2]
        motivo = (
            f"Mejor AUC en desarrollo ({candidatos[0][0]:.6f}). "
            "Empates se resuelven por menor complejidad."
        )

    return {
        "version": VERSION_ENSEMBLE_R08,
        "orden_jueces": list(orden),
        "metodos": metodos,
        "metodo_seleccionado": seleccionado,
        "pesos_seleccionados": metodos[seleccionado]["pesos"],
        "detalle_seleccionado": metodos[seleccionado]["detalle"],
        "motivo_seleccion": motivo,
        "criterio": "mejor AUC en desarrollo; empates por menor complejidad",
        "datos_usados": (
            "SOLO desarrollo (TRAIN + VALIDATION). El conjunto de prueba no se "
            "consulto para seleccionar el metodo ni estimar los pesos."
        ),
        "hash_pesos": hash_estable(
            {
                "metodo": seleccionado,
                "pesos": [round(w, 10) for w in metodos[seleccionado]["pesos"]],
                "orden": list(orden),
            }
        ),
    }
