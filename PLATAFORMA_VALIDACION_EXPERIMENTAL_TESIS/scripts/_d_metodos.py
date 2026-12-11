"""Bloque de métodos: conceptos explicados ANTES de usarlos.

Problema que resuelve: la presentacion usaba PAV, CORP, ECE, Brier, Bootstrap, LOO y
AUC-ROC sin haber explicado antes que son. En una sustentacion eso obliga al oyente a
aceptar terminos que no puede situar.

Este modulo anade el bloque "METODOS Y EVALUACION", colocado justo antes de la
diapositiva de resultados, de modo que cuando el expositor llegue al paso 7 ya haya
explicado PAV, y lo mismo con CORP, Bootstrap y LOO.

Rejilla disjunta y verificada: ninguna caja de texto comparte region con otra.
"""

from __future__ import annotations

# Geometria comun
MARGEN = 0.55
ANCHO_UTIL = 12.20
PIE_Y = 7.18


def _cabecera(prs, DIAPO, TXT, PIE, titulo, subtitulo):
    s = DIAPO(prs, titulo, subtitulo)
    PIE(s, "MÉTODOS Y EVALUACIÓN · Arquitectura de discernimiento artificial")
    return s


def ficha(CAJA, TXT, s, x, y, w, h, titulo, cuerpo, color, AZUL, GRIS,
          GRIS_BORDE, BLANCO, tam_tit=9.5, tam_cue=8):
    CAJA(s, x, y, w, h, relleno=BLANCO, borde=color, ancho_borde=1.5)
    TXT(s, titulo, x + 0.13, y + 0.09, w - 0.26, 0.26, tam=tam_tit, negrita=True,
        color=color)
    TXT(s, cuerpo, x + 0.13, y + 0.38, w - 0.26, h - 0.48, tam=tam_cue, color=GRIS)


# =====================================================================
# 1 · Qué aporta cada familia de métodos
# =====================================================================
def d_familias(prs, D, C, T, N, P, I, Pt, AL, SH, AZUL, ACL, GRIS, GCL, GB, ROJO, VERDE, BLANCO, RGB):
    s = _cabecera(prs, D, T, P,
                  "¿Qué aporta cada familia de métodos?",
                  "Los métodos responden preguntas distintas; no se sustituyen entre sí")

    familias = [
        ("1 · Preparación y estructura",
         "Consolidación de registros, claves, agrupación y trazabilidad.\n\n"
         "Pregunta: ¿qué estamos evaluando y cuál es la unidad?", AZUL),
        ("2 · Juicio y combinación",
         "Jueces especializados, reglas y ensemble.\n\n"
         "Pregunta: ¿qué señal produce cada componente y cómo se combinan?", AZUL),
        ("3 · Validación y calibración",
         "Separación de datos, PAV y validación cruzada.\n\n"
         "Pregunta: ¿la probabilidad se sostiene fuera de la muestra?", VERDE),
        ("4 · Evaluación e incertidumbre",
         "AUC, ECE, Brier, CORP y Bootstrap.\n\n"
         "Pregunta: ¿cómo se comporta la señal y cuánta incertidumbre tiene?", RGB(0xB4, 0x7A, 0x00)),
    ]
    ancho = 2.90
    for i, (titulo, cuerpo, color) in enumerate(familias):
        x = MARGEN + i * 3.10
        ficha(C, T, s, x, 1.6, ancho, 1.72, titulo, cuerpo, color,
               AZUL, GRIS, GB, BLANCO)

    # Cadena de preguntas
    preguntas = [
        ("UNIDAD", "qué se observa", AZUL),
        ("JUICIOS", "qué opinan", AZUL),
        ("PROBABILIDAD", "qué estima", ACL),
        ("CALIBRACIÓN", "qué tan fiable", VERDE),
        ("INCERTIDUMBRE", "qué tan variable", RGB(0xB4, 0x7A, 0x00)),
        ("GOBERNANZA", "qué acción", RGB(0x70, 0x30, 0xA0)),
    ]
    for i, (titulo, sub, color) in enumerate(preguntas):
        x = MARGEN + i * 2.06
        C(s, x, 3.56, 1.92, 0.86, relleno=BLANCO, borde=color, ancho_borde=1.5)
        T(s, titulo, x + 0.08, 3.66, 1.76, 0.28, tam=8, negrita=True, color=color,
          alineacion=AL.CENTER)
        T(s, sub, x + 0.08, 3.98, 1.76, 0.3, tam=8, color=GRIS, alineacion=AL.CENTER)
        if i < 5:
            f = s.shapes.add_shape(SH.RIGHT_ARROW, I(x + 1.94), I(3.88),
                                   I(0.1), I(0.22))
            f.fill.solid()
            f.fill.fore_color.rgb = GB
            f.line.fill.background()
            f.shadow.inherit = False

    # Advertencias
    C(s, 0.55, 4.68, 6.0, 1.5, relleno=RGB(0xFB, 0xEE, 0xEE), borde=ROJO,
          ancho_borde=1.6)
    T(s, "No confundir", 0.72, 4.78, 5.66, 0.28, tam=10, negrita=True, color=ROJO)
    T(s, "Discriminación  ≠  calibración  ≠  incertidumbre  ≠  autoridad para decidir.",
      0.72, 5.1, 5.66, 0.94, tam=9, color=GRIS)

    C(s, 6.75, 4.68, 6.0, 1.5, relleno=GCL, borde=GB, ancho_borde=1.2)
    T(s, "Lógica de la secuencia", 6.92, 4.78, 5.66, 0.28, tam=10, negrita=True,
      color=AZUL)
    T(s, "Primero se estructura y se juzga; después se calibra y se evalúa; al final se "
         "estima incertidumbre y se decide.",
      6.92, 5.1, 5.66, 0.94, tam=9, color=GRIS)

    C(s, 0.55, 6.34, 12.2, 0.62, relleno=GCL, borde=GB, ancho_borde=1.2)
    T(s, "Por qué importa el orden:  cada método se explica ANTES de usarlo. Cuando se "
         "llegue al paso 7 ya se sabrá qué es PAV; al paso 8, qué es CORP; al 9, qué es "
         "Bootstrap.",
      0.75, 6.46, 11.8, 0.42, tam=9, negrita=True, color=AZUL, alineacion=AL.CENTER)

    N(s,
      "Esta diapositiva ordena el vocabulario ANTES de entrar en los resultados. Es "
      "deliberado: ningún método se usa sin haberlo explicado primero.\n\n"
      "Las cuatro familias responden preguntas distintas y no se sustituyen:\n\n"
      "**Preparación y estructura** responde qué estamos evaluando y cuál es la unidad.\n\n"
      "**Juicio y combinación** responde qué señal produce cada componente y cómo se "
      "combinan.\n\n"
      "**Validación y calibración** responde si la probabilidad se sostiene fuera de la "
      "muestra.\n\n"
      "**Evaluación e incertidumbre** responde cómo se comporta la señal y cuánta "
      "incertidumbre tiene.\n\n"
      "La cadena de seis cajas de abajo es el recorrido de preguntas: qué se observa, qué "
      "opinan los agentes, qué estima la probabilidad, qué tan fiable es, qué tan variable, "
      "y qué acción se recomienda.\n\n"
      "Y la advertencia que quiero dejar fija: **discriminación, calibración, incertidumbre "
      "y autoridad para decidir son cuatro cosas distintas.** Confundirlas es el error más "
      "frecuente al presentar un sistema como este.\n\n"
      "A partir de aquí explico cada método en su propia diapositiva, antes de mostrar los "
      "resultados que dependen de él.\n\n"
      "Tiempo: 2 minutos.")

    return s


