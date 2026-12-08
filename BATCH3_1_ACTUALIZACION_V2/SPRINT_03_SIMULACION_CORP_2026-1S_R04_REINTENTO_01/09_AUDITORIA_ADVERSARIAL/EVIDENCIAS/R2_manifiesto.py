import json, hashlib
from pathlib import Path
RT=Path(".").resolve()
m=json.loads((RT/"08_REGISTROS"/"MANIFIESTOS"/"MANIFIESTO_INTEGRIDAD_RT01.json").read_text(encoding="utf-8"))
print("claves manifiesto:", list(m.keys()))
arch=m.get("archivos") or m.get("ficheros") or {}
print("n archivos:", len(arch) if hasattr(arch,"__len__") else "?")
if isinstance(arch,list):
    print("ejemplo:", json.dumps(arch[0],ensure_ascii=False)[:300])
    mal=0; falt=0
    for a in arch:
        p=RT/a["ruta"] if "ruta" in a else None
        if p is None: continue
        if not p.exists(): falt+=1; continue
        h=hashlib.sha256(p.read_bytes()).hexdigest()
        if h!=a.get("sha256"): mal+=1; print("  MISMATCH:",a.get("ruta"), h[:12], a.get("sha256","")[:12])
    print("faltantes:",falt," mismatches:",mal)
