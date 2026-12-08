# -*- coding: utf-8 -*-
"""
actores_rt01.py — Actores simulados, rúbricas independientes y perfiles.

PRINCIPIO: la divergencia entre evaluadores debe surgir de DIFERENCIAS DE
CRITERIO aplicadas a EVIDENCIA COMÚN, no de sortear etiquetas. Por eso cada
evaluador tiene:

  * una rúbrica con dimensiones propias,
  * pesos distintos por dimensión,
  * umbrales de devolución y aprobación distintos,
  * sensibilidad distinta a cada tipo de novedad.

Ninguno de los dos conoce la decisión del otro, ni la referencia del oráculo.

SEPARACIÓN DE ROLES:
  * COORDINADOR_ACADEMICO_SIMULADO — construye y corrige. NO evalúa su oferta.
  * EVALUADOR_A_SECRETARIA_ACADEMICA — prioriza coherencia académica.
  * EVALUADOR_B_REGISTRO_CONTROL — prioriza viabilidad operativa de registro.
  * ORACULO_SINTETICO_R04 — referencia oculta; no participa en el flujo.
"""
from __future__ import annotations

import hashlib
import json
import math
import random
import sys
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from rutas_rt01 import D03, SEMILLA  # noqa: E402

# --------------------------------------------------------------------------
# RÚBRICA A — SECRETARÍA ACADÉMICA (coherencia académica)
# --------------------------------------------------------------------------
RUBRICA_A = {
    "rubrica_id": "RUB_A_SECRETARIA_ACADEMICA", "version": "1.0",
    "evaluador": "EVALUADOR_A_SECRETARIA_ACADEMICA",
    "perspectiva": "coherencia académica e integridad de la propuesta",
    "dimensiones": {
        "D1_suficiencia_documental": {
            "pregunta": "¿El expediente declara los atributos académicos mínimos?",
            "peso": 0.30, "bloqueante": True,
            "evidencia": ["creditos", "n_dias_distintos", "hora_min"],
        },
        "D2_consistencia_interna": {
            "pregunta": "¿Los componentes académicos son mutuamente consistentes?",
            "peso": 0.25, "bloqueante": True,
            "evidencia": ["creditos", "n_actividades"],
        },
        "D3_contradiccion": {
            "pregunta": "¿Hay contradicción entre documentos?",
            "peso": 0.25, "bloqueante": True,
            "evidencia": ["inscritos_vs_capacidad"],
        },
        "D4_viabilidad_academica": {
            "pregunta": "¿La propuesta es viable en el alcance académico?",
            "peso": 0.20, "bloqueante": False,
            "evidencia": ["n_activos", "pct_activo"],
        },
    },
    "umbral_devolucion": 0.45,
    "umbral_aprobacion": 0.70,
    "banda_incertidumbre": [0.45, 0.70],
    "penalizacion_falso_positivo": 1.2,
    "penalizacion_falso_negativo": 1.0,
    "sensibilidad_por_dimension": {
        "academica": 0.95, "operativa": 0.55, "ambas": 0.85,
        "indeterminada": 0.40, "operativa_sutil": 0.30,
    },
    "reglas_no_verificadas": True,
}

# --------------------------------------------------------------------------
# RÚBRICA B — REGISTRO Y CONTROL (viabilidad operativa)
# --------------------------------------------------------------------------
RUBRICA_B = {
    "rubrica_id": "RUB_B_REGISTRO_CONTROL", "version": "1.0",
    "evaluador": "EVALUADOR_B_REGISTRO_CONTROL",
    "perspectiva": "integridad de registros y viabilidad de inscripción",
    "dimensiones": {
        "D1_integridad_identificadores": {
            "pregunta": "¿Los identificadores y grupos están completos?",
            "peso": 0.28, "bloqueante": True,
            "evidencia": ["n_docentes", "n_salones_distintos"],
        },
        "D2_consistencia_operativa": {
            "pregunta": "¿La estructura de grupos y horarios es operable?",
            "peso": 0.27, "bloqueante": True,
            "evidencia": ["hora_min", "hora_max", "n_dias_distintos"],
        },
        "D3_datos_capacidad": {
            "pregunta": "¿Los datos de capacidad permiten el registro?",
            "peso": 0.25, "bloqueante": True,
            "evidencia": ["capacidad_max", "inscritos_max"],
        },
        "D4_disponibilidad_inscripcion": {
            "pregunta": "¿La oferta está disponible para inscripción?",
            "peso": 0.20, "bloqueante": True,
            "evidencia": ["pct_activo", "n_inactivos"],
        },
    },
    "umbral_devolucion": 0.55,
    "umbral_aprobacion": 0.75,
    "banda_incertidumbre": [0.55, 0.75],
    "penalizacion_falso_positivo": 1.0,
    "penalizacion_falso_negativo": 1.4,
    "sensibilidad_por_dimension": {
        "academica": 0.50, "operativa": 0.95, "ambas": 0.90,
        "indeterminada": 0.35, "operativa_sutil": 0.75,
    },
    "reglas_no_verificadas": True,
}