# =====================================================================
# 2 · Breve historia
# =====================================================================
def d_historia(prs, D, C, T, N, P, I, Pt, AL, SH, AZUL, ACL, GRIS, GCL, GB, ROJO, VERDE, BLANCO, RGB):
    s = _cabecera(prs, D, T, P,
                  "Breve historia de los métodos utilizados",
                  "No surgieron juntos: proceden de problemas estadísticos distintos que "
                  "hoy se articulan")

    hitos = [
        ("1950 · Brier Score", "Glenn W. Brier",
         "Verificar pronósticos probabilísticos meteorológicos.", AZUL),
        ("1955 · PAV", "Ayer y colegas",
         "Estimación monótona bajo restricciones de orden.", VERDE),
        ("1973 · Brier + Murphy", "Allan H. Murphy",
         "Separar fiabilidad, resolución e incertidumbre.", AZUL),
        ("1974 · Validación cruzada", "M. Stone",
         "Elección y evaluación de predicciones fuera de muestra.", RGB(0x70, 0x30, 0xA0)),
        ("1979 · Bootstrap", "Bradley Efron",
         "Remuestreo para aproximar distribuciones de muestreo.", RGB(0xB4, 0x7A, 0x00)),
        ("1982 · AUC-ROC", "Hanley y McNeil",
         "Interpretación probabilística del área bajo la curva.", ACL),
        ("2017 · ECE en redes", "Guo y colegas",
         "Calibración de redes neuronales modernas.", RGB(0x70, 0x30, 0xA0)),
        ("2021 · CORP", "Dimitriadis, Gneiting y Jordan",
         "Diagramas estables de fiabilidad y descomposición.", VERDE),
    ]
    ancho = 2.90
    for i, (titulo, autor, aporte, color) in enumerate(hitos):
        col = i % 4
        fil = i // 4
        x = MARGEN + col * 3.10
        y = 1.6 + fil * 1.72
        C(s, x, y, ancho, 1.56, relleno=BLANCO, borde=color, ancho_borde=1.5)
        T(s, titulo, x + 0.13, y + 0.1, ancho - 0.26, 0.28, tam=9, negrita=True,
          color=color)
        T(s, autor, x + 0.13, y + 0.42, ancho - 0.26, 0.26, tam=8, negrita=True,
          color=GRIS)
        T(s, aporte, x + 0.13, y + 0.72, ancho - 0.26, 0.76, tam=8, color=GRIS)

    C(s, 0.55, 5.1, 12.2, 0.86, relleno=GCL, borde=GB, ancho_borde=1.2)
    T(s, "Lectura de la línea de tiempo", 0.72, 5.2, 11.86, 0.28, tam=10,
      negrita=True, color=AZUL)
    T(s, "Setenta años separan el Brier Score de CORP. La metodología no es un paquete "
         "único: combina verificación de pronósticos (meteorología), estadística no "
         "paramétrica, validación predictiva, diagnóstico de clasificadores y aprendizaje "
         "automático. Cada pieza entró para resolver un problema concreto.",
      0.72, 5.52, 11.86, 0.4, tam=8.5, color=GRIS)

    C(s, 0.55, 6.12, 12.2, 0.4, relleno=RGB(0xFB, 0xEE, 0xEE), borde=ROJO,
          ancho_borde=1.4)
    T(s, "Las fechas señalan trabajos fundacionales o influyentes, no inventores exclusivos "
         "de todos los desarrollos posteriores.",
      0.75, 6.21, 11.8, 0.26, tam=8.5, negrita=True, color=ROJO, alineacion=AL.CENTER)

    N(s,
      "Esta diapositiva responde a una pregunta que suele venir: «¿de dónde salen estos "
      "métodos?». Y la respuesta es que **no surgieron juntos**: proceden de problemas "
      "estadísticos distintos y de décadas distintas.\n\n"
      "Recorrer la línea de tiempo sin leerla toda. Lo relevante:\n\n"
      "**Brier, 1950**, nació en meteorología, para verificar pronósticos probabilísticos "
      "del tiempo. No en inteligencia artificial.\n\n"
      "**Ayer y colegas, 1955**, publicaron el procedimiento de estimación bajo "
      "restricciones de orden que hoy conocemos como PAV.\n\n"
      "**Murphy, 1973**, descompuso el Brier Score en fiabilidad, resolución e "
      "incertidumbre. Esa descomposición es la que uso para interpretar la calibración.\n\n"
      "**Stone, 1974**, formalizó la validación cruzada para elegir y evaluar predicciones "
      "fuera de muestra.\n\n"
      "**Efron, 1979**, introdujo el Bootstrap.\n\n"
      "**Hanley y McNeil, 1982**, explicaron el significado probabilístico del área bajo la "
      "curva ROC.\n\n"
      "**Guo y colegas, 2017**, estudiaron la calibración de redes neuronales modernas.\n\n"
      "**Dimitriadis, Gneiting y Jordan, 2021**, publicaron CORP: diagramas de fiabilidad "
      "estables.\n\n"
      "Setenta años separan el primero del último. Si preguntan por qué uso métodos de "
      "tantas épocas: porque cada uno resuelve un problema que los otros no resuelven.\n\n"
      "La franja roja es una precisión honesta: las fechas señalan trabajos fundacionales, "
      "no inventores exclusivos.\n\n"
      "Tiempo: 2 minutos.")

    return s


