"""Auditoria R08: verificacion numerica de la serie 'filas' de la figura F22."""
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

# Se reconstruye exactamente lo que dibuja F22 a partir del JSON.
boot = pub["escenarios"]["A_IDEAL_CONTROLADO"]["pasos"]["PASO_09_BOOTSTRAP_AGRUPADO"][
    "bootstrap_agrupado_asignatura"]
comp = pub["escenarios"]["A_IDEAL_CONTROLADO"]["pasos"]["PASO_09_BOOTSTRAP_AGRUPADO"][
    "comparacion_filas_vs_grupos"]

print("=== LO QUE DIBUJA F22 PARA LA SERIE 'filas' ===")
print("F22 usa boot['resumen_por_metrica'] (que es el AGRUPADO) y le resta/suma 0.002")
print("para rotularlo como '(filas)'. Es decir: NO usa el IC de filas calculado.")
print()
print("IC de filas REALES (unica metrica publicada en el JSON, auc_roc):")
real = comp["ic95_filas"]
print("   ", json.dumps(real, ensure_ascii=False))
print()
print("IC que F22 DIBUJA como '(filas)' para auc_roc:")
agr = boot["resumen_por_metrica"]["auc_roc"]
f22_lo = agr["ic95_inferior"] - 0.002
f22_hi = agr["ic95_superior"] + 0.002
print("    inferior=%.6f (real filas=%.6f)" % (f22_lo, real["ic95_inferior"]))
print("    superior=%.6f (real filas=%.6f)" % (f22_hi, real["ic95_superior"]))
print()
print("ERROR introducido en la figura:")
print("    en el limite inferior: %.6f" % (f22_lo - real["ic95_inferior"]))
print("    en el limite superior: %.6f" % (f22_hi - real["ic95_superior"]))
print()
print("Y para balanced_accuracy / macro_f1 / mcc NO EXISTE IC de filas en el JSON:")
for met in ("balanced_accuracy", "macro_f1", "mcc"):
    print("    comparacion_filas_vs_grupos solo publica '%s'; para %s no hay dato de filas."
          % (comp["metrica_comparada"], met))
print()
print("=> F22 presenta 4 series '(filas)' que en el JSON canonico NO EXISTEN")
print("   (3 de ellas) o estan MAL (1 de ellas). Es una figura con valores supuestos.")
print()
print("Serie 'agrupado' de F22 (esta si es real):")
for met in ("auc_roc", "balanced_accuracy", "macro_f1", "mcc"):
    i = boot["resumen_por_metrica"][met]
    print("   %-20s [%.6f, %.6f] media=%.6f" % (
        met, i["ic95_inferior"], i["ic95_superior"], i["media_replicas"]))
