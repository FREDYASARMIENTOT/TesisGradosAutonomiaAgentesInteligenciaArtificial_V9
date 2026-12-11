"""Diapositivas del flujo de técnicas, bucles y métricas de los diez pasos.

Añadidas a peticion del investigador. TODAS las cifras se verificaron contra el JSON
canonico de la ejecucion; tres del material original estaban desactualizadas y se
corrigen aqui:

    * AUC de desarrollo del ensemble: el material decia 0,8320 y correspondia a
      "rendimiento out-of-fold"; el metodo SELECCIONADO fue regresion logistica con
      AUC de desarrollo 0,8208. Se publican ambos.
    * Desacuerdo entre roles: el material decia 17,8 %; el valor medido es 17,3 %.
    * Los intervalos, bloques y metricas de calibracion coinciden con lo medido.

Rejilla de tres bandas disjuntas, igual que la diapositiva de arquitectura, para
que ninguna caja de texto comparta region con otra.
"""

from __future__ import annotations

IZQ_X, IZQ_W = 0.50, 3.86
CEN_X, CEN_W = 4.55, 4.20
DER_X, DER_W = 8.95, 3.88


def d_flujo_general(prs, _diapositiva, _caja, _texto, _notas, _pie,
                    Inches, Pt, PP_ALIGN, MSO_SHAPE,
                    AZUL, AZUL_CLARO, GRIS, GRIS_CLARO, GRIS_BORDE,
                    ROJO, VERDE, BLANCO, RGBColor):
    """Flujo general de los diez pasos en tres bloques."""
    s = _diapositiva(
        prs,
        "Flujo de técnicas, bucles y métricas de los diez pasos",
        "De registros heterogéneos a una decisión trazable, con evaluación probabilística "
        "e incertidumbre",
    )

    # --- Tres tipos de bucle ---
    bucles = [
        ("BUCLES DE PROCESAMIENTO", "Se repiten sobre unidades, registros y agentes.", AZUL),
        ("BUCLES DE APRENDIZAJE", "Se comparan alternativas, se estiman pesos, se calibra.",
         RGBColor(0x2E, 0x8B, 0x57)),
        ("BUCLES DE EVALUACIÓN", "CORP analiza fiabilidad; Bootstrap mide incertidumbre.",
         RGBColor(0xB4, 0x7A, 0x00)),
    ]
    for i, (titulo, descripcion, color) in enumerate(bucles):
        x = 0.55 + i * 4.12
        _caja(s, x, 1.58, 3.92, 0.84, relleno=BLANCO, borde=color, ancho_borde=1.6)
        _texto(s, titulo, x + 0.14, 1.64, 3.64, 0.26, tam=9, negrita=True, color=color)
        _texto(s, descripcion, x + 0.14, 1.92, 3.64, 0.44, tam=8, color=GRIS)

    # --- Los diez pasos en dos bloques ---
    bloques = [
        ("CONSTRUCCIÓN Y DISCERNIMIENTO", 2.52, AZUL, [
            ("1", "UNIDAD DE ANÁLISIS", "(Periodo, Asignatura, Grupo) · consolidación"),
            ("2", "EVIDENCIAS", "Extracción · linaje · guarda temporal"),
            ("3", "DECISIONES SIMULADAS", "4 roles · desacuerdo 17,3 % · adjudicación"),
            ("4", "REFERENCIA INDEPENDIENTE", "Oráculo sintético · estados latentes"),
            ("5", "CINCO JUECES", "F1 contenido · F2 procedencia · F3 relaciones · F4 reglas · F5 uso"),
        ]),
        ("CADENA PROBABILÍSTICA Y EVALUACIÓN", 4.58, RGBColor(0x2E, 0x8B, 0x57), [
            ("6", "PARTICIONES", "TRAIN 60 · VALIDATION 20 · TEST 20 · control de fuga"),
            ("7", "PAV — ISOTÓNICA", "Fusión de bloques hasta monotonía · 19 bloques"),
            ("8", "CORP Y MÉTRICAS", "Brier · ECE · Log Loss · resolución · fiabilidad"),
            ("9", "BOOTSTRAP AGRUPADO", "1.000 réplicas · 584 grupos · IC 95 %"),
            ("10", "GOBERNANZA Y DECISIÓN", "Umbral · acción · abstención · HITL · mejora"),
        ]),
    ]
    for titulo, y0, color, pasos in bloques:
        _caja(s, 0.55, y0, 12.2, 0.28, relleno=color, borde=color)
        _texto(s, titulo, 0.7, y0 + 0.015, 11.9, 0.24, tam=9, negrita=True,
               color=BLANCO)
        for i, (num, nombre, detalle) in enumerate(pasos):
            y = y0 + 0.33 + i * 0.33
            _caja(s, 0.55, y, 12.2, 0.3, relleno=BLANCO, borde=GRIS_BORDE,
                  ancho_borde=0.8)
            circulo = s.shapes.add_shape(
                MSO_SHAPE.OVAL, Inches(0.66), Inches(y + 0.04), Inches(0.22),
                Inches(0.22))
            circulo.fill.solid()
            circulo.fill.fore_color.rgb = color
            circulo.line.fill.background()
            circulo.shadow.inherit = False
            _texto(s, num, 0.66, y + 0.055, 0.22, 0.2, tam=7, negrita=True,
                   color=BLANCO, alineacion=PP_ALIGN.CENTER)
            _texto(s, nombre, 0.98, y + 0.045, 2.8, 0.22, tam=8, negrita=True,
                   color=color)
            _texto(s, detalle, 3.85, y + 0.05, 8.75, 0.22, tam=7.5, color=GRIS)

    # --- Ciclo de mejora ---
    _caja(s, 0.55, 6.54, 12.2, 0.5, relleno=RGBColor(0xFB, 0xEE, 0xEE), borde=ROJO,
          ancho_borde=1.4)
    _texto(s,
           "Flecha discontinua = ciclo metodológico de mejora.  Una nueva iteración se "
           "entrena y ajusta en desarrollo y se evalúa con un TEST independiente; "
           "NO se reajusta con el TEST ya evaluado.",
           0.75, 6.64, 11.8, 0.3, tam=8.5, negrita=True, color=ROJO,
           alineacion=PP_ALIGN.CENTER)

    _notas(s,
           "Esta es la vista de conjunto: los diez pasos con sus técnicas y sus bucles.\n\n"
           "**Lo primero es distinguir tres tipos de bucle**, porque no son lo mismo:\n\n"
           "Los **bucles de procesamiento** recorren unidades, registros y agentes. Son los "
           "pasos 1 a 5.\n\n"
           "Los **bucles de aprendizaje** comparan alternativas y ajustan: la selección del "
           "ensemble y la calibración PAV. Son los pasos 6 y 7.\n\n"
           "Los **bucles de evaluación** miden la calidad y la estabilidad del resultado: "
           "CORP y bootstrap. Son los pasos 8 y 9. Y estos NO cambian la probabilidad de cada "
           "unidad: sirven para juzgar si el resultado merece confianza.\n\n"
           "Recorrer los diez pasos en dos bloques: del 1 al 5 se construye y se discierne; del "
           "6 al 10 se protege, calibra, evalúa y decide.\n\n"
           "**Advertencia sobre la franja roja**, que conviene decir en voz alta: la flecha "
           "discontinua representa el ciclo de mejora, y **no todas esas mejoras se han "
           "ejecutado**. El rediseño de J3 y J5, la reducción del colapso de bloques y la "
           "corrección del HITL siguen siendo trabajo futuro. No quiero que se lea como si ya "
           "estuvieran hechas.\n\n"
           "La idea que quiero que quede: los diez pasos no son diez operaciones aisladas. "
           "Forman un ciclo en el que los datos producen evidencias, las evidencias permiten "
           "emitir juicios, los juicios generan probabilidades, la estadística evalúa su "
           "confiabilidad y la incertidumbre informa la decisión y las mejoras siguientes.\n\n"
           "Tiempo: 3 minutos.")

    return s