# --------------------------------------------------------------------------
# PERFIL DEL COORDINADOR SIMULADO
# --------------------------------------------------------------------------
PERFIL_COORDINADOR = {
    "actor_id": "COORDINADOR_ACADEMICO_SIMULADO", "version": "1.0",
    "escala": "por unidad académica simulada",
    "atributos": {
        "calidad_construccion": 0.72,
        "conocimiento_contenido": 0.75,
        "tendencia_omitir_campos": 0.18,
        "capacidad_respuesta_dias": 5,
        "probabilidad_correccion_exitosa": 0.88,
    },
    "nota": ("El coordinador NO es evaluador independiente de su propia oferta. "
             "Sus defectos iniciales provienen de los ESCENARIOS declarados, no de "
             "errores aleatorios sin justificación experimental."),
}


def _fp(x) -> bool:
    """Presencia del campo: None o vacío => ausente."""
    if x is None:
        return False
    if isinstance(x, float) and math.isnan(x):
        return False
    return str(x).strip() not in {"", "None", "nan"}


def evidencias_de(contenido: dict) -> dict:
    """Hechos observables del expediente, comunes a ambos evaluadores."""
    c = contenido
    cap = c.get("capacidad_max")
    ins = c.get("inscritos_max")
    return {
        "creditos_presente": _fp(c.get("creditos")),
        "horario_presente": bool(c.get("n_dias_distintos") or 0) > 0 and _fp(c.get("hora_min")),
        "capacidad_presente": _fp(cap),
        "inscritos_presente": _fp(ins),
        "docente_presente": int(c.get("n_docentes") or 0) > 0,
        "salon_presente": int(c.get("n_salones_distintos") or 0) > 0,
        "capacidad_valor": (float(cap) if _fp(cap) else None),
        "inscritos_valor": (float(ins) if _fp(ins) else None),
        "activo": float(c.get("pct_activo") or 0.0),
        "n_inactivos": int(c.get("n_inactivos") or 0),
        "n_actividades": int(c.get("n_actividades") or 0),
        "hora_max": str(c.get("hora_max") or ""),
        # Valores crudos necesarios para que las novedades emitidas referencien
        # claves REALES del contenido (corrige H-02).
        "n_dias_distintos_valor": int(c.get("n_dias_distintos") or 0),
        "hora_min_valor": c.get("hora_min"),
        "hora_max_valor": c.get("hora_max"),
    }


def _sensible(rubrica: dict, dimension: str) -> float:
    """Sensibilidad declarada del rol ante un tipo de novedad.

    DEFECTO CORREGIDO (ADV-RT01-01): `sensibilidad_por_dimension` estaba declarado
    en las rúbricas pero **no se usaba en ninguna parte del código**. La afirmación
    de que la divergencia proviene del criterio se apoyaba en una tabla que no
    participaba en el cálculo.

    Ahora la sensibilidad **modula** la probabilidad de devolución: una dimensión
    para la que el rol es poco sensible produce una probabilidad atenuada, y una
    dimensión muy sensible la amplifica. Así la tabla de sensibilidades es una
    **predicción falsable del código**, no documentación decorativa.
    """
    return float(rubrica.get("sensibilidad_por_dimension", {}).get(str(dimension), 0.5))


