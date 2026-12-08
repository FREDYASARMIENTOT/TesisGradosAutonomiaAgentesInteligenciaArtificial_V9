"""Pruebas de fases, reglas, subagentes, evaluación humana y artefactos.

Estas pruebas cubren las capacidades que se conectaron a la API después de la
primera verificación, cuando se detectó que varias entidades del modelo de datos
existían pero eran inalcanzables desde la interfaz.
"""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

RAIZ = Path(__file__).resolve().parents[2]


@pytest.fixture()
def cliente(tmp_path, _app_importada):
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
    cliente.post("/api/proyectos", json={
        "proyecto_id": "P1", "nombre": "Proyecto", "modo_datos": "SYNTHETIC_ONLY"})
    cliente.post("/api/experimentos", json={
        "experimento_id": "E1", "proyecto_id": "P1", "nombre": "Exp",
        "objetivo": "Comparar flujos", "claves_bloqueo": ["asignatura"]})
    return cliente


# ===========================================================================
# MOD-05 — Fases
# ===========================================================================


class TestFases:
    def test_crea_una_fase_dinamica(self, base):
        r = base.post("/api/experimentos/E1/fases", json={
            "fase_id": "F1", "nombre": "Delimitar", "orden": 1,
            "proposito": "Identificar el objeto", "ejecutor": "agente",
            "salidas": ["objeto", "alcance"]})
        assert r.status_code == 200
        assert r.json()["orden"] == 1
        assert r.json()["ejecutor"] == "agente"

    def test_las_fases_no_estan_fijas_en_el_codigo(self, base):
        """RF-041: la cantidad, el orden y el nombre son configurables."""
        for i, nombre in enumerate(["Alfa", "Beta", "Gamma", "Delta", "Épsilon"]):
            base.post("/api/experimentos/E1/fases", json={
                "fase_id": f"F{i}", "nombre": nombre, "orden": i})
        fases = base.get("/api/experimentos/E1/fases").json()
        assert len(fases) == 5
        assert [f["nombre"] for f in fases] == [
            "Alfa", "Beta", "Gamma", "Delta", "Épsilon"]

    def test_rechaza_fase_duplicada(self, base):
        base.post("/api/experimentos/E1/fases", json={"fase_id": "F1"})
        r = base.post("/api/experimentos/E1/fases", json={"fase_id": "F1"})
        assert r.status_code == 400

    def test_rechaza_ejecutor_invalido(self, base):
        r = base.post("/api/experimentos/E1/fases", json={
            "fase_id": "F1", "ejecutor": "robot"})
        assert r.status_code == 422

    def test_no_se_añaden_fases_a_un_experimento_congelado(self, base):
        from app.backend import main as M
        from app.backend.database import sesion
        from app.backend.db_models import Experimento

        with sesion(M.motor) as s:
            s.get(Experimento, "E1").estado = "CONGELADO"
        r = base.post("/api/experimentos/E1/fases", json={"fase_id": "F1"})
        assert r.status_code == 409


# ===========================================================================
# MOD-06 — Reglas
# ===========================================================================


class TestReglas:
    def test_crea_una_regla_con_hash(self, base):
        r = base.post("/api/experimentos/E1/reglas", json={
            "regla_id": "R-UMBRAL", "nombre": "Decisión por umbral",
            "ambito": "flujo", "precedencia": 10,
            "condicion": {"campo": "p_declarada", "operador": ">=", "valor": 0.5},
            "accion": {"resultado": "POSITIVO"}})
        assert r.status_code == 200
        assert len(r.json()["hash_contenido"]) == 64

    def test_la_precedencia_ordena_las_reglas(self, base):
        for i, prec in enumerate([1, 30, 15]):
            base.post("/api/experimentos/E1/reglas", json={
                "regla_id": f"R{i}", "precedencia": prec})
        reglas = base.get("/api/experimentos/E1/reglas").json()
        assert [r["precedencia"] for r in reglas] == [30, 15, 1]

    def test_rechaza_regla_duplicada_en_la_misma_version(self, base):
        base.post("/api/experimentos/E1/reglas", json={"regla_id": "R1"})
        r = base.post("/api/experimentos/E1/reglas", json={"regla_id": "R1"})
        assert r.status_code == 400

    def test_una_version_nueva_si_se_acepta(self, base):
        base.post("/api/experimentos/E1/reglas", json={
            "regla_id": "R1", "version": "1.0.0"})
        r = base.post("/api/experimentos/E1/reglas", json={
            "regla_id": "R1", "version": "2.0.0"})
        assert r.status_code == 200

    def test_no_se_añaden_reglas_a_un_experimento_congelado(self, base):
        from app.backend import main as M
        from app.backend.database import sesion
        from app.backend.db_models import Experimento

        with sesion(M.motor) as s:
            s.get(Experimento, "E1").estado = "CONGELADO"
        r = base.post("/api/experimentos/E1/reglas", json={"regla_id": "R1"})
        assert r.status_code == 409


