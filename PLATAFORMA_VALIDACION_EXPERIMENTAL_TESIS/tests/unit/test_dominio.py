"""Pruebas del dominio: ciclo de vida, flujos, evaluación y tesis.

Se centran en las **invariantes del protocolo**: las reglas que no deben poder
violarse aunque la interfaz las solicite.
"""

from __future__ import annotations

import pytest

from domain.agents.models import (
    Agente,
    ConfiguracionModelo,
    Conexion,
    Nodo,
    Rol,
    Skill,
    Workflow,
    campos_prohibidos_para_evaluador,
    flujo_agentico,
    flujo_hibrido,
    flujo_humano,
    flujo_multiagente,
    flujos_iniciales,
    hash_canonico,
    plantilla_roles_f1_f5,
    verificar_ceguera,
)
from domain.evaluations.circuits import (
    CAMPOS_PROHIBIDOS_AL_AGENTE,
    CircuitoAgentico,
    CircuitoHumano,
    Evaluador,
    ResultadoFase,
    ViolacionDeProtocolo,
    Voto,
    huella_ejecucion,
    verificar_entradas_agente,
)
from domain.experiments.lifecycle import (
    ESTADOS,
    TRANSICIONES,
    TransicionInvalida,
    aplicar_transicion,
    configuracion_inmutable,
    evaluar_transicion,
    puertas_de,
)


def _voto(unidad: str, evaluador: str, rol: str, categoria: str, **kw) -> Voto:
    return Voto(
        evaluacion_id=f"EV-{unidad}-{evaluador}", unidad_id=unidad,
        evaluador_id=evaluador, rol=rol, categoria=categoria,
        justificacion=kw.pop("justificacion", "juicio"), **kw,
    )


# ===========================================================================
# Ciclo de vida
# ===========================================================================


