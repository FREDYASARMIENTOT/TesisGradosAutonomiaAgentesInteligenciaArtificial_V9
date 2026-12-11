"""Genera la presentacion de cierre del Sprint 04 / R07.

Produce `PRESENTACION_R07_CIERRE_SPRINT_04.pptx` con notas del expositor en todas
las diapositivas.

Reglas de contenido que esta presentacion respeta:

* El AUC institucional NO se presenta como logro. Se declara tautologico.
* Los escenarios A y B se muestran siempre separados.
* Se declara que la validacion humana NO se ha ejecutado.
* Se muestran las limitaciones junto a los resultados.

Uso:
    python scripts/generar_presentacion_r07.py
"""

from __future__ import annotations

import argparse
import os
from typing import Sequence

from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import XL_CHART_TYPE, XL_LEGEND_POSITION
from pptx.enum.text import PP_ALIGN
from pptx.util import Emu, Inches, Pt

# --- Paleta sobria, academica ------------------------------------------------
AZUL = RGBColor(0x1F, 0x3A, 0x5F)
AZUL_CLARO = RGBColor(0x2E, 0x5C, 0x8A)
GRIS = RGBColor(0x44, 0x4A, 0x52)
GRIS_CLARO = RGBColor(0xF2, 0xF4, 0xF7)
ROJO = RGBColor(0xA3, 0x2A, 0x2A)
VERDE = RGBColor(0x1E, 0x6B, 0x3A)
AMBAR = RGBColor(0xB5, 0x6A, 0x00)
BLANCO = RGBColor(0xFF, 0xFF, 0xFF)

ANCHO = Inches(13.333)
ALTO = Inches(7.5)


def _slide(pres: Presentation):
    """Diapositiva en blanco."""
    return pres.slides.add_slide(pres.slide_layouts[6])


def _titulo(slide, texto: str, *, subtitulo: str = "", color=AZUL):
    """Titulo con linea de acento y subtitulo opcional."""
    barra = slide.shapes.add_shape(1, Inches(0), Inches(0), ANCHO, Inches(1.05))
    barra.fill.solid()
    barra.fill.fore_color.rgb = color
    barra.line.fill.background()
    barra.shadow.inherit = False

    caja = slide.shapes.add_textbox(Inches(0.55), Inches(0.16), Inches(12.2), Inches(0.75))
    tf = caja.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    r = p.add_run()
    r.text = texto
    r.font.size = Pt(26)
    r.font.bold = True
    r.font.color.rgb = BLANCO

    if subtitulo:
        c2 = slide.shapes.add_textbox(Inches(0.55), Inches(1.15), Inches(12.2), Inches(0.45))
        p2 = c2.text_frame.paragraphs[0]
        r2 = p2.add_run()
        r2.text = subtitulo
        r2.font.size = Pt(13)
        r2.font.italic = True
        r2.font.color.rgb = GRIS
    return caja


