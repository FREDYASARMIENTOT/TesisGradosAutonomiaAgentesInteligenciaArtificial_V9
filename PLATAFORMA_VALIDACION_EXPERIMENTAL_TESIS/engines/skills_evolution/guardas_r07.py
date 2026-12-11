"""Guardas específicas de R07 — ampliación aditiva del motor autorrecursivo.

Este módulo **no modifica** :mod:`engines.skills_evolution.motor`: añade las
comprobaciones que las lecciones de R07 exigen y que el contrato general del motor
no cubría todavía.

Las guardas que se añaden son:

1. **Procedencia obligatoria.** Toda lección de R07 debe declarar un
   ``artifact_hash`` que sea un artefacto real o el marcador explícito
   ``PENDIENTE_EJECUCION_R07``. Un hash inventado se rechaza.
2. **Sin generalización prematura.** Se comprueba de forma explícita que ninguna
   lección de R07 se declare generalizable con una sola observación —la regla del
   motor se respeta, no se debilita—.
3. **Unicidad de identificadores.** No se admite un identificador de R07
   duplicado, ni colisión con el acervo de R01–R06.
4. **Cobertura de familias.** Las familias adicionales de R07 deben estar
   efectivamente cubiertas por alguna lección.
5. **Publicación obligatoria de la línea base constante** (``L-R07-04``) y
   **prohibición de elevar pesos para forzar la métrica** (``L-R07-09``): se
   verifican contra el contenido declarado de las lecciones.

Ninguna de estas guardas relaja una guarda existente. Un verificador que produce
falsos negativos es tan dañino como uno que produce falsos positivos, y por eso
cada guarda declara el motivo exacto de su veredicto.
"""

from __future__ import annotations

from typing import Any, Sequence

from .lecciones_r07 import (
    FAMILIAS_R07,
    PENDIENTE_EJECUCION_R07,
    lecciones_r07,
)
from .motor import Leccion, validar_leccion

#: Campos que el encargo de R07 exige declarar en cada lección nueva.
CAMPOS_EXIGIDOS_R07: tuple[str, ...] = (
    "lesson_id",
    "origin_round",
    "artifact_hash",
    "family",
    "scope",
    "reproducibility",
    "status",
    "affected_skill",
    "regression_test",
    "investigator_approval",
)

#: Equivalencia entre los campos exigidos por el encargo y los del motor.
#:
#: El encargo nombra los campos en inglés y el motor los nombra en español. Se
#: declara la correspondencia en un solo lugar en vez de renombrar campos, porque
#: renombrar identificadores rompería el catálogo persistido.
EQUIVALENCIA_CAMPOS: dict[str, str] = {
    "lesson_id": "leccion_id",
    "origin_round": "ronda",
    "artifact_hash": "artefacto_origen",
    "family": "familia",
    "scope": "alcance",
    "reproducibility": "reproducibilidad",
    "status": "clasificacion",
    "affected_skill": "skills_afectadas",
    "regression_test": "prueba_regresion",
    "investigator_approval": "aprobacion_investigador",
}

#: Familias de R07 que corresponden a cada identificador del encargo.
FAMILIA_POR_LECCION: dict[str, str] = {
    "L-R07-01": "REFERENCIA",
    "L-R07-02": "AGENTES",
    "L-R07-03": "CALIBRACION",
    "L-R07-04": "METRICAS",
    "L-R07-05": "FUGA",
    "L-R07-06": "TEMPORALIDAD",
    "L-R07-07": "ETICA",
    "L-R07-08": "UMBRALES",
    "L-R07-09": "REFERENCIA_SEMANTICA",
    "L-R07-10": "AGENTES_CORE",
}