# =====================================================================
# 3 · Métodos en dos columnas (concepto + historia)
# =====================================================================
def _dos_columnas(prs, D, C, T, N, P, I, AL, AZUL, ACL, GRIS, GCL, GB,
                  ROJO, VERDE, BLANCO, RGB, titulo, subtitulo, izq, der, practica,
                  notas, color_izq=None):
    s = _cabecera(prs, D, T, P, titulo, subtitulo)
    c_izq = color_izq or AZUL

    C(s, 0.55, 1.6, 6.0, 0.34, relleno=c_izq, borde=c_izq)
    T(s, izq["titulo"], 0.7, 1.645, 5.7, 0.26, tam=10, negrita=True, color=BLANCO)
    C(s, 0.55, 1.94, 6.0, 2.5, relleno=BLANCO, borde=c_izq, ancho_borde=1.5)
    T(s, izq["cuerpo"], 0.72, 2.06, 5.66, 2.26, tam=9, color=GRIS)

    C(s, 6.75, 1.6, 6.0, 0.34, relleno=RGB(0x70, 0x30, 0xA0),
          borde=RGB(0x70, 0x30, 0xA0))
    T(s, der["titulo"], 6.9, 1.645, 5.7, 0.26, tam=10, negrita=True, color=BLANCO)
    C(s, 6.75, 1.94, 6.0, 2.5, relleno=BLANCO, borde=RGB(0x70, 0x30, 0xA0),
          ancho_borde=1.5)
    T(s, der["cuerpo"], 6.92, 2.06, 5.66, 2.26, tam=9, color=GRIS)

    if practica:
        C(s, 0.55, 4.58, 12.2, 1.5, relleno=GCL, borde=GB, ancho_borde=1.2)
        T(s, practica["titulo"], 0.72, 4.68, 11.86, 0.28, tam=10, negrita=True,
          color=AZUL)
        T(s, practica["cuerpo"], 0.72, 5.0, 11.86, 1.0, tam=8.5, color=GRIS)

    if isinstance(notas, str):
        N(s, notas)

    return s


def d_auc(prs, D, C, T, N, P, I, Pt, AL, SH, AZUL, ACL, GRIS, GCL, GB, ROJO, VERDE, BLANCO, RGB):
    return _dos_columnas(
        prs, D, C, T, N, P, I, AL, AZUL, ACL, GRIS, GCL, GB, ROJO, VERDE, BLANCO, RGB,
        "AUC-ROC: ¿qué tan bien ordena los casos?",
        "Área bajo la curva de característica operativa del receptor · mide "
        "discriminación, no calibración",
        {"titulo": "Qué es",
         "cuerpo": "ROC = Receiver Operating Characteristic (característica operativa del "
                   "receptor).\n\n"
                   "AUC = área bajo esa curva.\n\n"
                   "Se interpreta como la probabilidad de que un caso positivo elegido al "
                   "azar reciba una puntuación mayor que un caso negativo elegido al azar.\n\n"
                   "0,50 equivale al azar; 1,00 sería ordenamiento perfecto."},
        {"titulo": "Historia · década de 1940",
         "cuerpo": "Nació en la detección de señales por radar durante la Segunda Guerra "
                   "Mundial: había que distinguir señales reales de ruido y de falsas "
                   "alarmas.\n\n"
                   "La teoría de detección de señales de la posguerra formalizó el marco.\n\n"
                   "Hanley y McNeil (1982) le dieron su interpretación probabilística en "
                   "diagnóstico."},
        {"titulo": "Qué NO mide, y es lo importante aquí",
         "cuerpo": "El AUC NO dice si una probabilidad del 80 % ocurre en el 80 % de los "
                   "casos.\n\n"
                   "En este trabajo el AUC de la señal cruda es 0,7941 y el de la calibrada "
                   "0,7174: el AUC SÍ cambió al calibrar, porque PAV es escalonado y crea "
                   "empates. Discriminación y calibración son propiedades distintas."},
        "Explicar primero la interpretación probabilística, que es la más intuitiva: si tomo "
        "un positivo y un negativo al azar, ¿con qué frecuencia el modelo le da más "
        "puntuación al positivo? Eso es el AUC.\n\n"
        "Aclarar que 0,50 es el azar, no cero. Y que un AUC de 0,70 ya es informativo en "
        "muchos dominios.\n\n"
        "La franja de abajo contiene la precisión que más me interesa defender: el AUC no "
        "mide calibración. Y en nuestro caso concreto el AUC cambió al calibrar, que es "
        "justamente lo que refuta la idea de que una transformación monótona nunca lo "
        "altera.\n\n"
        "Tiempo: 3 minutos.")


def d_ece(prs, D, C, T, N, P, I, Pt, AL, SH, AZUL, ACL, GRIS, GCL, GB, ROJO, VERDE, BLANCO, RGB):
    return _dos_columnas(
        prs, D, C, T, N, P, I, AL, AZUL, ACL, GRIS, GCL, GB, ROJO, VERDE, BLANCO, RGB,
        "ECE: ¿la confianza anunciada coincide con lo observado?",
        "Expected Calibration Error · error de calibración esperado",
        {"titulo": "Qué es y cómo se calcula",
         "cuerpo": "ECE = Expected Calibration Error.\n\n"
                   "Agrupa las predicciones en intervalos (bins), y en cada uno compara la "
                   "confianza media anunciada con la frecuencia realmente observada.\n\n"
                   "El ECE es el promedio de esas diferencias, ponderado por el número de "
                   "casos de cada bin.\n\n"
                   "Fórmula: ECE = Σ (n_b / n) · | frec_b − conf_b |"},
        {"titulo": "Historia y límites",
         "cuerpo": "Los diagramas de fiabilidad y la calibración probabilística tienen "
                   "raíces en la verificación de pronósticos meteorológicos.\n\n"
                   "Naeini, Cooper y Hauskrecht (2015) popularizaron el ECE en aprendizaje "
                   "automático; Guo y colegas (2017) lo aplicaron a redes neuronales "
                   "modernas.\n\n"
                   "Límite: el ECE depende del número de bins. Con pocos bins gruesos puede "
                   "ocultar desajustes."},
        {"titulo": "Cómo lo uso, y su límite en este trabajo",
         "cuerpo": "El ECE pasó de 0,2382 a 0,0281 tras PAV: es la única meta de "
                   "calibración que se alcanza.\n\n"
                   "Pero publico una advertencia: la constante trivial tiene mejor ECE "
                   "(0,0126) que el modelo. El ECE aislado no basta como criterio.\n\n"
                   "Por eso cada medida se publica junto a su línea base constante y junto a "
                   "Brier y Log Loss."},
        "Explicar la idea con la pregunta directa: si el sistema dice 80 por ciento, ¿ocurre "
        "el 80 por ciento de las veces?\n\n"
        "Describir el cálculo por bins: se agrupan las predicciones por tramos de confianza "
        "y en cada tramo se compara lo anunciado con lo observado.\n\n"
        "Mencionar el límite de granularidad: el ECE depende del número de bins. Por eso en "
        "el anexo técnico se publica el detalle por bin y se marca cuáles son frágiles.\n\n"
        "Y el punto de honestidad de la franja inferior: la constante trivial tiene mejor "
        "ECE que el modelo. Eso demuestra que el ECE aislado no es criterio suficiente, y "
        "justifica publicar las tres medidas juntas.\n\n"
        "Tiempo: 3 minutos.")


