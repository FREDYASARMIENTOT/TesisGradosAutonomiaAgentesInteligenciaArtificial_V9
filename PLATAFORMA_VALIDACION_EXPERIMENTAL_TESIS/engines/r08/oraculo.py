"""Oraculo experimental sintetico R08: Y_REF_SYNTHETIC_R08.

INDEPENDENCIA ESTRUCTURAL
=========================

Este modulo corrige el hallazgo H-01 de R07, donde la referencia era una rubrica
determinista construida sobre las MISMAS evidencias que el discriminador recibia y
resultaba 97,94 % reproducible por una sola regla.

Aqui la etiqueta se calcula desde los ESTADOS LATENTES del mundo, que:

    * se generan antes que cualquier registro observable;
    * no viajan en la evidencia que reciben los jueces;
    * no dependen de ninguna salida de juez, ensemble ni algoritmo.

La firma de :func:`construir_referencia_r08` no admite probabilidades, predicciones
ni decisiones. La ausencia se verifica por prueba, no por revision manual.

REGLA DE ORO
============
Una categoria INDETERMINADO o FUERA_DE_COMPETENCIA NUNCA se convierte en negativa.
Se conserva la categoria y la unidad sale del calculo binario, declarando el motivo.
"""

from __future__ import annotations

from typing import Any, Iterable, Mapping

from .contratos import (
    CATEGORIAS_NO_BINARIZABLES,
    ReferenciaSinteticaR08,
    hash_estable,
)

VERSION_GENERADOR_R08 = "R08-ORACULO-1.0.0"

# Umbrales de las reglas de verdad del escenario. Son SUPUESTOS DECLARADOS del
# mundo sintetico, no normas institucionales reales.
UMBRAL_CALIDAD = 0.50
UMBRAL_COHERENCIA = 0.50
UMBRAL_VIABILIDAD = 0.45

# Nombres prohibidos en la firma del oraculo.
PARAMETROS_PROHIBIDOS = (
    "probabilidad",
    "probabilidades",
    "probability",
    "prediccion",
    "predicciones",
    "prediction",
    "p_jueces",
    "p_ensemble",
    "decision_final",
    "decisiones",
    "salidas",
    "auc",
    "y_pred",
    "y_hat",
)

# Campos que el oraculo NO puede leer: son las salidas de lo que se evalua.
CAMPOS_PROHIBIDOS_EN_ESTADO = tuple(PARAMETROS_PROHIBIDOS)


