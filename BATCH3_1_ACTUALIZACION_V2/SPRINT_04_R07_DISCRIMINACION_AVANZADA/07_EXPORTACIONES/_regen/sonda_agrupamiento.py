"""Sonda de agrupamiento para el bootstrap de R07.

Determina, con evidencia y no por suposicion, si las 100 unidades del
experimento disponen de identificadores suficientes para agrupar por
asignatura o por docente.

No modifica la fuente. Solo lee y reporta. No escribe en el sprint.
"""

from __future__ import annotations

import json
import sys
from collections import Counter
from pathlib import Path

APP = Path(
    r"D:\Proyectos\TesisGradosAutonomiaAgentesInteligenciaArtificial_V9"
    r"\PLATAFORMA_VALIDACION_EXPERIMENTAL_TESIS"
)
sys.path.insert(0, str(APP))
sys.path.insert(0, str(APP / "scripts"))

import ejecutar_r07 as E  # noqa: E402

seleccionar_unidades = E.seleccionar_unidades
SEMILLA = E.SEMILLA


def main() -> int:
    for periodo in ("2026-1S", "2026-1E"):
        seleccion, meta = seleccionar_unidades(periodo, 100, SEMILLA)
        print("=" * 70)
        print(f"PERIODO {periodo}  unidades={len(seleccion)}")
        print("=" * 70)

        # Claves disponibles por unidad.
        claves = Counter()
        for _uid, campos in seleccion:
            for k in campos:
                claves[k] += 1
        print("CLAVES DISPONIBLES EN LOS CAMPOS DE UNIDAD:")
        for k, n in sorted(claves.items()):
            print(f"   {k:42s} presente_en={n}")

        # Candidatos de agrupamiento.
        for nombre, extractor in (
            ("id_asignatura", lambda c: c.get("id_asignatura")),
            ("periodo", lambda c: c.get("periodo")),
            ("grupo", lambda c: c.get("grupo")),
            ("docente", lambda c: c.get("docente")),
            ("id_docente", lambda c: c.get("id_docente")),
            ("n_docentes_distintos", lambda c: c.get("n_docentes_distintos")),
        ):
            vals = [extractor(c) for _u, c in seleccion]
            no_nulos = [v for v in vals if v not in (None, "")]
            distintos = len(set(map(str, no_nulos)))
            print(
                f"  AGRUPADOR {nombre:24s} no_nulos={len(no_nulos):3d} "
                f"distintos={distintos:3d}"
            )

        # Estructura real de (asignatura) y (asignatura|docente).
        por_asig: dict[str, list[str]] = {}
        for uid, c in seleccion:
            por_asig.setdefault(str(c.get("id_asignatura")), []).append(uid)
        tamanos = Counter(len(v) for v in por_asig.values())
        print(f"  GRUPOS POR id_asignatura: {len(por_asig)} grupos; "
              f"tamano->n_grupos {dict(sorted(tamanos.items()))}")
        multi = {k: len(v) for k, v in por_asig.items() if len(v) > 1}
        print(f"  asignaturas con mas de una unidad: {len(multi)}")
        if multi:
            top = sorted(multi.items(), key=lambda kv: -kv[1])[:10]
            print(f"    top: {top}")

        # Docentes: la fuente solo informa el CONTEO, no la identidad.
        con_doc = [c for _u, c in seleccion if (c.get("n_docentes_distintos") or 0) > 0]
        print(f"  unidades con n_docentes_distintos>0: {len(con_doc)}; "
              f"IDENTIDAD del docente disponible: "
              f"{any(c.get('docente') or c.get('id_docente') for _u, c in seleccion)}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
