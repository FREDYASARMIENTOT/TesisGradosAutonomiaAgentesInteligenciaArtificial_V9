"""Inspección de columnas reales y campos de unidad. Script temporal."""
from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.services.oferta_contratos import COL, HOJA_ESPERADA, N_COLUMNAS
from app.services.oferta_reader import LectorOferta, localizar_fuentes

print("=== COL ===")
for k, v in COL.items():
    print(f"  {k}: {v}")

print()
print("=== FUENTES ===")
fuentes = localizar_fuentes()
for k, v in fuentes.items():
    print(f"  {k}: {v}")

print()
print("=== CAMPOS DE UNA UNIDAD REAL (2026-1S) ===")
encontradas = fuentes["encontradas"]
ruta = next(v for k, v in encontradas.items() if "1S" in k.upper())
print(f"  ruta={ruta}")
lector = LectorOferta(ruta)
unidades = lector.unidades()
print(f"  n_unidades={len(unidades)}")
primera = sorted(unidades)[0]
campos = lector.campos_de_unidad(primera)
print(f"  unidad={primera}")
for k, v in campos.items():
    print(f"    {k}: {v!r}")
print(f"  registros de la unidad: {len(unidades[primera])}")
