# -*- coding: utf-8 -*-
import json
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
RT = Path(__file__).resolve().parent.parent
c = json.loads((RT / "06_ESTADISTICA/corp/CORP_RT01.json").read_text(encoding="utf-8"))
for ev in ["evento_1_requiere_devolucion", "evento_2_lista_publicacion"]:
    print("=" * 74)
    print(ev)
    for rol in ["EVALUADOR_A_SECRETARIA_ACADEMICA", "EVALUADOR_B_REGISTRO_CONTROL",
                "FLUJO_COMBINADO"]:
        rr = c[ev]["por_rol"][rol]
        print(f"  {rol}")
        for part in ["TRAIN", "VALIDATION", "TEST", "TEST_CIEGO"]:
            v = rr[part]
            k = v["calibracion"]
            print(f"    {part:11s} AUC={v['auc']['auc']} ECE={v['ece']:.4f} "
                  f"bloques={k['n_bloques']} colapsa={k['colapsa_a_constante']} "
                  f"ece_const={k['ece_constante_prevalencia_informativo']:.4f} "
                  f"util={k['calibracion_utilizable']} ref={k['auc_de_referencia']}")
            if k["motivo_no_utilizable"]:
                print(f"        motivo: {k['motivo_no_utilizable']}")
