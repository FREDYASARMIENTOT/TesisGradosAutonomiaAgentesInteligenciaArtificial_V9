"""Pruebas del motor de evidencias: ausencia frente a evidencia negativa.

Es el requisito central del encargo. Una ausencia de información **no** demuestra
falsedad ni incumplimiento, y debe clasificarse de forma **distinta** de una
evidencia negativa.
"""

from __future__ import annotations

import pytest

from engines.discernment.contratos import Evidencia, ErrorDeDiscernimiento
from engines.discernment.evidencias import (
    Enunciado,
    MotorEvidencias,
    clasificar_campo,
    comparar_valores,
    extraer_evidencias,
    resumir_evidencias,
)
from tests.discernment.ayudas import contenido, enunciado, evidencia_ausente, evidencia_negativa, unidad


class TestDistincionAusenteNegativa:
    """La distinción crítica: ausencia de información frente a contradicción."""

    def test_campo_no_informado_se_clasifica_como_ausente(self):
        """Un campo que la fuente no informa es una AUSENCIA, no una negativa."""
        c = contenido(campos={"otro_campo": "x"})
        en = enunciado(campo="campo_requerido", valor_esperado="esperado")

        categoria, valor, motivo = clasificar_campo(c, en)

        assert categoria == "AUSENTE"
        assert valor is None
        assert motivo is not None and "no informa" in motivo

    def test_campo_con_valor_contrario_se_clasifica_como_negativa(self):
        """Un valor informado que contradice el enunciado es una NEGATIVA."""
        c = contenido(campos={"campo_requerido": "contrario"})
        en = enunciado(campo="campo_requerido", valor_esperado="esperado")

        categoria, valor, _ = clasificar_campo(c, en)

        assert categoria == "NEGATIVA"
        assert valor == "contrario"

    def test_ambas_clasificaciones_son_distintas(self):
        """Las dos situaciones producen clasificaciones DISTINTAS.

        Es la aserción nuclear del encargo: si ambas produjeran la misma
        categoría, la falta de información se estaría leyendo como
        incumplimiento.
        """
        en = enunciado(campo="campo_requerido", valor_esperado="esperado")
        ausente, _, _ = clasificar_campo(contenido(campos={}), en)
        negativa, _, _ = clasificar_campo(
            contenido(campos={"campo_requerido": "contrario"}), en
        )

        assert ausente != negativa
        assert (ausente, negativa) == ("AUSENTE", "NEGATIVA")

    def test_campo_con_valor_nulo_es_ausencia_no_negativa(self):
        """Un valor nulo explícito es información ausente, no contradicción."""
        c = contenido(campos={"campo_requerido": None})
        en = enunciado(campo="campo_requerido", valor_esperado="esperado")

        categoria, valor, motivo = clasificar_campo(c, en)

        assert categoria == "AUSENTE"
        assert valor is None
        assert motivo is not None and "nulo" in motivo

    def test_campo_que_coincide_es_favorable(self):
        """Un valor que satisface el enunciado es FAVORABLE."""
        c = contenido(campos={"campo_requerido": "esperado"})
        en = enunciado(campo="campo_requerido", valor_esperado="esperado")

        categoria, valor, motivo = clasificar_campo(c, en)

        assert categoria == "FAVORABLE"
        assert valor == "esperado"
        assert motivo is None


