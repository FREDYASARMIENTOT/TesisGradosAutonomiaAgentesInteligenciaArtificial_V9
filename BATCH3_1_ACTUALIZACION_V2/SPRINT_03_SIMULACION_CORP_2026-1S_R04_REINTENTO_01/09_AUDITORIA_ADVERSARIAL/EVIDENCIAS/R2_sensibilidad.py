import sys, json, itertools
import numpy as np
sys.path.insert(0,".")
import actores_rt01 as A
from actores_rt01 import RUBRICA_A, RUBRICA_B, evaluar_A, evaluar_B, evidencias_de

ev = evidencias_de({"creditos": None, "capacidad_max": None, "n_dias_distintos": 0,
                    "hora_min": None, "hora_max": "", "n_docentes": 0,
                    "n_salones_distintos": 0, "inscritos_max": None, "pct_activo": 0.0,
                    "n_inactivos": 3, "n_actividades": 2})
print("=== 1. SENSIBILIDAD BARRIDA (evidencia CON defecto) ===")
dims=["academica","operativa","ambas","indeterminada","operativa_sutil"]
for rol,fn,R,umb in [("A",evaluar_A,RUBRICA_A,0.45),("B",evaluar_B,RUBRICA_B,0.55)]:
    fila=[]
    for d in dims:
        r=fn(ev,d); fila.append((d, r["p_requiere_devolucion"], r["p_requiere_devolucion"]>=umb))
    print(f" {rol}: "+" | ".join(f"{d}={p:.4f}{'*' if dv else ''}" for d,p,dv in fila))

print()
print("=== 2. MUTACION: sensibilidad_por_dimension = constante 0.5 ===")
ev2=dict(ev)
orig_a=dict(RUBRICA_A["sensibilidad_por_dimension"]); orig_b=dict(RUBRICA_B["sensibilidad_por_dimension"])
for d in dims:
    RUBRICA_A["sensibilidad_por_dimension"][d]=0.5
    RUBRICA_B["sensibilidad_por_dimension"][d]=0.5
for rol,fn in [("A",evaluar_A),("B",evaluar_B)]:
    print(f" {rol}: "+" | ".join(f"{d}={fn(ev,d)['p_requiere_devolucion']:.4f}" for d in dims))
RUBRICA_A["sensibilidad_por_dimension"].update(orig_a); RUBRICA_B["sensibilidad_por_dimension"].update(orig_b)

print()
print("=== 3. MUTACION: sensibilidad_por_dimension = 0 SIEMPRE (borrada) ===")
for d in dims:
    RUBRICA_A["sensibilidad_por_dimension"][d]=0.0
    RUBRICA_B["sensibilidad_por_dimension"][d]=0.0
for rol,fn,umb in [("A",evaluar_A,0.45),("B",evaluar_B,0.55)]:
    print(f" {rol}: "+" | ".join(f"{d}={fn(ev,d)['p_requiere_devolucion']:.4f}" for d in dims))
RUBRICA_A["sensibilidad_por_dimension"].update(orig_a); RUBRICA_B["sensibilidad_por_dimension"].update(orig_b)

print()
print("=== 4. MUTACION: clave ausente (dimension no declarada) ===")
print(" A dim='E99_INEXISTENTE':", evaluar_A(ev,"E99_INEXISTENTE")["p_requiere_devolucion"])
print(" A dim=None:", evaluar_A(ev,None)["p_requiere_devolucion"])

print()
print("=== 5. EVIDENCIA LIMPIA (sin novedad) ===")
ev_bueno = evidencias_de({"creditos": 3.0, "capacidad_max": 30.0, "n_dias_distintos": 2,
                          "hora_min": "07:00", "hora_max": "09:00", "n_docentes": 1,
                          "n_salones_distintos": 1, "inscritos_max": 20.0,
                          "pct_activo": 1.0, "n_inactivos": 0, "n_actividades": 3})
for rol,fn,umb in [("A",evaluar_A,0.45),("B",evaluar_B,0.55)]:
    print(f" {rol}: "+" | ".join(f"{d}={fn(ev_bueno,d)['p_requiere_devolucion']:.4f}" for d in dims))