class TestCicloDeVida:
    def test_los_doce_estados_del_protocolo_existen(self):
        assert len(ESTADOS) == 12
        for esperado in ("BORRADOR", "EN_CONFIGURACION", "CONGELADO",
                         "EN_EJECUCION", "EN_ANALISIS", "CERRADO", "BLOQUEADO"):
            assert esperado in ESTADOS

    def test_toda_transicion_declarada_apunta_a_estados_validos(self):
        for origen, destinos in TRANSICIONES.items():
            assert origen in ESTADOS
            for d in destinos:
                assert d in ESTADOS, f"{origen} -> {d} apunta a un estado inválido"

    def test_no_se_puede_avanzar_sin_objetivo(self):
        r = evaluar_transicion("BORRADOR", "EN_CONFIGURACION", {})
        assert r.permitida is False
        assert any(c["codigo"] == "G-01" and not c["cumple"]
                   for c in r.condiciones)

    def test_se_avanza_cuando_la_puerta_se_cumple(self):
        assert evaluar_transicion(
            "BORRADOR", "EN_CONFIGURACION", {"objetivo": "Comparar"}
        ).permitida is True

    def test_los_saltos_ilegales_se_rechazan(self):
        r = evaluar_transicion("BORRADOR", "CERRADO", {"objetivo": "x"})
        assert r.permitida is False
        assert "máquina de estados" in r.motivo

    def test_aplicar_transicion_lanza_excepcion_si_falla(self):
        from domain.experiments.lifecycle import PuertaIncumplida

        with pytest.raises(PuertaIncumplida):
            aplicar_transicion("BORRADOR", "EN_CONFIGURACION", {})

    def test_estados_desconocidos_lanzan_error(self):
        with pytest.raises(TransicionInvalida):
            evaluar_transicion("INVENTADO", "CERRADO", {})

    def test_la_configuracion_es_inmutable_al_congelar(self):
        for estado in ("CONGELADO", "EN_EJECUCION", "EN_EVALUACION",
                       "EN_ANALISIS", "CERRADO"):
            assert configuracion_inmutable(estado) is True
        for estado in ("BORRADOR", "EN_CONFIGURACION", "EN_PILOTO"):
            assert configuracion_inmutable(estado) is False

    def test_la_puerta_de_fuga_bloquea_si_no_se_verifica(self):
        """Sin verificación de fuga no se aprueba la ejecución."""
        ctx = {
            "particiones": ["TRAIN", "VALIDATION", "TEST", "TEST_CIEGO"],
            "resultado_decidibilidad": {"veredicto": "PASA"},
            "informe_adversarial": {"hallazgos": []},
        }
        r = evaluar_transicion("EN_PILOTO", "APROBADO_PARA_EJECUCION", ctx)
        assert r.permitida is False
        incumplidas = {c["codigo"] for c in r.condiciones if not c["cumple"]}
        assert "G-08" in incumplidas

    def test_la_puerta_de_fuga_bloquea_con_contaminacion(self):
        ctx = {
            "particiones": ["TRAIN", "VALIDATION", "TEST", "TEST_CIEGO"],
            "resultado_decidibilidad": {"veredicto": "PASA"},
            "informe_adversarial": {"hallazgos": []},
            "resultado_particiones": {
                "veredicto": "BLOQUEA",
                "metricas": {"peor_contaminacion": {"fraccion_maxima": 0.496}},
            },
        }
        r = evaluar_transicion("EN_PILOTO", "APROBADO_PARA_EJECUCION", ctx)
        assert r.permitida is False
        detalle = [c for c in r.condiciones if c["codigo"] == "G-08"][0]
        assert "0.4960" in detalle["detalle"] or "49" in detalle["detalle"]

    def test_la_puerta_de_decidibilidad_bloquea_banco_decidible(self):
        ctx = {
            "particiones": ["TRAIN", "VALIDATION", "TEST", "TEST_CIEGO"],
            "resultado_particiones": {"veredicto": "PASA"},
            "resultado_decidibilidad": {"veredicto": "BLOQUEA"},
            "informe_adversarial": {"hallazgos": []},
        }
        r = evaluar_transicion("EN_PILOTO", "APROBADO_PARA_EJECUCION", ctx)
        assert r.permitida is False
        assert any(c["codigo"] == "G-09" and not c["cumple"]
                   for c in r.condiciones)

    def test_no_se_declara_validacion_humana_sin_humanos(self):
        """Regla 6, hecha puerta bloqueante."""
        r = evaluar_transicion(
            "EN_EJECUCION", "EN_EVALUACION",
            {"declara_validacion_humana": True,
             "n_evaluadores_humanos_reales": 0},
        )
        assert r.permitida is False
        assert any(c["codigo"] == "G-16" and not c["cumple"]
                   for c in r.condiciones)

    def test_no_se_leen_etiquetas_antes_de_congelar(self):
        r = evaluar_transicion(
            "CONGELADO", "EN_EJECUCION",
            {"predicciones_congeladas": False, "etiquetas_leidas": True},
        )
        assert r.permitida is False
        assert any(c["codigo"] == "G-14" and not c["cumple"]
                   for c in r.condiciones)

    def test_bloqueado_puede_desbloquearse(self):
        assert evaluar_transicion(
            "BLOQUEADO", "EN_CONFIGURACION", {}
        ).permitida is True

    def test_las_puertas_declaradas_son_consultables(self):
        assert len(puertas_de("APROBADO_PARA_EJECUCION", "CONGELADO")) >= 3


# ===========================================================================
# Versionado e inmutabilidad
# ===========================================================================


class TestVersionado:
    def test_el_hash_es_estable_ante_el_orden_de_claves(self):
        assert hash_canonico({"a": 1, "b": 2}) == hash_canonico({"b": 2, "a": 1})

    def test_el_hash_cambia_con_el_contenido(self):
        assert hash_canonico({"a": 1}) != hash_canonico({"a": 2})

    def test_una_version_publicada_es_inmutable(self):
        s = Skill(skill_id="S1", nombre="Skill")
        s.publicar(s.contenido())
        assert s.estado_version == "publicada"
        assert s.es_editable is False
        with pytest.raises(ValueError):
            s.publicar(s.contenido())

    def test_el_hash_cambia_si_cambia_el_contenido_de_una_skill(self):
        a = Skill(skill_id="S1", objetivo="A")
        b = Skill(skill_id="S1", objetivo="B")
        a.publicar(a.contenido())
        b.publicar(b.contenido())
        assert a.hash_contenido != b.hash_contenido


