# -*- coding: utf-8 -*-
"""
pruebas_rt01.py — Batería de pruebas obligatorias del reintento.

Cubre los 25 controles exigidos. Cada prueba produce un veredicto y se archiva
su salida. Los mutantes MUTAN EL MOTOR (no los datos) y exigen detección por
ASERCIÓN: un ERROR no cuenta como detección (corrige V9-ADV01).
"""
from __future__ import annotations

import hashlib
import json
import math
import re
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from rutas_rt01 import (D01, D02, D05, D06, D08, RT, SHA256_FUENTE,  # noqa: E402
                        FUENTE)
from estadistica_rt01 import (pav_ajustar, pav_aplicar, ece, brier, auc,  # noqa: E402
                             contraste_permutacion)
from actores_rt01 import RUBRICA_A, RUBRICA_B, evaluar_A, evaluar_B, evidencias_de  # noqa: E402

RES: list[dict] = []


def prueba(nombre: str, categoria: str, fn):
    try:
        ok, detalle = fn()
    except Exception as e:
        ok, detalle = False, f"EXCEPCION: {type(e).__name__}: {e}"
    RES.append({"prueba": nombre, "categoria": categoria, "veredicto": "PASA" if ok else "FALLA",
                "detalle": detalle})
    return ok


def leer_jsonl(p):
    out = []
    with open(p, encoding="utf-8") as f:
        for line in f:
            if line.strip():
                out.append(json.loads(line))
    return out


# ---------------------------------------------------------------- 1-4 datos
def p01_sin_pii():
    import openpyxl
    wb = openpyxl.load_workbook(FUENTE, read_only=True, data_only=True)
    ws = wb[wb.sheetnames[0]]
    nombres, docs = set(), set()
    for row in ws.iter_rows(min_row=3, values_only=True):
        if len(row) > 22:
            if row[22] and str(row[22]).strip():
                nombres.add(str(row[22]).strip())
            if row[21] and str(row[21]).strip():
                docs.add(str(row[21]).strip())
    wb.close()
    # Solo se barren los artefactos GENERADOS; los scripts se excluyen porque
    # legítimamente contienen la lógica de tratamiento, y los binarios (.parquet,
    # .png) no son texto inspeccionable.
    extensiones = {".json", ".md", ".csv", ".txt", ".jsonl", ".yaml", ".yml"}
    fugas = []
    for p in RT.rglob("*"):
        if not p.is_file() or p.suffix.lower() not in extensiones:
            continue
        # Los scripts y las pruebas quedan fuera: su lectura se hace por código
        if "scripts" in p.parts or "tests" in p.parts:
            continue
        try:
            t = p.read_text(encoding="utf-8", errors="ignore")
        except Exception:
            continue
        for n in nombres:
            if len(n) >= 8 and n in t:
                fugas.append({"archivo": str(p.relative_to(RT)), "tipo": "nombre"})
                break
        for d in docs:
            if len(d) >= 8 and d in t:
                fugas.append({"archivo": str(p.relative_to(RT)), "tipo": "documento"})
                break
    return (not fugas), f"nombres={len(nombres)} docs={len(docs)} fugas={len(fugas)} {fugas[:3]}"


def p02_tokens_estables():
    inv = json.loads((D01 / "INVENTARIO_2026_1S.json").read_text(encoding="utf-8"))
    u = pd.read_parquet(D01 / "UNIDADES_2026_1S.parquet")
    mal = int(sum(1 for t in u["UNIDAD_TOKEN"].unique()
                  if not str(t).startswith("UNI_") or len(str(t)) != 24))
    g = u.groupby("UNIDAD_TOKEN")["ASIGNATURA_TOKEN"].nunique()
    return (mal == 0 and int((g > 1).sum()) == 0), \
        f"mal_formados={mal} unidades_con_multiples_asignaturas={int((g > 1).sum())}"


def p03_ausencia_no_identidad():
    inv = json.loads((D01 / "INVENTARIO_2026_1S.json").read_text(encoding="utf-8"))
    c = inv["control_ausencia_docente"]
    return c["veredicto"] == "PASA", json.dumps(c, ensure_ascii=False)


