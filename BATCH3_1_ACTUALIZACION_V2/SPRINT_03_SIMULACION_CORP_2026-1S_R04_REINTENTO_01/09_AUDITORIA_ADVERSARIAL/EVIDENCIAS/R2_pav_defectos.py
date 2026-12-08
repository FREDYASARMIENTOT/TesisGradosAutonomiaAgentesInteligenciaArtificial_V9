import sys, numpy as np
sys.path.insert(0,".")
from estadistica_rt01 import pav_ajustar, pav_aplicar, evaluar_calibracion, auc, ece
rng=np.random.default_rng(3)

print("=== DEFECTO 1: 20 bloques que colapsan a 1 valor en la practica ===")
n=4000
p=np.full(n,0.2); y=np.zeros(n,dtype=int)   # TRAIN sin eventos
bl=pav_ajustar(p,y)
print("  bloques:",len(bl)," p_bloque distintos:", sorted({round(b['p_bloque'],6) for b in bl}))
pc=pav_aplicar(p,bl); print("  salida distintos:", len(set(np.round(pc,9))))
cal=evaluar_calibracion(y,p,pc,bl)
print("  colapsa_a_constante:",cal["colapsa_a_constante"]," veredicto:",cal["veredicto"])
print("  n_bloques reportado:",cal["n_bloques"]," -> el criterio '>=2 bloques' NO detecta el colapso real")

print()
print("=== DEFECTO 2: TRAIN con prevalencia 0 o 1 -> constante trivial gana ===")
p=rng.random(n); y=np.ones(n,dtype=int)
bl=pav_ajustar(p,y); pc=pav_aplicar(p,bl)
cal=evaluar_calibracion(y,p,pc,bl)
print("  TRAIN prevalencia=1 -> bloques:",len(bl)," salida distintos:",len(set(np.round(pc,9))))
print("  veredicto:",cal["veredicto"]," ece_cal:",cal["ece_calibrado"]," ece_constante:",cal["ece_constante_prevalencia_informativo"])
print("  AUC sin:",cal["auc_sin_calibrar"]," AUC con:",cal["auc_calibrado"])

print()
print("=== DEFECTO 3: criterio 'mejora_vs_crudo' es casi inevitable (ECE calibrado casi siempre < crudo) ===")
import itertools
gana=0; tot=0
for s in range(40):
    r=np.random.default_rng(s); nn=1200
    pp=r.random(nn); yy=(r.random(nn)<0.5).astype(int)   # senal INDEPENDIENTE de y
    b=pav_ajustar(pp,yy); q=pav_aplicar(pp,b)
    c=evaluar_calibracion(yy,pp,q,b)
    tot+=1; gana+= int(c["calibracion_utilizable"])
print(f"  senales PURAMENTE ALEATORIAS (AUC~0.5) declaradas UTILIZABLE: {gana}/{tot}")

print()
print("=== DEFECTO 4: caso (j) reproducido en grande ===")
n=5000
p=np.concatenate([np.zeros(n//2), np.ones(n//2)])
y=np.zeros(n,dtype=int)
bl=pav_ajustar(p,y); pc=pav_aplicar(p,bl)
print("  bloques:",len(bl)," salida distintos:",len(set(np.round(pc,9))), " AUC:",auc(y,p))
cal=evaluar_calibracion(y,p,pc,bl)
print("  veredicto:",cal["veredicto"],"-> la salida es CONSTANTE pero se declara UTILIZABLE")
