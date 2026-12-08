"""Pruebas de la compuerta de privacidad.

La prueba más importante es el **caso positivo**: se introducen datos
personales deliberados y se verifica que el sistema los bloquea. Una prueba que
sólo comprueba ausencia de datos personales no demuestra que el control
funcione, porque pasaría igual si el control no existiera.
"""

from __future__ import annotations

import pytest

from engines.adversarial.privacy import (
    MARCADOR_REDACTADO,
    DiccionarioDatos,
    ServicioSeudonimizacion,
    ViolacionDePrivacidad,
    detectar_pii_en_valor,
    es_token_seudonimo,
    perfil_seguro,
    verificar_artefacto,
    verificar_perfil,
    verificar_zona_de_datos,
)


@pytest.fixture()
def diccionario():
    d = DiccionarioDatos()
    d.clasificar("unidad_id", "identificadora")
    d.clasificar("nombre_estudiante", "personal")
    d.clasificar("numero_documento", "personal")
    d.clasificar("profesor", "personal")
    d.clasificar("documento_profesor", "personal")
    d.clasificar("asignatura", "predictora")
    d.clasificar("nota", "resultado")
    return d


class TestDeteccion:
    def test_detecta_correo(self):
        assert detectar_pii_en_valor("juan@universidad.edu.co") == "correo"

    def test_detecta_documento(self):
        assert detectar_pii_en_valor("1013259111") == "documento_6_10"

    def test_no_marca_texto_inocuo(self):
        assert detectar_pii_en_valor("INSTITUCIONALIZABLE") is None

    def test_acepta_el_marcador_de_redaccion(self):
        assert detectar_pii_en_valor(MARCADOR_REDACTADO) is None

    def test_acepta_tokens_seudonimos(self):
        token = "SYN-0123456789abcdef"
        assert es_token_seudonimo(token)
        assert detectar_pii_en_valor(token) is None


class TestVerificacionDeArtefactos:
    def test_bloquea_columnas_personales_con_valor_literal(self, diccionario):
        """CASO POSITIVO: datos personales deliberados deben bloquearse."""
        filas = [
            {"unidad_id": "SYN-U1",
             "nombre_estudiante": "MARIA ALEJANDRA GALVIS CASTRO",
             "numero_documento": "1013259111",
             "asignatura": "Cálculo I"},
        ]
        r = verificar_artefacto(filas, diccionario=diccionario)
        assert r.permitido is False
        assert len(r.hallazgos) >= 2
        columnas = {h.columna for h in r.hallazgos}
        assert "nombre_estudiante" in columnas
        assert "numero_documento" in columnas

    def test_permite_valores_redactados(self, diccionario):
        filas = [
            {"unidad_id": "SYN-U1",
             "nombre_estudiante": MARCADOR_REDACTADO,
             "numero_documento": MARCADOR_REDACTADO,
             "asignatura": "Cálculo I"},
        ]
        r = verificar_artefacto(filas, diccionario=diccionario)
        assert r.permitido is True, r.como_diccionario()

    def test_permite_tokens_seudonimos(self, diccionario):
        filas = [
            {"unidad_id": "SYN-U1",
             "nombre_estudiante": "TOK-0123456789abcdef",
             "numero_documento": "SYN-fedcba9876543210",
             "asignatura": "Cálculo I"},
        ]
        assert verificar_artefacto(filas, diccionario=diccionario).permitido is True

    def test_detecta_pii_en_columna_no_clasificada(self, diccionario):
        """La fuga del proyecto de origen ocurrió en una columna no clasificada."""
        filas = [{"unidad_id": "SYN-U1", "observacion": "contacto: ana@uni.edu.co"}]
        r = verificar_artefacto(filas, diccionario=diccionario)
        assert r.permitido is False
        assert r.hallazgos[0].patron == "correo"

    def test_no_marca_enteros_de_columnas_de_resultado(self, diccionario):
        """Una nota de 6 dígitos no es un documento: no debe generar ruido."""
        filas = [{"unidad_id": "SYN-U1", "nota": "1000000"}]
        r = verificar_artefacto(filas, diccionario=diccionario)
        assert r.permitido is True, r.como_diccionario()

    def test_el_informe_no_reproduce_el_dato_completo(self, diccionario):
        """El propio informe de privacidad no debe convertirse en una fuga."""
        filas = [{"unidad_id": "SYN-U1",
                  "numero_documento": "1013259111"}]
        r = verificar_artefacto(filas, diccionario=diccionario)
        muestra = r.hallazgos[0].como_diccionario()["valor_muestra"]
        assert "1013259111" not in muestra


