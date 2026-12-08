"""Puertas anti-regresión heredadas de la auditoría adversarial de R04.

Cada puerta convierte una lección crítica —un defecto que la auditoría dejó
``ABIERTO``— en una comprobación que **falla** si el defecto reaparece. Una
lección documentada en un informe no impide la reincidencia; una puerta que
falla, sí (decisión D-R05-09).

Las cuatro puertas, con el hallazgo que cada una previene:

============================  ==========================  ==================================
Puerta                        Defecto                     Comportamiento si se viola
============================  ==========================  ==================================
``linea_base_constante``      ``ADV-RT01-02``, ``-13``    Exige el error de calibración de la
                                                          constante trivial junto a todo error
                                                          de calibración publicado, y declara
                                                          si el calibrador la supera.
``calibrador_degenerado``     ``ADV-RT01-03``             Declara ``NO_CALIBRABLE`` y exige
                                                          publicar la discriminación de la
                                                          señal CRUDA.
``coherencia_oraculo_tipada`` ``ADV-RT01-04``             Compara el valor NATIVO, no el
                                                          serializado.
``sin_pruebas_vacuas``        ``ADV-RT01-06``             Detecta por AST las pruebas que no
                                                          pueden fallar y rechaza la batería.
============================  ==========================  ==================================

**No se reimplementa el motor estadístico ni el CORP.** Las métricas se importan
de ``engines.statistics.metrics``; el ajuste isotónico, de
``engines.statistics.calibration`` (decisión D-R05-08). Estas puertas sólo
añaden la vara que faltaba.

Cada puerta devuelve un diccionario con ``veredicto`` (``PASA`` / ``NO_CUMPLE``
/ ``NO_EVALUABLE``) y ``motivo``. ``NO_EVALUABLE`` es un veredicto de pleno
derecho, distinto de ``PASA``: una puerta que no pudo evaluarse no acredita
nada, y presentarla como superada sería el defecto que la propia puerta combate.
"""

from __future__ import annotations

import ast
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Mapping, Sequence

import numpy as np

from ..statistics.calibration import ModeloIsotonico
from ..statistics.metrics import auc_roc, brier_score, ece

__all__ = [
    "CODIGOS_HALLAZGOS",
    "Puerta",
    "puerta_calibrador_degenerado",
    "puerta_coherencia_oraculo_tipada",
    "puerta_linea_base_constante",
    "puerta_sin_pruebas_vacuas",
    "verificar_cuatro_puertas",
]

#: Hallazgos de la auditoría de R04 que estas puertas previenen.
CODIGOS_HALLAZGOS: Mapping[str, str] = {
    "linea_base_constante": "ADV-RT01-02, ADV-RT01-13",
    "calibrador_degenerado": "ADV-RT01-03",
    "coherencia_oraculo_tipada": "ADV-RT01-04",
    "sin_pruebas_vacuas": "ADV-RT01-06",
}

VEREDICTOS: tuple[str, ...] = ("PASA", "NO_CUMPLE", "NO_EVALUABLE")


@dataclass(frozen=True, slots=True)
class Puerta:
    """Resultado de una puerta anti-regresión."""

    nombre: str
    veredicto: str
    motivo: str
    hallazgos_previene: str
    detalle: Mapping[str, Any] = field(default_factory=dict)
    condiciones_de_levantamiento: str = ""

    def __post_init__(self) -> None:
        if self.veredicto not in VEREDICTOS:
            raise ValueError(
                f"Veredicto de puerta desconocido: {self.veredicto!r}. "
                f"Válidos: {VEREDICTOS}."
            )

    @property
    def pasa(self) -> bool:
        """``True`` sólo si la puerta se evaluó y se superó."""
        return self.veredicto == "PASA"

    @property
    def falla(self) -> bool:
        """``True`` si la puerta detectó el defecto."""
        return self.veredicto == "NO_CUMPLE"

    def como_diccionario(self) -> dict[str, Any]:
        return {
            "puerta": self.nombre,
            "veredicto": self.veredicto,
            "pasa": self.pasa,
            "falla": self.falla,
            "motivo": self.motivo,
            "hallazgos_previene": self.hallazgos_previene,
            "detalle": dict(self.detalle),
            "condiciones_de_levantamiento": self.condiciones_de_levantamiento,
        }


# ===========================================================================
# Puerta 1 — línea base de la constante trivial
# ===========================================================================
#
# Defecto ADV-RT01-02 / -13. El titular «ECE TEST 0,4097 -> 0,0175» se presentó
# como prueba de que la calibración generaliza. Un calibrador CONSTANTE que
# predice la prevalencia de TRAIN para todo TEST alcanzaba un ECE de 0,008190:
# MENOS DE LA MITAD que el PAV. Con prevalencia alta, predecir cerca de la media
# acierta mucho sin discriminar nada, y el ECE premia la granularidad de la
# escalera en lugar de su calibración.
#
# La puerta exige, junto a TODO error de calibración publicado, el de la
# constante trivial, y declara explícitamente si el calibrador lo supera.


