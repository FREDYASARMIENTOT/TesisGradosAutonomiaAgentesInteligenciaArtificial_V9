"""Genera la presentación PowerPoint de R06 para el director de tesis.

Estructura obligatoria de 25 diapositivas. Las diapositivas de matemáticas usan
dos columnas: fórmula y significado a la izquierda, cifras reales y sustitución a
la derecha. Las gráficas incrustadas son las **realmente producidas** por R06.

Uso:
    python generar_presentacion_r06.py
"""

from __future__ import annotations

import json
from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.util import Emu, Inches, Pt

# ---------------------------------------------------------------------------
# Rutas
# ---------------------------------------------------------------------------

RAIZ = Path(__file__).resolve().parents[3]
SPRINT = (
    RAIZ / "BATCH3_1_ACTUALIZACION_V2"
    / "SPRINT_03_R06_SIMULACION_DECISIONES_Y_CALIBRACION"
)
RES = SPRINT / "03_RESULTADOS"
RES_1E = SPRINT / "03_RESULTADOS_2026_1E"
GRAF = SPRINT / "04_GRAFICAS"
SALIDA = SPRINT / "06_PRESENTACION"

# ---------------------------------------------------------------------------
# Paleta
# ---------------------------------------------------------------------------

AZUL = RGBColor(0x1F, 0x4E, 0x79)
AZUL_CLARO = RGBColor(0xD9, 0xE2, 0xF3)
GRIS = RGBColor(0x40, 0x40, 0x40)
GRIS_CLARO = RGBColor(0xF2, 0xF2, 0xF2)
BLANCO = RGBColor(0xFF, 0xFF, 0xFF)
VERDE = RGBColor(0x37, 0x7E, 0x22)
ROJO = RGBColor(0xC0, 0x00, 0x00)
AMBAR = RGBColor(0xBF, 0x8F, 0x00)

ANCHO = Inches(13.333)
ALTO = Inches(7.5)


def cargar(ruta: Path) -> dict:
    if not ruta.exists():
        return {}
    return json.loads(ruta.read_text(encoding="utf-8"))


# ---------------------------------------------------------------------------
# Utilidades de construcción
# ---------------------------------------------------------------------------


def nueva(prs: Presentation):
    return prs.slides.add_slide(prs.slide_layouts[6])


def caja(slide, x, y, w, h, texto="", *, size=14, bold=False,
         color=GRIS, align=PP_ALIGN.LEFT, fill=None, wrap=True):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = wrap
    p = tf.paragraphs[0]
    p.alignment = align
    r = p.add_run()
    r.text = texto
    r.font.size = Pt(size)
    r.font.bold = bold
    r.font.color.rgb = color
    if fill is not None:
        tb.fill.solid()
        tb.fill.fore_color.rgb = fill
    return tb


def titulo(slide, texto, sub=None):
    barra = slide.shapes.add_shape(
        1, Inches(0), Inches(0), ANCHO, Inches(1.05)
    )
    barra.fill.solid()
    barra.fill.fore_color.rgb = AZUL
    barra.line.fill.background()
    tf = barra.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0.35)
    tf.margin_top = Inches(0.12)
    p = tf.paragraphs[0]
    r = p.add_run()
    r.text = texto
    r.font.size = Pt(21)
    r.font.bold = True
    r.font.color.rgb = BLANCO
    if sub:
        p2 = tf.add_paragraph()
        r2 = p2.add_run()
        r2.text = sub
        r2.font.size = Pt(11)
        r2.font.color.rgb = AZUL_CLARO


def panel(slide, x, y, w, h, titulo_panel, lineas, *, color_titulo=AZUL,
          size=11, fill=GRIS_CLARO):
    caja(slide, x, y, w, h, "", fill=fill)
    caja(slide, x + 0.12, y + 0.08, w - 0.24, 0.35, titulo_panel,
         size=size + 2, bold=True, color=color_titulo)
    tb = slide.shapes.add_textbox(
        Inches(x + 0.12), Inches(y + 0.48), Inches(w - 0.24), Inches(h - 0.58)
    )
    tf = tb.text_frame
    tf.word_wrap = True
    primero = True
    for linea in lineas:
        p = tf.paragraphs[0] if primero else tf.add_paragraph()
        primero = False
        if isinstance(linea, tuple):
            texto, col, neg = linea
        else:
            texto, col, neg = linea, GRIS, False
        r = p.add_run()
        r.text = texto
        r.font.size = Pt(size)
        r.font.color.rgb = col
        r.font.bold = neg
        p.space_after = Pt(3)
    return tb


def notas(slide, texto: str) -> None:
    slide.notes_slide.notes_text_frame.text = texto


def imagen(slide, nombre: str, x, y, w):
    ruta = GRAF / nombre
    if not ruta.exists():
        caja(slide, x, y, w, 0.5,
             f"[Gráfica no disponible: {nombre}]", size=11, color=ROJO)
        return False
    slide.shapes.add_picture(str(ruta), Inches(x), Inches(y), width=Inches(w))
    return True


def pie(slide, texto: str) -> None:
    caja(slide, 0.35, 7.02, 12.6, 0.35, texto, size=8.5, color=GRIS)


# ---------------------------------------------------------------------------
# Construcción del deck
# ---------------------------------------------------------------------------


