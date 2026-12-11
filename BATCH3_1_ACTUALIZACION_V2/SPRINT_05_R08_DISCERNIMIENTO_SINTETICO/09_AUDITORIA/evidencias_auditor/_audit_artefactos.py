"""Auditoria R08: contraste de los artefactos publicados contra el JSON canonico."""
from __future__ import annotations

import json
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
sys.path.insert(0, str(RAIZ))

BASE = (RAIZ.parent / "BATCH3_1_ACTUALIZACION_V2"
        / "SPRINT_05_R08_DISCERNIMIENTO_SINTETICO")
EXP = BASE / "07_EXPORTACIONES"
pub = json.loads((EXP / "RESULTADOS_EXPERIMENTALES_SINTETICOS_R08.json").read_text(encoding="utf-8"))
A = pub["escenarios"]["A_IDEAL_CONTROLADO"]
pasos = A["pasos"]

print("=== 13. SIMULACION vs PARTICIPACION HUMANA REAL ===")
print("declaraciones_prohibidas_no_emitidas:", pub["declaraciones_prohibidas_no_emitidas"])
print("etiquetas_eticas:", pub["etiquetas_eticas"])
print("advertencias A:")
for a in A["advertencias"]:
    print("   -", a)
print("PASO_03 es_evaluacion_humana_real:",
      pasos["PASO_03_DECISIONES_SIMULADAS"]["resumen_roles"]["es_evaluacion_humana_real"])
print("PASO_03 naturaleza:", pasos["PASO_03_DECISIONES_SIMULADAS"]["resumen_roles"]["naturaleza"])
print("declaracion obligatoria:",
      pasos["PASO_03_DECISIONES_SIMULADAS"]["resumen_roles"]["declaracion_obligatoria"])
print()
print("Roles simulados y su declaracion por-rol:")
res = pasos["PASO_03_DECISIONES_SIMULADAS"]["resumen_roles"]["por_rol"]
for r, info in res.items():
    print("  %-24s valores_distintos=%-6s aporta=%s" % (
        r, info["valores_distintos_probabilidad"], info["aporta_informacion"]))

print()
print("=== 14. FIGURAS: proceden del JSON? ===")
idx = json.loads((EXP / "INDICE_FIGURAS_R08.json").read_text(encoding="utf-8"))
print("figuras en el indice:", len(idx))
graf = sorted(p.name for p in (BASE / "06_GRAFICAS").glob("*.png"))
print("PNG en disco:", len(graf))
faltan = [f["archivo"] for f in idx if f["archivo"] not in graf]
print("declaradas y ausentes:", faltan)
man = json.loads((EXP / "MANIFIESTO_UNIDADES_R08.json").read_text(encoding="utf-8"))
print("hashes de artefactos en manifiesto:", len(man["hashes"]))

print()
print("=== Verificacion de hashes de las figuras y del JSON ===")
import hashlib

def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 16), b""):
            h.update(b)
    return h.hexdigest()

ok = 0
bad = []
for nombre, esperado in man["hashes"].items():
    for cand in (EXP / nombre, BASE / "06_GRAFICAS" / nombre, BASE / "03_DATASETS" / nombre):
        if cand.exists():
            real = sha(cand)
            if real == esperado:
                ok += 1
            else:
                bad.append((nombre, esperado[:12], real[:12]))
            break
    else:
        bad.append((nombre, esperado[:12], "AUSENTE"))
print("artefactos con hash coincidente:", ok)
print("discrepancias:", len(bad))
for b in bad[:20]:
    print("   ", b)
