"""Pruebas del motor de reglas.

Requisitos verificados:

* evaluación determinista: dos ejecuciones del mismo contexto dan el mismo
  resultado;
* registro de aplicadas y descartadas **con su motivo**;
* detección de contradicciones entre reglas de acciones incompatibles, y
  declaración explícita cuando el conjunto es coherente;
* prohibición de ``eval`` y ``exec``;
* la versión aplicada no se sustituye por la modificada.
"""

from __future__ import annotations

import ast
import inspect
from pathlib import Path

import pytest

from engines.discernment.contratos import ErrorDeDiscernimiento
from engines.discernment.reglas import (
    ACCIONES_INCOMPATIBLES,
    Condicion,
    MotorReglas,
    Regla,
    analizar_conjunto,
    condiciones_solapables,
    evaluar_reglas,
    hash_de_conjunto,
)

MODULO_REGLAS = Path(
    inspect.getsourcefile(__import__("engines.discernment.reglas", fromlist=["x"]))
)


def regla(
    regla_id: str,
    *,
    campo: str = "campo_a",
    operador: str = "igual",
    valor: object = "esperado",
    accion: str = "MARCAR_ELEGIBLE",
    prioridad: int = 10,
    estado: str = "ACTIVA",
    alcance: str = "GENERAL",
    evidencia_requerida: tuple[str, ...] = ("evidencia_base",),
    version: str = "1.0.0",
    pruebas: tuple[str, ...] = ("test_x",),
) -> Regla:
    """Regla genérica de prueba, sin elementos del dominio académico."""
    return Regla(
        regla_id=regla_id,
        nombre=f"Regla {regla_id}",
        descripcion=f"Regla de prueba {regla_id}",
        condicion=Condicion(campo=campo, operador=operador, valor=valor),
        accion=accion,
        prioridad=prioridad,
        evidencia_requerida=evidencia_requerida,
        alcance=alcance,
        version=version,
        responsable="responsable-de-prueba",
        pruebas=pruebas,
        estado=estado,
    )


CONTEXTO_BASE = {"campo_a": "esperado", "evidencia_base": "presente"}


class TestEstructuraDeLaRegla:
    """La regla declara sus doce elementos."""

    def test_una_regla_completa_se_construye(self):
        r = regla("R-1")

        assert r.regla_id == "R-1"
        assert r.prioridad == 10
        assert r.alcance == "GENERAL"
        assert r.version == "1.0.0"
        assert r.responsable == "responsable-de-prueba"
        assert r.pruebas == ("test_x",)
        assert r.estado == "ACTIVA"
        assert r.hash_calculado()

    def test_regla_sin_condicion_evaluable_es_rechazada(self):
        """Una condición que no es ``Condicion`` se rechaza al registrar."""
        with pytest.raises(ErrorDeDiscernimiento, match="no es evaluable"):
            Regla(
                regla_id="R-MALA",
                nombre="n",
                descripcion="d",
                condicion="campo_a == 'esperado'",  # type: ignore[arg-type]
                accion="MARCAR_ELEGIBLE",
                prioridad=1,
                evidencia_requerida=("evidencia_base",),
                responsable="r",
            )

    def test_condicion_sin_campo_es_rechazada(self):
        with pytest.raises(ErrorDeDiscernimiento, match="exige campo"):
            Condicion(campo="", operador="igual", valor=1)

    def test_operador_desconocido_es_rechazado(self):
        with pytest.raises(ErrorDeDiscernimiento, match="Operador de condición"):
            Condicion(campo="c", operador="eval", valor=1)

    def test_regla_sin_evidencia_requerida_es_rechazada(self):
        with pytest.raises(ErrorDeDiscernimiento, match="evidencia requerida"):
            regla("R-1", evidencia_requerida=())

    def test_regla_sin_responsable_es_rechazada(self):
        with pytest.raises(ErrorDeDiscernimiento, match="responsable"):
            Regla(
                regla_id="R-1",
                nombre="n",
                descripcion="d",
                condicion=Condicion(campo="c", valor=1),
                accion="A",
                prioridad=1,
                evidencia_requerida=("e",),
                responsable="",
            )

    def test_estado_desconocido_es_rechazado(self):
        with pytest.raises(ErrorDeDiscernimiento, match="Estado de regla"):
            regla("R-1", estado="QUIZA")

    def test_regla_sin_pruebas_las_reporta_como_no_declaradas(self):
        """Una regla sin pruebas se reporta; no se calla."""
        diccionario = regla("R-1", pruebas=()).como_diccionario()

        assert "pruebas" in diccionario["elementos_no_declarados"]