# ===========================================================================
# Flujos
# ===========================================================================


class TestFlujos:
    @pytest.mark.parametrize("constructor", [
        flujo_humano, flujo_agentico, flujo_hibrido, flujo_multiagente,
    ])
    def test_todos_los_flujos_iniciales_son_estructuralmente_validos(self, constructor):
        v = constructor().validar()
        assert v.valido is True, v.errores
        assert v.orden_topologico

    def test_hay_al_menos_tres_modalidades(self):
        modalidades = {f.modalidad for f in flujos_iniciales()}
        assert {"HUMANO", "AGENTICO", "HIBRIDO"} <= modalidades

    def test_se_detecta_un_ciclo(self):
        wf = Workflow(
            workflow_id="C", nombre="Con ciclo",
            nodos=[Nodo("a", "agente"), Nodo("b", "agente")],
            conexiones=[Conexion("a", "b"), Conexion("b", "a")],
        )
        v = wf.validar()
        assert v.valido is False
        assert any("ciclo" in e.lower() for e in v.errores)

    def test_se_detectan_conexiones_a_nodos_inexistentes(self):
        wf = Workflow(
            workflow_id="X", nombre="Roto",
            nodos=[Nodo("a", "agente")],
            conexiones=[Conexion("a", "fantasma")],
        )
        assert wf.validar().valido is False

    def test_se_detectan_identificadores_duplicados(self):
        wf = Workflow(
            workflow_id="D", nombre="Dup",
            nodos=[Nodo("a", "agente"), Nodo("a", "fin")],
        )
        v = wf.validar()
        assert v.valido is False
        assert any("duplicados" in e for e in v.errores)

    def test_un_flujo_sin_nodos_no_es_valido(self):
        assert Workflow(workflow_id="V", nombre="Vacío").validar().valido is False

    def test_tipo_de_nodo_desconocido_es_rechazado(self):
        with pytest.raises(ValueError):
            Nodo("a", "tipo_inventado")

    def test_se_advierte_de_entradas_no_producidas(self):
        wf = Workflow(
            workflow_id="A", nombre="A",
            nodos=[Nodo("a", "agente", entradas=["nada"], salidas=["x"]),
                   Nodo("b", "fin")],
            conexiones=[Conexion("a", "b")],
        )
        v = wf.validar()
        assert v.valido is True
        assert any("no producidas" in a for a in v.advertencias)