def ece_constante_trivial(y: Sequence[int], prevalencia: float | None = None) -> float:
    """ECE del calibrador constante que predice la prevalencia.

    Es la línea base obligatoria. Por omisión usa la prevalencia **observada en
    las etiquetas recibidas**, que es exactamente lo que hace un calibrador
    constante ajustado sobre esa partición.

    Se calcula con la métrica del motor existente (``ece``), no con una copia:
    comparar contra una línea base medida con otra fórmula sería comparar peras
    con manzanas.
    """
    y_arr = np.asarray(y, dtype=int)
    if len(y_arr) == 0:
        raise ValueError("No se puede calcular el ECE trivial sin observaciones")
    p = float(np.mean(y_arr)) if prevalencia is None else float(prevalencia)
    return float(ece(y_arr, np.full(len(y_arr), p)))


def puerta_linea_base_constante(
    *,
    y: Sequence[int],
    p_calibrada: Sequence[float],
    ece_publicado: float | None,
    ece_linea_base: float | None = None,
    brier_linea_base: float | None = None,
    brier_calibrado: float | None = None,
    declaracion_superacion: str | None = None,
) -> Puerta:
    """Exige la línea base de la constante trivial junto a todo ECE publicado.

    Parámetros
    ----------
    ece_publicado:
        El error de calibración que se pretende publicar. ``None`` significa que
        no se publicó ninguno y la puerta no tiene nada que vigilar.
    ece_linea_base:
        ECE de la constante trivial. Si no llega, se **calcula** desde ``y``.
    declaracion_superacion:
        Declaración explícita de si el calibrador supera la base. Si no llega,
        la puerta la **deduce** del cálculo, pero deja constancia de que la
        declaración no venía en el artefacto.

    Falla cuando el ECE publicado no viene acompañado de la línea base, y
    también cuando la declaración de superación contradice el cálculo: un
    artefacto que afirma superar la base cuando no la supera es peor que uno que
    no la menciona.
    """
    if ece_publicado is None:
        return Puerta(
            nombre="linea_base_constante",
            veredicto="NO_EVALUABLE",
            motivo=(
                "No se publicó ningún error de calibración, de modo que no hay "
                "nada que contrastar contra la línea base. La puerta no acredita "
                "nada en este caso."
            ),
            hallazgos_previene=CODIGOS_HALLAZGOS["linea_base_constante"],
            detalle={"ece_publicado": None},
            condiciones_de_levantamiento=(
                "Publicar al menos un ECE junto con su línea base."
            ),
        )

    if ece_linea_base is None:
        ece_linea_base = ece_constante_trivial(y)

    supera = ece_publicado < ece_linea_base
    declaracion_deducida = (
        "El calibrador SÍ supera en ECE a la constante trivial."
        if supera
        else (
            "El calibrador NO supera en ECE a la constante trivial: su error de "
            "calibración es mayor o igual. Bajo esta vara el ECE bajo NO "
            "acredita calibración; la comparación debe hacerse por Brier y "
            "declararse como tal."
        )
    )

    detalle: dict[str, Any] = {
        "ece_publicado": ece_publicado,
        "ece_linea_base_constante": ece_linea_base,
        "supera_la_base": supera,
        "declaracion_deducida": declaracion_deducida,
        "prevalencia": float(np.mean(np.asarray(y, dtype=int))) if len(y) else None,
        "n": len(y),
    }

    if brier_linea_base is not None and brier_calibrado is not None:
        bss = 1.0 - (brier_calibrado / brier_linea_base) if brier_linea_base else None
        detalle["brier_linea_base"] = brier_linea_base
        detalle["brier_calibrado"] = brier_calibrado
        detalle["brier_skill_score"] = bss
        detalle["declaracion_brier"] = (
            "El Brier Skill Score frente a la constante trivial es "
            f"{bss:.6f}. "
            + (
                "El calibrador mejora sobre la base en Brier."
                if bss is not None and bss > 0
                else "El calibrador NO mejora sobre la base en Brier."
            )
        )

    if declaracion_superacion is not None:
        detalle["declaracion_aportada"] = declaracion_superacion
        afirma_superar = "si" in declaracion_superacion.casefold()[:40]
        if afirma_superar and not supera:
            return Puerta(
                nombre="linea_base_constante",
                veredicto="NO_CUMPLE",
                motivo=(
                    "El artefacto declara superar la constante trivial, pero el "
                    f"cálculo lo refuta: ECE publicado {ece_publicado:.6f} "
                    f"frente a línea base {ece_linea_base:.6f}. Una declaración "
                    "que el propio dato contradice es peor que su omisión "
                    f"({CODIGOS_HALLAZGOS['linea_base_constante']})."
                ),
                hallazgos_previene=CODIGOS_HALLAZGOS["linea_base_constante"],
                detalle=detalle,
            )

    if declaracion_superacion is None:
        return Puerta(
            nombre="linea_base_constante",
            veredicto="NO_CUMPLE",
            motivo=(
                "El error de calibración se publica sin la declaración "
                "explícita de si el calibrador supera la constante trivial. La "
                "línea base se calculó aquí, pero el artefacto publicado debe "
                "declararlo: "
                f"{CODIGOS_HALLAZGOS['linea_base_constante']}."
            ),
            hallazgos_previene=CODIGOS_HALLAZGOS["linea_base_constante"],
            detalle=detalle,
        )

    return Puerta(
        nombre="linea_base_constante",
        veredicto="PASA",
        motivo=(
            f"El ECE publicado ({ece_publicado:.6f}) viene acompañado de la "
            f"línea base de la constante trivial ({ece_linea_base:.6f}) y de la "
            f"declaración explícita de superación. {declaracion_deducida}"
        ),
        hallazgos_previene=CODIGOS_HALLAZGOS["linea_base_constante"],
        detalle=detalle,
    )


