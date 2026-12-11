"""Genera las figuras verificables de R07 desde el JSON de ejecucion.

Reglas que este script respeta:

1. Toda serie graficada proviene del JSON de ejecucion regenerado. No se inventa
   ninguna serie para completar una figura.
2. Si una figura no puede construirse con las series disponibles, NO se genera y
   se registra el motivo en `datos_graficas.json`.
3. Cada figura declara la clave JSON exacta de la que procede.

Escribe unicamente en 06_GRAFICAS.
"""

from __future__ import annotations

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

SPRINT = Path(
    r"D:\Proyectos\TesisGradosAutonomiaAgentesInteligenciaArtificial_V9"
    r"\BATCH3_1_ACTUALIZACION_V2\SPRINT_04_R07_DISCRIMINACION_AVANZADA"
)
REGEN = SPRINT / "07_EXPORTACIONES" / "_regen"
GRAF = SPRINT / "06_GRAFICAS"
PERIODOS = ("2026-1S", "2026-1E")

AZUL, ROJO, VERDE, GRIS, NARANJA = "#1f4e79", "#c00000", "#2e7d32", "#7f7f7f", "#e07b00"

plt.rcParams.update({
    "figure.dpi": 130,
    "savefig.dpi": 130,
    "font.size": 9.5,
    "axes.grid": True,
    "grid.alpha": 0.3,
    "axes.axisbelow": True,
    "figure.autolayout": True,
})


def cargar(periodo: str) -> dict:
    nombre = periodo.replace("-", "_")
    return json.loads(
        (REGEN / f"R07_{nombre}" / f"RESULTADO_R07_{nombre}.json").read_text("utf-8")
    )


def pie(titulo: str, sub: str = ""):
    fig = plt.figure()
    fig.suptitle(titulo, fontsize=11, fontweight="bold")
    if sub:
        fig.text(0.5, 0.925, sub, ha="center", fontsize=8, color="#444444")
    return fig


# ---------------------------------------------------------------------------
# F01 — Comparacion de estrategias (barras horizontales)
# ---------------------------------------------------------------------------
def fig_comparacion_estrategias(j: dict, periodo: str, figuras: list, no_generadas: list):
    comp = j["escenario_a"]["pasos"]["PASO_07_DISCRIMINADOR"]["comparacion_estrategias"]
    res = comp["resultados"]
    nombres = list(res.keys())
    medias = [res[n].get("auc_medio") for n in nombres]
    desvs = [res[n].get("auc_desviacion") or 0.0 for n in nombres]
    sel = comp.get("estrategia_seleccionada")

    if all(v is None for v in medias):
        no_generadas.append({
            "figura": f"F01_comparacion_estrategias_{periodo}",
            "motivo": "comparacion_estrategias.resultados no contiene auc_medio calculable.",
        })
        return

    fig = pie(
        f"Comparacion de estrategias de discriminacion — {periodo}",
        "Fuente: PASO_07_DISCRIMINADOR.comparacion_estrategias · barras de error = auc_desviacion",
    )
    ax = fig.add_subplot(111)
    y = np.arange(len(nombres))
    vals = [0.0 if v is None else v for v in medias]
    cols = [VERDE if n == sel else AZUL for n in nombres]
    ax.barh(y, vals, xerr=desvs, color=cols, alpha=0.85, capsize=3, edgecolor="white")
    ax.set_yticks(y, [n.replace("_", " ") for n in nombres])
    ax.set_xlim(0, 1.08)
    ax.set_xlabel("AUC medio en validacion cruzada (datos de desarrollo)")
    ax.axvline(0.5, color=ROJO, ls="--", lw=1, label="Azar (0,500)")
    for i, v in enumerate(vals):
        ax.text(min(v + 0.015, 1.02), i, f"{v:.3f}", va="center", fontsize=8.5)
    ax.legend(loc="lower right", fontsize=8)
    ax.set_title(
        f"Seleccionada: {sel}  (la seleccion usa SOLO TRAIN+VALIDATION; el ciego no participa)",
        fontsize=8.5, color="#333333",
    )
    ruta = GRAF / f"R07_{periodo.replace('-', '_')}" / f"F01_comparacion_estrategias_{periodo}.png"
    fig.savefig(ruta, bbox_inches="tight")
    plt.close(fig)
    figuras.append({
        "archivo": ruta.name, "periodo": periodo,
        "titulo": "Comparacion de estrategias de discriminacion",
        "fuente_json": "escenario_a.pasos.PASO_07_DISCRIMINADOR.comparacion_estrategias.resultados[*].auc_medio",
    })


