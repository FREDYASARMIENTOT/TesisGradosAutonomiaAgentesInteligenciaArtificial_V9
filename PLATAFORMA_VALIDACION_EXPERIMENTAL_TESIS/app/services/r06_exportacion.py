"""Exportación Excel de R06: etapa alcanzada, probabilidades por agente y ponderación.

Requisitos que este módulo cumple:

* Añade la **etapa alcanzada** por cada registro (unidad analítica).
* Publica una **tabla de probabilidades registradas por agente** con la
  **ponderación final**.
* Separa **pregrado** y **posgrado**.
* Publica la **calibración** (probabilidad antes y después de PAV).
* **No modifica la fuente original**: escribe un libro nuevo.
* **No incorpora datos personales**: el docente se cuenta, no se identifica.

El libro se escribe con `openpyxl` y cada hoja declara en sus primeras filas el
experimento, el periodo, la muestra, la partición, la semilla y la naturaleza
simulada de la referencia.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Sequence

from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

#: Encabezado obligatorio que toda hoja declara.
CABECERAS_NATURALEZA = (
    "Las decisiones de este libro son SIMULADAS. No son decisiones de funcionarios "
    "reales y no constituyen validación humana ni institucional."
)

ESTILO_ENCABEZADO = Font(bold=True, color="FFFFFF", size=10)
RELLENO_ENCABEZADO = PatternFill("solid", fgColor="1F4E79")
RELLENO_AVISO = PatternFill("solid", fgColor="FFF2CC")
RELLENO_TITULO = PatternFill("solid", fgColor="D9E2F3")
BORDE = Border(*[Side(style="thin", color="BFBFBF")] * 4)


def _ajustar_ancho(hoja: Any, minimo: int = 10, maximo: int = 44) -> None:
    for col in hoja.columns:
        letra = get_column_letter(col[0].column)
        largo = max(
            (len(str(c.value)) for c in col if c.value is not None), default=minimo
        )
        hoja.column_dimensions[letra].width = min(max(largo + 2, minimo), maximo)


def _encabezado(
    hoja: Any, titulo: str, contexto: dict[str, Any], *, fila_inicio: int = 1
) -> int:
    """Escribe el bloque de contexto obligatorio y devuelve la fila siguiente."""
    hoja.cell(fila_inicio, 1, titulo).font = Font(bold=True, size=12)
    hoja.cell(fila_inicio, 1).fill = RELLENO_TITULO
    fila = fila_inicio + 1
    for k, v in contexto.items():
        hoja.cell(fila, 1, k).font = Font(bold=True, size=9)
        hoja.cell(fila, 2, v)
        fila += 1
    aviso = hoja.cell(fila, 1, CABECERAS_NATURALEZA)
    aviso.fill = RELLENO_AVISO
    aviso.font = Font(italic=True, size=9)
    return fila + 2


def _tabla(hoja: Any, fila: int, columnas: Sequence[str], filas: Sequence[Sequence[Any]]) -> int:
    for j, nombre in enumerate(columnas, start=1):
        c = hoja.cell(fila, j, nombre)
        c.font = ESTILO_ENCABEZADO
        c.fill = RELLENO_ENCABEZADO
        c.border = BORDE
        c.alignment = Alignment(horizontal="center", wrap_text=True)
    for i, valores in enumerate(filas, start=fila + 1):
        for j, v in enumerate(valores, start=1):
            c = hoja.cell(i, j, v)
            c.border = BORDE
            c.font = Font(size=9)
    return fila + 1 + len(filas)


def exportar_r06(
    *,
    ruta_salida: str | Path,
    unidades: dict[str, Any],
    simulacion: dict[str, Any],
    jueces: dict[str, Any],
    pav: dict[str, Any],
    flujos: dict[str, Any],
    metadatos: dict[str, Any],
) -> dict[str, Any]:
    """Genera el libro Excel de resultados de R06."""
    salida = Path(ruta_salida)
    salida.parent.mkdir(parents=True, exist_ok=True)

    periodo = metadatos.get("periodo", "NO_DISPONIBLE")
    registros: list[dict[str, Any]] = unidades.get("registros", [])
    contexto = {
        "Experimento": "R06 — Simulación de decisiones y calibración",
        "Periodo": periodo,
        "Fuente": metadatos.get("fuente", {}).get("archivo"),
        "SHA-256 de la fuente": metadatos.get("fuente", {}).get("sha256_antes"),
        "Fuente modificada": "No" if metadatos.get("fuente", {}).get(
            "no_modificado") else "SÍ",
        "Tamaño de muestra": metadatos.get("tamano_muestra"),
        "Semilla principal": metadatos.get("semilla_principal"),
        "Semilla de partición": metadatos.get("semilla_particion"),
        "Semilla de bootstrap": metadatos.get("semilla_bootstrap"),
        "Réplicas de bootstrap": metadatos.get("n_replicas_bootstrap"),
        "Partición de ajuste PAV": "TRAIN",
        "Partición de evaluación": "TEST",
        "Naturaleza de la referencia": metadatos.get("naturaleza_referencia"),
        "Estado de simulación": metadatos.get("estado_simulacion"),
        "Estado de evaluación": metadatos.get("estado_evaluacion"),
        "Validación humana": metadatos.get("estado_validacion_humana"),
        "Validación institucional": metadatos.get("estado_validacion_institucional"),
    }

    wb = Workbook()

    # ------------------------------------------------------------------
    # Hoja 1 — Registro por unidad con la ETAPA ALCANZADA
    # ------------------------------------------------------------------
    ws = wb.active
    ws.title = "1_REGISTRO_ETAPA"
    columnas = [
        "id_unidad", "periodo", "id_asignatura", "grupo", "nivel", "particion",
        "etapa_institucionalizacion",
        "decision_coordinador", "decision_secretaria", "decision_registro",
        "decision_autoridad", "decision_final_simulada",
        "Y_ref_simulada",
        "probabilidad_ponderada_hsim", "incertidumbre_hsim",
        "probabilidad_combinada_aia", "probabilidad_calibrada",
        "n_desacuerdos", "contradicciones", "evidencias_ausentes",
        "respuesta_estudiantes_inscritos",
        "justificacion_final",
    ]
    filas = []
    for r in registros:
        re_ = r.get("respuesta_estudiantes") or {}
        filas.append([
            r.get("id_unidad"), r.get("periodo"), r.get("id_asignatura"),
            r.get("grupo"), r.get("nivel"), r.get("particion"),
            r.get("etapa_institucionalizacion"),
            r.get("decision_coordinador"), r.get("decision_secretaria"),
            r.get("decision_registro"), r.get("decision_autoridad"),
            r.get("decision_final_simulada"), r.get("Y_ref_simulada"),
            r.get("probabilidad_ponderada_hsim"), r.get("incertidumbre_hsim"),
            r.get("probabilidad_combinada_aia"), r.get("probabilidad_calibrada"),
            r.get("n_desacuerdos"),
            ", ".join(r.get("contradicciones") or []) or None,
            ", ".join(r.get("evidencias_ausentes") or []) or None,
            re_.get("inscritos_total"),
            r.get("justificacion_final"),
        ])
    f = _encabezado(ws, "R06 — Registro por unidad analítica con etapa alcanzada",
                    contexto)
    _tabla(ws, f, columnas, filas)
    _ajustar_ancho(ws)
    ws.freeze_panes = ws.cell(f + 1, 1)

    # ------------------------------------------------------------------
    # Hoja 2 — Probabilidades por agente y ponderación final
    # ------------------------------------------------------------------
    ws2 = wb.create_sheet("2_PROBABILIDADES_AGENTE")
    agentes = list(jueces.get("jueces", []))
    roles = ["COORDINADOR_ACADEMICO", "SECRETARIA_ACADEMICA",
             "REGISTRO_Y_CONTROL", "AUTORIDAD_COMPETENTE"]
    columnas2 = (
        ["id_unidad", "periodo", "nivel", "particion", "Y_ref_simulada"]
        + [f"p_{a}" for a in agentes]
        + ["p_combinada_aia", "incertidumbre_combinada"]
        + [f"p_rol_{r}" for r in roles]
        + ["p_ponderada_hsim", "p_calibrada_pav", "etapa_institucionalizacion"]
    )
    filas2 = []
    for r in registros:
        pj = r.get("probabilidades_jueces") or {}
        pr = r.get("probabilidades_por_rol") or {}
        filas2.append(
            [r.get("id_unidad"), r.get("periodo"), r.get("nivel"),
             r.get("particion"), r.get("Y_ref_simulada")]
            + [pj.get(a) for a in agentes]
            + [r.get("probabilidad_combinada_aia"), r.get("incertidumbre_combinada")]
            + [pr.get(x) for x in roles]
            + [r.get("probabilidad_ponderada_hsim"), r.get("probabilidad_calibrada"),
               r.get("etapa_institucionalizacion")]
        )
    f2 = _encabezado(
        ws2,
        "R06 — Probabilidades registradas por agente y ponderación final",
        {**contexto,
         "Pesos de los jueces": json.dumps(jueces.get("pesos_jueces", {}),
                                           ensure_ascii=False),
         "Verificación de pesos": jueces.get("verificacion_pesos", {}).get("valida")},
    )
    _tabla(ws2, f2, columnas2, filas2)
    _ajustar_ancho(ws2)
    ws2.freeze_panes = ws2.cell(f2 + 1, 1)

    # ------------------------------------------------------------------
    # Hoja 3 — Ponderación declarada (trazabilidad de los pesos)
    # ------------------------------------------------------------------
    ws3 = wb.create_sheet("3_PONDERACION")
    filas3 = []
    pesos_j = jueces.get("pesos_jueces", {})
    for a in agentes:
        p = pesos_j.get(a)
        filas3.append([a, "JUEZ ARTIFICIAL", p, None,
                       "Peso declarado del algoritmo combinado A-IA"])
    from engines.simulation.adjudicacion import PESOS_ROLES
    for r in roles:
        filas3.append([r, "ROL HUMANO SIMULADO", None, PESOS_ROLES.get(r),
                       "Peso declarado de la probabilidad ponderada H-SIM"])
    filas3.append(["TOTAL_JUECES", "JUEZ ARTIFICIAL", round(sum(pesos_j.values()), 6),
                   None, "Debe sumar 1,0"])
    filas3.append(["TOTAL_ROLES", "ROL HUMANO SIMULADO", None,
                   round(sum(PESOS_ROLES.values()), 6), "Debe sumar 1,0"])
    f3 = _encabezado(
        ws3, "R06 — Ponderación declarada de agentes y roles",
        {**contexto,
         "Fundamento de los pesos":
             "PARAMÉTRICA: son parámetros declarados del experimento, no tasas "
             "históricas observadas."},
    )
    _tabla(ws3, f3,
           ["agente_o_rol", "tipo", "peso_en_algoritmo_aia",
            "peso_en_ponderacion_hsim", "observacion"], filas3)
    _ajustar_ancho(ws3)

    # ------------------------------------------------------------------
    # Hoja 4 — Calibración PAV por juez
    # ------------------------------------------------------------------
    ws4 = wb.create_sheet("4_CALIBRACION_PAV")
    filas4 = []
    for juez, v in (pav.get("por_juez") or {}).items():
        if v.get("estado") != "EVALUADO":
            filas4.append([juez, v.get("estado"), None, None, None, None, None,
                           None, None, v.get("motivo")])
            continue
        ma = v.get("metricas_antes") or {}
        md = v.get("metricas_despues") or {}
        # ``n_ajuste`` llega con nombres distintos según el ensamblado; se
        # acepta cualquiera de los dos sin inventar el valor.
        n_ajuste = v.get("n_ajuste", v.get("n_train"))
        filas4.append([
            juez, "EVALUADO", n_ajuste, v.get("n_test"),
            len(v.get("bloques_isotonicos") or []),
            ma.get("brier"), md.get("brier"),
            ma.get("ece"), md.get("ece"),
            (v.get("monotonia") or {}).get("veredicto"),
        ])
    # Se añaden las columnas de Log Loss y AUC en una segunda pasada ampliada.
    columnas4 = [
        "juez", "estado", "n_ajuste_train", "n_test",
        "n_bloques_isotonicos",
        "brier_antes", "brier_despues", "ece_antes", "ece_despues", "monotonia",
    ]
    f4 = _encabezado(
        ws4, "R06 — Calibración PAV por juez (ajuste en TRAIN, evaluación en TEST)",
        {**contexto,
         "Fundamento": "PAV ajustado exclusivamente con TRAIN y congelado antes "
                       "de evaluar TEST."},
    )
    fila_libre = _tabla(ws4, f4, columnas4, filas4)

    # Detalle ampliado: Log Loss, AUC y línea base.
    fila_libre += 2
    ws4.cell(fila_libre, 1, "Detalle completo por juez").font = Font(bold=True)
    fila_libre += 1
    filas4b = []
    for juez, v in (pav.get("por_juez") or {}).items():
        if v.get("estado") != "EVALUADO":
            continue
        ma = v.get("metricas_antes") or {}
        md = v.get("metricas_despues") or {}
        lb = v.get("linea_base_constante") or {}
        filas4b.append([
            juez,
            ma.get("log_loss"), md.get("log_loss"),
            (ma.get("auc") or {}).get("auc_roc"), (md.get("auc") or {}).get("auc_roc"),
            (ma.get("pr_auc") or {}).get("pr_auc"),
            lb.get("brier_constante"), ma.get("brier"),
            md.get("brier"),
            (v.get("degeneracion") or {}).get("estado"),
        ])
    _tabla(ws4, fila_libre,
           ["juez", "log_loss_antes", "log_loss_despues",
            "auc_antes", "auc_despues", "pr_auc_antes",
            "brier_constante_trivial", "brier_combinado_antes",
            "brier_combinado_despues", "estado_calibrador"], filas4b)
    _ajustar_ancho(ws4)

    # ------------------------------------------------------------------
    # Hoja 5 — Bloques isotónicos
    # ------------------------------------------------------------------
    ws5 = wb.create_sheet("5_BLOQUES_ISOTONICOS")
    filas5 = []
    for juez, v in (pav.get("por_juez") or {}).items():
        for b in (v.get("bloques_isotonicos") or []):
            filas5.append([
                juez, b.get("bloque"), b.get("nivel_isotónico"), b.get("n"),
                b.get("n_positivos"), b.get("n_negativos"),
                b.get("probabilidad_media_cruda"), b.get("frecuencia_observada"),
                "SÍ" if b.get("bloque_pequeno") else "No",
            ])
    f5 = _encabezado(
        ws5, "R06 — Bloques isotónicos del calibrador PAV",
        {**contexto,
         "Advertencia": "Los bloques con n < 5 se identifican en la columna "
                        "bloque_pequeno: su frecuencia observada es inestable."},
    )
    _tabla(ws5, f5,
           ["juez", "bloque", "nivel_isotónico", "n",
            "n_positivos", "n_negativos", "probabilidad_media_cruda",
            "frecuencia_observada", "bloque_pequeno"], filas5)
    _ajustar_ancho(ws5)

    # ------------------------------------------------------------------
    # Hoja 6 — Pregrado
    # ------------------------------------------------------------------
    ws6 = wb.create_sheet("6_PREGRADO")
    reg_pre = [r for r in registros if r.get("nivel") == "PREGRADO"]
    f6 = _encabezado(
        ws6, "R06 — Unidades de PREGRADO",
        {**contexto, "N de unidades de pregrado": len(reg_pre)},
    )
    _tabla(ws6, f6, columnas, [_fila_registro(r) for r in reg_pre])
    _ajustar_ancho(ws6)

    # ------------------------------------------------------------------
    # Hoja 7 — Posgrado
    # ------------------------------------------------------------------
    ws7 = wb.create_sheet("7_POSGRADO")
    reg_pos = [r for r in registros if r.get("nivel") == "POSGRADO"]
    f7 = _encabezado(
        ws7, "R06 — Unidades de POSGRADO",
        {**contexto, "N de unidades de posgrado": len(reg_pos)},
    )
    _tabla(ws7, f7, columnas, [_fila_registro(r) for r in reg_pos])
    _ajustar_ancho(ws7)

    # ------------------------------------------------------------------
    # Hoja 8 — Etapas de institucionalización
    # ------------------------------------------------------------------
    ws8 = wb.create_sheet("8_ETAPAS")
    etapas = simulacion.get("etapas_institucionalizacion", {})
    total = sum(etapas.values()) or 1
    filas8 = [
        [k, v, round(100.0 * v / total, 2)]
        for k, v in sorted(etapas.items())
    ]
    f8 = _encabezado(
        ws8, "R06 — Distribución de etapas de institucionalización simulada",
        {**contexto,
         "Definición": "La etapa es la ÚLTIMA alcanzada con evidencia de decisión, "
                       "no la programada."},
    )
    _tabla(ws8, f8, ["etapa", "n_unidades", "porcentaje"], filas8)
    _ajustar_ancho(ws8)

    # ------------------------------------------------------------------
    # Hoja 9 — Comparación de flujos
    # ------------------------------------------------------------------
    ws9 = wb.create_sheet("9_FLUJOS")
    filas9 = []
    for nombre, m in (flujos.get("flujos") or {}).items():
        if not isinstance(m, dict):
            continue
        filas9.append([
            nombre, m.get("n"), m.get("exactitud"), m.get("brier"),
            m.get("falso_positivo"), m.get("falso_negativo"),
            m.get("n_revisiones"), m.get("tasa_revision"),
            m.get("n_indeterminados"), m.get("tasa_indeterminados"),
            m.get("tiempo_segundos"),
        ])
    f9 = _encabezado(
        ws9, "R06 — Comparación de los flujos H-SIM, A-IA y H+A",
        {**contexto,
         "Unidades comunes": flujos.get("n_unidades_comunes"),
         "Advertencia": "H-SIM NO equivale a decisiones humanas reales. No se "
                        "declara superioridad de ningún flujo."},
    )
    _tabla(ws9, f9,
           ["flujo", "n", "exactitud", "brier", "falso_positivo", "falso_negativo",
            "n_revisiones", "tasa_revision", "n_indeterminados",
            "tasa_indeterminados", "tiempo_segundos"], filas9)
    _ajustar_ancho(ws9)

    wb.save(salida)

    # Se devuelve el resumen de lo escrito, medido.
    resumen = {
        "archivo": str(salida),
        "bytes": salida.stat().st_size,
        "hojas": [h.title for h in wb.worksheets],
        "n_registros": len(registros),
        "n_pregrado": len(reg_pre),
        "n_posgrado": len(reg_pos),
        "n_bloques_isotonicos": len(filas5),
        "n_etapas": len(filas8),
        "n_flujos": len(filas9),
        "fuente_modificada": metadatos.get("fuente", {}).get("no_modificado") is False,
    }
    return resumen


def _fila_registro(r: dict[str, Any]) -> list[Any]:
    re_ = r.get("respuesta_estudiantes") or {}
    return [
        r.get("id_unidad"), r.get("periodo"), r.get("id_asignatura"),
        r.get("grupo"), r.get("nivel"), r.get("particion"),
        r.get("etapa_institucionalizacion"),
        r.get("decision_coordinador"), r.get("decision_secretaria"),
        r.get("decision_registro"), r.get("decision_autoridad"),
        r.get("decision_final_simulada"), r.get("Y_ref_simulada"),
        r.get("probabilidad_ponderada_hsim"), r.get("incertidumbre_hsim"),
        r.get("probabilidad_combinada_aia"), r.get("probabilidad_calibrada"),
        r.get("n_desacuerdos"),
        ", ".join(r.get("contradicciones") or []) or None,
        ", ".join(r.get("evidencias_ausentes") or []) or None,
        re_.get("inscritos_total"),
        r.get("justificacion_final"),
    ]