class TestCeguera:
    def test_los_evaluadores_del_flujo_humano_estan_ciegos(self):
        wf = flujo_humano()
        for nodo in ("n1", "n2"):
            proh = campos_prohibidos_para_evaluador(wf, nodo)
            r = verificar_ceguera(wf, nodos_ciegos=[nodo], campos_prohibidos=proh)
            assert r["cumple"] is True, r["violaciones"]

    def test_el_evaluador_a_no_ve_el_voto_de_b(self):
        wf = flujo_humano()
        r = verificar_ceguera(wf, nodos_ciegos=["n1"], campos_prohibidos=["voto_b"])
        assert r["cumple"] is True

    def test_detecta_una_fuga_declarada(self):
        wf = Workflow(
            workflow_id="F", nombre="Con fuga",
            nodos=[
                Nodo("e1", "evaluacion_humana", salidas=["voto_a"]),
                Nodo("e2", "evaluacion_humana", salidas=["voto_b"],
                     campos_visibles=["voto_a"]),
            ],
            conexiones=[Conexion("e1", "e2")],
        )
        r = verificar_ceguera(wf, nodos_ciegos=["e2"], campos_prohibidos=["voto_a"])
        assert r["cumple"] is False
        assert r["violaciones"][0]["campo"] == "voto_a"

    def test_un_nodo_puede_ver_su_propia_salida(self):
        """Verificar un nodo contra su propio resultado no es ceguera."""
        wf = Workflow(
            workflow_id="P", nombre="Propia",
            nodos=[Nodo("e1", "evaluacion_humana", salidas=["voto_a"])],
        )
        r = verificar_ceguera(wf, nodos_ciegos=["e1"], campos_prohibidos=["voto_a"])
        assert r["cumple"] is True
        assert r["campos_excluidos_por_ser_salida_propia"]["e1"] == ["voto_a"]

    def test_el_agente_no_puede_ver_la_referencia(self):
        for constructor in (flujo_agentico, flujo_hibrido, flujo_multiagente):
            wf = constructor()
            nodos_agente = [
                n.nodo_id for n in wf.nodos if n.tipo in ("agente", "subagente")
            ]
            r = verificar_ceguera(
                wf, nodos_ciegos=nodos_agente,
                campos_prohibidos=["categoria_referencia"],
            )
            assert r["cumple"] is True, f"{wf.workflow_id}: {r['violaciones']}"


# ===========================================================================
# Agentes y roles
# ===========================================================================


class TestAgentes:
    def test_la_plantilla_f1_f5_es_configurable_y_completa(self):
        roles = plantilla_roles_f1_f5()
        assert [r.rol_id for r in roles] == ["F1", "F2", "F3", "F4", "F5"]
        assert all(r.funcion for r in roles)

    def test_un_agente_puede_no_usar_los_cinco_roles(self):
        """La plantilla F1-F5 no es obligatoria."""
        a = Agente(agente_id="A1", nombre="Solo F3", roles=["F3"])
        assert a.roles == ["F3"]

    def test_el_modelo_por_defecto_no_depende_de_un_proveedor(self):
        """RNF-013: sin dependencia obligatoria de un proveedor externo."""
        m = ConfiguracionModelo()
        assert m.proveedor == "simulado"

    def test_el_agente_registra_su_zona_de_datos(self):
        assert Agente(agente_id="A1").zona_datos_permitida == "ZONA2_SEUDONIMIZADA"


# ===========================================================================
# Circuito humano
# ===========================================================================