# ===========================================================================
# Puerta 2 — calibrador degenerado
# ===========================================================================
#
# Defecto ADV-RT01-03. El informe declaró AUC=0,5000 exacto en 4 particiones y 3
# roles y lo interpretó como «discriminación nula... resultado negativo
# genuino». Los 0,5000 no medían la señal: medían el colapso del calibrador PAV
# a una CONSTANTE. ``auc_roc`` devuelve 0,5 cuando todas las predicciones
# empatan. La señal cruda daba 0,364716.
#
# La puerta detecta el colapso, declara NO_CALIBRABLE y exige publicar la
# discriminación de la señal CRUDA.


def _valores_distintos(valores: Sequence[float], tolerancia: float = 1e-12) -> int:
    """Número de valores distintos de una señal, con tolerancia numérica."""
    arr = np.asarray(valores, dtype=float)
    if len(arr) == 0:
        return 0
    ordenados = np.sort(arr)
    return int(1 + np.sum(np.abs(np.diff(ordenados)) > tolerancia))


def puerta_calibrador_degenerado(
    *,
    y_calibracion: Sequence[int],
    p_crudo_calibracion: Sequence[float],
    p_calibrado_evaluacion: Sequence[float],
    y_evaluacion: Sequence[int],
    p_crudo_evaluacion: Sequence[float],
    bloques_isotonicos: int | None = None,
    auc_calibrado: float | None = None,
) -> Puerta:
    """Detecta el colapso del calibrador y exige el AUC de la señal cruda.

    Criterios de degeneración, cualquiera de los cuales la activa:

    * el calibrador ajustado produce **un solo bloque** isotónico, o
    * la probabilidad calibrada toma **un único valor** en la evaluación, o
    * el AUC calibrado es exactamente 0,5 (empate total) mientras el AUC crudo
      no lo es.

    Cuando detecta degeneración, el veredicto es ``NO_CUMPLE`` y el detalle trae
    el AUC **crudo**, que es el número que debe publicarse. El AUC calibrado de
    0,5 **no** se publica como resultado científico: no mide la señal.
    """
    n_bloques = bloques_isotonicos
    if n_bloques is None:
        n_bloques = _valores_distintos(p_calibrado_evaluacion)

    valores_calibrados = _valores_distintos(p_calibrado_evaluacion)
    auc_crudo = auc_roc(np.asarray(y_evaluacion, dtype=int), np.asarray(p_crudo_evaluacion, dtype=float))
    if auc_calibrado is None:
        auc_calibrado = auc_roc(
            np.asarray(y_evaluacion, dtype=int),
            np.asarray(p_calibrado_evaluacion, dtype=float),
        )
    auc_crudo_calibracion = auc_roc(
        np.asarray(y_calibracion, dtype=int),
        np.asarray(p_crudo_calibracion, dtype=float),
    )

    colapso = valores_calibrados <= 1
    auc_empatado = auc_calibrado is not None and abs(auc_calibrado - 0.5) < 1e-12
    discriminacion_perdida = auc_empatado and auc_crudo is not None and abs(auc_crudo - 0.5) >= 1e-12

    detalle: dict[str, Any] = {
        "valores_calibrados_distintos": valores_calibrados,
        "bloques_isotonicos": n_bloques,
        "auc_calibrado": auc_calibrado,
        "auc_senal_cruda": auc_crudo,
        "auc_senal_cruda_en_calibracion": auc_crudo_calibracion,
        "valor_calibrado_unico": (
            float(np.asarray(p_calibrado_evaluacion, dtype=float)[0])
            if colapso and len(p_calibrado_evaluacion)
            else None
        ),
        "n_evaluacion": len(p_calibrado_evaluacion),
        "prevalencia_evaluacion": (
            float(np.mean(np.asarray(y_evaluacion, dtype=int)))
            if len(y_evaluacion)
            else None
        ),
    }

    if colapso or discriminacion_perdida:
        motivo = (
            "El calibrador COLAPSA a una constante: produce "
            f"{valores_calibrados} valor(es) distinto(s) sobre "
            f"{len(p_calibrado_evaluacion)} observaciones. Se declara "
            "NO_CALIBRABLE. El AUC calibrado "
            f"({auc_calibrado if auc_calibrado is None else round(auc_calibrado, 6)}) "
            "NO mide la señal: mide el empate total del calibrador colapsado. "
            "Debe publicarse el AUC de la señal CRUDA "
            f"({auc_crudo if auc_crudo is None else round(auc_crudo, 6)}), que es "
            "el número informativo. Publicar 0,5000 como resultado científico "
            f"es el defecto {CODIGOS_HALLAZGOS['calibrador_degenerado']}."
        )
        return Puerta(
            nombre="calibrador_degenerado",
            veredicto="NO_CUMPLE",
            motivo=motivo,
            hallazgos_previene=CODIGOS_HALLAZGOS["calibrador_degenerado"],
            detalle={**detalle, "estado_calibrador": "NO_CALIBRABLE",
                     "auc_a_publicar": "senal_cruda"},
            condiciones_de_levantamiento=(
                "Declarar calibrador_degenerado=true y NO_CALIBRABLE junto al "
                "AUC, y publicar el AUC de la señal cruda como resultado "
                "principal."
            ),
        )

    return Puerta(
        nombre="calibrador_degenerado",
        veredicto="PASA",
        motivo=(
            f"El calibrador produce {valores_calibrados} valores distintos "
            f"sobre {len(p_calibrado_evaluacion)} observaciones y su AUC "
            f"({auc_calibrado if auc_calibrado is None else round(auc_calibrado, 6)}) "
            "no es un empate degenerado. El calibrador es CALIBRABLE."
        ),
        hallazgos_previene=CODIGOS_HALLAZGOS["calibrador_degenerado"],
        detalle={**detalle, "estado_calibrador": "CALIBRABLE",
                 "auc_a_publicar": "calibrada"},
    )