class TestPerfilSeguro:
    def test_el_perfil_no_publica_valores_de_columnas_protegidas(self, diccionario):
        filas = [
            {"unidad_id": f"SYN-U{i}",
             "nombre_estudiante": "MARIA ALEJANDRA GALVIS CASTRO",
             "numero_documento": "1013259111"}
            for i in range(10)
        ]
        perfil = perfil_seguro(filas, diccionario=diccionario)
        assert perfil["nombre_estudiante"]["valores_omitidos"] is True
        assert "valores_mas_comunes" not in perfil["nombre_estudiante"]
        # El perfil completo no debe contener el valor literal en ningún sitio.
        import json

        assert "GALVIS" not in json.dumps(perfil, ensure_ascii=False)
        assert "1013259111" not in json.dumps(perfil, ensure_ascii=False)

    def test_el_perfil_si_reporta_agregados_no_reveladores(self, diccionario):
        filas = [
            {"unidad_id": f"SYN-U{i}", "numero_documento": "1013259111"}
            for i in range(4)
        ]
        perfil = perfil_seguro(filas, diccionario=diccionario)
        assert perfil["numero_documento"]["n"] == 4
        assert perfil["numero_documento"]["n_distintos"] == 1

    def test_perfil_de_columna_no_protegida_si_muestra_valores(self, diccionario):
        filas = [{"unidad_id": f"U{i}", "asignatura": "Cálculo I"} for i in range(6)]
        perfil = perfil_seguro(filas, diccionario=diccionario)
        # El perfil devuelve tuplas (valor, conteo) sin ordenar por nombre.
        assert list(perfil["asignatura"]["valores_mas_comunes"][0]) == [
            "Cálculo I", 6
        ]


class TestVerificacionDePerfiles:
    def test_bloquea_ejemplos_de_columna_protegida(self, diccionario):
        """Reproduce la causa raíz de ADV-R03-01 (perfilar_fuente)."""
        perfil = {
            "nombre_estudiante": {
                "ejemplos": ["MARIA ALEJANDRA GALVIS CASTRO"],
                "valores_mas_comunes": [["MARIA ALEJANDRA GALVIS CASTRO", 3]],
            }
        }
        r = verificar_perfil(perfil, diccionario=diccionario)
        assert r.permitido is False
        assert len(r.hallazgos) >= 2

    def test_permite_perfil_con_valores_omitidos(self, diccionario):
        perfil = {
            "nombre_estudiante": {"n": 10, "valores_omitidos": True},
            "asignatura": {"valores_mas_comunes": [["Cálculo I", 5]]},
        }
        assert verificar_perfil(perfil, diccionario=diccionario).permitido is True


class TestSeudonimizacion:
    def test_produce_tokens_estables(self):
        s = ServicioSeudonimizacion(bytes(range(32)))
        assert s.token("1013259111") == s.token("1013259111")

    def test_produce_tokens_distintos_para_valores_distintos(self):
        s = ServicioSeudonimizacion(bytes(range(32)))
        assert s.token("1013259111") != s.token("1013259112")

    def test_llaves_distintas_producen_tokens_distintos(self):
        a = ServicioSeudonimizacion(bytes(range(32)))
        b = ServicioSeudonimizacion(bytes(range(1, 33)))
        assert a.token("X") != b.token("X")

    def test_exige_entropia_suficiente(self):
        with pytest.raises(ValueError):
            ServicioSeudonimizacion(b"corta")

    def test_seudonimiza_las_columnas_protegidas(self, diccionario):
        s = ServicioSeudonimizacion.generar()
        fila = {
            "unidad_id": "U1",
            "nombre_estudiante": "MARIA ALEJANDRA GALVIS CASTRO",
            "numero_documento": "1013259111",
            "asignatura": "Cálculo I",
        }
        salida = s.seudonimizar_fila(fila, diccionario=diccionario)
        assert salida["nombre_estudiante"].startswith("TOK-")
        assert salida["numero_documento"].startswith("TOK-")
        # Las columnas no protegidas se conservan intactas.
        assert salida["asignatura"] == "Cálculo I"

    def test_el_resultado_seudonimizado_pasa_la_compuerta(self, diccionario):
        s = ServicioSeudonimizacion.generar()
        filas = [
            s.seudonimizar_fila(
                {"unidad_id": f"U{i}",
                 "nombre_estudiante": "MARIA ALEJANDRA GALVIS CASTRO",
                 "numero_documento": "1013259111",
                 "asignatura": "Cálculo I"},
                diccionario=diccionario,
            )
            for i in range(5)
        ]
        assert verificar_artefacto(filas, diccionario=diccionario).permitido is True

    def test_el_token_no_contiene_el_valor_original(self):
        s = ServicioSeudonimizacion.generar()
        token = s.token("1013259111")
        assert "1013259111" not in token


class TestZonasDeDatos:
    def test_permite_la_zona_autorizada(self):
        verificar_zona_de_datos("ZONA2_SEUDONIMIZADA", ["ZONA2_SEUDONIMIZADA"])

    def test_bloquea_la_zona_de_identidad(self):
        with pytest.raises(ViolacionDePrivacidad):
            verificar_zona_de_datos("ZONA1_IDENTIDAD", ["ZONA2_SEUDONIMIZADA"])


class TestClasificacion:
    def test_solo_admite_clasificaciones_conocidas(self, diccionario):
        with pytest.raises(ValueError):
            diccionario.clasificar("x", "inventada")

    def test_la_lista_blanca_excluye_columnas_protegidas(self, diccionario):
        autorizadas = diccionario.lista_blanca(
            "flujo1",
            ["nombre_estudiante", "asignatura", "nota", "numero_documento"],
        )
        assert "nombre_estudiante" not in autorizadas
        assert "numero_documento" not in autorizadas
        assert "asignatura" in autorizadas
        assert "nota" in autorizadas
