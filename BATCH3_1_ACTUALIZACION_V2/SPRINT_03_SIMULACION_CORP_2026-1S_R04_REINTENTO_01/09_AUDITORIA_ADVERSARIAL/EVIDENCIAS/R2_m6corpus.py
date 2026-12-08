import json, pandas as pd, numpy as np
from pathlib import Path
def jl(p):
    out=[]
    with open(p,encoding="utf-8") as f:
        for l in f:
            l=l.strip()
            if l: out.append(json.loads(l))
    return out
ea=pd.DataFrame(jl(Path("..")/"05_EJECUCIONES"/"EVALUACIONES_A.jsonl"))
o=pd.read_parquet(Path("..")/"02_ESCENARIOS_SINTETICOS"/"Y_ORACULO_SINTETICO_R04.parquet")[["expediente_id","dimension","escenario"]]
ini=ea[ea["fase"]=="INICIAL"].merge(o,on="expediente_id")
print(ini.groupby("dimension").agg(n=("score","size"), score=("score","mean"),
      p_dev=("p_requiere_devolucion","mean"), sens=("sensibilidad_aplicada","mean")).round(4))
print()
print("Coherencia sensibilidad_aplicada vs dimension:")
print(ini.groupby(["dimension","sensibilidad_aplicada"]).size().unstack(fill_value=0))
print()
print("dimension_escenario == dimension del oraculo:", bool((ini["dimension_escenario"]==ini["dimension"]).all()))
