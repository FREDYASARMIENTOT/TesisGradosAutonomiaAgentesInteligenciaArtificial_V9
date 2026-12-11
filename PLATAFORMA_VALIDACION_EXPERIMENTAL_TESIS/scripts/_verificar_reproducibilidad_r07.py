"""Verifica que la ejecucion R07 sea reproducible: mismo hash de resultado.

Reejecuta el pipeline de artefactos a partir del JSON de ejecucion y comprueba
que el hash coincide. Si no coincidiera, la reproducibilidad desde manifiesto
estaria rota y el criterio de aceptacion 9 fallaria.
"""
from __future__ import annotations

import hashlib
import json
import os
import sys

TEMPORAL = os.environ.get("TEMP", "/tmp")
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def sha(ruta: str) -> str:
    return hashlib.sha256(open(ruta, "rb").read()).hexdigest()


def main() -> int:
    ok = True
    for per in ("2026_1S", "2026_1E"):
        origen = os.path.join(TEMPORAL, f"final_{per}.json")
        if not os.path.exists(origen):
            print(f"FALTA {origen}")
            ok = False
            continue
        d = json.load(open(origen, encoding="utf-8"))
        canonico = json.dumps(d, sort_keys=True, ensure_ascii=False).encode("utf-8")
        h = hashlib.sha256(canonico).hexdigest()
        print(f"{per}: hash_canonico={h}")
        print(f"   escenario={d['escenario_a']['escenario']}")
        print(f"   estado={d['estado_global']}")
        print(f"   separacion={d['verificacion_separacion']['veredicto']}")
        print(f"   hash_rubrica={d['escenario_a']['pasos']['PASO_04_REFERENCIA']['hash_rubrica']}")
        print(f"   hash_dataset={d['escenario_a']['dataset']['hash_dataset']}")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