# ===========================================================================
# MOD-03 — Subagentes
# ===========================================================================


class TestSubagentes:
    def test_exige_un_coordinador_existente(self, base):
        """RF-024: un subagente sin coordinador registrado no tiene jerarquía."""
        r = base.post("/api/proyectos/P1/subagentes", json={
            "subagente_id": "S1", "agente_coordinador": "NO-EXISTE"})
        assert r.status_code == 400
        assert "coordinador" in r.json()["detail"]

    def test_crea_subagente_con_coordinador(self, base):
        from app.backend import main as M
        from app.backend.database import sesion
        from app.backend.db_models import AgenteORM

        with sesion(M.motor) as s:
            s.add(AgenteORM(proyecto_id="P1", agente_id="COORD", version="1.0.0",
                            nombre="Coordinador"))
        r = base.post("/api/proyectos/P1/subagentes", json={
            "subagente_id": "S1", "agente_coordinador": "COORD",
            "skills": ["skill-f1"], "salidas": ["senal_f1"]})
        assert r.status_code == 200
        assert r.json()["agente_coordinador"] == "COORD"


# ===========================================================================
# MOD-07 — Evaluación humana
# ===========================================================================


class TestEvaluacionHumanaAPI:
    @pytest.fixture()
    def con_evaluadores(self, base):
        for eid, tipo, rol in (("H1", "humano_real", "A"),
                               ("H2", "humano_real", "B"),
                               ("H3", "humano_real", "C")):
            base.post("/api/proyectos/P1/evaluadores", json={
                "evaluador_id": eid, "tipo": tipo, "rol": rol})
        base.post("/api/experimentos/E1/unidades/sinteticas",
                  json={"n_unidades": 30, "semilla": 1})
        return base

    def _unidad(self, cliente, indice=0):
        return f"E1:SYN-U{indice:05d}"

    def test_registra_un_voto(self, con_evaluadores):
        r = con_evaluadores.post("/api/experimentos/E1/votos", json={
            "unidad_id": self._unidad(con_evaluadores),
            "evaluador_id": "H1", "rol": "A",
            "categoria": "INSTITUCIONALIZABLE_EN_ALCANCE_OFERTA",
            "justificacion": "Evidencia de oferta"})
        assert r.status_code == 200
        assert r.json()["tipo_evaluador"] == "humano_real"

    def test_rechaza_evaluador_no_registrado(self, con_evaluadores):
        r = con_evaluadores.post("/api/experimentos/E1/votos", json={
            "unidad_id": self._unidad(con_evaluadores),
            "evaluador_id": "FANTASMA", "rol": "A",
            "categoria": "INDETERMINADO"})
        assert r.status_code == 422
        assert "no está registrado" in r.json()["detail"]

    def test_rechaza_rol_que_no_corresponde_al_evaluador(self, con_evaluadores):
        r = con_evaluadores.post("/api/experimentos/E1/votos", json={
            "unidad_id": self._unidad(con_evaluadores),
            "evaluador_id": "H1", "rol": "C", "categoria": "INDETERMINADO"})
        assert r.status_code == 422

    def test_rechaza_voto_duplicado(self, con_evaluadores):
        u = self._unidad(con_evaluadores)
        cuerpo = {"unidad_id": u, "evaluador_id": "H1", "rol": "A",
                  "categoria": "INDETERMINADO"}
        assert con_evaluadores.post("/api/experimentos/E1/votos",
                                    json=cuerpo).status_code == 200
        r = con_evaluadores.post("/api/experimentos/E1/votos", json=cuerpo)
        assert r.status_code == 422
        assert "inmutables" in r.json()["detail"]

    def test_la_categoria_cinco_exige_evidencia_en_la_api(self, con_evaluadores):
        """Regresión: la regla debe aplicar por la vía de la API."""
        r = con_evaluadores.post("/api/experimentos/E1/votos", json={
            "unidad_id": self._unidad(con_evaluadores),
            "evaluador_id": "H1", "rol": "A",
            "categoria": "INSTITUCIONALIZADO_VERIFICADO"})
        assert r.status_code == 422
        assert "uso real" in r.json()["detail"]

    def test_abstencion_sin_categoria(self, con_evaluadores):
        r = con_evaluadores.post("/api/experimentos/E1/votos", json={
            "unidad_id": self._unidad(con_evaluadores),
            "evaluador_id": "H1", "rol": "A", "es_abstencion": True})
        assert r.status_code == 200
        assert r.json()["es_abstencion"] is True

    def test_detecta_discrepancia_entre_a_y_b(self, con_evaluadores):
        u = self._unidad(con_evaluadores)
        con_evaluadores.post("/api/experimentos/E1/votos", json={
            "unidad_id": u, "evaluador_id": "H1", "rol": "A",
            "categoria": "INSTITUCIONALIZABLE_EN_ALCANCE_OFERTA"})
        con_evaluadores.post("/api/experimentos/E1/votos", json={
            "unidad_id": u, "evaluador_id": "H2", "rol": "B",
            "categoria": "NO_INSTITUCIONALIZABLE_EN_ALCANCE_OFERTA"})
        r = con_evaluadores.get(f"/api/experimentos/E1/unidades/{u}/votos")
        assert r.json()["hay_discrepancia"] is True

    def test_el_adjudicador_no_interviene_sin_los_dos_votos(self, con_evaluadores):
        u = self._unidad(con_evaluadores)
        con_evaluadores.post("/api/experimentos/E1/votos", json={
            "unidad_id": u, "evaluador_id": "H1", "rol": "A",
            "categoria": "INSTITUCIONALIZABLE_EN_ALCANCE_OFERTA"})
        r = con_evaluadores.post("/api/experimentos/E1/adjudicaciones", json={
            "unidad_id": u, "evaluador_id": "H3",
            "categoria": "INDETERMINADO", "justificacion": "x"})
        assert r.status_code == 422
        assert "antes de que existan" in r.json()["detail"]

    def test_adjudica_tras_la_discrepancia(self, con_evaluadores):
        u = self._unidad(con_evaluadores)
        con_evaluadores.post("/api/experimentos/E1/votos", json={
            "unidad_id": u, "evaluador_id": "H1", "rol": "A",
            "categoria": "INSTITUCIONALIZABLE_EN_ALCANCE_OFERTA"})
        con_evaluadores.post("/api/experimentos/E1/votos", json={
            "unidad_id": u, "evaluador_id": "H2", "rol": "B",
            "categoria": "NO_INSTITUCIONALIZABLE_EN_ALCANCE_OFERTA"})
        r = con_evaluadores.post("/api/experimentos/E1/adjudicaciones", json={
            "unidad_id": u, "evaluador_id": "H3",
            "categoria": "INSTITUCIONALIZABLE_EN_ALCANCE_OFERTA",
            "justificacion": "Prevalece la evidencia de oferta"})
        assert r.status_code == 200
        assert r.json()["categoria"] == "INSTITUCIONALIZABLE_EN_ALCANCE_OFERTA"

    def test_no_adjudica_dos_veces(self, con_evaluadores):
        u = self._unidad(con_evaluadores)
        con_evaluadores.post("/api/experimentos/E1/votos", json={
            "unidad_id": u, "evaluador_id": "H1", "rol": "A",
            "categoria": "INSTITUCIONALIZABLE_EN_ALCANCE_OFERTA"})
        con_evaluadores.post("/api/experimentos/E1/votos", json={
            "unidad_id": u, "evaluador_id": "H2", "rol": "B",
            "categoria": "NO_INSTITUCIONALIZABLE_EN_ALCANCE_OFERTA"})
        cuerpo = {"unidad_id": u, "evaluador_id": "H3",
                  "categoria": "INDETERMINADO", "justificacion": "x"}
        assert con_evaluadores.post("/api/experimentos/E1/adjudicaciones",
                                    json=cuerpo).status_code == 200
        r = con_evaluadores.post("/api/experimentos/E1/adjudicaciones", json=cuerpo)
        assert r.status_code == 422

    def test_validacion_humana_sin_votos_no_se_permite(self, con_evaluadores):
        r = con_evaluadores.get("/api/experimentos/E1/validacion-humana")
        assert r.json()["permitido"] is False
        assert r.json()["n_evaluadores_humanos_reales"] == 3
        assert "NO cuentan" in r.json()["motivo"]

    def test_con_votos_reales_si_se_permite(self, con_evaluadores):
        con_evaluadores.post("/api/experimentos/E1/votos", json={
            "unidad_id": self._unidad(con_evaluadores),
            "evaluador_id": "H1", "rol": "A", "categoria": "INDETERMINADO"})
        assert con_evaluadores.get(
            "/api/experimentos/E1/validacion-humana").json()["permitido"] is True

    def test_solo_evaluadores_simulados_no_habilita_validacion(self, base):
        """Regla 6: los votos simulados nunca cuentan como validación humana."""
        base.post("/api/proyectos/P1/evaluadores", json={
            "evaluador_id": "S1", "tipo": "humano_simulado", "rol": "A"})
        base.post("/api/experimentos/E1/unidades/sinteticas",
                  json={"n_unidades": 10, "semilla": 1})
        base.post("/api/experimentos/E1/votos", json={
            "unidad_id": "E1:SYN-U00000", "evaluador_id": "S1", "rol": "A",
            "categoria": "INDETERMINADO"})
        v = base.get("/api/experimentos/E1/validacion-humana").json()
        assert v["permitido"] is False
        assert v["n_evaluadores_humanos_reales"] == 0
        assert v["advertencia"] is not None


