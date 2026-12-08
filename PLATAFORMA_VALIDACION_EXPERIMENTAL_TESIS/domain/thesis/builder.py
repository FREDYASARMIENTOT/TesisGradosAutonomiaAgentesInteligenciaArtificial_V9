"""Constructor inverso del documento de tesis (MOD-12).

Principio rector de la especificación (§2 y §28):

    Primero demostrar experimentalmente qué puede hacer la arquitectura;
    después escribir qué significa científicamente y, finalmente, decidir cómo
    se debe titular la tesis.

Este módulo **no inventa** bibliografía, autores, citas, cifras, conclusiones ni
contribuciones. Construye el documento a partir de lo que el experimento
efectivamente contiene y marca como ``PENDIENTE_DE_SOPORTE`` toda afirmación
que no pueda enlazarse con evidencia verificable (RF-104).

Además impide un error concreto y verificable en el proyecto de origen: que un
resultado sintético se convierta en una afirmación empírica real (RF-105).
"""

from __future__ import annotations

import datetime as _dt
from dataclasses import dataclass, field
from typing import Any, Sequence

#: Marcadores de estado del soporte de una afirmación.
PENDIENTE = "PENDIENTE_DE_SOPORTE"
SOPORTADA = "SOPORTADA"
PARCIAL = "PARCIALMENTE_SOPORTADA"

#: Tipos de afirmación que el documento debe diferenciar (sección 6.12).
TIPOS_AFIRMACION: tuple[str, ...] = (
    "observado",
    "sintetico",
    "inferencia",
    "hipotesis",
    "propuesta",
    "limitacion",
    "trabajo_futuro",
)

#: Frases que delatan una afirmación empírica indebida sobre datos sintéticos.
ADVERTENCIAS_SINTETICO = (
    "Los resultados presentados provienen de un banco SINTÉTICO. No "
    "constituyen validación empírica ni evidencia sobre el fenómeno real.",
)


@dataclass
class Afirmacion:
    """Una afirmación del documento con su trazabilidad."""

    seccion: str
    texto: str
    tipo: str = "observado"
    estado_soporte: str = PENDIENTE
    evidencia: list[str] = field(default_factory=list)

    def como_diccionario(self) -> dict[str, Any]:
        return {
            "seccion": self.seccion, "texto": self.texto, "tipo": self.tipo,
            "estado_soporte": self.estado_soporte,
            "evidencia": list(self.evidencia),
        }


def _fmt(valor: Any, decimales: int = 4) -> str:
    if valor is None:
        return "no calculable"
    if isinstance(valor, float):
        return f"{valor:.{decimales}f}"
    return str(valor)


