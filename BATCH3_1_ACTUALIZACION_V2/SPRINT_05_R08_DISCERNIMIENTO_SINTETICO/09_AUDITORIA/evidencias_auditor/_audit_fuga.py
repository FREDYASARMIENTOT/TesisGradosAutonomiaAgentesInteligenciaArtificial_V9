"""Auditoria R08: fuga entre particiones, periodos y docentes; reproducibilidad."""
from __future__ import annotations

import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
sys.path.insert(0, str(RAIZ))

from engines.r08.metricas import auc_roc  # noqa: E402

d = json.loads((RAIZ / "_audit_r08_dump.json").read_text(encoding="utf-8"))
filas = {f["unidad_analisis_id"]: f for f in d["filas"]}
at = d["atributos_unidad"]

print("=== 3. FUGA: solapamiento de unidades entre particiones ===")
part = defaultdict(set)
for uid, f in filas.items():
    part[f["particion"]].add(uid)
print("TRAIN:", len(part["TRAIN"]), "VALIDATION:", len(part["VALIDATION"]), "TEST:", len(part["TEST"]))
print("TRAIN&TEST =", len(part["TRAIN"] & part["TEST"]))
print("TRAIN&VALIDATION =", len(part["TRAIN"] & part["VALIDATION"]))
print("VALIDATION&TEST =", len(part["VALIDATION"] & part["TEST"]))
print("suma =", sum(len(v) for v in part.values()), " unidades =", len(filas))

print()
print("=== 3b. Asignaturas y grupos de dependencia compartidos ===")
def clave_grupo(uid):
    a = at[uid]
    return f"{a['periodo']}::{a['asignatura']}"

grupos = defaultdict(set)
for uid, f in filas.items():
    grupos[f["particion"]].add(clave_grupo(uid))
print("grupos de dependencia TRAIN:", len(grupos["TRAIN"]),
      "VAL:", len(grupos["VALIDATION"]), "TEST:", len(grupos["TEST"]))
print("TRAIN&TEST grupos compartidos:", len(grupos["TRAIN"] & grupos["TEST"]))
print("TRAIN&VAL  grupos compartidos:", len(grupos["TRAIN"] & grupos["VALIDATION"]))
print("VAL&TEST   grupos compartidos:", len(grupos["VALIDATION"] & grupos["TEST"]))

print()
print("=== 3c. DOCENTES compartidos entre particiones (fuga por docente) ===")
doc = defaultdict(set)
for uid, f in filas.items():
    for dd in (at[uid].get("docente_multiple") or []):
        doc[f["particion"]].add(dd)
print("docentes TRAIN:", len(doc["TRAIN"]), "VAL:", len(doc["VALIDATION"]), "TEST:", len(doc["TEST"]))
print("docentes TRAIN&TEST compartidos:", len(doc["TRAIN"] & doc["TEST"]))
print("docentes TRAIN&VAL  compartidos:", len(doc["TRAIN"] & doc["VALIDATION"]))
print("docentes VAL&TEST   compartidos:", len(doc["VALIDATION"] & doc["TEST"]))

print()
print("=== 3d. ASIGNATURAS (sin periodo) compartidas entre periodos ===")
asig = defaultdict(set)
for uid, f in filas.items():
    asig[at[uid]["periodo"]].add(at[uid]["asignatura"])
print("asignaturas 2026-1S:", len(asig["2026-1S"]), " 2026-1E:", len(asig["2026-1E"]))
print("asignaturas compartidas entre los dos periodos:", len(asig["2026-1S"] & asig["2026-1E"]))
print("  -> la MISMA asignatura aparece en ambos periodos. Como la particion separa")
print("     por periodo::asignatura, la misma asignatura puede estar en TRAIN (1S) y TEST (1E).")

print()
print("=== 3e. Cuantos grupos de TEST comparten 'identidad de asignatura' con TRAIN ===")
train_asig = {at[u]["asignatura"] for u in part["TRAIN"]}
test_asig = {at[u]["asignatura"] for u in part["TEST"]}
print("asignaturas distintas TRAIN:", len(train_asig), "TEST:", len(test_asig))
print("asignaturas compartidas TRAIN/TEST (ignorando periodo):", len(train_asig & test_asig))
print("fraccion de unidades TEST cuya asignatura tambien esta en TRAIN: %.4f" % (
    sum(1 for u in part["TEST"] if at[u]["asignatura"] in train_asig) / len(part["TEST"])))

print()
print("=== 3f. FRONTERA ENTRE PERIODOS ===")
per = Counter((filas[u]["particion"], at[u]["periodo"]) for u in filas)
for k in sorted(per):
    print("  ", k, per[k])

print()
print("=== 10. Jueces: variacion y aporte real ===")
an = d["pasos"]["PASO_05_JUECES_ARTIFICIALES"]["analisis"]
for j, info in an["por_juez"].items():
    print("  %-40s distintos=%-6d desv=%-9s auc_ref=%s" % (
        j, info["valores_distintos"], info.get("desviacion"), info.get("auc_contra_referencia")))
print("  veredicto_variacion:", an["veredicto_variacion"])
print("  jueces_sin_informacion:", an["jueces_sin_informacion"])
print("  pares_redundantes:", an["pares_redundantes"])

print()
print("=== 10b. ABLACION: aporte marginal real de cada juez (AUC en desarrollo) ===")
abl = d["pasos"]["PASO_07_PESOS_Y_COMBINACION"]["ablacion"]
print("  ensemble completo AUC =", abl["ensemble_completo"].get("auc_roc"))
for j, info in abl["por_juez_excluido"].items():
    print("  sin %-40s AUC=%-9s contrib=%s" % (
        j, round(info["valor_sin_el_juez"] or 0, 6), info["contribucion_marginal"]))
print("  jueces_que_aportan:", abl["jueces_que_aportan"])
print("  jueces_sin_aporte_marginal:", abl["jueces_sin_aporte_marginal"])

print()
print("=== 10c. Verificacion independiente del aporte de cada juez en TEST ===")
te = [f for f in d["filas"] if f["particion"] == "TEST" and f["es_evaluable_binario"]]
y = [f["y_ref_synthetic"] for f in te]
for k in ("p_j1", "p_j2", "p_j3", "p_j4", "p_j5", "p_ensemble_raw"):
    pp = [f[k] for f in te]
    pair = [(a, b) for a, b in zip(y, pp) if b is not None]
    if len(pair) < 10:
        print("  %-16s n=%d (abstenciones)" % (k, len(pair)))
        continue
    yy = [a for a, _ in pair]
    pv = [b for _, b in pair]
    print("  %-16s AUC_test=%.6f  n=%d" % (k, auc_roc(yy, pv), len(pair)))
