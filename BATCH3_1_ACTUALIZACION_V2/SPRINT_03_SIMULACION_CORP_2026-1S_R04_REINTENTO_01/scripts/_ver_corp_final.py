# -*- coding: utf-8 -*-
import json
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
RT = Path(__file__).resolve().parent.parent
c = json.loads((RT / "06_ESTADISTICA/corp/CORP_RT01.json").read_text(encoding="utf-8"))
for nom, key in [("EVENTO 1", "evento_1_requiere_devolucion"),
                 ("EVENTO 2", "evento_2_lista_publicacion")]:
    print("=" * 78)
    print(nom)
    for rol, d in c[key]["por_rol"].items():
        print(f"  {rol}")
        for part in ["TRAIN", "VALIDATION", "TEST", "TEST_CIEGO"]:
            t = d.get(part)
            if not t:
                continue
            a = t["auc"]
            cal = t["calibracion"]
            print(f"    {part:11s} n={t['n']:5d} pos={t['n_positivos']:4d} "
                  f"AUC={a['auc']} IC={a['ic95_agrupado']} Brier={t['brier']} "
                  f"LogLoss={t['logloss']} ECE={t['ece']} (sin {t['ece_sin_calibrar']}) "
                  f"util={cal['calibracion_utilizable']}")
