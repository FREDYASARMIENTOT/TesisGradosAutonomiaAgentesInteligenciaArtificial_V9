"""Motor de controles adversariales.

Estos controles existen porque los defectos que vigilan **ocurrieron de verdad**
en el proyecto de origen y se detectaron tarde. Cada control cita el hallazgo
que lo motiva.

Controles implementados:

* **Decidibilidad** (``ADV-R03-03``): un banco cuyas firmas observables
  determinan la etiqueta es decidible por construcción. No debe congelarse.
* **Circularidad** (``ADV-R03-04``, ``ADV2-R03-01``): la referencia no puede
  ser función de los mismos predictores que usa el agente.
* **Degeneración** (``ADV-R03-05``): métricas perfectas deben ser
  distinguibles de un artefacto.
* **Permutación de etiquetas**: control negativo con percentil 95 del nulo.

Ningún control modifica los datos. Todos emiten hallazgos con severidad,
evidencia y prueba de aceptación.
"""

from __future__ import annotations

import math
from collections import Counter
from dataclasses import dataclass, field, asdict
from typing import Any, Sequence

import numpy as np

from ..statistics.contracts import ErrorDeContrato

# ---------------------------------------------------------------------------
# Umbrales vinculantes del protocolo
# ---------------------------------------------------------------------------

#: Umbrales adoptados de `CONTROLES_DEGENERACION_R03.json` y `PLAN_R03.md`.
#: Son parámetros de un protocolo experimental, no leyes universales: deben
#: justificarse, versionarse y congelarse ANTES de ejecutar.
UMBRALES_PROTOCOLO: dict[str, float] = {
    "informacion_mutua_normalizada_max": 0.60,
    "pureza_media_por_masa_max": 0.80,
    "pureza_maxima_firma_alerta": 0.99,
    "fraccion_pares_discordantes_min": 0.30,
    "exceso_sobre_azar_max": 0.20,
    "dependencia_residual_fenotipo_max_bits": 0.05,
    "n_minimo_por_categoria_test": 30.0,
    "auc_alerta_degeneracion": 0.98,
    "ece_alerta_degeneracion": 0.005,
    "brier_alerta_degeneracion": 0.02,
    "valores_distintos_p_raw_min": 50.0,
    "replicas_permutacion": 2000.0,
    "semilla_permutacion": 20260103.0,
}


