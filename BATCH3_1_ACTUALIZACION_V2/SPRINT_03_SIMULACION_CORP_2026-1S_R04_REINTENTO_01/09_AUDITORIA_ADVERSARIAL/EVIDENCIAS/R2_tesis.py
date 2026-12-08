import json
from pathlib import Path
c=json.loads((Path("06_ESTADISTICA")/"corp"/"CORP_RT01.json").read_text(encoding="utf-8"))
e1=c["evento_1_requiere_devolucion"]["por_rol"]["FLUJO_COMBINADO"]["TEST"]["auc"]
print("AUC E1 TEST flujo IC95 REAL:", e1["auc"], e1["ic95_agrupado"])
print("RESULTADOS.md linea 100 cita: [0,9183; 0,9564]  (RESUMEN dice [0.908482, 0.947516])")
print()
print("=== E01 de los que escalan, cuantos SIN DOCENTE (Tesis dice 348) ===")
import pandas as pd
rf=pd.read_json(Path("05_EJECUCIONES")/"RESULTADOS_FINALES.jsonl", lines=True)
u=pd.read_parquet(Path("01_FUENTE_SEUDONIMIZADA")/"UNIDADES_2026_1S.parquet")[["UNIDAD_TOKEN","n_docentes"]]
m=rf.merge(u,left_on="unidad_id",right_on="UNIDAD_TOKEN",how="left")
e01=m[(m["escenario"]=="E01_SIN_NOVEDAD")&(m["escalamiento"])]
print(" E01 escalan:",len(e01)," sin docente:",int((e01["n_docentes"].fillna(0)==0).sum())," con docente:",int((e01["n_docentes"].fillna(0)>0).sum()))
print(" E01 escalan SIN docente Y SIN horario:", int(((e01["n_docentes"].fillna(0)==0)&(e01["n_dias_distintos"]==0)).sum()) if "n_dias_distintos" in e01 else "n/a")
