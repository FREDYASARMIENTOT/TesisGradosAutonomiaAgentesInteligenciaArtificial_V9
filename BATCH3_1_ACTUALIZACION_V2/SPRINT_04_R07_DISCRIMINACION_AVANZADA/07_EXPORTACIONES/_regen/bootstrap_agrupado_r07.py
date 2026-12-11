"""Bootstrap agrupado por asignatura para R07, y series de las figuras.

Reconstruye exactamente la misma particion que el ejecutor (misma semilla, mismo
protocolo) y recalcula el bootstrap del AUC respetando la estructura de
agrupamiento por ``id_asignatura``.

Motivo cientifico. El JSON de ejecucion declara
``metodo_remuestreo = "filas"`` pero a la vez etiqueta el resultado como
``"unidad_remuestreo": "unidad analitica (no fila)"``. Ambas cosas no pueden ser
ciertas a la vez. La sonda de agrupamiento demuestra que ``id_asignatura`` SI
existe (90 grupos en 2026-1S y 98 en 2026-1E), de modo que el bootstrap por filas
es indebidamente optimista y debe recalcularse por grupos.

NO se inventa la agrupacion: se usa ``id_asignatura``, que es un identificador
real de la fuente. La identidad del DOCENTE no existe (la fuente solo informa el
conteo ``n_docentes_distintos``), y esa limitacion se declara en lugar de
fabricarse.

Escribe unicamente en 06_GRAFICAS y en _regen. No toca la fuente ni el motor.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

APP = Path(
    r"D:\Proyectos\TesisGradosAutonomiaAgentesInteligenciaArtificial_V9"
    r"\PLATAFORMA_VALIDACION_EXPERIMENTAL_TESIS"
)
SPRINT = APP.parent / "BATCH3_1_ACTUALIZACION_V2" / "SPRINT_04_R07_DISCRIMINACION_AVANZADA"
REGEN = SPRINT / "07_EXPORTACIONES" / "_regen"

sys.path.insert(0, str(APP))
sys.path.insert(0, str(APP / "scripts"))

import ejecutar_r07 as E  # noqa: E402
from app.services.r07_adaptador import adaptar_unidad  # noqa: E402
from engines.r07.discriminador import (  # noqa: E402
    ajustar_modelo_final,
    comparar_estrategias,
    predecir,
)
from engines.r07.evaluacion import tabla_referencias  # noqa: E402
from engines.r07.jueces_r07 import JUECES, analizar_jueces, ejecutar_jueces  # noqa: E402
from engines.r07.oraculo import construir_referencia_r07  # noqa: E402
from engines.r07.protocolo import (  # noqa: E402
    _auc_simple,
    particionar_estratificado,
)
from engines.statistics.uncertainty import bootstrap_metrica  # noqa: E402

PERIODOS = ("2026-1S", "2026-1E")
N_BOOTSTRAP = 1000


def reconstruir(periodo: str) -> dict:
    """Reconstruye particiones, modelo, predicciones y grupos de una corrida."""
    seleccion, meta = E.seleccionar_unidades(periodo, 100, E.SEMILLA)

    unidades, evidencias = [], {}
    for uid, campos in seleccion:
        u, evs = adaptar_unidad(
            uid, campos,
            periodo=campos.get("periodo") or periodo,
            id_asignatura=campos.get("id_asignatura") or "",
            grupo=campos.get("grupo") or "",
        )
        unidades.append(u)
        evidencias[uid] = evs

    ids = [u.unidad_id for u in unidades]

    # --- Referencia (etapa 4) ---------------------------------------------
    refs = {
        u.unidad_id: construir_referencia_r07(
            evidencias.get(u.unidad_id, ()), unidad_id=u.unidad_id
        )
        for u in unidades
    }
    y_ref = {k: v.valor_binario for k, v in refs.items()}

    # --- Jueces (etapa 5) -------------------------------------------------
    juicios = {j: [] for j in JUECES}
    for u in unidades:
        res = ejecutar_jueces(u.unidad_id, evidencias.get(u.unidad_id, ()))
        for j, ju in res.items():
            juicios[j].append(ju)
    analisis_j = analizar_jueces(juicios, y_ref)

    # --- Particiones (etapa 6) --------------------------------------------
    particiones = particionar_estratificado(
        ids, [y_ref[u] for u in ids], semilla=E.SEMILLA
    )

    # --- Discriminador (etapa 7) ------------------------------------------
    X = np.array(
        [[juicios[j][i].probabilidad for j in JUECES] for i in range(len(ids))],
        dtype=float,
    )
    y_arr = np.array([y_ref[u] for u in ids], dtype=int)
    idx_tr = [ids.index(u) for u in particiones["particiones"]["TRAIN"]["unidades"]]
    idx_va = [ids.index(u) for u in particiones["particiones"]["VALIDATION"]["unidades"]]
    idx_te = [ids.index(u) for u in particiones["particiones"]["TEST"]["unidades"]]
    idx_dev = idx_tr + idx_va

    X_dev, y_dev = X[idx_dev], y_arr[idx_dev]
    comparacion = comparar_estrategias(X_dev, y_dev, list(JUECES), semilla=E.SEMILLA)
    sel = comparacion["estrategia_seleccionada"]

    mod = ajustar_modelo_final(
        sel, X_dev, y_dev, list(JUECES),
        parametros=comparacion["resultados"][sel]["parametros"],
        semilla=E.SEMILLA,
    )
    p_dev = predecir(mod, X_dev, list(JUECES))
    p_te = predecir(mod, X[idx_te], list(JUECES))

    # --- Grupos reales por unidad analitica --------------------------------
    grupo_por_uid = {u.unidad_id: u.id_asignatura for u in unidades}
    grupos = [grupo_por_uid[ids[i]] for i in idx_dev]

    return {
        "periodo": periodo,
        "meta": meta,
        "ids": ids,
        "unidades": unidades,
        "y_ref": y_ref,
        "refs": refs,
        "juicios": juicios,
        "analisis_j": analisis_j,
        "particiones": particiones,
        "comparacion": comparacion,
        "estrategia": sel,
        "modelo": mod,
        "X": X,
        "y_arr": y_arr,
        "idx_tr": idx_tr,
        "idx_va": idx_va,
        "idx_te": idx_te,
        "idx_dev": idx_dev,
        "X_dev": X_dev,
        "y_dev": y_dev,
        "p_dev": p_dev,
        "p_te": p_te,
        "grupos": grupos,
        "X_te": X[idx_te],
        "y_te": y_arr[idx_te],
    }


def bootstrap_de(r: dict) -> dict:
    """Calcula bootstrap por filas y por grupos para el AUC de desarrollo."""
    y_dev, p_dev, grupos = r["y_dev"], r["p_dev"], r["grupos"]

    def estadistico(ix: np.ndarray) -> float | None:
        yy = y_dev[ix]
        if len(np.unique(yy)) < 2:
            return None
        return _auc_simple(yy, p_dev[ix])

    filas = bootstrap_metrica(
        estadistico, n=len(y_dev), n_replicas=N_BOOTSTRAP, semilla=E.SEMILLA
    )
    grp = bootstrap_metrica(
        estadistico, grupos=grupos, n_replicas=N_BOOTSTRAP, semilla=E.SEMILLA
    )

    # Ancho de intervalo: medida directa del optimismo del remuestreo por filas.
    def ancho(b: dict) -> float | None:
        ic = b.get("intervalo")
        return None if not ic else round(float(ic[1]) - float(ic[0]), 6)

    return {
        "filas": filas,
        "grupos": grp,
        "ancho_filas": ancho(filas),
        "ancho_grupos": ancho(grp),
        "n_grupos": len(set(grupos)),
        "n_unidades_desarrollo": int(len(y_dev)),
        "grupos_con_mas_de_una_unidad": int(
            sum(1 for g, n in __import__("collections").Counter(grupos).items() if n > 1)
        ),
    }


def main() -> int:
    REGEN.mkdir(parents=True, exist_ok=True)
    salida = {}
    for periodo in PERIODOS:
        print("=" * 72)
        print(f"RECONSTRUCCION {periodo}")
        print("=" * 72)
        r = reconstruir(periodo)
        print(f"  particion huella : {r['particiones']['huella']}")
        print(f"  estrategia       : {r['estrategia']}")
        print(f"  n_dev={len(r['idx_dev'])} n_te={len(r['idx_te'])}")

        b = bootstrap_de(r)
        print(f"  bootstrap filas  : IC={b['filas'].get('intervalo')} "
              f"EE={b['filas'].get('error_estandar'):.6f} ancho={b['ancho_filas']}")
        print(f"  bootstrap grupos : IC={b['grupos'].get('intervalo')} "
              f"EE={b['grupos'].get('error_estandar'):.6f} ancho={b['ancho_grupos']}")
        print(f"  n_grupos={b['n_grupos']} grupos>1 unidad="
              f"{b['grupos_con_mas_de_una_unidad']}")

        # Verificacion de la reproduccion contra el JSON regenerado.
        js = json.loads(
            (REGEN / f"R07_{periodo.replace('-', '_')}"
                     / f"RESULTADO_R07_{periodo.replace('-', '_')}.json").read_text("utf-8")
        )
        h_json = js["escenario_a"]["pasos"]["PASO_06_PARTICIONES"]["particiones"]["huella"]
        p_json = js["escenario_a"]["pasos"]["PASO_09_INCERTIDUMBRE"]["bootstrap_auc_desarrollo"]
        print(f"  huella JSON={h_json[:16]}  coincide={h_json == r['particiones']['huella']}")
        print(f"  IC filas JSON={p_json['intervalo']} coincide="
              f"{[round(float(x), 12) for x in p_json['intervalo']] == [round(float(x), 12) for x in b['filas']['intervalo']]}")

        salida[periodo] = {
            "particion_huella": r["particiones"]["huella"],
            "huella_coincide_con_json": h_json == r["particiones"]["huella"],
            "estrategia": r["estrategia"],
            "n_desarrollo": int(len(r["idx_dev"])),
            "n_test": int(len(r["idx_te"])),
            "bootstrap": b,
        }

    (REGEN / "bootstrap_agrupado.json").write_text(
        json.dumps(salida, indent=2, ensure_ascii=False, default=str), encoding="utf-8"
    )
    print("\nEscrito: bootstrap_agrupado.json")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