def _seccion_nucleo_experimental(ctx: dict[str, Any]) -> tuple[str, list[Afirmacion]]:
    afirmaciones: list[Afirmacion] = []
    exp = ctx["experimento"]
    lineas = [
        "## 6. Diseño experimental",
        "",
        "### 6.1 Fenómeno observado",
        "",
        f"El experimento **{exp['nombre']}** se propone: {exp['objetivo'] or '(objetivo no declarado)'}",
        "",
    ]
    if not exp["objetivo"]:
        afirmaciones.append(
            Afirmacion("6.1", "Objetivo del experimento", "propuesta", PENDIENTE)
        )
    lineas += [
        "### 6.2 Unidad de análisis",
        "",
        f"- Tipo de unidad: `{ctx.get('unidad_tipo', 'no declarada')}`",
        f"- Número de unidades registradas: {ctx['n_unidades']}",
        f"- Claves de bloqueo declaradas: {ctx.get('claves_bloqueo') or 'ninguna'}",
        "",
        "### 6.3 Variables y categorías",
        "",
    ]
    cats = ctx.get("categorias", [])
    if cats:
        lineas.append("| Categoría | Polaridad | Requiere evidencia de uso |")
        lineas.append("|---|---|---|")
        for c in cats:
            lineas.append(
                f"| `{c['codigo']}` | {c['polaridad']} | "
                f"{'sí' if c.get('requiere_evidencia_de_uso') else 'no'} |"
            )
        lineas.append("")
    else:
        lineas.append("_No se han configurado categorías._")
        afirmaciones.append(
            Afirmacion("6.3", "Taxonomía de categorías", "propuesta", PENDIENTE)
        )

    lineas += [
        "### 6.4 Particiones",
        "",
    ]
    partes = ctx.get("particiones", {})
    if partes:
        lineas.append("| Partición | n | Proporción real | Proporción objetivo |")
        lineas.append("|---|---:|---:|---:|")
        for nombre, d in partes.items():
            lineas.append(
                f"| {nombre} | {d.get('n')} | "
                f"{_fmt(d.get('proporcion_real'))} | "
                f"{_fmt(d.get('proporcion_objetivo'))} |"
            )
        lineas.append("")
        afirmaciones.append(
            Afirmacion(
                "6.4", "Distribución de unidades por partición", "observado",
                SOPORTADA, evidencia=["asignacion_particion"],
            )
        )
    else:
        lineas.append("_No se han construido particiones._")
        afirmaciones.append(
            Afirmacion("6.4", "Particiones del experimento", "propuesta", PENDIENTE)
        )

    verif = ctx.get("verificacion_fuga")
    if verif and "veredicto" in verif:
        lineas += [
            "#### Verificación de independencia entre particiones",
            "",
            f"- Veredicto: **{verif['veredicto']}**",
            f"- Componentes de bloqueo: {verif.get('n_componentes')}",
            f"- Contaminación máxima observada: "
            f"{_fmt((verif.get('peor_contaminacion') or {}).get('fraccion_maxima'))}",
            "",
        ]
        afirmaciones.append(
            Afirmacion(
                "6.4.1",
                "Las particiones son disjuntas por las claves de bloqueo "
                "declaradas",
                "observado",
                SOPORTADA if verif["veredicto"] == "PASA" else PARCIAL,
                evidencia=["engines/adversarial/leakage.py"],
            )
        )
    else:
        afirmaciones.append(
            Afirmacion(
                "6.4.1",
                "Independencia entre particiones",
                "propuesta",
                PENDIENTE,
            )
        )

    lineas += [
        "### 6.5 Métodos estadísticos y de calibración",
        "",
        "- Discriminación: AUC-ROC.",
        "- Calibración: Brier, LogLoss, ECE y descomposición de Murphy.",
        "- Acuerdo: kappa de Cohen y kappa ponderada.",
        "- Incertidumbre: bootstrap, por grupos cuando el diseño lo exige.",
        "- Controles adversariales: decidibilidad, circularidad, fuga y "
        "degeneración.",
        "",
        "Se advierte de forma explícita que **la calibración no es lo mismo que "
        "el desempeño de clasificación**: un AUC alto no demuestra calibración y "
        "un ECE bajo no demuestra capacidad de discernimiento.",
        "",
    ]
    afirmaciones.append(
        Afirmacion(
            "6.5", "Métodos estadísticos aplicados", "observado", SOPORTADA,
            evidencia=["engines/statistics", "engines/corp"],
        )
    )
    return "\n".join(lineas), afirmaciones


