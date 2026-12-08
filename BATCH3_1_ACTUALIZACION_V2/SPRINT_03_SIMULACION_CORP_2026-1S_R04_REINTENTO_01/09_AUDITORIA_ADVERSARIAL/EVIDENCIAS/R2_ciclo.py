import json, sys, numpy as np, pandas as pd
from pathlib import Path
sys.path.insert(0,".")
from actores_rt01 import RUBRICA_A, RUBRICA_B, evaluar_A, evaluar_B, evidencias_de, PERFIL_COORDINADOR
from workflow_rt01 import consolidar
def jl(p):
    out=[]
    with open(p,encoding="utf-8") as f:
        for l in f:
            l=l.strip()
            if l: out.append(json.loads(l))
    return out
D05=Path("..")/"05_EJECUCIONES"
ea=pd.DataFrame(jl(D05/"EVALUACIONES_A.jsonl")); eb=pd.DataFrame(jl(D05/"EVALUACIONES_B.jsonl"))
ia=ea[ea["fase"]=="INICIAL"].set_index("expediente_id")
ib=eb[eb["fase"]=="INICIAL"].set_index("expediente_id")
rf=pd.DataFrame(jl(D05/"RESULTADOS_FINALES.jsonl"))
print("=== A) ¿el ciclo de revalidacion es real? ===")
print("distintos p_dev A en REEVALUACION_1:", ea[ea["fase"]=="REEVALUACION_1"]["p_requiere_devolucion"].nunique())
print("distintos p_dev A en REEVALUACION_2:", ea[ea["fase"]=="REEVALUACION_2"]["p_requiere_devolucion"].nunique())
print("distintos p_dev A en REEVALUACION_3:", ea[ea["fase"]=="REEVALUACION_3"]["p_requiere_devolucion"].nunique())
rv=pd.DataFrame(jl(D05/"REVALIDACIONES.jsonl"))
print("revalidaciones que SIGUEN devolviendo:", int(rv["devuelve_A"].sum()),"A /",int(rv["devuelve_B"].sum()),"B de",len(rv))
print("  por ciclo:"); print(rv.groupby("ciclo")[["devuelve_A","devuelve_B"]].sum())
print()
print("=== B) ¿el coordinador realmente aplica su probabilidad? ===")
aj=pd.DataFrame(jl(D05/"AJUSTES_COORDINADOR.jsonl"))
aj["efec"]=aj["cambios"].map(lambda cs: any(c.get("correccion_efectiva") for c in cs) if cs else False)
print("tasa efectiva global:", round(aj["efec"].mean(),4), " (declarada 0.88)")
print("  por ciclo:"); print(aj.groupby("ciclo")["efec"].mean().round(4))
print()
print("=== C) E01 sin novedad: ¿por que escala? ===")
o=pd.read_parquet(Path("..")/"02_ESCENARIOS_SINTETICOS"/"Y_ORACULO_SINTETICO_R04.parquet").set_index("expediente_id")
e01=rf[rf["escenario"]=="E01_SIN_NOVEDAD"]
print(" E01 n=",len(e01)," escalan=",int(e01["escalamiento"].sum()))
esc_ids=e01[e01["escalamiento"]]["expediente_id"].tolist()
pa=[ia.loc[e,"p_requiere_devolucion"] for e in esc_ids]; pb=[ib.loc[e,"p_requiere_devolucion"] for e in esc_ids]
print("  de los que escalan -> dev_A:",sum(1 for x in pa if x>=0.45)," dev_B:",sum(1 for x in pb if x>=0.55))
print("  p_dev_A distintos:",sorted(set(pa))," p_dev_B distintos:",sorted(set(pb))[:6])
print("  corregible de esos:", pd.Series([o.loc[e,"corregible"] for e in esc_ids]).value_counts().to_dict())
print("  novedad_residual de esos:", pd.Series([bool(o.loc[e,"novedad_residual"]) for e in esc_ids]).value_counts().to_dict())
