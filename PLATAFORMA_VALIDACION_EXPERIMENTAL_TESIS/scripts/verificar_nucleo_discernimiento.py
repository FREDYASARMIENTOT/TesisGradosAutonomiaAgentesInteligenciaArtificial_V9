"""Comprobación de cierre del núcleo de discernimiento.

Ejecuta las comprobaciones que el encargo exige al entregar:

1. las cuatro puertas heredadas, con el resumen consolidado;
2. la puerta de pruebas vacuamente verdaderas sobre **toda** la batería;
3. el recuento de fases de la trayectoria.

Se ejecuta como script de verificación y no como prueba unitaria porque recorre
el árbol de pruebas completo: incluirlo en la batería haría que la batería se
analizara a sí misma durante su propia ejecución.
"""

from __future__ import annotations

import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
if str(RAIZ) not in sys.path:
    sys.path.insert(0, str(RAIZ))

from engines.discernment.puertas import (  # noqa: E402
    puerta_calibrador_degenerado,
    puerta_coherencia_oraculo_tipada,
    puerta_linea_base_constante,
    puerta_sin_pruebas_vacuas,
    verificar_cuatro_puertas,
)
from engines.discernment.trayectoria import BLOQUES, FASES, fases_por_bloque  # noqa: E402


def main() -> int:
    print("=" * 74)
    print("COMPROBACIÓN DE CIERRE — NÚCLEO GENERAL DE DISCERNIMIENTO")
    print("=" * 74)
    print()

    print("Trayectoria:")
    print(f"  fases: {len(FASES)}")
    for bloque in BLOQUES:
        print(f"  {bloque}: {len(fases_por_bloque(bloque))}")
    print()

    pruebas = puerta_sin_pruebas_vacuas(rutas=[RAIZ / "tests"])
    print("Puerta sin_pruebas_vacuas sobre toda la batería:")
    print(f"  veredicto: {pruebas.veredicto}")
    print(f"  archivos analizados: {pruebas.detalle['n_archivos_analizados']}")
    print(f"  pruebas vacuas: {pruebas.detalle['n_pruebas_vacias']}")
    for hallazgo in pruebas.detalle.get("pruebas_vacuas", []):
        print(
            f"    - {hallazgo['archivo']}:{hallazgo['linea']} "
            f"{hallazgo['prueba']} {hallazgo['motivos']}"
        )
    print()

    # Las cuatro puertas se ejercen aquí con datos que **sí** las evalúan, para
    # que el veredicto consolidado sea informativo. Sus controles positivos
    # —los casos que deben hacerlas fallar— viven en
    # tests/discernment/test_puertas.py.
    import numpy as np

    y = np.array([0] * 40 + [1] * 60)
    p_crudo = np.linspace(0.05, 0.95, 100)

    informe = verificar_cuatro_puertas(
        linea_base=puerta_linea_base_constante(
            y=y,
            p_calibrada=p_crudo,
            ece_publicado=0.05,
            ece_linea_base=0.02,
            declaracion_superacion=(
                "No: el calibrador no supera en ECE a la constante trivial; "
                "debe declararse por Brier."
            ),
        ),
        calibrador=puerta_calibrador_degenerado(
            y_calibracion=y,
            p_crudo_calibracion=p_crudo,
            p_calibrado_evaluacion=p_crudo,
            y_evaluacion=y,
            p_crudo_evaluacion=p_crudo,
            bloques_isotonicos=6,
        ),
        oraculo=puerta_coherencia_oraculo_tipada(
            registros=[
                {"valor": None, "resultado": True},
                {"valor": True, "resultado": False},
            ],
            regla=lambda v: v in (False, "parcial", "reincide", None),
            campo="valor",
        ),
        pruebas=pruebas,
    )
    print(f"Veredicto consolidado de las cuatro puertas: {informe['veredicto']}")
    print(f"  pasan: {informe['n_pasan']} | fallan: {informe['n_fallan']} "
          f"| no evaluables: {informe['n_no_evaluables']}")
    print(f"  {informe['declaracion']}")
    print()
    print(
        "Los controles positivos de las cuatro puertas —los casos que deben\n"
        "hacerlas fallar— viven en tests/discernment/test_puertas.py; este\n"
        "script consolida el veredicto sobre la batería completa."
    )
    return 0 if informe["n_fallan"] == 0 and pruebas.pasa else 1


if __name__ == "__main__":
    raise SystemExit(main())