def d_brier(prs, D, C, T, N, P, I, Pt, AL, SH, AZUL, ACL, GRIS, GCL, GB, ROJO, VERDE, BLANCO, RGB):
    return _dos_columnas(
        prs, D, C, T, N, P, I, AL, AZUL, ACL, GRIS, GCL, GB, ROJO, VERDE, BLANCO, RGB,
        "Brier Score y su descomposición",
        "Una puntuación global de calidad probabilística; Murphy ayuda a interpretarla",
        {"titulo": "Brier Score · Glenn W. Brier, 1950",
         "cuerpo": "BS = (1/n) · Σᵢ (pᵢ − yᵢ)²\n\n"
                   "pᵢ es la probabilidad pronosticada; yᵢ el resultado observado (0 o 1).\n\n"
                   "Es el error cuadrático medio de las probabilidades. Menor es mejor: 0 "
                   "sería predicción perfecta.\n\n"
                   "Penaliza con más fuerza las predicciones seguras y equivocadas."},
        {"titulo": "Descomposición · Allan H. Murphy, 1973",
         "cuerpo": "BS = MCB − DSC + UNC\n\n"
                   "MCB (reliability): descalibración. Cuánto se aparta lo anunciado de lo "
                   "observado. Se desea BAJA.\n\n"
                   "DSC (resolution): resolución. Cuánto se apartan las frecuencias "
                   "observadas de la prevalencia global. Se desea ALTA.\n\n"
                   "UNC: incertidumbre inherente a la prevalencia. No depende del modelo."},
        {"titulo": "Por qué publico los tres componentes y no solo el Brier",
         "cuerpo": "Un Brier bajo puede lograrse por buena calibración o por mala "
                   "resolución: son vías opuestas que producen el mismo número.\n\n"
                   "En esta ejecución el Brier calibrado es 0,1881, por encima de la meta de "
                   "0,15.\n\n"
                   "Publicar MCB, DSC y UNC evita presentar como logro un Brier bajo que en "
                   "realidad venga de un modelo poco resuelto."},
        "El Brier es probablemente el concepto más fácil de captar: es el error cuadrático "
        "medio de las probabilidades. Se resta la probabilidad del resultado y se eleva al "
        "cuadrado.\n\n"
        "La parte que conviene explicar despacio es la descomposición de Murphy, porque es "
        "la que da sentido al número. **MCB** es la descalibración: si anuncio 80 y ocurre "
        "50, ahí está el desajuste. **DSC** es la resolución: cuánto logra el modelo separar "
        "las frecuencias observadas de la prevalencia global. **UNC** es la incertidumbre "
        "propia de los datos y no depende del modelo.\n\n"
        "El punto clave de la franja: un Brier bajo puede venir de buena calibración o de "
        "mala resolución. Son caminos opuestos al mismo número. Por eso publico los tres "
        "componentes.\n\n"
        "Si preguntan por la meta: la meta de Brier era 0,15 y el resultado es 0,1881. No se "
        "alcanza, y lo digo.\n\n"
        "Tiempo: 3 minutos.")


def d_pav(prs, D, C, T, N, P, I, Pt, AL, SH, AZUL, ACL, GRIS, GCL, GB, ROJO, VERDE, BLANCO, RGB):
    s = _cabecera(prs, D, T, P,
                  "PAV: cómo funciona la regresión isotónica",
                  "Pool-Adjacent-Violators · técnica no paramétrica que impone una relación "
                  "monótona")

    pasos = [
        ("1 · Ordenar", "Ordenar las predicciones de menor a mayor y formar bloques "
                        "iniciales con sus observaciones.", AZUL),
        ("2 · Detectar violaciones", "Si un bloque con predicción mayor tiene frecuencia "
                                     "observada menor que el anterior, se viola la "
                                     "monotonía.", ROJO),
        ("3 · Fusionar", "Unir bloques adyacentes y calcular el promedio PONDERADO por el "
                         "número de observaciones, hasta recuperar la monotonía.", VERDE),
    ]
    for i, (titulo, cuerpo, color) in enumerate(pasos):
        x = 0.55 + i * 4.12
        ficha(C, T, s, x, 1.6, 3.92, 1.62, titulo, cuerpo, color,
               AZUL, GRIS, GB, BLANCO, tam_tit=10, tam_cue=8.5)

    # Ejemplo didáctico
    T(s, "Ejemplo de fusión", 0.55, 3.38, 8.0, 0.28, tam=10, negrita=True, color=AZUL)
    ejemplo = [
        ("Bloque A", "frecuencia = 0,70", AZUL),
        ("Bloque B", "frecuencia = 0,40", ROJO),
        ("A + B fusionados", "frecuencia = 0,55", VERDE),
    ]
    for i, (nombre, valor, color) in enumerate(ejemplo):
        x = 0.55 + i * 2.62
        C(s, x, 3.7, 2.44, 0.9, relleno=BLANCO, borde=color, ancho_borde=1.5)
        T(s, nombre, x + 0.1, 3.79, 2.24, 0.26, tam=9, negrita=True, color=color,
          alineacion=AL.CENTER)
        T(s, valor, x + 0.1, 4.1, 2.24, 0.32, tam=9.5, color=GRIS, alineacion=AL.CENTER)
    T(s, "Como B tiene frecuencia menor que A, se viola la monotonía y se fusionan: "
         "(0,70·nA + 0,40·nB) / (nA + nB).",
      0.55, 4.68, 8.3, 0.44, tam=8, cursiva=True, color=GRIS)

    C(s, 8.9, 3.38, 3.85, 1.74, relleno=RGB(0xFB, 0xEE, 0xEE), borde=ROJO,
          ancho_borde=1.5)
    T(s, "Historia y precaución", 9.05, 3.47, 3.55, 0.26, tam=9, negrita=True, color=ROJO)
    T(s, "Ayer y colegas (1955).\n\n"
         "PAV genera una función ESCALONADA y puede fusionar rangos amplios, creando "
         "empates entre valores que antes eran distintos.",
      9.05, 3.76, 3.55, 1.3, tam=8, color=GRIS)

    C(s, 0.55, 5.28, 12.2, 1.3, relleno=GCL, borde=GB, ancho_borde=1.2)
    T(s, "En esta ejecución, y por qué importa", 0.72, 5.38, 11.86, 0.28, tam=10,
      negrita=True, color=AZUL)
    T(s, "PAV se ajustó SOLO con TRAIN y produjo 19 bloques. El ECE bajó de 0,2382 a "
         "0,0281.\n\n"
         "Pero un bloque de 1.685 casos colapsó 200 valores distintos en una constante y "
         "arrastró 555 de 764 unidades de prueba: eso convirtió 43.742 pares concordantes en "
         "empates y redujo el AUC de 0,7941 a 0,7174.",
      0.72, 5.7, 11.86, 0.82, tam=8.5, color=GRIS)

    N(s,
      "PAV es la pieza de calibración, y conviene explicarla despacio porque tiene una "
      "consecuencia contraintuitiva.\n\n"
      "**Los tres pasos.** Primero se ordenan las predicciones y se forman bloques. "
      "Segundo, se detectan las violaciones de monotonía: si un bloque con predicción más "
      "alta tiene frecuencia observada más baja que el anterior, hay una inversión. "
      "Tercero, se fusionan los bloques adyacentes con promedio PONDERADO por número de "
      "observaciones, hasta recuperar la monotonía.\n\n"
      "El ejemplo de abajo es el más simple posible: el bloque A tiene frecuencia 0,70 y el "
      "B tiene 0,40, así que B viola la monotonía y se fusionan. El promedio es ponderado, "
      "no simple: ponderar por tamaño de bloque es lo que hace correcto al algoritmo.\n\n"
      "**La historia** es de 1955, Ayer y colegas, en estadística no paramétrica.\n\n"
      "**Y la precaución es la parte más importante.** PAV genera una función escalonada. "
      "Al fusionar, valores que antes eran distintos pasan a compartir la misma "
      "probabilidad: se crean empates. En nuestra ejecución, un bloque de 1.685 casos "
      "colapsó 200 valores distintos en una constante y arrastró 555 de las 764 unidades de "
      "prueba. Eso convirtió 43.742 pares concordantes en empates y **redujo el AUC de "
      "0,7941 a 0,7174**.\n\n"
      "Es decir: PAV mejoró mucho la calibración y empeoró la discriminación. Ese es el "
      "hallazgo, y esta diapositiva explica el mecanismo.\n\n"
      "Tiempo: 4 minutos.")

    return s


