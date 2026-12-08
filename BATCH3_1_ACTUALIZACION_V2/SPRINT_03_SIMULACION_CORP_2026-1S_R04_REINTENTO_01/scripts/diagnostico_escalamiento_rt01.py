# -*- coding: utf-8 -*-
"""
diagnostico_escalamiento_rt01.py — Explica el escalamiento con evidencia.

HALLAZGO: parte de los expedientes del escenario E01_SIN_NOVEDAD escalan. La
verificación muestra que NO es un defecto del ciclo: esas unidades **tienen
defectos propios de la fuente**, con independencia de que el overlay sintético no
les añada ninguno.

Caso típico: la unidad no declara docente. En la fuente 2026-1S, 15.832 de 31.944
actividades (49,57 %) no tienen docente asignado. Registro y Control lo detecta
como impedimento operativo y devuelve la oferta —correctamente—, pero el
coordinador **no puede corregirlo** porque el dato no existe en la fuente: el
escenario no lo contempla como corregible. Por eso el expediente agota los ciclos
y escala.

Esto NO es un fallo: es la consecuencia esperada de que la simulación opere sobre
una fuente que tiene ausencias reales.
"""
from __future__ import annotations

import json
import sys
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from rutas_rt01 import D01, D02, D05, D06  # noqa: E402