@dataclass
class Hallazgo:
    """Hallazgo adversarial con la estructura que exige el protocolo."""

    codigo: str
    severidad: str  # critico | alto | medio | bajo | informativo
    titulo: str
    descripcion: str
    evidencia: dict[str, Any]
    ubicacion: str
    riesgo: str
    correccion: str
    prueba_aceptacion: str
    control: str
    estado: str = "ABIERTO"  # ABIERTO | PASA | NO_APLICA

    def como_diccionario(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class ResultadoControl:
    control: str
    veredicto: str  # PASA | NO_CUMPLE | BLOQUEA | NO_APLICA
    metricas: dict[str, Any] = field(default_factory=dict)
    hallazgos: list[Hallazgo] = field(default_factory=list)
    motivo: str | None = None

    def como_diccionario(self) -> dict[str, Any]:
        return {
            "control": self.control,
            "veredicto": self.veredicto,
            "metricas": self.metricas,
            "hallazgos": [h.como_diccionario() for h in self.hallazgos],
            "motivo": self.motivo,
        }


# ---------------------------------------------------------------------------
# Teoría de la información
# ---------------------------------------------------------------------------


def entropia(valores: Sequence[Any]) -> float:
    """Entropía de Shannon en bits."""
    if not valores:
        return 0.0
    conteo = Counter(valores)
    n = len(valores)
    return float(-sum((c / n) * math.log2(c / n) for c in conteo.values() if c > 0))


def informacion_mutua(x: Sequence[Any], y: Sequence[Any]) -> float:
    """Información mutua I(X;Y) en bits."""
    if len(x) != len(y):
        raise ErrorDeContrato("x e y deben tener la misma longitud")
    n = len(x)
    if n == 0:
        return 0.0
    cx, cy, cxy = Counter(x), Counter(y), Counter(zip(x, y))
    im = 0.0
    for (a, b), c_ab in cxy.items():
        p_ab = c_ab / n
        p_a = cx[a] / n
        p_b = cy[b] / n
        if p_ab > 0 and p_a > 0 and p_b > 0:
            im += p_ab * math.log2(p_ab / (p_a * p_b))
    return float(max(0.0, im))


def informacion_mutua_normalizada(x: Sequence[Any], y: Sequence[Any]) -> float | None:
    """I(X;Y) / H(Y). Mide qué fracción de la incertidumbre de Y explica X."""
    h_y = entropia(y)
    if h_y == 0.0:
        return None
    return informacion_mutua(x, y) / h_y


def informacion_mutua_condicional(
    x: Sequence[Any], y: Sequence[Any], z: Sequence[Any]
) -> float:
    """I(X;Y|Z) en bits, calculada agrupando por los valores de Z."""
    if not (len(x) == len(y) == len(z)):
        raise ErrorDeContrato("x, y, z deben tener la misma longitud")
    grupos: dict[Any, list[int]] = {}
    for i, zv in enumerate(z):
        grupos.setdefault(zv, []).append(i)
    total = len(x)
    if total == 0:
        return 0.0
    im_cond = 0.0
    for idx in grupos.values():
        peso = len(idx) / total
        xs = [x[i] for i in idx]
        ys = [y[i] for i in idx]
        im_cond += peso * informacion_mutua(xs, ys)
    return float(max(0.0, im_cond))


def informacion_mutua_condicional_corregida(
    x: Sequence[Any],
    y: Sequence[Any],
    z: Sequence[Any],
    *,
    n_replicas: int = 200,
    semilla: int = 20260103,
) -> dict[str, Any]:
    """I(X;Y|Z) con corrección de sesgo de muestra finita.

    **Por qué existe esta función.** El estimador directo de la información
    mutua condicional está sesgado **al alza**: al condicionar por Z se
    fragmentan los datos en estratos pequeños, y en cada estrato el estimador
    de la información mutua tiene un sesgo positivo del orden de
    ``(|X|-1)(|Y|-1) / (2 N ln 2)``. Con muchos estratos y pocas observaciones
    por estrato, ese sesgo es grande y **positivo**.

    Sin esta corrección, el control de circularidad produciría **falsos
    positivos**: acusaría de circularidad a bancos cuya referencia es
    genuinamente independiente del fenotipo. Ese error es tan grave como el que
    el control intenta detectar, porque bloquearía investigación válida.

    **Método.** Se estima el sesgo por permutación: se rompe la asociación entre
    X e Y (permutando X dentro de cada estrato de Z) y se recalcula la
    estadística. El valor esperado bajo independencia condicional es entonces
    cero, de modo que el valor permutado mide el sesgo puro. La estimación
    corregida es ``max(0, observado - media_permutada)``.

    Se devuelve tanto el valor crudo como el corregido para que la decisión sea
    auditable y no dependa de un único número.
    """
    if not (len(x) == len(y) == len(z)):
        raise ErrorDeContrato("x, y, z deben tener la misma longitud")
    n = len(x)
    if n == 0:
        return {
            "observado_bits": 0.0,
            "sesgo_estimado_bits": 0.0,
            "corregido_bits": 0.0,
            "n": 0,
        }

    observado = informacion_mutua_condicional(x, y, z)

    # Índices agrupados por estrato de Z, para permutar DENTRO de cada estrato.
    grupos: dict[Any, list[int]] = {}
    for i, zv in enumerate(z):
        grupos.setdefault(zv, []).append(i)

    rng = np.random.default_rng(semilla)
    nulos: list[float] = []
    xs = list(x)
    ys = list(y)
    for _ in range(n_replicas):
        x_perm = list(xs)
        for idx in grupos.values():
            if len(idx) < 2:
                continue
            valores = [xs[i] for i in idx]
            rng.shuffle(valores)
            for pos, i in enumerate(idx):
                x_perm[i] = valores[pos]
        nulos.append(informacion_mutua_condicional(x_perm, ys, z))

    sesgo = float(np.mean(nulos)) if nulos else 0.0
    corregido = max(0.0, observado - sesgo)
    return {
        "observado_bits": float(observado),
        "sesgo_estimado_bits": sesgo,
        "corregido_bits": float(corregido),
        "n": n,
        "n_estratos": len(grupos),
        "n_replicas_permutacion": len(nulos),
        "semilla": semilla,
        "nota": (
            "El valor corregido descuenta el sesgo de muestra finita estimado "
            "por permutación dentro de cada estrato. El valor crudo se conserva "
            "para auditoría."
        ),
    }


# ---------------------------------------------------------------------------
# C1..C4 — Decidibilidad del banco
# ---------------------------------------------------------------------------


def evaluar_decidibilidad(
    firmas: Sequence[Any],
    clases: Sequence[Any],
    *,
    umbrales: dict[str, float] | None = None,
) -> ResultadoControl:
    """Control de decidibilidad por firma observable.

    Motivo: ``ADV-R03-03`` demostró que el banco de R03 era decidible por
    construcción; toda firma determinaba la clase. Este control lo detecta antes
    de congelar.

    Métricas (todas del protocolo):

    * ``informacion_mutua_normalizada`` ≤ 0.60
    * ``pureza_media_por_masa`` ≤ 0.80
    * ``fraccion_pares_discordantes`` ≥ 0.30
    * ``exceso_sobre_azar`` ≤ 0.20
    """
    u = {**UMBRALES_PROTOCOLO, **(umbrales or {})}
    if len(firmas) != len(clases):
        raise ErrorDeContrato("firmas y clases deben tener la misma longitud")
    n = len(firmas)
    if n == 0:
        return ResultadoControl(
            control="decidibilidad",
            veredicto="NO_APLICA",
            motivo="No hay unidades para evaluar",
        )

    im_norm = informacion_mutua_normalizada(firmas, clases)
    im = informacion_mutua(firmas, clases)
    h_clase = entropia(clases)

    # Pureza por masa: proporción de la clase mayoritaria dentro de cada firma,
    # ponderada por el tamaño de la firma.
    por_firma: dict[Any, Counter[Any]] = {}
    for f, c in zip(firmas, clases):
        por_firma.setdefault(f, Counter())[c] += 1
    purezas: list[float] = []
    for conteo in por_firma.values():
        total_firma = sum(conteo.values())
        purezas.append(max(conteo.values()) / total_firma)
    pureza_media = float(np.mean(purezas)) if purezas else None
    pureza_maxima = float(np.max(purezas)) if purezas else None

    # Fracción de pares discordantes entre unidades de IGUAL firma.
    # Si es 0, la firma determina la clase: banco decidible.
    pares_iguales = 0
    pares_discordantes = 0
    for conteo in por_firma.values():
        total_firma = sum(conteo.values())
        if total_firma < 2:
            continue
        pares_iguales += total_firma * (total_firma - 1) / 2
        for c_a in conteo.values():
            for c_b in conteo.values():
                if c_a is not c_b:
                    pass
        # Pares de clases distintas.
        valores = list(conteo.values())
        total_pares = total_firma * (total_firma - 1) / 2
        pares_misma_clase = sum(v * (v - 1) / 2 for v in valores)
        pares_discordantes += total_pares - pares_misma_clase
    fraccion_discordantes = (
        float(pares_discordantes / pares_iguales) if pares_iguales > 0 else None
    )

    # Ventaja del mejor predictor basado SOLO en la firma (clase mayoritaria).
    if purezas:
        exactitud_firma = float(
            sum(max(conteo.values()) for conteo in por_firma.values()) / n
        )
    else:
        exactitud_firma = None
    conteo_clases = Counter(clases)
    azar = max(conteo_clases.values()) / n
    exceso = None if exactitud_firma is None else exactitud_firma - azar

    metricas = {
        "n": n,
        "n_firmas_distintas": len(por_firma),
        "informacion_mutua_bits": im,
        "entropia_clase_bits": h_clase,
        "informacion_mutua_normalizada": im_norm,
        "pureza_media_por_masa": pureza_media,
        "pureza_maxima_firma": pureza_maxima,
        "fraccion_pares_discordantes": fraccion_discordantes,
        "exactitud_predictor_por_firma": exactitud_firma,
        "exactitud_azar": azar,
        "exceso_sobre_azar": exceso,
        "umbrales_aplicados": {
            k: u[k]
            for k in (
                "informacion_mutua_normalizada_max",
                "pureza_media_por_masa_max",
                "fraccion_pares_discordantes_min",
                "exceso_sobre_azar_max",
            )
        },
    }

    hallazgos: list[Hallazgo] = []

    def _falla(metrica: str, valor: float | None, limite: float, comparacion: str,
               severidad: str) -> None:
        hallazgos.append(
            Hallazgo(
                codigo=f"ADV-DEC-{metrica}",
                severidad=severidad,
                titulo=f"Control de decidibilidad incumplido: {metrica}",
                descripcion=(
                    f"{metrica} = {valor:.6f} y el protocolo exige "
                    f"{comparacion} {limite}. Un banco en estas condiciones es "
                    "decidible por construcción: el agente puede acertar sin "
                    "discernir."
                ),
                evidencia={metrica: valor, "limite": limite},
                ubicacion="engines/adversarial/controls.py:evaluar_decidibilidad",
                riesgo=(
                    "Resultados artificialmente perfectos no distinguibles de un "
                    "artefacto (precedente ADV-R03-03: AUC 1,0 en R01 y R03)."
                ),
                correccion=(
                    "Rediseñar el generador de la referencia para que dependa de "
                    "la evidencia y no de un fenotipo observable; reintroducir "
                    "ruido en la firma o eliminar la firma del conjunto de "
                    "predictores."
                ),
                prueba_aceptacion=(
                    f"Recalcular {metrica} tras el rediseño y verificar "
                    f"{comparacion} {limite} sin reajustar el umbral."
                ),
                control="decidibilidad",
            )
        )

    if im_norm is None:
        hallazgos.append(
            Hallazgo(
                codigo="ADV-DEC-entropia-nula",
                severidad="critico",
                titulo="La clase de referencia tiene entropía cero",
                descripcion=(
                    "Todas las unidades comparten la misma clase: no hay nada "
                    "que discernir y ninguna métrica de discriminación es "
                    "calculable."
                ),
                evidencia={"entropia_clase_bits": 0.0, "n": n},
                ubicacion="engines/adversarial/controls.py:evaluar_decidibilidad",
                riesgo="Métricas no calculables presentadas como resultados.",
                correccion="Revisar la generación de la referencia.",
                prueba_aceptacion="Entropía de clase > 0 bits.",
                control="decidibilidad",
            )
        )
    else:
        if im_norm > u["informacion_mutua_normalizada_max"]:
            _falla("informacion_mutua_normalizada", im_norm,
                   u["informacion_mutua_normalizada_max"], "≤", "critico")
        if pureza_media is not None and pureza_media > u["pureza_media_por_masa_max"]:
            _falla("pureza_media_por_masa", pureza_media,
                   u["pureza_media_por_masa_max"], "≤", "critico")
        if (fraccion_discordantes is not None
                and fraccion_discordantes < u["fraccion_pares_discordantes_min"]):
            _falla("fraccion_pares_discordantes", fraccion_discordantes,
                   u["fraccion_pares_discordantes_min"], "≥", "critico")
        if exceso is not None and exceso > u["exceso_sobre_azar_max"]:
            _falla("exceso_sobre_azar", exceso, u["exceso_sobre_azar_max"],
                   "≤", "alto")

    if pureza_maxima is not None and pureza_maxima >= u["pureza_maxima_firma_alerta"]:
        hallazgos.append(
            Hallazgo(
                codigo="ADV-DEC-pureza-maxima",
                severidad="alto",
                titulo="Pureza máxima de firma en zona de alerta",
                descripcion=(
                    f"Existe al menos una firma con pureza {pureza_maxima:.4f} "
                    f"(alerta desde {u['pureza_maxima_firma_alerta']})."
                ),
                evidencia={"pureza_maxima_firma": pureza_maxima},
                ubicacion="engines/adversarial/controls.py:evaluar_decidibilidad",
                riesgo="Subgrupos perfectamente separables por una firma observable.",
                correccion="Inspeccionar las firmas de pureza alta y su masa.",
                prueba_aceptacion=(
                    f"Pureza máxima < {u['pureza_maxima_firma_alerta']} o "
                    "justificación metodológica explícita de la firma."
                ),
                control="decidibilidad",
            )
        )

    veredicto = (
        "BLOQUEA"
        if any(h.severidad == "critico" for h in hallazgos)
        else ("NO_CUMPLE" if hallazgos else "PASA")
    )
    return ResultadoControl(
        control="decidibilidad", veredicto=veredicto,
        metricas=metricas, hallazgos=hallazgos,
    )


# ---------------------------------------------------------------------------
# C5 — Circularidad / dependencia residual del fenotipo
# ---------------------------------------------------------------------------


def evaluar_circularidad(
    clases: Sequence[Any],
    fenotipos: Sequence[Any],
    evidencias: Sequence[Any],
    *,
    umbral_bits: float | None = None,
) -> ResultadoControl:
    """Control de circularidad de la referencia.

    Motivo: ``ADV-R03-04`` (el «oráculo» de R02 era un dado indexado por
    fenotipo) y ``ADV2-R03-01`` (la corrección dejó
    ``I(clase;disponibles)=0,5115``, once veces la dependencia declarada).

    Mide ``I(clase ; fenotipo | evidencia)``. Si la referencia sigue dependiendo
    del fenotipo **una vez considerada la evidencia**, entonces el fenotipo
    transporta señal independiente y la referencia no es independiente de un
    predictor observable: hay circularidad.
    """
    u = {**UMBRALES_PROTOCOLO}
    if umbral_bits is not None:
        u["dependencia_residual_fenotipo_max_bits"] = umbral_bits
    limite = u["dependencia_residual_fenotipo_max_bits"]

    if not (len(clases) == len(fenotipos) == len(evidencias)):
        raise ErrorDeContrato(
            "clases, fenotipos y evidencias deben tener la misma longitud"
        )
    if len(clases) == 0:
        return ResultadoControl(
            control="circularidad", veredicto="NO_APLICA",
            motivo="No hay unidades para evaluar",
        )

    im_cond_crudo = informacion_mutua_condicional(clases, fenotipos, evidencias)
    correccion = informacion_mutua_condicional_corregida(
        clases, fenotipos, evidencias
    )
    im_cond = float(correccion["corregido_bits"])
    im_marginal = informacion_mutua(clases, fenotipos)
    im_clase_evidencia = informacion_mutua(clases, evidencias)

    metricas = {
        "n": len(clases),
        "I_clase_fenotipo_dado_evidencia_bits": im_cond,
        "I_clase_fenotipo_dado_evidencia_bits_crudo": im_cond_crudo,
        "sesgo_muestra_finita_bits": correccion["sesgo_estimado_bits"],
        "n_estratos_evidencia": correccion["n_estratos"],
        "I_clase_fenotipo_bits": im_marginal,
        "I_clase_evidencia_bits": im_clase_evidencia,
        "umbral_bits": limite,
        "n_fenotipos": len(set(fenotipos)),
        "n_evidencias": len(set(evidencias)),
    }

    hallazgos: list[Hallazgo] = []
    if im_cond > limite:
        hallazgos.append(
            Hallazgo(
                codigo="ADV-CIR-01",
                severidad="critico",
                titulo="Dependencia residual del fenotipo: circularidad de la referencia",
                descripcion=(
                    f"I(clase;fenotipo|evidencia) = {im_cond:.4f} bits "
                    f"(crudo {im_cond_crudo:.4f}, sesgo de muestra finita "
                    f"estimado {correccion['sesgo_estimado_bits']:.4f}) supera el "
                    f"límite de {limite} bits. La clase de referencia conserva "
                    "información del fenotipo incluso después de considerar la "
                    "evidencia, de modo que un predictor que observe el fenotipo "
                    "puede reproducir la referencia sin discernir."
                ),
                evidencia=dict(metricas),
                ubicacion="engines/adversarial/controls.py:evaluar_circularidad",
                riesgo=(
                    "Circularidad: la «referencia independiente» no es "
                    "independiente. Precedente exacto: ADV2-R03-01, donde la "
                    "dependencia real era 11 veces la declarada."
                ),
                correccion=(
                    "Rediseñar el generador de la referencia para que dependa "
                    "únicamente de la evidencia y no del fenotipo documental. "
                    "Excluir el fenotipo del conjunto de predictores o "
                    "demostrar que no se usa."
                ),
                prueba_aceptacion=(
                    "I(clase;fenotipo|evidencia) ≤ "
                    f"{limite} bits, recalculada sobre el banco definitivo y "
                    "registrada en el manifiesto de congelación."
                ),
                control="circularidad",
            )
        )

    if im_marginal > 0.0 and im_cond >= im_marginal * 0.9 and im_marginal > limite:
        hallazgos.append(
            Hallazgo(
                codigo="ADV-CIR-02",
                severidad="alto",
                titulo="La evidencia no explica la relación clase-fenotipo",
                descripcion=(
                    f"I(clase;fenotipo) = {im_marginal:.4f} bits y "
                    f"I(clase;fenotipo|evidencia) = {im_cond:.4f} bits: "
                    "condicionar por la evidencia apenas reduce la dependencia."
                ),
                evidencia=dict(metricas),
                ubicacion="engines/adversarial/controls.py:evaluar_circularidad",
                riesgo="La evidencia no está mediando la relación que se dice evaluar.",
                correccion="Revisar si la evidencia es informativa o decorativa.",
                prueba_aceptacion="Reducción sustancial de la dependencia condicional.",
                control="circularidad",
            )
        )

    veredicto = (
        "BLOQUEA"
        if any(h.severidad == "critico" for h in hallazgos)
        else ("NO_CUMPLE" if hallazgos else "PASA")
    )
    return ResultadoControl(
        control="circularidad", veredicto=veredicto,
        metricas=metricas, hallazgos=hallazgos,
    )


# ---------------------------------------------------------------------------
# Controles de degeneración
# ---------------------------------------------------------------------------


def evaluar_degeneracion(
    *,
    auc: float | None = None,
    ece: float | None = None,
    brier: float | None = None,
    pureza_maxima: float | None = None,
    tasa_positivos_umbral: float | None = None,
    valores_distintos_p_raw: int | None = None,
    pav_invariante: bool | None = None,
    auc_permutacion_p95: float | None = None,
    umbrales: dict[str, float] | None = None,
) -> ResultadoControl:
    """Alertas de resultado sospechosamente perfecto.

    Motivo: ``ADV-R03-05`` — «No existe control negativo ni prueba de
    degeneración: la "métrica perfecta" no sería distinguible de un artefacto».

    IMPORTANTE: una alerta **no** modifica los datos ni corrige resultados.
    Marca el resultado, explica la causa posible y exige evaluación adversarial.
    """
    u = {**UMBRALES_PROTOCOLO, **(umbrales or {})}
    metricas: dict[str, Any] = {
        "auc": auc, "ece": ece, "brier": brier,
        "pureza_maxima": pureza_maxima,
        "tasa_positivos_umbral": tasa_positivos_umbral,
        "valores_distintos_p_raw": valores_distintos_p_raw,
        "pav_invariante": pav_invariante,
        "auc_permutacion_p95": auc_permutacion_p95,
    }
    hallazgos: list[Hallazgo] = []

    def _alerta(codigo: str, titulo: str, detalle: str,
                evidencia: dict[str, Any], correccion: str) -> None:
        hallazgos.append(
            Hallazgo(
                codigo=codigo,
                severidad="alto",
                titulo=titulo,
                descripcion=detalle,
                evidencia=evidencia,
                ubicacion="engines/adversarial/controls.py:evaluar_degeneracion",
                riesgo=(
                    "Un resultado perfecto indistinguible de un artefacto no "
                    "puede presentarse como hallazgo científico."
                ),
                correccion=correccion,
                prueba_aceptacion=(
                    "Control negativo por permutación con la métrica real por "
                    "encima del percentil 95 del nulo, y auditoría adversarial "
                    "firmada por rol independiente del constructor."
                ),
                control="degeneracion",
            )
        )

    if auc is not None and auc >= u["auc_alerta_degeneracion"]:
        _alerta("ADV-DEG-01", "AUC en zona de degeneración",
                f"AUC = {auc:.4f} ≥ {u['auc_alerta_degeneracion']}.",
                {"auc": auc}, "Verificar decidibilidad del banco.")
    if ece is not None and ece <= u["ece_alerta_degeneracion"]:
        _alerta("ADV-DEG-02", "ECE sospechosamente bajo",
                f"ECE = {ece:.6f} ≤ {u['ece_alerta_degeneracion']}.",
                {"ece": ece}, "Verificar si el calibrador está sobreajustado.")
    if brier is not None and brier <= u["brier_alerta_degeneracion"]:
        _alerta("ADV-DEG-03", "Brier sospechosamente bajo",
                f"Brier = {brier:.6f} ≤ {u['brier_alerta_degeneracion']}.",
                {"brier": brier}, "Verificar la distribución de probabilidades.")
    if pureza_maxima is not None and pureza_maxima >= u["pureza_maxima_firma_alerta"]:
        _alerta("ADV-DEG-04", "Pureza máxima de firma en zona de degeneración",
                f"Pureza máxima = {pureza_maxima:.4f}.",
                {"pureza_maxima": pureza_maxima},
                "Revisar la firma observable implicada.")
    if tasa_positivos_umbral is not None and (
        tasa_positivos_umbral <= 0.0 or tasa_positivos_umbral >= 1.0
    ):
        _alerta("ADV-DEG-05", "Umbral degenerado",
                f"El umbral produce una tasa de positivos de "
                f"{tasa_positivos_umbral:.4f}.",
                {"tasa_positivos_umbral": tasa_positivos_umbral},
                "Derivar el umbral de nuevo en VALIDATION con otro criterio.")
    if (valores_distintos_p_raw is not None
            and valores_distintos_p_raw < u["valores_distintos_p_raw_min"]):
        _alerta("ADV-DEG-06", "Probabilidades degeneradas",
                f"Sólo {valores_distintos_p_raw} valores distintos de p_raw "
                f"(mínimo {u['valores_distintos_p_raw_min']:.0f}).",
                {"valores_distintos_p_raw": valores_distintos_p_raw},
                "El sistema no está produciendo probabilidad granular; "
                "revisar el mecanismo de agregación.")
    if pav_invariante is True:
        _alerta("ADV-DEG-07", "PAV completamente invariante",
                "El calibrador isotónico no cambia ante perturbaciones de los "
                "datos: no está aprendiendo de la distribución.",
                {"pav_invariante": True},
                "Revisar el ajuste de PAV y su partición de ajuste.")
    if (auc is not None and auc_permutacion_p95 is not None
            and auc <= auc_permutacion_p95):
        _alerta("ADV-DEG-08", "El AUC real no supera el nulo",
                f"AUC real = {auc:.4f} ≤ p95 del nulo = {auc_permutacion_p95:.4f}. "
                "El desempeño es indistinguible del azar.",
                {"auc": auc, "auc_permutacion_p95": auc_permutacion_p95},
                "No interpretar como capacidad de discernimiento.")

    return ResultadoControl(
        control="degeneracion",
        veredicto="NO_CUMPLE" if hallazgos else "PASA",
        metricas=metricas,
        hallazgos=hallazgos,
    )


# ---------------------------------------------------------------------------
# Control negativo por permutación de etiquetas
# ---------------------------------------------------------------------------


def permutacion_etiquetas(
    probabilidades: Sequence[float],
    etiquetas: Sequence[int],
    *,
    n_replicas: int | None = None,
    semilla: int | None = None,
    confianza: float = 0.95,
) -> dict[str, Any]:
    """Control negativo: permuta las etiquetas y recalcula el AUC.

    Motivo: `ADV-R03-05`. En R03 se usaron 2.000 réplicas con semilla
    registrada y se comparó el AUC real contra el percentil 95 del nulo.

    La lógica: si el AUC real no supera el percentil 95 de la distribución nula
    (etiquetas permutadas), el desempeño observado es indistinguible del azar y
    no puede presentarse como capacidad de discernimiento.
    """
    from ..statistics.metrics import auc_roc

    u = UMBRALES_PROTOCOLO
    reps = int(n_replicas if n_replicas is not None
               else u["replicas_permutacion"])
    sem = int(semilla if semilla is not None else u["semilla_permutacion"])

    p = np.asarray(probabilidades, dtype=float)
    y = np.asarray(etiquetas, dtype=int)
    if len(p) != len(y) or len(p) == 0:
        return {"motivo": "Datos insuficientes o inconsistentes"}
    auc_real = auc_roc(y, p)
    if auc_real is None:
        return {"motivo": "El AUC real no es calculable (falta una clase)"}

    rng = np.random.default_rng(sem)
    nulos: list[float] = []
    for _ in range(reps):
        y_perm = rng.permutation(y)
        v = auc_roc(y_perm, p)
        if v is not None and np.isfinite(v):
            nulos.append(float(v))
    if not nulos:
        return {"motivo": "Ninguna réplica produjo un AUC finito",
                "replicas_solicitadas": reps}

    arr = np.asarray(nulos)
    p95 = float(np.quantile(arr, 0.95))
    # Valor p empírico bilateral respecto a 0,5 y unilateral respecto al nulo.
    p_valor = float((np.sum(arr >= auc_real) + 1) / (len(arr) + 1))
    return {
        "auc_real": auc_real,
        "auc_nulo_media": float(arr.mean()),
        "auc_nulo_p95": p95,
        "auc_nulo_p99": float(np.quantile(arr, 0.99)),
        "n_replicas": len(nulos),
        "replicas_solicitadas": reps,
        "semilla": sem,
        "p_valor_empirico": p_valor,
        "supera_nulo": bool(auc_real > p95),
        "veredicto": "PASA" if auc_real > p95 else "NO_CUMPLE",
        "interpretacion": (
            f"El AUC real ({auc_real:.4f}) supera el percentil 95 del nulo "
            f"({p95:.4f}): el desempeño no es explicable por azar."
            if auc_real > p95
            else f"El AUC real ({auc_real:.4f}) NO supera el percentil 95 del "
                 f"nulo ({p95:.4f}): el desempeño observado es indistinguible "
                 "del azar."
        ),
    }


# ---------------------------------------------------------------------------
# Control de estabilidad de PAV y alcanzabilidad del umbral
# ---------------------------------------------------------------------------


def evaluar_estabilidad_y_umbral(
    estabilidad: dict[str, Any] | None,
    umbral: dict[str, Any] | None,
) -> ResultadoControl:
    """Reúne los controles de estabilidad de PAV (C5') y umbral alcanzable (C6')."""
    hallazgos: list[Hallazgo] = []
    metricas: dict[str, Any] = {}

    if estabilidad:
        metricas["estabilidad_pav"] = estabilidad
        if estabilidad.get("transformacion_invariante") is True:
            hallazgos.append(
                Hallazgo(
                    codigo="ADV-PAV-01",
                    severidad="alto",
                    titulo="PAV invariante ante perturbación",
                    descripcion=(
                        "El calibrador isotónico no cambia al submuestrear. Una "
                        "transformación que no aprende de la distribución no "
                        "calibra: puede estar devolviendo una constante."
                    ),
                    evidencia=estabilidad,
                    ubicacion="engines/statistics/calibration.py:estabilidad_pav",
                    riesgo="Calibración aparente sin efecto real.",
                    correccion="Revisar el ajuste y la partición de ajuste de PAV.",
                    prueba_aceptacion="Variabilidad media > 0 en la prueba de estabilidad.",
                    control="estabilidad_pav",
                )
            )

    if umbral:
        metricas["umbral_operativo"] = umbral
        if umbral.get("alcanzable") is False:
            hallazgos.append(
                Hallazgo(
                    codigo="ADV-UMB-01",
                    severidad="alto",
                    titulo="Umbral operativo no alcanzable",
                    descripcion=umbral.get("motivo")
                    or "El umbral clasifica todas las unidades igual.",
                    evidencia=umbral,
                    ubicacion="engines/statistics/calibration.py:derivar_umbral",
                    riesgo=(
                        "Un umbral degenerado produce sensibilidad o "
                        "especificidad triviales y métricas sin contenido."
                    ),
                    correccion="Derivar el umbral con otro criterio en VALIDATION.",
                    prueba_aceptacion="Tasa de positivos estrictamente entre 0 y 1.",
                    control="umbral",
                )
            )

    return ResultadoControl(
        control="estabilidad_pav_y_umbral",
        veredicto="NO_CUMPLE" if hallazgos else "PASA",
        metricas=metricas,
        hallazgos=hallazgos,
    )


# ---------------------------------------------------------------------------
# Informe consolidado
# ---------------------------------------------------------------------------


def consolidar_informe(
    resultados: Sequence[ResultadoControl],
    *,
    contexto: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Construye el informe adversarial consolidado y decide si bloquea.

    Regla: un solo veredicto ``BLOQUEA`` detiene la congelación del banco.
    """
    hallazgos = [h for r in resultados for h in r.hallazgos]
    por_severidad = Counter(h.severidad for h in hallazgos)
    bloquea = any(r.veredicto == "BLOQUEA" for r in resultados)
    veredicto = (
        "BLOQUEA"
        if bloquea
        else ("NO_CUMPLE" if hallazgos else "PASA")
    )
    return {
        "veredicto": veredicto,
        "congelacion_permitida": veredicto == "PASA",
        "contexto": contexto or {},
        "controles": [r.como_diccionario() for r in resultados],
        "resumen": {
            "n_controles": len(resultados),
            "n_hallazgos": len(hallazgos),
            "por_severidad": dict(por_severidad),
        },
        "hallazgos": [h.como_diccionario() for h in hallazgos],
        "nota": (
            "Un veredicto distinto de PASA impide congelar el banco. Los "
            "hallazgos deben resolverse o justificarse metodológicamente de "
            "forma explícita y versionada antes de ejecutar el experimento."
        ),
    }
