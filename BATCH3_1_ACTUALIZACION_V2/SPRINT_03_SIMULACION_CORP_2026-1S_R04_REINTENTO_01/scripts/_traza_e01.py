# -*- coding: utf-8 -*-
"""Traza por que B devuelve un expediente E01 aparentemente limpio."""
import sys
from pathlib import Path

import pandas as pd

sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, str(Path(__file__).resolve().parent))
from actores_rt01 import evaluar_A, evaluar_B, evidencias_de  # noqa: E402

RT = Path(__file__).resolve().parent.parent
u = pd.read_parquet(RT / "01_FUENTE_SEUDONIMIZADA/UNIDADES_2026_1S.parquet")
o = pd.read_parquet(RT / "02_ESCENARIOS_SINTETICOS/Y_ORACULO_SINTETICO_R04.parquet")
rf = pd.read_json(RT / "05_EJECUCIONES/RESULTADOS_FINALES.jsonl", lines=True)

e01 = rf[(rf["escenario"] == "E01_SIN_NOVEDAD") & rf["escalamiento"]]
print(f"E01 que escalan: {len(e01)}")
muestra = e01.head(3)
um = u.set_index("UNIDAD_TOKEN").to_dict(orient="index")

for _, r in muestra.iterrows():
    uid = r["unidad_id"]
    base = um.get(uid, {})
    ev = evidencias_de(base)
    da, db = evaluar_A(ev, "ambas"), evaluar_B(ev, "ambas")
    print("=" * 72)
    print(f"unidad {uid[:24]}  ciclos={r['n_ciclos']}")
    print("  evidencia clave:")
    for k in ["creditos_presente", "horario_presente", "capacidad_presente",
              "docente_presente", "salon_presente", "activo", "n_inactivos",
              "hora_max", "capacidad_valor", "inscritos_valor"]:
        print(f"    {k:20s} = {ev.get(k)}")
    print(f"  A: score={da['score']:.4f} p_dev={da['p_requiere_devolucion']:.4f} "
          f"novedades={da['novedades_campos']}")
    print(f"  B: score={db['score']:.4f} p_dev={db['p_requiere_devolucion']:.4f} "
          f"novedades={db['novedades_campos']}")
    print(f"  B dimensiones: {db['dimensiones']}")
    print(f"  B bloqueante_falla={db['bloqueante_falla']}")