def bloques_de_calibrador(modelo: ModeloIsotonico) -> int:
    """Número de bloques del calibrador isotónico ya ajustado.

    Reutiliza el modelo del motor existente; no reajusta nada.
    """
    return len(modelo.x)


# ===========================================================================
# Puerta 3 — coherencia tipada del oráculo
# ===========================================================================
#
# Defecto ADV-RT01-04. La regla declarada de novedad_residual era True si
# «corregible in (False, 'parcial', 'reincide', None)». Pero «corregible» se
# serializó a texto ANTES, de modo que el escenario que declaraba
# corregible=None llegaba a la regla como la cadena 'SIN_DATO', que NO está en
# la tupla. Resultado: 125 expedientes obtuvieron novedad_residual=False cuando
# la regla declarada exigía True. El error era SISTEMÁTICO —un escenario
# completo— y sesgaba las etiquetas de todo el CORP.
#
# La puerta compara el valor NATIVO, no el serializado.


def puerta_coherencia_oraculo_tipada(
    *,
    registros: Sequence[Mapping[str, Any]],
    regla: Any,
    campo: str,
    campo_serializado: str | None = None,
    campo_resultado: str = "resultado",
    normalizador: Any | None = None,
) -> Puerta:
    """Compara el oráculo registrado contra la regla aplicada al valor NATIVO.

    Parámetros
    ----------
    registros:
        Cada registro declara el valor **nativo** del campo, el valor que el
        oráculo emitió y, opcionalmente, el valor serializado que realmente
        circuló.
    regla:
        Función que implementa la regla declarada y recibe el valor nativo.
    campo:
        Nombre del campo cuyo valor nativo debe usarse.
    campo_serializado:
        Nombre del campo que transporta la versión serializada. Si se declara,
        la puerta **también** comprueba si la serialización cambió la
        clasificación, que es exactamente el mecanismo del defecto.
    normalizador:
        Función que revierte la serialización a su valor nativo. Sin ella, la
        puerta no puede probar que la normalización arregla el defecto y lo
        declara.

    Falla cuando algún registro discrepa entre el resultado del oráculo y la
    regla aplicada a su valor nativo. El detalle lista los registros discrepan-
    tes con ambos valores, porque el defecto es sistemático y hay que ver **qué
    subconjunto** quedó mal etiquetado.
    """
    discrepancias: list[dict[str, Any]] = []
    total = 0
    con_serializado = 0
    discrepancias_por_serializacion = 0

    for indice, registro in enumerate(registros):
        if campo not in registro:
            continue
        total += 1
        nativo = registro[campo]
        esperado = bool(regla(nativo))
        observado = registro.get(campo_resultado)
        if observado is None or bool(observado) != esperado:
            discrepancias.append(
                {
                    "indice": indice,
                    "valor_nativo": nativo,
                    "valor_nativo_repr": repr(nativo),
                    "oraculo_emitio": observado,
                    "regla_exige": esperado,
                    "tipo_nativo": type(nativo).__name__,
                }
            )

        if campo_serializado and campo_serializado in registro:
            con_serializado += 1
            serializado = registro[campo_serializado]
            if bool(regla(serializado)) != esperado:
                discrepancias_por_serializacion += 1

    detalle: dict[str, Any] = {
        "n_registros_evaluados": total,
        "n_discrepancias": len(discrepancias),
        "discrepancias": discrepancias[:50],
        "discrepancias_truncadas": max(0, len(discrepancias) - 50),
        "n_registros_con_valor_serializado": con_serializado,
        "n_discrepancias_por_serializacion": discrepancias_por_serializacion,
        "campo": campo,
        "campo_serializado": campo_serializado,
    }

    if total == 0:
        return Puerta(
            nombre="coherencia_oraculo_tipada",
            veredicto="NO_EVALUABLE",
            motivo=(
                f"Ningún registro declara el campo {campo!r}; la coherencia del "
                "oráculo no pudo comprobarse. No se declara superada por no "
                "haber podido evaluarla."
            ),
            hallazgos_previene=CODIGOS_HALLAZGOS["coherencia_oraculo_tipada"],
            detalle=detalle,
        )

    if discrepancias:
        ejemplo = discrepancias[0]
        return Puerta(
            nombre="coherencia_oraculo_tipada",
            veredicto="NO_CUMPLE",
            motivo=(
                f"{len(discrepancias)} de {total} registro(s) presentan un "
                "oráculo incoherente con la regla declarada aplicada al valor "
                f"NATIVO. Ejemplo: el valor nativo {ejemplo['valor_nativo_repr']} "
                f"(tipo {ejemplo['tipo_nativo']}) exige "
                f"{ejemplo['regla_exige']} y el oráculo emitió "
                f"{ejemplo['oraculo_emitio']}. El error es sistemático: "
                "contamina las etiquetas y sesga la evaluación en una dirección "
                f"conocida ({CODIGOS_HALLAZGOS['coherencia_oraculo_tipada']})."
            ),
            hallazgos_previene=CODIGOS_HALLAZGOS["coherencia_oraculo_tipada"],
            detalle=detalle,
            condiciones_de_levantamiento=(
                "Comparar el campo contra su valor nativo, o normalizar el "
                "valor serializado de vuelta a su tipo original antes de "
                "aplicar la regla, y reemitir las etiquetas."
            ),
        )

    if campo_serializado and con_serializado and discrepancias_por_serializacion:
        return Puerta(
            nombre="coherencia_oraculo_tipada",
            veredicto="NO_CUMPLE",
            motivo=(
                "El oráculo coincide con la regla sobre el valor nativo, pero "
                f"{discrepancias_por_serializacion} registro(s) cambian de "
                "clasificación al aplicarla sobre el valor SERIALIZADO. Es el "
                "mecanismo exacto del defecto: comparar el texto en lugar del "
                f"valor original ({CODIGOS_HALLAZGOS['coherencia_oraculo_tipada']})."
            ),
            hallazgos_previene=CODIGOS_HALLAZGOS["coherencia_oraculo_tipada"],
            detalle=detalle,
        )

    return Puerta(
        nombre="coherencia_oraculo_tipada",
        veredicto="PASA",
        motivo=(
            f"Los {total} registro(s) coinciden con la regla declarada aplicada "
            "al valor NATIVO. La comparación se hizo sobre el tipo original, no "
            "sobre su serialización."
            + (
                f" Además, los {con_serializado} registro(s) con valor "
                "serializado conservan la misma clasificación."
                if con_serializado
                else ""
            )
        ),
        hallazgos_previene=CODIGOS_HALLAZGOS["coherencia_oraculo_tipada"],
        detalle=detalle,
    )


