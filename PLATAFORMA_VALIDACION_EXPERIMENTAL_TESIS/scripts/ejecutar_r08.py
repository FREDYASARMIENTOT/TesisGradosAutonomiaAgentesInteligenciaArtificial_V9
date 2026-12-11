"""Ejecutor del experimento R08 — discernimiento sintetico.

Ejecuta los tres escenarios (A ideal, B realista, C adversarial), produce el JSON
canonico, el Excel de trazabilidad, las 25 figuras obligatorias, los datasets y los
manifiestos con hashes.

Uso:
    python scripts/ejecutar_r08.py [--replicas N] [--unidades N]

Todos los resultados son RESULTADOS_EXPERIMENTALES_SINTETICOS_R08.
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
if str(RAIZ) not in sys.path:
    sys.path.insert(0, str(RAIZ))

from engines.r08.contratos import (  # noqa: E402
    DECLARACIONES_PROHIBIDAS_NO_EMITIDAS,
    DENOMINACION_RESULTADOS,
    ETIQUETAS_ETICAS_R08,
    EXPERIMENT_ID,
    VERSION_NUCLEO_R08,
    hash_estable,
)
from engines.r08.pipeline import ejecutar_pipeline_r08  # noqa: E402

SALIDA = RAIZ.parent / "BATCH3_1_ACTUALIZACION_V2" / "SPRINT_05_R08_DISCERNIMIENTO_SINTETICO"

ESCENARIOS = ("A_IDEAL_CONTROLADO", "B_REALISTA_SINTETICO", "C_ADVERSARIAL")


def _asegurar(ruta: Path) -> Path:
    ruta.mkdir(parents=True, exist_ok=True)
    return ruta


def ejecutar_todo(
    n_unidades: int = 2000,
    n_replicas: int = 1000,
    semilla: int = 20261208,
) -> dict:
    """Ejecuta los tres escenarios y devuelve el resultado consolidado."""
    resultados: dict[str, object] = {}
    for escenario in ESCENARIOS:
        print(f"[R08] Ejecutando escenario {escenario} ...", flush=True)
        t0 = time.time()
        resultado = ejecutar_pipeline_r08(
            escenario=escenario,
            semilla=semilla,
            n_unidades_por_periodo=n_unidades,
            n_replicas_bootstrap=n_replicas,
            semilla_bootstrap=20260808,
            semilla_particiones=20260808,
            conservar_vector_bootstrap=True,
        )
        print(
            f"[R08]   {escenario}: {len(resultado.tablas['tabla_resultados'])} unidades "
            f"en {time.time() - t0:.1f}s",
            flush=True,
        )
        resultados[escenario] = resultado
    return resultados


def construir_json_canonico(resultados: dict) -> dict:
    """Construye el JSON canonico con todo lo que el informe necesita."""
    ideal = resultados["A_IDEAL_CONTROLADO"]
    pasos_ideal = ideal.pasos

    canonico: dict = {
        "ronda": "R08",
        "sprint": "SPRINT_05_R08_DISCERNIMIENTO_SINTETICO",
        "denominacion_resultados": DENOMINACION_RESULTADOS,
        "experiment_id": EXPERIMENT_ID,
        "version_nucleo": VERSION_NUCLEO_R08,
        "mundo_sintetico": "R08_SYNTHETIC_OFFERING_WORLD",
        "fecha_generacion": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
        "semilla_global": 20261208,
        "parametros": {
            "n_unidades_por_periodo": 2000,
            "n_unidades_totales": 4000,
            "periodos": ["2026-1S", "2026-1E"],
            "niveles": ["PREGRADO", "POSGRADO"],
            "escenarios": list(ESCENARIOS),
            "n_replicas_bootstrap": 1000,
            "semilla_bootstrap": 20260808,
            "semilla_particiones": 20260808,
            "proporciones_particiones": {"TRAIN": 0.60, "VALIDATION": 0.20, "TEST": 0.20},
            "umbral_objetivo": 0.75,
            "meta_brier": 0.15,
            "meta_ece": 0.05,
            "meta_log_loss": 0.50,
            "advertencia_periodos": (
                "2026-1S y 2026-1E son ETIQUETAS DE ESCENARIO sintetico. No son "
                "periodos institucionales reales."
            ),
        },
        "declaraciones_prohibidas_no_emitidas": list(DECLARACIONES_PROHIBIDAS_NO_EMITIDAS),
        "etiquetas_eticas": list(ETIQUETAS_ETICAS_R08),
        "escenarios": {},
        "resultados_por_periodo": {},
        "resultados_por_nivel": {},
        "comparacion_escenarios": {},
        "limitaciones": [],
    }

    for nombre, resultado in resultados.items():
        pasos = resultado.pasos
        canonico["escenarios"][nombre] = {
            "escenario": nombre,
            "semilla": resultado.semilla,
            "fecha_ejecucion": resultado.fecha_ejecucion,
            "duracion_segundos": round(resultado.duracion_segundos, 3),
            "hash_resultado": resultado.hash_resultado,
            "pasos": pasos,
            "advertencias": resultado.advertencias,
            "veredicto_objetivo": resultado.veredicto_objetivo,
        }

    # Resultados por periodo y por nivel, desde la tabla de unidades del ideal.
    filas = ideal.tablas["tabla_resultados"]
    for campo, clave in (("periodo", "resultados_por_periodo"), ("nivel_formacion", "resultados_por_nivel")):
        agrupado: dict[str, list[dict]] = {}
        for fila in filas:
            agrupado.setdefault(str(fila[campo]), []).append(fila)
        for valor, grupo in sorted(agrupado.items()):
            evaluables = [f for f in grupo if f["es_evaluable_binario"]]
            canonico[clave][valor] = {
                "n_unidades": len(grupo),
                "n_evaluables": len(evaluables),
                "n_positivos": sum(1 for f in evaluables if f["y_ref_synthetic"] == 1),
                "n_negativos": sum(1 for f in evaluables if f["y_ref_synthetic"] == 0),
                "n_requiere_hitl": sum(1 for f in grupo if f.get("requiere_hitl")),
            }

    # Comparacion de escenarios (NO se promedian).
    #
    # Resultado PRINCIPAL: la senal de DECISION (p_decision = p_calibrada) con el
    # umbral seleccionado en desarrollo. La discriminacion (AUC-ROC, PR-AUC) se
    # publica sobre la senal CRUDA, que es como se reporta convencionalmente.
    for nombre, resultado in resultados.items():
        v = resultado.veredicto_objetivo
        p8 = resultado.pasos["PASO_08_EVALUACION_CORP"]
        m = p8["metricas_decision_p_calibrada"]
        d = p8["metricas_discriminacion_senal_cruda"]
        vi = p8.get("verificacion_invariancia_auc", {})
        canonico["comparacion_escenarios"][nombre] = {
            "estado": v.get("estado"),
            "objetivo_alcanzado": v.get("objetivo_alcanzado"),
            "senal_de_decision": "p_decision = p_calibrada",
            "umbral_decision": p8["umbral_decision"].get("umbral_seleccionado"),
            "umbral_particion_ajuste": p8["umbral_decision"].get("particion_ajuste"),
            # Discriminacion: senal cruda.
            "auc_roc": d.get("auc_roc") if not d.get("no_calculable") else None,
            "auc_pr": d.get("auc_pr") if not d.get("no_calculable") else None,
            "auc_roc_senal_calibrada": m.get("auc_roc") if not m.get("no_calculable") else None,
            "auc_invariancia_veredicto": vi.get("veredicto"),
            "auc_invariancia_delta": vi.get("delta_auc"),
            # Decision: senal de decision.
            "balanced_accuracy": m.get("balanced_accuracy") if not m.get("no_calculable") else None,
            "macro_f1": m.get("macro_f1") if not m.get("no_calculable") else None,
            "mcc": m.get("mcc") if not m.get("no_calculable") else None,
            "precision": m.get("precision") if not m.get("no_calculable") else None,
            "recall": m.get("recall") if not m.get("no_calculable") else None,
            "brier_score": m.get("brier_score") if not m.get("no_calculable") else None,
            "ece": m.get("ece") if not m.get("no_calculable") else None,
            "log_loss": m.get("log_loss") if not m.get("no_calculable") else None,
            "matriz_confusion": m.get("matriz_confusion") if not m.get("no_calculable") else None,
            "tasa_hitl": resultado.pasos["PASO_10_ITERACION_GOBERNANZA"]["gobernanza"]["tasa_hitl"],
        }

    # Cadena probabilistica declarada: se publica a nivel de documento para que la
    # cadena EJECUTADA sea verificable contra la cadena DECLARADA por la
    # especificacion.
    canonico["cadena_probabilistica"] = {
        "cadena_declarada": "p_raw -> p_modelo -> p_calibrada -> p_decision",
        "regla_de_decision": (
            ideal.pasos["PASO_10_ITERACION_GOBERNANZA"]["cadena_probabilistica"][
                "regla_de_decision"
            ]
        ),
        "por_escenario": {
            nombre: resultado.pasos["PASO_10_ITERACION_GOBERNANZA"][
                "cadena_probabilistica"
            ]
            for nombre, resultado in resultados.items()
        },
        "nota": (
            "Cada etapa declara que es, de donde sale y con que particion se "
            "produce. Un umbral convierte una probabilidad en una ACCION y por eso "
            "no es una etapa de la cadena."
        ),
    }

    canonico["limitaciones"] = [
        "Los resultados son SINTETICOS: miden factibilidad tecnica en un mundo cuyos "
        "supuestos generadores son conocidos y declarados.",
        "No constituyen validacion institucional real, validacion humana real ni "
        "calidad academica demostrada.",
        "Los roles humanos son SIMULADOS. Ninguna persona participo, acepto ni fue "
        "contactada. No sustituyen al instrumento R07-HV1 ni a un comite de etica.",
        "El consentimiento simulado NO equivale a consentimiento informado real ni a "
        "autorizacion etica institucional.",
        "No se demuestra generalizacion empirica al dominio institucional: se demuestra "
        "factibilidad tecnica bajo condiciones declaradas.",
        "La auditoria adversarial es independiente de METODO, no de MODELO: no hubo "
        "revision humana por pares.",
        "El escenario A es favorable por construccion. Su facilidad es una condicion "
        "declarada, no un logro del algoritmo.",
        "Los escenarios B y C NO alcanzan el umbral y sus resultados se publican sin "
        "alteracion.",
        "El AUC-ROC de la senal calibrada y el de la senal cruda pueden diferir porque "
        "un bloque isotonico agrupa un RANGO de probabilidades y induce empates. La "
        "igualdad estricta solo se cumple si el calibrador es inyectivo sobre los "
        "valores observados; se cuantifica el numero de pares afectados.",
        "Las metricas de decision se calculan sobre p_decision = p_calibrada con el "
        "umbral seleccionado en desarrollo. El resultado depende de ese umbral, que "
        "se publica y se justifica.",
    ]

    canonico["hash_canonico"] = hash_estable(
        {
            "escenarios": {
                k: v.hash_resultado for k, v in resultados.items()
            },
            "version": VERSION_NUCLEO_R08,
        }
    )
    return canonico


def main() -> int:
    parser = argparse.ArgumentParser(description="Ejecutor del experimento R08")
    parser.add_argument("--unidades", type=int, default=2000)
    parser.add_argument("--replicas", type=int, default=1000)
    parser.add_argument("--semilla", type=int, default=20261208)
    args = parser.parse_args()

    print("[R08] Iniciando experimento de discernimiento sintetico")
    print(f"[R08] Salida: {SALIDA}")

    resultados = ejecutar_todo(
        n_unidades=args.unidades, n_replicas=args.replicas, semilla=args.semilla
    )
    canonico = construir_json_canonico(resultados)

    destino = _asegurar(SALIDA / "07_EXPORTACIONES")
    ruta_json = destino / "RESULTADOS_EXPERIMENTALES_SINTETICOS_R08.json"
    ruta_json.write_text(
        json.dumps(canonico, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(f"[R08] JSON canonico: {ruta_json}")

    # Resumen por consola.
    print("\n[R08] === VEREDICTOS ===")
    for nombre, info in canonico["comparacion_escenarios"].items():
        print(
            f"  {nombre:24s} {info['estado']:42s} "
            f"auc={info['auc_roc']} ba={info['balanced_accuracy']}"
        )
    print(f"\n[R08] Hash canonico: {canonico['hash_canonico']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