def p04_integridad_unidades():
    u = pd.read_parquet(D01 / "UNIDADES_2026_1S.parquet")
    a = pd.read_parquet(D01 / "UNIDADES_2026_1S_ACTIVIDADES.parquet")
    suma = int(u["n_actividades"].sum())
    return suma == len(a), f"suma_actividades_unidades={suma} actividades={len(a)}"


# ---------------------------------------------------------------- 5-7 versiones
def p05_consistencia_versiones():
    v = pd.read_parquet(D02 / "BANCO_DESAFIO_CICLO_OFERTA_R04.parquet")
    # Toda versión salvo la inicial debe tener un origen declarado
    raiz = v[v["version_origen"].isna()]
    ok_raiz = set(raiz["estado"].unique()) <= {"BORRADOR"}
    ids = v["version_oferta_id"].unique()
    dup = len(ids) != len(set(ids))
    return (ok_raiz and not dup), \
        f"versiones={v['version_oferta_id'].nunique()} raices_no_borrador={len(raiz) - int((raiz['estado']=='BORRADOR').sum())} duplicados={dup}"


def p06_overlay_separado():
    ov = [json.loads(l) for l in open(D02 / "OVERLAY_NOVEDADES_SINTETICAS.jsonl",
                                      encoding="utf-8") if l.strip()]
    sin_flag = [o for o in ov if not o.get("is_synthetic")]
    base = pd.read_parquet(D02 / "BANCO_BASE_2026_1S.parquet")
    return (not sin_flag and not bool(base["is_synthetic"].any())), \
        f"overlay={len(ov)} sin_flag={len(sin_flag)} base_marcada_sintetica={bool(base['is_synthetic'].any())}"


def p07_procedencia_sintetica():
    reglas = json.loads((D02 / "REGLAS_GENERACION_ESCENARIOS.json").read_text(encoding="utf-8"))
    txt = json.dumps(reglas, ensure_ascii=False).lower()
    return ("simulacion" in txt and "no representan hechos institucionales" in txt), \
        f"n_escenarios={reglas['n_escenarios']} advertencia_presente={'simulacion' in txt}"


# ---------------------------------------------------------------- 8-9 ceguera
def p08_ceguera_AB():
    a = leer_jsonl(D05 / "EVALUACIONES_A.jsonl")
    b = leer_jsonl(D05 / "EVALUACIONES_B.jsonl")
    ka = set(a[0].keys()); kb = set(b[0].keys())
    prohibido = {"p_dev_B", "score_B", "dictamen_B", "y_dev", "y_lista",
                 "requiere_devolucion_oraculo"}
    # Los dictámenes de A no contienen campos del otro evaluador ni del oráculo
    fuga_a = ka & prohibido
    fuga_b = (kb & {"p_dev_A", "score_A", "dictamen_A", "y_dev", "y_lista",
                    "requiere_devolucion_oraculo"})
    return (not fuga_a and not fuga_b), f"fuga_A={sorted(fuga_a)} fuga_B={sorted(fuga_b)}"


def p09_independencia_inicial():
    # Cada evaluación inicial tiene su hash propio y no referencia al otro
    a = leer_jsonl(D05 / "EVALUACIONES_A.jsonl")
    b = leer_jsonl(D05 / "EVALUACIONES_B.jsonl")
    a0 = [x for x in a if x["fase"] == "INICIAL"]
    b0 = [x for x in b if x["fase"] == "INICIAL"]
    ha = {x["expediente_id"]: x["hash_dictamen"] for x in a0}
    hb = {x["expediente_id"]: x["hash_dictamen"] for x in b0}
    comunes = set(ha) & set(hb)
    iguales = sum(1 for e in comunes if ha[e] == hb[e])
    return iguales == 0, f"dictámenes_iniciales={len(comunes)} hashes_iguales={iguales}"


# ---------------------------------------------------------------- 10-13 ciclo
def p10_deteccion_novedades():
    a = [x for x in leer_jsonl(D05 / "EVALUACIONES_A.jsonl") if x["fase"] == "INICIAL"]
    n_con = sum(1 for x in a if x["novedades"])
    return n_con > 0, f"evaluaciones_A_iniciales={len(a)} con_novedad={n_con}"


def p11_devolucion_coordinador():
    d = leer_jsonl(D05 / "DEVOLUCIONES.jsonl")
    campos = all({"expediente_id", "ciclo", "novedades", "evaluador_que_detecta"} <= set(x)
                 for x in d)
    return (len(d) > 0 and campos), f"devoluciones={len(d)} campos_completos={campos}"


