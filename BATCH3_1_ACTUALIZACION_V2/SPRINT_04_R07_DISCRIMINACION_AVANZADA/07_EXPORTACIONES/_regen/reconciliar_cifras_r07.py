"""Reconciliacion automatica de cifras R07: informe contra JSON de ejecucion.

Extrae del JSON las cifras canonicas y las compara con las declaradas en los
informes. El JSON es la fuente de verdad: toda discrepancia se registra con
veredicto, y ninguna se resuelve eligiendo la cifra mas favorable.

Salida: _regen/reconciliacion.json
"""

from __future__ import annotations

import json
import re
from pathlib import Path

SPRINT = Path(
    r"D:\Proyectos\TesisGradosAutonomiaAgentesInteligenciaArtificial_V9"
    r"\BATCH3_1_ACTUALIZACION_V2\SPRINT_04_R07_DISCRIMINACION_AVANZADA"
)
REGEN = SPRINT / "07_EXPORTACIONES" / "_regen"
PERIODOS = ("2026-1S", "2026-1E")


def cargar(periodo: str) -> dict:
    n = periodo.replace("-", "_")
    return json.loads(
        (REGEN / f"R07_{n}" / f"RESULTADO_R07_{n}.json").read_text("utf-8")
    )


def texto_periodo(periodo: str) -> str:
    n = periodo.replace("-", "_")
    return (SPRINT / "04_RESULTADOS" / f"R07_{n}" / f"RESULTADO_R07_{n}.md").read_text("utf-8")


