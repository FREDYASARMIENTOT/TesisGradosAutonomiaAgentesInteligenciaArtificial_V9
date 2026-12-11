"""Dataset derivado de R07 con linaje, versión y hash.

Todo dataset derivado conserva: identificador, versión, fuente, linaje,
transformaciones, hash, semilla, fecha, reglas aplicadas y evidencia de
integridad. La fuente original **nunca** se modifica.

Principio de granularidad
-------------------------

La unidad analítica histórica ``(Periodo, Id. Asignatura, Grupo)`` se conserva.
El perfil humano del proceso advierte que las asignaturas compartidas,
combinadas y con código distinto por plan pueden fragmentar o colisionar esa
identidad. El dataset publica la llave contextual enriquecida **junto** a la
histórica, y declara las colisiones detectadas. No sustituye una por otra en
silencio.
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any, Sequence

from engines.r07.contratos import ETIQUETA_ESCENARIO_A, VERSION_NUCLEO_R07
from app.services.r07_adaptador import UnidadInstitucional

#: Versión del esquema del dataset derivado.
VERSION_DATASET = "R07-DATASET-1.0.0"

#: Transformaciones declaradas que produce este dataset.
TRANSFORMACIONES: tuple[str, ...] = (
    "Lectura de la fuente original en modo solo lectura.",
    "Agrupacion de filas por la unidad analitica (Periodo, Id. Asignatura, Grupo).",
    "Construccion de la llave contextual enriquecida (plan, programa, codigo, "
    "marca de compartida, marca de combinada, periodo) cuando los campos existen.",
    "Clasificacion temporal de cada evidencia (PREVIA / POSTERIOR / AUSENTE).",
    "Marcado como AUSENTE de todo campo no informado por la fuente; no se imputa.",
    "Identificacion de campos constantes para excluirlos del juicio.",
    "Ninguna imputacion, ningun promedio y ningun reemplazo de valores faltantes.",
)

#: Reglas aplicadas al derivar.
REGLAS_APLICADAS: tuple[str, ...] = (
    "La fuente original no se modifica.",
    "La ausencia de dato no se convierte en cero ni en evidencia negativa.",
    "La evidencia POSTERIOR se marca como tal y no se usa como predictor.",
    "No se infiere el nivel academico por ausencia de campos.",
    "No se cuenta una fila como una unidad de decision.",
    "No se cuentan estudiantes como unidades analiticas independientes.",
)


@dataclass(slots=True)
class DatasetDerivadoR07:
    """Dataset derivado con su procedencia completa y su hash de integridad."""

    dataset_id: str
    version: str
    periodo: str
    unidades: list[UnidadInstitucional]
    fuente: dict[str, Any]
    semilla: int
    transformaciones: tuple[str, ...] = TRANSFORMACIONES
    reglas: tuple[str, ...] = REGLAS_APLICADAS
    fecha_generacion: str = field(
        default_factory=lambda: datetime.now(timezone.utc).isoformat()
    )
    etiqueta_escenario: str = ETIQUETA_ESCENARIO_A
    version_nucleo: str = VERSION_NUCLEO_R07
    hash_dataset: str = ""
    notas: list[str] = field(default_factory=list)

    def calcular_hash(self) -> str:
        """Hash del contenido del dataset, para verificar su integridad.

        Se calcula sobre los identificadores y los campos ordenados, de modo que
        dos ejecuciones sobre la misma fuente produzcan el mismo hash.
        """
        h = hashlib.sha256()
        for u in sorted(self.unidades, key=lambda x: x.unidad_id):
            h.update(u.unidad_id.encode("utf-8"))
            h.update(
                json.dumps(u.campos, sort_keys=True, default=str).encode("utf-8")
            )
        return h.hexdigest()

    def como_diccionario(self) -> dict[str, Any]:
        return {
            "dataset_id": self.dataset_id,
            "version": self.version,
            "periodo": self.periodo,
            "etiqueta_escenario": self.etiqueta_escenario,
            "version_nucleo": self.version_nucleo,
            "n_unidades": len(self.unidades),
            "semilla": self.semilla,
            "fecha_generacion": self.fecha_generacion,
            "fuente": dict(self.fuente),
            "linaje": {
                "fuente_original": self.fuente.get("ruta"),
                "hash_fuente": self.fuente.get("sha256"),
                "transformaciones": list(self.transformaciones),
                "reglas_aplicadas": list(self.reglas),
            },
            "hash_dataset": self.hash_dataset,
            "integridad": {
                "hash_calculado": self.calcular_hash(),
                "hash_coincide": self.hash_dataset == self.calcular_hash(),
                "fuente_no_modificada": self.fuente.get("no_modificada"),
            },
            "notas": list(self.notas),
            "advertencia": (
                "Dataset DERIVADO construido para simulacion experimental. La "
                "fuente original no fue modificada. No constituye validacion "
                "institucional ni humana."
            ),
        }


def construir_dataset(
    unidades: Sequence[UnidadInstitucional],
    *,
    periodo: str,
    fuente: dict[str, Any],
    semilla: int,
    dataset_id: str | None = None,
) -> DatasetDerivadoR07:
    """Construye un dataset derivado versionado a partir de unidades reales."""
    ds = DatasetDerivadoR07(
        dataset_id=dataset_id or f"R07-DS-{periodo}",
        version=VERSION_DATASET,
        periodo=periodo,
        unidades=list(unidades),
        fuente=dict(fuente),
        semilla=semilla,
    )
    ds.hash_dataset = ds.calcular_hash()

    # Deteccion de colisiones de identidad: dos llaves contextuales distintas
    # que comparten unidad historica, o una llave repetida.
    llaves: dict[str, list[str]] = {}
    for u in ds.unidades:
        if u.llave_contextual:
            llaves.setdefault(u.llave_contextual, []).append(u.unidad_id)
    colisiones = {k: v for k, v in llaves.items() if len(v) > 1}
    if colisiones:
        ds.notas.append(
            f"Se detectaron {len(colisiones)} llaves contextuales compartidas "
            "por mas de una unidad historica. Se conservan ambas y se declara "
            "la ambiguedad; no se fusionan."
        )

    ambiguas = [u.unidad_id for u in ds.unidades if u.ambiguedad_identidad]
    if ambiguas:
        ds.notas.append(
            f"{len(ambiguas)} unidades declaran ambiguedad de identidad porque "
            "la fuente no informa plan, marca de compartida o marca de "
            "combinada. No se infiere ninguno de ellos."
        )
    return ds


def auditar_granularidad(
    unidades: Sequence[UnidadInstitucional],
) -> dict[str, Any]:
    """Audita la granularidad del dataset y declara sus límites.

    Comprueba que la unidad analítica no se haya degradado a fila: si varias
    filas comparten unidad, la unidad sigue siendo una sola observación.
    """
    ids = [u.unidad_id for u in unidades]
    duplicados = {i for i in ids if ids.count(i) > 1}
    llaves = [u.llave_contextual for u in unidades if u.llave_contextual]
    llaves_duplicadas = {k for k in llaves if llaves.count(k) > 1}

    return {
        "n_unidades": len(ids),
        "n_unidades_distintas": len(set(ids)),
        "unidades_duplicadas": sorted(duplicados)[:20],
        "n_unidades_duplicadas": len(duplicados),
        "n_llaves_contextuales": len(llaves),
        "llaves_contextuales_compartidas": len(llaves_duplicadas),
        "es_una_fila_por_unidad": len(ids) == len(set(ids)),
        "ambiguedades_declaradas": sum(len(u.ambiguedad_identidad) for u in unidades),
        "veredicto": "PASA" if not duplicados else "NO_CUMPLE",
        "nota": (
            "La unidad analitica es (Periodo, Id. Asignatura, Grupo). Una fila "
            "de estudiante NO es una unidad independiente y no se cuenta como "
            "tal."
        ),
    }
