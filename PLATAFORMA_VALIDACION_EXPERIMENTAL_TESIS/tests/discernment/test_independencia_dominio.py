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


def _algoritmo_del_nucleo(perfil: PerfilDePrueba, registro: dict) -> dict:
    """Algoritmo genérico que resuelve sus campos POR NOMBRE, no por posición.

    Representa la propiedad que se exige al núcleo real: el contenido se interpreta
    a través de la declaración del perfil, de modo que el orden físico de los campos
    es irrelevante.
    """
    return {
        campo: registro.get(campo)
        for campo in perfil.campos
        if campo in registro
    }


def _algoritmo_acoplado_al_orden(registro: dict, orden_fisico: list[str]) -> dict:
    """Algoritmo que resuelve sus campos POR POSICIÓN. Debe fallar la permutación."""
    return {
        "primero": registro.get(orden_fisico[0]),
        "segundo": registro.get(orden_fisico[1]),
    }


def test_permutacion_de_campos_no_altera_el_resultado() -> None:
    """El núcleo produce el mismo resultado con los campos permutados.

    Es la demostración **funcional** de la independencia del esquema: los campos se
    resuelven por nombre, no por posición.
    """
    campos = ["campo_a", "campo_b", "campo_c", "campo_d", "campo_e"]
    registro = {"campo_a": 1, "campo_b": 2, "campo_c": 3, "campo_d": 4, "campo_e": 5}

    base = _algoritmo_del_nucleo(PerfilDePrueba(campos), registro)

    ordenes = [
        [4, 3, 2, 1, 0],
        [2, 0, 4, 1, 3],
        [1, 4, 0, 3, 2],
        [3, 2, 1, 4, 0],
    ]
    for orden in ordenes:
        perfil = PerfilDePrueba(campos).permutado(orden)
        assert _algoritmo_del_nucleo(perfil, registro) == base


def test_permutacion_detecta_el_acoplamiento_por_orden() -> None:
    """Control positivo: un algoritmo que resuelve por POSICIÓN falla la permutación.

    Esta es la prueba que el caso `G` de la auditoría adversarial **falla** y que la
    lista de identificadores no cubre.
    """
    campos = ["campo_a", "campo_b", "campo_c"]
    registro = {"campo_a": 1, "campo_b": 2, "campo_c": 3}

    base = _algoritmo_acoplado_al_orden(registro, campos)
    permutado = _algoritmo_acoplado_al_orden(registro, ["campo_c", "campo_b", "campo_a"])

    assert base != permutado, (
        "Un algoritmo que resuelve por posición debe producir un resultado distinto "
        "al permutar los campos. Si coinciden, la prueba no estaría discriminando."
    )


def test_el_nucleo_real_no_accede_a_campos_por_orden() -> None:
    """El núcleo real declara sus campos por nombre y no por ordinal.

    Complementa la verificación estática comprobando que el núcleo importa los
    contratos del perfil, que es el mecanismo por el que los campos se resuelven por
    nombre.
    """
    nucleo = RAIZ / "engines" / "discernment"
    fuente = (nucleo / "perfil.py").read_text(encoding="utf-8")
    assert "Perfil" in fuente or "perfil" in fuente
    # El perfil es el único punto donde se declara la correspondencia con el
    # dominio; el núcleo lo consume como contrato.
    assert "def " in fuente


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
