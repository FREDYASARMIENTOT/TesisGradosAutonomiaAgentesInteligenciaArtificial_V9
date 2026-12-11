"""Verifica las cifras del Anexo 2025-2 contra el Excel fuente real.

El anexo reporta cifras descriptivas del consolidado v5. Verificarlas contra el
archivo es mas fuerte que citar el informe: si discrepan, la fuente primaria
manda.
"""
from __future__ import annotations

import os
import sys

RAIZ = r"D:\Proyectos\TesisGradosAutonomiaAgentesInteligenciaArtificial_V9"
RUTA = os.path.join(
    RAIZ, "10_RefeConten", "CONSOLIDADO OFERTA 2025-2_v5_30.05.2025.xlsx"
)

import openpyxl

print(f"Archivo: {RUTA}")
print(f"Existe : {os.path.exists(RUTA)}")
wb = openpyxl.load_workbook(RUTA, read_only=True, data_only=True)
print(f"Hojas  : {wb.sheetnames}")

ws = wb[wb.sheetnames[0]]
print(f"\nHoja '{ws.title}': {ws.max_row} filas x {ws.max_column} columnas")

# Encabezado en dos filas combinadas, segun el anexo.
filas = list(ws.iter_rows(min_row=1, max_row=4, values_only=True))
for i, f in enumerate(filas, 1):
    no_vacias = [str(x)[:18] for x in f if x is not None]
    print(f"  fila {i}: {len(no_vacias)} celdas -> {no_vacias[:14]}")

# Conteo de filas con datos reales
todas = list(ws.iter_rows(min_row=3, values_only=True))
con_datos = [f for f in todas if any(c is not None and str(c).strip() for c in f)]
print(f"\nFilas con algun dato (desde fila 3): {len(con_datos)}")

# Columnas totalmente vacias
ncols = ws.max_column
vacias = 0
for j in range(ncols):
    if all(
        (f[j] is None or not str(f[j]).strip()) for f in con_datos
    ):
        vacias += 1
print(f"Columnas totales: {ncols} · totalmente vacias: {vacias}")

if len(wb.sheetnames) > 1:
    ws2 = wb[wb.sheetnames[1]]
    print(f"\nHoja '{ws2.title}': {ws2.max_row} filas x {ws2.max_column} columnas")
    for f in list(ws2.iter_rows(min_row=1, max_row=6, values_only=True)):
        print("   ", [str(x)[:16] if x is not None else "" for x in f][:10])

wb.close()

print()
print("=== CIFRAS REPORTADAS POR EL ANEXO (para contraste) ===")
for k, v in {
    "Filas con codigo": 351,
    "Combinaciones (codigo, grupo, actividad)": 216,
    "Grupos con 2 a 10 bloques": 38,
    "Suma TOTAL HORAS por fila": 888,
    "Horas semanales deduplicadas": 573,
    "Cupos sumados por fila": 6266,
    "Cupos por grupo-actividad": 3871,
    "Cruces docente ingenuos": 154,
    "Cruces tras deduplicar": 5,
    "Columnas de 118 vacias (AF-DN)": 87,
    "HC / PL / AG / POSDOC": "205 / 102 / 13 / 1",
    "Filas ofertadas por Ciencias Naturales": 326,
    "Filas SERVICIOS con SOLICITADO": 22,
}.items():
    print(f"  {k:42s} {v}")
