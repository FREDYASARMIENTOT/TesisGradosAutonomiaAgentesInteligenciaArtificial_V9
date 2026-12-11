"""Evidencias: reconstruccion de la evidencia por unidad y guarda temporal.

Convierte los atributos consolidados de una unidad en el conjunto de evidencias
que reciben los roles humanos simulados y los jueces artificiales.

GUARDA TEMPORAL (integrada, no declarativa)
===========================================
Antes de que cualquier evidencia entre a un juicio se verifica que su tipo no sea
``POSTERIOR``. El hallazgo A-01 de R07 demostro que una garantia codificada pero no
integrada pasa por vacuidad: la rubrica consumia ``inscritos`` marcada POSTERIOR y
la prueba contrafactual perturbaba un nombre que la rubrica nunca leia.

Aqui la guarda se ejecuta en el pipeline y publica su veredicto.
"""

from __future__ import annotations

from typing import Any, Mapping

from .contratos import EvidenciaR08, UnidadAnaliticaR08

VERSION_EVIDENCIAS_R08 = "R08-EVIDENCIAS-1.0.0"

# Mapa de campos consolidados a evidencias tipadas.
# La clave es el nombre de la evidencia; el valor indica si es PREVIA o POSTERIOR.
CAMPOS_EVIDENCIA_PREVIA: tuple[str, ...] = (
    "creditos",
    "tipo_asignatura",
    "grupo",
    "tipo_grupo",
    "plan",
    "programa",
    "capacidad",
    "franja",
    "horas_semana",
    "espacio",
    "prerrequisito",
    "evento_oferta",
)

# Campos multivaluados: llegan como lista, no como valor unico.
CAMPOS_EVIDENCIA_MULTI: tuple[str, ...] = (
    "docente_multiple",
    "espacio_multiple",
    "regla_aplicable_multiple",
)

# Evidencia POSTERIOR: uso operativo. Nunca predictora.
CAMPOS_EVIDENCIA_POSTERIOR: tuple[str, ...] = ("inscritos",)


def _constructo(campo: str) -> str:
    """Asigna constructo. C3 es uso operativo y queda fuera del juicio."""
    if campo in CAMPOS_EVIDENCIA_POSTERIOR:
        return "C3"
    if campo in ("creditos", "tipo_asignatura", "capacidad", "espacio", "franja"):
        return "C1"
    return "C2"


def reconstruir_evidencias(
    unidad: UnidadAnaliticaR08,
    *,
    fecha_corte: str,
) -> dict[str, EvidenciaR08]:
    """Construye el diccionario de evidencias de una unidad.

    Un valor ausente produce una evidencia con ``estado = "AUSENTE"`` y
    ``valor = None``: NO se convierte en cero ni en evidencia negativa.
    """
    evidencias: dict[str, EvidenciaR08] = {}
    atributos = unidad.atributos

    def _agregar(campo: str, valor: Any, tipo: str, fuente: str) -> None:
        if valor is None:
            estado = "AUSENTE"
            valor_final = None
            suficiencia = 0.0
        elif isinstance(valor, (list, tuple)) and len(valor) == 0:
            estado = "AUSENTE"
            valor_final = None
            suficiencia = 0.0
        else:
            estado = "POSITIVA" if tipo == "PREVIA" else "POSTERIOR"
            valor_final = valor
            suficiencia = 1.0 if tipo == "PREVIA" else 0.0

        evidencias[campo] = EvidenciaR08(
            evidencia_id=f"{unidad.unidad_analisis_id}::{campo}",
            nombre=campo,
            valor=valor_final,
            tipo=tipo,
            estado=estado,
            procedencia=f"{fuente}::{unidad.unidad_analisis_id}",
            constructo=_constructo(campo),
            fecha_disponibilidad=(
                f"{unidad.periodo}-07-15T08:00:00-05:00"
                if tipo == "PREVIA"
                else f"{unidad.periodo}-12-01T08:00:00-05:00"
            ),
            fuente=fuente,
            regla_relacionada=f"R08-EVID-{campo.upper()}",
            nivel_suficiencia=suficiencia,
            es_supuesto_sintetico=False,
        )

    fuentes = {
        "creditos": "CATALOGO_ASIGNATURAS",
        "tipo_asignatura": "CATALOGO_ASIGNATURAS",
        "grupo": "GRUPOS",
        "tipo_grupo": "GRUPOS",
        "plan": "OFERTA",
        "programa": "OFERTA",
        "capacidad": "CAPACIDAD",
        "franja": "PROGRAMACION",
        "horas_semana": "PROGRAMACION",
        "espacio": "ESPACIOS",
        "prerrequisito": "REQUISITOS_CURRICULARES",
        "evento_oferta": "EVENTOS_DECISIONES",
        "inscritos": "USO_OPERATIVO_POSTERIOR",
    }

    for campo in CAMPOS_EVIDENCIA_PREVIA:
        _agregar(campo, atributos.get(campo), "PREVIA", fuentes.get(campo, "DESCONOCIDA"))

    for campo in CAMPOS_EVIDENCIA_MULTI:
        _agregar(campo, atributos.get(campo), "PREVIA", "MULTIVALUADO")

    for campo in CAMPOS_EVIDENCIA_POSTERIOR:
        _agregar(campo, atributos.get(campo), "POSTERIOR", fuentes[campo])

    # Evidencia derivada: la regla aplicable se expone con su nombre simple para
    # que los jueces la lean sin depender del sufijo del atributo multivaluado.
    reglas = atributos.get("regla_aplicable_multiple") or []
    valor_regla = reglas[0] if reglas else None
    evidencias["regla_aplicable"] = EvidenciaR08(
        evidencia_id=f"{unidad.unidad_analisis_id}::regla_aplicable",
        nombre="regla_aplicable",
        valor=valor_regla,
        tipo="PREVIA",
        estado="POSITIVA" if valor_regla else "AUSENTE",
        procedencia=f"REGLAS::{unidad.unidad_analisis_id}",
        constructo="C2",
        fecha_disponibilidad=f"{unidad.periodo}-07-15T08:00:00-05:00",
        fuente="REGLAS",
        regla_relacionada="R08-EVID-REGLA_APLICABLE",
        nivel_suficiencia=1.0 if valor_regla else 0.0,
    )
    # Contradiccion explicita: mas de una regla distinta para la misma unidad.
    if len(reglas) > 1:
        evidencias["regla_contradictoria"] = EvidenciaR08(
            evidencia_id=f"{unidad.unidad_analisis_id}::regla_contradictoria",
            nombre="regla_contradictoria",
            valor=len(reglas),
            tipo="PREVIA",
            estado="CONTRADICTORIA",
            procedencia=f"REGLAS::{unidad.unidad_analisis_id}",
            constructo="C2",
            fecha_disponibilidad=f"{unidad.periodo}-07-15T08:00:00-05:00",
            fuente="REGLAS",
            regla_relacionada="R08-EVID-REGLA_CONTRADICTORIA",
            nivel_suficiencia=1.0,
        )

    # Marca de corte temporal.
    for evidencia in evidencias.values():
        evidencia.fecha_disponibilidad = evidencia.fecha_disponibilidad or fecha_corte

    return evidencias


