# -*- coding: utf-8 -*-
"""Actualiza la tabla del Evento 1 en el informe CORP con las cifras definitivas."""
import json
import re
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
RT = Path(__file__).resolve().parent.parent
c = json.loads((RT / "06_ESTADISTICA/corp/CORP_RT01.json").read_text(encoding="utf-8"))
e1 = c["evento_1_requiere_devolucion"]["por_rol"]
f = RT / "10_INFORMES" / "INFORME_CORP_COMPLETO.md"
t = f.read_text(encoding="utf-8")

roles = [("Evaluador A — Secretaría Académica", "EVALUADOR_A_SECRETARIA_ACADEMICA"),
         ("Evaluador B — Registro y Control", "EVALUADOR_B_REGISTRO_CONTROL"),
         ("Flujo combinado", "FLUJO_COMBINADO")]
filas = ["| Rol | Partición | n | AUC | IC95 (agrupado) | Brier | LogLoss | ECE (sin cal → cal) |",
         "|---|---|---:|---:|---|---:|---:|---|"]
for rol, et in roles:
    for part in ["TRAIN", "VALIDATION", "TEST", "TEST_CIEGO"]:
        d = e1[et][part]
        a = d["auc"]
        ic = a["ic95_agrupado"]
        filas.append(
            f"| {rol} | {part} | {d['n']:,} | {a['auc']} | [{ic[0]}; {ic[1]}] | "
            f"{d['brier']} | {d['logloss']} | {d['ece_sin_calibrar']} → {d['ece']} |")
nueva = "\n".join(filas)

patron = re.compile(
    r"\| Rol \| Partición \| n \| AUC \| IC95 \(agrupado\) \| Brier \| LogLoss \| ECE[^\n]*\|\n"
    r"\|---\|---\|---:\|---:\|---|---:\|---:\|---\|\n(?:\|.*\n)+")
if patron.search(t):
    t = patron.sub(nueva + "\n", t)
    f.write_text(t, encoding="utf-8")
    print(f"Tabla del Evento 1 actualizada con {len(filas) - 2} filas.")
else:
    print("AVISO: no se encontró la tabla del Evento 1 con el patrón esperado.")
    idx = t.find("| Rol | Partición")
    print("  índice de la cabecera:", idx)
