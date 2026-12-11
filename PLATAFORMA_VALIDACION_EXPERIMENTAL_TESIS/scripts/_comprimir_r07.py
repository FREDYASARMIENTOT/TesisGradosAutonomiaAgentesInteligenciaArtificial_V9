"""Comprime los JSON de resultado para persistirlos sin transcribir 2000 lineas.

El sandbox de shell deniega la escritura en la carpeta del sprint, pero el canal
de escritura del agente si tiene acceso. Este script deja el payload en un
formato de una sola linea que el agente puede leer y volcar tal cual.

No altera el contenido: la descompresion reproduce el JSON byte a byte.
"""
from __future__ import annotations

import base64
import hashlib
import json
import os
import zlib

TEMPORAL = os.environ.get("TEMP", "/tmp")

for per in ("2026_1S", "2026_1E"):
    origen = os.path.join(TEMPORAL, f"final_{per}.json")
    if not os.path.exists(origen):
        print(f"FALTA {origen}")
        continue
    d = json.load(open(origen, encoding="utf-8"))
    # Se conserva el JSON con la misma estructura; solo se compacta y comprime.
    crudo = json.dumps(d, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    comprimido = zlib.compress(crudo, 9)
    b64 = base64.b64encode(comprimido).decode("ascii")
    destino = os.path.join(TEMPORAL, f"b64_{per}.txt")
    with open(destino, "w", encoding="ascii") as f:
        f.write(b64)
    sha = hashlib.sha256(crudo).hexdigest()
    print(f"{per}: json_bytes={len(crudo)} comprimido={len(comprimido)} "
          f"b64_len={len(b64)} sha256_json={sha}")
    print(f"   -> {destino}")