class TestAusenciaNoImplicaIncumplimiento:
    """La falta de información nunca se convierte en incumplimiento."""

    def test_resumen_con_solo_ausencias_no_concluye_incumplimiento(self):
        """Con sólo ausencias, ``concluye_incumplimiento`` es None, no True.

        Devuelve ``None`` y no ``False`` a propósito: ``False`` afirmaría que se
        comprobó el cumplimiento, y no se comprobó nada.
        """
        evidencias = [
            evidencia_ausente("EV-A1"),
            evidencia_ausente("EV-A2"),
            evidencia_ausente("EV-A3"),
        ]

        resumen = resumir_evidencias(evidencias)

        assert resumen["concluye_incumplimiento"] is None
        assert resumen["n_ausencias"] == 3
        assert resumen["n_negativas"] == 0

    def test_muchas_ausencias_no_producen_incumplimiento(self):
        """Acumular ausencias no las convierte en prueba de incumplimiento."""
        evidencias = [evidencia_ausente(f"EV-A{i}") for i in range(50)]

        resumen = resumir_evidencias(evidencias)

        assert resumen["concluye_incumplimiento"] is None
        assert resumen["n_ausencias"] == 50

    def test_solo_una_negativa_concluye_incumplimiento(self):
        """Una única evidencia negativa sí sostiene el incumplimiento."""
        evidencias = [
            evidencia_ausente("EV-A1"),
            evidencia_negativa("EV-N1"),
        ]

        resumen = resumir_evidencias(evidencias)

        assert resumen["concluye_incumplimiento"] is True
        assert resumen["n_negativas"] == 1
        assert resumen["n_ausencias"] == 1

    def test_ausencia_mas_favorable_no_concluye_incumplimiento(self):
        """Ausencia y evidencia favorable: no hay incumplimiento (es False)."""
        from tests.discernment.ayudas import evidencia_favorable

        resumen = resumir_evidencias(
            [evidencia_ausente("EV-A1"), evidencia_favorable("EV-F1")]
        )

        assert resumen["concluye_incumplimiento"] is False

    def test_sin_evidencias_no_concluye_incumplimiento(self):
        """Sin evidencias, el resumen no afirma incumplimiento."""
        resumen = resumir_evidencias([])

        assert resumen["concluye_incumplimiento"] is None
        assert resumen["n_evidencias"] == 0


class TestContratosDeEvidencia:
    """El contrato impide construir una clasificación mal puesta."""

    def test_ausencia_sin_motivo_es_rechazada(self):
        """Una AUSENTE sin ``motivo_ausencia`` no puede construirse."""
        with pytest.raises(ErrorDeDiscernimiento, match="motivo_ausencia"):
            Evidencia(
                evidencia_id="EV-X",
                unidad_id="U-1",
                enunciado="enunciado",
                categoria="AUSENTE",
            )

    def test_negativa_sin_valor_es_rechazada(self):
        """Una NEGATIVA sin valor es una ausencia mal etiquetada."""
        with pytest.raises(ErrorDeDiscernimiento, match="NEGATIVA sin valor"):
            Evidencia(
                evidencia_id="EV-X",
                unidad_id="U-1",
                enunciado="enunciado",
                categoria="NEGATIVA",
                valor=None,
            )

    def test_categoria_desconocida_es_rechazada(self):
        """Una categoría fuera del catálogo se rechaza."""
        with pytest.raises(ErrorDeDiscernimiento, match="Categoría de evidencia"):
            Evidencia(
                evidencia_id="EV-X",
                unidad_id="U-1",
                enunciado="enunciado",
                categoria="QUIZA",
                valor=1,
            )

    def test_ausencia_no_sostiene_conclusion(self):
        """Una ausencia declara que el dato no existe: no sostiene conclusión."""
        assert evidencia_ausente().sostiene_conclusion is False
        assert evidencia_ausente().es_ausencia is True
        assert evidencia_ausente().es_negativa is False

    def test_negativa_sostiene_conclusion(self):
        """Una negativa es una afirmación de la fuente: sí sostiene conclusión."""
        assert evidencia_negativa().sostiene_conclusion is True
        assert evidencia_negativa().es_negativa is True
        assert evidencia_negativa().es_ausencia is False