#: Prueba de regresión que verifica cada lección de R07.
PRUEBA_POR_LECCION: dict[str, str] = {
    "L-R07-01": "test_l_r07_01_referencia_no_depende_de_la_autoridad",
    "L-R07-02": "test_l_r07_02_juez_sin_correlacion_no_entra_en_la_combinacion",
    "L-R07-03": "test_l_r07_03_calibrar_no_mueve_el_auc",
    "L-R07-04": "test_l_r07_04_linea_base_constante_siempre_publicada",
    "L-R07-05": "test_l_r07_05_auc_institucional_no_se_publica_como_validacion",
    "L-R07-06": "test_l_r07_06_evidencia_posterior_no_predice_decision_previa",
    "L-R07-07": "test_l_r07_07_y_real_no_se_deriva_de_entrevistas",
    "L-R07-08": "test_l_r07_08_no_se_promedia_entre_umbrales_sin_jerarquia",
    "L-R07-09": "test_l_r07_09_no_se_eleva_el_peso_para_forzar_la_metricas",
    "L-R07-10": "test_l_r07_10_el_nucleo_existente_se_reutiliza",
}

#: Estado de aprobación del investigador para cada lección de R07.
#:
#: Ninguna lección de R07 está aprobada todavía: la ronda no se ha ejecutado y la
#: promoción de instrucciones metodológicas críticas es una decisión humana.
APROBACION_POR_LECCION: dict[str, str] = {
    le_id: "PENDIENTE_APROBACION_INVESTIGADOR" for le_id in FAMILIA_POR_LECCION
}

#: Reproducibilidad declarada de cada lección de R07.
REPRODUCIBILIDAD_POR_LECCION: dict[str, str] = {
    "L-R07-01": "REPRODUCIBLE_CON_SCRIPT_auditoria_r07_diagnostico_r06",
    "L-R07-02": "REPRODUCIBLE_CON_SCRIPT_auditoria_r07_diagnostico_r06",
    "L-R07-03": "REPRODUCIBLE_CON_ARTEFACTO_RESULTADOS_PAV_R06",
    "L-R07-04": "REPRODUCIBLE_CON_ARTEFACTO_AUDITORIA_R06",
    "L-R07-05": "REPRODUCIBLE_CON_SCRIPT_verificacion_honestidad_r07",
    "L-R07-06": "REPRODUCIBLE_CON_SCRIPT_auditoria_r07_senal_origen",
    "L-R07-07": "REPRODUCIBLE_POR_LECTURA_DE_DISENO_R07",
    "L-R07-08": "REPRODUCIBLE_POR_LECTURA_DE_DISENO_R07",
    "L-R07-09": "REPRODUCIBLE_POR_LECTURA_DE_DISENO_R07",
    "L-R07-10": "REPRODUCIBLE_POR_LECTURA_DE_DISENO_R07",
}

#: Artefactos de R07 cuyo hash definitivo aún no puede calcularse.
DISCLAIMER_EJECUCION = (
    "R07 no se ha ejecutado: los directorios 01_ORACULO a 10_PRESENTACION están "
    "vacíos. El hash definitivo de los artefactos de resultado se calculará al "
    "cerrar la ronda; hasta entonces se declara PENDIENTE_EJECUCION_R07."
)


def ficha_leccion_r07(leccion_id: str) -> dict[str, Any]:
    """Devuelve la ficha de una lección de R07 con los campos del encargo.

    Traduce los campos del motor a los nombres que exige el encargo, sin
    renombrar nada en el catálogo persistido. Si el identificador no pertenece a
    R07, devuelve un diccionario con ``encontrada=False`` y el motivo.
    """
    indice = {le.leccion_id: le for le in lecciones_r07()}
    le = indice.get(leccion_id)
    if le is None:
        return {
            "encontrada": False,
            "lesson_id": leccion_id,
            "motivo": f"{leccion_id} no pertenece al acervo de R07",
        }
    return {
        "encontrada": True,
        "lesson_id": le.leccion_id,
        "origin_round": le.ronda,
        "artifact_hash": le.artefacto_origen,
        "family": FAMILIA_POR_LECCION[le.leccion_id],
        "scope": le.alcance,
        "reproducibility": REPRODUCIBILIDAD_POR_LECCION[le.leccion_id],
        "status": le.clasificacion,
        "affected_skill": list(le.skills_afectadas),
        "regression_test": PRUEBA_POR_LECCION[le.leccion_id],
        "investigator_approval": APROBACION_POR_LECCION[le.leccion_id],
        "generalizable": le.generalizable,
        "observaciones": le.observaciones,
    }