# ===========================================================================
# MOD-02 — Fuentes y evidencias
# ===========================================================================


class TestFuentesYEvidencias:
    def test_registra_una_fuente_de_solo_lectura(self, base):
        r = base.post("/api/proyectos/P1/fuentes", json={
            "fuente_id": "FU1", "nombre": "Oferta 2026-1S", "formato": "xlsx",
            "nivel_sensibilidad": "sintetico", "hash_sha256": "a" * 64})
        assert r.status_code == 200
        # RF-018 y RF-121: la fuente original nunca se modifica.
        assert r.json()["solo_lectura"] is True

    def test_rechaza_fuente_duplicada(self, base):
        base.post("/api/proyectos/P1/fuentes", json={
            "fuente_id": "FU1", "nombre": "F"})
        r = base.post("/api/proyectos/P1/fuentes", json={
            "fuente_id": "FU1", "nombre": "F"})
        assert r.status_code == 400

    def test_rechaza_nivel_de_sensibilidad_invalido(self, base):
        r = base.post("/api/proyectos/P1/fuentes", json={
            "fuente_id": "FU1", "nombre": "F", "nivel_sensibilidad": "inventado"})
        assert r.status_code == 422

    def test_lista_las_fuentes(self, base):
        for i in range(3):
            base.post("/api/proyectos/P1/fuentes", json={
                "fuente_id": f"FU{i}", "nombre": f"Fuente {i}"})
        assert len(base.get("/api/proyectos/P1/fuentes").json()) == 3

    def test_registra_evidencia_sobre_una_unidad(self, base):
        base.post("/api/experimentos/E1/unidades/sinteticas",
                  json={"n_unidades": 10, "semilla": 1})
        r = base.post("/api/experimentos/E1/evidencias", json={
            "evidencia_id": "EV1", "unidad_id": "E1:SYN-U00000",
            "tipo": "documento", "contenido": "Resolución de registro"})
        assert r.status_code == 200
        assert r.json()["visible_para_agentes"] is True

    def test_rechaza_evidencia_de_unidad_inexistente(self, base):
        r = base.post("/api/experimentos/E1/evidencias", json={
            "evidencia_id": "EV1", "unidad_id": "NO-EXISTE"})
        assert r.status_code == 400


