"""Auditoria R08: Excel de trazabilidad y verificacion de la figura F22."""
from __future__ import annotations

import json
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
sys.path.insert(0, str(RAIZ))

BASE = (RAIZ.parent / "BATCH3_1_ACTUALIZACION_V2"
        / "SPRINT_05_R08_DISCERNIMIENTO_SINTETICO")
EXP = BASE / "07_EXPORTACIONES"

from openpyxl import load_workbook  # noqa: E402

wb = load_workbook(EXP / "TRAZABILIDAD_R08_SINTETICO.xlsx", read_only=True)
print("=== 15. EXCEL: hojas presentes ===")
print("n hojas:", len(wb.sheetnames))
print(wb.sheetnames)

from engines.r08.exportadores import HOJAS_OBLIGATORIAS  # noqa: E402
print("obligatorias:", len(HOJAS_OBLIGATORIAS))
print("faltantes:", [h for h in HOJAS_OBLIGATORIAS if h not in wb.sheetnames])

print()
print("=== Contraste RESUMEN del Excel contra el JSON ===")
ws = wb["RESUMEN"]
resumen = {}
for fila in ws.iter_rows(min_row=2, values_only=True):
    if fila and fila[0]:
        resumen[str(fila[0])] = fila[1]
pub = json.loads((EXP / "RESULTADOS_EXPERIMENTALES_SINTETICOS_R08.json").read_text(encoding="utf-8"))
A = pub["escenarios"]["A_IDEAL_CONTROLADO"]
m = A["pasos"]["PASO_08_EVALUACION_CORP"]["metricas_test_ensemble_crudo"]
pares = [
    ("AUC-ROC (TEST)", m.get("auc_roc")),
    ("Balanced Accuracy (TEST)", m.get("balanced_accuracy")),
    ("Macro-F1 (TEST)", m.get("macro_f1")),
    ("MCC (TEST)", m.get("mcc")),
    ("Umbral de decision", A["veredicto_objetivo"]["umbral_decision"]),
    ("Objetivo alcanzado", A["veredicto_objetivo"]["objetivo_alcanzado"]),
]
for k, v in pares:
    xl = resumen.get(k)
    coincide = (xl == v) or (isinstance(v, float) and isinstance(xl, (int, float)) and abs(xl - v) < 1e-9)
    print("  %-28s excel=%-24s json=%-24s %s" % (k, xl, v, "OK" if coincide else "DISCREPA"))
print()
print("Estado del objetivo (Excel):", resumen.get("Estado del objetivo"))
print("Declaracion (Excel):", str(resumen.get("Declaracion"))[:120])

print()
print("=== 14b. FIGURA F22: el codigo suma +-0.002 a los IC de 'filas' ===")
print("figuras.py lineas ~417-419:")
print("    los.append(info['ic95_inferior'] - 0.002)")
print("    his.append(info['ic95_superior'] + 0.002)")
print("=> Se DIBUJA un intervalo de 'filas' que NO es el calculado: se ensancha")
print("   artificialmente en +-0.002 solo para la figura. Serie inventada.")
boot = A["pasos"]["PASO_09_BOOTSTRAP_AGRUPADO"]
comp = boot["comparacion_filas_vs_grupos"]
print()
print("Comparacion real filas vs grupos (JSON):")
print(json.dumps({k: comp[k] for k in (
    "metrica_comparada", "ancho_agrupado", "ancho_filas", "diferencia_anchos",
    "comparacion_concluyente", "n_grupos", "grupos_con_mas_de_una_unidad", "veredicto")},
    ensure_ascii=False, indent=1))