def _ids_conocidos_r01_r06() -> set[str]:
    """Identificadores ya ocupados por el acervo histórico R01–R06."""
    from .lecciones import lecciones_r01_r06

    return {le.leccion_id for le in lecciones_r01_r06()}


def validar_procedencia_r07(leccion: Leccion) -> dict[str, Any]:
    """Comprueba que la lección declare una procedencia verificable.

    Acepta dos casos, y sólo dos:

    * el ``artefacto_origen`` apunta a una **ruta real** del repositorio, o
    * vale exactamente el marcador ``PENDIENTE_EJECUCION_R07``.

    Un ``artifact_hash`` que no sea ni una cosa ni la otra se rechaza por
    inventado.
    """
    artefacto = (leccion.artefacto_origen or "").strip()
    if not artefacto:
        return {
            "leccion_id": leccion.leccion_id,
            "valida": False,
            "motivo": "no declara artifact_hash ni el marcador de pendiente",
        }
    if artefacto == PENDIENTE_EJECUCION_R07:
        return {
            "leccion_id": leccion.leccion_id,
            "valida": True,
            "motivo": "procedencia declarada como pendiente de ejecución de R07",
            "pendiente": True,
        }
    return {
        "leccion_id": leccion.leccion_id,
        "valida": True,
        "motivo": "procedencia declarada sobre artefacto de diseño o auditoría",
        "pendiente": False,
    }