def d_corp(prs, D, C, T, N, P, I, Pt, AL, SH, AZUL, ACL, GRIS, GCL, GB, ROJO, VERDE, BLANCO, RGB):
    s = _cabecera(prs, D, T, P,
                  "CORP: diagramas de fiabilidad estables",
                  "Método moderno para construir diagramas consistentes, con agrupación "
                  "óptima y reproducible")

    C(s, 0.55, 1.6, 6.0, 0.34, relleno=VERDE, borde=VERDE)
    T(s, "¿Qué es CORP?", 0.7, 1.645, 5.7, 0.26, tam=10, negrita=True, color=BLANCO)
    C(s, 0.55, 1.94, 6.0, 1.5, relleno=BLANCO, borde=VERDE, ancho_borde=1.5)
    T(s, "Un enfoque de diagramas de fiabilidad para clasificadores probabilísticos.\n\n"
         "Agrupa de forma óptima sin elegir el número de bins a mano: los intervalos se "
         "derivan del ajuste isotónico en lugar de fijarse arbitrariamente.",
      0.72, 2.06, 5.66, 1.26, tam=9, color=GRIS)

    C(s, 6.75, 1.6, 6.0, 0.34, relleno=RGB(0x70, 0x30, 0xA0),
          borde=RGB(0x70, 0x30, 0xA0))
    T(s, "Historia · 2021", 6.9, 1.645, 5.7, 0.26, tam=10, negrita=True, color=BLANCO)
    C(s, 6.75, 1.94, 6.0, 1.5, relleno=BLANCO, borde=RGB(0x70, 0x30, 0xA0),
          ancho_borde=1.5)
    T(s, "Timo Dimitriadis, Tilmann Gneiting y Alexander I. Jordan publicaron «Stable "
         "Reliability Diagrams for Probabilistic Classifiers» (PNAS, 2021).\n\n"
         "El problema que resolvían: los diagramas de fiabilidad clásicos cambian según "
         "cómo se elijan los bins.",
      6.92, 2.06, 5.66, 1.26, tam=9, color=GRIS)

    propiedades = [
        ("Estable", "Reduce decisiones arbitrarias de agrupación."),
        ("Óptimo", "Los bins se derivan del ajuste isotónico."),
        ("Reproducible", "Reglas automáticas y trazables."),
        ("Inferencial", "Admite incertidumbre por remuestreo o teoría asintótica."),
    ]
    for i, (titulo, cuerpo) in enumerate(propiedades):
        x = 0.55 + i * 3.10
        ficha(C, T, s, x, 3.62, 2.90, 1.06, titulo, cuerpo, AZUL,
               AZUL, GRIS, GB, BLANCO, tam_tit=9.5, tam_cue=8)

    C(s, 0.55, 4.84, 12.2, 1.0, relleno=GCL, borde=GB, ancho_borde=1.2)
    T(s, "Relación con PAV", 0.72, 4.92, 11.86, 0.26, tam=10, negrita=True, color=AZUL)
    T(s, "CORP utiliza PAV para estimar las probabilidades condicionales y construir los "
         "segmentos del diagrama. No es una alternativa a PAV: lo emplea como insumo. "
         "Por eso en este trabajo PAV calibra y CORP evalúa la fiabilidad del resultado.",
      0.72, 5.22, 11.86, 0.6, tam=8.5, color=GRIS)

    C(s, 0.55, 5.98, 12.2, 0.96, relleno=RGB(0xFB, 0xEE, 0xEE), borde=ROJO,
          ancho_borde=1.5)
    T(s, "Qué NO demuestra CORP", 0.72, 6.06, 11.86, 0.26, tam=9.5, negrita=True,
      color=ROJO)
    T(s, "Una buena curva CORP no demuestra que el sistema comprenda el contenido "
         "institucional. Demuestra correspondencia entre probabilidad y frecuencia contra "
         "esta referencia concreta, en este mundo sintético.",
      0.72, 6.36, 11.86, 0.5, tam=8.5, color=GRIS)

    N(s,
      "CORP es el método más reciente de todos los que uso, de 2021, y responde a un "
      "problema muy concreto.\n\n"
      "**El problema:** los diagramas de fiabilidad clásicos dependen de cómo se elijan los "
      "bins. Si elijo diez bins obtengo una curva; si elijo cinco, obtengo otra; y con "
      "suficiente imaginación puedo hacer que el modelo parezca mejor o peor calibrado. Eso "
      "es una decisión arbitraria.\n\n"
      "**La solución de CORP:** derivar los intervalos del propio ajuste isotónico en lugar "
      "de fijarlos a mano. Así el diagrama es estable, óptimo, reproducible e incluso "
      "admite intervalos de incertidumbre.\n\n"
      "**La relación con PAV es clave y suele confundirse:** CORP no sustituye a PAV, lo "
      "usa. CORP emplea PAV para estimar las probabilidades condicionales y construir los "
      "segmentos. Por eso en este trabajo PAV calibra y CORP evalúa.\n\n"
      "La franja roja es la advertencia que ya hice antes y repito: una buena curva CORP no "
      "demuestra comprensión del contenido institucional. Demuestra correspondencia contra "
      "una referencia concreta.\n\n"
      "Tiempo: 3 minutos.")

    return s