# ---------------------------------------------------------------------------
# F02 — Curva de calibracion desde detalle_ece
# ---------------------------------------------------------------------------
def fig_calibracion(j: dict, periodo: str, figuras: list, no_generadas: list):
    ev = j["escenario_a"]["pasos"]["PASO_08_EVALUACION"]["evaluacion"]
    sel = ev.get("estrategia_seleccionada")
    flujos = []
    for nombre, d in ev["tabla_desarrollo"]["resultados"].items():
        bins = (d.get("calibracion") or {}).get("detalle_ece") or []
        pts = [
            (b["confianza_media"], b["frecuencia_observada"], b["n"])
            for b in bins
            if b.get("confianza_media") is not None and b.get("frecuencia_observada") is not None
        ]
        if pts:
            flujos.append((nombre, pts))

    if not flujos:
        no_generadas.append({
            "figura": f"F02_calibracion_{periodo}",
            "motivo": "Ningun flujo de tabla_desarrollo aporta bloques con "
                      "confianza_media y frecuencia_observada no nulas (detalle_ece vacio).",
        })
        return

    fig = pie(
        f"Curva de calibracion por bloques (desarrollo) — {periodo}",
        "Fuente: PASO_08_EVALUACION.evaluacion.tabla_desarrollo.resultados[*].calibracion.detalle_ece "
        "· tamano del marcador proporcional a n del bloque",
    )
    ax = fig.add_subplot(111)
    ax.plot([0, 1], [0, 1], ls="--", color=GRIS, lw=1, label="Calibracion perfecta")
    for i, (nombre, pts) in enumerate(flujos):
        xs = [p[0] for p in pts]
        ys = [p[1] for p in pts]
        ns = [p[2] for p in pts]
        col = [AZUL, NARANJA, VERDE, ROJO][i % 4]
        ax.plot(xs, ys, "-o", color=col, lw=1.4, ms=0,
                label=nombre.replace("_", " "), alpha=0.9)
        ax.scatter(xs, ys, s=[max(18, min(190, n * 5.5)) for n in ns],
                   color=col, alpha=0.55, edgecolor="white", zorder=3)
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1.02)
    ax.set_xlabel("Confianza media declarada por el modelo")
    ax.set_ylabel("Frecuencia observada de la referencia")
    ax.legend(loc="upper left", fontsize=8)
    ax.set_title(
        f"Estrategia seleccionada: {sel} · ECE en desarrollo = "
        f"{ev['tabla_desarrollo']['resultados'][sel]['calibracion']['ece']:.4f}",
        fontsize=8.5, color="#333333",
    )
    ruta = GRAF / f"R07_{periodo.replace('-', '_')}" / f"F02_calibracion_{periodo}.png"
    fig.savefig(ruta, bbox_inches="tight")
    plt.close(fig)
    figuras.append({
        "archivo": ruta.name, "periodo": periodo,
        "titulo": "Curva de calibracion por bloques (desarrollo)",
        "fuente_json": "escenario_a.pasos.PASO_08_EVALUACION.evaluacion.tabla_desarrollo.resultados[*].calibracion.detalle_ece",
    })


