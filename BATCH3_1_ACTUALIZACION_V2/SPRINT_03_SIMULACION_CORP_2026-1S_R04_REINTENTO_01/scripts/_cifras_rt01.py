# -*- coding: utf-8 -*-
"""Recopila las cifras exactas del reintento para los informes."""
import json
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
RT = Path(__file__).resolve().parent.parent
L = lambda p: json.loads((RT / p).read_text(encoding="utf-8"))  # noqa: E731

corp = L("06_ESTADISTICA/corp/CORP_RT01.json")
cal = L("06_ESTADISTICA/calibracion/CALIBRACION_RT01.json")
acu = L("06_ESTADISTICA/acuerdo/ACUERDO_RT01.json")
cic = L("06_ESTADISTICA/comparacion_flujos/ANALISIS_CICLO_OFERTA_RT01.json")
cmp_ = L("06_ESTADISTICA/comparacion_flujos/COMPARACION_FLUJOS_RT01.json")
pro = L("06_ESTADISTICA/probabilidades/INFORME_PROBABILIDADES_RT01.json")
h0 = L("06_ESTADISTICA/bootstrap/CONTRASTE_H0_RT01.json")
pr = L("08_PRUEBAS/RESULTADO_PRUEBAS_RT01.json")
inv = L("01_FUENTE_SEUDONIMIZADA/INVENTARIO_2026_1S.json")
esc = L("02_ESCENARIOS_SINTETICOS/REGLAS_GENERACION_ESCENARIOS.json")

print("=" * 76)
print("CIFRAS DEL REINTENTO")
print("=" * 76)
print(f"Unidades originales      : {inv['resumen']['unidades']}")
print(f"Actividades              : {inv['resumen']['actividades']}")
print(f"Asignaturas              : {inv['resumen']['asignaturas']}")
print(f"Docentes reales          : {inv['resumen']['docentes_reales']}")
print(f"Escenarios sinteticos    : {esc['n_escenarios']}")
print(f"Expedientes              : {cic['n_expedientes']}")
print(f"Versiones totales        : {cic['n_versiones_totales']}")
print()
print("--- CICLO DE OFERTA ---")
print(f"Devoluciones             : {cic['devoluciones']['total']}")
print(f"  por evaluador          : {cic['devoluciones']['por_evaluador']}")
print(f"Ajustes                  : {cic['ciclos_de_correccion']['total_ajustes']}")
print(f"  por ciclo              : {cic['ciclos_de_correccion']['por_ciclo']}")
print(f"Revalidaciones           : {cic['revalidaciones']['total']}")
print(f"Enmiendas post-cierre    : {cic['enmiendas_post_cierre']['total']}")
print(f"  tipos                  : {cic['enmiendas_post_cierre']['tipos']}")
print(f"Escalamientos            : {cic['escalamientos']}")
print(f"Aprobados 1a vez         : {cic['porcentajes']['aprobados_a_la_primera']} %")
print(f"Corregidos tras devol.   : {cic['porcentajes']['corregidos_tras_devolucion']} %")
print(f"Novedades residuales     : {cic['porcentajes']['con_novedades_residuales']} %")
print(f"Estados finales          : {cic['estados_finales']}")
print()
print("--- ACUERDO A/B ---")
k = acu["acuerdo_A_B"]
print(f"n pareado                : {acu['n_par_evaluado']}")
print(f"Cohen kappa              : {k['cohen_kappa']}")
print(f"Kappa ponderada          : {k['kappa_ponderada_lineal']}")
print(f"Acuerdo observado        : {k['acuerdo_observado']}")
print(f"Discrepancias            : {k['n_discrepancias']}")
print(f"Matriz confusion         : {k['matriz_confusion']}")
print(f"Contra oraculo           : A sens={acu['contra_oraculo']['A']['sensibilidad']} "
      f"esp={acu['contra_oraculo']['A']['especificidad']} | "
      f"B sens={acu['contra_oraculo']['B']['sensibilidad']} "
      f"esp={acu['contra_oraculo']['B']['especificidad']}")
print(f"Divergencia por dimension: {json.dumps(acu['divergencia_por_dimension'], ensure_ascii=False)}")
print()
print("--- PROBABILIDADES Y EVENTOS ---")
for nombre, e in pro["eventos"].items():
    print(f"{nombre}: prev={e['prevalencia']} pos={e['n_positivos']}")
print(f"Particiones              : {pro['particiones']}")
print(f"Fuga entre particiones   : {pro['fuga_entre_particiones']}")
print()
print("--- CORP ---")
for ev, etiqueta in [("evento_1_requiere_devolucion", "EVENTO 1 requiere devolucion"),
                     ("evento_2_lista_publicacion", "EVENTO 2 lista para publicacion")]:
    print(f"\n{etiqueta}")
    for rol, rr in corp[ev]["por_rol"].items():
        print(f"  {rol}")
        for part in ["TRAIN", "VALIDATION", "TEST", "TEST_CIEGO"]:
            if part not in rr:
                continue
            v = rr[part]
            a = v["auc"]
            print(f"    {part:11s} n={v['n']:5d} pos={v['n_positivos']:4d} "
                  f"AUC={a['auc']} IC={a['ic95_agrupado']} Brier={v['brier']} "
                  f"ECE={v['ece']} (sin cal {v['ece_sin_calibrar']}) LogLoss={v['logloss']}")
print()
print("--- PAV / CALIBRACION ---")
print(f"n bloques                : {cal['n_bloques']}")
print(f"estabilidad              : {cal['estabilidad']}")
for rol, dd in cal["antes_despues"].items():
    print(f"  {rol}: " + " | ".join(
        f"{p}: ECE {v['ece_sin_calibrar']}->{v['ece_calibrado']}" for p, v in dd.items()))
print()
print("--- CONTRASTE H0 (corrige ADV-R04-07) ---")
c = h0["contraste"]
print(f"estadistico              : {c.get('estadistico')}")
print(f"AUC observado            : {c.get('auc_observado')}")
print(f"n permutaciones          : {c.get('n_permutaciones_fijadas_antes_del_analisis')}")
print(f"media nula               : {c.get('media_nula')}")
print(f"p95 nulo                 : {c.get('p95_nulo')}")
print(f"valor-p empirico         : {c.get('valor_p_empirico')}")
print(f"error Monte Carlo        : {c.get('error_monte_carlo_valor_p')}")
print(f"rechaza H0               : {c.get('rechaza_H0')}")
print(f"vector nulo publicado    : {len(c.get('vector_nulo_crudo', []))} replicas")
print()
print("--- COMPARACION DE FLUJOS ---")
for n, v in cmp_["flujos"].items():
    print(f"  {n:22s} AUC={v['auc']} Brier={v['brier']} ECE={v['ece']} F1={v['f1']}")
print()
print("--- PRUEBAS ---")
print(f"PASA={pr['PASA']} FALLA={pr['FALLA']} total={pr['n_pruebas']}")
print(f"Mutantes detectados por asercion: {pr['mutantes']['detectados_por_aserciion']}/{pr['mutantes']['n']}")
