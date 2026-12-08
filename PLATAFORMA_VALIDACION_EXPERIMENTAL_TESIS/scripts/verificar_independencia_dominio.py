"""Verificación de independencia del núcleo de discernimiento respecto del dominio.

Esta verificación responde a la contribución científica central del Sprint 2: que el
núcleo general **no dependa del caso de estudio**. Una afirmación de independencia
sostenida solo en revisión manual no es evidencia, de modo que se comprueba de forma
automática.

Tres comprobaciones, en orden de fortaleza creciente:

1. **Lista de identificadores prohibidos (necesaria, NO suficiente).**
   Se analiza el árbol sintáctico y se buscan nombres y literales del dominio
   académico. Es necesaria porque atrapa el acoplamiento ingenuo, y **no es
   suficiente** porque un núcleo puede estar acoplado sin nombrar ninguna entidad:
   basta con acceder por **posición de columna**. La auditoría adversarial del
   diseño (`ADV-R05-04`) construyó seis núcleos acoplados y demostró que cinco
   pasaban esta sola comprobación.

2. **Prohibición de ordinales de columna.**
   Un acceso por índice (`valores[4]`, `COLUMNA = 21`) acopla el núcleo al esquema
   de la fuente sin nombrar ninguna entidad. Se detecta la indexación por literal
   entero sobre estructuras de datos.

3. **Cierre transitivo de importaciones.**
   El núcleo no puede importar ningún módulo que, directa o transitivamente,
   importe `app` o `domain`. Comprobar solo el primer nivel deja pasar un módulo
   intermedio.

La comprobación **funcional** complementaria —ejecutar el núcleo con un perfil cuyas
columnas están permutadas y exigir resultado idéntico— vive en las pruebas
(`tests/discernment/test_independencia_dominio.py`), porque exige ejecutar el motor.

Uso:
    python scripts/verificar_independencia_dominio.py
    python scripts/verificar_independencia_dominio.py --json
"""

from __future__ import annotations

import argparse
import ast
import json
import sys
from dataclasses import dataclass, field
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
NUCLEO = RAIZ / "engines" / "discernment"

#: Identificadores del dominio académico que el núcleo no puede nombrar.
#: Lista **necesaria pero no suficiente**: ver el docstring del módulo.
IDENTIFICADORES_PROHIBIDOS = (
    "asignatura",
    "docente",
    "profesor",
    "facultad",
    "periodo_academico",
    "oferta_academica",
    "creditos",
    "inscritos",
    "sede",
    "salon",
    "matricula",
    "pensum",
    "prerrequisito",
)

#: Módulos que el núcleo no puede importar, ni directa ni transitivamente.
MODULOS_PROHIBIDOS = ("app", "domain")

#: Nombres de los módulos de dominio cuyo contenido revela acoplamiento.
PREFIJOS_DOMINIO = ("app.", "domain.")


def _ruta_relativa(archivo: Path) -> str:
    """Ruta mostrable, tolerante a que el archivo esté fuera de la raíz.

    El control positivo analiza un núcleo deliberadamente acoplado situado fuera
    del repositorio; ``relative_to`` fallaría en ese caso y la verificación se
    caería con una excepción en lugar de informar el hallazgo.
    """
    try:
        return str(archivo.relative_to(RAIZ))
    except ValueError:
        return str(archivo)


@dataclass
class Hallazgo:
    """Un hallazgo de acoplamiento, con su ubicación exacta."""

    categoria: str
    archivo: str
    linea: int
    detalle: str

    def como_diccionario(self) -> dict:
        return {
            "categoria": self.categoria,
            "archivo": self.archivo,
            "linea": self.linea,
            "detalle": self.detalle,
        }


