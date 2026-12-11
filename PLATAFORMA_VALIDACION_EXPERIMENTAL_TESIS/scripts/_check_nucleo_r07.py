"""Verificación integral del núcleo R07. Script temporal."""
from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import numpy as np

from engines.r07.contratos import EvidenciaR07, resumir_evidencias
from engines.r07.discriminador import comparar_estrategias, validar_constructos
from engines.r07.evaluacion import evaluar_binario, tabla_referencias
from engines.r07.gobernanza import recomendar, resumir_gobernanza, verificar_sin_autoridad_institucional
from engines.r07.jueces_r07 import ejecutar_jueces, analizar_jueces
from engines.r07.oraculo import construir_referencia_r07
from engines.r07.protocolo import evaluar_viabilidad, particionar_estratificado
from engines.r07.simulacion_r07 import (
    analisis_sensibilidad_umbral,
    ejecutar_trayectoria,
    verificar_determinismo,
)
from engines.r07.contratos import CaracteristicaDerivada


def ev(nombre, valor, estado="POSITIVA", tipo="PREVIA", constructo="C1"):
    return EvidenciaR07(
        evidencia_id=f"e.{nombre}", nombre=nombre, valor=valor, tipo=tipo,
        estado=estado, procedencia="PRUEBA", constructo=constructo,
    )


evidencias = [
    ev("creditos", 3), ev("docentes", 2, constructo="C1"),
    ev("capacidad", 30, constructo="C1"),
    ev("sobrecupo", 0, constructo="C2"), ev("inscritos", 25, constructo="C2"),
    ev("horario", 1, constructo="C2"), ev("aula", 1, constructo="C2"),
    ev("tipo_actividad", 1, constructo="C2"), ev("actividades", 2, constructo="C1"),
    ev("demanda_estimada", 18, constructo="C1"),
]

print("=== 1. DETERMINISMO DE LA TRAYECTORIA (R06 fallaba esto) ===")
det = verificar_determinismo(evidencias, repeticiones=5)
print(f"  determinista={det['determinista']} veredicto={det['veredicto']}")
print(f"  firmas identicas: {det['firmas'][0]}")

print()
print("=== 2. TRAYECTORIA COMPLETA ===")
t = ejecutar_trayectoria("u1", evidencias)
for d in t["decisiones"]:
    print(f"  {d['rol']:28s} -> {d['decision']:30s} reglas={d['reglas_aplicadas']}")
print(f"  desacuerdos={t['n_desacuerdos']} incertidumbre_media={t['incertidumbre_media']}")

print()
print("=== 3. SENSIBILIDAD AL UMBRAL (supuestos declarados) ===")
unidades = [(f"u{i}", evidencias) for i in range(10)]
sens = analisis_sensibilidad_umbral(unidades)
for nombre, v in sens["escenarios"].items():
    print(f"  {nombre}: {v['distribucion_decision_autoridad']}")

print()
print("=== 4. JUECES ===")
j = ejecutar_jueces("u1", evidencias)
for nombre, ju in j.items():
    print(f"  {nombre:32s} p={ju.probabilidad:.4f} {ju.decision:12s} incert={ju.incertidumbre}")

print()
print("=== 5. REFERENCIA ===")
ref = construir_referencia_r07(evidencias, unidad_id="u1")
print(f"  binario={ref.valor_binario} cat={ref.categoria} punt={ref.puntuacion:.4f} incert={ref.incertidumbre:.4f}")

print()
print("=== 6. RESUMEN EVIDENCIAS ===")
res = resumir_evidencias(evidencias)
print(f"  n={res['n_evidencias']} disponibles={res['n_disponibles_al_decidir']} posteriores={res['n_posteriores']}")

print()
print("=== 7. CONSTRUCTOS (C3 prohibido como predictor) ===")
caracts = [
    CaracteristicaDerivada(nombre="j1", valor=0.5, constructo="C1", origen="juez"),
    CaracteristicaDerivada(nombre="ocupacion", valor=0.8, constructo="C3", origen="posterior"),
]
vc = validar_constructos(caracts)
print(f"  permitidas={vc['permitidas']}")
print(f"  rechazadas={vc['rechazadas']}")

print()
print("=== 8. VIABILIDAD (prevalencia alta de R06) ===")
y_r06 = np.array([1] * 87 + [0] * 13)
via = evaluar_viabilidad(y_r06, n_objetivo=100)
print(f"  n={via['n']} pos={via['n_positivos']} neg={via['n_negativos']} prev={via['prevalencia']}")
print(f"  estimable={via['evaluacion_estimable']}")
for p in via["problemas"]:
    print(f"    PROBLEMA: {p}")
for a in via["advertencias"]:
    print(f"    ADVERTENCIA: {a}")

print()
print("=== 9. GOBERNANZA HITL ===")
recs = [
    recomendar("a", probabilidad=0.9, incertidumbre=0.1, evidencia_evaluable=True),
    recomendar("b", probabilidad=0.5, incertidumbre=0.1, evidencia_evaluable=True),
    recomendar("c", probabilidad=0.9, incertidumbre=0.9, evidencia_evaluable=True),
    recomendar("d", probabilidad=None, incertidumbre=1.0, evidencia_evaluable=False),
    recomendar("e", probabilidad=0.95, incertidumbre=0.1, contradicciones=("X",)),
]
for r in recs:
    print(f"  {r.unidad_id}: {r.estado:36s} humano={r.requiere_humano}")
print(f"  resumen={resumir_gobernanza(recs)['distribucion_estados']}")
print(f"  tasa_escalamiento={resumir_gobernanza(recs)['tasa_escalamiento']}")
print(f"  sin autoridad institucional: {verificar_sin_autoridad_institucional(recs)['veredicto']}")
