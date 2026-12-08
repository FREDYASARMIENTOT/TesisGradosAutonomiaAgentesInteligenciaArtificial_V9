"""Pruebas del contrato de perfil de dominio.

Requisito central: un perfil incompleto se **RECHAZA** indicando exactamente qué
elemento falta, y **no** se completa con valores por omisión silenciosos.
"""

from __future__ import annotations

import pytest

from engines.discernment.perfil import (
    CAMPOS_OBLIGATORIOS_NOMBRES,
    ErrorDePerfil,
    PerfilIncompleto,
    cargar_perfil,
    componentes_de_clave,
    declarar_version_de_ejecucion,
    hash_de_perfil,
    validar_perfil,
    verificar_perfil_aplicado,
)
from tests.discernment.ayudas import perfil_valido


class TestPerfilCompleto:
    """Un perfil completo se acepta y queda versionado por hash."""

    def test_perfil_completo_es_valido(self):
        resultado = validar_perfil(perfil_valido())

        assert resultado.valido is True
        assert resultado.faltantes == ()
        assert resultado.hash_contenido is not None

    def test_perfil_completo_se_carga(self):
        perfil = cargar_perfil(perfil_valido())

        assert perfil.perfil_id == "PERFIL_GENERICO_PRUEBA"
        assert perfil.version == "1.0.0"
        assert perfil.hash_contenido is not None

    def test_la_carga_registra_version_y_hash(self):
        """Requisito: el sistema registra versión y hash de contenido."""
        perfil = cargar_perfil(perfil_valido())
        declaracion = declarar_version_de_ejecucion(perfil)

        assert declaracion["perfil_version"] == "1.0.0"
        assert declaracion["perfil_hash"] is not None
        assert declaracion["hash_disponible"] is True

    def test_el_hash_es_estable_ante_el_orden_de_claves(self):
        """Dos diccionarios equivalentes producen el mismo hash."""
        a = perfil_valido()
        b = dict(reversed(list(perfil_valido().items())))

        assert hash_de_perfil(a) == hash_de_perfil(b)

    def test_el_hash_cambia_con_el_contenido(self):
        """Un perfil modificado produce otro hash."""
        a = perfil_valido()
        b = perfil_valido(version="2.0.0")

        assert hash_de_perfil(a) != hash_de_perfil(b)

    def test_los_componentes_de_clave_se_leen_del_perfil(self):
        perfil = cargar_perfil(perfil_valido())

        assert componentes_de_clave(perfil) == ("componente_uno", "componente_dos")


class TestPerfilIncompleto:
    """El perfil incompleto se rechaza indicando el elemento faltante."""

    def test_perfil_sin_un_obligatorio_es_rechazado(self):
        """Falta la taxonomía: el rechazo la nombra exactamente."""
        incompleto = perfil_valido()
        del incompleto["categorias_discernimiento"]

        with pytest.raises(PerfilIncompleto) as excinfo:
            cargar_perfil(incompleto)

        assert "categorias_discernimiento" in excinfo.value.elementos_faltantes
        assert "categorias_discernimiento" in str(excinfo.value)

    def test_el_rechazo_lista_exactamente_lo_que_falta(self):
        """Varios elementos ausentes se reportan todos, no sólo el primero."""
        incompleto = perfil_valido()
        del incompleto["unidad_analisis"]
        del incompleto["fuentes_autorizadas"]
        del incompleto["dominio_institucional"]

        resultado = validar_perfil(incompleto)

        assert resultado.valido is False
        assert set(resultado.faltantes) == {
            "unidad_analisis",
            "fuentes_autorizadas",
            "dominio_institucional",
        }

    def test_el_rechazo_explica_por_que_cada_elemento_es_obligatorio(self):
        """El detalle del rechazo explica cada falta, no sólo la nombra."""
        incompleto = perfil_valido()
        del incompleto["version"]

        with pytest.raises(PerfilIncompleto) as excinfo:
            cargar_perfil(incompleto)

        assert "version" in excinfo.value.detalle
        assert excinfo.value.detalle["version"]

    def test_no_se_completa_ningun_elemento_por_omision(self):
        """El perfil rechazado no se completa: el error lo declara."""
        incompleto = perfil_valido()
        del incompleto["tipo_contenido"]

        with pytest.raises(PerfilIncompleto) as excinfo:
            cargar_perfil(incompleto)

        assert "omisión" in str(excinfo.value)

    def test_campos_vacios_cuentan_como_ausentes(self):
        """Un campo en blanco no es un valor declarado."""
        assert validar_perfil(perfil_valido(dominio_institucional="")).valido is False
        assert validar_perfil(perfil_valido(fuentes_autorizadas=[])).valido is False
        assert validar_perfil(
            perfil_valido(categorias_discernimiento=None)
        ).valido is False
        assert validar_perfil(perfil_valido(version="   ")).valido is False
        assert validar_perfil(
            perfil_valido(requisitos_trazabilidad=[])
        ).valido is False

    def test_campo_opcional_vacio_no_invalida_el_perfil(self):
        """La taxonomía es declarable; si no lo está, no inventa categorías.

        Un elemento **opcional** ausente no se rechaza, pero tampoco se rellena:
        el perfil queda sin taxonomía y así lo declara.
        """
        resultado = validar_perfil(perfil_valido(taxonomia=None))

        assert resultado.valido is True
        assert cargar_perfil(perfil_valido(taxonomia=None)).taxonomia == ()

    def test_perfil_sin_unidad_de_analisis_es_rechazado(self):
        """Sin unidad de análisis ninguna salida es contrastable."""
        resultado = validar_perfil(perfil_valido(unidad_analisis={}))

        assert resultado.valido is False
        assert "unidad_analisis" in resultado.faltantes

    def test_unidad_de_analisis_a_medias_es_rechazada(self):
        """Una unidad declarada a medias produce claves incompletas."""
        resultado = validar_perfil(
            perfil_valido(
                unidad_analisis={"unidad_id": "entidad", "tipo": "entidad_generica"}
            )
        )

        assert resultado.valido is False
        assert "unidad_analisis.componentes_clave" in resultado.faltantes

    def test_perfil_vacio_es_rechazado_con_todos_los_obligatorios(self):
        """Un perfil vacío reporta todos los elementos obligatorios."""
        resultado = validar_perfil({})

        assert resultado.valido is False
        for campo in CAMPOS_OBLIGATORIOS_NOMBRES:
            assert campo in resultado.faltantes

    def test_validar_no_lanza_y_cargar_si(self):
        """``validar_perfil`` permite inspeccionar; ``cargar_perfil`` rechaza."""
        incompleto = perfil_valido()
        del incompleto["requisitos_trazabilidad"]

        resultado = validar_perfil(incompleto)
        assert resultado.valido is False

        with pytest.raises(ErrorDePerfil):
            cargar_perfil(incompleto)

    def test_perfil_invalido_no_produce_hash(self):
        """Sin perfil válido no hay hash: no se acredita una versión inexistente."""
        incompleto = perfil_valido()
        del incompleto["perfil_id"]

        assert validar_perfil(incompleto).hash_contenido is None