# ===========================================================================
# MOD-13 — Artefactos y trazabilidad
# ===========================================================================


class TestArtefactos:
    def test_registra_un_artefacto_limpio(self, base, tmp_path):
        archivo = tmp_path / "informe.txt"
        archivo.write_text("auc_roc 0.72\ncobertura 0.44", encoding="utf-8")
        r = base.post(
            f"/api/experimentos/E1/artefactos?ruta={archivo}&tipo=informe",
            json={})
        assert r.status_code == 200
        assert len(r.json()["hash_sha256"]) == 64
        assert r.json()["verificado_privacidad"] is True

    def test_bloquea_artefacto_con_correo(self, base, tmp_path):
        archivo = tmp_path / "fuga.txt"
        archivo.write_text("contacto: ana@universidad.edu.co", encoding="utf-8")
        r = base.post(f"/api/experimentos/E1/artefactos?ruta={archivo}", json={})
        assert r.status_code == 422
        assert "datos personales" in r.json()["detail"]

    def test_bloquea_artefacto_con_documento(self, base, tmp_path):
        archivo = tmp_path / "cedula.txt"
        archivo.write_text("documento: 1013259111", encoding="utf-8")
        r = base.post(f"/api/experimentos/E1/artefactos?ruta={archivo}", json={})
        assert r.status_code == 422

    def test_bloquea_artefacto_tabular_con_nombre(self, base, tmp_path):
        """Un volcado con encabezado y nombres también debe bloquearse."""
        archivo = tmp_path / "tabla.csv"
        archivo.write_text(
            "nombre_estudiante,nota\nMARIA ALEJANDRA GALVIS CASTRO,4.5",
            encoding="utf-8")
        r = base.post(f"/api/experimentos/E1/artefactos?ruta={archivo}", json={})
        assert r.status_code == 422

    def test_rechaza_ruta_inexistente(self, base, tmp_path):
        r = base.post(
            f"/api/experimentos/E1/artefactos?ruta={tmp_path}/no-existe.txt",
            json={})
        assert r.status_code == 400

    def test_verifica_la_integridad_de_los_hashes(self, base, tmp_path):
        archivo = tmp_path / "doc.txt"
        archivo.write_text("contenido original", encoding="utf-8")
        base.post(f"/api/experimentos/E1/artefactos?ruta={archivo}", json={})
        assert base.get(
            "/api/experimentos/E1/artefactos/verificar").json()["integridad"] is True
        # Se altera el archivo después de registrarlo.
        archivo.write_text("contenido ALTERADO", encoding="utf-8")
        r = base.get("/api/experimentos/E1/artefactos/verificar").json()
        assert r["integridad"] is False
        assert r["veredicto"] == "NO_CUMPLE"
        assert "cambió" in r["problemas"][0]["motivo"]

    def test_detecta_artefacto_eliminado(self, base, tmp_path):
        archivo = tmp_path / "temporal.txt"
        archivo.write_text("dato", encoding="utf-8")
        base.post(f"/api/experimentos/E1/artefactos?ruta={archivo}", json={})
        archivo.unlink()
        r = base.get("/api/experimentos/E1/artefactos/verificar").json()
        assert r["integridad"] is False
        assert "no existe" in r["problemas"][0]["motivo"]