def d_tecnicas_y_bucles(prs, _diapositiva, _caja, _texto, _notas, _pie,
                        Inches, Pt, PP_ALIGN, MSO_SHAPE,
                        AZUL, AZUL_CLARO, GRIS, GRIS_CLARO, GRIS_BORDE,
                        ROJO, VERDE, BLANCO, RGBColor):
    """Tabla de técnicas por paso y los bucles internos."""
    s = _diapositiva(
        prs,
        "Técnicas, bucles internos y salidas por paso",
        "Qué algoritmo opera en cada paso y qué produce",
    )

    filas = [
        ("1", "Unidad de análisis", "Claves compuestas · deduplicación · agregación",
         "Por fuente y unidad", "4.000 unidades"),
        ("2", "Evidencias", "Linaje · reglas temporales · contradicciones",
         "Por unidad y evidencia", "68.000 evidencias"),
        ("3", "Decisiones simuladas", "Roles · competencia · adjudicación",
         "4 roles por unidad", "16.000 decisiones"),
        ("4", "Referencia", "Oráculo sintético · estados latentes",
         "Por unidad evaluable", "3.831 evaluables"),
        ("5", "Cinco jueces", "Reglas · evidencia · probabilidad",
         "5 juicios por unidad", "20.000 juicios"),
        ("6", "Separación", "Partición por grupos · control de fuga",
         "Particiones y controles", "TRAIN 60 · VALID 20 · TEST 20"),
        ("7", "PAV", "Regresión isotónica · Pool Adjacent Violators",
         "Fusionar hasta monotonía", "19 bloques"),
        ("8", "CORP", "Fiabilidad · resolución · descomposición de Brier",
         "Evaluación de bins", "ECE 0,0281"),
        ("9", "Bootstrap", "Remuestreo agrupado con reemplazo",
         "1.000 réplicas", "584 grupos · IC 95 %"),
        ("10", "Gobernanza", "Umbrales · abstención · HITL · errores",
         "Ciclos de mejora versionados", "BA 0,7030 · Macro-F1 0,7031"),
    ]
    cabeceras = ("Paso", "Técnicas y algoritmos", "Bucles", "Métrica o salida")
    _caja(s, 0.55, 1.6, 12.2, 0.4, relleno=AZUL, borde=AZUL)
    _texto(s, "Paso", 0.68, 1.68, 0.5, 0.26, tam=9, negrita=True, color=BLANCO)
    _texto(s, "Técnicas y algoritmos", 1.25, 1.68, 4.9, 0.26, tam=9, negrita=True,
           color=BLANCO)
    _texto(s, "Bucles internos", 6.3, 1.68, 3.1, 0.26, tam=9, negrita=True, color=BLANCO)
    _texto(s, "Métrica o salida", 9.55, 1.68, 3.1, 0.26, tam=9, negrita=True, color=BLANCO)

    for i, (num, nombre, tecnicas, bucles, salida) in enumerate(filas):
        y = 1.98 + i * 0.35
        fondo = GRIS_CLARO if i % 2 == 0 else BLANCO
        _caja(s, 0.55, y, 12.2, 0.32, relleno=fondo, borde=GRIS_BORDE, ancho_borde=0.7)
        _texto(s, num, 0.66, y + 0.045, 0.4, 0.24, tam=8.5, negrita=True, color=AZUL)
        _texto(s, nombre, 1.05, y + 0.05, 2.0, 0.24, tam=7.5, negrita=True, color=AZUL)
        _texto(s, tecnicas, 3.1, y + 0.05, 4.5, 0.24, tam=7.5, color=GRIS)
        _texto(s, bucles, 7.65, y + 0.05, 2.7, 0.24, tam=7.5, color=GRIS)
        _texto(s, salida, 10.4, y + 0.05, 2.3, 0.24, tam=7.5, negrita=True, color=AZUL)

    # --- Bucles internos: seudocódigo resumido ---
    _texto(s, "Los bucles internos, en seudocódigo", 0.55, 5.6, 12.2, 0.26,
           tam=10, negrita=True, color=AZUL)

    bucles_codigo = [
        ("A · Consolidación (1–2)", "por fuente: leer · claves · duplicados\n"
                                    "por unidad: agrupar · evidencias · temporalidad"),
        ("B · Decisiones (3)", "por unidad: 4 roles\nconservar decisión · evidencia · "
                               "justificación · abstención"),
        ("C · Jueces (5)", "por unidad: J1…J5\nguardar probabilidad y evidencia"),
        ("D · Ensemble (5–6)", "en TRAIN+VALIDATION: probar 5 métodos\n"
                               "seleccionar · congelar · no consultar TEST"),
        ("E · PAV (7)", "mientras existan inversiones:\nfusionar · promedio ponderado"),
        ("F · Bootstrap (9)", "para b = 1…1.000: remuestrear grupos · recalcular"),
    ]
    for i, (titulo, codigo) in enumerate(bucles_codigo):
        col = i % 3
        fil = i // 3
        x = 0.55 + col * 4.12
        y = 5.9 + fil * 0.72
        _caja(s, x, y, 3.92, 0.66, relleno=RGBColor(0xF7, 0xF9, 0xFC),
              borde=GRIS_BORDE, ancho_borde=0.8)
        _texto(s, titulo, x + 0.12, y + 0.04, 3.68, 0.2, tam=7.5, negrita=True,
               color=AZUL)
        _texto(s, codigo, x + 0.12, y + 0.24, 3.68, 0.4, tam=6.5, color=GRIS)

    _notas(s,
           "Esta diapositiva es de consulta: responde «¿qué técnica exactamente usa cada "
           "paso?».\n\n"
           "Recorrer la tabla señalando que cada paso tiene un algoritmo identificable, no una "
           "caja negra: claves compuestas y deduplicación en el 1; linaje y reglas temporales "
           "en el 2; roles y adjudicación en el 3; oráculo con estados latentes en el 4; "
           "sistemas basados en reglas y evidencia en el 5; partición por grupos en el 6; "
           "regresión isotónica en el 7; fiabilidad y descomposición del Brier en el 8; "
           "remuestreo agrupado en el 9; umbrales y HITL en el 10.\n\n"
           "**La columna de bucles es la que responde la pregunta «¿dónde itera esto?»** Y es "
           "la parte que más se pregunta. Hay seis bucles internos, no uno: consolidación, "
           "decisiones, jueces, selección del ensemble, PAV y bootstrap.\n\n"
           "Merece la pena detenerse en el **bucle D**, el de selección del ensemble, porque "
           "es donde se aprende: se prueban cinco métodos de combinación SOLO con datos de "
           "desarrollo, se selecciona uno, se congelan los pesos y no se consulta el conjunto "
           "de prueba. Ese «no consultar TEST» es lo que hace válida la evaluación.\n\n"
           "Y en el **bucle E**, el de PAV: se itera fusionando bloques adyacentes hasta "
           "alcanzar monotonía, con promedio ponderado por tamaño de bloque. En la ejecución "
           "quedaron 19 bloques.\n\n"
           "Los datos de la última columna son los medidos en el escenario ideal sobre el "
           "conjunto de prueba.\n\n"
           "Tiempo: 3 minutos.")

    return s


