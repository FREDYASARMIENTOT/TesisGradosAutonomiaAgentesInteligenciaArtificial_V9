import sys, numpy as np, json
sys.path.insert(0,".")
# AUDITORIA DE PRUEBAS VACUAS
print("=== P03 depende de un veredicto AUTODECLARADO en INVENTARIO ===")
inv=json.loads(open("../01_FUENTE_SEUDONIMIZADA/INVENTARIO_2026_1S.json",encoding="utf-8").read())
c=inv.get("control_ausencia_docente",{})
print("  veredicto guardado:",c.get("veredicto"), "-> P03 solo comprueba c['veredicto']=='PASA'")
print("  Es un control que se autodeclara: no mide nada de forma independiente.")
print()
print("=== P17 control negativo: ¿es falsable? ===")
from estadistica_rt01 import contraste_permutacion
rng=np.random.default_rng(1); n=400
y=rng.integers(0,2,n); p=rng.random(n)   # senal ALEATORIA
c=contraste_permutacion(y,p,n_perm=100)
print("  senal ALEATORIA -> valor_p:",c["valor_p_empirico"]," rechaza:",c["rechaza_H0"])
print("  P17 solo exige 'valor_p is not None and vector_nulo_crudo in c' -> PASA con senal aleatoria")
print()
print("=== P19/P23/P24: solo comprueban EXISTENCIA de campos ===")
print("  P19: 'req <= set(ev1[p])' -> no valida ningun valor")
print("  P23: 'cohen_kappa is not None and n>0'")
print("  P24: 'all(r in c for r in req)'")
print()
print("=== M3: ¿muta el motor? ===")
print("  M3 lee DOCENTE_TOKEN de la fuente y cuenta. NO muta el motor.")
print("  Es una comprobacion de datos, no un mutante.")
print()
print("=== M4: ¿muta el motor? ===")
print("  M4 comprueba que el parquet del oraculo no tiene columnas de prediccion.")
print("  Es una comprobacion de esquema. NO muta el motor, NO ejerce ninguna funcion.")
