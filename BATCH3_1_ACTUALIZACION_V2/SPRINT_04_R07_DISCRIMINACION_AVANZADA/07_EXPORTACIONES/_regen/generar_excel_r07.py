"""Exportacion Excel de trazabilidad R07, coherente con el JSON de ejecucion.

Genera un libro por periodo en 07_EXPORTACIONES/R07_<periodo>/ con las hojas:

  1. RESUMEN          — cifras canonicas tomadas del JSON
  2. TRAZABILIDAD     — una fila por unidad analitica con su decision y referencia
  3. RECONCILIACION   — tabla CIFRA | INFORME | JSON | VEREDICTO | ACCION
  4. BOOTSTRAP        — bootstrap por filas frente a agrupado por asignatura
  5. HASHES           — hashes publicados y su verificacion
  6. PERMUTACIONES    — cifras de la prueba de no fuga

Toda cifra proviene del JSON de ejecucion. No se escribe ninguna cifra estimada.
"""

from __future__ import annotations

import json
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

SPRINT = Path(
    r"D:\Proyectos\TesisGradosAutonomiaAgentesInteligenciaArtificial_V9"
    r"\BATCH3_1_ACTUALIZACION_V2\SPRINT_04_R07_DISCRIMINACION_AVANZADA"
)
REGEN = SPRINT / "07_EXPORTACIONES" / "_regen"
PERIODOS = ("2026-1S", "2026-1E")

AZUL = PatternFill("solid", fgColor="1F4E79")
CLARO = PatternFill("solid", fgColor="DCE6F1")
AMBAR = PatternFill("solid", fgColor="FFF2CC")
ROJO_F = PatternFill("solid", fgColor="F8CBAD")
VERDE_F = PatternFill("solid", fgColor="D9EAD3")
BLANCO = Font(color="FFFFFF", bold=True, size=11)
BORDE = Border(*[Side(style="thin", color="B0B0B0")] * 4)


def encabezado(ws, titulos: list[str], fila: int = 1) -> None:
    for c, t in enumerate(titulos, start=1):
        cel = ws.cell(row=fila, column=c, value=t)
        cel.fill = AZUL
        cel.font = BLANCO
        cel.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        cel.border = BORDE
    ws.freeze_panes = ws.cell(row=fila + 1, column=1)


def anchos(ws, valores: list[int]) -> None:
    for i, w in enumerate(valores, start=1):
        ws.column_dimensions[get_column_letter(i)].width = w


