"""Pruebas del motor de razonamiento.

Requisito explícito: los argumentos en contra se conservan en la salida, incluso
cuando no favorecen la decisión.
"""

from __future__ import annotations

import pytest

from engines.discernment.contraste import detectar_contradicciones
from engines.discernment.contratos import Argumento, ErrorDeDiscernimiento
from engines.discernment.razonamiento import (
    ESCALA_SUFICIENCIA,
    MotorRazonamiento,
    evaluar_suficiencia,
)
from tests.discernment.ayudas import (
    evidencia_ausente,
    evidencia_favorable,
    evidencia_negativa,
)


class TestArgumentosEnContra:
    """El argumento en contra se conserva en la salida."""

    def test_evidencia_negativa_produce_argumento_en_contra(self):
        """Una evidencia negativa produce una objeción conservada."""
        motor = MotorRazonamiento()
        a_favor, en_contra = motor.argumentos_desde_evidencias(
            [evidencia_negativa("EV-N1")]
        )

        assert a_favor == ()
        assert len(en_contra) == 1
        assert en_contra[0].signo == "EN_CONTRA"
        assert "EV-N1" in en_contra[0].evidencia_ids

    def test_el_argumento_en_contra_sobrevive_en_la_salida(self):
        """Aun con respaldo suficiente, la objeción permanece en el resultado."""
        motor = MotorRazonamiento()
        evidencias = [
            evidencia_favorable("EV-F1", valor="esperado", peso=1.0),
            evidencia_negativa("EV-N1", valor="contrario", peso=0.2),
        ]

        resultado = motor.razonar(unidad_id="U-1", evidencias=evidencias)

        assert resultado.conserva_objeciones is True
        assert resultado.n_en_contra >= 1
        assert resultado.nivel_suficiencia != "EVIDENCIA_INSUFICIENTE"
        # Y la salida serializada también los lleva.
        diccionario = resultado.como_diccionario()
        assert len(diccionario["argumentos_en_contra"]) >= 1
        assert diccionario["n_argumentos_en_contra"] >= 1

    def test_la_ausencia_produce_objecion_sin_afirmar_incumplimiento(self):
        """La ausencia objeta la conclusión, no afirma incumplimiento."""
        motor = MotorRazonamiento()
        _, en_contra = motor.argumentos_desde_evidencias([evidencia_ausente("EV-A1")])

        assert len(en_contra) == 1
        motivo = en_contra[0].motivo or ""
        assert "AUSENCIA" in motivo
        assert "NO constituye prueba de incumplimiento" in motivo

    def test_contradiccion_abierta_produce_argumento_en_contra(self):
        """Cada contradicción abierta objeta el enunciado."""
        a = evidencia_favorable("EV-1", valor="uno")
        b = evidencia_negativa("EV-2", valor="dos")
        contradicciones = detectar_contradicciones([a, b])

        motor = MotorRazonamiento()
        en_contra = motor.argumentos_desde_contradicciones(contradicciones)

        assert len(en_contra) == 1
        assert set(en_contra[0].evidencia_ids) == {"EV-1", "EV-2"}

    def test_contradiccion_resuelta_no_produce_objecion(self):
        """Una contradicción cerrada por decisión humana deja de objetar."""
        from engines.discernment.contraste import MotorContradicciones

        a = evidencia_favorable("EV-1", valor="uno")
        b = evidencia_negativa("EV-2", valor="dos")
        (abierta,) = detectar_contradicciones([a, b])
        resuelta = MotorContradicciones.resolver(
            abierta,
            resolucion="Verificada la fuente.",
            resuelta_por="revisor-01",
            naturaleza="DECISION_HUMANA",
        )

        motor = MotorRazonamiento()

        assert motor.argumentos_desde_contradicciones([resuelta]) == ()

    def test_los_adicionales_se_suman_y_no_sustituyen(self):
        """Un argumento propio del llamador no borra los derivados."""
        motor = MotorRazonamiento()
        adicional = Argumento(
            argumento_id="AR-PROPIO",
            enunciado="e",
            signo="EN_CONTRA",
            texto="objeción aportada por el llamador",
        )

        resultado = motor.razonar(
            unidad_id="U-1",
            evidencias=[evidencia_negativa("EV-N1")],
            argumentos_adicionales_en_contra=[adicional],
        )

        ids = {a.argumento_id for a in resultado.argumentos_en_contra}
        assert "AR-PROPIO" in ids
        assert len(ids) >= 2