# ===========================================================================
# Puerta 4 — pruebas vacuamente verdaderas (detección por AST)
# ===========================================================================
#
# Defecto ADV-RT01-06. P21 era literalmente «return True». No podía fallar bajo
# ninguna circunstancia; el json.loads que ejecutaba no se usaba para nada. Y
# contaba dentro del «30/30 PASA». Una prueba vacua cuenta como evidencia de que
# los umbrales no se ajustaron post-hoc, y el control declarado queda sin
# respaldo verificable.
#
# La puerta analiza el árbol sintáctico y rechaza la batería.

#: Motivos de vacuidad que la puerta reconoce.
MOTIVOS_VACUIDAD: tuple[str, ...] = (
    "retorno_verdadero_literal",
    "retorno_constante_literal",
    "cuerpo_solo_pass",
    "cuerpo_solo_docstring",
    "cuerpo_vacio",
    "sin_aserción",
    "aserción_sobre_literal",
    "aserción_trivial_verdadera",
)


def _es_literal_verdadero(nodo: ast.AST) -> bool:
    return isinstance(nodo, ast.Constant) and nodo.value is True


def _es_aserccion_vacua(nodo: ast.Assert) -> str | None:
    """Detecta aserciones que no pueden fallar.

    La detección es deliberadamente **conservadora**: sólo señala lo que no
    puede fallar bajo ninguna circunstancia. Marcar como vacua una aserción que
    sí puede fallar convertiría la puerta en un obstáculo que empujaría a
    reescribir pruebas correctas, y ese ruido acabaría por hacer que nadie la
    mirara.
    """
    prueba = nodo.test
    # ``assert True`` y ``assert <literal>``: no dependen de nada.
    if isinstance(prueba, ast.Constant):
        return "aserción_sobre_literal"
    # ``assert x == x`` donde ``x`` es un nombre o un literal: comparación de un
    # valor consigo mismo, siempre verdadera.
    #
    # Se excluyen las **llamadas** (``f(x) == f(x)``) y los accesos a atributos:
    # ahí la comparación es una afirmación de determinismo o idempotencia que sí
    # puede fallar, y marcarla como vacua sería un falso positivo.
    if isinstance(prueba, ast.Compare) and len(prueba.comparators) == 1:
        izquierda, derecha = prueba.left, prueba.comparators[0]
        estables = (ast.Name, ast.Constant, ast.Attribute)
        if isinstance(izquierda, estables) and isinstance(derecha, estables):
            if ast.dump(izquierda) == ast.dump(derecha):
                # Un atributo repetido tampoco basta: puede ser una propiedad
                # calculada. Sólo los nombres y los literales son concluyentes.
                if isinstance(izquierda, ast.Attribute):
                    return None
                return "aserción_trivial_verdadera"
    return None


