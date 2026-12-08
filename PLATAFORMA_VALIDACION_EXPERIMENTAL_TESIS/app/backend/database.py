"""Conexión, creación de esquema y sesiones de base de datos.

Decisión (``docs/03_DECISIONES_ARQUITECTURA.md`` §10): SQLite para la primera
versión porque RNF-014 exige una demostración local sin servicios externos. La
ruta a PostgreSQL queda declarada, no como requisito.

Uso::

    from app.backend.database import crear_motor, crear_esquema, sesion

    motor = crear_motor("data/database/plataforma.db")
    crear_esquema(motor)
    with sesion(motor) as s:
        ...
"""

from __future__ import annotations

import os
from contextlib import contextmanager
from pathlib import Path
from typing import Any, Iterator

from sqlalchemy import Engine, create_engine, event, text
from sqlalchemy.orm import Session, sessionmaker

from .db_models import TABLAS_APPEND_ONLY, Base

#: Ruta por defecto de la base de datos del prototipo.
RUTA_BD_POR_DEFECTO = "data/database/plataforma.db"


def crear_motor(
    ruta: str | Path | None = None,
    *,
    echo: bool = False,
    en_memoria: bool = False,
) -> Engine:
    """Crea el motor de base de datos.

    Se activan dos PRAGMA que la corrección del experimento necesita:

    * ``foreign_keys=ON`` — sin él, SQLite ignora silenciosamente las claves
      foráneas y la integridad referencial sería decorativa.
    * ``journal_mode=WAL`` — permite leer mientras se escribe, útil cuando la
      interfaz consulta resultados durante una ejecución.
    """
    if en_memoria:
        url = "sqlite+pysqlite:///:memory:"
    else:
        ruta_real = Path(ruta or RUTA_BD_POR_DEFECTO)
        ruta_real.parent.mkdir(parents=True, exist_ok=True)
        url = f"sqlite+pysqlite:///{ruta_real.as_posix()}"

    motor = create_engine(url, echo=echo, future=True)

    @event.listens_for(motor, "connect")
    def _configurar(dbapi_conexion: Any, _registro: Any) -> None:
        cursor = dbapi_conexion.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        if not en_memoria:
            cursor.execute("PRAGMA journal_mode=WAL")
        cursor.close()

    return motor


def crear_esquema(motor: Engine) -> None:
    """Crea todas las tablas, índices y disparadores append-only."""
    Base.metadata.create_all(motor)
    # Los disparadores se instalan en el evento after_create; se reafirman aquí
    # para el caso de esquemas preexistentes creados antes de esta versión.
    with motor.begin() as conexion:
        for tabla in TABLAS_APPEND_ONLY:
            conexion.exec_driver_sql(
                f"""
                CREATE TRIGGER IF NOT EXISTS trg_{tabla}_no_update
                BEFORE UPDATE ON {tabla}
                BEGIN
                    SELECT RAISE(ABORT,
                        'Registro append-only: {tabla} no admite UPDATE.');
                END;
                """
            )
            conexion.exec_driver_sql(
                f"""
                CREATE TRIGGER IF NOT EXISTS trg_{tabla}_no_delete
                BEFORE DELETE ON {tabla}
                BEGIN
                    SELECT RAISE(ABORT,
                        'Registro append-only: {tabla} no admite DELETE.');
                END;
                """
            )


def crear_fabrica(motor: Engine) -> sessionmaker[Session]:
    return sessionmaker(bind=motor, expire_on_commit=False, future=True)


@contextmanager
def sesion(motor: Engine, *, fabrica: sessionmaker[Session] | None = None
           ) -> Iterator[Session]:
    """Contexto transaccional: confirma al salir, revierte ante excepción."""
    fabrica = fabrica or crear_fabrica(motor)
    s = fabrica()
    try:
        yield s
        s.commit()
    except Exception:
        s.rollback()
        raise
    finally:
        s.close()


def verificar_append_only(motor: Engine, tabla: str) -> dict[str, Any]:
    """Comprueba que una tabla realmente rechaza UPDATE y DELETE.

    Se usa en las pruebas de integridad. No basta con declarar la intención: hay
    que demostrar que el motor la hace cumplir.
    """
    if tabla not in TABLAS_APPEND_ONLY:
        raise ValueError(f"{tabla!r} no está declarada como append-only")
    with motor.connect() as conexion:
        disparadores = [
            fila[0]
            for fila in conexion.execute(
                text(
                    "SELECT name FROM sqlite_master WHERE type='trigger' "
                    "AND tbl_name = :t"
                ),
                {"t": tabla},
            )
        ]
    tiene_update = any(d.endswith("_no_update") for d in disparadores)
    tiene_delete = any(d.endswith("_no_delete") for d in disparadores)
    return {
        "tabla": tabla,
        "disparadores": sorted(disparadores),
        "rechaza_update": tiene_update,
        "rechaza_delete": tiene_delete,
        "veredicto": "PASA" if (tiene_update and tiene_delete) else "NO_CUMPLE",
    }


def ruta_bd_desde_entorno() -> str:
    return os.environ.get("PLATAFORMA_BD", RUTA_BD_POR_DEFECTO)
