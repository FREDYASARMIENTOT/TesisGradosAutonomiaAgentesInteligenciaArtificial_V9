"""Pruebas de integración de la API y del ciclo de vida completo.

Se ejecutan contra la aplicación real mediante ``TestClient``, de modo que lo
probado es exactamente lo que se sirve por HTTP.
"""

from __future__ import annotations

import importlib
import sys
import tempfile
from pathlib import Path

import pytest

RAIZ = Path(__file__).resolve().parents[2]


@pytest.fixture()
def cliente(tmp_path, _app_importada):
    """Cliente HTTP con base de datos aislada por prueba.

    Estrategia: la aplicación se importa una sola vez por sesión (importarla es
    costoso) y cada prueba sustituye la fábrica de sesiones por una que apunta a
    un archivo nuevo. Así el aislamiento es total sin pagar el costo de
    reimportar FastAPI, SQLAlchemy y los motores en cada prueba.

    Sustituir la fábrica —y no el motor— es lo que hace que las 30 rutas ya
    construidas usen la base nueva sin volver a registrar nada.
    """
    from fastapi.testclient import TestClient
    from app.backend import database as mod_db

    motor = mod_db.crear_motor(tmp_path / "api.db")
    mod_db.crear_esquema(motor)
    _app_importada.motor = motor
    _app_importada._fabrica = mod_db.crear_fabrica(motor)

    def _sesion_aislada():
        with mod_db.sesion(motor, fabrica=_app_importada._fabrica) as s:
            yield s

    _app_importada.app.dependency_overrides[
        _app_importada.obtener_sesion
    ] = _sesion_aislada

    with TestClient(_app_importada.app) as c:
        yield c

    _app_importada.app.dependency_overrides.clear()
    motor.dispose()


@pytest.fixture()
def base(cliente):
    """Proyecto y experimento creados, listos para operar."""
    cliente.post("/api/proyectos", json={
        "proyecto_id": "P1", "nombre": "Proyecto de prueba",
        "modo_datos": "SYNTHETIC_ONLY",
    })
    cliente.post("/api/experimentos", json={
        "experimento_id": "E1", "proyecto_id": "P1", "nombre": "Experimento",
        "objetivo": "Comparar flujos",
        "claves_bloqueo": ["asignatura", "docente"],
    })
    return cliente


# ===========================================================================
# Sistema
# ===========================================================================


class TestSistema:
    def test_salud_responde(self, cliente):
        r = cliente.get("/api/salud")
        assert r.status_code == 200
        assert r.json()["estado"] == "operativa"

    def test_panel_inicial_vacio(self, cliente):
        r = cliente.get("/api/panel")
        assert r.status_code == 200
        assert r.json()["n_proyectos"] == 0
        assert r.json()["n_experimentos"] == 0

    def test_la_interfaz_web_se_sirve(self, cliente):
        r = cliente.get("/")
        assert r.status_code == 200
        assert "Plataforma de Validación Experimental" in r.text

    def test_el_esquema_openapi_esta_disponible(self, cliente):
        r = cliente.get("/openapi.json")
        assert r.status_code == 200
        assert len(r.json()["paths"]) > 15

    def test_los_estaticos_se_sirven(self, cliente):
        assert cliente.get("/estaticos/app.js").status_code == 200
        assert cliente.get("/estaticos/estilos.css").status_code == 200


# ===========================================================================
# Proyectos y experimentos
# ===========================================================================


class TestProyectos:
    def test_crear_y_listar(self, cliente):
        cliente.post("/api/proyectos", json={
            "proyecto_id": "P1", "nombre": "Proyecto"})
        r = cliente.get("/api/proyectos")
        assert r.status_code == 200
        assert [p["proyecto_id"] for p in r.json()] == ["P1"]

    def test_rechaza_identificador_duplicado(self, cliente):
        cuerpo = {"proyecto_id": "P1", "nombre": "Proyecto"}
        assert cliente.post("/api/proyectos", json=cuerpo).status_code == 200
        assert cliente.post("/api/proyectos", json=cuerpo).status_code == 400

    def test_rechaza_modo_real_sin_autorizacion(self, cliente):
        r = cliente.post("/api/proyectos", json={
            "proyecto_id": "P2", "nombre": "Real",
            "modo_datos": "REAL_AUTORIZADO",
            "autorizacion_datos_reales": False,
        })
        assert r.status_code == 422
        # El mensaje debe explicar la regla, no sólo señalar el campo.
        assert "autorizacion_datos_reales" in r.text

    def test_el_proyecto_por_defecto_es_sintetico(self, cliente):
        r = cliente.post("/api/proyectos", json={
            "proyecto_id": "P3", "nombre": "P"})
        assert r.json()["modo_datos"] == "SYNTHETIC_ONLY"