# ---------------------------------------------------------------------------
# F03 — Bootstrap: filas frente a grupos por asignatura
# ---------------------------------------------------------------------------
def fig_bootstrap(periodo: str, figuras: list, no_generadas: list):
    ruta_b = REGEN / "bootstrap_agrupado.json"
    if not ruta_b.exists():
        no_generadas.append({
            "figura": f"F03_bootstrap_{periodo}",
            "motivo": "No existe bootstrap_agrupado.json (calculo agrupado no ejecutado).",
        })
        return
    b = json.loads(ruta_b.read_text("utf-8"))
    if periodo not in b:
        no_generadas.append({
            "figura": f"F03_bootstrap_{periodo}",
            "motivo": f"bootstrap_agrupado.json no contiene el periodo {periodo}.",
        })
        return

    d = b[periodo]["bootstrap"]
    filas_ic = d["filas"]["intervalo"]
    grp_ic = d["grupos"]["intervalo"]

    fig = pie(
        f"Bootstrap del AUC: remuestreo por filas frente a grupos — {periodo}",
        "Fuente: PASO_09_INCERTIDUMBRE (filas) y recalculo agrupado por id_asignatura · "
        "el JSON NO publica las replicas, solo el resumen del intervalo",
    )
    ax = fig.add_subplot(111)
    filas = [
        (
            f"Por filas (publicado en el JSON)\n"
            f"1 grupo de remuestreo · {d['n_unidades_desarrollo']} unidades de desarrollo",
            filas_ic, d["filas"].get("error_estandar"), AZUL,
        ),
        (
            f"Por grupos id_asignatura (recalculado aqui)\n"
            f"{d['n_grupos']} grupos · {d['n_unidades_desarrollo']} unidades de desarrollo",
            grp_ic, d["grupos"].get("error_estandar"), VERDE,
        ),
    ]
    ys = [1.0, 0.0]
    for yv, (etq, ic, ee, col) in zip(ys, filas):
        lo, hi = float(ic[0]), float(ic[1])
        ax.plot([lo, hi], [yv, yv], "-", color=col, lw=8, alpha=0.75, solid_capstyle="round")
        for xv in (lo, hi):
            ax.plot([xv], [yv], "o", color=col, ms=7, zorder=3)
        ax.text(1.0, yv + 0.24, f"IC95 [{lo:.4f}, {hi:.4f}]  ·  EE = {ee:.6f}",
                ha="right", fontsize=8.5, color="#222222")
        ax.text(0.9, yv - 0.30, etq, ha="left", va="center", fontsize=8, color="#222222")
    ax.set_ylim(-0.75, 1.62)
    ax.set_xlim(0.9, 1.005)
    ax.set_yticks([])
    ax.set_xlabel("AUC")
    pun = float(d["filas"]["estimacion_puntual"])
    ax.axvline(pun, color=ROJO, ls="--", lw=1, label=f"Estimacion puntual ({pun:.4f})")
    ax.legend(loc="lower left", fontsize=8)
    ax.set_title(
        "El JSON declara metodo_remuestreo='filas' pero etiqueta unidad_remuestreo="
        "'unidad analitica (no fila)': las dos etiquetas se contradicen.",
        fontsize=8, color="#8a1a1a",
    )
    ruta = GRAF / f"R07_{periodo.replace('-', '_')}" / f"F03_bootstrap_{periodo}.png"
    fig.savefig(ruta, bbox_inches="tight")
    plt.close(fig)
    figuras.append({
        "archivo": ruta.name, "periodo": periodo,
        "titulo": "Bootstrap del AUC: filas frente a grupos por id_asignatura",
        "fuente_json": "escenario_a.pasos.PASO_09_INCERTIDUMBRE.bootstrap_auc_desarrollo + recalculo agrupado",
    })


