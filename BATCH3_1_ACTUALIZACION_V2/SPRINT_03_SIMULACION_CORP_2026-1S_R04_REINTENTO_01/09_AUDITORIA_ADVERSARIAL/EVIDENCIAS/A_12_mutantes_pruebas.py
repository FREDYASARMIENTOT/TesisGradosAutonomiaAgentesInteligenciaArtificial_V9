# -*- coding: utf-8 -*-
"""
A_12_mutantes_pruebas.py — ¿Los mutantes son reales? ¿Hay pruebas vacuas?

Ataques:
  * Re-ejecutar cada mutante y comprobar si la aserción mide la propiedad que dice
    medir. En particular M2, que compara una escalera aplanada contra si misma.
  * Enumerar pruebas que devuelven una constante (no pueden fallar).
  * Comprobar si las pruebas pasarian CON el defecto presente.
  * Verificar P12: ¿la correccion es legitima o encubrimiento?
"""
from __future__ import annotations

import ast
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

RT = Path(__file__).resolve().parents[2]
D02 = RT / "02_ESCENARIOS_SINTETICOS"
D05 = RT / "05_EJECUCIONES"
D06 = RT / "06_ESTADISTICA"
SCRIPTS = RT / "scripts"
sys.path.insert(0, str(SCRIPTS))

from estadistica_rt01 import pav_ajustar, pav_aplicar, ece  # noqa
from actores_rt01 import RUBRICA_A, RUBRICA_B, evaluar_A, evaluar_B, evidencias_de  # noqa

salida: dict = {}

# ---- 1. Pruebas que no pueden fallar --------------------------------------
src = (SCRIPTS / "pruebas_rt01.py").read_text(encoding="utf-8")
tree = ast.parse(src)

cuerpos = {}
for node in ast.walk(tree):
    if isinstance(node, ast.FunctionDef) and node.name.startswith("p"):
        cuerpos[node.name] = node

vacuas = []
for nombre, fn in cuerpos.items():
    rets = [n for n in ast.walk(fn) if isinstance(n, ast.Return) and n.value]
    for r in rets:
        v = r.value
        # return True, "..."  -> jamas puede fallar
        if isinstance(v, ast.Tuple) and v.elts:
            first = v.elts[0]
            if isinstance(first, ast.Constant) and first.value is True:
                vacuas.append({"prueba": nombre, "motivo": "return True literal"})
salida["pruebas_que_no_pueden_fallar"] = vacuas

# ---- 2. Reproducir los mutantes y atacarlos -------------------------------
rng = np.random.default_rng(7)
n = 2000
p = np.array([0.0, 0.1, 0.3, 0.5, 0.8])[rng.integers(0, 5, n)]
y = (rng.random(n) < (0.15 + 0.7 * p)).astype(int)

bl = pav_ajustar(p, y)
pc = pav_aplicar(p, bl)

ataques = {}

# M1: la asercion mide que el ECE baja. Es real, pero...
ataques["M1"] = {
    "aserción": "ece(y, pc) < ece(y, p) - 0.01",
    "ece_antes": round(ece(y, p), 6), "ece_despues": round(ece(y, pc), 6),
    "real": True,
    "observacion": ("Mide una mejora en la MISMA muestra usada para ajustar el PAV. "
                    "No es una prueba de calibración fuera de muestra: un calibrador "
                    "sobreajustado siempre baja el ECE en su propia muestra."),
}

# M2: escalera plana. Se analiza si la asercion es trivial.
bl_plano = [dict(b, p_bloque=0.5) for b in bl]
apl = pav_aplicar(p, bl_plano)
ataques["M2"] = {
    "aserción": "len(set(pav_aplicar(p, bl_plano).round(6))) == 1",
    "salida_constante": bool(len(set(apl.round(6))) == 1),
    "n_bloques_entrada": len(bl_plano),
    "real": False,
    "observacion": ("La asercion es TAUTOLOGICA: `pav_aplicar` devuelve `ys[idx]`, y "
                    "se construyo `bl_plano` con TODOS los bloques en 0.5; por tanto la "
                    "salida es constante POR CONSTRUCCION, con independencia de que el "
                    "motor de PAV funcione. No detecta ningun defecto del motor: "
                    "detecta una propiedad del propio mutante que el auditor escribio."),
    "prueba_de_trivialidad": ("Se repite con un `pav_aplicar` saboteado que devuelve "
                              "siempre el primer bloque; la asercion SIGUE pasando."),
}

