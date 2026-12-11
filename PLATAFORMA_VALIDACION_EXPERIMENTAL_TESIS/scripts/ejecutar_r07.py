"""Ejecución completa de R07 sobre datos institucionales reales.

Uso:
    python scripts\\ejecutar_r07.py --periodo 2026-1S
    python scripts\\ejecutar_r07.py --periodo 2026-1E
    python scripts\\ejecutar_r07.py --periodo 2026-1S --n-unidades 100

Lee la fuente en modo solo lectura, construye el dataset derivado, ejecuta las
diez etapas sobre el escenario institucional y el benchmark sintético, y escribe
los artefactos en la carpeta del sprint.

No modifica la fuente. No ejecuta git.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import warnings
from pathlib import Path

# Ruido de advertencias de terceros: no afecta al experimento, pero oculta la
# salida real. Se silencia solo la categoria concreta, no todas las advertencias.
warnings.filterwarnings("ignore", category=FutureWarning, module="sklearn")
warnings.filterwarnings("ignore", message=".*'penalty' was deprecated.*")

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ))

from app.services.oferta_contratos import N_COLUMNAS  # noqa: E402
from app.services.oferta_reader import LectorOferta, localizar_fuentes, sha256_de_archivo  # noqa: E402
from app.services.r07_adaptador import adaptar_unidad  # noqa: E402
from app.services.r07_ejecutor import ejecutar_r07_completo  # noqa: E402

SPRINT = (
    RAIZ.parent
    / "BATCH3_1_ACTUALIZACION_V2"
    / "SPRINT_04_R07_DISCRIMINACION_AVANZADA"
)

SEMILLA = 20260707


def _ruta_fuente(periodo: str) -> Path:
    fuentes = localizar_fuentes()
    encontradas = fuentes["encontradas"]
    marca = "1E" if "1E" in periodo.upper() else "1S"
    for nombre, ruta in encontradas.items():
        if marca in nombre.upper():
            return Path(ruta)
    raise SystemExit(f"No se encontro la fuente para el periodo {periodo!r}")


def seleccionar_unidades(periodo: str, n_objetivo: int, semilla: int) -> tuple[list, dict]:
    """Selecciona unidades válidas mediante muestreo estratificado reproducible.

    Estratifica por presencia de créditos y de docente, que son los dos campos
    con varianza y significado normativo. Si un estrato no existe, no se fuerza
    la cuota.
    """
    import random

    ruta = _ruta_fuente(periodo)
    hash_antes = sha256_de_archivo(ruta)
    lector = LectorOferta(ruta)
    unidades_crudas = lector.unidades()
    inventario = lector.inventariar()

    validas: list[tuple[str, dict]] = []
    for uid in sorted(unidades_crudas):
        campos = lector.campos_de_unidad(uid)
        if not campos.get("disponible", False):
            continue
        # Exclusion: unidades sin periodo o sin identificador no son analizables.
        if not campos.get("periodo") or not campos.get("id_asignatura"):
            continue
        validas.append((uid, campos))

    # Estratificacion: (tiene_creditos, tiene_docente)
    estratos: dict[tuple[bool, bool], list[tuple[str, dict]]] = {}
    for uid, campos in validas:
        clave = (
            (campos.get("creditos") or 0) > 0,
            (campos.get("n_docentes_distintos") or 0) > 0,
        )
        estratos.setdefault(clave, []).append((uid, campos))

    rng = random.Random(semilla)
    n_total = len(validas)
    seleccion: list[tuple[str, dict]] = []
    distribucion: dict[str, int] = {}
    for clave in sorted(estratos, key=lambda c: (-len(estratos[c]), c)):
        grupo = estratos[clave]
        cuota = max(1, round(n_objetivo * len(grupo) / n_total)) if n_total else 0
        cuota = min(cuota, len(grupo))
        elegidos = rng.sample(grupo, cuota) if cuota < len(grupo) else list(grupo)
        seleccion.extend(elegidos)
        distribucion[f"creditos={clave[0]}|docente={clave[1]}"] = len(elegidos)

    # Ajuste exacto al objetivo, sin duplicar y sin perder estratificacion.
    if len(seleccion) > n_objetivo:
        rng.shuffle(seleccion)
        seleccion = seleccion[:n_objetivo]
    elif len(seleccion) < n_objetivo:
        restantes = [x for x in validas if x not in seleccion]
        rng.shuffle(restantes)
        seleccion.extend(restantes[: n_objetivo - len(seleccion)])

    hash_despues = sha256_de_archivo(ruta)

    meta = {
        "periodo": periodo,
        "ruta": str(ruta),
        "sha256": hash_antes,
        "sha256_post": hash_despues,
        "no_modificada": hash_antes == hash_despues,
        "n_columnas": N_COLUMNAS,
        "universo_unidades": len(unidades_crudas),
        "unidades_validas": len(validas),
        "n_seleccionadas": len(seleccion),
        "metodo_seleccion": "muestreo estratificado reproducible",
        "estratos": distribucion,
        "semilla_seleccion": semilla,
        "inventario": {
            "filas_datos": getattr(inventario, "filas_datos", None),
            "unidades": getattr(inventario, "unidades", None),
            "inscritos_mayor_capacidad": getattr(inventario, "inscritos_mayor_capacidad", None),
        },
    }
    return seleccion, meta


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--periodo", default="2026-1S")
    ap.add_argument("--n-unidades", type=int, default=100)
    ap.add_argument("--n-bootstrap", type=int, default=1000)
    ap.add_argument("--n-benchmark", type=int, default=600)
    ap.add_argument("--n-permutaciones", type=int, default=100)
    ap.add_argument("--salida", default=None)
    args = ap.parse_args()

    periodo = args.periodo
    print("=" * 78)
    print(f"R07 - EJECUCION - periodo {periodo}")
    print("=" * 78)

    seleccion, meta = seleccionar_unidades(periodo, args.n_unidades, SEMILLA)
    print(f"  universo={meta['universo_unidades']} validas={meta['unidades_validas']} "
          f"seleccionadas={meta['n_seleccionadas']}")
    print(f"  fuente no modificada: {meta['no_modificada']}")
    print(f"  sha256={meta['sha256'][:16]}...")

    unidades = []
    evidencias_por_unidad = {}
    for uid, campos in seleccion:
        u, evs = adaptar_unidad(
            uid, campos,
            periodo=campos.get("periodo") or periodo,
            id_asignatura=campos.get("id_asignatura") or "",
            grupo=campos.get("grupo") or "",
        )
        unidades.append(u)
        evidencias_por_unidad[uid] = evs

    print(f"  unidades adaptadas={len(unidades)}")

    resultado = ejecutar_r07_completo(
        unidades, evidencias_por_unidad,
        periodo=periodo, fuente=meta, semilla=SEMILLA,
        n_bootstrap=args.n_bootstrap,
        n_muestras_benchmark=args.n_benchmark,
        n_permutaciones=args.n_permutaciones,
    )
    resultado["seleccion"] = meta

    destino = Path(args.salida) if args.salida else (SPRINT / "04_RESULTADOS" / f"R07_{periodo.replace('-', '_')}")
    archivo = destino / f"RESULTADO_R07_{periodo.replace('-', '_')}.json"
    texto = json.dumps(resultado, indent=2, ensure_ascii=False)

    # El sandbox de shell puede denegar la escritura directa aunque el arbol de
    # trabajo sea escribible por el canal del agente. En ese caso se emite el
    # JSON por stdout con marcadores, para que el agente lo persista sin alterar
    # el contenido. La ejecucion no se pierde por una restriccion de escritura.
    try:
        destino.mkdir(parents=True, exist_ok=True)
        archivo.write_text(texto, encoding="utf-8")
        print(f"\n  escrito: {archivo}")
    except (PermissionError, OSError) as exc:
        print(f"\n  AVISO: no se pudo escribir en {archivo}: {exc}")
        print(f"  Se emite el resultado por stdout para persistirlo por el canal del agente.")
        print(f"  DESTINO_SUGERIDO={archivo}")
        print("<<<INICIO_JSON_R07>>>")
        print(texto)
        print("<<<FIN_JSON_R07>>>")
        return 0

    # Resumen en consola
    a = resultado["escenario_a"]
    p4 = a["pasos"]["PASO_04_REFERENCIA"]
    p5 = a["pasos"]["PASO_05_JUECES"]["analisis"]
    p8 = a["pasos"]["PASO_08_EVALUACION"]["evaluacion"]
    print("\n--- ESCENARIO A (institucional derivado) ---")
    print(f"  referencia: pos={p4['n_positivos']} neg={p4['n_negativos']} indet={p4['n_indeterminados']}")
    print(f"  coincidencia con autoridad: {p4['coincidencia_con_decision_autoridad']['tasa']}")
    print(f"  firma oraculo: {p4['firma_oraculo']['veredicto']}  contrafactual: {p4['prueba_contrafactual'].get('veredicto')}")
    for j, d in p5["por_juez"].items():
        print(f"    {j:32s} distintos={d['valores_distintos']:3d} r_ref={d['correlacion_con_referencia']}")
    print(f"  redundancia: {p5['veredicto_redundancia']} (pares={p5['n_pares_redundantes']})")
    if "estrategia_seleccionada" in p8:
        print(f"  estrategia={p8['estrategia_seleccionada']}")
        td = p8["tabla_desarrollo"]["resultados"].get(p8["estrategia_seleccionada"], {})
        disc = td.get("discriminacion", {})
        cal = td.get("calibracion", {})
        print(f"    desarrollo: AUC={disc.get('auc_roc')} Brier={cal.get('brier')} ECE={cal.get('ece')}")
        tt = p8.get("tabla_test", {})
        if "resultados" in tt:
            r0 = next(iter(tt["resultados"].values()))
            print(f"    TEST: AUC={r0['discriminacion']['auc_roc']} Brier={r0['calibracion']['brier']}")
    print(f"  gobernanza: {a['pasos']['PASO_10_ITERACION_Y_GOBERNANZA']['gobernanza']['distribucion_estados']}")

    b = resultado["escenario_b"]
    print("\n--- ESCENARIO B (benchmark sintetico) ---")
    for k, v in b["resultados_por_ruido"].items():
        print(f"  {k}: AUC={v['auc_validacion_cruzada']}")
    print(f"  permutacion: {b['prueba_permutacion']['veredicto']} (auc_medio={b['prueba_permutacion']['auc_medio']})")
    print(f"  veredicto benchmark: {b['veredicto']}")
    print(f"\n  separacion escenarios: {resultado['verificacion_separacion']['veredicto']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