class TestExtraccion:
    """Extracción con procedencia."""

    def test_extrae_una_evidencia_por_contenido_y_enunciado(self):
        """Cada par (contenido, enunciado) produce una evidencia."""
        u = unidad(
            contenidos=[
                contenido("C-1", fuente_id="F-1", campos={"campo_a": "esperado"}),
                contenido("C-2", fuente_id="F-2", campos={"campo_a": "contrario"}),
            ]
        )
        evidencias = extraer_evidencias(u, [enunciado(campo="campo_a")])

        assert len(evidencias) == 2
        assert {e.categoria for e in evidencias} == {"FAVORABLE", "NEGATIVA"}

    def test_evidencia_conserva_su_procedencia(self):
        """Cada evidencia declara fuente, contenido y localizador."""
        u = unidad(
            contenidos=[contenido("C-9", fuente_id="F-9", campos={"campo_a": "esperado"})]
        )
        (e,) = extraer_evidencias(u, [enunciado(campo="campo_a")])

        assert e.fuente_id == "F-9"
        assert e.contenido_id == "C-9"
        assert e.localizador == "hoja1!A1"
        assert e.procedencia_completa is True

    def test_unidad_sin_contenidos_produce_ausencias_declaradas(self):
        """Sin contenido no se producen cero evidencias: se declaran ausencias."""
        u = unidad(contenidos=[])
        evidencias = extraer_evidencias(u, [enunciado(campo="campo_a")])

        assert len(evidencias) == 1
        assert evidencias[0].categoria == "AUSENTE"
        assert evidencias[0].motivo_ausencia is not None

    def test_motor_sin_enunciados_es_rechazado(self):
        """Un motor sin enunciados no puede extraer: una lista vacía engañaría."""
        motor = MotorEvidencias([])
        with pytest.raises(ErrorDeDiscernimiento, match="enunciados"):
            motor.extraer(unidad())

    def test_separacion_de_ausencias_y_negativas(self):
        """La consulta separa ambos grupos por referencia."""
        evidencias = [
            evidencia_favorable_ref(),
            evidencia_negativa("EV-N1"),
            evidencia_ausente("EV-A1"),
        ]

        grupos = MotorEvidencias.separar_ausencias_y_negativas(evidencias)

        assert grupos["ausentes"] == ("EV-A1",)
        assert grupos["negativas"] == ("EV-N1",)
        assert grupos["favorables"] == ("EV-F1",)

    def test_ausencias_declaradas_incluye_motivos(self):
        """Las ausencias se reportan con su motivo, sin rellenar valores."""
        resultado = MotorEvidencias.ausencias_declaradas([evidencia_ausente("EV-A1")])

        assert resultado["n_ausencias"] == 1
        assert "EV-A1" in resultado["motivos"]
        assert resultado["motivos"]["EV-A1"]


def evidencia_favorable_ref():
    from tests.discernment.ayudas import evidencia_favorable

    return evidencia_favorable("EV-F1")


class TestComparacionDeValores:
    """La comparación distingue «no coincide» de «no se pudo comparar»."""

    def test_valores_no_comparables_devuelven_none(self):
        """Tipos no comparables producen None, no False."""
        assert comparar_valores("texto", "mayor", 5) is None

    def test_igualdad_funciona(self):
        assert comparar_valores(5, "igual", 5) is True
        assert comparar_valores(5, "igual", 6) is False

    def test_pertenencia_funciona(self):
        assert comparar_valores("a", "en", ["a", "b"]) is True
        assert comparar_valores("z", "no_en", ["a", "b"]) is True

    def test_operador_desconocido_es_rechazado(self):
        with pytest.raises(ErrorDeDiscernimiento, match="Operador desconocido"):
            comparar_valores(1, "aproximadamente", 1)


class TestEnunciado:
    """Validación del enunciado declarativo."""

    def test_enunciado_sin_campo_es_rechazado(self):
        with pytest.raises(ErrorDeDiscernimiento, match="no declara el campo"):
            Enunciado(enunciado_id="E-1", descripcion="d", campo="")

    def test_operador_invalido_es_rechazado(self):
        with pytest.raises(ErrorDeDiscernimiento, match="Operador desconocido"):
            Enunciado(
                enunciado_id="E-1", descripcion="d", campo="c", operador="eval"
            )

    def test_peso_fuera_de_rango_es_rechazado(self):
        with pytest.raises(ErrorDeDiscernimiento, match="peso"):
            Enunciado(
                enunciado_id="E-1", descripcion="d", campo="c", peso=1.5
            )
