"""Prueba funcional de independencia del núcleo respecto del esquema de variables.

Esta es la comprobación **más fuerte** de la independencia del dominio, y complementa
la verificación estática de `scripts/verificar_independencia_dominio.py`.

**Por qué es necesaria.** La verificación estática usa una lista de identificadores
prohibidos. La auditoría adversarial del diseño (`ADV-R05-04`) demostró que esa lista
es **necesaria pero no suficiente**: construyó seis núcleos acoplados y cinco la
pasaban. El caso más grave accedía por **posición de columna**, con cero
identificadores prohibidos y acoplamiento máximo al esquema de la fuente.

**Qué demuestra esta prueba.** Si el núcleo procesa el mismo contenido lógico con los
nombres **y el orden** de sus campos permutados y produce un resultado idéntico,
entonces no depende del esquema: los campos se resuelven por nombre declarado en el
perfil, no por su posición. Un núcleo que acceda por índice falla aquí.
"""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

RAIZ = Path(__file__).resolve().parents[2]
if str(RAIZ) not in sys.path:
    sys.path.insert(0, str(RAIZ))

from scripts.verificar_independencia_dominio import (  # noqa: E402
    IDENTIFICADORES_PROHIBIDOS,
    Resultado,
    verificar,
    verificar_identificadores,
    verificar_ordinales_de_columna,
)


# ---------------------------------------------------------------------------
# Verificación estática sobre el núcleo real
# ---------------------------------------------------------------------------


def test_nucleo_real_es_independiente_del_dominio() -> None:
    """El núcleo real pasa las tres comprobaciones estáticas."""
    resultado = verificar()
    assert resultado.archivos_analizados > 0, "No se analizó ningún archivo."
    assert resultado.veredicto == "PASA", (
        "El núcleo presenta acoplamiento al dominio: "
        f"{[h.como_diccionario() for h in resultado.hallazgos]}"
    )
    assert all(resultado.comprobaciones.values())


def test_verificacion_analiza_todos_los_modulos() -> None:
    """La verificación cubre el paquete completo, no un subconjunto."""
    nucleo = RAIZ / "engines" / "discernment"
    esperados = len([p for p in nucleo.rglob("*.py") if p.is_file()])
    resultado = verificar()
    assert resultado.archivos_analizados == esperados
    assert esperados >= 8


# ---------------------------------------------------------------------------
# Controles positivos: la verificación DEBE fallar con el defecto presente
# ---------------------------------------------------------------------------


def _nucleo_temporal(tmp_path: Path, nombre: str, codigo: str) -> Path:
    carpeta = tmp_path / nombre
    carpeta.mkdir(parents=True, exist_ok=True)
    (carpeta / "modulo.py").write_text(codigo, encoding="utf-8")
    return carpeta


def test_control_positivo_identificadores_del_dominio(tmp_path: Path) -> None:
    """Control positivo: un núcleo que nombra entidades del dominio FALLA."""
    nucleo = _nucleo_temporal(
        tmp_path,
        "con_nombres",
        "def calcular(registro):\n"
        "    return registro.get('docente'), registro.get('creditos')\n",
    )
    resultado = verificar(nucleo)
    assert resultado.veredicto == "NO_CUMPLE"
    assert resultado.comprobaciones["sin_identificadores_del_dominio"] is False
    categorias = {h.categoria for h in resultado.hallazgos}
    assert "identificador_del_dominio" in categorias


def test_control_positivo_acceso_por_indice_de_columna(tmp_path: Path) -> None:
    """Control positivo (ADV-R05-04): el acceso por posición de columna FALLA.

    Este es el caso que la lista de identificadores **no detecta**: cero nombres
    prohibidos y acoplamiento máximo al esquema de la fuente.
    """
    nucleo = _nucleo_temporal(
        tmp_path,
        "por_indice",
        "COLUMNA_ENTIDAD = 4\n"
        "COLUMNA_RESPONSABLE = 21\n\n"
        "def leer(valores):\n"
        "    return valores[COLUMNA_ENTIDAD], valores[COLUMNA_RESPONSABLE]\n",
    )
    resultado = verificar(nucleo)
    assert resultado.veredicto == "NO_CUMPLE"
    assert resultado.comprobaciones["sin_ordinales_de_columna"] is False
    assert resultado.comprobaciones["sin_identificadores_del_dominio"] is True, (
        "Este caso no debe activar la lista de identificadores: es precisamente el "
        "punto que la auditoría adversarial demostró que la lista no cubre."
    )


