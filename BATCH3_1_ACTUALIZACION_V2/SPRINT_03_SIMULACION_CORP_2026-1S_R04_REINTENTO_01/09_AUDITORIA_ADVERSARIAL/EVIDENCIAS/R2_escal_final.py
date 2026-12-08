import json, pandas as pd, numpy as np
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
m=rf.merge(u,left_on="unidad_id",right_on="UNIDAD_TOKEN",how="left").merge(o[["expediente_id","corregible","novedad_residual","novedad"]],on="expediente_id",suffixes=("","_o"))
sd=m["n_docentes"].fillna(0)==0; esc=m["escalamiento"].astype(bool)
print("=== ESCALAMIENTO: explicacion por ausencia de docente ===")
print(f"  escalan total: {int(esc.sum())}")
print(f"   - sin docente  : {int((esc&sd).sum())}  ({100*(esc&sd).sum()/esc.sum():.2f} % del escalamiento)")
print(f"   - con docente  : {int((esc&~sd).sum())}  ({100*(esc&~sd).sum()/esc.sum():.2f} % del escalamiento)  <-- NO explicado por docente")
print()
print("  De los que escalan CON docente, por corregible:")
cd=m[esc&~sd]
print("   ",cd["corregible"].value_counts().to_dict())
print()
print("=== Techo estructural: el escalamiento NO puede ser < X por diseno ===")
print("  corregible='parcial' (153) + 'reincide' (110) escalan SIEMPRE:")
print("   ->", int(((m['corregible'].isin(['parcial','reincide']))&esc).sum()), "de", int(m['corregible'].isin(['parcial','reincide']).sum()))
print("  E05 (275, corregible=True) escala 100% por bucle inutil:")
print("   ->", int(((m['escenario']=='E05_INFORMACION_INCOMPLETA')&esc).sum()), "de", int((m['escenario']=='E05_INFORMACION_INCOMPLETA').sum()))
print("  E12 (125, SIN_DATO) escala 100%:")
print("   ->", int(((m['escenario']=='E12_CASO_LIMITROFE')&esc).sum()))
print()
base = ((m['corregible'].isin(['parcial','reincide'])).sum() + (m['escenario']=='E05_INFORMACION_INCOMPLETA').sum() + (m['escenario']=='E12_CASO_LIMITROFE').sum())
print(f"  ESCALAMIENTO ESTRUCTURALMENTE FORZADO = {base} de {len(m)} = {100*base/len(m):.2f} %")
print(f"  escalamiento observado = {int(esc.sum())} = {100*esc.mean():.2f} %")
print(f"  -> {100*(esc.sum()-base)/esc.sum():.2f} % del escalamiento NO obedece a la fuente sino al diseno del ciclo")