class TestEvaluacionDeterminista:
    """Misma entrada, mismo resultado."""

    def test_dos_ejecuciones_dan_el_mismo_resultado(self):
        """Requisito explícito: la evaluación es determinista."""
        reglas = [
            regla("R-1", prioridad=10),
            regla("R-2", prioridad=20, valor="otro"),
            regla("R-3", prioridad=5, campo="campo_b", valor="x"),
        ]
        contexto = {"campo_a": "esperado", "campo_b": "x", "evidencia_base": "presente"}

        primera = MotorReglas(reglas).evaluar(contexto)
        segunda = MotorReglas(reglas).evaluar(contexto)

        assert primera.aplicadas == segunda.aplicadas
        assert primera.descartadas == segunda.descartadas
        assert primera.acciones == segunda.acciones
        assert primera.orden_evaluacion == segunda.orden_evaluacion

    def test_el_orden_no_depende_del_orden_de_entrada(self):
        """El motor ordena por prioridad: el orden de entrada no altera nada."""
        a = regla("R-1", prioridad=10)
        b = regla("R-2", prioridad=20, valor="otro")
        contexto = CONTEXTO_BASE

        una = MotorReglas([a, b]).evaluar(contexto)
        otra = MotorReglas([b, a]).evaluar(contexto)

        assert una.orden_evaluacion == otra.orden_evaluacion == ("R-1", "R-2")
        assert una.aplicadas == otra.aplicadas

    def test_se_aplican_por_orden_de_prioridad(self):
        reglas = [
            regla("R-TARDE", prioridad=90),
            regla("R-PRONTO", prioridad=5),
        ]

        resultado = MotorReglas(reglas).evaluar(CONTEXTO_BASE)

        assert resultado.aplicadas == ("R-PRONTO", "R-TARDE")

    def test_toda_regla_evaluada_se_registra(self):
        """Aplicadas y descartadas cubren todas las reglas consideradas."""
        reglas = [
            regla("R-1"),
            regla("R-2", valor="otro"),
            regla("R-3", estado="INACTIVA"),
        ]

        resultado = MotorReglas(reglas).evaluar(CONTEXTO_BASE)
        consideradas = set(resultado.aplicadas) | {r for r, _ in resultado.descartadas}

        assert consideradas == {"R-1", "R-2", "R-3"}

    def test_todo_descarte_lleva_motivo(self):
        """Una regla descartada sin motivo no sería auditable."""
        reglas = [regla("R-1", valor="otro"), regla("R-2", estado="INACTIVA")]
        resultado = MotorReglas(reglas).evaluar(CONTEXTO_BASE)

        assert resultado.descartadas
        for _regla_id, motivo in resultado.descartadas:
            assert motivo and motivo.strip()

    def test_motivos_de_descarte_son_distinguibles(self):
        """Cada causa de descarte tiene su propio motivo."""
        reglas = [
            regla("R-CONDICION", valor="otro"),
            regla("R-INACTIVA", estado="INACTIVA"),
            regla("R-SIN-EVIDENCIA", evidencia_requerida=("evidencia_ausente",)),
            regla("R-FUERA-ALCANCE", alcance="ALCANCE_ESPECIFICO"),
        ]

        resultado = MotorReglas(reglas).evaluar(CONTEXTO_BASE, alcance="OTRO_ALCANCE")
        motivos = resultado.motivos_descarte

        assert motivos["R-CONDICION"] == "CONDICION_NO_CUMPLIDA"
        assert motivos["R-INACTIVA"] == "ESTADO_INACTIVA"
        assert "EVIDENCIA_REQUERIDA_AUSENTE" in motivos["R-SIN-EVIDENCIA"]
        assert "FUERA_DE_ALCANCE" in motivos["R-FUERA-ALCANCE"]

    def test_condicion_no_evaluable_no_es_incumplimiento(self):
        """Un campo ausente del contexto no se lee como condición incumplida."""
        reglas = [regla("R-1", campo="campo_ausente")]

        resultado = MotorReglas(reglas).evaluar(CONTEXTO_BASE)

        motivo = resultado.motivos_descarte["R-1"]
        assert "CONDICION_NO_EVALUABLE" in motivo
        assert "no se interpreta como incumplimiento" in motivo


