# -*- coding: utf-8 -*-
"""
escenarios_rt01.py — Overlay de novedades sintéticas y banco de desafío.

MODELO CONCEPTUAL DEL REINTENTO
===============================
La unidad de observación ya no es solo la unidad de oferta: es el CICLO DE VIDA
de su gestión. Se conservan dos niveles:

  Nivel 1 — Unidad de oferta:  Periodo + Id. Asignatura + Grupo
  Nivel 2 — Expediente de gestión: contiene versiones de esa unidad
            (inicial, devuelta, ajustada, aprobada, cerrada, enmendada,
             republicada).

La fuente 2026-1S es una FOTOGRAFÍA de la oferta: no contiene el historial de
devoluciones que ocurrieron realmente. Por tanto TODOS los ciclos son
SIMULACIONES declaradas y nunca se presentan como proceso institucional real.

Diseño de las novedades:
  * NO se sortean al azar sin justificación. Cada novedad se DERIVA de un
    escenario declarado y versionado, y se aplica como una transformación
    determinista sobre el contenido seudonimizado.
  * Cada transformación registra el campo, el valor original seudonimizado, el
    valor sintético, el tipo de novedad y la regla aplicada.
  * Nada de la fuente original se modifica: el overlay es una capa aparte.
"""
from __future__ import annotations

import hashlib
import json
import random
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from rutas_rt01 import D02, D01, SEMILLA  # noqa: E402

# --------------------------------------------------------------------------
# Catálogo de escenarios (declarado ANTES de generar)
# --------------------------------------------------------------------------
# Cada escenario declara: qué novedad introduce, por qué dimensión es detectable
# y qué corrección la resuelve. NO se afirma que correspondan a infracciones
# institucionales reales: son pruebas de comportamiento del simulador.
ESCENARIOS = {
    "E01_SIN_NOVEDAD": {
        "descripcion": "Oferta correcta sin novedad.",
        "novedad": False, "dimension": None, "requiere_devolucion": False,
        "corregible": None, "peso": 0.22,
    },
    "E02_NOVEDAD_ACADEMICA": {
        "descripcion": "Falta declaración de créditos; afecta coherencia académica.",
        "novedad": True, "dimension": "academica", "requiere_devolucion": True,
        "corregible": True, "peso": 0.11,
        "regla": "REGLA_SIMULADA_NO_VERIFICADA: la propuesta debe declarar créditos.",
    },
    "E03_NOVEDAD_OPERATIVA": {
        "descripcion": "Capacidad ausente; afecta viabilidad de registro.",
        "novedad": True, "dimension": "operativa", "requiere_devolucion": True,
        "corregible": True, "peso": 0.11,
        "regla": "REGLA_SIMULADA_NO_VERIFICADA: el grupo debe declarar capacidad.",
    },
    "E04_NOVEDAD_SIMULTANEA": {
        "descripcion": "Novedad académica y operativa a la vez.",
        "novedad": True, "dimension": "ambas", "requiere_devolucion": True,
        "corregible": True, "peso": 0.08,
    },
    "E05_INFORMACION_INCOMPLETA": {
        "descripcion": "Sin horario declarado; expediente insuficiente.",
        "novedad": True, "dimension": "academica", "requiere_devolucion": True,
        "corregible": True, "peso": 0.08,
    },
    "E06_INFORMACION_CONTRADICTORIA": {
        "descripcion": "Inscritos superan la capacidad declarada.",
        "novedad": True, "dimension": "ambas", "requiere_devolucion": True,
        "corregible": True, "peso": 0.08,
    },
    "E07_NOVEDAD_HORARIO_GRUPO": {
        "descripcion": "Horario fuera del rango declarado del período.",
        "novedad": True, "dimension": "operativa", "requiere_devolucion": True,
        "corregible": True, "peso": 0.07,
    },
    "E08_INCONSISTENCIA_DOCENTE": {
        "descripcion": "Unidad sin docente asignado.",
        "novedad": True, "dimension": "operativa", "requiere_devolucion": True,
        "corregible": True, "peso": 0.07,
    },
    "E09_DIFERENCIA_VERSION": {
        "descripcion": "La versión ajustada difiere de la inicial en más de un campo.",
        "novedad": True, "dimension": "academica", "requiere_devolucion": False,
        "corregible": True, "peso": 0.05,
    },
    "E10_CAMBIO_POST_CIERRE": {
        "descripcion": "Cambio de aula o grupo después del cierre.",
        "novedad": True, "dimension": "operativa", "requiere_devolucion": True,
        "corregible": True, "peso": 0.05,
    },
    "E11_AFECTA_INSCRIPCION": {
        "descripcion": "Modificación que impide la inscripción del grupo.",
        "novedad": True, "dimension": "operativa", "requiere_devolucion": True,
        "corregible": True, "peso": 0.04,
    },
    "E12_CASO_LIMITROFE": {
        "descripcion": "Evidencia insuficiente para decisión categórica.",
        "novedad": True, "dimension": "indeterminada", "requiere_devolucion": False,
        "corregible": None, "peso": 0.03,
    },
    "E13_ASIMETRICO": {
        "descripcion": "Novedad relevante para registro pero marginal para secretaría.",
        "novedad": True, "dimension": "operativa_sutil", "requiere_devolucion": True,
        "corregible": True, "peso": 0.04,
    },
    "E14_CORRECCION_PARCIAL": {
        "descripcion": "El coordinador corrige solo una parte de lo observado.",
        "novedad": True, "dimension": "ambas", "requiere_devolucion": True,
        "corregible": "parcial", "peso": 0.04,
    },
    "E15_REINCIDENCIA": {
        "descripcion": "La novedad reaparece tras una primera corrección.",
        "novedad": True, "dimension": "operativa", "requiere_devolucion": True,
        "corregible": "reincide", "peso": 0.03,
    },
}


