"""Generador completo de entregables R08.

Ejecuta el experimento, y produce:
    * datasets sinteticos (Parquet y CSV);
    * Excel de trazabilidad con 16 hojas;
    * 25 figuras obligatorias;
    * JSON canonico;
    * manifiestos y hashes;
    * diccionario y reglas de agrupacion.

Uso:
    python scripts/generar_entregables_r08.py [--unidades N] [--replicas N]
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
import time
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
if str(RAIZ) not in sys.path:
    sys.path.insert(0, str(RAIZ))

import pandas as pd  # noqa: E402

from engines.r08.exportadores import (  # noqa: E402
    construir_hojas,
    escribir_excel,
    escribir_manifiesto,
)
from engines.r08.figuras import generar_figuras  # noqa: E402
from engines.r08.pipeline import ejecutar_pipeline_r08  # noqa: E402

BASE = RAIZ.parent / "BATCH3_1_ACTUALIZACION_V2" / "SPRINT_05_R08_DISCERNIMIENTO_SINTETICO"
ESCENARIOS = ("A_IDEAL_CONTROLADO", "B_REALISTA_SINTETICO", "C_ADVERSARIAL")


def sha256_archivo(ruta: Path) -> str:
    h = hashlib.sha256()
    with ruta.open("rb") as f:
        for bloque in iter(lambda: f.read(65536), b""):
            h.update(bloque)
    return h.hexdigest()


def guardar_datasets(resultado, base: Path) -> dict[str, str]:
    """Escribe los datasets sinteticos en Parquet y CSV."""
    destino = base / "03_DATASETS"
    destino.mkdir(parents=True, exist_ok=True)
    escenario = resultado.escenario
    rutas: dict[str, str] = {}

    tablas = resultado.tablas

    def _df_unidades() -> pd.DataFrame:
        return pd.DataFrame([u.como_diccionario() for u in tablas["unidades"]])

    def _df_registros() -> pd.DataFrame:
        return pd.DataFrame([r.como_diccionario() for r in tablas["registros_origen"]])

    def _df_relaciones() -> pd.DataFrame:
        return pd.DataFrame(tablas["relaciones_docente"])

    def _df_evidencias() -> pd.DataFrame:
        filas = []
        for uid, evidencias in tablas["evidencias"].items():
            for nombre, ev in evidencias.items():
                filas.append(ev.como_diccionario())
        return pd.DataFrame(filas)

    def _df_decisiones() -> pd.DataFrame:
        filas = []
        for rol_id, lista in tablas["decisiones_roles"].items():
            for d in lista:
                filas.append(d.como_diccionario())
        return pd.DataFrame(filas)

    def _df_probabilidades() -> pd.DataFrame:
        filas = []
        orden = resultado.pasos["PASO_05_JUECES_ARTIFICIALES"]["jueces"]
        probs = tablas["probabilidades_jueces"]
        ref = tablas["referencia"]
        for uid in probs[orden[0]]:
            fila = {"unidad_analisis_id": uid}
            for j in orden:
                fila[j] = probs[j][uid]
            fila["y_ref_synthetic"] = ref[uid].valor_binario
            fila["y_ref_categoria"] = ref[uid].categoria
            filas.append(fila)
        return pd.DataFrame(filas)

    def _df_resultados() -> pd.DataFrame:
        return pd.DataFrame(tablas["tabla_resultados"])

    def _df_trayectoria() -> pd.DataFrame:
        filas = []
        nombres = [
            "PASO_01_UNIDAD_ANALITICA", "PASO_02_EVIDENCIAS",
            "PASO_03_DECISIONES_SIMULADAS", "PASO_04_REFERENCIA_SINTETICA",
            "PASO_05_JUECES_ARTIFICIALES", "PASO_06_PARTICIONES",
            "PASO_07_CALIBRACION_PAV", "PASO_08_EVALUACION_CORP",
            "PASO_09_BOOTSTRAP_AGRUPADO", "PASO_10_ITERACION_GOBERNANZA",
        ]
        fecha = resultado.fecha_ejecucion
        for f in tablas["tabla_resultados"]:
            etapa = f["etapa_alcanzada"]
            for i in range(1, 11):
                alcanzada = i <= etapa
                filas.append({
                    "unidad_analisis_id": f["unidad_analisis_id"],
                    "etapa_alcanzada": i,
                    "nombre_etapa": nombres[i - 1],
                    "fecha_entrada_etapa": fecha,
                    "fecha_salida_etapa": fecha if alcanzada else "",
                    "estado_etapa": "COMPLETADA" if alcanzada else "NO_ALCANZADA",
                    "ultima_etapa_completada": etapa,
                    "motivo_no_avance": "" if alcanzada else (
                        f"Detencion justificada en la etapa {etapa}: "
                        f"categoria de referencia {f['y_ref_categoria']}."
                    ),
                    "resultado_etapa": (
                        "unidad procesada" if alcanzada else "no alcanzada"
                    ),
                    "particion": f["particion"],
                })
        return pd.DataFrame(filas)

    def _df_bootstrap() -> pd.DataFrame:
        boot = resultado.pasos["PASO_09_BOOTSTRAP_AGRUPADO"]["bootstrap_agrupado_asignatura"]
        vector = boot.get("vector_replicas") or {}
        if not vector:
            return pd.DataFrame([{"nota": "vector no conservado"}])
        largo = max(len(v) for v in vector.values())
        datos = {k: v + [None] * (largo - len(v)) for k, v in vector.items()}
        datos["replica"] = list(range(largo))
        return pd.DataFrame(datos)

    conjuntos = {
        "REGISTROS_ORIGEN_R08": _df_registros(),
        "UNIDADES_ANALISIS_R08": _df_unidades(),
        "RELACIONES_UNIDAD_DOCENTE_R08": _df_relaciones(),
        "EVIDENCIAS_R08": _df_evidencias(),
        "DECISIONES_HUMANAS_SIMULADAS_R08": _df_decisiones(),
        "PROBABILIDADES_JUECES_R08": _df_probabilidades(),
        "TRAYECTORIA_10_PASOS_R08": _df_trayectoria(),
        "RESULTADOS_FINALES_R08": _df_resultados(),
        "REPLICAS_BOOTSTRAP_R08": _df_bootstrap(),
    }

    for nombre, df in conjuntos.items():
        ruta_parquet = destino / f"{nombre}.parquet"
        try:
            df.to_parquet(ruta_parquet, index=False)
            rutas[ruta_parquet.name] = sha256_archivo(ruta_parquet)
        except Exception:
            # Si el motor Parquet no esta disponible, se conserva el CSV.
            ruta_csv = destino / f"{nombre}.csv"
            df.to_csv(ruta_csv, index=False, encoding="utf-8")
            rutas[ruta_csv.name] = sha256_archivo(ruta_csv)
            continue
        ruta_csv = destino / f"{nombre}.csv"
        df.to_csv(ruta_csv, index=False, encoding="utf-8")
        rutas[ruta_csv.name] = sha256_archivo(ruta_csv)

    # Muestra de 30 unidades con su linaje, extraida de la salida real.
    df_u = _df_unidades()
    columnas_muestra = [
        "unidad_analisis_id", "periodo", "nivel_formacion", "id_asignatura_sintetico",
        "grupo_sintetico", "n_registros_origen", "n_fuentes", "n_docentes_asignados",
        "n_eventos", "n_evidencias", "n_contradicciones", "n_campos_ausentes",
        "n_duplicados_exactos", "n_duplicados_semanticos", "registros_agrupados",
    ]
    presentes = [c for c in columnas_muestra if c in df_u.columns]
    muestra = df_u[presentes].head(30)
    muestra.to_csv(destino / "MUESTRA_30_UNIDADES_R08.csv", index=False, encoding="utf-8")
    rutas["MUESTRA_30_UNIDADES_R08.csv"] = sha256_archivo(
        destino / "MUESTRA_30_UNIDADES_R08.csv"
    )

    # Manifiesto por dataset.
    for nombre, df in conjuntos.items():
        manifiesto = {
            "dataset": nombre,
            "n_filas": int(len(df)),
            "n_columnas": int(df.shape[1]),
            "columnas": list(df.columns),
            "dataset_kind": "SYNTHETIC",
            "experiment_id": "R08_SYNTHETIC_OFFERING_WORLD",
            "is_real_institutional_record": False,
            "escenario": escenario,
            "advertencia": (
                "Dataset SINTETICO. Ningun registro corresponde a persona u operacion "
                "institucional real."
            ),
        }
        (destino / f"MANIFIESTO_{nombre}.json").write_text(
            json.dumps(manifiesto, ensure_ascii=False, indent=2), encoding="utf-8"
        )

    return rutas


def main() -> int:
    parser = argparse.ArgumentParser(description="Entregables del experimento R08")
    parser.add_argument("--unidades", type=int, default=2000)
    parser.add_argument("--replicas", type=int, default=1000)
    args = parser.parse_args()

    t0 = time.time()
    print("[R08] Generando entregables")

    resultados = {}
    for escenario in ESCENARIOS:
        print(f"[R08] Escenario {escenario} ...", flush=True)
        resultados[escenario] = ejecutar_pipeline_r08(
            escenario=escenario,
            semilla=20261208,
            n_unidades_por_periodo=args.unidades,
            n_replicas_bootstrap=args.replicas,
            conservar_vector_bootstrap=(escenario == "A_IDEAL_CONTROLADO"),
        )

    ideal = resultados["A_IDEAL_CONTROLADO"]
    print("[R08] Datasets ...", flush=True)
    hashes_datasets = guardar_datasets(ideal, BASE)

    # JSON canonico.
    from scripts.ejecutar_r08 import construir_json_canonico

    canonico = construir_json_canonico(resultados)
    destino_json = BASE / "07_EXPORTACIONES"
    destino_json.mkdir(parents=True, exist_ok=True)
    ruta_json = destino_json / "RESULTADOS_EXPERIMENTALES_SINTETICOS_R08.json"
    ruta_json.write_text(json.dumps(canonico, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"[R08] JSON canonico: {ruta_json}")

    print("[R08] Excel de trazabilidad ...", flush=True)
    hojas = construir_hojas(ideal, canonico)
    ruta_excel = destino_json / "TRAZABILIDAD_R08_SINTETICO.xlsx"
    escribir_excel(hojas, ruta_excel)
    print(f"[R08] Excel: {ruta_excel} ({len(hojas)} hojas)")

    print("[R08] Figuras ...", flush=True)
    figuras = generar_figuras(canonico, ideal.tablas, BASE / "06_GRAFICAS")
    print(f"[R08] Figuras generadas: {len(figuras)}")

    # Manifiesto maestro con hashes reales.
    artefactos = dict(hashes_datasets)
    artefactos[ruta_json.name] = sha256_archivo(ruta_json)
    artefactos[ruta_excel.name] = sha256_archivo(ruta_excel)
    for figura in figuras:
        ruta_fig = BASE / "06_GRAFICAS" / figura["archivo"]
        if ruta_fig.exists():
            artefactos[figura["archivo"]] = sha256_archivo(ruta_fig)

    ruta_manifiesto = destino_json / "MANIFIESTO_UNIDADES_R08.json"
    escribir_manifiesto(
        ruta_manifiesto, resultado=ideal, canonico=canonico, artefactos=artefactos
    )
    (destino_json / "INDICE_FIGURAS_R08.json").write_text(
        json.dumps(figuras, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    print(f"\n[R08] Completado en {time.time() - t0:.1f}s")
    print(f"[R08] Artefactos con hash: {len(artefactos)}")
    print("\n[R08] === VEREDICTOS (senal de decision = p_calibrada) ===")
    for nombre, info in canonico["comparacion_escenarios"].items():
        print(
            f"  {nombre:24s} {info['estado']:40s} "
            f"auc_crudo={info['auc_roc']:.4f} "
            f"auc_cal={info['auc_roc_senal_calibrada']:.4f} "
            f"ba={info['balanced_accuracy']:.4f} "
            f"mf1={info['macro_f1']:.4f} "
            f"mcc={info['mcc']:.4f}"
        )
    print(
        "  Umbral seleccionado en desarrollo sobre p_calibrada; "
        "las metricas de decision usan p_decision = p_calibrada."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
