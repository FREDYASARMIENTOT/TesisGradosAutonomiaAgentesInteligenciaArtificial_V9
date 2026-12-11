"""Verificacion de la presentacion academica de discernimiento institucional.

Comprueba:
    * que todas las diapositivas abren y tienen contenido;
    * que ninguna caja de texto desborda su diapositiva;
    * que las formulas clave estan presentes;
    * que las graficas estan insertadas;
    * que hay notas del presentador en todas;
    * que el PPTX y el PDF coinciden en numero de diapositivas.

Uso:
    python scripts/verificar_presentacion_discernimiento.py
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
DIR = (
    RAIZ.parent
    / "BATCH3_1_ACTUALIZACION_V2"
    / "SPRINT_05_R08_DISCERNIMIENTO_SINTETICO"
    / "10_PRESENTACION"
)
PPTX = DIR / "PRESENTACION_DISCERNIMIENTO_INSTITUCIONAL.pptx"
PDF = DIR / "PRESENTACION_DISCERNIMIENTO_INSTITUCIONAL.pdf"

ANCHO_PULGADAS = 13.333
ALTO_PULGADAS = 7.5

# Formula o concepto que debe aparecer en cada diapositiva.
CONTENIDO_ESPERADO = {
    1: ["Discernimiento artificial", "Director de tesis de grado", "Fabián Sánchez"],
    2: ["REGISTRO DE DATOS", "CONTENIDO INTERPRETADO"],
    3: ["DISCERNIMIENTO ARTIFICIAL", "APROBACIÓN INSTITUCIONAL", "Qué emula el algoritmo"],
    4: ["DOCUMENTADO", "RELATADO", "NO CONFIRMADO"],
    5: ["u_i = ", "UNIDADES", "REGISTROS_ORIGEN", "RELACIONES", "EVIDENCIAS", "DECISIONES"],
    6: ["Coordinación", "Secretaría Académica", "Registro y Control", "Autoridad académica"],
    7: ["Definir la unidad", "Construir la cadena", "Calibrar mediante PAV"],
    8: ["BUCLES DE PROCESAMIENTO", "BUCLES DE APRENDIZAJE", "BUCLES DE EVALUACIÓN",
        "UNIDAD DE ANÁLISIS", "GOBERNANZA Y DECISIÓN", "ciclo metodológico"],
    9: ["Técnicas y algoritmos", "Bucles internos", "Pool Adjacent Violators",
        "19 bloques", "Ensemble (5–6)"],
    10: ["A-IA", "H-SIM", "0,7941", "0,5000", "NO discrimina"],
    11: ["EJECUTADO", "PROPUESTO", "paralelo", "encadenada", "F1", "F5"],
    12: ["EVALUADOR A", "EVALUADOR B", "INDETERMINADO", "Y_ref_sintética"],
    13: ["p_raw", "F1", "F5", "OBJETIVO DE PREDICCIÓN COMÚN"],
    14: ["p_raw", "p_modelo", "p_calibrada", "p_decisión", "0,71628", "0,27181"],
    15: ["p_raw = (p₁ … p₅)", "p_calibrada = g(p_modelo)",
         "Hallazgo que debe quedar visible", "0,7941 a 0,7174"],
    16: ["TRAIN", "VALIDATION", "TEST", "Regresión isotónica", "NO es inyectivo"],
    17: ["CALIBRACIÓN", "INCERTIDUMBRE", "DEL JUEZ", "DE LA MÉTRICA"],
    18: ["CORP", "MCB", "DSC", "UNC"],
    19: ["584", "180", "[0,6888 · 0,7478]"],
    20: ["APOYAR PUBLICACIÓN", "REQUIERE REVISIÓN HUMANA", "INOPERANTE"],
    21: ["PAV", "LOO", "CORP", "Bootstrap", "Calibra", "Acota"],
    22: ["DISCERNIMIENTO DE CONTENIDO", "MUNDO SINTÉTICO", "AGREGADOR",
         "ORÁCULO INDEPENDIENTE", "NO lo alimenta"],
    23: ["1 · Preparación y estructura", "2 · Juicio y combinación",
         "3 · Validación y calibración", "4 · Evaluación e incertidumbre",
         "Discriminación", "No confundir", "se explica ANTES de usarlo"],
    24: ["1950 · Brier Score", "1955 · PAV", "1979 · Bootstrap", "2021 · CORP",
         "Efron", "Setenta años"],
    25: ["AUC-ROC", "Receiver Operating Characteristic", "0,50 equivale al azar",
         "Hanley y McNeil", "NO dice si una probabilidad"],
    26: ["ECE", "Expected Calibration Error", "Naeini", "Guo",
         "constante trivial tiene mejor ECE"],
    27: ["Brier Score", "BS = (1/n)", "Murphy", "MCB", "DSC", "UNC",
         "Se desea BAJA"],
    28: ["Pool-Adjacent-Violators", "1 · Ordenar", "2 · Detectar violaciones",
         "3 · Fusionar", "Ayer y colegas (1955)", "1.685 casos"],
    29: ["CORP", "Dimitriadis", "Estable", "Óptimo", "Reproducible",
         "Inferencial", "Relación con PAV"],
    30: ["Efron, 1979", "Remuestrear GRUPOS COMPLETOS", "AGRUPADO",
         "NO es validación externa", "584 grupos"],
    31: ["LOO", "Stone", "1974", "deja UNA unidad fuera",
         "LOO por filas no es suficiente", "NO tiene cifras propias"],
    32: ["PAV", "LOO", "CORP", "Bootstrap", "¿Cómo ajustar la probabilidad?",
         "¿Cuánto varía la métrica?", "Qué se ejecutó realmente"],
    33: ["Brier, G. W. (1950)", "Efron, B. (1979)", "Hanley",
         "Dimitriadis", "Ampliación histórica"],
    34: ["0,7941", "0,7174", "0,7030", "NO se alcanza"],
    35: ["Proceso humano", "Preguntas", "referencia humana independiente"],
}
GRAFICAS_ESPERADAS = {16: 1, 18: 1}


def _texto_formas(slide) -> str:
    partes: list[str] = []
    for forma in slide.shapes:
        if forma.has_text_frame:
            partes.append(forma.text_frame.text)
    return "\n".join(partes)


def verificar() -> dict:
    from pptx import Presentation
    from pptx.util import Emu

    if not PPTX.exists():
        return {"error": f"No existe el PPTX: {PPTX}"}

    prs = Presentation(PPTX)
    n_slides = len(prs.slides)
    problemas: list[dict] = []
    avisos: list[dict] = []
    resumen_diapositivas: list[dict] = []

    for i, slide in enumerate(prs.slides, start=1):
        texto = _texto_formas(slide)
        n_graficas = sum(
            1 for forma in slide.shapes if forma.shape_type == 13  # PICTURE
        )
        tiene_notas = bool(slide.notes_slide.notes_text_frame.text.strip())

        # --- Desbordes ---
        desbordes = []
        for forma in slide.shapes:
            try:
                izq = Emu(forma.left).inches
                arr = Emu(forma.top).inches
                anc = Emu(forma.width).inches
                alt = Emu(forma.height).inches
            except (TypeError, ValueError):
                continue
            if izq < -0.02 or arr < -0.02:
                desbordes.append(f"forma fuera por origen ({izq:.2f}, {arr:.2f})")
            if izq + anc > ANCHO_PULGADAS + 0.05:
                desbordes.append(
                    f"forma excede el ancho: {izq + anc:.2f} > {ANCHO_PULGADAS}"
                )
            if arr + alt > ALTO_PULGADAS + 0.05:
                desbordes.append(
                    f"forma excede el alto: {arr + alt:.2f} > {ALTO_PULGADAS}"
                )

        # --- Solapamiento entre cajas DE TEXTO ---
        # Dos cajas de texto que comparten region producen texto montado, que es un
        # defecto de legibilidad. La verificacion es geometrica y no depende de mirar
        # la diapositiva.
        cajas_texto = []
        for forma in slide.shapes:
            if not forma.has_text_frame or not forma.text_frame.text.strip():
                continue
            try:
                cajas_texto.append((
                    Emu(forma.left).inches, Emu(forma.top).inches,
                    Emu(forma.width).inches, Emu(forma.height).inches,
                    forma.text_frame.text.replace("\n", " | ")[:44],
                ))
            except (TypeError, ValueError):
                continue
        for a_i in range(len(cajas_texto)):
            for b_i in range(a_i + 1, len(cajas_texto)):
                a, b = cajas_texto[a_i], cajas_texto[b_i]
                sol_x = min(a[0] + a[2], b[0] + b[2]) - max(a[0], b[0])
                sol_y = min(a[1] + a[3], b[1] + b[3]) - max(a[1], b[1])
                # Umbral de tolerancia: cajas ADYACENTES cuyos marcos se tocan en una
                # franja de menos de 0,12 pulgadas no producen texto montado visible;
                # el texto interior respeta su propio margen. Por debajo de ese umbral
                # el reporte seria ruido y ocultaria los solapamientos reales.
                if sol_x > 0.12 and sol_y > 0.12:
                    desbordes.append(
                        f"texto montado ({sol_x:.2f}x{sol_y:.2f}): "
                        f"[{a[4][:30]}] <-> [{b[4][:30]}]"
                    )

        # --- Contenido esperado ---
        # La comparacion es insensible a mayusculas: una diferencia de capitalizacion
        # no es un defecto de contenido y no debe producir un falso positivo.
        texto_min = texto.lower()
        faltantes = []
        for esperado in CONTENIDO_ESPERADO.get(i, []):
            if esperado.lower() not in texto_min:
                faltantes.append(esperado)

        graficas_esperadas = GRAFICAS_ESPERADAS.get(i, 0)
        if n_graficas < graficas_esperadas:
            faltantes.append(f"faltan gráficas ({n_graficas} de {graficas_esperadas})")

        resumen_diapositivas.append({
            "diapositiva": i,
            "formas": len(slide.shapes),
            "graficas": n_graficas,
            "tiene_notas": tiene_notas,
            "longitud_texto": len(texto),
            "desbordes": len(desbordes),
            "contenido_faltante": faltantes,
        })

        if desbordes:
            problemas.append({"diapositiva": i, "tipo": "desborde", "detalle": desbordes})
        if faltantes:
            problemas.append({"diapositiva": i, "tipo": "contenido", "detalle": faltantes})
        if not tiene_notas:
            problemas.append({"diapositiva": i, "tipo": "sin_notas", "detalle": []})
        if len(texto.strip()) < 60:
            problemas.append({
                "diapositiva": i, "tipo": "diapositiva_casi_vacia",
                "detalle": [f"solo {len(texto.strip())} caracteres"],
            })

    # --- Coherencia con el PDF ---
    pdf_info: dict = {}
    if PDF.exists():
        try:
            import pypdf

            with pypdf.PdfReader(str(PDF)) as _lector:
                n_pdf = len(_lector.pages)
            pdf_info = {
                "existe": True,
                "n_paginas": n_pdf,
                "coincide_con_pptx": n_pdf == n_slides,
                "bytes": PDF.stat().st_size,
            }
            if n_pdf != n_slides:
                problemas.append({
                    "diapositiva": 0, "tipo": "pdf_incoherente",
                    "detalle": [f"PPTX {n_slides} vs PDF {n_pdf}"],
                })
        except ImportError:
            pdf_info = {
                "existe": True,
                "n_paginas": None,
                "nota": "pypdf no disponible; verificación de páginas no ejecutada",
                "bytes": PDF.stat().st_size,
            }
    else:
        problemas.append({
            "diapositiva": 0, "tipo": "pdf_ausente", "detalle": ["no existe el PDF"],
        })
        pdf_info = {"existe": False}

    return {
        "pptx": str(PPTX.name),
        "n_diapositivas": n_slides,
        "todas_con_notas": all(d["tiene_notas"] for d in resumen_diapositivas),
        "n_problemas": len(problemas),
        "problemas": problemas,
        "avisos": avisos,
        "pdf": pdf_info,
        "detalle_diapositivas": resumen_diapositivas,
        "veredicto": "PASA" if not problemas else "REVISAR",
    }


def main() -> int:
    resultado = verificar()
    if "error" in resultado:
        print(f"[VERIF] ERROR: {resultado['error']}")
        return 1

    print(f"[VERIF] Diapositivas: {resultado['n_diapositivas']}")
    print(f"[VERIF] Todas con notas: {resultado['todas_con_notas']}")
    print(f"[VERIF] Problemas: {resultado['n_problemas']}")
    print()
    print(f"{'D':>3} {'formas':>7} {'gráf':>5} {'notas':>6} {'texto':>7} {'desb':>5}  faltantes")
    for d in resultado["detalle_diapositivas"]:
        print(
            f"{d['diapositiva']:>3} {d['formas']:>7} {d['graficas']:>5} "
            f"{'sí' if d['tiene_notas'] else 'NO':>6} {d['longitud_texto']:>7} "
            f"{d['desbordes']:>5}  {', '.join(d['contenido_faltante']) or '—'}"
        )
    print()
    print(f"[VERIF] PDF: {resultado['pdf']}")
    if resultado["problemas"]:
        print("\n[VERIF] PROBLEMAS:")
        for p in resultado["problemas"]:
            print(f"  D{p['diapositiva']:02d} {p['tipo']}: {p['detalle']}")
    print(f"\n[VERIF] Veredicto: {resultado['veredicto']}")

    (DIR / "VERIFICACION_PRESENTACION.json").write_text(
        __import__("json").dumps(resultado, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    return 0 if resultado["veredicto"] == "PASA" else 1


if __name__ == "__main__":
    raise SystemExit(main())