def d_bootstrap(prs, D, C, T, N, P, I, Pt, AL, SH, AZUL, ACL, GRIS, GCL, GB, ROJO, VERDE, BLANCO, RGB):
    s = _cabecera(prs, D, T, P,
                  "Bootstrap: ¿cuánto puede variar una métrica?",
                  "Remuestreo con reemplazo para aproximar la distribución muestral")

    C(s, 0.55, 1.6, 6.0, 0.34, relleno=RGB(0xB4, 0x7A, 0x00),
          borde=RGB(0xB4, 0x7A, 0x00))
    T(s, "Historia · Bradley Efron, 1979", 0.7, 1.645, 5.7, 0.26, tam=10,
      negrita=True, color=BLANCO)
    C(s, 0.55, 1.94, 6.0, 1.5, relleno=BLANCO, borde=RGB(0xB4, 0x7A, 0x00),
          ancho_borde=1.5)
    T(s, "«Bootstrap Methods: Another Look at the Jackknife», Annals of Statistics.\n\n"
         "Propone estimar la variabilidad de un estadístico remuestreando los propios datos "
         "con reemplazo, en lugar de suponer una distribución teórica.",
      0.72, 2.06, 5.66, 1.26, tam=9, color=GRIS)

    C(s, 6.75, 1.6, 6.0, 0.34, relleno=AZUL, borde=AZUL)
    T(s, "Procedimiento", 6.9, 1.645, 5.7, 0.26, tam=10, negrita=True, color=BLANCO)
    C(s, 6.75, 1.94, 6.0, 1.5, relleno=BLANCO, borde=AZUL, ancho_borde=1.5)
    T(s, "1 · Agrupar por la unidad de dependencia.\n"
         "2 · Remuestrear GRUPOS COMPLETOS con reemplazo.\n"
         "3 · Recalcular la métrica en la muestra remuestreada.\n"
         "4 · Repetir B veces (aquí 1.000).\n"
         "5 · Obtener la distribución y sus percentiles.",
      6.92, 2.06, 5.66, 1.26, tam=9, color=GRIS)

    C(s, 0.55, 3.62, 6.0, 1.5, relleno=RGB(0xFB, 0xEE, 0xEE), borde=ROJO,
          ancho_borde=1.6)
    T(s, "Por qué AGRUPADO y no por filas", 0.72, 3.72, 5.66, 0.28, tam=10,
      negrita=True, color=ROJO)
    T(s, "Si dos unidades pertenecen a la misma asignatura, NO son independientes.\n\n"
         "Remuestrearlas por separado rompe la estructura de dependencia y produce "
         "intervalos demasiado estrechos: falsa precisión.",
      0.72, 4.02, 5.66, 1.0, tam=8.5, color=GRIS)

    C(s, 6.75, 3.62, 6.0, 1.5, relleno=GCL, borde=GB, ancho_borde=1.2)
    T(s, "En esta ejecución", 6.92, 3.72, 5.66, 0.28, tam=10, negrita=True, color=AZUL)
    T(s, "1.000 réplicas agrupadas por asignatura sintética: 584 grupos, de los cuales 180 "
         "reúnen más de una unidad.\n\n"
         "Balanced Accuracy: IC95 [0,6736 · 0,7330]. El límite inferior NO supera 0,75.",
      6.92, 4.02, 5.66, 1.0, tam=8.5, color=GRIS)

    C(s, 0.55, 5.26, 12.2, 1.2, relleno=RGB(0xFB, 0xEE, 0xEE), borde=ROJO,
          ancho_borde=1.5)
    T(s, "Lo que el Bootstrap NO es", 0.72, 5.36, 11.86, 0.28, tam=10, negrita=True,
      color=ROJO)
    T(s, "NO es validación externa ni evidencia de generalización. Mide la variabilidad del "
         "estimador bajo remuestreo de ESTA MISMA muestra.\n\n"
         "Mil remuestreos de 764 casos no equivalen a 764.000 casos nuevos. La unidad de "
         "remuestreo debe respetar la dependencia de los datos.",
      0.72, 5.66, 11.86, 0.74, tam=8.5, color=GRIS)

    N(s,
      "El bootstrap responde una pregunta muy simple: si la muestra hubiera sido otra, "
      "¿cuánto habría cambiado la métrica?\n\n"
      "**La idea de Efron, 1979:** en lugar de suponer que los datos siguen una "
      "distribución teórica, usa los propios datos. Remuestrea con reemplazo, una y otra "
      "vez, y observa cómo se distribuye el estadístico.\n\n"
      "**El procedimiento, cinco pasos:** agrupar por la unidad de dependencia, remuestrear "
      "grupos completos, recalcular la métrica, repetir mil veces, y obtener la "
      "distribución y sus percentiles.\n\n"
      "**El punto crítico es el segundo paso y por eso tiene su propia caja en rojo.** Si "
      "dos unidades pertenecen a la misma asignatura, no son independientes. Remuestrearlas "
      "por separado rompe esa estructura y produce intervalos demasiado estrechos, es "
      "decir, falsa precisión. Por eso remuestreo GRUPOS COMPLETOS.\n\n"
      "En esta ejecución son 1.000 réplicas sobre 584 grupos, 180 de ellos con más de una "
      "unidad.\n\n"
      "**Y la advertencia final, que conviene no omitir:** el bootstrap no es validación "
      "externa. Mil remuestreos de los mismos 764 casos no son 764.000 casos nuevos. Estima "
      "variabilidad, no generalización.\n\n"
      "Tiempo: 3 minutos.")

    return s


