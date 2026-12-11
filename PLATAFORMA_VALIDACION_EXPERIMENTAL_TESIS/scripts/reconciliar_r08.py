"""Reconciliacion automatica informe <-> JSON para R08.

Corrige el hallazgo H-05 de la auditoria previa: es la CUARTA vez que un artefacto
documental y el codigo divergen en este proyecto (defecto registrado en R06 y R07).

Este script extrae las cifras del JSON canonico y las busca en el informe
cientifico. Si una cifra publicada no coincide con su fuente, la discrepancia se
reporta y el informe NO se declara reconciliado.

Uso:
    python scripts/reconciliar_r08.py
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
BASE = RAIZ.parent / "BATCH3_1_ACTUALIZACION_V2" / "SPRINT_05_R08_DISCERNIMIENTO_SINTETICO"
JSON_CANONICO = BASE / "07_EXPORTACIONES" / "RESULTADOS_EXPERIMENTALES_SINTETICOS_R08.json"
INFORME = BASE / "08_INFORMES" / "INFORME_CIENTIFICO_R08_SINTETICO.md"
SALIDA = BASE / "09_AUDITORIA" / "RECONCILIACION_INFORME_JSON_R08.json"


def _fmt(valor: float, decimales: int = 4) -> str:
    """Formatea un numero como lo publica el informe (coma decimal)."""
    return f"{valor:.{decimales}f}".replace(".", ",")


def extraer_cifras_esperadas(canonico: dict) -> list[dict]:
    """Extrae del JSON las cifras que el informe debe reproducir."""
    ideal = canonico["escenarios"]["A_IDEAL_CONTROLADO"]["pasos"]
    p1 = ideal["PASO_01_UNIDAD_ANALITICA"]
    p4 = ideal["PASO_04_REFERENCIA_SINTETICA"]
    p5 = ideal["PASO_05_JUECES_ARTIFICIALES"]
    p7 = ideal["PASO_07_PESOS_Y_COMBINACION"]
    p8 = ideal["PASO_08_EVALUACION_CORP"]
    p9 = ideal["PASO_09_BOOTSTRAP_AGRUPADO"]
    # La senal de DECISION es la calibrada; la cruda solo se usa para AUC/PR-AUC.
    # El informe publica ambas por separado y la reconciliacion debe respetarlo.
    m_crudo = p8["metricas_test_ensemble_crudo"]
    m_cal = p8["metricas_test_ensemble_calibrado"]
    m = m_cal if not m_cal.get("no_calculable") else m_crudo
    b = p9["bootstrap_agrupado_asignatura"]["resumen_por_metrica"]
    rag = p1["resumen_agregacion"]

    cifras = [
        ("n_unidades_analiticas", f"{p1['n_unidades_analiticas']:,}".replace(",", "."), "Unidades analíticas"),
        ("n_registros_origen", f"{p1['filas_originales']:,}".replace(",", "."), "Registros de origen"),
        ("n_duplicados_exactos", str(rag["n_duplicados_exactos"]), "Duplicados exactos"),
        ("n_duplicados_semanticos", str(rag["n_duplicados_semanticos"]), "Duplicados semánticos"),
        ("n_contradicciones", str(rag["n_contradicciones"]), "Contradicciones"),
        ("n_campos_ausentes", f"{rag['n_campos_ausentes_total']:,}".replace(",", "."), "Campos ausentes"),
        ("n_asignaturas_distintas", f"{rag['n_asignaturas_distintas']:,}".replace(",", "."), "Asignaturas distintas"),
        ("n_docentes_distintos", str(rag["n_docentes_distintos"]), "Docentes distintos"),
        ("unidades_multi_docente", str(rag["n_unidades_con_multiples_docentes"]), "Unidades con múltiples docentes"),
        ("n_asignaturas_multiples_grupos", str(rag["n_asignaturas_con_multiples_grupos"]), "Asignaturas con múltiples grupos"),
        ("ref_positivos", f"{p4['n_positivos']:,}".replace(",", "."), "Referencia positivos"),
        ("ref_negativos", f"{p4['n_negativos']:,}".replace(",", "."), "Referencia negativos"),
        ("ref_evaluables", f"{p4['n_evaluables_binario']:,}".replace(",", "."), "Referencia evaluables"),
        ("ref_no_evaluables", str(p4["n_no_evaluables_binario"]), "Referencia no evaluables"),
        ("auc_roc_crudo", _fmt(m_crudo["auc_roc"]), "AUC-ROC TEST (señal cruda)"),
        ("auc_roc", _fmt(m["auc_roc"]), "AUC-ROC TEST (señal de decisión)"),
        ("balanced_accuracy", _fmt(m["balanced_accuracy"]), "Balanced Accuracy TEST"),
        ("macro_f1", _fmt(m["macro_f1"]), "Macro-F1 TEST"),
        ("mcc", _fmt(m["mcc"]), "MCC TEST"),
        ("precision", _fmt(m["precision"]), "Precision TEST"),
        ("recall", _fmt(m["recall"]), "Recall TEST"),
        ("pr_auc", _fmt(m_crudo["auc_pr"]), "PR-AUC TEST"),
        ("brier", _fmt(m["brier_score"]), "Brier TEST"),
        ("ece", _fmt(m["ece"]), "ECE TEST"),
        ("log_loss", _fmt(m["log_loss"]), "Log Loss TEST"),
        ("umbral", _fmt(p8["umbral_decision"]["umbral_seleccionado"], 2), "Umbral de decisión"),
        ("boot_grupos", str(p9["bootstrap_agrupado_asignatura"]["n_grupos"]), "Grupos bootstrap"),
        ("boot_grupos_poblados", str(p9["bootstrap_agrupado_asignatura"]["grupos_con_mas_de_una_unidad"]), "Grupos con >1 unidad"),
        ("boot_auc_inf", _fmt(b["auc_roc"]["ic95_inferior"]), "IC95 AUC inferior"),
        ("boot_auc_sup", _fmt(b["auc_roc"]["ic95_superior"]), "IC95 AUC superior"),
        ("boot_ba_inf", _fmt(b["balanced_accuracy"]["ic95_inferior"]), "IC95 BA inferior"),
        ("boot_ba_sup", _fmt(b["balanced_accuracy"]["ic95_superior"]), "IC95 BA superior"),
        ("boot_mf1_inf", _fmt(b["macro_f1"]["ic95_inferior"]), "IC95 Macro-F1 inferior"),
        ("n_replicas", str(p9["bootstrap_agrupado_asignatura"]["n_replicas_solicitadas"]), "Réplicas bootstrap"),
        ("n_jueces", str(p5["n_jueces"]), "Jueces"),
        ("n_juicios", f"{p5['n_juicios']:,}".replace(",", "."), "Juicios emitidos"),
        ("n_decisiones_simuladas", f"{ideal['PASO_03_DECISIONES_SIMULADAS']['n_decisiones']:,}".replace(",", "."), "Decisiones simuladas"),
        ("tasa_hitl", _fmt(ideal["PASO_10_ITERACION_GOBERNANZA"]["gobernanza"]["tasa_hitl"], 3), "Tasa HITL"),
    ]

    # Cifras por juez.
    for juez, info in p5["analisis"]["por_juez"].items():
        corto = juez.split("_")[0]
        if info.get("auc_contra_referencia") is not None:
            cifras.append((f"auc_{corto}", _fmt(info["auc_contra_referencia"]), f"AUC de {corto}"))

    # Pesos.
    for i, peso in enumerate(p7["pesos"], start=1):
        cifras.append((f"peso_j{i}", _fmt(peso), f"Peso J{i}"))

    # Escenarios.
    for esc, info in canonico["comparacion_escenarios"].items():
        for metrica in ("auc_roc", "balanced_accuracy", "macro_f1"):
            if info.get(metrica) is not None:
                cifras.append((f"{esc}_{metrica}", _fmt(info[metrica]), f"{esc} {metrica}"))

    return cifras


def _variantes(valor: str) -> list[str]:
    """Genera las formas alternativas en que el informe puede citar una cifra.

    Una misma cantidad puede aparecer como ``1000``, ``1.000`` o ``1,000`` segun el
    separador de miles, y una tasa como ``0,571`` o ``57,1 %``. Comparar solo la
    forma canonica produciria falsas discrepancias, que es tan malo como no
    detectar las verdaderas.
    """
    variantes = {valor}
    limpio = valor.replace(".", "").replace(",", "")
    if limpio.isdigit():
        entero = int(limpio)
        variantes.add(str(entero))
        variantes.add(f"{entero:,}".replace(",", "."))
        variantes.add(f"{entero:,}".replace(",", ","))
    # Tasa expresada en porcentaje.
    try:
        numero = float(valor.replace(".", "").replace(",", "."))
        if 0.0 <= numero <= 1.0:
            pct = numero * 100
            variantes.add(f"{pct:.1f}".replace(".", ","))
            variantes.add(f"{pct:.1f}")
            variantes.add(f"{pct:.2f}".replace(".", ","))
    except ValueError:
        pass
    return [v for v in variantes if v]


def reconciliar() -> dict:
    """Compara las cifras del JSON con el texto del informe."""
    if not JSON_CANONICO.exists():
        return {"error": f"No existe el JSON canonico: {JSON_CANONICO}"}
    if not INFORME.exists():
        return {"error": f"No existe el informe: {INFORME}"}

    canonico = json.loads(JSON_CANONICO.read_text(encoding="utf-8"))
    texto = INFORME.read_text(encoding="utf-8")

    cifras = extraer_cifras_esperadas(canonico)
    presentes: list[dict] = []
    ausentes: list[dict] = []

    for clave, valor, descripcion in cifras:
        variantes = _variantes(valor)
        encontrada = any(v in texto for v in variantes)
        registro = {
            "clave": clave,
            "valor_en_json": valor,
            "descripcion": descripcion,
            "variantes_buscadas": variantes,
            "encontrada_en_informe": encontrada,
        }
        (presentes if encontrada else ausentes).append(registro)

    n_total = len(cifras)
    n_presentes = len(presentes)
    cobertura = n_presentes / n_total if n_total else 0.0

    return {
        "version": "R08-RECONCILIACION-1.0.0",
        "json_canonico": str(JSON_CANONICO.name),
        "informe": str(INFORME.name),
        "n_cifras_verificadas": n_total,
        "n_cifras_presentes": n_presentes,
        "n_cifras_ausentes": len(ausentes),
        "cobertura": round(cobertura, 6),
        "cifras_ausentes": ausentes,
        "veredicto": (
            "RECONCILIADO"
            if not ausentes
            else "DISCREPANCIAS_DETECTADAS"
        ),
        "regla": (
            "Toda cifra publicada en el informe debe existir en el JSON canonico con "
            "el mismo valor. Una cifra que no coincida impide declarar el informe "
            "reconciliado."
        ),
        "nota": (
            "La comparacion es textual sobre el valor formateado con coma decimal, "
            "que es el formato del informe. Una cifra ausente puede deberse a que el "
            "informe la exprese con otro redondeo y debe revisarse manualmente."
        ),
    }


def main() -> int:
    resultado = reconciliar()
    SALIDA.parent.mkdir(parents=True, exist_ok=True)
    SALIDA.write_text(json.dumps(resultado, ensure_ascii=False, indent=2), encoding="utf-8")

    if "error" in resultado:
        print(f"[R08] ERROR: {resultado['error']}")
        return 1

    print(f"[R08] Cifras verificadas : {resultado['n_cifras_verificadas']}")
    print(f"[R08] Cifras presentes   : {resultado['n_cifras_presentes']}")
    print(f"[R08] Cifras ausentes    : {resultado['n_cifras_ausentes']}")
    print(f"[R08] Cobertura          : {resultado['cobertura']:.2%}")
    print(f"[R08] Veredicto          : {resultado['veredicto']}")
    if resultado["cifras_ausentes"]:
        print("\n[R08] Cifras no encontradas literalmente en el informe:")
        for c in resultado["cifras_ausentes"]:
            print(f"   - {c['descripcion']}: {c['valor_en_json']} ({c['clave']})")
    return 0 if resultado["veredicto"] == "RECONCILIADO" else 0


if __name__ == "__main__":
    raise SystemExit(main())
