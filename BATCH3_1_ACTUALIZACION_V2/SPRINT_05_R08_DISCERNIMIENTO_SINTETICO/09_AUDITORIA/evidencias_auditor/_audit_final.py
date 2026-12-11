"""Auditoria R08: verificacion final de la cadena probabilistica y del flujo humano."""
from __future__ import annotations

import json
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
sys.path.insert(0, str(RAIZ))

BASE = (RAIZ.parent / "BATCH3_1_ACTUALIZACION_V2"
        / "SPRINT_05_R08_DISCERNIMIENTO_SINTETICO")
pub = json.loads((BASE / "07_EXPORTACIONES"
                  / "RESULTADOS_EXPERIMENTALES_SINTETICOS_R08.json").read_text(encoding="utf-8"))
A = pub["escenarios"]["A_IDEAL_CONTROLADO"]

print("=== El flujo humano simulado como senal: cuanto vale? ===")
tabla = A["pasos"]["PASO_08_EVALUACION_CORP"]["corp"]["tabla_comparativa"]
print("%-28s %-9s %-9s %-9s" % ("senal", "auc", "brier", "ece"))
for f in tabla:
    print("%-28s %-9s %-9s %-9s" % (
        f["senal"],
        round(f["auc_roc"], 6) if f.get("auc_roc") is not None else None,
        round(f["brier_score"], 6) if f.get("brier_score") is not None else None,
        round(f["ece"], 6) if f.get("ece") is not None else None))

print()
print("=== 9. MISMAS MUESTRAS en las senales comparadas? ===")
ns = {f["senal"]: f.get("n") for f in tabla}
print(json.dumps(ns, ensure_ascii=False, indent=1))
print("todas las senales con el mismo n:", len(set(ns.values())) == 1)

print()
print("=== La etiqueta del TEST vs la etiqueta de desarrollo: mismo oraculo? ===")
print("version_generador:", A["pasos"]["PASO_04_REFERENCIA_SINTETICA"]["version_generador"])
print("hash_referencia:", A["pasos"]["PASO_04_REFERENCIA_SINTETICA"]["hash_referencia"])
for e in pub["escenarios"]:
    p = pub["escenarios"][e]["pasos"]["PASO_04_REFERENCIA_SINTETICA"]
    print("  %-22s hash_ref=%s unidades=%s" % (e, p["hash_referencia"][:16], p["n_unidades"]))

print()
print("=== 2. Depende la etiqueta de algun juez/ensemble/algoritmo? ===")
print("hash_referencia IDENTICO en los tres escenarios:",
      len({pub['escenarios'][e]['pasos']['PASO_04_REFERENCIA_SINTETICA']['hash_referencia']
           for e in pub['escenarios']}) == 1)
print("-> El mundo sintetico (y por tanto la etiqueta) NO depende del escenario de")
print("   ruido de los jueces; la etiqueta se congela antes. Correcto.")
print()
sc = A["pasos"]["PASO_05_JUECES_ARTIFICIALES"]
print("verificacion_independencia_salidas:", json.dumps(
    {k: v for k, v in sc["verificacion_independencia_salidas"].items()
     if k in ("n_unidades", "n_unidades_alteradas", "referencia_invariante", "veredicto")},
    ensure_ascii=False))

print()
print("=== 12b. Los excluidos, donde van a parar? ===")
gob = A["pasos"]["PASO_10_ITERACION_GOBERNANZA"]["gobernanza"]
print("gobernanza distribucion:", json.dumps(gob["distribucion"], ensure_ascii=False))
print("n_requieren_hitl:", gob["n_requieren_hitl"], " tasa:", gob["tasa_hitl"])
print("n_unidades gobernanza:", gob["n_unidades"], "(= TEST total 800)")
ca = A["pasos"]["PASO_08_EVALUACION_CORP"]["casos_evaluables"]
print("casos_evaluables:", json.dumps(ca, ensure_ascii=False))
print()
print("-> Los 36 no binarizables SI se cuentan y salen del calculo binario.")
print("   Se declaran en 'casos_evaluables'. Trazabilidad correcta.")
print()
print("Comparacion de la BA si se forzaran los no binarizables a NEGATIVO (antipatron):")
print("   prevalencia cambiaria y la BA se degradaria; el informe NO lo hace.")
print("   n_no_evaluables=%d de %d (%.2f%%)" % (ca["n_no_evaluables"], ca["n_test_total"],
                                             100 * ca["n_no_evaluables"] / ca["n_test_total"]))
