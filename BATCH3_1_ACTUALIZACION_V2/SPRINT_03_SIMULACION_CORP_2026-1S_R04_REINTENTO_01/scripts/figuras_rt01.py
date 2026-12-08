# -*- coding: utf-8 -*-
"""
figuras_rt01.py — Figuras con trazabilidad declarada y hash.

Toda figura se declara en TRAZABILIDAD_FIGURAS_RT01.json con su archivo fuente
y su sha256. El conjunto de PNG en disco debe coincidir con el declarado.
"""
from __future__ import annotations

import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
from rutas_rt01 import D02, D05, D06, D07  # noqa: E402


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def leer_jsonl(p: Path) -> list[dict]:
    out = []
    with open(p, encoding="utf-8") as f:
        for line in f:
            if line.strip():
                out.append(json.loads(line))
    return out


def main() -> int:
    D07.mkdir(parents=True, exist_ok=True)
    ts = datetime.now(timezone.utc).isoformat()
    traz = []
    prob_p = D06 / "probabilidades" / "PROBABILIDADES_RT01.parquet"
    corp_p = D06 / "corp" / "CORP_RT01.json"
    acu_p = D06 / "acuerdo" / "ACUERDO_RT01.json"
    cic_p = D06 / "comparacion_flujos" / "ANALISIS_CICLO_OFERTA_RT01.json"

    df = pd.read_parquet(prob_p)
    corp = json.loads(corp_p.read_text(encoding="utf-8")) if corp_p.exists() else None
    acu = json.loads(acu_p.read_text(encoding="utf-8")) if acu_p.exists() else None
    cic = json.loads(cic_p.read_text(encoding="utf-8")) if cic_p.exists() else None

    # --- FIG 1: distribución de escenarios ---------------------------------
    fig, ax = plt.subplots(figsize=(11, 6))
    vc = df["escenario"].value_counts()
    ax.barh(range(len(vc)), vc.values, color=plt.cm.tab20(np.linspace(0, 1, len(vc))))
    ax.set_yticks(range(len(vc)))
    ax.set_yticklabels([s[:34] for s in vc.index], fontsize=8)
    for i, v in enumerate(vc.values):
        ax.text(v + 8, i, str(v), va="center", fontsize=8)
    ax.set_xlabel("Expedientes")
    ax.set_title(f"R04-Reintento · Distribución de escenarios sintéticos (n={len(df)})")
    ax.grid(axis="x", alpha=0.3)
    plt.tight_layout()
    p1 = D07 / "distribucion_escenarios.png"
    plt.savefig(p1, dpi=130); plt.close()
    traz.append({"archivo": p1.name, "fuente": "02_ESCENARIOS_SINTETICOS/ORACULO_SINTETICO_OCULTO.json",
                 "titulo": "Distribución de escenarios sintéticos", "sha256": sha(p1)})

    # --- FIG 2: divergencia A vs B por dimensión ---------------------------
    if acu:
        dd = acu["divergencia_por_dimension"]
        dims = list(dd.keys())
        fig, ax = plt.subplots(figsize=(10, 5.5))
        x = np.arange(len(dims)); w = 0.35
        ax.bar(x - w/2, [dd[d]["devuelve_A_pct"] for d in dims], w,
               label="Secretaría Académica (A)", color="#2980b9")
        ax.bar(x + w/2, [dd[d]["devuelve_B_pct"] for d in dims], w,
               label="Registro y Control (B)", color="#c0392b")
        ax.set_xticks(x); ax.set_xticklabels([str(d)[:20] for d in dims], fontsize=9)
        ax.set_ylabel("Proporción que devuelve")
        ax.set_title("R04-Reintento · Divergencia de criterio por dimensión\n"
                     f"Cohen kappa global = {acu['acuerdo_A_B']['cohen_kappa']}")
        ax.legend(); ax.grid(axis="y", alpha=0.3)
        plt.tight_layout()
        p2 = D07 / "divergencia_dimension.png"
        plt.savefig(p2, dpi=130); plt.close()
        traz.append({"archivo": p2.name, "fuente": "06_ESTADISTICA/acuerdo/ACUERDO_RT01.json",
                     "titulo": "Divergencia de criterio por dimensión", "sha256": sha(p2)})

        # --- FIG 3: matriz de confusión A vs B -----------------------------
        M = np.array(acu["acuerdo_A_B"]["matriz_confusion"])
        fig, ax = plt.subplots(figsize=(6.5, 5.5))
        im = ax.imshow(M, cmap="Blues")
        for i in range(M.shape[0]):
            for j in range(M.shape[1]):
                ax.text(j, i, str(M[i, j]), ha="center", va="center",
                        color="white" if M[i, j] > M.max()/2 else "black", fontsize=13)
        ax.set_xticks([0, 1]); ax.set_yticks([0, 1])
        ax.set_xticklabels(["B: aprueba", "B: devuelve"])
        ax.set_yticklabels(["A: aprueba", "A: devuelve"])
        ax.set_title(f"R04-Reintento · Acuerdo A vs B (n={acu['n_par_evaluado']})")
        plt.colorbar(im, ax=ax)
        plt.tight_layout()
        p3 = D07 / "matriz_acuerdo_AB.png"
        plt.savefig(p3, dpi=130); plt.close()
        traz.append({"archivo": p3.name, "fuente": "06_ESTADISTICA/acuerdo/ACUERDO_RT01.json",
                     "titulo": "Matriz de acuerdo A vs B", "sha256": sha(p3)})

    # --- FIG 4: curva de confiabilidad CORP (evento 1, TEST) --------------
    if corp:
        rol = corp["evento_1_requiere_devolucion"]["por_rol"]["FLUJO_COMBINADO"]
        m_te = (df["particion"] == "TEST").values
        yv = df.loc[m_te, "y_dev"].astype(int).values
        pv = df.loc[m_te, "p_dev_FLUJO"].values
        fig, ax = plt.subplots(figsize=(7.5, 6.5))
        ax.plot([0, 1], [0, 1], "k--", lw=1, label="Calibración perfecta")
        bins = np.linspace(0, 1, 11)
        xs, ys_, ns = [], [], []
        for i in range(10):
            mm = (pv >= bins[i]) & (pv < bins[i+1] if i < 9 else pv <= bins[i+1])
            if mm.sum() >= 5:
                xs.append(pv[mm].mean()); ys_.append(yv[mm].mean()); ns.append(int(mm.sum()))
        ax.plot(xs, ys_, "o-", color="#c0392b", lw=2, ms=7, label="Observado (TEST)")
        for x0, y0, n0 in zip(xs, ys_, ns):
            ax.annotate(f"n={n0}", (x0, y0), textcoords="offset points",
                        xytext=(6, 6), fontsize=8)
        ax.set_xlabel("p declarada (flujo combinado)")
        ax.set_ylabel("Frecuencia observada")
        t = rol.get("TEST", {})
        ax.set_title("R04-Reintento · Confiabilidad CORP · Evento 1 · TEST\n"
                     f"ECE={t.get('ece')}  Brier={t.get('brier')}  "
                     f"AUC={t.get('auc', {}).get('auc') if isinstance(t.get('auc'), dict) else t.get('auc')}")
        ax.legend(); ax.grid(alpha=0.3); ax.set_xlim(0, 1); ax.set_ylim(0, 1)
        plt.tight_layout()
        p4 = D07 / "corp_confiabilidad_evento1_TEST.png"
        plt.savefig(p4, dpi=130); plt.close()
        traz.append({"archivo": p4.name, "fuente": "06_ESTADISTICA/corp/CORP_RT01.json",
                     "titulo": "Confiabilidad CORP evento 1 (TEST)", "sha256": sha(p4)})

        # --- FIG 5: comparación de roles ------------------------------------
        roles = ["EVALUADOR_A_SECRETARIA_ACADEMICA", "EVALUADOR_B_REGISTRO_CONTROL",
                 "FLUJO_COMBINADO"]
        parts = ["TRAIN", "VALIDATION", "TEST", "TEST_CIEGO"]
        fig, ax = plt.subplots(figsize=(11, 5.5))
        x = np.arange(len(parts)); w = 0.26
        for i, r in enumerate(roles):
            vals = []
            for pp in parts:
                v = corp["evento_1_requiere_devolucion"]["por_rol"][r].get(pp, {})
                a = v.get("auc")
                vals.append(a.get("auc") if isinstance(a, dict) and a.get("auc") is not None
                            else np.nan)
            ax.bar(x + (i - 1) * w, vals, w, label=r.split("_")[0] + "_" + r.split("_")[1][:12])
        ax.axhline(0.5, color="gray", ls=":", label="Azar")
        ax.set_xticks(x); ax.set_xticklabels(parts)
        ax.set_ylabel("AUC"); ax.set_ylim(0.4, 0.9)
        ax.set_title("R04-Reintento · AUC por rol y partición · Evento 1")
        ax.legend(fontsize=8); ax.grid(axis="y", alpha=0.3)
        plt.tight_layout()
        p5 = D07 / "auc_por_rol.png"
        plt.savefig(p5, dpi=130); plt.close()
        traz.append({"archivo": p5.name, "fuente": "06_ESTADISTICA/corp/CORP_RT01.json",
                     "titulo": "AUC por rol y partición", "sha256": sha(p5)})

    # --- FIG 6: ciclo de oferta --------------------------------------------
    if cic:
        fig, axes = plt.subplots(1, 3, figsize=(15, 4.8))
        pct = cic["porcentajes"]
        axes[0].bar(["1ª vez", "tras dev.", "residuales"],
                    [pct["aprobados_a_la_primera"], pct["corregidos_tras_devolucion"],
                     pct["con_novedades_residuales"]],
                    color=["#27ae60", "#f39c12", "#c0392b"])
        axes[0].set_ylabel("%"); axes[0].set_title("Resultado del ciclo")
        axes[0].grid(axis="y", alpha=0.3)
        pc = cic["ciclos_de_correccion"]["por_ciclo"]
        axes[1].bar([str(k) for k in sorted(pc)], [pc[k] for k in sorted(pc)],
                    color="#8e44ad")
        axes[1].set_xlabel("Ciclo"); axes[1].set_ylabel("Ajustes")
        axes[1].set_title("Ajustes por ciclo"); axes[1].grid(axis="y", alpha=0.3)
        ef = cic["estados_finales"]
        axes[2].barh([k[:22] for k in ef], list(ef.values()), color="#2980b9")
        axes[2].set_title("Estados finales"); axes[2].grid(axis="x", alpha=0.3)
        fig.suptitle("R04-Reintento · Ciclo de revisión de la oferta (simulación)", fontsize=12)
        plt.tight_layout()
        p6 = D07 / "ciclo_oferta.png"
        plt.savefig(p6, dpi=130); plt.close()
        traz.append({"archivo": p6.name,
                     "fuente": "06_ESTADISTICA/comparacion_flujos/ANALISIS_CICLO_OFERTA_RT01.json",
                     "titulo": "Ciclo de revisión de la oferta", "sha256": sha(p6)})

        # --- FIG 7: flujos ---------------------------------------------------
        fp = D06 / "comparacion_flujos" / "COMPARACION_FLUJOS_RT01.json"
        if fp.exists():
            fl = json.loads(fp.read_text(encoding="utf-8"))["flujos"]
            nombres = list(fl.keys())
            fig, (a1, a2) = plt.subplots(1, 2, figsize=(13, 5))
            a1.bar(nombres, [fl[n]["auc"] for n in nombres],
                   color=plt.cm.tab10(np.arange(len(nombres))))
            a1.axhline(0.5, color="gray", ls=":"); a1.set_ylabel("AUC")
            a1.set_title("Discriminación por flujo"); a1.tick_params(axis="x", rotation=30)
            a1.grid(axis="y", alpha=0.3)
            a2.bar(nombres, [fl[n]["ece"] for n in nombres],
                   color=plt.cm.tab10(np.arange(len(nombres))))
            a2.set_ylabel("ECE"); a2.set_title("Error de calibración por flujo")
            a2.tick_params(axis="x", rotation=30); a2.grid(axis="y", alpha=0.3)
            fig.suptitle("R04-Reintento · Comparación de los cuatro flujos "
                         "(condiciones sintéticas comunes)", fontsize=12)
            plt.tight_layout()
            p7 = D07 / "comparacion_flujos.png"
            plt.savefig(p7, dpi=130); plt.close()
            traz.append({"archivo": p7.name,
                         "fuente": "06_ESTADISTICA/comparacion_flujos/COMPARACION_FLUJOS_RT01.json",
                         "titulo": "Comparación de flujos", "sha256": sha(p7)})

    out = {"documento": "TRAZABILIDAD_FIGURAS_RT01", "ts_utc": ts,
           "n_figuras": len(traz), "figuras": traz,
           "regla": "El conjunto de PNG en disco debe coincidir con el declarado."}
    (D07 / "TRAZABILIDAD_FIGURAS_RT01.json").write_text(
        json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")

    pngs = sorted(D07.glob("*.png"))
    decl = {t["archivo"] for t in traz}
    faltan = [p.name for p in pngs if p.name not in decl]
    print(json.dumps({"figuras_generadas": len(traz),
                      "png_en_disco": len(pngs),
                      "no_declaradas": faltan,
                      "veredicto": "PASA" if not faltan else "FALLA"},
                     ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