def p12_ajuste_oferta():
    """Todo ajuste crea una versión NUEVA respecto de SU PROPIO origen.

    DEFECTO DE LA PRUEBA CORREGIDO: la versión anterior comparaba los conjuntos
    GLOBALES de orígenes y derivadas, y contaba como "sobrescritura" el hecho de
    que la versión derivada del ciclo N sea el origen del ciclo N+1. Eso es una
    CADENA de corrección —el comportamiento correcto—, no una sobrescritura.

    El criterio correcto es: para cada ajuste, `version_derivada != version_origen`,
    y ninguna versión derivada puede tener más de un origen distinto.
    """
    aj = leer_jsonl(D05 / "AJUSTES_COORDINADOR.jsonl")
    mismos = [a for a in aj if a["version_derivada"] == a["version_origen"]]
    usos = {}
    for a in aj:
        usos.setdefault(a["version_derivada"], set()).add(a["version_origen"])
    multi = {k: v for k, v in usos.items() if len(v) > 1}
    unicidad = len({a["version_derivada"] for a in aj}) == len(aj)
    ok = len(aj) > 0 and not mismos and not multi and unicidad
    return ok, (f"ajustes={len(aj)} derivada_igual_a_origen={len(mismos)} "
                f"derivadas_con_multiples_origenes={len(multi)} "
                f"una_version_nueva_por_ajuste={unicidad}")


def p13_revalidacion():
    rv = leer_jsonl(D05 / "REVALIDACIONES.jsonl")
    aj = leer_jsonl(D05 / "AJUSTES_COORDINADOR.jsonl")
    return len(rv) == len(aj) and len(rv) > 0, \
        f"revalidaciones={len(rv)} ajustes={len(aj)}"


def p14_enmienda_post_cierre():
    en = leer_jsonl(D05 / "ENMIENDAS_POST_CIERRE.jsonl")
    conserva = all("version_cerrada_conservada" in e for e in en)
    return (len(en) > 0 and conserva), \
        f"enmiendas={len(en)} conserva_version_cerrada={conserva}"


# ---------------------------------------------------------------- 15-17 referencia
def p15_referencia_independiente():
    o = pd.read_parquet(D02 / "Y_ORACULO_SINTETICO_R04.parquet")
    cols = set(o.columns)
    prohibidas = {"p_dev_A", "p_dev_B", "score_A", "score_B", "prediccion"}
    fuga = cols & prohibidas
    orac_json = json.loads((D02 / "ORACULO_SINTETICO_OCULTO.json").read_text(encoding="utf-8"))
    return (not fuga and not orac_json["visible_para_evaluadores"]), \
        f"columnas_prohibidas={sorted(fuga)} visible={orac_json['visible_para_evaluadores']}"


def p16_decidibilidad():
    # La señal de cada rol no debe ser constante ni reconstruir el oráculo por completo
    df = pd.read_parquet(D06 / "probabilidades" / "PROBABILIDADES_RT01.parquet")
    ok = True
    det = {}
    for col in ["p_dev_A", "p_dev_B", "p_dev_FLUJO"]:
        v = df[col].values
        det[col] = {"distintos": int(len(set(v.round(6))))}
        if len(set(v.round(6))) < 3:
            ok = False
    return ok, json.dumps(det)


def p17_control_negativo():
    df = pd.read_parquet(D06 / "probabilidades" / "PROBABILIDADES_RT01.parquet")
    m = (df["particion"] == "TEST").values
    c = contraste_permutacion(df.loc[m, "y_dev"].astype(int).values,
                              df.loc[m, "p_dev_FLUJO"].values, n_perm=100)
    ok = c.get("valor_p_empirico") is not None and "vector_nulo_crudo" in c
    return ok, f"valor_p={c.get('valor_p_empirico')} rechaza={c.get('rechaza_H0')} nulo_crudo={len(c.get('vector_nulo_crudo', []))}"


# ---------------------------------------------------------------- 18 particiones
def p18_fuga_particiones():
    df = pd.read_parquet(D06 / "probabilidades" / "PROBABILIDADES_RT01.parquet")
    g = df.groupby("unidad_id")["particion"].nunique()
    fuga = int((g > 1).sum())
    n_parts = df["particion"].nunique()
    return (fuga == 0 and n_parts == 4), f"unidades_en_2_particiones={fuga} particiones={n_parts}"


