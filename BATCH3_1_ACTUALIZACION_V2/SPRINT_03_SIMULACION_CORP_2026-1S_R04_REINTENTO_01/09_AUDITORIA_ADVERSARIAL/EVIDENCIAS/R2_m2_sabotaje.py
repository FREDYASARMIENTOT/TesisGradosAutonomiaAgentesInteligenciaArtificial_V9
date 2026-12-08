import sys, numpy as np
sys.path.insert(0,".")
import estadistica_rt01 as E
from estadistica_rt01 import pav_ajustar, pav_aplicar, evaluar_calibracion, ece, auc

print("=== M2: el mutante ¿detecta un sabotaje REAL del motor? ===")
rng=np.random.default_rng(7); n=2000
p=np.array([0.0,0.1,0.3,0.5,0.8])[rng.integers(0,5,n)]
y=(rng.random(n)<(0.15+0.7*p)).astype(int)
bl=pav_ajustar(p,y); pc=pav_aplicar(p,bl)
print(" normal:", evaluar_calibracion(y,p,pc,bl)["veredicto"])

# SABOTAJE 1: pav_aplicar devuelve la senal cruda (no calibra)
orig_ap=E.pav_aplicar
E.pav_aplicar=lambda pp,bb: np.asarray(pp,float)
bl2=pav_ajustar(p,y); pc2=E.pav_aplicar(p,bl2)
c=evaluar_calibracion(y,p,pc2,bl2)
print(" SABOTAJE pav_aplicar=identidad ->", c["veredicto"], "| detectado:", c["veredicto"]=="NO_UTILIZABLE")
E.pav_aplicar=orig_ap

# SABOTAJE 2: pav_ajustar devuelve UN bloque
orig_aj=E.pav_ajustar
E.pav_ajustar=lambda pp,yy: [{"n_obs":len(pp),"n_eventos":float(np.sum(yy)),"n_no_eventos":float(len(pp)-np.sum(yy)),
                              "p_bloque":float(np.mean(yy)),"p_min":0.0,"p_max":1.0,"interpretable":False}]
bl3=E.pav_ajustar(p,y); pc3=E.pav_aplicar(p,bl3)
c=evaluar_calibracion(y,p,pc3,bl3)
print(" SABOTAJE pav_ajustar=1 bloque ->", c["veredicto"], "| detectado:", c["veredicto"]=="NO_UTILIZABLE")
E.pav_ajustar=orig_aj

# SABOTAJE 3: la escalera MONOTONA pero INVERTIDA (mayor p -> menor p_bloque)
bl4=[dict(b) for b in bl]
for i,b in enumerate(bl4): b["p_bloque"]=1.0-b["p_bloque"]
bl4=sorted(bl4,key=lambda b:b["p_bloque"])
pc4=pav_aplicar(p,bl4)
c=evaluar_calibracion(y,p,pc4,bl4)
print(" SABOTAJE escalera invertida ->", c["veredicto"], "| AUC:",c["auc_sin_calibrar"],"->",c["auc_calibrado"])
print("   ¿lo detecta?", c["veredicto"]=="NO_UTILIZABLE", " motivo:", c["motivo_no_utilizable"])