def _usa_gestor_de_excepciones(fn: ast.AST) -> bool:
    """Detecta si la prueba verifica mediante un gestor de excepciones.

    ``pytest.raises(...)`` **es** una aserción: afirma que el bloque lanza. Una
    prueba que sólo contiene un ``with pytest.raises(...)`` sí puede fallar, y
    marcarla como vacua sería un falso positivo que obligaría a añadir
    aserciones redundantes para callar a la puerta. Se admite cualquier gestor
    cuyo contexto termine en ``raises`` (``pytest.raises``,
    ``pytest.warns``, ``unittest.assertRaises``, ``assertRaises``), y también
    las llamadas directas a ``pytest.fail``/``pytest.skip``.
    """
    for nodo in ast.walk(fn):
        if isinstance(nodo, ast.With) or isinstance(nodo, ast.AsyncWith):
            for item in nodo.items:
                contexto = item.context_expr
                nombre = ""
                if isinstance(contexto, ast.Call):
                    contexto = contexto.func
                if isinstance(contexto, ast.Attribute):
                    nombre = contexto.attr
                elif isinstance(contexto, ast.Name):
                    nombre = contexto.id
                if "raises" in nombre.casefold() or "assertraises" in nombre.casefold():
                    return True
        if isinstance(nodo, ast.Call):
            func = nodo.func
            nombre = func.attr if isinstance(func, ast.Attribute) else (
                func.id if isinstance(func, ast.Name) else ""
            )
            if nombre in ("fail", "xfail"):
                return True
    return False


def _tiene_llamada_efectiva(fn: ast.AST) -> bool:
    """Indica si la prueba invoca alguna función del código vigilado.

    Una llamada puede fallar —si la función lanza, la prueba falla—, de modo que
    una prueba compuesta sólo de llamadas no es vacua. Se excluyen las llamadas
    a ``print`` o a conversiones triviales, que no verifican nada.
    """
    triviales = {"print", "len", "str", "int", "float", "list", "dict", "set", "bool"}
    for nodo in ast.walk(fn):
        if isinstance(nodo, ast.Call):
            func = nodo.func
            if isinstance(func, ast.Attribute):
                if func.attr in triviales:
                    continue
                return True
            if isinstance(func, ast.Name):
                if func.id in triviales:
                    continue
                return True
    return False