class TestExperimentos:
    def test_crear_experimento(self, base):
        r = base.get("/api/experimentos/E1/contexto")
        assert r.status_code == 200
        assert r.json()["objetivo"] == "Comparar flujos"

    def test_experimento_en_proyecto_inexistente_falla(self, cliente):
        r = cliente.post("/api/experimentos", json={
            "experimento_id": "E9", "proyecto_id": "NO-EXISTE", "nombre": "X"})
        assert r.status_code == 400

    def test_se_crean_las_cinco_categorias_del_protocolo(self, base):
        ctx = base.get("/api/experimentos/E1/contexto").json()
        assert ctx["n_categorias"] == 5

    def test_un_experimento_nuevo_esta_en_borrador(self, base):
        panel = base.get("/api/panel").json()
        assert panel["experimentos"][0]["estado"] == "BORRADOR"


# ===========================================================================
# Puertas de aceptación
# ===========================================================================


class TestPuertasDeAceptacion:
    def test_sin_objetivo_no_avanza(self, cliente):
        cliente.post("/api/proyectos", json={"proyecto_id": "P", "nombre": "P"})
        cliente.post("/api/experimentos", json={
            "experimento_id": "E", "proyecto_id": "P", "nombre": "Sin objetivo"})
        r = cliente.post("/api/experimentos/E/transicion",
                         json={"destino": "EN_CONFIGURACION"})
        assert r.status_code == 200
        assert r.json()["permitida"] is False
        codigos = {c["codigo"] for c in r.json()["condiciones"]}
        assert "G-01" in codigos

    def test_con_objetivo_si_avanza(self, base):
        r = base.post("/api/experimentos/E1/transicion",
                      json={"destino": "EN_CONFIGURACION"})
        assert r.json()["permitida"] is True

    def test_no_permite_saltos_ilegales(self, base):
        r = base.post("/api/experimentos/E1/transicion",
                      json={"destino": "CERRADO"})
        assert r.json()["permitida"] is False
        assert "máquina de estados" in r.json()["motivo"]

    def test_exige_particiones_para_aprobar_ejecucion(self, base):
        """Recorre el ciclo hasta EN_PILOTO y comprueba que G-07 falta."""
        base.post("/api/proyectos/P1/flujos/sembrar")
        base.post("/api/experimentos/E1/unidades/sinteticas",
                  json={"n_unidades": 600, "unidades_por_asignatura": 10,
                        "semilla": 20260103})
        base.post("/api/experimentos/E1/diseno",
                  json={"unidad_analisis": "UNIDAD_OFERTA_ACADEMICA"})
        for destino in ("EN_CONFIGURACION", "EN_REVISION_METODOLOGICA",
                        "APROBADO_PARA_PILOTO", "EN_PILOTO"):
            r = base.post("/api/experimentos/E1/transicion",
                          json={"destino": destino})
            assert r.json()["permitida"] is True, (
                f"No se pudo avanzar a {destino}: {r.json()}"
            )
        r = base.post("/api/experimentos/E1/transicion",
                      json={"destino": "APROBADO_PARA_EJECUCION"})
        assert r.json()["permitida"] is False
        incumplidas = {
            c["codigo"] for c in r.json()["condiciones"] if not c["cumple"]
        }
        # G-07 exige las cuatro particiones y aún no se han construido.
        assert "G-07" in incumplidas, r.json()["condiciones"]

    def test_sin_flujos_no_avanza_desde_configuracion(self, base):
        """G-04 exige al menos un flujo configurado."""
        base.post("/api/experimentos/E1/transicion",
                  json={"destino": "EN_CONFIGURACION"})
        base.post("/api/experimentos/E1/diseno",
                  json={"unidad_analisis": "UNIDAD_OFERTA_ACADEMICA"})
        r = base.post("/api/experimentos/E1/transicion",
                      json={"destino": "EN_REVISION_METODOLOGICA"})
        assert r.json()["permitida"] is False
        incumplidas = {
            c["codigo"] for c in r.json()["condiciones"] if not c["cumple"]
        }
        assert "G-04" in incumplidas

    def test_con_flujos_y_unidad_si_avanza(self, base):
        base.post("/api/proyectos/P1/flujos/sembrar")
        base.post("/api/experimentos/E1/transicion",
                  json={"destino": "EN_CONFIGURACION"})
        base.post("/api/experimentos/E1/diseno",
                  json={"unidad_analisis": "UNIDAD_OFERTA_ACADEMICA"})
        r = base.post("/api/experimentos/E1/transicion",
                      json={"destino": "EN_REVISION_METODOLOGICA"})
        assert r.json()["permitida"] is True, r.json()

    def test_la_configuracion_congelada_rechaza_cambios(self, base):
        """RF-030 y RF-054: sin cambios retroactivos."""
        from app.backend.db_models import Experimento
        from app.backend.database import sesion
        from app.backend import main as M

        with sesion(M.motor) as s:
            s.get(Experimento, "E1").estado = "CONGELADO"
        r = base.post("/api/experimentos/E1/diseno", json={"unidad_analisis": "X"})
        assert r.status_code == 409
        assert "inmutable" in r.json()["detail"]