class TestCircuitoHumano:
    @pytest.fixture()
    def circuito(self):
        c = CircuitoHumano()
        c.registrar_evaluador(Evaluador("H1", "humano_real", "A", "Eval-A"))
        c.registrar_evaluador(Evaluador("H2", "humano_real", "B", "Eval-B"))
        c.registrar_evaluador(Evaluador("H3", "humano_real", "C", "Adj-C"))
        return c

    def test_exige_que_el_evaluador_este_registrado(self):
        c = CircuitoHumano()
        with pytest.raises(ViolacionDeProtocolo):
            c.registrar_voto(_voto("U1", "DESCONOCIDO", "A", "INDETERMINADO"))

    def test_no_permite_dos_votos_del_mismo_evaluador(self, circuito):
        circuito.registrar_voto(_voto("U1", "H1", "A", "INDETERMINADO"))
        with pytest.raises(ViolacionDeProtocolo) as exc:
            circuito.registrar_voto(_voto("U1", "H1", "A", "INDETERMINADO"))
        assert "inmutables" in str(exc.value)

    def test_el_adjudicador_no_interviene_sin_votos_independientes(self, circuito):
        circuito.registrar_voto(_voto("U1", "H1", "A", "INDETERMINADO"))
        with pytest.raises(ViolacionDeProtocolo) as exc:
            circuito.adjudicar(unidad_id="U1", evaluador_id="H3",
                               categoria="INDETERMINADO", justificacion="x")
        assert "antes de que existan los votos" in str(exc.value)

    def test_el_adjudicador_interviene_tras_la_discrepancia(self, circuito):
        circuito.registrar_voto(
            _voto("U1", "H1", "A", "INSTITUCIONALIZABLE_EN_ALCANCE_OFERTA"))
        circuito.registrar_voto(
            _voto("U1", "H2", "B", "NO_INSTITUCIONALIZABLE_EN_ALCANCE_OFERTA"))
        assert circuito.hay_discrepancia("U1") is True
        a = circuito.adjudicar(
            unidad_id="U1", evaluador_id="H3",
            categoria="INSTITUCIONALIZABLE_EN_ALCANCE_OFERTA",
            justificacion="Prevalece la evidencia de oferta",
            regla_aplicada="R-ADJ-01")
        assert a.categoria == "INSTITUCIONALIZABLE_EN_ALCANCE_OFERTA"

    def test_no_se_adjudica_sin_discrepancia_salvo_declaracion(self, circuito):
        circuito.registrar_voto(_voto("U1", "H1", "A", "INDETERMINADO"))
        circuito.registrar_voto(_voto("U1", "H2", "B", "INDETERMINADO"))
        with pytest.raises(ViolacionDeProtocolo):
            circuito.adjudicar(unidad_id="U1", evaluador_id="H3",
                               categoria="INDETERMINADO", justificacion="x")
        a = circuito.adjudicar(
            unidad_id="U1", evaluador_id="H3", categoria="INDETERMINADO",
            justificacion="Verificación de control", forzar_sin_discrepancia=True,
            ambito="prueba_tecnica")
        assert a.categoria == "INDETERMINADO"

    def test_no_se_adjudica_dos_veces_en_el_benchmark(self, circuito):
        circuito.registrar_voto(
            _voto("U1", "H1", "A", "INSTITUCIONALIZABLE_EN_ALCANCE_OFERTA"))
        circuito.registrar_voto(
            _voto("U1", "H2", "B", "NO_INSTITUCIONALIZABLE_EN_ALCANCE_OFERTA"))
        circuito.adjudicar(unidad_id="U1", evaluador_id="H3",
                           categoria="INDETERMINADO", justificacion="x")
        with pytest.raises(ViolacionDeProtocolo) as exc:
            circuito.adjudicar(unidad_id="U1", evaluador_id="H3",
                               categoria="INDETERMINADO", justificacion="y")
        assert "Ya existe una adjudicación" in str(exc.value)

    def test_una_abstencion_no_lleva_categoria(self, circuito):
        with pytest.raises(ViolacionDeProtocolo) as exc:
            circuito.registrar_voto(
                _voto("U1", "H1", "A", "INDETERMINADO", es_abstencion=True))
        assert "abstención" in str(exc.value)

    def test_no_verificable_no_lleva_categoria(self, circuito):
        with pytest.raises(ViolacionDeProtocolo):
            circuito.registrar_voto(
                _voto("U1", "H1", "A", "INDETERMINADO",
                      estado_verificacion="NO_VERIFICABLE"))

    def test_la_categoria_cinco_exige_evidencia_de_uso(self, circuito):
        with pytest.raises(ViolacionDeProtocolo) as exc:
            circuito.registrar_voto(
                _voto("U1", "H1", "A", "INSTITUCIONALIZADO_VERIFICADO"))
        assert "uso real" in str(exc.value)

    def test_la_regla_de_la_categoria_cinco_vive_en_la_entidad(self):
        """Regresión: construir un Voto directamente debe seguir bloqueando.

        El defecto original tenía la comprobación en el circuito, de modo que
        cualquier otra vía de construcción —como la capa de servicio— la
        eludía. La regla debe estar en la entidad.
        """
        with pytest.raises(ViolacionDeProtocolo) as exc:
            Voto(
                evaluacion_id="EV-X", unidad_id="U1", evaluador_id="H1",
                rol="A", categoria="INSTITUCIONALIZADO_VERIFICADO",
                justificacion="parece que sí",
            )
        assert "uso real" in str(exc.value)

    def test_la_entidad_acepta_la_categoria_cinco_con_evidencia(self):
        v = Voto(
            evaluacion_id="EV-Y", unidad_id="U1", evaluador_id="H1", rol="A",
            categoria="INSTITUCIONALIZADO_VERIFICADO",
            justificacion="Resolución verificada",
            evidencias_citadas=["Resolución 123 de 2026"],
        )
        assert v.categoria == "INSTITUCIONALIZADO_VERIFICADO"

    def test_la_categoria_cinco_se_acepta_con_evidencia(self, circuito):
        v = circuito.registrar_voto(
            _voto("U1", "H1", "A", "INSTITUCIONALIZADO_VERIFICADO",
                  evidencias_citadas=["Resolución 123 de 2026"]))
        assert v.categoria == "INSTITUCIONALIZADO_VERIFICADO"

    def test_la_confianza_debe_estar_en_rango(self, circuito):
        with pytest.raises(ViolacionDeProtocolo):
            circuito.registrar_voto(
                _voto("U1", "H1", "A", "INDETERMINADO", confianza_declarada=1.5))

    def test_la_referencia_distingue_acuerdo_de_adjudicacion(self, circuito):
        circuito.registrar_voto(_voto("U1", "H1", "A", "INDETERMINADO"))
        circuito.registrar_voto(_voto("U1", "H2", "B", "INDETERMINADO"))
        assert circuito.referencia_adjudicada("U1")[1] == "acuerdo_A_B"
        circuito.registrar_voto(
            _voto("U2", "H1", "A", "INSTITUCIONALIZABLE_EN_ALCANCE_OFERTA"))
        circuito.registrar_voto(
            _voto("U2", "H2", "B", "NO_INSTITUCIONALIZABLE_EN_ALCANCE_OFERTA"))
        circuito.adjudicar(unidad_id="U2", evaluador_id="H3",
                           categoria="INDETERMINADO", justificacion="x")
        assert circuito.referencia_adjudicada("U2")[1] == "adjudicacion"

    def test_sin_votos_no_hay_referencia(self, circuito):
        assert circuito.referencia_adjudicada("U9") == (None, "sin_referencia")

    def test_sin_humanos_reales_no_hay_validacion_humana(self):
        c = CircuitoHumano()
        c.registrar_evaluador(Evaluador("S1", "humano_simulado", "A"))
        c.registrar_voto(_voto("U1", "S1", "A", "INDETERMINADO"))
        d = c.puede_declarar_validacion_humana()
        assert d["permitido"] is False
        assert d["n_evaluadores_humanos_reales"] == 0
        assert "NO cuentan" in d["motivo"] or "no cuentan" in d["motivo"].lower()
        assert d["advertencia"] is not None

    def test_con_humanos_reales_si_se_puede_declarar(self):
        c = CircuitoHumano()
        c.registrar_evaluador(Evaluador("H1", "humano_real", "A"))
        c.registrar_voto(_voto("U1", "H1", "A", "INDETERMINADO"))
        assert c.puede_declarar_validacion_humana()["permitido"] is True

    def test_un_evaluador_inactivo_no_puede_votar(self, circuito):
        circuito.registrar_evaluador(Evaluador("H9", "humano_real", "A", activo=False))
        with pytest.raises(ViolacionDeProtocolo):
            circuito.registrar_voto(_voto("U1", "H9", "A", "INDETERMINADO"))

    def test_tipo_de_evaluador_invalido_es_rechazado(self):
        with pytest.raises(ViolacionDeProtocolo):
            Evaluador("X", "tipo_inventado")