def _aplicar_sensibilidad(novedades: list, rubrica: dict, dimension: str,
                          gravedad: float) -> float:
    """Aplica la sensibilidad del rol SOLO cuando hay una novedad que percibir.

    DEFECTO CORREGIDO (detectado al verificar la coherencia del escalamiento):
    la versión anterior aplicaba el sesgo de sensibilidad **siempre**, incluso a
    un expediente sin ninguna novedad. Resultado: una oferta perfecta
    (score 1.0, cero hallazgos) recibía p_dev = 0.475, que **supera el umbral de
    Secretaría Académica (0.45)** y provocaba que devolviera ofertas impecables.
    De ahí que expedientes del escenario E01_SIN_NOVEDAD escalaran y que la
    mayoría de los corregibles nunca se resolviera.

    Corrección: la sensibilidad **modula la gravedad de una novedad existente**;
    no puede crear gravedad donde no la hay. Sin novedades, la probabilidad de
    devolución es 0 con independencia de la sensibilidad declarada.
    """
    if not novedades:
        return 0.0
    sens = _sensible(rubrica, dimension)
    sesgo = (float(sens) - 0.5) * 1.0      # sens=0.95 -> +0.45 ; 0.30 -> -0.20
    x = float(np.clip(gravedad, 0.0, 1.0))
    x_c = 0.5 + (x - 0.5) * 0.75           # comprime hacia el neutro sin saturar
    return float(np.clip(x_c + sesgo, 0.0, 1.0))


def _gravedad_dimension(novedad: dict, rubrica: dict, dimension_escenario: str) -> float:
    """Combina la gravedad de la novedad con la sensibilidad del rol.

    Es aquí donde la tabla `sensibilidad_por_dimension` deja de ser decorativa:
    la misma novedad vale distinto para cada rol según su perspectiva.
    Devuelve un peso en [0,1] con el que se pondera la contribución de la
    dimensión al score final.
    """
    tipo = novedad.get("dimension", dimension_escenario)
    sens = _sensible(rubrica, tipo)
    # Peso de 0.5 (nada sensible) a 1.0 (máximamente sensible)
    return float(np.clip(sens, 0.0, 1.0))


def evaluar_A(ev: dict, dimension: str = "ambas") -> dict:
    """Rúbrica A: coherencia académica.

    `dimension` es el tipo de novedad del escenario y modula la respuesta del rol
    según su sensibilidad declarada.
    """
    R = RUBRICA_A
    novedades = []

    # D1 suficiencia documental (bloqueante)
    faltan_doc = []
    if not ev["creditos_presente"]:
        faltan_doc.append("creditos")
    # DEFECTO CORREGIDO (H-02 de la reauditoría): la etiqueta emitida era
    # "horario", que NO es una clave del contenido. Las claves reales del
    # expediente son `n_dias_distintos` y `hora_min`. El coordinador recibía una
    # novedad sobre un campo inexistente, no podía corregirla y el expediente
    # escalaba aunque el escenario lo declarara corregible (E05: 275/275 escalaban).
    # Ahora se emiten las claves REALES, de modo que la corrección es aplicable.
    if not ev["horario_presente"]:
        if int(ev.get("n_dias_distintos_valor") or 0) == 0:
            faltan_doc.append("n_dias_distintos")
        if not _fp(ev.get("hora_min_valor")):
            faltan_doc.append("hora_min")
    d1 = 1.0 - 0.5 * len(faltan_doc)
    d1 = max(0.0, d1)
    for f in faltan_doc:
        novedades.append({"campo": f, "dimension": "academica", "severidad": "ALTA",
                          "motivo": f"{f} no declarado"})

    # D2 consistencia interna
    d2 = 1.0 if ev["creditos_presente"] and ev["n_actividades"] > 0 else 0.5

    # D3 contradicción
    contra = (ev["capacidad_valor"] is not None and ev["inscritos_valor"] is not None
              and ev["inscritos_valor"] > ev["capacidad_valor"])
    d3 = 0.0 if contra else 1.0
    if contra:
        novedades.append({"campo": "inscritos_max", "dimension": "ambas",
                          "severidad": "CRITICA",
                          "motivo": "inscritos superan la capacidad declarada"})

    # D4 viabilidad académica (no bloqueante)
    d4 = ev["activo"] if ev["n_inactivos"] == 0 else max(0.0, ev["activo"] - 0.3)

    dims = {"D1_suficiencia_documental": d1, "D2_consistencia_interna": d2,
            "D3_contradiccion": d3, "D4_viabilidad_academica": d4}
    score = sum(dims[k] * R["dimensiones"][k]["peso"] for k in dims)

    bloqueante_falla = (d1 < 0.6) or (d3 < 0.5)
    # La sensibilidad declarada modula la GRAVEDAD PERCIBIDA de las novedades.
    # Sin novedades no hay gravedad que modular: p_dev = 0.
    gravedad = float(np.clip(1.0 - score, 0, 1))
    p_dev = _aplicar_sensibilidad(novedades, R, dimension, gravedad)
    if bloqueante_falla and novedades:
        p_dev = max(p_dev, _aplicar_sensibilidad(novedades, R, dimension, 0.75))
    p_dev_sens = float(np.clip(p_dev, 0.0, 1.0))

    return {
        "evaluador": R["evaluador"], "score": round(score, 6),
        "dimensiones": {k: round(v, 6) for k, v in dims.items()},
        "p_requiere_devolucion": round(p_dev_sens, 6),
        "p_requiere_devolucion_base": round(p_dev, 6),
        "sensibilidad_aplicada": round(_sensible(R, dimension), 4),
        "dimension_escenario": str(dimension),
        "p_raw": round(float(np.clip(1.0 - score + 0.15, 0.01, 0.99)), 6),
        "novedades": novedades, "novedades_campos": sorted({n["campo"] for n in novedades}),
        "bloqueante_falla": bloqueante_falla,
        "evidencias_consultadas": sorted(ev.keys()),
    }


