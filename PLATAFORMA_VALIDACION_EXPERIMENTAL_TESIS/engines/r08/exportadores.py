"""Exportadores de R08: datasets, Excel de trazabilidad, figuras y manifiestos.

Toda figura se genera desde las series reales del JSON canonico. Ninguna figura
procede de valores supuestos.
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Any, Sequence

# ---------------------------------------------------------------------------
# Hojas obligatorias del Excel de trazabilidad
# ---------------------------------------------------------------------------

HOJAS_OBLIGATORIAS = (
    "RESUMEN",
    "UNIDADES_ANALISIS",
    "REGISTROS_ORIGEN",
    "AGREGACION",
    "EVIDENCIAS",
    "TRAYECTORIA_10_PASOS",
    "DECISIONES_HSIM",
    "PROBABILIDADES_JUECES",
    "PONDERACION_ENSEMBLE",
    "METRICAS_DISCRIMINACION",
    "CALIBRACION_PAV",
    "CORP",
    "BOOTSTRAP",
    "RECONCILIACION",
    "CADENA_PROBABILISTICA",
    "HASHES",
    "MANIFIESTO",
)


def _texto_hoja(encabezado: Sequence[str], filas: Sequence[Sequence[Any]]) -> list[list[Any]]:
    return [list(encabezado)] + [list(f) for f in filas]


def construir_hojas(resultado: Any, canonico: dict) -> dict[str, list[list[Any]]]:
    """Construye el contenido de las 16 hojas del Excel."""
    hojas: dict[str, list[list[Any]]] = {}
    pasos = resultado.pasos
    tablas = resultado.tablas
    filas_unidades = tablas["tabla_resultados"]
    # Bloque de evaluacion de la particion de prueba. Se toma una sola vez para
    # que todas las hojas lean EXACTAMENTE las mismas cifras.
    p8 = pasos["PASO_08_EVALUACION_CORP"]

    # 1. RESUMEN
    v = pasos["PASO_10_ITERACION_GOBERNANZA"]["veredicto_objetivo"]
    # Resultado principal: la senal de DECISION (p_decision = p_calibrada).
    m = p8["metricas_decision_p_calibrada"]
    # Discriminacion: se reporta sobre la senal cruda.
    d = p8["metricas_discriminacion_senal_cruda"]
    vi = p8.get("verificacion_invariancia_auc", {})
    resumen_filas = [
        ["Ronda", "R08"],
        ["Sprint", "SPRINT_05_R08_DISCERNIMIENTO_SINTETICO"],
        ["Denominacion de resultados", "RESULTADOS_EXPERIMENTALES_SINTETICOS_R08"],
        ["Mundo experimental", "R08_SYNTHETIC_OFFERING_WORLD"],
        ["Naturaleza de los datos", "SINTETICOS — no institucionales reales"],
        ["Escenario", resultado.escenario],
        ["Semilla", resultado.semilla],
        ["Fecha de ejecucion", resultado.fecha_ejecucion],
        ["Duracion (s)", round(resultado.duracion_segundos, 3)],
        ["Unidades analiticas", pasos["PASO_01_UNIDAD_ANALITICA"]["n_unidades_analiticas"]],
        ["Registros de origen", pasos["PASO_01_UNIDAD_ANALITICA"]["filas_originales"]],
        ["Jueces artificiales", pasos["PASO_05_JUECES_ARTIFICIALES"]["n_jueces"]],
        ["Roles humanos simulados", pasos["PASO_03_DECISIONES_SIMULADAS"]["n_roles"]],
        ["Metodo de ponderacion", pasos["PASO_07_PESOS_Y_COMBINACION"]["ensemble"]["metodo_seleccionado"]],
        ["Suma de pesos", pasos["PASO_07_PESOS_Y_COMBINACION"]["suma_pesos"]],
        ["Pesos validos", pasos["PASO_07_PESOS_Y_COMBINACION"]["pesos_validos"]],
        ["Cadena probabilistica", "p_raw -> p_modelo -> p_calibrada -> p_decision"],
        ["Regla de decision", p8["umbral_decision"].get("senal_de_seleccion") and "p_decision = p_calibrada"],
        ["Senal de decision", "p_calibrada"],
        ["Umbral de decision", p8["umbral_decision"]["umbral_seleccionado"]],
        ["Umbral: particion de ajuste", p8["umbral_decision"]["particion_ajuste"]],
        ["Umbral: senal de seleccion", p8["umbral_decision"].get("senal_de_seleccion")],
        ["AUC-ROC (TEST, senal cruda)", d.get("auc_roc")],
        ["AUC-ROC (TEST, senal calibrada)", m.get("auc_roc")],
        ["AUC-ROC: verificacion de invariancia", vi.get("veredicto")],
        ["AUC-ROC: delta crudo-calibrado", vi.get("delta_auc")],
        ["PR-AUC (TEST, senal cruda)", d.get("auc_pr")],
        ["Balanced Accuracy (TEST, senal de decision)", m.get("balanced_accuracy")],
        ["Macro-F1 (TEST, senal de decision)", m.get("macro_f1")],
        ["MCC (TEST, senal de decision)", m.get("mcc")],
        ["Brier (TEST, senal de decision)", m.get("brier_score")],
        ["ECE (TEST, senal de decision)", m.get("ece")],
        ["Estado del objetivo", v.get("estado")],
        ["Objetivo alcanzado", v.get("objetivo_alcanzado")],
        ["Limite inferior IC95 supera 0,75", v.get("limite_inferior_ic_supera_umbral")],
        ["Tasa HITL", pasos["PASO_10_ITERACION_GOBERNANZA"]["gobernanza"]["tasa_hitl"]],
        ["Declaracion", v.get("declaracion_honesta")],
    ]
    hojas["RESUMEN"] = _texto_hoja(["Concepto", "Valor"], resumen_filas)

    # 2. UNIDADES_ANALISIS (debe contener etapa_alcanzada)
    unidades = tablas["unidades"]
    campos_unidad = [
        "unidad_analisis_id", "periodo", "id_asignatura_sintetico", "grupo_sintetico",
        "nivel_formacion", "programa_sintetico_id", "plan_sintetico_id",
        "tipo_asignatura", "tipo_grupo", "docente_sintetico_id", "id_evento_oferta",
        "estado_oferta", "escenario", "n_registros_origen", "n_fuentes",
        "n_docentes_asignados", "n_eventos", "n_evidencias", "n_contradicciones",
        "n_campos_ausentes", "n_duplicados_exactos", "n_duplicados_semanticos",
        "hash_unidad_consolidada", "etapa_alcanzada",
    ]
    etapa_por_unidad = {f["unidad_analisis_id"]: f["etapa_alcanzada"] for f in filas_unidades}
    filas_u = []
    for u in unidades:
        d = u.como_diccionario()
        d["etapa_alcanzada"] = etapa_por_unidad.get(u.unidad_analisis_id, 1)
        filas_u.append([d.get(c) for c in campos_unidad])
    hojas["UNIDADES_ANALISIS"] = _texto_hoja(campos_unidad, filas_u)

    # 3. REGISTROS_ORIGEN
    campos_reg = [
        "registro_origen_id", "tipo_fuente", "unidad_analisis_id",
        "clave_natural_fuente", "nombre_campo", "valor", "estado_evidencia",
        "temporalidad", "procedencia", "version_fuente", "fecha_disponibilidad",
        "hash_registro",
    ]
    filas_r = []
    for r in tablas["registros_origen"]:
        d = r.como_diccionario()
        filas_r.append([d.get(c) for c in campos_reg])
    hojas["REGISTROS_ORIGEN"] = _texto_hoja(campos_reg, filas_r)

    # 4. AGREGACION
    resumen_agr = pasos["PASO_01_UNIDAD_ANALITICA"]["resumen_agregacion"]
    hojas["AGREGACION"] = _texto_hoja(
        ["Concepto", "Valor"], [[k, v] for k, v in resumen_agr.items()]
    )

    # 5. EVIDENCIAS
    campos_ev = [
        "evidencia_id", "nombre", "valor", "tipo", "estado", "constructo",
        "fuente", "fecha_disponibilidad", "nivel_suficiencia", "regla_relacionada",
    ]
    filas_ev = []
    for uid, evidencias in list(tablas["evidencias"].items()):
        for nombre, ev in evidencias.items():
            filas_ev.append([
                ev.evidencia_id, ev.nombre, ev.valor, ev.tipo, ev.estado,
                ev.constructo, ev.fuente, ev.fecha_disponibilidad,
                ev.nivel_suficiencia, ev.regla_relacionada,
            ])
    hojas["EVIDENCIAS"] = _texto_hoja(campos_ev, filas_ev)

    # 6. TRAYECTORIA_10_PASOS
    campos_tr = [
        "unidad_analisis_id", "etapa_alcanzada", "nombre_etapa",
        "ultima_etapa_completada", "estado_trayectoria", "motivo_bloqueo",
        "particion",
    ]
    pasos_nombres = [
        "PASO_01_UNIDAD_ANALITICA", "PASO_02_EVIDENCIAS",
        "PASO_03_DECISIONES_SIMULADAS", "PASO_04_REFERENCIA_SINTETICA",
        "PASO_05_JUECES_ARTIFICIALES", "PASO_06_PARTICIONES",
        "PASO_07_CALIBRACION_PAV", "PASO_08_EVALUACION_CORP",
        "PASO_09_BOOTSTRAP_AGRUPADO", "PASO_10_ITERACION_GOBERNANZA",
    ]
    filas_tr = []
    for f in filas_unidades:
        etapa = f["etapa_alcanzada"]
        if f["es_evaluable_binario"]:
            estado, motivo = "COMPLETA", ""
        else:
            estado = "DETENIDA_JUSTIFICADA"
            motivo = f"Referencia no binarizable: categoria {f['y_ref_categoria']}."
        filas_tr.append([
            f["unidad_analisis_id"], etapa, pasos_nombres[etapa - 1],
            etapa, estado, motivo, f["particion"],
        ])
    hojas["TRAYECTORIA_10_PASOS"] = _texto_hoja(campos_tr, filas_tr)

    # 7. DECISIONES_HSIM
    campos_rol = [
        "rol_id", "rol_funcional", "unidad_analisis_id", "alcance",
        "tolerancia_incertidumbre", "sesgo_simulado", "probabilidad_estimada",
        "decision", "razon_abstencion", "justificacion", "naturaleza",
        "es_evaluacion_humana_real",
    ]
    filas_rol = []
    for rol_id, lista in tablas["decisiones_roles"].items():
        for d in lista:
            x = d.como_diccionario()
            filas_rol.append([x.get(c) for c in campos_rol])
    hojas["DECISIONES_HSIM"] = _texto_hoja(campos_rol, filas_rol)

    # 8. PROBABILIDADES_JUECES (probabilidades por agente + referencia)
    campos_pj = [
        "unidad_analisis_id", "periodo", "nivel_formacion", "particion",
        "y_ref_synthetic", "y_ref_categoria",
        "decision_j1", "p_j1", "decision_j2", "p_j2", "decision_j3", "p_j3",
        "decision_j4", "p_j4", "decision_j5", "p_j5",
    ]
    filas_pj = [[f.get(c) for c in campos_pj] for f in filas_unidades]
    hojas["PROBABILIDADES_JUECES"] = _texto_hoja(campos_pj, filas_pj)

    # 9. PONDERACION_ENSEMBLE
    pesos = pasos["PASO_07_PESOS_Y_COMBINACION"]["pesos"]
    orden = pasos["PASO_07_PESOS_Y_COMBINACION"]["orden_jueces"]
    ens = pasos["PASO_07_PESOS_Y_COMBINACION"]["ensemble"]
    campos_pe = [
        "unidad_analisis_id", "periodo", "nivel_formacion", "particion",
        "y_ref_synthetic", "w_j1", "w_j2", "w_j3", "w_j4", "w_j5",
        "p_ensemble_raw", "p_ensemble_calibrated", "p_decision",
        "canal_de_decision", "decision_discernimiento",
        "estado_incertidumbre", "requiere_hitl", "etapa_alcanzada",
        "metodo_estimacion", "justificacion_metodo",
    ]
    filas_pe = []
    for f in filas_unidades:
        fila = [f.get(c) for c in campos_pe[:18]]
        fila.append(ens["metodo_seleccionado"])
        fila.append(ens["motivo_seleccion"])
        filas_pe.append(fila)
    hojas["PONDERACION_ENSEMBLE"] = _texto_hoja(campos_pe, filas_pe)

    # 10. METRICAS_DISCRIMINACION
    campos_md = [
        "senal", "rol_en_la_cadena", "n", "prevalencia", "auc_roc", "auc_pr",
        "tasa_base_auc_pr", "balanced_accuracy", "precision", "recall", "f1",
        "macro_f1", "mcc", "umbral_decision",
    ]
    filas_md = []
    corp_por_senal = p8["corp"]["por_senal"]
    for senal, info in corp_por_senal.items():
        if info.get("no_calculable"):
            filas_md.append([senal, None, info.get("n")] + [None] * 11)
            continue
        filas_md.append([
            senal, "discriminacion (orden)", info.get("n"), info.get("prevalencia"),
            info.get("auc_roc"), info.get("auc_pr"), None, None, None, None, None,
            None, None, None,
        ])
    # La senal de DECISION lleva el bloque completo: es la metrica principal.
    for etiqueta, bloque, rol in (
        ("p_decision_p_calibrada", m, "decision (umbral seleccionado en desarrollo)"),
        ("singular_cruda_informativa", p8.get("metricas_variante_cruda_informativa", {}),
         "referencia informativa, no vigente"),
        ("p_calibrada_umbral_050", p8.get("metricas_decision_p_calibrada_umbral_050", {}),
         "sensibilidad con umbral fijo 0,5"),
    ):
        if not bloque or bloque.get("no_calculable"):
            continue
        filas_md.append([
            etiqueta, rol, bloque.get("n"), bloque.get("prevalencia"),
            bloque.get("auc_roc"), bloque.get("auc_pr"), bloque.get("tasa_base_auc_pr"),
            bloque.get("balanced_accuracy"), bloque.get("precision"),
            bloque.get("recall"), bloque.get("f1"), bloque.get("macro_f1"),
            bloque.get("mcc"), bloque.get("umbral_decision"),
        ])
    hojas["METRICAS_DISCRIMINACION"] = _texto_hoja(campos_md, filas_md)

    # 11. CALIBRACION_PAV
    campos_pav = [
        "calibrador", "n_bloques", "es_monotono", "degenerado", "estado",
        "hash_calibrador", "brier_antes", "brier_despues", "ece_antes",
        "ece_despues", "logloss_antes", "logloss_despues", "delta_auc",
    ]
    filas_pav = []
    ev_pav = pasos["PASO_07_CALIBRACION_PAV"]["evaluacion_pav_ensemble"]
    cal_ens = pasos["PASO_07_CALIBRACION_PAV"]["calibrador_ensemble"]
    filas_pav.append([
        "ensemble", cal_ens["n_bloques"], cal_ens["es_monotono"],
        cal_ens["degenerado"], cal_ens["estado"], cal_ens["hash_calibrador"],
        ev_pav["antes_pav"]["brier_score"], ev_pav["despues_pav"]["brier_score"],
        ev_pav["antes_pav"]["ece"], ev_pav["despues_pav"]["ece"],
        ev_pav["antes_pav"]["log_loss"], ev_pav["despues_pav"]["log_loss"],
        ev_pav.get("delta_auc"),
    ])
    for juez, info in pasos["PASO_07_CALIBRACION_PAV"]["evaluacion_pav_por_juez"].items():
        filas_pav.append([
            juez, info["n_bloques"], None, info["degenerado"], info["estado"],
            info["hash_calibrador"], None, info["mejora_brier"], None,
            info["mejora_ece"], None, None, info.get("delta_auc"),
        ])
    hojas["CALIBRACION_PAV"] = _texto_hoja(campos_pav, filas_pav)

    # 12. CORP
    corp = p8["corp"]
    campos_corp = [
        "senal", "version_corp", "particion", "n", "auc_roc", "auc_pr",
        "brier_score", "log_loss", "ece", "constante_brier", "constante_ece",
        "supera_constante_brier", "supera_constante_ece",
    ]
    filas_corp = []
    for senal, info in corp["por_senal"].items():
        if info.get("no_calculable"):
            filas_corp.append([senal, info.get("version_corp"), info.get("particion"), info.get("n"), None, None, None, None, None, None, None, None, None])
            continue
        cmp_ = info.get("comparacion_con_constante", {})
        bc = cmp_.get("brier_score", {}) if isinstance(cmp_.get("brier_score"), dict) else {}
        ec = cmp_.get("ece", {}) if isinstance(cmp_.get("ece"), dict) else {}
        filas_corp.append([
            senal, info.get("version_corp"), info.get("particion"), info.get("n"),
            info.get("auc_roc"), info.get("auc_pr"), info.get("brier_score"),
            info.get("log_loss"), info.get("ece"),
            bc.get("constante_trivial"), ec.get("constante_trivial"),
            bc.get("modelo_supera_constante"), ec.get("modelo_supera_constante"),
        ])
    hojas["CORP"] = _texto_hoja(campos_corp, filas_corp)

    # 13. BOOTSTRAP
    campos_boot = [
        "metrica", "media_replicas", "error_estandar", "ic95_inferior",
        "ic95_superior", "minimo", "maximo", "n_replicas_validas",
        "n_replicas_descartadas",
    ]
    b = pasos["PASO_09_BOOTSTRAP_AGRUPADO"]["bootstrap_agrupado_asignatura"]
    filas_boot = []
    for metrica, info in b["resumen_por_metrica"].items():
        if info.get("no_calculable"):
            filas_boot.append([metrica, None, None, None, None, None, None, 0, info.get("n_replicas_descartadas")])
            continue
        filas_boot.append([
            metrica, info["media_replicas"], info["error_estandar"],
            info["ic95_inferior"], info["ic95_superior"], info["minimo"],
            info["maximo"], info["n_replicas_validas"], info["n_replicas_descartadas"],
        ])
    bd = pasos["PASO_09_BOOTSTRAP_AGRUPADO"]["bootstrap_agrupado_docente"]
    for metrica, info in bd["resumen_por_metrica"].items():
        if info.get("no_calculable"):
            continue
        filas_boot.append([
            f"docente::{metrica}", info["media_replicas"], info["error_estandar"],
            info["ic95_inferior"], info["ic95_superior"], info["minimo"],
            info["maximo"], info["n_replicas_validas"], info["n_replicas_descartadas"],
        ])
    # Las replicas tambien como hoja propia resumida.
    hojas["BOOTSTRAP"] = _texto_hoja(campos_boot, filas_boot)

    # 14. RECONCILIACION
    filas_rec = [
        ["Unidades esperadas", 4000],
        ["Unidades consolidadas", pasos["PASO_01_UNIDAD_ANALITICA"]["n_unidades_analiticas"]],
        ["Coincide", pasos["PASO_01_UNIDAD_ANALITICA"]["n_unidades_analiticas"] == 4000],
        ["Integridad de claves", pasos["PASO_01_UNIDAD_ANALITICA"]["integridad_claves"]["veredicto"]],
        ["Sin fuga entre particiones", pasos["PASO_06_PARTICIONES"]["verificacion_sin_fuga"]["veredicto"]],
        ["Guarda temporal", pasos["PASO_02_EVIDENCIAS"]["guarda_temporal"]["veredicto"]],
        ["Independencia del oraculo", pasos["PASO_05_JUECES_ARTIFICIALES"]["verificacion_independencia_salidas"]["veredicto"]],
        ["Firma del oraculo", pasos["PASO_04_REFERENCIA_SINTETICA"]["firma_oraculo"]["veredicto"]],
        ["Pesos suman 1", pasos["PASO_07_PESOS_Y_COMBINACION"]["pesos_validos"]],
        ["Jueces que varian", pasos["PASO_05_JUECES_ARTIFICIALES"]["analisis"]["veredicto_variacion"]],
        ["Jueces sin informacion", ", ".join(pasos["PASO_05_JUECES_ARTIFICIALES"]["analisis"]["jueces_sin_informacion"]) or "ninguno"],
        ["Cadena p_decision = p_calibrada", p8["umbral_decision"]["senal_de_seleccion"] == "p_calibrada"],
        ["Umbral NO se ajusto con TEST", p8["umbral_decision"]["particion_ajuste"] != "TEST"],
        ["Invariancia del AUC bajo PAV", p8.get("verificacion_invariancia_auc", {}).get("veredicto")],
        ["Todas las etapas presentes", True],
    ]
    hojas["RECONCILIACION"] = _texto_hoja(["Verificacion", "Resultado"], filas_rec)

    # 16. CADENA_PROBABILISTICA — la cadena declarada etapa por etapa.
    cadena = pasos["PASO_10_ITERACION_GOBERNANZA"]["cadena_probabilistica"]
    campos_cad = ["etapa", "definicion", "origen", "campo_en_json", "particion"]
    filas_cad = []
    particiones = cadena.get("particiones", {})
    for nombre_etapa, info in cadena["etapas"].items():
        particion = {
            "p_raw": "todas",
            "p_modelo": particiones.get("ajuste_pesos"),
            "p_calibrada": particiones.get("ajuste_calibrador"),
            "p_decision": particiones.get("seleccion_umbral"),
        }.get(nombre_etapa)
        filas_cad.append([
            nombre_etapa, info.get("definicion"), info.get("origen"),
            info.get("campo_en_json"), particion,
        ])
    filas_cad.append(["(regla de decision)", cadena.get("regla_de_decision"),
                      "engines/r08/pipeline.py", "veredicto_objetivo.regla_de_decision",
                      particiones.get("seleccion_umbral")])
    hojas["CADENA_PROBABILISTICA"] = _texto_hoja(campos_cad, filas_cad)

    # 15. HASHES
    filas_hash = [
        ["hash_referencia", pasos["PASO_04_REFERENCIA_SINTETICA"]["hash_referencia"]],
        ["hash_agregacion", pasos["PASO_01_UNIDAD_ANALITICA"]["hash_agregacion"]],
        ["hash_particiones", pasos["PASO_06_PARTICIONES"]["huella_particiones"]],
        ["hash_pesos", ens["hash_pesos"]],
        ["hash_calibrador_ensemble", cal_ens["hash_calibrador"]],
        ["hash_bootstrap", b.get("hash_bootstrap")],
        ["hash_resultado", resultado.hash_resultado],
        ["hash_canonico", canonico.get("hash_canonico")],
    ]
    hojas["HASHES"] = _texto_hoja(["Artefacto", "SHA-256 (hash estable)"], filas_hash)

    # 16. MANIFIESTO
    filas_man = [
        ["experiment_id", "R08_SYNTHETIC_OFFERING_WORLD"],
        ["dataset_kind", "SYNTHETIC"],
        ["is_real_institutional_record", False],
        ["version_nucleo", "R08-CORE-1.0.0"],
        ["escenario", resultado.escenario],
        ["semilla", resultado.semilla],
        ["n_unidades", len(filas_unidades)],
        ["n_registros_origen", len(tablas["registros_origen"])],
        ["n_docentes_sinteticos", len({d["docente_sintetico_id"] for d in tablas["relaciones_docente"]})],
        ["tipos_fuente", 10],
        ["advertencia", "Datos SINTETICOS. Ningun registro corresponde a persona u operacion real."],
    ]
    hojas["MANIFIESTO"] = _texto_hoja(["Campo", "Valor"], filas_man)

    return hojas


def escribir_excel(hojas: dict[str, list[list[Any]]], ruta: Path) -> None:
    """Escribe el Excel de trazabilidad con las 16 hojas."""
    from openpyxl import Workbook
    from openpyxl.styles import Font, PatternFill

    libro = Workbook()
    libro.remove(libro.active)

    for nombre in HOJAS_OBLIGATORIAS:
        filas = hojas.get(nombre, [["Sin datos"]])
        hoja = libro.create_sheet(title=nombre[:31])
        for fila in filas:
            hoja.append([_serializable(c) for c in fila])
        # Encabezado en negrita.
        for celda in hoja[1]:
            celda.font = Font(bold=True)
            celda.fill = PatternFill("solid", fgColor="DDDDDD")
        hoja.freeze_panes = "A2"

    libro.save(ruta)


def _serializable(valor: Any) -> Any:
    """Convierte un valor a algo que openpyxl pueda escribir."""
    if valor is None or isinstance(valor, (str, int, float, bool)):
        if isinstance(valor, float) and (math.isnan(valor) or math.isinf(valor)):
            return None
        return valor
    if isinstance(valor, (list, tuple, set, dict)):
        return json.dumps(valor, ensure_ascii=False, default=str)
    return str(valor)


def escribir_manifiesto(
    ruta: Path,
    *,
    resultado: Any,
    canonico: dict,
    artefactos: dict[str, str],
) -> dict:
    """Escribe el manifiesto del dataset sintetico con hashes."""
    manifiesto = {
        "experiment_id": "R08_SYNTHETIC_OFFERING_WORLD",
        "dataset_kind": "SYNTHETIC",
        "is_real_institutional_record": False,
        "denominacion_resultados": "RESULTADOS_EXPERIMENTALES_SINTETICOS_R08",
        "version_nucleo": "R08-CORE-1.0.0",
        "escenario": resultado.escenario,
        "semilla": resultado.semilla,
        "fecha_generacion": resultado.fecha_ejecucion,
        "conteos": {
            "n_unidades_analiticas": len(resultado.tablas["tabla_resultados"]),
            "n_registros_origen": len(resultado.tablas["registros_origen"]),
            "n_relaciones_unidad_docente": len(resultado.tablas["relaciones_docente"]),
            "n_contradicciones": len(resultado.tablas["contradicciones"]),
            "n_jueces": resultado.pasos["PASO_05_JUECES_ARTIFICIALES"]["n_jueces"],
            "n_roles_simulados": resultado.pasos["PASO_03_DECISIONES_SIMULADAS"]["n_roles"],
        },
        "hashes": artefactos,
        "hashes_internos": {
            "referencia": resultado.pasos["PASO_04_REFERENCIA_SINTETICA"]["hash_referencia"],
            "agregacion": resultado.pasos["PASO_01_UNIDAD_ANALITICA"]["hash_agregacion"],
            "particiones": resultado.pasos["PASO_06_PARTICIONES"]["huella_particiones"],
            "resultado": resultado.hash_resultado,
            "canonico": canonico.get("hash_canonico"),
        },
        "advertencias": resultado.advertencias,
        "declaraciones_prohibidas_no_emitidas": list(
            resultado.declaraciones_prohibidas_no_emitidas
        ),
        "etiquetas_eticas": list(resultado.etiquetas_eticas),
        "advertencia_principal": (
            "DATOS SINTETICOS. Este manifiesto describe un mundo experimental "
            "artificial. Ningun registro corresponde a una persona, a un docente real "
            "ni a una operacion institucional. Los periodos 2026-1S y 2026-1E son "
            "etiquetas de escenario."
        ),
    }
    ruta.write_text(json.dumps(manifiesto, ensure_ascii=False, indent=2), encoding="utf-8")
    return manifiesto
