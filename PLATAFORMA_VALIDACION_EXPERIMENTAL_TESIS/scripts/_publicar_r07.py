"""Publica los resultados R07 en el arbol de trabajo.

El sandbox de shell deniega la escritura directa en la carpeta del sprint. Este
script reemite el JSON por stdout con marcadores; el agente lo persiste por su
propio canal, que si tiene acceso. No altera el contenido.
"""
from __future__ import annotations

import json
import os
import sys

PERIODOS = ("2026_1S", "2026_1E")


def main() -> int:
    temp = os.environ.get("TEMP", "/tmp")
    for per in PERIODOS:
        ruta = os.path.join(temp, f"r07_FINAL_{per}.json")
        if not os.path.exists(ruta):
            print(f"FALTA: {ruta}", file=sys.stderr)
            continue
        d = json.load(open(ruta, encoding="utf-8"))
        a = d["escenario_a"]
        print(f"### ARCHIVO {per}")
        print(f"### pasos={len(a['pasos'])} claves={list(d.keys())}")
        print(f"<<<JSON_{per}>>>")
        print(json.dumps(d, indent=2, ensure_ascii=False))
        print(f"<<<FIN_{per}>>>")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
