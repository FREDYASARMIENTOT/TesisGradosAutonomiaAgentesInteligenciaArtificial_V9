import json, hashlib
from pathlib import Path
RT=Path(".").resolve()
m=json.loads((RT/"08_REGISTROS"/"MANIFIESTOS"/"MANIFIESTO_INTEGRIDAD_RT01.json").read_text(encoding="utf-8"))
arch=m["archivos"]
print("tipo:",type(arch))
if isinstance(arch,dict):
    items=list(arch.items())
    print("ejemplo:",items[0])
    mal=[];falt=[]
    for r,h in items:
        p=RT/r
        if not p.exists(): falt.append(r); continue
        hh=hashlib.sha256(p.read_bytes()).hexdigest()
        hv = h if isinstance(h,str) else h.get("sha256")
        if hh!=hv: mal.append((r,hh[:12],str(hv)[:12]))
    print("n:",len(items),"faltantes:",len(falt),"mismatches:",len(mal))
    for x in mal[:10]: print("  MISMATCH",x)
    for x in falt[:10]: print("  FALTA",x)