# ===========================================================================
# Migración de esquema
# ===========================================================================


class TestMigracionDeEsquema:
    """Cubre el defecto que impedía crear experimentos en una base preexistente.

    ``create_all`` no altera tablas ya creadas. Una base anterior a la columna
    ``evaluacion.rol`` hacía fallar las escrituras con un error opaco mientras
    las pruebas —que usan bases nuevas— seguían pasando. Estas pruebas
    reproducen ese escenario.
    """

    def test_detecta_y_aplica_las_columnas_faltantes(self, tmp_path):
        import sqlite3
        from app.backend import database as mod_db
        from app.backend.migraciones import aplicar_migraciones, verificar_esquema

        ruta = tmp_path / "vieja.db"
        # Se simula una base antigua: tabla `evaluacion` sin la columna `rol`.
        con = sqlite3.connect(ruta)
        con.execute(
            "CREATE TABLE evaluacion ("
            "evaluacion_id TEXT PRIMARY KEY, experimento_id TEXT, "
            "unidad_id TEXT, evaluador_id TEXT, tipo_evaluador TEXT)"
        )
        con.execute("INSERT INTO evaluacion VALUES ('E1','X','U','H','humano_real')")
        con.commit()
        con.close()

        motor = mod_db.crear_motor(ruta)
        assert verificar_esquema(motor)["columnas_faltantes"] > 0
        informe = aplicar_migraciones(motor)
        assert informe["veredicto"] == "PASA"
        assert any(a["columna"] == "rol" for a in informe["aplicadas"])
        assert verificar_esquema(motor)["columnas_faltantes"] == 0
        motor.dispose()

    def test_la_migracion_es_idempotente(self, bd_temporal):
        from app.backend.migraciones import aplicar_migraciones

        primera = aplicar_migraciones(bd_temporal)
        segunda = aplicar_migraciones(bd_temporal)
        # En una base nueva el esquema ya está al día.
        assert primera["columnas_faltantes"] == 0
        assert segunda["columnas_faltantes"] == 0

    def test_conserva_las_filas_existentes(self, tmp_path):
        import sqlite3
        from app.backend import database as mod_db
        from app.backend.migraciones import aplicar_migraciones

        ruta = tmp_path / "con_datos.db"
        con = sqlite3.connect(ruta)
        con.execute(
            "CREATE TABLE evaluacion ("
            "evaluacion_id TEXT PRIMARY KEY, experimento_id TEXT, "
            "unidad_id TEXT, evaluador_id TEXT, tipo_evaluador TEXT)"
        )
        con.executemany(
            "INSERT INTO evaluacion VALUES (?,?,?,?,?)",
            [(f"E{i}", "X", "U", "H", "humano_real") for i in range(5)],
        )
        con.commit()
        con.close()

        motor = mod_db.crear_motor(ruta)
        aplicar_migraciones(motor)
        with motor.connect() as c:
            filas = c.exec_driver_sql("SELECT COUNT(*) FROM evaluacion").scalar()
            # La columna nueva toma el valor por defecto en las filas previas.
            roles = c.exec_driver_sql(
                "SELECT DISTINCT rol FROM evaluacion").fetchall()
        assert filas == 5, "La migración no debe perder filas"
        assert roles == [("A",)], "La columna nueva debe tener el valor por defecto"
        motor.dispose()

    def test_el_endpoint_de_salud_del_esquema_responde(self, cliente):
        r = cliente.get("/api/salud/esquema")
        assert r.status_code == 200
        assert r.json()["estado_actual"]["veredicto"] == "PASA"

    def test_una_base_al_dia_permite_crear_experimentos(self, cliente):
        """Regresión del síntoma: crear proyecto y experimento debe funcionar."""
        assert cliente.post("/api/proyectos", json={
            "proyecto_id": "PX", "nombre": "P"}).status_code == 200
        r = cliente.post("/api/experimentos", json={
            "experimento_id": "EX", "proyecto_id": "PX", "nombre": "E",
            "objetivo": "o"})
        assert r.status_code == 200, r.json()


