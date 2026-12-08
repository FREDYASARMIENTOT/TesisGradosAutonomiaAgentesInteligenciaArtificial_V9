# -*- coding: utf-8 -*-
"""Diagnostica P12: ¿hay sobrescritura real de versiones o es una cadena de corrección?"""
import json
import sys
from collections import defaultdict
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
RT = Path(__file__).resolve().parent.parent
aj = [json.loads(l) for l in open(RT / "05_EJECUCIONES" / "AJUSTES_COORDINADOR.jsonl",
                                  encoding="utf-8") if l.strip()]
orig = {a["version_origen"] for a in aj}
der = {a["version_derivada"] for a in aj}
sol = orig & der
print("=== P12: versiones que aparecen como origen Y como derivada ===")
print("n solapadas:", len(sol))
print("ejemplos:", sorted(sol)[:5])
print()

por_exp = defaultdict(list)
for a in aj:
    por_exp[a["expediente_id"]].append(a)

# Buscar un expediente con 2+ ciclos
multi = [(k, v) for k, v in por_exp.items() if len(v) >= 2]
print("expedientes con 2+ ciclos:", len(multi))
if multi:
    k, v = multi[0]
    print(f"\n=== cadena del expediente {k} ===")
    for a in sorted(v, key=lambda x: x["ciclo"]):
        print(f"  ciclo={a['ciclo']}  origen={a['version_origen']}  ->  derivada={a['version_derivada']}")

# ¿Alguna versión derivada se reutiliza como derivada dos veces con distinto origen?
usos = defaultdict(set)
for a in aj:
    usos[a["version_derivada"]].add(a["version_origen"])
reutil = {k: v for k, v in usos.items() if len(v) > 1}
print("\nversiones derivadas con MÁS DE UN origen distinto:", len(reutil))

# ¿El número de versiones derivadas únicas es igual al número de ajustes?
print("ajustes totales:", len(aj))
print("versiones derivadas únicas:", len({a['version_derivada'] for a in aj}))
print("versiones origen únicas:", len({a['version_origen'] for a in aj}))

print("\n=== INTERPRETACIÓN ===")
print("En una cadena de corrección, la versión derivada del ciclo N es el origen")
print("del ciclo N+1. Eso es una CADENA, no una sobrescritura.")
print("La prueba P12 usaba un criterio mal especificado: comparaba conjuntos")
print("globales en vez de verificar que cada ajuste cree una versión NUEVA")
print("respecto de su propio origen.")
