"""Volcado de auditoria R08 (script del auditor, no modifica el motor).

Ejecuta el pipeline del escenario A y escribe un resumen en JSON con los datos
que el auditor necesita para verificar de forma independiente.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
if str(RAIZ) not in sys.path:
    sys.path.insert(0, str(RAIZ))

from engines.r08.metricas import auc_roc  # noqa: E402
from engines.r08.pipeline import ejecutar_pipeline_r08  # noqa: E402

SALIDA = RAIZ / "_audit_r08_dump.json"


def main() -> int:
    r = ejecutar_pipeline_r08(
        escenario="A_IDEAL_CONTROLADO",
        semilla=20261208,
        n_unidades_por_periodo=2000,
        n_replicas_bootstrap=1000,
        conservar_vector_bootstrap=False,
    )
    filas = r.tablas["tabla_resultados"]
    unidades = {u.unidad_analisis_id: u for u in r.tablas["unidades"]}
    evidencias = r.tablas["evidencias"]
    ref = r.tablas["referencia"]

    lat = {
        uid: {
            "calidad": float(u.atributos.get("_lat_calidad", -1))
            if "_lat_calidad" in u.atributos
            else None,
        }
        for uid, u in list(unidades.items())[:1]
    }

    # Atributos observables por unidad (los que ven los jueces).
    CAMPOS = (
        "creditos",
        "tipo_asignatura",
        "grupo",
        "tipo_grupo",
        "plan",
        "programa",
        "capacidad",
        "franja",
        "horas_semana",
        "espacio",
        "prerrequisito",
        "regla_aplicable",
        "evento_oferta",
        "inscritos",
    )

    obs = {uid: {} for uid in unidades}
    for uid, evs in evidencias.items():
        for nombre in CAMPOS:
            ev = evs.get(nombre)
            obs[uid][nombre] = None if ev is None else ev.valor
            if ev is not None:
                obs[uid][f"__tipo__{nombre}"] = ev.tipo

    salida = {
        "n_unidades": len(unidades),
        "filas": filas,
        "observables": obs,
        "atributos_unidad": {
            uid: {
                "lat_calidad": u.atributos.get("_lat_calidad"),
                "lat_coherencia": u.atributos.get("_lat_coherencia"),
                "lat_viabilidad": u.atributos.get("_lat_viabilidad"),
                "estado_latente": u.estado_latente,
                "nivel": u.nivel_formacion,
                "periodo": u.periodo,
                "asignatura": u.id_asignatura_sintetico,
                "docente": u.docente_sintetico_id,
                "docente_multiple": u.atributos.get("docente_multiple"),
                "grupo": u.grupo_sintetico,
                "atributos": {
                    k: v
                    for k, v in u.atributos.items()
                    if not k.startswith("_lat_")
                },
            }
            for uid, u in unidades.items()
        },
        "pasos": r.pasos,
        "veredicto": r.veredicto_objetivo,
    }
    SALIDA.write_text(json.dumps(salida, ensure_ascii=False), encoding="utf-8")
    print("OK", SALIDA, len(filas))
    print("AUC recalculado:", auc_roc(
        [f["y_ref_synthetic"] for f in filas if f["particion"] == "TEST" and f["es_evaluable_binario"]],
        [f["p_ensemble_raw"] for f in filas if f["particion"] == "TEST" and f["es_evaluable_binario"]],
    ))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