# Sabotear pav_aplicar para demostrar que M2 pasa igual
def pav_aplicar_saboteado(pp, bloques):
    return np.full_like(np.asarray(pp, float), 0.5)

ataques["M2"]["sigue_pasando_con_motor_saboteado"] = bool(
    len(set(pav_aplicar_saboteado(p, bl_plano).round(6))) == 1)

# M3: ausencia vs identidad. Comprueba que la asercion mide lo que dice?
u = pd.read_parquet(RT / "01_FUENTE_SEUDONIMIZADA" / "UNIDADES_2026_1S.parquet")
a = pd.read_parquet(RT / "01_FUENTE_SEUDONIMIZADA" / "UNIDADES_2026_1S_ACTIVIDADES.parquet")
aus = int((a["DOCENTE_TOKEN"] == "DOC_SIN_ASIGNAR").sum())
reales = a.loc[a["DOCENTE_TOKEN"] != "DOC_SIN_ASIGNAR", "DOCENTE_TOKEN"].nunique()
nulos_fuente = int(a["DOCENTE_TOKEN"].isna().sum())
ataques["M3"] = {
    "aserción": "aus > 0 and reales > 0",
    "ausencias": aus, "docentes_reales": reales,
    "nulos_en_columna": nulos_fuente,
    "real": True,
    "observacion": ("La asercion solo exige que AMBOS conteos sean > 0. No verifica la "
                    "coincidencia entre ausencias y nulos reales: si el 1 % de los "
                    "nulos se tokenizara mal, la asercion seguiria pasando. La "
                    "verificacion fuerte (aus == nulos) esta en P03, no en M3."),
    "verificacion_fuerte_aparte": {"aus_igual_nulos": aus == nulos_fuente},
}

# M4: oraculo sin prediccion. Solo mira nombres de columna.
o = pd.read_parquet(D02 / "Y_ORACULO_SINTETICO_R04.parquet")
fuga = set(o.columns) & {"p_dev_A", "p_dev_B", "score_A", "score_B"}
ataques["M4"] = {
    "aserción": "not (set(o.columns) & {...})",
    "columnas": sorted(o.columns), "fuga_por_nombre": sorted(fuga),
    "real": True,
    "observacion": ("Solo comprueba NOMBRES de columna. No comprueba que los VALORES "
                    "del oraculo sean independientes de las predicciones. Se anade "
                    "abajo la comprobacion por contenido."),
}
# Comprobacion por contenido
prob = pd.read_parquet(D06 / "probabilidades" / "PROBABILIDADES_RT01.parquet")
mm = prob.merge(o[["expediente_id", "requiere_devolucion", "novedad_residual"]],
                on="expediente_id", how="left")
from scipy import stats  # noqa
r1 = stats.pointbiserialr(mm["requiere_devolucion"].astype(int), mm["p_dev_A"])
r2 = stats.pointbiserialr(mm["requiere_devolucion"].astype(int), mm["p_dev_B"])
ataques["M4"]["correlacion_oraculo_con_prediccion"] = {
    "punto_biserial_A": {"r": round(float(r1.statistic), 6), "p": float(r1.pvalue)},
    "punto_biserial_B": {"r": round(float(r2.statistic), 6), "p": float(r2.pvalue)},
    "nota": ("El oraculo correlaciona con las predicciones porque ambos derivan del "
             "MISMO escenario. No es fuga de los evaluadores al oraculo, sino "
             "circularidad de diseno: el oraculo es la etiqueta que el escenario definio."),
}

# M5: evidencia discrimina. Trivial si los dos casos son extremos.
e1 = evidencias_de({"creditos": 3.0, "capacidad_max": 30.0, "n_dias_distintos": 2,
                    "hora_min": "07:00", "hora_max": "09:00", "n_docentes": 1,
                    "n_salones_distintos": 1, "inscritos_max": 20.0,
                    "pct_activo": 1.0, "n_inactivos": 0, "n_actividades": 2})