# ===========================================================================
# Contenido
# ===========================================================================


class TestContenido:
    def test_genera_unidades_sinteticas(self, base):
        r = base.post("/api/experimentos/E1/unidades/sinteticas", json={
            "n_unidades": 200, "unidades_por_asignatura": 5, "semilla": 1})
        assert r.status_code == 200
        assert r.json()["n_unidades"] == 200

    def test_el_banco_honesto_declara_independencia(self, base):
        r = base.post("/api/experimentos/E1/unidades/sinteticas", json={
            "n_unidades": 600, "unidades_por_asignatura": 10, "semilla": 20260103})
        vg = r.json()["metricas_generacion"]["verificacion_generacion"]
        assert vg["cumple_independencia"] is True

    def test_el_banco_decidible_se_declara_como_tal(self, base):
        r = base.post("/api/experimentos/E1/unidades/sinteticas", json={
            "n_unidades": 300, "unidades_por_asignatura": 5, "semilla": 1,
            "generar_decidible": True})
        assert r.json()["decidible"] is True
        assert "DELIBERADAMENTE decidible" in (
            r.json()["metricas_generacion"]["advertencia"] or ""
        )

    def test_no_se_pueden_añadir_unidades_a_un_experimento_congelado(self, base):
        from app.backend.db_models import Experimento
        from app.backend.database import sesion
        from app.backend import main as M

        with sesion(M.motor) as s:
            s.get(Experimento, "E1").estado = "CONGELADO"
        r = base.post("/api/experimentos/E1/unidades/sinteticas",
                      json={"n_unidades": 50})
        assert r.status_code == 409

    def test_dos_experimentos_no_comparten_identificadores_de_unidad(self, cliente):
        """Regresión: los identificadores sintéticos colisionaban entre bancos."""
        cliente.post("/api/proyectos", json={"proyecto_id": "P", "nombre": "P"})
        for eid in ("EA", "EB"):
            cliente.post("/api/experimentos", json={
                "experimento_id": eid, "proyecto_id": "P", "nombre": eid,
                "objetivo": "o", "claves_bloqueo": ["asignatura"]})
            cliente.post(f"/api/experimentos/{eid}/unidades/sinteticas",
                         json={"n_unidades": 100, "semilla": 1})
        # Ambos deben conservar sus propias unidades.
        for eid in ("EA", "EB"):
            r = cliente.post(f"/api/experimentos/{eid}/particiones",
                             json={"claves_bloqueo": ["asignatura"]})
            assert r.status_code == 200, f"{eid}: {r.json()}"
            assert r.json()["metricas"]["n_unidades"] == 100


