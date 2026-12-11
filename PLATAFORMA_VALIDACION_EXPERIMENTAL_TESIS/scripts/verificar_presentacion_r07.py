"""Verifica la presentacion de cierre de R07."""
from __future__ import annotations

import os
import sys

from pptx import Presentation

RUTA = os.path.abspath(os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "..", "BATCH3_1_ACTUALIZACION_V2", "SPRINT_04_R07_DISCRIMINACION_AVANZADA",
    "10_PRESENTACION", "PRESENTACION_R07_CIERRE_SPRINT_04.pptx",
))

print(f"Archivo: {RUTA}")
print(f"Existe : {os.path.exists(RUTA)}  ({os.path.getsize(RUTA)} bytes)")

pres = Presentation(RUTA)
print(f"Diapositivas: {len(pres.slides)}")
print(f"Dimensiones : {pres.slide_width} x {pres.slide_height}")

sin_notas = []
titulos = []
for i, s in enumerate(pres.slides, 1):
    textos = [
        sh.text_frame.text
        for sh in s.shapes
        if sh.has_text_frame and sh.text_frame.text.strip()
    ]
    titulo = textos[0].split("\n")[0][:66] if textos else "(sin texto)"
    titulos.append(titulo)
    notas = s.notes_slide.notes_text_frame.text if s.has_notes_slide else ""
    if not notas.strip():
        sin_notas.append(i)
    graf = sum(1 for sh in s.shapes if sh.has_chart)
    tablas = sum(1 for sh in s.shapes if sh.has_table)
    print(f"  {i:2d}. {titulo:68s} notas={len(notas):4d} gráficos={graf} tablas={tablas}")

print()
print(f"Diapositivas con notas: {len(pres.slides) - len(sin_notas)}/{len(pres.slides)}")
print(f"Sin notas: {sin_notas if sin_notas else 'ninguna'}")

print()
print("=== CONTENIDO OBLIGATORIO ===")
todo = "\n".join(
    sh.text_frame.text
    for s in pres.slides for sh in s.shapes if sh.has_text_frame
)
requeridos = {
    "Problema científico": "problema científico",
    "Evolución R06→R07": "de r06 a r07",
    "Cuatro capas": "cuatro capas",
    "C1/C2/C3": "constructos c1 / c2 / c3",
    "Escenario A": "escenario a",
    "Escenario B": "escenario b",
    "Advertencia tautología": "tautológico",
    "Hallazgos adversariales": "defectos detectados",
    "Protocolo humano": "r07-hv1",
    "Rol validadores": "rol de los validadores",
    "Conclusiones": "conclusiones respaldadas",
    "No afirmables": "no pueden afirmarse",
    "Trabajo pendiente": "trabajo pendiente",
}
t = todo.lower()
for etiqueta, patron in requeridos.items():
    print(f"  {etiqueta:26s} {'PRESENTE' if patron in t else 'FALTA'}")

print()
print("=== PROHIBICIONES DE CONTENIDO ===")
# El AUC institucional no debe presentarse como logro.
malos = []
if "auc 1,000" in t and "tautológic" not in t:
    malos.append("AUC 1,000 sin advertencia de tautologia")
for termino in ("r07_validado", "validacion_institucional_real"):
    if termino in t and "prohibida" not in t and "no pueden" not in t:
        malos.append(f"declaracion prohibida sin contexto: {termino}")
print(f"  veredicto: {'PASA' if not malos else 'NO_CUMPLE'}")
for m in malos:
    print(f"    {m}")

print()
print("=== GRAFICO EMBEBIDO ===")
for s in pres.slides:
    for sh in s.shapes:
        if sh.has_chart:
            ch = sh.chart
            cats = list(ch.plots[0].categories)
            vals = list(ch.plots[0].series[0].values)
            print(f"  categorias: {cats}")
            print(f"  valores   : {[round(v, 4) for v in vals]}")
