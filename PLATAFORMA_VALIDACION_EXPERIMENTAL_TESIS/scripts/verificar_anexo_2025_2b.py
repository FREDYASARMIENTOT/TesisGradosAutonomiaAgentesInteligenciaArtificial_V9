"""Verifica el resto de cifras del consolidado 2025-2 v5."""
from __future__ import annotations

import os
from collections import Counter, defaultdict

import openpyxl

RAIZ = r"D:\Proyectos\TesisGradosAutonomiaAgentesInteligenciaArtificial_V9"
RUTA = os.path.join(RAIZ, "10_RefeConten", "CONSOLIDADO OFERTA 2025-2_v5_30.05.2025.xlsx")

wb = openpyxl.load_workbook(RUTA, read_only=True, data_only=True)
ws = wb["2025-2"]
filas = [f for f in ws.iter_rows(min_row=3, values_only=True)
         if any(c is not None and str(c).strip() for c in f)]
wb.close()
print(f"Filas de datos: {len(filas)}")

# Indices segun el encabezado observado (0-based)
# 0 ESCUELA/FACULTAD(1) 1 ESCUELA/FACULTAD(2) 2 UNIDAD/PROGRAMA 3 PROGRAMA/AREA
# 4 C.COSTO 5 SEMESTRE 6 ESTADO 7 CODIGO 8 ASIGNATURA 9 GRUPO
# 10 MODALIDAD 11 TIPO DE ACTIVIDAD 12 SEDE 13 # CUPOS
IDX_CODIGO, IDX_GRUPO, IDX_ACTIVIDAD = 7, 9, 11
IDX_CUPOS, IDX_ESTADO = 13, 6
IDX_FACULTAD = 0
IDX_UNIDAD = 2

# --- Combinaciones (codigo, grupo, actividad) ---
combos = {(f[IDX_CODIGO], f[IDX_GRUPO], f[IDX_ACTIVIDAD]) for f in filas}
print(f"\nCombinaciones (codigo, grupo, actividad): {len(combos)}  [anexo: 216]")

# --- Grupos repetidos en varios bloques ---
por_combo = Counter((f[IDX_CODIGO], f[IDX_GRUPO], f[IDX_ACTIVIDAD]) for f in filas)
repetidos = {k: v for k, v in por_combo.items() if v > 1}
print(f"Grupos con mas de un bloque: {len(repetidos)}  [anexo: 38]")
if repetidos:
    print(f"  max bloques por grupo: {max(repetidos.values())}  [anexo: 10]")
    dist = Counter(repetidos.values())
    print(f"  distribucion de bloques: {dict(sorted(dist.items()))}")

# --- Cupos ---
def num(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return None

cupos_fila = sum(num(f[IDX_CUPOS]) or 0 for f in filas)
cupos_combo = sum(
    (num(next(f[IDX_CUPOS] for f in filas
              if (f[IDX_CODIGO], f[IDX_GRUPO], f[IDX_ACTIVIDAD]) == k)) or 0)
    for k in combos
)
print(f"\nCupos sumados por fila:            {cupos_fila:.0f}  [anexo: 6266]")
print(f"Cupos sumados una vez por combo:   {cupos_combo:.0f}  [anexo: 3871]")

# --- Facultad que oferta ---
fac = Counter(str(f[IDX_FACULTAD])[:22] for f in filas)
print(f"\nFacultad que oferta (top): {fac.most_common(3)}  [anexo: Ciencias Naturales 326]")

# --- Estados ---
est = Counter(str(f[IDX_ESTADO]).strip() for f in filas)
print(f"\nESTADO (top): {est.most_common(8)}")

# --- Unidad SERVICIOS y SOLICITADO ---
serv = [f for f in filas if str(f[IDX_UNIDAD]).strip().upper().startswith("SERVICIO")]
solic = [f for f in filas if "SOLICITADO" in " ".join(
    str(x).upper() for x in f if x is not None)]
print(f"\nFilas de unidad SERVICIOS: {len(serv)}")
print(f"Filas con SOLICITADO: {len(solic)}  [anexo: 22 en SERVICIOS]")

# --- Columnas vacias ---
ncols = 118
vacias = sum(
    1 for j in range(min(ncols, max(len(f) for f in filas)))
    if all(f[j] is None or not str(f[j]).strip() for f in filas)
)
print(f"\nColumnas totalmente vacias: {vacias}  [anexo: 87 de 118]")