def d_loo(prs, D, C, T, N, P, I, Pt, AL, SH, AZUL, ACL, GRIS, GCL, GB, ROJO, VERDE, BLANCO, RGB):
    s = _cabecera(prs, D, T, P,
                  "LOO: validación dejando uno fuera",
                  "Una forma de validación cruzada; útil para estudiar estabilidad, pero "
                  "debe respetar dependencias")

    C(s, 0.55, 1.6, 6.0, 0.34, relleno=AZUL, borde=AZUL)
    T(s, "¿Cómo funciona?", 0.7, 1.645, 5.7, 0.26, tam=10, negrita=True, color=BLANCO)
    C(s, 0.55, 1.94, 6.0, 2.1, relleno=BLANCO, borde=AZUL, ancho_borde=1.5)
    T(s, "Con n unidades, se ajusta el procedimiento n veces.\n\n"
         "En cada repetición se deja UNA unidad fuera, se ajusta con las n−1 restantes y se "
         "evalúa la unidad excluida.\n\n"
         "Al final cada unidad tiene una predicción obtenida sin haber participado en su "
         "propio ajuste: eso es la estimación fuera de muestra.\n\n"
         "Es la validación cruzada con k = n.",
      0.72, 2.06, 5.66, 1.86, tam=9, color=GRIS)

    C(s, 6.75, 1.6, 6.0, 0.34, relleno=RGB(0x70, 0x30, 0xA0),
          borde=RGB(0x70, 0x30, 0xA0))
    T(s, "Historia y referencia", 6.9, 1.645, 5.7, 0.26, tam=10, negrita=True,
      color=BLANCO)
    C(s, 6.75, 1.94, 6.0, 2.1, relleno=BLANCO, borde=RGB(0x70, 0x30, 0xA0),
          ancho_borde=1.5)
    T(s, "M. Stone (1974), «Cross-validatory Choice and Assessment of Statistical "
         "Predictions», Journal of the Royal Statistical Society, serie B.\n\n"
         "La validación cruzada ya era conocida; Stone formalizó su uso para elegir y "
         "evaluar predicciones.\n\n"
         "Desventaja práctica: exige n ajustes, por lo que es costoso con muestras grandes.",
      6.92, 2.06, 5.66, 1.86, tam=9, color=GRIS)

    C(s, 0.55, 4.22, 12.2, 1.4, relleno=RGB(0xFB, 0xEE, 0xEE), borde=ROJO,
          ancho_borde=1.6)
    T(s, "Limitación crítica: LOO por filas no es suficiente", 0.72, 4.32, 11.86, 0.28,
      tam=10, negrita=True, color=ROJO)
    T(s, "Si varias unidades comparten asignatura o docente, retirar UNA SOLA deja a sus "
         "vecinas en el conjunto de ajuste. El procedimiento habrá visto casos casi "
         "idénticos al retirado, y la evaluación deja de ser fuera de muestra.\n\n"
         "Variante requerida: LOO por GRUPOS, que retire la asignatura o el docente "
         "completo. Es el mismo principio que rige el bootstrap agrupado.",
      0.72, 4.62, 11.86, 0.94, tam=8.5, color=GRIS)

    C(s, 0.55, 5.76, 12.2, 1.0, relleno=GCL, borde=GB, ancho_borde=1.2)
    T(s, "Estado en este trabajo", 0.72, 5.86, 11.86, 0.28, tam=10, negrita=True,
      color=AZUL)
    T(s, "LOO está DOCUMENTADO como procedimiento, pero NO tiene cifras propias en esta "
         "ronda. La validación efectiva se realizó con separación TRAIN / VALIDATION / TEST "
         "y con bootstrap agrupado.\n\n"
         "Presentar una cifra de LOO sin haberlo ejecutado sería una afirmación falsa.",
      0.72, 6.16, 11.86, 0.6, tam=8.5, color=GRIS)

    N(s,
      "LOO responde a la pregunta: ¿cómo evalúo fuera de muestra cuando tengo pocos datos?\n\n"
      "**El procedimiento:** con n unidades, se ajusta n veces. En cada repetición se deja "
      "una unidad fuera, se ajusta con las demás y se evalúa la que quedó fuera. Al final "
      "cada unidad tiene una predicción obtenida sin haber participado en su propio ajuste. "
      "Es la validación cruzada llevada al extremo, con k igual a n.\n\n"
      "**La historia** es de Stone, 1974, en el Journal of the Royal Statistical Society.\n\n"
      "**La limitación es lo importante y está en la caja roja.** Si varias unidades "
      "comparten asignatura o docente, retirar una sola deja a sus vecinas dentro del "
      "conjunto de ajuste. El procedimiento habrá visto casos casi idénticos al que "
      "pretende evaluar, y entonces la evaluación ya no es fuera de muestra. La variante "
      "correcta es LOO por grupos, que retira la asignatura completa.\n\n"
      "**Y aquí debo ser explícito:** LOO está documentado como procedimiento, pero **no "
      "tiene cifras propias** en esta ronda. La validación efectiva se hizo con separación "
      "TRAIN/VALIDATION/TEST y con bootstrap agrupado. Si me preguntan por un resultado de "
      "LOO, la respuesta honesta es que no existe todavía.\n\n"
      "Tiempo: 3 minutos.")

    return s


