# -*- coding: utf-8 -*-
"""
A_15_repro_estadistica.py — Reintento de reproducción de estadistica_rt01.py.

Ejecuta el script del constructor REDIRIGIENDO su salida a un árbol temporal
(RT01_RAIZ_OVERRIDE) para NO sobrescribir los artefactos originales, y luego
compara las cifras clave contra los artefactos ya publicados en 06_ESTADISTICA.

Esto respeta la regla de no modificar nada fuera de 09_AUDITORIA_ADVERSARIAL/.
"""
from __future__ import annotations

import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

RT = Path(__file__).resolve().parents[2]
EVID = Path(__file__).resolve().parent
SCRIPTS = RT / "scripts"


def sha256(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def main() -> int:
    tmp = Path(tempfile.mkdtemp(prefix="audit_rt01_"))
    # Replicar la estructura de ENTRADA necesaria (D02 y D05) por enlace/copia.
    for sub in ["02_ESCENARIOS_SINTETICOS", "05_EJECUCIONES"]:
        dst = tmp / sub
        dst.mkdir(parents=True, exist_ok=True)
        for f in (RT / sub).iterdir():
            if f.is_file():
                shutil.copy2(f, dst / f.name)
        print(f"copiado {sub}", file=sys.stderr)

    env = dict(os.environ)
    env["RT01_RAIZ_OVERRIDE"] = str(tmp)
    env["PYTHONIOENCODING"] = "utf-8"

    print("== ejecutando estadistica_rt01.py en arbol temporal ==", file=sys.stderr)
    cp = subprocess.run([sys.executable, str(SCRIPTS / "estadistica_rt01.py")],
                        env=env, cwd=str(SCRIPTS), capture_output=True, text=True,
                        encoding="utf-8")
    resultado: dict = {
        "returncode": cp.returncode,
        "stdout": cp.stdout,
        "stderr_tail": cp.stderr[-3000:] if cp.stderr else "",
        "arbol_temporal": str(tmp),
    }
    (EVID / "A_15_repro_stdout.txt").write_text(
        (cp.stdout or "") + "\n---- STDERR ----\n" + (cp.stderr or ""), encoding="utf-8")

    if cp.returncode != 0:
        resultado["estado"] = "FALLO_EJECUCION"
        print(json.dumps(resultado, ensure_ascii=False, indent=2))
        return 1

    # Comparar cifras clave publicadas vs reproducidas
    def cargar(base: Path, rel: str):
        p = base / rel
        if not p.exists():
            return None
        return json.loads(p.read_text(encoding="utf-8"))

    real = RT / "06_ESTADISTICA"
    repro = tmp / "06_ESTADISTICA"

    cmp_corp_real = cargar(real, "corp/CORP_RT01.json")
    cmp_corp_new = cargar(repro, "corp/CORP_RT01.json")
    cmp_h0_real = cargar(real, "bootstrap/CONTRASTE_H0_RT01.json")
    cmp_h0_new = cargar(repro, "bootstrap/CONTRASTE_H0_RT01.json")
    cmp_cal_real = cargar(real, "calibracion/CALIBRACION_RT01.json")
    cmp_cal_new = cargar(repro, "calibracion/CALIBRACION_RT01.json")

    def metricas(obj, rol):
        if obj is None:
            return None
        ev = obj["evento_1_requiere_devolucion"]["por_rol"][rol]
        return {
            "AUC_TEST": ev["TEST"]["auc"]["auc"],
            "AUC_TEST_IC95": ev["TEST"]["auc"]["ic95_agrupado"],
            "AUC_TRAIN": ev["TRAIN"]["auc"]["auc"],
            "ECE_TEST_sin": ev["TEST"]["ece_sin_calibrar"],
            "ECE_TEST_con": ev["TEST"]["ece"],
            "ECE_TRAIN_sin": ev["TRAIN"]["ece_sin_calibrar"],
            "ECE_TRAIN_con": ev["TRAIN"]["ece"],
            "Brier_TEST": ev["TEST"]["brier"],
            "LogLoss_TEST": ev["TEST"]["logloss"],
            "n_TEST": ev["TEST"]["n"],
        }

    A_REAL = metricas(cmp_corp_real, "EVALUADOR_A_SECRETARIA_ACADEMICA")
    B_REAL = metricas(cmp_corp_real, "EVALUADOR_B_REGISTRO_CONTROL")
    F_REAL = metricas(cmp_corp_real, "FLUJO_COMBINADO")
    A_NEW = metricas(cmp_corp_new, "EVALUADOR_A_SECRETARIA_ACADEMICA")
    B_NEW = metricas(cmp_corp_new, "EVALUADOR_B_REGISTRO_CONTROL")
    F_NEW = metricas(cmp_corp_new, "FLUJO_COMBINADO")

    def dif(a, b):
        if a is None or b is None:
            return None
        return {k: {"publicado": a[k], "reproducido": b[k],
                    "coincide": a[k] == b[k]} for k in a}

    DECLARADO = {
        "AUC_TEST_A": 0.7325, "AUC_TEST_B": 0.6260, "AUC_TEST_FLUJO": 0.7714,
        "AUC_TEST_FLUJO_IC95": [0.7352, 0.8071],
        "ECE_TEST_FLUJO_sin": 0.4097, "ECE_TEST_FLUJO_con": 0.0175,
        "ECE_TRAIN_FLUJO_sin": 0.3827, "ECE_TRAIN_FLUJO_con": 0.0,
        "valor_p": 0.004975,
    }
    if F_NEW:
        DECLARADO["_contraste_publicado"] = {
            "auc_observado": cmp_h0_real["contraste"]["auc_observado"] if cmp_h0_real else None,
            "valor_p": cmp_h0_real["contraste"]["valor_p_empirico"] if cmp_h0_real else None,
            "rechaza_H0": cmp_h0_real["contraste"]["rechaza_H0"] if cmp_h0_real else None,
        }
        DECLARADO["_contraste_reproducido"] = {
            "auc_observado": cmp_h0_new["contraste"]["auc_observado"],
            "valor_p": cmp_h0_new["contraste"]["valor_p_empirico"],
            "rechaza_H0": cmp_h0_new["contraste"]["rechaza_H0"],
        }

    resultado["comparacion_metricas"] = {
        "A": dif(A_REAL, A_NEW), "B": dif(B_REAL, B_NEW), "FLUJO": dif(F_REAL, F_NEW)}
    resultado["cifras_declaradas"] = DECLARADO
    resultado["contraste_h0_vector_publicado_n"] = (
        len(cmp_h0_real["contraste"].get("vector_nulo_crudo", [])) if cmp_h0_real else None)
    resultado["contraste_h0_vector_reproducido_n"] = (
        len(cmp_h0_new["contraste"].get("vector_nulo_crudo", [])) if cmp_h0_new else None)
    resultado["hash_parquet_publicado"] = sha256(
        real / "probabilidades" / "PROBABILIDADES_RT01.parquet")
    p_new = repro / "probabilidades" / "PROBABILIDADES_RT01.parquet"
    resultado["hash_parquet_reproducido"] = sha256(p_new) if p_new.exists() else None
    resultado["estado"] = "OK"

    (EVID / "A_15_repro.salida.json").write_text(
        json.dumps(resultado, ensure_ascii=False, indent=2, default=str), encoding="utf-8")
    print(json.dumps(resultado, ensure_ascii=False, indent=2, default=str))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