class TestVersionadoDelPerfil:
    """El perfil aplicado se distingue del modificado."""

    def test_verificacion_detecta_un_perfil_modificado(self):
        """Un perfil cambiado después de la ejecución no pasa por el aplicado."""
        perfil = cargar_perfil(perfil_valido())
        hash_registrado = perfil.hash_contenido

        modificado = cargar_perfil(perfil_valido(umbrales={"suficiencia_alta": 0.9}))
        verificacion = verificar_perfil_aplicado(modificado, hash_registrado)

        assert verificacion["coincide"] is False
        assert "cambió después de la ejecución" in verificacion["declaracion"]
        assert "NO debe presentarse como el aplicado" in verificacion["declaracion"]

    def test_verificacion_confirma_el_perfil_igual(self):
        perfil = cargar_perfil(perfil_valido())
        verificacion = verificar_perfil_aplicado(perfil, perfil.hash_contenido)

        assert verificacion["coincide"] is True

    def test_declaracion_de_ejecucion_sin_hash_lo_admite(self):
        """Sin hash disponible se declara el motivo, no se finge verificación."""
        from engines.discernment.contratos import PerfilDominio

        perfil = PerfilDominio(
            perfil_id="P",
            version="1",
            dominio_institucional="d",
            tipo_contenido="t",
            unidad_analisis={"unidad_id": "u", "componentes_clave": ["a"]},
        )
        declaracion = declarar_version_de_ejecucion(perfil)

        assert declaracion["hash_disponible"] is False
        assert declaracion["motivo_hash_no_disponible"] is not None


class TestPerfilNoContieneDominio:
    """El perfil es el lugar del dominio; el núcleo no lo es."""

    def test_el_contrato_de_perfil_admite_cualquier_dominio(self):
        """Un perfil completo de un dominio inventado se acepta."""
        perfil = cargar_perfil(
            perfil_valido(
                perfil_id="PERFIL_OTRO_DOMINIO",
                dominio_institucional="trazabilidad_de_procesos_internos",
                taxonomia=["CONFORME", "NO_CONFORME", "INDETERMINADO"],
            )
        )

        assert perfil.dominio_institucional == "trazabilidad_de_procesos_internos"
        assert perfil.taxonomia == ("CONFORME", "NO_CONFORME", "INDETERMINADO")

    def test_perfil_publica_su_hash_de_contenido(self):
        """El perfil cargado expone el hash que la ejecución declarará."""
        perfil = cargar_perfil(perfil_valido())
        diccionario = perfil.como_diccionario()

        assert diccionario["hash_contenido"] == perfil.hash_contenido
        assert diccionario["perfil_id"] == "PERFIL_GENERICO_PRUEBA"
