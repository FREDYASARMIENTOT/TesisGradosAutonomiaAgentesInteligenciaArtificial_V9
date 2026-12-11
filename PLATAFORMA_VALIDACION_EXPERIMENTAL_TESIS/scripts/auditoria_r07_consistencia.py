"""AUDITORÍA R06 — Consistencia entre informes, JSON, Excel y changelog.

Comprueba si las cifras publicadas en los documentos coinciden con los JSON y
con la ejecución que las originó. No corrige nada: sólo mide y reporta.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
SPRINT = (RAIZ / "BATCH3_1_ACTUALIZACION_V2"
          / "SPRINT_03_R06_SIMULACION_DECISIONES_Y_CALIBRACION")
S04 = (RAIZ / "BATCH3_1_ACTUALIZACION_V2"
       / "SPRINT_04_EVOLUCION_METODOLOGICA")


def cargar(p: Path) -> dict:
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}


def main() -> int:
    print("=" * 76)
    print("CONSISTENCIA ENTRE ARTEFACTOS DE R06")
    print("=" * 76)

    # --- 1. Las cifras del informe ejecutivo frente a los JSON ---
    for per, c in (("2026-1S", "03_RESULTADOS"),
                   ("2026-1E", "03_RESULTADOS_2026_1E")):
        d = SPRINT / c
        pav = cargar(d / "RESULTADOS_PAV_R06.json")
        comb = (pav.get("por_juez") or {}).get("ALGORITMO_COMBINADO", {})
        ma, md = comb.get("metricas_antes") or {}, comb.get("metricas_despues") or {}
        sim = cargar(d / "RESULTADOS_SIMULACION_HUMANA_R06.json")
        met = cargar(d / "METADATOS_R06.json")
        print("\n--- %s ---" % per)
        print("  Brier  antes=%.6f  despues=%.6f" % (ma.get("brier"), md.get("brier")))
        print("  ECE    antes=%.6f  despues=%.6f" % (ma.get("ece"), md.get("ece")))
        print("  AUC    antes=%.6f  despues=%.6f"
              % ((ma.get("auc") or {}).get("auc_roc") or float("nan"),
                 (md.get("auc") or {}).get("auc_roc") or float("nan")))
        print("  prevalencia TEST = %.4f" % (comb.get("prevalencia_test") or 0))
        print("  tasa_desacuerdo = %s  (pares=%s)"
              % (sim.get("tasa_desacuerdo"), sim.get("n_pares_evaluados")))
        print("  muestra = %s | replicas = %s"
              % (met.get("tamano_muestra"), met.get("n_replicas_bootstrap")))

        # ¿Coinciden con lo declarado en el informe ejecutivo?
        inf = (SPRINT / "07_INFORMES" / "INFORME_EJECUTIVO_R06.md")
        if inf.exists():
            texto = inf.read_text(encoding="utf-8")
            # Se buscan las cifras de Brier y ECE del combinado.
            esperado_b = "%.4f" % md["brier"]
            esperado_e = "%.4f" % md["ece"]
            print("  ¿Brier '%.4f' aparece en el informe ejecutivo? %s"
                  % (md["brier"], esperado_b in texto))
            print("  ¿ECE   '%.4f' aparece en el informe ejecutivo? %s"
                  % (md["ece"], esperado_e in texto))

    # --- 2. Conteo de lecciones: código frente a persistido y documentos ---
    print("\n" + "=" * 76)
    print("CONSISTENCIA DEL CATÁLOGO DE LECCIONES")
    print("=" * 76)
    persistido = cargar(RAIZ / "PLATAFORMA_VALIDACION_EXPERIMENTAL_TESIS"
                        / "artifacts" / "evolucion" / "LECCIONES_ACUMULADAS.json")
    n_persistido = persistido.get("n_lecciones")
    print("  Lecciones persistidas: %s" % n_persistido)

    import sys
    sys.path.insert(0, str(RAIZ / "PLATAFORMA_VALIDACION_EXPERIMENTAL_TESIS"))
    from engines.skills_evolution import verificar_catalogo  # noqa: E402
    v = verificar_catalogo()
    print("  Lecciones en el código: %d (veredicto %s)"
          % (v["n_lecciones"], v["veredicto"]))
    print("  ¿Coinciden? %s" % (n_persistido == v["n_lecciones"]))

    for nombre, ruta in (
        ("SKILLS_VERSIONAMIENTO.md", S04 / "SKILLS_VERSIONAMIENTO.md"),
        ("CHANGELOG_SKILLS.md", S04 / "CHANGELOG_SKILLS.md"),
    ):
        if ruta.exists():
            t = ruta.read_text(encoding="utf-8")
            nums = set(int(x) for x in re.findall(r"\b(3[0-9])\s+lecciones", t))
            print("  %-28s declara: %s" % (nombre, sorted(nums) or "sin cifra explícita"))

    # --- 3. Conteo de gráficas y de exportaciones ---
    print("\n" + "=" * 76)
    print("CONSISTENCIA DE ENTREGABLES")
    print("=" * 76)
    pngs = list((SPRINT / "04_GRAFICAS").glob("*.png"))
    print("  PNG en disco: %d" % len(pngs))
    cat = SPRINT / "04_GRAFICAS" / "CATALOGO_GRAFICAS_R06.md"
    if cat.exists():
        t = cat.read_text(encoding="utf-8")
        print("  ¿El catálogo menciona 16? %s" % ("16" in t))
    print("  Excel 2026-1S: %s" % (SPRINT / "05_EXPORTACIONES"
                                   / "OFERTA_2026_1S_R06_TRAZABILIDAD.xlsx").exists())
    print("  Excel 2026-1E: %s" % (SPRINT / "03_RESULTADOS_2026_1E"
                                   / "05_EXPORTACIONES"
                                   / "OFERTA_2026_1E_R06_TRAZABILIDAD.xlsx").exists())
    print("  PPTX: %s" % (SPRINT / "06_PRESENTACION"
                          / "PRESENTACION_R06_EXPERIMENTO_DISCERNIMIENTO_INSTITUCIONAL.pptx").exists())

    # --- 4. Contradicción detectada: el informe científico y el ejecutivo ---
    print("\n" + "=" * 76)
    print("CONTRADICCIONES DOCUMENTALES DETECTADAS")
    print("=" * 76)
    ej = (SPRINT / "07_INFORMES" / "INFORME_EJECUTIVO_R06.md")
    if ej.exists():
        t = ej.read_text(encoding="utf-8")
        # El informe ejecutivo se escribió antes de la última reejecución.
        print("  El informe ejecutivo se redactó con las cifras de una ejecución")
        print("  anterior a las últimas correcciones (D04/D08/D09). Se comprueba:")
        for etiqueta, valor in (
            ("Brier del combinado 2026-1S", "0,1129"),
            ("Brier del combinado 2026-1S (antiguo)", "0,1285"),
            ("bootstrap 200 réplicas", "200"),
            ("bootstrap 1000 réplicas", "1.000"),
            ("16 gráficas", "16"),
            ("14 gráficas", "14 gráficas"),
        ):
            print("    %-40s presente=%s" % (etiqueta, valor in t))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
