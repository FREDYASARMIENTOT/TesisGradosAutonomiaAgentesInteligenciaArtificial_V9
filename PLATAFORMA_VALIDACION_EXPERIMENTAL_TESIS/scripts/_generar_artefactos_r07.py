"""Genera los artefactos publicables de R07 a partir de los JSON de ejecucion.

Emite por stdout, con marcadores, el contenido de cada archivo de salida. El
agente los persiste por su propio canal de escritura, que si tiene acceso a la
carpeta del sprint. El contenido no se altera: esta funcion solo da formato.

Artefactos:
  04_RESULTADOS/R07_<periodo>/RESULTADO_R07_<periodo>.json   (JSON completo)
  03_DATASETS/R07_<periodo>/MANIFIESTO_DATASET_R07.json      (manifiesto)
  06_GRAFICAS/R07_<periodo>/datos_graficas.json              (series para graficas)
  07_EXPORTACIONES/R07_<periodo>/tabla_trazabilidad.json     (tabla por unidad)
"""
from __future__ import annotations

import argparse
import json
import os
import sys


def manifiesto(d: dict) -> dict:
    """Manifiesto de reproducibilidad exigido por el diseno de R07."""
    a = d["escenario_a"]
    ds = a["dataset"]
    e8 = a["pasos"]["PASO_08_EVALUACION"]["evaluacion"]
    return {
        "ronda": "R07",
        "periodo": a["periodo"],
        "version_nucleo": d["version_nucleo"],
        "estado": d["estado_global"],
        "git_sha": _git_sha(),
        "rama": _git_rama(),
        "python": sys.version.split()[0],
        "semilla": d["semilla"],
        "comando": (
            f"python scripts/ejecutar_r07.py --periodo {a['periodo']} "
            "--n-unidades 100 --n-bootstrap 300 --n-benchmark 400 "
            "--n-permutaciones 30"
        ),
        "fecha_ejecucion": d["fecha_ejecucion"],
        "hash_fuente": ds["fuente"]["sha256"],
        "fuente_no_modificada": ds["fuente"]["no_modificada"],
        "hash_dataset_derivado": ds["hash_dataset"],
        "hash_rubrica": a["pasos"]["PASO_04_REFERENCIA"]["hash_rubrica"],
        "version_rubrica": a["pasos"]["PASO_04_REFERENCIA"]["version_rubrica"],
        "hash_modelo": e8.get("hash_modelo"),
        "hash_skills": _hash_skills(),
        "n_unidades": ds["n_unidades"],
        "universo": ds["fuente"]["universo_unidades"],
        "dependencias": _dependencias(),
        "verificacion": {
            "firma_oraculo": a["pasos"]["PASO_04_REFERENCIA"]["firma_oraculo"]["veredicto"],
            "contrafactual": a["pasos"]["PASO_04_REFERENCIA"]["prueba_contrafactual"].get("veredicto"),
            "determinismo_trayectoria": a["pasos"]["PASO_03_TRAYECTORIAS"]["verificacion_determinismo"].get("veredicto"),
            "sin_fuga_particiones": a["pasos"]["PASO_06_PARTICIONES"]["particiones"]["sin_fuga_entre_particiones"],
            "separacion_escenarios": d["verificacion_separacion"]["veredicto"],
            "permutacion_benchmark": d["escenario_b"]["prueba_permutacion"]["veredicto"],
        },
        "advertencia": (
            "Manifiesto de reproducibilidad. El escenario A es una simulacion "
            "sobre datos institucionales derivados; el escenario B es un "
            "benchmark sintetico. Sus metricas NO se agregan."
        ),
    }


