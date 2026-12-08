import sys, numpy as np
sys.path.insert(0,".")
from actores_rt01 import evaluar_A, evaluar_B, evidencias_de
# E05: se quita n_dias_distintos=0 y hora_min=None (la novedad real del overlay)
# El coordinador corrige hora_max a 18:00 pero NO restaura n_dias_distintos ni hora_min
print("=== E05 tras 'corregir' solo hora_max ===")
base={"creditos":3.0,"capacidad_max":30.0,"n_dias_distintos":0,"hora_min":None,
      "hora_max":"18:00","n_docentes":1,"n_salones_distintos":1,"inscritos_max":20.0,
      "pct_activo":1.0,"n_inactivos":0,"n_actividades":3}
ev=evidencias_de(base)
for d in ["academica","operativa"]:
    rA=evaluar_A(ev,d); rB=evaluar_B(ev,d)
    print(f" dim={d}: A score={rA['score']} p_dev={rA['p_requiere_devolucion']} nov={[n['campo'] for n in rA['novedades']]}")
    print(f"          B score={rB['score']} p_dev={rB['p_requiere_devolucion']} nov={[n['campo'] for n in rB['novedades']]}")
print()
print("El coordinador en workflow solo restaura campos de cons['novedades_union'].")
print("novedades_union de E05 tras ciclo 1 =", )
ev2=evidencias_de({**base,"n_dias_distintos":0,"hora_min":None})
r=evaluar_A(ev2,"academica")
print("  campos de novedad de A:",sorted({n['campo'] for n in r['novedades']}))
print("  -> 'n_dias_distintos' y 'hora_min' NUNCA se restauran: no son campos con valor en el contenido")
print()
print("=== Confirmacion: el diccionario cont_nuevo no puede 'arreglar' n_dias_distintos ===")
print("evidencias_de usa n_dias_distintos==0 -> horario_presente=False -> novedad 'horario' persiste")
