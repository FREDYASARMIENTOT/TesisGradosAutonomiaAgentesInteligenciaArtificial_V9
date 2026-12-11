"""Particiones experimentales y acta del conjunto ciego para R08.

Corrige el defecto de R07: alli el conjunto ciego estaba codificado con
``RuntimeError`` al segundo consumo, pero el acta no se publicaba inicialmente
(hallazgo A-03).

Aqui:
    * TRAIN 60 % / VALIDATION 20 % / TEST 20 %, separados POR GRUPOS de dependencia;
    * se comprueba la presencia de docentes compartidos entre particiones;
    * se ofrece una particion de sensibilidad que impide compartir docentes;
    * el acta del ciego falla al segundo consumo y publica su huella.
"""

from __future__ import annotations

import random
from dataclasses import dataclass, field
from typing import Any, Sequence

from .contratos import hash_estable

VERSION_PARTICIONES_R08 = "R08-PARTICIONES-1.0.0"

PROPORCIONES_R08 = {"TRAIN": 0.60, "VALIDATION": 0.20, "TEST": 0.20}


class ActaCiego:
    """Acta del conjunto ciego. Impide un segundo consumo.

    El segundo intento de evaluacion lanza ``RuntimeError``: no basta con declarar
    que el conjunto se consume una sola vez, hay que impedirlo.
    """

    def __init__(self) -> None:
        self._consumido = False
        self._evaluaciones: list[dict[str, Any]] = []

    @property
    def consumido(self) -> bool:
        return self._consumido

    def consumir(self, *, hash_modelo: str, motivo: str) -> dict[str, Any]:
        if self._consumido:
            raise RuntimeError(
                "El conjunto ciego ya fue consumido. Se evalua UNA sola vez con el "
                "modelo congelado. Un segundo consumo invalidaria el experimento."
            )
        self._consumido = True
        registro = {
            "consumido": True,
            "n_evaluaciones": 1,
            "hash_modelo_evaluado": hash_modelo,
            "motivo_primera_evaluacion": motivo,
            "huella": hash_estable(
                {"hash_modelo": hash_modelo, "motivo": motivo}
            )[:16],
            "regla": (
                "El conjunto ciego se evalua una sola vez, con el modelo congelado, "
                "y no participa en ninguna decision de diseno."
            ),
        }
        self._evaluaciones.append(registro)
        return registro

    def acta(self) -> dict[str, Any]:
        if not self._consumido:
            return {
                "consumido": False,
                "n_evaluaciones": 0,
                "motivo_primera_evaluacion": "",
                "hash_modelo_evaluado": "",
                "huella": "",
                "regla": (
                    "El conjunto ciego se evalua una sola vez, con el modelo "
                    "congelado, y no participa en ninguna decision de diseno."
                ),
            }
        return self._evaluaciones[0]


@dataclass
class ParticionesR08:
    """Resultado de particionar el conjunto."""

    asignacion: dict[str, str]  # unidad_id -> TRAIN | VALIDATION | TEST
    semilla: int
    unidad_agrupacion: str
    verificacion: dict[str, Any] = field(default_factory=dict)
    composicion: dict[str, Any] = field(default_factory=dict)
    sensibilidad: dict[str, Any] = field(default_factory=dict)

    def ids_de(self, particion: str) -> list[str]:
        return sorted(
            uid for uid, p in self.asignacion.items() if p == particion
        )

    @property
    def huella(self) -> str:
        return hash_estable(
            {
                "asignacion": self.asignacion,
                "semilla": self.semilla,
                "unidad_agrupacion": self.unidad_agrupacion,
            }
        )


def particionar_por_grupos(
    unidades: Sequence[Any],
    *,
    semilla: int = 20260808,
    unidad_agrupacion: str = "id_asignatura_sintetico",
    proporciones: dict[str, float] | None = None,
) -> ParticionesR08:
    """Particiona por GRUPOS de dependencia, nunca por unidades sueltas.

    Dos unidades de la misma asignatura caen SIEMPRE en la misma particion. De lo
    contrario habria fuga: el modelo veria en entrenamiento una unidad casi
    identica a la de prueba.
    """
    proporciones = proporciones or PROPORCIONES_R08

    # Agrupar unidades por la unidad de agrupacion, respetando el periodo: la
    # misma asignatura en dos periodos no es el mismo grupo de dependencia.
    grupos: dict[str, list[str]] = {}
    for unidad in unidades:
        clave = f"{unidad.periodo}::{getattr(unidad, unidad_agrupacion)}"
        grupos.setdefault(clave, []).append(unidad.unidad_analisis_id)

    nombres = sorted(grupos)
    rng = random.Random(semilla)
    rng.shuffle(nombres)

    n_total = sum(len(v) for v in grupos.values())
    objetivo_train = proporciones["TRAIN"] * n_total
    objetivo_val = proporciones["VALIDATION"] * n_total

    asignacion: dict[str, str] = {}
    acumulado = 0
    for nombre in nombres:
        miembros = grupos[nombre]
        if acumulado < objetivo_train:
            particion = "TRAIN"
        elif acumulado < objetivo_train + objetivo_val:
            particion = "VALIDATION"
        else:
            particion = "TEST"
        for uid in miembros:
            asignacion[uid] = particion
        acumulado += len(miembros)

    return ParticionesR08(
        asignacion=asignacion,
        semilla=semilla,
        unidad_agrupacion=unidad_agrupacion,
    )