def evaluar_B(ev: dict, dimension: str = "ambas") -> dict:
    """Rúbrica B: viabilidad operativa de registro."""
    R = RUBRICA_B
    novedades = []

    # D1 integridad de identificadores (bloqueante)
    faltan_id = []
    if not ev["docente_presente"]:
        faltan_id.append("n_docentes")
    if not ev["salon_presente"]:
        faltan_id.append("n_salones_distintos")
    d1 = 1.0 - 0.6 * len(faltan_id)
    d1 = max(0.0, d1)
    for f in faltan_id:
        novedades.append({"campo": f, "dimension": "operativa", "severidad": "ALTA",
                          "motivo": f"{f} ausente o inconsistente"})

    # D2 consistencia operativa (horarios)
    horas_ok = ev["horario_presente"] and ev["hora_max"] < "22:00"
    d2 = 1.0 if horas_ok else (0.35 if ev["horario_presente"] else 0.0)
    if not horas_ok:
        # Se emite la clave REAL del contenido (corrige H-02): antes se emitía
        # "hora_max" como etiqueta, que sí es clave, pero cuando el problema era
        # la ausencia de horario la clave afectada es `hora_min`.
        campo = "hora_max" if ev["horario_presente"] else "hora_min"
        novedades.append({"campo": campo, "dimension": "operativa",
                          "severidad": "MEDIA", "motivo": "horario fuera del rango operable"})

    # D3 datos de capacidad.
    #
    # NOTA DE DISEÑO (calibrada tras comprobar el comportamiento del simulador):
    # la versión inicial trataba la AUSENCIA de capacidad como fallo bloqueante
    # (d3 = 0.0). Con el escenario E03 (capacidad ausente, 426 expedientes) y
    # E04 (novedad simultánea, 349) eso llevaba a B a devolver sistemáticamente y
    # a escalar 3.800 expedientes, con kappa negativo. Un revisor que rechaza TODO
    # no exhibe divergencia de criterio: exhibe un umbral mal puesto.
    #
    # La distinción correcta, y la que el oráculo declara, es:
    #   * capacidad AUSENTE  -> novedad corregible (el coordinador puede declararla)
    #   * capacidad EXCEDIDA -> novedad operativa (requiere decisión)
    # Por eso la ausencia deja de ser bloqueante y pasa a ser una observación.
    if not ev["capacidad_presente"]:
        d3 = 0.45
        novedades.append({"campo": "capacidad_max", "dimension": "operativa",
                          "severidad": "ALTA",
                          "motivo": "capacidad no declarada (corregible)"})
    elif ev["inscritos_valor"] is not None and ev["inscritos_valor"] >= ev["capacidad_valor"]:
        d3 = 0.40
        novedades.append({"campo": "capacidad_max", "dimension": "operativa",
                          "severidad": "ALTA", "motivo": "capacidad copada o excedida"})
    else:
        d3 = 1.0

    # D4 disponibilidad para inscripción (bloqueante)
    d4 = 1.0 if ev["activo"] > 0.5 else 0.0
    if ev["activo"] <= 0.5:
        novedades.append({"campo": "pct_activo", "dimension": "operativa",
                          "severidad": "CRITICA", "motivo": "grupo no disponible para inscripción"})

    dims = {"D1_integridad_identificadores": d1, "D2_consistencia_operativa": d2,
            "D3_datos_capacidad": d3, "D4_disponibilidad_inscripcion": d4}
    score = sum(dims[k] * R["dimensiones"][k]["peso"] for k in dims)

    bloqueante_falla = (d1 < 0.5) or (d4 < 0.5)
    gravedad = float(np.clip(1.0 - score, 0, 1))
    p_dev = _aplicar_sensibilidad(novedades, R, dimension, gravedad)
    if bloqueante_falla and novedades:
        p_dev = max(p_dev, _aplicar_sensibilidad(novedades, R, dimension, 0.80))
    p_dev_sens = float(np.clip(p_dev, 0.0, 1.0))

    return {
        "evaluador": R["evaluador"], "score": round(score, 6),
        "dimensiones": {k: round(v, 6) for k, v in dims.items()},
        "p_requiere_devolucion": round(p_dev_sens, 6),
        "p_requiere_devolucion_base": round(p_dev, 6),
        "sensibilidad_aplicada": round(_sensible(R, dimension), 4),
        "dimension_escenario": str(dimension),
        "p_raw": round(float(np.clip(1.0 - score + 0.10, 0.01, 0.99)), 6),
        "novedades": novedades, "novedades_campos": sorted({n["campo"] for n in novedades}),
        "bloqueante_falla": bloqueante_falla,
        "evidencias_consultadas": sorted(ev.keys()),
    }


