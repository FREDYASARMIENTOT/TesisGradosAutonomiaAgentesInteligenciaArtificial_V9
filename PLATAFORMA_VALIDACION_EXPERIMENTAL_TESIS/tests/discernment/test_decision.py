"""Pruebas del motor de decisión y del gestor de rúbricas.

Requisitos verificados:

* separación de las naturalezas de conclusión;
* una inferencia del algoritmo **no** se presenta como hecho observado ni como
  decisión institucional;
* una decisión siempre lleva justificación;
* la revisión humana se registra como evento independiente que **no** sobrescribe
  el resultado del agente.
"""

from __future__ import annotations

import pytest

from engines.discernment.contraste import detectar_contradicciones
from engines.discernment.contratos import (
    CATEGORIAS_NATURALEZA_CONOCIDAS,
    ErrorDeDiscernimiento,
)
from engines.discernment.decision import (
    ESTADOS_DISCERNIMIENTO,
    GestorRubricas,
    MotorDecision,
    Rubrica,
    evento_revision_humana,
)
from engines.discernment.razonamiento import MotorRazonamiento
from tests.discernment.ayudas import (
    evidencia_ausente,
    evidencia_favorable,
    evidencia_negativa,
)


def rubrica_de_prueba(**sobrescribir) -> Rubrica:
    """Rúbrica genérica con umbrales ordinales sobre los niveles de suficiencia.

    ``CATEGORIA_MEDIA`` exige al menos nivel 2 (``SUFICIENCIA_MEDIA``);
    ``CATEGORIA_ALTA`` exige nivel 3 (``SUFICIENCIA_ALTA``).
    """
    base = dict(
        rubrica_id="RUB-GENERICA",
        nombre="Rúbrica genérica de prueba",
        categorias=("CATEGORIA_ALTA", "CATEGORIA_MEDIA"),
        umbrales={"CATEGORIA_MEDIA": 2, "CATEGORIA_ALTA": 3},
        descripcion="Rúbrica de prueba, sin elementos del caso académico.",
        version="1.0.0",
    )
    base.update(sobrescribir)
    return Rubrica(**base)


class TestEstadosDeDiscernimiento:
    """Estados posibles y su determinación."""

    def test_solo_ausencias_produce_evidencia_insuficiente(self):
        estado, motivos = MotorDecision.determinar_estado(
            evidencias=[evidencia_ausente("EV-A1")],
            argumentos_a_favor=(),
            argumentos_en_contra=(),
        )

        assert estado == "EVIDENCIA_INSUFICIENTE"
        assert motivos

    def test_unidad_no_evaluable_es_distinta_de_insuficiencia(self):
        """``NO_EVALUABLE`` no se confunde con falta de evidencia."""
        estado, _ = MotorDecision.determinar_estado(
            evidencias=[],
            argumentos_a_favor=(),
            argumentos_en_contra=(),
            es_evaluable=False,
        )

        assert estado == "NO_EVALUABLE"
        assert estado != "EVIDENCIA_INSUFICIENTE"

    def test_contradiccion_abierta_produce_estado_contradictorio(self):
        a = evidencia_favorable("EV-1", valor="uno")
        b = evidencia_negativa("EV-2", valor="dos")
        contradicciones = detectar_contradicciones([a, b])
        motor = MotorRazonamiento()
        a_favor, en_contra = motor.argumentos_desde_evidencias([a])

        estado, _ = MotorDecision.determinar_estado(
            evidencias=[a, b],
            argumentos_a_favor=a_favor,
            argumentos_en_contra=en_contra,
            contradicciones=contradicciones,
            nivel_suficiencia="SUFICIENCIA_MEDIA",
        )

        assert estado == "CONTRADICTORIO"

    def test_con_objeciones_produce_sostenido_con_objeciones(self):
        motor = MotorRazonamiento()
        a = evidencia_favorable("EV-1", peso=1.0)
        b = evidencia_negativa("EV-2", peso=0.1)
        a_favor, en_contra = motor.argumentos_desde_evidencias([a, b])

        estado, _ = MotorDecision.determinar_estado(
            evidencias=[a, b],
            argumentos_a_favor=a_favor,
            argumentos_en_contra=en_contra,
            nivel_suficiencia="SUFICIENCIA_ALTA",
        )

        assert estado == "SOSTENIDO_CON_OBJECIONES"

    def test_sin_objeciones_produce_sostenido(self):
        motor = MotorRazonamiento()
        a = evidencia_favorable("EV-1", peso=1.0)
        a_favor, en_contra = motor.argumentos_desde_evidencias([a])

        estado, _ = MotorDecision.determinar_estado(
            evidencias=[a],
            argumentos_a_favor=a_favor,
            argumentos_en_contra=en_contra,
            nivel_suficiencia="SUFICIENCIA_ALTA",
        )

        assert estado == "SOSTENIDO"

    def test_estado_desconocido_es_rechazado(self):
        from engines.discernment.decision import ResultadoDecision

        with pytest.raises(ErrorDeDiscernimiento, match="Estado de discernimiento"):
            ResultadoDecision(
                estado_discernimiento="APROBADO",
                decision=None,
                justificacion="j",
                naturaleza="INFERENCIA_ALGORITMO",
            )


