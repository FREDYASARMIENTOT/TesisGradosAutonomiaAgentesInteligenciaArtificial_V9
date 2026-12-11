"""Reconstruye la diapositiva de arquitectura con una rejilla sin solapamientos.

Problema detectado: las columnas laterales (anchura 3,42 desde x=0,55 y x=9,35)
invadian la banda central donde viven los bloques superior e inferior, produciendo
10 colisiones de texto.

Solucion: rejilla de tres bandas verticales disjuntas.

    Banda izquierda : x = 0,50 .. 3,30   (ancho 2,80)
    Banda central   : x = 3,55 .. 9,75   (ancho 6,20)
    Banda derecha   : x = 10,00 .. 12,83 (ancho 2,83)

Dentro de la banda central se apilan el bloque superior, el nucleo y el bloque
inferior, todos con la misma anchura, de modo que ninguna caja comparte region con
otra.
"""

from __future__ import annotations

# Geometria
IZQ_X, IZQ_W = 0.50, 2.80
CEN_X, CEN_W = 3.55, 6.20
DER_X, DER_W = 10.00, 2.83

# Filas de las columnas laterales
FILA_Y = (1.62, 3.30, 4.98)
FILA_H = 1.42

# Banda central
SUP_Y, SUP_H = 1.62, 1.30
NUC_Y, NUC_H = 3.30, 1.42
INF_Y, INF_H = 4.98, 1.30

PIE_Y, PIE_H = 6.46, 0.66