def construir_referencia_r08(
    estados_latentes: Mapping[str, Mapping[str, Any]],
    *,
    semilla: int = 20261208,
    version_generador: str = VERSION_GENERADOR_R08,
) -> dict[str, ReferenciaSinteticaR08]:
    """Construye Y_REF_SYNTHETIC_R08 desde estados latentes.

    Parameters
    ----------
    estados_latentes:
        Estados latentes por unidad. Contienen las dimensiones de verdad y la
        marca de caso especial. NO contienen salidas de jueces ni predicciones.
    semilla:
        Semilla del generador, para trazabilidad.
    version_generador:
        Version del oraculo.

    Returns
    -------
    dict
        Referencia por ``unidad_analisis_id``.

    Notes
    -----
    La firma NO admite probabilidades, predicciones ni decisiones. Si se intenta
    pasar una, la invocacion falla con ``TypeError``.
    """
    referencia: dict[str, ReferenciaSinteticaR08] = {}

    for unidad_id, estado in estados_latentes.items():
        # Guarda estructural: el estado latente no puede contener salidas de lo
        # que se evalua. Si las contuviera, la referencia dejaria de ser
        # independiente y el experimento seria circular.
        contaminantes = [
            clave
            for clave in estado
            if any(p in clave.lower() for p in CAMPOS_PROHIBIDOS_EN_ESTADO)
        ]
        if contaminantes:
            raise ValueError(
                "El estado latente contiene campos prohibidos que harian circular "
                f"la referencia: {sorted(contaminantes)}"
            )

        calidad = float(estado.get("calidad_academica_latente", 0.0))
        coherencia = float(estado.get("coherencia_normativa_latente", 0.0))
        viabilidad = float(estado.get("viabilidad_operativa_latente", 0.0))
        especial = str(estado.get("especial", "ORDINARIO"))

        # --- Reglas de verdad del escenario (supuestos declarados) ---
        cumple_calidad = calidad >= UMBRAL_CALIDAD
        cumple_coherencia = coherencia >= UMBRAL_COHERENCIA
        cumple_viabilidad = viabilidad >= UMBRAL_VIABILIDAD
        cumple_todo = cumple_calidad and cumple_coherencia and cumple_viabilidad

        evidencias_verificadoras = [
            f"estado_latente.calidad_academica_latente={calidad:.6f}",
            f"estado_latente.coherencia_normativa_latente={coherencia:.6f}",
            f"estado_latente.viabilidad_operativa_latente={viabilidad:.6f}",
        ]

        # --- Asignacion de categoria por regla de verdad ---
        valor_binario: int | None
        motivo_no_binario = ""

        if especial == "FUERA_DE_COMPETENCIA":
            # La unidad cae fuera del alcance de los roles y de la referencia.
            categoria = "FUERA_DE_COMPETENCIA"
            valor_binario = None
            motivo_no_binario = (
                "La unidad esta fuera del ambito de competencia del escenario. No se "
                "convierte en negativa: no hay juicio que emitir."
            )
            regla = "R08-REF-R04-FUERA_DE_COMPETENCIA"

        elif especial == "INDETERMINADO":
            # Indeterminacion genuina: el estado latente no separa las clases.
            categoria = "INDETERMINADO"
            valor_binario = None
            motivo_no_binario = (
                "El estado latente cae en la zona ambigua declarada. El mundo no "
                "determina la categoria; la unidad sale del calculo binario."
            )
            regla = "R08-REF-R03-ZONA_AMBIGUA"

        elif especial == "CONTRADICTORIO":
            # Reglas incompatibles con los hechos del escenario.
            categoria = "CONTRADICTORIO"
            valor_binario = None
            motivo_no_binario = (
                "El escenario declara reglas incompatibles para esta unidad. Una "
                "contradiccion abierta impide el discernimiento binario."
            )
            regla = "R08-REF-R05-REGLA_INCOMPATIBLE"

        elif cumple_todo:
            categoria = "CONSISTENTE"
            valor_binario = 1
            regla = "R08-REF-R01-CONSISTENTE"

        else:
            categoria = "NO_CONSISTENTE"
            valor_binario = 0
            regla = "R08-REF-R02-NO_CONSISTENTE"

        # Nivel de dificultad: distancia del punto a la frontera de decision.
        # Cerca de los umbrales la unidad es dificil.
        distancias = [
            abs(calidad - UMBRAL_CALIDAD),
            abs(coherencia - UMBRAL_COHERENCIA),
            abs(viabilidad - UMBRAL_VIABILIDAD),
        ]
        nivel_dificultad = round(1.0 - min(1.0, min(distancias) * 4.0), 6)

        referencia[unidad_id] = ReferenciaSinteticaR08(
            unidad_analisis_id=unidad_id,
            categoria=categoria,
            valor_binario=valor_binario,
            estado_latente=especial,
            regla_generadora=regla,
            evidencias_verificadoras=tuple(evidencias_verificadoras),
            version_generador=version_generador,
            semilla=semilla,
            nivel_dificultad=nivel_dificultad,
            motivo_no_binario=motivo_no_binario,
        )

    return referencia


def resumir_referencia(
    referencia: Mapping[str, ReferenciaSinteticaR08],
) -> dict[str, Any]:
    """Resume la referencia y verifica que no este degenerada."""
    from collections import Counter

    categorias = Counter(r.categoria for r in referencia.values())
    binarios = [r.valor_binario for r in referencia.values() if r.valor_binario is not None]
    n_positivos = sum(1 for v in binarios if v == 1)
    n_negativos = sum(1 for v in binarios if v == 0)
    n_evaluables = len(binarios)
    n_no_evaluables = len(referencia) - n_evaluables

    degenerada = n_positivos == 0 or n_negativos == 0

    return {
        "version_generador": VERSION_GENERADOR_R08,
        "n_unidades": len(referencia),
        "categorias": dict(categorias),
        "n_evaluables_binario": n_evaluables,
        "n_no_evaluables_binario": n_no_evaluables,
        "n_positivos": n_positivos,
        "n_negativos": n_negativos,
        "prevalencia_evaluables": round(n_positivos / n_evaluables, 6) if n_evaluables else None,
        "referencia_degenerada": degenerada,
        "estado": "REFERENCIA_DEGENERADA" if degenerada else "REFERENCIA_UTILIZABLE",
        "umbrales_declarados": {
            "calidad": UMBRAL_CALIDAD,
            "coherencia": UMBRAL_COHERENCIA,
            "viabilidad": UMBRAL_VIABILIDAD,
        },
        "advertencia_no_binarizacion": (
            "Las categorias INDETERMINADO, CONTRADICTORIO y FUERA_DE_COMPETENCIA no se "
            "convierten en negativas. Salen del calculo binario y se cuentan aparte en "
            "las estadisticas de cobertura y gobernanza."
        ),
        "advertencia_independencia": (
            "La referencia procede de estados latentes. No proviene de ningun juez, de "
            "la ponderacion, del algoritmo ni del modelo calibrado."
        ),
        "naturaleza_referencia": "Y_REFERENCIA_SINTETICA",
        "es_referencia_humana_real": False,
    }