class TestNaturalezasDeConclusion:
    """Las nueve naturalezas se separan."""

    def test_hay_nueve_naturalezas_declaradas(self):
        assert len(CATEGORIAS_NATURALEZA_CONOCIDAS) == 9
        assert "HECHO_OBSERVADO" in CATEGORIAS_NATURALEZA_CONOCIDAS
        assert "EVIDENCIA_DOCUMENTADA" in CATEGORIAS_NATURALEZA_CONOCIDAS
        assert "INFERENCIA_ALGORITMO" in CATEGORIAS_NATURALEZA_CONOCIDAS
        assert "PROBABILIDAD_ESTIMADA" in CATEGORIAS_NATURALEZA_CONOCIDAS
        assert "INCERTIDUMBRE" in CATEGORIAS_NATURALEZA_CONOCIDAS
        assert "CONTRADICCION" in CATEGORIAS_NATURALEZA_CONOCIDAS
        assert "INFORMACION_INSUFICIENTE" in CATEGORIAS_NATURALEZA_CONOCIDAS
        assert "DECISION_HUMANA" in CATEGORIAS_NATURALEZA_CONOCIDAS
        assert "DECISION_INSTITUCIONAL_VERIFICADA" in CATEGORIAS_NATURALEZA_CONOCIDAS

    def test_el_motor_etiqueta_su_resultado_como_inferencia(self):
        """Un resultado del motor es una inferencia, no un hecho observado."""
        motor_razon = MotorRazonamiento()
        r = motor_razon.razonar(
            unidad_id="U-1", evidencias=[evidencia_favorable("EV-F1")]
        )
        resultado = MotorDecision().decidir(
            unidad_id="U-1",
            evidencias=[evidencia_favorable("EV-F1")],
            argumentos_a_favor=r.argumentos_a_favor,
            argumentos_en_contra=r.argumentos_en_contra,
            nivel_suficiencia=r.nivel_suficiencia,
        )

        assert resultado.naturaleza == "INFERENCIA_ALGORITMO"
        assert resultado.naturaleza != "HECHO_OBSERVADO"
        assert resultado.naturaleza != "DECISION_INSTITUCIONAL_VERIFICADA"
        assert resultado.es_inferencia is True

    def test_insuficiencia_produce_naturaleza_de_informacion_insuficiente(self):
        resultado = MotorDecision().decidir(
            unidad_id="U-1",
            evidencias=[evidencia_ausente("EV-A1")],
            argumentos_a_favor=(),
            argumentos_en_contra=(),
            nivel_suficiencia="EVIDENCIA_INSUFICIENTE",
        )

        assert resultado.naturaleza == "INFORMACION_INSUFICIENTE"

    def test_alegacion_institucional_sin_verificacion_no_se_etiqueta_como_tal(self):
        """Una aprobación sin verificación comprobable permanece como inferencia."""
        motor_razon = MotorRazonamiento()
        r = motor_razon.razonar(
            unidad_id="U-1", evidencias=[evidencia_favorable("EV-F1")]
        )

        resultado = MotorDecision().decidir(
            unidad_id="U-1",
            evidencias=[evidencia_favorable("EV-F1")],
            argumentos_a_favor=r.argumentos_a_favor,
            argumentos_en_contra=r.argumentos_en_contra,
            nivel_suficiencia=r.nivel_suficiencia,
            verificacion_institucional={"verificada": False, "referencia": "ACTA-1"},
        )

        assert resultado.naturaleza == "INFERENCIA_ALGORITMO"
        assert any("sin verificación" in m for m in resultado.motivos)

    def test_verificacion_institucional_comprobada_si_se_etiqueta(self):
        """Con verificación comprobable y referencia, sí se etiqueta."""
        motor_razon = MotorRazonamiento()
        r = motor_razon.razonar(
            unidad_id="U-1", evidencias=[evidencia_favorable("EV-F1")]
        )

        resultado = MotorDecision().decidir(
            unidad_id="U-1",
            evidencias=[evidencia_favorable("EV-F1")],
            argumentos_a_favor=r.argumentos_a_favor,
            argumentos_en_contra=r.argumentos_en_contra,
            nivel_suficiencia=r.nivel_suficiencia,
            categoria_declarada="CATEGORIA_ALTA",
            verificacion_institucional={
                "verificada": True,
                "referencia": "ACTA-INSTITUCIONAL-2026-01",
            },
        )

        assert resultado.naturaleza == "DECISION_INSTITUCIONAL_VERIFICADA"

    def test_naturaleza_desconocida_es_rechazada(self):
        from engines.discernment.decision import ResultadoDecision

        with pytest.raises(ErrorDeDiscernimiento, match="Naturaleza de conclusión"):
            ResultadoDecision(
                estado_discernimiento="SOSTENIDO",
                decision="X",
                justificacion="j",
                naturaleza="SOSPECHA",
            )


