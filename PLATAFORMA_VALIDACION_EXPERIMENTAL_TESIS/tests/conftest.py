"""Configuración de pytest y utilidades compartidas de prueba.

Aislamiento: cada prueba usa su propia base de datos temporal. El proyecto de
origen ejecutaba sus pruebas contra el directorio de trabajo y varias escribían
en disco, lo que impedía auditarlas sin alterar el estado (riesgo R9 del
reconocimiento técnico). Aquí ninguna prueba toca los datos de trabajo.
"""

from __future__ import annotations

import sys
import tempfile
import uuid
from pathlib import Path

import pytest

RAIZ = Path(__file__).resolve().parents[1]
if str(RAIZ) not in sys.path:
    sys.path.insert(0, str(RAIZ))


@pytest.fixture(scope="session")
def _app_importada():
    """Importa la aplicación UNA sola vez por sesión.

    Importar ``app.backend.main`` es costoso (SQLAlchemy, FastAPI, los motores)
    y recargarlo en cada prueba hacía la suite insostenible. Se importa una vez
    y cada prueba aísla su estado sustituyendo la fábrica de sesiones.
    """
    import os

    os.environ.setdefault("PLATAFORMA_BD", ":memory:")
    from app.backend import main as modulo_main

    return modulo_main


@pytest.fixture()
def cliente_api(tmp_path, _app_importada):
    """Cliente HTTP con base de datos aislada por prueba.

    Sustituye la fábrica de sesiones por una que apunta a un archivo nuevo. Así
    el aislamiento es total sin pagar el costo de reimportar FastAPI, SQLAlchemy
    y los motores en cada prueba.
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
def bd_temporal(monkeypatch):
    """Motor de base de datos aislado y efímero."""
    from app.backend import database

    tmp = Path(tempfile.mkdtemp(prefix="plataforma_test_"))
    motor = database.crear_motor(tmp / "test.db")
    database.crear_esquema(motor)
    yield motor
    motor.dispose()


@pytest.fixture()
def sesion_bd(bd_temporal):
    """Sesión transaccional sobre una base de datos aislada."""
    from app.backend.database import sesion

    with sesion(bd_temporal) as s:
        yield s


@pytest.fixture()
def servicio(sesion_bd):
    from app.services.platform_service import ServicioPlataforma

    return ServicioPlataforma(sesion_bd)


@pytest.fixture()
def proyecto_experimento(servicio):
    """Proyecto y experimento mínimos listos para usar."""
    pid, eid = f"P-{uuid.uuid4().hex[:8]}", f"E-{uuid.uuid4().hex[:8]}"
    servicio.crear_proyecto(
        {"proyecto_id": pid, "nombre": "Proyecto de prueba",
         "modo_datos": "SYNTHETIC_ONLY"}
    )
    servicio.crear_experimento(
        {"experimento_id": eid, "proyecto_id": pid, "nombre": "Experimento",
         "objetivo": "Objetivo de prueba",
         "claves_bloqueo": ["asignatura", "docente"]}
    )
    return pid, eid