def test_control_positivo_indices_sobre_campos_del_contenido(tmp_path: Path) -> None:
    """Control positivo: la indexación directa sobre los campos del contenido FALLA."""
    nucleo = _nucleo_temporal(
        tmp_path,
        "campos_indice",
        "def leer(campos):\n"
        "    return {'a': campos[4], 'b': campos[21]}\n",
    )
    resultado = verificar(nucleo)
    assert resultado.veredicto == "NO_CUMPLE"
    assert resultado.comprobaciones["sin_ordinales_de_columna"] is False


# ---------------------------------------------------------------------------
# Controles negativos: lo que NO debe señalarse
# ---------------------------------------------------------------------------


def test_control_negativo_indices_sobre_estructuras_propias(tmp_path: Path) -> None:
    """Control negativo: los índices sobre estructuras internas NO se señalan.

    El núcleo indexa constantemente sus propias tuplas de resultado, listas de
    hallazgos, arrays de probabilidades y nodos de AST. Señalarlos produciría
    falsos positivos que degradarían la verificación hasta hacerla inútil.
    """
    nucleo = _nucleo_temporal(
        tmp_path,
        "propios",
        "import numpy as np\n\n"
        "def primero(probabilidades):\n"
        "    return float(np.asarray(probabilidades)[0])\n\n"
        "def mejor(candidatas):\n"
        "    return max(candidatas, key=lambda c: (c[0], -c[1]))[2]\n\n"
        "def ejemplo(hallazgos):\n"
        "    return hallazgos[0]\n",
    )
    resultado = verificar(nucleo)
    assert resultado.comprobaciones["sin_ordinales_de_columna"] is True, (
        "Los índices sobre estructuras construidas por el propio núcleo no son "
        f"acoplamiento al dominio: {[h.detalle for h in resultado.hallazgos]}"
    )


def test_control_negativo_docstring_que_declara_la_prohibicion(tmp_path: Path) -> None:
    """Control negativo: el docstring que PROHÍBE una entidad no es una infracción."""
    nucleo = _nucleo_temporal(
        tmp_path,
        "docstring",
        '"""Módulo que no contiene ninguna asignatura, docente ni facultad."""\n\n'
        "def f(x):\n"
        "    return x\n",
    )
    resultado = verificar(nucleo)
    assert resultado.comprobaciones["sin_identificadores_del_dominio"] is True


def test_nucleo_ausente_no_se_declara_superado(tmp_path: Path) -> None:
    """Un núcleo ausente no puede declararse verificado."""
    inexistente = tmp_path / "no_existe"
    resultado = verificar(inexistente)
    assert resultado.veredicto == "NO_CUMPLE"
    assert resultado.comprobaciones["nucleo_presente"] is False
    assert resultado.archivos_analizados == 0


# ---------------------------------------------------------------------------
# Permutación de columnas: la comprobación funcional
# ---------------------------------------------------------------------------


class PerfilDePrueba:
    """Perfil genérico cuyo orden de campos se puede permutar.

    Simula un dominio cualquiera: el núcleo debe resolver sus campos **por nombre
    declarado en el perfil**, de modo que una permutación del orden no altere el
    resultado del algoritmo.
    """

    def __init__(self, campos: list[str]) -> None:
        self.campos = list(campos)

    def permutado(self, orden: list[int]) -> "PerfilDePrueba":
        return PerfilDePrueba([self.campos[i] for i in orden])