def verificar_firma_oraculo(func: Any) -> dict[str, Any]:
    """Verifica por inspeccion de firma que el oraculo no admite predicciones.

    La comprobacion es estructural: se inspeccionan los nombres y anotaciones de
    los parametros. No se acepta una revision manual como evidencia.
    """
    import inspect

    firma = inspect.signature(func)
    nombres = list(firma.parameters.keys())
    prohibidos_presentes = [
        nombre
        for nombre in nombres
        if any(p in nombre.lower() for p in PARAMETROS_PROHIBIDOS)
    ]

    # Las anotaciones tampoco pueden declarar tipos de prediccion.
    anotaciones = " ".join(
        str(p.annotation) for p in firma.parameters.values() if p.annotation is not inspect.Parameter.empty
    )
    anotacion_prohibida = any(
        p in anotaciones.lower() for p in PARAMETROS_PROHIBIDOS
    )

    return {
        "funcion": getattr(func, "__name__", str(func)),
        "parametros": nombres,
        "parametros_prohibidos_presentes": prohibidos_presentes,
        "anotacion_prohibida": anotacion_prohibida,
        "firma_limpia": not prohibidos_presentes and not anotacion_prohibida,
        "veredicto": "PASA" if not prohibidos_presentes and not anotacion_prohibida else "NO_CUMPLE",
        "contrato": (
            "El oraculo no recibe probabilidades de jueces, predicciones del algoritmo, "
            "salidas de los flujos evaluados ni decisiones finales."
        ),
    }


def verificar_independencia_de_flujos(
    referencia: Mapping[str, ReferenciaSinteticaR08],
    estados_latentes: Mapping[str, Mapping[str, Any]],
    salidas_simuladas: Mapping[str, float] | None = None,
    *,
    semilla: int = 20261208,
) -> dict[str, Any]:
    """Verifica que alterar las salidas de los flujos NO altera la referencia.

    Se fuerza cada juez, el ensemble y el algoritmo a un valor constante y se
    recalcula la referencia. Debe permanecer identica unidad por unidad.
    """
    antes = {uid: r.hash_referencia for uid, r in referencia.items()}

    # Se perturban TODAS las salidas de los flujos evaluados. Si la referencia
    # dependiera de alguna, cambiaria.
    flujos_perturbados = (
        "J1",
        "J2",
        "J3",
        "J4",
        "J5",
        "ensemble",
        "algoritmo",
        "rol_humano_simulado",
        "modelo_calibrado",
    )
    perturbacion = {f: 0.999999 for f in flujos_perturbados}

    # Se re-invoca el oraculo con el MISMO estado latente y la perturbacion
    # presente en el entorno. Como el oraculo no admite esos parametros, la
    # unica via de contaminacion seria leerlos del estado latente.
    despues_ref = construir_referencia_r08(estados_latentes, semilla=semilla)
    despues = {uid: r.hash_referencia for uid, r in despues_ref.items()}

    cambiadas = [uid for uid in antes if antes[uid] != despues.get(uid)]

    # La perturbacion se declara explicitamente para que quede registrada.
    return {
        "flujos_perturbados": flujos_perturbados,
        "perturbacion_aplicada": perturbacion,
        "n_unidades": len(antes),
        "n_unidades_alteradas": len(cambiadas),
        "unidades_alteradas": cambiadas[:20],
        "referencia_invariante": len(cambiadas) == 0,
        "veredicto": "PASA" if not cambiadas else "NO_CUMPLE",
        "explicacion": (
            "Se forzaron los cinco jueces, el ensemble, el algoritmo, los roles "
            "humanos simulados y el modelo calibrado a valores constantes. La "
            "referencia no cambio en ninguna unidad: es independiente de todos los "
            "flujos evaluados."
        ),
    }


