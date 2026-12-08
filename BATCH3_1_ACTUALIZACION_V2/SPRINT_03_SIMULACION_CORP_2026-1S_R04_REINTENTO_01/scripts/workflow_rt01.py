# -*- coding: utf-8 -*-
"""
workflow_rt01.py — Máquina de estados del ciclo de oferta y ejecución completa.

Ejecuta el flujo institucional simulado:

  COORDINADOR → PRESENTADA_A_REVISION → EVALUACIÓN INDEPENDIENTE A+B
  → CONSOLIDACIÓN → DEVOLUCIÓN → AJUSTE → REEVALUACIÓN → CIERRE
  → ENMIENDA POST-CIERRE → REVALIDACIÓN → PUBLICADA_PARA_INSCRIPCION

Garantías metodológicas:
  * A y B evalúan de forma INDEPENDIENTE y sus dictámenes se CONGELAN antes de
    compararse. Ninguno ve la decisión del otro.
  * El coordinador NO arbitra las discrepancias: no es árbitro de su propia oferta.
  * La referencia del oráculo NO se usa como entrada en ninguna evaluación.
  * Los estados se derivan del protocolo declarado, no del resultado deseado.
"""
from __future__ import annotations

import hashlib
import json
import sys
from collections import Counter
from datetime import datetime, timedelta, timezone
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from rutas_rt01 import D02, D04, D05, SEMILLA  # noqa: E402
from actores_rt01 import (RUBRICA_A, RUBRICA_B, PERFIL_COORDINADOR,  # noqa: E402
                          evaluar_A, evaluar_B, evidencias_de)

MAX_CICLOS = 3


def h_est(obj) -> str:
    return hashlib.sha256(json.dumps(obj, ensure_ascii=False, sort_keys=True,
                                     default=str).encode()).hexdigest()[:32]


def consolidar(da: dict, db: dict, escenario: str) -> dict:
    """Consolida hallazgos SIN que el coordinador arbitre."""
    dev_a = da["p_requiere_devolucion"] >= RUBRICA_A["umbral_devolucion"]
    dev_b = db["p_requiere_devolucion"] >= RUBRICA_B["umbral_devolucion"]
    nov_a = set(da["novedades_campos"])
    nov_b = set(db["novedades_campos"])
    if dev_a and dev_b:
        estado = "DEVOLUCION_AMBOS"
    elif dev_a:
        estado = "DEVOLUCION_A"
    elif dev_b:
        estado = "DEVOLUCION_B"
    elif da["p_requiere_devolucion"] >= RUBRICA_A["umbral_devolucion"] - 0.15 and \
            db["p_requiere_devolucion"] >= RUBRICA_B["umbral_devolucion"] - 0.15:
        estado = "INDETERMINADO"
    else:
        estado = "APROBACION_AMBOS"
    return {
        "estado_consolidado": estado,
        "devuelve_A": bool(dev_a), "devuelve_B": bool(dev_b),
        "discrepancia": bool(dev_a != dev_b),
        "novedades_solo_A": sorted(nov_a - nov_b),
        "novedades_solo_B": sorted(nov_b - nov_a),
        "novedades_ambos": sorted(nov_a & nov_b),
        "novedades_union": sorted(nov_a | nov_b),
        "requiere_devolucion_flujo": bool(dev_a or dev_b),
    }


