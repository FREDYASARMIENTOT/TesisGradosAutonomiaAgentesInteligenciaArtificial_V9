"""Diagnostico: por que la rubrica aprueba 100/100 en la muestra de 100 unidades."""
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
todas = lector.unidades()

# Sobre TODO el universo, no solo la muestra
print("=== RUBRICA SOBRE EL UNIVERSO COMPLETO (4274 unidades) ===")
conteo: dict[str, int] = {}
puntajes: list[float] = []
por_dim: dict[str, dict[str, int]] = {}
N = len(todas)
for i, uid in enumerate(sorted(todas)):
    campos = lector.campos_de_unidad(uid)
    if not campos.get("disponible"):
        continue
    u, evs = adaptar_unidad(
        uid, campos,
        periodo=campos.get("periodo") or "2026-1S",
        id_asignatura=campos.get("id_asignatura") or "",
        grupo=campos.get("grupo") or "",
    )
    r = construir_referencia_r07(evs, unidad_id=uid)
    conteo[r.categoria] = conteo.get(r.categoria, 0) + 1
    puntajes.append(r.puntuacion)
    for k, v in r.componentes.items():
        por_dim.setdefault(k, {})
        key = "NO_EVALUABLE" if v < 0 else f"{v:.2f}"
        por_dim[k][key] = por_dim[k].get(key, 0) + 1

print(f"  n={len(puntajes)}")
print(f"  categorias={conteo}")
import statistics
print(f"  puntaje: min={min(puntajes):.4f} max={max(puntajes):.4f} media={statistics.mean(puntajes):.4f}")
print(f"  valores distintos de puntaje: {len(set(round(p,4) for p in puntajes))}")
print()
print("=== DISTRIBUCION POR DIMENSION ===")
for k, v in sorted(por_dim.items()):
    print(f"  {k}: {dict(sorted(v.items(), key=lambda x: -x[1])[:5])}")
print()
print("=== UMBRAL DE REFERENCIA ===")
from engines.r07.rubrica import UMBRAL_REFERENCIA
print(f"  umbral={UMBRAL_REFERENCIA}")
debajo = sum(1 for p in puntajes if p < UMBRAL_REFERENCIA)
print(f"  unidades por debajo del umbral: {debajo}/{len(puntajes)} ({100*debajo/len(puntajes):.1f}%)")
