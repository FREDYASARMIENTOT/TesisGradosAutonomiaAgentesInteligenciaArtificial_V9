"""Migración ligera de esquema para SQLite.

**Por qué existe.** ``Base.metadata.create_all`` sólo crea tablas que no
existen: **no altera** una tabla ya creada. Cuando el modelo gana una columna,
una base de datos anterior queda con el esquema antiguo y las escrituras fallan
con un error opaco (`no such column`). Ese defecto se manifestó al conectar la
evaluación humana: la tabla ``evaluacion`` existía desde antes sin la columna
``rol``, y la creación de experimentos empezó a fallar en la base persistente
aunque las pruebas —que usan bases nuevas— pasaban.

Este módulo aplica las columnas que falten mediante ``ALTER TABLE ... ADD
COLUMN``, que en SQLite es una operación segura y no destructiva.

**Alcance declarado:** esto es una migración ligera para desarrollo, no un
sistema de migraciones. Añade columnas; **no** elimina, renombra ni cambia tipos.
Para un despliegue real debe adoptarse Alembic, y la ruta está documentada en
``docs/05_MODELO_DATOS.md``.
"""

from __future__ import annotations

from typing import Any

from sqlalchemy import Engine, inspect, text

#: Columnas añadidas después de la primera versión del esquema.
#:
#: Formato: ``tabla -> {columna: definición SQL}``. La definición incluye tipo y
#: valor por defecto, porque SQLite exige un ``DEFAULT`` cuando la tabla ya tiene
#: filas y la columna es ``NOT NULL``.
COLUMNAS_AGREGADAS: dict[str, dict[str, str]] = {
    "evaluacion": {
        # Rol del evaluador en esta evaluación (A, B o C).
        "rol": "VARCHAR(1) NOT NULL DEFAULT 'A'",
    },
    "subagente": {
        "nombre": "VARCHAR(255) NOT NULL DEFAULT ''",
    },
}


def columnas_faltantes(motor: Engine) -> list[dict[str, str]]:
    """Detecta columnas declaradas en el modelo que no existen en la base.

    Una tabla **ausente** no se reporta como faltante: ``create_all`` la creará
    con todas sus columnas. Reportarla produciría un ``ALTER TABLE`` sobre una
    tabla inexistente —que falla— y convertiría un caso normal (base nueva) en
    un error de migración.
    """
    inspector = inspect(motor)
    faltantes: list[dict[str, str]] = []
    for tabla, columnas in COLUMNAS_AGREGADAS.items():
        if not inspector.has_table(tabla):
            continue
        existentes = {c["name"] for c in inspector.get_columns(tabla)}
        for columna, definicion in columnas.items():
            if columna not in existentes:
                faltantes.append(
                    {"tabla": tabla, "columna": columna,
                     "definicion": definicion}
                )
    return faltantes


def aplicar_migraciones(motor: Engine) -> dict[str, Any]:
    """Añade las columnas que falten. Es idempotente y no destructivo.

    Devuelve un informe de lo aplicado para que la operación quede registrada y
    no sea un efecto silencioso al arrancar.
    """
    faltantes = columnas_faltantes(motor)
    aplicadas: list[dict[str, str]] = []
    errores: list[dict[str, str]] = []

    if not faltantes:
        return {
            "columnas_faltantes": 0,
            "aplicadas": [],
            "errores": [],
            "veredicto": "PASA",
            "nota": "El esquema ya está al día.",
        }

    with motor.begin() as conexion:
        for item in faltantes:
            sentencia = (
                f'ALTER TABLE {item["tabla"]} '
                f'ADD COLUMN {item["columna"]} {item["definicion"]}'
            )
            try:
                conexion.exec_driver_sql(sentencia)
                aplicadas.append(
                    {"tabla": item["tabla"], "columna": item["columna"],
                     "sentencia": sentencia}
                )
            except Exception as exc:  # noqa: BLE001
                errores.append(
                    {"tabla": item["tabla"], "columna": item["columna"],
                     "error": f"{type(exc).__name__}: {exc}"}
                )

    return {
        "columnas_faltantes": len(faltantes),
        "aplicadas": aplicadas,
        "errores": errores,
        "veredicto": "PASA" if not errores else "NO_CUMPLE",
        "nota": (
            "Migración ligera: sólo añade columnas. No elimina, renombra ni "
            "cambia tipos. Para despliegue real, use Alembic."
        ),
    }


def verificar_esquema(motor: Engine) -> dict[str, Any]:
    """Comprueba que la base tiene todas las columnas declaradas en el modelo."""
    faltantes = columnas_faltantes(motor)
    return {
        "columnas_faltantes": len(faltantes),
        "detalle": faltantes,
        "veredicto": "PASA" if not faltantes else "NO_CUMPLE",
    }