class TestDecisionConJustificacion:
    """Toda decisión lleva justificación."""

    def test_sin_categoria_no_se_emite_decision(self):
        """Sin categoría declarada ni rúbrica no se inventa una decisión."""
        motor_razon = MotorRazonamiento()
        r = motor_razon.razonar(
            unidad_id="U-1", evidencias=[evidencia_favorable("EV-F1")]
        )

        resultado = MotorDecision().decidir(
            unidad_id="U-1",
            evidencias=[evidencia_favorable("EV-F1")],
            argumentos_a_favor=r.argumentos_a_favor,
            argumentos_en_contra=r.argumentos_en_contra,
            nivel_suficiencia=r.nivel_suficiencia,
        )

        assert resultado.decision is None
        assert resultado.puede_decidir is False
        assert any("categoría" in m for m in resultado.motivos)

    def test_insuficiencia_no_emite_decision(self):
        """Una unidad insuficiente no produce decisión sustentada."""
        resultado = MotorDecision().decidir(
            unidad_id="U-1",
            evidencias=[evidencia_ausente("EV-A1")],
            argumentos_a_favor=(),
            argumentos_en_contra=(),
            nivel_suficiencia="EVIDENCIA_INSUFICIENTE",
            categoria_declarada="CATEGORIA_ALTA",
        )

        assert resultado.decision is None
        assert resultado.puede_decidir is False
        assert "No se emite decisión" in resultado.justificacion

    def test_decision_emitida_lleva_justificacion_completa(self):
        """La justificación declara estado, naturaleza, rúbrica y objeciones."""
        motor_razon = MotorRazonamiento()
        a = evidencia_favorable("EV-F1", peso=1.0)
        a_favor, en_contra = motor_razon.argumentos_desde_evidencias([a])
        gestor = GestorRubricas()
        gestor.registrar(rubrica_de_prueba())

        resultado = MotorDecision(gestor).decidir(
            unidad_id="U-42",
            evidencias=[a],
            argumentos_a_favor=a_favor,
            argumentos_en_contra=en_contra,
            nivel_suficiencia="SUFICIENCIA_ALTA",
            rubrica_id="RUB-GENERICA",
        )

        assert resultado.decision == "CATEGORIA_ALTA"
        assert resultado.puede_decidir is True
        assert "U-42" in resultado.justificacion
        assert "SOSTENIDO" in resultado.justificacion
        assert "INFERENCIA_ALGORITMO" in resultado.justificacion
        assert "RUB-GENERICA" in resultado.justificacion

    def test_rubrica_modificada_conserva_version_y_hash(self):
        """La decisión registra la versión y el hash de la rúbrica aplicada."""
        gestor = GestorRubricas()
        registrada = gestor.registrar(rubrica_de_prueba())
        motor_razon = MotorRazonamiento()
        a = evidencia_favorable("EV-F1")
        a_favor, en_contra = motor_razon.argumentos_desde_evidencias([a])

        resultado = MotorDecision(gestor).decidir(
            unidad_id="U-1",
            evidencias=[a],
            argumentos_a_favor=a_favor,
            argumentos_en_contra=en_contra,
            nivel_suficiencia="SUFICIENCIA_ALTA",
            rubrica_id="RUB-GENERICA",
        )

        assert resultado.rubrica_version == "1.0.0"
        assert resultado.rubrica_hash == registrada.hash_contenido