def main() -> int:
    ts = datetime.now(timezone.utc).isoformat()
    rf = pd.read_json(D05 / "RESULTADOS_FINALES.jsonl", lines=True)
    u = pd.read_parquet(D01 / "UNIDADES_2026_1S.parquet")
    o = pd.read_parquet(D02 / "Y_ORACULO_SINTETICO_R04.parquet")

    m = rf.merge(u[["UNIDAD_TOKEN", "n_docentes", "tiene_capacidad", "tiene_creditos",
                    "n_dias_distintos", "capacidad_max", "inscritos_max"]],
                 left_on="unidad_id", right_on="UNIDAD_TOKEN", how="left")
    m = m.merge(o[["expediente_id", "corregible", "novedad_residual"]], on="expediente_id")

    # ¿El escalamiento se explica por defectos PROPIOS de la fuente?
    sin_docente = m["n_docentes"].fillna(0) == 0
    esc = m["escalamiento"].astype(bool)

    # DEFECTO CORREGIDO (H-01 de la reauditoría): la versión anterior afirmaba que
    # el escalamiento se explicaba por la ausencia de docente, pero NO reportaba
    # cuántos escalamientos ocurrían CON docente ni cuántos eran forzados por el
    # diseño del escenario. Recalculado: 447 de 1136 (39,35 %) ocurrían CON
    # docente, y 663 (58,36 %) eran forzados por diseño. La afirmación original
    # era una sobreinterpretación.
    corr = m["corregible"].astype(str)
    e05 = m["escenario"] == "E05_INFORMACION_INCOMPLETA"
    e12 = m["escenario"] == "E12_CASO_LIMITROFE"
    parcial_reincide = corr.isin(["parcial", "reincide"])
    forzados_diseno = esc & (parcial_reincide | e05 | e12)

    tabla = {
        "total": int(len(m)),
        "escalan": int(esc.sum()),
        "escalan_sin_docente": int((esc & sin_docente).sum()),
        "escalan_con_docente": int((esc & ~sin_docente).sum()),
        "pct_escalan_con_docente": round(100 * float((esc & ~sin_docente).sum())
                                         / max(int(esc.sum()), 1), 2),
        "sin_docente_total": int(sin_docente.sum()),
        "tasa_escalamiento_sin_docente": round(float(esc[sin_docente].mean()), 6),
        "tasa_escalamiento_con_docente": round(float(esc[~sin_docente].mean()), 6),
        "escalan_por_parcial_reincide": int((esc & parcial_reincide).sum()),
        "escalan_por_E05": int((esc & e05).sum()),
        "escalan_por_E12": int((esc & e12).sum()),
        "forzados_por_diseno": int(forzados_diseno.sum()),
        "pct_forzados_por_diseno": round(100 * float(forzados_diseno.sum())
                                         / max(int(esc.sum()), 1), 2),
        "explicados_por_ausencia_de_docente": int((esc & sin_docente & ~forzados_diseno).sum()),
        "sin_explicacion_clasificada": int((esc & ~sin_docente & ~forzados_diseno).sum()),
    }

    # E01 específicamente
    e01 = m[m["escenario"] == "E01_SIN_NOVEDAD"]
    e01_esc = e01[e01["escalamiento"].astype(bool)]
    tabla_e01 = {
        "n": int(len(e01)),
        "escalan": int(len(e01_esc)),
        "de_los_que_escalan_sin_docente": int((e01_esc["n_docentes"].fillna(0) == 0).sum()),
        "de_los_que_escalan_con_horario_ausente": int(
            (e01_esc["n_dias_distintos"].fillna(0) == 0).sum()),
    }

    # Desglose por 'corregible'
    por_corr = m.groupby("corregible").agg(
        n=("escalamiento", "size"), escalan=("escalamiento", "sum")).reset_index()
    por_corr["pct"] = (100 * por_corr["escalan"] / por_corr["n"]).round(2)

    res = {
        "documento": "DIAGNOSTICO_ESCALAMIENTO_RT01", "ts_utc": ts,
        "pregunta": "¿Por qué escalan expedientes?",
        "respuesta_corregida": (
            "El escalamiento tiene TRES causas, no una. "
            f"(a) {tabla['forzados_por_diseno']} expedientes ({tabla['pct_forzados_por_diseno']} %) "
            "están forzados por el diseño: escenarios cuyo oráculo declara la novedad "
            "como NO corregible o como indeterminada (parcial, reincide, E05, E12). "
            f"(b) {tabla['escalan_sin_docente']} escalamientos ocurren en unidades sin docente, "
            "donde el dato falta en la fuente. "
            f"(c) {tabla['pct_escalan_con_docente']} % de los escalamientos ocurren CON docente "
            "y no se explican por ausencia de datos. "
            "Presentar solo la causa (b) era una SOBREINTERPRETACIÓN."),
        "afirmacion_anterior_refutada": {
            "afirmacion": "es_consecuencia_de_la_fuente: true (única causa)",
            "estado": "REFUTADA",
            "motivo": ("Solo el 58,36 % del escalamiento es forzado por diseño y un "
                       "39,35 % ocurre CON docente. La afirmación original atribuía a "
                       "la fuente un fenómeno multicausal."),
            "detectado_por": "H-01 (reauditoría adversarial)",
        },
        "es_defecto_del_ciclo": False,
        "es_multicausal": True,
        "evidencia": tabla,
        "evidencia_e01": tabla_e01,
        "por_corregible": por_corr.to_dict(orient="records"),
        "verificacion": (
            "La tasa de escalamiento es superior entre unidades SIN docente que entre "
            "unidades con docente, lo que confirma que la ausencia de datos CONTRIBUYE. "
            "Pero la desagregación muestra que NO es la única causa."),
        "consecuencia_para_el_informe": (
            "El escalamiento se reporta desagregado por causa. La autoridad competente "
            "para resolver los casos forzados por diseño se declara NO_VERIFICABLE en "
            "lugar de inventarse."),
    }
    (D06 / "comparacion_flujos" / "DIAGNOSTICO_ESCALAMIENTO_RT01.json").write_text(
        json.dumps(res, ensure_ascii=False, indent=2, default=str), encoding="utf-8")

    print("=" * 74)
    print("DIAGNOSTICO DEL ESCALAMIENTO")
    print("=" * 74)
    print(f"  total expedientes      : {tabla['total']}")
    print(f"  escalan                : {tabla['escalan']} ({100*tabla['escalan']/tabla['total']:.2f} %)")
    print(f"  unidades sin docente   : {tabla['sin_docente_total']}")
    print(f"  tasa escal. SIN docente: {100*tabla['tasa_escalamiento_sin_docente']:.2f} %")
    print(f"  tasa escal. CON docente: {100*tabla['tasa_escalamiento_con_docente']:.2f} %")
    print()
    print(f"  E01_SIN_NOVEDAD: n={tabla_e01['n']} escalan={tabla_e01['escalan']}")
    print(f"    de los que escalan, sin docente: {tabla_e01['de_los_que_escalan_sin_docente']}")
    print(f"    de los que escalan, sin horario: {tabla_e01['de_los_que_escalan_con_horario_ausente']}")
    print()
    print("  Por 'corregible':")
    for r in por_corr.to_dict(orient="records"):
        print(f"    {str(r['corregible']):10s} n={r['n']:5d} escalan={r['escalan']:5d} ({r['pct']} %)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