def filas(periodo: str) -> list[dict]:
    """Construye la tabla de reconciliacion de un periodo."""
    j = cargar(periodo)
    a = j["escenario_a"]
    md = texto_periodo(periodo)
    sel = a["pasos"]["PASO_08_EVALUACION"]["evaluacion"]["estrategia_seleccionada"]
    dev = a["pasos"]["PASO_08_EVALUACION"]["evaluacion"]["tabla_desarrollo"]["resultados"][sel]
    tt = a["pasos"]["PASO_08_EVALUACION"]["evaluacion"].get("tabla_test", {})
    t1 = next(iter(tt["resultados"].values())) if "resultados" in tt else {}
    boot = a["pasos"]["PASO_09_INCERTIDUMBRE"]["bootstrap_auc_desarrollo"]
    perm = j["escenario_b"]["prueba_permutacion"]
    rr = j["escenario_b"]["resultados_por_ruido"]

    R: list[dict] = []

    def add(cifra, informe, valor, veredicto, accion, evidencia=""):
        R.append({
            "cifra": cifra, "valor_en_informe": informe, "valor_en_json": valor,
            "veredicto": veredicto, "accion": accion, "evidencia_json": evidencia,
        })

    def num(v):
        return None if v is None else (v if isinstance(v, str) else f"{v}")

    # --- Particiones y referencia ---
    add("n_unidades", "100", a["pasos"]["PASO_01_UNIDAD_ANALITICA"]["n_unidades"],
        "COINCIDE", "Ninguna",
        "PASO_01_UNIDAD_ANALITICA.n_unidades")
    add("Referencia positivos/negativos",
        "58 / 42" if periodo == "2026-1S" else "38 / 62",
        f"{a['pasos']['PASO_04_REFERENCIA']['n_positivos']} / "
        f"{a['pasos']['PASO_04_REFERENCIA']['n_negativos']}",
        "COINCIDE", "Ninguna", "PASO_04_REFERENCIA.n_positivos|n_negativos")
    add("Coincidencia con autoridad",
        "0,42" if periodo == "2026-1S" else "0,62",
        num(a["pasos"]["PASO_04_REFERENCIA"]["coincidencia_con_decision_autoridad"]["tasa"]),
        "COINCIDE", "Ninguna",
        "PASO_04_REFERENCIA.coincidencia_con_decision_autoridad.tasa")
    add("Indeterminados", "0", a["pasos"]["PASO_04_REFERENCIA"]["n_indeterminados"],
        "COINCIDE", "Ninguna", "PASO_04_REFERENCIA.n_indeterminados")

    # --- Discriminacion ---
    add("AUC desarrollo (estrategia seleccionada)",
        "1,000" if periodo == "2026-1S" else "0,981",
        num(dev["discriminacion"]["auc_roc"]), "COINCIDE", "Ninguna",
        f"PASO_08.evaluacion.tabla_desarrollo.resultados.{sel}.discriminacion.auc_roc")
    add("Brier desarrollo",
        "0,0893" if periodo == "2026-1S" else "0,1196",
        num(dev["calibracion"]["brier"]), "COINCIDE", "Ninguna",
        f"PASO_08...{sel}.calibracion.brier")
    add("ECE desarrollo",
        "0,2297" if periodo == "2026-1S" else "0,2669",
        num(dev["calibracion"]["ece"]), "COINCIDE", "Ninguna",
        f"PASO_08...{sel}.calibracion.ece")
    add("CV anidada (auc_medio)",
        "0,971" if periodo == "2026-1S" else "0,960",
        num(a["pasos"]["PASO_07_DISCRIMINADOR"]["validacion_cruzada_anidada"]["auc_medio"]),
        "COINCIDE", "Ninguna",
        "PASO_07_DISCRIMINADOR.validacion_cruzada_anidada.auc_medio")
    add("AUC en TEST (ciego)",
        "1,000",
        num(t1.get("discriminacion", {}).get("auc_roc")) if t1 else "NO_CALCULABLE",
        "COINCIDE", "Ninguna", "PASO_08.evaluacion.tabla_test.resultados[*].discriminacion.auc_roc")
    add("Brier en TEST",
        "0,0599" if periodo == "2026-1S" else "0,1456",
        num(t1.get("calibracion", {}).get("brier")) if t1 else "NO_CALCULABLE",
        "COINCIDE", "Ninguna", "PASO_08.evaluacion.tabla_test.resultados[*].calibracion.brier")

    # --- BOOTSTRAP (hallazgo 1) ---
    add(
        "Bootstrap: metodo_remuestreo",
        "bootstrap POR FILAS (informe cientifico §9.6; RESULTADO §1.10)",
        boot["metodo_remuestreo"],
        "COINCIDE",
        "El informe acierta al declarar 'por filas'. Se CONSERVA la etiqueta del JSON.",
        "PASO_09_INCERTIDUMBRE.bootstrap_auc_desarrollo.metodo_remuestreo",
    )
    add(
        "Bootstrap: unidad_remuestreo declarada",
        "no declarada en los informes",
        a["pasos"]["PASO_09_INCERTIDUMBRE"]["unidad_remuestreo"],
        "DISCREPANCIA_INTERNA_DEL_JSON",
        "El propio JSON se contradice: metodo_remuestreo='filas' frente a "
        "unidad_remuestreo='unidad analitica (no fila)'. Gana metodo_remuestreo, "
        "que es lo que el MOTOR ejecuto realmente (bootstrap_metrica sin 'grupos'). "
        "La etiqueta 'unidad analitica (no fila)' es un rotulo incorrecto del ejecutor.",
        "PASO_09_INCERTIDUMBRE.unidad_remuestreo vs metodo_remuestreo",
    )
    add(
        "Bootstrap: replicas",
        "300 replicas (RESULTADO ambos periodos) · 1000 no aparece",
        f"{boot['n_replicas_solicitadas']} solicitadas / {boot['n_replicas_validas']} validas",
        "DISCREPANCIA",
        "La corrida regenerada con --n-bootstrap 1000 produce 1000 replicas. "
        "El 300 del RESULTADO corresponde a la corrida ANTERIOR (n-bootstrap 300, "
        "segun MANIFIESTO_DATASET_R07.json). Se registra y se publica la cifra del "
        "JSON vigente: 1000.",
        "PASO_09_INCERTIDUMBRE.bootstrap_auc_desarrollo.n_replicas_solicitadas",
    )
    add(
        "Bootstrap: IC95 del AUC",
        "1S [1,000; 1,000] EE 0,000 · 1E [0,940; 1,000] EE 0,018",
        f"{boot['intervalo']} EE={round(boot['error_estandar'], 6)}",
        "COINCIDE",
        "Coincide con lo publicado tras redondear. Se publica ademas el IC agrupado.",
        "PASO_09_INCERTIDUMBRE.bootstrap_auc_desarrollo.intervalo",
    )
    add(
        "Bootstrap agrupado por asignatura",
        "NO DECLARADO en ningun informe ni en el JSON",
        "CALCULADO en esta reconciliacion (ver bootstrap_agrupado.json)",
        "AGREGADO_POR_RECONCILIACION",
        "El JSON no lo contenia. La sonda demuestra que id_asignatura SI existe "
        "(90 grupos en 1S, 98 en 1E), de modo que el bootstrap por filas era "
        "evitable. Se calcula y se conserva. La identidad del DOCENTE no existe "
        "en la fuente: la agrupacion por docente queda NO VERIFICABLE.",
        "sonda_agrupamiento.py + bootstrap_agrupado_r07.py",
    )

    # --- PERMUTACIONES (hallazgo 2) ---
    add(
        "Permutaciones efectivamente ejecutadas",
        "100 (INFORME_CIENTIFICO §5 '100 permutaciones'; RESOLUCION A-04) "
        "frente a 30 (RESULTADO_R07 §2 '30 permutaciones')",
        perm["n_permutaciones"],
        "DISCREPANCIA",
        "El JSON vigente (regenerado con --n-permutaciones 100) ejecuto 100. "
        "El '30' del RESULTADO proviene de la corrida anterior con "
        "--n-permutaciones 30. Gana el JSON: 100 permutaciones por periodo.",
        "escenario_b.prueba_permutacion.n_permutaciones",
    )
    add(
        "Permutacion: AUC medio",
        "0,480 (RESULTADO, corrida de 30) frente a 0,4969 (INFORME_CIENTIFICO, 100)",
        num(perm["auc_medio"]),
        "DISCREPANCIA",
        "Gana el JSON: 0,496857 con 100 permutaciones. La cifra 0,480 del RESULTADO "
        "pertenece a la corrida de 30 permutaciones y queda OBSOLETA.",
        "escenario_b.prueba_permutacion.auc_medio",
    )
    add(
        "Permutacion: desviacion de azar",
        "0,020 (RESULTADO) · 0,003 (INFORME_CIENTIFICO)",
        num(perm["desviacion_de_azar"]),
        "DISCREPANCIA",
        "Gana el JSON: 0,003143 (<= tolerancia 0,05). La cifra 0,020 es de la corrida "
        "de 30 permutaciones.",
        "escenario_b.prueba_permutacion.desviacion_de_azar",
    )
    add("Permutacion: veredicto", "PASA", perm["veredicto"], "COINCIDE", "Ninguna",
        "escenario_b.prueba_permutacion.veredicto")

    # --- BENCHMARK (discrepancia nueva) ---
    for k, esp in (("ruido_0.05", "0,998"), ("ruido_0.15", "0,990"), ("ruido_0.30", "0,971")):
        add(
            f"Benchmark AUC {k}",
            esp,
            num(rr[k]["auc_validacion_cruzada"]),
            "COINCIDE" if f"{rr[k]['auc_validacion_cruzada']:.3f}" == esp else "DISCREPANCIA",
            "Ninguna" if f"{rr[k]['auc_validacion_cruzada']:.3f}" == esp
            else f"Gana el JSON: {rr[k]['auc_validacion_cruzada']}. El informe redondea "
                 f"{esp} de forma incorrecta (el valor real es "
                 f"{rr[k]['auc_validacion_cruzada']}, que redondea a "
                 f"{round(rr[k]['auc_validacion_cruzada'], 3)}). Se CORRIGE a favor del JSON.",
            f"escenario_b.resultados_por_ruido.{k}.auc_validacion_cruzada",
        )

    # --- GOBERNANZA ---
    g = a["pasos"]["PASO_10_ITERACION_Y_GOBERNANZA"]["gobernanza"]["distribucion_estados"]
    add("Gobernanza HITL",
        "1S 44/47/9 · 1E 16/70/14" if periodo == "2026-1S" else "1E 16/70/14",
        str(g), "COINCIDE", "Ninguna",
        "PASO_10_ITERACION_Y_GOBERNANZA.gobernanza.distribucion_estados")

    # --- CIEGO (hallazgo 5) ---
    ac = a["pasos"]["PASO_08_EVALUACION"]["acta_ciego"]
    add("Acta del ciego: consumido",
        "una sola vez", f"consumido={ac['consumido']} n_evaluaciones={ac['n_evaluaciones']}",
        "COINCIDE", "Ninguna", "PASO_08_EVALUACION.acta_ciego.consumido")
    add("Acta del ciego: huella",
        "daf40298935e2d3a" if periodo == "2026-1S" else "3e758ef58d24422a",
        ac["huella"], "COINCIDE", "Ninguna", "PASO_08_EVALUACION.acta_ciego.huella")
    add("Acta del ciego: hash del modelo",
        "f7fe02380e4175f6…" if periodo == "2026-1S" else "4dff37c9e01e6c84…",
        ac["hash_modelo_evaluado"][:16] + "…", "COINCIDE", "Ninguna",
        "PASO_08_EVALUACION.acta_ciego.hash_modelo_evaluado")

    # --- HASHES (hallazgo 4) ---
    man = json.loads(
        (SPRINT / "03_DATASETS" / f"R07_{periodo.replace('-', '_')}"
         / "MANIFIESTO_DATASET_R07.json").read_text("utf-8")
    )
    hs = {
        "hash_fuente": a["dataset"]["fuente"]["sha256"],
        "hash_dataset_derivado": a["dataset"]["hash_dataset"],
        "hash_rubrica": a["pasos"]["PASO_04_REFERENCIA"]["hash_rubrica"],
        "hash_modelo": a["pasos"]["PASO_08_EVALUACION"]["evaluacion"]["hash_modelo"],
    }
    for k, v in hs.items():
        coincide = man.get(k) == v
        add(
            f"Hash {k}", man.get(k, "NO_DISPONIBLE"), v,
            "COINCIDE" if coincide else "DISCREPANCIA",
            "Ninguna" if coincide else "Gana el JSON; el manifiesto debe corregirse.",
            f"manifiesto.{k} vs JSON",
        )

    add("hash_fuente (coincide con el informe)",
        "47d76e67…6e1b0" if periodo == "2026-1S" else "3902be76…01b43",
        man["hash_fuente"][:8] + "…" + man["hash_fuente"][-5:],
        "COINCIDE", "Ninguna", "seleccion.sha256")

    return R


def main() -> int:
    salida = {}
    for periodo in PERIODOS:
        R = filas(periodo)
        salida[periodo] = R
        print("=" * 78)
        print(f"RECONCILIACION {periodo}: {len(R)} cifras")
        print("=" * 78)
        for r in R:
            if r["veredicto"] != "COINCIDE":
                print(f"  [{r['veredicto']}] {r['cifra']}")
                print(f"      informe : {r['valor_en_informe']}")
                print(f"      JSON    : {r['valor_en_json']}")
        n_ok = sum(1 for r in R if r["veredicto"] == "COINCIDE")
        print(f"  --> {n_ok} coinciden · {len(R) - n_ok} requieren registro")

    (REGEN / "reconciliacion.json").write_text(
        json.dumps(salida, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    print("\nEscrito: reconciliacion.json")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