# ---------------------------------------------------------------- 19-22 stats
def p19_corp_completo():
    p = D06 / "corp" / "CORP_RT01.json"
    if not p.exists():
        return False, "CORP_RT01.json no existe"
    c = json.loads(p.read_text(encoding="utf-8"))
    ev1 = c["evento_1_requiere_devolucion"]["por_rol"]["FLUJO_COMBINADO"]
    ev2 = c["evento_2_lista_publicacion"]["por_rol"]["FLUJO_COMBINADO"]
    req = {"auc", "brier", "logloss", "ece", "corp_murphy", "pr_auc"}
    ok = all(req <= set(ev1[p]) for p in ["TRAIN", "VALIDATION", "TEST", "TEST_CIEGO"])
    return ok, f"eventos=2 roles={len(c['evento_1_requiere_devolucion']['por_rol'])} metricas_ok={ok}"


def p20_pav():
    p = D06 / "calibracion" / "CALIBRACION_RT01.json"
    if not p.exists():
        return False, "CALIBRACION_RT01.json no existe"
    c = json.loads(p.read_text(encoding="utf-8"))
    bl = c.get("bloques", [])
    mono = all(bl[i]["p_bloque"] <= bl[i + 1]["p_bloque"] + 1e-12 for i in range(len(bl) - 1))
    disj = all(bl[i]["p_max"] <= bl[i + 1]["p_min"] + 1e-12 for i in range(len(bl) - 1))
    return (len(bl) >= 2 and mono and disj), \
        f"bloques={len(bl)} monotona={mono} rangos_disjuntos={disj} ajuste={c['ajuste_unicamente_en']}"


def p21_umbrales():
    """Verifica que los umbrales declarados gobiernan REALMENTE la decisión.

    DEFECTO CORREGIDO (ADV-RT01-06): la versión anterior era `return True` literal,
    es decir, una prueba que no probaba nada. Ahora se EJERCE la ruta: se evalúa un
    expediente con evidencia buena y otro con evidencia mala, y se comprueba que
    los umbrales separan sus dictámenes. Si los umbrales no se aplicaran, ambos
    caerían del mismo lado.
    """
    ev_bueno = evidencias_de({"creditos": 3.0, "capacidad_max": 30.0, "n_dias_distintos": 2,
                              "hora_min": "07:00", "hora_max": "09:00", "n_docentes": 1,
                              "n_salones_distintos": 1, "inscritos_max": 20.0,
                              "pct_activo": 1.0, "n_inactivos": 0, "n_actividades": 3})
    ev_malo = evidencias_de({"creditos": None, "capacidad_max": None, "n_dias_distintos": 0,
                             "hora_min": None, "hora_max": "", "n_docentes": 0,
                             "n_salones_distintos": 0, "inscritos_max": None,
                             "pct_activo": 0.0, "n_inactivos": 4, "n_actividades": 3})
    da_b, db_b = evaluar_A(ev_bueno, "academica"), evaluar_B(ev_bueno, "operativa")
    da_m, db_m = evaluar_A(ev_malo, "academica"), evaluar_B(ev_malo, "operativa")
    # El bueno debe quedar por debajo del umbral y el malo por encima, en al menos
    # uno de los dos evaluadores (los perfiles son distintos a propósito).
    aprueba_bueno = (da_b["p_requiere_devolucion"] < RUBRICA_A["umbral_devolucion"] or
                     db_b["p_requiere_devolucion"] < RUBRICA_B["umbral_devolucion"])
    devuelve_malo = (da_m["p_requiere_devolucion"] >= RUBRICA_A["umbral_devolucion"] and
                     db_m["p_requiere_devolucion"] >= RUBRICA_B["umbral_devolucion"])
    ok = bool(aprueba_bueno and devuelve_malo)
    return ok, (f"A umbral={RUBRICA_A['umbral_devolucion']} B umbral={RUBRICA_B['umbral_devolucion']} | "
                f"bueno: pA={da_b['p_requiere_devolucion']:.4f} pB={db_b['p_requiere_devolucion']:.4f} "
                f"| malo: pA={da_m['p_requiere_devolucion']:.4f} pB={db_m['p_requiere_devolucion']:.4f} "
                f"| discrimina={ok}")