def verificar_sin_fuga(
    particiones: ParticionesR08,
    unidades: Sequence[Any],
) -> dict[str, Any]:
    """Verifica que no haya fuga entre particiones."""
    por_unidad = {u.unidad_analisis_id: u for u in unidades}

    conjuntos = {
        "TRAIN": set(particiones.ids_de("TRAIN")),
        "VALIDATION": set(particiones.ids_de("VALIDATION")),
        "TEST": set(particiones.ids_de("TEST")),
    }

    solapamientos: dict[str, int] = {}
    for a in ("TRAIN", "VALIDATION"):
        for b in ("VALIDATION", "TEST"):
            if a >= b:
                continue
            solapamientos[f"{a}&{b}"] = len(conjuntos[a] & conjuntos[b])

    # Asignaturas compartidas entre particiones: debe ser cero (se particiona por
    # asignatura-periodo).
    asig_por_particion: dict[str, set[str]] = {}
    for particion, ids in conjuntos.items():
        asig_por_particion[particion] = {
            f"{por_unidad[uid].periodo}::{por_unidad[uid].id_asignatura_sintetico}"
            for uid in ids
            if uid in por_unidad
        }
    asig_compartidas_train_test = (
        asig_por_particion["TRAIN"] & asig_por_particion["TEST"]
    )

    # Docentes compartidos: se permite, pero se declara.
    docentes_por_particion: dict[str, set[str]] = {}
    for particion, ids in conjuntos.items():
        docentes: set[str] = set()
        for uid in ids:
            unidad = por_unidad.get(uid)
            if unidad is None:
                continue
            for d in unidad.atributos.get("docente_multiple") or []:
                docentes.add(str(d))
        docentes_por_particion[particion] = docentes

    docentes_train_test = (
        docentes_por_particion["TRAIN"] & docentes_por_particion["TEST"]
    )

    problemas: list[str] = []
    if any(v > 0 for v in solapamientos.values()):
        problemas.append("Existe solapamiento de unidades entre particiones.")
    if asig_compartidas_train_test:
        problemas.append(
            f"{len(asig_compartidas_train_test)} asignaturas compartidas TRAIN/TEST."
        )

    return {
        "version": VERSION_PARTICIONES_R08,
        "solapamientos_unidades": solapamientos,
        "sin_fuga_entre_particiones": not problemas,
        "n_asignaturas_compartidas_train_test": len(asig_compartidas_train_test),
        "n_docentes_train": len(docentes_por_particion["TRAIN"]),
        "n_docentes_test": len(docentes_por_particion["TEST"]),
        "n_docentes_compartidos_train_test": len(docentes_train_test),
        "docentes_compartidos_declarados": sorted(docentes_train_test)[:20],
        "problemas": problemas,
        "veredicto": "PASA" if not problemas else "NO_CUMPLE",
        "nota_docentes": (
            "La particion se hace por asignatura-periodo. Los docentes SI pueden "
            "compartirse entre particiones; se declara el numero y existe una "
            "particion de sensibilidad que lo impide."
        ),
    }


