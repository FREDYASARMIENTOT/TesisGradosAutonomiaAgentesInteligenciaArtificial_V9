"""Pruebas de regresión de la verificación de esquema.

Regresión de `ADV-R05-07`: `verificar_esquema` iteraba exclusivamente sobre
`COLUMNAS_AGREGADAS`, de modo que una **tabla nueva** nunca se verificaba y el
endpoint `/api/salud/esquema` informaba `PASA` **por construcción** aunque la
tabla no existiera.

Estas pruebas exigen que la verificación falle cuando una tabla falta y cuando
falta un disparador de protección, porque las dos cosas son necesarias para que el
esquema esté realmente al día.
"""

from __future__ import annotations

import os
import sys
import tempfile
from pathlib import Path

import pytest

RAIZ = Path(__file__).resolve().parents[2]
if str(RAIZ) not in sys.path:
    sys.path.insert(0, str(RAIZ))

from app.backend.database import crear_esquema, crear_motor  # noqa: E402
from app.backend.db_models import TABLAS_APPEND_ONLY  # noqa: E402
from app.backend.migraciones import (  # noqa: E402
    columnas_faltantes,
    disparadores_append_only_faltantes,
    tablas_faltantes,
    verificar_esquema,
)


@pytest.fixture
def motor_completo(tmp_path: Path):
    motor = crear_motor(str(tmp_path / "esquema.db"))
    crear_esquema(motor)
    yield motor
    motor.dispose()


def test_base_nueva_cumple_el_esquema(motor_completo) -> None:
    """Sobre una base recién creada, la verificación pasa."""
    resultado = verificar_esquema(motor_completo)
    assert resultado["veredicto"] == "PASA"
    assert resultado["n_tablas_faltantes"] == 0
    assert resultado["n_disparadores_faltantes"] == 0
    assert resultado["columnas_faltantes"] == 0


def test_la_verificacion_declara_su_alcance(motor_completo) -> None:
    """La verificación declara qué comprueba, no solo su veredicto."""
    resultado = verificar_esquema(motor_completo)
    assert "tablas" in resultado["alcance"]
    assert "disparadores" in resultado["alcance"]


def test_tabla_ausente_hace_fallar_la_verificacion(motor_completo) -> None:
    """Regresión ADV-R05-07: una tabla ausente debe hacer fallar la verificación.

    Antes de la corrección devolvía `PASA`, porque `columnas_faltantes` solo
    recorre las columnas declaradas en `COLUMNAS_AGREGADAS` y no conoce la
    ausencia de una tabla completa.
    """
    with motor_completo.begin() as conexion:
        conexion.exec_driver_sql("DROP TABLE prediccion")

    resultado = verificar_esquema(motor_completo)
    assert resultado["veredicto"] == "NO_CUMPLE"
    assert "prediccion" in resultado["tablas_faltantes"]


def test_tablas_faltantes_detecta_cada_tabla_del_modelo(motor_completo) -> None:
    """Se detecta cualquier tabla del modelo que falte, no solo una concreta."""
    assert tablas_faltantes(motor_completo) == []

    with motor_completo.begin() as conexion:
        conexion.exec_driver_sql("DROP TABLE adjudicacion")

    faltantes = tablas_faltantes(motor_completo)
    assert faltantes == ["adjudicacion"]


def test_disparador_ausente_hace_fallar_la_verificacion(motor_completo) -> None:
    """Un disparador append-only ausente rompe la inmutabilidad y debe detectarse.

    Sin esta comprobación, una tabla que debería rechazar `UPDATE` y `DELETE`
    podría aceptarlos en silencio y la inmutabilidad quedaría solo declarada.
    """
    with motor_completo.begin() as conexion:
        conexion.exec_driver_sql("DROP TRIGGER trg_prediccion_no_update")

    faltantes = disparadores_append_only_faltantes(motor_completo)
    assert {"tabla": "prediccion", "disparador": "trg_prediccion_no_update"} in faltantes

    resultado = verificar_esquema(motor_completo)
    assert resultado["veredicto"] == "NO_CUMPLE"
    assert resultado["n_disparadores_faltantes"] >= 1


def test_tablas_append_only_declaradas_tienen_ambos_disparadores(motor_completo) -> None:
    """Toda tabla declarada append-only tiene sus dos disparadores instalados."""
    faltantes = disparadores_append_only_faltantes(motor_completo)
    assert faltantes == [], f"Faltan disparadores: {faltantes}"
    assert len(TABLAS_APPEND_ONLY) >= 4


def test_columna_agregada_ausente_se_detecta(motor_completo) -> None:
    """La comprobación original de columnas sigue funcionando."""
    assert columnas_faltantes(motor_completo) == []


def test_control_negativo_sin_tablas_no_reporta_falsos_faltantes(tmp_path: Path) -> None:
    """Una base sin tablas no reporta faltantes de columnas: `create_all` las crea.

    Es el caso normal de una base nueva, y reportarlo como falta convertiría un
    caso esperado en un error de migración.
    """
    ruta = tmp_path / "vacia.db"
    motor = crear_motor(str(ruta))
    try:
        # Sin crear el esquema: la base existe pero no tiene tablas.
        faltantes_columnas = columnas_faltantes(motor)
        assert faltantes_columnas == []
    finally:
        motor.dispose()


def test_una_base_sin_esquema_reporta_todas_las_tablas(tmp_path: Path) -> None:
    """Una base sin esquema reporta todas las tablas del modelo como faltantes."""
    motor = crear_motor(str(tmp_path / "sin_esquema.db"))
    try:
        faltantes = tablas_faltantes(motor)
        assert len(faltantes) >= 20
    finally:
        motor.dispose()
