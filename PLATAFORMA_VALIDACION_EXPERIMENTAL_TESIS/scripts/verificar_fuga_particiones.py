"""Verificación manual de la compuerta de fuga entre particiones.

Reproduce el modo de fallo verificado en el proyecto de origen (ADV-R03-02):
la disjunción de ``unidad_id`` es cero y, aun así, hay contaminación por
asignatura compartida.
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from engines.adversarial.leakage import (  # noqa: E402
    UnidadRelacionada,
    construir_particiones,
    verificar_particiones_existentes,
)


def main() -> int:
    # Fixture deliberadamente realista: cada asignatura agrupa 4 unidades y los
    # identificadores se ordenan de modo que la asignación por fila reparta
    # unidades de la MISMA asignatura entre particiones distintas. Ése es
    # exactamente el escenario que en el proyecto de origen produjo 49,6 % de
    # contaminación con disjunción de unidad_id igual a cero.
    unidades = [
        UnidadRelacionada(
            unidad_id=f"u{i}",
            claves={
                "asignatura": f"A{i // 4}",
                "docente": f"D{(i // 4) % 25}",
            },
            categoria=f"C{i % 5}",
        )
        for i in range(400)
    ]

    print("=== A. Particion CORRECTA por componentes conectados ===")
    r = construir_particiones(unidades, claves_bloqueo=["asignatura", "docente"])
    print(f"  veredicto: {r.veredicto} | componentes: {r.metricas['n_componentes']}")
    print(f"  peor contaminacion: {r.metricas['peor_contaminacion']['fraccion_maxima']}")
    print(f"  n por particion: { {p: d['n'] for p, d in r.metricas['por_particion'].items()} }")

    print()
    print("=== B. ERROR de V8: particionar por fila ignorando las claves ===")
    mal = {
        u.unidad_id: ["TRAIN", "VALIDATION", "TEST", "TEST_CIEGO"][i % 4]
        for i, u in enumerate(unidades)
    }
    r2 = verificar_particiones_existentes(
        mal, unidades, claves_bloqueo=["asignatura", "docente"]
    )
    print(f"  veredicto: {r2.veredicto} | bloquea_ejecucion: {r2.bloquea_ejecucion}")
    inter_unidad = set(r2.metricas["intersecciones"]["por_unidad_id"].values())
    print(f"  intersecciones por unidad_id: {inter_unidad}  <- cero, igual que en V8")
    p = r2.metricas["peor_contaminacion"]
    print(
        f"  peor contaminacion: {p['fraccion_maxima']:.2%} de {p['particion']} "
        f"por clave {p['clave']!r} ({p['unidades_contaminadas']} unidades)"
    )
    if r2.hallazgos:
        h = r2.hallazgos[0]
        print(f"  DETECTADO: {h['codigo']} - severidad {h['severidad']}")
        print(f"  titulo: {h['titulo']}")
    else:
        print("  *** NO DETECTADO: defecto del control ***")
        return 1

    print()
    print("=== C. Contrato: sin claves de bloqueo debe fallar ===")
    try:
        construir_particiones(unidades, claves_bloqueo=[])
        print("  *** no fallo: defecto ***")
        return 1
    except Exception as exc:  # noqa: BLE001
        print(f"  bloqueo correcto: {type(exc).__name__}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
