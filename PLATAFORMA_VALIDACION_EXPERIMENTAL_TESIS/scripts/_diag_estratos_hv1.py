"""Diagnostica por que los estratos E1, E4 y E5 quedan vacios."""
from __future__ import annotations

import os
import sys
from collections import Counter

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RAIZ)

from app.services.oferta_reader import LectorOferta, localizar_fuentes
from app.services.r07_adaptador import adaptar_unidad
from engines.r07.oraculo import construir_referencia_r07

fuentes = localizar_fuentes()["encontradas"]
ruta = next(v for k, v in fuentes.items() if "1S" in k.upper())
lector = LectorOferta(ruta)

n = 0
cats: Counter = Counter()
rasgos: Counter = Counter()
for uid in sorted(lector.unidades()):
    campos = lector.campos_de_unidad(uid)
    if not campos.get("disponible"):
        continue
    _, evs = adaptar_unidad(
        uid, campos, periodo=campos.get("periodo") or "2026-1S",
        id_asignatura=campos.get("id_asignatura") or "",
        grupo=campos.get("grupo") or "",
    )
    ref = construir_referencia_r07(evs, unidad_id=uid)
    n += 1
    cats[ref.categoria] += 1
    rasgos[f"creditos>0:{(campos.get('creditos') or 0) > 0}"] += 1
    rasgos[f"docentes>0:{(campos.get('n_docentes_distintos') or 0) > 0}"] += 1
    rasgos[f"n_filas>1:{(campos.get('n_filas') or 0) > 1}"] += 1
    rasgos[f"sobrecupo:{bool(campos.get('inscritos_superan_capacidad'))}"] += 1
    rasgos[f"tiene_plan:{bool(campos.get('plan') or campos.get('id_plan'))}"] += 1

print(f"Universo 2026-1S: {n}")
print("\nCategorias de la referencia:")
for k, v in cats.most_common():
    print(f"  {k:45s} {v:5d} ({100*v/n:.1f}%)")
print("\nRasgos observados:")
for k, v in sorted(rasgos.items()):
    print(f"  {k:28s} {v:5d}")

print()
print("=== POR QUE E1, E4 y E5 QUEDAN VACIOS ===")
print("""
La causa es el ORDEN de las reglas de clasificacion, no la ausencia de casos:

- E2 se evalua ANTES que E1: si falta creditos o docentes -> E2.
  Pero E5 (NO_COHERENTE) tambien requiere que falte creditos o docentes,
  porque las dimensiones esenciales SON creditos y docentes.
  => Todo caso E5 cae primero en E2. E5 queda inalcanzable.

- E4 (evidencia posterior) no se evalua en ningun punto de la cadena.
  => E4 nunca se asigna.

- E1 (evidencia suficiente) queda al final, pero E6 (n_filas>1) y
  E7 (sin plan) se evaluan antes y absorben casi todo:
  1891 unidades tienen n_filas>1 y 1400 no tienen plan.
  => E1 casi nunca se alcanza.
""")