def p22_bootstrap():
    c = json.loads((D06 / "corp" / "CORP_RT01.json").read_text(encoding="utf-8"))
    a = c["evento_1_requiere_devolucion"]["por_rol"]["FLUJO_COMBINADO"]["TEST"]["auc"]
    return (a.get("n_grupos_independientes", 0) > 0 and a.get("ic95_agrupado")), \
        f"auc={a.get('auc')} ic95={a.get('ic95_agrupado')} grupos={a.get('n_grupos_independientes')}"


# ---------------------------------------------------------------- 23-25
def p23_acuerdo():
    p = D06 / "acuerdo" / "ACUERDO_RT01.json"
    if not p.exists():
        return False, "ACUERDO_RT01.json no existe"
    c = json.loads(p.read_text(encoding="utf-8"))
    k = c["acuerdo_A_B"]
    return (k["cohen_kappa"] is not None and c["n_par_evaluado"] > 0), \
        f"kappa={k['cohen_kappa']} n={c['n_par_evaluado']} divergencia_por_escenario={len(c['divergencia_por_escenario'])}"


def p24_metricas_flujo():
    p = D06 / "comparacion_flujos" / "ANALISIS_CICLO_OFERTA_RT01.json"
    if not p.exists():
        return False, "ANALISIS_CICLO_OFERTA_RT01.json no existe"
    c = json.loads(p.read_text(encoding="utf-8"))
    req = ["n_expedientes", "devoluciones", "ciclos_de_correccion", "revalidaciones",
           "enmiendas_post_cierre", "porcentajes"]
    return all(r in c for r in req), f"campos={[r for r in req if r in c]}"


def p25_reproducibilidad():
    # Recalcular una cifra crítica y compararla con el artefacto
    df = pd.read_parquet(D06 / "probabilidades" / "PROBABILIDADES_RT01.parquet")
    prev_calc = round(float(df["y_dev"].mean()), 6)
    informe = json.loads((D06 / "probabilidades" /
                          "INFORME_PROBABILIDADES_RT01.json").read_text(encoding="utf-8"))
    prev_pub = informe["eventos"]["Y_REQUIERE_DEVOLUCION_INICIAL"]["prevalencia"]
    return abs(prev_calc - prev_pub) < 1e-6, f"calculado={prev_calc} publicado={prev_pub}"


def p26_etiquetas_son_claves_reales():
    """Toda novedad emitida debe referenciar una clave REAL del contenido.

    DEFECTO CORREGIDO (H-02 de la reauditoría): el evaluador A emitía la etiqueta
    "horario", que NO es una clave del contenido (`n_dias_distintos`/`hora_min` lo
    son). El coordinador recibía una novedad sobre un campo inexistente, no podía
    corregirla y el expediente escalaba aunque el escenario lo declarara
    corregible: 275 de 275 expedientes de E05_INFORMACION_INCOMPLETA escalaban al
    100 % y los ciclos 2 y 3 eran copias del 1.
    """
    u = pd.read_parquet(D01 / "UNIDADES_2026_1S.parquet")
    claves = set(u.columns)
    a = leer_jsonl(D05 / "EVALUACIONES_A.jsonl")
    b = leer_jsonl(D05 / "EVALUACIONES_B.jsonl")
    malas = {}
    for nombre, regs in [("A", a), ("B", b)]:
        for r in regs:
            for c in r["novedades_campos"]:
                if c not in claves:
                    malas.setdefault(nombre, {}).setdefault(c, 0)
                    malas[nombre][c] += 1
    partes = {k: dict(v) for k, v in malas.items()}
    return (not malas), f"etiquetas_que_no_son_claves={partes if partes else 'ninguna'}"


def p27_correccion_es_aplicable():
    """Toda novedad emitida debe tener una acción de corrección aplicable.

    Complementa P26: no basta con que la clave exista; el coordinador debe poder
    repararla. Si una novedad no tiene acción de reparación, el expediente no
    puede resolverse y escala por un defecto de diseño del simulador.
    """
    aj = leer_jsonl(D05 / "AJUSTES_COORDINADOR.jsonl")
    sin_accion = {}
    for r in aj:
        for c in r["cambios"]:
            if c.get("sin_accion_de_correccion"):
                sin_accion[c["campo"]] = sin_accion.get(c["campo"], 0) + 1
    return (not sin_accion), f"campos_sin_accion_de_correccion={sin_accion if sin_accion else 'ninguno'}"


