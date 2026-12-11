"""Verifica la hipotesis: la renormalizacion hace que la evidencia ausente
NO penalice, y por eso casi todo supera el umbral."""
from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from engines.r07.contratos import EvidenciaR07
from engines.r07.oraculo import construir_referencia_r07


def ev(n, v, t="PREVIA", e="POSITIVA", c="C1"):
    return EvidenciaR07(
        evidencia_id="a." + n, nombre=n, valor=v, tipo=t, estado=e,
        procedencia="D", constructo=c,
    )


casos = {
    "COMPLETA (todo presente)": [
        ev("creditos", 3), ev("docentes", 2), ev("capacidad", 30),
        ev("sobrecupo", 0, c="C2"), ev("horario", 1, c="C2"), ev("aula", 1, c="C2"),
    ],
    "SIN creditos (ausente)": [
        ev("creditos", None, e="AUSENTE"), ev("docentes", 2), ev("capacidad", 30),
        ev("sobrecupo", 0, c="C2"), ev("horario", 1, c="C2"), ev("aula", 1, c="C2"),
    ],
    "SIN docentes (ausente)": [
        ev("creditos", 3), ev("docentes", None, e="AUSENTE"), ev("capacidad", 30),
        ev("sobrecupo", 0, c="C2"), ev("horario", 1, c="C2"), ev("aula", 1, c="C2"),
    ],
    "SIN creditos NI docentes": [
        ev("creditos", None, e="AUSENTE"), ev("docentes", None, e="AUSENTE"),
        ev("capacidad", 30), ev("sobrecupo", 0, c="C2"),
        ev("horario", 1, c="C2"), ev("aula", 1, c="C2"),
    ],
    "SOLO capacidad": [ev("capacidad", 30)],
    "CREDITOS=0 y DOCENTES=0 (negativos reales)": [
        ev("creditos", 0), ev("docentes", 0), ev("capacidad", 30),
        ev("sobrecupo", 0, c="C2"), ev("horario", 1, c="C2"), ev("aula", 1, c="C2"),
    ],
}

print(f"{'CASO':45s} {'punt':>7s} {'incert':>8s} {'bin':>4s}  categoria")
print("-" * 110)
for nombre, evs in casos.items():
    r = construir_referencia_r07(evs, unidad_id="x")
    print(f"{nombre:45s} {r.puntuacion:7.4f} {r.incertidumbre:8.4f} {r.valor_binario:4d}  {r.categoria}")

print()
print("=== EXPLICACION ===")
print("  La puntuacion se calcula como suma(peso*valor) / peso_evaluable.")
print("  Una dimension no evaluable sale del denominador, NO cuenta como cero.")
print("  Consecuencia: una unidad con MENOS evidencia obtiene una puntuacion")
print("  igual o mayor que una con evidencia contradictoria. La ausencia no")
print("  penaliza, y por eso casi todo supera el umbral 0.60.")