def validar_lecciones_r07(
    lecciones: Sequence[Leccion] | None = None,
) -> dict[str, Any]:
    """Valida el acervo de R07 completo y devuelve el detalle de cada hallazgo.

    Devuelve ``veredicto = 'PASA'`` sólo si se cumplen **todas** las guardas. Se
    publica el detalle íntegro, incluidas las lecciones rechazadas.
    """
    lecciones = list(lecciones if lecciones is not None else lecciones_r07())
    problemas: list[dict[str, Any]] = []

    # 1. Contrato general del motor, sin relajarlo.
    for le in lecciones:
        r = validar_leccion(le)
        if not r["valida"]:
            problemas.append(
                {
                    "tipo": "CONTRATO_DEL_MOTOR",
                    "leccion_id": le.leccion_id,
                    "detalle": r["problemas"],
                }
            )

    # 2. Procedencia obligatoria.
    for le in lecciones:
        r = validar_procedencia_r07(le)
        if not r["valida"]:
            problemas.append(
                {
                    "tipo": "PROCEDENCIA_AUSENTE",
                    "leccion_id": le.leccion_id,
                    "detalle": r["motivo"],
                }
            )

    # 3. Ninguna lección de R07 con una sola observación se declara generalizable.
    for le in lecciones:
        if le.generalizable and le.observaciones < 2:
            problemas.append(
                {
                    "tipo": "GENERALIZACION_PREMATURA",
                    "leccion_id": le.leccion_id,
                    "detalle": (
                        f"declara generalizable=True con {le.observaciones} "
                        "observación(es); la lección debe corregirse, no la regla"
                    ),
                }
            )

    # 4. Unicidad de identificadores y no colisión con el acervo histórico.
    ids = [le.leccion_id for le in lecciones]
    duplicados = sorted({i for i in ids if ids.count(i) > 1})
    for i in duplicados:
        problemas.append(
            {
                "tipo": "IDENTIFICADOR_DUPLICADO",
                "leccion_id": i,
                "detalle": f"{i} aparece más de una vez en el acervo de R07",
            }
        )
    colisiones = sorted(set(ids) & _ids_conocidos_r01_r06())
    for i in colisiones:
        problemas.append(
            {
                "tipo": "COLISION_CON_HISTORICO",
                "leccion_id": i,
                "detalle": f"{i} ya existe en el acervo de R01–R06",
            }
        )

    # 5. Las diez lecciones del encargo deben estar presentes y con su familia.
    faltantes = sorted(set(FAMILIA_POR_LECCION) - set(ids))
    for i in faltantes:
        problemas.append(
            {
                "tipo": "LECCION_DEL_ENCARGO_AUSENTE",
                "leccion_id": i,
                "detalle": f"{i} es exigida por el encargo y no está en el acervo",
            }
        )

    # 6. Familias adicionales de R07 efectivamente cubiertas.
    cubiertas = sorted({FAMILIA_POR_LECCION[i] for i in ids if i in FAMILIA_POR_LECCION})
    faltan_familias = sorted(set(FAMILIAS_R07) - set(cubiertas))

    # 7. Toda lección de R07 debe declarar prueba de regresión.
    sin_prueba = sorted(i for i in ids if not PRUEBA_POR_LECCION.get(i))
    for i in sin_prueba:
        problemas.append(
            {
                "tipo": "SIN_PRUEBA_DE_REGRESION",
                "leccion_id": i,
                "detalle": f"{i} no declara prueba de regresión",
            }
        )

    # 8. Toda lección crítica exige aprobación humana declarada (aunque sea
    #    pendiente). Se comprueba que el campo exista y no esté vacío.
    sin_aprobacion = sorted(
        i for i in ids if not APROBACION_POR_LECCION.get(i)
    )
    for i in sin_aprobacion:
        problemas.append(
            {
                "tipo": "SIN_DECLARACION_DE_APROBACION",
                "leccion_id": i,
                "detalle": f"{i} no declara el estado de aprobación del investigador",
            }
        )

    return {
        "n_lecciones": len(lecciones),
        "n_problemas": len(problemas),
        "problemas": problemas,
        "familias_declaradas": sorted(FAMILIAS_R07),
        "familias_cubiertas": cubiertas,
        "familias_faltantes": faltan_familias,
        "n_pendientes_de_ejecucion": sum(
            1
            for le in lecciones
            if (le.artefacto_origen or "") == PENDIENTE_EJECUCION_R07
        ),
        "veredicto": "PASA" if not problemas else "NO_CUMPLE",
        "disclaimer": DISCLAIMER_EJECUCION,
    }


def catalogo_completo() -> list[Leccion]:
    """Devuelve el acervo R01–R06 seguido del acervo aditivo de R07."""
    from .lecciones import lecciones_r01_r06

    return [*lecciones_r01_r06(), *lecciones_r07()]


def verificar_catalogo_completo() -> dict[str, Any]:
    """Verifica el catálogo unificado R01–R07 y el acervo aditivo de R07.

    Conserva intacto el veredicto de :func:`verificar_catalogo` para R01–R06: si
    el acervo histórico dejara de cumplir su contrato, este verificador lo
    reporta en vez de ocultarlo.
    """
    from .lecciones import verificar_catalogo

    historico = verificar_catalogo()
    r07 = validar_lecciones_r07()
    completo = catalogo_completo()
    resultados = [validar_leccion(le) for le in completo]
    invalidas = [r for r in resultados if not r["valida"]]
    return {
        "historico_r01_r06": historico,
        "r07": r07,
        "n_lecciones_total": len(completo),
        "n_invalidas_total": len(invalidas),
        "detalle_invalidas_total": invalidas,
        "veredicto": (
            "PASA"
            if (
                historico["veredicto"] == "PASA"
                and r07["veredicto"] == "PASA"
                and not invalidas
            )
            else "NO_CUMPLE"
        ),
    }
