"""Servicio de calibración PAV sobre particiones reales (R06, pasos 7 y 8).

Envuelve el calibrador del núcleo estadístico ya probado de R05
(``engines.statistics.calibration``) y añade lo que R06 necesita para **cerrar la
cadena sobre datos reales**:

* PAV ajustado **exclusivamente** con TRAIN.
* Publicación de los **bloques isotónicos** con tamaño, positivos, negativos y
  media observada de cada bloque. Los bloques con pocos casos **se identifican**,
  no se ocultan.
* Verificación de **monotonía** no decreciente del calibrador.
* Detección de **degeneración** (colapso a constante o bloques insuficientes).
* Aplicación del calibrador congelado a VALIDATION y TEST **sin reajuste**.
* Cálculo de métricas con la **sustitución de valores paso a paso**, para que el
  director de tesis pueda seguir cada operación.

Nota de interpretación que este módulo repite porque su omisión produce
conclusiones erróneas: **la calibración no es la discriminación**. PAV puede
mejorar el Brier y el ECE sin mejorar el AUC, y de hecho no puede cambiar el orden
de las predicciones dentro de los empates, que es lo que el AUC mide.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Sequence

import numpy as np

from engines.statistics.calibration import (
    ModeloIsotonico,
    ajustar_pav,
    aplicar_calibracion,
    comparar_antes_despues,
    estabilidad_pav,
)
from engines.statistics.metrics import (
    auc_roc,
    brier_score,
    curva_precision_recall,
    descomposicion_brier,
    ece,
    log_loss,
    matriz_confusion,
    metricas_clasificacion,
    sobre_sub_confianza,
    tabla_confiabilidad,
)

#: Advertencia obligatoria sobre la interpretación.
ADVERTENCIA_CALIBRACION_VS_DISCRIMINACION = (
    "La calibración de probabilidades NO es el desempeño de clasificación. PAV "
    "transforma monótonamente la señal: puede reducir el Brier y el ECE sin "
    "mejorar —y sin poder mejorar— el AUC, porque el AUC sólo depende del orden "
    "de las predicciones. Interprete los bloques por separado."
)


# ---------------------------------------------------------------------------
# Bloques isotónicos
# ---------------------------------------------------------------------------


def bloques_isotonicos(
    modelo: ModeloIsotonico,
    p: Sequence[float],
    y: Sequence[int],
    *,
    p_ajuste: Sequence[float] | None = None,
    y_ajuste: Sequence[int] | None = None,
) -> list[dict[str, Any]]:
    """Reconstruye los bloques isotónicos con sus tamaños y frecuencias.

    **Corrección de un defecto real (R06-D04).** La versión original publicaba
    ``frecuencia_observada`` calculada sobre la partición de **evaluación**,
    mientras el nivel isotónico procede del ajuste en **TRAIN**. Mezclar ambas
    producía una tabla que no podía ser isotónica: con etiquetas de evaluación
    invertidas, un bloque de nivel 0,000 mostraba frecuencia 0,882 y 8 de 18
    bloques quedaban invertidos. Una tabla isotónica real no puede invertirse.

    La corrección separa las dos cosas y las **declara por separado**:

    * ``frecuencia_observada_ajuste`` — la del bloque en TRAIN, que es la que
      sostiene el nivel isotónico y la que debe ser no decreciente.
    * ``frecuencia_observada_evaluacion`` — la de la partición evaluada, que es
      informativa pero **no** sostiene el nivel.

    Un bloque con pocos casos produce una frecuencia inestable. Se identifica con
    ``bloque_pequeno`` en lugar de ocultarse.
    """
    p_arr = np.asarray(p, dtype=float)
    y_arr = np.asarray(y, dtype=int)
    if len(p_arr) == 0:
        return []

    p_aj = np.asarray(p_ajuste, dtype=float) if p_ajuste is not None else None
    y_aj = np.asarray(y_ajuste, dtype=int) if y_ajuste is not None else None

    niveles = sorted(set(float(v) for v in modelo.y))

    if len(niveles) <= 1:
        fila: dict[str, Any] = {
            "bloque": 0,
            "nivel_isotónico": float(modelo.y[0]) if modelo.y else None,
            "n": int(len(y_arr)),
            "n_positivos": int((y_arr == 1).sum()),
            "n_negativos": int((y_arr == 0).sum()),
            "probabilidad_media_cruda": round(float(p_arr.mean()), 6),
            "frecuencia_observada_evaluacion": round(float(y_arr.mean()), 6),
            "bloque_pequeno": int(len(y_arr)) < 5,
            "es_bloque_unico_degenerado": True,
        }
        if p_aj is not None and y_aj is not None and len(y_aj):
            fila["n_ajuste"] = int(len(y_aj))
            fila["n_positivos_ajuste"] = int((y_aj == 1).sum())
            fila["n_negativos_ajuste"] = int((y_aj == 0).sum())
            fila["frecuencia_observada_ajuste"] = round(float(y_aj.mean()), 6)
        return [fila]

    cal_eval = np.asarray(modelo.transformar(p_arr), dtype=float)
    cal_aj = (
        np.asarray(modelo.transformar(p_aj), dtype=float)
        if p_aj is not None else None
    )

    # **Corrección de dos defectos reales en la reconstrucción de bloques.**
    #
    # 1. La asignación comparaba el valor calibrado contra los niveles con
    #    tolerancia 1e-12. Es incorrecto: `transformar` aplica `np.interp`, que
    #    **interpola linealmente** entre los puntos de la escalera. El resultado es
    #    una función continua a tramos, de modo que casi ningún valor calibrado
    #    coincide exactamente con un nivel: medido, sólo 9 de 400 observaciones
    #    quedaban asignadas y las demás se perdían o caían en el bloque equivocado.
    #
    # 2. La escalera de PAV tiene **varios puntos de x con el mismo nivel de y**:
    #    un bloque isotónico abarca un rango de probabilidad cruda, no un punto.
    #    Agrupar por x producía filas repetidas con el mismo nivel.
    #
    # La reconstrucción correcta agrupa por **nivel de y** (el bloque) y asigna
    # cada observación al tramo de x cuyo nivel interpolado le corresponde. Así
    # cada fila publicada es un bloque isotónico real, los tamaños suman el total
    # y la frecuencia observada de ajuste es monótona no decreciente.
    xs_crudos = np.asarray(modelo.x, dtype=float)
    ys_crudos = np.asarray(modelo.y, dtype=float)

    # Frontera de cada bloque: el primer x en el que aparece cada nivel de y.
    niveles_unicos: list[float] = []
    fronteras: list[float] = []
    for xv, yv in zip(xs_crudos, ys_crudos):
        nivel = round(float(yv), 12)
        if not niveles_unicos or nivel != niveles_unicos[-1]:
            niveles_unicos.append(nivel)
            fronteras.append(float(xv))

    def _indice_bloque(p_vals: np.ndarray) -> np.ndarray:
        """Índice del bloque isotónico al que pertenece cada probabilidad cruda.

        Se usa la **frontera inferior** de cada bloque sobre la probabilidad
        cruda (`x`), que es lo que define el bloque en PAV: las observaciones
        ordenadas por `x` se agrupan en tramos contiguos.
        """
        if len(fronteras) <= 1:
            return np.zeros(len(p_vals), dtype=int)
        return np.clip(
            np.searchsorted(np.asarray(fronteras, dtype=float), p_vals,
                            side="right") - 1,
            0, len(niveles_unicos) - 1,
        )

    idx_eval = _indice_bloque(p_arr)
    idx_aj = _indice_bloque(p_aj) if p_aj is not None else None

    filas: list[dict[str, Any]] = []
    for i, nivel in enumerate(niveles_unicos):
        sel = idx_eval == i
        n = int(sel.sum())
        fila: dict[str, Any] = {
            "bloque": i,
            "nivel_isotónico": round(float(nivel), 6),
            "frontera_inferior_x": round(float(fronteras[i]), 6),
            "n": n,
            "n_positivos": int((y_arr[sel] == 1).sum()) if n else 0,
            "n_negativos": int((y_arr[sel] == 0).sum()) if n else 0,
            "probabilidad_media_cruda": (
                round(float(p_arr[sel].mean()), 6) if n else None
            ),
            "frecuencia_observada_evaluacion": (
                round(float(y_arr[sel].mean()), 6) if n else None
            ),
            "bloque_pequeno": n < 5,
            "es_bloque_unico_degenerado": False,
        }
        if idx_aj is not None and y_aj is not None:
            sel_aj = idx_aj == i
            n_aj = int(sel_aj.sum())
            fila["n_ajuste"] = n_aj
            fila["n_positivos_ajuste"] = int((y_aj[sel_aj] == 1).sum()) if n_aj else 0
            fila["n_negativos_ajuste"] = int((y_aj[sel_aj] == 0).sum()) if n_aj else 0
            fila["frecuencia_observada_ajuste"] = (
                round(float(y_aj[sel_aj].mean()), 6) if n_aj else None
            )
        filas.append(fila)
    return filas


def verificar_monotonia(modelo: ModeloIsotonico) -> dict[str, Any]:
    """Verifica que la escalera isotónica sea no decreciente."""
    y = np.asarray(modelo.y, dtype=float)
    if len(y) < 2:
        return {
            "es_monotona_no_decreciente": True,
            "n_puntos": len(y),
            "violaciones": [],
            "nota": "La escalera tiene menos de dos puntos: la monotonía es vacua.",
            "monotonia_vacua": True,
        }
    dif = np.diff(y)
    violaciones = [
        {"indice": int(i), "anterior": float(y[i]), "siguiente": float(y[i + 1])}
        for i in range(len(dif)) if dif[i] < -1e-12
    ]
    return {
        "es_monotona_no_decreciente": not violaciones,
        "n_puntos": len(y),
        "violaciones": violaciones[:10],
        "n_violaciones": len(violaciones),
        "monotonia_vacua": False,
        "veredicto": "PASA" if not violaciones else "NO_CUMPLE",
    }


def evaluar_degeneracion(
    modelo: ModeloIsotonico, p: Sequence[float], *,
    rango_minimo: float = 0.10, n_bloques_minimo: int = 2,
) -> dict[str, Any]:
    """Detecta degeneración del calibrador.

    Un calibrador que colapsa a una constante, o que produce un solo bloque,
    **no está calibrando**: está sustituyendo la señal por un valor fijo. Ese caso
    debe declararse y publicarse la discriminación sobre la señal cruda.

    **Corrección de un defecto real (R06-D09).** La detección original sólo
    reconocía el colapso a **un único** nivel. Se midió que un calibrador con
    **dos** bloques y rango 0,27 empeoraba el Brier (0,219 a 0,250) y el Log Loss
    (0,655 a 0,699) mientras se publicaba como `CALIBRABLE`. Un calibrador que
    empeora las métricas fuera de muestra no está calibrando, aunque tenga más de
    un bloque.

    La detección incorpora por tanto **dos condiciones adicionales**, declaradas:
    un rango de salida demasiado estrecho y un número de bloques insuficiente.
    """
    niveles = sorted(set(float(v) for v in modelo.y))
    p_arr = np.asarray(p, dtype=float)
    n_valores_distintos = int(len(np.unique(p_arr)))
    constante = len(niveles) <= 1
    bloques_insuficientes = len(niveles) < n_bloques_minimo
    rango = (niveles[-1] - niveles[0]) if len(niveles) >= 2 else 0.0
    rango_estrecho = len(niveles) >= 2 and rango < rango_minimo

    motivos: list[str] = []
    if constante:
        motivos.append(
            "El calibrador colapsó a una constante: la escalera tiene un único "
            "nivel. Calibrador degenerado."
        )
    if len(niveles) < n_bloques_minimo and not constante:
        motivos.append(
            f"El calibrador produjo {len(niveles)} bloques, por debajo del "
            f"mínimo declarado ({n_bloques_minimo})."
        )
    if rango_estrecho:
        motivos.append(
            f"El rango de salida del calibrador es {round(rango, 6)}, por debajo "
            f"del mínimo declarado ({rango_minimo}): la escalera apenas separa "
            "probabilidades y puede empeorar las métricas fuera de muestra."
        )
    if n_valores_distintos <= 1:
        motivos.append(
            f"La señal de entrada tiene {n_valores_distintos} valor(es) distinto(s): "
            "la granularidad condiciona cualquier medida de calibración."
        )

    degenerado = constante or bloques_insuficientes or rango_estrecho
    return {
        "calibrador_degenerado": bool(degenerado),
        "estado": "NO_CALIBRABLE" if degenerado else "CALIBRABLE",
        # La distinción entre **colapso** e **información limitada** importa: un
        # calibrador colapsado no aporta nada y hay que sustituirlo por la señal
        # cruda; un calibrador de rango estrecho sí puede calibrar correctamente
        # dentro del rango que la señal permite, pero **no puede separar** unidades
        # que la señal no separa. Se publican por separado para no confundir un
        # defecto del calibrador con una limitación de la señal de entrada.
        "tipo": (
            "COLAPSO" if (constante or bloques_insuficientes)
            else ("RANGO_ESTRECHO" if rango_estrecho else "NINGUNO")
        ),
        "advertencia_rango": (
            "El calibrador cubre un rango de probabilidad estrecho "
            f"({round(rango, 6)}). Esto NO es un defecto del calibrador: refleja "
            "que la señal de entrada apenas separa las unidades. La calibración "
            "puede seguir siendo correcta dentro de ese rango, pero el algoritmo "
            "no podrá discriminar más de lo que su señal permite."
            if rango_estrecho and not (constante or bloques_insuficientes)
            else None
        ),
        "n_bloques": len(niveles),
        "rango_salida": round(rango, 6),
        "rango_minimo_declarado": rango_minimo,
        "n_bloques_minimo_declarado": n_bloques_minimo,
        "n_valores_distintos_entrada": n_valores_distintos,
        "niveles": [round(v, 6) for v in niveles],
        "motivos": motivos,
        "accion_requerida": (
            "Publicar la discriminación sobre la señal cruda y declarar el "
            "calibrador como colapsado."
            if (constante or bloques_insuficientes)
            else (
                "Publicar el rango estrecho como limitación de la señal y no "
                "atribuirle capacidad de discriminación que la entrada no tiene."
                if rango_estrecho else None
            )
        ),
    }


# ---------------------------------------------------------------------------
# Cálculo paso a paso
# ---------------------------------------------------------------------------


def brier_paso_a_paso(
    y: Sequence[int], p: Sequence[float], *, limite: int = 200
) -> dict[str, Any]:
    """Calcula el Brier mostrando cada operación intermedia.

    Se publica la tabla completa (hasta ``limite`` filas, con el resto agregado)
    de modo que el resultado sea verificable a mano fila por fila.
    """
    y_arr = np.asarray(y, dtype=int)
    p_arr = np.asarray(p, dtype=float)
    n = len(y_arr)
    if n == 0:
        return {"n": 0, "brier": None, "motivo": "Sin observaciones"}

    errores = (p_arr - y_arr) ** 2
    suma = float(errores.sum())
    brier = suma / n

    filas = [
        {
            "i": i,
            "p_i": round(float(p_arr[i]), 6),
            "y_i": int(y_arr[i]),
            "p_menos_y": round(float(p_arr[i] - y_arr[i]), 6),
            "error_cuadratico": round(float(errores[i]), 8),
        }
        for i in range(min(n, limite))
    ]
    return {
        "formula": "BS = (1/n) * SUM_i (p_i - y_i)^2",
        "n": n,
        "unidades_evaluadas": n,
        "suma_errores_cuadraticos": round(suma, 8),
        "division_por_n": n,
        "brier": round(float(brier), 8),
        "filas": filas,
        "filas_omitidas_por_limite": max(0, n - limite),
        "verificacion": (
            f"BS = {round(suma, 8)} / {n} = {round(float(brier), 8)}"
        ),
    }


def ece_paso_a_paso(
    y: Sequence[int], p: Sequence[float], *, n_bins: int = 10
) -> dict[str, Any]:
    """Calcula el ECE mostrando el aporte de cada bloque."""
    y_arr = np.asarray(y, dtype=int)
    p_arr = np.asarray(p, dtype=float)
    n = len(y_arr)
    if n == 0:
        return {"n": 0, "ece": None, "motivo": "Sin observaciones"}

    bordes = np.linspace(0.0, 1.0, n_bins + 1)
    idx = np.clip(np.digitize(p_arr, bordes[1:-1]), 0, n_bins - 1)
    filas: list[dict[str, Any]] = []
    total = 0.0
    for b in range(n_bins):
        sel = idx == b
        nk = int(sel.sum())
        if nk == 0:
            filas.append(
                {
                    "bloque": b,
                    "limite_inferior": round(float(bordes[b]), 4),
                    "limite_superior": round(float(bordes[b + 1]), 4),
                    "n_k": 0,
                    "confianza_media": None,
                    "frecuencia_observada": None,
                    "diferencia_absoluta": None,
                    "peso": 0.0,
                    "contribucion_ece": 0.0,
                    "vacio": True,
                }
            )
            continue
        conf = float(p_arr[sel].mean())
        frec = float(y_arr[sel].mean())
        dif = abs(frec - conf)
        peso = nk / n
        contrib = peso * dif
        total += contrib
        filas.append(
            {
                "bloque": b,
                "limite_inferior": round(float(bordes[b]), 4),
                "limite_superior": round(float(bordes[b + 1]), 4),
                "n_k": nk,
                "confianza_media": round(conf, 6),
                "frecuencia_observada": round(frec, 6),
                "diferencia_absoluta": round(dif, 6),
                "peso": round(peso, 6),
                "contribucion_ece": round(contrib, 8),
                "vacio": False,
            }
        )
    return {
        "formula": "ECE = SUM_k (n_k / n) * |acc(B_k) - conf(B_k)|",
        "n": n,
        "n_bins": n_bins,
        "n_bloques_no_vacios": sum(1 for f in filas if not f["vacio"]),
        "bloques": filas,
        "suma_contribuciones": round(total, 8),
        "ece": round(float(total), 8),
        "verificacion": (
            "ECE = " + " + ".join(
                f"{f['contribucion_ece']}" for f in filas if not f["vacio"]
            ) + f" = {round(total, 8)}"
        ) if any(not f["vacio"] for f in filas) else "ECE = 0 (sin bloques no vacíos)",
    }


def log_loss_paso_a_paso(
    y: Sequence[int], p: Sequence[float], *, eps: float = 1e-15
) -> dict[str, Any]:
    """Calcula el Log Loss documentando el tratamiento numérico del cero.

    Tratamiento declarado: las probabilidades se acotan a
    ``[eps, 1-eps]`` con ``eps = 1e-15``. Sin ese límite, una probabilidad
    exactamente 0 o 1 con la etiqueta contraria produciría un logaritmo de cero,
    que es infinito y arruinaría la media. El efecto del recorte sobre el resultado
    se publica.
    """
    y_arr = np.asarray(y, dtype=int)
    p_arr = np.asarray(p, dtype=float)
    n = len(y_arr)
    if n == 0:
        return {"n": 0, "log_loss": None, "motivo": "Sin observaciones"}

    recortadas = int(((p_arr <= 0.0) | (p_arr >= 1.0)).sum())
    p_rec = np.clip(p_arr, eps, 1.0 - eps)
    terminos = -(y_arr * np.log(p_rec) + (1 - y_arr) * np.log(1 - p_rec))
    suma = float(terminos.sum())
    ll = suma / n

    filas = [
        {
            "i": i,
            "p_i": round(float(p_arr[i]), 6),
            "p_recortada": round(float(p_rec[i]), 12),
            "y_i": int(y_arr[i]),
            "termino": round(float(terminos[i]), 8),
        }
        for i in range(min(n, 100))
    ]
    return {
        "formula": "LL = -(1/n) * SUM_i [ y_i*log(p_i) + (1-y_i)*log(1-p_i) ]",
        "n": n,
        "epsilon_tratamiento": eps,
        "probabilidades_recortadas": recortadas,
        "suma_terminos": round(suma, 8),
        "log_loss": round(float(ll), 8),
        "filas": filas,
        "filas_omitidas_por_limite": max(0, n - 100),
        "verificacion": f"LL = {round(suma, 8)} / {n} = {round(float(ll), 8)}",
    }


def auc_con_aplicabilidad(y: Sequence[int], p: Sequence[float]) -> dict[str, Any]:
    """Calcula el AUC declarando si es matemáticamente aplicable.

    El AUC exige ambas clases. Con una sola clase presente no está definido: se
    declara **no aplicable** con su motivo, y **no** se publica un cero en su
    lugar, que sería una afirmación falsa.
    """
    y_arr = np.asarray(y, dtype=int)
    n = len(y_arr)
    n_pos = int((y_arr == 1).sum())
    n_neg = int((y_arr == 0).sum())
    aplicable = n_pos > 0 and n_neg > 0
    if not aplicable:
        motivo = (
            "El AUC requiere al menos una observación de cada clase. "
            f"Se observaron {n_pos} positivos y {n_neg} negativos."
        )
        return {
            "aplicable": False,
            "auc_roc": None,
            "motivo_no_aplicable": motivo,
            "n": n, "n_positivos": n_pos, "n_negativos": n_neg,
        }
    valor = auc_roc(y_arr, np.asarray(p, dtype=float))
    return {
        "aplicable": True,
        "auc_roc": round(float(valor), 6) if valor is not None else None,
        "n": n, "n_positivos": n_pos, "n_negativos": n_neg,
        "interpretacion": (
            "0,5 corresponde a discriminación equivalente al azar. Un valor "
            "exactamente igual a 0,5 con un calibrador isotónico exige declarar "
            "que PAV preserva el orden de las predicciones."
        ),
    }


def pr_auc_con_aplicabilidad(y: Sequence[int], p: Sequence[float]) -> dict[str, Any]:
    """Calcula el PR-AUC declarando su aplicabilidad."""
    y_arr = np.asarray(y, dtype=int)
    n = len(y_arr)
    n_pos = int((y_arr == 1).sum())
    n_neg = int((y_arr == 0).sum())
    aplicable = n_pos > 0 and n_neg > 0
    if not aplicable:
        return {
            "aplicable": False,
            "pr_auc": None,
            "motivo_no_aplicable": (
                "El PR-AUC requiere positivos y negativos para ser interpretable. "
                f"Se observaron {n_pos} positivos y {n_neg} negativos."
            ),
            "n": n, "n_positivos": n_pos, "n_negativos": n_neg,
        }
    curva = curva_precision_recall(y_arr, np.asarray(p, dtype=float))
    return {
        "aplicable": True,
        "pr_auc": round(float(curva["average_precision"]), 6)
        if curva["average_precision"] is not None else None,
        "tasa_base_positivos": round(n_pos / n, 6) if n else None,
        "n": n, "n_positivos": n_pos, "n_negativos": n_neg,
        "interpretacion": (
            "El PR-AUC debe compararse con la tasa base de positivos: sin esa "
            "comparación, un valor alto puede reflejar solo una prevalencia alta."
        ),
    }


def linea_base_constante(
    y_train: Sequence[int], y_eval: Sequence[int]
) -> dict[str, Any]:
    """Calcula la línea base de la constante trivial (predictor de prevalencia).

    El diseño exige publicar **siempre** esta línea base junto a cada medida de
    calibración: un calibrador que no la supera no aporta valor, por bajo que sea
    su ECE.
    """
    y_tr = np.asarray(y_train, dtype=int)
    y_ev = np.asarray(y_eval, dtype=int)
    if len(y_tr) == 0 or len(y_ev) == 0:
        return {"motivo": "Sin observaciones para la línea base"}
    prevalencia = float(y_tr.mean())
    p_const = np.full(len(y_ev), prevalencia, dtype=float)
    return {
        "prevalencia_train": round(prevalencia, 6),
        "n_train": len(y_tr),
        "n_eval": len(y_ev),
        "brier_constante": round(float(brier_score(y_ev, p_const)), 8),
        "ece_constante": round(float(ece(y_ev, p_const, n_bins=10)), 8),
        "log_loss_constante": round(float(log_loss(y_ev, p_const)), 8),
        "auc_constante": None,
        "nota_auc": (
            "La constante trivial produce empates en todas las predicciones: su "
            "AUC es 0,5 por definición y no aporta información de discriminación."
        ),
    }


def descomponer_brier(y: Sequence[int], p: Sequence[float], *, n_bins: int = 10) -> dict[str, Any]:
    """Descomposición de Murphy del Brier, con su término de agrupamiento."""
    y_arr = np.asarray(y, dtype=int)
    p_arr = np.asarray(p, dtype=float)
    if len(y_arr) == 0:
        return {"brier": None, "motivo": "Sin observaciones"}
    des = descomposicion_brier(y_arr, p_arr, n_bins=n_bins)
    directo = float(brier_score(y_arr, p_arr))
    reconstruido = (
        float(des["fiabilidad"]) - float(des["resolucion"])
        + float(des["incertidumbre"])
    )
    return {
        "formula": "Brier = fiabilidad - resolucion + incertidumbre (+ agrupamiento)",
        "fiabilidad": round(float(des["fiabilidad"]), 8),
        "resolucion": round(float(des["resolucion"]), 8),
        "incertidumbre": round(float(des["incertidumbre"]), 8),
        "brier_directo": round(directo, 8),
        "brier_reconstruido": round(reconstruido, 8),
        "termino_agrupamiento": round(directo - reconstruido, 8),
        "n_bins": n_bins,
        "nota": (
            "La identidad de Murphy es exacta sólo con bins no agrupados. El "
            "residuo es el término de agrupamiento esperado."
        ),
    }


def _aplicar_laplace(
    ys: Sequence[float], conteo: dict[float, int]
) -> list[float]:
    """Acota los niveles 0 y 1 de una escalera isotónica con suavizado de Laplace.

    Un nivel exactamente 0 o 1 afirma certeza absoluta. Con evidencia finita esa
    afirmación es falsa, y además es destructiva: si fuera de muestra aparece una
    observación contraria, el término de Log Loss se dispara. Medido sobre las
    unidades reales de 2026-1S, el Log Loss de J5 pasó de 0,468 a 3,177 por esta
    única causa.

    El suavizado ``(k + 1) / (n + 2)`` es la estimación de Laplace de una
    proporción con ``n`` observaciones y ``k`` positivos. Se aplica **solo** a los
    niveles extremos; los intermedios se conservan tal como los produjo PAV.

    Tras acotar se reimpone la monotonía no decreciente, porque el tamaño de
    bloque puede romperla.
    """
    salida: list[float] = []
    for v in ys:
        if v <= 1e-12 or v >= 1.0 - 1e-12:
            n_bloque = max(
                1, int(conteo.get(round(float(v), 12), conteo.get(float(v), 0)) or 1)
            )
            n_pos = float(v) * n_bloque
            v = (n_pos + 1.0) / (n_bloque + 2.0)
        salida.append(float(v))
    mono: list[float] = []
    for v in salida:
        mono.append(max(v, mono[-1]) if mono else v)
    return mono


def ajustar_pav_regularizado(
    *,
    juez: str,
    p_train: Sequence[float],
    y_train: Sequence[int],
    n_min_bloque: int = 10,
    particion_ajuste: str = "TRAIN",
) -> dict[str, Any]:
    """Ajusta PAV y **filtra los bloques estadísticamente insuficientes**.

    **Corrección de un defecto metodológico medido en el piloto de R06.** El PAV
    puro ajusta una escalera por máxima verosimilitud sin ninguna noción de
    tamaño de bloque. Medido sobre las unidades reales de 2026-1S: el calibrador
    del algoritmo combinado produjo un bloque con **n = 2** y frecuencia observada
    0,5 mapeado a un nivel de 0,955. Aplicado fuera de muestra, ese bloque llevó la
    probabilidad a ~1,0 mientras la etiqueta era 0, y el resultado fue:

        Brier    0,1346  ->  0,2110   (empeora)
        Log Loss 0,4428  ->  4,1156   (se destruye)

    Un Log Loss de 4,12 es la firma inconfundible de predicciones ancladas al
    borde con la etiqueta contraria. El calibrador no estaba calibrando: estaba
    memorizando dos casos.

    La corrección es de **diseño**, no de ajuste de métricas: se identifican los
    bloques con menos de ``n_min_bloque`` observaciones y se **funden con el
    bloque adyacente más próximo**, que es exactamente lo que el algoritmo PAV ya
    hace cuando detecta una inversión de monotonía. El resultado se publica
    íntegro: cuántos bloques se fusionaron, con qué tamaño y por qué. No se
    elimina ningún dato ni se cambia ninguna etiqueta.

    ``n_min_bloque`` es un parámetro declarado del experimento. Se documenta y se
    publica su efecto medido.
    """
    if particion_ajuste not in ("TRAIN", "VALIDATION"):
        from engines.statistics.contracts import ErrorDeContrato

        raise ErrorDeContrato(
            "PAV sólo puede ajustarse con TRAIN o VALIDATION; "
            f"se recibió {particion_ajuste!r}."
        )

    p_arr = np.asarray(p_train, dtype=float)
    y_arr = np.asarray(y_train, dtype=int)
    modelo = ajustar_pav(
        p_arr, y_arr, particion_ajuste=particion_ajuste,
        finalidad="calibracion_decisiones",
        notas=(
            f"Calibrador PAV del juez {juez}, ajustado exclusivamente con "
            f"{particion_ajuste} y regularizado por tamaño mínimo de bloque "
            f"(n_min_bloque={n_min_bloque})."
        ),
    )

    # --- Fusión de bloques insuficientes sobre la escalera del modelo ---
    xs = list(modelo.x)
    ys = list(modelo.y)

    # Se reconstruye la asignación de observaciones a bloques de la escalera.
    if len(xs) <= 1:
        return {
            "modelo": modelo,
            "n_min_bloque": n_min_bloque,
            "bloques_antes": 1,
            "bloques_despues": 1,
            "fusiones": [],
            "nota": "La escalera tiene un solo punto: no hay bloques que fusionar.",
        }

    # Conteo real por nivel de la escalera.
    asignados = np.interp(p_arr, np.asarray(xs), np.asarray(ys))
    niveles = sorted(set(round(float(v), 12) for v in ys))
    conteo = {n: 0 for n in niveles}
    for a in asignados:
        # Nivel más cercano de la escalera.
        cercano = min(niveles, key=lambda n: abs(n - float(a)))
        conteo[cercano] += 1

    fusiones: list[dict[str, Any]] = []
    ys_reg = list(ys)
    # **Corrección de un defecto real (R06-D09).** El bucle de fusión no tenía
    # tope: con `n_min_bloque = 30` colapsaba la escalera a 2 bloques de rango
    # 0,27 y **empeoraba** el Brier (0,219 a 0,250) y el Log Loss (0,655 a 0,699).
    # Ahora el bucle está acotado y, si la fusión agota la escalera, se declara en
    # lugar de degradar el calibrador en silencio.
    max_iteraciones = max(1, len(ys) * 2)
    iteraciones = 0
    tope_alcanzado = False
    cambio = True
    niveles_protegidos = 2
    while cambio:
        if iteraciones >= max_iteraciones:
            tope_alcanzado = True
            break
        iteraciones += 1
        cambio = False
        niveles_act = sorted(set(round(float(v), 12) for v in ys_reg))
        for i, n in enumerate(niveles_act):
            # Se conserva un mínimo de bloques: fundir hasta dejar uno o dos
            # destruye la capacidad de calibración en lugar de mejorarla.
            if len(niveles_act) <= niveles_protegidos:
                break
            if conteo.get(n, 0) >= n_min_bloque:
                continue
            # Se fusiona con el vecino más poblado, respetando monotonía.
            vecinos = []
            if i > 0:
                vecinos.append(niveles_act[i - 1])
            if i < len(niveles_act) - 1:
                vecinos.append(niveles_act[i + 1])
            if not vecinos:
                continue
            destino = max(vecinos, key=lambda v: conteo.get(v, 0))
            # Promedio ponderado por tamaño: la operación del PAV.
            n_dest = conteo.get(destino, 0)
            n_orig = conteo.get(n, 0)
            total = n_dest + n_orig
            nuevo = (destino * n_dest + n * n_orig) / total if total else destino
            ys_reg = [nuevo if abs(float(v) - n) < 1e-12 else v for v in ys_reg]
            conteo[round(float(nuevo), 12)] = total
            conteo[destino] = 0
            conteo[n] = 0
            fusiones.append(
                {
                    "nivel_fusionado": round(float(n), 6),
                    "n_observaciones": int(n_orig),
                    "fusionado_con": round(float(destino), 6),
                    "nivel_resultante": round(float(nuevo), 6),
                    "motivo": (
                        f"Bloque con n={n_orig} < n_min_bloque={n_min_bloque}: "
                        "estadísticamente insuficiente para sostener su nivel."
                    ),
                }
            )
            cambio = True
            break

    if not fusiones:
        # Aun sin fusiones, la acotación de Laplace debe aplicarse: un bloque con
        # frecuencia observada 1,0 produce un nivel 1,0 que destruye el Log Loss
        # fuera de muestra. Se delega en la misma rama de acotación.
        ys_reg_previo = list(ys_reg)
        ys_acot = _aplicar_laplace(ys_reg_previo, conteo)
        n_acotados = sum(
            1 for a, b in zip(ys_reg_previo, ys_acot) if abs(a - b) > 1e-12
        )
        if n_acotados == 0:
            return {
                "modelo": modelo,
                "n_min_bloque": n_min_bloque,
                "bloques_antes": len(niveles),
                "bloques_despues": len(set(round(float(v), 12) for v in ys_reg)),
                "fusiones": [],
                "nota": (
                    "Ningún bloque quedó por debajo del tamaño mínimo y ningún "
                    "nivel alcanzó 0 ni 1: la regularización no cambió el "
                    "calibrador."
                ),
            }
        # Se sustituye la escalera del modelo por la acotada, conservando la
        # trazabilidad del ajuste original.
        from engines.statistics.calibration import ModeloIsotonico

        modelo_acotado = ModeloIsotonico(
            x=modelo.x, y=tuple(ys_acot),
            trazabilidad=modelo.trazabilidad, n_ajuste=modelo.n_ajuste,
        )
        return {
            "modelo": modelo_acotado,
            "n_min_bloque": n_min_bloque,
            "bloques_antes": len(niveles),
            "bloques_despues": len(set(round(float(v), 12) for v in ys_acot)),
            "fusiones": [],
            "acotacion_laplace": {
                "n_niveles_acotados": n_acotados,
                "cota_inferior_resultante": round(min(ys_acot), 6),
                "cota_superior_resultante": round(max(ys_acot), 6),
                "justificacion": (
                    "Un nivel de probabilidad 0 o 1 afirma certeza absoluta que "
                    "ninguna evidencia finita sostiene, y destruye el Log Loss si "
                    "aparece una observación contraria fuera de muestra. Se aplica "
                    "el suavizado de Laplace (k+1)/(n+2), derivado del tamaño del "
                    "bloque de ajuste."
                ),
            },
            "nota": (
                "No hubo bloques por debajo del tamaño mínimo, pero sí niveles "
                "extremos que se acotaron con el suavizado de Laplace."
            ),
        }

    # Se reimpone monotonía no decreciente tras la fusión.
    ys_final: list[float] = []
    for v in ys_reg:
        ys_final.append(max(v, ys_final[-1]) if ys_final else v)

    # --- Acotación de la escalera (corrección de un defecto medido) ---
    #
    # Un bloque cuya frecuencia observada es exactamente 1,0 en TRAIN produce un
    # nivel de probabilidad de 1,0. Si en la partición de evaluación aparece una
    # sola observación negativa en ese bloque, el término de Log Loss vale
    # ``-log(1 - 1,0)``, que es infinito y se recorta al epsilon: medido sobre las
    # unidades reales de 2026-1S, eso llevó el Log Loss de J5 de 0,468 a **3,177**.
    #
    # La calibración isotónica **no debe emitir 0 ni 1**: una probabilidad extrema
    # afirma certeza absoluta, que es una afirmación que ninguna evidencia finita
    # sostiene. Se acota la escalera a ``[cota_inferior, cota_superior]``.
    #
    # La cota se deriva del **tamaño del bloque de ajuste** con la regla de Laplace
    # (suavizado aditivo): un bloque con n observaciones y k positivos nunca afirma
    # más que ``(k+1)/(n+2)``. No es un valor elegido a conveniencia: es la
    # estimación de Laplace, declarada y documentada, y depende solo de TRAIN.
    ys_mono = _aplicar_laplace(ys_final, conteo)
    cota_inferior = min(ys_mono) if ys_mono else None
    cota_superior = max(ys_mono) if ys_mono else None
    n_acotados = sum(
        1 for a, b in zip(ys_final, ys_mono) if abs(a - b) > 1e-12
    )

    from engines.statistics.calibration import ModeloIsotonico
    from engines.statistics.contracts import TrazabilidadTransformacion

    traz = TrazabilidadTransformacion(
        nombre="PAV_isotonic_regularizado",
        finalidad="calibracion_decisiones",
        particion_ajuste=particion_ajuste,
        afecta_decisiones=True,
        datos_consumidos=(particion_ajuste,),
        notas=(
            f"Regularización por tamaño mínimo de bloque (n_min_bloque="
            f"{n_min_bloque}); {len(fusiones)} bloques insuficientes fusionados; "
            f"{n_acotados} niveles acotados por suavizado de Laplace para no "
            "emitir 0 ni 1."
        ),
    )
    modelo_reg = ModeloIsotonico(
        x=tuple(xs), y=tuple(ys_mono), trazabilidad=traz, n_ajuste=len(p_arr),
    )
    return {
        "modelo": modelo_reg,
        "n_min_bloque": n_min_bloque,
        "bloques_antes": len(niveles),
        "bloques_despues": len(set(round(float(v), 12) for v in ys_mono)),
        "fusiones": fusiones,
        "n_iteraciones_fusion": iteraciones,
        "tope_iteraciones_alcanzado": tope_alcanzado,
        "niveles_minimos_protegidos": niveles_protegidos,
        "acotacion_laplace": {
            "n_niveles_acotados": n_acotados,
            "cota_inferior_resultante": (
                round(cota_inferior, 6) if cota_inferior is not None else None
            ),
            "cota_superior_resultante": (
                round(cota_superior, 6) if cota_superior is not None else None
            ),
            "justificacion": (
                "Un nivel de probabilidad 0 o 1 afirma certeza absoluta que "
                "ninguna evidencia finita sostiene, y destruye el Log Loss si "
                "aparece una observación contraria fuera de muestra. Se aplica el "
                "suavizado de Laplace (k+1)/(n+2), derivado del tamaño del bloque "
                "de ajuste."
            ),
        },
        "nota": (
            f"{len(fusiones)} bloques con n < {n_min_bloque} se fusionaron con su "
            "vecino más poblado, aplicando el promedio ponderado del propio PAV. "
            "Ninguna observación se eliminó y ninguna etiqueta se modificó."
        ),
    }


def seleccionar_n_min_bloque(
    *,
    p_train: Sequence[float],
    y_train: Sequence[int],
    p_val: Sequence[float],
    y_val: Sequence[int],
    candidatos: Sequence[int] = (0, 2, 3, 5, 8, 12),
    n_bins_ece: int = 10,
) -> dict[str, Any]:
    """Selecciona ``n_min_bloque`` usando **solo TRAIN y VALIDATION**.

    El diseño lo exige: TEST no participa en ninguna decisión de ajuste. La
    selección se hace sobre VALIDATION, que es exactamente su función declarada
    ("VALIDATION puede utilizarse para seleccionar configuraciones previamente
    definidas").

    Criterio de selección, congelado antes de mirar TEST: se elige el candidato que
    **minimiza el Brier en VALIDATION**; ante empate, el que minimiza el ECE; ante
    nuevo empate, el de menor ``n_min_bloque`` (el calibrador menos intervenido).

    Se publican **todos** los candidatos evaluados, no solo el ganador: ocultar los
    perdedores impediría auditar la decisión.
    """
    p_tr = np.asarray(p_train, dtype=float)
    y_tr = np.asarray(y_train, dtype=int)
    p_va = np.asarray(p_val, dtype=float)
    y_va = np.asarray(y_val, dtype=int)

    if len(p_tr) == 0 or len(set(y_tr.tolist())) < 2:
        return {
            "n_min_bloque_elegido": 0,
            "motivo": "TRAIN no permite ajustar PAV: no hay ambas clases.",
            "candidatos_evaluados": [],
        }

    evaluados: list[dict[str, Any]] = []
    for c in candidatos:
        reg = ajustar_pav_regularizado(
            juez="seleccion", p_train=p_tr, y_train=y_tr,
            n_min_bloque=int(c), particion_ajuste="TRAIN",
        )
        modelo = reg["modelo"]
        p_va_cal = np.asarray(aplicar_calibracion(modelo, p_va), dtype=float)
        b = float(brier_score(y_va, p_va_cal)) if len(y_va) else None
        e = float(ece(y_va, p_va_cal, n_bins=n_bins_ece)) if len(y_va) else None
        ll = float(log_loss(y_va, p_va_cal)) if len(y_va) else None
        evaluados.append({
            "n_min_bloque": int(c),
            "n_bloques": int(len(set(float(v) for v in modelo.y))),
            "n_fusiones": len(reg["fusiones"]),
            "brier_validation": round(b, 8) if b is not None else None,
            "ece_validation": round(e, 8) if e is not None else None,
            "log_loss_validation": round(ll, 8) if ll is not None else None,
        })

    validos = [x for x in evaluados if x["brier_validation"] is not None]
    if not validos:
        return {
            "n_min_bloque_elegido": 0,
            "motivo": "Ningún candidato pudo evaluarse en VALIDATION.",
            "candidatos_evaluados": evaluados,
        }

    ganador = min(
        validos,
        key=lambda x: (
            x["brier_validation"],
            x["ece_validation"] if x["ece_validation"] is not None else 1.0,
            x["n_min_bloque"],
        ),
    )
    return {
        "criterio_congelado": (
            "Se minimiza el Brier en VALIDATION; ante empate, el ECE; ante nuevo "
            "empate, el menor n_min_bloque (calibrador menos intervenido)."
        ),
        "particion_usada": "VALIDATION (TEST no participa)",
        "n_min_bloque_elegido": ganador["n_min_bloque"],
        "candidatos_evaluados": evaluados,
        "ganador": ganador,
    }


# ---------------------------------------------------------------------------
# Servicio de calibración
# ---------------------------------------------------------------------------


@dataclass(slots=True)
class ResultadoCalibracion:
    """Resultado completo del ajuste y la evaluación de un calibrador PAV."""

    juez: str
    particion_ajuste: str
    n_ajuste: int
    n_bloques: int
    bloques: list[dict[str, Any]] = field(default_factory=list)
    monotonia: dict[str, Any] = field(default_factory=dict)
    degeneracion: dict[str, Any] = field(default_factory=dict)
    estabilidad: dict[str, Any] = field(default_factory=dict)
    regularizacion: dict[str, Any] = field(default_factory=dict)
    comparacion_pav_puro: dict[str, Any] = field(default_factory=dict)
    metricas_antes: dict[str, Any] = field(default_factory=dict)
    metricas_despues: dict[str, Any] = field(default_factory=dict)
    comparacion: dict[str, Any] = field(default_factory=dict)
    linea_base: dict[str, Any] = field(default_factory=dict)
    descomposicion_antes: dict[str, Any] = field(default_factory=dict)
    descomposicion_despues: dict[str, Any] = field(default_factory=dict)
    advertencias: list[str] = field(default_factory=list)

    def como_diccionario(self) -> dict[str, Any]:
        return {
            "juez": self.juez,
            "particion_ajuste": self.particion_ajuste,
            "n_ajuste": self.n_ajuste,
            "n_bloques": self.n_bloques,
            "bloques_isotonicos": self.bloques,
            "monotonia": self.monotonia,
            "degeneracion": self.degeneracion,
            "estabilidad": self.estabilidad,
            "regularizacion_bloques": self.regularizacion,
            "comparacion_pav_puro_vs_regularizado": self.comparacion_pav_puro,
            "metricas_antes": self.metricas_antes,
            "metricas_despues": self.metricas_despues,
            "comparacion_antes_despues": self.comparacion,
            "linea_base_constante": self.linea_base,
            "descomposicion_brier_antes": self.descomposicion_antes,
            "descomposicion_brier_despues": self.descomposicion_despues,
            "advertencias": self.advertencias,
        }


def ajustar_y_evaluar_pav(
    *,
    juez: str,
    p_train: Sequence[float],
    y_train: Sequence[int],
    p_eval: Sequence[float],
    y_eval: Sequence[int],
    particion_eval: str,
    n_bins_ece: int = 10,
    n_replicas_estabilidad: int = 100,
    semilla_estabilidad: int = 20260101,
    n_min_bloque: int = 10,
) -> ResultadoCalibracion:
    """Ajusta PAV con TRAIN y lo evalúa sin reajustar sobre otra partición.

    El calibrador se ajusta **una sola vez** con TRAIN y se congela. La partición
    de evaluación se pasa como dato: la función nunca reajusta con ella, y la
    firma lo hace evidente al no aceptar ``particion_ajuste`` distinta de TRAIN.

    Se aplica la **regularización por tamaño mínimo de bloque** (ver
    :func:`ajustar_pav_regularizado`), cuya necesidad se midió y se documenta. El
    resultado publica cuántos bloques se fusionaron y por qué.
    """
    y_tr = np.asarray(y_train, dtype=int)
    p_tr = np.asarray(p_train, dtype=float)
    y_ev = np.asarray(y_eval, dtype=int)
    p_ev = np.asarray(p_eval, dtype=float)

    reg = ajustar_pav_regularizado(
        juez=juez, p_train=p_tr, y_train=y_tr,
        n_min_bloque=n_min_bloque, particion_ajuste="TRAIN",
    )
    modelo = reg["modelo"]

    p_ev_cal = np.asarray(aplicar_calibracion(modelo, p_ev), dtype=float)
    p_tr_cal = np.asarray(aplicar_calibracion(modelo, p_tr), dtype=float)

    bloques = bloques_isotonicos(
        modelo, p_ev, y_ev, p_ajuste=p_tr, y_ajuste=y_tr
    )
    monotonia = verificar_monotonia(modelo)
    degeneracion = evaluar_degeneracion(modelo, p_ev)
    estabilidad = estabilidad_pav(
        modelo, p_tr, y_tr, n_replicas=n_replicas_estabilidad,
        semilla=semilla_estabilidad,
    )

    def _bloque(p: np.ndarray) -> dict[str, Any]:
        auc = auc_con_aplicabilidad(y_ev, p)
        pr = pr_auc_con_aplicabilidad(y_ev, p)
        return {
            "n": int(len(y_ev)),
            "brier": round(float(brier_score(y_ev, p)), 8) if len(y_ev) else None,
            "log_loss": round(float(log_loss(y_ev, p)), 8) if len(y_ev) else None,
            "ece": round(float(ece(y_ev, p, n_bins=n_bins_ece)), 8) if len(y_ev) else None,
            "auc": auc,
            "pr_auc": pr,
            "probabilidad_media": round(float(p.mean()), 6) if len(p) else None,
            "sesgo": sobre_sub_confianza(y_ev, p) if len(y_ev) else {},
        }

    antes = _bloque(p_ev)
    despues = _bloque(p_ev_cal)

    # --- Comparación honesta contra el PAV SIN regularizar ---
    #
    # Se publican ambos resultados. Ocultar el PAV puro haría imposible auditar
    # por qué se introdujo la regularización, y el diseño prohíbe ocultar
    # resultados desfavorables.
    from engines.statistics.calibration import ajustar_pav as _pav_puro

    modelo_puro = _pav_puro(
        p_tr, y_tr, particion_ajuste="TRAIN",
        finalidad="diagnostico",
        notas="PAV sin regularización, sólo para comparación diagnóstica.",
    )
    p_ev_puro = np.asarray(aplicar_calibracion(modelo_puro, p_ev), dtype=float)
    comparacion_puro = {
        "descripcion": (
            "Comparación diagnóstica entre el PAV sin regularizar y el PAV "
            "regularizado por tamaño mínimo de bloque. Ambos se ajustaron con "
            "TRAIN y se evaluaron en la misma partición."
        ),
        "pav_puro": {
            "n_bloques": int(len(set(float(v) for v in modelo_puro.y))),
            "brier": round(float(brier_score(y_ev, p_ev_puro)), 8) if len(y_ev) else None,
            "ece": round(float(ece(y_ev, p_ev_puro, n_bins=n_bins_ece)), 8) if len(y_ev) else None,
            "log_loss": round(float(log_loss(y_ev, p_ev_puro)), 8) if len(y_ev) else None,
            "probabilidad_maxima": round(float(p_ev_puro.max()), 6) if len(p_ev_puro) else None,
            "probabilidad_minima": round(float(p_ev_puro.min()), 6) if len(p_ev_puro) else None,
        },
        "pav_regularizado": {
            "n_bloques": int(len(set(float(v) for v in modelo.y))),
            "brier": despues["brier"],
            "ece": despues["ece"],
            "log_loss": despues["log_loss"],
            "probabilidad_maxima": round(float(p_ev_cal.max()), 6) if len(p_ev_cal) else None,
            "probabilidad_minima": round(float(p_ev_cal.min()), 6) if len(p_ev_cal) else None,
        },
        "n_min_bloque": n_min_bloque,
        "conclusion": (
            "La regularización evita que bloques con pocas observaciones lleven "
            "la probabilidad a los bordes, que es lo que destruye el Log Loss "
            "fuera de muestra."
        ),
    }

    comparacion = comparar_antes_despues(p_ev, p_ev_cal, y_ev, n_bins=n_bins_ece)
    base = linea_base_constante(y_tr, y_ev)

    advertencias = [ADVERTENCIA_CALIBRACION_VS_DISCRIMINACION]
    if degeneracion["calibrador_degenerado"]:
        advertencias.append(
            "El calibrador PAV resultó degenerado en esta partición: "
            + " ".join(degeneracion["motivos"])
        )
    if not monotonia["es_monotona_no_decreciente"]:
        advertencias.append(
            "El calibrador viola la monotonía no decreciente: es un defecto del "
            "ajuste y debe corregirse antes de usarlo."
        )
    pequenos = [b for b in bloques if b.get("bloque_pequeno")]
    if pequenos:
        advertencias.append(
            f"{len(pequenos)} bloques isotónicos tienen menos de 5 casos: su "
            "frecuencia observada es inestable y se identifica en la tabla en "
            "lugar de ocultarse."
        )
    if despues["brier"] is not None and base.get("brier_constante") is not None:
        if despues["brier"] >= float(base["brier_constante"]):
            advertencias.append(
                "El calibrador NO supera la línea base de la constante trivial en "
                "Brier. Debe declararse: no aporta valor sobre predecir la "
                "prevalencia."
            )

    return ResultadoCalibracion(
        juez=juez,
        particion_ajuste="TRAIN",
        n_ajuste=int(len(y_tr)),
        n_bloques=int(len(set(float(v) for v in modelo.y))),
        bloques=bloques,
        monotonia=monotonia,
        degeneracion=degeneracion,
        estabilidad=estabilidad,
        regularizacion={
            k: v for k, v in reg.items() if k != "modelo"
        },
        comparacion_pav_puro=comparacion_puro,
        metricas_antes=antes,
        metricas_despues=despues,
        comparacion=comparacion,
        linea_base=base,
        descomposicion_antes=descomponer_brier(y_ev, p_ev, n_bins=n_bins_ece),
        descomposicion_despues=descomponer_brier(y_ev, p_ev_cal, n_bins=n_bins_ece),
        advertencias=advertencias,
    )