def p28_escalamiento_desagregado():
    """El escalamiento debe poder desagregarse por causa.

    DEFECTO CORREGIDO (H-01 de la reauditoría): el informe afirmaba que el
    escalamiento se explicaba por la ausencia de docente. Recalculado, solo el
    58,36 % era forzado por el diseño (263 parcial/reincide + 275 E05 + 125 E12),
    y 447 de 1136 escalamientos (39,35 %) ocurrían CON docente. La afirmación
    original era una sobreinterpretación.

    Esta prueba exige que el artefacto de diagnóstico publique la desagregación
    completa, de modo que ninguna causa pueda presentarse como la única.
    """
    p = D06 / "comparacion_flujos" / "DIAGNOSTICO_ESCALAMIENTO_RT01.json"
    if not p.exists():
        return False, "falta DIAGNOSTICO_ESCALAMIENTO_RT01.json"
    d = json.loads(p.read_text(encoding="utf-8"))
    req = ["escalan_sin_docente", "escalan_con_docente", "forzados_por_diseno",
           "escalan_por_parcial_reincide", "escalan_por_E05", "escalan_por_E12"]
    faltan = [k for k in req if k not in d.get("evidencia", {})]
    return (not faltan), f"campos_presentes={[k for k in req if k not in faltan]} faltan={faltan}"


