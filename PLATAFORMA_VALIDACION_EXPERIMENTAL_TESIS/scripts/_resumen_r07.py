"""Extrae el resumen de resultados R07 de un JSON. Script temporal."""
from __future__ import annotations

import json
import os
import sys


def main(ruta: str) -> None:
    d = json.load(open(ruta, encoding="utf-8"))
    a = d["escenario_a"]
    p = a["pasos"]

    print("=== PASO 1 UNIDAD ANALITICA ===")
    u = p["PASO_01_UNIDAD_ANALITICA"]
    print(f"  n_unidades={u['n_unidades']} granularidad={u['auditoria_granularidad']['veredicto']}")
    print(f"  campos: {u['campos']['n_con_varianza']} con varianza / {u['campos']['n_constantes']} constantes")

    print("=== PASO 2 EVIDENCIAS ===")
    e2 = p["PASO_02_EVIDENCIAS"]
    print(f"  n={e2['n_evidencias']} por_estado={e2['por_estado']}")
    print(f"  por_tipo={e2['por_tipo']}")

    print("=== PASO 3 TRAYECTORIAS ===")
    t = p["PASO_03_TRAYECTORIAS"]
    print(f"  dist_autoridad={t['distribucion_decision_autoridad']}")
    print(f"  desacuerdos={t['n_desacuerdos_totales']}")
    print(f"  determinismo={t['verificacion_determinismo'].get('veredicto')}")

    print("=== PASO 4 REFERENCIA ===")
    r = p["PASO_04_REFERENCIA"]
    print(f"  pos={r['n_positivos']} neg={r['n_negativos']} indet={r['n_indeterminados']}")
    print(f"  categorias={r['distribucion_categorias']}")
    print(f"  coincidencia_autoridad={r['coincidencia_con_decision_autoridad']['tasa']} "
          f"({r['coincidencia_con_decision_autoridad']['n_coincidencias']}/{r['coincidencia_con_decision_autoridad']['n_total']})")
    print(f"  firma={r['firma_oraculo']['veredicto']} contrafactual={r['prueba_contrafactual'].get('veredicto')}")
    print(f"  incertidumbre_media={r['incertidumbre_media']}")
    print(f"  pesos_por_constructo={r['pesos_por_constructo']}")

    print("=== PASO 5 JUECES ===")
    aj = p["PASO_05_JUECES"]["analisis"]
    for j, v in aj["por_juez"].items():
        print(f"  {j:32s} distintos={v['valores_distintos']:3d} "
              f"min={v['minimo']} max={v['maximo']} r_ref={v['correlacion_con_referencia']}")
    print(f"  redundancia={aj['veredicto_redundancia']} pares={aj['n_pares_redundantes']}")
    print(f"  pares={aj['pares_redundantes']}")
    print(f"  sin_informacion={aj['jueces_sin_informacion']}")

    print("=== PASO 6 VIABILIDAD Y PARTICIONES ===")
    v6 = p["PASO_06_PARTICIONES"]
    print(f"  estimable={v6['viabilidad']['evaluacion_estimable']} problemas={v6['viabilidad']['problemas']}")
    print(f"  advertencias={v6['viabilidad']['advertencias']}")
    print(f"  particiones={ {k: v['n'] for k, v in v6['particiones']['particiones'].items()} }")
    print(f"  sin_fuga={v6['particiones']['sin_fuga_entre_particiones']}")
    print(f"  ancho_ic95_auc_aprox={v6['viabilidad']['ancho_ic95_auc_aprox']}")

    print("=== PASO 7 DISCRIMINADOR ===")
    c = p["PASO_07_DISCRIMINADOR"]["comparacion_estrategias"]
    for k, v in c["resultados"].items():
        print(f"  {k:32s} auc={v['auc_medio']} desv={v['desviacion']} complejidad={v['complejidad']}")
    print(f"  seleccionada={c['estrategia_seleccionada']}")
    print(f"  motivo={c['motivo_seleccion']}")
    print(f"  cv_anidada={p['PASO_07_DISCRIMINADOR']['validacion_cruzada_anidada'].get('auc_medio')}")

    print("=== PASO 8 EVALUACION ===")
    e = p["PASO_08_EVALUACION"]["evaluacion"]
    print(f"  hash_modelo={e.get('hash_modelo')}")
    print(f"  coeficientes={e.get('coeficientes')}")
    for k, v in e.get("tabla_desarrollo", {}).get("resultados", {}).items():
        d_ = v["discriminacion"]; cl = v["calibracion"]
        print(f"  DEV  {k:30s} AUC={d_['auc_roc']} Brier={cl['brier']} ECE={cl['ece']} "
              f"Brier_const={cl['brier_linea_base_constante']}")
    for k, v in e.get("tabla_test", {}).get("resultados", {}).items():
        d_ = v["discriminacion"]; cl = v["calibracion"]
        print(f"  TEST {k:30s} AUC={d_['auc_roc']} Brier={cl['brier']} n={v['n']}")
    print(f"  recall@10={e.get('recall_at_10_dev')}")
    print(f"  acta_ciego={p['PASO_08_EVALUACION']['acta_ciego']}")

    print("=== PASO 9 BOOTSTRAP ===")
    bs = p["PASO_09_INCERTIDUMBRE"]["bootstrap_auc_desarrollo"]
    print(f"  {bs}")

    print("=== PASO 10 GOBERNANZA ===")
    g = p["PASO_10_ITERACION_Y_GOBERNANZA"]
    print(f"  estados={g['gobernanza']['distribucion_estados']}")
    print(f"  tasa_escalamiento={g['gobernanza']['tasa_escalamiento']}")
    print(f"  sin_autoridad={g['verificacion_sin_autoridad']['veredicto']}")

    print()
    print("=== ESCENARIO B ===")
    b = d["escenario_b"]
    for k, v in b["resultados_por_ruido"].items():
        print(f"  {k}: AUC={v['auc_validacion_cruzada']} prev={v['prevalencia']} "
              f"objetivo090={v['alcanza_objetivo_090']}")
    pm = b["prueba_permutacion"]
    print(f"  permutacion: {pm['veredicto']} auc_medio={pm['auc_medio']} desv_de_azar={pm['desviacion_de_azar']}")
    print(f"  veredicto={b['veredicto']}")
    print()
    print(f"=== SEPARACION ESCENARIOS: {d['verificacion_separacion']['veredicto']} ===")
    print(f"=== ESTADO GLOBAL: {d['estado_global']} ===")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else os.environ["TEMP"] + "/r07_1s.json")
