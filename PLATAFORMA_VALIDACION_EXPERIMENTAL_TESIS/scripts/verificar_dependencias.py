"""Verifica la regla de dependencia entre capas (RNF-006).

La regla es lo que hace posible sustituir el motor estadístico sin tocar la
aplicación. Si se rompe, la separación pasa a ser nominal.

Reglas comprobadas:

* ``engines`` NO importa de ``domain`` ni de ``app``.
* ``domain`` NO importa de ``app``.

Se analiza el árbol sintáctico (AST) en lugar de usar expresiones regulares:
un ``import`` dentro de una cadena de documentación o de un comentario no es una
dependencia y no debe contarse como violación.
"""

from __future__ import annotations

import ast
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]

#: (capa, prefijos prohibidos para esa capa)
REGLAS: tuple[tuple[str, tuple[str, ...]], ...] = (
    ("engines", ("domain", "app")),
    ("domain", ("app",)),
)


def modulos_importados(archivo: Path) -> set[str]:
    """Extrae los módulos de nivel superior importados por un archivo."""
    try:
        arbol = ast.parse(archivo.read_text(encoding="utf-8"))
    except SyntaxError as exc:
        print(f"  AVISO: no se pudo analizar {archivo}: {exc}")
        return set()

    nombres: set[str] = set()
    for nodo in ast.walk(arbol):
        if isinstance(nodo, ast.Import):
            for alias in nodo.names:
                nombres.add(alias.name.split(".")[0])
        elif isinstance(nodo, ast.ImportFrom):
            # Los imports relativos (level > 0) apuntan dentro del propio
            # paquete y no cruzan capas.
            if nodo.level and nodo.level > 0:
                continue
            if nodo.module:
                nombres.add(nodo.module.split(".")[0])
    return nombres


def revisar_capa(capa: str, prohibidos: tuple[str, ...]) -> list[dict[str, str]]:
    violaciones: list[dict[str, str]] = []
    for archivo in sorted((RAIZ / capa).rglob("*.py")):
        for modulo in modulos_importados(archivo):
            if modulo in prohibidos:
                violaciones.append(
                    {
                        "archivo": str(archivo.relative_to(RAIZ)),
                        "importa": modulo,
                        "prohibido_para": capa,
                    }
                )
    return violaciones


def main() -> int:
    print("=" * 70)
    print("VERIFICACIÓN DE LA REGLA DE DEPENDENCIA ENTRE CAPAS")
    print("=" * 70)
    print()
    print("Regla: engines no importa de domain ni de app; domain no importa de app.")
    print()

    todas: list[dict[str, str]] = []
    for capa, prohibidos in REGLAS:
        if not (RAIZ / capa).exists():
            print(f"  {capa}: NO EXISTE")
            continue
        violaciones = revisar_capa(capa, prohibidos)
        todas.extend(violaciones)
        n_archivos = len(list((RAIZ / capa).rglob("*.py")))
        if violaciones:
            print(f"  {capa}: {len(violaciones)} VIOLACIONES en {n_archivos} archivos")
            for v in violaciones:
                print(f"      {v['archivo']} importa {v['importa']!r}")
        else:
            print(f"  {capa}: cumple ({n_archivos} archivos revisados)")

    print()
    if todas:
        print(f"RESULTADO: NO_CUMPLE — {len(todas)} violaciones")
        print()
        print("Una violación rompe la posibilidad de sustituir el motor sin")
        print("tocar la aplicación (RNF-006). Corrija el import o mueva el")
        print("código a la capa que le corresponde.")
        return 1
    print("RESULTADO: PASA — la separación entre capas se mantiene")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
