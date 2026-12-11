"""Verificacion del hallazgo A-01 del auditor. Script temporal."""
from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from engines.r07 import oraculo
from engines.r07.contratos import EvidenciaR07


def ev(n, v, t="PREVIA", e="POSITIVA", c="C1"):
    return EvidenciaR07(
        evidencia_id="a." + n, nombre=n, valor=v, tipo=t, estado=e,
        procedencia="AUD", constructo=c,
    )


base = [
    ev("creditos", 0), ev("docentes", 1), ev("capacidad", 30),
    ev("sobrecupo", 0, c="C2"), ev("horario", 1, c="C2"), ev("aula", 0, c="C2"),
]
posterior = ev("inscritos", 9999, "POSTERIOR", "POSTERIOR", "C3")

sin = oraculo.construir_referencia_r07(base, unidad_id="u")
con = oraculo.construir_referencia_r07(base + [posterior], unidad_id="u")
print("=== A-01: la rubrica consume 'inscritos' POSTERIOR? ===")
print(f"  SIN inscritos : binario={sin.valor_binario} punt={sin.puntuacion:.4f}")
print(f"  CON inscritos : binario={con.valor_binario} punt={con.puntuacion:.4f}")
print(f"  CAMBIA: {sin.valor_binario != con.valor_binario or abs(sin.puntuacion - con.puntuacion) > 1e-9}")

# Barrido: cuantas unidades voltean la etiqueta
import random

random.seed(1)
volteos = 0
N = 144
for _ in range(N):
    c = random.choice([0, 1, 2, 3])
    d = random.choice([0, 1, 2])
    cap = random.choice([10, 20, 30])
    ins = random.choice([5, 15, 25, 40])
    evs = [
        ev("creditos", c), ev("docentes", d), ev("capacidad", cap),
        ev("sobrecupo", 0, c="C2"), ev("horario", 1, c="C2"), ev("aula", 0, c="C2"),
    ]
    a = oraculo.construir_referencia_r07(evs, unidad_id="x")
    b = oraculo.construir_referencia_r07(
        evs + [ev("inscritos", ins, "POSTERIOR", "POSTERIOR", "C3")], unidad_id="x"
    )
    if a.valor_binario != b.valor_binario:
        volteos += 1
print(f"  VOLTEO DE ETIQUETA por evidencia POSTERIOR: {volteos}/{N}")

print()
print("=== A-01b: el filtro validar_constructos consulta 'tipo'? ===")
import inspect

from engines.r07 import discriminador

src = inspect.getsource(discriminador.validar_constructos)
print(f"  menciona 'constructo': {'constructo' in src}")
print(f"  menciona '.tipo': {'.tipo' in src}")

print()
print("=== A-01c: la prueba contrafactual es ciega? ===")
cf = oraculo.verificar_invariancia_contrafactual(base)
print(f"  veredicto={cf['veredicto']} (con 'inscritos' presente NO se perturba)")
base_mas = base + [posterior]
cf2 = oraculo.verificar_invariancia_contrafactual(base_mas)
print(f"  con inscritos ya presente -> veredicto={cf2['veredicto']}")

print()
print("=== A-01d: la rubrica declara 'inscritos' en alguna dimension? ===")
for d in oraculo.DIMENSIONES:
    if "inscritos" in d.evidencias_requeridas:
        print(f"  SI: {d.clave} ({d.regla_id}) requiere {d.evidencias_requeridas}")
