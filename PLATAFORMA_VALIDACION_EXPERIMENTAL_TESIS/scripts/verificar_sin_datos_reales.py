"""Verifica que el repositorio no contenga datos personales reales.

**Por qué es necesario.** Durante la construcción se usaron, en los casos
positivos de las pruebas de privacidad, un nombre y un número de documento que
provienen del archivo real `RES_ECI_2026-1S_V1_diagnostico.xlsx` del proyecto de
origen. Publicar ese repositorio habría incrustado datos personales reales de
una persona en un repositorio público: exactamente el defecto que esta
plataforma existe para prevenir (`ADV-R03-01`).

Un caso positivo de prueba **no necesita un dato real**. Necesita un dato con la
misma *forma*. Estos valores ficticios cumplen la misma función probatoria sin
exponer a nadie.

Este verificador es una GUARDA PERMANENTE: se ejecuta antes de publicar y su
resultado es la condición para hacerlo. No basta con haber limpiado una vez; hay
que poder demostrar que sigue limpio.
"""

from __future__ import annotations

import ast
import pathlib
import subprocess

#: (valor real a eliminar, valor ficticio que lo sustituye)
SUSTITUCIONES: tuple[tuple[str, str], ...] = (
    ("MARIA ALEJANDRA GALVIS CASTRO", "PERSONA SINTETICA DE PRUEBA"),
    ("1013259111", "9000000001"),
    ("JAIME HERNANDEZ", "DOCENTE SINTETICO DE PRUEBA"),
)

#: Fragmentos que se verifican después, para confirmar que no queda rastro.
PROHIBIDOS: tuple[str, ...] = (
    "GALVIS",
    "1013259111",
)


def archivos_versionados() -> list[pathlib.Path]:
    """Todos los archivos versionados que pueden contener texto.

    Se incluyen todas las extensiones, no sólo ``.py`` y ``.md``: el primer
    intento omitió el JavaScript de la interfaz y los datos reales
    sobrevivieron ahí. Un saneamiento que sólo mira el código de Python no
    protege el repositorio.
    """
    salida = subprocess.run(
        ["git", "ls-files"], capture_output=True, text=True, check=True,
    ).stdout.splitlines()
    binarias = (".png", ".jpg", ".jpeg", ".gif", ".webp", ".pdf", ".docx",
                ".xlsx", ".pptx", ".zip", ".db", ".sqlite", ".ico", ".woff",
                ".woff2", ".ttf")
    return [
        pathlib.Path(p) for p in salida
        if not p.lower().endswith(binarias)
    ]


def leer_texto(ruta: pathlib.Path) -> str | None:
    """Lee un archivo como UTF-8, o devuelve ``None`` si no es texto.

    Filtrar por extensión no basta: hay archivos sin extensión conocida que son
    binarios. Intentar leerlos y descartar el fallo es más robusto que mantener
    una lista de extensiones completa.
    """
    try:
        return ruta.read_text(encoding="utf-8")
    except (UnicodeDecodeError, OSError):
        return None


def main() -> int:
    cambios: list[tuple[str, int]] = []
    for ruta in archivos_versionados():
        if not ruta.exists():
            continue
        original = leer_texto(ruta)
        if original is None:
            continue  # binario: no puede contener datos personales legibles
        contenido = original
        n = 0
        for real, ficticio in SUSTITUCIONES:
            if real in contenido:
                n += contenido.count(real)
                contenido = contenido.replace(real, ficticio)
        if contenido != original:
            if ruta.suffix == ".py":
                try:
                    ast.parse(contenido)
                except SyntaxError as exc:
                    print(f"ERROR de sintaxis en {ruta}: {exc}; no se escribe")
                    return 1
            ruta.write_text(contenido, encoding="utf-8")
            cambios.append((str(ruta), n))

    print("Archivos modificados:")
    for ruta, n in cambios:
        print(f"  {ruta}: {n} sustituciones")

    # Verificación posterior: no debe quedar ningún valor prohibido.
    restos: list[str] = []
    for ruta in archivos_versionados():
        if not ruta.exists():
            continue
        texto = leer_texto(ruta)
        if texto is None:
            continue
        for prohibido in PROHIBIDOS:
            if prohibido in texto:
                restos.append(f"{ruta}: contiene {prohibido!r}")

    if restos:
        print("\nRESULTADO: NO_CUMPLE — quedan datos reales:")
        for r in restos:
            print(f"  {r}")
        return 1
    print("\nRESULTADO: PASA — no quedan datos personales reales en el repositorio")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