def construir_d21(prs, _diapositiva, _caja, _texto, _notas, _pie,
                  Inches, Pt, PP_ALIGN, MSO_SHAPE,
                  AZUL, AZUL_CLARO, GRIS, GRIS_CLARO, GRIS_BORDE,
                  ROJO, VERDE, BLANCO, RGBColor):
    """Construye la diapositiva de arquitectura con rejilla limpia."""
    s = _diapositiva(
        prs,
        "Arquitectura: cómo se articulan los artefactos del diseño",
        "El discernimiento de contenido en el centro y los componentes que lo alimentan",
    )

    # ------------------------------------------------------------------
    # Columnas laterales: tres bloques a cada lado
    # ------------------------------------------------------------------
    izquierda = [
        ("1 · MUNDO SINTÉTICO", "62.297 registros · 10 fuentes"),
        ("2 · AGREGADOR DE UNIDADES", "4.000 unidades · regla R08-AGG-V1"),
        ("3 · EVIDENCIAS + GUARDA", "68.000 · solo temporalidad PREVIA"),
    ]
    derecha = [
        ("7 · ORÁCULO INDEPENDIENTE", "Y_REF sintética · estados latentes"),
        ("8 · PARTICIÓN + ACTA", "TRAIN 60 · VALID 20 · TEST 20"),
        ("9 · PAV · CORP · BOOTSTRAP", "calibra · evalúa · acota"),
    ]
    for i, (titulo, detalle) in enumerate(izquierda):
        y = FILA_Y[i]
        _caja(s, IZQ_X, y, IZQ_W, FILA_H, relleno=BLANCO, borde=AZUL_CLARO,
              ancho_borde=1.5)
        _texto(s, titulo, IZQ_X + 0.13, y + 0.18, IZQ_W - 0.26, 0.5, tam=9.5,
               negrita=True, color=AZUL)
        _texto(s, detalle, IZQ_X + 0.13, y + 0.72, IZQ_W - 0.26, 0.58, tam=8.5,
               color=GRIS)
    for i, (titulo, detalle) in enumerate(derecha):
        y = FILA_Y[i]
        _caja(s, DER_X, y, DER_W, FILA_H, relleno=BLANCO, borde=AZUL_CLARO,
              ancho_borde=1.5)
        _texto(s, titulo, DER_X + 0.13, y + 0.18, DER_W - 0.26, 0.5, tam=9.5,
               negrita=True, color=AZUL)
        _texto(s, detalle, DER_X + 0.13, y + 0.72, DER_W - 0.26, 0.58, tam=8.5,
               color=GRIS)

    # ------------------------------------------------------------------
    # Banda central: bloque superior (juicio)
    # ------------------------------------------------------------------
    _caja(s, CEN_X, SUP_Y, CEN_W, SUP_H, relleno=GRIS_CLARO, borde=GRIS_BORDE,
          ancho_borde=1.2)
    _texto(s, "JUICIO — cinco agentes en paralelo y ensemble ponderado",
           CEN_X + 0.16, SUP_Y + 0.12, CEN_W - 0.32, 0.28, tam=9.5, negrita=True,
           color=AZUL)
    # Las cinco fichas deben caber EXACTAMENTE dentro de la banda central.
    # Antes desbordaban el borde derecho de la diapositiva e invadian la columna
    # derecha; el ancho se deriva de la banda para que eso no pueda repetirse.
    margen_chip = 0.14
    separacion_chip = 0.06
    ancho_ag = (CEN_W - 2 * margen_chip - 4 * separacion_chip) / 5.0
    for i, (cod, nombre) in enumerate([
        ("F1", "contenido"), ("F2", "procedencia"), ("F3", "relaciones"),
        ("F4", "normativa"), ("F5", "temporal"),
    ]):
        x = CEN_X + margen_chip + i * (ancho_ag + separacion_chip)
        _caja(s, x, SUP_Y + 0.44, ancho_ag, 0.44, relleno=BLANCO,
              borde=AZUL_CLARO, ancho_borde=1.0)
        _texto(s, f"{cod}\n{nombre}", x + 0.03, SUP_Y + 0.48, ancho_ag - 0.06, 0.36,
               tam=7, color=GRIS, alineacion=PP_ALIGN.CENTER)
    _texto(s, "Σ(wⱼ · pⱼ) = p_modelo   →   pesos aprendidos solo en desarrollo",
           CEN_X + 0.16, SUP_Y + 0.99, CEN_W - 0.32, 0.26, tam=8.5, cursiva=True,
           color=AZUL, alineacion=PP_ALIGN.CENTER)

    # ------------------------------------------------------------------
    # Núcleo central
    # ------------------------------------------------------------------
    _caja(s, CEN_X, NUC_Y, CEN_W, NUC_H, relleno=AZUL, borde=AZUL, ancho_borde=2.5,
          forma=MSO_SHAPE.ROUNDED_RECTANGLE)
    _texto(s, "DISCERNIMIENTO DE CONTENIDO", CEN_X + 0.15, NUC_Y + 0.24,
           CEN_W - 0.30, 0.46, tam=17, negrita=True, color=BLANCO,
           alineacion=PP_ALIGN.CENTER)
    _texto(s, "Decisión trazable por unidad  ·  evidencia  ·  reglas  ·  probabilidad  ·  "
              "incertidumbre",
           CEN_X + 0.15, NUC_Y + 0.80, CEN_W - 0.30, 0.44, tam=8.5,
           color=RGBColor(0xD6, 0xE4, 0xF0), alineacion=PP_ALIGN.CENTER)

    # ------------------------------------------------------------------
    # Banda central: bloque inferior (gobernanza)
    # ------------------------------------------------------------------
    _caja(s, CEN_X, INF_Y, CEN_W, INF_H, relleno=GRIS_CLARO, borde=GRIS_BORDE,
          ancho_borde=1.2)
    _texto(s, "GOBERNANZA — cinco decisiones posibles", CEN_X + 0.16, INF_Y + 0.12,
           CEN_W - 0.32, 0.28, tam=9.5, negrita=True, color=AZUL)
    margen_dec = 0.14
    separacion_dec = 0.05
    ancho_dec = (CEN_W - 2 * margen_dec - 4 * separacion_dec) / 5.0
    for i, dec in enumerate([
        "Apoyar", "Devolver", "Revisión humana", "Indeterminado", "Escalar",
    ]):
        x = CEN_X + margen_dec + i * (ancho_dec + separacion_dec)
        _caja(s, x, INF_Y + 0.44, ancho_dec, 0.5, relleno=BLANCO,
              borde=GRIS_BORDE, ancho_borde=1.0)
        _texto(s, dec, x + 0.03, INF_Y + 0.5, ancho_dec - 0.06, 0.4, tam=6.5,
               color=GRIS, alineacion=PP_ALIGN.CENTER)
    _texto(s, "Roles simulados: AUC 0,5000 — no discriminan (se publica como resultado "
              "negativo)",
           CEN_X + 0.16, INF_Y + 1.0, CEN_W - 0.32, 0.26, tam=8, cursiva=True,
           color=ROJO, alineacion=PP_ALIGN.CENTER)

    # ------------------------------------------------------------------
    # Flechas entre bandas
    # ------------------------------------------------------------------
    def flecha(x1, y1, x2, y2, color, ancho=2.0):
        c = s.shapes.add_connector(1, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
        c.line.color.rgb = color
        c.line.width = Pt(ancho)

    # Laterales hacia el núcleo
    for y in FILA_Y:
        yc = y + FILA_H / 2
        flecha(IZQ_X + IZQ_W, yc, CEN_X, min(max(yc, NUC_Y + 0.2), NUC_Y + 1.1),
               AZUL_CLARO)
        flecha(DER_X, yc, CEN_X + CEN_W, min(max(yc, NUC_Y + 0.2), NUC_Y + 1.1),
               AZUL_CLARO)
    # Superior hacia el núcleo
    flecha(CEN_X + 1.4, SUP_Y + SUP_H, CEN_X + 1.4, NUC_Y, VERDE, 2.5)
    flecha(CEN_X + CEN_W - 1.4, SUP_Y + SUP_H, CEN_X + CEN_W - 1.4, NUC_Y, VERDE, 2.5)
    # Núcleo hacia la gobernanza
    flecha(CEN_X + 1.4, NUC_Y + NUC_H, CEN_X + 1.4, INF_Y, RGBColor(0xB4, 0x7A, 0x00), 2.5)
    flecha(CEN_X + CEN_W - 1.4, NUC_Y + NUC_H, CEN_X + CEN_W - 1.4, INF_Y,
           RGBColor(0xB4, 0x7A, 0x00), 2.5)

    # ------------------------------------------------------------------
    # Pie
    # ------------------------------------------------------------------
    _caja(s, 0.55, PIE_Y, 12.2, PIE_H, relleno=RGBColor(0xE4, 0xEE, 0xF7),
          borde=AZUL_CLARO, ancho_borde=1.4)
    _texto(s,
           "Flujo:  registros → unidad → evidencias → 5 agentes → ensemble → calibración → "
           "evaluación → incertidumbre → decisión",
           0.75, PIE_Y + 0.08, 11.8, 0.26, tam=9, color=GRIS,
           alineacion=PP_ALIGN.CENTER)
    _texto(s,
           "La referencia independiente evalúa todo el flujo y NO lo alimenta: "
           "esa separación es la condición de no circularidad.",
           0.75, PIE_Y + 0.36, 11.8, 0.26, tam=9, negrita=True, color=AZUL,
           alineacion=PP_ALIGN.CENTER)

    _notas(s,
           "Esta diapositiva es el mapa completo. Conviene recorrerla con el dedo, no "
           "leerla.\n\n"
           "**El núcleo azul es el discernimiento de contenido.** Todo lo demás existe para "
           "alimentarlo o para controlarlo. La salida es una decisión trazable por unidad, no "
           "una aprobación.\n\n"
           "**Columna izquierda: los insumos.** El mundo sintético produce 62.297 registros de "
           "diez circuitos distintos; el agregador los consolida en 4.000 unidades analíticas "
           "aplicando la regla R08-AGG-V1; y la capa de evidencias reconstruye lo que cada "
           "unidad declara, aplicando la guarda temporal que excluye la información "
           "posterior.\n\n"
           "**Bloque superior: el juicio.** Los cinco agentes leen la misma evidencia y "
           "emiten sus probabilidades originales. El ensemble las combina con pesos "
           "aprendidos. Las flechas verdes son el corazón del cálculo.\n\n"
           "**Columna derecha: el control experimental.** El oráculo independiente construye "
           "la referencia desde estados latentes. La partición separa los datos y el acta "
           "impide reutilizar el conjunto de prueba. Y el bloque de PAV, CORP y bootstrap "
           "calibra, evalúa y acota.\n\n"
           "**Bloque inferior: la gobernanza.** Las cinco decisiones posibles. Incluyo los "
           "roles simulados con su resultado real: AUC 0,50, es decir, no discriminan. Está "
           "en rojo a propósito, porque es un resultado negativo y debe verse.\n\n"
           "Y cierro en la frase de la franja inferior, que es la más importante de la "
           "exposición: **la referencia independiente evalúa todo el flujo y NO lo alimenta**. "
           "Si la referencia alimentara al algoritmo, la evaluación sería circular. Esa "
           "separación es lo que hace válido el experimento, y es lo que la ronda anterior no "
           "tenía.\n\n"
           "Si preguntan cuál es el vínculo con la tesis: esta es la arquitectura que la tesis "
           "propone. Los porcentajes medidos son del mundo sintético; el diseño de los "
           "artefactos y sus relaciones es lo que se traslada al dominio institucional.\n\n"
           "Tiempo: 4 minutos.")

    return s