class TestAlcanceDeLasReglas:
    """Una regla específica no se aplica fuera de su alcance."""

    def test_regla_de_alcance_restringido_no_aplica_fuera(self):
        reglas = [regla("R-ESPECIFICA", alcance="ALCANCE_UNO")]

        resultado = MotorReglas(reglas).evaluar(CONTEXTO_BASE, alcance="ALCANCE_DOS")

        assert resultado.aplicadas == ()
        assert "FUERA_DE_ALCANCE" in resultado.motivos_descarte["R-ESPECIFICA"]

    def test_regla_de_alcance_restringido_aplica_dentro(self):
        reglas = [regla("R-ESPECIFICA", alcance="ALCANCE_UNO")]

        resultado = MotorReglas(reglas).evaluar(CONTEXTO_BASE, alcance="ALCANCE_UNO")

        assert resultado.aplicadas == ("R-ESPECIFICA",)

    def test_regla_general_aplica_a_cualquier_alcance(self):
        reglas = [regla("R-GENERAL", alcance="GENERAL")]

        assert MotorReglas(reglas).evaluar(CONTEXTO_BASE).aplicadas == ("R-GENERAL",)
        assert MotorReglas(reglas).evaluar(
            CONTEXTO_BASE, alcance="CUALQUIERA"
        ).aplicadas == ("R-GENERAL",)

    def test_regla_especifica_sin_alcance_declarado_no_aplica(self):
        """Aplicarla por defecto extendería su alcance sin declararlo."""
        reglas = [regla("R-ESPECIFICA", alcance="ALCANCE_UNO")]

        resultado = MotorReglas(reglas).evaluar(CONTEXTO_BASE, alcance=None)

        assert resultado.aplicadas == ()


class TestCondicionesCompuestas:
    """Composición estructural, nunca textual."""

    def test_condicion_compuesta_con_todas(self):
        c = Condicion(
            todas=(
                Condicion(campo="a", valor=1),
                Condicion(campo="b", valor=2),
            )
        )

        assert c.evaluar({"a": 1, "b": 2}) is True
        assert c.evaluar({"a": 1, "b": 9}) is False
        assert c.evaluar({"a": 1}) is None

    def test_condicion_compuesta_con_alguna(self):
        c = Condicion(
            alguna=(
                Condicion(campo="a", valor=1),
                Condicion(campo="b", valor=2),
            )
        )

        assert c.evaluar({"a": 1, "b": 9}) is True
        assert c.evaluar({"a": 8, "b": 9}) is False

    def test_no_se_puede_combinar_todas_y_alguna(self):
        with pytest.raises(ErrorDeDiscernimiento, match="'todas' y 'alguna'"):
            Condicion(
                todas=(Condicion(campo="a", valor=1),),
                alguna=(Condicion(campo="b", valor=2),),
            )

    def test_operadores_de_comparacion(self):
        assert Condicion(campo="n", operador="mayor", valor=5).evaluar({"n": 9}) is True
        assert Condicion(campo="n", operador="menor_o_igual", valor=5).evaluar(
            {"n": 5}
        ) is True
        assert Condicion(campo="n", operador="en", valor=[1, 2]).evaluar({"n": 2}) is True
        assert Condicion(campo="n", operador="presente").evaluar({"n": 0}) is True
        assert Condicion(campo="n", operador="ausente").evaluar({"n": None}) is True

    def test_valor_nulo_no_se_compara_como_incumplimiento(self):
        """Un campo con valor nulo deja la comparación indeterminada."""
        assert Condicion(campo="n", operador="mayor", valor=5).evaluar({"n": None}) is None


