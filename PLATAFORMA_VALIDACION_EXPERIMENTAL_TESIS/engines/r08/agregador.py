"""R08_UNIT_AGGREGATOR: consolidacion de registros de origen en unidades analiticas.

Este modulo es prioritario: corrige el defecto de R07, donde la unidad llegaba ya
agregada desde la fuente y el agrupamiento era invisible.

Reglas irrenunciables:
    1. No se elimina ninguna fila original.
    2. Un valor ausente permanece ausente. Nunca se sustituye por cero.
    3. La ausencia de evidencia NO es evidencia negativa.
    4. Los duplicados se detectan y se cuentan, no se borran en silencio.
    5. Las contradicciones entre fuentes se registran.
    6. Un conteo de docentes no es una identidad: las relaciones van aparte.
"""

from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass, field
from typing import Any

from .contratos import (
    UnidadAnaliticaR08,
    hash_estable,
)

# Campos que se esperan por unidad. Su ausencia se cuenta, no se rellena.
CAMPOS_ESPERADOS = (
    "creditos",
    "tipo_asignatura",
    "grupo",
    "tipo_grupo",
    "plan",
    "programa",
    "capacidad",
    "franja",
    "horas_semana",
    "docente",
    "espacio",
    "prerrequisito",
    "regla_aplicable",
    "evento_oferta",
)

# Campos cuyo valor esperado es numerico: permiten comparar duplicados.
CAMPOS_NUMERICOS = ("creditos", "capacidad", "horas_semana")

# Campos de identidad de docente: se tratan SIEMPRE como multivaluados para que
# una lista de docentes no se degrade en un conteo tratado como identidad.
CAMPOS_MULTIVALUADOS = ("docente", "espacio", "regla_aplicable")

# Regla de agrupacion aplicada. Se versiona y se publica.
REGLA_AGRUPACION_R08 = (
    "R08-AGG-V1: agrupar por (periodo, id_asignatura_sintetico, grupo_sintetico); "
    "atributos unicos = ultimo valor por fecha_disponibilidad con desempate por "
    "procedencia; atributos multivaluados = conjunto de valores distintos; "
    "valores ausentes se conservan como ausentes; contradiccion = dos fuentes "
    "distintas declaran valores distintos para el mismo campo unico."
)


@dataclass
class ResultadoAgregacionR08:
    """Salida del agregador: unidades consolidadas y trazabilidad."""

    unidades: list[UnidadAnaliticaR08]
    registros_originales: list[Any]
    resumen: dict[str, Any]
    contradicciones: list[dict[str, Any]] = field(default_factory=list)
    campos_ausentes_por_unidad: dict[str, list[str]] = field(default_factory=dict)

    @property
    def hash_agregacion(self) -> str:
        return hash_estable(
            {
                "n_unidades": len(self.unidades),
                "n_registros": len(self.registros_originales),
                "resumen": self.resumen,
                "regla": REGLA_AGRUPACION_R08,
            }
        )


def _clave_orden(registro: Any) -> tuple[str, str, str]:
    """Orden determinista: fecha de disponibilidad, procedencia, id."""
    return (
        str(registro.fecha_disponibilidad),
        str(registro.procedencia),
        str(registro.registro_origen_id),
    )