def h_estable(obj) -> str:
    return hashlib.sha256(json.dumps(obj, ensure_ascii=False, sort_keys=True,
                                     default=str).encode()).hexdigest()


def sel_escenario(rnd: random.Random) -> str:
    claves = list(ESCENARIOS.keys())
    pesos = [ESCENARIOS[k]["peso"] for k in claves]
    return rnd.choices(claves, weights=pesos, k=1)[0]


def novedad_de(esc: str) -> dict:
    """Transformación determinista sobre el contenido de una unidad."""
    e = ESCENARIOS[esc]
    return {"escenario": esc, "novedad": e["novedad"], "dimension": e["dimension"],
            "requiere_devolucion": e["requiere_devolucion"],
            "corregible": e["corregible"], "regla": e.get("regla")}


def aplicar_novedad(u: dict, esc: str) -> tuple[dict, list[dict]]:
    """Devuelve (contenido_sintetico, cambios).

    Cada cambio registra campo, valor original seudonimizado, valor sintético,
    tipo de novedad y regla aplicada. NO introduce datos personales.
    """
    c = dict(u)
    cambios: list[dict] = []

    def cambia(campo, valor, tipo, motivo):
        orig = c.get(campo)
        c[campo] = valor
        cambios.append({
            "campo": campo,
            "valor_original_seudonimizado": (None if orig is None else str(orig)),
            "valor_sintetico": (None if valor is None else str(valor)),
            "tipo_novedad": tipo, "motivo": motivo,
            "regla_aplicada": ESCENARIOS[esc].get("regla", "TRANSFORMACION_SINTETICA"),
            "is_synthetic": True,
        })

    if esc == "E01_SIN_NOVEDAD":
        pass
    elif esc == "E02_NOVEDAD_ACADEMICA":
        cambia("creditos", None, "academica", "créditos no declarados")
    elif esc == "E03_NOVEDAD_OPERATIVA":
        cambia("capacidad_max", None, "operativa", "capacidad no declarada")
    elif esc == "E04_NOVEDAD_SIMULTANEA":
        cambia("creditos", None, "academica", "créditos no declarados")
        cambia("capacidad_max", None, "operativa", "capacidad no declarada")
    elif esc == "E05_INFORMACION_INCOMPLETA":
        cambia("n_dias_distintos", 0, "academica", "sin horario declarado")
        cambia("hora_min", None, "academica", "sin hora de inicio")
    elif esc == "E06_INFORMACION_CONTRADICTORIA":
        cap = c.get("capacidad_max") or 10.0
        cambia("inscritos_max", float(cap) * 2.0, "ambas",
               "inscritos superan la capacidad declarada")
    elif esc == "E07_NOVEDAD_HORARIO_GRUPO":
        cambia("hora_max", "23:59", "operativa", "horario fuera del rango del período")
    elif esc == "E08_INCONSISTENCIA_DOCENTE":
        cambia("n_docentes", 0, "operativa", "unidad sin docente asignado")
    elif esc == "E09_DIFERENCIA_VERSION":
        cambia("n_salones_distintos", int(c.get("n_salones_distintos") or 1) + 1,
               "academica", "cambio de espacio respecto de la versión inicial")
    elif esc == "E10_CAMBIO_POST_CIERRE":
        cambia("n_salones_distintos", int(c.get("n_salones_distintos") or 1) + 2,
               "operativa", "cambio de aula posterior al cierre")
    elif esc == "E11_AFECTA_INSCRIPCION":
        cambia("pct_activo", 0.0, "operativa", "el grupo queda inactivo: no permite inscripción")
        cambia("n_inactivos", int(c.get("n_actividades") or 1), "operativa",
               "todas las actividades inactivas")
    elif esc == "E12_CASO_LIMITROFE":
        cambia("creditos", None, "indeterminada", "crédito no verificable")
        cambia("capacidad_max", None, "indeterminada", "capacidad no verificable")
    elif esc == "E13_ASIMETRICO":
        cambia("capacidad_max", float(c.get("inscritos_max") or 1) - 1.0, "operativa_sutil",
               "capacidad marginalmente inferior a los inscritos")
    elif esc == "E14_CORRECCION_PARCIAL":
        cambia("creditos", None, "academica", "créditos no declarados")
        cambia("capacidad_max", None, "operativa", "capacidad no declarada")
    elif esc == "E15_REINCIDENCIA":
        cambia("capacidad_max", None, "operativa", "capacidad no declarada (reincide)")

    return c, cambios