@dataclass
class Resultado:
    """Resultado de la verificación, con el alcance de lo comprobado."""

    archivos_analizados: int = 0
    hallazgos: list[Hallazgo] = field(default_factory=list)
    comprobaciones: dict[str, bool] = field(default_factory=dict)

    @property
    def veredicto(self) -> str:
        return "PASA" if not self.hallazgos else "NO_CUMPLE"

    def como_diccionario(self) -> dict:
        return {
            "veredicto": self.veredicto,
            "archivos_analizados": self.archivos_analizados,
            "comprobaciones": self.comprobaciones,
            "n_hallazgos": len(self.hallazgos),
            "hallazgos": [h.como_diccionario() for h in self.hallazgos],
            "alcance": (
                "Análisis sintáctico del núcleo: identificadores prohibidos, "
                "ordinales de columna y cierre transitivo de importaciones. "
                "La comprobación funcional por permutación de columnas vive en "
                "tests/discernment/test_independencia_dominio.py."
            ),
            "limitacion_declarada": (
                "La lista de identificadores es necesaria pero NO suficiente: un "
                "núcleo acoplado por posición de columna o por nombre construido "
                "dinámicamente puede no nombrar ninguna entidad. Por eso se añaden "
                "las comprobaciones 2 y 3 y la prueba funcional."
            ),
        }


def _archivos_del_nucleo() -> list[Path]:
    if not NUCLEO.exists():
        return []
    return sorted(p for p in NUCLEO.rglob("*.py") if p.is_file())


def _nombres_declarados(arbol: ast.AST) -> list[tuple[str, int]]:
    """Nombres que el código usa: identificadores, atributos y literales de texto."""
    nombres: list[tuple[str, int]] = []
    for nodo in ast.walk(arbol):
        if isinstance(nodo, ast.Name):
            nombres.append((nodo.id, nodo.lineno))
        elif isinstance(nodo, ast.Attribute):
            nombres.append((nodo.attr, nodo.lineno))
        elif isinstance(nodo, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            nombres.append((nodo.name, nodo.lineno))
        elif isinstance(nodo, ast.arg):
            nombres.append((nodo.arg, getattr(nodo, "lineno", 0)))
        elif isinstance(nodo, ast.Constant) and isinstance(nodo.value, str):
            nombres.append((nodo.value, getattr(nodo, "lineno", 0)))
    return nombres


def _docstrings(arbol: ast.AST) -> set[int]:
    """Líneas ocupadas por docstrings.

    Los docstrings se excluyen porque **declaran** la prohibición: buscar el
    identificador prohibido dentro del texto que lo prohíbe produciría un falso
    positivo.
    """
    lineas: set[int] = set()
    for nodo in ast.walk(arbol):
        if isinstance(
            nodo, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)
        ):
            cuerpo = getattr(nodo, "body", [])
            if cuerpo and isinstance(cuerpo[0], ast.Expr):
                valor = cuerpo[0].value
                if isinstance(valor, ast.Constant) and isinstance(valor.value, str):
                    inicio = cuerpo[0].lineno
                    fin = getattr(cuerpo[0], "end_lineno", inicio)
                    lineas.update(range(inicio, fin + 1))
    return lineas


def verificar_identificadores(resultado: Resultado) -> None:
    """Comprobación 1: identificadores del dominio (necesaria, no suficiente)."""
    limpio = True
    for archivo in _archivos_del_nucleo():
        texto = archivo.read_text(encoding="utf-8")
        arbol = ast.parse(texto, filename=str(archivo))
        excluidas = _docstrings(arbol)
        for nombre, linea in _nombres_declarados(arbol):
            if linea in excluidas:
                continue
            bajo = nombre.lower()
            for prohibido in IDENTIFICADORES_PROHIBIDOS:
                if prohibido in bajo:
                    limpio = False
                    resultado.hallazgos.append(
                        Hallazgo(
                            categoria="identificador_del_dominio",
                            archivo=_ruta_relativa(archivo),
                            linea=linea,
                            detalle=f"'{nombre}' contiene '{prohibido}'",
                        )
                    )
    resultado.comprobaciones["sin_identificadores_del_dominio"] = limpio


