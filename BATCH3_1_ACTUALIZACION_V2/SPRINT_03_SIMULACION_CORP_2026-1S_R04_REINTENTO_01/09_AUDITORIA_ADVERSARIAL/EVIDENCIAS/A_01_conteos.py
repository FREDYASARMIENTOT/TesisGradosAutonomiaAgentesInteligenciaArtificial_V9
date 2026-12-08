# -*- coding: utf-8 -*-
"""
A_01_conteos.py — Auditoría adversarial R04 RT01.

Verifica los conteos declarados por el constructor y las cifras de ciclo
institucional, recalculándolas desde los JSONL crudos.

NO modifica nada fuera de 09_AUDITORIA_ADVERSARIAL/.
"""
from __future__ import annotations

import json
import sys
from collections import Counter
from pathlib import Path

RT = Path(__file__).resolve().parents[2]
D02 = RT / "02_ESCENARIOS_SINTETICOS"
D05 = RT / "05_EJECUCIONES"
D06 = RT / "06_ESTADISTICA"

salida: dict = {}


def leer_jsonl(p: Path) -> list[dict]:
    out = []
    with open(p, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                out.append(json.loads(line))
    return out


# ---------------------------------------------------------------- conteos crudos
conteos = {}
for nombre in ["OFERTAS_VERSIONADAS", "EVALUACIONES_A", "EVALUACIONES_B",
               "DEVOLUCIONES", "AJUSTES_COORDINADOR", "REVALIDACIONES",
               "ENMIENDAS_POST_CIERRE", "RESULTADOS_FINALES"]:
    regs = leer_jsonl(D05 / f"{nombre}.jsonl")
    conteos[nombre] = len(regs)
    salida[f"n_{nombre}"] = len(regs)

res = leer_jsonl(D05 / "RESULTADOS_FINALES.jsonl")
vers = leer_jsonl(D05 / "OFERTAS_VERSIONADAS.jsonl")
devs = leer_jsonl(D05 / "DEVOLUCIONES.jsonl")
ajus = leer_jsonl(D05 / "AJUSTES_COORDINADOR.jsonl")
reva = leer_jsonl(D05 / "REVALIDACIONES.jsonl")
enmi = leer_jsonl(D05 / "ENMIENDAS_POST_CIERRE.jsonl")

salida["expedientes_unicos_resultados"] = len({r["expediente_id"] for r in res})
salida["unidades_unicas_resultados"] = len({r["unidad_id"] for r in res})
salida["versiones_unicas"] = len({v["version_oferta_id"] for v in vers})
salida["versiones_totales_filas"] = len(vers)

# --- Cifras declaradas por el constructor (para contraste) ------------------
DECLARADO = {
    "expedientes": 4274,
    "versiones": 15859,
    "devoluciones": 5025,
    "ajustes": 5025,
    "revalidaciones": 5025,
    "enmiendas": 341,
    "escalamientos": 679,
}
REAL = {
    "expedientes": salida["expedientes_unicos_resultados"],
    "versiones": len(vers),
    "devoluciones": len(devs),
    "ajustes": len(ajus),
    "revalidaciones": len(reva),
    "enmiendas": len(enmi),
    "escalamientos": sum(1 for r in res if r["escalamiento"]),
}
salida["contraste_declarado_vs_real"] = {
    k: {"declarado": DECLARADO[k], "real": REAL[k],
        "coincide": DECLARADO[k] == REAL[k],
        "delta": REAL[k] - DECLARADO[k]}
    for k in DECLARADO
}

# --- Estados finales --------------------------------------------------------
salida["estados_finales"] = dict(Counter(r["estado_final"] for r in res))
salida["n_ciclos_distribucion"] = {str(k): v for k, v in
                                   sorted(Counter(r["n_ciclos"] for r in res).items())}

# --- Aprobados a la primera vs corregidos tras devolución -------------------
n_ciclos_cero = sum(1 for r in res if r["n_ciclos"] == 0)
n_ciclos_pos = sum(1 for r in res if r["n_ciclos"] > 0)
tot = len(res)
salida["aprobados_a_la_primera"] = {
    "n": n_ciclos_cero, "pct": round(100 * n_ciclos_cero / tot, 4)}
salida["corregidos_tras_devolucion"] = {
    "n": n_ciclos_pos, "pct": round(100 * n_ciclos_pos / tot, 4)}

# --- Novedades residuales ---------------------------------------------------
n_residual = sum(1 for r in res if r.get("novedades_residuales"))
salida["con_novedades_residuales"] = {
    "n": n_residual, "pct": round(100 * n_residual / tot, 4)}

# --- Trazabilidad de versiones: toda versión tiene origen declarado ---------
sin_origen = [v["version_oferta_id"] for v in vers
              if not v.get("version_origen")]
salida["versiones_sin_origen"] = len(sin_origen)
salida["versiones_sin_origen_ejemplos"] = sin_origen[:5]

# La versión inicial declara origen explicito?
origenes = Counter(str(v.get("version_origen")) for v in vers)
salida["origenes_mas_frecuentes"] = dict(origenes.most_common(8))

# --- Ajustes: crean versión nueva o sobrescriben ----------------------------
sobrescritos = []
for a in ajus:
    if a["version_origen"] == a["version_derivada"]:
        sobrescritos.append(a["expediente_id"])
salida["ajustes_que_sobrescriben"] = len(sobrescritos)

# Cadena V0 -> V1_AJ -> V2_AJ
cadenas_ok = 0
cadenas_mal = []
por_exp: dict[str, list] = {}
for a in ajus:
    por_exp.setdefault(a["expediente_id"], []).append(a)
for exp, lst in por_exp.items():
    lst.sort(key=lambda x: x["ciclo"])
    ok = True
    for i, a in enumerate(lst):
        esperado = f"{exp}_V{i}_AJ" if i > 0 else None
        if esperado is not None and a["version_origen"] != esperado:
            ok = False
    if ok:
        cadenas_ok += 1
    else:
        cadenas_mal.append(exp)
salida["cadenas_version_ok"] = cadenas_ok
salida["cadenas_version_mal"] = len(cadenas_mal)
salida["cadenas_version_mal_ejemplos"] = cadenas_mal[:5]

# --- Ceguera A/B: hashes de dictamen inicial distintos ----------------------
ea = leer_jsonl(D05 / "EVALUACIONES_A.jsonl")
eb = leer_jsonl(D05 / "EVALUACIONES_B.jsonl")
ea0 = {e["expediente_id"]: e for e in ea if e["fase"] == "INICIAL"}
eb0 = {e["expediente_id"]: e for e in eb if e["fase"] == "INICIAL"}
comunes = set(ea0) & set(eb0)
iguales = [e for e in comunes if ea0[e]["hash_dictamen"] == eb0[e]["hash_dictamen"]]
salida["dictamenes_iniciales_comparables"] = len(comunes)
salida["hashes_dictamen_A_igual_B"] = len(iguales)

# Campos de B presentes en un dictamen A
campos_B = {"bloq_B", "score_B", "p_dev_B", "p_raw_B"}
campos_A_esperados = {"evaluador", "score", "dimensiones", "p_requiere_devolucion",
                      "p_raw", "novedades", "novedades_campos", "bloqueante_falla",
                      "evidencias_consultadas"}
extra_A = set()
for e in ea[:2000]:
    extra_A |= (set(e) - campos_A_esperados -
                {"expediente_id", "unidad_id", "version_oferta_id", "escenario",
                 "fase", "hash_dictamen", "ts_simulado"})
salida["campos_extra_en_dictamen_A"] = sorted(extra_A)
salida["fuga_campos_B_en_A"] = sorted(extra_A & campos_B)

# El dictamen expone la referencia del oráculo?
tokens_oraculo = ["oraculo", "oráculo", "y_dev", "y_lista", "requiere_devolucion_verdad",
                  "novedad_residual", "corregible", "verdad"]
fuga_orac = Counter()
for e in ea[:3000]:
    s = json.dumps(e, ensure_ascii=False).lower()
    for t in tokens_oraculo:
        if t in s:
            fuga_orac[t] += 1
salida["tokens_oraculo_en_dictamenes_A"] = dict(fuga_orac)

# --- Ceguera: A no ve la decisión de B -------------------------------------
salida["A_expone_decision_B"] = any(
    "devuelve_B" in json.dumps(e, ensure_ascii=False) for e in ea[:3000])
salida["B_expone_decision_A"] = any(
    "devuelve_A" in json.dumps(e, ensure_ascii=False) for e in eb[:3000])

print(json.dumps(salida, ensure_ascii=False, indent=2, default=str))
Path(__file__).with_name("A_01_conteos.salida.json").write_text(
    json.dumps(salida, ensure_ascii=False, indent=2, default=str), encoding="utf-8")