def _analizar_funcion(fn: ast.AST) -> list[str]:
    """Analiza una función de prueba y devuelve los motivos de vacuidad."""
    motivos: list[str] = []
    cuerpo = list(getattr(fn, "body", []))

    # Un docstring inicial no es cuerpo ejecutable.
    efectivo = [
        n
        for n in cuerpo
        if not (isinstance(n, ast.Expr) and isinstance(n.value, ast.Constant)
                and isinstance(n.value.value, str))
    ]

    if not efectivo:
        motivos.append(
            "cuerpo_solo_docstring" if cuerpo else "cuerpo_vacio"
        )
        return motivos

    if all(isinstance(n, ast.Pass) for n in efectivo):
        motivos.append("cuerpo_solo_pass")
        return motivos

    # ``return True`` literal / ``return <literal>``: la prueba no puede fallar.
    for nodo in ast.walk(fn):
        if isinstance(nodo, ast.Return) and nodo.value is not None:
            if _es_literal_verdadero(nodo.value):
                motivos.append("retorno_verdadero_literal")
            elif isinstance(nodo.value, ast.Constant):
                motivos.append("retorno_constante_literal")

    tiene_asercion = any(isinstance(n, ast.Assert) for n in ast.walk(fn))
    if not tiene_asercion and not _usa_gestor_de_excepciones(fn):
        # Una prueba cuyo único contenido son llamadas **sí puede fallar**: si
        # la función vigilada lanza, la prueba falla. Es la forma legítima de
        # verificar que algo no produce excepción, y no es una prueba vacua.
        # La vacuidad real es no ejecutar nada verificable: asignaciones
        # sueltas, constantes o un cuerpo sin llamadas ni aserciones.
        if not _tiene_llamada_efectiva(fn):
            if "retorno_verdadero_literal" not in motivos:
                motivos.append("sin_aserción")

    for nodo in ast.walk(fn):
        if isinstance(nodo, ast.Assert):
            vacua = _es_aserccion_vacua(nodo)
            if vacua:
                motivos.append(vacua)

    # Deduplicar conservando el orden.
    vistos: set[str] = set()
    unicos: list[str] = []
    for m in motivos:
        if m not in vistos:
            vistos.add(m)
            unicos.append(m)
    return unicos


def analizar_pruebas_vacias(fuente: str, *, archivo: str = "<memoria>") -> list[dict[str, Any]]:
    """Analiza el código fuente de una batería y detecta pruebas vacuamente verdaderas.

    Devuelve la lista de pruebas que **no pueden fallar**, con su motivo y su
    línea. Una prueba que no puede fallar no cuenta como superada: no ejecutar
    la aserción equivale a no haber verificado nada.
    """
    try:
        arbol = ast.parse(fuente, filename=archivo)
    except SyntaxError as exc:
        raise ValueError(
            f"No se pudo analizar {archivo}: {exc}. Una batería que no se puede "
            "analizar no se puede declarar superada."
        ) from exc

    hallazgos: list[dict[str, Any]] = []
    for nodo in ast.walk(arbol):
        if isinstance(nodo, (ast.FunctionDef, ast.AsyncFunctionDef)):
            if not nodo.name.startswith("test"):
                continue
            motivos = _analizar_funcion(nodo)
            if motivos:
                hallazgos.append(
                    {
                        "archivo": archivo,
                        "prueba": nodo.name,
                        "linea": nodo.lineno,
                        "motivos": motivos,
                    }
                )
    return hallazgos


