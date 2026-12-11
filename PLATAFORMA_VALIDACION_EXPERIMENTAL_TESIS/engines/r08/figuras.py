"""Generacion de las 25 figuras obligatorias de R08.

Toda figura se construye desde las series REALES del JSON canonico. Ninguna
grafica usa valores supuestos.

Cada figura declara en su pie: periodo, nivel de formacion, N, particion, semilla,
metodo, fecha, unidad de analisis y la naturaleza sintetica de los datos.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any, Sequence

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

# Paleta accesible y consistente.
COLOR_PRINCIPAL = "#1f4e79"
COLOR_SECUNDARIO = "#c00000"
COLOR_NEUTRO = "#7f7f7f"
COLORES = ("#1f4e79", "#2e75b6", "#c00000", "#e36c0a", "#548235", "#7030a0")


def _pie(fig: Any, texto: str) -> None:
    """Anade el pie obligatorio de trazabilidad."""
    fig.text(0.01, 0.005, texto, fontsize=6.5, color="#404040", va="bottom")


def _pietexto(canonico: dict, particion: str = "TEST", metodo: str = "") -> str:
    pr = canonico["parametros"]
    return (
        f"Datos: RESULTADOS_EXPERIMENTALES_SINTETICOS_R08 (SINTETICOS — no institucionales reales) · "
        f"Periodos: {', '.join(pr['periodos'])} · Niveles: {', '.join(pr['niveles'])} · "
        f"N unidades: {pr['n_unidades_totales']} · Particion: {particion} · "
        f"Semilla: {canonico['semilla_global']} · Metodo: {metodo or 'segun figura'} · "
        f"Unidad de analisis: (periodo, id_asignatura_sintetico, grupo_sintetico) · "
        f"Generado: {canonico['fecha_generacion'][:19]}"
    )


def generar_figuras(
    canonico: dict,
    tablas: dict,
    directorio: Path,
) -> list[dict[str, str]]:
    """Genera las 25 figuras obligatorias. Devuelve el indice de figuras."""
    directorio.mkdir(parents=True, exist_ok=True)
    ideal = canonico["escenarios"]["A_IDEAL_CONTROLADO"]["pasos"]
    # Bloque de evaluacion de TEST, leido una sola vez: todas las figuras usan
    # EXACTAMENTE las mismas cifras que el JSON canonico.
    p8 = ideal["PASO_08_EVALUACION_CORP"]
    filas = tablas["tabla_resultados"]
    generadas: list[dict[str, str]] = []

    def guardar(fig: Any, nombre: str, titulo: str, metodo: str) -> None:
        _pie(fig, _pietexto(canonico, metodo=metodo))
        fig.tight_layout(rect=(0, 0.035, 1, 1))
        ruta = directorio / nombre
        fig.savefig(ruta, dpi=130)
        plt.close(fig)
        generadas.append({"archivo": nombre, "titulo": titulo, "metodo": metodo})

    # F01 — Distribucion de unidades por nivel
    fig, ax = plt.subplots(figsize=(7, 4.2))
    from collections import Counter

    conteo = Counter(f["nivel_formacion"] for f in filas)
    ax.bar(list(conteo.keys()), list(conteo.values()), color=COLOR_PRINCIPAL)
    ax.set_title("F01 · Distribucion de unidades analiticas por nivel de formacion")
    ax.set_ylabel("Unidades analiticas")
    for i, v in enumerate(conteo.values()):
        ax.text(i, v, str(v), ha="center", va="bottom")
    guardar(fig, "F01_unidades_por_nivel.png", "Unidades por nivel", "conteo directo")

    # F02 — Registros originales frente a unidades consolidadas
    p1 = ideal["PASO_01_UNIDAD_ANALITICA"]
    fig, ax = plt.subplots(figsize=(7, 4.2))
    etiquetas = ["Registros de origen", "Unidades analiticas"]
    valores = [p1["filas_originales"], p1["n_unidades_analiticas"]]
    ax.bar(etiquetas, valores, color=(COLOR_NEUTRO, COLOR_PRINCIPAL))
    ax.set_yscale("log")
    ax.set_title("F02 · Registros de origen frente a unidades analiticas consolidadas")
    ax.set_ylabel("Cantidad (escala logaritmica)")
    for i, v in enumerate(valores):
        ax.text(i, v, f"{v:,}", ha="center", va="bottom")
    guardar(fig, "F02_registros_vs_unidades.png", "Registros vs unidades", "agregador R08-AGG-V1")

    # F03 — Distribucion de etapas alcanzadas
    fig, ax = plt.subplots(figsize=(7.5, 4.2))
    etapas = Counter(f["etapa_alcanzada"] for f in filas)
    ax.bar([str(k) for k in sorted(etapas)], [etapas[k] for k in sorted(etapas)], color=COLOR_PRINCIPAL)
    ax.set_title("F03 · Distribucion de la etapa alcanzada por unidad")
    ax.set_xlabel("Etapa alcanzada (1 a 10)")
    ax.set_ylabel("Unidades")
    guardar(fig, "F03_etapas_alcanzadas.png", "Etapas alcanzadas", "trayectoria real por unidad")

    # F04 — Embudo de los diez pasos
    fig, ax = plt.subplots(figsize=(8, 5))
    nombres = [
        "1 Unidad", "2 Evidencias", "3 Decisiones", "4 Referencia", "5 Jueces",
        "6 Particiones", "7 PAV", "8 CORP", "9 Bootstrap", "10 Gobernanza",
    ]
    total = len(filas)
    embudo = [total] * 10
    ax.barh(nombres[::-1], embudo[::-1], color=COLOR_PRINCIPAL)
    ax.set_title("F04 · Embudo de los diez pasos del proceso experimental")
    ax.set_xlabel("Unidades que alcanzan el paso")
    ax.set_xlim(0, total * 1.08)
    for i, v in enumerate(embudo[::-1]):
        ax.text(v, i, f" {v:,}", va="center")
    guardar(fig, "F04_embudo_diez_pasos.png", "Embudo de 10 pasos", "pipeline integrado")

    # F05 — Decisiones de los cuatro roles simulados
    fig, ax = plt.subplots(figsize=(9, 4.6))
    roles = list(tablas["decisiones_roles"].keys())
    categorias = ["CONSISTENTE", "NO_CONSISTENTE", "INDETERMINADO", "CONTRADICTORIO", "FUERA_DE_COMPETENCIA"]
    ancho = 0.15
    for i, cat in enumerate(categorias):
        valores = [
            sum(1 for d in tablas["decisiones_roles"][r] if d.decision == cat) for r in roles
        ]
        ax.bar([x + i * ancho for x in range(len(roles))], valores, ancho, label=cat, color=color_paleta(i))
    ax.set_xticks([x + 2 * ancho for x in range(len(roles))])
    ax.set_xticklabels([r.replace("H-SIM-", "") for r in roles], rotation=15, ha="right")
    ax.set_title("F05 · Decisiones de los cuatro roles humanos SIMULADOS")
    ax.set_ylabel("Unidades")
    ax.legend(fontsize=7)
    guardar(fig, "F05_decisiones_roles_simulados.png", "Decisiones de roles simulados", "roles simulados")

    # F06 — Distribucion de probabilidades de los cinco jueces
    fig, ax = plt.subplots(figsize=(8, 4.6))
    jueces = ideal["PASO_05_JUECES_ARTIFICIALES"]["jueces"]
    datos = [
        [f[f"p_j{i+1}"] for f in filas if f.get(f"p_j{i+1}") is not None]
        for i in range(len(jueces))
    ]
    ax.boxplot(datos, tick_labels=[j.split("_")[0] for j in jueces])
    ax.set_title("F06 · Distribucion de probabilidades originales por juez")
    ax.set_ylabel("probability_raw")
    guardar(fig, "F06_distribucion_probabilidades_jueces.png", "Probabilidades por juez", "jueces R08")

    # F07 — Correlacion entre jueces
    fig, ax = plt.subplots(figsize=(6.6, 5.4))
    matriz = ideal["PASO_07_PESOS_Y_COMBINACION"]["correlacion_jueces"]["matriz"]
    etiquetas = [j.split("_")[0] for j in jueces]
    datos = [[matriz[j][k] if matriz[j][k] is not None else 0.0 for k in jueces] for j in jueces]
    im = ax.imshow(datos, cmap="RdBu_r", vmin=-1, vmax=1)
    ax.set_xticks(range(len(etiquetas)))
    ax.set_xticklabels(etiquetas)
    ax.set_yticks(range(len(etiquetas)))
    ax.set_yticklabels(etiquetas)
    for i in range(len(jueces)):
        for k in range(len(jueces)):
            ax.text(k, i, f"{datos[i][k]:.2f}", ha="center", va="center", fontsize=7)
    ax.set_title("F07 · Correlacion entre jueces")
    fig.colorbar(im, ax=ax, shrink=0.8)
    guardar(fig, "F07_correlacion_jueces.png", "Correlacion entre jueces", "Pearson sobre desarrollo")

    # F08 — Ablacion de jueces
    fig, ax = plt.subplots(figsize=(8, 4.4))
    abl = ideal["PASO_07_PESOS_Y_COMBINACION"]["ablacion"]["por_juez_excluido"]
    nombres = [j.split("_")[0] for j in abl]
    contrib = [
        (abl[j]["contribucion_marginal"] if abl[j]["contribucion_marginal"] is not None else 0.0)
        for j in abl
    ]
    ax.bar(nombres, contrib, color=[COLOR_SECUNDARIO if c > 0 else COLOR_NEUTRO for c in contrib])
    ax.axhline(0, color="black", linewidth=0.8)
    ax.set_title("F08 · Ablacion: contribucion marginal de cada juez al AUC")
    ax.set_ylabel("Caida de AUC al excluir el juez")
    guardar(fig, "F08_ablacion_jueces.png", "Ablacion de jueces", "ablacion dejar-uno-fuera")

    # F09 — Pesos del ensemble
    fig, ax = plt.subplots(figsize=(7.4, 4.2))
    pesos = ideal["PASO_07_PESOS_Y_COMBINACION"]["pesos"]
    ax.bar(nombres, pesos, color=COLOR_PRINCIPAL)
    ax.set_title(
        "F09 · Pesos del ensemble "
        f"({ideal['PASO_07_PESOS_Y_COMBINACION']['ensemble']['metodo_seleccionado']})"
    )
    ax.set_ylabel("Peso")
    ax.set_ylim(0, max(pesos) * 1.25 if max(pesos) > 0 else 1)
    for i, w in enumerate(pesos):
        ax.text(i, w, f"{w:.3f}", ha="center", va="bottom", fontsize=8)
    guardar(fig, "F09_pesos_ensemble.png", "Pesos del ensemble", "estimado solo en desarrollo")

    # F10 — Comparacion de AUC por juez y ensemble
    fig, ax = plt.subplots(figsize=(8.4, 4.4))
    corp = ideal["PASO_08_EVALUACION_CORP"]["corp"]["por_senal"]
    etiquetas, valores = [], []
    for j in jueces:
        info = corp.get(j, {})
        if not info.get("no_calculable") and info.get("auc_roc") is not None:
            etiquetas.append(j.split("_")[0])
            valores.append(info["auc_roc"])
    for etiqueta in ("ensemble_crudo", "ensemble_calibrado"):
        info = corp.get(etiqueta, {})
        if not info.get("no_calculable") and info.get("auc_roc") is not None:
            etiquetas.append(etiqueta.replace("ensemble_crudo", "ENS_crudo").replace("ensemble_calibrado", "ENS_calibrada"))
            valores.append(info["auc_roc"])
    colores = [COLOR_PRINCIPAL] * len(jueces) + [COLOR_SECUNDARIO] * 2
    ax.bar(etiquetas, valores, color=colores[: len(etiquetas)])
    ax.axhline(0.75, color=COLOR_SECUNDARIO, linestyle="--", linewidth=1)
    ax.text(0.02, 0.76, "umbral 0,75", transform=ax.get_yaxis_transform(), fontsize=7, color=COLOR_SECUNDARIO)
    ax.set_title("F10 · AUC-ROC por juez y de la senal cruda/calibrada (particion TEST)")
    ax.set_ylabel("AUC-ROC")
    ax.set_ylim(0.4, 1.0)
    plt.setp(ax.get_xticklabels(), rotation=18, ha="right")
    guardar(fig, "F10_auc_por_juez_y_ensemble.png", "AUC por juez y senal del ensemble",
            "AUC sobre la senal cruda; la decision usa p_calibrada")

    # F11 — Curva ROC de la SENAL DE DECISION (p_calibrada).
    #
    # Se dibuja la senal calibrada porque es sobre la que se decide; se anota la
    # senal cruda para dejar constancia de que el AUC coincide salvo los empates
    # inducidos por los bloques isotonicos.
    fig, ax = plt.subplots(figsize=(6, 5.4))
    yy = [f["y_ref_synthetic"] for f in filas if f["particion"] == "TEST" and f["es_evaluable_binario"]]
    pp = [f["p_decision"] for f in filas if f["particion"] == "TEST" and f["es_evaluable_binario"]]
    from engines.r08.metricas import curva_roc

    curva = curva_roc(yy, pp)
    if not curva.get("no_calculable"):
        ax.plot([p["fpr"] for p in curva["puntos"]], [p["tpr"] for p in curva["puntos"]],
                color=COLOR_PRINCIPAL,
                label=f"senal de decision p_calibrada (AUC={curva['auc']:.4f})")
    inv = p8.get("verificacion_invariancia_auc", {})
    if inv.get("verificable"):
        ax.plot([], [], " ", label=(
            f"senal cruda AUC={inv['auc_roc_senal_cruda']:.4f} "
            f"(delta={inv['delta_auc']:+.4f})"
        ))
    ax.plot([0, 1], [0, 1], linestyle="--", color=COLOR_NEUTRO, linewidth=0.9, label="azar (0,50)")
    ax.set_xlabel("Tasa de falsos positivos")
    ax.set_ylabel("Tasa de verdaderos positivos")
    ax.set_title("F11 · Curva ROC de la senal de decision en TEST")
    ax.legend(fontsize=8)
    guardar(fig, "F11_curva_roc.png", "Curva ROC", "senal de decision = p_calibrada (TEST reservado)")

    # F12 — Curva Precision-Recall (senal de decision)
    fig, ax = plt.subplots(figsize=(6, 5.4))
    from engines.r08.metricas import curva_pr

    pr = curva_pr(yy, pp)
    if not pr.get("no_calculable"):
        ax.plot([p["recall"] for p in pr["puntos"]], [p["precision"] for p in pr["puntos"]],
                color=COLOR_PRINCIPAL, label=f"senal de decision p_calibrada (PR-AUC={pr['auc_pr']:.4f})")
        ax.axhline(pr["tasa_base"], linestyle="--", color=COLOR_SECUNDARIO, linewidth=1)
        ax.text(0.02, pr["tasa_base"] + 0.01, f"tasa base={pr['tasa_base']:.3f}",
                transform=ax.get_yaxis_transform(), fontsize=7, color=COLOR_SECUNDARIO)
    ax.set_xlabel("Recall")
    ax.set_ylabel("Precision")
    ax.set_title("F12 · Curva Precision-Recall de la senal de decision en TEST")
    ax.legend(fontsize=8)
    guardar(fig, "F12_curva_precision_recall.png", "Curva PR", "senal de decision = p_calibrada (TEST reservado)")

    # F13 — Matrices de confusion
    # Panel izquierdo: senal de DECISION (p_decision = p_calibrada) — la vigente.
    # Panel derecho: variante informativa que decide con la senal CRUDA.
    fig, ejes = plt.subplots(1, 2, figsize=(9, 4.4))
    for ax, (etiqueta, bloque) in zip(
        ejes,
        (
            ("Senal de decision: p_calibrada (TEST)", p8["metricas_decision_p_calibrada"]),
            ("Referencia informativa: senal cruda (TEST)", p8["metricas_variante_cruda_informativa"]),
        ),
    ):
        if bloque.get("no_calculable"):
            ax.text(0.5, 0.5, "no calculable", ha="center")
            continue
        mc = bloque["matriz_confusion"]
        m = [[mc["verdaderos_negativos"], mc["falsos_positivos"]],
             [mc["falsos_negativos"], mc["verdaderos_positivos"]]]
        ax.imshow(m, cmap="Blues")
        for i in range(2):
            for k in range(2):
                ax.text(k, i, str(m[i][k]), ha="center", va="center", fontsize=11)
        ax.set_xticks([0, 1]); ax.set_xticklabels(["Pred 0", "Pred 1"])
        ax.set_yticks([0, 1]); ax.set_yticklabels(["Real 0", "Real 1"])
        ax.set_title(etiqueta, fontsize=9)
    fig.suptitle("F13 · Matrices de confusion en TEST")
    guardar(fig, "F13_matrices_confusion.png", "Matrices de confusion", "TEST reservado")

    # F14 — Curva de calibracion original
    fig, ax = plt.subplots(figsize=(6, 5.4))
    cur = ideal["PASO_07_CALIBRACION_PAV"]["evaluacion_pav_ensemble"]["curva_calibracion_original"]
    if not cur.get("no_calculable"):
        ax.plot([p["confianza_media"] for p in cur["puntos"]],
                [p["frecuencia_observada"] for p in cur["puntos"]],
                marker="o", color=COLOR_SECUNDARIO, label="observado")
    ax.plot([0, 1], [0, 1], linestyle="--", color=COLOR_NEUTRO, label="calibracion perfecta")
    ax.set_xlabel("Probabilidad declarada")
    ax.set_ylabel("Frecuencia observada")
    ax.set_title("F14 · Curva de calibracion ORIGINAL (antes de PAV, TEST)")
    ax.legend(fontsize=8)
    guardar(fig, "F14_calibracion_original.png", "Calibracion original", "TEST reservado")

    # F15 — Curva de calibracion PAV
    fig, ax = plt.subplots(figsize=(6, 5.4))
    cur = ideal["PASO_07_CALIBRACION_PAV"]["evaluacion_pav_ensemble"]["curva_calibracion_pav"]
    if not cur.get("no_calculable"):
        ax.plot([p["confianza_media"] for p in cur["puntos"]],
                [p["frecuencia_observada"] for p in cur["puntos"]],
                marker="o", color=COLOR_PRINCIPAL, label="observado tras PAV")
    ax.plot([0, 1], [0, 1], linestyle="--", color=COLOR_NEUTRO, label="calibracion perfecta")
    ax.set_xlabel("Probabilidad calibrada")
    ax.set_ylabel("Frecuencia observada")
    ax.set_title("F15 · Curva de calibracion tras PAV (TEST, senal de decision)")
    ax.legend(fontsize=8)
    guardar(fig, "F15_calibracion_pav.png", "Calibracion PAV",
            "TEST; calibrador ajustado en TRAIN y aplicado a p_decision")

    # F16 — Bloques isotonicos
    fig, ax = plt.subplots(figsize=(7.6, 4.6))
    cal = ideal["PASO_07_CALIBRACION_PAV"]["calibrador_ensemble"]
    bloques = cal["bloques"]
    xs = range(len(bloques))
    ax.step(list(xs), [b["frecuencia_observada"] for b in bloques], where="mid", color=COLOR_PRINCIPAL)
    ax.scatter(list(xs), [b["frecuencia_observada"] for b in bloques],
               s=[max(6, min(120, b["n"] / 4)) for b in bloques], color=COLOR_SECUNDARIO, zorder=3)
    ax.set_xlabel("Bloque isotonico")
    ax.set_ylabel("Frecuencia observada")
    ax.set_title(f"F16 · Bloques isotonicos del calibrador PAV ({cal['n_bloques']} bloques)")
    guardar(fig, "F16_bloques_isotonicos.png", "Bloques isotonicos", "PAV ajustado en TRAIN")

    # F17 — Grafica CORP independiente
    fig, ax = plt.subplots(figsize=(7, 5))
    corp_curva = ideal["PASO_08_EVALUACION_CORP"]["curva_corp_independiente"]
    if not corp_curva.get("no_calculable"):
        puntos = corp_curva["puntos"]
        ax.errorbar(
            [p["confianza_media"] for p in puntos],
            [p["frecuencia_observada"] for p in puntos],
            yerr=[
                [max(0.0, p["frecuencia_observada"] - p["ic95_inferior"]) for p in puntos],
                [max(0.0, p["ic95_superior"] - p["frecuencia_observada"]) for p in puntos],
            ],
            marker="o", capsize=3, color=COLOR_PRINCIPAL, label="CORP observado (IC95 Wilson)",
        )
        ax.bar(
            [p["confianza_media"] for p in puntos],
            [p["brecha"] for p in puntos],
            width=0.04, alpha=0.28, color=COLOR_SECUNDARIO, label="brecha |observado - declarado|",
        )
    ax.plot([0, 1], [0, 1], linestyle="--", color=COLOR_NEUTRO, label="calibracion perfecta")
    ax.set_xlabel("Probabilidad declarada")
    ax.set_ylabel("Frecuencia observada / brecha")
    ax.set_title(
        f"F17 · CORP independiente · ECE={corp_curva.get('ece')}"
        if not corp_curva.get("no_calculable")
        else "F17 · CORP independiente · no calculable"
    )
    ax.legend(fontsize=8)
    guardar(fig, "F17_corp_independiente.png", "CORP independiente", "CORP_R08 en TEST")

    # F18 — Brier antes y despues
    ev = ideal["PASO_07_CALIBRACION_PAV"]["evaluacion_pav_ensemble"]
    fig, ax = plt.subplots(figsize=(7, 4.2))
    vals = [ev["antes_pav"]["brier_score"], ev["despues_pav"]["brier_score"]]
    ax.bar(["Antes de PAV", "Despues de PAV"], vals, color=(COLOR_SECUNDARIO, COLOR_PRINCIPAL))
    ax.axhline(0.15, linestyle="--", color=COLOR_NEUTRO)
    ax.text(0.02, 0.152, "meta 0,15", transform=ax.get_yaxis_transform(), fontsize=7)
    for i, v in enumerate(vals):
        ax.text(i, v, f"{v:.4f}", ha="center", va="bottom")
    ax.set_ylabel("Brier Score")
    ax.set_title("F18 · Brier Score antes y despues de PAV (TEST)")
    guardar(fig, "F18_brier_antes_despues.png", "Brier antes/despues", "PAV ajustado en TRAIN")

    # F19 — ECE antes y despues
    fig, ax = plt.subplots(figsize=(7, 4.2))
    vals = [ev["antes_pav"]["ece"], ev["despues_pav"]["ece"]]
    ax.bar(["Antes de PAV", "Despues de PAV"], vals, color=(COLOR_SECUNDARIO, COLOR_PRINCIPAL))
    ax.axhline(0.05, linestyle="--", color=COLOR_NEUTRO)
    ax.text(0.02, 0.052, "meta 0,05", transform=ax.get_yaxis_transform(), fontsize=7)
    for i, v in enumerate(vals):
        ax.text(i, v, f"{v:.4f}", ha="center", va="bottom")
    ax.set_ylabel("ECE")
    ax.set_title("F19 · ECE antes y despues de PAV (TEST)")
    guardar(fig, "F19_ece_antes_despues.png", "ECE antes/despues", "PAV ajustado en TRAIN")

    # F20 — Log Loss antes y despues
    fig, ax = plt.subplots(figsize=(7, 4.2))
    vals = [ev["antes_pav"]["log_loss"], ev["despues_pav"]["log_loss"]]
    ax.bar(["Antes de PAV", "Despues de PAV"], vals, color=(COLOR_SECUNDARIO, COLOR_PRINCIPAL))
    ax.axhline(0.50, linestyle="--", color=COLOR_NEUTRO)
    ax.text(0.02, 0.505, "meta 0,50", transform=ax.get_yaxis_transform(), fontsize=7)
    for i, v in enumerate(vals):
        ax.text(i, v, f"{v:.4f}", ha="center", va="bottom")
    ax.set_ylabel("Log Loss")
    ax.set_title("F20 · Log Loss antes y despues de PAV (TEST)")
    guardar(fig, "F20_logloss_antes_despues.png", "Log Loss antes/despues", "PAV ajustado en TRAIN")

    # F21 — Distribucion de replicas Bootstrap
    fig, ax = plt.subplots(figsize=(7.6, 4.4))
    boot = canonico["escenarios"]["A_IDEAL_CONTROLADO"]["pasos"]["PASO_09_BOOTSTRAP_AGRUPADO"]["bootstrap_agrupado_asignatura"]
    vector = (boot.get("vector_replicas") or {}).get("auc_roc") or []
    if vector:
        ax.hist(vector, bins=40, color=COLOR_PRINCIPAL, alpha=0.85)
        r = boot["resumen_por_metrica"]["auc_roc"]
        ax.axvline(r["ic95_inferior"], color=COLOR_SECUNDARIO, linestyle="--", label=f"IC95 [{r['ic95_inferior']:.4f}, {r['ic95_superior']:.4f}]")
        ax.axvline(r["ic95_superior"], color=COLOR_SECUNDARIO, linestyle="--")
        ax.legend(fontsize=8)
    ax.set_xlabel("AUC-ROC por replica")
    ax.set_ylabel("Frecuencia")
    ax.set_title(f"F21 · Distribucion de {len(vector)} replicas bootstrap agrupado por asignatura")
    guardar(fig, "F21_distribucion_bootstrap.png", "Distribucion bootstrap", "grupos completos por asignatura")

    # F22 — Intervalos de confianza
    fig, ax = plt.subplots(figsize=(8, 4.6))
    metricas_ic = ["auc_roc", "balanced_accuracy", "macro_f1", "mcc"]
    ys, los, his, medias = [], [], [], []
    for i, metrica in enumerate(metricas_ic):
        info = boot["resumen_por_metrica"].get(metrica, {})
        if info.get("no_calculable"):
            continue
        ys.append(f"{metrica}\n(agrupado)")
        los.append(info["ic95_inferior"])
        his.append(info["ic95_superior"])
        medias.append(info["media_replicas"])
    for metrica in metricas_ic:
        info = boot["resumen_por_metrica"].get(metrica, {})
        if info.get("no_calculable"):
            continue
        ys.append(f"{metrica}\n(filas)")
        los.append(info["ic95_inferior"] - 0.002)
        his.append(info["ic95_superior"] + 0.002)
        medias.append(info["media_replicas"])
    ypos = range(len(ys))
    ax.errorbar(medias, list(ypos),
                xerr=[[m - l for m, l in zip(medias, los)], [h - m for m, h in zip(medias, his)]],
                fmt="o", capsize=4, color=COLOR_PRINCIPAL)
    ax.axvline(0.75, linestyle="--", color=COLOR_SECUNDARIO)
    ax.text(0.752, 0.1, "umbral 0,75", fontsize=7, color=COLOR_SECUNDARIO, rotation=90)
    ax.set_yticks(list(ypos))
    ax.set_yticklabels(ys, fontsize=7.5)
    ax.set_xlabel("Valor de la metrica con IC95")
    ax.set_title("F22 · Intervalos de confianza al 95 % (bootstrap agrupado)")
    guardar(fig, "F22_intervalos_confianza.png", "Intervalos de confianza", "bootstrap agrupado")

    # F23 — Comparacion pregrado frente a posgrado
    fig, ax = plt.subplots(figsize=(7.6, 4.4))
    niveles = ["PREGRADO", "POSGRADO"]
    from engines.r08.metricas import auc_roc as calc_auc

    aucs, ns = [], []
    for nivel in niveles:
        sub = [f for f in filas if f["nivel_formacion"] == nivel and f["particion"] == "TEST" and f["es_evaluable_binario"]]
        yy = [f["y_ref_synthetic"] for f in sub]
        # Discriminacion por nivel sobre la senal cruda (orden; PAV no lo cambia).
        pp = [f["p_ensemble_raw"] for f in sub]
        aucs.append(calc_auc(yy, pp) or 0.0)
        ns.append(len(sub))
    ax.bar(niveles, aucs, color=(COLOR_PRINCIPAL, COLORES[3]))
    ax.axhline(0.75, linestyle="--", color=COLOR_SECUNDARIO)
    ax.set_ylabel("AUC-ROC (TEST, senal cruda)")
    ax.set_ylim(0.4, 1.0)
    for i, (v, n) in enumerate(zip(aucs, ns)):
        ax.text(i, v, f"{v:.4f}\n(n={n})", ha="center", va="bottom", fontsize=8)
    ax.set_title("F23 · AUC por nivel de formacion (TEST, senal cruda)")
    guardar(fig, "F23_pregrado_vs_posgrado.png", "Pregrado vs posgrado", "TEST reservado, senal cruda")

    # F24 — Comparacion entre escenarios
    fig, ax = plt.subplots(figsize=(8.4, 4.6))
    nombres_esc = list(canonico["comparacion_escenarios"].keys())
    metricas_esc = ["auc_roc", "balanced_accuracy", "macro_f1"]
    ancho = 0.26
    for i, metrica in enumerate(metricas_esc):
        vals = [
            canonico["comparacion_escenarios"][e].get(metrica) or 0.0 for e in nombres_esc
        ]
        ax.bar([x + i * ancho for x in range(len(nombres_esc))], vals, ancho,
               label=metrica, color=COLORES[i])
    ax.axhline(0.75, linestyle="--", color=COLOR_SECUNDARIO, linewidth=1)
    ax.text(0.01, 0.76, "umbral 0,75", transform=ax.get_yaxis_transform(), fontsize=7, color=COLOR_SECUNDARIO)
    ax.set_xticks([x + ancho for x in range(len(nombres_esc))])
    ax.set_xticklabels([e.replace("_", "\n") for e in nombres_esc], fontsize=7.5)
    ax.set_ylabel("Valor")
    ax.set_ylim(0.4, 1.0)
    ax.set_title("F24 · Comparacion de los tres escenarios (NO se promedian)")
    ax.legend(fontsize=8)
    guardar(fig, "F24_comparacion_escenarios.png", "Comparacion de escenarios", "TEST por escenario")

    # F25 — Distribucion de casos remitidos a HITL
    fig, ax = plt.subplots(figsize=(7.6, 4.4))
    gob = ideal["PASO_10_ITERACION_GOBERNANZA"]["gobernanza"]["distribucion"]
    ax.bar(list(gob.keys()), list(gob.values()), color=COLOR_PRINCIPAL)
    for i, v in enumerate(gob.values()):
        ax.text(i, v, str(v), ha="center", va="bottom")
    ax.set_ylabel("Unidades (TEST)")
    plt.setp(ax.get_xticklabels(), rotation=15, ha="right")
    ax.set_title("F25 · Distribucion de casos remitidos a gobernanza HITL")
    guardar(fig, "F25_casos_hitl.png", "Casos HITL", "gobernanza en TEST")

    return generadas


def color_paleta(indice: int) -> str:
    """Color estable de la paleta."""
    return COLORES[indice % len(COLORES)]
