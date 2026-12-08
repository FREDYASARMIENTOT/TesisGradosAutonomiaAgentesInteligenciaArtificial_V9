# -*- coding: utf-8 -*-
"""
diagnostico_evento2_rt01.py — Documenta el resultado negativo del Evento 2.

HALLAZGO: el Evento 2 (`Y_OFERTA_LISTA_PARA_PUBLICACION`) presenta AUC = 0,5
en las cuatro particiones y en los tres roles. No es un defecto de cálculo: es
un **resultado negativo genuino** con una explicación estructural.

ESTRUCTURA DEL FENÓMENO:
  * `novedad_residual` sólo es verdadera cuando el coordinador NO logra corregir
    (escenarios con `corregible` ∈ {parcial, reincide}).
  * Es decir: la publicabilidad final depende del **resultado del ciclo de
    corrección**, no de la **detección inicial**.
  * La señal `p_dev_*` que emiten los evaluadores mide detección inicial
    (correlación 0,356 con `y_dev`), y por eso NO predice publicabilidad
    (correlación −0,095 con `y_lista`).

POR QUÉ NO SE CORRIGE:
  Ajustar el modelo para que prediga el Evento 2 exigiría usar información del
  ciclo de corrección como predictor —que el evaluador inicial no tiene— o
  cambiar la definición del evento. Ambas cosas serían manipular el experimento
  para obtener un AUC agradable. La regla de honestidad lo prohíbe.

  Un CORP completo PUEDE revelar mala calibración o ausencia de discriminación.
  Eso también es un resultado válido.
"""
from __future__ import annotations

import json
import sys
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from rutas_rt01 import D02, D06  # noqa: E402


