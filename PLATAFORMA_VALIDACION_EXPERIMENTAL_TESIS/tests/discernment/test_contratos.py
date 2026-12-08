"""Pruebas de los contratos del núcleo y de la independencia del dominio.

La independencia se comprueba por **análisis sintáctico** (AST) sobre
``engines/discernment/**``, con control positivo: se introduce deliberadamente
un identificador del dominio académico y la verificación **debe** fallar. Sin
ese control, una verificación que siempre pasa no demuestra nada.
"""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

from engines.discernment.contratos import (
    CATEGORIAS_NATURALEZA_CONOCIDAS,
    ESTADOS_FASE,
    ESTADOS_OMISION,
    ContenidoGenerico,
    ErrorDeDiscernimiento,
    Evidencia,
    UnidadAnalisis,
    resumen_ausencias,
)

RAIZ = Path(__file__).resolve().parents[2]
if str(RAIZ) not in sys.path:
    sys.path.insert(0, str(RAIZ))

from scripts.verificar_independencia_dominio import (  # noqa: E402
    IDENTIFICADORES_PROHIBIDOS,
    verificar,
    verificar_identificadores,
)


class TestContenidoGenerico:
    """Modelo genérico de contenido, sin campos del dominio."""

    def test_contenido_minimo_se_construye(self):
        c = ContenidoGenerico(contenido_id="C-1", fuente_id="F-1")

        assert c.contenido_id == "C-1"
        assert c.campos == {}

    def test_contenido_sin_identificador_es_rechazado(self):
        with pytest.raises(ErrorDeDiscernimiento, match="contenido_id"):
            ContenidoGenerico(contenido_id="", fuente_id="F-1")

    def test_contenido_sin_fuente_es_rechazado(self):
        """Sin fuente, la evidencia no es rastreable hasta su origen."""
        with pytest.raises(ErrorDeDiscernimiento, match="fuente_id"):
            ContenidoGenerico(contenido_id="C-1", fuente_id="")

    def test_campo_ausente_devuelve_none(self):
        c = ContenidoGenerico(
            contenido_id="C-1", fuente_id="F-1", campos={"a": 1}
        )

        assert c.campo("inexistente") is None
        assert c.campo("a") == 1

    def test_tiene_campo_distingue_ausente_de_nulo(self):
        """Es la comprobación que impide convertir una ausencia en defecto."""
        c = ContenidoGenerico(
            contenido_id="C-1", fuente_id="F-1", campos={"a": 1, "b": None}
        )

        assert c.tiene_campo("a") is True
        assert c.tiene_campo("b") is False
        assert c.tiene_campo("inexistente") is False

    def test_el_contenido_se_serializa_completo(self):
        c = ContenidoGenerico(
            contenido_id="C-1",
            fuente_id="F-1",
            campos={"a": 1},
            hash_contenido="h",
        )

        assert c.como_diccionario()["hash_contenido"] == "h"
        assert c.como_diccionario()["campos"] == {"a": 1}


class TestUnidadAnalisis:
    """Unidad de análisis con clave declarada por el perfil."""

    def test_unidad_se_construye_con_su_clave(self):
        u = UnidadAnalisis(
            unidad_id="U-1", clave=("a", "b"), tipo="entidad"
        )

        assert u.clave == ("a", "b")

    def test_unidad_sin_identificador_es_rechazada(self):
        with pytest.raises(ErrorDeDiscernimiento, match="unidad_id"):
            UnidadAnalisis(unidad_id="", clave=("a",), tipo="t")

    def test_unidad_sin_clave_es_rechazada(self):
        with pytest.raises(ErrorDeDiscernimiento, match="clave no vacía"):
            UnidadAnalisis(unidad_id="U-1", clave=(), tipo="t")

    def test_la_clave_normaliza_mayusculas_y_espacios(self):
        """Dos escrituras de la misma clave producen la misma unidad."""
        a = UnidadAnalisis.calcular_clave(["Alfa", "BETA"])
        b = UnidadAnalisis.calcular_clave(["  alfa ", "beta"])

        assert a == b

    def test_la_clave_marca_los_componentes_ausentes(self):
        """Un componente ausente no desaparece: se marca explícitamente."""
        clave = UnidadAnalisis.calcular_clave(["alfa", None])

        assert clave == ("alfa", "<AUSENTE>")
        assert len(clave) == 2

    def test_la_clave_no_colisiona_al_faltar_un_componente(self):
        """Marcar la ausencia evita que dos unidades distintas colisionen."""
        con_ausente = UnidadAnalisis.calcular_clave(["alfa", None])
        con_texto = UnidadAnalisis.calcular_clave(["alfa", "beta"])

        assert con_ausente != con_texto

    def test_unidad_encuentra_su_contenido(self):
        c = ContenidoGenerico(contenido_id="C-1", fuente_id="F-1")
        u = UnidadAnalisis(
            unidad_id="U-1", clave=("a",), tipo="t", contenidos=(c,)
        )

        assert u.contenido("C-1") is c
        assert u.contenido("C-9") is None