def agregar_registros(
    registros: list[Any],
    unidades_identidad: list[dict[str, Any]],
    estados_latentes: dict[str, dict[str, Any]] | None = None,
) -> ResultadoAgregacionR08:
    """Consolida los registros de origen en unidades analiticas.

    Parameters
    ----------
    registros:
        Registros de origen. NO se modifican ni se eliminan.
    unidades_identidad:
        Identidad de cada unidad (periodo, asignatura, grupo, nivel, etc.).
    estados_latentes:
        Estados latentes del mundo. Se transportan pero NO se exponen como
        atributos observables: son la verdad que el oraculo consulta.
    """
    # 1. Agrupar registros por la clave de unidad.
    por_unidad: dict[str, list[Any]] = defaultdict(list)
    for registro in registros:
        if registro.unidad_analisis_id is None:
            continue
        por_unidad[registro.unidad_analisis_id].append(registro)

    # 2. Indice de identidad por unidad.
    identidad_por_unidad = {u["unidad_analisis_id"]: u for u in unidades_identidad}

    # 3. Contexto para detectar duplicados semanticos por unidad.
    duplicados_exactos = 0
    duplicados_semanticos = 0

    unidades: list[UnidadAnaliticaR08] = []
    contradicciones: list[dict[str, Any]] = []
    ausentes_por_unidad: dict[str, list[str]] = {}

    for uid, lista in sorted(por_unidad.items()):
        identidad = identidad_por_unidad.get(uid)
        if identidad is None:
            # Un registro sin unidad declarada no se fuerza dentro de otra.
            continue

        # 3.1. Ordenar de forma determinista.
        lista = sorted(lista, key=_clave_orden)

        # 3.2. Contar duplicados declarados por el mundo.
        dup_exactos_u = sum(1 for r in lista if r.es_duplicado_exacto)
        dup_semanticos_u = sum(1 for r in lista if r.es_duplicado_semantico)
        duplicados_exactos += dup_exactos_u
        duplicados_semanticos += dup_semanticos_u

        # 3.3. Separar atributos unicos de multivaluados.
        # Nota: "docente" NO es un atributo unico aunque pueda tener un solo
        # valor. Se trata siempre como multivaluado para no convertir una lista
        # de docentes en un conteo que despues se lea como identidad.
        valores_unicos: dict[str, list[Any]] = defaultdict(list)
        valores_multi: dict[str, set[Any]] = defaultdict(set)
        fuentes: set[str] = set()
        docentes: set[str] = set()
        eventos: set[str] = set()
        evidencias_previas = 0

        for registro in lista:
            campo = registro.nombre_campo
            if not campo:
                continue
            fuentes.add(registro.tipo_fuente)
            if registro.temporalidad == "PREVIA":
                evidencias_previas += 1

            if registro.valor is None:
                # Valor ausente: se registra como ausente, no como cero.
                valores_unicos[campo].append(None)
                continue

            if campo in CAMPOS_MULTIVALUADOS:
                valores_multi[campo].add(registro.valor)
            else:
                valores_unicos[campo].append(registro.valor)

            if campo == "docente":
                docentes.add(str(registro.valor))
            if campo == "evento_oferta":
                eventos.add(str(registro.valor))

        # 3.4. Consolidar atributos unicos y detectar contradicciones.
        atributos: dict[str, Any] = {}
        campos_ausentes: list[str] = []

        for campo, valores in valores_unicos.items():
            no_nulos = [v for v in valores if v is not None]
            if not no_nulos:
                # Todos ausentes -> el atributo queda ausente.
                atributos[campo] = None
                campos_ausentes.append(campo)
                continue
            distintos = {str(v) for v in no_nulos}
            if len(distintos) > 1:
                # Contradiccion entre fuentes para un campo unico.
                por_fuente: dict[str, set[str]] = defaultdict(set)
                for registro in lista:
                    if registro.nombre_campo == campo and registro.valor is not None:
                        por_fuente[registro.procedencia].add(str(registro.valor))
                if len(por_fuente) > 1:
                    contradicciones.append(
                        {
                            "unidad_analisis_id": uid,
                            "campo": campo,
                            "valores": sorted(distintos),
                            "fuentes": {k: sorted(v) for k, v in por_fuente.items()},
                            "regla_aplicada": (
                                "Contradiccion conservada. Se adopta el valor de la "
                                "fuente con fecha de disponibilidad mas reciente; no "
                                "se promedia ni se elige por conveniencia."
                            ),
                        }
                    )
            # Adopta el valor del ultimo registro disponible una vez ordenado.
            atributos[campo] = no_nulos[-1]

        for campo in CAMPOS_ESPERADOS:
            if campo not in atributos:
                campos_ausentes.append(campo)

        # Añadir multivaluados como listas ordenadas (no como conteos).
        for campo, valores in valores_multi.items():
            atributos[f"{campo}_multiple"] = sorted(str(v) for v in valores)

        # 3.5. Construir la unidad consolidada.
        registros_agrupados = ",".join(r.registro_origen_id for r in lista[:20])
        if len(lista) > 20:
            registros_agrupados += f",...(+{len(lista) - 20})"

        latente = (estados_latentes or {}).get(uid, {})

        unidad = UnidadAnaliticaR08(
            unidad_analisis_id=uid,
            periodo=identidad["periodo"],
            id_asignatura_sintetico=identidad["id_asignatura_sintetico"],
            grupo_sintetico=identidad["grupo_sintetico"],
            nivel_formacion=identidad["nivel_formacion"],
            programa_sintetico_id=identidad["programa_sintetico_id"],
            plan_sintetico_id=identidad["plan_sintetico_id"],
            tipo_asignatura=identidad["tipo_asignatura"],
            tipo_grupo=identidad["tipo_grupo"],
            docente_sintetico_id=identidad["docente_sintetico_id"],
            id_evento_oferta=identidad["id_evento_oferta"],
            estado_oferta=identidad["estado_oferta"],
            escenario=identidad["escenario"],
            n_registros_origen=len(lista),
            n_fuentes=len(fuentes),
            n_docentes_asignados=len(docentes),
            n_eventos=len(eventos),
            n_evidencias=evidencias_previas,
            n_contradicciones=sum(1 for c in contradicciones if c["unidad_analisis_id"] == uid),
            n_campos_ausentes=len(set(campos_ausentes)),
            n_duplicados_exactos=dup_exactos_u,
            n_duplicados_semanticos=dup_semanticos_u,
            registros_agrupados=registros_agrupados,
            regla_agrupacion_aplicada=REGLA_AGRUPACION_R08,
            estado_latente=str(latente.get("especial", "")),
            atributos=atributos,
        )

        # Hash de la unidad consolidada sobre su contenido observable.
        unidad.hash_unidad_consolidada = hash_estable(
            {
                "unidad_analisis_id": uid,
                "periodo": unidad.periodo,
                "atributos": atributos,
                "n_registros_origen": len(lista),
                "n_fuentes": len(fuentes),
                "n_contradicciones": unidad.n_contradicciones,
                "n_campos_ausentes": unidad.n_campos_ausentes,
            }
        )
        unidades.append(unidad)
        ausentes_por_unidad[uid] = sorted(set(campos_ausentes))

    # 4. Resumen verificable.
    resumen = {
        "n_registros_origen_conservados": len(registros),
        "n_unidades_analiticas": len(unidades),
        "filas_originales_por_unidad_promedio": round(
            len(registros) / len(unidades), 4
        )
        if unidades
        else 0.0,
        "n_duplicados_exactos": duplicados_exactos,
        "n_duplicados_semanticos": duplicados_semanticos,
        "n_contradicciones": len(contradicciones),
        "n_campos_ausentes_total": sum(len(v) for v in ausentes_por_unidad.values()),
        "n_unidades_sin_docente": sum(
            1 for u in unidades if not u.atributos.get("docente_multiple")
        ),
        "n_unidades_con_docente": sum(
            1 for u in unidades if u.atributos.get("docente_multiple")
        ),
        "n_unidades_con_multiples_docentes": sum(
            1
            for u in unidades
            if len(u.atributos.get("docente_multiple") or []) > 1
        ),
        "n_unidades_evidencia_incompleta": sum(
            1 for u in unidades if u.n_campos_ausentes > 0
        ),
        "n_asignaturas_distintas": len(
            {u.id_asignatura_sintetico for u in unidades}
        ),
        "n_docentes_distintos": len(
            {
                d
                for u in unidades
                for d in (u.atributos.get("docente_multiple") or [])
            }
        ),
        "n_asignaturas_con_multiples_grupos": sum(
            1
            for _, grupos in _agrupar_grupos_por_asignatura(unidades).items()
            if len(grupos) > 1
        ),
        "n_duplicados_eliminados_del_conjunto_derivado": 0,
        "nota_duplicados": (
            "Los registros duplicados NO se eliminan: se marcan y se cuentan. "
            "Ninguna fila original se descarta."
        ),
        "regla_agrupacion_aplicada": REGLA_AGRUPACION_R08,
        "advertencia_ausencia": (
            "La ausencia de un valor no se sustituye por cero. Un campo ausente se "
            "conserva ausente y se cuenta en n_campos_ausentes. La ausencia de "
            "evidencia no es evidencia negativa."
        ),
    }

    return ResultadoAgregacionR08(
        unidades=unidades,
        registros_originales=list(registros),
        resumen=resumen,
        contradicciones=contradicciones,
        campos_ausentes_por_unidad=ausentes_por_unidad,
    )