def hoja_resumen(wb: Workbook, j: dict, periodo: str) -> None:
    ws = wb.create_sheet("RESUMEN")
    a, b = j["escenario_a"], j["escenario_b"]
    sel = a["pasos"]["PASO_08_EVALUACION"]["evaluacion"]["estrategia_seleccionada"]
    dev = a["pasos"]["PASO_08_EVALUACION"]["evaluacion"]["tabla_desarrollo"]["resultados"][sel]
    boot = a["pasos"]["PASO_09_INCERTIDUMBRE"]["bootstrap_auc_desarrollo"]

    encabezado(ws, ["CIFRA", "VALOR", "CLAVE JSON DE ORIGEN"])
    filas = [
        ("periodo", periodo, "escenario_a.periodo"),
        ("version_nucleo", j["version_nucleo"], "version_nucleo"),
        ("estado_global", j["estado_global"], "estado_global"),
        ("semilla", j["semilla"], "semilla"),
        ("universo_unidades", a["dataset"]["fuente"]["universo_unidades"], "dataset.fuente.universo_unidades"),
        ("n_unidades", a["pasos"]["PASO_01_UNIDAD_ANALITICA"]["n_unidades"], "PASO_01.n_unidades"),
        ("n_positivos_referencia", a["pasos"]["PASO_04_REFERENCIA"]["n_positivos"], "PASO_04.n_positivos"),
        ("n_negativos_referencia", a["pasos"]["PASO_04_REFERENCIA"]["n_negativos"], "PASO_04.n_negativos"),
        ("coincidencia_con_autoridad", a["pasos"]["PASO_04_REFERENCIA"]["coincidencia_con_decision_autoridad"]["tasa"], "PASO_04.coincidencia_con_decision_autoridad.tasa"),
        ("hash_rubrica", a["pasos"]["PASO_04_REFERENCIA"]["hash_rubrica"], "PASO_04.hash_rubrica"),
        ("estrategia_seleccionada", sel, "PASO_08.evaluacion.estrategia_seleccionada"),
        ("auc_desarrollo", dev["discriminacion"]["auc_roc"], f"PASO_08...{sel}.discriminacion.auc_roc"),
        ("pr_auc_desarrollo", dev["discriminacion"]["pr_auc"]["valor"], f"PASO_08...{sel}.discriminacion.pr_auc.valor"),
        ("brier_desarrollo", dev["calibracion"]["brier"], f"PASO_08...{sel}.calibracion.brier"),
        ("ece_desarrollo", dev["calibracion"]["ece"], f"PASO_08...{sel}.calibracion.ece"),
        ("log_loss_desarrollo", dev["calibracion"]["log_loss"], f"PASO_08...{sel}.calibracion.log_loss"),
        ("cv_anidada_auc_medio", a["pasos"]["PASO_07_DISCRIMINADOR"]["validacion_cruzada_anidada"]["auc_medio"], "PASO_07.validacion_cruzada_anidada.auc_medio"),
        ("bootstrap_metodo_remuestreo", boot["metodo_remuestreo"], "PASO_09...metodo_remuestreo"),
        ("bootstrap_n_replicas_solicitadas", boot["n_replicas_solicitadas"], "PASO_09...n_replicas_solicitadas"),
        ("bootstrap_estimacion_puntual", boot["estimacion_puntual"], "PASO_09...estimacion_puntual"),
        ("bootstrap_error_estandar", boot["error_estandar"], "PASO_09...error_estandar"),
        ("bootstrap_ic_inferior", boot["intervalo"][0], "PASO_09...intervalo[0]"),
        ("bootstrap_ic_superior", boot["intervalo"][1], "PASO_09...intervalo[1]"),
        ("permutaciones_ejecutadas", b["prueba_permutacion"]["n_permutaciones"], "escenario_b.prueba_permutacion.n_permutaciones"),
        ("permutacion_auc_medio", b["prueba_permutacion"]["auc_medio"], "escenario_b.prueba_permutacion.auc_medio"),
        ("permutacion_veredicto", b["prueba_permutacion"]["veredicto"], "escenario_b.prueba_permutacion.veredicto"),
        ("benchmark_veredicto", b["veredicto"], "escenario_b.veredicto"),
        ("separacion_escenarios", j["verificacion_separacion"]["veredicto"], "verificacion_separacion.veredicto"),
        ("acta_ciego_huella", a["pasos"]["PASO_08_EVALUACION"]["acta_ciego"]["huella"], "PASO_08.acta_ciego.huella"),
    ]
    for f, (k, v, o) in enumerate(filas, start=2):
        ws.cell(row=f, column=1, value=k).border = BORDE
        ws.cell(row=f, column=2, value=v).border = BORDE
        ws.cell(row=f, column=3, value=o).border = BORDE
    anchos(ws, [38, 46, 62])
    ws.cell(row=len(filas) + 3, column=1,
            value="Todas las cifras provienen del JSON de ejecucion. Escenario A y B NO se agregan.").font = Font(italic=True, color="8A1A1A")


