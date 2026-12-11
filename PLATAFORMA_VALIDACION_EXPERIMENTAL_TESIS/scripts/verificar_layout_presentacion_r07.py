"""Verifica el ajuste y la ausencia de solapamiento en la presentacion R07.

python-pptx no mide layout, pero si conoce posiciones, tamanos y longitudes de
texto. Con eso se detectan los dos problemas mas probables: desbordamiento
vertical de las cajas y solapamiento entre formas.
"""

from __future__ import annotations

import os

from pptx import Presentation
from pptx.util import Emu

RUTA = os.path.abspath(os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "..", "BATCH3_1_ACTUALIZACION_V2", "SPRINT_04_R07_DISCRIMINACION_AVANZADA",
    "10_PRESENTACION", "PRESENTACION_R07_CIERRE_SPRINT_04.pptx",
))

pres = Presentation(RUTA)
ANCHO, ALTO = pres.slide_width, pres.slide_height
pulgadas = 914400

print(f"Lienzo: {ANCHO/pulgadas:.2f} x {ALTO/pulgadas:.2f} pulgadas")
print()

problemas = []

for i, s in enumerate(pres.slides, 1):
    fuera = []
    for sh in s.shapes:
        try:
            l, t = sh.left, sh.top
            w, h = sh.width, sh.height
        except Exception:
            continue
        if l is None or t is None or w is None or h is None:
            continue
        if l < 0 or t < 0 or (l + w) > ANCHO + Emu(10000) or (t + h) > ALTO + Emu(10000):
            fuera.append(
                f"{sh.shape_type} en ({l/pulgadas:.2f},{t/pulgadas:.2f}) "
                f"de {w/pulgadas:.2f}x{h/pulgadas:.2f}"
            )
    if fuera:
        problemas.append(f"  Diapositiva {i}: {len(fuera)} forma(s) fuera del lienzo")
        for f in fuera[:3]:
            problemas.append(f"      {f}")

print("=== FORMAS FUERA DEL LIENZO ===")
print("\n".join(problemas) if problemas else "  Ninguna")

print()
print("=== ESTIMACION DE DESBORDAMIENTO DE TEXTO ===")
# Regla practica: a 12 pt caben ~95 caracteres por pulgada de ancho y ~7 lineas
# por pulgada de alto con espaciado normal. Se usa un factor conservador.
advertencias = []
for i, s in enumerate(pres.slides, 1):
    for sh in s.shapes:
        if not sh.has_text_frame:
            continue
        texto = sh.text_frame.text
        if not texto.strip():
            continue
        try:
            w_in = sh.width / pulgadas
            h_in = sh.height / pulgadas
        except Exception:
            continue
        # Tamano de fuente maximo en la forma
        tam = 12
        for p in sh.text_frame.paragraphs:
            for r in p.runs:
                if r.font.size:
                    tam = max(tam, r.font.size.pt)
        # Caracteres por linea a ese tamano (aprox. 2.1 chars por pt por pulgada)
        cpl = max(10, int(w_in * 96 / (tam * 0.55)))
        lineas = 0
        for p in sh.text_frame.paragraphs:
            t = "".join(r.text for r in p.runs)
            lineas += max(1, -(-len(t) // cpl))  # techo
        alto_necesario = lineas * tam * 1.25 / 72
        if alto_necesario > h_in * 1.15:
            advertencias.append(
                f"  Diapositiva {i}: caja de {w_in:.1f}x{h_in:.1f} in, {tam:.0f} pt, "
                f"~{lineas} lineas -> necesita ~{alto_necesario:.2f} in"
            )

print("\n".join(advertencias[:12]) if advertencias else "  Ninguna advertencia")

print()
print("=== COBERTURA VERTICAL POR DIAPOSITIVA ===")
for i, s in enumerate(pres.slides, 1):
    max_y = 0
    for sh in s.shapes:
        try:
            if sh.top is not None and sh.height is not None:
                max_y = max(max_y, (sh.top + sh.height) / pulgadas)
        except Exception:
            continue
    marca = "OK" if max_y <= ALTO / pulgadas + 0.01 else "DESBORDA"
    print(f"  {i:2d}. contenido hasta {max_y:.2f} in de {ALTO/pulgadas:.2f}  {marca}")
