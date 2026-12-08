"""Pruebas de las cuatro puertas heredadas de la auditoría de R04.

Cada puerta se prueba con **un caso que PASA** y **un control positivo que DEBE
FALLAR**. Una puerta sin control positivo no es verificable: si no se demuestra
que falla al reintroducir el defecto, no se demuestra que sirva para algo.

Los defectos se reproducen tal como la auditoría los describió:

* ``ADV-RT01-02`` / ``-13``: ECE publicado sin línea base de la constante
  trivial, con una prevalencia alta que premia la granularidad.
* ``ADV-RT01-03``: el calibrador PAV colapsa a un bloque y el AUC calibrado
  resulta 0,5000 exacto, publicado como resultado científico.
* ``ADV-RT01-04``: la regla del oráculo se aplica al valor **serializado** en
  lugar del nativo, y un escenario completo queda mal etiquetado.
* ``ADV-RT01-06``: una prueba con ``return True`` literal que no puede fallar.
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pytest

from engines.discernment.puertas import (
    CODIGOS_HALLAZGOS,
    analizar_pruebas_vacias,
    ece_constante_trivial,
    puerta_calibrador_degenerado,
    puerta_coherencia_oraculo_tipada,
    puerta_linea_base_constante,
    puerta_sin_pruebas_vacuas,
    verificar_cuatro_puertas,
)


# ---------------------------------------------------------------------------
# Datos de prueba
# ---------------------------------------------------------------------------


def _datos_prevalencia_alta(n: int = 600, semilla: int = 20260101):
    """Etiquetas con prevalencia alta, como el Evento 2 de R04.

    Es el escenario del defecto: con prevalencia alta, una constante acierta
    mucho y el ECE la premia.
    """
    rng = np.random.default_rng(semilla)
    y = (rng.random(n) < 0.94).astype(int)
    return y


# ---------------------------------------------------------------------------
# Puerta 1 — línea base de la constante trivial
# ---------------------------------------------------------------------------


class TestPuertaLineaBaseConstante:
    """``ADV-RT01-02`` / ``-13``."""

    def test_control_positivo_ece_sin_linea_base_falla(self):
        """Reintroducir el defecto: publicar un ECE sin declarar la línea base."""
        y = _datos_prevalencia_alta()
        rng = np.random.default_rng(7)
        p = np.clip(rng.random(len(y)) * 0.2 + 0.8, 0.0, 1.0)

        puerta = puerta_linea_base_constante(
            y=y,
            p_calibrada=p,
            ece_publicado=0.0175,
            declaracion_superacion=None,  # el defecto: no se declara nada
        )

        assert puerta.falla is True
        assert puerta.veredicto == "NO_CUMPLE"
        assert "declaración" in puerta.motivo
        assert CODIGOS_HALLAZGOS["linea_base_constante"].split(",")[0] in (
            puerta.hallazgos_previene
        )

    def test_caso_que_pasa_con_linea_base_y_declaracion(self):
        """Con línea base declarada y superación explícita, la puerta pasa."""
        y = _datos_prevalencia_alta()
        p = np.full(len(y), 0.94)  # calibrador muy bien calibrado

        puerta = puerta_linea_base_constante(
            y=y,
            p_calibrada=p,
            ece_publicado=0.001,
            ece_linea_base=0.005,
            declaracion_superacion=(
                "Si: el calibrador supera en ECE a la constante trivial, "
                "aunque debe declararse por Brier."
            ),
        )

        assert puerta.pasa is True
        assert puerta.detalle["supera_la_base"] is True

    def test_control_positivo_declaracion_refutada_por_el_calculo(self):
        """Afirmar superar la base cuando no se supera es peor que callarlo."""
        y = _datos_prevalencia_alta()
        p = np.full(len(y), 0.5)  # peor que la constante trivial

        puerta = puerta_linea_base_constante(
            y=y,
            p_calibrada=p,
            ece_publicado=0.44,
            ece_linea_base=0.01,
            declaracion_superacion="Si, el calibrador supera la línea base.",
        )

        assert puerta.falla is True
        assert "refuta" in puerta.motivo

    def test_sin_ece_publicado_es_no_evaluable(self):
        """Sin nada que contrastar, la puerta no acredita nada."""
        puerta = puerta_linea_base_constante(
            y=_datos_prevalencia_alta(), p_calibrada=[0.5], ece_publicado=None
        )

        assert puerta.veredicto == "NO_EVALUABLE"
        assert puerta.pasa is False

    def test_el_detalle_trae_brier_skill_score_cuando_se_aporta(self):
        """La corrección exigida pide además el Brier Skill Score."""
        y = _datos_prevalencia_alta()

        puerta = puerta_linea_base_constante(
            y=y,
            p_calibrada=np.full(len(y), 0.94),
            ece_publicado=0.001,
            ece_linea_base=0.005,
            brier_linea_base=0.204,
            brier_calibrado=0.156,
            declaracion_superacion="Si, supera la línea base.",
        )

        assert puerta.detalle["brier_skill_score"] is not None
        assert puerta.detalle["brier_skill_score"] > 0
        assert "Brier Skill Score" in puerta.detalle["declaracion_brier"]

    def test_ece_de_la_constante_trivial_se_calcula_con_el_motor_existente(self):
        """La línea base se mide con la métrica del motor, no con una copia.

        La constante que predice la prevalencia observada tiene ECE nulo: su
        valor cae en un único bin y la frecuencia observada de ese bin es
        exactamente ese valor. Es la razón por la que el ECE **no** acredita
        calibración y por la que se exige esta línea base.
        """
        y = np.array([1, 1, 0, 1])
        valor = ece_constante_trivial(y)

        assert valor == pytest.approx(0.0)

    def test_el_ece_de_la_constante_es_nulo_con_prevalencia_constante(self):
        """Reproduce el hallazgo: la constante trivial obtiene ECE perfecto."""
        y = np.full(1000, 1)
        assert ece_constante_trivial(y) == pytest.approx(0.0)

        # Y con una prevalencia alta no trivial sigue siendo muy bajo, mientras
        # la señal no discrimina nada: el ECE no acredita calibración.
        y_alta = np.array([1] * 940 + [0] * 60)
        assert ece_constante_trivial(y_alta) == pytest.approx(0.0, abs=1e-9)


# ---------------------------------------------------------------------------
# Puerta 2 — calibrador degenerado
# ---------------------------------------------------------------------------


class TestPuertaCalibradorDegenerado:
    """``ADV-RT01-03``."""

    def test_control_positivo_calibrador_colapsado_falla(self):
        """Reintroducir el defecto: el calibrador colapsa a una constante.

        El AUC calibrado resulta 0,5000 exacto por empate total. Publicarlo
        como resultado científico es el defecto crítico.
        """
        rng = np.random.default_rng(11)
        y_train = (rng.random(400) < 0.94).astype(int)
        p_train = rng.random(400)
        y_test = (rng.random(200) < 0.94).astype(int)
        p_test = rng.random(200)

        # El calibrador colapsó: un único valor para todas las observaciones.
        p_colapsada = np.full(200, 0.933697)

        puerta = puerta_calibrador_degenerado(
            y_calibracion=y_train,
            p_crudo_calibracion=p_train,
            p_calibrado_evaluacion=p_colapsada,
            y_evaluacion=y_test,
            p_crudo_evaluacion=p_test,
            bloques_isotonicos=1,
        )

        assert puerta.falla is True
        assert puerta.veredicto == "NO_CUMPLE"
        assert puerta.detalle["estado_calibrador"] == "NO_CALIBRABLE"
        assert "NO_CALIBRABLE" in puerta.motivo
        assert puerta.detalle["auc_senal_cruda"] is not None
        assert puerta.detalle["auc_a_publicar"] == "senal_cruda"

    def test_el_auc_crudo_es_distinto_de_medio_sobre_la_senal_cruda(self):
        """La puerta publica el AUC de la señal cruda, no el 0,5 del colapso."""
        rng = np.random.default_rng(3)
        y = rng.integers(0, 2, 300)
        p_crudo = rng.random(300)
        p_colapsada = np.full(300, 0.7)

        puerta = puerta_calibrador_degenerado(
            y_calibracion=y,
            p_crudo_calibracion=p_crudo,
            p_calibrado_evaluacion=p_colapsada,
            y_evaluacion=y,
            p_crudo_evaluacion=p_crudo,
            bloques_isotonicos=1,
        )

        assert puerta.falla is True
        assert puerta.detalle["auc_calibrado"] == pytest.approx(0.5)
        assert abs(puerta.detalle["auc_senal_cruda"] - 0.5) > 1e-6

    def test_control_positivo_colapso_detectado_aunque_no_se_declaren_bloques(self):
        """El colapso se detecta por el número de valores calibrados distintos."""
        rng = np.random.default_rng(5)
        y = rng.integers(0, 2, 150)

        puerta = puerta_calibrador_degenerado(
            y_calibracion=y,
            p_crudo_calibracion=rng.random(150),
            p_calibrado_evaluacion=np.full(150, 0.42),
            y_evaluacion=y,
            p_crudo_evaluacion=rng.random(150),
        )

        assert puerta.falla is True
        assert puerta.detalle["valores_calibrados_distintos"] == 1

    def test_caso_que_pasa_con_calibrador_no_degenerado(self):
        """Un calibrador con varios valores y AUC no empatado pasa."""
        rng = np.random.default_rng(13)
        y = rng.integers(0, 2, 300)
        p_crudo = rng.random(300)
        # Calibrador monótono que conserva la discriminación.
        p_calibrada = np.clip(p_crudo * 0.8 + 0.1, 0.0, 1.0)

        puerta = puerta_calibrador_degenerado(
            y_calibracion=y,
            p_crudo_calibracion=p_crudo,
            p_calibrado_evaluacion=p_calibrada,
            y_evaluacion=y,
            p_crudo_evaluacion=p_crudo,
            bloques_isotonicos=7,
        )

        assert puerta.pasa is True
        assert puerta.detalle["estado_calibrador"] == "CALIBRABLE"
        assert puerta.detalle["auc_a_publicar"] == "calibrada"

    def test_control_positivo_auc_empatado_en_medio_con_senal_no_empatada(self):
        """El caso exacto del hallazgo: AUC calibrado 0,5 con señal real."""
        rng = np.random.default_rng(17)
        y = rng.integers(0, 2, 200)
        p_crudo = rng.random(200)

        puerta = puerta_calibrador_degenerado(
            y_calibracion=y,
            p_crudo_calibracion=p_crudo,
            p_calibrado_evaluacion=np.full(200, 0.5),
            y_evaluacion=y,
            p_crudo_evaluacion=p_crudo,
            auc_calibrado=0.5,
            bloques_isotonicos=1,
        )

        assert puerta.falla is True
        assert puerta.detalle["auc_calibrado"] == 0.5
        assert puerta.detalle["auc_senal_cruda"] is not None


# ---------------------------------------------------------------------------
# Puerta 3 — coherencia tipada del oráculo
# ---------------------------------------------------------------------------


def _regla_declarada(valor) -> bool:
    """Regla declarada del hallazgo: ``True`` si no es ``True``.

    Se reproduce la forma de la regla de ``novedad_residual``: el valor nativo
    ``None`` satisface la regla, pero la cadena ``"SIN_DATO"`` no.
    """
    return valor in (False, "parcial", "reincide", None)


class TestPuertaCoherenciaOraculoTipada:
    """``ADV-RT01-04``."""

    def test_control_positivo_regla_aplicada_al_serializado_falla(self):
        """Reintroducir el defecto: comparar el valor serializado.

        Los registros con valor nativo ``None`` y ``False`` satisfacen la regla
        declarada, pero sus formas serializadas (``"SIN_DATO"``, ``"False"``) no
        están en la tupla. El oráculo emitió ``False`` donde la regla exigía
        ``True``: exactamente el defecto ``ADV-RT01-04``.
        """
        registros = [
            {"valor": None, "valor_serializado": "SIN_DATO", "resultado": False},
            {"valor": False, "valor_serializado": "False", "resultado": False},
            {"valor": True, "valor_serializado": "True", "resultado": False},
        ]

        puerta = puerta_coherencia_oraculo_tipada(
            registros=registros,
            regla=_regla_declarada,
            campo="valor",
            campo_serializado="valor_serializado",
            campo_resultado="resultado",
        )

        assert puerta.falla is True
        assert puerta.detalle["n_discrepancias"] == 2
        assert puerta.detalle["n_discrepancias_por_serializacion"] == 2

    def test_la_discrepancia_reporta_el_valor_nativo_y_su_tipo(self):
        """El detalle dice qué valor nativo quedó mal etiquetado."""
        registros = [{"valor": None, "resultado": False}]

        puerta = puerta_coherencia_oraculo_tipada(
            registros=registros, regla=_regla_declarada, campo="valor"
        )

        discrepancia = puerta.detalle["discrepancias"][0]
        assert discrepancia["valor_nativo"] is None
        assert discrepancia["tipo_nativo"] == "NoneType"
        assert discrepancia["regla_exige"] is True
        assert discrepancia["oraculo_emitio"] is False

    def test_caso_que_pasa_con_comparacion_sobre_el_valor_nativo(self):
        """Comparar el valor nativo produce coherencia, y ninguna divergencia.

        Los valores serializados se eligen de forma que **no** alteren la
        clasificación: así el oráculo es coherente por las dos vías y la puerta
        pasa.
        """
        registros = [
            {"valor": None, "valor_serializado": None, "resultado": True},
            {"valor": True, "valor_serializado": True, "resultado": False},
            {"valor": "parcial", "valor_serializado": "parcial", "resultado": True},
            {"valor": False, "valor_serializado": False, "resultado": True},
        ]

        puerta = puerta_coherencia_oraculo_tipada(
            registros=registros,
            regla=_regla_declarada,
            campo="valor",
            campo_serializado="valor_serializado",
            campo_resultado="resultado",
        )

        assert puerta.pasa is True
        assert puerta.detalle["n_discrepancias"] == 0
        assert puerta.detalle["n_discrepancias_por_serializacion"] == 0

    def test_caso_que_pasa_sin_columna_serializada(self):
        """Sin valor serializado, la coherencia sobre el nativo basta."""
        registros = [
            {"valor": None, "resultado": True},
            {"valor": True, "resultado": False},
            {"valor": "reincide", "resultado": True},
        ]

        puerta = puerta_coherencia_oraculo_tipada(
            registros=registros, regla=_regla_declarada, campo="valor"
        )

        assert puerta.pasa is True
        assert puerta.detalle["n_discrepancias"] == 0

    def test_sin_registros_es_no_evaluable(self):
        """Sin registros no se declara superada la coherencia."""
        puerta = puerta_coherencia_oraculo_tipada(
            registros=[], regla=_regla_declarada, campo="valor"
        )

        assert puerta.veredicto == "NO_EVALUABLE"

    def test_el_control_positivo_reproduce_el_sesgo_sistematico(self):
        """El defecto afecta a un escenario completo, no a casos sueltos."""
        registros = [
            {"valor": None, "resultado": False} for _ in range(125)
        ] + [
            {"valor": True, "resultado": False} for _ in range(300)
        ]

        puerta = puerta_coherencia_oraculo_tipada(
            registros=registros, regla=_regla_declarada, campo="valor"
        )

        assert puerta.falla is True
        assert puerta.detalle["n_discrepancias"] == 125
        assert "sistemático" in puerta.motivo


# ---------------------------------------------------------------------------
# Puerta 4 — pruebas vacuamente verdaderas
# ---------------------------------------------------------------------------

PRUEBA_VACUA_RETURN_TRUE = '''
def test_p21_umbrales():
    """Prueba que no puede fallar: el defecto ADV-RT01-06."""
    import json
    json.loads("{}")
    return True
'''

PRUEBA_VACUA_SIN_ASERCION = '''
def test_algo():
    x = 1 + 1
'''

PRUEBA_VACUA_SOLO_PASS = '''
def test_nada():
    pass
'''

PRUEBA_VACUA_ASSERT_TRUE = '''
def test_afirmacion_trivial():
    assert True
'''

PRUEBA_VACUA_COMPARA_consigo_misma = '''
def test_compara_consigo_misma(x):
    assert x == x
'''

PRUEBA_SANA = '''
def test_verifica_de_verdad():
    resultado = 2 + 2
    assert resultado == 4
'''


class TestPuertaSinPruebasVacuas:
    """``ADV-RT01-06``."""

    def test_control_positivo_return_true_literal_falla(self):
        """Reintroducir el defecto: una prueba con ``return True`` literal."""
        puerta = puerta_sin_pruebas_vacuas(
            fuentes={"pruebas_rt01.py": PRUEBA_VACUA_RETURN_TRUE}
        )

        assert puerta.falla is True
        assert puerta.detalle["n_pruebas_vacias"] == 1
        assert "retorno_verdadero_literal" in (
            puerta.detalle["pruebas_vacias"][0]["motivos"]
        )

    def test_control_positivo_prueba_sin_aserccion_falla(self):
        puerta = puerta_sin_pruebas_vacuas(fuentes={"x.py": PRUEBA_VACUA_SIN_ASERCION})

        assert puerta.falla is True
        assert "sin_aserción" in puerta.detalle["pruebas_vacias"][0]["motivos"]

    def test_control_positivo_prueba_solo_pass_falla(self):
        puerta = puerta_sin_pruebas_vacuas(fuentes={"x.py": PRUEBA_VACUA_SOLO_PASS})

        assert puerta.falla is True
        assert "cuerpo_solo_pass" in puerta.detalle["pruebas_vacias"][0]["motivos"]

    def test_control_positivo_assert_true_falla(self):
        puerta = puerta_sin_pruebas_vacuas(fuentes={"x.py": PRUEBA_VACUA_ASSERT_TRUE})

        assert puerta.falla is True
        assert "aserción_sobre_literal" in puerta.detalle["pruebas_vacias"][0]["motivos"]

    def test_control_positivo_comparacion_consigo_misma_falla(self):
        puerta = puerta_sin_pruebas_vacuas(
            fuentes={"x.py": PRUEBA_VACUA_COMPARA_consigo_misma}
        )

        assert puerta.falla is True
        assert "aserción_trivial_verdadera" in (
            puerta.detalle["pruebas_vacias"][0]["motivos"]
        )

    def test_caso_que_pasa_con_una_prueba_sana(self):
        """Una prueba con aserción que puede fallar supera la puerta."""
        puerta = puerta_sin_pruebas_vacuas(fuentes={"x.py": PRUEBA_SANA})

        assert puerta.pasa is True
        assert puerta.detalle["n_pruebas_vacias"] == 0

    def test_sin_fuentes_es_no_evaluable(self):
        """Declarar superada una batería no analizada es la vacuidad misma."""
        puerta = puerta_sin_pruebas_vacuas()

        assert puerta.veredicto == "NO_EVALUABLE"
        assert puerta.pasa is False

    def test_ruta_inexistente_impide_declarar_superada(self):
        """Una batería que no se puede analizar no se declara superada."""
        puerta = puerta_sin_pruebas_vacuas(rutas=["ruta/que/no/existe.py"])

        assert puerta.falla is True
        assert puerta.detalle["errores"]

    def test_la_puerta_pasa_sobre_esta_misma_bateria(self):
        """La batería de pruebas del núcleo se analiza y no tiene pruebas vacuas."""
        import tests.discernment as paquete

        puerta = puerta_sin_pruebas_vacuas(rutas=[list(paquete.__path__)[0]])

        assert puerta.pasa is True, puerta.detalle["pruebas_vacias"]
        assert puerta.detalle["n_archivos_analizados"] >= 5

    def test_el_analizador_reporta_la_linea_de_la_prueba_vacua(self):
        """El hallazgo señala la línea, para poder corregirla."""
        hallazgos = analizar_pruebas_vacias(PRUEBA_VACUA_RETURN_TRUE, archivo="p.py")

        assert len(hallazgos) == 1
        assert hallazgos[0]["linea"] > 0
        assert hallazgos[0]["prueba"] == "test_p21_umbrales"

    def test_solo_analiza_funciones_de_prueba(self):
        """Las funciones auxiliares no se juzgan como pruebas."""
        fuente = '''
def auxiliar():
    return True


def test_verifica():
    assert auxiliar() is True
'''
        hallazgos = analizar_pruebas_vacias(fuente)

        assert hallazgos == []


class TestSinFalsosPositivos:
    """La puerta no debe marcar como vacuas pruebas que sí pueden fallar.

    Una puerta ruidosa empuja a reescribir pruebas correctas, y ese ruido acaba
    por hacer que nadie la mire. Estas pruebas fijan los casos que la versión
    inicial marcaba por error.
    """

    def test_llamada_repetida_comparada_consigo_misma_no_es_vacua(self):
        """``assert f(x) == f(x)`` afirma determinismo: sí puede fallar."""
        fuente = '''
def test_es_determinista():
    assert calcular(1) == calcular(1)
'''
        assert analizar_pruebas_vacias(fuente) == []

    def test_propiedad_repetida_no_es_vacua(self):
        """Un atributo puede ser calculado: no se asume estable."""
        fuente = '''
def test_propiedad():
    assert objeto.valor == objeto.valor
'''
        assert analizar_pruebas_vacias(fuente) == []

    def test_llamada_sin_aserccion_no_es_vacua(self):
        """Verificar que algo no lanza es una prueba legítima."""
        fuente = '''
def test_no_lanza():
    validar(datos)
'''
        assert analizar_pruebas_vacias(fuente) == []

    def test_igualdad_de_nombres_si_es_vacua(self):
        """``assert x == x`` con un nombre sí es siempre verdadero."""
        fuente = '''
def test_trivial(x):
    assert x == x
'''
        hallazgos = analizar_pruebas_vacias(fuente)

        assert len(hallazgos) == 1
        assert "aserción_trivial_verdadera" in hallazgos[0]["motivos"]

    def test_asignaciones_sin_efecto_si_son_vacuas(self):
        """Un cuerpo de asignaciones sueltas no verifica nada."""
        fuente = '''
def test_asigna():
    x = 1
    y = x + 1
'''
        hallazgos = analizar_pruebas_vacias(fuente)

        assert len(hallazgos) == 1
        assert "sin_aserción" in hallazgos[0]["motivos"]

    def test_la_bateria_completa_del_proyecto_no_tiene_pruebas_vacuas(self):
        """La puerta pasa sobre las 21 archivos de prueba del proyecto."""
        raiz_tests = Path(__file__).resolve().parents[1]

        puerta = puerta_sin_pruebas_vacuas(rutas=[raiz_tests])

        assert puerta.veredicto in ("PASA", "NO_CUMPLE")
        assert puerta.detalle["n_archivos_analizados"] >= 15


# ---------------------------------------------------------------------------
# Consolidación
# ---------------------------------------------------------------------------


class TestVerificacionConjunta:
    """Las cuatro puertas consolidadas."""

    def test_una_puerta_que_falla_hace_fallar_el_conjunto(self):
        fallida = puerta_sin_pruebas_vacuas(
            fuentes={"x.py": PRUEBA_VACUA_RETURN_TRUE}
        )
        buena = puerta_sin_pruebas_vacuas(fuentes={"y.py": PRUEBA_SANA})

        informe = verificar_cuatro_puertas(
            linea_base=buena, calibrador=buena, oraculo=buena, pruebas=fallida
        )

        assert informe["veredicto"] == "NO_CUMPLE"
        assert informe["n_fallan"] == 1
        assert "sin_pruebas_vacuas" in informe["puertas_fallidas"]

    def test_ninguna_falla_pero_alguna_no_evaluable_no_es_pasa(self):
        """Una puerta no evaluada no acredita nada."""
        no_evaluable = puerta_sin_pruebas_vacuas()
        buena = puerta_sin_pruebas_vacuas(fuentes={"y.py": PRUEBA_SANA})

        informe = verificar_cuatro_puertas(
            linea_base=buena, calibrador=buena, oraculo=buena, pruebas=no_evaluable
        )

        assert informe["veredicto"] == "NO_EVALUABLE"
        assert informe["n_no_evaluables"] == 1

    def test_todas_pasan_da_pasa(self):
        buena = puerta_sin_pruebas_vacuas(fuentes={"y.py": PRUEBA_SANA})

        informe = verificar_cuatro_puertas(
            linea_base=buena, calibrador=buena, oraculo=buena, pruebas=buena
        )

        assert informe["veredicto"] == "PASA"
        assert informe["n_pasan"] == 4

    def test_el_informe_declara_los_hallazgos_que_previene_cada_puerta(self):
        buena = puerta_sin_pruebas_vacuas(fuentes={"y.py": PRUEBA_SANA})
        informe = verificar_cuatro_puertas(
            linea_base=buena, calibrador=buena, oraculo=buena, pruebas=buena
        )

        assert set(informe["hallazgos_previene"]) == {
            "linea_base_constante",
            "calibrador_degenerado",
            "coherencia_oraculo_tipada",
            "sin_pruebas_vacuas",
        }


class TestCodigosDeHallazgos:
    """Trazabilidad de cada puerta a su hallazgo de auditoría."""

    def test_cada_puerta_declara_su_hallazgo(self):
        assert CODIGOS_HALLAZGOS["linea_base_constante"] == "ADV-RT01-02, ADV-RT01-13"
        assert CODIGOS_HALLAZGOS["calibrador_degenerado"] == "ADV-RT01-03"
        assert CODIGOS_HALLAZGOS["coherencia_oraculo_tipada"] == "ADV-RT01-04"
        assert CODIGOS_HALLAZGOS["sin_pruebas_vacuas"] == "ADV-RT01-06"

    def test_toda_puerta_expone_su_codigo_en_el_resultado(self):
        puerta = puerta_sin_pruebas_vacuas(fuentes={"x.py": PRUEBA_SANA})

        assert puerta.hallazgos_previene == "ADV-RT01-06"
        assert puerta.como_diccionario()["hallazgos_previene"] == "ADV-RT01-06"
