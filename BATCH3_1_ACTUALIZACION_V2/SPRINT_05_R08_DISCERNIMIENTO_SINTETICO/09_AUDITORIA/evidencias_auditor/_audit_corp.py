"""Auditoria R08: CORP real, particion de sensibilidad y escenarios."""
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

print("=== 8. CORP: procedimiento real o curva renombrada? ===")
corp = A["pasos"]["PASO_08_EVALUACION_CORP"]["corp"]
print("version:", corp["version_corp"], " identificador:", corp["por_senal"]["J1_IDENTIFICACION_CONTENIDO"]["identificador"])
print("n_senales:", corp["n_senales"])
print("senales:", list(corp["por_senal"].keys()))
print()
c1 = corp["por_senal"]["J1_IDENTIFICACION_CONTENIDO"]
print("Componentes de CORP presentes:")
for clave in ("auc_roc", "auc_pr", "brier_score", "log_loss", "ece",
              "descomposicion_brier", "diagrama_confiabilidad",
              "matriz_confusion_umbral_050", "linea_base_constante",
              "comparacion_con_constante", "supuestos", "limitaciones", "hash_corp"):
    print("   %-32s %s" % (clave, "PRESENTE" if clave in c1 else "AUSENTE"))
print()
print("supuestos:", json.dumps(c1["supuestos"], ensure_ascii=False))
print("limitaciones:", json.dumps(c1["limitaciones"], ensure_ascii=False))
db = c1["descomposicion_brier"]
print("descomposicion_brier: brier=%.6f reliability=%.6f resolution=%.6f uncertainty=%.6f reconstruido=%.6f" % (
    db["brier"], db["reliability"], db["resolution"], db["uncertainty"], db["brier_reconstruido"]))
print("  -> brier_reconstruido vs brier real, delta=%.6f" % abs(db["brier"] - db["brier_reconstruido"]))
print()
print("linea base constante (prevalencia TRAIN):", c1["linea_base_constante"]["prevalencia_train"])

print()
print("=== 8b. El flujo humano simulado: se evalua y NO es calculable? ===")
fh = corp["por_senal"]["flujo_humano_simulado"]
print("no_calculable:", fh.get("no_calculable"), " motivo:", fh.get("motivo"))

print()
print("=== 6b. Particion de sensibilidad por docente ===")
ps = A["pasos"]["PASO_06_PARTICIONES"]["particion_sensibilidad_docente"]
print(json.dumps(ps, ensure_ascii=False, indent=1))
v = A["pasos"]["PASO_06_PARTICIONES"]["verificacion_sin_fuga"]
print()
print("verificacion_sin_fuga (particion principal):")
for k in ("solapamientos_unidades", "sin_fuga_entre_particiones",
          "n_asignaturas_compartidas_train_test", "n_docentes_train",
          "n_docentes_test", "n_docentes_compartidos_train_test", "veredicto"):
    print("   %-38s %s" % (k, v[k]))

print()
print("=== ESCENARIOS: se promedian? ===")
print(json.dumps({e: {"alcanzado": i["objetivo_alcanzado"], "ba": i["balanced_accuracy"]}
                  for e, i in pub["comparacion_escenarios"].items()}, ensure_ascii=False, indent=1))
print()
print("limitaciones declaradas:")
for l in pub["limitaciones"]:
    print("   -", l)