class TestSuficiencia:
    """Nivel de suficiencia y su declaración."""

    def test_solo_ausencias_produce_evidencia_insuficiente(self):
        """Sin evidencia que sostenga, el nivel es EVIDENCIA_INSUFICIENTE."""
        nivel, motivos = evaluar_suficiencia(
            [evidencia_ausente("EV-A1"), evidencia_ausente("EV-A2")], [], []
        )

        assert nivel == "EVIDENCIA_INSUFICIENTE"
        assert motivos

    def test_evidencia_favorable_sin_argumentos_es_insuficiente(self):
        """Evidencia sin razonamiento que la conecte no basta."""
        nivel, _ = evaluar_suficiencia([evidencia_favorable("EV-F1")], [], [])

        assert nivel == "EVIDENCIA_INSUFICIENTE"

    def test_argumento_fuerte_produce_suficiencia_alta(self):
        """Un argumento a favor con peso pleno alcanza el nivel alto."""
        motor = MotorRazonamiento()
        a_favor, _ = motor.argumentos_desde_evidencias(
            [evidencia_favorable("EV-F1", peso=1.0)]
        )

        nivel, _ = evaluar_suficiencia(
            [evidencia_favorable("EV-F1", peso=1.0)], a_favor, []
        )

        assert nivel == "SUFICIENCIA_ALTA"

    def test_contradiccion_abierta_degrada_la_suficiencia(self):
        """Una contradicción abierta penaliza la razón a favor.

        Se comparan dos evaluaciones con **la misma evidencia y los mismos
        argumentos**: la única diferencia es la contradicción. Así la caída del
        nivel sólo puede atribuirse a ella.
        """
        a = evidencia_favorable("EV-1", valor="uno")
        b = evidencia_negativa("EV-2", valor="dos")
        contradicciones = detectar_contradicciones([a, b])

        motor = MotorRazonamiento()
        a_favor, en_contra = motor.argumentos_desde_evidencias([a])

        con_contradiccion, _ = evaluar_suficiencia(
            [a], a_favor, en_contra, contradicciones=contradicciones
        )
        sin_contradiccion, _ = evaluar_suficiencia([a], a_favor, en_contra)

        assert ESCALA_SUFICIENCIA[con_contradiccion] < ESCALA_SUFICIENCIA[
            sin_contradiccion
        ]
        assert sin_contradiccion == "SUFICIENCIA_ALTA"
        assert con_contradiccion == "SUFICIENCIA_MEDIA"

    def test_umbrales_no_monotonos_son_rechazados(self):
        """Una escala no monótona se rechaza."""
        with pytest.raises(ErrorDeDiscernimiento, match="monótonos"):
            evaluar_suficiencia(
                [], [], [], umbral_alta=0.2, umbral_media=0.5, umbral_baja=0.25
            )


class TestInterpretacion:
    """La interpretación declara lo que sostiene y lo que objeta."""

    def test_interpretacion_menciona_las_objeciones_conservadas(self):
        """La interpretación declara cuántas objeciones se conservan."""
        motor = MotorRazonamiento()

        resultado = motor.razonar(
            unidad_id="U-7",
            evidencias=[
                evidencia_favorable("EV-F1", peso=1.0),
                evidencia_negativa("EV-N1", peso=0.1),
            ],
        )

        assert "en contra" in resultado.interpretacion
        assert resultado.concluye is True

    def test_insuficiencia_declarada_en_la_interpretacion(self):
        """La insuficiencia se declara explícitamente."""
        motor = MotorRazonamiento()

        resultado = motor.razonar(
            unidad_id="U-8", evidencias=[evidencia_ausente("EV-A1")]
        )

        assert resultado.nivel_suficiencia == "EVIDENCIA_INSUFICIENTE"
        assert resultado.naturaleza_informacion_insuficiente is True
        assert resultado.concluye is False
        assert "información insuficiente" in resultado.interpretacion

    def test_sin_argumentos_a_favor_no_concluye(self):
        """Sin argumentos a favor la unidad no concluye nada."""
        motor = MotorRazonamiento()

        resultado = motor.razonar(
            unidad_id="U-9", evidencias=[evidencia_negativa("EV-N1")]
        )

        assert resultado.concluye is False

    def test_nivel_desconocido_es_rechazado(self):
        """Un nivel fuera de la escala se rechaza."""
        from engines.discernment.razonamiento import ResultadoRazonamiento

        with pytest.raises(ErrorDeDiscernimiento, match="Nivel de suficiencia"):
            ResultadoRazonamiento(
                interpretacion="i",
                argumentos_a_favor=(),
                argumentos_en_contra=(),
                nivel_suficiencia="MAS_O_MENOS",
                concluye=False,
            )


class TestContratoArgumento:
    """Validación del argumento."""

    def test_signo_invalido_es_rechazado(self):
        with pytest.raises(ErrorDeDiscernimiento, match="Signo de argumento"):
            Argumento(
                argumento_id="AR-1", enunciado="e", signo="NEUTRO", texto="t"
            )

    def test_argumento_sin_texto_es_rechazado(self):
        with pytest.raises(ErrorDeDiscernimiento, match="sin texto"):
            Argumento(
                argumento_id="AR-1", enunciado="e", signo="EN_CONTRA", texto=""
            )

    def test_peso_fuera_de_rango_es_rechazado(self):
        with pytest.raises(ErrorDeDiscernimiento, match="peso"):
            Argumento(
                argumento_id="AR-1",
                enunciado="e",
                signo="A_FAVOR",
                texto="t",
                peso=2.0,
            )