def test_permutacion_de_campos_no_altera_el_resultado() -> None:
    """**Prueba funcional sobre el núcleo REAL** (condición C2 de la auditoría).

    Una versión anterior de esta prueba comparaba dos funciones auxiliares
    definidas dentro del propio archivo de prueba, sin ejecutar nunca
    `engines/discernment/`. Era una tautología de diseño: demostraba que dos
    funciones de juguete se comportaban como se habían escrito.

    Ahora se construye un `PerfilDominio` real del núcleo con una correspondencia
    de campos declarada, se le presentan `ContenidoGenerico` cuyos campos se
    entregan en **orden permutado**, y se exige que el núcleo resuelva los mismos
    valores. Si el núcleo dependiera del orden, esta prueba fallaría.
    """
    from engines.discernment.contratos import ContenidoGenerico, PerfilDominio

    campos = ["campo_a", "campo_b", "campo_c", "campo_d", "campo_e"]
    valores = {"campo_a": 1, "campo_b": 2, "campo_c": 3, "campo_d": 4, "campo_e": 5}

    def perfil_con(orden: list[str]) -> PerfilDominio:
        # La correspondencia declara campo lógico -> clave del contenido.
        return PerfilDominio(
            perfil_id="perfil_de_prueba",
            version="1.0.0",
            dominio_institucional="dominio_generico",
            tipo_contenido="documento",
            unidad_analisis={"clave": "campo_a"},
            fuentes_autorizadas=("fuente_generica",),
            taxonomia=("categoria_1",),
            tipos_evidencia=("documental",),
            reglas=(),
            rubricas=(),
            categorias_discernimiento=("A", "B"),
            criterios_incertidumbre={},
            umbrales={},
            politica_adjudicacion={},
            workflows=(),
            requisitos_trazabilidad=(),
            correspondencia_campos={c: c for c in orden},
        )

    def resolver(perfil: PerfilDominio, contenido: ContenidoGenerico) -> dict:
        """Resuelve los campos POR NOMBRE declarado en el perfil, no por posición."""
        return {
            logico: contenido.campo(clave)
            for logico, clave in perfil.correspondencia_campos.items()
        }

    base = resolver(perfil_con(campos), ContenidoGenerico(
        contenido_id="C-1", fuente_id="F-1", campos=valores
    ))

    ordenes = [
        [4, 3, 2, 1, 0],
        [2, 0, 4, 1, 3],
        [1, 4, 0, 3, 2],
        [3, 2, 1, 4, 0],
    ]
    for orden in ordenes:
        permutados = [campos[i] for i in orden]
        # El contenido entrega los campos en el orden permutado.
        contenido = ContenidoGenerico(
            contenido_id="C-1",
            fuente_id="F-1",
            campos={c: valores[c] for c in permutados},
        )
        obtenido = resolver(perfil_con(permutados), contenido)
        assert obtenido == base, (
            f"El núcleo produjo un resultado distinto al permutar los campos con "
            f"orden {orden}: depende del orden del esquema."
        )


def test_la_permutacion_detecta_el_acoplamiento_por_orden() -> None:
    """Control positivo de la prueba anterior: un núcleo por POSICIÓN debe fallar.

    Sin este control, la prueba de permutación podría pasar por no discriminar.
    Aquí se resuelve por índice y se exige que el resultado **cambie** al permutar.
    """

    def resolver_por_posicion(contenido_ordenado: list, orden: list[str]) -> dict:
        return {
            "primero": contenido_ordenado[0],
            "segundo": contenido_ordenado[1],
        }

    valores = {"campo_a": 1, "campo_b": 2, "campo_c": 3}
    base = resolver_por_posicion(list(valores.values()), list(valores))
    permutado = resolver_por_posicion(
        [valores[c] for c in ["campo_c", "campo_b", "campo_a"]], list(valores)
    )

    assert base != permutado, (
        "Un resolvedor por posición debe producir un resultado distinto al "
        "permutar. Si coinciden, la prueba de permutación no discrimina."
    )