def particion_sensibilidad_sin_docentes(
    unidades: Sequence[Any],
    *,
    semilla: int = 20260808,
    proporciones: dict[str, float] | None = None,
) -> tuple[ParticionesR08, dict[str, Any]]:
    """Particion de sensibilidad que impide compartir docentes TRAIN/TEST.

    Agrupa por docente ademas de por asignatura: todos los grupos de un docente
    caen en la misma particion. Elimina la dependencia por docente a costa de
    desequilibrar algo las proporciones.
    """
    proporciones = proporciones or PROPORCIONES_R08

    # Componente de dependencia: docente principal + asignatura-periodo.
    grupos: dict[str, list[str]] = {}
    for unidad in unidades:
        docentes = unidad.atributos.get("docente_multiple") or []
        docente = sorted(str(d) for d in docentes)[0] if docentes else "SIN_DOCENTE"
        clave = f"DOC::{docente}"
        grupos.setdefault(clave, []).append(unidad.unidad_analisis_id)

    nombres = sorted(grupos)
    rng = random.Random(semilla)
    rng.shuffle(nombres)

    n_total = sum(len(v) for v in grupos.values())
    objetivo_train = proporciones["TRAIN"] * n_total
    objetivo_val = proporciones["VALIDATION"] * n_total

    asignacion: dict[str, str] = {}
    acumulado = 0
    for nombre in nombres:
        miembros = grupos[nombre]
        if acumulado < objetivo_train:
            particion = "TRAIN"
        elif acumulado < objetivo_train + objetivo_val:
            particion = "VALIDATION"
        else:
            particion = "TEST"
        for uid in miembros:
            asignacion[uid] = particion
        acumulado += len(miembros)

    particiones = ParticionesR08(
        asignacion=asignacion,
        semilla=semilla,
        unidad_agrupacion="docente_sintetico_id (sensibilidad)",
    )

    por_unidad = {u.unidad_analisis_id: u for u in unidades}
    docentes_por_particion: dict[str, set[str]] = {}
    for particion in ("TRAIN", "VALIDATION", "TEST"):
        docentes: set[str] = set()
        for uid in particiones.ids_de(particion):
            unidad = por_unidad.get(uid)
            if unidad is None:
                continue
            for d in unidad.atributos.get("docente_multiple") or []:
                docentes.add(str(d))
        docentes_por_particion[particion] = docentes

    compartidos = docentes_por_particion["TRAIN"] & docentes_por_particion["TEST"]

    # Las asignaturas SI pueden compartirse en esta particion; se declara.
    asig_compartidas = 0
    for particion_a, particion_b in (("TRAIN", "TEST"),):
        a = {
            f"{por_unidad[uid].periodo}::{por_unidad[uid].id_asignatura_sintetico}"
            for uid in particiones.ids_de(particion_a)
            if uid in por_unidad
        }
        b = {
            f"{por_unidad[uid].periodo}::{por_unidad[uid].id_asignatura_sintetico}"
            for uid in particiones.ids_de(particion_b)
            if uid in por_unidad
        }
        asig_compartidas = len(a & b)

    return particiones, {
        "unidad_agrupacion": "docente_sintetico_id",
        "n_docentes_compartidos_train_test": len(compartidos),
        "sin_docentes_compartidos": len(compartidos) == 0,
        "n_asignaturas_compartidas_train_test": asig_compartidas,
        "veredicto": "PASA" if not compartidos else "NO_CUMPLE",
        "advertencia": (
            "Esta particion de sensibilidad elimina la dependencia por docente, pero "
            "PUEDE compartir asignaturas. Se publica para medir la sensibilidad del "
            "resultado a la unidad de agrupacion, no como particion principal. La "
            "identidad del docente existe exclusivamente porque fue generada "
            "artificialmente."
        ),
    }


def composicion_particiones(
    particiones: ParticionesR08,
    unidades: Sequence[Any],
    referencia: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Publica la composicion de cada particion."""
    from collections import Counter

    por_unidad = {u.unidad_analisis_id: u for u in unidades}
    composicion: dict[str, Any] = {}

    for particion in ("TRAIN", "VALIDATION", "TEST"):
        ids = particiones.ids_de(particion)
        unidades_p = [por_unidad[uid] for uid in ids if uid in por_unidad]
        info: dict[str, Any] = {
            "n_unidades": len(unidades_p),
            "por_nivel": dict(Counter(u.nivel_formacion for u in unidades_p)),
            "por_periodo": dict(Counter(u.periodo for u in unidades_p)),
            "n_asignaturas": len({u.id_asignatura_sintetico for u in unidades_p}),
            "n_grupos_de_dependencia": len(
                {f"{u.periodo}::{u.id_asignatura_sintetico}" for u in unidades_p}
            ),
            "n_docentes_sinteticos": len(
                {
                    str(d)
                    for u in unidades_p
                    for d in (u.atributos.get("docente_multiple") or [])
                }
            ),
            "hash_particion": hash_estable({"particion": particion, "ids": sorted(ids)}),
        }
        if referencia:
            valores = [
                referencia[uid]["valor_binario"]
                for uid in ids
                if uid in referencia and referencia[uid].get("valor_binario") is not None
            ]
            info["n_evaluables_binario"] = len(valores)
            info["n_positivos"] = sum(1 for v in valores if v == 1)
            info["n_negativos"] = sum(1 for v in valores if v == 0)
            info["prevalencia"] = (
                round(sum(valores) / len(valores), 6) if valores else None
            )
        composicion[particion] = info

    return composicion