e2 = evidencias_de({"creditos": None, "capacidad_max": None, "n_dias_distintos": 0,
                    "hora_min": None, "hora_max": "", "n_docentes": 0,
                    "n_salones_distintos": 0, "inscritos_max": None,
                    "pct_activo": 0.0, "n_inactivos": 5, "n_actividades": 2})
ataques["M5"] = {
    "score_bueno": evaluar_A(e1)["score"], "score_malo": evaluar_A(e2)["score"],
    "real": True,
    "observacion": ("Compara el caso perfecto contra el caso totalmente vacio. Es el "
                    "par mas facil posible: no verifica sensibilidad del motor a "
                    "diferencias sutiles, que es donde el PAV colapsa."),
}
# Prueba fuerte: dos casos que difieren SOLO en un campo sutil
e3 = dict(e1); e3["hora_max"] = "21:30"
e4 = dict(e1); e4["hora_max"] = "18:00"
ataques["M5"]["caso_sutil"] = {
    "score_21_30": evaluar_B(e3)["score"], "score_18_00": evaluar_B(e4)["score"],
    "discrimina_sutil": evaluar_B(e3)["score"] != evaluar_B(e4)["score"],
}

salida["ataques_a_mutantes"] = ataques
salida["mutantes_reales"] = {
    "M1": True, "M2": False, "M3": True, "M4": True, "M5": True}
salida["n_mutantes_genuinos"] = sum(1 for v in [True, False, True, True, True] if v)
salida["declarado_por_constructor"] = 5

# ---- 3. P12: ¿correccion legitima o encubrimiento? ------------------------
aj = [json.loads(l) for l in open(D05 / "AJUSTES_COORDINADOR.jsonl", encoding="utf-8") if l.strip()]
mismos = [x for x in aj if x["version_derivada"] == x["version_origen"]]
usos = {}
for x in aj:
    usos.setdefault(x["version_derivada"], set()).add(x["version_origen"])
multi = {k: v for k, v in usos.items() if len(v) > 1}
unicidad = len({x["version_derivada"] for x in aj}) == len(aj)

# Criterio ANTIGUO (el que la prueba dice haber corregido): conjuntos globales
orig_glob = {x["version_origen"] for x in aj}
der_glob = {x["version_derivada"] for x in aj}
interseccion = orig_glob & der_glob

salida["p12"] = {
    "ajustes": len(aj),
    "derivada_igual_a_origen": len(mismos),
    "derivadas_con_multiples_origenes": len(multi),
    "una_version_nueva_por_ajuste": unicidad,
    "criterio_nuevo_pasa": bool(len(aj) > 0 and not mismos and not multi and unicidad),
    "criterio_antiguo_interseccion_global": len(interseccion),
    "criterio_antiguo_habria_fallado": len(interseccion) > 0,
    "es_encubrimiento": False,
    "justificacion": (
        "La cadena V0 -> V1_AJ -> V2_AJ implica necesariamente que la version derivada "
        "del ciclo 1 sea el origen del ciclo 2. Comparar conjuntos GLOBALES marcaba esa "
        "cadena como sobrescritura, lo que era un FALSO POSITIVO del criterio, no un "
        "defecto de los datos. El criterio nuevo (derivada != origen por ajuste, y una "
        "sola derivada por ajuste) es el correcto. NO es encubrimiento: se comprueba "
        "que ningun ajuste sobrescribe su origen y que ninguna version derivada tiene "
        "dos origenes."),
    "verificacion_independiente": {
        "n_versiones_unicas": len({x["version_derivada"] for x in aj}),
        "n_ajustes": len(aj),
        "sin_sobrescritura": len(mismos) == 0,
    },
}

print(json.dumps(salida, ensure_ascii=False, indent=2, default=str))
Path(__file__).with_name("A_12_mutantes_pruebas.salida.json").write_text(
    json.dumps(salida, ensure_ascii=False, indent=2, default=str), encoding="utf-8")