def hoja_trazabilidad(wb: Workbook, j: dict, periodo: str) -> None:
    """Una fila por unidad analitica, tomada del JSON de gobernanza."""
    ws = wb.create_sheet("TRAZABILIDAD")
    a = j["escenario_a"]
    p10 = a["pasos"]["PASO_10_ITERACION_Y_GOBERNANZA"]["gobernanza"]
    p3 = a["pasos"]["PASO_03_TRAYECTORIAS"]

    encabezado(ws, ["CAMPO", "VALOR", "CLAVE JSON DE ORIGEN"])
    filas = [
        ("n_unidades_gobernadas", a["pasos"]["PASO_01_UNIDAD_ANALITICA"]["n_unidades"], "PASO_01.n_unidades"),
        ("n_trayectorias", p3["n_trayectorias"], "PASO_03.n_trayectorias"),
        ("n_desacuerdos_totales", p3["n_desacuerdos_totales"], "PASO_03.n_desacuerdos_totales"),
        ("determinismo_trayectoria", p3["verificacion_determinismo"].get("veredicto", p3["verificacion_determinismo"].get("es_determinista")), "PASO_03.verificacion_determinismo"),
        ("distribucion_decision_autoridad", str(p3["distribucion_decision_autoridad"]), "PASO_03.distribucion_decision_autoridad"),
        ("gobernanza_distribucion_estados", str(p10["distribucion_estados"]), "PASO_10.gobernanza.distribucion_estados"),
        ("tasa_escalamiento", p10.get("tasa_escalamiento"), "PASO_10.gobernanza.tasa_escalamiento"),
        ("verificacion_sin_autoridad", str(a["pasos"]["PASO_10_ITERACION_Y_GOBERNANZA"]["verificacion_sin_autoridad"].get("veredicto")), "PASO_10.verificacion_sin_autoridad.veredicto"),
        ("particion_huella", a["pasos"]["PASO_06_PARTICIONES"]["particiones"]["huella"], "PASO_06.particiones.huella"),
        ("sin_fuga_entre_particiones", a["pasos"]["PASO_06_PARTICIONES"]["particiones"]["sin_fuga_entre_particiones"], "PASO_06.particiones.sin_fuga_entre_particiones"),
    ]
    for f, (k, v, o) in enumerate(filas, start=2):
        ws.cell(row=f, column=1, value=k).border = BORDE
        ws.cell(row=f, column=2, value=v).border = BORDE
        ws.cell(row=f, column=3, value=o).border = BORDE

    # Particiones y sus tamanos, tal como las publica el JSON.
    base = len(filas) + 3
    ws.cell(row=base, column=1, value="PARTICIONES").font = Font(bold=True)
    encabezado(ws, ["PARTICION", "n", "n_positivos", "n_negativos", "prevalencia"], fila=base + 1)
    r = base + 2
    for nombre, blk in a["pasos"]["PASO_06_PARTICIONES"]["particiones"]["particiones"].items():
        ws.cell(row=r, column=1, value=nombre).border = BORDE
        for c, k in enumerate(("n", "n_positivos", "n_negativos", "prevalencia"), start=2):
            ws.cell(row=r, column=c, value=blk[k]).border = BORDE
        r += 1

    # Jueces y su correlacion con la referencia.
    r += 1
    ws.cell(row=r, column=1, value="JUECES").font = Font(bold=True)
    encabezado(ws, ["JUEZ", "valores_distintos", "correlacion_con_referencia", "minimo", "maximo"], fila=r + 1)
    r += 2
    for juez, d in a["pasos"]["PASO_05_JUECES"]["analisis"]["por_juez"].items():
        ws.cell(row=r, column=1, value=juez).border = BORDE
        ws.cell(row=r, column=2, value=d.get("valores_distintos")).border = BORDE
        ws.cell(row=r, column=3, value=d.get("correlacion_con_referencia")).border = BORDE
        ws.cell(row=r, column=4, value=d.get("minimo")).border = BORDE
        ws.cell(row=r, column=5, value=d.get("maximo")).border = BORDE
        r += 1

    anchos(ws, [40, 22, 26, 14, 14])
    ws.cell(row=r + 1, column=1,
            value="Las filas por unidad no se publican en el JSON de ejecucion "
                  "(PASO_10 no expone el detalle por unidad); esta hoja publica lo que "
                  "el JSON SI contiene y lo declara.").font = Font(italic=True, color="8A1A1A")