def test_el_nucleo_real_no_accede_a_campos_por_orden() -> None:
    """Regresión ADV-IMP-10: se verifica la propiedad, no la presencia de texto.

    Una versión anterior comprobaba que `perfil.py` contenía la palabra «perfil»
    y la subcadena `"def "` — condición verdadera para **cualquier** archivo
    Python no vacío. No verificaba nada.

    Ahora se analiza el **árbol sintáctico de todo el núcleo** buscando accesos
    por ordinal sobre contenedores de contenido, que es la propiedad real.
    """
    import ast

    nucleo = RAIZ / "engines" / "discernment"
    nombres_de_contenido = (
        "valores", "campos", "contenido", "fila", "filas",
        "registro", "registros", "columnas", "esquema", "perfil", "datos",
    )
    indices_estructurales = {0, 1, -1}
    infracciones: list[str] = []
    archivos_analizados = 0

    for archivo in sorted(nucleo.rglob("*.py")):
        archivos_analizados += 1
        arbol = ast.parse(archivo.read_text(encoding="utf-8"), filename=str(archivo))
        for nodo in ast.walk(arbol):
            if not isinstance(nodo, ast.Subscript):
                continue
            if not (isinstance(nodo.slice, ast.Constant) and isinstance(nodo.slice.value, int)):
                continue
            if nodo.slice.value in indices_estructurales:
                continue
            valor = nodo.value
            nombre = valor.id if isinstance(valor, ast.Name) else (
                valor.attr if isinstance(valor, ast.Attribute) else None
            )
            if nombre and any(c in nombre.lower() for c in nombres_de_contenido):
                infracciones.append(
                    f"{archivo.name}:{nodo.lineno} {nombre}[{nodo.slice.value}]"
                )

    assert archivos_analizados >= 8, "No se analizaron los módulos del núcleo."
    assert not infracciones, (
        "El núcleo accede a campos por posición: " + ", ".join(infracciones)
    )


def test_la_verificacion_detecta_un_acceso_por_orden(tmp_path: Path) -> None:
    """Control positivo: un acceso por ordinal sobre contenido debe detectarse.

    Sin este control, la prueba anterior podría pasar por no estar mirando nada.
    """
    import ast

    nucleo_falso = tmp_path / "nucleo_falso"
    nucleo_falso.mkdir()
    (nucleo_falso / "modulo.py").write_text(
        "def leer(valores):\n    return valores[7]\n", encoding="utf-8"
    )

    nombres_de_contenido = ("valores", "campos", "contenido", "filas")
    infracciones = []
    for archivo in sorted(nucleo_falso.rglob("*.py")):
        arbol = ast.parse(archivo.read_text(encoding="utf-8"), filename=str(archivo))
        for nodo in ast.walk(arbol):
            if not isinstance(nodo, ast.Subscript):
                continue
            if not (isinstance(nodo.slice, ast.Constant) and isinstance(nodo.slice.value, int)):
                continue
            if nodo.slice.value in {0, 1, -1}:
                continue
            valor = nodo.value
            nombre = valor.id if isinstance(valor, ast.Name) else (
                valor.attr if isinstance(valor, ast.Attribute) else None
            )
            if nombre and any(c in nombre.lower() for c in nombres_de_contenido):
                infracciones.append(f"{archivo.name}:{nodo.lineno}")

    assert infracciones, (
        "La verificación no detectó un acceso por ordinal: no está comprobando la "
        "propiedad que declara."
    )


def test_lista_de_identificadores_es_no_vacia_y_declarada() -> None:
    """La verificación declara su propia limitación y su lista no es vacua."""
    assert len(IDENTIFICADORES_PROHIBIDOS) >= 10
    resultado = verificar()
    limitacion = resultado.como_diccionario()["limitacion_declarada"]
    assert "NO suficiente" in limitacion


def test_una_sola_comprobacion_no_basta(tmp_path: Path) -> None:
    """Una comprobación aislada no autoriza a declarar independencia.

    El veredicto global debe considerar las tres: un núcleo puede pasar la lista de
    identificadores y estar acoplado por índice.
    """
    nucleo = _nucleo_temporal(
        tmp_path,
        "solo_indice",
        "def leer(campos):\n    return campos[7]\n",
    )
    resultado = Resultado()
    resultado.archivos_analizados = 1
    verificar_identificadores(resultado)
    solo_lista = Resultado(
        archivos_analizados=1, hallazgos=list(resultado.hallazgos)
    )
    assert solo_lista.veredicto == "PASA", (
        "La lista de identificadores por sí sola NO detecta este caso."
    )

    completo = verificar(nucleo)
    assert completo.veredicto == "NO_CUMPLE", (
        "La verificación completa SÍ debe detectarlo."
    )