def _seccion_resultados(ctx: dict[str, Any]) -> tuple[str, list[Afirmacion]]:
    afirmaciones: list[Afirmacion] = []
    lineas = ["## 8. Resultados", ""]
    metricas = ctx.get("metricas", {})
    if not metricas:
        lineas += [
            "_No se han calculado métricas. Esta sección permanece vacía en "
            "lugar de rellenarse con valores supuestos._",
            "",
        ]
        afirmaciones.append(
            Afirmacion("8", "Resultados del experimento", "observado", PENDIENTE)
        )
        return "\n".join(lineas), afirmaciones

    es_sintetico = ctx.get("es_sintetico", True)
    if es_sintetico:
        lineas += [
            "> **Advertencia de naturaleza de los datos.** Los resultados de "
            "esta sección provienen de un banco **sintético**. No constituyen "
            "validación empírica ni evidencia sobre el fenómeno real. Se "
            "presentan como verificación del instrumento, no como hallazgo "
            "científico.",
            "",
        ]
        afirmaciones.append(
            Afirmacion(
                "8", ADVERTENCIAS_SINTETICO[0], "sintetico", SOPORTADA,
                evidencia=["origen_referencia=sintetica"],
            )
        )

    lineas += [
        f"### 8.1 Discriminación y calibración ({metricas.get('particion', '')})",
        "",
        "| Métrica | Valor | n evaluado | n excluido | Cobertura |",
        "|---|---:|---:|---:|---:|",
    ]
    orden = (
        "auc_roc", "brier", "log_loss", "ece", "accuracy", "precision",
        "recall", "f1",
    )
    for nombre in orden:
        m = (metricas.get("metricas") or {}).get(nombre)
        if not m:
            continue
        cob = m.get("cobertura", {})
        lineas.append(
            f"| {nombre} | {_fmt(m.get('valor'))} | {m.get('n')} | "
            f"{cob.get('n_excluido')} | {_fmt(cob.get('cobertura'))} |"
        )
    lineas.append("")
    afirmaciones.append(
        Afirmacion(
            "8.1", "Métricas de discriminación y calibración", "observado",
            SOPORTADA if metricas.get("metricas") else PENDIENTE,
            evidencia=["resultado_estadistico"],
        )
    )

    # Exclusión explícita de categorías no clasificables.
    auc = (metricas.get("metricas") or {}).get("auc_roc", {})
    cob = auc.get("cobertura", {})
    excluidas = cob.get("excluidas_por_categoria", {})
    if excluidas:
        lineas += [
            "#### Categorías excluidas del cálculo binario",
            "",
            "Las siguientes categorías no son positivas ni negativas y se "
            "excluyen del cálculo. Se reportan de forma explícita para que la "
            "cobertura sea interpretable:",
            "",
            "| Categoría | n excluido |",
            "|---|---:|",
        ]
        for cat, n in sorted(excluidas.items()):
            lineas.append(f"| `{cat}` | {n} |")
        lineas += [
            "",
            f"Cobertura efectiva: **{_fmt(cob.get('cobertura'))}** "
            f"({cob.get('n_evaluado')} de {cob.get('n_total')} unidades).",
            "",
        ]
        afirmaciones.append(
            Afirmacion(
                "8.1.1",
                f"Cobertura del cálculo binario: {_fmt(cob.get('cobertura'))}",
                "observado", SOPORTADA, evidencia=["cobertura"],
            )
        )

    inc = metricas.get("incertidumbre_auc", {})
    if inc.get("intervalo"):
        lineas += [
            "### 8.2 Incertidumbre",
            "",
            f"- AUC puntual: {_fmt(inc.get('auc_puntual'))}",
            f"- Intervalo de confianza al {_fmt(inc.get('confianza'), 2)}: "
            f"[{_fmt(inc['intervalo'][0])}, {_fmt(inc['intervalo'][1])}]",
            f"- Método: {inc.get('metodo_ic')} sobre "
            f"{inc.get('metodo_remuestreo')}",
            f"- Réplicas válidas: {inc.get('n_replicas_validas')}",
            "",
        ]
        if inc.get("usa_bootstrap_por_grupos"):
            lineas += [
                "El intervalo se calculó por remuestreo de **grupos completos** "
                "porque el diseño presenta agrupamiento. Remuestrear filas "
                "habría producido un intervalo demasiado estrecho "
                "(pseudorreplicación).",
                "",
            ]
        afirmaciones.append(
            Afirmacion(
                "8.2", "Intervalo de confianza del AUC", "observado", SOPORTADA,
                evidencia=["bootstrap"],
            )
        )
    else:
        afirmaciones.append(
            Afirmacion("8.2", "Incertidumbre de las estimaciones", "observado",
                       PENDIENTE)
        )

    comp = ctx.get("comparacion_flujos")
    if comp:
        lineas += ["### 8.3 Comparación entre flujos", ""]
        if not comp.get("comparable"):
            lineas += [
                "**El diseño no permite declarar un ganador.**",
                "",
            ]
            for r in (comp.get("razones_no_comparable") or []):
                lineas.append(f"- {r}")
            lineas += ["", comp.get("conclusion", ""), ""]
            afirmaciones.append(
                Afirmacion(
                    "8.3", "Comparación entre flujos", "limitacion", SOPORTADA,
                    evidencia=["comparacion_flujos"],
                )
            )
        else:
            lineas += [
                f"- Unidades comunes: {comp.get('n_comunes')}",
                f"- Diseño: {comp.get('diseno')}",
                "",
                "| Métrica | Flujo A | Flujo B |",
                "|---|---:|---:|",
            ]
            for k in ("auc_roc", "brier", "ece", "accuracy"):
                lineas.append(
                    f"| {k} | {_fmt(comp['resumen_a'].get(k))} | "
                    f"{_fmt(comp['resumen_b'].get(k))} |"
                )
            lineas.append("")
            d = comp.get("diferencia_accuracy", {})
            lineas += [
                f"Diferencia de exactitud (A − B): "
                f"{_fmt(d.get('diferencia_puntual'))} "
                f"IC [{_fmt((d.get('intervalo') or [None, None])[0])}, "
                f"{_fmt((d.get('intervalo') or [None, None])[1])}]",
                "",
                f"{d.get('interpretacion', '')}",
                "",
            ]
            afirmaciones.append(
                Afirmacion(
                    "8.3", "Diferencia entre flujos con su incertidumbre",
                    "observado",
                    SOPORTADA if not d.get("diferencia_compatible_con_cero")
                    else PARCIAL,
                    evidencia=["comparacion_flujos"],
                )
            )
    return "\n".join(lineas), afirmaciones


