import json, numpy as np, pandas as pd
from pathlib import Path
def jl(p):
    out=[]
    with open(p,encoding="utf-8") as f:
        for l in f:
            l=l.strip()
            if l: out.append(json.loads(l))
    return out
D05=Path("..")/"05_EJECUCIONES"; D02=Path("..")/"02_ESCENARIOS_SINTETICOS"
rf=pd.DataFrame(jl(D05/"RESULTADOS_FINALES.jsonl"))
o=pd.read_parquet(D02/"Y_ORACULO_SINTETICO_R04.parquet")
m=rf.merge(o[["expediente_id","novedad","novedad_residual","corregible","escenario"]],on="expediente_id",suffixes=("","_o"))
print("=== CONTRADICCION: escalamiento vs novedad_residual del oraculo ===")
ct=pd.crosstab(m["escalamiento"], m["novedad_residual"])
print(ct)
print()
print("escalan con novedad_residual=False:", int(((m['escalamiento'])&(~m['novedad_residual'])).sum()))
print("NO escalan con novedad_residual=True:", int(((~m['escalamiento'])&(m['novedad_residual'])).sum()))
print()
sub=m[(m["escalamiento"])&(~m["novedad_residual"])]
print("perfil de los que escalan SIN novedad residual:")
print("  escenarios:", sub["escenario"].value_counts().to_dict())
print("  corregible:", sub["corregible"].value_counts().to_dict())
print("  n_ciclos:", sub["n_ciclos"].value_counts().to_dict())
print()
print("=== El evento 2 se define 'not novedad_residual' -> estos 367 deberian estar LISTOS ===")
print("y_lista==True y escalamiento==True:", int(((m['escalamiento'])&(m['estado_final']=='ESCALAMIENTO_REQUERIDO')).sum()))
print()
print("=== escalamiento explicado por docente ===")
u=pd.read_parquet(Path("..")/"01_FUENTE_SEUDONIMIZADA"/"UNIDADES_2026_1S.parquet")[["UNIDAD_TOKEN","n_docentes"]]
m2=rf.merge(u,left_on="unidad_id",right_on="UNIDAD_TOKEN",how="left")
sd=m2["n_docentes"].fillna(0)==0
print("tasa SIN docente:",round(m2.loc[sd,'escalamiento'].mean(),4)," CON docente:",round(m2.loc[~sd,'escalamiento'].mean(),4))
print("de 1136 escalamientos, sin docente:",int((m2['escalamiento']&sd).sum()))
print("con docente y escalamiento:", int((m2['escalamiento']&~sd).sum()))
sub2=m2[m2["escalamiento"]&~sd].merge(o[["expediente_id","escenario","corregible"]],on="expediente_id")
print("  escenarios de los que escalan CON docente:", sub2["escenario"].value_counts().to_dict())
print("  corregible de esos:", sub2["corregible"].value_counts().to_dict())