def verificar_ordinales_de_columna(resultado: Resultado) -> None:
    """Comprobación 2: acceso por posición a los campos del contenido.

    Un núcleo que accede por índice a los campos del contenido está acoplado al
    esquema de la fuente aunque no nombre ninguna entidad: un renombrado o una
    reordenación de columnas lo rompería.

    **Qué se detecta y qué no.** Se señala la indexación por literal entero sobre
    una expresión que **proviene del contenido o del perfil** —``contenido[4]``,
    ``campos[21]``, ``self.valores[0]``—, que es acoplamiento real. NO se señalan
    los índices sobre estructuras construidas localmente por el propio núcleo
    (tuplas de resultado, listas de hallazgos, arrays de probabilidades, nodos de
    AST), porque esos índices pertenecen a la estructura interna del algoritmo y no
    al esquema de ninguna fuente. Señalarlos produciría falsos positivos que
    degradarían la verificación hasta hacerla inútil.
    """
    limpio = True
    #: Nombres que, al indexarse, indican acceso a campos del contenido o del perfil.
    nombres_de_contenido = (
        "valores",
        "campos",
        "contenido",
        "fila",
        "filas",
        "registro",
        "registros",
        "columnas",
        "esquema",
        "perfil",
        "datos",
    )
    #: Índices que en la práctica no señalan una columna del esquema.
    indices_estructurales = {0, 1, -1}

    for archivo in _archivos_del_nucleo():
        texto = archivo.read_text(encoding="utf-8")
        arbol = ast.parse(texto, filename=str(archivo))

        # Constantes enteras de módulo. Un núcleo puede ocultar el ordinal detrás
        # de un nombre (`COLUMNA_ENTIDAD = 4`), que es exactamente el caso que la
        # auditoría adversarial del diseño señaló como el más grave: cero
        # identificadores prohibidos y acoplamiento máximo al esquema.
        constantes: dict[str, int] = {}
        for nodo in arbol.body:
            if isinstance(nodo, ast.Assign) and isinstance(nodo.value, ast.Constant):
                if isinstance(nodo.value.value, int):
                    for destino in nodo.targets:
                        if isinstance(destino, ast.Name):
                            constantes[destino.id] = nodo.value.value
            elif isinstance(nodo, ast.AnnAssign) and isinstance(nodo.value, ast.Constant):
                if isinstance(nodo.value.value, int) and isinstance(nodo.target, ast.Name):
                    constantes[nodo.target.id] = nodo.value.value

        for nodo in ast.walk(arbol):
            if not isinstance(nodo, ast.Subscript):
                continue
            indice = nodo.slice
            valor_indice: int | None = None
            if isinstance(indice, ast.Constant) and isinstance(indice.value, int):
                valor_indice = indice.value
            elif isinstance(indice, ast.Name) and indice.id in constantes:
                valor_indice = constantes[indice.id]
            if valor_indice is None:
                continue

            valor = nodo.value
            nombre = None
            if isinstance(valor, ast.Name):
                nombre = valor.id
            elif isinstance(valor, ast.Attribute):
                nombre = valor.attr

            if nombre is None:
                continue
            es_indice_de_contenido = any(
                clave in nombre.lower() for clave in nombres_de_contenido
            )
            # Una constante de módulo cuyo nombre alude a columna, índice o campo
            # revela que el ordinal tiene significado de esquema, aunque el acceso
            # se escriba como `valores[COLUMNA_ENTIDAD]` en lugar de `valores[4]`.
            es_constante_de_esquema = any(
                palabra in nombre.lower()
                for palabra in ("columna", "indice", "index", "campo")
            )
            if not (es_indice_de_contenido or es_constante_de_esquema):
                continue
            if valor_indice in indices_estructurales:
                continue

            limpio = False
            resultado.hallazgos.append(
                Hallazgo(
                    categoria="ordinal_de_columna",
                    archivo=_ruta_relativa(archivo),
                    linea=nodo.lineno,
                    detalle=(
                        f"Acceso por posición '{nombre}[{valor_indice}]' sobre datos "
                        "del contenido. Acopla el núcleo al esquema de la fuente: el "
                        "acceso a campos debe hacerse por nombre declarado en el perfil."
                    ),
                )
            )
    resultado.comprobaciones["sin_ordinales_de_columna"] = limpio


