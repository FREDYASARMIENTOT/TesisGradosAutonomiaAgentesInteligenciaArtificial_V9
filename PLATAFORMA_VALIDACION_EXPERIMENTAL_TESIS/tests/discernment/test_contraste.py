"""Pruebas del motor de contraste y del motor de contradicciones.

Requisito: la contradicción se registra con **ambas** evidencias y sus
referencias, y **no** se resuelve por elección arbitraria de una de las dos.
"""

from __future__ import annotations

import pytest

from engines.discernment.contraste import (
    MotorContradicciones,
    MotorContraste,
    contrastar_par,
    detectar_contradicciones,
)
from engines.discernment.contratos import ErrorDeDiscernimiento
from tests.discernment.ayudas import (
    evidencia_ausente,
    evidencia_favorable,
    evidencia_negativa,
)


class TestContrasteDeEvidencias:
    """Contraste entre pares de evidencias."""

    def test_dos_evidencias_con_valores_distintos_discrepan(self):
        """Valores distintos sobre el mismo enunciado producen discrepancia."""
        a = evidencia_favorable("EV-1", valor="uno", fuente_id="F-1")
        b = evidencia_negativa("EV-2", valor="dos", fuente_id="F-2")

        r = contrastar_par(a, b)

        assert r.concordantes is False
        assert r.genera_contradiccion is True
        assert r.evidencia_a_id == "EV-1"
        assert r.evidencia_b_id == "EV-2"

    def test_dos_evidencias_con_el_mismo_valor_concuerdan(self):
        """El mismo valor sobre el mismo enunciado es concordancia."""
        a = evidencia_favorable("EV-1", valor="igual")
        b = evidencia_favorable("EV-2", valor="igual", fuente_id="F-3")

        r = contrastar_par(a, b)

        assert r.concordantes is True
        assert r.genera_contradiccion is False

    def test_ausencia_no_contradice(self):
        """Una ausencia no afirma nada: no puede contradecir a otra evidencia.

        Este es el caso que impide leer la falta de información como
        contradicción o como incumplimiento.
        """
        ausente = evidencia_ausente("EV-A", fuente_id="F-1")
        informada = evidencia_favorable("EV-F", valor="algo", fuente_id="F-2")

        r = contrastar_par(ausente, informada)

        assert r.concordantes is None
        assert r.genera_contradiccion is False
        assert r.tipo == "AUSENCIA_NO_CONTRASTA"
        assert r.motivo is not None and "AUSENCIA" in r.motivo

    def test_evidencias_de_unidades_distintas_no_se_contrastan(self):
        """Comparar unidades distintas fabricaría una contradicción inexistente."""
        a = evidencia_favorable("EV-1", unidad_id="U-1")
        b = evidencia_favorable("EV-2", unidad_id="U-2")

        r = contrastar_par(a, b)

        assert r.concordantes is None
        assert r.tipo == "UNIDADES_DISTINTAS"
        assert r.motivo is not None

    def test_enunciados_distintos_no_se_contrastan(self):
        """Enunciados distintos no son comparables."""
        a = evidencia_favorable("EV-1", enunciado_texto="enunciado A")
        b = evidencia_favorable("EV-2", enunciado_texto="enunciado B")

        r = contrastar_par(a, b)

        assert r.concordantes is None
        assert r.tipo == "ENUNCIADOS_DISTINTOS"

    def test_todos_los_pares_no_repite_el_invertido(self):
        """Con tres evidencias hay tres pares, no seis."""
        evidencias = [
            evidencia_favorable("EV-1", valor="a"),
            evidencia_favorable("EV-2", valor="b"),
            evidencia_favorable("EV-3", valor="c"),
        ]

        pares = MotorContraste.todos_los_pares(evidencias)

        assert len(pares) == 3

    def test_resumen_de_contrastes_declara_indeterminados(self):
        """Lo indeterminado no se pliega dentro de lo concordante."""
        ausente = evidencia_ausente("EV-A")
        informada = evidencia_favorable("EV-F", valor="x")

        resumen = MotorContraste.resumir([contrastar_par(ausente, informada)])

        assert resumen["n_indeterminados"] == 1
        assert resumen["n_concordantes"] == 0
        assert resumen["n_discrepantes"] == 0

    def test_sin_contrastes_declara_ausencia_de_analisis(self):
        """Sin contrastes se declara ausencia de análisis, no de discrepancia."""
        resumen = MotorContraste.resumir([])

        assert resumen["n_contrastes"] == 0
        assert resumen["motivo_sin_contrastes"] is not None


