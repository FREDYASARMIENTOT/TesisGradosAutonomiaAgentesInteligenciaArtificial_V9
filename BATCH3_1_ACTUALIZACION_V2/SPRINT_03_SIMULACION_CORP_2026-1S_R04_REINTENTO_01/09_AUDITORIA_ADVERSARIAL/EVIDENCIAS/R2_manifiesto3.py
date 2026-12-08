import json,hashlib
from pathlib import Path
m=json.loads((Path("08_REGISTROS")/"MANIFIESTOS"/"MANIFIESTO_INTEGRIDAD_RT01.json").read_text(encoding="utf-8"))
for r in ["06_ESTADISTICA/probabilidades/INFORME_PROBABILIDADES_RT01.json","06_ESTADISTICA/corp/DIAGNOSTICO_EVENTO2_RT01.json"]:
    p=Path(r); h=hashlib.sha256(p.read_bytes()).hexdigest()
    print(r); print("  sellado :",m["archivos"][r]["sha256"]); print("  actual  :",h," IGUAL" if h==m["archivos"][r]["sha256"] else " DISTINTO")
print()
print("--- INFORME actual ---")
print(Path("06_ESTADISTICA/probabilidades/INFORME_PROBABILIDADES_RT01.json").read_text(encoding="utf-8"))