# ---------------------------------------------------------------------------
# F04 — Rendimiento por particion y por flujo de referencia
# ---------------------------------------------------------------------------
def fig_rendimiento_particiones(j: dict, periodo: str, figuras: list, no_generadas: list):
    ev = j["escenario_a"]["pasos"]["PASO_08_EVALUACION"]["evaluacion"]
    bloques = [("Desarrollo (n=%d)" % ev["tabla_desarrollo"]["n"], ev["tabla_desarrollo"])]
    tt = ev.get("tabla_test") or {}
    if "resultados" in tt:
        bloques.append((f"TEST ciego (n={tt['n']})", tt))
    if not bloques:
        no_generadas.append({
            "figura": f"F04_rendimiento_particiones_{periodo}",
            "motivo": "No hay tabla_desarrollo ni tabla_test con resultados.",
        })
        return

    # Cada particion publica su propio conjunto de flujos: la tabla TEST del
    # conjunto ciego solo contiene la estrategia congelada, no las referencias
    # de desarrollo. Se grafica cada bloque con SUS claves, sin forzar un
    # conjunto comun que obligaria a inventar filas ausentes.
    fig = pie(
        f"Rendimiento por particion — {periodo}",
        "Fuente: PASO_08_EVALUACION.evaluacion.tabla_desarrollo / tabla_test · "
        "discriminacion y calibracion se reportan separadas · "
        "cada particion conserva sus propios flujos",
    )
    axs = fig.subplots(1, 2)
    colores = [AZUL, NARANJA, VERDE, ROJO, GRIS, "#6a1b9a"]

    for ax, metrica, ylab, titulo in (
        (axs[0], lambda d: d["discriminacion"]["auc_roc"], "AUC ROC", "Discriminacion (AUC)"),
        (axs[1], lambda d: d["calibracion"]["brier"], "Brier (menor es mejor)", "Calibracion (Brier)"),
    ):
        pos, etiquetas, valores, cols = [], [], [], []
        cursor = 0.0
        for k, (etq_bloque, tab) in enumerate(bloques):
            for f in tab["resultados"]:
                v = metrica(tab["resultados"][f])
                pos.append(cursor)
                etiquetas.append(f.replace("_", "\n"))
                valores.append(0.0 if v is None else float(v))
                cols.append(colores[k % len(colores)])
                cursor += 1.0
            cursor += 0.9  # separacion visual entre particiones
        ax.bar(pos, valores, 0.7, color=cols, alpha=0.88)
        ax.set_xticks(pos, etiquetas, fontsize=7)
        if metrica is not None and ylab == "AUC ROC":
            ax.axhline(0.5, color=ROJO, ls="--", lw=1)
        top = max(valores) if valores else 1.0
        ax.set_ylim(0, (1.12 if ylab == "AUC ROC" else top * 1.25))
        for p, v in zip(pos, valores):
            ax.text(p, v + (0.02 if ylab == "AUC ROC" else top * 0.03),
                    f"{v:.4f}", ha="center", fontsize=6.5)
        ax.set_ylabel(ylab)
        ax.set_title(titulo, fontsize=9)
        # Leyenda de particiones.
        from matplotlib.patches import Patch
        ax.legend(
            handles=[Patch(color=colores[k % len(colores)], label=e)
                     for k, (e, _t) in enumerate(bloques)],
            fontsize=7.5, loc="lower right",
        )

    fig.suptitle(
        "El AUC del escenario A es TAUTOLOGICO: no se presenta como validacion del algoritmo",
        fontsize=8, color="#8a1a1a", y=1.06,
    )
    ruta = GRAF / f"R07_{periodo.replace('-', '_')}" / f"F04_rendimiento_particiones_{periodo}.png"
    fig.savefig(ruta, bbox_inches="tight")
    plt.close(fig)
    figuras.append({
        "archivo": ruta.name, "periodo": periodo,
        "titulo": "Rendimiento por particion (AUC y Brier)",
        "fuente_json": "escenario_a.pasos.PASO_08_EVALUACION.evaluacion.tabla_desarrollo|tabla_test",
    })


