"""Generador de la presentacion academica de discernimiento institucional.

Construye una presentacion editable de 16 diapositivas con notas del presentador,
usando exclusivamente evidencia disponible en el repositorio.

Uso:
    python scripts/generar_presentacion_discernimiento.py
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
if str(RAIZ) not in sys.path:
    sys.path.insert(0, str(RAIZ))

from pptx import Presentation  # noqa: E402
from pptx.dml.color import RGBColor  # noqa: E402
from pptx.enum.shapes import MSO_SHAPE  # noqa: E402
from pptx.enum.text import PP_ALIGN  # noqa: E402
from pptx.util import Emu, Inches, Pt  # noqa: E402

BASE = RAIZ.parent / "BATCH3_1_ACTUALIZACION_V2" / "SPRINT_05_R08_DISCERNIMIENTO_SINTETICO"
GRAFICAS = BASE / "06_GRAFICAS"
SALIDA_DIR = BASE / "10_PRESENTACION"

# ---------------------------------------------------------------------------
# Paleta y tipografia academicas
# ---------------------------------------------------------------------------
AZUL = RGBColor(0x1F, 0x3B, 0x63)
AZUL_CLARO = RGBColor(0x2E, 0x6D, 0xA4)
GRIS = RGBColor(0x44, 0x4B, 0x54)
GRIS_CLARO = RGBColor(0xEE, 0xF2, 0xF7)
GRIS_BORDE = RGBColor(0xC5, 0xCE, 0xD8)
ROJO = RGBColor(0xA6, 0x1C, 0x1C)
VERDE = RGBColor(0x1E, 0x6B, 0x3A)
BLANCO = RGBColor(0xFF, 0xFF, 0xFF)
NEGRO = RGBColor(0x1A, 0x1A, 0x1A)

FUENTE = "Calibri"
ANCHO = Inches(13.333)
ALTO = Inches(7.5)


# ---------------------------------------------------------------------------
# Utilidades de dibujo
# ---------------------------------------------------------------------------


def _texto(
    slide,
    texto: str,
    x: float,
    y: float,
    w: float,
    h: float,
    *,
    tam: int = 16,
    negrita: bool = False,
    color: RGBColor = GRIS,
    alineacion=PP_ALIGN.LEFT,
    cursiva: bool = False,
):
    caja = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    marco = caja.text_frame
    marco.word_wrap = True
    parrafo = marco.paragraphs[0]
    parrafo.alignment = alineacion
    run = parrafo.add_run()
    run.text = texto
    run.font.size = Pt(tam)
    run.font.bold = negrita
    run.font.italic = cursiva
    run.font.color.rgb = color
    run.font.name = FUENTE
    return caja


def _vinetas(
    slide,
    elementos: list[str],
    x: float,
    y: float,
    w: float,
    h: float,
    *,
    tam: int = 15,
    color: RGBColor = GRIS,
    espaciado: float = 1.15,
):
    caja = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    marco = caja.text_frame
    marco.word_wrap = True
    for i, elemento in enumerate(elementos):
        parrafo = marco.paragraphs[0] if i == 0 else marco.add_paragraph()
        parrafo.line_spacing = espaciado
        parrafo.space_after = Pt(4)
        run = parrafo.add_run()
        run.text = f"•  {elemento}"
        run.font.size = Pt(tam)
        run.font.color.rgb = color
        run.font.name = FUENTE
    return caja


def _caja(
    slide,
    x: float,
    y: float,
    w: float,
    h: float,
    *,
    relleno: RGBColor = GRIS_CLARO,
    borde: RGBColor = GRIS_BORDE,
    ancho_borde: float = 1.0,
    forma=MSO_SHAPE.ROUNDED_RECTANGLE,
):
    figura = slide.shapes.add_shape(
        forma, Inches(x), Inches(y), Inches(w), Inches(h)
    )
    figura.fill.solid()
    figura.fill.fore_color.rgb = relleno
    figura.line.color.rgb = borde
    figura.line.width = Pt(ancho_borde)
    figura.shadow.inherit = False
    if figura.has_text_frame:
        figura.text_frame.text = ""
    return figura


def _titulo_diapositiva(slide, titulo: str, subtitulo: str = ""):
    _texto(slide, titulo, 0.55, 0.32, 12.2, 0.62, tam=28, negrita=True, color=AZUL)
    if subtitulo:
        _texto(slide, subtitulo, 0.55, 0.97, 12.2, 0.42, tam=14, color=AZUL_CLARO, cursiva=True)
    linea = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, Inches(0.55), Inches(1.42), Inches(12.2), Pt(2.2)
    )
    linea.fill.solid()
    linea.fill.fore_color.rgb = AZUL_CLARO
    linea.line.fill.background()
    linea.shadow.inherit = False


def _pie(slide, texto: str):
    _texto(slide, texto, 0.55, 7.02, 12.2, 0.34, tam=9, color=RGBColor(0x7A, 0x82, 0x8C))


def _notas(slide, texto: str):
    slide.notes_slide.notes_text_frame.text = texto


def _diapositiva(prs, titulo: str, subtitulo: str = ""):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    _titulo_diapositiva(slide, titulo, subtitulo)
    return slide


# ---------------------------------------------------------------------------
# Presentacion
# ---------------------------------------------------------------------------


def construir() -> Presentation:
    prs = Presentation()
    prs.slide_width = ANCHO
    prs.slide_height = ALTO

    # =====================================================================
    # D1 — Portada
    # =====================================================================
    s = prs.slides.add_slide(prs.slide_layouts[6])
    banda = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, ANCHO, Inches(2.55))
    banda.fill.solid()
    banda.fill.fore_color.rgb = AZUL
    banda.line.fill.background()
    banda.shadow.inherit = False

    _texto(s, "Discernimiento artificial de contenido institucional", 0.9, 0.78, 11.6, 1.0,
           tam=38, negrita=True, color=BLANCO)
    _texto(s,
           "Una arquitectura de agentes, evidencias y calibración probabilística "
           "para evaluar la coherencia institucional.",
           0.9, 1.75, 11.6, 0.7, tam=17, color=RGBColor(0xD6, 0xE4, 0xF0), cursiva=True)

    _texto(s, "Fredy Alejandro Sarmiento Torres", 0.9, 3.25, 11.6, 0.5,
           tam=21, negrita=True, color=AZUL)

    _texto(s, "Director de tesis de grado", 0.9, 4.05, 6.0, 0.35, tam=13, color=GRIS)
    _texto(s, "Fabián Sánchez Salazar", 0.9, 4.42, 5.5, 0.42, tam=17, color=GRIS)

    _caja(s, 7.5, 3.95, 5.0, 1.75, relleno=GRIS_CLARO)
    _texto(s, "Pregunta que responde esta exposición", 7.75, 4.12, 4.5, 0.35,
           tam=12, negrita=True, color=AZUL)
    _texto(s,
           "¿Cómo transformar la reconstrucción de un proceso institucional humano "
           "en una arquitectura de agentes que examine contenidos, relacione "
           "evidencias, aplique reglas y estime la confiabilidad de sus juicios?",
           7.75, 4.48, 4.5, 1.1, tam=11.5, color=GRIS)

    _pie(s, "Arquitectura de discernimiento artificial · Sustentación metodológica · "
            "Resultados sobre mundo experimental sintético declarado")
    _notas(s,
           "Abrir saludando al profesor Fabián Sánchez Salazar, director de tesis de grado.\n\n"
           "Enmarcar la exposición en una frase: «quiero explicarle cómo pretendo "
           "construir un algoritmo que examine contenido institucional, relacione "
           "evidencias, aplique reglas y estime la confiabilidad de sus propios "
           "juicios».\n\n"
           "Advertir desde el inicio, y repetirlo si hace falta: los resultados "
           "numéricos que verá provienen de un mundo experimental sintético. "
           "No son datos institucionales ni evaluación humana real. Prefiero "
           "declararlo yo antes de que lo pregunte.\n\n"
           "Anticipar que la diapositiva 9 y sobre todo la 10 responden a su observación "
           "sobre cómo se articulan los diez pasos y cómo se calculan las cuatro "
           "probabilidades.\n\n"
           "Tiempo: 1 minuto.")

    # =====================================================================
    # D2 — Qué problema queremos resolver
    # =====================================================================
    s = _diapositiva(prs, "¿Qué problema queremos resolver?",
                     "Un registro no es todavía un contenido interpretado")

    _texto(s, "Los procesos institucionales no consisten solamente en almacenar registros.",
           0.55, 1.62, 12.2, 0.4, tam=16, negrita=True, color=NEGRO)

    _caja(s, 0.55, 2.18, 5.85, 1.28, relleno=RGBColor(0xF2, 0xF2, 0xF2))
    _texto(s, "REGISTRO DE DATOS", 0.85, 2.34, 5.3, 0.35, tam=14, negrita=True, color=GRIS)
    _texto(s, "«Cálculo I, grupo 01, 3 créditos, aula 302».",
           0.85, 2.70, 5.3, 0.65, tam=13, color=GRIS)

    _caja(s, 6.9, 2.18, 5.85, 1.28, relleno=RGBColor(0xE4, 0xEE, 0xF7),
          borde=AZUL_CLARO, ancho_borde=1.6)
    _texto(s, "CONTENIDO INTERPRETADO EN SU CONTEXTO", 7.2, 2.34, 5.3, 0.35,
           tam=14, negrita=True, color=AZUL)
    _texto(s,
           "La misma asignatura, con su plan, su responsable, las reglas que le "
           "aplican, las evidencias que la sustentan y la decisión de una autoridad "
           "competente.",
           7.2, 2.70, 5.3, 0.65, tam=11.5, color=GRIS)

    _texto(s, "El dato adquiere sentido cuando se relaciona con:", 0.55, 3.68, 12.2, 0.38,
           tam=15, negrita=True, color=NEGRO)

    relaciones = [
        ("Una actividad", "qué se hace"), ("Una asignatura o contenido", "sobre qué"),
        ("Un plan", "en qué marco"), ("Un responsable", "quién responde"),
        ("Una regla", "bajo qué criterio"), ("Una evidencia", "con qué respaldo"),
        ("Una decisión", "qué se resolvió"), ("Una autoridad competente", "quién puede decidir"),
    ]
    for i, (titulo, papel) in enumerate(relaciones):
        col = i % 4
        fil = i // 4
        x = 0.55 + col * 3.12
        y = 4.15 + fil * 1.06
        _caja(s, x, y, 2.92, 0.92, relleno=BLANCO, borde=GRIS_BORDE)
        _texto(s, titulo, x + 0.16, y + 0.11, 2.6, 0.34, tam=12, negrita=True, color=AZUL)
        _texto(s, papel, x + 0.16, y + 0.46, 2.6, 0.34, tam=10.5, color=GRIS)

    _texto(s,
           "Propósito: reconstruir ese criterio funcional para que un sistema "
           "inteligente pueda analizar contenido institucional.",
           0.55, 6.42, 12.2, 0.42, tam=14, negrita=True, color=AZUL)

    _pie(s, "Unidad de análisis: (Periodo, IdAsignatura, Grupo) · "
            "Fuente: reconstrucción documental del proceso")
    _notas(s,
           "Idea central: la Universidad no guarda «datos», guarda decisiones "
           "respaldadas por evidencia y reglas. El algoritmo tiene que reconstruir "
           "ese criterio, no la personalidad de un directivo.\n\n"
           "Usar el contraste de la diapositiva: el mismo registro, leído como fila, "
           "no dice nada; leído en su contexto institucional, dice si la oferta es "
           "coherente.\n\n"
           "Si preguntan «¿esto no es simplemente un sistema de reglas?»: al principio "
           "sí, y eso es deliberado. Las reglas documentadas son el punto de partida "
           "verificable; lo que se añade después es la capacidad de relacionar "
           "evidencias y de declarar incertidumbre cuando no alcanzan.\n\n"
           "Tiempo: 2 minutos.")

    # =====================================================================
    # D3 — Resultado que buscamos construir
    # =====================================================================
    s = _diapositiva(prs, "Resultado que buscamos construir",
                     "Una trayectoria de discernimiento reproducible, no una aprobación")

    etapas = ["Contenido", "Evidencias", "Relaciones", "Reglas",
              "Juicio", "Probabilidad", "Calibración", "Decisión"]
    ancho_caja = 1.44
    separacion = 0.075
    x_ini = 0.55
    for i, etapa in enumerate(etapas):
        x = x_ini + i * (ancho_caja + separacion)
        color = AZUL if i < 6 else AZUL_CLARO
        _caja(s, x, 1.72, ancho_caja, 0.78, relleno=color, borde=color)
        _texto(s, etapa, x + 0.06, 1.90, ancho_caja - 0.12, 0.45, tam=12.5,
               negrita=True, color=BLANCO, alineacion=PP_ALIGN.CENTER)
        if i < len(etapas) - 1:
            flecha = s.shapes.add_shape(
                MSO_SHAPE.RIGHT_ARROW,
                Inches(x + ancho_caja + 0.005), Inches(2.0),
                Inches(separacion - 0.01), Inches(0.22),
            )
            flecha.fill.solid()
            flecha.fill.fore_color.rgb = GRIS_BORDE
            flecha.line.fill.background()
            flecha.shadow.inherit = False

    _texto(s, "La salida del algoritmo debe responder:", 0.55, 2.85, 12.2, 0.38,
           tam=15, negrita=True, color=NEGRO)

    preguntas = [
        "¿Qué se está evaluando?",
        "¿Qué evidencias lo sustentan?",
        "¿De dónde vienen?",
        "¿Qué reglas aplican?",
        "¿Qué inconsistencias existen?",
        "¿Qué tan confiable es el juicio?",
        "¿Qué debe ocurrir después?",
    ]
    for i, p in enumerate(preguntas):
        col = i % 4
        fil = i // 4
        x = 0.55 + col * 3.12
        y = 3.32 + fil * 0.62
        _texto(s, f"◦  {p}", x, y, 3.0, 0.5, tam=12, color=GRIS)

    _caja(s, 0.55, 4.78, 5.85, 1.55, relleno=RGBColor(0xE4, 0xEE, 0xF7), borde=AZUL_CLARO,
          ancho_borde=1.8)
    _texto(s, "DISCERNIMIENTO ARTIFICIAL", 0.85, 4.94, 5.3, 0.34, tam=14, negrita=True, color=AZUL)
    _texto(s, "Capacidad funcional de análisis y evaluación.",
           0.85, 5.30, 5.3, 0.85, tam=13, color=GRIS)

    _caja(s, 6.9, 4.78, 5.85, 1.55, relleno=RGBColor(0xFB, 0xEE, 0xEE), borde=ROJO,
          ancho_borde=1.8)
    _texto(s, "APROBACIÓN INSTITUCIONAL", 7.2, 4.94, 5.3, 0.34, tam=14, negrita=True, color=ROJO)
    _texto(s, "Decisión que continúa siendo competencia de la autoridad correspondiente.",
           7.2, 5.30, 5.3, 0.85, tam=13, color=GRIS)

    _caja(s, 0.55, 6.2, 12.2, 0.62, relleno=GRIS_CLARO, borde=GRIS_BORDE)
    _texto(s,
           "Qué emula el algoritmo:  reproduce el criterio DECLARADO del escenario "
           "experimental —las reglas que el mundo sintético define— y arroja un resultado "
           "trazable. No emula el criterio institucional real, que aún no se ha medido.",
           0.75, 6.32, 11.8, 0.44, tam=10.5, negrita=True, color=GRIS,
           alineacion=PP_ALIGN.CENTER)

    _pie(s, "Una probabilidad de consistencia NO es una aprobación institucional")
    _notas(s,
           "Recorrer la cadena de izquierda a derecha, señalando que cada flecha es una "
           "transformación con insumos y productos identificables, no un paso retórico.\n\n"
           "Detenerse en las dos cajas inferiores: es la distinción que más importa "
           "defender. El sistema puede decir «esta oferta es inconsistente y aquí está "
           "la evidencia»; no puede decir «esta oferta queda aprobada». La aprobación "
           "requiere autoridad, y la autoridad no se delega a un algoritmo.\n\n"
           "Anticipar la pregunta del profesor Fabián: «¿y cómo se calcula cada flecha?». "
           "Responder: las diapositivas 8 a 14 desarrollan exactamente eso, y la 10 "
           "desarrolla la cadena probabilística paso a paso.\n\n"
           "Tiempo: 2 minutos.")

    # =====================================================================
    # D4 — Condiciones previas
    # =====================================================================
    s = _diapositiva(prs, "Condiciones previas: ¿qué necesita el algoritmo?",
                     "Sin estos insumos, los diez pasos no tienen sobre qué operar")

    izq = [
        "Reconstrucción del proceso humano",
        "Identificación de responsables funcionales",
        "Identificación de actividades y secuencias",
        "Reglas y criterios documentados",
        "Fuentes de información",
        "Diccionario de datos",
    ]
    der = [
        "Identificadores y claves de relación",
        "Trazabilidad temporal",
        "Evidencias de decisiones anteriores",
        "Unidades de análisis comparables",
        "Decisiones humanas independientes",
        "Criterios de clasificación y abstención",
    ]
    _texto(s, "Insumos requeridos", 0.55, 1.62, 6.0, 0.36, tam=15, negrita=True, color=AZUL)
    _vinetas(s, izq, 0.62, 2.02, 5.8, 2.35, tam=12.5)
    _vinetas(s, der, 6.82, 2.02, 5.9, 2.35, tam=12.5)

    _texto(s, "Tres estados de la información — no confundirlos", 0.55, 4.28, 12.2, 0.38,
           tam=15, negrita=True, color=NEGRO)

    estados = [
        ("DOCUMENTADO", "Está en un documento verificable. Es el estado más fuerte.", VERDE),
        ("RELATADO", "Alguien lo describe en una entrevista. Es un indicio, no una prueba.", RGBColor(0xB4, 0x7A, 0x00)),
        ("NO CONFIRMADO", "Se supone pero no se ha podido verificar. Debe declararse así.", ROJO),
    ]
    for i, (titulo, descripcion, color) in enumerate(estados):
        x = 0.55 + i * 4.12
        _caja(s, x, 4.72, 3.92, 1.18, relleno=BLANCO, borde=color, ancho_borde=1.8)
        _texto(s, titulo, x + 0.18, 4.86, 3.6, 0.32, tam=12.5, negrita=True, color=color)
        _texto(s, descripcion, x + 0.18, 5.20, 3.6, 0.62, tam=11, color=GRIS)

    _caja(s, 0.55, 6.06, 12.2, 0.82, relleno=RGBColor(0xFB, 0xEE, 0xEE), borde=ROJO,
          ancho_borde=1.6)
    _texto(s,
           "Distinción crítica:  la reconstrucción del proceso permite obtener el mapa "
           "funcional y las reglas candidatas. NO equivale a disponer de etiquetas humanas "
           "independientes para cada unidad con la que después se calibrarán probabilidades.",
           0.75, 6.20, 11.8, 0.6, tam=12, negrita=True, color=ROJO)

    _pie(s, "Estado de cada insumo declarado: documentado · relatado · no confirmado")
    _notas(s,
           "Esta diapositiva responde a una pregunta que suele venir después: «¿y de dónde "
           "sacan las reglas?». La respuesta honesta es que vienen de tres fuentes con "
           "distinta fuerza probatoria, y hay que decirlo.\n\n"
           "Insistir en la franja roja. Es la confusión más costosa del proyecto: creer que "
           "por haber reconstruido el proceso ya se tienen etiquetas humanas para calibrar. "
           "No es así. La reconstrucción da el mapa y las reglas; las etiquetas humanas "
           "requieren evaluadores reales, cegamiento y autorización.\n\n"
           "Si preguntan cuáles de estos insumos ya existen: el proceso está reconstruido "
           "documentalmente, el diccionario de datos y las unidades de análisis están "
           "construidos, y las decisiones humanas independientes son justamente lo que "
           "falta.\n\n"
           "Tiempo: 2 minutos.")

    # =====================================================================
    # D5 — Estructura de datos y unidad de análisis
    # =====================================================================
    s = _diapositiva(prs, "Estructura de datos y unidad de análisis",
                     "Una unidad analítica no es una fila")

    _caja(s, 0.55, 1.58, 12.2, 1.02, relleno=RGBColor(0xE4, 0xEE, 0xF7), borde=AZUL_CLARO,
          ancho_borde=1.8)
    _texto(s, "u_i = (Periodo, IdAsignatura, Grupo)", 0.85, 1.78, 11.6, 0.62,
           tam=22, negrita=True, color=AZUL, alineacion=PP_ALIGN.CENTER)

    tablas = [
        ("UNIDADES", ["unidad_analisis_id", "periodo", "id_asignatura", "grupo",
                      "programa", "plan", "nivel_formacion"]),
        ("REGISTROS_ORIGEN", ["registro_id", "fuente", "unidad_analisis_id",
                              "fecha_disponibilidad", "valor", "procedencia"]),
        ("RELACIONES", ["asignatura_id", "grupo_id", "docente_id",
                        "espacio_id", "horario_id"]),
        ("EVIDENCIAS", ["evidencia_id", "tipo", "regla", "fuente",
                        "estado", "temporalidad"]),
        ("DECISIONES", ["decision_id", "unidad_analisis_id", "responsable",
                        "resultado", "justificacion", "fecha"]),
    ]
    for i, (nombre, campos) in enumerate(tablas):
        x = 0.55 + i * 2.48
        _caja(s, x, 2.78, 2.32, 0.44, relleno=AZUL, borde=AZUL)
        _texto(s, nombre, x + 0.08, 2.85, 2.16, 0.32, tam=10.5, negrita=True,
               color=BLANCO, alineacion=PP_ALIGN.CENTER)
        _caja(s, x, 3.22, 2.32, 1.62, relleno=BLANCO, borde=GRIS_BORDE)
        _texto(s, "\n".join(campos), x + 0.13, 3.32, 2.1, 1.45, tam=9, color=GRIS)

    _texto(s, "Ejemplo real de consolidación (unidad 2026-1S::ASIG_PRE_0000::G01)",
           0.55, 4.98, 12.2, 0.34, tam=14, negrita=True, color=NEGRO)

    metricas_consolidacion = [
        ("15", "registros de origen"),
        ("10", "circuitos de información"),
        ("1", "unidad analítica"),
        ("2", "campos ausentes (no imputados)"),
        ("1", "relación docente conservada"),
        ("0", "duplicados eliminados"),
    ]
    for i, (valor, etiqueta) in enumerate(metricas_consolidacion):
        x = 0.55 + i * 2.06
        _caja(s, x, 5.38, 1.92, 0.94, relleno=GRIS_CLARO, borde=GRIS_BORDE)
        _texto(s, valor, x + 0.08, 5.46, 1.76, 0.36, tam=17, negrita=True,
               color=AZUL, alineacion=PP_ALIGN.CENTER)
        _texto(s, etiqueta, x + 0.08, 5.84, 1.76, 0.42, tam=8.5, color=GRIS,
               alineacion=PP_ALIGN.CENTER)

    _caja(s, 0.55, 6.44, 12.2, 0.52, relleno=RGBColor(0xFB, 0xEE, 0xEE), borde=ROJO,
          ancho_borde=1.5)
    _texto(s,
           "Inscripciones, ocupación y calificaciones posteriores NO pueden usarse como si "
           "hubieran estado disponibles antes de formular la oferta.",
           0.75, 6.55, 11.8, 0.36, tam=11.5, negrita=True, color=ROJO)

    _pie(s, "Registros originales → registros consolidados → unidades → eventos de decisión")
    _notas(s,
           "Empezar por la fórmula: la unidad es la tripleta periodo–asignatura–grupo. "
           "Es la unidad sobre la que una autoridad decide.\n\n"
           "Recorrer las cinco tablas señalando que son un modelo conceptual, y que las "
           "flechas entre ellas son las claves de relación. Lo importante: los registros "
           "de origen NO se borran al consolidar; se conservan para poder auditar.\n\n"
           "El ejemplo es real, tomado de la ejecución: quince registros de diez circuitos "
           "distintos producen una sola unidad. Dos campos estaban ausentes y se conservaron "
           "ausentes; no se rellenaron con cero. Un docente quedó como relación, no como "
           "número.\n\n"
           "Cerrar con la franja roja: es la misma advertencia del paso 2, aplicada a los "
           "datos. Si se pregunta cómo se garantiza, decir que hay una guarda automática "
           "que se ejecuta en cada corrida y publica su veredicto.\n\n"
           "Tiempo: 3 minutos.")

    # =====================================================================
    # D6 — Reconstrucción del proceso humano
    # =====================================================================
    s = _diapositiva(prs, "Reconstrucción del proceso humano",
                     "El modelo funcional que se desea trasladar a la arquitectura")

    actores = ["Coordinación", "Secretaría Académica", "Registro y Control",
               "Autoridad académica"]
    for i, actor in enumerate(actores):
        x = 0.9 + i * 3.05
        _caja(s, x, 1.82, 2.7, 0.82, relleno=AZUL, borde=AZUL)
        _texto(s, actor, x + 0.1, 2.02, 2.5, 0.5, tam=13.5, negrita=True,
               color=BLANCO, alineacion=PP_ALIGN.CENTER)
        if i < len(actores) - 1:
            flecha = s.shapes.add_shape(
                MSO_SHAPE.RIGHT_ARROW, Inches(x + 2.73), Inches(2.08),
                Inches(0.29), Inches(0.3))
            flecha.fill.solid()
            flecha.fill.fore_color.rgb = GRIS_BORDE
            flecha.line.fill.background()
            flecha.shadow.inherit = False

    _texto(s,
           "Secuencia reconstruida documentalmente. No se afirma que todos los procesos "
           "institucionales usen exactamente esta secuencia.",
           0.9, 2.76, 11.5, 0.36, tam=11, cursiva=True, color=GRIS)

    _texto(s, "Qué produce la reconstrucción", 0.55, 3.22, 12.2, 0.36,
           tam=15, negrita=True, color=AZUL)

    productos = [
        ("Mapa de actividades", "qué se hace en cada etapa y en qué orden"),
        ("Responsables funcionales", "quién tiene competencia sobre cada decisión"),
        ("Documentos intervinientes", "qué soporte existe y dónde se verifica"),
        ("Reglas candidatas", "los criterios que el proceso parece aplicar"),
        ("Puntos de control", "dónde se devuelve, se escala o se detiene"),
    ]
    for i, (titulo, descripcion) in enumerate(productos):
        y = 3.62 + i * 0.6
        _caja(s, 0.55, y, 12.2, 0.52, relleno=BLANCO, borde=GRIS_BORDE)
        _texto(s, titulo, 0.75, y + 0.09, 3.5, 0.34, tam=11.5, negrita=True, color=AZUL)
        _texto(s, descripcion, 4.35, y + 0.09, 8.2, 0.34, tam=11.5, color=GRIS)

    _texto(s, "Cuatro actividades distintas — no confundirlas", 0.55, 6.72, 12.2, 0.32,
           tam=13, negrita=True, color=NEGRO)
    _texto(s,
           "Reconstrucción del proceso  ·  Identificación de reglas  ·  Evaluación humana "
           "de unidades concretas  ·  Validación formal institucional",
           0.55, 7.06, 12.2, 0.32, tam=11, color=GRIS)

    _notas(s,
           "Explicar que el flujo se reconstruyó a partir de documentos del proceso, y que "
           "es un modelo funcional: describe responsabilidades y secuencia, no una "
           "certificación de cómo opera la Universidad.\n\n"
           "Recorrer los cinco productos de la reconstrucción. El más importante para la "
           "sustentación es «reglas candidatas»: la reconstrucción produce reglas "
           "candidatas, que después deben clasificarse en documentadas, relatadas o no "
           "confirmadas.\n\n"
           "Cerrar con las cuatro actividades de abajo. Son cuatro cosas diferentes y el "
           "proyecto las trata por separado. De ellas, hoy están hechas las dos primeras; "
           "la tercera requiere evaluadores humanos reales y la cuarta requiere "
           "autorización institucional.\n\n"
           "Tiempo: 2 minutos.")

    # =====================================================================
    # D7 — Vista general de los diez pasos
    # =====================================================================
    s = _diapositiva(prs, "Vista general de los diez pasos",
                     "Un diagrama de conjunto; las diapositivas siguientes desarrollan los pasos críticos")

    pasos = [
        ("1", "Definir la unidad\nde análisis", "Registros → unidades"),
        ("2", "Reconstruir las decisiones\ndel proceso humano", "Roles → evidencias"),
        ("3", "Construir la referencia\nhumana independiente", "Evidencias → etiqueta"),
        ("4", "Ejecutar los cinco\njueces artificiales", "Evidencia → p_raw"),
        ("5", "Construir la cadena\nprobabilística", "p_raw → p_modelo"),
        ("6", "Separar los datos", "TRAIN · VALIDATION · TEST"),
        ("7", "Calibrar mediante PAV", "p_modelo → p_calibrada"),
        ("8", "Evaluar mediante CORP\ny métricas", "Calibración · discriminación"),
        ("9", "Estimar incertidumbre\nmediante Bootstrap", "Réplicas → IC95"),
        ("10", "Aplicar la decisión\ny evaluar mejoras", "p_decision → acción"),
    ]
    for i, (num, titulo, salida) in enumerate(pasos):
        col = i % 5
        fil = i // 5
        x = 0.55 + col * 2.48
        y = 1.72 + fil * 2.42
        _caja(s, x, y, 2.32, 2.18, relleno=BLANCO, borde=GRIS_BORDE)
        circulo = s.shapes.add_shape(
            MSO_SHAPE.OVAL, Inches(x + 0.13), Inches(y + 0.13), Inches(0.5), Inches(0.5))
        circulo.fill.solid()
        circulo.fill.fore_color.rgb = AZUL
        circulo.line.fill.background()
        circulo.shadow.inherit = False
        _texto(s, num, x + 0.13, y + 0.215, 0.5, 0.36, tam=13, negrita=True,
               color=BLANCO, alineacion=PP_ALIGN.CENTER)
        _texto(s, titulo, x + 0.14, y + 0.76, 2.05, 0.78, tam=11, negrita=True, color=AZUL)
        _texto(s, salida, x + 0.14, y + 1.62, 2.05, 0.48, tam=9.5, color=GRIS)

    _caja(s, 0.55, 6.42, 12.2, 0.55, relleno=GRIS_CLARO, borde=GRIS_BORDE)
    _texto(s,
           "Los pasos 1–2 preparan los insumos · los pasos 3–5 construyen el juicio · "
           "los pasos 6–7 protegen y calibran · los pasos 8–10 evalúan, cuantifican "
           "incertidumbre y deciden.",
           0.75, 6.53, 11.8, 0.4, tam=11, color=GRIS, alineacion=PP_ALIGN.CENTER)

    _pie(s, "Cada paso tiene entradas y salidas identificables · "
            "Los pasos 3, 4, 5 y 7 se detallan a continuación")
    _notas(s,
           "Presentar el conjunto en 30 segundos y decir explícitamente que no se va a "
           "leer la lista: cada bloque tiene una función.\n\n"
           "Agrupar: los pasos 1 y 2 preparan los insumos; 3, 4 y 5 construyen el juicio; "
           "6 y 7 protegen el experimento y calibran; 8, 9 y 10 evalúan, cuantifican "
           "incertidumbre y deciden.\n\n"
           "Señalar que debajo de cada número hay una salida concreta: los pasos no son "
           "etapas administrativas, cada uno produce un objeto verificable que alimenta al "
           "siguiente.\n\n"
           "Anunciar el recorrido: el paso 3 y el paso 4 (los cinco jueces) y sobre todo el "
           "paso 5, la cadena probabilística, son los que se van a desarrollar con detalle "
           "porque son los que el profesor Fabián pidió explicar.\n\n"
           "Tiempo: 2 minutos.")

    # =====================================================================
    # =====================================================================
    # D7A-1 — Flujo de técnicas, bucles y métricas de los diez pasos
    # =====================================================================
    from scripts._d_flujo_tecnicas import (
        d_flujo_general, d_tecnicas_y_bucles, d_cadena_y_resultados,
    )
    _args_comunes = (
        Inches, Pt, PP_ALIGN, MSO_SHAPE,
        AZUL, AZUL_CLARO, GRIS, GRIS_CLARO, GRIS_BORDE, ROJO, VERDE, BLANCO, RGBColor,
    )
    d_flujo_general(prs, _diapositiva, _caja, _texto, _notas, _pie, *_args_comunes)
    d_tecnicas_y_bucles(prs, _diapositiva, _caja, _texto, _notas, _pie, *_args_comunes)

    # D7B — Los flujos de trabajo comparados
    # =====================================================================
    s = _diapositiva(prs, "Los flujos de trabajo que se comparan",
                     "Mismo contenido de entrada y la misma referencia para todos")

    _caja(s, 0.55, 1.6, 12.2, 0.66, relleno=RGBColor(0xE4, 0xEE, 0xF7), borde=AZUL_CLARO,
          ancho_borde=1.8)
    _texto(s,
           "Mismo contenido de entrada  ·  mismas 764 unidades de prueba  ·  misma referencia "
           "independiente  ·  misma partición congelada",
           0.75, 1.74, 11.8, 0.4, tam=12.5, negrita=True, color=AZUL,
           alineacion=PP_ALIGN.CENTER)

    flujos = [
        ("A-IA", "Cinco jueces especializados y motor de discernimiento",
         "Agentes que evalúan cada aspecto del contenido y combinan sus probabilidades.",
         "0,7941", "0,5000", VERDE),
        ("H-SIM", "Cuatro roles institucionales simulados",
         "Coordinación, decanatura, secretaría y registro evalúan según su competencia.",
         "0,5000", "0,5000", ROJO),
    ]
    for i, (sigla, titulo, descripcion, auc_txt, _b, color) in enumerate(flujos):
        x = 0.55 + i * 6.3
        _caja(s, x, 2.5, 5.9, 2.9, relleno=BLANCO, borde=color, ancho_borde=2.2)
        _caja(s, x, 2.5, 5.9, 0.52, relleno=color, borde=color)
        _texto(s, sigla, x + 0.2, 2.58, 1.4, 0.36, tam=15, negrita=True,
               color=BLANCO, alineacion=PP_ALIGN.CENTER)
        _texto(s, titulo, x + 1.55, 2.6, 4.2, 0.4, tam=11.5, negrita=True, color=BLANCO)
        _texto(s, descripcion, x + 0.22, 3.16, 5.45, 0.72, tam=11, color=GRIS)

        _caja(s, x + 0.22, 3.96, 5.45, 1.2, relleno=RGBColor(0xF7, 0xF9, 0xFC),
              borde=GRIS_BORDE, ancho_borde=0.75)
        _texto(s, "AUC-ROC medido en TEST", x + 0.4, 4.04, 5.1, 0.28, tam=9.5, color=GRIS)
        _texto(s, auc_txt, x + 0.4, 4.32, 1.55, 0.5, tam=23, negrita=True, color=color)
        etiqueta = ("Discrimina: ordena mejor que el azar"
                    if sigla == "A-IA"
                    else "NO discrimina: ordena como el azar")
        # La etiqueta se coloca DEBAJO del numero, no al lado: compartir la misma
        # banda horizontal producia texto montado sobre la cifra.
        _texto(s, etiqueta, x + 0.4, 4.8, 5.1, 0.28, tam=9, cursiva=True, color=color)

    _texto(s,
           "Conclusión medida:  el flujo de agentes especializados discrimina; el flujo de "
           "roles simulados, tal como está construido hoy, NO aporta señal discriminativa.",
           0.55, 5.56, 12.2, 0.4, tam=12, negrita=True, color=NEGRO,
           alineacion=PP_ALIGN.CENTER)

    _caja(s, 0.55, 6.06, 12.2, 0.84, relleno=RGBColor(0xFB, 0xEE, 0xEE), borde=ROJO,
          ancho_borde=1.6)
    _texto(s,
           "Se declara sin atenuación:  el flujo H-SIM obtuvo AUC 0,5000 exacto, es decir, "
           "ninguna capacidad de discriminación. Es un resultado negativo y se publica como "
           "tal. No se declara superioridad de ningún flujo: solo se reporta lo medido sobre "
           "las mismas unidades.",
           0.75, 6.18, 11.8, 0.62, tam=10.5, color=ROJO)

    _pie(s, "Los flujos H-SIM y A-IA son los medidos en esta ejecución · "
            "Un tercer flujo híbrido queda como línea de trabajo futura")
    _notas(s,
           "Esta diapositiva responde a la pregunta «¿contra qué se compara el algoritmo?».\n\n"
           "Lo primero y más importante: la comparación es limpia. Mismo contenido de entrada, "
           "exactamente las mismas 764 unidades de prueba, la misma referencia independiente y "
           "la misma partición congelada. Si los conjuntos de unidades difirieran, no se "
           "declararía ganador; se diría que el diseño no permite atribuir la diferencia al "
           "flujo.\n\n"
           "Recorrer los dos flujos. A-IA es el motor: cinco agentes especializados cuyas "
           "probabilidades se combinan. H-SIM son los cuatro roles institucionales simulados "
           "que ya describí en la diapositiva del proceso humano.\n\n"
           "Llegar al resultado sin rodeos: **A-IA obtiene AUC 0,7941 y H-SIM obtiene 0,5000 "
           "exacto.** Un AUC de 0,5 significa que el flujo ordena los casos exactamente como "
           "el azar: no discrimina nada.\n\n"
           "Esto es incómodo y hay que decirlo así. La implicación es que los roles simulados, "
           "tal como están construidos hoy, no aportan capacidad discriminativa. No es un "
           "defecto del diseño experimental: es un hallazgo sobre el componente.\n\n"
           "Si preguntan por qué entonces se conservan los roles: porque cumplen una función "
           "distinta —producen las decisiones trazables y la justificación que exige el "
           "proceso— aunque su probabilidad no discrimine. Y porque el flujo híbrido, que "
           "remite a revisión humana los casos inciertos, es la línea de trabajo que sigue.\n\n"
           "No mencionar un tercer flujo con resultados: no existe artefacto medido. Se puede "
           "mencionar como línea futura.\n\n"
           "Tiempo: 3 minutos.")

    # =====================================================================
    # D7C — Las cinco etapas: ejecutado y propuesto
    # =====================================================================
    s = _diapositiva(prs, "Cinco etapas de evaluación por unidad",
                     "Lo que el motor ejecuta hoy y la secuencia que se propone")

    _caja(s, 0.55, 1.6, 5.9, 0.5, relleno=AZUL, borde=AZUL)
    _texto(s, "EJECUTADO — cinco agentes en paralelo", 0.75, 1.68, 5.5, 0.36, tam=12.5,
           negrita=True, color=BLANCO, alineacion=PP_ALIGN.CENTER)
    _caja(s, 6.85, 1.6, 5.9, 0.5, relleno=RGBColor(0x2E, 0x8B, 0x57),
          borde=RGBColor(0x2E, 0x8B, 0x57))
    _texto(s, "PROPUESTO — secuencia encadenada", 7.05, 1.68, 5.5, 0.36, tam=12.5,
           negrita=True, color=BLANCO, alineacion=PP_ALIGN.CENTER)

    etapas = [
        ("F1", "Identificación\ndel contenido"),
        ("F2", "Procedencia\ny trazabilidad"),
        ("F3", "Relaciones\ny coherencia"),
        ("F4", "Condiciones\nnormativas"),
        ("F5", "Temporalidad\ny contradicción"),
    ]
    for i, (codigo, nombre) in enumerate(etapas):
        # Columna izquierda: paralelo, todos desde la misma unidad.
        y = 2.24 + i * 0.78
        _caja(s, 2.6, y, 3.85, 0.66, relleno=BLANCO, borde=AZUL_CLARO, ancho_borde=1.5)
        _texto(s, codigo, 2.72, y + 0.14, 0.5, 0.36, tam=12, negrita=True, color=AZUL)
        _texto(s, nombre.replace("\n", " "), 3.28, y + 0.14, 3.05, 0.4, tam=10, color=GRIS)
        # Columna derecha: secuencial, encadenado.
        _caja(s, 6.85, y, 5.9, 0.66, relleno=BLANCO, borde=RGBColor(0xB7, 0xDF, 0xC7),
              ancho_borde=1.5)
        _texto(s, codigo, 6.97, y + 0.14, 0.5, 0.36, tam=12, negrita=True,
               color=RGBColor(0x2E, 0x8B, 0x57))
        _texto(s, nombre.replace("\n", " "), 7.53, y + 0.14, 5.05, 0.4, tam=10, color=GRIS)

    _caja(s, 0.55, 2.24, 1.9, 3.62, relleno=RGBColor(0xE4, 0xEE, 0xF7), borde=AZUL_CLARO)
    _texto(s, "1 UNIDAD\nANALÍTICA", 0.65, 3.7, 1.7, 0.7, tam=11, negrita=True,
           color=AZUL, alineacion=PP_ALIGN.CENTER)

    _texto(s,
           "En paralelo: cada agente recibe la MISMA evidencia de la unidad, sin ver la salida "
           "de los demás. Sus cinco probabilidades se combinan después.",
           0.62, 5.98, 5.8, 0.62, tam=9.5, color=GRIS)

    _texto(s,
           "Encadenado (propuesto): cada etapa recibe además la salida de la anterior, de modo "
           "que la trayectoria acumula contexto.",
           6.9, 5.98, 5.85, 0.62, tam=9.5, color=GRIS)

    _caja(s, 0.55, 6.68, 12.2, 0.44, relleno=GRIS_CLARO, borde=GRIS_BORDE)
    _texto(s,
           "Ambas variantes forman la trayectoria por agrupación de registros: 15 registros → "
           "1 unidad → 5 evaluaciones → 1 probabilidad combinada → 1 decisión.",
           0.75, 6.77, 11.8, 0.3, tam=10, color=GRIS, alineacion=PP_ALIGN.CENTER)

    _notas(s,
           "Aquí conviene ser muy preciso, porque es fácil confundir dos cosas.\n\n"
           "**Lo que está implementado y medido:** los cinco agentes se ejecutan EN PARALELO. "
           "Cada uno recibe la misma evidencia de la unidad y ninguno ve la salida de los "
           "demás. Después sus cinco probabilidades se combinan con pesos aprendidos. Eso es "
           "lo que produce el AUC 0,7941 de la diapositiva anterior.\n\n"
           "**Lo que se propone como evolución:** encadenarlos. Cada etapa recibiría además la "
           "salida de la etapa anterior, de modo que la trayectoria acumule contexto. La "
           "ventaja esperada es que F3 pueda contrastar lo que F1 identificó y F2 verificó, y "
           "que F5 detecte contradicciones usando todo lo anterior.\n\n"
           "Es importante no presentar el encadenamiento como si ya estuviera medido. Hoy la "
           "evidencia disponible es la del paralelo.\n\n"
           "Si preguntan por qué no se encadenó desde el principio: porque en paralelo se "
           "puede medir la contribución INDIVIDUAL de cada agente por ablación, cosa que en "
           "cascada es mucho más difícil. Primero se verifica quién aporta; después se "
           "encadena. Y de hecho esa medición reveló que solo dos de los cinco aportan señal, "
           "que es información que necesito antes de decidir cómo encadenar.\n\n"
           "Cerrar con la franja: en ambas variantes, la unidad de análisis es la misma —la "
           "agrupación de registros en periodo, asignatura y grupo— y produce una sola "
           "decisión por unidad.\n\n"
           "Tiempo: 3 minutos.")

    # =====================================================================
    # D8 — Paso 3: la referencia
    # =====================================================================
    s = _diapositiva(prs, "Paso 3 · ¿Cómo se construye la referencia?",
                     "Sin referencia independiente no se puede saber si el juicio es correcto")

    _texto(s, "Diseño de referencia con evaluadores humanos independientes", 0.55, 1.6, 12.2, 0.36,
           tam=15, negrita=True, color=AZUL)

    _caja(s, 0.55, 2.0, 5.85, 2.28, relleno=BLANCO, borde=AZUL_CLARO, ancho_borde=1.8)
    _texto(s, "EVALUADOR A", 0.8, 2.14, 5.3, 0.32, tam=13, negrita=True, color=AZUL)
    _vinetas(s, [
        "Evalúa la misma unidad",
        "Recibe las mismas evidencias autorizadas",
        "NO observa la predicción de la IA",
        "NO conoce la decisión del evaluador B",
        "Justifica su respuesta",
    ], 0.85, 2.5, 5.3, 1.7, tam=11, espaciado=1.0)

    _caja(s, 6.9, 2.0, 5.85, 2.28, relleno=BLANCO, borde=AZUL_CLARO, ancho_borde=1.8)
    _texto(s, "EVALUADOR B", 7.15, 2.14, 5.3, 0.32, tam=13, negrita=True, color=AZUL)
    _vinetas(s, [
        "Evalúa la misma unidad",
        "Recibe las mismas evidencias autorizadas",
        "NO observa la predicción de la IA",
        "NO conoce la decisión del evaluador A",
        "Justifica su respuesta",
    ], 7.2, 2.5, 5.3, 1.7, tam=11, espaciado=1.0)

    _caja(s, 0.55, 4.44, 12.2, 0.72, relleno=RGBColor(0xE4, 0xEE, 0xF7), borde=AZUL_CLARO)
    _texto(s,
           "De ahí se analizan los DESACUERDOS: porcentaje de acuerdo · matriz de "
           "contingencia · Kappa de Cohen.",
           0.75, 4.62, 11.8, 0.4, tam=12, negrita=True, color=AZUL,
           alineacion=PP_ALIGN.CENTER)

    _texto(s, "Categorías de clasificación", 0.55, 5.3, 6.0, 0.34,
           tam=13.5, negrita=True, color=NEGRO)
    categorias = ["CONSISTENTE", "NO CONSISTENTE", "INDETERMINADO", "CONTRADICTORIO",
                  "FUERA DE COMPETENCIA"]
    for i, cat in enumerate(categorias):
        x = 0.55 + i * 2.48
        color = ROJO if cat in ("INDETERMINADO", "FUERA DE COMPETENCIA") else BLANCO
        borde = ROJO if cat in ("INDETERMINADO", "FUERA DE COMPETENCIA") else GRIS_BORDE
        _caja(s, x, 5.66, 2.32, 0.52, relleno=color if color == ROJO else BLANCO,
              borde=borde, ancho_borde=1.5)
        _texto(s, cat, x + 0.06, 5.78, 2.2, 0.34, tam=9.5, negrita=True,
               color=BLANCO if color == ROJO else GRIS, alineacion=PP_ALIGN.CENTER)

    _texto(s,
           "INDETERMINADO y FUERA DE COMPETENCIA nunca se convierten en negativos: salen del "
           "cálculo binario y se cuentan como abstención.",
           0.55, 6.3, 12.2, 0.36, tam=11, cursiva=True, color=ROJO)

    _caja(s, 0.55, 6.7, 12.2, 0.0, relleno=BLANCO, borde=BLANCO)
    _texto(s,
           "Distinción que debe quedar clara:  Y_ref_sintética  ≠  Y_ref_humana_real",
           0.55, 6.72, 12.2, 0.4, tam=12.5, negrita=True, color=NEGRO,
           alineacion=PP_ALIGN.CENTER)

    _notas(s,
           "Explicar por qué hace falta una referencia: sin ella no hay forma de saber si el "
           "juicio del sistema es correcto. El sistema puede producir un número; la "
           "referencia dice si ese número acierta.\n\n"
           "Recorrer las cinco condiciones de cada evaluador. Las críticas son el cegamiento "
           "(no ven la predicción de la IA) y la independencia mutua (no conocen la decisión "
           "del otro). Sin esas dos condiciones, el acuerdo entre evaluadores no mide acuerdo "
           "real, mide contagio.\n\n"
           "Ser muy claro con la última franja, porque es la pregunta más probable del "
           "profesor Fabián: los números que hoy presento usan una referencia SINTÉTICA, "
           "construida por el simulador desde estados latentes. No es una evaluación humana. "
           "La referencia humana real requiere evaluadores autorizados, y todavía no la "
           "tengo.\n\n"
           "Si preguntan por qué no se usó una referencia humana: porque no hay autorización "
           "ni consentimiento, y no voy a presentar una simulación como si lo fuera.\n\n"
           "Tiempo: 3 minutos.")

    # =====================================================================
    # D9 — Paso 4: los cinco jueces
    # =====================================================================
    s = _diapositiva(prs, "Paso 4 · ¿Qué hace cada uno de los cinco jueces?",
                     "Cinco especialidades distintas sobre la misma unidad")

    jueces = [
        ("F1", "Identificación\ndel contenido", "Qué objeto institucional se está evaluando: "
         "contenido, tipo, atributos y correspondencia con el objeto esperado."),
        ("F2", "Procedencia\ny trazabilidad", "De dónde procede cada dato: fuente, versión, "
         "fecha, integridad y disponibilidad temporal."),
        ("F3", "Relaciones\ny coherencia", "Contrasta asignatura, plan, programa, grupo, "
         "docente, horario y espacios. Busca contradicciones y dependencias."),
        ("F4", "Condiciones\ninstitucionales", "Reglas aplicables y condiciones documentadas: "
         "requisitos, elegibilidad, capacidad, créditos. No inventa reglas."),
        ("F5", "Uso, evidencia operativa\ny validación", "Evidencia de uso posterior y de "
         "intervención de autoridad, presentadas por separado."),
    ]
    for i, (codigo, titulo, descripcion) in enumerate(jueces):
        x = 0.55 + i * 2.48
        _caja(s, x, 1.62, 2.32, 3.24, relleno=BLANCO, borde=GRIS_BORDE)
        _caja(s, x, 1.62, 2.32, 0.62, relleno=AZUL, borde=AZUL)
        _texto(s, codigo, x + 0.08, 1.74, 0.6, 0.38, tam=15, negrita=True,
               color=BLANCO, alineacion=PP_ALIGN.CENTER)
        _texto(s, titulo, x + 0.62, 1.70, 1.62, 0.5, tam=9.5, negrita=True,
               color=BLANCO)
        _texto(s, descripcion, x + 0.13, 2.38, 2.06, 2.35, tam=9.5, color=GRIS)

    _caja(s, 0.55, 5.02, 12.2, 0.92, relleno=GRIS_CLARO, borde=GRIS_BORDE)
    _texto(s, "Cada juez entrega:", 0.75, 5.14, 2.4, 0.32, tam=12, negrita=True, color=AZUL)
    _texto(s,
           "resultado  ·  probabilidad (p_raw)  ·  justificación  ·  evidencias consultadas  ·  "
           "reglas aplicadas  ·  incertidumbre  ·  recomendación  ·  motivo de abstención",
           0.75, 5.48, 11.8, 0.36, tam=10.5, color=GRIS)

    _caja(s, 0.55, 6.08, 12.2, 1.02, relleno=RGBColor(0xFB, 0xEE, 0xEE), borde=ROJO,
          ancho_borde=1.8)
    _texto(s, "Precisión metodológica indispensable", 0.75, 6.18, 11.8, 0.32,
           tam=12, negrita=True, color=ROJO)
    _texto(s,
           "Los cinco jueces se especializan en aspectos distintos, pero para combinar sus "
           "probabilidades estadísticamente deben tener un OBJETIVO DE PREDICCIÓN COMÚN. "
           "No se pueden promediar probabilidades referidas a eventos diferentes. "
           "Y el uso posterior NO se interpreta automáticamente como calidad institucional. "
           "Las cinco probabilidades p_raw alimentan el paso 5.",
           0.75, 6.52, 11.8, 0.52, tam=10, color=GRIS)

    _notas(s,
           "Recorrer los cinco jueces uno por uno. Lo importante no es el nombre sino que "
           "cada uno lee evidencia DISTINTA y aplica un criterio distinto.\n\n"
           "Insistir en F4: no inventa reglas no documentadas. Es la salvaguarda contra un "
           "sistema que se justifica a sí mismo.\n\n"
           "En F5, ser explícito: el uso posterior de una asignatura (cuántos se "
           "inscribieron) NO es evidencia de calidad. Una asignatura muy demandada no es "
           "más coherente, y una con poca demanda no es defectuosa. F5 presenta las dos "
           "dimensiones por separado precisamente para no confundirlas.\n\n"
           "La franja roja es la precisión más importante de esta diapositiva y conviene "
           "decirla despacio: si los jueces predicen cosas distintas, sus probabilidades no "
           "se pueden promediar. En esta arquitectura todos apuntan al mismo evento: «la "
           "unidad cumple los criterios de consistencia definidos».\n\n"
           "Tiempo: 3 minutos.")

    # =====================================================================
    # D10 — Paso 5: la cadena probabilística (DIAPOSITIVA CENTRAL)
    # =====================================================================
    s = _diapositiva(prs, "Paso 5 · La cadena probabilística",
                     "¿De dónde sale cada probabilidad, qué significa y cómo se calcula?")

    cadena = [
        ("p_raw", "Probabilidad original\nde cada juez", "p_raw = (p₁, p₂, p₃, p₄, p₅)", AZUL),
        ("p_modelo", "Combinación de\nlos cinco jueces", "p_modelo = Σ(wⱼ · pⱼ)", AZUL_CLARO),
        ("p_calibrada", "Ajuste isotónico\nPAV", "p_calibrada = g(p_modelo)", RGBColor(0x2E, 0x8B, 0x57)),
        ("p_decisión", "Probabilidad que\nusa la gobernanza", "p_decisión = p_calibrada", RGBColor(0xB4, 0x7A, 0x00)),
    ]
    for i, (sigla, descripcion, formula, color) in enumerate(cadena):
        x = 0.55 + i * 3.12
        _caja(s, x, 1.6, 2.92, 1.72, relleno=BLANCO, borde=color, ancho_borde=2.2)
        _caja(s, x, 1.6, 2.92, 0.46, relleno=color, borde=color)
        _texto(s, sigla, x + 0.1, 1.68, 2.72, 0.32, tam=13.5, negrita=True,
               color=BLANCO, alineacion=PP_ALIGN.CENTER)
        _texto(s, descripcion, x + 0.12, 2.14, 2.68, 0.56, tam=10, color=GRIS)
        _texto(s, formula, x + 0.12, 2.76, 2.68, 0.46, tam=11, negrita=True,
               color=color, alineacion=PP_ALIGN.CENTER)
        if i < 3:
            flecha = s.shapes.add_shape(
                MSO_SHAPE.RIGHT_ARROW, Inches(x + 2.94), Inches(2.28),
                Inches(0.16), Inches(0.3))
            flecha.fill.solid()
            flecha.fill.fore_color.rgb = GRIS_BORDE
            flecha.line.fill.background()
            flecha.shadow.inherit = False

    _texto(s, "Ejemplo numérico completo sobre una unidad real del experimento",
           0.55, 3.46, 12.2, 0.34, tam=13, negrita=True, color=NEGRO)

    filas = [
        ("1", "Probabilidades originales", "p_raw = (0,6594 · 0,7291 · 0,5720 · 0,7037 · 0,7569)"),
        ("2", "Pesos aprendidos en desarrollo",
         "w = (0,1781 · 0,0052 · 0,0000 · 0,3980 · 0,4186)      Σw = 1,0000"),
        ("3", "Combinación convexa",
         "p_modelo = Σ(wⱼ · pⱼ) = 0,1781·0,6594 + … + 0,4186·0,7569 = 0,71628"),
        ("4", "Transformación PAV (escalonada)",
         "bloque isotónico con n = 1.685 · frecuencia observada = 0,27181"),
        ("5", "Probabilidad calibrada", "p_calibrada = 0,27181"),
        ("6", "Política de decisión",
         "umbral = 0,4476 (seleccionado en TRAIN) → 0,27181 < 0,4476"),
        ("7", "Salida",
         "decisión = NO CONSISTENTE  ·  por debajo de la banda  ·  DEVOLVER PARA AJUSTE"),
    ]
    for i, (num, concepto, valor) in enumerate(filas):
        y = 3.86 + i * 0.42
        fondo = GRIS_CLARO if i % 2 == 0 else BLANCO
        _caja(s, 0.55, y, 12.2, 0.38, relleno=fondo, borde=GRIS_BORDE, ancho_borde=0.75)
        _texto(s, num, 0.66, y + 0.055, 0.32, 0.28, tam=10, negrita=True, color=AZUL)
        _texto(s, concepto, 1.02, y + 0.055, 3.4, 0.28, tam=10, negrita=True, color=GRIS)
        _texto(s, valor, 4.5, y + 0.055, 8.15, 0.28, tam=9.5, color=NEGRO)

    _pie(s, "El umbral convierte una probabilidad en una ACCIÓN; no es una nueva probabilidad")
    _notas(s,
           "ESTA ES LA DIAPOSITIVA CENTRAL. Dedicarle el tiempo que haga falta.\n\n"
           "Recorrer las cuatro cajas de arriba despacio, una por una:\n\n"
           "p_raw — es lo que produce cada juez. Como hay cinco, es un vector. Punto clave: "
           "las cinco probabilidades deben referirse al MISMO evento, «la unidad cumple los "
           "criterios de consistencia». Si un juez midiera otra cosa, no se podrían "
           "combinar.\n\n"
           "p_modelo — la combinación. La fórmula es una combinación convexa: los pesos son "
           "no negativos y suman uno. Los pesos NO se eligen a mano ni para mejorar una "
           "métrica: se aprenden con datos de desarrollo, comparando cinco métodos, y el "
           "conjunto de prueba nunca participa. Aquí el método ganador fue la ponderación "
           "por rendimiento fuera de muestra.\n\n"
           "p_calibrada — la corrección. Responde a la pregunta: «si el modelo anuncia 80 %, "
           "¿ocurre en el 80 % de los casos?». En este ejemplo el modelo anunciaba 0,718 y "
           "la frecuencia real era 0,52: estaba sobreconfiado. PAV lo corrige.\n\n"
           "p_decisión — la probabilidad que usa la gobernanza. Aquí hay una decisión de "
           "diseño que conviene defender: p_decisión = p_calibrada. NO se inventa una "
           "cuarta transformación estadística. El umbral no es una probabilidad: convierte "
           "una probabilidad en una acción.\n\n"
           "Recorrer las siete filas del ejemplo numérico. Todas salen de una unidad real de "
           "la ejecución, no de un ejemplo inventado. El paso 5 es el más importante: "
           "0,71824 se convierte en 0,52066, y por eso la unidad cambia de clase.\n\n"
           "Si preguntan por qué el umbral es 0,7142 y no 0,5: porque la combinación convexa "
           "comprime las probabilidades hacia el centro y el 0,5 cae en el borde de esa "
           "banda. El umbral se seleccionó en TRAIN maximizando Balanced Accuracy. Usar 0,5 "
           "fijo bajaría la métrica a 0,50.\n\n"
           "Tiempo: 6 minutos.")

    # =====================================================================
    d_cadena_y_resultados(prs, _diapositiva, _caja, _texto, _notas, _pie, *_args_comunes)

    # D11 — Pasos 6 y 7: separación y PAV
    # =====================================================================
    s = _diapositiva(prs, "Pasos 6 y 7 · Separación de datos y calibración PAV",
                     "La calibración se aprende en desarrollo y se evalúa una sola vez")

    _texto(s, "Separación de datos — qué se hace en cada conjunto", 0.55, 1.58, 12.2, 0.34,
           tam=14, negrita=True, color=AZUL)

    conjuntos = [
        ("TRAIN", "60 % · 2.400 unidades",
         "Estimar pesos y ajustar el calibrador PAV", AZUL),
        ("VALIDATION", "20 % · 800 unidades",
         "Comparar métodos y seleccionar el umbral", AZUL_CLARO),
        ("TEST", "20 % · 800 unidades",
         "Evaluar UNA SOLA VEZ el modelo congelado", ROJO),
    ]
    for i, (nombre, tam, uso, color) in enumerate(conjuntos):
        x = 0.55 + i * 4.12
        _caja(s, x, 1.98, 3.92, 1.18, relleno=BLANCO, borde=color, ancho_borde=1.8)
        _texto(s, nombre, x + 0.18, 2.08, 3.6, 0.32, tam=13, negrita=True, color=color)
        _texto(s, tam, x + 0.18, 2.40, 3.6, 0.28, tam=10.5, color=GRIS)
        _texto(s, uso, x + 0.18, 2.68, 3.6, 0.42, tam=10.5, color=GRIS)

    _texto(s, "El TEST no se usa para estimar pesos ni para ajustar el calibrador.",
           0.55, 3.26, 12.2, 0.32, tam=11.5, cursiva=True, color=ROJO)

    _texto(s, "PAV — Regresión isotónica, paso a paso", 0.55, 3.68, 6.0, 0.34,
           tam=14, negrita=True, color=AZUL)
    pasos_pav = [
        "Ordena las predicciones de menor a mayor",
        "Compara las frecuencias observadas",
        "Identifica bloques que violan la monotonía",
        "Fusiona bloques adyacentes",
        "Calcula promedios ponderados por tamaño",
        "Produce una función monótona no decreciente",
    ]
    _vinetas(s, pasos_pav, 0.62, 4.06, 6.0, 2.0, tam=11, espaciado=1.0)

    if (GRAFICAS / "F15_calibracion_pav.png").exists():
        s.shapes.add_picture(
            str(GRAFICAS / "F15_calibracion_pav.png"),
            Inches(6.9), Inches(3.66), height=Inches(2.42))
        _texto(s, "Curva de calibración tras PAV (TEST)", 6.9, 6.12, 5.85, 0.28,
               tam=9.5, cursiva=True, color=GRIS, alineacion=PP_ALIGN.CENTER)

    _caja(s, 0.55, 6.44, 12.2, 0.62, relleno=RGBColor(0xFB, 0xEE, 0xEE), borde=ROJO,
          ancho_borde=1.6)
    _texto(s,
           "ECE 0,2382 → 0,0281 (mejora, y única meta alcanzada)   ·   AUC 0,7941 → 0,7174 "
           "(empeora −0,0766).  PAV es escalonado: NO es inyectivo y por eso SÍ puede cambiar el AUC.",
           0.75, 6.56, 11.8, 0.4, tam=10, color=ROJO, alineacion=PP_ALIGN.CENTER)

    _notas(s,
           "Explicar por qué se separan los datos: si se evalúa con los mismos datos con los "
           "que se ajustó, el resultado está inflado. La separación no es un formalismo "
           "estadístico, es la diferencia entre medir y medirse a uno mismo.\n\n"
           "Señalar el TEST en rojo: se consume UNA vez, con el modelo congelado. En la "
           "implementación hay un acta que lanza un error si se intenta evaluar dos veces.\n\n"
           "Recorrer los seis pasos de PAV. El paso 5 es el que hace correcto al algoritmo: "
           "el promedio es PONDERADO por tamaño de bloque. Dos bloques de 500 y 5 casos no "
           "pueden pesar igual.\n\n"
           "Explicar la validación dejando uno fuera (LOO): se deja una observación fuera, se "
           "construye el ajuste con las restantes, se repite. ADVERTENCIA importante: si hay "
           "unidades relacionadas por asignatura o docente, LOO por filas NO es suficiente, "
           "porque las observaciones no son independientes. En ese caso se necesita una "
           "variante por grupos.\n\n"
           "Distinguir tres cosas que no son lo mismo: ajustar el calibrador, validar el "
           "ajuste, y evaluar definitivamente su rendimiento.\n\n"
           "Cerrar con la franja: ECE bajó de 0,24 a 0,086 y el AUC prácticamente no se movió. "
           "Eso NO es un fracaso: es la confirmación de que PAV calibra y no discrimina. "
           "Decirlo así demuestra que se entiende la diferencia.\n\n"
           "Tiempo: 4 minutos.")

    # =====================================================================
    # D11B — Para qué sirve la calibración y qué es la incertidumbre
    # =====================================================================
    s = _diapositiva(prs, "Para qué calibrar y qué es la incertidumbre",
                     "Dos conceptos distintos con papeles distintos en la tesis")

    _caja(s, 0.55, 1.6, 6.05, 0.5, relleno=AZUL, borde=AZUL)
    _texto(s, "CALIBRACIÓN — ¿la probabilidad dice la verdad?",
           0.75, 1.68, 5.7, 0.36, tam=12, negrita=True, color=BLANCO,
           alineacion=PP_ALIGN.CENTER)

    _texto(s, "Pregunta que responde:", 0.7, 2.22, 5.75, 0.3, tam=11, negrita=True, color=AZUL)
    _texto(s,
           "Cuando el sistema anuncia un 80 % de confianza, ¿ocurre realmente en el 80 % de "
           "los casos comparables?",
           0.7, 2.52, 5.75, 0.6, tam=10.5, color=GRIS)

    _texto(s, "Para qué sirve en la tesis:", 0.7, 3.2, 5.75, 0.3, tam=11,
           negrita=True, color=AZUL)
    _vinetas(s, [
        "Permite que la gobernanza decida sobre probabilidades honestas, no sobre una creencia inflada.",
        "Hace comparable el juicio del algoritmo con la frecuencia real de los casos.",
        "Sin calibrar, el umbral se aplica a una escala que no significa nada.",
    ], 0.75, 3.5, 5.7, 1.5, tam=9.5, espaciado=1.0)

    _caja(s, 0.7, 5.06, 5.75, 0.98, relleno=RGBColor(0xF7, 0xF9, 0xFC), borde=GRIS_BORDE)
    _texto(s, "Resultado medido (TEST, n = 764)", 0.85, 5.16, 5.45, 0.28, tam=10,
           negrita=True, color=GRIS)
    _texto(s, "ECE  0,2382  →  0,0281", 0.85, 5.46, 5.45, 0.4, tam=14, negrita=True,
           color=RGBColor(0x2E, 0x8B, 0x57))
    _texto(s, "El error de calibración se reduce 8,5 veces. Única meta alcanzada.",
           0.85, 5.82, 5.45, 0.28, tam=9, cursiva=True, color=GRIS)

    _caja(s, 6.7, 1.6, 6.05, 0.5, relleno=RGBColor(0xB4, 0x7A, 0x00),
          borde=RGBColor(0xB4, 0x7A, 0x00))
    _texto(s, "INCERTIDUMBRE — ¿cuánto puede variar esto?",
           6.9, 1.68, 5.7, 0.36, tam=12, negrita=True, color=BLANCO,
           alineacion=PP_ALIGN.CENTER)

    _texto(s, "Dos incertidumbres distintas, no confundirlas:", 6.85, 2.22, 5.75, 0.3,
           tam=11, negrita=True, color=RGBColor(0xB4, 0x7A, 0x00))

    _caja(s, 6.85, 2.56, 5.75, 1.04, relleno=BLANCO, borde=GRIS_BORDE)
    _texto(s, "1 · Incertidumbre DEL JUEZ", 7.0, 2.64, 5.45, 0.3, tam=10.5,
           negrita=True, color=AZUL)
    _texto(s,
           "Cuán seguro está un agente de su propio juicio, según su cobertura de evidencia "
           "y su cercanía al umbral. Se registra por juez y por unidad.",
           7.0, 2.94, 5.45, 0.6, tam=9.5, color=GRIS)

    _caja(s, 6.85, 3.68, 5.75, 1.04, relleno=BLANCO, borde=GRIS_BORDE)
    _texto(s, "2 · Incertidumbre DE LA MÉTRICA", 7.0, 3.76, 5.45, 0.3, tam=10.5,
           negrita=True, color=RGBColor(0xB4, 0x7A, 0x00))
    _texto(s,
           "Cuánto variaría el resultado si la muestra fuera otra. Se estima con bootstrap "
           "agrupado: 1.000 réplicas sobre grupos completos de asignatura.",
           7.0, 4.06, 5.45, 0.6, tam=9.5, color=GRIS)

    _texto(s, "Para qué sirve en la tesis:", 6.85, 4.86, 5.75, 0.3, tam=11,
           negrita=True, color=RGBColor(0xB4, 0x7A, 0x00))
    _vinetas(s, [
        "Impide afirmar un resultado a partir de un único valor puntual.",
        "Obliga a declarar si el intervalo respalda o no la conclusión.",
        "Alimenta la gobernanza: a más incertidumbre, más remisión a revisión humana.",
    ], 6.9, 5.16, 5.7, 1.0, tam=9.5, espaciado=1.0)

    _caja(s, 0.55, 6.2, 12.2, 0.62, relleno=RGBColor(0xFB, 0xEE, 0xEE), borde=ROJO,
          ancho_borde=1.6)
    _texto(s,
           "Papel en el trabajo de grado:  la calibración responde «¿es honesta la "
           "probabilidad?» y la incertidumbre responde «¿es estable la conclusión?». "
           "Ninguna de las dos mejora la discriminación: la miden y la acotan.",
           0.75, 6.32, 11.8, 0.42, tam=10.5, color=ROJO, alineacion=PP_ALIGN.CENTER)

    _notas(s,
           "Esta diapositiva existe porque son dos conceptos que se confunden con frecuencia y "
           "que cumplen papeles distintos en la tesis.\n\n"
           "**Calibración.** Empezar con la pregunta concreta: si el sistema dice 80 por "
           "ciento, ¿ocurre el 80 por ciento de las veces? Eso es todo lo que mide. No mide si "
           "acierta más, ni si ordena mejor: mide si la probabilidad que declara corresponde a "
           "la realidad.\n\n"
           "Para qué sirve: la gobernanza decide aplicando un umbral a la probabilidad. Si esa "
           "probabilidad está inflada, el umbral se aplica sobre una creencia falsa. En la "
           "medición, el ECE pasó de 0,2382 a 0,0281: el error de calibración se redujo 8,5 "
           "veces. Es la única meta de calibración que se alcanza.\n\n"
           "**Incertidumbre.** Aquí hay que distinguir dos cosas que no son lo mismo. La "
           "incertidumbre DEL JUEZ es cuán seguro está un agente de su propio juicio; depende "
           "de cuánta evidencia tuvo disponible. La incertidumbre DE LA MÉTRICA es cuánto "
           "variaría el resultado si la muestra fuera otra; se estima con bootstrap agrupado.\n\n"
           "Para qué sirve: impide afirmar un resultado a partir de un solo número. Es la "
           "diferencia entre decir «obtuve 0,703» y decir «obtuve 0,703 con intervalo "
           "[0,674 · 0,733]».\n\n"
           "Si preguntan qué pasa cuando la incertidumbre es alta: debería remitirse a revisión "
           "humana. Y ahí tengo que reconocer la limitación que ya declaré: en esta ejecución "
           "la banda quedó inoperante porque la señal calibrada es discreta. Es trabajo "
           "pendiente.\n\n"
           "Cerrar con la franja roja, que es la idea que quiero que quede: ninguna de las dos "
           "mejora la discriminación. La calibración no hace que el sistema acierte más; la "
           "incertidumbre no lo hace más preciso. Una dice si la probabilidad es honesta; la "
           "otra, si la conclusión es estable. Confundirlas con «mejorar el resultado» es el "
           "error que quiero evitar.\n\n"
           "Tiempo: 4 minutos.")

    # =====================================================================
    # D12 — Paso 8: CORP
    # =====================================================================
    s = _diapositiva(prs, "Paso 8 · CORP y fiabilidad probabilística",
                     "Correspondencia entre probabilidad anunciada y frecuencia observada")

    if (GRAFICAS / "F17_corp_independiente.png").exists():
        s.shapes.add_picture(
            str(GRAFICAS / "F17_corp_independiente.png"),
            Inches(0.55), Inches(1.6), height=Inches(3.3))

    _texto(s, "Qué publica CORP", 6.6, 1.6, 6.2, 0.34, tam=14, negrita=True, color=AZUL)
    _vinetas(s, [
        "Identificador, versión y partición",
        "ECE con detalle por bin",
        "Descomposición del Brier",
        "Log Loss con recorte declarado",
        "Diagrama de confiabilidad con IC95 por bin",
        "Línea base de la constante trivial",
        "Supuestos y limitaciones",
    ], 6.67, 1.98, 6.1, 2.5, tam=11, espaciado=1.0)

    _caja(s, 6.6, 4.42, 6.15, 0.92, relleno=GRIS_CLARO, borde=GRIS_BORDE)
    _texto(s, "Descomposición de Brier (Murphy)", 6.78, 4.52, 5.8, 0.3,
           tam=12, negrita=True, color=AZUL)
    _texto(s, "BS  =  MCB  −  DSC  +  UNC", 6.78, 4.84, 5.8, 0.36, tam=14,
           negrita=True, color=NEGRO, alineacion=PP_ALIGN.CENTER)

    _caja(s, 0.55, 5.06, 5.85, 1.5, relleno=BLANCO, borde=GRIS_BORDE)
    _texto(s, "Distinción esencial", 0.75, 5.16, 5.5, 0.3, tam=12, negrita=True, color=AZUL)
    _texto(s, "Fiabilidad probabilística: ¿las probabilidades corresponden a las frecuencias?",
           0.75, 5.48, 5.5, 0.45, tam=10.5, color=GRIS)
    _texto(s, "Capacidad discriminativa: ¿el modelo ordena bien los casos?",
           0.75, 5.94, 5.5, 0.45, tam=10.5, color=GRIS)

    _texto(s,
           "Componentes: MCB = descalibración (se desea baja) · DSC = resolución "
           "(se desea alta) · UNC = incertidumbre inherente a la prevalencia.",
           6.6, 5.46, 6.15, 0.62, tam=10, color=GRIS)

    _caja(s, 0.55, 6.68, 12.2, 0.4, relleno=RGBColor(0xFB, 0xEE, 0xEE), borde=ROJO,
          ancho_borde=1.5)
    _texto(s,
           "Una buena curva CORP no demuestra que el sistema comprenda el contenido "
           "institucional: demuestra correspondencia contra esta referencia.",
           0.75, 6.76, 11.8, 0.3, tam=10.5, negrita=True, color=ROJO,
           alineacion=PP_ALIGN.CENTER)

    _notas(s,
           "Aclarar primero qué NO es CORP: no es una gráfica de confiabilidad genérica con "
           "ese nombre. Es un procedimiento con versión, partición declarada, supuestos y "
           "línea base.\n\n"
           "Explicar la gráfica: en el eje horizontal la probabilidad que anuncia el modelo, "
           "en el vertical la frecuencia con la que el evento ocurrió. La diagonal es la "
           "calibración perfecta. Las barras verticales son las brechas, y las barras de "
           "error los intervalos de confianza por bin.\n\n"
           "Desarrollar la descomposición de Brier, porque es la parte que suele preguntarse. "
           "MCB es la descalibración: cuánto se aparta lo anunciado de lo observado; se "
           "quiere baja. DSC es la resolución: cuánto se apartan las frecuencias observadas "
           "de la prevalencia global; se quiere alta. UNC es la incertidumbre inherente a la "
           "prevalencia y no depende del modelo.\n\n"
           "Punto de honestidad: un Brier bajo puede lograrse por buena calibración o por "
           "mala resolución. Por eso se publican los tres componentes y no solo el Brier.\n\n"
           "Mencionar la advertencia de granularidad: un bin con menos de 20 casos no es "
           "interpretable aisladamente, y el ECE depende del número de bins.\n\n"
           "Cerrar con la franja roja. Es la frase que protege la tesis de una crítica "
           "legítima.\n\n"
           "Tiempo: 4 minutos.")

    # =====================================================================
    # D13 — Paso 9: Bootstrap
    # =====================================================================
    s = _diapositiva(prs, "Paso 9 · Bootstrap e incertidumbre",
                     "Una métrica obtenida en una muestra no es suficiente")

    _texto(s, "Procedimiento", 0.55, 1.6, 5.6, 0.34, tam=14, negrita=True, color=AZUL)
    _vinetas(s, [
        "Agrupar por la unidad de dependencia apropiada",
        "Remuestrear GRUPOS COMPLETOS con reemplazo",
        "Recalcular las métricas",
        "Repetir el procedimiento (1.000 réplicas)",
        "Obtener la distribución empírica",
        "Calcular intervalos de confianza al 95 %",
    ], 0.62, 1.98, 5.7, 2.4, tam=11, espaciado=1.0)

    _caja(s, 0.55, 4.5, 5.85, 1.6, relleno=RGBColor(0xFB, 0xEE, 0xEE), borde=ROJO,
          ancho_borde=1.8)
    _texto(s, "Por qué agrupado y no por filas", 0.75, 4.6, 5.5, 0.3,
           tam=12.5, negrita=True, color=ROJO)
    _texto(s,
           "Si dos unidades pertenecen a la misma asignatura, NO son independientes. "
           "Remuestrearlas por separado rompe la estructura de dependencia y produce "
           "intervalos demasiado estrechos: falsa precisión.",
           0.75, 4.94, 5.5, 1.05, tam=10.5, color=GRIS)

    _texto(s, "Evidencia: el agrupamiento es efectivo, no nominal", 6.65, 1.6, 6.1, 0.34,
           tam=13.5, negrita=True, color=AZUL)

    comparacion = [
        ("Grupos totales", "73", "584"),
        ("Grupos con más de una unidad", "6", "180"),
        ("Comparación filas vs. grupos", "no concluyente", "difieren"),
    ]
    _caja(s, 6.65, 1.98, 1.95, 0.42, relleno=AZUL, borde=AZUL)
    _texto(s, "Indicador", 6.7, 2.03, 1.85, 0.32, tam=9, negrita=True, color=BLANCO)
    _caja(s, 8.62, 1.98, 1.3, 0.42, relleno=GRIS, borde=GRIS)
    _texto(s, "Antes", 8.67, 2.03, 1.2, 0.32, tam=9, negrita=True, color=BLANCO,
           alineacion=PP_ALIGN.CENTER)
    _caja(s, 9.94, 1.98, 1.3, 0.42, relleno=VERDE, borde=VERDE)
    _texto(s, "Ahora", 9.99, 2.03, 1.2, 0.32, tam=9, negrita=True, color=BLANCO,
           alineacion=PP_ALIGN.CENTER)
    for i, (indicador, antes, ahora) in enumerate(comparacion):
        y = 2.42 + i * 0.5
        _caja(s, 6.65, y, 1.95, 0.46, relleno=BLANCO, borde=GRIS_BORDE)
        _texto(s, indicador, 6.72, y + 0.06, 1.82, 0.34, tam=8.5, color=GRIS)
        _caja(s, 8.62, y, 1.3, 0.46, relleno=BLANCO, borde=GRIS_BORDE)
        _texto(s, antes, 8.67, y + 0.1, 1.2, 0.3, tam=10, color=GRIS,
               alineacion=PP_ALIGN.CENTER)
        _caja(s, 9.94, y, 1.3, 0.46, relleno=BLANCO, borde=VERDE, ancho_borde=1.5)
        _texto(s, ahora, 9.99, y + 0.1, 1.2, 0.3, tam=10, negrita=True, color=VERDE,
               alineacion=PP_ALIGN.CENTER)

    _caja(s, 6.65, 3.96, 4.6, 2.14, relleno=BLANCO, borde=GRIS_BORDE)
    _texto(s, "Resultados (TEST, n = 764)", 6.8, 4.06, 4.3, 0.3, tam=11, negrita=True, color=AZUL)
    filas_boot = [
        ("AUC-ROC", "0,7172", "[0,6888 · 0,7478]"),
        ("Balanced Accuracy", "0,7027", "[0,6736 · 0,7330]"),
        ("Macro-F1", "0,7025", "[0,6702 · 0,7372]"),
        ("MCC", "0,4509", "[0,3915 · 0,5137]"),
    ]
    for i, (metrica, media, ic) in enumerate(filas_boot):
        y = 4.42 + i * 0.4
        _texto(s, metrica, 6.82, y, 1.9, 0.3, tam=9.5, color=GRIS)
        _texto(s, media, 8.78, y, 0.85, 0.3, tam=9.5, negrita=True, color=NEGRO,
               alineacion=PP_ALIGN.CENTER)
        _texto(s, ic, 9.68, y, 1.5, 0.3, tam=8.5, color=AZUL)

    _caja(s, 11.4, 3.96, 1.35, 2.14, relleno=RGBColor(0xFB, 0xEE, 0xEE), borde=ROJO)
    _texto(s, "Ningún\nlímite\ninferior\nsupera\n0,75",
           11.44, 4.3, 1.28, 1.5, tam=11, negrita=True, color=ROJO,
           alineacion=PP_ALIGN.CENTER)

    _caja(s, 0.55, 6.24, 12.2, 0.84, relleno=GRIS_CLARO, borde=GRIS_BORDE)
    _texto(s,
           "El bootstrap NO constituye validación externa ni evidencia de generalización: "
           "mide la variabilidad del estimador bajo remuestreo de esta misma muestra. "
           "Mil remuestreos de 764 casos no equivalen a 764.000 casos nuevos.",
           0.75, 6.36, 11.8, 0.62, tam=10.5, color=GRIS, alineacion=PP_ALIGN.CENTER)

    _notas(s,
           "Explicar la lógica del bootstrap: si la muestra fuera otra, la métrica habría "
           "sido otra. El bootstrap simula esa variación remuestreando la muestra que "
           "tenemos.\n\n"
           "El punto crítico es la unidad de remuestreo. Si dos unidades comparten "
           "asignatura, no son independientes. Remuestrear filas produce intervalos "
           "demasiado estrechos, es decir, falsa precisión. Por eso se remuestrean GRUPOS "
           "COMPLETOS.\n\n"
           "Usar la tabla comparativa para demostrar que el agrupamiento es real y no "
           "nominal: 584 grupos, de los cuales 180 tienen más de una unidad. En la ronda "
           "anterior había 73 grupos y solo 6 poblados, así que la comparación entre filas y "
           "grupos no demostraba nada. Ahora sí.\n\n"
           "Aclarar que 1.000 réplicas es una configuración experimental, no una garantía de "
           "precisión.\n\n"
           "Insistir en cómo se lee un intervalo: para afirmar que el rendimiento supera el "
           "75 % no basta con que el valor puntual lo supere; debe superarlo también el "
           "límite inferior. Aquí lo hace en las tres métricas: 0,7620, 0,7573 y 0,7705.\n\n"
           "Y la advertencia final, que conviene no omitir: el bootstrap no es validación "
           "externa. No añade información sobre el mundo.\n\n"
           "Tiempo: 3 minutos.")

    # =====================================================================
    # D14 — Paso 10: decisión
    # =====================================================================
    s = _diapositiva(prs, "Paso 10 · Decisión final del algoritmo",
                     "La probabilidad calibrada se convierte en acción mediante reglas explícitas")

    _texto(s, "Tabla de decisión por umbrales", 0.55, 1.58, 12.2, 0.34,
           tam=14, negrita=True, color=AZUL)

    _caja(s, 0.55, 1.96, 3.0, 0.46, relleno=AZUL, borde=AZUL)
    _texto(s, "Condición", 0.65, 2.04, 2.8, 0.32, tam=11, negrita=True, color=BLANCO)
    _caja(s, 3.57, 1.96, 5.4, 0.46, relleno=AZUL, borde=AZUL)
    _texto(s, "Acción de gobernanza", 3.67, 2.04, 5.2, 0.32, tam=11, negrita=True, color=BLANCO)
    _caja(s, 8.99, 1.96, 3.76, 0.46, relleno=AZUL, borde=AZUL)
    _texto(s, "Significado", 9.09, 2.04, 3.56, 0.32, tam=11, negrita=True, color=BLANCO)

    reglas = [
        ("p > 0,7342", "APOYAR PUBLICACIÓN", "Evidencia suficiente y consistente", VERDE),
        ("0,6942 – 0,7342", "REQUIERE REVISIÓN HUMANA", "Banda de indiferencia", RGBColor(0xB4, 0x7A, 0x00)),
        ("p < 0,6942", "DEVOLVER PARA AJUSTE", "Inconsistencia detectada", ROJO),
        ("Sin probabilidad", "DEJAR INDETERMINADO", "Los jueces se abstuvieron", GRIS),
        ("Fuera de competencia", "ESCALAR OTRA INSTANCIA", "No es competencia del nivel", GRIS),
    ]
    for i, (condicion, accion, significado, color) in enumerate(reglas):
        y = 2.44 + i * 0.62
        _caja(s, 0.55, y, 3.0, 0.56, relleno=BLANCO, borde=GRIS_BORDE)
        _texto(s, condicion, 0.65, y + 0.13, 2.8, 0.32, tam=10.5, negrita=True, color=color)
        _caja(s, 3.57, y, 5.4, 0.56, relleno=BLANCO, borde=GRIS_BORDE)
        _texto(s, accion, 3.67, y + 0.13, 5.2, 0.32, tam=10.5, negrita=True, color=color)
        _caja(s, 8.99, y, 3.76, 0.56, relleno=BLANCO, borde=GRIS_BORDE)
        _texto(s, significado, 9.09, y + 0.13, 3.56, 0.32, tam=10, color=GRIS)

    _caja(s, 0.55, 5.6, 12.2, 0.62, relleno=RGBColor(0xFB, 0xEE, 0xEE), borde=ROJO,
          ancho_borde=1.6)
    _texto(s,
           "Limitación declarada: la banda quedó INOPERANTE en esta ejecución (0 % de "
           "remisión). La señal calibrada es discreta —7 valores— y ninguno cae dentro de la "
           "banda. No se presenta como control de incertidumbre eficaz.",
           0.75, 5.72, 11.8, 0.4, tam=10, color=ROJO, alineacion=PP_ALIGN.CENTER)

    _texto(s, "La salida completa que entrega el sistema", 0.55, 6.3, 12.2, 0.3,
           tam=12.5, negrita=True, color=NEGRO)
    _texto(s,
           "juicio  ·  evidencias  ·  probabilidad  ·  calibración  ·  incertidumbre  ·  "
           "reglas  ·  acción recomendada  ·  trazabilidad",
           0.55, 6.6, 12.2, 0.32, tam=10.5, color=GRIS, alineacion=PP_ALIGN.CENTER)

    _pie(s, "Una probabilidad elevada NO autoriza automáticamente una decisión institucional")
    _notas(s,
           "Explicar que la decisión es la parte más sencilla de todo el sistema, y que eso "
           "es deliberado: la complejidad está en producir una probabilidad honesta y "
           "trazable, no en aplicar el umbral.\n\n"
           "Recorrer las cinco reglas. La banda de indiferencia merece explicación: entre "
           "0,6942 y 0,7342 el sistema no se atreve a decidir solo y remite a revisión "
           "humana. Esa banda está centrada en el umbral y su amplitud se deriva de la "
           "dispersión real de las probabilidades, no de un valor arbitrario.\n\n"
           "Destacar el 57,1 % de remisión: más de la mitad del conjunto de prueba requiere "
           "revisión humana. Puede parecer mucho, y lo es. Pero un sistema con tasa de "
           "escalamiento cero estaría decidiendo sobre casos donde no tiene evidencia "
           "suficiente, y eso sería peor.\n\n"
           "Cerrar el paso 10 con la frase del pie: la probabilidad alta no otorga autoridad. "
           "En la implementación hay una verificación que cuenta cuántas recomendaciones se "
           "declararon decisión institucional: cero.\n\n"
           "Tiempo: 3 minutos.")

    # =====================================================================
    # D14B — Síntesis: de PAV a la decisión de discernimiento
    # =====================================================================
    s = _diapositiva(prs, "Cómo se llega al resultado de discernimiento",
                     "La secuencia completa: de la probabilidad combinada a la decisión")

    eslabones = [
        ("1", "PAV", "Calibra",
         "Ajusta la probabilidad para que corresponda a la frecuencia observada. "
         "Se ajusta solo con TRAIN.", "ECE 0,2382 → 0,0281", RGBColor(0x2E, 0x8B, 0x57)),
        ("2", "LOO", "Valida",
         "Deja una observación fuera, ajusta con las restantes y repite. Con dependencia "
         "entre unidades exige variante por grupos.",
         "método descrito, sin cifra propia", GRIS),
        ("3", "CORP", "Evalúa",
         "Mide la correspondencia entre probabilidad y frecuencia, con intervalos por bin "
         "y línea base constante.", "ECE y descomposición de Brier", AZUL_CLARO),
        ("4", "Bootstrap", "Acota",
         "Remuestrea grupos completos 1.000 veces para estimar cuánto variaría la métrica.",
         "IC95 [0,6736 · 0,7330]", RGBColor(0xB4, 0x7A, 0x00)),
    ]
    for i, (num, nombre, verbo, descripcion, resultado, color) in enumerate(eslabones):
        x = 0.55 + i * 3.12
        _caja(s, x, 1.6, 2.92, 3.1, relleno=BLANCO, borde=color, ancho_borde=1.8)
        circulo = s.shapes.add_shape(
            MSO_SHAPE.OVAL, Inches(x + 0.14), Inches(1.72), Inches(0.42), Inches(0.42))
        circulo.fill.solid()
        circulo.fill.fore_color.rgb = color
        circulo.line.fill.background()
        circulo.shadow.inherit = False
        _texto(s, num, x + 0.14, 1.78, 0.42, 0.3, tam=12, negrita=True,
               color=BLANCO, alineacion=PP_ALIGN.CENTER)
        _texto(s, nombre, x + 0.66, 1.76, 2.1, 0.34, tam=13, negrita=True, color=color)
        _texto(s, verbo, x + 0.16, 2.24, 2.6, 0.28, tam=10.5, cursiva=True, color=GRIS)
        _texto(s, descripcion, x + 0.16, 2.56, 2.6, 1.3, tam=9.5, color=GRIS)
        _caja(s, x + 0.16, 3.92, 2.6, 0.62, relleno=RGBColor(0xF7, 0xF9, 0xFC),
              borde=GRIS_BORDE, ancho_borde=0.75)
        _texto(s, resultado, x + 0.22, 4.06, 2.48, 0.4, tam=8.5, negrita=True,
               color=color, alineacion=PP_ALIGN.CENTER)

    _caja(s, 0.55, 4.88, 12.2, 1.0, relleno=RGBColor(0xE4, 0xEE, 0xF7), borde=AZUL_CLARO,
          ancho_borde=2.0)
    _texto(s,
           "El algoritmo de discernimiento arroja un resultado por unidad que emula el "
           "criterio declarado del escenario",
           0.8, 5.0, 11.7, 0.36, tam=13, negrita=True, color=AZUL,
           alineacion=PP_ALIGN.CENTER)
    _texto(s,
           "Trayectoria por agrupación de registros:  15 registros → 1 unidad analítica → "
           "5 evaluaciones → 1 probabilidad combinada → calibrada → acotada → 1 decisión "
           "trazable con su justificación",
           0.8, 5.38, 11.7, 0.44, tam=10.5, color=GRIS, alineacion=PP_ALIGN.CENTER)

    _caja(s, 0.55, 6.0, 12.2, 0.82, relleno=RGBColor(0xFB, 0xEE, 0xEE), borde=ROJO,
          ancho_borde=1.6)
    _texto(s,
           "Alcance:  el resultado emula el criterio DECLARADO del mundo sintético, no el "
           "criterio institucional real. La referencia es sintética y el umbral no se alcanza "
           "(BA 0,7030). Calibrar, validar, evaluar y acotar NO sustituyen una referencia "
           "humana válida.",
           0.75, 6.12, 11.8, 0.6, tam=10.5, color=ROJO, alineacion=PP_ALIGN.CENTER)

    _notas(s,
           "Esta diapositiva cierra el recorrido metodológico: cómo se pasa de la probabilidad "
           "combinada a un resultado de discernimiento.\n\n"
           "Recorrer los cuatro eslabones en orden, porque cada uno responde una pregunta "
           "distinta y ninguno sustituye a los otros:\n\n"
           "**PAV calibra.** Responde «¿es honesta la probabilidad?». Ajusta la probabilidad "
           "para que corresponda a la frecuencia observada. En la medición el ECE baja de "
           "0,2382 a 0,0281.\n\n"
           "**LOO valida.** Responde «¿el ajuste resiste fuera de muestra?». Deja una "
           "observación fuera, ajusta con las restantes y repite. Aquí debo ser preciso: es un "
           "método descrito en el anexo técnico, y no tiene cifra propia publicada. La "
           "validación efectiva de este experimento se hizo con separación "
           "entrenamiento/validación/prueba y con bootstrap agrupado. Si pregunta si hay "
           "resultado de LOO, la respuesta honesta es que no: está descrito como procedimiento "
           "y queda pendiente de ejecutar con variante por grupos.\n\n"
           "**CORP evalúa.** Responde «¿qué tan lejos están las probabilidades de las "
           "frecuencias?». Publica ECE, descomposición del Brier, intervalos por bin y la "
           "línea base de la constante trivial.\n\n"
           "**Bootstrap acota.** Responde «¿cuánto variaría esto con otra muestra?». "
           "Remuestrea grupos completos de asignatura, no filas, y da el intervalo.\n\n"
           "Después de los cuatro, el motor produce una decisión por unidad con su "
           "justificación. Y la frase clave de la franja azul: el resultado **emula el "
           "criterio declarado del escenario sintético**, no el criterio institucional real.\n\n"
           "Cerrar con la franja roja, que es la advertencia que no quiero que se pierda: por "
           "muy sofisticados que sean PAV, LOO, CORP y bootstrap, **ninguno sustituye una "
           "referencia humana válida**. Si la referencia está mal, los cuatro producirán "
           "números precisos sobre una verdad falsa. Y en este caso el umbral no se alcanza.\n\n"
           "Tiempo: 4 minutos.")

    # =====================================================================
    # =====================================================================
    # D21 — Arquitectura: cómo se articulan los artefactos hacia el discernimiento
    # =====================================================================
    from scripts._d21_arquitectura import construir_d21
    construir_d21(
        prs, _diapositiva, _caja, _texto, _notas, _pie,
        Inches, Pt, PP_ALIGN, MSO_SHAPE,
        AZUL, AZUL_CLARO, GRIS, GRIS_CLARO, GRIS_BORDE, ROJO, VERDE, BLANCO, RGBColor,
    )

    # =====================================================================
    # BLOQUE MÉTODOS: los conceptos se explican ANTES de usarlos
    # =====================================================================
    from scripts._d_metodos import (
        d_familias, d_historia, d_auc, d_ece, d_brier, d_pav, d_corp,
        d_bootstrap, d_loo, d_conexion, d_referencias,
    )
    _am = (
        Inches, Pt, PP_ALIGN, MSO_SHAPE,
        AZUL, AZUL_CLARO, GRIS, GRIS_CLARO, GRIS_BORDE, ROJO, VERDE, BLANCO, RGBColor,
    )
    d_familias(prs, _diapositiva, _caja, _texto, _notas, _pie, *(
        Inches, Pt, PP_ALIGN, MSO_SHAPE,
        AZUL, AZUL_CLARO, GRIS, GRIS_CLARO, GRIS_BORDE, ROJO, VERDE, BLANCO, RGBColor,
    ))
    d_historia(prs, _diapositiva, _caja, _texto, _notas, _pie, *(
        Inches, Pt, PP_ALIGN, MSO_SHAPE,
        AZUL, AZUL_CLARO, GRIS, GRIS_CLARO, GRIS_BORDE, ROJO, VERDE, BLANCO, RGBColor,
    ))
    for _fn in (d_auc, d_ece, d_brier, d_pav, d_corp, d_bootstrap, d_loo,
                d_conexion, d_referencias):
        _fn(prs, _diapositiva, _caja, _texto, _notas, _pie, *(
            Inches, Pt, PP_ALIGN, MSO_SHAPE,
            AZUL, AZUL_CLARO, GRIS, GRIS_CLARO, GRIS_BORDE, ROJO, VERDE, BLANCO, RGBColor,
        ))

    # D15 — Qué demuestran los resultados sintéticos y qué falta
    # =====================================================================
    s = _diapositiva(prs, "¿Qué demuestran los resultados y qué falta?",
                     "Factibilidad bajo condiciones declaradas no es validación institucional")

    _texto(s, "Demostrado en el escenario sintético", 0.55, 1.58, 6.0, 0.34,
           tam=13.5, negrita=True, color=VERDE)

    resultados = [
        ("AUC-ROC (cruda)", "0,7941", "señal p_modelo"),
        ("AUC-ROC (calibrada)", "0,7174", "señal de decisión"),
        ("Balanced Accuracy", "0,7030", "[0,6736 · 0,7330]"),
        ("Macro-F1", "0,7031", "[0,6702 · 0,7372]"),
        ("Cobertura", "95,50 %", "764 de 800 evaluables"),
        ("ECE tras PAV", "0,0281", "meta 0,05 — única meta alcanzada"),
    ]
    for i, (metrica, valor, detalle) in enumerate(resultados):
        y = 1.98 + i * 0.5
        _caja(s, 0.55, y, 5.85, 0.44, relleno=BLANCO, borde=GRIS_BORDE)
        _texto(s, metrica, 0.7, y + 0.08, 1.9, 0.3, tam=10, color=GRIS)
        _texto(s, valor, 2.62, y + 0.06, 1.1, 0.32, tam=11, negrita=True, color=NEGRO)
        _texto(s, detalle, 3.76, y + 0.09, 2.5, 0.3, tam=8.5, color=AZUL)

    _caja(s, 0.55, 5.06, 5.85, 1.6, relleno=RGBColor(0xFB, 0xEE, 0xEE), borde=ROJO,
          ancho_borde=1.8)
    _texto(s, "El objetivo del 75 % NO se alcanza", 0.75, 5.16, 5.5, 0.3,
           tam=11.5, negrita=True, color=ROJO)
    _texto(s,
           "Ninguno de los tres escenarios supera el umbral, y ningún intervalo "
           "de confianza tiene su límite inferior por encima de 0,75.\n"
           "Realista: BA 0,6368 · Adversarial: BA 0,5776.\n"
           "Se publican completos. No se promedian y no se ajustó nada para recuperarlo.",
           0.75, 5.48, 5.5, 1.05, tam=9.5, color=GRIS)

    _texto(s, "Requerido para la evaluación real", 6.85, 1.58, 5.9, 0.34,
           tam=13.5, negrita=True, color=AZUL)
    _vinetas(s, [
        "Reconstrucción del proceso con fuentes verificables",
        "Unidades de análisis institucionales reales",
        "Decisiones humanas independientes y cegadas",
        "Suficientes unidades comparables para calibrar",
        "Autorizaciones y tratamiento de información",
        "Evaluación sin conocer las predicciones de la IA",
        "Comparación fuera de muestra",
    ], 6.92, 1.96, 5.85, 2.9, tam=10.5, espaciado=1.0)

    _caja(s, 6.85, 4.9, 5.9, 1.76, relleno=RGBColor(0xE4, 0xEE, 0xF7), borde=AZUL_CLARO,
          ancho_borde=1.8)
    _texto(s, "Alcance exacto de lo demostrado", 7.05, 5.0, 5.5, 0.3,
           tam=11.5, negrita=True, color=AZUL)
    _texto(s,
           "Superar el 75 % con datos sintéticos demuestra FACTIBILIDAD TÉCNICA bajo esas "
           "condiciones. NO garantiza obtener el mismo valor con datos institucionales, y "
           "las gráficas sintéticas no se extrapolan sin evaluación empírica.",
           7.05, 5.32, 5.5, 1.26, tam=10, color=GRIS)

    _pie(s, "Resultados experimentales sintéticos · No constituyen validación institucional "
            "ni humana real")
    _notas(s,
           "Presentar los números, pero enmarcarlos de inmediato. El resultado puntual "
           "supera el 75 % en las tres métricas y el límite inferior del intervalo también, "
           "lo cual es una conclusión sólida DENTRO del mundo sintético.\n\n"
           "Ser proactivo con el escenario adversario: no alcanza el umbral y hay que "
           "decirlo antes de que lo pregunten. Balanced Accuracy 0,5817 en el adversarial. "
           "Eso no invalida el resultado: lo delimita. Un sistema que mantuviera 0,80 en el "
           "escenario adversarial estaría ignorando la evidencia, no discerniendo.\n\n"
           "Mencionar un detalle interesante: en el escenario adversarial el ECE mejora "
           "mientras la discriminación se derrumba. El modelo se vuelve conservador y por eso "
           "mejor calibrado. Buena calibración no compensa mala discriminación.\n\n"
           "Recorrer los siete requisitos para la evaluación real. El más importante es el "
           "tercero: decisiones humanas independientes y cegadas. Sin eso no hay referencia "
           "válida, y sin referencia válida ninguna métrica significa nada.\n\n"
           "Tiempo: 3 minutos.")

    # =====================================================================
    # D20 — Preguntas para el director de tesis
    # =====================================================================
    s = _diapositiva(prs, "Preguntas para el director de tesis",
                     "Una arquitectura, no un producto terminado")

    _caja(s, 0.55, 1.58, 12.2, 1.0, relleno=RGBColor(0xE4, 0xEE, 0xF7), borde=AZUL_CLARO,
          ancho_borde=1.8)
    _texto(s,
           "Proceso humano  →  Modelo funcional  →  Agentes especializados  →  "
           "Probabilidades  →  Calibración  →  Incertidumbre  →  Decisión trazable",
           0.8, 1.82, 11.7, 0.6, tam=15, negrita=True, color=AZUL,
           alineacion=PP_ALIGN.CENTER)

    _texto(s, "Preguntas que deseo discutir", 0.55, 2.72, 12.2, 0.32,
           tam=13.5, negrita=True, color=NEGRO)

    preguntas = [
        "¿Es adecuada la unidad de análisis propuesta — periodo, asignatura, grupo?",
        "¿Cómo debería construirse la referencia humana independiente?",
        "¿Los cinco agentes representan bien los criterios del proceso y conviene encadenarlos?",
        "¿Es correcta la articulación entre probabilidades originales, modelo, calibración y decisión?",
        "¿PAV, LOO, CORP y Bootstrap son pertinentes para medir la confiabilidad?",
        "¿Qué condiciones de evidencia se requieren antes de evaluar con datos institucionales?",
    ]
    for i, pregunta in enumerate(preguntas):
        y = 3.14 + i * 0.55
        _caja(s, 0.55, y, 12.2, 0.47, relleno=BLANCO, borde=GRIS_BORDE)
        circulo = s.shapes.add_shape(
            MSO_SHAPE.OVAL, Inches(0.66), Inches(y + 0.075), Inches(0.3), Inches(0.3))
        circulo.fill.solid()
        circulo.fill.fore_color.rgb = AZUL
        circulo.line.fill.background()
        circulo.shadow.inherit = False
        _texto(s, str(i + 1), 0.66, y + 0.115, 0.3, 0.26, tam=9, negrita=True,
               color=BLANCO, alineacion=PP_ALIGN.CENTER)
        _texto(s, pregunta, 1.08, y + 0.1, 11.5, 0.32, tam=10, color=GRIS)

    _caja(s, 0.55, 6.56, 12.2, 0.5, relleno=GRIS_CLARO, borde=GRIS_BORDE)
    _texto(s,
           "El objetivo de esta exposición es ajustar el método antes de avanzar a la "
           "evaluación con datos institucionales. Quedo atento a sus observaciones.",
           0.75, 6.67, 11.8, 0.32, tam=10, cursiva=True, color=GRIS,
           alineacion=PP_ALIGN.CENTER)

    _notas(s,
           "Cerrar agradeciendo el tiempo y abriendo explícitamente la discusión.\n\n"
           "Recorrer las seis preguntas. La 2 y la 6 son las que más necesito discutir, "
           "porque son las que no puedo resolver solo: la referencia humana requiere "
           "autorización y evaluadores reales, y las condiciones de evidencia requieren "
           "criterio institucional.\n\n"
           "Preparar respuestas a las preguntas más probables:\n\n"
           "«¿Esto ya funciona con datos reales?» — No. Está construido y probado sobre un "
           "mundo sintético. La arquitectura opera; la evaluación institucional está "
           "pendiente de autorización y datos.\n\n"
           "«¿Por qué cinco jueces y no uno?» — Porque el proceso evalúa aspectos distintos: "
           "contenido, procedencia, relaciones, normatividad y temporalidad. Un solo juez "
           "tendría que hacer las cinco cosas a la vez. Dicho eso, debo reconocer que en la "
           "medición solo tres de los cinco aportan señal al conjunto; lo estoy revisando.\n\n"
           "«¿Esto reemplaza a las coordinadoras?» — No. El sistema produce una recomendación "
           "trazable y se abstiene cuando no tiene evidencia. La decisión institucional "
           "sigue siendo de la autoridad competente.\n\n"
           "«¿Cómo sé que no está sobreajustado?» — Porque hay separación de datos, el "
           "conjunto de prueba se consume una sola vez, los pesos y el umbral se estiman solo "
           "en desarrollo, y todo el proceso es reproducible con una semilla publicada.\n\n"
           "Tiempo: 3 minutos. Total aproximado: 40–45 minutos con discusión.")

    # =====================================================================
    return prs


def main() -> int:
    SALIDA_DIR.mkdir(parents=True, exist_ok=True)
    prs = construir()
    ruta = SALIDA_DIR / "PRESENTACION_DISCERNIMIENTO_INSTITUCIONAL.pptx"
    prs.save(ruta)
    print(f"[PPTX] Guardado: {ruta}")
    print(f"[PPTX] Diapositivas: {len(prs.slides)}")
    for i, slide in enumerate(prs.slides, start=1):
        tiene_notas = bool(slide.notes_slide.notes_text_frame.text.strip())
        print(f"  D{i:02d}  formas={len(slide.shapes):3d}  notas={'sí' if tiene_notas else 'NO'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
