"""Ejecuta el experimento R06 completo sobre las fuentes reales de oferta.

Uso:
    python scripts/ejecutar_r06.py --periodo 2026-1S --muestra 240
    python scripts/ejecutar_r06.py --periodo 2026-1E --muestra 240

Escribe los resultados en
``BATCH3_1_ACTUALIZACION_V2/SPRINT_03_R06_.../03_RESULTADOS/``.

El script NO modifica ninguna fuente: solo lee y calcula. Verifica el hash de la
fuente antes y después de leer, de modo que "no se modificó la fuente" sea
evidencia y no una afirmación.
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

RAIZ_REPO = Path(__file__).resolve().parents[2]
PLATAFORMA = RAIZ_REPO / "PLATAFORMA_VALIDACION_EXPERIMENTAL_TESIS"
if str(PLATAFORMA) not in sys.path:
    sys.path.insert(0, str(PLATAFORMA))

SALIDA_SPRINT = (
    RAIZ_REPO / "BATCH3_1_ACTUALIZACION_V2"
    / "SPRINT_03_R06_SIMULACION_DECISIONES_Y_CALIBRACION"
)

FUENTES = {
    "2026-1S": RAIZ_REPO / "10_RefeConten" / "data 25-26" / "data 26"
    / "Oferta academica por 2026-1S.xlsx",
    "2026-1E": RAIZ_REPO / "10_RefeConten" / "data 25-26" / "data 26"
    / "Oferta academica por 2026-1E.xlsx",
}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--periodo", default="2026-1S", choices=sorted(FUENTES))
    ap.add_argument("--muestra", type=int, default=240)
    ap.add_argument("--replicas-bootstrap", type=int, default=1000)
    ap.add_argument("--salida", default=str(SALIDA_SPRINT))
    ap.add_argument("--sin-excel", action="store_true",
                    help="Omite la exportación Excel (útil para corridas rápidas).")
    args = ap.parse_args()

    # Importaciones tardías: requieren el sys.path ya ajustado.
    from app.services.oferta_reader import LectorOferta
    from app.services.r06_adaptador_oferta import AdaptadorOfertaR06
    from app.services.r06_calibracion import (
        ADVERTENCIA_CALIBRACION_VS_DISCRIMINACION,
    )
    from app.services.r06_ejecutor import (
        SEMILLA_BOOTSTRAP, SEMILLA_PARTICION, SEMILLA_PRINCIPAL, VERSION_R06,
        EjecutorR06, json_dumps,
    )
    from app.services.r06_flujos import comparar_flujos, exportar_unidades
    from engines.simulation.contratos import (
        ESTADO_VALIDACION_HUMANA, ESTADO_VALIDACION_INSTITUCIONAL,
        NATURALEZA_REFERENCIA, referencia_binaria,
    )

    ruta = FUENTES[args.periodo]
    if not ruta.exists():
        print(f"FUENTE NO DISPONIBLE: {ruta}", file=sys.stderr)
        return 2

    salida = Path(args.salida)
    # Si la carpeta de destino ya termina en "03_RESULTADOS", se usa tal cual.
    # Sin esta comprobación, pasar una ruta que ya la incluye produce una carpeta
    # anidada (03_RESULTADOS_2026_1E/03_RESULTADOS), que fue un defecto real
    # detectado al consolidar ambos periodos.
    res_dir = salida if salida.name.startswith("03_RESULTADOS") else salida / "03_RESULTADOS"
    # La raíz del sprint es donde viven las demás carpetas (04_GRAFICAS, etc.).
    raiz_sprint = (
        salida.parent if salida.name.startswith("03_RESULTADOS") else salida
    )
    res_dir.mkdir(parents=True, exist_ok=True)

    print(f"[R06] Periodo={args.periodo} muestra={args.muestra} "
          f"replicas_bootstrap={args.replicas_bootstrap}")

    lector = LectorOferta(ruta)
    hash_antes = lector.sha256_previo
    print(f"[R06] SHA-256 fuente: {hash_antes}")

    ejec = EjecutorR06(
        ruta, periodo=args.periodo, tamano_muestra=args.muestra,
        n_replicas_bootstrap=args.replicas_bootstrap,
    )

    # --- PASO 1 ---
    p1 = ejec.paso1_unidad_analitica(lector)
    print(f"[P1] filas={p1['total_filas']} unidades={p1['total_unidades']} "
          f"pct_sin_docente={p1['pct_sin_docente']}")

    adaptador = AdaptadorOfertaR06(lector, periodo=args.periodo)
    universo = adaptador.unidades()

    # --- PASO 2 ---
    p2 = ejec.paso2_evidencias(adaptador, universo[:50])
    print(f"[P2] tipos={p2['conteo_por_tipo']}")

    # --- PASO 6 (muestreo) ANTES de 3-5: se simula y juzga la muestra ---
    p6_tmp, particiones = ejec.paso6_particiones(adaptador, universo)
    muestra = sorted(
        set(particiones.train) | set(particiones.validation) | set(particiones.test)
    )
    print(f"[P6] muestra={len(muestra)} train={len(particiones.train)} "
          f"val={len(particiones.validation)} test={len(particiones.test)}")

    # --- PASOS 3 y 4 sobre la muestra ---
    p34, resultado_sim = ejec.pasos3y4_simulacion(adaptador, muestra)
    print(f"[P3] decisiones={p34['n_decisiones_totales']} "
          f"desacuerdos={p34['n_desacuerdos_totales']}")
    print(f"[P4] distribucion={p34['distribucion_final']}")

    # --- PASO 5 ---
    p5, juicios, combinadas, referencia_por_unidad = ejec.paso5_jueces(
        adaptador, muestra, resultado_sim
    )
    print(f"[P5] jueces={p5['n_jueces']} unidades={p5['n_unidades_evaluadas']}")

    # --- PASOS 7, 8, 9 ---
    p789 = ejec.pasos7a9_calibracion_evaluacion(
        juicios=juicios, combinadas=combinadas,
        referencia_por_unidad=referencia_por_unidad, particiones=particiones,
        nivel_por_unidad={u: None for u in muestra},
    )
    comb_eval = p789["por_juez"].get("ALGORITMO_COMBINADO", {})
    if comb_eval.get("estado") == "EVALUADO":
        et = comb_eval["evaluacion_test"]
        print(f"[P7-8] bloques={et['n_bloques']} "
              f"brier {et['metricas_antes']['brier']} -> "
              f"{et['metricas_despues']['brier']} | "
              f"ece {et['metricas_antes']['ece']} -> "
              f"{et['metricas_despues']['ece']}")

    # --- PASO 10 ---
    p10 = ejec.paso10_mejora(
        evaluacion=p789, juicios=juicios, combinadas=combinadas,
        referencia_por_unidad=referencia_por_unidad, particiones=particiones,
    )
    print(f"[P10] {p10['decision']} brier {p10['test']['brier_r06']} -> "
          f"{p10['test']['brier_r06a']}")

    # --- Contextos por unidad y partición por unidad ---
    contexto_por_unidad = {u: adaptador.contexto_de_unidad(u) for u in muestra}
    particion_por_unidad = {}
    for u in particiones.train:
        particion_por_unidad[u] = "TRAIN"
    for u in particiones.validation:
        particion_por_unidad[u] = "VALIDATION"
    for u in particiones.test:
        particion_por_unidad[u] = "TEST"

    trayectorias_por_unidad = {t.id_unidad: t for t in resultado_sim.trayectorias}

    # --- Comparación de flujos ---
    p_cal_comb = {}
    if comb_eval.get("estado") == "EVALUADO":
        p_cal_comb = {
            k: float(v) for k, v in
            comb_eval.get("p_calibrada_por_unidad", {}).items()
        }

    flujos = comparar_flujos(
        unidades=particiones.test,
        referencia_por_unidad=referencia_por_unidad,
        trayectorias_por_unidad=trayectorias_por_unidad,
        juicios=juicios, combinadas=combinadas,
        p_calibrada_combinada=p_cal_comb, particion="TEST",
    )
    print(f"[Flujos] H-SIM brier={flujos['flujos']['H-SIM']['brier']} "
          f"A-IA brier={flujos['flujos']['A-IA']['brier']} "
          f"H+A brier={flujos['flujos']['H+A']['brier']}")

    # --- Exportación por unidad ---
    unidades_exp = exportar_unidades(
        unidades=muestra, referencia_por_unidad=referencia_por_unidad,
        trayectorias_por_unidad=trayectorias_por_unidad, juicios=juicios,
        combinadas=combinadas, contexto_por_unidad=contexto_por_unidad,
        particion_por_unidad=particion_por_unidad,
        p_calibrada_por_unidad=p_cal_comb,
    )

    # --- Verificación de integridad de la fuente ---
    integridad = lector.verificar_no_modificado()

    # --- Ensamblado del resultado CORP ---
    corp: dict = {
        "periodo": args.periodo,
        "naturaleza_referencia": NATURALEZA_REFERENCIA,
        "particion_evaluacion": "TEST",
        "particion_ajuste": "TRAIN",
        "por_juez": {},
    }
    for juez, entrada in p789["por_juez"].items():
        if entrada.get("estado") != "EVALUADO":
            corp["por_juez"][juez] = {
                "estado": entrada.get("estado"),
                "motivo": entrada.get("motivo_no_calibrable"),
            }
            continue
        et = entrada["evaluacion_test"]
        corp["por_juez"][juez] = {
            "estado": "EVALUADO",
            "n_test": entrada["n_test"],
            "prevalencia_train": entrada["prevalencia_train"],
            "prevalencia_test": entrada["prevalencia_test"],
            "tabla_confiabilidad_antes": et["evaluacion_test"]["tabla_confiabilidad"]
            if "evaluacion_test" in et else None,
            "metricas_antes": et["metricas_antes"],
            "metricas_despues": et["metricas_despues"],
            "comparacion": et["comparacion_antes_despues"],
            "linea_base_constante": et["linea_base_constante"],
            "descomposicion_antes": et["descomposicion_brier_antes"],
            "descomposicion_despues": et["descomposicion_brier_despues"],
            "degeneracion": et["degeneracion"],
            "monotonia": et["monotonia"],
            "estabilidad": et["estabilidad"],
            "bloques_isotonicos": et["bloques_isotonicos"],
            "advertencias": et["advertencias"],
        }

    bootstrap_res = {
        "periodo": args.periodo,
        "n_replicas": args.replicas_bootstrap,
        "semilla": SEMILLA_BOOTSTRAP,
        "unidad_remuestreo": "UNIDAD_ANALITICA",
        "particion": "TEST",
        "por_juez": {
            j: e.get("bootstrap") for j, e in p789["por_juez"].items()
            if e.get("estado") == "EVALUADO"
        },
    }

    # --- Escritura de resultados ---
    def escribir(nombre: str, contenido: object) -> None:
        p = res_dir / nombre
        p.write_text(json_dumps(contenido), encoding="utf-8")
        print(f"  -> {nombre} ({p.stat().st_size} bytes)")

    metadatos = {
        "experimento": "R06_SIMULACION_DECISIONES_Y_CALIBRACION",
        "version": VERSION_R06,
        "periodo": args.periodo,
        "fuente": {"archivo": ruta.name, "sha256_antes": hash_antes,
                   "sha256_despues": integridad["sha256_actual"],
                   "no_modificado": integridad["no_modificado"]},
        "semilla_principal": SEMILLA_PRINCIPAL,
        "semilla_particion": SEMILLA_PARTICION,
        "semilla_bootstrap": SEMILLA_BOOTSTRAP,
        "n_replicas_bootstrap": args.replicas_bootstrap,
        "tamano_muestra": len(muestra),
        "naturaleza_referencia": NATURALEZA_REFERENCIA,
        "estado_simulacion": "SIMULACION_EJECUTADA",
        "estado_evaluacion": "EVALUACION_ESTADISTICA_EJECUTADA",
        "estado_validacion_humana": ESTADO_VALIDACION_HUMANA,
        "estado_validacion_institucional": ESTADO_VALIDACION_INSTITUCIONAL,
        "bitacora_pasos": ejec.bitacora,
        "integridad_fuente": integridad,
        "tiempo_total_segundos": None,
    }

    escribir("METADATOS_R06.json", metadatos)
    escribir("PASO_01_UNIDAD_ANALITICA_R06.json", p1)
    escribir("PASO_02_EVIDENCIAS_R06.json", p2)
    escribir("RESULTADOS_SIMULACION_HUMANA_R06.json", p34)
    escribir("RESULTADOS_JUECES_R06.json", p5)
    escribir("PASO_06_PARTICIONES_R06.json", p6_tmp)
    # --- RESULTADOS_PAV_R06.json ---
    #
    # **Corrección de un defecto de publicación medido.** La primera versión de
    # este volcado construía un subconjunto «trimado» de la evaluación: publicaba
    # bloques, monotonía y métricas, pero **descartaba** lo que el motor sí había
    # calculado — las series por unidad, la matriz de confusión, la selección de
    # `n_min_bloque`, la acotación de Laplace y la comparación contra el PAV puro.
    #
    # El efecto era grave para la auditabilidad: el motor calculaba las
    # correcciones pero el artefacto no las contenía, de modo que un auditor no
    # podía verificar por qué se eligió cada parámetro ni reproducir la curva de
    # confiabilidad unidad a unidad. Lo detectó el agente graficador al comprobar
    # las claves contra el JSON real.
    #
    # Ahora se publica la estructura completa de la evaluación, sin recortes.
    pav_publicado: dict = {
        "periodo": args.periodo,
        "particion_ajuste": "TRAIN",
        "particion_evaluacion": "TEST",
        "advertencia_interpretacion": ADVERTENCIA_CALIBRACION_VS_DISCRIMINACION,
        "por_juez": {},
    }
    for j, e in p789["por_juez"].items():
        if e.get("estado") != "EVALUADO":
            pav_publicado["por_juez"][j] = {
                "estado": e.get("estado"),
                "motivo": e.get("motivo_no_calibrable"),
            }
            continue
        et = e.get("evaluacion_test") or {}
        pav_publicado["por_juez"][j] = {
            "estado": "EVALUADO",
            "n_ajuste": e.get("n_train"),
            "n_test": e.get("n_test"),
            "prevalencia_train": e.get("prevalencia_train"),
            "prevalencia_validation": e.get("prevalencia_validation"),
            "prevalencia_test": e.get("prevalencia_test"),
            # Correcciones aplicadas al calibrador, con su justificación.
            "seleccion_n_min_bloque": e.get("seleccion_n_min_bloque"),
            "regularizacion_bloques": et.get("regularizacion_bloques"),
            "comparacion_pav_puro_vs_regularizado": et.get(
                "comparacion_pav_puro_vs_regularizado"),
            # Estructura del calibrador.
            "bloques_isotonicos": et.get("bloques_isotonicos"),
            "monotonia": et.get("monotonia"),
            "degeneracion": et.get("degeneracion"),
            "estabilidad": et.get("estabilidad"),
            # Series por unidad: permiten reproducir cada métrica y auditar
            # qué unidad produjo cada punto de la curva.
            "series_por_unidad": e.get("series_por_unidad"),
            "p_calibrada_por_unidad": e.get("p_calibrada_por_unidad"),
            "p_calibrada_validation_por_unidad": e.get(
                "p_calibrada_validation_por_unidad"),
            "matriz_confusion": e.get("matriz_confusion"),
            # Métricas.
            "metricas_antes": et.get("metricas_antes"),
            "metricas_despues": et.get("metricas_despues"),
            "comparacion_antes_despues": et.get("comparacion_antes_despues"),
            "linea_base_constante": et.get("linea_base_constante"),
            "descomposicion_brier_antes": et.get("descomposicion_brier_antes"),
            "descomposicion_brier_despues": et.get("descomposicion_brier_despues"),
            "advertencias": et.get("advertencias"),
            "paso_a_paso": e.get("paso_a_paso"),
        }
    escribir("RESULTADOS_PAV_R06.json", pav_publicado)
    escribir("RESULTADOS_CORP_R06.json", corp)
    escribir("RESULTADOS_BOOTSTRAP_R06.json", bootstrap_res)
    escribir("COMPARACION_FLUJOS_R06.json", flujos)
    escribir("RESULTADOS_UNIDADES_R06.json", unidades_exp)
    escribir("PASO_10_MEJORA_R06A.json", p10)
    escribir("VERIFICACIONES_R06.json", {
        "trazabilidad": p34["trazabilidad"],
        "no_circularidad": p34["no_circularidad"],
        "no_fuga_particiones": p6_tmp["verificacion_no_fuga"],
        "test_reservado": p789["verificacion_test_reservado"],
        "integridad_fuente": integridad,
        "pesos_roles": p34.get("verificacion_pesos"),
        "pesos_jueces": p5["verificacion_pesos"],
    })

    total = time.perf_counter() - ejec.t0
    print(f"[R06] Completado en {total:.1f}s")
    print(f"[R06] Fuente no modificada: {integridad['no_modificado']}")

    # --- Exportación Excel (columna de etapa + probabilidades por agente) ---
    if not args.sin_excel:
        from app.services.r06_exportacion import exportar_r06

        exp_dir = raiz_sprint / "05_EXPORTACIONES"
        exp_dir.mkdir(parents=True, exist_ok=True)
        sufijo = "2026_1S" if args.periodo == "2026-1S" else args.periodo.replace("-", "_")
        destino = exp_dir / f"OFERTA_{sufijo}_R06_TRAZABILIDAD.xlsx"
        try:
            # El exportador recibe la estructura CORP completa, que ya contiene
            # métricas antes/después, línea base, bloques y monotonía por juez.
            resumen = exportar_r06(
                ruta_salida=destino, unidades=unidades_exp, simulacion=p34,
                jueces=p5, pav=corp, flujos=flujos, metadatos=metadatos,
            )
            print(f"[Excel] {destino.name} ({resumen['bytes']} bytes) "
                  f"hojas={resumen['hojas']}")
            (exp_dir / f"MANIFIESTO_EXPORTACION_{sufijo}.json").write_text(
                json_dumps(resumen), encoding="utf-8"
            )
        except Exception as exc:  # noqa: BLE001
            # Un fallo de exportación no debe invalidar los resultados científicos
            # ya escritos, pero SÍ debe declararse: no se oculta.
            print(f"[Excel] FALLO: {type(exc).__name__}: {exc}", file=sys.stderr)
            (exp_dir / f"FALLO_EXPORTACION_{sufijo}.json").write_text(
                json_dumps({"error": f"{type(exc).__name__}: {exc}",
                            "periodo": args.periodo}), encoding="utf-8"
            )
            return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