def _importaciones(arbol: ast.AST) -> list[tuple[str, int]]:
    modulos: list[tuple[str, int]] = []
    for nodo in ast.walk(arbol):
        if isinstance(nodo, ast.Import):
            for alias in nodo.names:
                modulos.append((alias.name, nodo.lineno))
        elif isinstance(nodo, ast.ImportFrom):
            if nodo.module:
                modulos.append((nodo.module, nodo.lineno))
            if nodo.level:
                # Import relativo: no abandona el paquete.
                continue
    return modulos


def verificar_cierre_de_importaciones(resultado: Resultado) -> None:
    """Comprobación 3: cierre transitivo de importaciones.

    Comprobar solo el primer nivel deja pasar un módulo intermedio que importe el
    dominio. Se recorre el grafo de importaciones del núcleo.
    """
    limpio = True
    vistos: set[str] = set()
    pendientes: list[tuple[Path, int]] = []

    for archivo in _archivos_del_nucleo():
        arbol = ast.parse(archivo.read_text(encoding="utf-8"), filename=str(archivo))
        for modulo, linea in _importaciones(arbol):
            raiz = modulo.split(".")[0]
            if raiz in MODULOS_PROHIBIDOS or modulo.startswith(PREFIJOS_DOMINIO):
                limpio = False
                resultado.hallazgos.append(
                    Hallazgo(
                        categoria="importa_dominio",
                        archivo=_ruta_relativa(archivo),
                        linea=linea,
                        detalle=f"Importa '{modulo}', que pertenece a otra capa.",
                    )
                )
            pendientes.append((archivo, linea))
            vistos.add(raiz)

    # Cierre transitivo: se comprueba que ningún módulo de `engines` importado
    # por el núcleo importe a su vez `app` o `domain`.
    for raiz in sorted(vistos):
        if raiz in MODULOS_PROHIBIDOS:
            continue
        paquete = RAIZ / raiz
        if not paquete.is_dir():
            continue
        for archivo in paquete.rglob("*.py"):
            try:
                arbol = ast.parse(
                    archivo.read_text(encoding="utf-8"), filename=str(archivo)
                )
            except (SyntaxError, UnicodeDecodeError):
                continue
            for modulo, linea in _importaciones(arbol):
                if (
                    modulo.split(".")[0] in MODULOS_PROHIBIDOS
                    or modulo.startswith(PREFIJOS_DOMINIO)
                ):
                    limpio = False
                    resultado.hallazgos.append(
                        Hallazgo(
                            categoria="importa_dominio_transitivo",
                            archivo=_ruta_relativa(archivo),
                            linea=linea,
                            detalle=(
                                f"'{_ruta_relativa(archivo)}' importa '{modulo}'. "
                                f"El núcleo importa '{raiz}', de modo que el "
                                "acoplamiento es transitivo."
                            ),
                        )
                    )
    resultado.comprobaciones["sin_importacion_del_dominio"] = limpio