# ===========================================================================
# Flujos
# ===========================================================================


class TestFlujos:
    def test_siembra_los_cuatro_flujos(self, base):
        r = base.post("/api/proyectos/P1/flujos/sembrar")
        assert r.status_code == 200
        assert r.json()["n_creados"] == 4

    def test_los_flujos_son_idempotentes(self, base):
        base.post("/api/proyectos/P1/flujos/sembrar")
        r = base.post("/api/proyectos/P1/flujos/sembrar")
        assert r.json()["n_creados"] == 0

    def test_lista_los_flujos_con_su_hash(self, base):
        base.post("/api/proyectos/P1/flujos/sembrar")
        flujos = base.get("/api/proyectos/P1/flujos").json()
        assert len(flujos) == 4
        assert all(len(f["hash"]) == 16 for f in flujos)

    def test_ceguera_de_evaluadores_pasa(self, base):
        base.post("/api/proyectos/P1/flujos/sembrar")
        r = base.post("/api/flujos/FLUJO_A_HUMANO/ceguera",
                      json={"nodos_ciegos": ["n1", "n2"]})
        assert r.json()["cumple"] is True

    def test_ceguera_detecta_una_fuga_declarada(self, base):
        base.post("/api/proyectos/P1/flujos/sembrar")
        # El nodo de adjudicación no es ciego: puede ver ambos votos.
        r = base.post("/api/flujos/FLUJO_A_HUMANO/ceguera",
                      json={"nodos_ciegos": ["n4"],
                            "campos_prohibidos": ["voto_a", "voto_b"]})
        assert r.json()["cumple"] is False


# ===========================================================================
# Particiones, ejecución y congelación
# ===========================================================================


class TestParticionesYEjecucion:
    def test_particiona_sin_fuga(self, base):
        base.post("/api/experimentos/E1/unidades/sinteticas",
                  json={"n_unidades": 600, "unidades_por_asignatura": 10,
                        "semilla": 20260103})
        r = base.post("/api/experimentos/E1/particiones",
                      json={"claves_bloqueo": ["asignatura", "docente"]})
        assert r.status_code == 200
        m = r.json()["metricas"]
        assert m["peor_contaminacion"]["fraccion_maxima"] == 0.0
        assert len(m["por_particion"]) == 4

    def test_no_particiona_sin_unidades(self, base):
        r = base.post("/api/experimentos/E1/particiones",
                      json={"claves_bloqueo": ["asignatura"]})
        assert r.status_code == 400

    def test_ejecuta_un_flujo(self, base):
        base.post("/api/experimentos/E1/unidades/sinteticas",
                  json={"n_unidades": 200, "semilla": 1})
        r = base.post("/api/experimentos/E1/ejecutar",
                      json={"modalidad": "AGENTICO"})
        assert r.status_code == 200
        assert r.json()["n_predicciones"] == 200

    def test_registra_las_versiones_usadas(self, base):
        base.post("/api/experimentos/E1/unidades/sinteticas",
                  json={"n_unidades": 50, "semilla": 1})
        r = base.post("/api/experimentos/E1/ejecutar",
                      json={"modalidad": "HUMANO"})
        assert r.json()["resumen"]["versiones_usadas"]

    def test_congela_predicciones(self, base):
        base.post("/api/experimentos/E1/unidades/sinteticas",
                  json={"n_unidades": 100, "semilla": 1})
        run = base.post("/api/experimentos/E1/ejecutar",
                        json={"modalidad": "AGENTICO"}).json()["run_id"]
        r = base.post(f"/api/experimentos/E1/congelar?run_id={run}", json={})
        assert r.status_code == 200
        assert r.json()["n_predicciones"] == 100
        assert r.json()["hash_manifiesto"]

    def test_no_se_pueden_leer_etiquetas_sin_congelar(self, base):
        """RF-087: la congelación debe ocurrir primero."""
        r = base.post("/api/experimentos/E1/leer-etiquetas", json={})
        assert r.status_code == 409
        assert "congelar" in r.json()["detail"].lower()

    def test_tras_congelar_si_se_pueden_leer(self, base):
        base.post("/api/experimentos/E1/unidades/sinteticas",
                  json={"n_unidades": 100, "semilla": 1})
        run = base.post("/api/experimentos/E1/ejecutar",
                        json={"modalidad": "AGENTICO"}).json()["run_id"]
        base.post(f"/api/experimentos/E1/congelar?run_id={run}", json={})
        r = base.post("/api/experimentos/E1/leer-etiquetas", json={})
        assert r.json()["etiquetas_leidas"] is True

    def test_modalidad_desconocida_falla(self, base):
        base.post("/api/experimentos/E1/unidades/sinteticas",
                  json={"n_unidades": 50, "semilla": 1})
        r = base.post("/api/experimentos/E1/ejecutar",
                      json={"modalidad": "INVENTADA"})
        assert r.status_code == 400