def puerta_sin_pruebas_vacuas(
    *,
    rutas: Sequence[str | Path] | None = None,
    fuentes: Mapping[str, str] | None = None,
) -> Puerta:
    """Detecta por AST las pruebas que no pueden fallar y rechaza la batería.

    Acepta rutas de archivos y/o fuentes en memoria (lo segundo permite probar
    la propia puerta con un control positivo sin escribir archivos).

    Falla si encuentra al menos una prueba vacua. También falla si no se le
    entregó **ninguna** fuente: declarar superada una batería que no se analizó
    sería precisamente la vacuidad que la puerta combate.
    """
    hallazgos: list[dict[str, Any]] = []
    archivos: list[str] = []
    errores: list[str] = []

    for ruta in rutas or ():
        p = Path(ruta)
        if not p.exists():
            errores.append(f"{p}: no existe")
            continue
        if p.is_dir():
            candidatos = sorted(p.rglob("test_*.py"))
        else:
            candidatos = [p]
        for archivo in candidatos:
            archivos.append(str(archivo))
            try:
                hallazgos.extend(
                    analizar_pruebas_vacias(
                        archivo.read_text(encoding="utf-8"), archivo=str(archivo)
                    )
                )
            except (ValueError, UnicodeDecodeError) as exc:
                errores.append(f"{archivo}: {exc}")

    for nombre, fuente in (fuentes or {}).items():
        archivos.append(nombre)
        try:
            hallazgos.extend(analizar_pruebas_vacias(fuente, archivo=nombre))
        except ValueError as exc:
            errores.append(str(exc))

    detalle: dict[str, Any] = {
        "n_archivos_analizados": len(archivos),
        "archivos": archivos[:100],
        "n_pruebas_vacias": len(hallazgos),
        "pruebas_vacias": hallazgos[:100],
        "errores": errores,
        "motivos_reconocidos": list(MOTIVOS_VACUIDAD),
    }

    if not archivos:
        if errores:
            return Puerta(
                nombre="sin_pruebas_vacuas",
                veredicto="NO_CUMPLE",
                motivo=(
                    "No se pudo analizar ningún archivo: "
                    f"{errores[:5]}. Una batería cuyo contenido no se puede leer "
                    "no se declara superada."
                ),
                hallazgos_previene=CODIGOS_HALLAZGOS["sin_pruebas_vacuas"],
                detalle=detalle,
            )
        return Puerta(
            nombre="sin_pruebas_vacuas",
            veredicto="NO_EVALUABLE",
            motivo=(
                "No se entregó ninguna fuente que analizar. Declarar superada "
                "una batería que no se analizó es la vacuidad que esta puerta "
                "combate."
            ),
            hallazgos_previene=CODIGOS_HALLAZGOS["sin_pruebas_vacuas"],
            detalle=detalle,
        )

    if errores:
        return Puerta(
            nombre="sin_pruebas_vacuas",
            veredicto="NO_CUMPLE",
            motivo=(
                f"El análisis no pudo completarse: {errores[:5]}. Una batería "
                "que no se puede analizar íntegramente no se declara superada."
            ),
            hallazgos_previene=CODIGOS_HALLAZGOS["sin_pruebas_vacuas"],
            detalle=detalle,
        )

    if hallazgos:
        listado = ", ".join(
            f"{h['prueba']} ({', '.join(h['motivos'])})" for h in hallazgos[:10]
        )
        return Puerta(
            nombre="sin_pruebas_vacuas",
            veredicto="NO_CUMPLE",
            motivo=(
                f"{len(hallazgos)} prueba(s) no pueden fallar: {listado}. Una "
                "prueba que termina sin ejecutar su aserción no cuenta como "
                "superada, y contarla infla artificialmente el resultado de la "
                f"batería ({CODIGOS_HALLAZGOS['sin_pruebas_vacuas']})."
            ),
            hallazgos_previene=CODIGOS_HALLAZGOS["sin_pruebas_vacuas"],
            detalle=detalle,
            condiciones_de_levantamiento=(
                "Reescribir cada prueba para que ejecute una aserción que "
                "pueda fallar, y verificar que falla al sabotear la función "
                "vigilada."
            ),
        )

    return Puerta(
        nombre="sin_pruebas_vacuas",
        veredicto="PASA",
        motivo=(
            f"Se analizaron {len(archivos)} archivo(s) por AST y ninguna prueba "
            "presenta retorno literal, cuerpo vacío ni falta de aserción."
        ),
        hallazgos_previene=CODIGOS_HALLAZGOS["sin_pruebas_vacuas"],
        detalle=detalle,
    )


# ===========================================================================
# Verificación conjunta
# ===========================================================================


def verificar_cuatro_puertas(
    *,
    linea_base: Puerta,
    calibrador: Puerta,
    oraculo: Puerta,
    pruebas: Puerta,
) -> dict[str, Any]:
    """Consolida las cuatro puertas heredadas y declara el veredicto global.

    El veredicto global es ``NO_CUMPLE`` si alguna falla, ``PASA`` sólo si todas
    pasan, y ``NO_EVALUABLE`` si ninguna falla pero alguna no pudo evaluarse. Una
    puerta no evaluable **no** se cuenta como superada.
    """
    puertas = (linea_base, calibrador, oraculo, pruebas)
    fallidas = [p.nombre for p in puertas if p.falla]
    no_evaluables = [p.nombre for p in puertas if p.veredicto == "NO_EVALUABLE"]

    if fallidas:
        veredicto = "NO_CUMPLE"
    elif no_evaluables:
        veredicto = "NO_EVALUABLE"
    else:
        veredicto = "PASA"

    return {
        "veredicto": veredicto,
        "n_puertas": len(puertas),
        "n_pasan": sum(1 for p in puertas if p.pasa),
        "n_fallan": len(fallidas),
        "n_no_evaluables": len(no_evaluables),
        "puertas_fallidas": fallidas,
        "puertas_no_evaluables": no_evaluables,
        "detalle": [p.como_diccionario() for p in puertas],
        "hallazgos_previene": dict(CODIGOS_HALLAZGOS),
        "declaracion": (
            "Las cuatro puertas heredadas de la auditoría de R04 se evaluaron. "
            + (
                f"FALLAN: {fallidas}. El defecto está presente."
                if fallidas
                else (
                    f"No pudieron evaluarse: {no_evaluables}. Una puerta no "
                    "evaluada no acredita nada."
                    if no_evaluables
                    else "Todas pasan: los cuatro defectos críticos no están "
                    "presentes en lo verificado."
                )
            )
        ),
    }