# ---------------------------------------------------------------------------
# F05 — Escenario B: AUC por nivel de ruido y permutacion
# ---------------------------------------------------------------------------
def fig_benchmark(j: dict, periodo: str, figuras: list, no_generadas: list):
    b = j["escenario_b"]
    rr = b["resultados_por_ruido"]
    if not rr:
        no_generadas.append({
            "figura": f"F05_benchmark_{periodo}",
            "motivo": "escenario_b.resultados_por_ruido vacio.",
        })
        return
    etiquetas = list(rr.keys())
    aucs = [rr[k]["auc_validacion_cruzada"] for k in etiquetas]
    prevs = [rr[k]["prevalencia"] for k in etiquetas]
    perm = b.get("prueba_permutacion") or {}

    fig = pie(
        f"Escenario B: benchmark sintetico controlado — {periodo}",
        "Fuente: escenario_b.resultados_por_ruido y escenario_b.prueba_permutacion · "
        "NO se agrega con el escenario A",
    )
    axs = fig.subplots(1, 2, width_ratios=[1.35, 1])
    x = np.arange(len(etiquetas))
    axs[0].bar(x, [0.0 if v is None else v for v in aucs], 0.55, color=VERDE, alpha=0.88)
    axs[0].axhline(0.90, color=ROJO, ls="--", lw=1.2, label="Objetivo >= 0,90")
    for i, v in enumerate(aucs):
        if v is not None:
            axs[0].text(i, v + 0.012, f"{v:.6f}", ha="center", fontsize=8)
    axs[0].set_xticks(x, [k.replace("ruido_", "ruido ") for k in etiquetas])
    axs[0].set_ylim(0.85, 1.03)
    axs[0].set_ylabel("AUC (validacion cruzada 5 pliegues)")
    axs[0].legend(fontsize=8)
    axs[0].set_title("AUC por nivel de ruido", fontsize=9)

    if perm.get("auc_medio") is not None:
        m = perm["auc_medio"]
        tol = perm.get("tolerancia", 0.05)
        axs[1].bar([0], [abs(m - 0.5)], 0.45, color=AZUL if perm.get("veredicto") == "PASA" else ROJO,
                   alpha=0.88)
        axs[1].axhline(tol, color=ROJO, ls="--", lw=1.2, label=f"Tolerancia {tol}")
        axs[1].text(0, abs(m - 0.5) + 0.004, f"|{m:.4f} - 0,5| = {abs(m-0.5):.6f}",
                    ha="center", fontsize=8)
        axs[1].set_xticks([0], [f"Permutacion\n(n={perm.get('n_permutaciones')})"])
        axs[1].set_ylim(0, max(0.06, tol * 1.7))
        axs[1].set_ylabel("Desviacion del azar")
        axs[1].legend(fontsize=8)
        axs[1].set_title(f"No fuga: {perm.get('veredicto')}", fontsize=9)
    else:
        axs[1].text(0.5, 0.5, "prueba_permutacion sin auc_medio", ha="center", va="center")
        axs[1].set_xticks([])

    ruta = GRAF / f"R07_{periodo.replace('-', '_')}" / f"F05_benchmark_{periodo}.png"
    fig.savefig(ruta, bbox_inches="tight")
    plt.close(fig)
    figuras.append({
        "archivo": ruta.name, "periodo": periodo,
        "titulo": "Escenario B: AUC por ruido y prueba de permutacion",
        "fuente_json": "escenario_b.resultados_por_ruido + escenario_b.prueba_permutacion",
    })


# ---------------------------------------------------------------------------
# F06 — Gobernanza HITL
# ---------------------------------------------------------------------------
def fig_gobernanza(j: dict, periodo: str, figuras: list, no_generadas: list):
    g = j["escenario_a"]["pasos"]["PASO_10_ITERACION_Y_GOBERNANZA"]["gobernanza"]
    dist = g.get("distribucion_estados") or {}
    if not dist:
        no_generadas.append({
            "figura": f"F06_gobernanza_{periodo}",
            "motivo": "PASO_10_ITERACION_Y_GOBERNANZA.gobernanza.distribucion_estados vacio.",
        })
        return
    etq = list(dist.keys())
    val = [dist[k] for k in etq]
    fig = pie(
        f"Gobernanza HITL: distribucion de estados — {periodo}",
        "Fuente: PASO_10_ITERACION_Y_GOBERNANZA.gobernanza.distribucion_estados · "
        "ninguna recomendacion otorga autoridad institucional",
    )
    ax = fig.add_subplot(111)
    cols = [VERDE, NARANJA, ROJO][: len(etq)]
    ax.barh(np.arange(len(etq)), val, color=cols, alpha=0.88)
    ax.set_yticks(np.arange(len(etq)), [e.replace("_", " ") for e in etq])
    for i, v in enumerate(val):
        ax.text(v + max(val) * 0.015, i, str(v), va="center", fontsize=9)
    ax.set_xlabel("Numero de unidades")
    ax.set_xlim(0, max(val) * 1.18)
    ax.set_title(f"Tasa de escalamiento a revision humana = "
                 f"{g.get('tasa_escalamiento', 'NO_DISPONIBLE')}", fontsize=8.5, color="#333333")
    ruta = GRAF / f"R07_{periodo.replace('-', '_')}" / f"F06_gobernanza_{periodo}.png"
    fig.savefig(ruta, bbox_inches="tight")
    plt.close(fig)
    figuras.append({
        "archivo": ruta.name, "periodo": periodo,
        "titulo": "Gobernanza HITL: distribucion de estados",
        "fuente_json": "escenario_a.pasos.PASO_10_ITERACION_Y_GOBERNANZA.gobernanza.distribucion_estados",
    })


