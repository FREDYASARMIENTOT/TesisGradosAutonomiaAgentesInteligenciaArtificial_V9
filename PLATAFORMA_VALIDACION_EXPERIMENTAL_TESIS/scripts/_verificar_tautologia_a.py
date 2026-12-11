"""Verificacion de honestidad del AUC=1.0 del escenario A.

El diseno advirtio que sobre datos institucionales un AUC alto seria
TAUTOLOGICO: mediria reproducir la rubrica, no validar calidad institucional.
Esta comprobacion lo demuestra o lo refuta con evidencia.
"""
from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import numpy as np

from app.services.oferta_reader import LectorOferta, localizar_fuentes
from app.services.r07_adaptador import adaptar_unidad
from engines.r07.jueces_r07 import JUEZ_DOCENCIA, JUEZ_ESTRUCTURA, ejecutar_jueces
from engines.r07.oraculo import construir_referencia_r07

fuentes = localizar_fuentes()["encontradas"]
ruta = next(v for k, v in fuentes.items() if "1S" in k.upper())
lector = LectorOferta(ruta)

# Muestra reproducible: las primeras 400 unidades validas, para tener volumen.
filas = []
for uid in sorted(lector.unidades())[:400]:
    campos = lector.campos_de_unidad(uid)
    if not campos.get("disponible"):
        continue
    u, evs = adaptar_unidad(
        uid, campos, periodo=campos.get("periodo") or "2026-1S",
        id_asignatura=campos.get("id_asignatura") or "",
        grupo=campos.get("grupo") or "",
    )
    r = construir_referencia_r07(evs, unidad_id=uid)
    j = ejecutar_jueces(uid, evs)
    filas.append((uid, r.valor_binario, j[JUEZ_DOCENCIA].probabilidad,
                  j[JUEZ_ESTRUCTURA].probabilidad, campos))

y = np.array([f[1] for f in filas])
print(f"=== MUESTRA n={len(y)} pos={int(y.sum())} neg={int((y==0).sum())} ===")


def auc(yy, pp):
    pos, neg = pp[yy == 1], pp[yy == 0]
    if len(pos) == 0 or len(neg) == 0:
        return None
    return float(((pos[:, None] > neg[None, :]).sum()
                  + 0.5 * (pos[:, None] == neg[None, :]).sum())
                 / (len(pos) * len(neg)))


p_doc = np.array([f[2] for f in filas])
p_est = np.array([f[3] for f in filas])
print(f"  AUC(juez_docencia)   = {auc(y, p_doc)}")
print(f"  AUC(juez_estructura) = {auc(y, p_est)}")

print()
print("=== PRUEBA D: la regla 'docentes>0' sola reproduce la rubrica? ===")
docentes = np.array([(f[4].get("n_docentes_distintos") or 0) > 0 for f in filas], dtype=int)
acuerdo = float((docentes == y).mean())
print(f"  acuerdo de 'docentes>0' con la referencia = {acuerdo:.4f}")
print(f"  AUC de 'docentes>0' contra la referencia  = {auc(y, docentes.astype(float))}")

print()
print("=== PRUEBA E: acuerdo por dimension esencial ===")
creditos = np.array([(f[4].get("creditos") or 0) > 0 for f in filas], dtype=int)
print(f"  acuerdo de 'creditos>0' con la referencia = {float((creditos == y).mean()):.4f}")
ambos = ((docentes == 1) & (creditos == 1)).astype(int)
print(f"  acuerdo de 'creditos>0 Y docentes>0'      = {float((ambos == y).mean()):.4f}")

print()
print("=== CONCLUSION ===")
if acuerdo > 0.95:
    print("  TAUTOLOGICO CONFIRMADO: la referencia es practicamente")
    print("  reducible a la regla 'docentes>0'. El AUC alto mide reconstruir")
    print("  una regla determinista sobre la misma evidencia, NO validar")
    print("  calidad institucional independiente.")
else:
    print(f"  La referencia NO es reducible a una bandera simple (acuerdo {acuerdo:.4f}).")