class TestContradiccionesEntreReglas:
    """Detección de contradicciones sobre el conjunto."""

    def test_dos_reglas_de_acciones_incompatibles_se_reportan(self):
        """Requisito: condiciones satisfacibles a la vez + acciones incompatibles."""
        reglas = [
            regla("R-CUMPLE", valor="si", accion="DECLARAR_CUMPLE", prioridad=10),
            regla("R-NO-CUMPLE", valor="si", accion="DECLARAR_NO_CUMPLE", prioridad=20),
        ]

        informe = analizar_conjunto(reglas)

        assert informe["n_contradicciones"] == 1
        contradiccion = informe["contradicciones"][0]
        assert {contradiccion["regla_a"], contradiccion["regla_b"]} == {
            "R-CUMPLE",
            "R-NO-CUMPLE",
        }
        assert contradiccion["condiciones_satisfacibles_a_la_vez"] is True

    def test_la_contradiccion_no_se_resuelve_eligiendo_una(self):
        """El informe declara explícitamente que el motor no elige."""
        reglas = [
            regla("R-A", valor="x", accion="SUSPENDER", prioridad=10),
            regla("R-B", valor="x", accion="CONTINUAR", prioridad=20),
        ]

        informe = analizar_conjunto(reglas)

        assert informe["n_contradicciones"] == 1
        assert "NO resuelve el conflicto" in informe["contradicciones"][0]["declaracion"]

    def test_acciones_del_mismo_eje_son_incompatibles(self):
        """Dos acciones del mismo eje con efectos distintos chocan."""
        reglas = [
            regla("R-A", valor="x", accion="BLOQUEAR_PUBLICACION"),
            regla("R-B", valor="x", accion="PERMITIR_PUBLICACION"),
        ]

        informe = analizar_conjunto(reglas)

        assert informe["n_contradicciones"] == 1

    def test_condiciones_mutuamente_excluyentes_no_son_contradiccion(self):
        """Si no pueden satisfacerse a la vez, no hay contradicción."""
        reglas = [
            regla("R-A", campo="estado", valor="uno", accion="DECLARAR_CUMPLE"),
            regla("R-B", campo="estado", valor="dos", accion="DECLARAR_NO_CUMPLE"),
        ]

        informe = analizar_conjunto(reglas)

        assert informe["n_contradicciones"] == 0

    def test_acciones_compatibles_no_son_contradiccion(self):
        reglas = [
            regla("R-A", valor="x", accion="MARCAR_ELEGIBLE"),
            regla("R-B", valor="x", accion="CONTINUAR"),
        ]

        informe = analizar_conjunto(reglas)

        assert informe["n_contradicciones"] == 0

    def test_reglas_inactivas_no_generan_contradiccion(self):
        """Una regla inactiva no entra en el conjunto activo."""
        reglas = [
            regla("R-A", valor="x", accion="DECLARAR_CUMPLE"),
            regla("R-B", valor="x", accion="DECLARAR_NO_CUMPLE", estado="INACTIVA"),
        ]

        informe = analizar_conjunto(reglas)

        assert informe["n_contradicciones"] == 0

    def test_conjunto_coherente_declara_ausencia_como_resultado(self):
        """Requisito: la ausencia de contradicción es resultado del análisis."""
        reglas = [regla("R-A", accion="MARCAR_ELEGIBLE")]

        informe = analizar_conjunto(reglas)

        assert informe["n_contradicciones"] == 0
        assert "El análisis se ejecutó" in informe["declaracion"]
        assert "no la ausencia de análisis" in informe["declaracion"]

    def test_condicion_no_analizable_se_reporta_como_no_concluyente(self):
        """Ante la duda no se declara contradicción: se declara no concluyente."""
        compuesta = Condicion(
            alguna=(
                Condicion(campo="a", valor=1),
                Condicion(campo="b", valor=2),
            )
        )
        r_a = Regla(
            regla_id="R-A",
            nombre="n",
            descripcion="d",
            condicion=compuesta,
            accion="DECLARAR_CUMPLE",
            prioridad=10,
            evidencia_requerida=("e",),
            responsable="r",
        )
        r_b = regla("R-B", valor="x", accion="DECLARAR_NO_CUMPLE", prioridad=20)

        informe = analizar_conjunto([r_a, r_b])

        assert informe["n_contradicciones"] == 0
        assert informe["n_no_concluyentes"] == 1
        assert "no concluyente" in informe["no_concluyentes"][0]["motivo"]

    def test_condiciones_solapables_detecta_exclusion(self):
        a = Condicion(campo="x", operador="igual", valor=1)
        b = Condicion(campo="x", operador="igual", valor=2)
        c = Condicion(campo="x", operador="igual", valor=1)

        assert condiciones_solapables(a, b) is False
        assert condiciones_solapables(a, c) is True

    def test_todas_las_incompatibilidades_declaradas_se_detectan(self):
        """Cada par declarado incompatible produce un reporte."""
        for accion_a, accion_b in ACCIONES_INCOMPATIBLES:
            reglas = [
                regla("R-A", valor="x", accion=accion_a, prioridad=10),
                regla("R-B", valor="x", accion=accion_b, prioridad=20),
            ]
            informe = analizar_conjunto(reglas)
            assert informe["n_contradicciones"] == 1, (accion_a, accion_b)