def main() -> int:
    D02.mkdir(parents=True, exist_ok=True)
    ts = datetime.now(timezone.utc).isoformat()
    rnd = random.Random(SEMILLA)

    und = pd.read_parquet(D01 / "UNIDADES_2026_1S.parquet")
    unidades = und.to_dict(orient="records")

    # ---- BANCO_BASE: la unidad tal como está, seudonimizada -----------------
    base = und.copy()
    base["is_synthetic"] = False
    base["version_oferta_id"] = "V0_ORIGINAL"
    base["expediente_id"] = base["UNIDAD_TOKEN"].map(lambda t: "EXP_" + t[4:20])
    base.to_parquet(D02 / "BANCO_BASE_2026_1S.parquet", index=False)

    # ---- BANCO_DESAFIO: escenarios con ciclo de versiones -------------------
    registros_version, registros_overlay = [], []
    fecha0 = datetime(2026, 1, 26, tzinfo=timezone.utc)
    for idx, u in enumerate(unidades):
        esc = sel_escenario(rnd)
        exp_id = "EXP_" + hashlib.sha256(u["UNIDAD_TOKEN"].encode()).hexdigest()[:16]
        uni_id = u["UNIDAD_TOKEN"]
        contenido_v0, cambios = aplicar_novedad(u, esc)
        fecha = fecha0 + timedelta(hours=idx % 720)

        def version(vid, contenido, estado, padre, fecha, cambios_v, extra=None):
            reg = {
                "version_oferta_id": vid, "expediente_id": exp_id, "unidad_id": uni_id,
                "version_origen": padre, "estado": estado,
                "fecha_simulada": fecha.isoformat(),
                "escenario": esc, "is_synthetic": True,
                "hash_version": h_estable({"v": vid, "c": contenido, "p": padre}),
                "contenido": contenido, "cambios": cambios_v,
            }
            if extra:
                reg.update(extra)
            registros_version.append(reg)
            return reg

        v0 = version(f"{exp_id}_V0", contenido_v0, "BORRADOR", None, fecha, cambios)

        # Estados del ciclo según el escenario
        e = ESCENARIOS[esc]
        req = e["requiere_devolucion"]
        regs_unit = [v0]

        if req:
            v1 = version(f"{exp_id}_V1", contenido_v0, "DEVUELTA", v0["version_oferta_id"],
                         fecha + timedelta(days=2), [], {
                             "novedades": cambios, "requiere_devolucion": True})
            # Ajuste del coordinador
            cont_aj = dict(contenido_v0)
            corregible = e["corregible"]
            cambios_ajuste = []
            if corregible is True:
                for ch in cambios:
                    campo = ch["campo"]
                    cont_aj[campo] = u.get(campo)
                    cambios_ajuste.append({
                        "campo": campo, "valor_anterior": ch["valor_sintetico"],
                        "valor_nuevo": (None if u.get(campo) is None else str(u.get(campo))),
                        "novedad_atendida": True, "is_synthetic": True,
                        "motivo": "corrección del coordinador simulado"})
            elif corregible == "parcial" and cambios:
                ch = cambios[0]
                cont_aj[ch["campo"]] = u.get(ch["campo"])
                cambios_ajuste.append({
                    "campo": ch["campo"], "valor_anterior": ch["valor_sintetico"],
                    "valor_nuevo": (None if u.get(ch["campo"]) is None else str(u.get(ch["campo"]))),
                    "novedad_atendida": True, "is_synthetic": True,
                    "motivo": "corrección parcial: una de dos novedades"})
                for ch in cambios[1:]:
                    cambios_ajuste.append({
                        "campo": ch["campo"], "valor_anterior": ch["valor_sintetico"],
                        "valor_nuevo": ch["valor_sintetico"], "novedad_atendida": False,
                        "is_synthetic": True, "motivo": "novedad NO atendida"})
            elif corregible == "reincide":
                # Corrige y luego reincide: se registra en una versión posterior
                for ch in cambios:
                    cambios_ajuste.append({
                        "campo": ch["campo"], "valor_anterior": ch["valor_sintetico"],
                        "valor_nuevo": ch["valor_sintetico"], "novedad_atendida": False,
                        "is_synthetic": True, "motivo": "corrección intentada sin efecto"})
            v2 = version(f"{exp_id}_V2", cont_aj, "AJUSTADA", v1["version_oferta_id"],
                         fecha + timedelta(days=5), cambios_ajuste,
                         {"novedades_atendidas": sum(1 for c in cambios_ajuste if c["novedad_atendida"]),
                          "novedades_totales": len(cambios)})
            regs_unit.append(v1); regs_unit.append(v2)
            cierre = v2
            # Reincidencia
            if corregible == "reincide":
                cont_re = dict(cont_aj)
                for ch in cambios:
                    cont_re[ch["campo"]] = ch["valor_sintetico"]
                v3 = version(f"{exp_id}_V3", cont_re, "REVALIDADA", v2["version_oferta_id"],
                             fecha + timedelta(days=9), [], {"reincidencia": True})
                regs_unit.append(v3); cierre = v3
        else:
            cierre = v0

        vc = version(f"{cierre['version_oferta_id'].split('_V')[0]}_VC",
                     cierre["contenido"], "CERRADA", cierre["version_oferta_id"],
                     fecha + timedelta(days=15), [])
        regs_unit.append(vc)

        # Enmienda post-cierre en escenarios que la declaran
        if esc in {"E10_CAMBIO_POST_CIERRE", "E11_AFECTA_INSCRIPCION"}:
            cont_en = dict(vc["contenido"])
            if esc == "E10_CAMBIO_POST_CIERRE":
                cont_en["n_salones_distintos"] = int(cont_en.get("n_salones_distintos") or 1) + 1
                cambio_en = [{"campo": "n_salones_distintos", "tipo": "post_cierre",
                              "is_synthetic": True, "motivo": "cambio de aula tras el cierre"}]
            else:
                cont_en["pct_activo"] = 1.0
                cambio_en = [{"campo": "pct_activo", "tipo": "post_cierre",
                              "is_synthetic": True, "motivo": "reactivación del grupo"}]
            ven = version(f"{exp_id}_EN1", cont_en, "ENMIENDA_POST_CIERRE",
                          vc["version_oferta_id"], fecha + timedelta(days=30), cambio_en)
            vre = version(f"{exp_id}_VR1", cont_en, "REVALIDADA_POST_CIERRE",
                          ven["version_oferta_id"], fecha + timedelta(days=33), [])
            vpub = version(f"{exp_id}_VP1", cont_en, "PUBLICADA_PARA_INSCRIPCION",
                           vre["version_oferta_id"], fecha + timedelta(days=35), [])
            regs_unit += [ven, vre, vpub]
            estado_final = "PUBLICADA_PARA_INSCRIPCION"
        else:
            estado_final = "PUBLICADA_PARA_INSCRIPCION"

        for r in regs_unit:
            r["estado_final_expediente"] = estado_final
            r["escenario_descripcion"] = e["descripcion"]
            r["dimension"] = e["dimension"]
            r["novedad_presente"] = e["novedad"]
            r["requiere_devolucion_oraculo"] = e["requiere_devolucion"]
            r["corregible"] = e["corregible"]
        for ch in cambios:
            registros_overlay.append({
                "case_id": f"{exp_id}_{esc}", "unidad_id": uni_id,
                "version_origen": f"{exp_id}_V0", "version_derivada": f"{exp_id}_V0",
                "escenario": esc, **ch,
                "fecha_simulada": fecha.isoformat(),
                "hash_version": h_estable(ch),
            })

    desafio = pd.DataFrame(registros_version)
    # Las columnas con tipos mixtos (bool | str | None) se serializan como texto
    # para que pyarrow no intente inferir un tipo único.
    for col in ["corregible", "dimension", "estado", "estado_final_expediente"]:
        if col in desafio.columns:
            desafio[col] = desafio[col].map(
                lambda v: "SIN_DATO" if v is None else str(v))
    desafio["novedad_presente"] = desafio["novedad_presente"].astype(bool)
    desafio["requiere_devolucion_oraculo"] = desafio["requiere_devolucion_oraculo"].astype(bool)
    desafio.to_parquet(D02 / "BANCO_DESAFIO_CICLO_OFERTA_R04.parquet", index=False)

    with open(D02 / "OVERLAY_NOVEDADES_SINTETICAS.jsonl", "w", encoding="utf-8") as f:
        for r in registros_overlay:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")

    (D02 / "REGLAS_GENERACION_ESCENARIOS.json").write_text(json.dumps({
        "documento": "REGLAS_GENERACION_ESCENARIOS", "ts_utc": ts,
        "semilla": SEMILLA,
        "advertencia": ("La fuente 2026-1S es una fotografía de la oferta, no un "
                        "historial de devoluciones. TODOS los ciclos, correcciones y "
                        "enmiendas de este banco son SIMULACIONES declaradas y no "
                        "representan hechos institucionales ocurridos."),
        "escenarios": ESCENARIOS,
        "n_escenarios": len(ESCENARIOS),
        "asignacion": "muestreo ponderado con semilla fija; pesos declarados arriba",
        "prohibiciones": [
            "No se afirma que los escenarios correspondan a infracciones reales.",
            "No se usan nombres de personas reales.",
            "No se modificó el Excel original.",
            "No se introducen errores aleatorios sin escenario declarado.",
        ],
    }, ensure_ascii=False, indent=2), encoding="utf-8")

    # ---- ORÁCULO: referencia sintética derivada de los escenarios -----------
    por_exp = desafio.groupby("expediente_id").agg(
        unidad_id=("unidad_id", "first"), escenario=("escenario", "first"),
        dimension=("dimension", "first"), novedad=("novedad_presente", "first"),
        requiere_devolucion=("requiere_devolucion_oraculo", "first"),
        corregible=("corregible", "first"),
        n_versiones=("version_oferta_id", "nunique"),
        estado_final=("estado_final_expediente", "first"),
    ).reset_index()

    # DEFECTO CORREGIDO (ADV-RT01-04): la regla anterior evaluaba
    #   corregible in (False, "parcial", "reincide", None)
    # pero la serialización convierte None en la CADENA "SIN_DATO", que NO está
    # en la tupla. Resultado: los 961 expedientes sin dato recibían
    # residual=False cuando la regla exige True, y 125 de ellos pertenecen al
    # escenario E12_CASO_LIMITROFE (evidencia insuficiente para decisión
    # categórica). Era un error SISTEMÁTICO sobre un escenario entero, no
    # aleatorio, y sesgaba el Evento 2.
    #
    # La regla se expresa ahora como una función explícita y verificable:
    # una novedad es residual si NO consta que sea corregible de forma completa.
    def es_residual(novedad: bool, corregible) -> bool:
        if not novedad:
            return False
        c = corregible
        if isinstance(c, str):
            c = c.strip()
            if c in {"True", "true"}:
                return False
            if c in {"SIN_DATO", "None", "none", ""}:
                return True          # sin dato verificado => NO se presume corregida
            return True              # "parcial" | "reincide" | cualquier otro
        return c is not True         # None, False u otro => residual

    por_exp["novedad_residual"] = [
        es_residual(bool(n), c)
        for n, c in zip(por_exp["novedad"], por_exp["corregible"])]

    # Control explícito del defecto: los expedientes sin dato que SÍ tienen
    # novedad deben quedar como residuales.
    sin_dato = por_exp[(por_exp["corregible"].astype(str) == "SIN_DATO") & por_exp["novedad"]]
    control_e12 = {
        "control": "ORACULO_SIN_DATO_ES_RESIDUAL",
        "expedientes_sin_dato_con_novedad": int(len(sin_dato)),
        "marcados_residuales": int(sin_dato["novedad_residual"].sum()),
        "coincide": bool(int(sin_dato["novedad_residual"].sum()) == len(sin_dato)),
        "corrige": "ADV-RT01-04",
        "veredicto": ("PASA" if int(sin_dato["novedad_residual"].sum()) == len(sin_dato)
                      else "FALLA"),
    }

    oraculo = {
        "documento": "ORACULO_SINTETICO_OCULTO", "ts_utc": ts,
        "visible_para_evaluadores": False,
        "proposito": ("Referencia sintética que conserva las novedades controladas y el "
                      "resultado esperado de cada escenario. NO es verdad institucional y "
                      "NO se deriva del juicio de los evaluadores."),
        "eventos": {
            "Y_REQUIERE_DEVOLUCION_INICIAL": {
                "definicion": ("La versión inicial contiene una novedad que obliga a "
                               "devolverla al coordinador."),
                "derivacion": "ESCENARIOS[esc].requiere_devolucion",
            },
            "Y_OFERTA_LISTA_PARA_PUBLICACION": {
                "definicion": ("La versión final no conserva novedades bloqueantes."),
                "derivacion": "not novedad_residual",
                "regla_residual": ("Una novedad es residual si NO consta que sea "
                                   "corregible de forma completa. La ausencia de dato "
                                   "NO se presume como corrección."),
            },
        },
        "control_sin_dato": control_e12,
        "expedientes": por_exp.to_dict(orient="records"),
        "n_expedientes": int(len(por_exp)),
        "distribucion_escenarios": por_exp["escenario"].value_counts().to_dict(),
    }
    (D02 / "ORACULO_SINTETICO_OCULTO.json").write_text(
        json.dumps(oraculo, ensure_ascii=False, indent=2), encoding="utf-8")
    por_exp.to_parquet(D02 / "Y_ORACULO_SINTETICO_R04.parquet", index=False)

    print(json.dumps({
        "banco_base_unidades": int(len(base)),
        "expedientes_desafio": int(len(por_exp)),
        "versiones_totales": int(desafio["version_oferta_id"].nunique()),
        "overlay_cambios": len(registros_overlay),
        "distribucion_escenarios": por_exp["escenario"].value_counts().to_dict(),
        "requiere_devolucion": int(por_exp["requiere_devolucion"].sum()),
        "novedad_residual": int(por_exp["novedad_residual"].sum()),
        "estados": desafio["estado"].value_counts().to_dict(),
    }, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