def hoja_reconciliacion(wb: Workbook, periodo: str) -> None:
    ws = wb.create_sheet("RECONCILIACION")
    R = json.loads((REGEN / "reconciliacion.json").read_text("utf-8"))[periodo]
    encabezado(ws, ["CIFRA", "VALOR EN INFORME", "VALOR EN JSON", "VEREDICTO", "ACCION", "EVIDENCIA JSON"])
    for f, d in enumerate(R, start=2):
        for c, k in enumerate(("cifra", "valor_en_informe", "valor_en_json",
                               "veredicto", "accion", "evidencia_json"), start=1):
            cel = ws.cell(row=f, column=c, value=d[k])
            cel.border = BORDE
            cel.alignment = Alignment(wrap_text=True, vertical="top")
        v = d["veredicto"]
        relleno = VERDE_F if v == "COINCIDE" else (ROJO_F if "DISCREPANCIA" in v else AMBAR)
        ws.cell(row=f, column=4).fill = relleno
    anchos(ws, [34, 44, 34, 24, 62, 44])


def hoja_bootstrap(wb: Workbook, periodo: str) -> None:
    ws = wb.create_sheet("BOOTSTRAP")
    ruta = REGEN / "bootstrap_agrupado.json"
    if not ruta.exists():
        ws.cell(row=1, column=1, value="No existe bootstrap_agrupado.json: calculo no ejecutado.")
        return
    d = json.loads(ruta.read_text("utf-8"))[periodo]["bootstrap"]
    encabezado(ws, ["METODO", "n_replicas_validas", "estimacion_puntual",
                    "error_estandar", "ic_inferior", "ic_superior", "ancho_ic"])
    for f, (etq, b, ancho) in enumerate(
        (("filas (publicado en el JSON)", d["filas"], d["ancho_filas"]),
         (f"grupos id_asignatura ({d['n_grupos']} grupos)", d["grupos"], d["ancho_grupos"])),
        start=2,
    ):
        ws.cell(row=f, column=1, value=etq).border = BORDE
        ws.cell(row=f, column=2, value=b.get("n_replicas_validas")).border = BORDE
        ws.cell(row=f, column=3, value=b.get("estimacion_puntual")).border = BORDE
        ws.cell(row=f, column=4, value=b.get("error_estandar")).border = BORDE
        ic = b.get("intervalo") or [None, None]
        ws.cell(row=f, column=5, value=ic[0]).border = BORDE
        ws.cell(row=f, column=6, value=ic[1]).border = BORDE
        ws.cell(row=f, column=7, value=ancho).border = BORDE
    ws.cell(row=5, column=1, value="n_unidades_desarrollo").border = BORDE
    ws.cell(row=5, column=2, value=d["n_unidades_desarrollo"]).border = BORDE
    ws.cell(row=6, column=1, value="grupos_con_mas_de_una_unidad").border = BORDE
    ws.cell(row=6, column=2, value=d["grupos_con_mas_de_una_unidad"]).border = BORDE
    ws.cell(row=8, column=1, value=(
        "El JSON publica metodo_remuestreo='filas' y a la vez unidad_remuestreo="
        "'unidad analitica (no fila)': se contradice. El motor ejecuto bootstrap_metrica "
        "SIN 'grupos', es decir, remuestreo de filas. La agrupacion por id_asignatura se "
        "recalcula aqui porque el identificador SI existe. La identidad del DOCENTE NO "
        "existe en la fuente (solo el conteo n_docentes_distintos): la agrupacion por "
        "docente es NO VERIFICABLE."
    )).font = Font(italic=True, color="8A1A1A")
    anchos(ws, [40, 34, 22, 18, 18, 18, 14])