class TestVersionDeLaReglaAplicada:
    """Una regla modificada no se muestra como la aplicada."""

    def test_la_version_aplicada_registra_hash(self):
        r = regla("R-1")
        registro = MotorReglas.version_aplicada(r)

        assert registro["regla_id"] == "R-1"
        assert registro["regla_version"] == "1.0.0"
        assert registro["regla_hash"] == r.hash_calculado()

    def test_una_regla_modificada_no_coincide_con_lo_registrado(self):
        original = regla("R-1")
        registro = MotorReglas.version_aplicada(original)
        modificada = regla("R-1", version="2.0.0", accion="CONTINUAR")

        verificacion = MotorReglas.verificar_version_aplicada(modificada, registro)

        assert verificacion["coincide"] is False
        assert verificacion["version_registrada"] == "1.0.0"
        assert verificacion["version_actual"] == "2.0.0"
        assert "NO debe presentarse como la aplicada" in verificacion["declaracion"]

    def test_una_regla_intacta_si_coincide(self):
        r = regla("R-1")
        registro = MotorReglas.version_aplicada(r)

        assert MotorReglas.verificar_version_aplicada(r, registro)["coincide"] is True

    def test_el_hash_del_conjunto_cambia_si_cambia_una_regla(self):
        antes = hash_de_conjunto([regla("R-1")])
        despues = hash_de_conjunto([regla("R-1", version="2.0.0")])

        assert antes != despues


class TestProhibicionDeEvalYExec:
    """Prohibido ``eval`` y ``exec``: la condición es declarativa."""

    def test_el_modulo_no_usa_eval_ni_exec(self):
        """Se comprueba por AST sobre el propio módulo del motor de reglas."""
        arbol = ast.parse(MODULO_REGLAS.read_text(encoding="utf-8"))
        usos: list[str] = []
        for nodo in ast.walk(arbol):
            if isinstance(nodo, ast.Name) and nodo.id in {"eval", "exec", "compile"}:
                usos.append(nodo.id)
            if isinstance(nodo, ast.Attribute) and nodo.attr in {
                "eval",
                "exec",
                "compile",
            }:
                usos.append(nodo.attr)

        assert usos == []

    def test_una_condicion_de_texto_no_se_ejecuta(self):
        """Pasar una expresión de texto no evalúa nada: se rechaza."""
        with pytest.raises(ErrorDeDiscernimiento, match="no es evaluable"):
            Regla(
                regla_id="R-EVAL",
                nombre="n",
                descripcion="d",
                condicion="__import__('os').system('echo hola')",  # type: ignore[arg-type]
                accion="A",
                prioridad=1,
                evidencia_requerida=("e",),
                responsable="r",
            )


class TestAtajoFuncional:
    """La función de conveniencia delega en el motor."""

    def test_evaluar_reglas_aplica(self):
        resultado = evaluar_reglas([regla("R-1")], CONTEXTO_BASE)

        assert resultado.aplicadas == ("R-1",)

    def test_el_resultado_declara_su_hash_de_conjunto(self):
        resultado = MotorReglas([regla("R-1")]).evaluar(CONTEXTO_BASE)

        assert resultado.hash_conjunto is not None
        assert len(resultado.hash_conjunto) == 64