def main() -> int:
    for sub in ["coordinadores", "secretaria_academica", "registro_control",
                "oraculo", "perfiles", "rubricas"]:
        (D03 / sub).mkdir(parents=True, exist_ok=True)
    ts = datetime.now(timezone.utc).isoformat()

    (D03 / "rubricas" / "RUBRICA_A_SECRETARIA_ACADEMICA.json").write_text(
        json.dumps(RUBRICA_A, ensure_ascii=False, indent=2), encoding="utf-8")
    (D03 / "rubricas" / "RUBRICA_B_REGISTRO_CONTROL.json").write_text(
        json.dumps(RUBRICA_B, ensure_ascii=False, indent=2), encoding="utf-8")
    (D03 / "perfiles" / "PERFIL_COORDINADOR_SIMULADO.json").write_text(
        json.dumps(PERFIL_COORDINADOR, ensure_ascii=False, indent=2), encoding="utf-8")
    (D03 / "perfiles" / "PERFIL_EVALUADOR_A.json").write_text(json.dumps({
        "actor_id": RUBRICA_A["evaluador"], "perspectiva": RUBRICA_A["perspectiva"],
        "umbral_devolucion": RUBRICA_A["umbral_devolucion"],
        "umbral_aprobacion": RUBRICA_A["umbral_aprobacion"],
        "banda_incertidumbre": RUBRICA_A["banda_incertidumbre"],
        "penalizacion_falso_positivo": RUBRICA_A["penalizacion_falso_positivo"],
        "penalizacion_falso_negativo": RUBRICA_A["penalizacion_falso_negativo"],
        "sensibilidad_por_dimension": RUBRICA_A["sensibilidad_por_dimension"],
        "modelo": "DeepSeek-V4.1-Flash", "temperatura": 0.0, "semilla": SEMILLA,
        "ciego_a": ["decisión del evaluador B", "referencia del oráculo",
                    "probabilidades del flujo agéntico"],
    }, ensure_ascii=False, indent=2), encoding="utf-8")
    (D03 / "perfiles" / "PERFIL_EVALUADOR_B.json").write_text(json.dumps({
        "actor_id": RUBRICA_B["evaluador"], "perspectiva": RUBRICA_B["perspectiva"],
        "umbral_devolucion": RUBRICA_B["umbral_devolucion"],
        "umbral_aprobacion": RUBRICA_B["umbral_aprobacion"],
        "banda_incertidumbre": RUBRICA_B["banda_incertidumbre"],
        "penalizacion_falso_positivo": RUBRICA_B["penalizacion_falso_positivo"],
        "penalizacion_falso_negativo": RUBRICA_B["penalizacion_falso_negativo"],
        "sensibilidad_por_dimension": RUBRICA_B["sensibilidad_por_dimension"],
        "modelo": "DeepSeek-V4.1-Flash", "temperatura": 0.0, "semilla": SEMILLA + 1,
        "ciego_a": ["decisión del evaluador A", "referencia del oráculo",
                    "probabilidades del flujo agéntico"],
    }, ensure_ascii=False, indent=2), encoding="utf-8")
    (D03 / "coordinadores" / "COORDINADOR_ACADEMICO_SIMULADO.json").write_text(
        json.dumps(PERFIL_COORDINADOR, ensure_ascii=False, indent=2), encoding="utf-8")
    (D03 / "secretaria_academica" / "ACTOR_A.json").write_text(json.dumps({
        "actor_id": "EVALUADOR_A_SECRETARIA_ACADEMICA",
        "naturaleza": "SIMULACION_SINTETICA",
        "representa_a_personas_reales": False,
        "advertencia": ("Simulación del rol. NO representa a funcionarios reales y NO "
                        "constituye validación humana ni institucional."),
        "rubrica": RUBRICA_A["rubrica_id"],
    }, ensure_ascii=False, indent=2), encoding="utf-8")
    (D03 / "registro_control" / "ACTOR_B.json").write_text(json.dumps({
        "actor_id": "EVALUADOR_B_REGISTRO_CONTROL",
        "naturaleza": "SIMULACION_SINTETICA",
        "representa_a_personas_reales": False,
        "advertencia": ("Simulación del rol. NO representa a funcionarios reales y NO "
                        "constituye validación humana ni institucional."),
        "rubrica": RUBRICA_B["rubrica_id"],
    }, ensure_ascii=False, indent=2), encoding="utf-8")
    (D03 / "oraculo" / "ACTOR_ORACULO.json").write_text(json.dumps({
        "actor_id": "ORACULO_SINTETICO_R04",
        "naturaleza": "REFERENCIA_SINTETICA",
        "participa_en_el_flujo": False,
        "visible_para_evaluadores": False,
        "recibe_decisiones_de_evaluadores": False,
        "advertencia": ("Solo permite validar el simulador. NO es verdad institucional "
                        "ni reemplaza la evaluación humana real."),
    }, ensure_ascii=False, indent=2), encoding="utf-8")

    # Sensibilidad de perfiles: barrido declarado, no ajuste post-hoc
    sens = []
    for dA in [0.0, -0.10, +0.10]:
        for dB in [0.0, -0.10, +0.10]:
            sens.append({"delta_umbral_A": dA, "delta_umbral_B": dB,
                         "umbral_A_devolucion": round(RUBRICA_A["umbral_devolucion"] + dA, 4),
                         "umbral_B_devolucion": round(RUBRICA_B["umbral_devolucion"] + dB, 4)})
    (D03 / "perfiles" / "SENSIBILIDAD_PERFILES.json").write_text(json.dumps({
        "documento": "SENSIBILIDAD_PERFILES", "ts_utc": ts, "grilla": sens,
        "nota": ("Grilla declarada ANTES de ejecutar. Se reporta el efecto de cada "
                 "variación, sin seleccionar la que produzca el resultado deseado."),
    }, ensure_ascii=False, indent=2), encoding="utf-8")

    print(json.dumps({
        "rubricas": [RUBRICA_A["rubrica_id"], RUBRICA_B["rubrica_id"]],
        "dimensiones_A": list(RUBRICA_A["dimensiones"].keys()),
        "dimensiones_B": list(RUBRICA_B["dimensiones"].keys()),
        "umbral_devolucion_A": RUBRICA_A["umbral_devolucion"],
        "umbral_devolucion_B": RUBRICA_B["umbral_devolucion"],
        "sensibilidad_dimension_A": RUBRICA_A["sensibilidad_por_dimension"],
        "sensibilidad_dimension_B": RUBRICA_B["sensibilidad_por_dimension"],
        "grilla_sensibilidad": len(sens),
    }, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