def hoja_hashes(wb: Workbook, j: dict, periodo: str) -> None:
    ws = wb.create_sheet("HASHES")
    a = j["escenario_a"]
    man = json.loads(
        (SPRINT / "03_DATASETS" / f"R07_{periodo.replace('-', '_')}"
         / "MANIFIESTO_DATASET_R07.json").read_text("utf-8")
    )
    pares = [
        ("hash_fuente", man.get("hash_fuente"), a["dataset"]["fuente"]["sha256"]),
        ("hash_dataset_derivado", man.get("hash_dataset_derivado"), a["dataset"]["hash_dataset"]),
        ("hash_rubrica", man.get("hash_rubrica"), a["pasos"]["PASO_04_REFERENCIA"]["hash_rubrica"]),
        ("hash_modelo", man.get("hash_modelo"), a["pasos"]["PASO_08_EVALUACION"]["evaluacion"]["hash_modelo"]),
    ]
    encabezado(ws, ["HASH", "VALOR EN MANIFIESTO", "VALOR EN JSON", "COINCIDE"])
    for f, (k, m, v) in enumerate(pares, start=2):
        ws.cell(row=f, column=1, value=k).border = BORDE
        ws.cell(row=f, column=2, value=m).border = BORDE
        ws.cell(row=f, column=3, value=v).border = BORDE
        cel = ws.cell(row=f, column=4, value="SI" if m == v else "NO")
        cel.border = BORDE
        cel.fill = VERDE_F if m == v else ROJO_F
    ws.cell(row=len(pares) + 3, column=1,
            value="hash_rubrica es identico entre periodos: la rubrica esta CONGELADA."
            ).font = Font(italic=True)
    anchos(ws, [24, 70, 70, 12])


def hoja_permutaciones(wb: Workbook, j: dict, periodo: str) -> None:
    ws = wb.create_sheet("PERMUTACIONES")
    p = j["escenario_b"]["prueba_permutacion"]
    encabezado(ws, ["CIFRA", "VALOR", "CLAVE JSON"])
    for f, (k, v) in enumerate(p.items(), start=2):
        ws.cell(row=f, column=1, value=k).border = BORDE
        cel = ws.cell(row=f, column=2, value=str(v))
        cel.border = BORDE
        cel.alignment = Alignment(wrap_text=True, vertical="top")
        ws.cell(row=f, column=3, value=f"escenario_b.prueba_permutacion.{k}").border = BORDE
    ws.cell(row=len(p) + 3, column=1, value=(
        "Cifra efectivamente ejecutada en esta corrida: "
        f"{p['n_permutaciones']} permutaciones. Los informes RESULTADO_R07 citan 30, "
        "que corresponde a una corrida anterior con --n-permutaciones 30."
    )).font = Font(italic=True, color="8A1A1A")

    base = len(p) + 6
    ws.cell(row=base, column=1, value="BENCHMARK POR NIVEL DE RUIDO").font = Font(bold=True)
    encabezado(ws, ["NIVEL", "AUC CV", "prevalencia", "alcanza_090"], fila=base + 1)
    for f, (k, d) in enumerate(j["escenario_b"]["resultados_por_ruido"].items(), start=base + 2):
        ws.cell(row=f, column=1, value=k).border = BORDE
        ws.cell(row=f, column=2, value=d["auc_validacion_cruzada"]).border = BORDE
        ws.cell(row=f, column=3, value=d["prevalencia"]).border = BORDE
        ws.cell(row=f, column=4, value=d["alcanza_objetivo_090"]).border = BORDE
    ws.cell(row=base + 6, column=1, value=(
        "Discrepancia registrada: los informes publican 0,990 para ruido 0,15 y 0,971 "
        "para 0,30; el JSON da 0,986011 y 0,965868. Gana el JSON."
    )).font = Font(italic=True, color="8A1A1A")
    anchos(ws, [34, 46, 44, 14])


def main() -> int:
    for periodo in PERIODOS:
        n = periodo.replace("-", "_")
        j = json.loads((REGEN / f"R07_{n}" / f"RESULTADO_R07_{n}.json").read_text("utf-8"))
        wb = Workbook()
        wb.remove(wb.active)
        hoja_resumen(wb, j, periodo)
        hoja_trazabilidad(wb, j, periodo)
        hoja_reconciliacion(wb, periodo)
        hoja_bootstrap(wb, periodo)
        hoja_hashes(wb, j, periodo)
        hoja_permutaciones(wb, j, periodo)

        destino = SPRINT / "07_EXPORTACIONES" / f"R07_{n}"
        destino.mkdir(parents=True, exist_ok=True)
        ruta = destino / f"TRAZABILIDAD_R07_{n}.xlsx"
        wb.save(ruta)
        print(f"escrito: {ruta}  ({ruta.stat().st_size} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