# ===========================================================================
# Adversarial
# ===========================================================================


class TestAdversarialAPI:
    def test_decidibilidad_detecta_banco_decidible(self, cliente):
        n = 600
        r = cliente.post("/api/adversarial/decidibilidad", json={
            "firmas": [f"F{i % 150}" for i in range(n)],
            "clases": [f"C{(i % 150) % 3}" for i in range(n)],
        })
        assert r.json()["veredicto"] == "BLOQUEA"

    def test_circularidad_detecta_dependencia(self, cliente):
        r = cliente.post("/api/adversarial/circularidad", json={
            "clases": [f"C{i % 3}" for i in range(900)],
            "fenotipos": [f"F{i % 9}" for i in range(900)],
            "evidencias": [f"E{i % 40}" for i in range(900)],
        })
        assert r.json()["veredicto"] == "BLOQUEA"

    def test_permutacion_responde(self, cliente):
        r = cliente.post("/api/adversarial/permutacion", json={
            "probabilidades": [0.1 + 0.8 * (i % 10) / 10 for i in range(200)],
            "etiquetas": [1 if i % 10 > 6 else 0 for i in range(200)],
            "n_replicas": 150,
        })
        assert r.status_code == 200
        assert "auc_nulo_p95" in r.json()

    def test_informe_adversarial_bloquea_banco_decidible(self, base):
        base.post("/api/experimentos/E1/unidades/sinteticas", json={
            "n_unidades": 600, "unidades_por_asignatura": 10, "semilla": 1,
            "generar_decidible": True})
        r = base.get("/api/experimentos/E1/adversarial/informe")
        assert r.json()["veredicto"] == "BLOQUEA"
        assert r.json()["congelacion_permitida"] is False

    def test_informe_adversarial_aprueba_banco_honesto(self, base):
        base.post("/api/experimentos/E1/unidades/sinteticas", json={
            "n_unidades": 600, "unidades_por_asignatura": 10,
            "semilla": 20260103})
        r = base.get("/api/experimentos/E1/adversarial/informe")
        assert r.json()["congelacion_permitida"] is True, r.json()["hallazgos"]

    def test_privacidad_bloquea_datos_personales(self, cliente):
        r = cliente.post("/api/privacidad/verificar", json={
            "filas": [{"unidad_id": "U1",
                       "nombre_estudiante": "MARIA ALEJANDRA GALVIS CASTRO"}],
            "clasificacion": {"unidad_id": "identificadora",
                              "nombre_estudiante": "personal"},
        })
        assert r.json()["permitido"] is False

    def test_privacidad_permite_datos_seudonimizados(self, cliente):
        r = cliente.post("/api/privacidad/verificar", json={
            "filas": [{"unidad_id": "SYN-U1",
                       "nombre_estudiante": "[REDACTADO]"}],
            "clasificacion": {"unidad_id": "identificadora",
                              "nombre_estudiante": "personal"},
        })
        assert r.json()["permitido"] is True, r.json()


# ===========================================================================
# Estadística
# ===========================================================================