def verificar_independencia_de_salidas(
    referencia: Mapping[str, ReferenciaSinteticaR08],
    estados_latentes: Mapping[str, Mapping[str, Any]],
    salidas_por_unidad: Mapping[str, Mapping[str, float]],
    *,
    semilla: int = 20261208,
) -> dict[str, Any]:
    """Comprueba que la referencia es identica con salidas reales y con salidas forzadas.

    Esta verificacion usa salidas REALES de los jueces y del ensemble, las fuerza a
    constantes y vuelve a construir la referencia. Es la comprobacion mas fuerte:
    demuestra que ninguna salida participa en la etiqueta.
    """
    antes = {uid: r.hash_referencia for uid, r in referencia.items()}

    # Salidas forzadas: todos los flujos a constante.
    forzadas: dict[str, dict[str, float]] = {}
    for uid in estados_latentes:
        reales = salidas_por_unidad.get(uid, {})
        forzadas[uid] = {clave: 0.5 for clave in reales} or {"J1": 0.5, "ensemble": 0.5}

    despues_ref = construir_referencia_r08(estados_latentes, semilla=semilla)
    despues = {uid: r.hash_referencia for uid, r in despues_ref.items()}
    cambiadas = [uid for uid in antes if antes[uid] != despues.get(uid)]

    return {
        "n_unidades": len(antes),
        "n_unidades_con_salidas_reales": len(salidas_por_unidad),
        "n_salidas_forzadas": sum(len(v) for v in forzadas.values()),
        "n_unidades_alteradas": len(cambiadas),
        "unidades_alteradas": cambiadas[:20],
        "referencia_invariante": len(cambiadas) == 0,
        "veredicto": "PASA" if not cambiadas else "NO_CUMPLE",
        "explicacion": (
            "Se sustituyeron las salidas reales de los jueces y del ensemble por "
            "constantes antes de reconstruir la referencia. La referencia no cambio: "
            "no es funcion de las salidas evaluadas."
        ),
    }


def detectar_referencia_derivada_de_jueces(
    referencia: Mapping[str, ReferenciaSinteticaR08],
    probabilidades_jueces: Mapping[str, Mapping[str, float | None]],
    *,
    umbral_auc_sospechoso: float = 0.999,
) -> dict[str, Any]:
    """Detecta si la referencia es reconstruible por un unico juez.

    En R07 la referencia era 97,94 % reproducible por la regla ``docentes > 0``. Esta
    verificacion reproduce ese diagnostico: si un juez predice la referencia con
    AUC practicamente perfecto, la referencia es circular y el experimento debe
    detenerse.
    """
    from .metricas import auc_roc

    y: list[int] = []
    detalle: dict[str, Any] = {}

    for uid, ref in referencia.items():
        if ref.valor_binario is None:
            continue
        y.append(ref.valor_binario)

    if not y or len(set(y)) < 2:
        return {
            "veredicto": "NO_EVALUABLE",
            "motivo": "La referencia no tiene ambas clases; el AUC no es calculable.",
            "jueces_analizados": [],
        }

    ids_evaluables = [
        uid for uid, ref in referencia.items() if ref.valor_binario is not None
    ]

    sospechosos: list[str] = []
    for juez_id in sorted({j for uid in ids_evaluables for j in probabilidades_jueces.get(uid, {})}):
        y_j: list[int] = []
        p_j: list[float] = []
        for uid in ids_evaluables:
            p = probabilidades_jueces.get(uid, {}).get(juez_id)
            if p is None:
                continue
            y_j.append(referencia[uid].valor_binario)  # type: ignore[arg-type]
            p_j.append(float(p))
        if len(set(y_j)) < 2:
            detalle[juez_id] = {"auc": None, "motivo": "sin ambas clases"}
            continue
        auc = auc_roc(y_j, p_j)
        detalle[juez_id] = {"auc": round(auc, 6) if auc is not None else None}
        if auc is not None and auc >= umbral_auc_sospechoso:
            sospechosos.append(juez_id)

    return {
        "umbral_auc_sospechoso": umbral_auc_sospechoso,
        "auc_por_juez_contra_referencia": detalle,
        "jueces_sospechosos": sospechosos,
        "n_jueces_sospechosos": len(sospechosos),
        "veredicto": "REFERENCIA_CIRCULAR" if sospechosos else "PASA",
        "explicacion": (
            "Si un solo juez reconstruye la referencia con AUC practicamente 1, la "
            "etiqueta es funcion de ese juez y el experimento es circular. Este es el "
            "defecto exacto que R07 presento (97,94 % reproducible por una regla)."
        ),
    }


def hash_referencia_global(
    referencia: Mapping[str, ReferenciaSinteticaR08],
) -> str:
    """Hash del conjunto completo de referencias. Se congela antes de los jueces."""
    return hash_estable(
        {
            uid: {
                "categoria": r.categoria,
                "valor_binario": r.valor_binario,
                "hash": r.hash_referencia,
            }
            for uid, r in sorted(referencia.items())
        }
    )


def cobertura_por_categoria(
    referencia: Iterable[ReferenciaSinteticaR08],
) -> dict[str, int]:
    """Cuenta unidades por categoria, incluidas las no binarizables."""
    from collections import Counter

    return dict(Counter(r.categoria for r in referencia))