class TestContradicciones:
    """Registro de contradicciones con ambas evidencias."""

    def test_contradiccion_registra_ambas_evidencias(self):
        """La contradicción conserva las dos referencias enfrentadas."""
        a = evidencia_favorable("EV-1", valor="uno", fuente_id="F-1", contenido_id="C-1")
        b = evidencia_negativa("EV-2", valor="dos", fuente_id="F-2", contenido_id="C-2")

        (contradiccion,) = detectar_contradicciones([a, b])

        assert contradiccion.evidencia_a_id == "EV-1"
        assert contradiccion.evidencia_b_id == "EV-2"
        assert contradiccion.referencias == ("EV-1", "EV-2")

    def test_contradiccion_conserva_procedencia_de_ambas(self):
        """Cada referencia incluye fuente, contenido y valor enfrentados."""
        a = evidencia_favorable("EV-1", valor="uno", fuente_id="F-1", contenido_id="C-1")
        b = evidencia_negativa("EV-2", valor="dos", fuente_id="F-2", contenido_id="C-2")

        (contradiccion,) = detectar_contradicciones([a, b])

        assert contradiccion.referencia_a["fuente_id"] == "F-1"
        assert contradiccion.referencia_a["contenido_id"] == "C-1"
        assert contradiccion.referencia_a["valor"] == "uno"
        assert contradiccion.referencia_b["fuente_id"] == "F-2"
        assert contradiccion.referencia_b["valor"] == "dos"

    def test_contradiccion_no_se_resuelve_por_eleccion(self):
        """La contradicción nace sin resolver y sin evidencia ganadora."""
        a = evidencia_favorable("EV-1", valor="uno")
        b = evidencia_negativa("EV-2", valor="dos")

        (contradiccion,) = detectar_contradicciones([a, b])

        assert contradiccion.resuelta is False
        assert contradiccion.resolucion is None
        assert contradiccion.resuelta_por is None
        # No existe ningún campo que elija una de las dos.
        assert "evidencia_ganadora" not in contradiccion.como_diccionario()
        assert "ganadora" not in contradiccion.como_diccionario()

    def test_no_se_registra_la_misma_contradiccion_dos_veces(self):
        """El par invertido no produce una segunda contradicción."""
        a = evidencia_favorable("EV-1", valor="uno")
        b = evidencia_negativa("EV-2", valor="dos")
        c = evidencia_favorable("EV-3", valor="tres")

        contradicciones = detectar_contradicciones([a, b, c])

        pares = [frozenset(x.referencias) for x in contradicciones]
        assert len(pares) == len(set(pares))

    def test_ausencia_no_genera_contradiccion(self):
        """Un conjunto con ausencias no produce contradicciones."""
        evidencias = [
            evidencia_ausente("EV-A1"),
            evidencia_ausente("EV-A2"),
            evidencia_favorable("EV-F", valor="x"),
        ]

        contradicciones = detectar_contradicciones(evidencias)

        assert contradicciones == ()

    def test_resolver_exige_naturaleza_humana_o_institucional(self):
        """El motor no puede cerrar una contradicción que él detectó."""
        a = evidencia_favorable("EV-1", valor="uno")
        b = evidencia_negativa("EV-2", valor="dos")
        (contradiccion,) = detectar_contradicciones([a, b])

        with pytest.raises(ErrorDeDiscernimiento, match="Naturaleza de resolución"):
            MotorContradicciones.resolver(
                contradiccion,
                resolucion="prevalece la primera",
                resuelta_por="el motor",
                naturaleza="INFERENCIA_ALGORITMO",
            )

    def test_resolucion_humana_cierra_la_contradiccion(self):
        """Una decisión humana sí puede cerrarla, declarando quién la tomó."""
        a = evidencia_favorable("EV-1", valor="uno")
        b = evidencia_negativa("EV-2", valor="dos")
        (contradiccion,) = detectar_contradicciones([a, b])

        resuelta = MotorContradicciones.resolver(
            contradiccion,
            resolucion="Se verifica la fuente F-1 y se confirma su vigencia.",
            resuelta_por="revisor-humano-01",
            naturaleza="DECISION_HUMANA",
        )

        assert resuelta.resuelta is True
        assert resuelta.resuelta_por == "revisor-humano-01"
        assert resuelta.naturaleza_resolucion == "DECISION_HUMANA"
        # Las dos evidencias siguen registradas.
        assert resuelta.referencias == ("EV-1", "EV-2")

    def test_resolucion_sin_responsable_es_rechazada(self):
        """Una contradicción no se cierra de forma anónima."""
        a = evidencia_favorable("EV-1", valor="uno")
        b = evidencia_negativa("EV-2", valor="dos")
        (contradiccion,) = detectar_contradicciones([a, b])

        with pytest.raises(ErrorDeDiscernimiento, match="resolución"):
            MotorContradicciones.resolver(
                contradiccion,
                resolucion="",
                resuelta_por="alguien",
                naturaleza="DECISION_HUMANA",
            )

    def test_contradiccion_consigo_misma_es_rechazada(self):
        """Una contradicción no puede enfrentar una evidencia consigo misma."""
        from engines.discernment.contratos import Contradiccion

        with pytest.raises(ErrorDeDiscernimiento, match="consigo misma"):
            Contradiccion(
                contradiccion_id="CD-1",
                unidad_id="U-1",
                enunciado="e",
                evidencia_a_id="EV-1",
                evidencia_b_id="EV-1",
                descripcion="d",
            )

    def test_resumen_sin_contradicciones_es_resultado_del_analisis(self):
        """La ausencia de contradicciones se declara como resultado del análisis."""
        resumen = MotorContradicciones.resumir([])

        assert resumen["n_contradicciones"] == 0
        assert "El análisis se ejecutó" in resumen["declaracion"]
        assert "no la ausencia de análisis" in resumen["declaracion"]

    def test_resumen_reporta_abiertas(self):
        """El resumen lista las contradicciones sin resolver."""
        a = evidencia_favorable("EV-1", valor="uno")
        b = evidencia_negativa("EV-2", valor="dos")
        contradicciones = detectar_contradicciones([a, b])

        resumen = MotorContradicciones.resumir(contradicciones)

        assert resumen["n_contradicciones"] == 1
        assert resumen["n_abiertas"] == 1
        assert len(resumen["abiertas"]) == 1

    def test_severidad_alta_con_pesos_altos(self):
        """Dos evidencias de peso alto en conflicto producen severidad alta."""
        a = evidencia_favorable("EV-1", valor="uno", peso=0.9)
        b = evidencia_negativa("EV-2", valor="dos", peso=0.9)

        (contradiccion,) = detectar_contradicciones([a, b])

        assert contradiccion.severidad == "ALTA"

    def test_sin_resolver_filtra_las_cerradas(self):
        """``sin_resolver`` devuelve sólo las abiertas."""
        a = evidencia_favorable("EV-1", valor="uno")
        b = evidencia_negativa("EV-2", valor="dos")
        (contradiccion,) = detectar_contradicciones([a, b])
        resuelta = MotorContradicciones.resolver(
            contradiccion,
            resolucion="Verificada la fuente.",
            resuelta_por="revisor-01",
            naturaleza="DECISION_HUMANA",
        )

        assert MotorContradicciones.sin_resolver([resuelta]) == ()