class TestGestorRubricas:
    """Rúbricas versionadas, sin sobrescritura silenciosa."""

    def test_no_se_aplica_ninguna_rubrica_por_omision(self):
        """Pedir una rúbrica inexistente falla; no hay rúbrica por defecto."""
        with pytest.raises(ErrorDeDiscernimiento, match="No hay rúbrica registrada"):
            GestorRubricas().obtener("RUB-INEXISTENTE")

    def test_versionar_no_sobrescribe_la_anterior(self):
        """Una versión nueva convive con la anterior."""
        gestor = GestorRubricas()
        gestor.registrar(rubrica_de_prueba(version="1.0.0"))
        gestor.registrar(
            rubrica_de_prueba(version="2.0.0", nombre="Rúbrica revisada")
        )

        assert gestor.versiones("RUB-GENERICA") == ("1.0.0", "2.0.0")
        assert gestor.obtener("RUB-GENERICA", "1.0.0").nombre == (
            "Rúbrica genérica de prueba"
        )

    def test_mismo_identificador_y_version_con_otro_contenido_es_rechazado(self):
        """Modificar en silencio una rúbrica usada se rechaza."""
        gestor = GestorRubricas()
        gestor.registrar(rubrica_de_prueba())

        with pytest.raises(ErrorDeDiscernimiento, match="no se modifica"):
            gestor.registrar(rubrica_de_prueba(nombre="Otro nombre"))

    def test_rubrica_sin_categorias_es_rechazada(self):
        with pytest.raises(ErrorDeDiscernimiento, match="categorías"):
            rubrica_de_prueba(categorias=())

    def test_rubrica_con_categorias_repetidas_es_rechazada(self):
        with pytest.raises(ErrorDeDiscernimiento, match="repite categorías"):
            rubrica_de_prueba(categorias=("A", "A"))

    def test_umbral_fuera_de_rango_es_rechazado(self):
        with pytest.raises(ErrorDeDiscernimiento, match="entre 0 y 3"):
            rubrica_de_prueba(umbrales={"CATEGORIA_ALTA": 9})

    def test_umbral_para_categoria_inexistente_es_rechazado(self):
        """Un umbral sin categoría no se aplicaría nunca: se rechaza."""
        with pytest.raises(ErrorDeDiscernimiento, match="no está entre sus categorías"):
            rubrica_de_prueba(umbrales={"CATEGORIA_FANTASMA": 1})

    def test_umbral_no_ordinal_es_rechazado(self):
        """El nivel de suficiencia es ordinal, no una probabilidad."""
        with pytest.raises(ErrorDeDiscernimiento, match="nivel ordinal"):
            rubrica_de_prueba(umbrales={"CATEGORIA_ALTA": 0.75})


class TestRevisionHumana:
    """La revisión humana nunca sobrescribe el resultado del agente."""

    def test_el_evento_no_sobrescribe_el_resultado_del_agente(self):
        """El evento declara explícitamente que no sobrescribe."""
        from engines.discernment.decision import MotorDecision as MD

        motor_razon = MotorRazonamiento()
        a = evidencia_favorable("EV-F1")
        a_favor, en_contra = motor_razon.argumentos_desde_evidencias([a])
        resultado = MD().decidir(
            unidad_id="U-1",
            evidencias=[a],
            argumentos_a_favor=a_favor,
            argumentos_en_contra=en_contra,
            nivel_suficiencia="SUFICIENCIA_ALTA",
            categoria_declarada="CATEGORIA_ALTA",
        )
        salida = MD().construir_salida(
            salida_id="S-1",
            unidad_id="U-1",
            contenido_id="C-1",
            fuente_id="F-1",
            resultado=resultado,
            evidencias=[a],
        )

        evento = evento_revision_humana(
            salida_del_agente=salida,
            revisor_id="revisor-01",
            decision_humana="CATEGORIA_MEDIA",
            justificacion="Se atenúa por contexto no recogido por la fuente.",
            discrepa=True,
        )

        assert evento["sobrescribe_resultado_agente"] is False
        assert evento["resultado_agente"]["decision"] == "CATEGORIA_ALTA"
        assert evento["decision_humana"] == "CATEGORIA_MEDIA"
        assert evento["discrepa_del_agente"] is True
        assert evento["naturaleza"] == "DECISION_HUMANA"
        # Ambos resultados se conservan por separado.
        assert evento["resultado_agente"]["decision"] != evento["decision_humana"]

    def test_revision_sin_revisor_es_rechazada(self):
        from engines.discernment.decision import MotorDecision as MD

        motor_razon = MotorRazonamiento()
        a = evidencia_favorable("EV-F1")
        a_favor, _ = motor_razon.argumentos_desde_evidencias([a])
        resultado = MD().decidir(
            unidad_id="U-1",
            evidencias=[a],
            argumentos_a_favor=a_favor,
            argumentos_en_contra=(),
            nivel_suficiencia="SUFICIENCIA_ALTA",
            categoria_declarada="X",
        )
        salida = MD().construir_salida(
            salida_id="S-1",
            unidad_id="U-1",
            contenido_id=None,
            fuente_id=None,
            resultado=resultado,
        )

        with pytest.raises(ErrorDeDiscernimiento, match="revisor"):
            evento_revision_humana(
                salida_del_agente=salida,
                revisor_id="",
                decision_humana="X",
                justificacion="j",
                discrepa=False,
            )