def _seccion_limitaciones(ctx: dict[str, Any]) -> tuple[str, list[Afirmacion]]:
    lineas = [
        "## 11. Limitaciones y trabajo futuro",
        "",
        "### 11.1 Limitaciones declaradas",
        "",
    ]
    afirmaciones: list[Afirmacion] = []
    for lim in ctx.get("limitaciones", []):
        lineas.append(f"- {lim}")
        afirmaciones.append(
            Afirmacion("11.1", lim, "limitacion", SOPORTADA)
        )
    if not ctx.get("limitaciones"):
        lineas.append(
            "- **PENDIENTE_DE_SOPORTE**: aún no se han derivado limitaciones. "
            "Deben derivarse de lo que el experimento efectivamente no pudo "
            "medir."
        )
        afirmaciones.append(
            Afirmacion("11.1", "Limitaciones del estudio", "limitacion", PENDIENTE)
        )
    lineas += [
        "",
        "### 11.2 Trabajo futuro",
        "",
    ]
    for tf in ctx.get("trabajo_futuro", []):
        lineas.append(f"- {tf}")
    if not ctx.get("trabajo_futuro"):
        lineas.append(
            "- **PENDIENTE_DE_SOPORTE**: el trabajo futuro debe derivarse de los "
            "vacíos de evidencia identificados."
        )
    lineas.append("")
    return "\n".join(lineas), afirmaciones


def _proponer_titulos(ctx: dict[str, Any]) -> list[dict[str, Any]]:
    """Propone títulos candidatos y explica qué alcance representa cada uno.

    **No** se declara ninguno definitivo: la sección 6.12 exige que el título
    permanezca ``PROVISIONAL`` hasta que el investigador lo apruebe.
    """
    tiene_resultados = bool((ctx.get("metricas") or {}).get("metricas"))
    comparable = bool((ctx.get("comparacion_flujos") or {}).get("comparable"))
    es_sintetico = ctx.get("es_sintetico", True)

    ambito = (
        "con datos sintéticos" if es_sintetico else "con datos observados"
    )
    candidatos = [
        {
            "titulo": (
                "Plataforma configurable para la validación experimental de "
                "arquitecturas de discernimiento con agentes de inteligencia "
                "artificial"
            ),
            "alcance": "Metodológico y tecnológico. No afirma superioridad.",
            "ajuste_a_evidencia": (
                "Se ajusta cuando el énfasis es el instrumento. La plataforma "
                f"existe y opera {ambito}."
            ),
            "recomendado": True,
        },
        {
            "titulo": (
                "Comparación de flujos humano, agéntico e híbrido para el "
                "discernimiento de contenido: un diseño experimental con "
                "evaluación de calibración"
            ),
            "alcance": (
                "Comparativo. Sólo es sostenible si el diseño permite la "
                "comparación y los intervalos lo respaldan."
            ),
            "ajuste_a_evidencia": (
                "El diseño permite la comparación pareada."
                if comparable
                else "El diseño actual NO permite declarar diferencias entre "
                     "flujos. Este título sobreafirmaría."
            ),
            "recomendado": False,
        },
        {
            "titulo": (
                "Evaluación de la calibración probabilística en sistemas de "
                "discernimiento automatizado"
            ),
            "alcance": "Estadístico. Requiere resultados de calibración fuera de muestra.",
            "ajuste_a_evidencia": (
                "Se ajusta si las métricas de calibración existen y la "
                "cobertura es suficiente."
                if tiene_resultados
                else "Aún no hay métricas calculadas."
            ),
            "recomendado": False,
        },
    ]
    return candidatos