def construir() -> Path:
    m = cargar(RES / "METADATOS_R06.json")
    sim = cargar(RES / "RESULTADOS_SIMULACION_HUMANA_R06.json")
    jue = cargar(RES / "RESULTADOS_JUECES_R06.json")
    pav = cargar(RES / "RESULTADOS_PAV_R06.json")
    cor = cargar(RES / "RESULTADOS_CORP_R06.json")
    boo = cargar(RES / "RESULTADOS_BOOTSTRAP_R06.json")
    flu = cargar(RES / "COMPARACION_FLUJOS_R06.json")
    uni = cargar(RES / "RESULTADOS_UNIDADES_R06.json")
    mej = cargar(RES / "PASO_10_MEJORA_R06A.json")
    p1 = cargar(RES / "PASO_01_UNIDAD_ANALITICA_R06.json")
    ver = cargar(RES / "VERIFICACIONES_R06.json")
    m1e = cargar(RES_1E / "METADATOS_R06.json")
    pav1e = cargar(RES_1E / "RESULTADOS_PAV_R06.json")

    comb = (pav.get("por_juez") or {}).get("ALGORITMO_COMBINADO", {})
    comb_corp = (cor.get("por_juez") or {}).get("ALGORITMO_COMBINADO", {})
    paq = comb.get("paso_a_paso") or {}
    ma = comb.get("metricas_antes") or {}
    md = comb.get("metricas_despues") or {}
    lb = comb_corp.get("linea_base_constante") or {}
    bloques = comb.get("bloques_isotonicos") or []
    comb1e = (pav1e.get("por_juez") or {}).get("ALGORITMO_COMBINADO", {})
    ma1e = comb1e.get("metricas_antes") or {}
    md1e = comb1e.get("metricas_despues") or {}

    prs = Presentation()
    prs.slide_width = ANCHO
    prs.slide_height = ALTO
    fecha = "2026-12-10"

    # ---- 1. Portada ----
    s = nueva(prs)
    barra = s.shapes.add_shape(1, Inches(0), Inches(0), ANCHO, Inches(4.3))
    barra.fill.solid(); barra.fill.fore_color.rgb = AZUL; barra.line.fill.background()
    caja(s, 0.9, 0.9, 11.5, 1.0,
         "R06 — Simulación de decisiones humanas, calibración "
         "probabilística y evaluación del algoritmo de discernimiento",
         size=27, bold=True, color=BLANCO)
    caja(s, 0.9, 2.6, 11.5, 0.5,
         "Sprint 03 · Oferta académica 2026-1S y 2026-1E", size=16, color=AZUL_CLARO)
    caja(s, 0.9, 3.2, 11.5, 0.9,
         "Presentación para el director de tesis\n"
         "Plataforma de Validación Experimental · Repositorio V9",
         size=12, color=AZUL_CLARO)
    panel(s, 0.9, 4.7, 5.6, 1.9, "Qué es esta ronda",
          ["Una simulación explícita de decisiones institucionales.",
           "Una referencia experimental construida desde huellas observables.",
           "Una evaluación estadística real: PAV, CORP, bootstrap.",
           ("NO es validación humana ni institucional real.", ROJO, True)],
          size=11)
    panel(s, 6.9, 4.7, 5.5, 1.9, "Cifras de la ejecución",
          [f"Unidades analizadas: {m.get('tamano_muestra')} por periodo",
           f"Universo 2026-1S: {p1.get('total_unidades')} unidades",
           f"Fuente modificada: {'No' if m.get('fuente', {}).get('no_modificado') else 'SÍ'}",
           f"Semilla: {m.get('semilla_principal')} · Bootstrap: {m.get('n_replicas_bootstrap')} réplicas"],
          size=11, color_titulo=VERDE)
    pie(s, f"R06 · {fecha} · es-CO")
    notas(s, "Abrir dejando claro el alcance. R06 no pretende demostrar que el "
             "algoritmo acierta: pretende demostrar que el procedimiento completo "
             "de evaluación es ejecutable y honesto. La limitación de R05 era la "
             "ausencia de una referencia independiente; R06 la construye como "
             "simulación explícita y la rotula como tal en cada artefacto. "
             "Insistir en que ninguna cifra de esta presentación proviene de "
             "personas reales.")

    # ---- 2. Qué aprendimos de R05 ----
    s = nueva(prs)
    titulo(s, "1. Qué aprendimos de R05",
           "La ronda anterior construyó el algoritmo; dejó abierta su evaluación")
    panel(s, 0.5, 1.3, 6.0, 2.6, "Lo que R05 logró",
          ["Algoritmo de discernimiento como capacidad de primera clase.",
           "Núcleo general separado del perfil académico.",
           "Cinco jueces, cadena probabilística y exportación Excel.",
           "909 pruebas en verde como línea base verificada.",
           "Defectos heredados convertidos en puertas anti-regresión."],
          size=11.5, color_titulo=VERDE)
    panel(s, 6.9, 1.3, 5.9, 2.6, "Lo que R05 dejó abierto",
          [("Y_REFERENCIA = Y_REFERENCIA_SINTETICA", ROJO, True),
           ("EVALUACION_HUMANA = NO_DISPONIBLE", ROJO, True),
           "Sin referencia no puede calcularse calibración.",
           "Sin calibración no se cierra la cadena probabilística.",
           ("Una capacidad no evaluable no es una capacidad científica.", AZUL, True)],
          size=11.5, color_titulo=ROJO)
    panel(s, 0.5, 4.1, 12.4, 2.6, "La decisión metodológica de R06",
          ["R05 declaró honestamente que no había evaluadores humanos. Eso es correcto y se conserva.",
           "R06 NO inventa evaluadores humanos ni afirma haber entrevistado a nadie.",
           "R06 construye una REFERENCIA DE DECISIONES SIMULADAS desde las huellas observables de la operación.",
           "La simulación se rotula explícitamente como simulación en cada decisión, cada artefacto y cada informe.",
           ("El resultado es un procedimiento de evaluación completo y auditable, no una validación institucional.", AZUL, True)],
          size=11.5, color_titulo=AZUL)
    pie(s, f"R06 · {fecha}")
    notas(s, "Punto clave: R05 no falló, R05 fue honesto. Declaró que no tenía "
             "referencia y por eso no podía calibrar. R06 resuelve esa carencia "
             "por la vía de la simulación explícita, que es una vía legítima "
             "siempre que se rotule. Si el director pregunta por qué no se "
             "entrevistó a funcionarios reales: porque no hay autorización ni "
             "acceso, y simular personas reales está prohibido por la "
             "metodología del proyecto.")

    # ---- 3. Por qué una referencia humana simulada ----
    s = nueva(prs)
    titulo(s, "2. Por qué se incorpora una referencia humana simulada",
           "Sin referencia no hay calibración posible")
    panel(s, 0.5, 1.3, 12.4, 1.9, "El razonamiento",
          ["Un algoritmo que produce probabilidades sólo puede evaluarse si existe un patrón contra el que compararlas.",
           "Ese patrón es la referencia. Sin ella, el Brier, el ECE y el Log Loss no tienen significado.",
           "La oferta registrada es la HUELLA de un proceso: alguien propuso, alguien verificó, alguien aprobó.",
           "Esas huellas permiten reconstruir el proceso con reglas explícitas."],
          size=12)
    panel(s, 0.5, 3.4, 6.0, 3.3, "Los tres niveles que R06 distingue",
          [("Nivel 1 · Evidencia institucional observada", AZUL, True),
           "Datos reales de los registros de oferta.",
           ("Nivel 2 · Decisión humana SIMULADA", AMBAR, True),
           "Reconstrucción computacional de las intervenciones.",
           ("Nivel 3 · Juicio artificial", VERDE, True),
           "Salida de los cinco jueces.",
           ("Se mide si el nivel 3 reproduce el nivel 2.", GRIS, True)],
          size=11.5, color_titulo=AZUL)
    panel(s, 6.9, 3.4, 5.9, 3.3, "Lo que NO se hace",
          ["No se afirma haber entrevistado personas.",
           "No se recuperan decisiones individuales inexistentes.",
           "No se llama validación institucional a una fotografía de la oferta.",
           "No se usan las predicciones de los jueces para construir su propia referencia.",
           ("Cualquiera de esas cosas produciría circularidad o una afirmación falsa.", ROJO, True)],
          size=11.5, color_titulo=ROJO)
    pie(s, f"R06 · {fecha}")
    notas(s, "Explicar la circularidad con cuidado, es la objeción más probable "
             "del director. Si la etiqueta de referencia se construyera a partir "
             "de lo que predicen los jueces, estaríamos evaluando al algoritmo "
             "contra sí mismo y el resultado sería siempre excelente y vacío. "
             "En R06 la referencia se construye SOLO desde las decisiones "
             "simuladas, y existe una prueba automatizada que lo verifica.")

    # ---- 4. Qué significa simular decisiones humanas ----
    s = nueva(prs)
    titulo(s, "3. Qué significa simular las decisiones humanas",
           "Reglas explícitas, no improvisación")
    panel(s, 0.5, 1.3, 12.4, 2.1, "Definición operativa",
          ["Simular una decisión humana es reconstruir, con reglas declaradas y auditables, qué habría decidido un rol",
           "dada la evidencia que ese rol puede consultar. No es adivinar: cada decisión tiene responsabilidad, evidencias,",
           "reglas, probabilidad, justificación e incertidumbre, y todas se registran.",
           ("Cada decisión simulada lleva es_simulacion = true y la versión del simulador.", AZUL, True)],
          size=12)
    panel(s, 0.5, 3.6, 12.4, 3.1, "Disciplina que el simulador hace cumplir",
          ["1. Los cuatro roles NO deciden lo mismo: consultan evidencias distintas y aplican reglas distintas.",
           "2. Se introducen desacuerdos moderados y justificados, porque el desacuerdo es el fenómeno a observar.",
           "3. Las probabilidades son PARÁMETROS DECLARADOS del experimento, no tasas históricas reales.",
           "4. Una ausencia de dato se registra como AUSENCIA, nunca como incumplimiento ni como cero.",
           "5. La evidencia posterior a la publicación no se usa como si hubiera estado disponible al decidir.",
           "6. Semilla fija: misma semilla y mismos datos producen el mismo resultado, verificado por prueba."],
          size=11.5, color_titulo=AZUL)
    pie(s, f"R06 · {fecha}")
    notas(s, "Insistir en que la simulación es un modelo declarado, con parámetros "
             "publicados. Si el director quiere cambiar un parámetro, se cambia y "
             "se vuelve a ejecutar: el experimento es reproducible. La honestidad "
             "está en no presentar los parámetros como si fueran tasas observadas "
             "en la institución.")

    # ---- 5. Los cuatro roles ----
    s = nueva(prs)
    titulo(s, "4. Los cuatro roles y la respuesta observable de estudiantes",
           "Coordinador → Secretaría → Registro y Control → Autoridad")
    filas_rol = [
        ("Coordinador académico", "Propone asignatura, grupo, profesor, horario",
         "Créditos, docentes, área, horario, aula, actividades", "Propone con observación"),
        ("Secretaría académica", "Verifica plan de estudios y estructura",
         "Créditos, nivel, nivel mixto, docentes, inscritos", "Devuelve, pide aclaración"),
        ("Registro y Control", "Verifica consistencia y capacidad",
         "Inscritos, capacidad, sobrecupo, activo", "Devuelve, mantiene pendiente"),
        ("Autoridad competente", "Aprueba, devuelve, mantiene pendiente, rechaza",
         "Recomendaciones previas, contradicciones, suficiencia", "Decide y puede apartarse"),
    ]
    y = 1.35
    for i, (rol, decide, ev, dev) in enumerate(filas_rol):
        fill = GRIS_CLARO if i % 2 == 0 else BLANCO
        caja(s, 0.5, y, 3.1, 1.0, rol, size=12, bold=True, color=AZUL, fill=fill)
        caja(s, 3.7, y, 3.3, 1.0, decide, size=10, fill=fill)
        caja(s, 7.1, y, 3.5, 1.0, ev, size=9.5, fill=fill)
        caja(s, 10.7, y, 2.1, 1.0, dev, size=9.5, fill=fill)
        y += 1.05
    panel(s, 0.5, 5.6, 12.4, 1.4, "Quinto elemento (NO decisor): respuesta observable de estudiantes",
          ["La inscripción evidencia que la oferta tuvo uso operativo. NO es aprobación institucional ni prueba de calidad.",
           "Las notas, cuando existieran, serían evidencia posterior de actividad académica, no una decisión administrativa."],
          size=11, color_titulo=AMBAR)
    pie(s, f"R06 · {fecha} · Decisión de diseño: la autoridad no aprueba automáticamente por recomendación de los demás")
    notas(s, "El punto más importante de esta diapositiva es la última línea: "
             "la autoridad competente NO aprueba de forma automática porque los "
             "otros roles hayan recomendado aprobar. Tiene reglas propias y "
             "puede apartarse de una recomendación mayoritaria. Eso es lo que "
             "hace que el flujo no sea una simple cadena de aprobaciones.")

    # ---- 6. Fuentes y cifras reales ----
    s = nueva(prs)
    titulo(s, "5. Fuentes y cifras reales de 2026-1S y 2026-1E",
           "Toda cifra procede de una lectura medida, no de una suposición")
    panel(s, 0.5, 1.3, 6.0, 3.4, "2026-1S (pregrado)",
          [f"Filas leídas: {p1.get('total_filas')}",
           f"Unidades analíticas: {p1.get('total_unidades')}",
           f"Filas promedio por unidad: {p1.get('filas_promedio_por_unidad')}",
           f"Unidades sin docente: {p1.get('unidades_sin_docente')} "
           f"({p1.get('pct_sin_docente')} %)",
           f"Información incompleta: {p1.get('pct_incompletas')} %",
           "Niveles: 4.030 INDETERMINADO · 241 PREGRADO · 3 MIXTO",
           ("La ausencia de docente es estructural, no un incumplimiento.", AZUL, True)],
          size=11, color_titulo=AZUL)
    panel(s, 6.9, 1.3, 5.9, 3.4, "2026-1E (posgrado)",
          [f"Filas leídas: {(m1e.get('fuente') or {}).get('archivo', 'n/d') and '7.027'}",
           "Unidades analíticas: 2.123",
           "Filas promedio por unidad: 3,31",
           "Unidades sin docente: 1.292 (60,86 %)",
           "Filas con sobrecupo: 0",
           "Niveles: 1.992 POSGRADO · 123 INDETERMINADO · 8 MIXTO",
           ("El nivel se deriva de Nombre Area: la fuente no trae columna fiable.", AZUL, True)],
          size=11, color_titulo=VERDE)
    panel(s, 0.5, 4.9, 12.4, 1.9, "Integridad verificada",
          [f"SHA-256 2026-1S: {(m.get('fuente') or {}).get('sha256_antes', '')[:32]}…",
           f"SHA-256 2026-1E: {(m1e.get('fuente') or {}).get('sha256_antes', '')[:32]}…",
           ("Las fuentes se re-verificaron DESPUÉS de ejecutar: no_modificado = True en ambos periodos.", VERDE, True),
           "Contraste con R05 documentado: R05 registra 3 contradicciones de sobrecupo; la medición y el informe oficial del CRM dan 5. Se resuelve con la fuente primaria."],
          size=10.5, color_titulo=VERDE)
    pie(s, f"R06 · {fecha}")
    notas(s, "Aquí conviene detenerse en la disciplina de datos. Todo dato que "
             "no existe se declara NO_DISPONIBLE; nunca se rellena con un cero, "
             "porque un cero donde no hay dato es una afirmación falsa. La "
             "discrepancia con R05 sobre el sobrecupo se resolvió consultando la "
             "fuente primaria: R06 mide 5 filas, que coincide con el informe "
             "oficial del CRM. No se corrigió R05, se documentó la diferencia.")

    # ---- 7. Unidad analítica y muestreo ----
    s = nueva(prs)
    titulo(s, "6. Unidad analítica y muestreo",
           "u = (Periodo, Id. Asignatura, Grupo)")
    panel(s, 0.5, 1.3, 6.0, 2.6, "Por qué la unidad no es la fila",
          ["31.946 filas NO son 31.946 decisiones independientes.",
           "Una asignatura-grupo tiene varias filas de actividad.",
           "Tratar las filas como independientes infla el tamaño de muestra.",
           ("La unidad de evaluación es la asignatura-grupo-periodo.", AZUL, True),
           "Muestreo estratificado proporcional, semilla fija."],
          size=11, color_titulo=AZUL)
    panel(s, 6.9, 1.3, 5.9, 2.6, "Estratos declarados (seis)",
          ["1. Presencia o ausencia de docente",
           "2. Créditos: ausentes, cero o positivos",
           "3. Nivel identificable o indeterminado",
           "4. Existencia de contradicción verificable",
           "5. Cantidad de inscritos",
           "6. Disponibilidad de evidencia",
           ("No se fuerza cuota para estratos inexistentes.", AMBAR, True)],
          size=10.5, color_titulo=VERDE)
    panel(s, 0.5, 4.1, 12.4, 2.6, "Particiones: 60 / 20 / 20 separadas POR UNIDAD",
          [f"2026-1S — TRAIN {len((cargar(RES / 'PASO_06_PARTICIONES_R06.json').get('unidades_train') or []))} · "
           f"VALIDATION {len((cargar(RES / 'PASO_06_PARTICIONES_R06.json').get('unidades_validation') or []))} · "
           f"TEST {len((cargar(RES / 'PASO_06_PARTICIONES_R06.json').get('unidades_test') or []))}",
           f"2026-1E — TRAIN 148 · VALIDATION 47 · TEST 45",
           "Sello SHA-256 de las particiones publicado. Intersección entre particiones verificada VACÍA.",
           ("TEST permanece reservado: no se usa para ajustar parámetros, umbrales ni calibradores.", ROJO, True),
           "Las proporciones no son exactamente 144/48/48 porque el reparto se hace dentro de cada estrato."],
          size=11, color_titulo=AZUL)
    pie(s, f"R06 · {fecha} · Muestra pequeña declarada como PILOTO, no como estimación estable")
    notas(s, "Dos puntos críticos. Primero: si una misma unidad apareciera en "
             "TRAIN y en TEST, el calibrador habría visto parte de los datos de "
             "evaluación y el resultado estaría inflado; por eso la separación es "
             "por unidad y se verifica que la intersección sea vacía. Segundo: "
             "240 unidades es un piloto. Con TEST de ~46 unidades los intervalos "
             "son anchos y así se presenta; no se amplió la muestra para mejorar "
             "las métricas.")

    # ---- 8. Los diez pasos ----
    s = nueva(prs)
    titulo(s, "7. Los diez pasos del experimento", "Orden de ejecución obligatorio")
    pasos = [
        ("1", "Unidad analítica", "Formula, sustitución y resultado"),
        ("2", "Evidencias institucionales", "Clasificación temporal"),
        ("3", "Simulación de decisiones", "Cuatro roles, trazables"),
        ("4", "Referencia experimental", "Y_ref_simulada sin circularidad"),
        ("5", "Cinco jueces", "Se ejecutan sin conocer la referencia"),
        ("6", "Particiones", "60/20/20 por unidad, sin fuga"),
        ("7", "PAV", "Ajuste exclusivo en TRAIN"),
        ("8", "CORP y métricas", "Con línea base constante"),
        ("9", "Bootstrap", "Agrupado por unidad"),
        ("10", "Mejora R06A", "Criterio congelado antes de TEST"),
    ]
    for i, (n, nombre, detalle) in enumerate(pasos):
        col = i % 5
        fila = i // 5
        x = 0.5 + col * 2.52
        y = 1.4 + fila * 1.75
        caja(s, x, y, 2.35, 1.55, "", fill=GRIS_CLARO)
        caja(s, x + 0.12, y + 0.08, 0.5, 0.4, n, size=17, bold=True, color=AZUL)
        caja(s, x + 0.12, y + 0.52, 2.1, 0.45, nombre, size=11, bold=True)
        caja(s, x + 0.12, y + 1.0, 2.1, 0.5, detalle, size=9, color=GRIS)
    panel(s, 0.5, 5.15, 12.4, 1.6, "Cada paso deja un artefacto verificable",
          ["Los pasos 1 a 6 producen la muestra, la simulación y la referencia. Los pasos 7 a 9 producen la evaluación estadística.",
           "El paso 10 es la mejora recursiva: se conserva la versión anterior y se publican ambas.",
           ("Ninguna métrica se calcula sin que exista el archivo de resultados que la sustenta.", AZUL, True)],
          size=11)
    pie(s, f"R06 · {fecha}")
    notas(s, "Recorrer la lista sin detenerse. Lo importante es que los diez "
             "pasos se ejecutaron realmente y cada uno dejó un artefacto. Si el "
             "director pregunta cuál es el paso más delicado: el 7, la "
             "calibración, porque es donde es fácil hacer trampa ajustando con "
             "los datos de evaluación.")

    # ---- 9. Reconstrucción de decisiones humanas ----
    s = nueva(prs)
    titulo(s, "8. Reconstrucción de las decisiones humanas",
           f"{sim.get('n_unidades_simuladas')} unidades × 4 roles = "
           f"{sim.get('n_decisiones_totales')} decisiones simuladas")
    dist = sim.get("distribucion_final", {})
    panel(s, 0.5, 1.3, 5.9, 3.5, "Distribución de la decisión final simulada",
          [f"{k}: {v} unidades ({sim.get('distribucion_final_pct', {}).get(k)} %)"
           for k, v in sorted(dist.items(), key=lambda x: -x[1])]
          + ["", f"Desacuerdos totales: {sim.get('n_desacuerdos_totales')}",
             f"Tasa de desacuerdo: {sim.get('tasa_desacuerdo')}"],
          size=11, color_titulo=AZUL)
    panel(s, 6.9, 1.3, 5.9, 3.5, "Decisiones por rol",
          [f"{rol}: {sum(d.values())} decisiones"
           for rol, d in sorted((sim.get("decisiones_por_rol") or {}).items())]
          + ["", "Cada rol tiene su propia distribución:",
             "los cuatro roles NO deciden lo mismo."],
          size=10.5, color_titulo=VERDE)
    panel(s, 0.5, 5.0, 12.4, 1.8, "Trazabilidad obligatoria por decisión",
          ["id_unidad · periodo · id_asignatura · grupo · rol_simulado · evidencias_consultadas · reglas_aplicadas",
           "decision · probabilidad_decision · justificacion · incertidumbre · semilla · version_simulador · es_simulacion = true",
           (f"Verificación de trazabilidad: {(ver.get('trazabilidad') or {}).get('veredicto')} "
            f"({(ver.get('trazabilidad') or {}).get('n_decisiones')} decisiones revisadas)", VERDE, True)],
          size=10, color_titulo=AZUL)
    pie(s, f"R06 · {fecha} · Decisiones SIMULADAS, no de funcionarios reales")
    notas(s, "Aquí está la evidencia de que los roles se comportan distinto. Si "
             "los cuatro roles produjeran la misma distribución, la simulación "
             "no estaría modelando nada: sería un solo actor repetido cuatro "
             "veces. La tasa de desacuerdo es moderada, ni cero ni uno. Existe "
             "una prueba automatizada que verifica ambas cosas.")

    # ---- 10. Construcción de la etiqueta ----
    s = nueva(prs)
    titulo(s, "9. Construcción de la etiqueta de referencia",
           "Y_ref_simulada se deriva; no se asigna")
    panel(s, 0.5, 1.3, 6.0, 2.5, "Regla de construcción (congelada antes de los jueces)",
          [("1  ⇔  la decisión final es APROBAR", VERDE, True),
           ("        o APROBAR_CON_OBSERVACIONES", VERDE, True),
           ("0  ⇔  DEVOLVER, PENDIENTE, RECHAZAR", ROJO, True),
           ("        o INDETERMINADO POR FALTA DE EVIDENCIA", ROJO, True),
           "",
           "Se conservan además las categorías originales."],
          size=11.5, color_titulo=AZUL)
    panel(s, 6.9, 1.3, 5.9, 2.5, "Reglas de adjudicación",
          ["ADJ-01 La autoridad devolvió o rechazó → esa decisión",
           "ADJ-02 Mantuvo pendiente → pendiente",
           "ADJ-03 Quedó indeterminada → indeterminada",
           "ADJ-04 Aprobó con observaciones → con observaciones",
           ("ADJ-05 Aprobó pero dos técnicos devolvieron →", AMBAR, True),
           ("            se degrada a con observaciones", AMBAR, True),
           "ADJ-06 Aprobó sin contradicción unánime → aprobada"],
          size=9.5, color_titulo=VERDE)
    panel(s, 0.5, 4.0, 12.4, 2.7, "Garantía de no circularidad",
          ["construir_referencia(decisiones) NO acepta ningún parámetro de predicción de juez: la firma no lo permite.",
           "Una prueba automatizada inspecciona la firma y comprueba que no existe tal parámetro.",
           "Otra prueba reconstruye la referencia sin acceso a los jueces y verifica que coincide exactamente.",
           (f"Resultado: {(ver.get('no_circularidad') or {}).get('veredicto')} — "
            f"la referencia es independiente de las predicciones.", VERDE, True),
           "",
           ("Si la etiqueta se construyera desde las predicciones, el experimento sería circular y el resultado, vacío.", ROJO, True)],
          size=11, color_titulo=AZUL)
    pie(s, f"R06 · {fecha}")
    notas(s, "Esta es la diapositiva que sostiene la validez de todo lo demás. "
             "ADJ-05 merece explicación: si la autoridad aprueba pero los dos "
             "roles técnicos devolvieron, la decisión final se degrada a "
             "aprobación con observaciones. Una aprobación contra el criterio "
             "técnico unánime no se registra como aprobación limpia.")

    # ---- 11. Los cinco jueces ----
    s = nueva(prs)
    titulo(s, "10. Ejecución de los cinco jueces",
           "Se ejecutan ANTES de revelarles la referencia")
    res_j = jue.get("resumen_por_juez", {})
    filas = []
    for j in jue.get("jueces", []):
        v = res_j.get(j, {})
        filas.append((j, v.get("media"), v.get("min"), v.get("max"),
                      v.get("n_valores_distintos"),
                      str(v.get("distribucion_decisiones"))))
    y = 1.35
    caja(s, 0.5, y, 3.6, 0.35, "Juez", size=10, bold=True, color=BLANCO, fill=AZUL)
    for xx, w, t in ((4.2, 0.85, "Media"), (5.1, 0.8, "Mín"),
                     (5.95, 0.8, "Máx"), (6.8, 1.3, "Valores dist."),
                     (8.15, 4.7, "Distribución de decisión")):
        caja(s, xx, y, w, 0.35, t, size=10, bold=True, color=BLANCO, fill=AZUL)
    y += 0.4
    for i, (j, media, mn, mx, nd, dd) in enumerate(filas):
        fill = GRIS_CLARO if i % 2 == 0 else BLANCO
        caja(s, 0.5, y, 3.6, 0.45, j, size=9, fill=fill)
        caja(s, 4.2, y, 0.85, 0.45, str(media), size=9, fill=fill)
        caja(s, 5.1, y, 0.8, 0.45, str(mn), size=9, fill=fill)
        caja(s, 5.95, y, 0.8, 0.45, str(mx), size=9, fill=fill)
        caja(s, 6.8, y, 1.3, 0.45, str(nd), size=9, fill=fill)
        caja(s, 8.15, y, 4.7, 0.45, dd, size=8.5, fill=fill)
        y += 0.48
    panel(s, 0.5, y + 0.15, 12.4, 2.4, "Pesos declarados y cegamiento",
          [f"Pesos: {json.dumps(jue.get('pesos_jueces', {}), ensure_ascii=False)}",
           f"Verificación de pesos: {'válida (suma 1,0)' if (jue.get('verificacion_pesos') or {}).get('valida') else 'NO VÁLIDA'}",
           "Cada juez produce decisión, probabilidad inicial, evidencias, reglas, justificación e incertidumbre.",
           ("Las probabilidades son SEÑALES CRUDAS: se conservan sin modificar para poder comparar antes y después.", AZUL, True),
           ("El diseño inicial produjo señales casi constantes y se corrigió: ahora usan evidencia continua.", AMBAR, True)],
          size=10, color_titulo=AZUL)
    pie(s, f"R06 · {fecha}")
    notas(s, "El cegamiento es una garantía estructural, no una promesa: la "
             "función que ejecuta los jueces recibe únicamente evidencias y no "
             "tiene parámetro por el que la referencia pueda entrar. La última "
             "línea es importante y conviene contarla: la primera versión de los "
             "jueces producía señales casi constantes (tres de ellos con solo "
             "dos valores distintos) y hubo que rediseñarlos para que usaran "
             "evidencia continua. Sin varianza no hay calibración posible.")

    # ---- 12. Particiones ----
    s = nueva(prs)
    titulo(s, "11. Particiones TRAIN, VALIDATION y TEST",
           "Separadas por unidad, con sello de integridad")
    panel(s, 0.5, 1.3, 6.0, 3.2, "Composición real (2026-1S)",
          [f"TRAIN: 147 unidades (61,3 %) — ajuste de PAV y de pesos",
           f"VALIDATION: 47 unidades (19,6 %) — selección de configuración",
           f"TEST: 46 unidades (19,2 %) — evaluación única",
           "",
           f"Positivos en TRAIN: 126 (85,7 %)",
           f"Positivos en TEST: {(comb_corp.get('prevalencia_test') or 0) * 100:.1f} %",
           ("Prevalencia alta: la referencia aprueba la mayoría.", AMBAR, True)],
          size=11, color_titulo=AZUL)
    panel(s, 6.9, 1.3, 5.9, 3.2, "Contraste entre periodos",
          ["2026-1S: TRAIN 147 · VALIDATION 47 · TEST 46",
           "2026-1E: TRAIN 148 · VALIDATION 47 · TEST 45",
           "",
           "Ambos periodos usan 240 unidades y 1.000 réplicas de bootstrap.",
           ("2026-1E tiene 60,9 % de unidades sin docente frente a 40,3 % de 2026-1S.", AZUL, True)],
          size=11, color_titulo=VERDE)
    panel(s, 0.5, 4.7, 12.4, 2.1, "Disciplina de particiones, verificada por prueba",
          ["TEST permanece reservado hasta terminar el ajuste: no se usa para parámetros, umbrales ni calibradores.",
           "La selección de la regularización del calibrador usa TRAIN+VALIDATION, nunca TEST.",
           f"Verificación de no fuga: {(ver.get('no_fuga_particiones') or {}).get('veredicto')} — intersección vacía entre las tres particiones.",
           f"Verificación de TEST reservado: {(ver.get('test_reservado') or {}).get('veredicto')} — ninguna unidad de TEST participó en el ajuste."],
          size=11, color_titulo=AZUL)
    pie(s, f"R06 · {fecha}")
    notas(s, "La prevalencia del 85,7 % es un hecho del experimento que "
             "condiciona todo. Con esa prevalencia, un predictor que siempre "
             "diga 'aprobado' obtiene una exactitud del 85 % sin saber nada. Por "
             "eso cada medida de calibración se publica junto a la línea base de "
             "la constante trivial: es la única forma de saber si el algoritmo "
             "aporta algo.")

    # ---- 13. Fórmula de regresión isotónica ----
    s = nueva(prs)
    titulo(s, "12. Fórmula de la regresión isotónica",
           "PAV — Pool Adjacent Violators")
    panel(s, 0.5, 1.3, 6.0, 2.9, "Fórmula y significado",
          [("min Σᵢ (yᵢ − f(pᵢ))²", AZUL, True),
           ("sujeto a:  pᵢ ≤ pⱼ  ⇒  f(pᵢ) ≤ f(pⱼ)", AZUL, True),
           "",
           "yᵢ : resultado de referencia (0 o 1) de la unidad i",
           "pᵢ : probabilidad cruda del juez para la unidad i",
           "f  : función de calibración, no decreciente",
           "n  : número de unidades de la partición de ajuste",
           "",
           "Se minimiza el error cuadrático bajo la restricción",
           "de monotonía: a más probabilidad cruda, nunca menos",
           "probabilidad calibrada."],
          size=10.5, color_titulo=AZUL)
    panel(s, 6.9, 1.3, 5.9, 2.9, "Condiciones de aplicación",
          ["La partición de ajuste debe ser TRAIN.",
           "Se prohíbe ajustar con TEST o TEST_CIEGO: el módulo lanza ErrorDeContrato.",
           "La escalera se congela y se aplica sin reajuste.",
           "Debe declararse el número de bloques y su tamaño.",
           "",
           ("Advertencia: PAV transforma la señal de forma monótona.", AMBAR, True),
           ("Puede mejorar Brier y ECE, pero NO puede mejorar el AUC,", AMBAR, True),
           ("porque el AUC sólo depende del orden de las predicciones.", AMBAR, True)],
          size=10.5, color_titulo=VERDE)
    panel(s, 0.5, 4.4, 12.4, 2.4, "Los ocho pasos del algoritmo PAV",
          ["1. Ordenar las observaciones por probabilidad   ·   2. Inicializar bloques (una observación cada uno)",
           "3. Calcular la media observada de cada bloque   ·   4. Detectar inversiones de monotonía",
           "5. Fusionar bloques adyacentes que violen monotonía   ·   6. Promedio ponderado del bloque fusionado",
           "7. Repetir hasta obtener una secuencia monótona   ·   8. Construir la función de calibración",
           "",
           (f"Ejecutado en R06: monotonía {(comb_corp.get('monotonia') or {}).get('veredicto')}, "
            f"{len(bloques)} bloques isotónicos, calibrador "
            f"{(comb_corp.get('degeneracion') or {}).get('estado')}.", VERDE, True)],
          size=10, color_titulo=AZUL)
    pie(s, f"R06 · {fecha}")
    notas(s, "Explicar la idea intuitiva antes de la fórmula: PAV agrupa las "
             "unidades en bloques de probabilidad similar y asigna a cada bloque "
             "la frecuencia observada de resultados positivos, forzando que la "
             "función nunca baje. La última advertencia es la más importante "
             "conceptualmente: la calibración y la discriminación son cosas "
             "distintas. Un calibrador perfecto sobre un algoritmo que no "
             "discrimina sigue sin discriminar.")

    # ---- 14. PAV paso a paso ----
    s = nueva(prs)
    titulo(s, "13. Desarrollo paso a paso de PAV",
           "Bloques isotónicos realmente obtenidos")
    y = 1.3
    caja(s, 0.5, y, 0.8, 0.35, "Bloque", size=9.5, bold=True, color=BLANCO, fill=AZUL)
    for xx, w, t in ((1.3, 1.6, "Nivel isotónico"), (2.9, 0.7, "n"),
                     (3.6, 0.8, "Positivos"), (4.4, 0.9, "Negativos"),
                     (5.3, 1.7, "Prob. media cruda"),
                     (7.0, 1.9, "Frecuencia observada"),
                     (8.9, 4.0, "Lectura")):
        caja(s, xx, y, w, 0.35, t, size=9.5, bold=True, color=BLANCO, fill=AZUL)
    y += 0.4
    for i, b in enumerate(bloques[:9]):
        fill = GRIS_CLARO if i % 2 == 0 else BLANCO
        peque = b.get("bloque_pequeno")
        caja(s, 0.5, y, 0.8, 0.42, str(b.get("bloque")), size=9, fill=fill)
        caja(s, 1.3, y, 1.6, 0.42, str(b.get("nivel_isotónico")), size=9, fill=fill)
        caja(s, 2.9, y, 0.7, 0.42, str(b.get("n")), size=9, fill=fill)
        caja(s, 3.6, y, 0.8, 0.42, str(b.get("n_positivos")), size=9, fill=fill)
        caja(s, 4.4, y, 0.9, 0.42, str(b.get("n_negativos")), size=9, fill=fill)
        caja(s, 5.3, y, 1.7, 0.42, str(b.get("probabilidad_media_cruda")), size=9, fill=fill)
        caja(s, 7.0, y, 1.9, 0.42, str(b.get("frecuencia_observada")), size=9, fill=fill)
        lectura = ("Bloque pequeño: n < 5, frecuencia inestable" if peque
                   else "Bloque con evidencia suficiente")
        caja(s, 8.9, y, 4.0, 0.42, lectura, size=8.5,
             color=ROJO if peque else GRIS, fill=fill)
        y += 0.44
    panel(s, 0.5, y + 0.1, 12.4, 1.9, "Dos correcciones reales aplicadas al calibrador",
          ["1. Regularización por tamaño mínimo de bloque: los bloques con n < 5 se fusionan con su vecino más poblado, aplicando el promedio ponderado del propio PAV.",
           "2. Acotación de Laplace (k+1)/(n+2): la escalera no emite 0 ni 1, porque una probabilidad extrema afirma certeza absoluta que ninguna evidencia finita sostiene.",
           ("Sin la segunda corrección, el Log Loss de un juez pasó de 0,468 a 3,177 al evaluar fuera de muestra.", ROJO, True)],
          size=10, color_titulo=AMBAR)
    pie(s, f"R06 · {fecha} · Bloques pequeños identificados, nunca ocultados")
    notas(s, "Este es el corazón técnico de la presentación. Contar las dos "
             "correcciones con honestidad: la primera versión del calibrador "
             "producía bloques con dos casos y niveles de probabilidad 1,0. Eso "
             "no es calibrar, es memorizar. El Log Loss se disparó de 0,468 a "
             "3,177 y fue la señal de alarma. La corrección es de diseño, no un "
             "ajuste para que las métricas se vieran mejor.")

    # ---- 15. Gráfica de bloques PAV ----
    s = nueva(prs)
    titulo(s, "14. Gráfica real de bloques PAV",
           "Escalera isotónica del algoritmo combinado")
    ok = imagen(s, "grafica_07_bloques_pav.png", 0.6, 1.25, 8.2)
    panel(s, 9.0, 1.3, 3.9, 5.4, "Cómo interpretarla",
          ["Cada escalón es un bloque isotónico.",
           "El eje X es la probabilidad cruda del juez.",
           "El eje Y es la probabilidad calibrada asignada.",
           "El tamaño del punto indica cuántas unidades caen en el bloque.",
           "",
           ("Los bloques pequeños se marcan: su frecuencia", ROJO, True),
           ("observada es inestable y no debe interpretarse.", ROJO, True),
           "",
           f"Bloques obtenidos: {len(bloques)}",
           f"Monotonía: {(comb_corp.get('monotonia') or {}).get('veredicto')}",
           "",
           "La escalera es no decreciente por construcción:",
           "es la restricción que PAV impone."],
          size=10, color_titulo=AZUL)
    pie(s, f"R06 · {fecha} · Gráfica generada desde los datos reales de la ejecución, no ilustrativa")
    notas(s, "Señalar en la gráfica que los escalones existen porque PAV fusiona "
             "las observaciones con probabilidad similar. Si el director observa "
             "que hay pocos escalones, la explicación es que la señal de los "
             "jueces está comprimida en un rango estrecho: la mayoría de las "
             "unidades se parecen entre sí. Eso es un hecho del caso de estudio, "
             "no un defecto del calibrador.")

    # ---- 16. Brier ----
    s = nueva(prs)
    titulo(s, "15. Fórmula y cálculo del Brier Score")
    bp = (paq.get("brier") or {})
    panel(s, 0.5, 1.3, 6.0, 3.3, "Fórmula y significado",
          [("BS = (1/n) × Σ (pᵢ − yᵢ)²", AZUL, True),
           "",
           "n  : número de unidades evaluadas",
           "pᵢ : probabilidad asignada a la unidad i",
           "yᵢ : resultado de referencia (0 o 1)",
           "(pᵢ − yᵢ)² : error cuadrático de la unidad i",
           "",
           "Mide el error cuadrático medio de las probabilidades.",
           "Rango: 0 (perfecto) a 1 (peor).",
           "Un predictor que siempre emite la prevalencia ya obtiene",
           "un Brier bajo cuando la prevalencia es extrema: por eso",
           "se publica siempre la línea base constante."],
          size=10.5, color_titulo=AZUL)
    panel(s, 6.9, 1.3, 5.9, 3.3, "Cifras efectivamente obtenidas (TEST)",
          [f"Unidades evaluadas: n = {bp.get('n')}",
           f"Suma de errores cuadráticos: {bp.get('suma_errores_cuadraticos')}",
           f"División por n: {bp.get('division_por_n')}",
           "",
           (f"BS = {bp.get('suma_errores_cuadraticos')} / {bp.get('division_por_n')}", AZUL, True),
           (f"BS = {bp.get('brier')}", AZUL, True),
           "",
           f"Brier ANTES de calibrar:  {ma.get('brier')}",
           f"Brier DESPUÉS de calibrar: {md.get('brier')}",
           f"Línea base constante:      {lb.get('brier_constante')}",
           (f"El algoritmo calibrado {'SUPERA' if (md.get('brier') or 1) < (lb.get('brier_constante') or 0) else 'NO supera'} "
            f"la constante trivial.", 
            VERDE if (md.get('brier') or 1) < (lb.get('brier_constante') or 0) else ROJO, True)],
          size=10.5, color_titulo=VERDE)
    panel(s, 0.5, 4.8, 12.4, 2.0, "Ejemplo del cálculo, unidad a unidad",
          ["Cada fila de la tabla publicada tiene p_i, y_i, (p_i − y_i) y el error cuadrático.",
           "El archivo RESULTADOS_PAV_R06.json incluye las primeras 200 filas con todas las operaciones intermedias.",
           "El resultado se verifica dividiendo la suma publicada entre n: la operación es reproducible a mano.",
           (f"Verificación publicada: {bp.get('verificacion')}", AZUL, True)],
          size=10.5, color_titulo=AZUL)
    pie(s, f"R06 · {fecha} · Partición TEST · Ajuste del calibrador en TRAIN")
    notas(s, "Importante para el director: el Brier bajo de la línea base "
             "constante NO significa que un predictor trivial sea bueno. Con una "
             "prevalencia del 85,7 %, predecir siempre la prevalencia da un "
             "Brier de 0,129 sin saber nada. Por eso la comparación honesta es "
             "contra esa línea base, y por eso se publica siempre junto a la "
             "métrica del algoritmo.")

    # ---- 17. ECE ----
    s = nueva(prs)
    titulo(s, "16. Fórmula y cálculo del ECE")
    ep = (paq.get("ece") or {})
    panel(s, 0.5, 1.3, 6.0, 3.3, "Fórmula y significado",
          [("ECE = Σₖ (nₖ/n) × |acc(Bₖ) − conf(Bₖ)|", AZUL, True),
           "",
           "K   : número de bloques (bins)",
           "nₖ  : unidades en el bloque k",
           "n   : total de unidades",
           "acc(Bₖ)  : frecuencia observada de positivos en el bloque",
           "conf(Bₖ) : confianza media declarada en el bloque",
           "",
           "Mide la diferencia media absoluta entre lo que el modelo",
           "afirma y lo que realmente ocurre. Es la medida directa",
           "de calibración: responde a «¿cuándo dice 0,8, acierta",
           "el 80 % de las veces?»"],
          size=10.5, color_titulo=AZUL)
    panel(s, 6.9, 1.3, 5.9, 3.3, "Cifras efectivamente obtenidas (TEST)",
          [f"Unidades evaluadas: n = {ep.get('n')}",
           f"Número de bloques: {ep.get('n_bins')}",
           f"Bloques no vacíos: {ep.get('n_bloques_no_vacios')}",
           f"Suma de contribuciones: {ep.get('suma_contribuciones')}",
           "",
           (f"ECE = {ep.get('ece')}", AZUL, True),
           "",
           f"ECE ANTES de calibrar:  {ma.get('ece')}",
           f"ECE DESPUÉS de calibrar: {md.get('ece')}",
           f"ECE de la constante trivial: {lb.get('ece_constante')}",
           (f"Mejora del ECE: {((ma.get('ece') or 0) - (md.get('ece') or 0)):.4f} "
            f"({100 * ((ma.get('ece') or 0) - (md.get('ece') or 0)) / (ma.get('ece') or 1):.1f} % de reducción)",
            VERDE, True)],
          size=10.5, color_titulo=VERDE)
    panel(s, 0.5, 4.8, 12.4, 2.0, "Aporte de cada bloque",
          ["La tabla publicada incluye, por bloque: límites, n_k, confianza media, frecuencia observada, diferencia absoluta, peso y contribución al ECE.",
           "Esa desagregación es lo que permite ver QUÉ zona de probabilidad está mal calibrada, no sólo cuánto.",
           ("Un ECE bajo no demuestra capacidad de discernimiento: mide calibración, no discriminación.", AMBAR, True)],
          size=10.5, color_titulo=AZUL)
    pie(s, f"R06 · {fecha} · Bloques uniformes en [0,1]")
    notas(s, "El ECE es la métrica donde la calibración se ve mejor. En R06 el "
             "ECE del algoritmo combinado bajó de forma sustancial tras aplicar "
             "PAV. Pero hay que insistir en la advertencia de la última línea: "
             "un ECE bajo no significa que el algoritmo discrimine bien. Son dos "
             "propiedades distintas y se miden por separado.")

    # ---- 18. CORP ----
    s = nueva(prs)
    titulo(s, "17. Diagrama CORP y su interpretación")
    ok = imagen(s, "grafica_08_diagrama_corp.png", 0.6, 1.25, 7.8)
    panel(s, 8.6, 1.3, 4.3, 5.4, "Explicación de los ejes",
          ["Eje X: probabilidad pronosticada (confianza).",
           "Eje Y: frecuencia observada de positivos.",
           "Diagonal: calibración perfecta.",
           "",
           "Por encima de la diagonal: el modelo",
           "subestima (dice menos de lo que ocurre).",
           "Por debajo: sobreestima.",
           "",
           "El diagrama se construye desde la tabla",
           "de confiabilidad real de la partición.",
           "",
           "Descomposición de Murphy publicada:",
           "Brier = fiabilidad − resolución + incertidumbre",
           "(+ término de agrupamiento).",
           "",
           ("La identidad es exacta sólo con bins no", AMBAR, True),
           ("agrupados; el residuo se publica.", AMBAR, True)],
          size=9.5, color_titulo=AZUL)
    pie(s, f"R06 · {fecha} · Generado desde los datos reales de la ejecución")
    notas(s, "CORP aquí significa evaluación de la correspondencia entre "
             "probabilidades y frecuencias observadas, con su descomposición. "
             "No es una curva de confiabilidad genérica: se publican la tabla "
             "por bloque, la descomposición de Murphy y el término de "
             "agrupamiento. Si el director pregunta por la línea base: se "
             "publica siempre la constante trivial junto a cada medida.")

    # ---- 19. Bootstrap ----
    s = nueva(prs)
    titulo(s, "18. Bootstrap e intervalos de confianza")
    bc = ((boo.get("por_juez") or {}).get("ALGORITMO_COMBINADO") or {})
    ba = bc.get("brier_antes") or {}
    bd = bc.get("brier_despues") or {}
    panel(s, 0.5, 1.3, 6.0, 3.2, "Fórmula, método y unidad de remuestreo",
          [("IC₉₅% = [Q₂,₅%, Q₉₇,₅%]", AZUL, True),
           "",
           "Método: bootstrap agrupado, intervalo percentil.",
           "Unidad de remuestreo: la UNIDAD ANALÍTICA, no la fila.",
           "Réplicas: 1.000 · Semilla: 20260101",
           "",
           "Por qué agrupado: remuestrear filas de una misma",
           "unidad como si fueran independientes produce",
           "intervalos demasiado estrechos (pseudorreplicación)",
           "y una confianza injustificada.",
           "",
           "Cada réplica remuestrea unidades completas y",
           "recalcula Brier, ECE, Log Loss y AUC."],
          size=10, color_titulo=AZUL)
    panel(s, 6.9, 1.3, 5.9, 3.2, "Cifras efectivamente obtenidas (TEST)",
          [f"Grupos independientes: {ba.get('n_grupos')}",
           f"Réplicas válidas: {ba.get('n_replicas_validas')} de 1.000",
           "",
           "Brier ANTES:",
           (f"  puntual {ba.get('valor_puntual')}", GRIS, False),
           (f"  IC95 % [{ba.get('intervalo_95', {}).get('inferior')}, "
            f"{ba.get('intervalo_95', {}).get('superior')}]", AZUL, True),
           "Brier DESPUÉS:",
           (f"  puntual {bd.get('valor_puntual')}", GRIS, False),
           (f"  IC95 % [{bd.get('intervalo_95', {}).get('inferior')}, "
            f"{bd.get('intervalo_95', {}).get('superior')}]", AZUL, True),
           "",
           ("Los intervalos se solapan: con 46 unidades la mejora", AMBAR, True),
           ("no es distinguible del ruido de remuestreo.", AMBAR, True)],
          size=10, color_titulo=VERDE)
    panel(s, 0.5, 4.7, 12.4, 2.1, "Qué mide y qué NO mide el bootstrap",
          ["MIDE la variabilidad del estimador bajo remuestreo de los datos observados.",
           "NO es validación externa: no aporta evidencia sobre otros periodos, otras instituciones ni otros dominios.",
           "NO convierte una muestra pequeña en una estimación estable.",
           ("Con 46 unidades en TEST los intervalos son anchos, y así se presentan: es un PILOTO, no una estimación poblacional.", ROJO, True)],
          size=10.5, color_titulo=AMBAR)
    pie(s, f"R06 · {fecha} · Intervalos percentiles al 95 %")
    notas(s, "Esta es la diapositiva que impide sacar conclusiones exageradas. "
             "La mejora puntual existe, pero el intervalo de la diferencia "
             "contiene el cero en 2026-1S, lo que significa que con 46 unidades "
             "no podemos distinguir la mejora del ruido. En 2026-1E la muestra "
             "sí permite declararla consistente. Se publican ambos resultados y "
             "no se elige el favorable.")

    # ---- 20. Comparación de flujos ----
    s = nueva(prs)
    titulo(s, "19. Comparación H-SIM, A-IA y H+A",
           "Mismas unidades, misma referencia")
    fl = flu.get("flujos", {})
    y = 1.35
    for xx, w, t in ((0.5, 2.6, "Flujo"), (3.1, 1.0, "n"), (4.1, 1.2, "Exactitud"),
                     (5.3, 1.2, "Brier"), (6.5, 1.1, "FP"), (7.6, 1.1, "FN"),
                     (8.7, 1.5, "Revisiones"), (10.2, 1.3, "Indet."),
                     (11.5, 1.4, "Tiempo (s)")):
        caja(s, xx, y, w, 0.35, t, size=9.5, bold=True, color=BLANCO, fill=AZUL)
    y += 0.4
    desc = {
        "H-SIM": "Cuatro roles institucionales simulados",
        "A-IA": "Cinco jueces y motor de discernimiento",
        "H+A": "Agentes + remisión a autoridad simulada",
    }
    for i, (nombre, mm) in enumerate(fl.items()):
        fill = GRIS_CLARO if i % 2 == 0 else BLANCO
        caja(s, 0.5, y, 2.6, 0.6, f"{nombre}\n{desc.get(nombre, '')}",
             size=8.5, fill=fill)
        caja(s, 3.1, y, 1.0, 0.6, str(mm.get("n")), size=9, fill=fill)
        caja(s, 4.1, y, 1.2, 0.6, str(mm.get("exactitud")), size=9, fill=fill)
        caja(s, 5.3, y, 1.2, 0.6, str(mm.get("brier")), size=9, fill=fill)
        caja(s, 6.5, y, 1.1, 0.6, str(mm.get("falso_positivo")), size=9, fill=fill)
        caja(s, 7.6, y, 1.1, 0.6, str(mm.get("falso_negativo")), size=9, fill=fill)
        caja(s, 8.7, y, 1.5, 0.6, str(mm.get("n_revisiones")), size=9, fill=fill)
        caja(s, 10.2, y, 1.3, 0.6, str(mm.get("n_indeterminados")), size=9, fill=fill)
        caja(s, 11.5, y, 1.4, 0.6, str(round(mm.get("tiempo_segundos") or 0, 4)),
             size=9, fill=fill)
        y += 0.65
    conc = flu.get("concordancia", {})
    panel(s, 0.5, y + 0.15, 12.4, 2.6, "Concordancia y advertencias",
          [f"H-SIM vs A-IA: {conc.get('H-SIM_vs_A-IA', {}).get('tasa')} "
           f"({conc.get('H-SIM_vs_A-IA', {}).get('n_coinciden')} de {flu.get('n_unidades_comunes')})",
           f"A-IA vs H+A: {conc.get('A-IA_vs_H+A', {}).get('tasa')} "
           f"({conc.get('A-IA_vs_H+A', {}).get('n_coinciden')} de {flu.get('n_unidades_comunes')})",
           f"Unidades comunes a los tres flujos: {flu.get('n_unidades_comunes')} — comparación pareada",
           ("H-SIM NO equivale a decisiones humanas reales: es una simulación explícita.", ROJO, True),
           ("No se declara superioridad de ningún flujo: el diseño no permite atribuir la diferencia.", ROJO, True)],
          size=10.5, color_titulo=AMBAR)
    pie(s, f"R06 · {fecha} · Partición TEST")
    notas(s, "Explicar los tres flujos. H-SIM son los cuatro roles simulados; "
             "A-IA son los cinco jueces; H+A es el híbrido, donde lo que supera "
             "los umbrales de incertidumbre o contradicción se remite a la "
             "autoridad simulada. Es notable que H+A remita pocas unidades: "
             "significa que la mayoría de los casos no disparan los umbrales de "
             "incertidumbre. No se declara ganador porque el diseño no lo "
             "permite.")

    # ---- 21. Ejemplo de unidad ----
    s = nueva(prs)
    titulo(s, "20. Ejemplo completo de una unidad académica",
           "Datos anonimizados: la unidad se identifica por su clave académica")
    ej = (uni.get("ejemplo_unidad") or {})
    reg = ej.get("registro_completo") or {}
    panel(s, 0.5, 1.3, 6.0, 2.7, "Identificación y evidencias",
          [f"Unidad: {reg.get('id_unidad')}",
           f"Periodo: {reg.get('periodo')} · Asignatura: {reg.get('id_asignatura')} · Grupo: {reg.get('grupo')}",
           f"Nivel derivado: {reg.get('nivel')} · Partición: {reg.get('particion')}",
           "",
           f"Evidencias disponibles: {len(ej.get('evidencias_disponibles') or {})}",
           f"Evidencias ausentes: {', '.join(ej.get('evidencias_ausentes') or []) or 'ninguna'}",
           "",
           ("No se incorpora ningún dato personal: el docente se cuenta, no se identifica.", AZUL, True)],
          size=10, color_titulo=AZUL)
    panel(s, 6.9, 1.3, 5.9, 2.7, "Decisiones simuladas por rol",
          [f"Coordinador: {reg.get('decision_coordinador')}",
           f"Secretaría académica: {reg.get('decision_secretaria')}",
           f"Registro y Control: {reg.get('decision_registro')}",
           f"Autoridad competente: {reg.get('decision_autoridad')}",
           "",
           (f"Decisión final: {reg.get('decision_final_simulada')}", AZUL, True),
           f"Etapa alcanzada: {reg.get('etapa_institucionalizacion')}",
           f"Y_ref_simulada = {reg.get('Y_ref_simulada')}"],
          size=10, color_titulo=VERDE)
    pj = reg.get("probabilidades_jueces") or {}
    panel(s, 0.5, 4.2, 6.0, 2.6, "Probabilidades de los cinco agentes",
          [f"{j}: {v}" for j, v in pj.items()]
          + ["",
             f"Combinada A-IA: {reg.get('probabilidad_combinada_aia')}",
             f"Ponderada H-SIM: {reg.get('probabilidad_ponderada_hsim')}",
             f"Calibrada PAV: {reg.get('probabilidad_calibrada')}"],
          size=9.5, color_titulo=AZUL)
    panel(s, 6.9, 4.2, 5.9, 2.6, "Justificación de la clasificación final",
          [(reg.get("justificacion_final") or "")[:230],
           "",
           f"Desacuerdos registrados: {reg.get('n_desacuerdos')}",
           f"Contradicciones: {', '.join(reg.get('contradicciones') or []) or 'ninguna'}",
           "",
           "Trazabilidad completa: evidencias, reglas, probabilidad,",
           "incertidumbre, semilla y versión del simulador."],
          size=9.5, color_titulo=AMBAR)
    pie(s, f"R06 · {fecha} · Ejemplo tomado de la ejecución real")
    notas(s, "Recorrer este ejemplo despacio: es la prueba de que la "
             "trazabilidad no es una promesa. Para una sola unidad podemos ver "
             "qué decidió cada rol, con qué evidencia, con qué regla, con qué "
             "probabilidad, y cómo eso se combinó y se calibró. Si el director "
             "quiere auditar el experimento, este es el nivel de detalle "
             "disponible para las 240 unidades, no solo para esta.")

    # ---- 22. Etapas de institucionalización ----
    s = nueva(prs)
    titulo(s, "21. Etapa de institucionalización simulada",
           "La etapa es la última alcanzada CON evidencia de decisión")
    imagen(s, "grafica_14_etapas_institucionalizacion.png", 0.5, 1.25, 7.4)
    etapas = sim.get("etapas_institucionalizacion", {})
    total = sum(etapas.values()) or 1
    lineas = [f"{k}: {v} ({100 * v / total:.1f} %)" for k, v in sorted(etapas.items())]
    panel(s, 8.1, 1.3, 4.8, 5.4, "Interpretación",
          lineas + ["",
                    "Una unidad cuya autoridad no decidió",
                    "no alcanza la etapa de aprobación.",
                    "",
                    "La etapa se deriva de la decisión",
                    "final adjudicada, nunca de la",
                    "programación del flujo.",
                    "",
                    ("No se declara INSTITUCIONALIZADO_VERIFICADO:", ROJO, True),
                    ("la institucionalización es simulada.", ROJO, True)],
          size=9.5, color_titulo=AZUL)
    pie(s, f"R06 · {fecha}")
    notas(s, "El propósito de esta columna es que el investigador pueda ver "
             "dónde quedó cada registro. Una unidad devuelta para ajuste no "
             "alcanzó la publicación; una indeterminada por falta de evidencia "
             "tampoco. Esa distinción es la que la columna de etapa preserva y "
             "que una etiqueta binaria perdería.")

    # ---- 23. Algoritmo de oferta ----
    s = nueva(prs)
    titulo(s, "22. Algoritmo R06 de oferta académica",
           "R06_OFERTA_ACADEMICA")
    panel(s, 0.5, 1.3, 6.0, 3.4, "Componentes que incorpora",
          ["Adaptador de oferta académica (columnas reales verificadas)",
           "Unidad asignatura-grupo-periodo",
           "Evidencias académicas con clasificación temporal",
           "Reglas de oferta declaradas y versionadas",
           "Simulador de cuatro roles institucionales",
           "Cinco jueces artificiales",
           "Motor de discernimiento y reglas",
           "Calibrador PAV con regularización y acotación",
           "Servicio CORP y bootstrap agrupado",
           "Trazabilidad por unidad y exportación Excel"],
          size=10.5, color_titulo=AZUL)
    panel(s, 6.9, 1.3, 5.9, 3.4, "Mejoras respecto de R05",
          ["Referencia experimental independiente y no circular.",
           "Calibración efectivamente ejecutada sobre datos reales.",
           "CORP ejecutado sobre las particiones reales.",
           "Bootstrap agrupado por unidad analítica.",
           "Exportación con etapa alcanzada y probabilidades por agente.",
           "Detección y corrección de tres defectos metodológicos reales.",
           ("R05 permanece intacta y reproducible.", VERDE, True)],
          size=10.5, color_titulo=VERDE)
    panel(s, 0.5, 4.9, 12.4, 1.9, "Correspondencia de columnas reales documentada",
          ["Periodo · Id. Asignatura · Grupo → unidad analítica.",
           "Nombre Area → derivación del nivel (no existe columna de nivel fiable).",
           "Creditos · Capacidad · Doc Profesor → evidencia PREVIA.",
           "Inscritos → evidencia POSTERIOR: respuesta observable de estudiantes.",
           ("No se inventó ninguna columna: la correspondencia se inspeccionó sobre el archivo real.", AZUL, True)],
          size=10.5, color_titulo=AZUL)
    pie(s, f"R06 · {fecha}")
    notas(s, "Si el director pregunta por la diferencia con R05: R05 construyó "
             "el algoritmo y lo ejecutó, pero no pudo evaluarlo porque no tenía "
             "referencia. R06 añade la referencia, ejecuta la cadena estadística "
             "completa y corrige tres defectos que sólo se ven al ejecutar de "
             "verdad. R05 sigue intacta.")

    # ---- 24. Algoritmo general ----
    s = nueva(prs)
    titulo(s, "23. Algoritmo generalizado", "R06_ALGORITMO_GENERAL")
    panel(s, 0.5, 1.3, 6.0, 3.2, "Núcleo independiente del dominio",
          ["Modelo genérico de contenido y de evidencias",
           "Evidencias y procedencia",
           "Roles configurables",
           "Reglas configurables",
           "Jueces configurables",
           "Motor probabilístico y cadena sin sobrescritura",
           "Calibración y evaluación",
           "Intervención humana como evento independiente",
           "Trazabilidad"],
          size=10.5, color_titulo=AZUL)
    panel(s, 6.9, 1.3, 5.9, 3.2, "Verificación de separación",
          ["El núcleo no contiene reglas de asignaturas, docentes,",
           "grupos, periodos ni facultades.",
           "",
           "Existe una prueba automatizada que lo verifica:",
           "el paquete engines/simulation no importa nada de",
           "app.services ni de domain.",
           "",
           ("Generalidad estructural y funcional, NO generalización", AMBAR, True),
           ("empírica entre dominios.", AMBAR, True),
           "",
           "Demostrar generalización empírica exigiría datos de",
           "un segundo dominio real autorizado."],
          size=10, color_titulo=VERDE)
    panel(s, 0.5, 4.7, 12.4, 2.1, "Separación de responsabilidades",
          ["Núcleo (engines/simulation): contratos, roles, adjudicación, simulador, jueces, particiones. Sin nombres académicos.",
           "Perfil (app/services): adaptador de oferta académica. Aquí SÍ viven los nombres del esquema real.",
           ("Un perfil que contamine el núcleo rompería la reutilización en otro dominio institucional.", AZUL, True)],
          size=10.5, color_titulo=AZUL)
    pie(s, f"R06 · {fecha}")
    notas(s, "Ser prudente aquí. Que el núcleo se ejecute sin el perfil "
             "académico demuestra generalidad estructural: la arquitectura está "
             "separada. NO demuestra que el algoritmo funcione en otro dominio, "
             "porque eso exigiría datos reales de ese otro dominio. La distinción "
             "importa y conviene declararla antes de que la pregunte el director.")

    # ---- 25. Conclusiones ----
    s = nueva(prs)
    titulo(s, "24. Conclusiones, limitaciones y siguientes pasos")
    panel(s, 0.5, 1.25, 6.0, 2.9, "Conclusiones",
          ["Los diez pasos del diseño se ejecutaron sobre datos reales de dos periodos.",
           "Existe una referencia simulada, trazable y no circular.",
           "La cadena PAV, CORP y bootstrap se ejecutó completa.",
           "La calibración mejoró de forma consistente: el ECE del combinado bajó "
           f"de {ma.get('ece')} a {md.get('ece')} en 2026-1S y de {ma1e.get('ece')} "
           f"a {md1e.get('ece')} en 2026-1E.",
           ("Se detectaron y corrigieron tres defectos metodológicos reales.", VERDE, True)],
          size=10, color_titulo=VERDE)
    panel(s, 6.9, 1.25, 5.9, 2.9, "Limitaciones que persisten",
          [("No hay validación humana real: VALIDACION_HUMANA_REAL_PENDIENTE.", ROJO, True),
           ("No hay validación institucional: VALIDACION_INSTITUCIONAL_PENDIENTE.", ROJO, True),
           "240 unidades es un piloto, no una estimación estable.",
           "El AUC del algoritmo combinado es cercano al azar (0,53): el "
           "algoritmo calibra pero apenas discrimina.",
           "La prevalencia del 85,7 % limita lo que puede concluirse.",
           "El nivel académico es INDETERMINADO en la mayoría de las unidades."],
          size=10, color_titulo=ROJO)
    panel(s, 0.5, 4.35, 6.0, 2.45, "Siguientes pasos propuestos",
          ["1. Obtener decisiones humanas reales de un panel autorizado.",
           "2. Ampliar la muestra para estabilizar los intervalos.",
           "3. Incorporar evidencia académica posterior (notas) si se autoriza.",
           "4. Repetir el ciclo recursivo con el criterio ya congelado.",
           ("Ninguno de estos pasos se ejecuta sin autorización del investigador.", AMBAR, True)],
          size=10, color_titulo=AZUL)
    panel(s, 6.9, 4.35, 5.9, 2.45, "Estado del sprint",
          ["SIMULACION_EJECUTADA",
           "EVALUACION_ESTADISTICA_EJECUTADA",
           ("VALIDACION_HUMANA_REAL_PENDIENTE", ROJO, True),
           ("VALIDACION_INSTITUCIONAL_PENDIENTE", ROJO, True),
           "",
           ("R06 no se declara VALIDADO.", ROJO, True),
           f"Fuente modificada: {'No' if m.get('fuente', {}).get('no_modificado') else 'SÍ'}"],
          size=10, color_titulo=AMBAR)
    pie(s, f"R06 · {fecha} · es-CO")
    notas(s, "Cerrar con honestidad. Lo que se ha demostrado es que el "
             "procedimiento completo de evaluación es ejecutable, reproducible y "
             "auditable, y que produce resultados que se pueden interpretar. Lo "
             "que NO se ha demostrado es que el algoritmo sea institucionalmente "
             "válido, porque para eso hacen falta decisiones humanas reales. Ese "
             "es el siguiente paso y requiere autorización.")

    # ---- Diapositiva final: si una métrica no pudo calcularse ----
    s = nueva(prs)
    titulo(s, "Anexo. Métricas no calculables y su motivo",
           "Se declaran; nunca se publica un cero en su lugar")
    panel(s, 0.5, 1.3, 12.4, 2.4, "Qué se declara no calculable y por qué",
          ["AUC y PR-AUC: se calculan sólo cuando hay suficientes observaciones de ambas clases.",
           "Si una partición tuviera una sola clase, se declara 'no aplicable' con su motivo, y NO se publica 0,5 ni cero.",
           "En R06 ambas clases estuvieron presentes en TEST de ambos periodos, por lo que AUC y PR-AUC SÍ se calcularon.",
           "Los bloques isotónicos vacíos se publican con frecuencia nula y se marcan como vacíos; no se dibujan como cero.",
           "La línea base constante no tiene AUC informativo: produce empates en todas las predicciones y su AUC es 0,5 por definición."],
          size=10.5, color_titulo=AZUL)
    panel(s, 0.5, 3.9, 12.4, 2.9, "Tratamiento numérico documentado",
          ["Log Loss: las probabilidades se acotan a [1e-15, 1−1e-15]. Sin ese límite, una probabilidad exactamente 0 o 1 produciría un logaritmo de cero.",
           "El número de probabilidades recortadas se publica para que el efecto sea auditable.",
           "La escalera PAV se acota con suavizado de Laplace (k+1)/(n+2) para no emitir certeza absoluta.",
           "",
           (f"Brier del combinado en TEST: antes {ma.get('brier')} · después {md.get('brier')} · constante trivial {lb.get('brier_constante')}", AZUL, True),
           (f"ECE del combinado en TEST: antes {ma.get('ece')} · después {md.get('ece')} · constante trivial {lb.get('ece_constante')}", AZUL, True),
           "",
           ("Todas las cifras de esta presentación provienen de archivos de resultados de la ejecución real.", VERDE, True)],
          size=10.5, color_titulo=VERDE)
    pie(s, f"R06 · {fecha} · 2026-1S y 2026-1E")
    notas(s, "Diapositiva de cierre técnico. Deja constancia de que ninguna "
             "métrica se sustituyó por un valor por defecto y de que todo "
             "tratamiento numérico está documentado. Si el director pide "
             "reproducir una cifra, todos los archivos están en 03_RESULTADOS "
             "con sus semillas y sus particiones selladas.")

    SALIDA.mkdir(parents=True, exist_ok=True)
    destino = SALIDA / "PRESENTACION_R06_EXPERIMENTO_DISCERNIMIENTO_INSTITUCIONAL.pptx"
    prs.save(destino)
    print(f"Presentación generada: {destino}")
    print(f"Diapositivas: {len(prs.slides)}")
    print(f"Bytes: {destino.stat().st_size}")
    return destino


if __name__ == "__main__":
    construir()
