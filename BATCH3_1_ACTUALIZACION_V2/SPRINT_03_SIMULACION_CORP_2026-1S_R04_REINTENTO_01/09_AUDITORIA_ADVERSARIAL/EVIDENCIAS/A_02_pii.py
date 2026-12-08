# -*- coding: utf-8 -*-
"""
A_02_pii.py — Extracción INDEPENDIENTE de PII desde la fuente y barrido del árbol.

El auditor extrae por su cuenta nombres y documentos reales del Excel oficial y
barre TODO el árbol (incluidos scripts, .pyc y binarios) buscando coincidencias.
Informa SOLO conteos y rutas, NUNCA los valores.

Diferencia clave frente a P01 del constructor: P01 excluye `scripts/`, `tests/`
y no inspecciona binarios; este barrido NO excluye nada y además comprueba el
árbol por bytes para cubrir .parquet y .pyc.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

RT = Path(__file__).resolve().parents[2]
FUENTE = Path(r"D:\Proyectos\TesisGradosAutonomiaAgentesInteligenciaArtificial_V8"
              r"\10_RefeConten\data 25-26\data 26\Oferta academica por 2026-1S.xlsx")

salida: dict = {}
salida["fuente"] = str(FUENTE)
salida["fuente_existe"] = FUENTE.exists()

# ---- 1. Extraer PII real de la fuente --------------------------------------
import openpyxl
wb = openpyxl.load_workbook(FUENTE, read_only=True, data_only=True)
ws = wb[wb.sheetnames[0]]
salida["hoja"] = ws.title

nombres, docs = set(), set()
for row in ws.iter_rows(min_row=3, values_only=True):
    if len(row) > 22:
        if row[22] and str(row[22]).strip():
            nombres.add(str(row[22]).strip())
        if row[21] and str(row[21]).strip():
            docs.add(str(row[21]).strip())
wb.close()

salida["n_nombres_reales"] = len(nombres)
salida["n_documentos_reales"] = len(docs)
salida["nombres_multipalabra"] = sum(1 for n in nombres if " " in n)
salida["docs_numericos"] = sum(1 for d in docs if d.replace(".", "").replace("-", "").isdigit())

# Tokens que se buscaran (nunca se imprimen)
candidatos = {n for n in nombres if len(n) >= 6} | {d for d in docs if len(d) >= 6}
salida["n_candidatos_barridos"] = len(candidatos)

# ---- 2. Barrido EXHAUSTIVO del arbol, sin exclusiones ----------------------
extensiones_texto = {".json", ".md", ".csv", ".txt", ".jsonl", ".yaml", ".yml",
                     ".py", ".log", ".tsv", ".xml", ".html"}
fugas_texto = []
fugas_binario = []
n_archivos = 0
n_binarios = 0

for p in sorted(RT.rglob("*")):
    if not p.is_file():
        continue
    n_archivos += 1
    rel = str(p.relative_to(RT))
    try:
        if p.suffix.lower() in extensiones_texto:
            t = p.read_text(encoding="utf-8", errors="ignore")
            hits = [c for c in candidatos if c in t]
            if hits:
                fugas_texto.append({"archivo": rel, "n_coincidencias": len(hits)})
        else:
            n_binarios += 1
            raw = p.read_bytes()
            hits = 0
            for c in candidatos:
                if c.encode("utf-8") in raw or c.encode("utf-16-le") in raw:
                    hits += 1
            if hits:
                fugas_binario.append({"archivo": rel, "n_coincidencias": hits})
    except Exception as e:
        fugas_texto.append({"archivo": rel, "error": type(e).__name__})

salida["n_archivos_barridos"] = n_archivos
salida["n_binarios_barridos"] = n_binarios
salida["fugas_texto"] = fugas_texto
salida["fugas_binario"] = fugas_binario
salida["total_fugas_texto"] = len(fugas_texto)
salida["total_fugas_binario"] = len(fugas_binario)

# ---- 3. Barrido especifico de la boveda y de rutas fuera del arbol --------
BOVEDA = Path(r"D:\Proyectos\TesisGradosAutonomiaAgentesInteligenciaArtificial_V9"
              r"\_BOVEDA_R04_REINTENTO01")
fuera = []
if BOVEDA.exists():
    for p in sorted(BOVEDA.rglob("*")):
        if not p.is_file():
            continue
        raw = p.read_bytes()
        hits = sum(1 for c in candidatos
                   if c.encode("utf-8") in raw or c.encode("utf-16-le") in raw)
        fuera.append({"archivo": str(p.name), "n_coincidencias": hits,
                      "cifrado_probable": bool(hits)})
salida["barrido_boveda"] = fuera
salida["boveda_sin_pii_en_claro"] = all(f["n_coincidencias"] == 0 for f in fuera)

# ---- 4. La tabla de correspondencia esta cifrada? ------------------------
enc = BOVEDA / "TABLA_CORRESPONDENCIA_RT01.json.enc"
if enc.exists():
    raw = enc.read_bytes()
    salida["tabla_correspondencia"] = {
        "bytes": len(raw),
        "tiene_cabecera_json_plana": raw[:1] in (b"{", b"["),
        "n_candidatos_en_claro_en_el_archivo": sum(
            1 for c in candidatos
            if c.encode("utf-8") in raw or c.encode("utf-16-le") in raw),
    }

print(json.dumps(salida, ensure_ascii=False, indent=2, default=str))
Path(__file__).with_name("A_02_pii.salida.json").write_text(
    json.dumps(salida, ensure_ascii=False, indent=2, default=str), encoding="utf-8")