class TestEstadisticaAPI:
    @pytest.fixture()
    def con_datos(self, base):
        """Experimento con banco, particiones, ejecución y congelación."""
        base.post("/api/proyectos/P1/flujos/sembrar")
        base.post("/api/experimentos/E1/unidades/sinteticas",
                  json={"n_unidades": 600, "unidades_por_asignatura": 10,
                        "semilla": 20260103})
        base.post("/api/experimentos/E1/particiones",
                  json={"claves_bloqueo": ["asignatura", "docente"]})
        for modalidad in ("AGENTICO", "HUMANO"):
            base.post("/api/experimentos/E1/ejecutar",
                      json={"modalidad": modalidad})
        return base

    def test_calcula_metricas_con_cobertura(self, con_datos):
        r = con_datos.post("/api/estadistica/corp", json={
            "experimento_id": "E1", "particion": "TEST", "flujo": "AGENTICO",
            "n_replicas_bootstrap": 200})
        assert r.status_code == 200
        m = r.json()["metricas"]["auc_roc"]
        assert "cobertura" in m
        assert m["cobertura"]["n_total"] > 0

    def test_sin_datos_falla_explicando_por_que(self, base):
        r = base.post("/api/estadistica/corp", json={
            "experimento_id": "E1", "particion": "TEST"})
        assert r.status_code == 400
        assert "predicciones" in r.json()["detail"].lower()

    def test_compara_dos_flujos(self, con_datos):
        r = con_datos.post("/api/estadistica/comparar-flujos", json={
            "experimento_id": "E1", "flujo_a": "AGENTICO", "flujo_b": "HUMANO",
            "n_replicas": 200})
        assert r.status_code == 200
        assert r.json()["comparable"] is True
        assert "intervalo" in r.json()["diferencia_accuracy"]

    def test_comparacion_sin_unidades_comunes_no_declara_ganador(self, con_datos):
        r = con_datos.post("/api/estadistica/comparar-flujos", json={
            "experimento_id": "E1", "flujo_a": "AGENTICO",
            "flujo_b": "NO_EJECUTADO", "n_replicas": 200})
        assert r.json()["comparable"] is False
        assert "no permite declarar un ganador" in r.json()["conclusion"].lower()


# ===========================================================================
# Auditoría y tesis
# ===========================================================================


class TestAuditoriaYTesis:
    def test_la_cadena_de_auditoria_es_integra(self, base):
        base.post("/api/proyectos/P1/flujos/sembrar")
        r = base.get("/api/auditoria/verificar")
        assert r.json()["cadena_integra"] is True
        assert r.json()["n_eventos"] >= 2

    def test_registra_eventos_de_las_acciones_criticas(self, base):
        base.post("/api/experimentos/E1/unidades/sinteticas",
                  json={"n_unidades": 100, "semilla": 1})
        r = base.get("/api/auditoria/verificar")
        assert r.json()["n_eventos"] >= 3

    def test_construye_documento_de_tesis(self, base):
        r = base.post("/api/tesis/E1/construir", json={})
        assert r.status_code == 200
        assert r.json()["estado_titulo"] == "PROVISIONAL"
        assert "markdown" in r.json()

    def test_el_documento_no_inventa_bibliografia(self, base):
        cuerpo = base.post("/api/tesis/E1/construir", json={}).json()
        assert "PENDIENTE_DE_SOPORTE" in cuerpo["markdown"]
        assert "no genera referencias" in cuerpo["markdown"]

    def test_el_documento_declara_la_ausencia_de_humanos(self, base):
        cuerpo = base.post("/api/tesis/E1/construir", json={}).json()
        assert "evaluadores humanos reales" in cuerpo["markdown"]

    def test_propone_titulos_sin_declararlos_definitivos(self, base):
        cuerpo = base.post("/api/tesis/E1/construir", json={}).json()
        assert len(cuerpo["titulos_candidatos"]) >= 2
        assert cuerpo["estado_titulo"] == "PROVISIONAL"

    def test_el_documento_marca_el_banco_sintetico(self, base):
        base.post("/api/experimentos/E1/unidades/sinteticas",
                  json={"n_unidades": 100, "semilla": 1})
        cuerpo = base.post("/api/tesis/E1/construir", json={}).json()
        assert "sintétic" in cuerpo["markdown"].lower()