class TestEstadosDeOmision:
    """Estados de fase y de omisión."""

    def test_los_estados_incluyen_no_aplica_y_no_disponible(self):
        assert "NO_APLICA" in ESTADOS_FASE
        assert "NO_DISPONIBLE" in ESTADOS_FASE

    def test_los_estados_de_omision_son_exactamente_dos(self):
        assert set(ESTADOS_OMISION) == {"NO_APLICA", "NO_DISPONIBLE"}

    def test_una_fase_omitida_no_se_confunde_con_ejecutada(self):
        assert "EJECUTADA" not in ESTADOS_OMISION
        assert "PARCIAL" not in ESTADOS_OMISION


class TestNaturalezasDeConclusion:
    """Las naturalezas de conclusión son nueve y distintas."""

    def test_son_nueve_y_sin_repetir(self):
        assert len(CATEGORIAS_NATURALEZA_CONOCIDAS) == 9
        assert len(set(CATEGORIAS_NATURALEZA_CONOCIDAS)) == 9

    def test_cada_naturaleza_es_distinta_de_las_demas(self):
        """Regresión ADV-IMP-06: se recorre el catálogo real, no literales.

        Una versión anterior comparaba cuatro pares de **literales escritos a
        mano**, sin tocar el código de producción. No podía fallar por ningún
        cambio en el catálogo: el nombre de la prueba prometía verificar que las
        naturalezas son distintas y no lo hacía.

        Ahora se recorren todas las combinaciones del catálogo real y se exige que
        ningún par coincida. La prueba **falla** si se introduce un duplicado en
        `CATEGORIAS_NATURALEZA_CONOCIDAS`.
        """
        from itertools import combinations

        for a, b in combinations(CATEGORIAS_NATURALEZA_CONOCIDAS, 2):
            assert a != b, (
                f"El catálogo de naturalezas contiene un duplicado: {a!r} aparece "
                "dos veces."
            )

    def test_el_catalogo_de_naturalezas_es_el_declarado(self):
        """El catálogo contiene las nueve naturalezas del contrato."""
        esperadas = {
            "HECHO_OBSERVADO",
            "EVIDENCIA_DOCUMENTADA",
            "INFERENCIA_ALGORITMO",
            "PROBABILIDAD_ESTIMADA",
            "INCERTIDUMBRE",
            "CONTRADICCION",
            "INFORMACION_INSUFICIENTE",
            "DECISION_HUMANA",
            "DECISION_INSTITUCIONAL_VERIFICADA",
        }
        assert set(CATEGORIAS_NATURALEZA_CONOCIDAS) == esperadas, (
            "El catálogo de naturalezas no coincide con el declarado en el "
            "contrato: una naturaleza nueva o eliminada exige actualizar el "
            "contrato, no solo la prueba."
        )


class TestResumenDeAusencias:
    """Utilidad compartida de declaración de ausencias."""

    def test_resume_los_elementos_ausentes(self):
        resumen = resumen_ausencias({"a": 1, "b": None, "c": []})

        assert resumen["n_ausentes"] == 2
        assert set(resumen["ausentes"]) == {"b", "c"}
        assert resumen["n_elementos"] == 3

    def test_el_cero_no_es_una_ausencia(self):
        """Un cero declarado es un valor, no un dato faltante."""
        resumen = resumen_ausencias({"a": 0, "b": False})

        assert resumen["n_ausentes"] == 0

    def test_acepta_motivos_especificos(self):
        resumen = resumen_ausencias({"a": None}, motivos={"a": "no se recuperó"})

        assert resumen["ausentes"]["a"] == "no se recuperó"

    def test_la_ausencia_sin_motivo_trae_uno_por_omision(self):
        resumen = resumen_ausencias({"a": None})

        assert resumen["ausentes"]["a"]