class TestSalidaDeDiscernimiento:
    """Salida completa con trazabilidad declarada."""

    def test_la_salida_conserva_argumentos_en_contra(self):
        """La salida transporta las objeciones."""
        motor_razon = MotorRazonamiento()
        evidencias = [
            evidencia_favorable("EV-F1", peso=1.0),
            evidencia_negativa("EV-N1", peso=0.1),
        ]
        r = motor_razon.razonar(unidad_id="U-1", evidencias=evidencias)
        resultado = MotorDecision().decidir(
            unidad_id="U-1",
            evidencias=evidencias,
            argumentos_a_favor=r.argumentos_a_favor,
            argumentos_en_contra=r.argumentos_en_contra,
            nivel_suficiencia=r.nivel_suficiencia,
            categoria_declarada="CATEGORIA_ALTA",
        )

        salida = MotorDecision().construir_salida(
            salida_id="S-1",
            unidad_id="U-1",
            contenido_id="C-1",
            fuente_id="F-1",
            resultado=resultado,
            evidencias=evidencias,
            argumentos_a_favor=r.argumentos_a_favor,
            argumentos_en_contra=r.argumentos_en_contra,
            interpretacion=r.interpretacion,
        )

        assert salida.tiene_argumentos_en_contra is True
        assert len(salida.argumentos_en_contra) >= 1

    def test_la_salida_declara_lo_que_no_esta_disponible(self):
        """Los elementos de procedencia ausentes se declaran con su motivo."""
        resultado = MotorDecision().decidir(
            unidad_id="U-1",
            evidencias=[evidencia_favorable("EV-F1")],
            argumentos_a_favor=(),
            argumentos_en_contra=(),
            nivel_suficiencia="EVIDENCIA_INSUFICIENTE",
        )
        salida = MotorDecision().construir_salida(
            salida_id="S-1",
            unidad_id="U-1",
            contenido_id=None,
            fuente_id=None,
            resultado=resultado,
            procedencia={"perfil_id": "PERFIL_X", "perfil_version": "1.0.0"},
        )

        ausentes = salida.procedencia_no_disponible()

        assert "regla_id" in ausentes
        assert "skill_id" in ausentes
        assert "modelo_id" in ausentes
        assert "probabilidad" in ausentes
        assert all(motivo for motivo in ausentes.values())

    def test_decision_sin_justificacion_es_rechazada(self):
        from engines.discernment.contratos import SalidaDiscernimiento

        with pytest.raises(ErrorDeDiscernimiento, match="justificación"):
            SalidaDiscernimiento(
                salida_id="S-1",
                unidad_id="U-1",
                contenido_id=None,
                fuente_id=None,
                naturaleza="INFERENCIA_ALGORITMO",
                estado_discernimiento="SOSTENIDO",
                decision="CATEGORIA_ALTA",
            )

    def test_probabilidad_fuera_de_rango_es_rechazada(self):
        from engines.discernment.contratos import SalidaDiscernimiento

        with pytest.raises(ErrorDeDiscernimiento, match="probabilidad"):
            SalidaDiscernimiento(
                salida_id="S-1",
                unidad_id="U-1",
                contenido_id=None,
                fuente_id=None,
                naturaleza="PROBABILIDAD_ESTIMADA",
                estado_discernimiento="SOSTENIDO",
                probabilidad=1.4,
            )