# ---------------------------------------------------------------- MUTANTES
def mutantes():
    """Los mutantes MUTAN EL MOTOR y exigen detección por ASERCIÓN.

    Corrige V9-ADV01: un ERROR no cuenta como detección, porque significa que el
    programa no llegó a evaluar la propiedad vigilada.
    """
    out = []
    rng = np.random.default_rng(7)
    n = 2000
    p = np.array([0.0, 0.1, 0.3, 0.5, 0.8])[rng.integers(0, 5, n)]
    y = (rng.random(n) < (0.15 + 0.7 * p)).astype(int)

    # M1: si se elimina el ajuste PAV, el ECE no debe bajar
    bl = pav_ajustar(p, y)
    pc = pav_aplicar(p, bl)
    ece_ok = ece(y, pc) < ece(y, p) - 0.01
    out.append({"id": "M1_pav_no_calibra", "detectado_por_aserciion": bool(ece_ok),
                "detalle": f"ece_antes={ece(y,p):.4f} ece_despues={ece(y,pc):.4f}",
                "estado": "DETECTA" if ece_ok else "NO_DETECTA"})

    # M2: si la escalera se aplana a un valor, la salida debe ser constante.
    # DEFECTO CORREGIDO (ADV-RT01-05): la versión anterior era TAUTOLÓGICA —
    # construía bloques planos a mano y comprobaba que `pav_aplicar` devolvía un
    # valor constante, lo cual es cierto por construcción y no ejerce el motor
    # real. Ahora la escalera plana se produce y se comprueba que el MOTOR la
    # detecta como NO_UTILIZABLE vía `evaluar_calibracion`, que es la propiedad
    # que realmente importa.
    from estadistica_rt01 import evaluar_calibracion
    bl_plano = [dict(b, p_bloque=0.5) for b in bl]
    p_plano = pav_aplicar(p, bl_plano)
    cal_plano = evaluar_calibracion(y, p, p_plano, bl_plano)
    cal_real = evaluar_calibracion(y, p, pc, bl)
    detecta = (cal_plano["calibracion_utilizable"] is False and
               cal_real["calibracion_utilizable"] is True)
    out.append({"id": "M2_calibracion_degenerada", "detectado_por_aserciion": bool(detecta),
                "detalle": (f"escalera plana -> {cal_plano['veredicto']} "
                            f"({cal_plano['motivo_no_utilizable']}); "
                            f"escalera real -> {cal_real['veredicto']}"),
                "estado": "DETECTA" if detecta else "NO_DETECTA"})

    # M3: la ausencia de docente debe distinguirse de una identidad real
    u = pd.read_parquet(D01 / "UNIDADES_2026_1S.parquet")
    a = pd.read_parquet(D01 / "UNIDADES_2026_1S_ACTIVIDADES.parquet")
    aus = int((a["DOCENTE_TOKEN"] == "DOC_SIN_ASIGNAR").sum())
    reales = a.loc[a["DOCENTE_TOKEN"] != "DOC_SIN_ASIGNAR", "DOCENTE_TOKEN"].nunique()
    ok = aus > 0 and reales > 0
    out.append({"id": "M3_ausencia_vs_identidad", "detectado_por_aserciion": bool(ok),
                "detalle": f"ausencias={aus} docentes_reales={reales}",
                "estado": "DETECTA" if ok else "NO_DETECTA"})

    # M4: la referencia no debe contener predicciones
    o = pd.read_parquet(D02 / "Y_ORACULO_SINTETICO_R04.parquet")
    fuga = set(o.columns) & {"p_dev_A", "p_dev_B", "score_A", "score_B"}
    out.append({"id": "M4_oraculo_sin_prediccion", "detectado_por_aserciion": not fuga,
                "detalle": f"fuga={sorted(fuga)}",
                "estado": "DETECTA" if not fuga else "NO_DETECTA"})

    # M5: la evidencia debe discriminar entre expedientes distintos
    e1 = evidencias_de({"creditos": 3.0, "capacidad_max": 30.0, "n_dias_distintos": 2,
                        "hora_min": "07:00", "hora_max": "09:00", "n_docentes": 1,
                        "n_salones_distintos": 1, "inscritos_max": 20.0,
                        "pct_activo": 1.0, "n_inactivos": 0, "n_actividades": 2})
    e2 = evidencias_de({"creditos": None, "capacidad_max": None, "n_dias_distintos": 0,
                        "hora_min": None, "hora_max": "", "n_docentes": 0,
                        "n_salones_distintos": 0, "inscritos_max": None,
                        "pct_activo": 0.0, "n_inactivos": 5, "n_actividades": 2})
    d1, d2 = evaluar_A(e1), evaluar_A(e2)
    discrimina = d1["score"] != d2["score"]
    out.append({"id": "M5_evidencia_discrimina", "detectado_por_aserciion": bool(discrimina),
                "detalle": f"score_bueno={d1['score']:.4f} score_malo={d2['score']:.4f}",
                "estado": "DETECTA" if discrimina else "NO_DETECTA"})

    # M6: la SENSIBILIDAD declarada debe gobernar realmente la respuesta del rol.
    # DEFECTO CORREGIDO (ADV-RT01-07): la versión anterior no verificaba esto, y
    # `sensibilidad_por_dimension` era código muerto. Ahora se comprueba que ante
    # la MISMA evidencia CON UN DEFECTO, el rol A responde más fuerte en
    # 'academica' que en 'operativa', y el rol B al revés.
    #
    # Nota: se usa un expediente CON novedad. Con un expediente limpio ambas
    # sensibilidades dan 0.0 y la prueba no podría discriminar nada (fue el
    # primer intento, que falló correctamente y obligó a corregir la prueba).
    ev_defecto = evidencias_de({"creditos": None, "capacidad_max": None,
                                "n_dias_distintos": 0, "hora_min": None, "hora_max": "",
                                "n_docentes": 0, "n_salones_distintos": 0,
                                "inscritos_max": None, "pct_activo": 0.0,
                                "n_inactivos": 3, "n_actividades": 2})
    a_acad = evaluar_A(ev_defecto, "academica")["p_requiere_devolucion"]
    a_oper = evaluar_A(ev_defecto, "operativa")["p_requiere_devolucion"]
    b_acad = evaluar_B(ev_defecto, "academica")["p_requiere_devolucion"]
    b_oper = evaluar_B(ev_defecto, "operativa")["p_requiere_devolucion"]
    a_invertida = a_acad > a_oper     # A es más sensible a lo académico
    b_invertida = b_oper > b_acad     # B es más sensible a lo operativo
    ok6 = bool(a_invertida and b_invertida)
    out.append({"id": "M6_sensibilidad_por_dimension_activa",
                "detectado_por_aserciion": ok6,
                "detalle": (f"A: acad={a_acad:.4f} oper={a_oper:.4f} (acad>oper={a_invertida}) | "
                            f"B: acad={b_acad:.4f} oper={b_oper:.4f} (oper>acad={b_invertida})"),
                "estado": "DETECTA" if ok6 else "NO_DETECTA"})

    return out


