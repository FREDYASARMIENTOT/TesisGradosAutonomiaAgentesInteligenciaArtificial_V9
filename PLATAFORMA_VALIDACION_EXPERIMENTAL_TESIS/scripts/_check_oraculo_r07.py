"""Verificación rápida del oráculo R07. Script temporal, no es entregable."""
from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from engines.r07.contratos import EvidenciaR07
from engines.r07.oraculo import (
    construir_referencia_r07,
    declaracion_oraculo,
    firma_del_oraculo,
    verificar_invariancia_contrafactual,
)


def ev(nombre, valor, estado="POSITIVA", tipo="PREVIA", constructo="C1"):
    return EvidenciaR07(
        evidencia_id=f"e.{nombre}",
        nombre=nombre,
        valor=valor,
        tipo=tipo,
        estado=estado,
        procedencia="PRUEBA",
        constructo=constructo,
    )


print("=== FIRMA ===")
print(firma_del_oraculo())

print()
print("=== CASO COMPLETO (debería ser positivo) ===")
completo = [
    ev("creditos", 3), ev("docentes", 2), ev("capacidad", 30),
    ev("sobrecupo", 0, constructo="C2"), ev("inscritos", 25, constructo="C2"),
    ev("horario", 1, constructo="C2"), ev("aula", 1, constructo="C2"),
]
r = construir_referencia_r07(completo, unidad_id="u-completo")
print(f"  binario={r.valor_binario} categoria={r.categoria} punt={r.puntuacion:.4f} incert={r.incertidumbre:.4f}")
print(f"  reglas={r.reglas_aplicadas}")

print()
print("=== CASO SIN CRÉDITOS (ausente, NO negativa) ===")
sin_creditos = [
    ev("creditos", None, estado="AUSENTE"),
    ev("docentes", 2), ev("capacidad", 30),
    ev("sobrecupo", 0, constructo="C2"), ev("inscritos", 25, constructo="C2"),
]
r2 = construir_referencia_r07(sin_creditos, unidad_id="u-sin-cred")
print(f"  binario={r2.valor_binario} categoria={r2.categoria} punt={r2.puntuacion:.4f} incert={r2.incertidumbre:.4f}")

print()
print("=== CASO INSUFICIENTE (debería ser indeterminado) ===")
escaso = [ev("capacidad", 30)]
r3 = construir_referencia_r07(escaso, unidad_id="u-escaso")
print(f"  binario={r3.valor_binario} categoria={r3.categoria} punt={r3.puntuacion:.4f} incert={r3.incertidumbre:.4f}")

print()
print("=== PRUEBA CONTRAFACTUAL ===")
cf = verificar_invariancia_contrafactual(completo)
print(f"  invariante={cf['referencia_invariante']} veredicto={cf['veredicto']}")

print()
print("=== INTENTO DE PASAR PREDICCIONES (debe fallar) ===")
try:
    construir_referencia_r07(completo, probabilidades=[0.9])  # type: ignore[call-arg]
    print("  PROBLEMA: aceptó el argumento prohibido")
except TypeError as exc:
    print(f"  OK, TypeError: {exc}")

print()
print("=== DECLARACIÓN ===")
d = declaracion_oraculo()
print(f"  version={d['version_rubrica']}")
print(f"  hash={d['hash_rubrica'][:16]}...")
print(f"  pesos_por_constructo={d['rubrica']['pesos_por_constructo']}")
print(f"  n_dimensiones={len(d['rubrica']['dimensiones'])}")
print(f"  excluidas={[x['clave'] for x in d['rubrica']['dimensiones_excluidas_del_juicio']]}")