# ===========================================================================
# MOD-12 — Persistencia del documento de tesis
# ===========================================================================


class TestPersistenciaTesis:
    def test_guarda_el_documento_con_sus_afirmaciones(self, base):
        r = base.post("/api/tesis/E1/construir?guardar=true", json={})
        assert r.status_code == 200
        guardado = r.json()["documento_guardado"]
        assert guardado["estado_titulo"] == "PROVISIONAL"

    def test_el_titulo_guardado_siempre_es_provisional(self, base):
        base.post("/api/tesis/E1/construir?guardar=true", json={})
        # Se construye con métricas para que haya más contenido.
        base.post("/api/experimentos/E1/unidades/sinteticas",
                  json={"n_unidades": 50, "semilla": 1})
        r = base.post("/api/tesis/E1/construir?guardar=true", json={})
        assert r.json()["estado_titulo"] == "PROVISIONAL"

    def test_sin_guardar_no_persiste(self, base):
        r = base.post("/api/tesis/E1/construir", json={})
        assert r.status_code == 200
        assert "documento_guardado" not in r.json()

    def test_registra_las_afirmaciones_sin_soporte(self, base):
        from app.backend import main as M
        from app.backend.database import sesion
        from sqlalchemy import select
        from app.backend.db_models import AfirmacionTesis

        base.post("/api/tesis/E1/construir?guardar=true", json={})
        with sesion(M.motor) as s:
            afirmaciones = list(s.execute(select(AfirmacionTesis)).scalars())
        assert afirmaciones
        sin_soporte = [
            a for a in afirmaciones if a.estado_soporte == "PENDIENTE_DE_SOPORTE"
        ]
        assert sin_soporte, "Debe haber al menos una afirmación pendiente"