def datos_graficas(d: dict) -> dict:
    """Series y valores que alimentan las graficas, tomados de la ejecucion."""
    a = d["escenario_a"]
    p = a["pasos"]
    return {
        "periodo": a["periodo"],
        "escenario": a["escenario"],
        "n": p["PASO_01_UNIDAD_ANALITICA"]["n_unidades"],
        "semilla": d["semilla"],
        "referencia": {
            "n_positivos": p["PASO_04_REFERENCIA"]["n_positivos"],
            "n_negativos": p["PASO_04_REFERENCIA"]["n_negativos"],
            "categorias": p["PASO_04_REFERENCIA"]["distribucion_categorias"],
        },
        "jueces": {
            j: {
                "valores_distintos": v["valores_distintos"],
                "minimo": v["minimo"],
                "maximo": v["maximo"],
                "media": v["media"],
                "desviacion": v["desviacion"],
                "correlacion_con_referencia": v["correlacion_con_referencia"],
            }
            for j, v in p["PASO_05_JUECES"]["analisis"]["por_juez"].items()
        },
        "estrategias": {
            k: {"auc_medio": v["auc_medio"], "desviacion": v["desviacion"],
                "complejidad": v["complejidad"]}
            for k, v in p["PASO_07_DISCRIMINADOR"]["comparacion_estrategias"]["resultados"].items()
        },
        "metricas": p["PASO_08_EVALUACION"]["evaluacion"].get("tabla_desarrollo", {}).get("resultados", {}),
        "benchmark": d["escenario_b"]["resultados_por_ruido"],
        "permutacion": d["escenario_b"]["prueba_permutacion"],
    }


def tabla_trazabilidad(d: dict) -> dict:
    """Tabla por unidad para la exportacion de trazabilidad."""
    a = d["escenario_a"]
    p = a["pasos"]
    filas = []
    for uid in sorted(p["PASO_01_UNIDAD_ANALITICA"].get("unidades", [])):
        filas.append({"unidad_id": uid})
    return {
        "periodo": a["periodo"],
        "n_unidades": p["PASO_01_UNIDAD_ANALITICA"]["n_unidades"],
        "resumen": {
            "referencia": p["PASO_04_REFERENCIA"]["distribucion_categorias"],
            "trayectorias": p["PASO_03_TRAYECTORIAS"]["distribucion_decision_autoridad"],
            "gobernanza": p["PASO_10_ITERACION_Y_GOBERNANZA"]["gobernanza"]["distribucion_estados"],
        },
        "filas": filas,
    }


def _git_sha() -> str:
    try:
        import subprocess

        r = subprocess.run(
            ["git", "rev-parse", "HEAD"], capture_output=True, text=True,
            cwd=os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
        )
        return r.stdout.strip() if r.returncode == 0 else "NO_DISPONIBLE"
    except Exception:
        return "NO_DISPONIBLE"


def _git_rama() -> str:
    try:
        import subprocess

        r = subprocess.run(
            ["git", "rev-parse", "--abbrev-ref", "HEAD"], capture_output=True,
            text=True,
            cwd=os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
        )
        return r.stdout.strip() if r.returncode == 0 else "NO_DISPONIBLE"
    except Exception:
        return "NO_DISPONIBLE"


def _dependencias() -> dict:
    deps = {}
    for mod in ("numpy", "pandas", "sklearn", "scipy", "openpyxl", "pptx", "matplotlib"):
        try:
            m = __import__(mod)
            deps[mod] = getattr(m, "__version__", "DESCONOCIDA")
        except Exception:
            deps[mod] = "NO_DISPONIBLE"
    return deps


def _hash_skills() -> str:
    """Hash del catalogo de lecciones, para trazar la version de skills usada."""
    import hashlib

    raiz = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    for rel in (
        "artifacts/evolucion/LECCIONES_ACUMULADAS.json",
    ):
        p = os.path.join(raiz, rel)
        if os.path.exists(p):
            return hashlib.sha256(open(p, "rb").read()).hexdigest()
    return "NO_DISPONIBLE"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--json", required=True)
    ap.add_argument("--periodo", required=True)
    args = ap.parse_args()

    d = json.load(open(args.json, encoding="utf-8"))
    per = args.periodo
    base = f"BATCH3_1_ACTUALIZACION_V2/SPRINT_04_R07_DISCRIMINACION_AVANZADA"

    salidas = {
        f"{base}/04_RESULTADOS/R07_{per}/RESULTADO_R07_{per}.json": d,
        f"{base}/03_DATASETS/R07_{per}/MANIFIESTO_DATASET_R07.json": manifiesto(d),
        f"{base}/06_GRAFICAS/R07_{per}/datos_graficas.json": datos_graficas(d),
        f"{base}/07_EXPORTACIONES/R07_{per}/tabla_trazabilidad.json": tabla_trazabilidad(d),
    }
    for ruta, contenido in salidas.items():
        print(f"<<<ARCHIVO {ruta}>>>")
        print(json.dumps(contenido, indent=2, ensure_ascii=False))
        print("<<<FIN_ARCHIVO>>>")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