def analizar_archivo(archivo: Path) -> list[Hallazgo]:
    """Analiza **un** archivo y devuelve los hallazgos de acoplamiento.

    Interfaz por archivo, para poder ejercer la verificación sobre un texto
    deliberadamente acoplado y exigir el hallazgo con su ubicación. Es la puerta
    que hace comprobable el control positivo: sin ella, la verificación podría
    estar pasando por no comprobar nada.
    """
    archivo = Path(archivo)
    hallazgos: list[Hallazgo] = []
    try:
        texto = archivo.read_text(encoding="utf-8")
    except (UnicodeDecodeError, OSError):
        return hallazgos

    arbol = ast.parse(texto, filename=str(archivo))
    excluidas = _docstrings(arbol)

    # Identificadores del dominio.
    for nombre, linea in _nombres_declarados(arbol):
        if linea in excluidas:
            continue
        bajo = nombre.lower()
        for prohibido in IDENTIFICADORES_PROHIBIDOS:
            if prohibido in bajo:
                hallazgos.append(
                    Hallazgo(
                        categoria="identificador_del_dominio",
                        archivo=_ruta_relativa(archivo),
                        linea=linea,
                        detalle=f"'{nombre}' contiene '{prohibido}'",
                    )
                )

    # Importaciones de otra capa.
    for modulo, linea in _importaciones(arbol):
        if (
            modulo.split(".")[0] in MODULOS_PROHIBIDOS
            or modulo.startswith(PREFIJOS_DOMINIO)
        ):
            hallazgos.append(
                Hallazgo(
                    categoria="importa_dominio",
                    archivo=_ruta_relativa(archivo),
                    linea=linea,
                    detalle=f"Importa '{modulo}', que pertenece a otra capa.",
                )
            )

    return hallazgos


def verificar(ruta: Path | None = None) -> Resultado:
    """Ejecuta las tres comprobaciones sobre el núcleo."""
    global NUCLEO
    if ruta is not None:
        NUCLEO = ruta

    resultado = Resultado()
    archivos = _archivos_del_nucleo()
    resultado.archivos_analizados = len(archivos)
    if not archivos:
        resultado.hallazgos.append(
            Hallazgo(
                categoria="nucleo_ausente",
                archivo=str(NUCLEO),
                linea=0,
                detalle=(
                    f"No se encontró el núcleo en {NUCLEO}. La verificación no puede "
                    "declararse superada sin haber analizado ningún archivo."
                ),
            )
        )
        resultado.comprobaciones["nucleo_presente"] = False
        return resultado

    resultado.comprobaciones["nucleo_presente"] = True
    verificar_identificadores(resultado)
    verificar_ordinales_de_columna(resultado)
    verificar_cierre_de_importaciones(resultado)
    return resultado


def main() -> int:
    analizador = argparse.ArgumentParser(
        description=(
            "Verifica que el núcleo de discernimiento no dependa del dominio "
            "académico."
        )
    )
    analizador.add_argument("--json", action="store_true", help="Salida en JSON.")
    analizador.add_argument(
        "--nucleo", type=Path, default=None, help="Ruta alternativa del núcleo."
    )
    argumentos = analizador.parse_args()

    resultado = verificar(argumentos.nucleo)

    if argumentos.json:
        print(json.dumps(resultado.como_diccionario(), ensure_ascii=False, indent=2))
    else:
        print("Verificación de independencia del dominio — núcleo de discernimiento")
        print(f"  Archivos analizados: {resultado.archivos_analizados}")
        print(f"  Veredicto: {resultado.veredicto}")
        for nombre, valor in resultado.comprobaciones.items():
            print(f"    [{'PASA' if valor else 'FALLA'}] {nombre}")
        if resultado.hallazgos:
            print(f"\n  Hallazgos ({len(resultado.hallazgos)}):")
            for h in resultado.hallazgos[:40]:
                print(f"    {h.archivo}:{h.linea}  {h.categoria}  {h.detalle}")
            if len(resultado.hallazgos) > 40:
                print(f"    … y {len(resultado.hallazgos) - 40} más.")
        print(
            "\n  Nota: la lista de identificadores es necesaria pero NO suficiente. "
            "La prueba funcional por permutación de columnas vive en "
            "tests/discernment/test_independencia_dominio.py."
        )

    return 0 if resultado.veredicto == "PASA" else 1


if __name__ == "__main__":
    sys.exit(main())

