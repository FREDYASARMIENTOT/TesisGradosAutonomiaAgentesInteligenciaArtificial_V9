"""Auditoria R08: reproducibilidad bit a bit y contraste con el JSON publicado."""
from __future__ import annotations

import json
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
sys.path.insert(0, str(RAIZ))

from engines.r08.metricas import balanced_accuracy  # noqa: E402
from engines.r08.pipeline import ejecutar_pipeline_r08  # noqa: E402

print("=== 16. REPRODUCIBILIDAD: dos ejecuciones con la misma semilla ===")
a = ejecutar_pipeline_r08(
    escenario="A_IDEAL_CONTROLADO", semilla=20261208,
    n_unidades_por_periodo=2000, n_replicas_bootstrap=200,
    conservar_vector_bootstrap=False,
)
b = ejecutar_pipeline_r08(
    escenario="A_IDEAL_CONTROLADO", semilla=20261208,
    n_unidades_por_periodo=2000, n_replicas_bootstrap=200,
    conservar_vector_bootstrap=False,
)
print("hash_resultado A:", a.hash_resultado)
print("hash_resultado B:", b.hash_resultado)
print("IGUALES:", a.hash_resultado == b.hash_resultado)
print("hash_referencia A:", a.pasos["PASO_04_REFERENCIA_SINTETICA"]["hash_referencia"])
print("hash_referencia B:", b.pasos["PASO_04_REFERENCIA_SINTETICA"]["hash_referencia"])
print("pesos A:", [round(w, 10) for w in a.pasos["PASO_07_PESOS_Y_COMBINACION"]["pesos"]])
print("pesos B:", [round(w, 10) for w in b.pasos["PASO_07_PESOS_Y_COMBINACION"]["pesos"]])
print("umbral A:", a.pasos["PASO_08_EVALUACION_CORP"]["umbral_decision"]["umbral_seleccionado"])
print("umbral B:", b.pasos["PASO_08_EVALUACION_CORP"]["umbral_decision"]["umbral_seleccionado"])

print()
print("=== CONTRASTE CON EL JSON PUBLICADO ===")
pub = json.loads((
    RAIZ.parent / "BATCH3_1_ACTUALIZACION_V2" / "SPRINT_05_R08_DISCERNIMIENTO_SINTETICO"
    / "07_EXPORTACIONES" / "RESULTADOS_EXPERIMENTALES_SINTETICOS_R08.json"
).read_text(encoding="utf-8"))
pa = pub["escenarios"]["A_IDEAL_CONTROLADO"]
print("hash_resultado publicado A:", pa["hash_resultado"])
print("hash_resultado mi corrida  :", a.hash_resultado)
print("COINCIDE:", pa["hash_resultado"] == a.hash_resultado)
print()
print("hash_referencia publicado:", pa["pasos"]["PASO_04_REFERENCIA_SINTETICA"]["hash_referencia"])
print("hash_referencia mi corrida:", a.pasos["PASO_04_REFERENCIA_SINTETICA"]["hash_referencia"])
print("COINCIDE:", pa["pasos"]["PASO_04_REFERENCIA_SINTETICA"]["hash_referencia"]
      == a.pasos["PASO_04_REFERENCIA_SINTETICA"]["hash_referencia"])
print()
print("pesos publicados:", pa["pasos"]["PASO_07_PESOS_Y_COMBINACION"]["pesos"])
print("pesos mi corrida :", [round(w, 8) for w in a.pasos["PASO_07_PESOS_Y_COMBINACION"]["pesos"]])
print()
mp = pa["veredicto_objetivo"]["metricas_puntuales"]
mm = a.pasos["PASO_10_ITERACION_GOBERNANZA"]["veredicto_objetivo"]["metricas_puntuales"]
print("%-22s %-22s %-22s" % ("metrica", "PUBLICADO", "MI CORRIDA"))
for k in mp:
    print("%-22s %-22s %-22s" % (k, mp[k], mm[k]))
print()
print("umbral publicado:", pa["veredicto_objetivo"]["umbral_decision"])
print("umbral mi corrida:", a.pasos["PASO_10_ITERACION_GOBERNANZA"]["veredicto_objetivo"]["umbral_decision"])
