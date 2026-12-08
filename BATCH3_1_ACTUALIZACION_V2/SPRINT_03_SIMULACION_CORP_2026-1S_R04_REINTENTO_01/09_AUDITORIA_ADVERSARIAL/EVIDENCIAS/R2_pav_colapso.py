import sys, json, math
import numpy as np
sys.path.insert(0,".")
from estadistica_rt01 import pav_ajustar, pav_aplicar, evaluar_calibracion, auc, ece, brier
rng=np.random.default_rng(11)

def caso(nombre, p, y, esperado=None):
    bl=pav_ajustar(p,y); pc=pav_aplicar(p,bl)
    cal=evaluar_calibracion(y,p,pc,bl)
    print(f"{nombre}")
    print(f"   bloques={len(bl)} distintos_salida={len(set(np.round(pc,9)))} "
          f"ECE {cal['ece_sin_calibrar']:.4f}->{cal['ece_calibrado']:.4f} "
          f"AUC {cal['auc_sin_calibrar']} -> {cal['auc_calibrado']} "
          f"| {cal['veredicto']} | ref={cal['auc_de_referencia']}")
    print(f"   motivo: {cal['motivo_no_utilizable']}")
    return cal

n=3000
# (a) senal constante
caso("(a) senal CONSTANTE", np.full(n,0.7), (rng.random(n)<0.7).astype(int))
# (b) senal perfectamente monotona creciente con y
p=rng.random(n); y=(rng.random(n)<p).astype(int)
caso("(b) senal bien calibrada por construccion", p, y)
# (c) senal INVERTIDA (AUC<0.5)
p=rng.random(n); y=(rng.random(n)<(1-p)).astype(int)
caso("(c) senal INVERTIDA", p, y)
# (d) senal con 2 valores, uno con prevalencia 0
p=np.where(rng.random(n)<0.5,0.1,0.9); y=np.where(p>0.5,1,0)
caso("(d) senal PERFECTA (separable)", p, y)
# (e) senal totalmente no informativa
p=rng.random(n); y=(rng.random(n)<0.3).astype(int)
caso("(e) senal NO informativa", p, y)
# (f) senal con un solo valor distinto -> max_bloques
caso("(f) senal de 1 valor", np.full(n,0.3), (rng.random(n)<0.3).astype(int))
# (g) senal muy concentrada (casi constante)
p=np.where(rng.random(n)<0.995,0.93,rng.random(n)); y=(rng.random(n)<0.93).astype(int)
caso("(g) senal casi constante", p, y)
# (h) senal monotona DECRECIENTE con y (PAV debe colapsar)
p=rng.random(n); y=(rng.random(n)<0.9-0.7*p).astype(int)
caso("(h) senal decreciente con y", p, y)
# (i) n pequeno
p=rng.random(30); y=(rng.random(30)<p).astype(int)
caso("(i) n=30", p, y)
# (j) TRAIN sin eventos
p=rng.random(500); y=np.zeros(500,dtype=int)
try:
    caso("(j) TRAIN sin eventos", p, y)
except Exception as e:
    print("(j) EXCEPCION:", type(e).__name__, e)
