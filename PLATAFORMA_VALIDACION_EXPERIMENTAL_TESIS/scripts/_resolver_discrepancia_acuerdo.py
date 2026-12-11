"""Resuelve la discrepancia del acuerdo 'docentes>0' vs la referencia.

Una medicion dio 0.9925 sobre 400 unidades y otra 0.8300 sobre 300. Ambas no
pueden ser correctas para el mismo criterio. Se investiga la causa.
"""
from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.services.oferta_reader import LectorOferta, localizar_fuentes
from app.services.r07_adaptador import adaptar_unidad
from engines.r07.oraculo import construir_referencia_r07

fuentes = localizar_fuentes()["encontradas"]
ruta = next(v for k, v in fuentes.items() if "1S" in k.upper())
lector = LectorOferta(ruta)
todas = sorted(lector.unidades())

for N in (400, 300):
    etiquetas, doc = [], []
    for uid in todas[:N]:
        campos = lector.campos_de_unidad(uid)
        if not campos.get("disponible"):
            continue
        _, evs = adaptar_unidad(
            uid, campos, periodo=campos.get("periodo") or "2026-1S",
            id_asignatura=campos.get("id_asignatura") or "",
            grupo=campos.get("grupo") or "",
        )
        etiquetas.append(construir_referencia_r07(evs, unidad_id=uid).valor_binario)
        doc.append(1 if (campos.get("n_docentes_distintos") or 0) > 0 else 0)
    acuerdo = sum(1 for a, b in zip(doc, etiquetas) if a == b) / len(etiquetas)
    print(f"N={N}: acuerdo 'docentes>0' = {acuerdo:.4f}  "
          f"(pos ref={sum(etiquetas)}, pos regla={sum(doc)}, n={len(etiquetas)})")

print()
print("=== EXPLICACION ===")
print("El corte de unidades NO es una muestra aleatoria: es el prefijo ordenado")
print("por unidad_id, que agrupa por codigo de asignatura y por plan. Distintos")
print("cortes cubren subpoblaciones con distinta prevalencia.")
print()
print("=== MEDICION SOBRE EL UNIVERSO COMPLETO (referencia) ===")
etiquetas, doc = [], []
for uid in todas:
    campos = lector.campos_de_unidad(uid)
    if not campos.get("disponible"):
        continue
    _, evs = adaptar_unidad(
        uid, campos, periodo=campos.get("periodo") or "2026-1S",
        id_asignatura=campos.get("id_asignatura") or "",
        grupo=campos.get("grupo") or "",
    )
    etiquetas.append(construir_referencia_r07(evs, unidad_id=uid).valor_binario)
    doc.append(1 if (campos.get("n_docentes_distintos") or 0) > 0 else 0)

acuerdo = sum(1 for a, b in zip(doc, etiquetas) if a == b) / len(etiquetas)
print(f"UNIVERSO n={len(etiquetas)}: acuerdo = {acuerdo:.4f}")
print(f"  positivos por referencia = {sum(etiquetas)} ({100*sum(etiquetas)/len(etiquetas):.1f}%)")
print(f"  positivos por regla      = {sum(doc)} ({100*sum(doc)/len(doc):.1f}%)")

# Desacuerdos
desac = [(e, d) for e, d in zip(etiquetas, doc) if e != d]
print(f"  desacuerdos = {len(desac)}")
from collections import Counter
print(f"  tipos (ref, regla) = {Counter(desac)}")

print()
print("=== CONCLUSION ===")
print("La cifra que debe publicarse es la del UNIVERSO COMPLETO, no la de un")
print("prefijo. Un corte arbitrario produce una estimacion sesgada porque las")
print("unidades estan ordenadas por codigo, no aleatorizadas.")