def construir_documento(
    contexto: Any, experimento_id: str, *, incluir_titulos: bool = True
) -> dict[str, Any]:
    """Construye el documento de tesis a partir de un contexto ya reunido.

    Parámetros
    ----------
    contexto:
        Objeto que expone ``reunir_contexto_tesis(experimento_id) -> dict``. La
        recolección de datos vive en la capa de aplicación
        (``app.services``), no aquí: ``domain`` no puede importar de ``app``
        (regla de dependencia RNF-006). Este módulo sólo transforma datos en
        documento.

    Devuelve el documento en Markdown, la lista de afirmaciones con su estado de
    soporte y los vacíos de evidencia identificados. Nunca inventa contenido.
    """
    datos = contexto.reunir_contexto_tesis(experimento_id)
    return construir_desde_datos(
        datos, experimento_id, incluir_titulos=incluir_titulos
    )


def construir_desde_datos(
    datos: dict[str, Any], experimento_id: str, *, incluir_titulos: bool = True
) -> dict[str, Any]:
    """Construye el documento a partir de datos ya reunidos.

    Esta función es pura respecto de la persistencia: recibe todo lo que
    necesita y no consulta la base de datos. Eso la hace verificable sin base de
    datos y respeta la regla de dependencia.
    """
    exp = datos["experimento"]
    proyecto = datos.get("proyecto") or {}
    unidades = datos.get("unidades") or []
    categorias = datos.get("categorias") or []
    particiones = datos.get("particiones") or {}
    verificacion_fuga = datos.get("verificacion_fuga")
    metricas = datos.get("metricas") or {}
    comparacion = datos.get("comparacion_flujos")
    resultado_circularidad = datos.get("resultado_circularidad")
    informe_adversarial = datos.get("informe_adversarial") or {}
    n_humanos_reales = int(datos.get("n_humanos_reales", 0))

    limitaciones: list[str] = list(datos.get("limitaciones") or [])
    vacios: list[str] = list(datos.get("vacios_de_evidencia") or [])

    if exp.get("es_sintetico"):
        limitaciones.append(
            "Los resultados provienen de un banco sintético. No constituyen "
            "validación empírica del fenómeno."
        )
        vacios.append(
            "Falta ejecutar el experimento con datos y evaluadores reales para "
            "sostener cualquier afirmación empírica."
        )
    if n_humanos_reales == 0:
        limitaciones.append(
            "No existen evaluadores humanos reales registrados. No puede "
            "declararse validación humana ni referencia humana adjudicada."
        )
        vacios.append(
            "Falta el nombramiento de evaluadores humanos reales (A, B y "
            "adjudicador C) (REQ-02)."
        )
    if not exp.get("predicciones_congeladas"):
        limitaciones.append(
            "Las predicciones no han sido congeladas, de modo que la "
            "evaluación fuera de muestra aún no está garantizada."
        )
        vacios.append("Falta congelar las predicciones antes de leer etiquetas.")
    cobertura = (
        (metricas.get("metricas") or {}).get("auc_roc", {}).get("cobertura", {})
    ).get("cobertura")
    if cobertura is not None and cobertura < 0.8:
        limitaciones.append(
            f"La cobertura del cálculo binario es {_fmt(cobertura)}: una parte "
            "relevante de las unidades queda fuera de las métricas por ser "
            "INDETERMINADO o EVIDENCIA_INSUFICIENTE."
        )
    if resultado_circularidad and resultado_circularidad.get("veredicto") != "PASA":
        limitaciones.append(
            "El control de circularidad no pasa: la referencia conserva "
            "dependencia del fenotipo observable."
        )
        vacios.append(
            "Falta rediseñar el generador de la referencia para eliminar la "
            "dependencia residual del fenotipo (REQ-04)."
        )
    if informe_adversarial.get("veredicto") not in (None, "PASA"):
        limitaciones.append(
            f"El informe adversarial tiene veredicto "
            f"{informe_adversarial.get('veredicto')}: existen condiciones "
            "metodológicas sin resolver."
        )

    ctx: dict[str, Any] = {
        "experimento": exp,
        "proyecto": proyecto,
        "unidad_tipo": datos.get("unidad_tipo"),
        "n_unidades": len(unidades),
        "claves_bloqueo": exp.get("claves_bloqueo") or [],
        "categorias": categorias,
        "particiones": particiones,
        "verificacion_fuga": verificacion_fuga,
        "metricas": metricas,
        "comparacion_flujos": comparacion,
        "es_sintetico": exp.get("es_sintetico", True),
        "limitaciones": limitaciones,
        "trabajo_futuro": datos.get("trabajo_futuro") or [
            "Ejecutar el experimento en modo real una vez autorizados los datos "
            "y nombrados los evaluadores (REQ-01, REQ-02).",
            "Rediseñar la referencia para eliminar la dependencia residual del "
            "fenotipo si el control de circularidad no pasa.",
            "Ampliar la muestra por categoría para reducir la amplitud de los "
            "intervalos de confianza.",
        ],
    }

    secciones: dict[str, str] = {}
    afirmaciones: list[Afirmacion] = []

    secciones["6_diseno_experimental"], afs = _seccion_nucleo_experimental(ctx)
    afirmaciones.extend(afs)
    secciones["8_resultados"], afs = _seccion_resultados(ctx)
    afirmaciones.extend(afs)
    secciones["11_limitaciones"], afs = _seccion_limitaciones(ctx)
    afirmaciones.extend(afs)

    # Secciones que requieren trabajo humano y se marcan como pendientes.
    secciones["5_marco_conceptual"] = "\n".join([
        "## 5. Marco conceptual y estado del arte",
        "",
        "**PENDIENTE_DE_SOPORTE.** Esta sección requiere una revisión "
        "bibliográfica real. El sistema no genera referencias, autores ni "
        "citas: hacerlo produciría bibliografía inventada.",
        "",
    ])
    afirmaciones.append(
        Afirmacion("5", "Marco conceptual y estado del arte", "propuesta", PENDIENTE)
    )

    titulos = _proponer_titulos(ctx) if incluir_titulos else []
    if titulos:
        lineas = [
            "## 6.12 Título propuesto", "",
            "> **Estado: PROVISIONAL.** El título no puede declararse definitivo "
            "hasta que exista un diseño experimental aprobado y una "
            "justificación respaldada por resultados o por un protocolo "
            "delimitado (sección 6.12, Etapa 6).",
            "",
        ]
        for t in titulos:
            marca = " (recomendado por ajuste a la evidencia actual)" if t[
                "recomendado"
            ] else ""
            lineas += [
                f"### {t['titulo']}{marca}",
                "",
                f"- **Alcance:** {t['alcance']}",
                f"- **Ajuste a la evidencia:** {t['ajuste_a_evidencia']}",
                "",
            ]
        secciones["6_12_titulo"] = "\n".join(lineas)

    orden = [
        "5_marco_conceptual", "6_diseno_experimental", "8_resultados",
        "11_limitaciones", "6_12_titulo",
    ]
    markdown = "\n\n---\n\n".join(secciones[k] for k in orden if k in secciones)

    encabezado = "\n".join([
        f"# Documento de tesis — {exp["nombre"]}",
        "",
        f"- **Proyecto:** {ctx['proyecto']['nombre']}",
        f"- **Experimento:** `{exp["experimento_id"]}`",
        f"- **Estado del experimento:** {exp["estado"]}",
        f"- **Modo de datos:** {ctx['proyecto']['modo_datos']}",
        f"- **Generado:** {_dt.datetime.now(_dt.timezone.utc).isoformat()}",
        f"- **Versión del documento:** 0.1.0",
        "",
        "> Documento generado automáticamente a partir del estado verificable "
        "del experimento. Las secciones sin evidencia se marcan como "
        "PENDIENTE_DE_SOPORTE en lugar de rellenarse con texto inventado.",
        "",
    ])
    return {
        "experimento_id": experimento_id,
        "version": "0.1.0",
        "titulo_propuesto": titulos[0]["titulo"] if titulos else "",
        "estado_titulo": "PROVISIONAL",
        "titulos_candidatos": titulos,
        "markdown": encabezado + "\n" + markdown,
        "secciones": secciones,
        "afirmaciones": [a.como_diccionario() for a in afirmaciones],
        "afirmaciones_sin_soporte": [
            f"[{a.seccion}] {a.texto}"
            for a in afirmaciones if a.estado_soporte == PENDIENTE
        ],
        "vacios_de_evidencia": vacios,
        "advertencia": (
            "El sistema no inventa bibliografía, autores, citas, cifras ni "
            "conclusiones. Toda afirmación sin evidencia verificable aparece "
            "marcada como PENDIENTE_DE_SOPORTE."
        ),
    }