def main() -> int:
    figuras: list = []
    no_generadas: list = []
    datos: dict = {}

    for periodo in PERIODOS:
        j = cargar(periodo)
        carpeta = GRAF / f"R07_{periodo.replace('-', '_')}"
        carpeta.mkdir(parents=True, exist_ok=True)

        antes = len(figuras)
        fig_comparacion_estrategias(j, periodo, figuras, no_generadas)
        fig_calibracion(j, periodo, figuras, no_generadas)
        fig_bootstrap(periodo, figuras, no_generadas)
        fig_rendimiento_particiones(j, periodo, figuras, no_generadas)
        fig_benchmark(j, periodo, figuras, no_generadas)
        fig_gobernanza(j, periodo, figuras, no_generadas)
        print(f"{periodo}: {len(figuras) - antes} figuras generadas")

        # Series de origen publicadas junto a las figuras.
        datos[periodo] = {
            "periodo": periodo,
            "origen": {
                "json_ejecucion": str(
                    REGEN / f"R07_{periodo.replace('-', '_')}"
                           / f"RESULTADO_R07_{periodo.replace('-', '_')}.json"
                ),
                "nota": "Todas las series provienen del JSON de ejecucion. "
                        "No se agrego ninguna serie externa.",
            },
            "series": {
                "comparacion_estrategias": j["escenario_a"]["pasos"]["PASO_07_DISCRIMINADOR"]["comparacion_estrategias"],
                "tabla_desarrollo": j["escenario_a"]["pasos"]["PASO_08_EVALUACION"]["evaluacion"]["tabla_desarrollo"],
                "tabla_test": j["escenario_a"]["pasos"]["PASO_08_EVALUACION"]["evaluacion"].get("tabla_test"),
                "bootstrap": j["escenario_a"]["pasos"]["PASO_09_INCERTIDUMBRE"],
                "gobernanza": j["escenario_a"]["pasos"]["PASO_10_ITERACION_Y_GOBERNANZA"]["gobernanza"],
                "benchmark_por_ruido": j["escenario_b"]["resultados_por_ruido"],
                "benchmark_permutacion": j["escenario_b"]["prueba_permutacion"],
            },
        }

    # Figuras solicitadas por la tarea que NO pueden construirse.
    no_generadas.extend([
        {
            "figura": "F07_curva_ROC",
            "motivo": "El JSON NO publica los puntos de la curva ROC. Publica solo el "
                      "escalar auc_roc y la matriz de confusion. Con un unico punto "
                      "(FPR, TPR) por flujo no se puede trazar una curva: generarla "
                      "exigiria inventar puntos intermedios. NO SE GENERA.",
        },
        {
            "figura": "F08_curva_precision_recall",
            "motivo": "El JSON NO publica los puntos de la curva Precision-Recall. "
                      "Publica solo pr_auc como escalar y la tasa base. Trazar la curva "
                      "exigiria inventar la serie. NO SE GENERA.",
        },
        {
            "figura": "F09_distribucion_replicas_bootstrap",
            "motivo": "El JSON publica del bootstrap unicamente el resumen "
                      "(estimacion_puntual, error_estandar, intervalo). NO publica el "
                      "vector de replicas, de modo que no existe serie que histogramar. "
                      "La figura F03 representa el intervalo, que si esta publicado. "
                      "NO SE GENERA el histograma.",
        },
    ])

    (GRAF / "datos_graficas.json").write_text(
        json.dumps(
            {
                "ronda": "R07",
                "politica": "Toda serie proviene del JSON de ejecucion. Si una figura no "
                            "pudo construirse, se declara el motivo y NO se genera.",
                "figuras_generadas": figuras,
                "figuras_no_generadas": no_generadas,
                "series_por_periodo": datos,
            },
            indent=2, ensure_ascii=False, default=str,
        ),
        encoding="utf-8",
    )
    print(f"\nTotal figuras: {len(figuras)} · no generadas: {len(no_generadas)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
