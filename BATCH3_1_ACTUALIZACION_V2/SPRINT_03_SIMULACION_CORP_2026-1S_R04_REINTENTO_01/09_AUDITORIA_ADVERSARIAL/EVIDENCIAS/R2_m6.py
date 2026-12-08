import sys, numpy as np
sys.path.insert(0,".")
import actores_rt01 as A
from actores_rt01 import RUBRICA_A, RUBRICA_B, evaluar_A, evaluar_B, evidencias_de
ev=evidencias_de({"creditos":None,"capacidad_max":None,"n_dias_distintos":0,"hora_min":None,
                  "hora_max":"","n_docentes":0,"n_salones_distintos":0,"inscritos_max":None,
                  "pct_activo":0.0,"n_inactivos":3,"n_actividades":2})
print("=== M6: ¿la inversion es robusta o depende del expediente elegido? ===")
a_acad=evaluar_A(ev,"academica")["p_requiere_devolucion"]; a_oper=evaluar_A(ev,"operativa")["p_requiere_devolucion"]
b_acad=evaluar_B(ev,"academica")["p_requiere_devolucion"]; b_oper=evaluar_B(ev,"operativa")["p_requiere_devolucion"]
print(f" M6 exacto: A acad={a_acad} oper={a_oper} acad>oper={a_acad>a_oper}; B acad={b_acad} oper={b_oper} oper>acad={b_oper>b_acad}")
print()
print("=== ¿La inversion de A se sostiene SIN fallo bloqueante? ===")
# expediente con novedad NO bloqueante: solo capacidad ausente (D3=0.4 pero no bloqueante en A)
ev_nb=evidencias_de({"creditos":3.0,"capacidad_max":None,"n_dias_distintos":2,"hora_min":"07:00",
                     "hora_max":"09:00","n_docentes":1,"n_salones_distintos":1,"inscritos_max":20.0,
                     "pct_activo":1.0,"n_inactivos":0,"n_actividades":3})
rA=evaluar_A(ev_nb,"academica"); rA2=evaluar_A(ev_nb,"operativa")
print(" A con solo 'capacidad ausente' (bloqueante_falla=",rA["bloqueante_falla"],")")
print("   academica:",rA["p_requiere_devolucion"]," operativa:",rA2["p_requiere_devolucion"]," -> acad>oper:",rA["p_requiere_devolucion"]>rA2["p_requiere_devolucion"])
rB=evaluar_B(ev_nb,"academica"); rB2=evaluar_B(ev_nb,"operativa")
print("   B academica:",rB["p_requiere_devolucion"]," operativa:",rB2["p_requiere_devolucion"]," -> oper>acad:",rB2["p_requiere_devolucion"]>rB["p_requiere_devolucion"])
print()
print("=== ¿La inversion de A es CAUSAL o efecto del suelo del 'max(..., p_dev_bloqueante)'? ===")
print(" A academica sens=0.95 -> sesgo +0.45 ; A operativa sens=0.55 -> sesgo +0.05")
x=0.5+(0.75-0.5)*0.75
print("  gravedad 0.75 -> x_c =",round(x,4))
print("  academica: x_c+0.45 =",round(min(x+0.45,1.0),4)," -> SATURADO en 1.0")
print("  operativa: x_c+0.05 =",round(x+0.05,4))
print("  En el caso M6, academica satura a 1.0 y operativa da 0.7375 -> la 'inversion' es saturacion, no proporcionalidad")
