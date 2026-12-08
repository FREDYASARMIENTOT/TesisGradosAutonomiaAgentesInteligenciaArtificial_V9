import json, sys, numpy as np, pandas as pd
from pathlib import Path
sys.path.insert(0,".")
from estadistica_rt01 import auc, contraste_permutacion, pav_ajustar, pav_aplicar, evaluar_calibracion
D06=Path("..")/"06_ESTADISTICA"
df=pd.read_parquet(D06/"probabilidades"/"PROBABILIDADES_RT01.parquet")
m_te=(df["particion"]=="TEST").values; m_tr=(df["particion"]=="TRAIN").values
bl=pav_ajustar(df.loc[m_tr,"p_dev_FLUJO"].values, df.loc[m_tr,"y_dev"].astype(int).values)
pv=df.loc[m_te,"p_dev_FLUJO"].values; yv=df.loc[m_te,"y_dev"].astype(int).values
pc=pav_aplicar(pv,bl)
cal=evaluar_calibracion(yv,pv,pc,bl)
print("cal utilizable:",cal["calibracion_utilizable"]," ref:",cal["auc_de_referencia"])
c_ref=contraste_permutacion(yv, pc if cal["calibracion_utilizable"] else pv)
print("valor_p sobre senal de referencia:",c_ref["valor_p_empirico"]," rechaza:",c_ref["rechaza_H0"])
c_crudo=contraste_permutacion(yv, pv)
print("valor_p sobre senal CRUDA:",c_crudo["valor_p_empirico"]," rechaza:",c_crudo["rechaza_H0"])
pub=json.loads((D06/"bootstrap"/"CONTRASTE_H0_RT01.json").read_text(encoding="utf-8"))
print("publicado:",pub["contraste"]["valor_p_empirico"], " senal_usada:", pub["contraste"].get("senal_usada"))
vec=pub["contraste"]["vector_nulo_crudo"]
print("n vector nulo:",len(vec)," coincide con recalculado:", np.allclose(sorted(vec),sorted(c_ref["vector_nulo_crudo"])))