def _agrupar_grupos_por_asignatura(
    unidades: list[UnidadAnaliticaR08],
) -> dict[str, set[str]]:
    """Agrupa grupos por asignatura, respetando el periodo.

    La clave incluye el periodo: la misma asignatura en dos periodos no es el
    mismo grupo de dependencia.
    """
    resultado: dict[str, set[str]] = defaultdict(set)
    for unidad in unidades:
        clave = f"{unidad.periodo}::{unidad.id_asignatura_sintetico}"
        resultado[clave].add(unidad.grupo_sintetico)
    return resultado


def verificar_integridad_claves(unidades: list[UnidadAnaliticaR08]) -> dict[str, Any]:
    """Verifica unicidad e integridad de la clave compuesta de unidad."""
    vistos: set[str] = set()
    duplicados: list[str] = []
    mal_formadas: list[str] = []

    for unidad in unidades:
        uid = unidad.unidad_analisis_id
        if uid in vistos:
            duplicados.append(uid)
        vistos.add(uid)
        partes = uid.split("::")
        if len(partes) != 3:
            mal_formadas.append(uid)
            continue
        if (
            partes[0] != unidad.periodo
            or partes[1] != unidad.id_asignatura_sintetico
            or partes[2] != unidad.grupo_sintetico
        ):
            mal_formadas.append(uid)

    return {
        "n_unidades": len(unidades),
        "n_unidades_distintas": len(vistos),
        "clave_compuesta": "(periodo, id_asignatura_sintetico, grupo_sintetico)",
        "unidades_duplicadas": duplicados,
        "n_unidades_duplicadas": len(duplicados),
        "unidades_mal_formadas": mal_formadas,
        "n_unidades_mal_formadas": len(mal_formadas),
        "es_una_fila_por_unidad": len(duplicados) == 0 and len(mal_formadas) == 0,
        "veredicto": "PASA" if not duplicados and not mal_formadas else "NO_CUMPLE",
        "nota": (
            "La unidad analitica es (Periodo, Id. Asignatura, Grupo). Un registro de "
            "origen NO es una unidad independiente y no se cuenta como tal."
        ),
    }
