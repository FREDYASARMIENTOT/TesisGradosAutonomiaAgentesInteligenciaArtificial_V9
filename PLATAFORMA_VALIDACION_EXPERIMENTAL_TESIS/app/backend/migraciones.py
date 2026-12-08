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

from .db_models import TABLAS_APPEND_ONLY, Base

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


def tablas_faltantes(motor: Engine) -> list[str]:
    """Detecta tablas declaradas en el modelo que no existen en la base.

    **Por qué esta comprobación es necesaria.** ``columnas_faltantes`` itera
    exclusivamente sobre ``COLUMNAS_AGREGADAS``, de modo que una **tabla nueva**
    no aparece en ese diccionario y **nunca se verificaba**: la verificación de
    esquema devolvía ``PASA`` por construcción aunque la tabla no existiera. El
    defecto se detectó en la auditoría adversarial del diseño del Sprint 2
    (``ADV-R05-07``).

    Sobre una base nueva, ``create_all`` crea la tabla y la comprobación pasa sin
    intervención. Sobre una base **preexistente**, una tabla nueva también se crea
    —``create_all`` no altera tablas existentes, pero sí crea las ausentes—, de
    modo que esta verificación señala el caso en que algo impidió su creación.
    """
    inspector = inspect(motor)
    existentes = set(inspector.get_table_names())
    return sorted(
        tabla for tabla in Base.metadata.tables if tabla not in existentes
    )


def disparadores_append_only_faltantes(motor: Engine) -> list[dict[str, str]]:
    """Detecta tablas append-only sin sus disparadores de protección.

    **Por qué es necesario además de lo anterior.** Los disparadores se crean en
    el evento ``after_create`` de ``Base.metadata``, que **no se dispara** sobre
    una tabla que ya existía: una tabla creada por ``create_all`` sobre una base
    nueva recibe sus disparadores, pero la misma tabla en una base persistente
    podría carecer de ellos. Sin esta comprobación, una tabla que debería rechazar
    ``UPDATE`` y ``DELETE`` podría aceptarlos en silencio, y la inmutabilidad del
    registro de eventos quedaría sólo declarada.
    """
    inspector = inspect(motor)
    faltantes: list[dict[str, str]] = []
    for tabla in sorted(TABLAS_APPEND_ONLY):
        if not inspector.has_table(tabla):
            continue
        try:
            nombres = {d["name"] for d in inspector.get_check_constraints(tabla)}
        except Exception:  # noqa: BLE001
            nombres = set()
        try:
            con_sql = motor.connect()
            try:
                filas = con_sql.exec_driver_sql(
                    "SELECT name FROM sqlite_master WHERE type='trigger' AND tbl_name=?",
                    (tabla,),
                ).fetchall()
                nombres = {f[0] for f in filas}
            finally:
                con_sql.close()
        except Exception:  # noqa: BLE001
            pass

        for sufijo in ("no_update", "no_delete"):
            esperado = f"trg_{tabla}_{sufijo}"
            if esperado not in nombres:
                faltantes.append({"tabla": tabla, "disparador": esperado})
    return faltantes


def verificar_esquema(motor: Engine) -> dict[str, Any]:
    """Comprueba que la base tiene todas las tablas y columnas del modelo.

    Verifica tres cosas y no solo una:

    1. Que las tablas declaradas en el modelo existan.
    2. Que las columnas agregadas por migración existan.
    3. Que las tablas append-only tengan sus disparadores de protección.

    Las tres son necesarias: sin la primera, una tabla ausente pasaba inadvertida;
    sin la tercera, la inmutabilidad podía estar declarada y no aplicada.
    """
    faltantes = columnas_faltantes(motor)
    tablas = tablas_faltantes(motor)
    disparadores = disparadores_append_only_faltantes(motor)
    cumple = not faltantes and not tablas and not disparadores
    return {
        "columnas_faltantes": len(faltantes),
        "detalle": faltantes,
        "tablas_faltantes": tablas,
        "n_tablas_faltantes": len(tablas),
        "disparadores_faltantes": disparadores,
        "n_disparadores_faltantes": len(disparadores),
        "veredicto": "PASA" if cumple else "NO_CUMPLE",
        "alcance": (
            "Verifica existencia de tablas del modelo, de columnas agregadas y de "
            "disparadores append-only."
        ),
    }
