"""Ejemplo numerico verificable de la cadena probabilistica R08.

Extrae una unidad REAL de la ejecucion sintetica, recalcula cada paso de la cadena
y verifica que los valores coinciden con los publicados.

Cadena que verifica:
    p_raw -> p_modelo -> p_calibrada -> p_decision -> accion

Uso:
    python scripts/ejemplo_numerico_r08.py [--unidad UID]
"""

from __future__ import annotations

import argparse
import csv
import json
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
if str(RAIZ) not in sys.path:
    sys.path.insert(0, str(RAIZ))

BASE = RAIZ.parent / "BATCH3_1_ACTUALIZACION_V2" / "SPRINT_05_R08_DISCERNIMIENTO_SINTETICO"
DATOS = BASE / "03_DATASETS"
EXPORT = BASE / "07_EXPORTACIONES"

UNIDAD_POR_DEFECTO = "2026-1S::ASIG_PRE_0000::G01"
SALIDA = BASE / "10_PRESENTACION" / "EJEMPLO_NUMERICO_R08.json"


def _leer_csv(nombre: str) -> list[dict]:
    ruta = DATOS / nombre
    if not ruta.exists():
        return []
    with ruta.open(encoding="utf-8") as f:
        return list(csv.DictReader(f))


def _f(valor: str | None) -> float | None:
    if valor is None or valor == "":
        return None
    try:
        return float(valor)
    except ValueError:
        return None


def _sigmoide(x: float) -> float:
    if x >= 0:
        return 1.0 / (1.0 + pow(2.718281828459045, -x))
    z = pow(2.718281828459045, x)
    return z / (1.0 + z)