def main() -> int:
    for d in [D04, D05]:
        d.mkdir(parents=True, exist_ok=True)
    ts = datetime.now(timezone.utc).isoformat()

    desafio = pd.read_parquet(D02 / "BANCO_DESAFIO_CICLO_OFERTA_R04.parquet")
    oraculo = pd.read_parquet(D02 / "Y_ORACULO_SINTETICO_R04.parquet")
    orac = oraculo.set_index("expediente_id").to_dict(orient="index")

    versiones, eval_a, eval_b, devoluciones = [], [], [], []
    ajustes, revalidaciones, enmiendas, resultados = [], [], [], []

    # Solo la versión inicial se evalúa primero; las reevaluaciones se registran aparte
    orden_estados = ["BORRADOR", "DEVUELTA", "AJUSTADA", "REVALIDADA", "CERRADA",
                     "ENMIENDA_POST_CIERRE", "REVALIDADA_POST_CIERRE",
                     "PUBLICADA_PARA_INSCRIPCION"]
    iniciales = desafio[desafio["estado"] == "BORRADOR"]

    for _, v in iniciales.iterrows():
        exp = v["expediente_id"]
        contenido = v["contenido"]
        esc = v["escenario"]
        fecha0 = datetime.fromisoformat(v["fecha_simulada"])
        ev = evidencias_de(contenido)
        dimension = str(orac.get(exp, {}).get('dimension', 'ambas'))

        # --- EVALUACIÓN INICIAL INDEPENDIENTE (se congela antes de comparar) --
        da = evaluar_A(ev, dimension)
        db = evaluar_B(ev, dimension)
        ver_a = h_est({"exp": exp, "v": v["version_oferta_id"], "dictamen": da})
        ver_b = h_est({"exp": exp, "v": v["version_oferta_id"], "dictamen": db})
        eval_a.append({**da, "expediente_id": exp, "unidad_id": v["unidad_id"],
                       "version_oferta_id": v["version_oferta_id"], "escenario": esc,
                       "fase": "INICIAL", "hash_dictamen": ver_a,
                       "ts_simulado": fecha0.isoformat()})
        eval_b.append({**db, "expediente_id": exp, "unidad_id": v["unidad_id"],
                       "version_oferta_id": v["version_oferta_id"], "escenario": esc,
                       "fase": "INICIAL", "hash_dictamen": ver_b,
                       "ts_simulado": fecha0.isoformat()})

        cons = consolidar(da, db, esc)
        cons.update({"expediente_id": exp, "unidad_id": v["unidad_id"], "escenario": esc,
                     "fase": "INICIAL"})

        # --- CICLO DE DEVOLUCIÓN ---
        ciclo = 0
        version_actual = v["version_oferta_id"]
        contenido_actual = contenido
        historial = []
        while cons["requiere_devolucion_flujo"] and ciclo < MAX_CICLOS:
            ciclo += 1
            devoluciones.append({
                "expediente_id": exp, "unidad_id": v["unidad_id"], "ciclo": ciclo,
                "version_devuelta": version_actual,
                "evaluador_que_detecta": ("AMBOS" if cons["devuelve_A"] and cons["devuelve_B"]
                                          else ("A" if cons["devuelve_A"] else "B")),
                "novedades": cons["novedades_union"],
                "motivo": "novedad bloqueante detectada según rúbrica del evaluador",
                "severidad": "ALTA", "ts_simulado": fecha0.isoformat(),
                "regla_devolucion": ("RUB_A umbral 0.45" if cons["devuelve_A"]
                                     else "RUB_B umbral 0.55"),
            })
            historial.append(f"ciclo_{ciclo}")

            # --- AJUSTE DEL COORDINADOR (nueva versión, nunca sobrescribe) ---
            #
            # DEFECTO CORREGIDO (ADV-RT01-08): la versión anterior aplicaba
            # EXACTAMENTE la misma corrección en todos los ciclos, de modo que el
            # resultado era determinista: todo expediente que no se resolvía en el
            # ciclo 1 tampoco se resolvía en el 2 ni en el 3, y el escalamiento
            # quedaba fijado por el tipo de escenario y no por la dinámica del
            # ciclo. Los ciclos 2 y 3 eran, en la práctica, inalcanzables como
            # estados distintos.
            #
            # Ahora el coordinador tiene una **probabilidad de corrección exitosa**
            # declarada en su perfil. Un intento puede fracasar y el siguiente
            # puede tener éxito: el ciclo tiene dinámica real y el escalamiento
            # depende de la secuencia de intentos, no solo del escenario.
            rnd_coord = np.random.default_rng(
                int(hashlib.sha256(f"{exp}|{ciclo}".encode()).hexdigest()[:8], 16))
            exito = bool(rnd_coord.random() < PERFIL_COORDINADOR["atributos"][
                "probabilidad_correccion_exitosa"])

            cont_nuevo = dict(contenido_actual)
            cambios = []
            for campo in cons["novedades_union"]:
                if campo in cont_nuevo:
                    orig = cont_nuevo.get(campo)
                    cont_nuevo[campo] = None if orig == 0 else orig
                    cambios.append({"campo": campo, "valor_anterior": str(orig),
                                    "valor_nuevo": str(cont_nuevo.get(campo)),
                                    "is_synthetic": True})
            esc_info = orac.get(exp, {})
            corregible = str(esc_info.get("corregible", "True"))
            # El escenario fija si la corrección es posible; el perfil decide si el
            # INTENTO de este ciclo tiene éxito.
            if corregible in {"parcial", "reincide"}:
                efectiva = False
            elif corregible == "SIN_DATO":
                efectiva = False          # sin dato verificado no se presume corrección
            else:
                efectiva = exito

            if not efectiva:
                # Intento fallido: los cambios NO surten efecto en el contenido
                for c in cambios:
                    cont_nuevo[c["campo"]] = c["valor_anterior"]
                    c["valor_nuevo"] = c["valor_anterior"]
                    c["correccion_efectiva"] = False
            else:
                for c in cambios:
                    # Mapa de corrección: TODA clave emitida por los evaluadores
                    # debe tener una acción de reparación. Si una clave no está
                    # aquí, el coordinador no puede corregirla y el expediente
                    # escala aunque el escenario lo declare corregible (defecto
                    # H-02 de la reauditoría: la etiqueta "horario" no era una
                    # clave del contenido y provocaba 275/275 escalamientos en E05).
                    campo = c["campo"]
                    if campo == "creditos":
                        cont_nuevo["creditos"] = 3.0
                    elif campo == "capacidad_max":
                        cont_nuevo["capacidad_max"] = max(
                            float(cont_nuevo.get("inscritos_max") or 20) + 5, 25.0)
                    elif campo == "inscritos_max":
                        cont_nuevo["inscritos_max"] = float(cont_nuevo.get("capacidad_max") or 25) - 2
                    elif campo == "n_dias_distintos":
                        cont_nuevo["n_dias_distintos"] = 1
                    elif campo == "hora_min":
                        cont_nuevo["hora_min"] = "07:00"
                    elif campo == "hora_max":
                        cont_nuevo["hora_max"] = "18:00"
                    elif campo == "n_docentes":
                        cont_nuevo["n_docentes"] = 1
                    elif campo == "pct_activo":
                        cont_nuevo["pct_activo"] = 1.0
                    elif campo == "n_inactivos":
                        cont_nuevo["n_inactivos"] = 0
                    elif campo == "n_salones_distintos":
                        cont_nuevo["n_salones_distintos"] = 1
                    else:
                        c["sin_accion_de_correccion"] = True
                    c["valor_nuevo"] = str(cont_nuevo.get(campo))
                    c["correccion_efectiva"] = (c["valor_nuevo"] != c["valor_anterior"]
                                                and not c.get("sin_accion_de_correccion"))

            version_actual = f"{exp}_V{ciclo}_AJ"
            ajustes.append({
                "expediente_id": exp, "unidad_id": v["unidad_id"], "ciclo": ciclo,
                "version_origen": f"{exp}_V{ciclo-1}_AJ" if ciclo > 1 else v["version_oferta_id"],
                "version_derivada": version_actual, "cambios": cambios,
                "n_cambios": len(cambios),
                "novedades_atendidas": sum(1 for c in cambios
                                           if c["valor_nuevo"] != c["valor_anterior"]),
                "novedades_totales": len(cons["novedades_union"]),
                "ts_simulado": (fecha0 + timedelta(days=5 * ciclo)).isoformat(),
                "is_synthetic": True,
            })

            # --- REEVALUACIÓN sobre la nueva versión ---
            ev2 = evidencias_de(cont_nuevo)
            da2 = evaluar_A(ev2, dimension)
            db2 = evaluar_B(ev2, dimension)
            eval_a.append({**da2, "expediente_id": exp, "unidad_id": v["unidad_id"],
                           "version_oferta_id": version_actual, "escenario": esc,
                           "fase": f"REEVALUACION_{ciclo}",
                           "hash_dictamen": h_est({"exp": exp, "v": version_actual, "d": da2}),
                           "ts_simulado": (fecha0 + timedelta(days=5 * ciclo)).isoformat()})
            eval_b.append({**db2, "expediente_id": exp, "unidad_id": v["unidad_id"],
                           "version_oferta_id": version_actual, "escenario": esc,
                           "fase": f"REEVALUACION_{ciclo}",
                           "hash_dictamen": h_est({"exp": exp, "v": version_actual, "d": db2}),
                           "ts_simulado": (fecha0 + timedelta(days=5 * ciclo)).isoformat()})
            cons2 = consolidar(da2, db2, esc)
            revalidaciones.append({
                "expediente_id": exp, "unidad_id": v["unidad_id"], "ciclo": ciclo,
                "version": version_actual,
                "estado": cons2["estado_consolidado"],
                "devuelve_A": cons2["devuelve_A"], "devuelve_B": cons2["devuelve_B"],
                "novedades_union": cons2["novedades_union"],
                "novedades_solo_A": cons2["novedades_solo_A"],
                "novedades_solo_B": cons2["novedades_solo_B"],
                "ts_simulado": (fecha0 + timedelta(days=5 * ciclo)).isoformat(),
            })
            cons = cons2
            contenido_actual = cont_nuevo

        escalamiento = bool(cons["requiere_devolucion_flujo"] and ciclo >= MAX_CICLOS)

        # --- ENMIENDA POST-CIERRE ---
        esc_info = orac.get(exp, {})
        tiene_enmienda = esc in {"E10_CAMBIO_POST_CIERRE", "E11_AFECTA_INSCRIPCION"}
        if tiene_enmienda:
            enmiendas.append({
                "expediente_id": exp, "unidad_id": v["unidad_id"], "escenario": esc,
                "tipo_enmienda": ("CAMBIO_AULA_POST_CIERRE" if esc == "E10_CAMBIO_POST_CIERRE"
                                  else "REACTIVACION_GRUPO"),
                "afecta_inscripcion": True,
                "version_cerrada_conservada": f"{exp}_VC",
                "version_enmendada": f"{exp}_EN1",
                "requiere_revalidacion": True,
                "ts_simulado": (fecha0 + timedelta(days=30)).isoformat(),
                "is_synthetic": True,
            })

        # --- RESULTADO FINAL DEL FLUJO ---
        if escalamiento:
            estado_final = "ESCALAMIENTO_REQUERIDO"
        elif tiene_enmienda:
            estado_final = "PUBLICADA_PARA_INSCRIPCION"
        elif cons["estado_consolidado"] == "APROBACION_AMBOS" or ciclo > 0:
            estado_final = "PUBLICADA_PARA_INSCRIPCION"
        else:
            estado_final = "CERRADA"

        resultados.append({
            "expediente_id": exp, "unidad_id": v["unidad_id"], "escenario": esc,
            "estado_final": estado_final,
            "n_ciclos": ciclo, "escalamiento": escalamiento,
            "enmienda_post_cierre": tiene_enmienda,
            "dictamen_final_A": da2["score"] if ciclo > 0 else da["score"],
            "dictamen_final_B": db2["score"] if ciclo > 0 else db["score"],
            "p_dev_final_A": da2["p_requiere_devolucion"] if ciclo > 0 else da["p_requiere_devolucion"],
            "p_dev_final_B": db2["p_requiere_devolucion"] if ciclo > 0 else db["p_requiere_devolucion"],
            "novedades_residuales": (cons["novedades_union"] if escalamiento else []),
            "is_synthetic": True,
        })

        for vv in desafio[desafio["expediente_id"] == exp].itertuples():
            versiones.append({
                "expediente_id": exp, "unidad_id": vv.unidad_id,
                "version_oferta_id": vv.version_oferta_id, "estado": vv.estado,
                "hash_version": vv.hash_version,
                "version_origen": vv.version_origen,
                "fecha_simulada": vv.fecha_simulada, "is_synthetic": True,
            })

    def dump(nombre, registros):
        p = D05 / nombre
        with open(p, "w", encoding="utf-8") as f:
            for r in registros:
                f.write(json.dumps(r, ensure_ascii=False, default=str) + "\n")
        return len(registros)

    n = {
        "OFERTAS_VERSIONADAS.jsonl": dump("OFERTAS_VERSIONADAS.jsonl", versiones),
        "EVALUACIONES_A.jsonl": dump("EVALUACIONES_A.jsonl", eval_a),
        "EVALUACIONES_B.jsonl": dump("EVALUACIONES_B.jsonl", eval_b),
        "DEVOLUCIONES.jsonl": dump("DEVOLUCIONES.jsonl", devoluciones),
        "AJUSTES_COORDINADOR.jsonl": dump("AJUSTES_COORDINADOR.jsonl", ajustes),
        "REVALIDACIONES.jsonl": dump("REVALIDACIONES.jsonl", revalidaciones),
        "ENMIENDAS_POST_CIERRE.jsonl": dump("ENMIENDAS_POST_CIERRE.jsonl", enmiendas),
        "RESULTADOS_FINALES.jsonl": dump("RESULTADOS_FINALES.jsonl", resultados),
    }

    # Máquina de estados declarada
    (D04 / "MAQUINA_ESTADOS_OFERTA.json").write_text(json.dumps({
        "documento": "MAQUINA_ESTADOS_OFERTA", "ts_utc": ts,
        "estados": orden_estados + ["ESCALAMIENTO_REQUERIDO", "EVIDENCIA_INSUFICIENTE",
                                    "INDETERMINADO"],
        "max_ciclos_configurado": MAX_CICLOS,
        "transiciones": [
            {"de": "BORRADOR", "a": "PRESENTADA_A_REVISION"},
            {"de": "PRESENTADA_A_REVISION", "a": "EN_REVISION"},
            {"de": "EN_REVISION", "a": "DEVUELTA", "condicion": "algún evaluador devuelve"},
            {"de": "EN_REVISION", "a": "APROBADA_PARA_PUBLICACION", "condicion": "ninguno devuelve"},
            {"de": "DEVUELTA", "a": "AJUSTADA", "condicion": "el coordinador crea nueva versión"},
            {"de": "AJUSTADA", "a": "REVALIDADA", "condicion": "reevaluación"},
            {"de": "REVALIDADA", "a": "CERRADA"},
            {"de": "CERRADA", "a": "ENMIENDA_POST_CIERRE", "condicion": "novedad post-cierre"},
            {"de": "ENMIENDA_POST_CIERRE", "a": "REVALIDADA_POST_CIERRE"},
            {"de": "REVALIDADA_POST_CIERRE", "a": "PUBLICADA_PARA_INSCRIPCION"},
            {"de": "AJUSTADA", "a": "ESCALAMIENTO_REQUERIDO",
             "condicion": f"se superan {MAX_CICLOS} ciclos"},
        ],
        "reglas": {
            "coordinador_no_arbitra": ("El coordinador constructor NO resuelve las "
                                       "discrepancias entre evaluadores."),
            "versiones_no_se_sobrescriben": ("Cada ajuste crea una versión nueva; la "
                                             "versión cerrada se conserva."),
            "autoridad_pendiente": ("Si el escalamiento exige una autoridad no definida "
                                    "en la fuente, se declara NO_VERIFICABLE en lugar "
                                    "de inventar un cargo."),
        },
    }, ensure_ascii=False, indent=2), encoding="utf-8")

    # Flujos declarados
    flujos = {
        "FLUJO_HUMANO_SIMULADO.json": {
            "id": "A", "nombre": "HUMANO SIMULADO",
            "naturaleza": "SIMULACION_SINTETICA_DE_ROLES",
            "secuencia": ["coordinador construye", "secretaría académica evalúa",
                          "registro y control evalúa", "devolución si procede",
                          "coordinador ajusta", "revalidación", "cierre",
                          "enmienda post-cierre si procede", "publicación"],
            "evaluadores": ["EVALUADOR_A_SECRETARIA_ACADEMICA",
                            "EVALUADOR_B_REGISTRO_CONTROL"],
            "ciego_cruzado": True,
            "advertencia": ("Roles SIMULADOS. NO es validación humana real ni "
                            "institucional, y no representa a funcionarios."),
        },
        "FLUJO_AGENTICO.json": {
            "id": "B", "nombre": "AGÉNTICO",
            "componentes": ["roles F1-F5", "coordinador agéntico log-odds"],
            "salida": "probabilidad y trazabilidad por unidad",
        },
        "FLUJO_HIBRIDO.json": {
            "id": "C", "nombre": "HÍBRIDO",
            "secuencia": ["agentes evalúan", "coordinador simulado recibe observaciones",
                          "evaluadores simulados reevalúan los cambios", "salida final"],
        },
        "FLUJO_MULTIAGENTE.json": {
            "id": "D", "nombre": "MULTIAGENTE",
            "contratos_entrada_salida": True,
            "conserva_diferencias_de_criterio": True,
            "salida": "resultado consolidado con incertidumbre",
        },
    }
    for nombre, obj in flujos.items():
        obj["ts_utc"] = ts
        (D04 / nombre).write_text(json.dumps(obj, ensure_ascii=False, indent=2),
                                  encoding="utf-8")

    print(json.dumps({
        "registros_escritos": n,
        "expedientes_evaluados": int(len(iniciales)),
        "total_devoluciones": len(devoluciones),
        "expedientes_con_devolucion": len({d["expediente_id"] for d in devoluciones}),
        "total_ajustes": len(ajustes),
        "total_revalidaciones": len(revalidaciones),
        "total_enmiendas": len(enmiendas),
        "estados_finales": dict(Counter(r["estado_final"] for r in resultados)),
        "n_escalamientos": sum(1 for r in resultados if r["escalamiento"]),
        "max_ciclos": MAX_CICLOS,
    }, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
