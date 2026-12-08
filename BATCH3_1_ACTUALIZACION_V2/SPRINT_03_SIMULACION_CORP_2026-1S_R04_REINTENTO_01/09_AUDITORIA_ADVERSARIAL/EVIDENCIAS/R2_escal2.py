import json, numpy as np, pandas as pd
from pathlib import Path
def jl(p):
    out=[]
    with open(p,encoding="utf-8") as f:
        for l in f:
            l=l.strip()
            if l: out.append(json.loads(l))
    return out
rf=pd.DataFrame(jl(Path("..")/"05_EJECUCIONES"/"RESULTADOS_FINALES.jsonl"))
o=pd.read_parquet(Path("..")/"02_ESCENARIOS_SINTETICOS"/"Y_ORACULO_SINTETICO_R04.parquet")
u=pd.read_parquet(Path("..")/"01_FUENTE_SEUDONIMIZADA"/"UNIDADES_2026_1S.parquet")[["UNIDAD_TOKEN","n_docentes"]]
m=rf.merge(u,left_on="unidad_id",right_on="UNIDAD_TOKEN",how="left").merge(o[["expediente_id","corregible"]],on="expediente_id",suffixes=("","_o"))
sd=m["n_docentes"].fillna(0)==0
c=m[m["escalamiento"]&~sd]
print("escalan CON docente:",len(c))
print(" corregible:", c["corregible"].value_counts().to_dict())
# ¿cuantos escalamientos NO se explican ni por docente ni por corregible no-True?
c2=c[c["corregible"]=="True"]
print("  con docente Y corregible=True (NO explicados):", len(c2))
print("  escenarios:", c2["escenario"].value_counts().to_dict())
print()
# Verificacion: de los corregible=True, cuantos escalan por intentos fallidos
allT=m[m["corregible"]=="True"]
print("corregible=True total:",len(allT)," escalan:",int(allT["escalamiento"].sum()), "=",round(100*allT['escalamiento'].mean(),2),"%")
p=0.88
print("prob de fallar 3 intentos seguidos con p=0.88:", round((1-p)**3,6))
print("tasa observada de escalamiento en corregible=True:", round(allT['escalamiento'].mean(),4))