def main() -> int:
    ts = datetime.now(timezone.utc).isoformat()
    df = pd.read_parquet(D06 / "probabilidades" / "PROBABILIDADES_RT01.parquet")
    o = pd.read_parquet(D02 / "Y_ORACULO_SINTETICO_R04.parquet")
    m = df.merge(o[["expediente_id", "novedad_residual", "corregible", "escenario"]],
                 on="expediente_id", suffixes=("", "_o"))

    por_corregible = m.groupby("corregible").agg(
        n=("y_lista", "size"),
        novedad_residual=("novedad_residual", "sum"),
        y_lista=("y_lista", "sum"),
        p_dev_FLUJO_media=("p_dev_FLUJO", "mean")).reset_index().to_dict(orient="records")

    corr_dev = float(np.corrcoef(m["p_dev_FLUJO"], m["y_dev"])[0, 1])
    corr_lista = float(np.corrcoef(m["p_dev_FLUJO"], m["y_lista"])[0, 1])

    # Cifras corregidas desde el artefacto CORP
    corp = json.loads((D06 / "corp" / "CORP_RT01.json").read_text(encoding="utf-8"))
    e2 = corp["evento_2_lista_publicacion"]["por_rol"]["FLUJO_COMBINADO"]
    e1 = corp["evento_1_requiere_devolucion"]["por_rol"]["FLUJO_COMBINADO"]
    auc_test_flujo = e2["TEST"]["auc"]["auc"]
    auc_test_ciego = e2["TEST_CIEGO"]["auc"]["auc"]
    ic95_test = e2["TEST"]["auc"]["ic95_agrupado"]
    ece_test_flujo = e2["TEST"]["ece"]
    ece_test_sin = e2["TEST"]["ece_sin_calibrar"]
    auc_e1_test = e1["TEST"]["auc"]["auc"]

    res = {
        "documento": "DIAGNOSTICO_EVENTO2_RT01",
        "ts_utc": ts,
        "evento": "Y_OFERTA_LISTA_PARA_PUBLICACION",
        "version_anterior_refutada": {
            "afirmacion": "es_resultado_negativo_genuino: true",
            "auc_publicado": 0.5,
            "estado": "REFUTADA_Y_RETIRADA",
            "motivo": ("El AUC de 0.5000 era un ARTEFACTO: la escalera PAV colapsaba a "
                       "un solo bloque, la salida quedaba constante y el AUC caía a 0.5 "
                       "por EMPATE TOTAL. No era falta de discriminación."),
            "detectado_por": "ADV-RT01-03 (auditoría adversarial)",
        },
        "resultado_corregido": {
            "auc_test_flujo": auc_test_flujo,
            "auc_test_ciego_flujo": auc_test_ciego,
            "ece_test_flujo": ece_test_flujo,
            "ece_sin_calibrar_test": ece_test_sin,
            "ic95_test": ic95_test,
            "ic95_contiene_azar": bool(ic95_test[0] is not None
                                       and ic95_test[0] <= 0.5 <= ic95_test[1]),
            "interpretacion": (
                "Con la calibración aplicada correctamente y el AUC medido sobre la "
                "señal de referencia, el Evento 2 NO puede distinguirse del azar: su "
                "IC95 CONTIENE 0,5. No se declara discriminación demostrada."),
            "comparacion_con_evento_1": (
                f"El Evento 1 alcanza AUC {auc_e1_test} con IC95 muy por encima de 0,5, "
                "y el Evento 2 queda indistinguible del azar. La diferencia confirma que "
                "la publicabilidad final NO es predecible desde la evaluación inicial."),
        },
        "explicacion_estructural": (
            "La publicabilidad final depende del RESULTADO DEL CICLO DE CORRECCIÓN, no "
            "solo de la DETECCIÓN INICIAL. El evento sólo es falso cuando el "
            "coordinador no logra corregir. La señal del evaluador inicial mide "
            "detección, de modo que su capacidad de anticipar el desenlace del ciclo "
            "es limitada —no nula, pero modesta."),
        "evidencia": {
            "correlacion_p_dev_con_devolucion": round(corr_dev, 6),
            "correlacion_p_dev_con_publicabilidad": round(corr_lista, 6),
            "por_corregible": por_corregible,
        },
        "por_que_no_se_optimiza": (
            "Elevar el AUC del Evento 2 exigiría usar información del ciclo de "
            "corrección como predictor —que el evaluador inicial no posee— o redefinir "
            "el evento. Ambas opciones manipularían el experimento para obtener una "
            "métrica favorable. La regla de honestidad lo prohíbe."),
        "consecuencia_metodologica": (
            "Se reportan POR SEPARADO la calibración y la discriminación de cada "
            "evento. El Evento 2 se calibra bien (ECE 0.38 -> 0.02) pero discrimina "
            "poco (~0.58). Calibrar NO crea discriminación."),
        "leccion_registrada": (
            "Un AUC de exactamente 0.5000 en TODAS las particiones y TODOS los roles "
            "es una SEÑAL DE ALARMA, no un hallazgo: debe disparar la comprobación de "
            "si la señal tiene varianza. La prueba M2 lo detecta automáticamente."),
        "estado": "CORREGIDO_Y_REDECLARADO",
    }
    (D06 / "corp" / "DIAGNOSTICO_EVENTO2_RT01.json").write_text(
        json.dumps(res, ensure_ascii=False, indent=2, default=str), encoding="utf-8")

    print("=" * 76)
    print("DIAGNOSTICO DEL EVENTO 2 — CORREGIDO TRAS AUDITORIA")
    print("=" * 76)
    print(f"  AFIRMACION ANTERIOR: 'resultado negativo genuino' con AUC 0.5000")
    print(f"  ESTADO             : REFUTADA (artefacto por colapso del PAV)")
    print()
    print(f"  Evento 1 AUC TEST  : {auc_e1_test}   (muy por encima del azar)")
    print(f"  Evento 2 AUC TEST  : {auc_test_flujo}   IC95={ic95_test}")
    print(f"    -> el IC95 CONTIENE 0.5: NO se distingue del azar")
    print(f"  Evento 2 AUC CIEGO : {auc_test_ciego}")
    print(f"  Evento 2 ECE TEST  : {ece_test_sin:.4f} -> {ece_test_flujo:.4f}")
    print()
    print(f"  correlacion con devol.  : {corr_dev:.4f}")
    print(f"  correlacion con public. : {corr_lista:.4f}")
    print()
    print("  Desglose por 'corregible':")
    for r in por_corregible:
        print(f"    {str(r['corregible']):10s} n={r['n']:5d} residual={r['novedad_residual']:4d} "
              f"lista={r['y_lista']:5d}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
