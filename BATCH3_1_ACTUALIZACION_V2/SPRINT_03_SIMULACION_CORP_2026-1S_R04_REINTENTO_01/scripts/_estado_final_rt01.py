# -*- coding: utf-8 -*-
"""Estado final consolidado del reintento R04."""
import json
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
RT = Path(__file__).resolve().parent.parent
L = lambda p: json.loads((RT / p).read_text(encoding="utf-8"))  # noqa: E731

inv = L("01_FUENTE_SEUDONIMIZADA/INVENTARIO_2026_1S.json")
c = L("06_ESTADISTICA/corp/CORP_RT01.json")
acu = L("06_ESTADISTICA/acuerdo/ACUERDO_RT01.json")
cic = L("06_ESTADISTICA/comparacion_flujos/ANALISIS_CICLO_OFERTA_RT01.json")
cmp_ = L("06_ESTADISTICA/comparacion_flujos/COMPARACION_FLUJOS_RT01.json")
h0 = L("06_ESTADISTICA/bootstrap/CONTRASTE_H0_RT01.json")["contraste"]
pr = L("08_PRUEBAS/RESULTADO_PRUEBAS_RT01.json")
iv = L("05_PRUEBAS/../08_PRUEBAS/RESULTADO_PRUEBAS_RT01.json") if False else None
esc = L("06_ESTADISTICA/comparacion_flujos/DIAGNOSTICO_ESCALAMIENTO_RT01.json")
e2 = L("06_ESTADISTICA/corp/DIAGNOSTICO_EVENTO2_RT01.json")

e1 = c["evento_1_requiere_devolucion"]["por_rol"]
e2r = c["evento_2_lista_publicacion"]["por_rol"]

print("=" * 78)
print("ESTADO FINAL — R04 REINTENTO 01")
print("=" * 78)
r = inv["resumen"]
print(f"  Unidades de oferta      : {r['unidades']:,}")
print(f"  Actividades             : {r['actividades']:,}")
print(f"  Asignaturas             : {r['asignaturas']:,}")
print(f"  Docentes reales         : {r['docentes_reales']:,}")
print(f"  Expedientes             : {cic['n_expedientes']:,}")
print(f"  Versiones de oferta     : {cic['n_versiones_totales']:,}")
print()
print(f"  Devoluciones            : {cic['devoluciones']['total']:,}")
print(f"    por evaluador         : {cic['devoluciones']['por_evaluador']}")
print(f"  Ajustes                 : {cic['ciclos_de_correccion']['total_ajustes']:,}")
print(f"  Revalidaciones          : {cic['revalidaciones']['total']:,}")
print(f"  Enmiendas post-cierre   : {cic['enmiendas_post_cierre']['total']:,}")
print(f"  Escalamientos           : {cic['escalamientos']:,}")
print(f"  Aprobados 1a vez        : {cic['porcentajes']['aprobados_a_la_primera']} %")
print(f"  Corregidos tras devol.  : {cic['porcentajes']['corregidos_tras_devolucion']} %")
print(f"  Residuales              : {cic['porcentajes']['con_novedades_residuales']} %")
print()
print("--- ACUERDO A/B ---")
k = acu["acuerdo_A_B"]
print(f"  n={acu['n_par_evaluado']:,}  kappa={k['cohen_kappa']}  "
      f"acuerdo={k['acuerdo_observado']}  discrepancias={k['n_discrepancias']:,}")
print()
print("--- CORP EVENTO 1 (TEST) ---")
for rol in ["EVALUADOR_A_SECRETARIA_ACADEMICA", "EVALUADOR_B_REGISTRO_CONTROL",
            "FLUJO_COMBINADO"]:
    t = e1[rol]["TEST"]
    a = t["auc"]
    print(f"  {rol:36s} AUC={a['auc']} IC={a['ic95_agrupado']} "
          f"ECE {t['ece_sin_calibrar']}->{t['ece']}")
print()
print("--- CORP EVENTO 2 (TEST) ---")
for rol in ["EVALUADOR_A_SECRETARIA_ACADEMICA", "EVALUADOR_B_REGISTRO_CONTROL",
            "FLUJO_COMBINADO"]:
    t = e2r[rol]["TEST"]
    a = t["auc"]
    ic = a["ic95_agrupado"]
    contiene = ic[0] <= 0.5 <= ic[1]
    print(f"  {rol:36s} AUC={a['auc']} IC={ic} contiene_azar={contiene}")
print()
print("--- CONTRASTE H0 ---")
print(f"  senal={h0['senal_usada']} AUC={h0['auc_observado']} "
      f"p95={h0['p95_nulo']} valor_p={h0['valor_p_empirico']} "
      f"rechaza={h0['rechaza_H0']} replicas={len(h0['vector_nulo_crudo'])}")
print()
print("--- COMPARACION DE FLUJOS ---")
for n, v in cmp_["flujos"].items():
    print(f"  {n:22s} AUC={v['auc']} Brier={v['brier']} ECE={v['ece']} F1={v['f1']}")
print()
print("--- ESCALAMIENTO DESAGREGADO ---")
ev = esc["evidencia"]
print(f"  total={ev['escalan']} ({100*ev['escalan']/ev['total']:.2f} %)")
print(f"  forzados por diseno     : {ev['forzados_por_diseno']} ({ev['pct_forzados_por_diseno']} %)")
print(f"    por parcial/reincide  : {ev['escalan_por_parcial_reincide']}")
print(f"    por E05               : {ev['escalan_por_E05']}")
print(f"    por E12               : {ev['escalan_por_E12']}")
print(f"  escalan CON docente     : {ev['escalan_con_docente']} ({ev['pct_escalan_con_docente']} %)")
print(f"  escalan SIN docente     : {ev['escalan_sin_docente']}")
print(f"  tasa SIN/CON docente    : {ev['tasa_escalamiento_sin_docente']} / {ev['tasa_escalamiento_con_docente']}")
print()
print("--- VERIFICACION ---")
print(f"  Pruebas                 : {pr['PASA']}/{pr['n_pruebas']} PASA, {pr['FALLA']} FALLA")
print(f"  Mutantes por asercion   : {pr['mutantes']['detectados_por_aserciion']}/{pr['mutantes']['n']}")
print(f"  Categoria 5 emitida     : NO (exige evidencia institucional real)")