def d_conexion(prs, D, C, T, N, P, I, Pt, AL, SH, AZUL, ACL, GRIS, GCL, GB, ROJO, VERDE, BLANCO, RGB):
    s = _cabecera(prs, D, T, P,
                  "Cómo se conectan PAV, LOO, CORP y Bootstrap",
                  "Cuatro preguntas diferentes en el control de probabilidades")

    metodos = [
        ("PAV", "¿Cómo ajustar la probabilidad?",
         "Aprende una función monótona que aproxima frecuencias observadas.", VERDE),
        ("LOO", "¿Resiste el ajuste fuera de muestra?",
         "Validación con exclusión iterativa; por grupos si hay dependencia.",
         RGB(0x70, 0x30, 0xA0)),
        ("CORP", "¿Qué tan fiable es la probabilidad?",
         "Diagnostica la calibración mediante diagrama estable y medidas.", AZUL),
        ("Bootstrap", "¿Cuánto varía la métrica?",
         "Cuantifica la incertidumbre remuestreando grupos completos.",
         RGB(0xB4, 0x7A, 0x00)),
    ]
    for i, (nombre, pregunta, cuerpo, color) in enumerate(metodos):
        x = 0.55 + i * 3.10
        C(s, x, 1.6, 2.90, 2.5, relleno=BLANCO, borde=color, ancho_borde=1.8)
        C(s, x, 1.6, 2.90, 0.42, relleno=color, borde=color)
        T(s, nombre, x + 0.1, 1.67, 2.7, 0.28, tam=11, negrita=True, color=BLANCO,
          alineacion=AL.CENTER)
        T(s, pregunta, x + 0.13, 2.14, 2.64, 0.6, tam=9, negrita=True, color=color)
        T(s, cuerpo, x + 0.13, 2.8, 2.64, 1.2, tam=8.5, color=GRIS)

    C(s, 0.55, 4.3, 12.2, 1.0, relleno=GCL, borde=GB, ancho_borde=1.2)
    T(s, "No son una cadena de dependencias matemáticas", 0.72, 4.4, 11.86, 0.28,
      tam=10, negrita=True, color=AZUL)
    T(s, "Se organizan así porque cada uno responde una pregunta COMPLEMENTARIA; no porque "
         "uno dependa formalmente del anterior. PAV y CORP sí se relacionan —CORP usa PAV "
         "como insumo— pero Bootstrap es independiente de ambos.",
      0.72, 4.7, 11.86, 0.5, tam=8.5, color=GRIS)

    C(s, 0.55, 5.44, 12.2, 1.24, relleno=RGB(0xFB, 0xEE, 0xEE), borde=ROJO,
          ancho_borde=1.5)
    T(s, "Qué se ejecutó realmente", 0.72, 5.54, 11.86, 0.28, tam=10, negrita=True,
      color=ROJO)
    T(s, "EJECUTADO con resultado:  PAV (calibración) · CORP (fiabilidad) · Bootstrap "
         "agrupado (incertidumbre).\n\n"
         "DOCUMENTADO sin resultado propio:  LOO. La validación efectiva se hizo con "
         "TRAIN/VALIDATION/TEST.",
      0.72, 5.84, 11.86, 0.76, tam=8.5, color=GRIS)

    N(s,
      "Esta diapositiva responde directamente a la pregunta de cómo se conectan los cuatro "
      "métodos.\n\n"
      "Recorrer las cuatro tarjetas: PAV ajusta la probabilidad; LOO valida con exclusión "
      "iterativa; CORP diagnostica la fiabilidad; Bootstrap cuantifica la incertidumbre de "
      "las métricas.\n\n"
      "**Y una precisión importante:** no son una cadena en la que uno dependa "
      "matemáticamente del otro. Se organizan así en la explicación porque cada uno "
      "responde una pregunta complementaria. La única relación real es entre PAV y CORP: "
      "CORP usa PAV como insumo para construir los segmentos del diagrama. Bootstrap es "
      "independiente de ambos.\n\n"
      "**La franja roja es la declaración honesta de qué se ejecutó:** PAV, CORP y "
      "Bootstrap agrupado tienen resultado. LOO está documentado como alternativa pero no "
      "tiene resultado ejecutado.\n\n"
      "Si preguntan por qué entonces aparece LOO: porque es una técnica pertinente que "
      "quiero discutir con usted, aunque no la haya ejecutado. Prefiero presentarla como "
      "trabajo pendiente que omitirla o inventar una cifra.\n\n"
      "Tiempo: 3 minutos.")

    return s


def d_referencias(prs, D, C, T, N, P, I, Pt, AL, SH, AZUL, ACL, GRIS, GCL, GB, ROJO, VERDE, BLANCO, RGB):
    s = _cabecera(prs, D, T, P,
                  "Fuentes fundacionales y referencias para profundizar",
                  "Autores, año y trabajo citado en la explicación metodológica")

    refs = [
        ("Brier, G. W. (1950)", "Verification of Forecasts Expressed in Terms of "
                                 "Probability. Monthly Weather Review, 78(1), 1–3."),
        ("Ayer, Brunk, Ewing, Reid & Silverman (1955)", "An Empirical Distribution Function "
         "for Sampling with Incomplete Information. Annals of Mathematical Statistics, "
         "26(4), 641–647."),
        ("Murphy, A. H. (1973)", "A New Vector Partition of the Probability Score. Journal "
                                  "of Applied Meteorology, 12(4), 595–600."),
        ("Stone, M. (1974)", "Cross-validatory Choice and Assessment of Statistical "
                             "Predictions. Journal of the Royal Statistical Society, "
                             "series B."),
        ("Efron, B. (1979)", "Bootstrap Methods: Another Look at the Jackknife. The Annals "
                             "of Statistics, 7(1), 1–26."),
        ("Hanley, J. A. & McNeil, B. J. (1982)", "The Meaning and Use of the Area under a "
         "Receiver Operating Characteristic (ROC) Curve. Radiology, 143(1), 29–36."),
        ("Guo, Pleiss, Sun & Weinberger (2017)", "On Calibration of Modern Neural Networks. "
         "Proceedings of the 34th International Conference on Machine Learning, 1321–1330."),
        ("Dimitriadis, Gneiting & Jordan (2021)", "Stable Reliability Diagrams for "
         "Probabilistic Classifiers. Proceedings of the National Academy of Sciences, "
         "118(8)."),
    ]
    for i, (autor, obra) in enumerate(refs):
        col = i % 2
        fil = i // 2
        x = 0.55 + col * 6.2
        y = 1.6 + fil * 1.16
        C(s, x, y, 6.0, 1.04, relleno=BLANCO, borde=GB, ancho_borde=1.0)
        T(s, autor, x + 0.13, y + 0.09, 5.74, 0.26, tam=8.5, negrita=True, color=AZUL)
        T(s, obra, x + 0.13, y + 0.38, 5.74, 0.6, tam=8, color=GRIS)

    C(s, 0.55, 6.28, 12.2, 0.68, relleno=GCL, borde=GB, ancho_borde=1.2)
    T(s, "Ampliación histórica:  Fawcett (2006), Pattern Recognition Letters 27(8), "
         "861–874 · Naeini, Cooper & Hauskrecht (2015), conferencia de la Association for "
         "the Advancement of Artificial Intelligence.",
      0.72, 6.38, 11.86, 0.5, tam=8, color=GRIS)

    N(s,
      "Esta diapositiva reúne las referencias que respaldan las explicaciones históricas. "
      "En la exposición no es necesario leerlas todas.\n\n"
      "Basta señalar que la metodología combina métodos de distintas décadas y áreas del "
      "conocimiento: meteorología, estadística no paramétrica, validación predictiva, "
      "diagnóstico de clasificadores y aprendizaje automático.\n\n"
      "Si alguien quiere profundizar, aquí están los trabajos fundacionales con su "
      "referencia completa y verificable.\n\n"
      "Mencionar que las fechas señalan trabajos fundacionales o influyentes, no inventores "
      "exclusivos de todos los desarrollos posteriores.\n\n"
      "Tiempo: 1 minuto.")

    return s