class TestIndependenciaDelDominio:
    """Verificación por AST de la independencia del dominio.

    Se ejerce la verificación **canónica** del proyecto
    (``scripts/verificar_independencia_dominio.py``), no una copia: si la
    comprobación oficial y la prueba divergieran, la prueba acreditaría algo
    distinto de lo que el proyecto declara.
    """

    def test_el_nucleo_es_independiente_del_dominio(self):
        """La verificación pasa sobre el núcleo real, en sus cuatro comprobaciones."""
        resultado = verificar()

        assert resultado.veredicto == "PASA"
        assert resultado.hallazgos == []
        assert resultado.archivos_analizados >= 10
        assert resultado.comprobaciones["sin_identificadores_del_dominio"] is True
        assert resultado.comprobaciones["sin_importacion_del_dominio"] is True

    def test_el_nucleo_no_importa_domain_ni_app(self):
        """Regla de dependencia RNF-006 sobre el núcleo."""
        resultado = verificar()

        assert resultado.comprobaciones["sin_importacion_del_dominio"] is True

    def test_control_positivo_identificador_del_dominio_hace_fallar(self):
        """Reintroducir el dominio **debe** hacer fallar la verificación.

        Sin este control, la verificación podría estar pasando por no comprobar
        nada. Se ejerce la comprobación de identificadores sobre un núcleo
        deliberadamente acoplado y se exige el hallazgo con su ubicación.
        """
        hallazgos = _detectar_en_fuente(
            "def calcular_oferta_academica(asignatura, docente, grupo):\n"
            "    return {asignatura: docente, 'g': grupo}\n"
        )

        assert hallazgos, "la verificación no detectó el dominio académico"
        detalle = " ".join(h.detalle for h in hallazgos)
        assert "asignatura" in detalle
        assert "docente" in detalle

    def test_control_positivo_de_cada_identificador_prohibido(self):
        """Cada identificador de la lista se detecta de verdad."""
        for prohibido in IDENTIFICADORES_PROHIBIDOS:
            hallazgos = _detectar_en_fuente(
                f"def funcion_de_prueba({prohibido}):\n"
                f"    return {prohibido}\n"
            )

            assert hallazgos, f"no se detectó {prohibido!r}"

    def test_los_docstrings_no_cuentan_como_violacion(self):
        """La documentación puede explicar qué NO contiene el núcleo."""
        hallazgos = _detectar_en_fuente(
            '"""Este módulo no menciona asignatura ni docente ni facultad."""\n'
            "\n"
            "def calcular(a):\n"
            '    """Devuelve a. No usa oferta ni creditos."""\n'
            "    return a\n"
        )

        assert hallazgos == []

    def test_los_hallazgos_declaran_archivo_y_linea(self):
        """Un hallazgo sin ubicación no es corregible."""
        hallazgos = _detectar_en_fuente(
            "def uno():\n"
            "    pass\n"
            "\n"
            "def calcular(docente):\n"
            "    return docente\n"
        )

        assert hallazgos
        assert all(h.archivo for h in hallazgos)
        assert all(h.linea > 0 for h in hallazgos)
        assert "docente" in hallazgos[0].detalle

    def test_el_informe_declara_el_alcance_y_su_limitacion(self):
        """La verificación declara qué comprobó y qué no puede comprobar."""
        informe = verificar().como_diccionario()

        assert informe["veredicto"] == "PASA"
        assert "alcance" in informe
        assert "limitacion_declarada" in informe
        assert "NO suficiente" in informe["limitacion_declarada"]


def _detectar_en_fuente(fuente: str):
    """Ejecuta la comprobación canónica de identificadores sobre un texto dado.

    Se escribe la fuente en un archivo temporal y se apunta la comprobación del
    proyecto a él, de modo que la prueba ejerza **el mismo código** que la
    verificación oficial y no una reimplementación que podría divergir.
    """
    import tempfile

    from scripts import verificar_independencia_dominio as modulo
    from scripts.verificar_independencia_dominio import Resultado

    with tempfile.TemporaryDirectory() as carpeta:
        archivo = Path(carpeta) / "modulo_de_control.py"
        archivo.write_text(fuente, encoding="utf-8")

        original = modulo._archivos_del_nucleo
        modulo._archivos_del_nucleo = lambda: [archivo]
        try:
            resultado = Resultado()
            verificar_identificadores(resultado)
        finally:
            modulo._archivos_del_nucleo = original

    return list(resultado.hallazgos)