def construir_ejemplo(unidad_id: str) -> dict:
    """Construye el ejemplo verificable para una unidad."""
    resultados = _leer_csv("RESULTADOS_FINALES_R08.csv")
    fila = next((r for r in resultados if r["unidad_analisis_id"] == unidad_id), None)
    if fila is None:
        disponibles = [r["unidad_analisis_id"] for r in resultados[:10]]
        raise SystemExit(
            f"No se encontro la unidad {unidad_id}. Ejemplos disponibles: {disponibles}"
        )

    registros = [
        r for r in _leer_csv("REGISTROS_ORIGEN_R08.csv")
        if r["unidad_analisis_id"] == unidad_id
    ]
    evidencias = [
        e for e in _leer_csv("EVIDENCIAS_R08.csv")
        if e["evidencia_id"].startswith(unidad_id)
    ]
    relaciones = [
        r for r in _leer_csv("RELACIONES_UNIDAD_DOCENTE_R08.csv")
        if r["unidad_analisis_id"] == unidad_id
    ]
    decisiones_roles = [
        d for d in _leer_csv("DECISIONES_HUMANAS_SIMULADAS_R08.csv")
        if d["unidad_analisis_id"] == unidad_id
    ]
    unidades = [
        u for u in _leer_csv("UNIDADES_ANALISIS_R08.csv")
        if u["unidad_analisis_id"] == unidad_id
    ]

    # --- Etapa 1: p_raw (probabilidades originales de los cinco jueces) ---
    orden = ["j1", "j2", "j3", "j4", "j5"]
    nombres_juez = {
        "j1": "J1 · Identificación del contenido",
        "j2": "J2 · Procedencia y trazabilidad",
        "j3": "J3 · Relaciones y coherencia",
        "j4": "J4 · Condiciones normativas",
        "j5": "J5 · Temporalidad y gobernanza",
    }
    p_raw = {j: _f(fila.get(f"p_{j}")) for j in orden}
    pesos = {j: _f(fila.get(f"w_{j}")) for j in orden}

    # --- Etapa 2: p_modelo (combinacion convexa) ---
    contribuciones = {
        j: (pesos[j] * p_raw[j]) if (pesos[j] is not None and p_raw[j] is not None) else None
        for j in orden
    }
    suma_contribuciones = sum(v for v in contribuciones.values() if v is not None)
    p_modelo_calculada = suma_contribuciones
    p_modelo_publicada = _f(fila.get("p_ensemble_raw"))

    # --- Etapa 3: p_calibrada ---
    p_calibrada_publicada = _f(fila.get("p_ensemble_calibrated"))

    # --- Etapa 4: decision ---
    canonical = json.loads(
        (EXPORT / "RESULTADOS_EXPERIMENTALES_SINTETICOS_R08.json").read_text(encoding="utf-8")
    )
    pasos_a = canonical["escenarios"]["A_IDEAL_CONTROLADO"]["pasos"]
    umbral = _f(str(pasos_a["PASO_08_EVALUACION_CORP"]["umbral_decision"]["umbral_seleccionado"]))
    calibrador = pasos_a["PASO_07_CALIBRACION_PAV"]["calibrador_ensemble"]

    # Bloque isotonico que contiene a p_modelo.
    bloque_aplicado = None
    if p_modelo_publicada is not None:
        for b in calibrador["bloques"]:
            if b["corte_inferior"] <= p_modelo_publicada <= b["corte_superior"]:
                bloque_aplicado = b
                break

    gobernanza = pasos_a["PASO_10_ITERACION_GOBERNANZA"]["gobernanza"]
    banda = gobernanza["banda_indiferencia"]

    decision = fila.get("decision_discernimiento")
    hitl = fila.get("requiere_hitl")

    # Verificaciones de coherencia.
    #
    # Nota sobre la tolerancia de los pesos: la tabla de resultados publica los
    # pesos redondeados a 8 decimales, por lo que su suma puede desviarse del 1
    # exacto en el orden de 1e-8. La tolerancia refleja la precision PUBLICADA,
    # no una holgura arbitraria. El JSON canonico conserva los pesos sin redondear
    # y alli la suma es exactamente 1.
    suma_pesos_publicada = sum(w for w in pesos.values() if w is not None)
    tolerancia_pesos = 1e-6

    verificaciones = {
        "p_modelo_calculada_coincide_con_publicada": (
            p_modelo_calculada is not None
            and p_modelo_publicada is not None
            and abs(p_modelo_calculada - p_modelo_publicada) < 1e-6
        ),
        "suma_de_pesos_es_uno": abs(suma_pesos_publicada - 1.0) < tolerancia_pesos,
        "todas_las_probabilidades_en_rango": all(
            p is None or 0.0 <= p <= 1.0 for p in p_raw.values()
        ),
        "bloque_isotonico_identificado": bloque_aplicado is not None,
        "p_calibrada_coincide_con_frecuencia_del_bloque": (
            bloque_aplicado is not None
            and p_calibrada_publicada is not None
            and abs(bloque_aplicado["frecuencia_observada"] - p_calibrada_publicada) < 1e-6
        ),
        "evidencia_posterior_excluida": any(
            e["tipo"] == "POSTERIOR" for e in evidencias
        )
        and not any(
            e["tipo"] == "POSTERIOR" and e["estado"] != "POSTERIOR" for e in evidencias
        ),
    }

    return {
        "documento": "EJEMPLO_NUMERICO_CADENA_PROBABILISTICA_R08",
        "unidad_analisis_id": unidad_id,
        "nombre_didactico": "CALCULO_I_SIM",
        "naturaleza": "EJEMPLO_VERIFICABLE_SOBRE_EJECUCION_SINTETICA",
        "advertencia": (
            "Todos los valores provienen de una ejecucion SINTETICA reproducible. No son "
            "datos institucionales ni evaluacion humana real."
        ),
        "identidad_unidad": {
            "unidad_analisis_id": unidad_id,
            "periodo": fila.get("periodo"),
            "id_asignatura_sintetico": fila.get("id_asignatura_sintetico"),
            "nivel_formacion": fila.get("nivel_formacion"),
            "docente_sintetico_id": fila.get("docente_sintetico_id"),
            "hash_unidad_consolidada": fila.get("hash_unidad_consolidada"),
            "n_registros_origen": unidades[0]["n_registros_origen"] if unidades else None,
        },
        "registros_origen": [
            {
                "tipo_fuente": r["tipo_fuente"],
                "nombre_campo": r["nombre_campo"],
                "valor": r["valor"],
                "temporalidad": r["temporalidad"],
                "procedencia": r["procedencia"],
            }
            for r in registros
        ],
        "evidencias": [
            {
                "nombre": e["nombre"],
                "valor": e["valor"],
                "tipo": e["tipo"],
                "estado": e["estado"],
                "es_predictora": e["tipo"] == "PREVIA" and e["estado"] != "AUSENTE",
            }
            for e in evidencias
        ],
        "relaciones_docente": [
            {"docente_sintetico_id": r["docente_sintetico_id"], "rol": r["rol_docente"]}
            for r in relaciones
        ],
        "decisiones_roles_simulados": [
            {
                "rol_id": d["rol_id"],
                "probabilidad_estimada": _f(d["probabilidad_estimada"]),
                "decision": d["decision"],
                "naturaleza": d.get("naturaleza"),
            }
            for d in decisiones_roles
        ],
        "cadena_probabilistica": {
            "etapa_1_p_raw": {
                "descripcion": "Probabilidad original de cada juez sobre el mismo evento objetivo.",
                "evento_objetivo": (
                    "Y = 1 si la unidad cumple los criterios de consistencia del escenario."
                ),
                "valores": p_raw,
                "nombres_juez": nombres_juez,
            },
            "etapa_2_p_modelo": {
                "descripcion": (
                    "Combinacion convexa de los cinco jueces: p_modelo = suma(w_j * p_j), "
                    "con w_j >= 0 y suma(w_j) = 1."
                ),
                "pesos": pesos,
                "contribuciones": contribuciones,
                "suma_pesos": suma_pesos_publicada,
                "tolerancia_suma_pesos": tolerancia_pesos,
                "nota_precision": (
                    "Los pesos se publican redondeados a 8 decimales en la tabla de "
                    "resultados; el JSON canonico los conserva sin redondear."
                ),
                "p_modelo_calculada": p_modelo_calculada,
                "p_modelo_publicada": p_modelo_publicada,
            },
            "etapa_3_p_calibrada": {
                "descripcion": (
                    "Probabilidad calibrada por regresion isotonica PAV, ajustada SOLO con "
                    "TRAIN. Responde: si el modelo anuncia 0,80, ocurre en ~80 por ciento."
                ),
                "particion_ajuste": calibrador["particion_ajuste"],
                "n_ajuste": calibrador["n_ajuste"],
                "n_bloques": calibrador["n_bloques"],
                "monotono": calibrador["es_monotono"],
                "hash_calibrador": calibrador["hash_calibrador"],
                "bloque_aplicado": bloque_aplicado,
                "p_calibrada": p_calibrada_publicada,
            },
            "etapa_4_p_decision": {
                "descripcion": (
                    "Probabilidad usada por la gobernanza. Un umbral convierte una "
                    "probabilidad en una ACCION; no es una nueva probabilidad."
                ),
                "regla": "p_decision = p_calibrada",
                "umbral": umbral,
                "umbral_origen": pasos_a["PASO_08_EVALUACION_CORP"]["umbral_decision"]["particion_ajuste"],
                "criterio_umbral": pasos_a["PASO_08_EVALUACION_CORP"]["umbral_decision"]["criterio"],
                "banda_indiferencia": banda,
                "decision": decision,
                "decision_hitl": (
                    "DEVOLVER_PARA_AJUSTE"
                    if p_calibrada_publicada is not None and umbral is not None
                    and p_calibrada_publicada < banda[0]
                    else "REQUIERE_REVISION_HUMANA"
                    if p_calibrada_publicada is not None and umbral is not None
                    and banda[0] <= p_calibrada_publicada <= banda[1]
                    else "APOYAR_PUBLICACION"
                ),
                "requiere_hitl": hitl,
            },
        },
        "referencia_comparacion": {
            "y_ref_synthetic": _f(fila.get("y_ref_synthetic")),
            "y_ref_categoria": fila.get("y_ref_categoria"),
            "origen": (
                "Estados latentes del escenario sintetico. NO proviene de ningun juez ni "
                "del algoritmo."
            ),
            "es_referencia_humana_real": False,
            "coincide_con_la_decision": (
                (_f(fila.get("y_ref_synthetic")) == 1 and decision == "CONSISTENTE")
                or (_f(fila.get("y_ref_synthetic")) == 0 and decision == "NO_CONSISTENTE")
            ),
        },
        "metricas_globales_test": {
            "n_evaluables": pasos_a["PASO_08_EVALUACION_CORP"]["metricas_test_ensemble_crudo"]["n"],
            "auc_roc": pasos_a["PASO_08_EVALUACION_CORP"]["metricas_test_ensemble_crudo"]["auc_roc"],
            "balanced_accuracy": pasos_a["PASO_08_EVALUACION_CORP"]["metricas_test_ensemble_crudo"]["balanced_accuracy"],
            "macro_f1": pasos_a["PASO_08_EVALUACION_CORP"]["metricas_test_ensemble_crudo"]["macro_f1"],
            "advertencia": "Un acierto individual no es evidencia de validez del sistema.",
        },
        "verificaciones": verificaciones,
        "todas_las_verificaciones_pasan": all(verificaciones.values()),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Ejemplo numerico de la cadena R08")
    parser.add_argument("--unidad", default=UNIDAD_POR_DEFECTO)
    args = parser.parse_args()

    ejemplo = construir_ejemplo(args.unidad)
    SALIDA.parent.mkdir(parents=True, exist_ok=True)
    SALIDA.write_text(json.dumps(ejemplo, ensure_ascii=False, indent=2), encoding="utf-8")

    c = ejemplo["cadena_probabilistica"]
    print(f"[EJEMPLO] Unidad: {ejemplo['unidad_analisis_id']}")
    print(f"[EJEMPLO] Registros de origen: {len(ejemplo['registros_origen'])}")
    print(f"[EJEMPLO] Evidencias: {len(ejemplo['evidencias'])}")
    print()
    print("[EJEMPLO] --- CADENA PROBABILISTICA ---")
    for j, v in c["etapa_1_p_raw"]["valores"].items():
        print(f"  p_raw[{j}]        = {v:.6f}")
    print(f"  suma de pesos      = {c['etapa_2_p_modelo']['suma_pesos']:.8f}")
    print(f"  p_modelo           = {c['etapa_2_p_modelo']['p_modelo_calculada']:.6f}")
    print(f"  p_calibrada        = {c['etapa_3_p_calibrada']['p_calibrada']:.6f}")
    print(f"  umbral             = {c['etapa_4_p_decision']['umbral']:.6f}")
    print(f"  p_decision         = p_calibrada")
    print(f"  decision           = {c['etapa_4_p_decision']['decision']}")
    print(f"  decision_hitl      = {c['etapa_4_p_decision']['decision_hitl']}")
    print()
    print(f"[EJEMPLO] Referencia: {ejemplo['referencia_comparacion']['y_ref_categoria']}"
          f" (coincide: {ejemplo['referencia_comparacion']['coincide_con_la_decision']})")
    print()
    print("[EJEMPLO] --- VERIFICACIONES ---")
    for nombre, ok in ejemplo["verificaciones"].items():
        print(f"  {'PASA ' if ok else 'FALLA'} {nombre}")
    print()
    print(f"[EJEMPLO] Todas pasan: {ejemplo['todas_las_verificaciones_pasan']}")
    print(f"[EJEMPLO] Salida: {SALIDA}")
    return 0 if ejemplo["todas_las_verificaciones_pasan"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
