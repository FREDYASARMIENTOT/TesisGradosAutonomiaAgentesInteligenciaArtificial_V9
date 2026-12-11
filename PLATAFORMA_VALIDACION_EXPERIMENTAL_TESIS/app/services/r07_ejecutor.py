"""Ejecutor de las diez etapas de R07.

Orquesta el experimento completo sobre los dos escenarios, manteniéndolos
**separados** en todo artefacto.

    Etapa 1  Unidad analítica
    Etapa 2  Reconstrucción de evidencias
    Etapa 3  Trayectorias institucionales
    Etapa 4  Referencia independiente (oráculo)
    Etapa 5  Cinco jueces
    Etapa 6  Particiones y protocolo
    Etapa 7  Discriminador
    Etapa 8  Calibración y evaluación
    Etapa 9  Incertidumbre y bootstrap
    Etapa 10 Iteración, comparación y selección

Regla de honestidad que el ejecutor hace cumplir
------------------------------------------------

El AUC del escenario institucional **no** se presenta como validación del
algoritmo. Se declara tautológico cuando la referencia usa las mismas evidencias
que el discriminador recibe. El objetivo numérico AUC ≥ 0,90 pertenece
únicamente al benchmark sintético, y solo si supera la prueba de permutación.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Sequence

import numpy as np

from engines.r07.benchmark import evaluar_benchmark_completo
from engines.r07.contratos import (
    ETIQUETA_ESCENARIO_A,
    ETIQUETA_ESCENARIO_B,
    ESTADO_NO_VALIDADO,
    VERSION_NUCLEO_R07,
    EvidenciaR07,
)
from engines.r07.discriminador import (
    comparar_estrategias,
    ajustar_modelo_final,
    hash_modelo,
    predecir,
    validar_constructos,
)
from engines.r07.evaluacion import (
    comparar_recall_at_k,
    evaluar_binario,
    tabla_referencias,
    verificar_separacion_escenarios,
)
from engines.r07.gobernanza import recomendar, resumir_gobernanza, verificar_sin_autoridad_institucional
from engines.r07.jueces_r07 import JUECES, analizar_jueces, ejecutar_jueces
from engines.r07.oraculo import (
    construir_referencia_r07,
    declaracion_oraculo,
    firma_del_oraculo,
    verificar_independencia_temporal_rubrica,
    verificar_invariancia_contrafactual,
)
from engines.r07.protocolo import (
    ActaCiego,
    evaluar_viabilidad,
    particionar_estratificado,
    validacion_cruzada_anidada,
)
from engines.r07.rubrica import declaracion_rubrica, hash_rubrica
from engines.r07.simulacion_r07 import ejecutar_trayectoria, verificar_determinismo
from app.services.r07_adaptador import UnidadInstitucional, filtrar_campos_constantes
from app.services.r07_dataset import construir_dataset, auditar_granularidad


@dataclass(slots=True)
class ResultadoEscenarioA:
    """Resultado del escenario institucional derivado."""

    periodo: str
    salida: dict[str, Any] = field(default_factory=dict)


def _json_seguro(obj: Any) -> Any:
    """Convierte a tipos serializables en JSON, sin perder información."""
    if isinstance(obj, dict):
        return {str(k): _json_seguro(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [_json_seguro(v) for v in obj]
    if isinstance(obj, (np.integer,)):
        return int(obj)
    if isinstance(obj, (np.floating,)):
        return float(obj)
    if isinstance(obj, np.ndarray):
        return obj.tolist()
    if isinstance(obj, (str, int, float, bool)) or obj is None:
        return obj
    return str(obj)


def ejecutar_escenario_a(
    unidades: Sequence[UnidadInstitucional],
    evidencias_por_unidad: dict[str, tuple[EvidenciaR07, ...]],
    *,
    periodo: str,
    fuente: dict[str, Any],
    semilla: int = 20260707,
    n_bootstrap: int = 1000,
    directorio_salida: Path | None = None,
) -> dict[str, Any]:
    """Ejecuta las diez etapas sobre el escenario institucional derivado.

    Devuelve el artefacto completo, con cada paso identificado y separado.
    """
    pasos: dict[str, Any] = {}
    ids = [u.unidad_id for u in unidades]

    # --- ETAPA 1: unidad analítica -----------------------------------------
    ds = construir_dataset(
        unidades, periodo=periodo, fuente=fuente, semilla=semilla
    )
    pasos["PASO_01_UNIDAD_ANALITICA"] = {
        "n_unidades": len(unidades),
        "auditoria_granularidad": auditar_granularidad(unidades),
        "campos": filtrar_campos_constantes(unidades),
        "periodo": periodo,
        "semilla": semilla,
        "hash_dataset": ds.hash_dataset,
    }

    # --- ETAPA 2: reconstrucción de evidencias -----------------------------
    conteo_estados: dict[str, int] = {}
    conteo_tipos: dict[str, int] = {}
    for u in unidades:
        for e in evidencias_por_unidad.get(u.unidad_id, ()):
            conteo_estados[e.estado] = conteo_estados.get(e.estado, 0) + 1
            conteo_tipos[e.tipo] = conteo_tipos.get(e.tipo, 0) + 1
    pasos["PASO_02_EVIDENCIAS"] = {
        "n_evidencias": sum(len(v) for v in evidencias_por_unidad.values()),
        "por_estado": dict(sorted(conteo_estados.items())),
        "por_tipo": dict(sorted(conteo_tipos.items())),
        "n_unidades_con_posterior": sum(
            1
            for u in unidades
            if any(
                e.tipo == "POSTERIOR"
                for e in evidencias_por_unidad.get(u.unidad_id, ())
            )
        ),
        "advertencia": (
            "La ausencia de evidencia no equivale a evidencia negativa. "
            "inscritos y ocupacion son POSTERIORES y no se usan como predictores."
        ),
    }

    # --- ETAPA 3: trayectorias institucionales -----------------------------
    trayectorias: dict[str, Any] = {}
    for u in unidades:
        trayectorias[u.unidad_id] = ejecutar_trayectoria(
            u.unidad_id, evidencias_por_unidad.get(u.unidad_id, ())
        )
    ejemplo = next(iter(evidencias_por_unidad.values()), ())
    det = verificar_determinismo(ejemplo, repeticiones=3) if ejemplo else {}
    decisiones_autoridad: dict[str, int] = {}
    for t in trayectorias.values():
        d = t["decision_autoridad"]
        decisiones_autoridad[d] = decisiones_autoridad.get(d, 0) + 1
    pasos["PASO_03_TRAYECTORIAS"] = {
        "n_trayectorias": len(trayectorias),
        "distribucion_decision_autoridad": dict(sorted(decisiones_autoridad.items())),
        "n_desacuerdos_totales": sum(t["n_desacuerdos"] for t in trayectorias.values()),
        "verificacion_determinismo": det,
        "es_supuesto_umbral": True,
        "advertencia_umbrales": (
            "Los umbrales de apertura del corpus humano son contradictorios "
            "(10 / 85 % / 40 % / 16-25) y no estan jerarquizados. El escenario "
            "adoptado es un SUPUESTO declarado, no una regla vigente."
        ),
    }

    # --- ETAPA 4: referencia independiente ---------------------------------
    referencias = {}
    for u in unidades:
        referencias[u.unidad_id] = construir_referencia_r07(
            evidencias_por_unidad.get(u.unidad_id, ()), unidad_id=u.unidad_id
        )
    y_ref = {k: v.valor_binario for k, v in referencias.items()}
    n_indet = sum(1 for v in referencias.values() if "INDETERMINADO" in v.categoria)
    contrafactual = (
        verificar_invariancia_contrafactual(
            evidencias_por_unidad[unidades[0].unidad_id],
            unidad_id=unidades[0].unidad_id,
        )
        if unidades
        else {}
    )
    # Guarda estructural de temporalidad. Corrige el hallazgo A-01: la version
    # anterior de la prueba contrafactual era ciega al defecto porque perturbaba
    # un nombre fijo que la rubrica nunca leia. Esta comprobacion examina la
    # interseccion entre lo que la rubrica REQUIERE y lo que la fuente marca como
    # POSTERIOR, y ademas perturba cada evidencia requerida.
    temporal: list[dict[str, Any]] = []
    temporal_fallos = 0
    for u in unidades:
        gt = verificar_independencia_temporal_rubrica(
            evidencias_por_unidad.get(u.unidad_id, ())
        )
        temporal.append({"unidad_id": u.unidad_id, "veredicto": gt["veredicto"]})
        if gt["veredicto"] != "PASA":
            temporal_fallos += 1
    auth_vs_ref = sum(
        1
        for uid, r in referencias.items()
        if _decision_a_binario(trayectorias[uid]["decision_autoridad"]) == r.valor_binario
    )
    pasos["PASO_04_REFERENCIA"] = {
        "version_rubrica": declaracion_rubrica()["version"],
        "hash_rubrica": hash_rubrica(),
        "n_referencias": len(referencias),
        "n_positivos": sum(1 for v in y_ref.values() if v == 1),
        "n_negativos": sum(1 for v in y_ref.values() if v == 0),
        "n_indeterminados": n_indet,
        "distribucion_categorias": _contar(r.categoria for r in referencias.values()),
        "incertidumbre_media": round(
            float(np.mean([r.incertidumbre for r in referencias.values()])), 6
        )
        if referencias
        else None,
        "firma_oraculo": firma_del_oraculo(),
        "prueba_contrafactual": contrafactual,
        "verificacion_temporalidad": {
            "n_unidades_verificadas": len(temporal),
            "n_fallos": temporal_fallos,
            "veredicto": "PASA" if temporal_fallos == 0 else "NO_CUMPLE_FUGA_TEMPORAL",
            "detalle_fallos": [t for t in temporal if t["veredicto"] != "PASA"][:20],
            "explicacion": (
                "Ninguna dimension de la rubrica consume evidencia posterior a "
                "la publicacion. La referencia no incorpora hechos que no "
                "existian al decidir. Corrige el hallazgo A-01."
            ),
        },
        "coincidencia_con_decision_autoridad": {
            "n_coincidencias": auth_vs_ref,
            "n_total": len(referencias),
            "tasa": round(auth_vs_ref / len(referencias), 6) if referencias else None,
            "advertencia": (
                "La referencia NO es funcion determinista de la decision de "
                "autoridad. Se publica la tasa de coincidencia para demostrar "
                "que existe discrepancia."
                if auth_vs_ref < len(referencias)
                else "La referencia coincide con la autoridad en todas las "
                     "unidades: la independencia es dudosa y debe auditarse."
            ),
        },
        "pesos_por_constructo": declaracion_rubrica()["pesos_por_constructo"],
    }

    # --- ETAPA 5: cinco jueces ---------------------------------------------
    juicios: dict[str, list[Any]] = {j: [] for j in JUECES}
    for u in unidades:
        res = ejecutar_jueces(u.unidad_id, evidencias_por_unidad.get(u.unidad_id, ()))
        for j, ju in res.items():
            juicios[j].append(ju)
    analisis_j = analizar_jueces(juicios, y_ref)
    pasos["PASO_05_JUECES"] = {
        "analisis": analisis_j,
        "n_juicios": sum(len(v) for v in juicios.values()),
        "nota": (
            "Los jueces no reciben la referencia ni ninguna prediccion. "
            "Ningun juez usa evidencia de uso operativo (C3)."
        ),
    }

    # --- ETAPA 6: particiones y protocolo ----------------------------------
    viabilidad = evaluar_viabilidad([y_ref[u] for u in ids])
    particiones = particionar_estratificado(ids, [y_ref[u] for u in ids], semilla=semilla)
    acta = ActaCiego()
    pasos["PASO_06_PARTICIONES"] = {
        "viabilidad": viabilidad,
        "particiones": particiones,
        "acta_ciego": acta.como_diccionario(),
        "nota": (
            "La particion se hace por unidad analitica. El conjunto ciego se "
            "evaluara UNA sola vez, si el balance lo permite."
        ),
    }

    # --- ETAPA 7: discriminador --------------------------------------------
    # Matriz de caracteristicas: solo jueces, todos de constructo C1/C2.
    X = np.array(
        [[juicios[j][i].probabilidad for j in JUECES] for i in range(len(ids))],
        dtype=float,
    )
    y_arr = np.array([y_ref[u] for u in ids], dtype=int)
    idx_tr = [ids.index(u) for u in particiones["particiones"]["TRAIN"]["unidades"]]
    idx_va = [ids.index(u) for u in particiones["particiones"]["VALIDATION"]["unidades"]]
    idx_te = [ids.index(u) for u in particiones["particiones"]["TEST"]["unidades"]]
    idx_dev = idx_tr + idx_va

    X_dev, y_dev = X[idx_dev], y_arr[idx_dev]
    comparacion = comparar_estrategias(X_dev, y_dev, list(JUECES), semilla=semilla)

    cv_anidada = {"auc_medio": None, "motivo": "No ejecutada por tamano insuficiente."}
    if len(np.unique(y_dev)) > 1 and len(y_dev) >= 20:
        cv_anidada = validacion_cruzada_anidada(X_dev, y_dev, semilla=semilla)

    pasos["PASO_07_DISCRIMINADOR"] = {
        "comparacion_estrategias": comparacion,
        "validacion_cruzada_anidada": cv_anidada,
        "n_caracteristicas": len(JUECES),
        "constructos_permitidos": ["C1", "C2"],
        "filtro_constructo": validar_constructos(
            [], predice_decision_previa=True
        ),
        "nota": (
            "Seleccion SOLO con datos de desarrollo (TRAIN+VALIDATION). El "
            "conjunto ciego no participa en la seleccion."
        ),
    }

    # --- ETAPA 8: calibración y evaluación ---------------------------------
    seleccion = comparacion.get("estrategia_seleccionada")
    evaluacion: dict[str, Any] = {}
    if seleccion:
        mod = ajustar_modelo_final(
            seleccion, X_dev, y_dev, list(JUECES),
            parametros=comparacion["resultados"][seleccion]["parametros"],
            semilla=semilla,
        )
        hash_mod = hash_modelo(mod)
        p_dev = predecir(mod, X_dev, list(JUECES))
        p_te = predecir(mod, X[idx_te], list(JUECES)) if idx_te else np.array([])

        # Referencia minima obligatoria: el mejor juez individual.
        import numpy as _np

        aucs_jueces = [
            (j, analisis_j["por_juez"][j]["correlacion_con_referencia"] or 0.0)
            for j in JUECES
        ]
        idx_mejor_juez = int(_np.argmax([abs(a) for _, a in aucs_jueces]))
        predicciones_dev = {
            seleccion: p_dev,
            "MEJOR_JUEZ_INDIVIDUAL": X_dev[:, idx_mejor_juez],
        }
        tabla_dev = tabla_referencias(y_dev, predicciones_dev, escenario=ETIQUETA_ESCENARIO_A)

        if len(idx_te) and len(np.unique(y_arr[idx_te])) > 1:
            acta.registrar_consumo(
                motivo="Evaluacion final reservada, una sola vez, con el modelo congelado.",
                hash_modelo=hash_mod,
            )
        tabla_te = (
            tabla_referencias(
                y_arr[idx_te], {seleccion: p_te}, escenario=ETIQUETA_ESCENARIO_A
            )
            if len(idx_te) and len(np.unique(y_arr[idx_te])) > 1
            else {"no_calculable": "TEST sin ambas clases o vacio."}
        )
        evaluacion = {
            "estrategia_seleccionada": seleccion,
            "hash_modelo": hash_mod,
            "coeficientes": _json_seguro(mod.get("coeficientes", {})),
            "tabla_desarrollo": tabla_dev,
            "tabla_test": tabla_te,
            "recall_at_10_dev": comparar_recall_at_k(y_dev, p_dev, k=0.10),
        }
    else:
        evaluacion = {"no_calculable": "Ninguna estrategia produjo AUC calculable."}

    pasos["PASO_08_EVALUACION"] = {
        "evaluacion": evaluacion,
        "acta_ciego": acta.como_diccionario(),
        "calibracion_nota": (
            "La calibracion se separa de la discriminacion. Un modelo puede "
            "mejorar Brier, ECE o Log Loss sin mejorar el AUC."
        ),
    }

    # --- ETAPA 9: incertidumbre y bootstrap --------------------------------
    bootstrap: dict[str, Any] = {"no_calculable": "Sin predicciones disponibles."}
    if seleccion and len(idx_dev) > 5:
        from engines.r07.protocolo import _auc_simple

        p_dev_arr = predecir(mod, X_dev, list(JUECES))

        def estadistico(ix: np.ndarray) -> float | None:
            return _auc_simple(y_dev[ix], p_dev_arr[ix])

        from engines.statistics.uncertainty import bootstrap_metrica

        bootstrap = bootstrap_metrica(
            estadistico,
            n=len(y_dev),
            n_replicas=n_bootstrap,
            semilla=semilla,
        )

    pasos["PASO_09_INCERTIDUMBRE"] = {
        "bootstrap_auc_desarrollo": bootstrap,
        "n_replicas": n_bootstrap,
        "unidad_remuestreo": "unidad analitica (no fila)",
        "advertencia": (
            "El bootstrap no constituye validacion externa ni evidencia de "
            "generalizacion. Con muestras pequenas los intervalos son inestables."
        ),
    }

    # --- ETAPA 10: iteración y gobernanza ----------------------------------
    recomendaciones = []
    for i, uid in enumerate(ids):
        p = float(predecir(mod, X[i : i + 1], list(JUECES))[0]) if seleccion else None
        ref = referencias[uid]
        contradicciones = [
            e.nombre
            for e in evidencias_por_unidad.get(uid, ())
            if e.estado == "CONTRADICTORIA" or (e.nombre == "sobrecupo" and e.valor)
        ]
        recomendaciones.append(
            recomendar(
                uid,
                probabilidad=p,
                incertidumbre=ref.incertidumbre,
                evidencias_clave=ref.evidencias_usadas,
                contradicciones=contradicciones,
                reglas_discernimiento=ref.reglas_aplicadas,
                evidencia_evaluable="INDETERMINADO" not in ref.categoria,
            )
        )

    pasos["PASO_10_ITERACION_Y_GOBERNANZA"] = {
        "gobernanza": resumir_gobernanza(recomendaciones),
        "verificacion_sin_autoridad": verificar_sin_autoridad_institucional(recomendaciones),
        "iteraciones_ejecutadas": ["ITERACION_0_LINEA_BASE"],
        "nota": (
            "La comparacion de flujos H-SIM / A-IA / H+A se RETIRA: en R06 la "
            "referencia era funcion determinista de la autoridad, por lo que la "
            "comparacion medía una identidad."
        ),
    }

    resultado = {
        "escenario": ETIQUETA_ESCENARIO_A,
        "periodo": periodo,
        "version_nucleo": VERSION_NUCLEO_R07,
        "estado": ESTADO_NO_VALIDADO,
        "fecha_ejecucion": datetime.now(timezone.utc).isoformat(),
        "semilla": semilla,
        "dataset": ds.como_diccionario(),
        "oraculo": declaracion_oraculo(),
        "pasos": pasos,
        "advertencias": [
            "SIMULACION SOBRE DATOS INSTITUCIONALES DERIVADOS. No es validacion "
            "institucional ni humana real.",
            "El AUC de este escenario NO se presenta como validacion del "
            "algoritmo: la referencia usa las mismas evidencias que el "
            "discriminador recibe, por lo que un AUC alto mide reproducir un "
            "criterio determinista.",
            "El uso operativo (ocupacion) NO se usa como predictor ni como "
            "componente del juicio de calidad.",
            "Las entrevistas del perfil humano son reconstruccion cualitativa "
            "del proceso, no evaluacion de estas unidades.",
        ],
    }
    return _json_seguro(resultado)


def _contar(iterable: Any) -> dict[str, int]:
    d: dict[str, int] = {}
    for x in iterable:
        d[str(x)] = d.get(str(x), 0) + 1
    return dict(sorted(d.items()))


def _decision_a_binario(decision: str) -> int:
    """Traduce la decisión de autoridad a binario, solo para medir discrepancia."""
    positivas = {"APRUEBA", "APRUEBA_CON_OBSERVACIONES"}
    return 1 if decision in positivas else 0


def ejecutar_escenario_b(
    *,
    n_muestras: int = 600,
    semilla: int = 20260707,
    n_permutaciones: int = 100,
) -> dict[str, Any]:
    """Ejecuta el benchmark sintético controlado."""
    res = evaluar_benchmark_completo(
        n_muestras=n_muestras, semilla=semilla, n_permutaciones=n_permutaciones
    )
    res["fecha_ejecucion"] = datetime.now(timezone.utc).isoformat()
    res["version_nucleo"] = VERSION_NUCLEO_R07
    res["estado"] = ESTADO_NO_VALIDADO
    return _json_seguro(res)


def ejecutar_r07_completo(
    unidades: Sequence[UnidadInstitucional],
    evidencias_por_unidad: dict[str, tuple[EvidenciaR07, ...]],
    *,
    periodo: str,
    fuente: dict[str, Any],
    semilla: int = 20260707,
    n_bootstrap: int = 1000,
    n_muestras_benchmark: int = 600,
    n_permutaciones: int = 100,
) -> dict[str, Any]:
    """Ejecuta los dos escenarios manteniéndolos estrictamente separados."""
    a = ejecutar_escenario_a(
        unidades, evidencias_por_unidad,
        periodo=periodo, fuente=fuente, semilla=semilla, n_bootstrap=n_bootstrap,
    )
    b = ejecutar_escenario_b(
        n_muestras=n_muestras_benchmark, semilla=semilla, n_permutaciones=n_permutaciones
    )
    separacion = verificar_separacion_escenarios(a, b)

    return {
        "ronda": "R07",
        "version_nucleo": VERSION_NUCLEO_R07,
        "estado_global": ESTADO_NO_VALIDADO,
        "fecha_ejecucion": datetime.now(timezone.utc).isoformat(),
        "semilla": semilla,
        "escenario_a": a,
        "escenario_b": b,
        "verificacion_separacion": separacion,
        "declaraciones_prohibidas_no_emitidas": [
            "VALIDACION_HUMANA_REAL",
            "VALIDACION_INSTITUCIONAL_REAL",
            "INSTITUCIONALIZADO_VERIFICADO",
            "GENERALIZACION_EMPIRICA_ENTRE_DOMINIOS",
            "SUPERIORIDAD_DE_UN_FLUJO",
            "R07_VALIDADO",
        ],
    }
