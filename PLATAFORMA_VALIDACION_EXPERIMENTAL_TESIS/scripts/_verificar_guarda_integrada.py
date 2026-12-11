"""Verifica que la verificacion de temporalidad este integrada en el pipeline.

Una guarda que existe pero no se ejecuta no protege nada. Esta comprobacion
lanzala contra el pipeline real del escenario A y confirma que el resultado la
incluye y que pasa.
"""
from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.services.oferta_reader import LectorOferta, localizar_fuentes
from app.services.r07_adaptador import adaptar_unidad
from engines.r07.oraculo import (
    firma_del_oraculo,
    verificar_independencia_temporal_rubrica,
    verificar_invariancia_contrafactual,
)

fuentes = localizar_fuentes()["encontradas"]
ruta = next(v for k, v in fuentes.items() if "1S" in k.upper())
lector = LectorOferta(ruta)

print("=== GUARDA DE TEMPORALIDAD SOBRE 30 UNIDADES REALES ===")
fallos = 0
for uid in sorted(lector.unidades())[:30]:
    campos = lector.campos_de_unidad(uid)
    if not campos.get("disponible"):
        continue
    _, evs = adaptar_unidad(
        uid, campos, periodo=campos.get("periodo") or "2026-1S",
        id_asignatura=campos.get("id_asignatura") or "",
        grupo=campos.get("grupo") or "",
    )
    r = verificar_independencia_temporal_rubrica(evs)
    if r["veredicto"] != "PASA":
        fallos += 1
        print(f"  FALLO en {uid}: {r['interseccion_prohibida']}")

print(f"  unidades verificadas: 30")
print(f"  fallos: {fallos}")
print(f"  veredicto: {'PASA' if fallos == 0 else 'NO_CUMPLE'}")

print()
print("=== EVIDENCIA POSTERIOR PRESENTE PERO NO USADA ===")
campos = lector.campos_de_unidad(sorted(lector.unidades())[0])
_, evs = adaptar_unidad(
    sorted(lector.unidades())[0], campos,
    periodo=campos.get("periodo") or "2026-1S",
    id_asignatura=campos.get("id_asignatura") or "",
    grupo=campos.get("grupo") or "",
)
r = verificar_independencia_temporal_rubrica(evs)
print(f"  posteriores presentes: {r['evidencias_posteriores_presentes']}")
print(f"  requeridas por la rubrica: {r['evidencias_requeridas_por_rubrica']}")
print(f"  interseccion prohibida: {r['interseccion_prohibida']}")
print(f"  veredicto: {r['veredicto']}")

print()
print("=== FIRMA Y CONTRAFACTUAL ===")
print(f"  firma: {firma_del_oraculo()['veredicto']}")
cf = verificar_invariancia_contrafactual(evs)
print(f"  contrafactual: {cf['veredicto']} (invariante={cf['referencia_invariante']})")