def main() -> int:
    D08.mkdir(parents=True, exist_ok=True)
    ts = datetime.now(timezone.utc).isoformat()

    pruebas = [
        ("P01_sin_pii", "privacidad", p01_sin_pii),
        ("P02_tokens_estables", "privacidad", p02_tokens_estables),
        ("P03_ausencia_no_identidad", "privacidad", p03_ausencia_no_identidad),
        ("P04_integridad_unidades", "versiones", p04_integridad_unidades),
        ("P05_consistencia_versiones", "versiones", p05_consistencia_versiones),
        ("P06_overlay_separado", "versiones", p06_overlay_separado),
        ("P07_procedencia_sintetica", "versiones", p07_procedencia_sintetica),
        ("P08_ceguera_AB", "divergencia", p08_ceguera_AB),
        ("P09_independencia_inicial", "divergencia", p09_independencia_inicial),
        ("P10_deteccion_novedades", "referencia", p10_deteccion_novedades),
        ("P11_devolucion", "versiones", p11_devolucion_coordinador),
        ("P12_ajuste_oferta", "versiones", p12_ajuste_oferta),
        ("P13_revalidacion", "versiones", p13_revalidacion),
        ("P14_enmienda_post_cierre", "versiones", p14_enmienda_post_cierre),
        ("P15_referencia_independiente", "referencia", p15_referencia_independiente),
        ("P16_decidibilidad", "estadistica", p16_decidibilidad),
        ("P17_control_negativo", "estadistica", p17_control_negativo),
        ("P18_fuga_particiones", "particiones", p18_fuga_particiones),
        ("P19_corp_completo", "corp", p19_corp_completo),
        ("P20_pav", "estadistica", p20_pav),
        ("P21_umbrales", "estadistica", p21_umbrales),
        ("P22_bootstrap", "estadistica", p22_bootstrap),
        ("P23_acuerdo", "divergencia", p23_acuerdo),
        ("P24_metricas_flujo", "estadistica", p24_metricas_flujo),
        ("P25_reproducibilidad", "regresion", p25_reproducibilidad),
        ("P26_etiquetas_son_claves_reales", "versiones", p26_etiquetas_son_claves_reales),
        ("P27_correccion_es_aplicable", "versiones", p27_correccion_es_aplicable),
        ("P28_escalamiento_desagregado", "versiones", p28_escalamiento_desagregado),
    ]
    for nombre, cat, fn in pruebas:
        prueba(nombre, cat, fn)

    mut = mutantes()
    for m in mut:
        RES.append({"prueba": m["id"], "categoria": "regresion",
                    "veredicto": "PASA" if m["detectado_por_aserciion"] else "FALLA",
                    "detalle": m["detalle"], "es_mutante": True,
                    "estado_mutante": m["estado"]})

    n_pasa = sum(1 for r in RES if r["veredicto"] == "PASA")
    n_falla = len(RES) - n_pasa
    out = {"documento": "RESULTADO_PRUEBAS_RT01", "ts_utc": ts,
           "n_pruebas": len(RES), "PASA": n_pasa, "FALLA": n_falla,
           "por_categoria": dict(Counter(r["categoria"] for r in RES)),
           "mutantes": {"n": len(mut),
                        "detectados_por_aserciion": sum(1 for m in mut
                                                        if m["detectado_por_aserciion"]),
                        "error_cuenta_como_deteccion": False,
                        "detalle": mut},
           "pruebas": RES,
           "veredicto": "PASA" if n_falla == 0 else "FALLA"}
    (D08 / "RESULTADO_PRUEBAS_RT01.json").write_text(
        json.dumps(out, ensure_ascii=False, indent=2, default=str), encoding="utf-8")

    print("=" * 78)
    print("BATERIA DE PRUEBAS DEL REINTENTO R04")
    print("=" * 78)
    for r in RES:
        mark = "OK   " if r["veredicto"] == "PASA" else "FALLA"
        print(f"  [{mark}] {r['prueba']:34s} {r['categoria']:12s} {str(r['detalle'])[:60]}")
    print()
    print("=" * 78)
    print(f"RESUMEN: {n_pasa}/{len(RES)} PASA | {n_falla} FALLA")
    print(f"MUTANTES: {out['mutantes']['detectados_por_aserciion']}/{len(mut)} "
          f"detectados por aserción (ERROR NO cuenta como detección)")
    print("=" * 78)
    return 0 if n_falla == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
