import json, numpy as np, pandas as pd, sys
from pathlib import Path
sys.path.insert(0,".")
from workflow_rt01 import consolidar
from actores_rt01 import evaluar_A, evaluar_B, evidencias_de
def jl(p):
    out=[]
    with open(p,encoding="utf-8") as f:
        for l in f:
            l=l.strip()
            if l: out.append(json.loads(l))
    return out
D05=Path("..")/"05_EJECUCIONES"
aj=pd.DataFrame(jl(D05/"AJUSTES_COORDINADOR.jsonl"))
ea=pd.DataFrame(jl(D05/"EVALUACIONES_A.jsonl"))
print("=== E05: ¿por que no se corrige? ===")
ids=ea[ea["escenario"]=="E05_INFORMACION_INCOMPLETA"]["expediente_id"].unique()[:3]
for e in ids:
    print("exp:",e)
    for c in [1,2,3]:
        s=aj[(aj["expediente_id"]==e)&(aj["ciclo"]==c)]
        if len(s):
            print("  ciclo",c,"cambios:",json.dumps(s.iloc[0]["cambios"],ensure_ascii=False)[:400])
    for f in ["REEVALUACION_1","REEVALUACION_2","REEVALUACION_3"]:
        r=ea[(ea["expediente_id"]==e)&(ea["fase"]==f)]
        if len(r):
            r=r.iloc[0]
            print("  ",f,"score=",r["score"],"p_dev=",r["p_requiere_devolucion"],"novedades=",[n["campo"] for n in r["novedades"]])