# ===========================================================================
# Circuito agéntico
# ===========================================================================


class TestCircuitoAgentico:
    def test_rechaza_la_referencia_como_entrada(self):
        """Regla 8 y RF-076: la referencia no puede ser entrada del agente."""
        r = verificar_entradas_agente(
            {"evidencia": "x", "categoria_referencia": "POS"})
        assert r["limpio"] is False
        assert "categoria_referencia" in r["campos_filtrados"]
        assert "circularidad" in r["motivo"]

    def test_acepta_entradas_limpias(self):
        assert verificar_entradas_agente({"evidencia": "x"})["limpio"] is True

    def test_todos_los_campos_prohibidos_son_detectados(self):
        for campo in CAMPOS_PROHIBIDOS_AL_AGENTE:
            r = verificar_entradas_agente({campo: "valor"})
            assert r["limpio"] is False, f"{campo} no fue detectado"

    def test_no_ejecuta_si_la_entrada_trae_la_referencia(self):
        c = CircuitoAgentico("RUN-1", "agentico")
        r = c.ejecutar_unidad(
            unidad_id="U1",
            entradas={"evidencia": "x", "categoria_referencia": "POS"},
            fases=[])
        assert r.error is not None
        assert r.p_raw is None

    def test_ejecuta_y_agrega_señales(self):
        c = CircuitoAgentico("RUN-1", "agentico")
        r = c.ejecutar_unidad(
            unidad_id="U1", entradas={"evidencia": "x"},
            fases=[ResultadoFase("F1", "A1", 0.6),
                   ResultadoFase("F2", "A2", 0.8)])
        assert r.p_raw == pytest.approx(0.7)

    def test_registra_las_versiones_usadas(self):
        """RF-027: versión de modelo, prompt, skill y herramienta."""
        c = CircuitoAgentico("RUN-1", "agentico")
        c.registrar_versiones({"modelo": "sim-1", "prompt_sha": "abc"})
        r = c.ejecutar_unidad(unidad_id="U1", entradas={}, fases=[
            ResultadoFase("F1", "A1", 0.5)])
        assert r.versiones_usadas["modelo"] == "sim-1"

    def test_el_resumen_reporta_errores_y_tiempos(self):
        c = CircuitoAgentico("RUN-1", "agentico")
        c.ejecutar_unidad(unidad_id="U1", entradas={}, fases=[
            ResultadoFase("F1", "A1", 0.5, tiempo_segundos=0.1)])
        c.ejecutar_unidad(unidad_id="U2", entradas={},
                          fases=[ResultadoFase("F1", "A1", None, error="fallo")])
        s = c.resumen()
        assert s["n_unidades"] == 2
        assert s["n_errores"] == 1
        assert s["tiempo_total_segundos"] == pytest.approx(0.1)

    def test_sin_señales_no_produce_probabilidad(self):
        c = CircuitoAgentico("RUN-1", "agentico")
        r = c.ejecutar_unidad(unidad_id="U1", entradas={}, fases=[])
        assert r.p_raw is None


class TestHuellaDeEjecucion:
    def test_la_huella_es_reproducible(self):
        args = dict(configuracion={"a": 1}, versiones={"m": "1"},
                    semilla=5, unidad_ids=["u2", "u1"])
        assert huella_ejecucion(**args) == huella_ejecucion(**args)

    def test_la_huella_no_depende_del_orden_de_unidades(self):
        a = huella_ejecucion(configuracion={}, versiones={}, semilla=1,
                             unidad_ids=["a", "b"])
        b = huella_ejecucion(configuracion={}, versiones={}, semilla=1,
                             unidad_ids=["b", "a"])
        assert a == b

    def test_la_huella_cambia_con_la_semilla(self):
        a = huella_ejecucion(configuracion={}, versiones={}, semilla=1,
                             unidad_ids=["a"])
        b = huella_ejecucion(configuracion={}, versiones={}, semilla=2,
                             unidad_ids=["a"])
        assert a != b

    def test_la_huella_cambia_con_la_configuracion(self):
        a = huella_ejecucion(configuracion={"c": 1}, versiones={}, semilla=1,
                             unidad_ids=["a"])
        b = huella_ejecucion(configuracion={"c": 2}, versiones={}, semilla=1,
                             unidad_ids=["a"])
        assert a != b
