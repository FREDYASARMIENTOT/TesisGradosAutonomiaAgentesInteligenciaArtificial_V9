"""Medición previa de R06: confirma las cifras de partida sobre las fuentes reales.

Solo lectura. No modifica ninguna fuente. Se elimina tras la verificación, o se
conserva como evidencia de la medición (se conserva: es evidencia).
"""

from __future__ import annotations

import json
import sys
from collections import Counter
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
if str(RAIZ) not in sys.path:
    sys.path.insert(0, str(RAIZ))

from app.services.oferta_reader import LectorOferta  # noqa: E402

FUENTES = {
    "2026-1S": Path(
        r"D:\Proyectos\TesisGradosAutonomiaAgentesInteligenciaArtificial_V9"
        r"\10_RefeConten\data 25-26\data 26\Oferta academica por 2026-1S.xlsx"
    ),
    "2026-1E": Path(
        r"D:\Proyectos\TesisGradosAutonomiaAgentesInteligenciaArtificial_V9"
        r"\10_RefeConten\data 25-26\data 26\Oferta academica por 2026-1E.xlsx"
    ),
}


def medir(periodo: str, ruta: Path) -> dict:
    lector = LectorOferta(ruta)
    inv = lector.inventariar()
    unidades = lector.unidades()

    filas_por_unidad = Counter()
    sin_docente = 0
    with_docente = 0
    sobrecupo_filas = 0
    niveles = Counter()

    for uid in unidades:
        campos = lector.campos_de_unidad(uid)
        filas_por_unidad[campos["n_filas"]] += 1
        nd = campos.get("n_docentes_distintos")
        if not nd:
            sin_docente += 1
        else:
            with_docente += 1
        niveles[lector.nivel_de_unidad(uid)[0]] += 1
        for fila in campos.get("filas", ()):
            i, c = fila.get("inscritos"), fila.get("capacidad")
            if i is not None and c is not None and i > c:
                sobrecupo_filas += 1

    return {
        "periodo": periodo,
        "archivo": ruta.name,
        "sha256": inv.sha256,
        "filas_datos": inv.filas_datos,
        "filas_leidas": inv.filas_leidas,
        "filas_pie_impresion": inv.filas_pie_impresion,
        "unidades": len(unidades),
        "filas_por_unidad_min": min(filas_por_unidad) if filas_por_unidad else None,
        "filas_por_unidad_max": max(filas_por_unidad) if filas_por_unidad else None,
        "promedio_filas_por_unidad": (
            round(inv.filas_leidas / len(unidades), 4) if unidades else None
        ),
        "distribucion_filas_por_unidad": dict(sorted(filas_por_unidad.items())),
        "unidades_sin_docente": sin_docente,
        "unidades_con_docente": with_docente,
        "pct_sin_docente": (
            round(100.0 * sin_docente / len(unidades), 2) if unidades else None
        ),
        "filas_con_sobrecupo": sobrecupo_filas,
        "unidades_por_nivel": dict(sorted(niveles.items())),
    }


def main() -> int:
    salida = {}
    for periodo, ruta in FUENTES.items():
        if not ruta.exists():
            salida[periodo] = {"error": "FUENTE_NO_DISPONIBLE", "ruta": str(ruta)}
            continue
        salida[periodo] = medir(periodo, ruta)
    print(json.dumps(salida, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