def _vinetas(slide, items: Sequence[str], *, top=1.75, left=0.7, ancho=12.0, tam=14,
             alto_max: float | None = None):
    """Lista con vinetas, dimensionada segun su contenido.

    La primera version usaba una altura fija de 5,0 pulgadas, lo que hacia que
    algunas cajas se salieran del lienzo cuando la lista era corta y empezaba
    abajo. Ahora la altura se calcula a partir del numero de lineas estimadas y
    del espacio disponible hasta el borde inferior.
    """
    # Estimacion de lineas: a 96 ppp caben ~ (ancho_px / (tam * 0.55)) caracteres.
    cpl = max(20, int(ancho * 96 / (tam * 0.55)))
    lineas = 0
    for it in items:
        texto = it.replace("**", "")
        lineas += max(1, -(-len(texto) // cpl))
    alto_est = (lineas * tam * 1.45) / 72 + 0.15

    limite = (ALTO / 914400) - top - 0.15
    if alto_max is not None:
        limite = min(limite, alto_max)
    alto_final = max(0.5, min(alto_est, limite))

    caja = slide.shapes.add_textbox(
        Inches(left), Inches(top), Inches(ancho), Inches(alto_final)
    )
    tf = caja.text_frame
    tf.word_wrap = True
    for i, it in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.space_after = Pt(5)
        r = p.add_run()
        limpio = it.replace("**", "")
        r.text = ("• " if not it.startswith(("—", "  ")) else "") + limpio
        r.font.size = Pt(tam)
        r.font.color.rgb = AZUL if it.startswith("**") else GRIS
        if it.startswith("**") or limpio.startswith(("VAL_", "E_i", "D_i", "X_i", "S_i", "A_i")):
            r.font.bold = True
    return caja


def _tabla(slide, filas: Sequence[Sequence[str]], *, top=1.85, left=0.7,
           ancho=12.0, alto=3.4, tam=12):
    """Tabla con encabezado azul."""
    n_filas, n_cols = len(filas), len(filas[0])
    forma = slide.shapes.add_table(
        n_filas, n_cols, Inches(left), Inches(top), Inches(ancho), Inches(alto)
    )
    tabla = forma.table
    for i, fila in enumerate(filas):
        for j, valor in enumerate(fila):
            celda = tabla.cell(i, j)
            celda.text = str(valor)
            p = celda.text_frame.paragraphs[0]
            p.font.size = Pt(tam)
            if i == 0:
                p.font.bold = True
                p.font.color.rgb = BLANCO
                celda.fill.solid()
                celda.fill.fore_color.rgb = AZUL
            else:
                p.font.color.rgb = GRIS
                celda.fill.solid()
                celda.fill.fore_color.rgb = BLANCO if i % 2 else GRIS_CLARO
    return tabla


def _aviso(slide, texto: str, *, top=5.6, color=ROJO, alto=1.1):
    """Banda de advertencia destacada."""
    barra = slide.shapes.add_shape(1, Inches(0.7), Inches(top), Inches(12.0), Inches(alto))
    barra.fill.solid()
    barra.fill.fore_color.rgb = color
    barra.line.fill.background()
    barra.shadow.inherit = False
    tf = barra.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0.2)
    tf.margin_right = Inches(0.2)
    p = tf.paragraphs[0]
    r = p.add_run()
    r.text = texto
    r.font.size = Pt(13)
    r.font.bold = True
    r.font.color.rgb = BLANCO


def _notas(slide, texto: str):
    """Notas del expositor."""
    slide.notes_slide.notes_text_frame.text = texto


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--salida", default=None)
    args = ap.parse_args()

    pres = Presentation()
    pres.slide_width = ANCHO
    pres.slide_height = ALTO

    # ---------------------------------------------------------------- 1
    s = _slide(pres)
    fondo = s.shapes.add_shape(1, Inches(0), Inches(0), ANCHO, ALTO)
    fondo.fill.solid()
    fondo.fill.fore_color.rgb = AZUL
    fondo.line.fill.background()
    fondo.shadow.inherit = False

    caja = s.shapes.add_textbox(Inches(1.0), Inches(2.1), Inches(11.3), Inches(1.6))
    tf = caja.text_frame
    tf.word_wrap = True
    r = tf.paragraphs[0].add_run()
    r.text = "Sprint 04 / R07"
    r.font.size = Pt(46)
    r.font.bold = True
    r.font.color.rgb = BLANCO

    c2 = s.shapes.add_textbox(Inches(1.0), Inches(3.5), Inches(11.3), Inches(1.5))
    tf2 = c2.text_frame
    tf2.word_wrap = True
    for i, txt in enumerate([
        "Discriminación avanzada y discernimiento del contenido institucional",
        "Informe de cierre técnico",
    ]):
        p = tf2.paragraphs[0] if i == 0 else tf2.add_paragraph()
        rr = p.add_run()
        rr.text = txt
        rr.font.size = Pt(19) if i == 0 else Pt(15)
        rr.font.color.rgb = BLANCO

    c3 = s.shapes.add_textbox(Inches(1.0), Inches(5.6), Inches(11.3), Inches(1.0))
    p3 = c3.text_frame.paragraphs[0]
    r3 = p3.add_run()
    r3.text = ("Estado: R07_EJECUTADO_CON_DISCRIMINACION_PARCIAL  ·  "
               "Validación humana: PROTOCOLO PREPARADO, NO EJECUTADA")
    r3.font.size = Pt(13)
    r3.font.bold = True
    r3.font.color.rgb = AMBAR

    _notas(s, """Presentación de cierre del Sprint 04 / R07.

Dos ideas que deben quedar claras desde el inicio:

1. El estado es DISCRIMINACION_PARCIAL, no VALIDADO. La discriminación es alta en
   términos numéricos pero tautológica en el escenario institucional.

2. La validación humana está PREPARADA pero NO EJECUTADA. No se ha contactado a
   ninguna persona ni existe consentimiento registrado.

No use el AUC institucional como logro: se explica en las diapositivas 8 y 9.""")

    # ---------------------------------------------------------------- 2
    s = _slide(pres)
    _titulo(s, "El problema científico",
            subtitulo="Por qué R07 existe: la causa raíz medida en R06")
    _tabla(s, [
        ["Medición sobre R06", "Valor"],
        ["Correlación de cada juez con la referencia", "−0,058 a +0,083"],
        ["Combinación aprendida, medida en TEST", "0,4625 / 0,3650  (peor que el azar)"],
        ["Unidades cuya decisión cambia al cambiar solo la semilla", "30/30 en los 4 roles"],
        ["AUC de la decisión de autoridad contra la referencia", "1,0000 exacto (240/240)"],
        ["Evidencia de origen que predice la referencia", "ninguna supera AUC 0,583"],
    ], top=2.0, alto=3.0)
    _aviso(s, "La referencia de R06 era un SORTEO. El AUC ≈ 0,53 no era un fallo de "
              "modelado: era la consecuencia matemática de evaluar predictores contra "
              "una etiqueta aleatoria.", color=ROJO, top=5.5)
    _notas(s, """R06 ejecutó correctamente un procedimiento cuyo diseño impedía discriminar.

La auditoría sobre sus artefactos originales —no sobre resúmenes— midió la causa:
cada rol aplicaba un sorteo sobre tablas de probabilidad constantes. Dentro de una
regla, la decisión no dependía de la evidencia.

Consecuencia: ningún modelo podía predecirla. No era un problema de pesos ni de
algoritmo.

Por eso R07 empezó por la REFERENCIA, no por el modelo.""")

    # ---------------------------------------------------------------- 3
    s = _slide(pres)
    _titulo(s, "De R06 a R07: qué cambió",
            subtitulo="La corrección empieza por la referencia, no por el modelo")
    _tabla(s, [
        ["Aspecto", "R06", "R07"],
        ["Naturaleza de la referencia", "Sorteo de tablas constantes", "Rúbrica determinista"],
        ["Independencia verificada contra", "Solo los 5 jueces", "Todos los flujos + temporalidad"],
        ["Coincidencia con la autoridad", "1,0000 (circular)", "0,42 / 0,62"],
        ["Decisión de los roles", "Cambiaba 30/30 con la semilla", "Determinista (PASA)"],
        ["Correlación juez–referencia", "−0,06 a +0,08", "0,31 a 0,72"],
        ["Selección de modelo", "Sobre TEST", "Solo en desarrollo; ciego reservado"],
    ], top=1.95, alto=3.6)
    _aviso(s, "La referencia dejó de ser la autoridad. En R06 coincidía en 240/240 "
              "unidades; en R07 coincide en 42 y 62 de 100.", color=VERDE, top=5.9, alto=0.9)
    _notas(s, """La tabla resume el cambio estructural.

Lo esencial: en R06 la referencia ERA la decisión de la autoridad, por lo que
comparar flujos contra ella medía una identidad. En R07 la referencia es una
rúbrica determinista sobre evidencias, y la coincidencia con la autoridad cae a
0,42 y 0,62. Eso es lo que permite comparar.

Las correlaciones juez–referencia pasan de ser indistinguibles de cero a estar
entre 0,31 y 0,72. Ahí está la señal recuperada.""")

    # ---------------------------------------------------------------- 4
    s = _slide(pres)
    _titulo(s, "Arquitectura en cuatro capas",
            subtitulo="Evidencia · Discernimiento · Discriminación · Gobernanza HITL")
    _vinetas(s, [
        "**E_i = φ(C_i, P_i, T_i, R_i)**   Evidencias: contenido, procedencia, temporalidad, reglas",
        "**D_i = g(E_i, R_v)**   Discernimiento institucional sobre evidencias y versión de reglas",
        "**X_i = ψ(E_i, D_i)**   Características derivadas autorizadas",
        "**S_i = f_θ(X_i)**   Probabilidad del discriminador, solo con referencia válida",
        "**A_i = π(D_i, S_i, U_i, H_i)**   Recomendación gobernada por incertidumbre y revisión",
        "",
        "— La ausencia de evidencia no es evidencia negativa.",
        "— Una evidencia posterior no puede usarse como si existiera antes de decidir.",
        "— El algoritmo NO adquiere autoridad institucional por una probabilidad alta.",
    ], top=1.9, tam=14)
    _notas(s, """La formalización no es decorativa: cada capa tiene módulos, contratos y
pruebas.

E = evidencias. Cada una lleva procedencia, temporalidad y estado epistémico
(positiva, negativa, ausente, contradictoria, insuficiente, posterior).

D = discernimiento. Interpreta y relaciona. No se reduce a una puntuación.

X = características derivadas, filtradas por constructo Y temporalidad.

S = discriminador. Solo produce probabilidad si existe referencia apta.

A = gobernanza. Recomendación trazable, con abstención y escalamiento.

Las tres advertencias del final son reglas que el código hace cumplir, no
recomendaciones.""")

    # ---------------------------------------------------------------- 5
    s = _slide(pres)
    _titulo(s, "Separación de constructos C1 / C2 / C3",
            subtitulo="La corrección científica central de R07")
    _tabla(s, [
        ["Constructo", "Qué mide", "Peso en el juicio"],
        ["C1 — Cumplimiento normativo", "Créditos, docencia, capacidad", "2,5"],
        ["C2 — Coherencia del contenido", "Contradicciones, integridad, completitud", "2,5"],
        ["C3 — Uso operativo posterior", "Ocupación, inscripción", "0,0"],
    ], top=2.0, alto=2.4)
    _aviso(s, "El diseño previo proponía elevar el peso de la ocupación a 1,5 «para "
              "corregir» su relación inversa. Eso está PROHIBIDO: redefiniría calidad "
              "institucional como popularidad.", color=ROJO, top=4.6, alto=1.15)
    _vinetas(s, ["El uso operativo se analiza como objetivo independiente, con su propia "
                 "etiqueta y temporalidad."], top=5.95, tam=13, alto_max=0.9)
    _notas(s, """Esta es la diapositiva más importante del punto de vista metodológico.

Una asignatura con alta ocupación NO es necesariamente más coherente. Una de baja
ocupación no es automáticamente defectuosa.

El diseño previo de R07 proponía subir el peso de la ocupación a 1,5 para hacer
coincidir la rúbrica con el uso observado. Eso habría convertido la popularidad en
calidad.

R07 lo acata al revés: C3 tiene peso 0,0 y queda fuera del juicio. Se verifica por
prueba: cualquier evaluación sobre C3 se rechaza con error.""")

    # ---------------------------------------------------------------- 6
    s = _slide(pres)
    _titulo(s, "Escenario A — datos institucionales derivados",
            subtitulo="Etiqueta: SIMULACION_SOBRE_DATOS_INSTITUCIONALES_DERIVADOS")
    _tabla(s, [
        ["Aspecto", "2026-1S", "2026-1E"],
        ["Universo / muestra", "4.274 / 100", "2.123 / 100"],
        ["Referencia (positivos / negativos)", "58 / 42", "38 / 62"],
        ["Coincidencia con la autoridad", "0,42", "0,62"],
        ["Determinismo de la trayectoria", "PASA", "PASA"],
        ["Validación cruzada anidada", "0,971", "0,960"],
        ["AUC en TEST (evaluado una sola vez)", "1,000", "1,000"],
        ["Fuente modificada", "No", "No"],
    ], top=1.95, alto=3.6)
    _aviso(s, "SHA-256 de las fuentes idénticos antes y después. El hash de la rúbrica es "
              "el mismo en ambos periodos: la referencia se congeló, no se reajustó.",
          color=VERDE, top=5.9, alto=0.9)
    _notas(s, """El escenario A trabaja sobre las fuentes reales de oferta académica, en
modo solo lectura. Se construye un dataset derivado con linaje, hash y reglas.

Dos hechos que conviene subrayar:

1. La fuente no se modifica: el SHA-256 es idéntico antes y después.

2. El hash de la rúbrica es el mismo en los dos periodos. Eso demuestra que la
referencia se congeló y no se reajustó para mejorar resultados en el segundo
periodo.

El AUC de TEST es 1,000 en ambos. La diapositiva 9 explica por qué eso NO es un
logro.""")

    # ---------------------------------------------------------------- 7
    s = _slide(pres)
    _titulo(s, "Escenario B — benchmark sintético controlado",
            subtitulo="Etiqueta: SIMULACION_SINTETICA_CONTROLADA")
    datos = CategoryChartData()
    datos.categories = ["Ruido 0,05", "Ruido 0,15", "Ruido 0,30"]
    datos.add_series("AUC (CV 5 pliegues)", (0.9986, 0.9860, 0.9659))
    graf = s.shapes.add_chart(
        XL_CHART_TYPE.COLUMN_CLUSTERED, Inches(0.8), Inches(1.9),
        Inches(7.2), Inches(4.4), datos,
    )
    graf.chart.has_legend = False
    graf.chart.value_axis.maximum_scale = 1.0
    graf.chart.value_axis.minimum_scale = 0.9

    _vinetas(s, [
        "Regla generadora publicada antes de ejecutar.",
        "La etiqueta procede del generador, nunca de predicciones.",
        "8 características con variación real.",
        "Prevalencia equilibrada ≈ 50 %.",
        "",
        "Permutación (100 repeticiones):",
        "  AUC medio = 0,496857",
        "  Desviación del azar = 0,003143",
        "  → PASA: sin fuga",
    ], top=2.0, left=8.3, ancho=4.4, tam=12)
    _aviso(s, "El benchmark mide el funcionamiento del discriminador en condiciones "
              "ideales. NO es rendimiento sobre la Universidad y no se agrega con A.",
          color=AMBAR, top=6.3, alto=0.85)
    _notas(s, """El escenario B existe por una razón precisa: sobre datos institucionales
un AUC alto contra una rúbrica construida con las mismas características es
tautológico. El benchmark separa esa medición.

La regla generadora se publica ANTES de ejecutar. La etiqueta depende solo del
generador: ningún juez ni referencia externa interviene.

Resultados: AUC 0,9986 / 0,9860 / 0,9659. El ruido es monótono, como debe ser.

La prueba de permutación da 0,496857, prácticamente el azar: no hay fuga.

Estas cifras no se suman con las del escenario A.""")

    # ---------------------------------------------------------------- 8
    s = _slide(pres)
    _titulo(s, "ADVERTENCIA: el AUC institucional es tautológico", color=ROJO,
            subtitulo="Por qué 1,000 no demuestra nada sobre la Universidad")
    _tabla(s, [
        ["Comprobación sobre el universo completo (4.274 unidades)", "Resultado"],
        ["Acuerdo de la regla «docentes > 0» con la referencia", "0,9794"],
        ["Positivos por referencia / por la regla simple", "2.465 (57,7 %) / 2.553 (59,7 %)"],
        ["Desacuerdos", "88 — todos del tipo referencia=0, regla=1"],
        ["AUC de «docentes > 0» contra la referencia", "0,9674"],
    ], top=2.0, alto=2.6)
    _aviso(s, "La referencia es 97,94 % reproducible por UNA SOLA BANDERA. El juez "
              "seleccionado mide exactamente «docentes». El AUC alto mide RECONSTRUIR "
              "UNA REGLA DETERMINISTA, no calidad institucional independiente.",
          color=ROJO, top=4.9, alto=1.5)
    _notas(s, """Esta es la diapositiva que impide malinterpretar el resultado.

El AUC de 1,000 del escenario A parece excelente. No lo es.

Se midió la causa: la regla «docentes mayor que 0» reproduce la referencia con un
acuerdo del 97,94 %. Y el juez que el modelo seleccionó mide exactamente
«docentes».

Es decir: el modelo aprendió a reconstruir una regla determinista construida sobre
las mismas evidencias que recibe. Eso no es predecir calidad institucional.

Si presentáramos ese 1,000 como validación, sería un fracaso metodológico
disfrazado de éxito. Es exactamente lo que el diseño prohibía.

Nota de precisión: un corte parcial de 400 unidades dio 0,9925. Se publica la cifra
del universo completo porque un corte por identificador ordenado no es una muestra
aleatoria.""")

    # ---------------------------------------------------------------- 9
    s = _slide(pres)
    _titulo(s, "Defectos detectados y corregidos",
            subtitulo="Ninguno quedó abierto; todos con verificación independiente")
    _tabla(s, [
        ["#", "Sev.", "Defecto", "Corrección", "Origen"],
        ["D-01", "CRÍTICO", "Referencia degenerada: 100 pos / 0 neg",
         "Umbral 0,60→0,75 + dimensiones esenciales", "Constructor"],
        ["D-02", "CRÍTICO", "La rúbrica consumía «inscritos» (POSTERIOR)",
         "Evidencia eliminada; filtro por tipo", "Auditoría A-01"],
        ["D-03", "ALTO", "Documentación declaraba peso 1,5 para el uso",
         "Documentación corregida", "Auditoría A-02"],
        ["D-04", "MEDIO", "Acta del ciego no ejercida",
         "Se publica con huella", "Auditoría A-03"],
        ["D-05", "MEDIO", "«completitud_efectiva» daba 0,0 sin campos",
         "Devuelve None (no evaluable)", "Constructor"],
        ["D-06", "MEDIO", "Permutación medida en muestra → falso positivo",
         "Medición fuera de muestra", "Constructor"],
    ], top=1.95, alto=4.2, tam=11)
    _notas(s, """Seis defectos detectados, dos de ellos críticos.

D-01: la primera corrida produjo 100 positivos y 0 negativos. La rúbrica aprobaba
4.272 de 4.274 unidades. Causa: las dimensiones no evaluables salían del
denominador. Una unidad con créditos=0 Y docentes=0 puntuaba 0,6000 y aprobaba,
mientras una con MENOS evidencia puntuaba 0,8889. La ausencia se premiaba sobre el
incumplimiento. Se corrigió por regla, no alterando datos.

D-02 es el hallazgo A-01 del auditor adversarial: la rúbrica consumía «inscritos»,
que mi propio adaptador marca como POSTERIOR. Y la prueba que debía detectarlo era
ciega porque perturbaba un nombre fijo. Ambos corregidos, con prueba de que la
guarda ahora SÍ detecta el defecto si se reintroduce.

D-06 merece mención: mi primera prueba de permutación medía en muestra y arrojaba
falso positivo de fuga. Eso habría detenido el experimento sin motivo.""")

    # ---------------------------------------------------------------- 10
    s = _slide(pres)
    _titulo(s, "Verificaciones superadas",
            subtitulo="Todas ejecutadas por prueba automatizada, no por revisión manual")
    _tabla(s, [
        ["Verificación", "Criterio", "Resultado"],
        ["Firma del oráculo", "Sin parámetros de predicción", "PASA"],
        ["Argumentos prohibidos rechazados", "11 nombres → TypeError", "PASA"],
        ["Prueba contrafactual", "Referencia invariante", "PASA"],
        ["Guarda estructural de temporalidad", "0 fallos en 100 unidades", "PASA"],
        ["Determinismo de la trayectoria", "R06 fallaba 30/30", "PASA"],
        ["Fuga entre particiones", "Intersección vacía", "PASA"],
        ["Separación de escenarios", "Etiquetas correctas", "PASA"],
        ["Permutación del benchmark", "AUC ≈ 0,5 con 100 repeticiones", "PASA"],
        ["Segunda evaluación del ciego", "Imposible por construcción", "PASA"],
        ["Autoridad institucional otorgada", "Ninguna recomendación", "PASA"],
    ], top=1.9, alto=4.6, tam=11)
    _notas(s, """Diez verificaciones, todas automatizadas.

Merece atención la cuarta: la guarda estructural de temporalidad. Es la corrección
del hallazgo A-01. Examina la intersección entre lo que la rúbrica REQUIERE y lo que
la fuente marca como POSTERIOR, y además perturba cada evidencia requerida —no un
nombre fijo— para comprobar que la referencia no cambia.

La verificación novena: el acta del ciego lanza un error si se intenta evaluar dos
veces. En R06 el ciego se consumió; aquí es imposible por construcción.

La décima: ninguna recomendación del algoritmo se declara autoridad institucional.""")

    # ---------------------------------------------------------------- 11
    s = _slide(pres)
    _titulo(s, "Nuevo: protocolo de validación humana R07-HV1",
            subtitulo="Extensión prospectiva con las coordinadoras del proceso")
    _vinetas(s, [
        "**Dos validadoras expertas del dominio**, por identificador funcional:",
        "   VAL_COORD_CLAUSTRO  ·  coordinación de programas, sede Claustro",
        "   VAL_COORD_QUINTA_MUTIS  ·  coordinación de programas, sede Quinta de Mutis",
        "",
        "**V1 — Validación de contenido del proceso:** confirma, corrige o rechaza la "
        "representación de actividades, secuencias, reglas y roles.",
        "**V2 — Validación experta de casos:** revisa expedientes anonimizados y emite "
        "un juicio funcional.",
        "**V3 — Validación institucional formal:** aprobación por autoridad competente. "
        "NO se deriva de V1 ni de V2.",
        "",
        "**Instrumento destino:** Microsoft Forms (decisión registrada D-03 del director).",
        "**Diseño:** dos bloques — validación del proceso y evaluación de casos.",
        "**Salvaguardas:** sin predicciones del sistema; abstención permitida; "
        "desacuerdos conservados.",
    ], top=1.85, tam=14)
    _notas(s, """R07-HV1 es la extensión humana de R07. Es una actividad nueva, versionada
y diferenciada.

Las dos validadoras son las coordinadoras que participaron en el levantamiento del
proceso. Son expertas en la reconstrucción y operación del proceso dentro de sus
ámbitos.

La distinción V1/V2/V3 es estricta. Una validación experta de las coordinadoras NO
es aprobación institucional. Eso se declara en el consentimiento para proteger tanto
a la persona como a la validez de la investigación.

La decisión D-03 del director registrada en el corpus establece que el instrumento
se aplica en Forms, no en una aplicación web propia.""")

    # ---------------------------------------------------------------- 12
    s = _slide(pres)
    _titulo(s, "Estado real de la validación humana", color=AMBAR,
            subtitulo="Lo que el protocolo permite afirmar y lo que no")
    _tabla(s, [
        ["Aspecto", "Estado"],
        ["Protocolo, instrumento y casos", "PREPARADOS"],
        ["Formulario en Microsoft Forms", "NO CREADO"],
        ["Personas contactadas", "NINGUNA"],
        ["Consentimientos registrados", "NINGUNO"],
        ["Autorización ética", "NO ACREDITADA"],
        ["Respuestas humanas reales", "NINGUNA"],
        ["Métricas humanas calculadas", "NINGUNA (NO_CALCULABLE)"],
    ], top=1.9, alto=3.7)
    _aviso(s, "PROTOCOLO_VALIDACION_HUMANA_PREPARADO · EVALUACION_HUMANA_NO_EJECUTADA. "
              "El sistema rechaza toda respuesta sin consentimiento y sin autorización "
              "ética otorgados.", color=AMBAR, top=5.8, alto=1.0)
    _notas(s, """Esta diapositiva existe para impedir una afirmación falsa.

El protocolo está listo: instrumento, banco de preguntas para Forms, consentimiento
informado, protocolo ético, guía del validador, diccionario de respuestas, 12 casos
sintéticos de capacitación y 15 casos reales seleccionados y anonimizados.

Pero NO se ha contactado a ninguna persona, NO existe consentimiento y NO existe
autorización ética.

Por eso el estado es EVALUACION_HUMANA_NO_EJECUTADA y no se calcula ninguna métrica
humana. El módulo de estadística devuelve NO_CALCULABLE, no un cero.

La barrera está en el código: una respuesta solo es evidencia si el origen es
HUMANA_REAL y el consentimiento y la autorización ética están ambos otorgados.""")

    # ---------------------------------------------------------------- 13
    s = _slide(pres)
    _titulo(s, "Rol de los validadores expertos",
            subtitulo="Qué pueden evaluar y qué no")
    _tabla(s, [
        ["Pueden evaluar", "NO pueden evaluar"],
        ["Correspondencia de los pasos con la práctica", "Aprobar decisiones de Decanatura"],
        ["Aplicabilidad de reglas y excepciones", "Aprobar decisiones de Hábitat"],
        ["Coherencia de registros y evidencias", "Aprobar decisiones de Registro y Control"],
        ["Información ausente o contradictoria", "Aprobar el sistema o la rúbrica"],
        ["Viabilidad de las recomendaciones", "Otorgar autoridad institucional"],
        ["Necesidad de remisión a otra instancia", "Evaluar fuera de su ámbito"],
    ], top=2.0, alto=3.4)
    _vinetas(s, [
        "Cuando un caso exceda su ámbito, la opción es FUERA_DE_COMPETENCIA — no un fallo.",
        "El desacuerdo entre validadoras se CONSERVA; no se promedia ni se elimina.",
    ], top=5.65, tam=12, alto_max=1.3)
    _notas(s, """La competencia de las validadoras está acotada por diseño.

Son expertas en el proceso dentro de sus sedes. Pueden validar la representación del
proceso, la aplicabilidad de reglas, la coherencia de evidencias y la viabilidad de
recomendaciones.

No tienen autoridad para aprobar lo que corresponde a Decanatura, Secretaría
Académica, Hábitat, Registro y Control o comités. Para eso existe la opción
FUERA_DE_COMPETENCIA y la remisión explícita.

El desacuerdo es un resultado, no un problema a resolver: se conserva tal cual.""")

    # ---------------------------------------------------------------- 14
    s = _slide(pres)
    _titulo(s, "Limitaciones científicas",
            subtitulo="Declaradas, no ocultadas")
    _vinetas(s, [
        "**Sin validación humana real.** EVALUACION_HUMANA_NO_DISPONIBLE. No hay evaluadores "
        "humanos independientes ni métricas de acuerdo entre evaluadores.",
        "**Sin validación institucional real.** La referencia es una rúbrica determinista "
        "construida para el experimento.",
        "**El AUC institucional es tautológico.** 97,94 % reproducible por una bandera.",
        "**Los jueces no son estables entre periodos.** J1 y J3 invierten el signo de su "
        "correlación (+0,49→−0,54; +0,31→−0,69).",
        "**Dos de cinco jueces no aportan información.** J4 y J5 son constantes y "
        "correlacionan 1,00 entre sí.",
        "**Bootstrap por filas.** Se recalculó agrupado por asignatura; la agrupación por "
        "docente es NO VERIFICABLE (la fuente no informa identidad).",
        "**N = 100 con ancho IC95 del AUC ≈ 0,23.** Estimación imprecisa aunque calculable.",
        "**La auditoría es independiente de método, no de modelo.** No sustituye revisión "
        "humana por pares.",
        "**Identidad de unidades con ambigüedad declarada.** 100 unidades no informan plan; "
        "no se infiere ninguno de ellos.",
        "**Datos ausentes en la fuente.** El aula nunca se puebla; el nivel académico no se "
        "informa; no hay directorio docente.",
    ], top=1.85, tam=13)
    _notas(s, """Ocho limitaciones, todas declaradas.

La primera es la más importante: no hay validación humana real. R07-HV1 está
preparado precisamente para cerrar esa brecha, pero todavía no se ha ejecutado.

La tercera es la que impide presentar el AUC como logro.

La quinta es un hallazgo interesante: de los cinco jueces, dos son constantes en
ambos periodos y correlacionan perfectamente entre sí. No aportan información. Se
declaran en lugar de eliminarse en silencio.

La octava: el auditor adversarial comparte modelo subyacente conmigo. Es
independiente de método, no de modelo. Un sesgo común podría pasar desapercibido.""")

    # ---------------------------------------------------------------- 15
    s = _slide(pres)
    _titulo(s, "Conclusiones respaldadas",
            subtitulo="Lo que la evidencia permite afirmar")
    _vinetas(s, [
        "**1.** La causa raíz de R06 está identificada y medida: la referencia era un sorteo. "
        "No era un problema de pesos ni de modelo.",
        "**2.** Corregir la referencia restituye la posibilidad de discriminar: las "
        "correlaciones juez–referencia pasan de ≈ 0 a 0,31–0,72.",
        "**3.** La trayectoria institucional es determinista dada la evidencia. R06 cambiaba "
        "30/30 con la semilla; R07 es reproducible.",
        "**4.** La separación de constructos es verificable: C3 tiene peso 0,0 y el filtro "
        "comprueba constructo Y temporalidad.",
        "**5.** El benchmark sintético funciona: AUC ≥ 0,9659 en los tres niveles de ruido, "
        "con no fuga verificada por 100 permutaciones.",
        "**6.** El algoritmo se abstiene y escala; ninguna recomendación otorga autoridad "
        "institucional.",
        "**7.** El perfil humano del proceso se integró como evidencia primaria organizada, "
        "no como parámetros calibrados: sus umbrales siguen en conflicto declarado.",
        "",
        "**La contribución de R07 no es una cifra**, sino un procedimiento que detecta y "
        "declara sus propios defectos, incluidos tres que invalidaban conclusiones: la "
        "referencia degenerada, la fuga temporal y la tautología del AUC.",
    ], top=1.8, tam=13)
    _notas(s, """Seis conclusiones respaldadas por evidencia medida.

Ninguna de ellas afirma que el algoritmo haya aprendido calidad institucional.

La síntesis es la última línea: el valor de R07 no está en el AUC. Está en haber
construido un procedimiento que detectó tres defectos que invalidaban conclusiones
—la referencia degenerada, la fuga temporal y la tautología— y los declaró en lugar
de ocultarlos.

Una mejora moderada y reproducible es preferible a una métrica excelente obtenida
mediante circularidad, fuga o ajuste artificial.""")

    # ---------------------------------------------------------------- 16
    s = _slide(pres)
    _titulo(s, "Conclusiones que NO pueden afirmarse", color=ROJO,
            subtitulo="Declaraciones prohibidas, no emitidas")
    _tabla(s, [
        ["Declaración prohibida", "Por qué"],
        ["VALIDACION_HUMANA_REAL", "Sin respuestas humanas, sin consentimiento"],
        ["VALIDACION_INSTITUCIONAL_REAL", "Sin aprobación de autoridad competente"],
        ["INSTITUCIONALIZADO_VERIFICADO", "Sin verificación institucional autorizada"],
        ["GENERALIZACION_EMPIRICA_ENTRE_DOMINIOS", "Un dominio, un panel de dos personas"],
        ["SUPERIORIDAD_DE_UN_FLUJO", "El diseño no permite atribuirla"],
        ["R07_VALIDADO", "R07 no está validado"],
    ], top=2.0, alto=3.4)
    _aviso(s, "Estado final: R07_EJECUTADO_CON_DISCRIMINACION_PARCIAL. "
              "Ningún estado incluye VALIDADO.", color=ROJO, top=5.7, alto=0.9)
    _notas(s, """Seis declaraciones prohibidas, ninguna emitida.

Es importante que el director vea esta lista explícita. No es una formalidad: es el
compromiso de no afirmar más de lo que la evidencia sostiene.

El estado final es DISCRIMINACION_PARCIAL, no UTIL. La discriminación existe
numéricamente, pero es tautológica en el escenario institucional.

Ningún estado posible incluye la palabra VALIDADO.""")

    # ---------------------------------------------------------------- 17
    s = _slide(pres)
    _titulo(s, "Trabajo pendiente para la validación real",
            subtitulo="Próxima acción concreta del investigador")
    _tabla(s, [
        ["#", "Paso", "Responsable", "Estado"],
        ["1", "Revisar protocolo ético y consentimiento informado", "Investigador", "Pendiente"],
        ["2", "Someter a la instancia ética competente", "Investigador", "Pendiente"],
        ["3", "Obtener autorización ética documentada", "Instancia ética", "Pendiente"],
        ["4", "Definir el subconjunto común de casos", "Investigador", "Pendiente"],
        ["5", "Construir el formulario en Microsoft Forms", "Investigador", "Pendiente"],
        ["6", "Probar con los 12 casos sintéticos", "Investigador", "Pendiente"],
        ["7", "Invitar y registrar el consentimiento", "Investigador", "Pendiente"],
        ["8", "Aplicar el instrumento", "Validadoras", "Pendiente"],
    ], top=1.9, alto=4.3, tam=11)
    _aviso(s, "Mientras los pasos 1 a 3 no estén cerrados, NO se recogen ni se usan "
              "evaluaciones humanas.", color=AMBAR, top=6.3, alto=0.8)
    _notas(s, """Ocho pasos, de los cuales los tres primeros son la condición de
posibilidad de todo lo demás.

El investigador debe revisar el protocolo y el consentimiento, someterlos a la
instancia ética y obtener la autorización documentada.

El corpus ya identificaba esta necesidad: la pregunta 5.1 del set de consolidación
—«¿Cómo se registra el consentimiento de las coordinadoras que actúan como humanas
del ciclo?»— está listada como ABIERTA. Eso confirma que el consentimiento no
existe todavía.

Una participación anterior en el levantamiento NO implica consentimiento para esta
finalidad nueva.

Una vez cerrados los pasos 1 a 3, el paquete está listo para aplicarse.""")

    # ---------------------------------------------------------------- 18
    s = _slide(pres)
    fondo = s.shapes.add_shape(1, Inches(0), Inches(0), ANCHO, ALTO)
    fondo.fill.solid()
    fondo.fill.fore_color.rgb = AZUL
    fondo.line.fill.background()
    fondo.shadow.inherit = False

    caja = s.shapes.add_textbox(Inches(1.0), Inches(2.2), Inches(11.3), Inches(4.4))
    tf = caja.text_frame
    tf.word_wrap = True
    r = tf.paragraphs[0].add_run()
    r.text = "El propósito no es fabricar una cifra cercana al 100 %"
    r.font.size = Pt(28)
    r.font.bold = True
    r.font.color.rgb = BLANCO

    for txt in [
        "",
        "Una puntuación alta obtenida por fuga, circularidad o ajuste de etiquetas",
        "es un fracaso metodológico, aunque sea 1,00.",
        "",
        "Una mejora moderada, reproducible y bien explicada es preferible",
        "a una cifra excelente pero artificial.",
    ]:
        p = tf.add_paragraph()
        rr = p.add_run()
        rr.text = txt
        rr.font.size = Pt(15)
        rr.font.color.rgb = BLANCO


    _notas(s, """Cierre.

La regla fundamental del sprint: el propósito no es fabricar una cifra cercana al
100 %.

El objetivo es construir un discriminador con capacidad real y demostrable de
separar casos positivos y negativos dentro del escenario que se simula, sin
sacrificar la independencia de la referencia, la integridad de los datos ni la
evaluación reservada.

R07 corrigió la causa raíz de R06 y lo demuestra con evidencia medida. Pero no
presenta su resultado como éxito, porque el AUC institucional es tautológico.

La nueva contribución es la incorporación rigurosa de los expertos del proceso al
ciclo de discernimiento institucional mediante una evaluación humana prospectiva,
trazable y gobernada.

Gracias.""")

    # --- Guardar -------------------------------------------------------------
    destino = args.salida or os.path.join(
        os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
        "..", "BATCH3_1_ACTUALIZACION_V2",
        "SPRINT_04_R07_DISCRIMINACION_AVANZADA", "10_PRESENTACION",
        "PRESENTACION_R07_CIERRE_SPRINT_04.pptx",
    )
    destino = os.path.abspath(destino)
    os.makedirs(os.path.dirname(destino), exist_ok=True)
    pres.save(destino)
    print(f"Presentacion escrita: {destino}")
    print(f"Diapositivas: {len(pres.slides)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