def verificar_guarda_temporal(
    evidencias_por_unidad: Mapping[str, Mapping[str, EvidenciaR08]],
    *,
    campos_consumidos: Mapping[str, tuple[str, ...]],
) -> dict[str, Any]:
    """Verifica que ninguna dimension del juicio consuma evidencia POSTERIOR.

    Esta es la guarda integrada que corrige A-01 de R07. No basta con declararla:
    se ejecuta y publica su veredicto.

    Parameters
    ----------
    evidencias_por_unidad:
        Evidencias reconstruidas por unidad.
    campos_consumidos:
        Que campos consume cada consumidor (juez o rol). Permite verificar que
        ninguno lee una evidencia POSTERIOR.
    """
    fallos: list[dict[str, Any]] = []
    posteriores_presentes: set[str] = set()
    requeridos_por_consumidor: dict[str, list[str]] = {}

    for unidad_id, evidencias in evidencias_por_unidad.items():
        for nombre, evidencia in evidencias.items():
            if evidencia.tipo == "POSTERIOR":
                posteriores_presentes.add(nombre)

    for consumidor, campos in campos_consumidos.items():
        requeridos_por_consumidor[consumidor] = sorted(set(campos))
        interseccion = sorted(set(campos) & posteriores_presentes)
        if interseccion:
            fallos.append(
                {
                    "consumidor": consumidor,
                    "campos_posteriores_consumidos": interseccion,
                    "defecto": (
                        "Un consumidor del juicio lee evidencia POSTERIOR a la "
                        "publicacion. Eso introduce informacion que no existia al "
                        "decidir y es exactamente el defecto A-01 de R07."
                    ),
                }
            )

    return {
        "version_guarda": VERSION_EVIDENCIAS_R08,
        "n_unidades_verificadas": len(evidencias_por_unidad),
        "campos_posteriores_presentes": sorted(posteriores_presentes),
        "consumidores_verificados": sorted(campos_consumidos),
        "campos_requeridos_por_consumidor": requeridos_por_consumidor,
        "n_fallos": len(fallos),
        "fallos": fallos,
        "veredicto": "PASA" if not fallos else "NO_CUMPLE_FUGA_TEMPORAL",
        "regla": (
            "Ninguna dimension del juicio consume evidencia posterior a la "
            "publicacion. La guarda se ejecuta dentro del pipeline y su veredicto "
            "se publica con el resultado."
        ),
        "explicacion": (
            "Corrige el hallazgo A-01 de R07, donde la rubrica consumia 'inscritos' "
            "marcada POSTERIOR y la prueba contrafactual perturbaba un nombre que la "
            "rubrica nunca leia. Aqui la verificacion recorre los campos que cada "
            "consumidor declara."
        ),
    }


def resumen_evidencias(
    evidencias_por_unidad: Mapping[str, Mapping[str, EvidenciaR08]]
) -> dict[str, Any]:
    """Cuenta evidencias por estado, tipo y unidad."""
    from collections import Counter

    por_estado: Counter[str] = Counter()
    por_tipo: Counter[str] = Counter()
    unidades_con_ausentes = 0
    unidades_con_posterior = 0
    total = 0

    for evidencias in evidencias_por_unidad.values():
        tiene_ausente = False
        tiene_posterior = False
        for evidencia in evidencias.values():
            total += 1
            por_estado[evidencia.estado] += 1
            por_tipo[evidencia.tipo] += 1
            if evidencia.estado == "AUSENTE":
                tiene_ausente = True
            if evidencia.tipo == "POSTERIOR":
                tiene_posterior = True
        if tiene_ausente:
            unidades_con_ausentes += 1
        if tiene_posterior:
            unidades_con_posterior += 1

    return {
        "n_evidencias": total,
        "por_estado": dict(por_estado),
        "por_tipo": dict(por_tipo),
        "n_unidades_con_ausentes": unidades_con_ausentes,
        "n_unidades_con_posterior": unidades_con_posterior,
        "advertencia": (
            "La ausencia de evidencia no equivale a evidencia negativa. 'inscritos' "
            "es POSTERIOR y no se usa como predictor."
        ),
    }
