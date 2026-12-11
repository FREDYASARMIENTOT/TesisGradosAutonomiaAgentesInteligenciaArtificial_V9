"""Consolida las cifras finales de R06 (ambos periodos) para los informes."""

from __future__ import annotations

import json
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
S = (RAIZ / "BATCH3_1_ACTUALIZACION_V2"
     / "SPRINT_03_R06_SIMULACION_DECISIONES_Y_CALIBRACION")


def cargar(p: Path) -> dict:
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}


for etiqueta, carpeta in (("2026-1S", "03_RESULTADOS"),
                          ("2026-1E", "03_RESULTADOS_2026_1E")):
    R = S / carpeta
    m = cargar(R / "METADATOS_R06.json")
    p1 = cargar(R / "PASO_01_UNIDAD_ANALITICA_R06.json")
    sim = cargar(R / "RESULTADOS_SIMULACION_HUMANA_R06.json")
    jue = cargar(R / "RESULTADOS_JUECES_R06.json")
    pav = cargar(R / "RESULTADOS_PAV_R06.json")
    cor = cargar(R / "RESULTADOS_CORP_R06.json")
    boo = cargar(R / "RESULTADOS_BOOTSTRAP_R06.json")
    flu = cargar(R / "COMPARACION_FLUJOS_R06.json")
    mej = cargar(R / "PASO_10_MEJORA_R06A.json")
    ver = cargar(R / "VERIFICACIONES_R06.json")
    par = cargar(R / "PASO_06_PARTICIONES_R06.json")
    uni = cargar(R / "RESULTADOS_UNIDADES_R06.json")

    print(f"\n{'=' * 72}\nPERIODO {etiqueta}\n{'=' * 72}")
    print(f"Fuente: {m.get('fuente', {}).get('archivo')}")
    print(f"No modificada: {m.get('fuente', {}).get('no_modificado')}")
    print(f"Muestra: {m.get('tamano_muestra')} | réplicas bootstrap: {m.get('n_replicas_bootstrap')}")

    print(f"\nPASO 1: filas={p1.get('total_filas')} unidades={p1.get('total_unidades')} "
          f"prom={p1.get('filas_promedio_por_unidad')} pct_sin_docente={p1.get('pct_sin_docente')}")

    c = par.get("particiones", {})
    print(f"PASO 6: TRAIN={c.get('n_train')} VALIDATION={c.get('n_validation')} TEST={c.get('n_test')}")

    print(f"\nPASO 3-4: unidades={sim.get('n_unidades_simuladas')} "
          f"decisiones={sim.get('n_decisiones_totales')} "
          f"desacuerdos={sim.get('n_desacuerdos_totales')} "
          f"tasa={sim.get('tasa_desacuerdo')}")
    print(f"  Distribución final: {sim.get('distribucion_final')}")
    print(f"  Por rol:")
    for rol, d in sorted((sim.get("decisiones_por_rol") or {}).items()):
        print(f"    {rol:26s} {d}")

    print(f"\nPASO 5: jueces={jue.get('n_jueces')}")
    for j, v in sorted((jue.get("resumen_por_juez") or {}).items()):
        print(f"  {j:34s} media={v.get('media')} distintos={v.get('n_valores_distintos')}")

    comb = (pav.get("por_juez") or {}).get("ALGORITMO_COMBINADO", {})
    ma, md = comb.get("metricas_antes") or {}, comb.get("metricas_despues") or {}
    cc = (cor.get("por_juez") or {}).get("ALGORITMO_COMBINADO", {})
    lb = cc.get("linea_base_constante") or {}
    print(f"\nPASO 7-8 COMBINADO (TEST):")
    print(f"  Brier   {ma.get('brier')} -> {md.get('brier')}  (constante {lb.get('brier_constante')})")
    print(f"  ECE     {ma.get('ece')} -> {md.get('ece')}  (constante {lb.get('ece_constante')})")
    print(f"  LogLoss {ma.get('log_loss')} -> {md.get('log_loss')}")
    print(f"  AUC     {(ma.get('auc') or {}).get('auc_roc')} -> {(md.get('auc') or {}).get('auc_roc')}")
    print(f"  PR-AUC  {(ma.get('pr_auc') or {}).get('pr_auc')}")
    print(f"  Bloques: {len(comb.get('bloques_isotonicos') or [])} | "
          f"monotonía: {(cc.get('monotonia') or {}).get('veredicto')} | "
          f"degeneración: {(cc.get('degeneracion') or {}).get('estado')}")

    print(f"\n  Por juez (Brier antes -> después | ECE antes -> después):")
    for j, v in sorted((pav.get("por_juez") or {}).items()):
        if v.get("estado") != "EVALUADO":
            print(f"    {j:34s} {v.get('estado')}")
            continue
        a, d = v.get("metricas_antes") or {}, v.get("metricas_despues") or {}
        print(f"    {j:34s} {a.get('brier'):.4f} -> {d.get('brier'):.4f} | "
              f"{a.get('ece'):.4f} -> {d.get('ece'):.4f} | "
              f"LL {a.get('log_loss'):.4f} -> {d.get('log_loss'):.4f}")

    ba = ((boo.get("por_juez") or {}).get("ALGORITMO_COMBINADO") or {}).get("brier_antes", {})
    bd = ((boo.get("por_juez") or {}).get("ALGORITMO_COMBINADO") or {}).get("brier_despues", {})
    print(f"\nPASO 9 BOOTSTRAP: grupos={ba.get('n_grupos')} réplicas={ba.get('n_replicas')}")
    print(f"  Brier antes   IC95=[{ba.get('intervalo_95', {}).get('inferior')}, "
          f"{ba.get('intervalo_95', {}).get('superior')}]")
    print(f"  Brier después IC95=[{bd.get('intervalo_95', {}).get('inferior')}, "
          f"{bd.get('intervalo_95', {}).get('superior')}]")

    print(f"\nFLUJOS (n={flu.get('n_unidades_comunes')}):")
    for f, v in (flu.get("flujos") or {}).items():
        print(f"  {f:6s} exactitud={v.get('exactitud')} brier={v.get('brier')} "
              f"FP={v.get('falso_positivo')} FN={v.get('falso_negativo')} "
              f"revisiones={v.get('n_revisiones')} indet={v.get('n_indeterminados')}")
    print(f"  Concordancia: {flu.get('concordancia')}")

    print(f"\nPASO 10: {mej.get('decision')}")
    t = mej.get("test", {})
    print(f"  Brier R06={t.get('brier_r06')} R06A={t.get('brier_r06a')} delta={t.get('delta_brier')}")
    print(f"  ECE   R06={t.get('ece_r06')} R06A={t.get('ece_r06a')} delta={t.get('delta_ece')}")
    print(f"  IC dif Brier={t.get('intervalo_95_diferencia_brier')} contiene_cero="
          f"{t.get('diferencia_consistente_bootstrap') is False}")
    print(f"  pesos R06A: {mej.get('pesos_r06a')}")

    print(f"\nVERIFICACIONES:")
    print(f"  Trazabilidad:     {(ver.get('trazabilidad') or {}).get('veredicto')}")
    print(f"  No circularidad:  {(ver.get('no_circularidad') or {}).get('veredicto')}")
    print(f"  No fuga:          {(ver.get('no_fuga_particiones') or {}).get('veredicto')}")
    print(f"  TEST reservado:   {(ver.get('test_reservado') or {}).get('veredicto')}")
    print(f"  Integridad:       {(ver.get('integridad_fuente') or {}).get('veredicto')}")
    print(f"\n  Unidades exportadas: {uni.get('n_unidades')}")
    ej = uni.get("ejemplo_unidad") or {}
    print(f"  Ejemplo unidad: {(ej.get('registro_completo') or {}).get('id_unidad')}")