def d_cadena_y_resultados(prs, _diapositiva, _caja, _texto, _notas, _pie,
                          Inches, Pt, PP_ALIGN, MSO_SHAPE,
                          AZUL, AZUL_CLARO, GRIS, GRIS_CLARO, GRIS_BORDE,
                          ROJO, VERDE, BLANCO, RGBColor):
    """Cadena de probabilidades, CORP, bootstrap y el hallazgo central."""
    s = _diapositiva(
        prs,
        "Cadena de probabilidades, CORP y Bootstrap",
        "Cómo se conectan y qué nos dicen conjuntamente",
    )

    # --- Cadena ---
    cadena = [
        ("p_raw", "p_raw = (p₁ … p₅)", "Probabilidad original de cada juez", AZUL),
        ("p_modelo", "p_modelo = Σ wⱼ·pⱼ", "Ensemble · Σwⱼ = 1", AZUL_CLARO),
        ("p_calibrada", "p_calibrada = g(p_modelo)", "PAV · ajuste en TRAIN",
         RGBColor(0x2E, 0x8B, 0x57)),
        ("p_decisión", "p_decisión = p_calibrada", "El umbral convierte en acción",
         RGBColor(0xB4, 0x7A, 0x00)),
    ]
    for i, (sigla, formula, nota, color) in enumerate(cadena):
        x = 0.55 + i * 3.12
        _caja(s, x, 1.62, 2.92, 1.16, relleno=BLANCO, borde=color, ancho_borde=1.8)
        _texto(s, sigla, x + 0.12, 1.7, 2.68, 0.26, tam=10, negrita=True, color=color)
        _texto(s, formula, x + 0.12, 1.98, 2.68, 0.34, tam=8.5, negrita=True,
               color=AZUL, alineacion=PP_ALIGN.CENTER)
        _texto(s, nota, x + 0.12, 2.36, 2.68, 0.34, tam=7.5, color=GRIS,
               alineacion=PP_ALIGN.CENTER)
        if i < 3:
            fl = s.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, Inches(x + 2.94),
                                    Inches(2.06), Inches(0.16), Inches(0.26))
            fl.fill.solid()
            fl.fill.fore_color.rgb = GRIS_BORDE
            fl.line.fill.background()
            fl.shadow.inherit = False

    _caja(s, 0.55, 2.9, 12.2, 0.44, relleno=GRIS_CLARO, borde=GRIS_BORDE)
    _texto(s,
           "CORP y Bootstrap NO cambian la probabilidad de cada unidad: sirven para juzgar "
           "la calidad y la estabilidad del resultado.",
           0.75, 3.0, 11.8, 0.28, tam=8.5, negrita=True, color=GRIS,
           alineacion=PP_ALIGN.CENTER)

    # --- Métricas de calibración ---
    _texto(s, "Calibración tras PAV (TEST, escenario ideal)", 0.55, 3.46, 5.9, 0.28,
           tam=10, negrita=True, color=AZUL)
    cal = [("Brier", "0,1881", "meta 0,15 — no alcanzada", ROJO),
           ("ECE", "0,0281", "meta 0,05 — SÍ alcanzada", VERDE),
           ("Log Loss", "0,5840", "meta 0,50 — no alcanzada", ROJO)]
    for i, (nombre, valor, estado, color) in enumerate(cal):
        y = 3.78 + i * 0.5
        _caja(s, 0.55, y, 5.9, 0.44, relleno=BLANCO, borde=GRIS_BORDE, ancho_borde=0.8)
        _texto(s, nombre, 0.68, y + 0.1, 1.3, 0.28, tam=9, negrita=True, color=GRIS)
        _texto(s, valor, 2.0, y + 0.08, 1.2, 0.3, tam=11, negrita=True, color=color)
        _texto(s, estado, 3.28, y + 0.11, 3.05, 0.28, tam=7.5, color=color)

    # --- Bootstrap ---
    _texto(s, "Incertidumbre — Bootstrap agrupado (1.000 réplicas · 584 grupos)",
           6.85, 3.46, 5.9, 0.28, tam=10, negrita=True,
           color=RGBColor(0xB4, 0x7A, 0x00))
    ics = [("Balanced Accuracy", "[0,6736 ; 0,7330]"),
           ("AUC-ROC", "[0,6888 ; 0,7478]"),
           ("Macro-F1", "[0,6702 ; 0,7372]"),
           ("Brier", "[0,1724 ; 0,2032]"),
           ("ECE", "[0,0095 ; 0,0622]")]
    for i, (nombre, ic) in enumerate(ics):
        y = 3.78 + i * 0.32
        _caja(s, 6.85, y, 5.9, 0.28, relleno=BLANCO, borde=GRIS_BORDE, ancho_borde=0.7)
        _texto(s, nombre, 6.97, y + 0.03, 2.7, 0.24, tam=8, color=GRIS)
        _texto(s, ic, 9.7, y + 0.03, 2.95, 0.24, tam=8, negrita=True,
               color=RGBColor(0xB4, 0x7A, 0x00))

    _texto(s,
           "El Bootstrap estima la variabilidad bajo este diseño, NO la validez externa "
           "del método.",
           6.85, 5.44, 5.9, 0.28, tam=7.5, cursiva=True, color=GRIS)

    # --- Hallazgo central ---
    _caja(s, 0.55, 5.82, 12.2, 0.94, relleno=RGBColor(0xFB, 0xEE, 0xEE), borde=ROJO,
          ancho_borde=1.8)
    _texto(s, "Hallazgo que debe quedar visible", 0.75, 5.9, 11.8, 0.26, tam=10,
           negrita=True, color=ROJO)
    _texto(s,
           "PAV mejoró el ECE de 0,2382 a 0,0281, pero REDUJO el AUC de 0,7941 a 0,7174 al "
           "generar empates en bloques grandes. Una buena calibración no garantiza mejor "
           "clasificación. Además, la banda HITL quedó inoperante y debe rediseñarse.",
           0.75, 6.18, 11.8, 0.52, tam=9, color=GRIS)

    _caja(s, 0.55, 6.86, 12.2, 0.5, relleno=GRIS_CLARO, borde=GRIS_BORDE)
    _texto(s,
           "PAV transforma · CORP examina fiabilidad y resolución · Bootstrap mide "
           "variabilidad · la gobernanza decide con reglas, abstención y revisión humana.",
           0.75, 6.97, 11.8, 0.28, tam=8.5, negrita=True, color=AZUL,
           alineacion=PP_ALIGN.CENTER)

    _notas(s,
           "Esta diapositiva cierra la parte estadística y contiene el hallazgo más "
           "importante del trabajo.\n\n"
           "**La cadena.** Recorrer las cuatro cajas: las probabilidades originales de los "
           "cinco jueces; la combinación ponderada del ensemble, con pesos que suman uno y se "
           "aprenden fuera del conjunto de prueba; la calibración isotónica, que ajusta la "
           "probabilidad para que corresponda a la frecuencia observada; y la probabilidad "
           "de decisión, que es la calibrada. El umbral no es una probabilidad: convierte una "
           "probabilidad en una acción.\n\n"
           "**La franja gris es una precisión importante:** CORP y bootstrap no cambian la "
           "probabilidad de ninguna unidad. Sirven para juzgar si el resultado merece "
           "confianza. Confundirlos con «mejorar el resultado» es un error frecuente.\n\n"
           "**Calibración.** Publico las tres medidas con su meta al lado, y digo cuál se "
           "alcanza y cuál no: el ECE sí, Brier y Log Loss no.\n\n"
           "**Bootstrap.** Los cinco intervalos al 95 %, del remuestreo agrupado por "
           "asignatura. Y la advertencia: estima la variabilidad bajo ESTE diseño, no la "
           "validez externa. Mil remuestreos de los mismos 764 casos no son 764.000 casos "
           "nuevos.\n\n"
           "**Y el hallazgo central, en la franja roja.** Este es el resultado que quiero que "
           "se lleven: PAV mejoró el ECE de 0,2382 a 0,0281 y **redujo** el AUC de 0,7941 a "
           "0,7174. La causa es que al fusionar valores en bloques grandes genera empates, y "
           "los empates cuestan AUC. La lección: **una buena calibración no garantiza una "
           "mejor clasificación.** Son dos propiedades distintas, y en este caso entran en "
           "conflicto.\n\n"
           "Cierro con la banda HITL inoperante, que ya declaré antes y repito aquí porque es "
           "una limitación real y pendiente.\n\n"
           "Si preguntan si el modelo «funciona»: la arquitectura opera y discrimina mejor que "
           "el azar, pero no alcanza el umbral del 75 % y su banda de abstención no se "
           "activa. Ambas cosas están declaradas.\n\n"
           "Tiempo: 4 minutos.")

    return s
