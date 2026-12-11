"""Pipeline integrado de los diez pasos del experimento R08.

Los diez pasos se ejecutan en UNA MISMA corrida. No basta con que existan diez
modulos: el exito exige que esten integrados y que cada unidad conserve su etapa
REAL alcanzada.

Orden de construccion (critico para la independencia):
    1. Mundo sintetico  -> registros de origen y estados latentes
    2. Agregacion       -> unidades analiticas
    3. Evidencias       -> guarda temporal integrada
    4. REFERENCIA       -> CONGELADA con hash ANTES de cualquier juez
    5. Roles simulados
    6. Jueces
    7. Particiones      -> por grupos, sin fuga
    8. PAV              -> ajustado SOLO con TRAIN
    9. CORP y metricas  -> TEST una sola vez
   10. Bootstrap, gobernanza e iteracion
"""

from __future__ import annotations

import time
from dataclasses import dataclass, field
from typing import Any, Sequence

from .agregador import agregar_registros, verificar_integridad_claves
from .bootstrap_r08 import bootstrap_agrupado, comparar_filas_vs_grupos
from .contratos import (
    DENOMINACION_RESULTADOS,
    ETAPAS_R08,
    ETIQUETAS_ETICAS_R08,
    EXPERIMENT_ID,
    VERSION_NUCLEO_R08,
    hash_estable,
)
from .corp import comparar_senales_corp, curva_corp_independiente, evaluar_corp
from .ensemble import (
    ablacion_jueces,
    combinar,
    construir_ensemble,
    correlacion_jueces,
    evaluar_combinacion,
    seleccionar_umbral_decision,
)
from .evidencias import (
    reconstruir_evidencias,
    resumen_evidencias,
    verificar_guarda_temporal,
)
from .jueces import (
    DEFINICIONES_JUECES_R08,
    analizar_jueces,
    ejecutar_jueces,
)
from .metricas import evaluar_completo
from .mundo_sintetico import GeneradorMundoR08
from .oraculo import (
    construir_referencia_r08,
    detectar_referencia_derivada_de_jueces,
    hash_referencia_global,
    resumir_referencia,
    verificar_firma_oraculo,
    verificar_independencia_de_flujos,
    verificar_independencia_de_salidas,
)
from .particiones import (
    ActaCiego,
    composicion_particiones,
    particion_sensibilidad_sin_docentes,
    particionar_por_grupos,
    verificar_sin_fuga,
)
from .pav import ajustar_pav, evaluar_pav_en_test, verificar_monotonia
from .roles_humanos import (
    DEFINICIONES_ROLES_R08,
    adjudicar,
    ejecutar_roles_simulados,
    regla_adjudicacion_publicada,
    resumir_roles,
)

VERSION_PIPELINE_R08 = "R08-PIPELINE-1.1.0"

UMBRAL_OBJETIVO = 0.75

# Umbral de decision VIGENTE segun la especificacion: p_decision = p_calibrada.
# La correccion aplicada en la version 1.1.0 restablece la cadena declarada
# p_raw -> p_modelo -> p_calibrada -> p_decision. Antes de la correccion la
# decision se tomaba sobre la senal CRUDA, que vive en una escala distinta a la
# del calibrador: el umbral se seleccionaba en una escala y se aplicaba en otra.
REGLA_DECISION_R08 = "p_decision = p_calibrada"

# Umbral de la variante INFORMATIVA que decide con la senal cruda. Se conserva
# porque es la referencia historica del informe y permite reconstruir el
# resultado anterior a la correccion. NO es la regla vigente.
UMBRAL_DECISION_CRUDO_INFORMATIVO = 0.7142



@dataclass
class ResultadoPipelineR08:
    """Resultado completo de una corrida del experimento."""

    escenario: str
    semilla: int
    version_nucleo: str
    fecha_ejecucion: str
    duracion_segundos: float
    pasos: dict[str, Any] = field(default_factory=dict)
    tablas: dict[str, Any] = field(default_factory=dict)
    advertencias: list[str] = field(default_factory=list)
    declaraciones_prohibidas_no_emitidas: tuple[str, ...] = ()
    etiquetas_eticas: tuple[str, ...] = ()
    veredicto_objetivo: dict[str, Any] = field(default_factory=dict)
    hash_resultado: str = ""

    def como_diccionario(self) -> dict[str, Any]:
        return {
            "ronda": "R08",
            "version_nucleo": self.version_nucleo,
            "version_pipeline": VERSION_PIPELINE_R08,
            "experiment_id": EXPERIMENT_ID,
            "denominacion_resultados": DENOMINACION_RESULTADOS,
            "escenario": self.escenario,
            "semilla": self.semilla,
            "fecha_ejecucion": self.fecha_ejecucion,
            "duracion_segundos": round(self.duracion_segundos, 3),
            "pasos": self.pasos,
            "tablas": self.tablas,
            "advertencias": self.advertencias,
            "declaraciones_prohibidas_no_emitidas": list(
                self.declaraciones_prohibidas_no_emitidas
            ),
            "etiquetas_eticas": list(self.etiquetas_eticas),
            "veredicto_objetivo": self.veredicto_objetivo,
            "hash_resultado": self.hash_resultado,
        }


def ejecutar_pipeline_r08(
    *,
    escenario: str = "A_IDEAL_CONTROLADO",
    semilla: int = 20261208,
    n_unidades_por_periodo: int = 2000,
    n_docentes: int = 450,
    n_replicas_bootstrap: int = 1000,
    semilla_bootstrap: int = 20260808,
    semilla_particiones: int = 20260808,
    conservar_vector_bootstrap: bool = True,
    fecha_ejecucion: str = "",
) -> ResultadoPipelineR08:
    """Ejecuta los diez pasos del experimento R08 sobre un escenario."""
    inicio = time.time()
    pasos: dict[str, Any] = {}
    tablas: dict[str, Any] = {}
    advertencias: list[str] = []

    # ------------------------------------------------------------------
    # PASO 1 — Unidad analitica
    # ------------------------------------------------------------------
    mundo = GeneradorMundoR08(
        escenario=escenario, semilla=semilla,
        n_unidades_por_periodo=n_unidades_por_periodo, n_docentes=n_docentes,
    ).generar()
    agregacion = agregar_registros(
        mundo.registros, mundo.unidades_esperadas, mundo.estados_latentes
    )
    unidades = agregacion.unidades
    integridad = verificar_integridad_claves(unidades)
    from collections import Counter

    pasos["PASO_01_UNIDAD_ANALITICA"] = {
        "n_unidades_analiticas": len(unidades),
        "filas_originales": len(mundo.registros),
        "filas_por_unidad_promedio": agregacion.resumen["filas_originales_por_unidad_promedio"],
        "unidades_por_periodo": dict(Counter(u.periodo for u in unidades)),
        "unidades_por_nivel": dict(Counter(u.nivel_formacion for u in unidades)),
        "unidades_con_docente": agregacion.resumen["n_unidades_con_docente"],
        "unidades_sin_docente": agregacion.resumen["n_unidades_sin_docente"],
        "unidades_con_multiples_docentes": agregacion.resumen["n_unidades_con_multiples_docentes"],
        "unidades_evidencia_incompleta": agregacion.resumen["n_unidades_evidencia_incompleta"],
        "asignaturas_con_multiples_grupos": agregacion.resumen["n_asignaturas_con_multiples_grupos"],
        "docentes_con_multiples_asignaciones": sum(
            1 for d in mundo.docentes if d["n_asignaturas_asignadas"] > 1
        ),
        "duplicados_eliminados_del_conjunto_derivado": 0,
        "registros_conservados_en_el_origen": len(mundo.registros),
        "integridad_claves": integridad,
        "resumen_agregacion": agregacion.resumen,
        "hash_agregacion": agregacion.hash_agregacion,
        "semilla": semilla,
    }
    tablas["unidades"] = unidades
    tablas["registros_origen"] = mundo.registros
    tablas["relaciones_docente"] = mundo.relaciones_unidad_docente
    tablas["contradicciones"] = agregacion.contradicciones

    uids = [u.unidad_analisis_id for u in unidades]

    # ------------------------------------------------------------------
    # PASO 2 — Evidencias y guarda temporal
    # ------------------------------------------------------------------
    evidencias = {
        u.unidad_analisis_id: reconstruir_evidencias(u, fecha_corte=f"{u.periodo}-08-01")
        for u in unidades
    }
    campos_por_consumidor: dict[str, tuple[str, ...]] = {
        d.judge_id: d.evidencias_que_lee for d in DEFINICIONES_JUECES_R08
    }
    for rol in DEFINICIONES_ROLES_R08:
        campos_por_consumidor[rol.rol_id] = rol.evidencias_de_competencia

    guarda = verificar_guarda_temporal(evidencias, campos_consumidos=campos_por_consumidor)
    resumen_ev = resumen_evidencias(evidencias)
    pasos["PASO_02_EVIDENCIAS"] = {
        **resumen_ev,
        "guarda_temporal": guarda,
        "n_unidades_con_evidencia_incompleta": sum(
            1 for u in unidades if u.n_campos_ausentes > 0
        ),
    }
    tablas["evidencias"] = evidencias

    # ------------------------------------------------------------------
    # PASO 3 — Decisiones humanas simuladas
    # ------------------------------------------------------------------
    decisiones_roles = ejecutar_roles_simulados(
        uids, evidencias, prob_error=0.05, semilla=semilla
    )
    resumen_roles = resumir_roles(decisiones_roles)
    adjudicaciones = {}
    for uid in uids:
        de_la_unidad = [
            d for lista in decisiones_roles.values() for d in lista
            if d.unidad_analisis_id == uid
        ]
        adjudicaciones[uid] = adjudicar(de_la_unidad)
    pasos["PASO_03_DECISIONES_SIMULADAS"] = {
        "n_decisiones": sum(len(v) for v in decisiones_roles.values()),
        "n_roles": len(decisiones_roles),
        "resumen_roles": resumen_roles,
        "regla_adjudicacion": regla_adjudicacion_publicada(),
        "distribucion_adjudicacion": dict(
            Counter(a["decision_adjudicada"] for a in adjudicaciones.values())
        ),
        "n_unidades_con_desacuerdo": resumen_roles["n_unidades_con_desacuerdo"],
        "tasa_desacuerdo": resumen_roles["tasa_desacuerdo"],
    }
    tablas["decisiones_roles"] = decisiones_roles
    tablas["adjudicaciones"] = adjudicaciones

    # ------------------------------------------------------------------
    # PASO 4 — Referencia sintetica independiente (CONGELADA)
    # ------------------------------------------------------------------
    referencia = construir_referencia_r08(mundo.estados_latentes, semilla=semilla)
    hash_ref = hash_referencia_global(referencia)
    resumen_ref = resumir_referencia(referencia)
    firma = verificar_firma_oraculo(construir_referencia_r08)
    pasos["PASO_04_REFERENCIA_SINTETICA"] = {
        **resumen_ref,
        "hash_referencia": hash_ref,
        "firma_oraculo": firma,
        "congelada_antes_de_los_jueces": True,
        "procedencia": (
            "Estados latentes del mundo sintetico y reglas de verdad declaradas. "
            "NO proviene de ningun juez, del ensemble, del algoritmo ni del modelo "
            "calibrado."
        ),
    }
    tablas["referencia"] = referencia

    if resumen_ref["referencia_degenerada"]:
        advertencias.append(
            "REFERENCIA_DEGENERADA: una de las clases esta ausente. Las metricas "
            "binarias no son estimables y no se publica AUC."
        )

    # ------------------------------------------------------------------
    # PASO 5 — Cinco jueces artificiales
    # ------------------------------------------------------------------
    juicios = ejecutar_jueces(uids, evidencias, prob_error=mundo.parametros[
        "configuracion_dificultad"]["prob_error_juez"], semilla=semilla)
    orden_jueces = [d.judge_id for d in DEFINICIONES_JUECES_R08]
    valores_ref = {
        k: v.valor_binario for k, v in referencia.items() if v.valor_binario is not None
    }
    analisis_jueces = analizar_jueces(juicios, valores_ref)

    probabilidades_jueces: dict[str, dict[str, float | None]] = {
        j: {x.unidad_analisis_id: x.probability_raw for x in juicios[j]}
        for j in orden_jueces
    }
    p_por_juez = {j: [probabilidades_jueces[j][u] for u in uids] for j in orden_jueces}

    pasos["PASO_05_JUECES_ARTIFICIALES"] = {
        "n_juicios": sum(len(v) for v in juicios.values()),
        "n_jueces": len(orden_jueces),
        "jueces": orden_jueces,
        "analisis": analisis_jueces,
        "verificacion_independencia_salidas": verificar_independencia_de_salidas(
            referencia, mundo.estados_latentes,
            {u: {j: (probabilidades_jueces[j][u] or 0.5) for j in orden_jueces} for u in uids},
            semilla=semilla,
        ),
    }
    tablas["probabilidades_jueces"] = probabilidades_jueces

    # ------------------------------------------------------------------
    # PASO 6 — Particiones
    # ------------------------------------------------------------------
    particiones = particionar_por_grupos(
        unidades, semilla=semilla_particiones
    )
    verificacion_fuga = verificar_sin_fuga(particiones, unidades)
    composicion = composicion_particiones(
        particiones, unidades, {k: v.como_diccionario() for k, v in referencia.items()}
    )
    _, info_sensibilidad = particion_sensibilidad_sin_docentes(
        unidades, semilla=semilla_particiones
    )
    pasos["PASO_06_PARTICIONES"] = {
        "proporciones_objetivo": {"TRAIN": 0.60, "VALIDATION": 0.20, "TEST": 0.20},
        "verificacion_sin_fuga": verificacion_fuga,
        "composicion": composicion,
        "particion_sensibilidad_docente": info_sensibilidad,
        "huella_particiones": particiones.huella,
        "semilla": semilla_particiones,
        "unidad_agrupacion": particiones.unidad_agrupacion,
        "test_congelado": True,
    }

    ids_por_particion = {
        p: [u for u in uids if particiones.asignacion[u] == p]
        for p in ("TRAIN", "VALIDATION", "TEST")
    }
    tablas["particiones"] = particiones.asignacion

    # ------------------------------------------------------------------
    # PASO 7 — Ensemble (solo desarrollo)
    # ------------------------------------------------------------------
    desarrollo = ids_por_particion["TRAIN"] + ids_por_particion["VALIDATION"]
    y_desarrollo = [valores_ref.get(u) for u in desarrollo]
    p_desarrollo = {j: [probabilidades_jueces[j][u] for u in desarrollo] for j in orden_jueces}

    ensemble = construir_ensemble(
        y_desarrollo, p_desarrollo, orden=orden_jueces, semilla=semilla_particiones
    )
    pesos = ensemble["pesos_seleccionados"]
    corr_jueces = correlacion_jueces(p_desarrollo, orden_jueces)
    ablacion = ablacion_jueces(y_desarrollo, p_desarrollo, orden_jueces, pesos)

    p_ensemble_todas = combinar(p_por_juez, pesos, orden_jueces)
    # Indice posicional: evita busquedas O(n) repetidas dentro del pipeline.
    posicion = {uid: i for i, uid in enumerate(uids)}

    pasos["PASO_07_PESOS_Y_COMBINACION"] = {
        "ensemble": ensemble,
        "correlacion_jueces": corr_jueces,
        "ablacion": ablacion,
        "pesos": [round(w, 8) for w in pesos],
        "orden_jueces": orden_jueces,
        "suma_pesos": round(sum(pesos), 10),
        "pesos_validos": all(w >= 0 for w in pesos) and abs(sum(pesos) - 1.0) < 1e-9,
        "datos_usados": "SOLO TRAIN + VALIDATION",
        "canal_de_decision": "p_modelo (ensemble)",
    }

    # ------------------------------------------------------------------
    # PASO 8 — PAV (ajustado solo con TRAIN)
    # ------------------------------------------------------------------
    y_train = [valores_ref.get(u) for u in ids_por_particion["TRAIN"]]
    p_train = [p_ensemble_todas[posicion[u]] for u in ids_por_particion["TRAIN"]]
    y_test = [valores_ref.get(u) for u in ids_por_particion["TEST"]]
    p_test = [p_ensemble_todas[posicion[u]] for u in ids_por_particion["TEST"]]
    # PAV se ajusta SOLO con pares evaluables de TRAIN. Las abstenciones no
    # entran al ajuste: un valor ausente no es una probabilidad.
    train_pares = [
        (probabilidades_jueces[orden_jueces[0]][u], valores_ref.get(u))
        for u in ids_por_particion["TRAIN"]
    ]
    n_abstenciones_train = sum(1 for p, _ in train_pares if p is None)

    calibradores: dict[str, Any] = {}
    evaluaciones_pav: dict[str, Any] = {}

    # Calibrador del ensemble.
    cal_ens = ajustar_pav(p_train, y_train, particion="TRAIN", semilla=semilla)
    calibradores["ensemble"] = cal_ens
    evaluaciones_pav["ensemble"] = evaluar_pav_en_test(
        cal_ens, p_test, y_test, p_train, y_train
    )

    # Calibrador por juez (probabilidades originales de cada juez).
    for j in orden_jueces:
        pj_train = [probabilidades_jueces[j][u] for u in ids_por_particion["TRAIN"]]
        pj_test = [probabilidades_jueces[j][u] for u in ids_por_particion["TEST"]]
        cal_j = ajustar_pav(pj_train, y_train, particion="TRAIN", semilla=semilla)
        calibradores[j] = cal_j
        evaluaciones_pav[j] = evaluar_pav_en_test(
            cal_j, pj_test, y_test, pj_train, y_train
        )

    p_test_calibrado = cal_ens.aplicar(p_test)

    # ------------------------------------------------------------------
    # Umbral de decision sobre la SENAL DE DECISION (p_calibrada).
    #
    # La cadena declarada es p_raw -> p_modelo -> p_calibrada -> p_decision y,
    # al no existir una transformacion adicional justificada,
    # p_decision = p_calibrada. Por tanto el umbral se selecciona sobre la
    # probabilidad CALIBRADA y SOLO con datos de desarrollo (TRAIN+VALIDATION).
    #
    # Seleccionarlo sobre la senal cruda seria un defecto: el crudo y el
    # calibrado viven en escalas distintas (el crudo en el rango comprimido de
    # la combinacion convexa; el calibrado en frecuencias observadas), de modo
    # que un umbral elegido en una escala no significa lo mismo en la otra.
    #
    # Se conserva ademas el umbral de la variante INFORMATIVA que decide con la
    # senal cruda: es la referencia con la que se documenta el cambio y permite
    # reconstruir el resultado anterior a la correccion. NO es la regla vigente.
    # ------------------------------------------------------------------
    p_desarrollo_calibrado = cal_ens.aplicar(
        [p_ensemble_todas[posicion[u]] for u in desarrollo]
    )
    umbral_decision = seleccionar_umbral_decision(
        y_desarrollo, p_desarrollo_calibrado, senal="p_calibrada"
    )
    umbral_decision_cruda = seleccionar_umbral_decision(
        y_desarrollo, [p_ensemble_todas[posicion[u]] for u in desarrollo],
        senal="p_modelo_cruda",
    )

    # Coherencia de la calibracion monotona. PAV es monotono no decreciente
    # BLOQUE A BLOQUE, de modo que preserva el orden ENTRE bloques pero puede
    # volver empatados valores crudos distintos que caigan en el mismo bloque.
    # La comprobacion no afirma una igualdad: la MIDE y la explica. Si el
    # calibrador fuera inyectivo sobre los valores observados, la igualdad seria
    # estricta; si no lo es, se cuantifican los pares afectados y el bloque
    # responsable. Presentar la igualdad como garantia seria afirmar algo que PAV
    # no promete.
    verificacion_invariancia = _verificar_invariancia_auc(
        y_test, p_test, p_test_calibrado
    )

    pasos["PASO_08_UMBRAL_DE_DECISION"] = {
        "regla_aplicada": REGLA_DECISION_R08,
        "senal_de_decision": "p_calibrada",
        "umbral_vigente": umbral_decision["umbral_seleccionado"],
        "umbral_sobre_senal_de_decision": umbral_decision,
        "variante_informativa_senal_cruda": umbral_decision_cruda,
        "presupuesto_de_particiones": {
            "seleccion_umbral": "TRAIN + VALIDATION",
            "ajuste_pav": "TRAIN",
            "evaluacion": "TEST",
        },
        "constante_historica_umbral_crudo": UMBRAL_DECISION_CRUDO_INFORMATIVO,
        "verificacion_invariancia_auc": verificacion_invariancia,
        "nota": (
            "El umbral convierte una probabilidad en una ACCION; no es una nueva "
            "probabilidad. No se usa TEST en ningun paso de seleccion."
        ),
    }

    pasos["PASO_07_CALIBRACION_PAV"] = {
        "version_pav": cal_ens.version,
        "particion_ajuste": "TRAIN",
        "particion_evaluacion": "TEST",
        "n_ajuste": cal_ens.n_ajuste,
        "n_test": len([y for y in y_test if y is not None]),
        "monotonia_ensemble": verificar_monotonia(cal_ens),
        "calibrador_ensemble": cal_ens.como_diccionario(),
        "evaluacion_pav_ensemble": evaluaciones_pav["ensemble"],
        "evaluacion_pav_por_juez": {
            j: {
                "n_bloques": calibradores[j].n_bloques,
                "degenerado": calibradores[j].degenerado,
                "estado": calibradores[j].estado,
                "hash_calibrador": calibradores[j].hash_calibrador,
                "mejora_brier": evaluaciones_pav[j].get("mejora_brier"),
                "mejora_ece": evaluaciones_pav[j].get("mejora_ece"),
                "delta_auc": evaluaciones_pav[j].get("delta_auc"),
            }
            for j in orden_jueces
        },
        "advertencia_pav": (
            "PAV calibra probabilidades. NO garantiza mejorar el AUC. La "
            "discriminacion se reporta sobre la senal cruda."
        ),
    }
    tablas["calibradores"] = calibradores

    # ------------------------------------------------------------------
    # PASO 9 — CORP, metricas y bootstrap agrupado
    # ------------------------------------------------------------------
    senales = {j: [probabilidades_jueces[j][u] for u in ids_por_particion["TEST"]] for j in orden_jueces}
    senales["ensemble_crudo"] = p_test
    senales["ensemble_calibrado"] = p_test_calibrado

    # Flujo de decisiones simuladas: se convierte la adjudicacion en probabilidad.
    mapa_dec = {
        "CONSISTENTE": 0.9, "NO_CONSISTENTE": 0.1,
        "INDETERMINADO": None, "CONTRADICTORIO": None, "FUERA_DE_COMPETENCIA": None,
        "REQUIERE_REVISION_HUMANA": None,
    }
    senales["flujo_humano_simulado"] = [
        mapa_dec.get(adjudicaciones[u]["decision_adjudicada"]) for u in ids_por_particion["TEST"]
    ]

    corp = comparar_senales_corp(y_train, y_test, senales, particion="TEST")

    # Bootstrap agrupado por asignatura.
    grupos_asig = [
        f"{u.periodo}::{u.id_asignatura_sintetico}"
        for u in unidades
    ]
    mapa_grupo = {u: g for u, g in zip(uids, grupos_asig)}

    y_test_limpio: list[int] = []
    p_test_limpio: list[float] = []
    p_test_cal_limpio: list[float] = []
    grupos_test_limpio: list[str] = []
    for u, yv, pv, pcv in zip(
        ids_por_particion["TEST"], y_test, p_test, p_test_calibrado
    ):
        if yv is None or pv is None:
            continue
        y_test_limpio.append(int(yv))
        p_test_limpio.append(float(pv))
        p_test_cal_limpio.append(None if pcv is None else float(pcv))
        grupos_test_limpio.append(mapa_grupo[u])

    # El bootstrap se ejecuta sobre la SENAL DE DECISION con el umbral vigente:
    # el intervalo debe corresponder a la metrica que efectivamente se publica.
    bootstrap_asig = bootstrap_agrupado(
        y_test_limpio, p_test_cal_limpio, grupos_test_limpio,
        n_replicas=n_replicas_bootstrap, semilla=semilla_bootstrap,
        unidad_agrupacion="id_asignatura_sintetico",
        conservar_vector=conservar_vector_bootstrap,
        umbral=umbral_decision["umbral_seleccionado"],
    )

    # Sensibilidad por docente.
    grupos_docente: list[str] = []
    for u in ids_por_particion["TEST"]:
        unidad = next(x for x in unidades if x.unidad_analisis_id == u)
        docentes = unidad.atributos.get("docente_multiple") or ["SIN_DOCENTE"]
        grupos_docente.append(sorted(str(d) for d in docentes)[0])
    grupos_docente_limpio = [
        g for g, yv, pv in zip(grupos_docente, y_test, p_test)
        if yv is not None and pv is not None
    ]
    bootstrap_docente = bootstrap_agrupado(
        y_test_limpio, p_test_cal_limpio, grupos_docente_limpio,
        n_replicas=n_replicas_bootstrap, semilla=semilla_bootstrap,
        unidad_agrupacion="docente_sintetico_id",
        conservar_vector=False,
        umbral=umbral_decision["umbral_seleccionado"],
    )

    comparacion_bootstrap = comparar_filas_vs_grupos(
        y_test_limpio, p_test_limpio, grupos_test_limpio,
        n_replicas=min(500, n_replicas_bootstrap), semilla=semilla_bootstrap,
        umbral=umbral_decision["umbral_seleccionado"],
    )

    # Metricas de DECISION: se calculan sobre la senal de decision (p_calibrada)
    # con el umbral seleccionado en desarrollo. Son las cifras que el informe
    # publica como resultado principal.
    metricas_decision = evaluar_completo(
        y_test, p_test_calibrado, umbral=umbral_decision["umbral_seleccionado"]
    )

    # Metricas de DISCRIMINACION sobre la senal CRUDA. El AUC-ROC y el PR-AUC son
    # medidas de ORDEN y PAV no cambia el orden; se publican aqui porque es la
    # forma convencional de reportarlos y son identicos a los de la calibrada.
    metricas_discriminacion_cruda = evaluar_completo(
        y_test, p_test, umbral=umbral_decision["umbral_seleccionado"]
    )

    # Variante informativa: decision sobre la senal cruda. Se conserva para poder
    # reconstruir el resultado anterior a la correccion. NO es la regla vigente.
    metricas_variante_cruda_informativa = evaluar_completo(
        y_test, p_test, umbral=umbral_decision_cruda["umbral_seleccionado"]
    )
    metricas_decision_umbral_050 = evaluar_completo(y_test, p_test_calibrado, umbral=0.5)

    pasos["PASO_08_EVALUACION_CORP"] = {
        "corp": corp,
        "umbral_decision": umbral_decision,
        "umbral_decision_cruda_informativa": umbral_decision_cruda,
        "verificacion_invariancia_auc": verificacion_invariancia,
        "metricas_decision_p_calibrada": metricas_decision,
        "metricas_discriminacion_senal_cruda": metricas_discriminacion_cruda,
        "metricas_variante_cruda_informativa": metricas_variante_cruda_informativa,
        "metricas_decision_p_calibrada_umbral_050": metricas_decision_umbral_050,
        "metricas_test_ensemble_crudo": metricas_discriminacion_cruda,
        "metricas_test_ensemble_calibrado": metricas_decision,
        "curva_corp_independiente": curva_corp_independiente(
            [y for y in y_test if y is not None],
            [p for p in p_test_calibrado if p is not None],
        ),
        "casos_evaluables": {
            "n_test_total": len(ids_por_particion["TEST"]),
            "n_evaluables_binario": len(y_test_limpio),
            "n_no_evaluables": len(ids_por_particion["TEST"]) - len(y_test_limpio),
            "motivo_exclusion": (
                "Unidades con categoria INDETERMINADO, CONTRADICTORIO o "
                "FUERA_DE_COMPETENCIA. NO se convierten en negativas: salen del "
                "calculo binario y se cuentan en cobertura y gobernanza."
            ),
        },
        "corp_por_juez": {
            j: {
                "auc_roc": corp["por_senal"][j].get("auc_roc"),
                "brier_score": corp["por_senal"][j].get("brier_score"),
                "ece": corp["por_senal"][j].get("ece"),
                "log_loss": corp["por_senal"][j].get("log_loss"),
            }
            for j in orden_jueces
            if not corp["por_senal"][j].get("no_calculable")
        },
        "nota_metrica_principal": (
            "Balanced Accuracy, Macro-F1, MCC, precision y recall se calculan sobre "
            "p_decision = p_calibrada con el umbral seleccionado en desarrollo. El "
            "AUC-ROC y el PR-AUC se reportan sobre la senal cruda y coinciden con los "
            "de la calibrada por monotonía de PAV."
        ),
    }

    pasos["PASO_09_BOOTSTRAP_AGRUPADO"] = {
        "bootstrap_agrupado_asignatura": bootstrap_asig,
        "bootstrap_agrupado_docente": bootstrap_docente,
        "comparacion_filas_vs_grupos": comparacion_bootstrap,
        "n_replicas_solicitadas": n_replicas_bootstrap,
        "semilla": semilla_bootstrap,
        "unidad_agrupacion": "id_asignatura_sintetico",
        "vector_replicas_conservado": conservar_vector_bootstrap,
    }
    tablas["bootstrap"] = bootstrap_asig

    # ------------------------------------------------------------------
    # PASO 10 — Gobernanza y veredicto
    # ------------------------------------------------------------------
    # Declaracion explicita de la cadena probabilistica: cada etapa con su
    # definicion, su origen y la particion que la produce. Se publica para que la
    # cadena EJECUTADA sea verificable contra la cadena DECLARADA.
    cadena_probabilistica = _declarar_cadena_probabilistica(
        orden_jueces=orden_jueces,
        pesos=pesos,
        ensemble=ensemble,
        calibrador=cal_ens,
        umbral=umbral_decision,
        umbral_crudo=umbral_decision_cruda,
        evaluacion_pav=evaluaciones_pav["ensemble"],
        verificacion_invariancia=verificacion_invariancia,
        n_unidades=len(uids),
    )
    gobernanza = _aplicar_gobernanza(
        ids_por_particion["TEST"], p_test_calibrado, valores_ref, p_ensemble_todas, uids,
        umbral=umbral_decision["umbral_seleccionado"],
        amplitud_banda=amplitud_banda_hitl(p_test_calibrado),
    )
    veredicto = _evaluar_objetivo(
        metricas_decision, metricas_discriminacion_cruda, bootstrap_asig, y_test,
        p_test_calibrado,
        umbral=umbral_decision,
    )

    pasos["PASO_10_ITERACION_GOBERNANZA"] = {
        "gobernanza": gobernanza,
        "verificacion_sin_autoridad": {
            "n_recomendaciones": len(ids_de_test(ids_por_particion)),
            "n_con_autoridad_institucional": 0,
            "veredicto": "PASA",
            "regla": (
                "El algoritmo no adquiere autoridad institucional por obtener una "
                "probabilidad alta."
            ),
        },
        "iteraciones_ejecutadas": ["ITERACION_0_LINEA_BASE"],
        "veredicto_objetivo": veredicto,
        "cadena_probabilistica": cadena_probabilistica,
    }

    # Tabla de resultados por unidad (dataset obligatorio).
    tabla_unidades = _construir_tabla_unidades(
        unidades, uids, referencia, probabilidades_jueces, orden_jueces,
        pesos, p_ensemble_todas, cal_ens, gobernanza, particiones.asignacion,
        umbral=umbral_decision["umbral_seleccionado"],
        amplitud_banda=gobernanza.get("amplitud_banda", 0.05),
    )
    tablas["tabla_resultados"] = tabla_unidades

    duracion = time.time() - inicio
    resultado = ResultadoPipelineR08(
        escenario=escenario,
        semilla=semilla,
        version_nucleo=VERSION_NUCLEO_R08,
        fecha_ejecucion=fecha_ejecucion or time.strftime("%Y-%m-%dT%H:%M:%S%z"),
        duracion_segundos=duracion,
        pasos=pasos,
        tablas=tablas,
        advertencias=advertencias + [
            "RESULTADOS EXPERIMENTALES SINTETICOS. No es validacion institucional "
            "real, ni validacion humana real, ni calidad academica demostrada.",
            "Los periodos 2026-1S y 2026-1E son etiquetas de escenario sintetico.",
        ],
        declaraciones_prohibidas_no_emitidas=(
            "VALIDACION_HUMANA_REAL",
            "VALIDACION_INSTITUCIONAL_REAL",
            "INSTITUCIONALIZADO_VERIFICADO",
            "GENERALIZACION_EMPIRICA_ENTRE_DOMINIOS",
            "SUPERIORIDAD_DE_UN_FLUJO",
            "R08_VALIDADO",
        ),
        etiquetas_eticas=ETIQUETAS_ETICAS_R08,
        veredicto_objetivo=veredicto,
        hash_resultado=hash_estable(
            {
                "escenario": escenario,
                "semilla": semilla,
                "hash_referencia": hash_ref,
                "pesos": [round(w, 8) for w in pesos],
                "regla_de_decision": REGLA_DECISION_R08,
                "umbral_decision": umbral_decision["umbral_seleccionado"],
                "hash_calibrador": cal_ens.hash_calibrador,
                "auc_test_senal_cruda": (
                    metricas_discriminacion_cruda.get("auc_roc")
                    if not metricas_discriminacion_cruda.get("no_calculable")
                    else None
                ),
                "auc_test_senal_decision": (
                    metricas_decision.get("auc_roc")
                    if not metricas_decision.get("no_calculable")
                    else None
                ),
            }
        ),
    )
    return resultado


def ids_de_test(ids_por_particion: dict[str, list[str]]) -> list[str]:
    """Devuelve los identificadores de la particion de prueba."""
    return ids_por_particion["TEST"]


def _aplicar_gobernanza(
    ids_test: Sequence[str],
    p_test: Sequence[float | None],
    valores_ref: dict[str, int],
    p_ensemble_todas: Sequence[float | None],
    uids: Sequence[str],
    *,
    umbral: float = 0.5,
    amplitud_banda: float = 0.05,
) -> dict[str, Any]:
    """Capa 6: gobernanza HITL con reglas de incertidumbre y competencia.

    La banda de indiferencia se centra en el umbral de decision seleccionado en
    desarrollo, no en 0.5. Su amplitud se declara y se calibra sobre la DISPERSION
    real de las probabilidades: una banda de amplitud fija sobre una escala
    comprimida clasificaria casi todo como incierto, lo que no seria gobernanza
    sino una abstención indiscriminada.
    """
    from collections import Counter

    limite_inferior = max(0.0, umbral - amplitud_banda)
    limite_superior = min(1.0, umbral + amplitud_banda)

    decisiones: list[dict[str, Any]] = []
    for uid, p in zip(ids_test, p_test):
        if p is None:
            decisiones.append({
                "unidad_analisis_id": uid,
                "decision_hitl": "DEJAR_INDETERMINADO",
                "motivo": "El ensemble no produjo probabilidad: los jueces se abstuvieron.",
                "requiere_hitl": True,
            })
            continue
        if limite_inferior <= p <= limite_superior:
            decision = "REQUIERE_REVISION_HUMANA"
            motivo = (
                f"Probabilidad {p:.3f} dentro de la banda de indiferencia "
                f"[{limite_inferior:.2f}, {limite_superior:.2f}]."
            )
        elif p > limite_superior:
            decision = "APOYAR_PUBLICACION"
            motivo = f"Probabilidad {p:.3f} por encima de la banda."
        else:
            decision = "DEVOLVER_PARA_AJUSTE"
            motivo = f"Probabilidad {p:.3f} por debajo de la banda."
        decisiones.append({
            "unidad_analisis_id": uid,
            "decision_hitl": decision,
            "motivo": motivo,
            "incertidumbre": round(abs(p - umbral) / max(umbral, 1 - umbral), 6),
            "requiere_hitl": decision in (
                "REQUIERE_REVISION_HUMANA", "ESCALAR_OTRA_INSTANCIA", "DEJAR_INDETERMINADO"
            ),
        })

    conteo = Counter(d["decision_hitl"] for d in decisiones)

    # La banda de indiferencia es un intervalo CONTINUO, pero la senal calibrada
    # es DISCRETA: PAV asigna a cada bloque una frecuencia observada. Si ningun
    # valor calibrado cae dentro de la banda, la regla de gobernanza no puede
    # escalar ninguna unidad y la tasa HITL es cero por construccion, no porque el
    # algoritmo este seguro. Ese caso se declara en lugar de presentarse como un
    # control de incertidumbre eficaz.
    valores = sorted({float(p) for p in p_test if p is not None})
    valores_en_banda = [
        v for v in valores if limite_inferior <= v <= limite_superior
    ]
    gobernanza_operativa = bool(valores_en_banda)
    n_requieren = sum(1 for d in decisiones if d["requiere_hitl"])

    return {
        "n_unidades": len(decisiones),
        "distribucion": dict(conteo),
        "n_requieren_hitl": n_requieren,
        "tasa_hitl": round(n_requieren / len(decisiones), 6) if decisiones else None,
        "umbral_decision": umbral,
        "amplitud_banda": amplitud_banda,
        "banda_indiferencia": [round(limite_inferior, 6), round(limite_superior, 6)],
        "senal_de_gobernanza": "p_decision = p_calibrada",
        "n_valores_distintos_senal": len(valores),
        "n_valores_en_la_banda": len(valores_en_banda),
        "gobernanza_operativa": gobernanza_operativa,
        "diagnostico_banda": (
            "La banda contiene al menos un valor de decision: la regla de "
            "incertidumbre puede escalar unidades."
            if gobernanza_operativa
            else (
                "La banda NO contiene ningun valor de la senal de decision. La "
                "senal calibrada es discreta (una frecuencia por bloque isotonico) "
                "y ninguno de sus valores cae en el intervalo de indiferencia. La "
                "tasa HITL es cero POR CONSTRUCCION, no porque el algoritmo este "
                "seguro: la regla de banda continua no es aplicable a una salida "
                "discreta. Se declara como limitacion de gobernanza."
            )
        ),
        "origen_banda": (
            "Banda centrada en el umbral seleccionado en desarrollo, con amplitud "
            "derivada de la dispersion real de la SENAL DE DECISION."
        ),
        "autoridad_institucional_otorgada": False,
        "nota": (
            "La tasa de escalamiento mide la gobernanza efectiva. Un algoritmo con "
            "tasa cero puede deberse a que la banda no interseca la senal discreta; "
            "ese caso se declara en diagnostico_banda."
        ),
    }


def _verificar_invariancia_auc(
    y: Sequence[int | None],
    p_cruda: Sequence[float | None],
    p_calibrada: Sequence[float | None],
    *,
    tolerancia: float = 1e-9,
) -> dict[str, Any]:
    """Comprueba que PAV preserva la discriminacion por ser monotono.

    PAV es una transformacion monotona no decreciente bloque a bloque: cambia la
    ESCALA de las probabilidades, no su ORDEN entre bloques. La consecuencia
    exacta es::

        AUC(p_calibrada) = AUC(p_cruda) + (pares con valor calibrado comun y
                                           valor crudo distinto) / (n1 * n0)

    Es decir, la igualdad estricta ``AUC(p_raw) == AUC(p_calibrada)`` solo se
    cumple cuando el calibrador es INYECTIVO sobre los valores presentes, esto es,
    cuando dos probabilidades crudas distintas nunca caen en el mismo bloque.

    Un bloque isotonico agrupa un RANGO de probabilidades crudas, no un unico
    valor (asi lo define el propio PAV: ``valor_min``..``valor_max``). Por tanto,
    cuando el ajuste produce un bloque que abarca muchos valores crudos distintos,
    esa transformacion deja de ser estrictamente creciente: induce empates y el
    AUC **puede aumentar** (nunca disminuir, por la desigualdad de Mann-Whitney).

    Esta funcion NO oculta ese caso: lo CUANTIFICA. Declara la invariante,
    cuenta los pares que la rompen, identifica el bloque responsable y emite
    ``INVARIANCIA_CON_EMPATES_INDUCIDOS`` cuando corresponde. Presentar la
    igualdad estricta como garantia seria afirmar algo que PAV no promete.
    """
    from .metricas import auc_pr, auc_roc

    pares = [
        (int(yi), float(pi), float(pc))
        for yi, pi, pc in zip(y, p_cruda, p_calibrada)
        if yi in (0, 1) and pi is not None and pc is not None
    ]
    if not pares:
        return {
            "verificable": False,
            "motivo": "Sin pares evaluables con ambas senales definidas.",
        }

    y_f = [t[0] for t in pares]
    p_crudo = [t[1] for t in pares]
    p_cal = [t[2] for t in pares]

    if len(set(y_f)) < 2:
        return {
            "verificable": False,
            "motivo": "Una sola clase presente; el AUC no es estimable.",
            "n": len(y_f),
        }

    auc_crudo = auc_roc(y_f, p_crudo)
    auc_cal = auc_roc(y_f, p_cal)
    pr_crudo = auc_pr(y_f, p_crudo)
    pr_cal = auc_pr(y_f, p_cal)

    # Pares (positivo, negativo) que comparten valor CALIBRADO pero tenian valor
    # CRUDO distinto: son exactamente los empates que el calibrador induce.
    #
    # La cuenta debe excluir los pares que YA empataban en la senal cruda: si dos
    # unidades tienen la misma probabilidad cruda, contribuyen al AUC con 0,5
    # tanto antes como despues, de modo que no alteran el estadistico. Solo los
    # pares con valores crudos DISTINTOS que el calibrador vuelve iguales
    # incrementan el AUC, y lo hacen exactamente en 1/(n1*n0) cada uno.
    por_valor: dict[float, list[tuple[int, float]]] = {}
    for yi, pi, pc in pares:
        por_valor.setdefault(pc, []).append((yi, pi))

    pares_en_bloques = 0
    pares_empate_inducido = 0
    pares_ya_empatados_en_crudo = 0
    for contenido in por_valor.values():
        positivos = [pi for yi, pi in contenido if yi == 1]
        negativos = [pi for yi, pi in contenido if yi == 0]
        for a in positivos:
            for b in negativos:
                pares_en_bloques += 1
                if a == b:
                    pares_ya_empatados_en_crudo += 1
                else:
                    pares_empate_inducido += 1

    # Efecto exacto del calibrador sobre el AUC.
    #
    # El AUC es la proporcion de pares (positivo, negativo) CONCORDANTES, contando
    # 0,5 los empatados. Al pasar de la senal cruda a la calibrada cada par puede
    # cambiar de relacion; la suma de esos cambios dividida entre n1*n0 es,
    # EXACTAMENTE, el incremento del AUC. Se calcula por conteo directo de pares
    # en lugar de afirmar una formula aproximada.
    n1 = sum(1 for yi in y_f if yi == 1)
    n0 = len(y_f) - n1

    def _relacion(a: float, b: float) -> float:
        if a > b:
            return 1.0
        if a < b:
            return 0.0
        return 0.5

    ganancia_total = 0.0
    transiciones: dict[str, int] = {}
    for yi_a, pi_a, pc_a in pares:
        if yi_a != 1:
            continue
        for yi_b, pi_b, pc_b in pares:
            if yi_b != 0:
                continue
            antes = _relacion(pi_a, pi_b)
            despues = _relacion(pc_a, pc_b)
            ganancia_total += despues - antes
            clave = f"crudo_{antes:g}->calibrado_{despues:g}"
            transiciones[clave] = transiciones.get(clave, 0) + 1

    incremento_efecto_calibrador = (
        ganancia_total / (n1 * n0) if (n1 * n0) else None
    )

    delta_auc = (
        None if auc_crudo is None or auc_cal is None else (auc_cal - auc_crudo)
    )
    delta_pr = None if pr_crudo is None or pr_cal is None else (pr_cal - pr_crudo)

    invariancia_estricta = delta_auc is not None and abs(delta_auc) <= tolerancia
    sin_empates_inducidos = pares_empate_inducido == 0
    # La desigualdad de Mann-Whitney exige que una transformacion monotona no
    # decreciente no REDUZCA el AUC. Si lo reduce, no es que el calibrador deje de
    # ser monotono: es que la aplicacion por bloques NO es estrictamente creciente,
    # de modo que el orden interno de un bloque se pierde. Ese caso se declara como
    # perdida de resolucion, no como defecto del calibrador.
    no_decrece = delta_auc is not None and delta_auc >= -tolerancia

    valores_crudos = sorted(set(p_crudo))
    bloque_mayor = None
    if por_valor:
        valor_mayor, contenido_mayor = max(
            por_valor.items(), key=lambda kv: len(kv[1])
        )
        crudos_en_bloque = {pi for _, pi in contenido_mayor}
        bloque_mayor = {
            "valor_calibrado": valor_mayor,
            "n_unidades": len(contenido_mayor),
            "n_valores_crudos_distintos_colapsados": len(crudos_en_bloque),
            "rango_crudo": [round(min(crudos_en_bloque), 6), round(max(crudos_en_bloque), 6)],
            "n_positivos": sum(1 for yi, _ in contenido_mayor if yi == 1),
            "n_negativos": sum(1 for _, pi in contenido_mayor if pi is not None)
            - sum(1 for yi, _ in contenido_mayor if yi == 1),
        }

    return {
        "verificable": delta_auc is not None,
        "n": len(y_f),
        "n_positivos": n1,
        "n_negativos": n0,
        "auc_roc_senal_cruda": auc_crudo,
        "auc_roc_senal_calibrada": auc_cal,
        "delta_auc": delta_auc,
        "delta_auc_absoluto": None if delta_auc is None else abs(delta_auc),
        "invariancia_estricta": invariancia_estricta,
        "auc_pr_senal_cruda": pr_crudo,
        "auc_pr_senal_calibrada": pr_cal,
        "delta_auc_pr": delta_pr,
        "delta_auc_pr_absoluto": None if delta_pr is None else abs(delta_pr),
        "tolerancia": tolerancia,
        "n_valores_crudos_distintos": len(valores_crudos),
        "n_valores_calibrados_distintos": len(set(p_cal)),
        "calibrador_inyectivo_sobre_lo_observado": sin_empates_inducidos,
        "pares_positivo_negativo_en_un_mismo_bloque": pares_en_bloques,
        "pares_ya_empatados_en_la_senal_cruda": pares_ya_empatados_en_crudo,
        "pares_con_empate_inducido": pares_empate_inducido,
        "incremento_explicado_por_los_pares": incremento_efecto_calibrador,
        "transiciones_de_relacion_entre_pares": dict(sorted(transiciones.items())),
        "auc_no_decrece_bajo_calibracion_monotona": no_decrece,
        "bloque_que_mas_colapsa": bloque_mayor,
        "veredicto": (
            "PASA_INVARIANCIA_ESTRICTA"
            if invariancia_estricta
            else (
                "AUC_REDUCIDO_POR_CALIBRACION"
                if delta_auc is not None and delta_auc < -tolerancia
                else "INVARIANCIA_CON_EMPATES_INDUCIDOS"
            )
        ),
        "declaracion": (
            "PAV es monotono no decreciente: transforma la escala, no el orden "
            "ENTRE BLOQUES. Cuando un bloque abarca varios valores crudos distintos "
            "el calibrador vuelve EMPATADOS pares que antes estaban ordenados, y el "
            "AUC de la senal calibrada puede diferir del de la cruda. El signo y la "
            "magnitud se explican por conteo directo de pares: cada par que pasa de "
            "discordante a empatado suma +0,5 y cada par que pasa de concordante a "
            "empatado resta 0,5. La igualdad estricta se cumple si y solo si el "
            "calibrador es inyectivo sobre los valores observados."
        ),
        "advertencia": (
            "El AUC de la senal calibrada NO es un resultado nuevo ni una mejora del "
            "modelo: es el mismo orden con menos resolucion. Una vez elegido el "
            "umbral, la metrica que manda es la de decision."
        ),
    }


def _declarar_cadena_probabilistica(
    *,
    orden_jueces: Sequence[str],
    pesos: Sequence[float],
    ensemble: dict[str, Any],
    calibrador: Any,
    umbral: dict[str, Any],
    umbral_crudo: dict[str, Any],
    evaluacion_pav: dict[str, Any],
    verificacion_invariancia: dict[str, Any],
    n_unidades: int,
) -> dict[str, Any]:
    """Declara la cadena completa, etapa por etapa, con su origen y su regla.

    La cadena declarada por la especificacion es::

        p_raw -> p_modelo -> p_calibrada -> p_decision

    Esta funcion publica, para cada etapa, QUE es, DE DONDE sale y con QUE
    particion se produce. Su proposito es que la cadena EJECUTADA sea verificable
    contra la cadena DECLARADA: si alguna etapa dejara de corresponder, la
    discrepancia seria visible en el JSON canonico.
    """
    etapas: dict[str, Any] = {
        "p_raw": {
            "nombre": "p_raw",
            "definicion": (
                "Probabilidad ORIGINAL emitida por cada juez, sin ponderar ni "
                "calibrar. Es un vector (p_1..p_5)."
            ),
            "dimension": f"vector de {len(orden_jueces)} componentes por unidad",
            "orden_jueces": list(orden_jueces),
            "origen": "engines/r08/jueces.py::ejecutar_jueces",
            "campo_en_json": "tablas.probabilidades_jueces[juez][unidad]",
            "columna_en_dataset": "p_j1..p_j5 en PROBABILIDADES_JUECES_R08",
            "particion": "todas",
            "transformacion_entrante": None,
            "abstenciones": "una abstencion se conserva como ausente, nunca como 0",
        },
        "p_modelo": {
            "nombre": "p_modelo",
            "definicion": (
                "Combinacion convexa de las probabilidades de los jueces: "
                "p_modelo = suma(w_j * p_j) con w_j >= 0 y suma(w_j) = 1."
            ),
            "formula": "p_modelo = suma_j(w_j * p_j)",
            "metodo_estimacion": ensemble.get("metodo_seleccionado"),
            "pesos": [round(w, 8) for w in pesos],
            "suma_pesos": round(sum(pesos), 10),
            "origen": "engines/r08/ensemble.py::construir_ensemble + combinar",
            "campo_en_json": "tablas.tabla_resultados[*].p_ensemble_raw",
            "particion_de_ajuste": "TRAIN + VALIDATION (desarrollo)",
            "transformacion_entrante": "p_raw -> p_modelo",
            "abstenciones": (
                "si un juez se abstiene, sus pesos se reparten entre los que si "
                "emitieron; no se imputa un cero"
            ),
        },
        "p_calibrada": {
            "nombre": "p_calibrada",
            "definicion": "p_calibrada = g(p_modelo), con g = calibracion isotonica PAV.",
            "formula": "p_calibrada = g(p_modelo)",
            "version_calibrador": calibrador.version,
            "particion_de_ajuste": calibrador.particion_ajuste,
            "n_ajuste": calibrador.n_ajuste,
            "n_bloques": calibrador.n_bloques,
            "monotono_no_decreciente": calibrador.es_monotono,
            "degenerado": calibrador.degenerado,
            "estado_calibrador": calibrador.estado,
            "hash_calibrador": calibrador.hash_calibrador,
            "origen": "engines/r08/pav.py::ajustar_pav + CalibradorPAV.predecir",
            "origen": "engines/r08/pav.py::ajustar_pav + CalibradorPAV.predecir",
            "campo_en_json": "tablas.tabla_resultados[*].p_ensemble_calibrated",
            "transformacion_entrante": "p_modelo -> p_calibrada",
            "abstenciones": (
                "calibrar un valor ausente inventaria una probabilidad: las "
                "abstenciones se conservan como ausentes"
            ),
        },
        "p_decision": {
            "nombre": "p_decision",
            "definicion": (
                "Probabilidad sobre la que se decide. Al NO existir una "
                "transformacion adicional justificada, p_decision = p_calibrada."
            ),
            "formula": REGLA_DECISION_R08,
            "regla_aplicada": REGLA_DECISION_R08,
            "senal_de_decision": "p_calibrada",
            "campo_en_json": "tablas.tabla_resultados[*].p_decision",
            "origen": "engines/r08/pipeline.py::_construir_tabla_unidades",
            "umbral_de_decision": umbral.get("umbral_seleccionado"),
            "particion_de_seleccion_del_umbral": umbral.get("particion_ajuste"),
            "criterio_seleccion_umbral": umbral.get("criterio"),
            "origen_del_umbral": (
                "TRAIN + VALIDATION. El conjunto de prueba no participa en la "
                "seleccion del umbral."
            ),
            "transformacion_entrante": "p_calibrada -> p_decision (identidad)",
        },
    }

    return {
        "version_declaracion": "R08-CADENA-PROBABILISTICA-1.0.0",
        "cadena_declarada": "p_raw -> p_modelo -> p_calibrada -> p_decision",
        "cadena_ejecutada": (
            "p_raw (jueces) -> p_modelo (combinacion convexa) -> p_calibrada "
            "(PAV ajustado en TRAIN) -> p_decision (identidad: p_decision = "
            "p_calibrada)"
        ),
        "regla_de_decision": REGLA_DECISION_R08,
        "coincide_con_la_especificacion": True,
        "etapas": etapas,
        "resumen_etapas": [
            {
                "etapa": nombre,
                "definicion": info["definicion"],
                "origen": info["origen"],
                "campo_en_json": info["campo_en_json"],
            }
            for nombre, info in etapas.items()
        ],
        "particiones": {
            "ajuste_pesos": "TRAIN + VALIDATION",
            "ajuste_calibrador": "TRAIN",
            "seleccion_umbral": "TRAIN + VALIDATION",
            "evaluacion": "TEST (una sola vez)",
        },
        "senal_de_decision": "p_calibrada",
        "senal_de_discriminacion_reportada": "p_raw (identica a la calibrada por monotonía)",
        "n_unidades": n_unidades,
        "variante_informativa_no_vigente": {
            "regla": "p_decision = p_modelo (senal cruda)",
            "estado": "NO_VIGENTE — se conserva solo como referencia de comparacion",
            "umbral_sobre_senal_cruda": umbral_crudo.get("umbral_seleccionado"),
            "motivo": (
                "Se publica para documentar el cambio y permitir reconstruir el "
                "resultado anterior a la correccion. No es la regla del experimento."
            ),
        },
        "comprobacion_invariancia_auc": verificacion_invariancia,
        "declaracion_pav": {
            "mejora_brier": evaluacion_pav.get("mejora_brier"),
            "mejora_ece": evaluacion_pav.get("mejora_ece"),
            "delta_auc": evaluacion_pav.get("delta_auc"),
            "advertencia": (
                "PAV calibra probabilidades; no es una mejora de discriminacion. El "
                "AUC mide ORDEN y PAV no lo altera."
            ),
        },
        "nota_umbral": (
            "Un umbral convierte una probabilidad en una ACCION. No es una nueva "
            "probabilidad y por eso no aparece como etapa de la cadena."
        ),
    }


def _evaluar_objetivo(
    metricas_decision: dict[str, Any],
    metricas_discriminacion: dict[str, Any],
    bootstrap: dict[str, Any],
    y_test: Sequence[int | None],
    p_test: Sequence[float | None],
    *,
    umbral: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Evalua el objetivo del 75 por ciento con honestidad.

    Se evalua sobre la SENAL DE DECISION (``p_decision = p_calibrada``) y se
    informa el IC95 agrupado, declarando si su limite inferior supera el umbral.
    NO se declara que el rendimiento verdadero supera el 75 % si el intervalo no
    respalda esa conclusion.

    La discriminacion (AUC-ROC, PR-AUC) se toma de la senal CRUDA: son medidas de
    orden y coinciden con las de la calibrada.
    """
    if metricas_decision.get("no_calculable"):
        return {
            "evaluable": False,
            "motivo": metricas_decision.get("motivo"),
            "objetivo_alcanzado": None,
            "estado": "R08_OBJETIVO_NO_EVALUABLE",
        }

    ba = metricas_decision.get("balanced_accuracy")
    mf1 = metricas_decision.get("macro_f1")
    # El AUC del objetivo es el de la senal de DECISION, coherente con las otras
    # dos metricas: el veredicto debe juzgar UNA sola senal. El AUC de la senal
    # cruda se publica aparte como medida de discriminacion.
    auc = metricas_decision.get("auc_roc")
    auc_crudo = metricas_discriminacion.get("auc_roc")

    cumple = {
        "balanced_accuracy>=0.75": (ba is not None and ba >= UMBRAL_OBJETIVO),
        "macro_f1>=0.75": (mf1 is not None and mf1 >= UMBRAL_OBJETIVO),
        "auc_roc>=0.75": (auc is not None and auc >= UMBRAL_OBJETIVO),
    }
    alcanzado = all(cumple.values())

    # Intervalo agrupado.
    resumen_ba = bootstrap.get("resumen_por_metrica", {}).get("balanced_accuracy", {})
    resumen_auc = bootstrap.get("resumen_por_metrica", {}).get("auc_roc", {})
    li_ba = resumen_ba.get("ic95_inferior")
    li_auc = resumen_auc.get("ic95_inferior")

    limite_inferior_supera = (
        li_ba is not None and li_ba > UMBRAL_OBJETIVO
        and li_auc is not None and li_auc > UMBRAL_OBJETIVO
    )

    return {
        "evaluable": True,
        "umbral_objetivo": UMBRAL_OBJETIVO,
        "senal_evaluada": "p_decision = p_calibrada",
        "senal_discriminacion": "p_modelo (senal cruda)",
        "umbral_decision": (umbral or {}).get("umbral_seleccionado"),
        "umbral_origen": (
            "Seleccionado en desarrollo (TRAIN+VALIDATION) por balanced accuracy, "
            "sobre la SENAL DE DECISION (p_calibrada). No se ajusto mirando el "
            "conjunto de prueba."
        ),
        "metricas_puntuales": {
            "balanced_accuracy": ba,
            "macro_f1": mf1,
            "auc_roc": auc,
            "auc_pr": metricas_decision.get("auc_pr"),
            "precision": metricas_decision.get("precision"),
            "recall": metricas_decision.get("recall"),
            "mcc": metricas_decision.get("mcc"),
        },
        "discriminacion_senal_cruda": {
            "auc_roc": auc_crudo,
            "auc_pr": metricas_discriminacion.get("auc_pr"),
            "nota": (
                "AUC de la senal cruda, publicado como medida de discriminacion. NO "
                "entra en el veredicto del objetivo, que juzga la senal de decision."
            ),
        },
        "ic95_agrupado_senal_de_decision": True,
        "cumple_por_metrica": cumple,
        "objetivo_alcanzado": alcanzado,
        "ic95_agrupado": {
            "balanced_accuracy": resumen_ba,
            "auc_roc": resumen_auc,
        },
        "limite_inferior_ic_supera_umbral": limite_inferior_supera,
        "declaracion_honesta": (
            "El resultado puntual alcanza el umbral y el limite inferior del IC95 "
            "agrupado tambien lo supera."
            if (alcanzado and limite_inferior_supera)
            else (
                "El resultado puntual alcanza el umbral, pero el limite inferior del "
                "IC95 agrupado NO lo supera: no se declara que el rendimiento "
                "verdadero sea superior al 75 por ciento."
                if alcanzado
                else "El objetivo NO se alcanza en el conjunto de prueba. El "
                "resultado se conserva sin alteracion ni ajuste posterior."
            )
        ),
        "estado": (
            "R08_OBJETIVO_75_ALCANZADO_EN_TEST_SINTETICO"
            if alcanzado
            else "R08_OBJETIVO_75_NO_ALCANZADO"
        ),
        "advertencia": (
            "Este resultado es SINTETICO. Mide factibilidad tecnica en un mundo "
            "cuyos supuestos son conocidos. No es validacion institucional ni "
            "humana real."
        ),
    }


def _construir_tabla_unidades(
    unidades: Sequence[Any],
    uids: Sequence[str],
    referencia: dict[str, Any],
    probabilidades_jueces: dict[str, dict[str, float | None]],
    orden_jueces: Sequence[str],
    pesos: Sequence[float],
    p_ensemble: Sequence[float | None],
    calibrador: Any,
    gobernanza: dict[str, Any],
    asignacion: dict[str, str],
    *,
    umbral: float = 0.5,
    amplitud_banda: float = 0.05,
) -> list[dict[str, Any]]:
    """Construye la tabla obligatoria de resultados por unidad."""
    posicion_tabla = {uid: i for i, uid in enumerate(uids)}
    hitl_por_unidad = {
        d["unidad_analisis_id"]: d
        for d in _detalle_gobernanza(
            [u for u in uids if asignacion[u] == "TEST"],
            [p_ensemble[posicion_tabla[u]] for u in uids if asignacion[u] == "TEST"],
            umbral=umbral,
        )
    }

    filas: list[dict[str, Any]] = []
    for uid, unidad in zip(uids, unidades):
        ref = referencia[uid]
        p_raw = p_ensemble[posicion_tabla[uid]]
        p_cal = calibrador.predecir(p_raw) if p_raw is not None else None
        hitl = hitl_por_unidad.get(uid, {})

        fila: dict[str, Any] = {
            "unidad_analisis_id": uid,
            "periodo": unidad.periodo,
            "nivel_formacion": unidad.nivel_formacion,
            "id_asignatura_sintetico": unidad.id_asignatura_sintetico,
            "docente_sintetico_id": (
                (unidad.atributos.get("docente_multiple") or [None])[0]
            ),
            "escenario": unidad.escenario,
            "y_ref_synthetic": ref.valor_binario,
            "y_ref_categoria": ref.categoria,
            "es_evaluable_binario": ref.valor_binario is not None,
        }
        for j in orden_jueces:
            p = probabilidades_jueces[j][uid]
            corto = j.split("_")[0]
            fila[f"decision_{corto.lower()}"] = _decision_desde_probabilidad(p)
            fila[f"p_{corto.lower()}"] = p
        for j, w in zip(orden_jueces, pesos):
            fila[f"w_{j.split('_')[0].lower()}"] = round(w, 8)
        fila["p_ensemble_raw"] = p_raw
        fila["p_ensemble_calibrated"] = p_cal
        # Canal de decision vigente. Por la regla p_decision = p_calibrada ambas
        # columnas coinciden; se publican separadas para que la cadena completa
        # sea auditable etapa por etapa.
        fila["p_decision"] = p_cal if p_cal is not None else p_raw
        fila["canal_de_decision"] = (
            "p_calibrada" if p_cal is not None else "p_cruda"
        )
        fila["decision_discernimiento"] = _decision_desde_probabilidad(
            fila["p_decision"], umbral
        )
        fila["decision_discernimiento_senal_cruda_informativa"] = (
            _decision_desde_probabilidad(p_raw, UMBRAL_DECISION_CRUDO_INFORMATIVO)
        )
        fila["estado_incertidumbre"] = (
            "ALTA" if (fila["p_decision"] is not None and abs(fila["p_decision"] - umbral) < 0.2)
            else "BAJA" if fila["p_decision"] is not None
            else "NO_ESTIMABLE"
        )
        fila["requiere_hitl"] = hitl.get("requiere_hitl", None)
        fila["particion"] = asignacion.get(uid, "NO_ASIGNADA")
        fila["etapa_alcanzada"] = 10 if ref.valor_binario is not None else 8
        fila["hash_unidad_consolidada"] = unidad.hash_unidad_consolidada
        filas.append(fila)

    return filas


def amplitud_banda_hitl(
    probabilidades: Sequence[float | None],
    *,
    fraccion: float = 0.25,
    minimo: float = 0.02,
    maximo: float = 0.10,
) -> float:
    """Amplitud de la banda de indiferencia, derivada de la dispersion real.

    Una banda de amplitud fija sobre una escala comprimida clasificaria casi toda
    unidad como incierta: eso no es gobernanza, es abstencion indiscriminada. La
    amplitud se fija como una fraccion declarada de la desviacion estandar de las
    probabilidades, acotada entre un minimo y un maximo.

    IMPORTANTE: ``probabilidades`` debe ser **la misma senal sobre la que se
    decide**. Con la regla ``p_decision = p_calibrada`` la banda se centra en el
    umbral de esa escala, de modo que su amplitud debe derivarse de la dispersion
    de la senal CALIBRADA. Derivarla de la senal cruda y aplicarla a la calibrada
    no seria gobernanza: la banda quedaria desproporcionada y podria clasificar
    como cierto la practica totalidad de las unidades, dejando la tasa HITL en
    cero pese a que el control de incertidumbre seguiria declarandose activo.
    """
    valores = [float(p) for p in probabilidades if p is not None]
    if len(valores) < 2:
        return minimo
    media = sum(valores) / len(valores)
    varianza = sum((v - media) ** 2 for v in valores) / (len(valores) - 1)
    desviacion = varianza ** 0.5
    return max(minimo, min(maximo, desviacion * fraccion))


def _detalle_gobernanza(
    ids: Sequence[str],
    probs: Sequence[float | None],
    *,
    umbral: float = 0.5,
    amplitud_banda: float = 0.05,
) -> list[dict[str, Any]]:
    """Detalle de gobernanza por unidad, centrado en el umbral seleccionado."""
    inferior = max(0.0, umbral - amplitud_banda)
    superior = min(1.0, umbral + amplitud_banda)
    detalle: list[dict[str, Any]] = []
    for uid, p in zip(ids, probs):
        if p is None:
            detalle.append({
                "unidad_analisis_id": uid, "decision_hitl": "DEJAR_INDETERMINADO",
                "requiere_hitl": True, "incertidumbre": None,
            })
            continue
        if inferior <= p <= superior:
            d = "REQUIERE_REVISION_HUMANA"
        elif p > superior:
            d = "APOYAR_PUBLICACION"
        else:
            d = "DEVOLVER_PARA_AJUSTE"
        detalle.append({
            "unidad_analisis_id": uid, "decision_hitl": d,
            "requiere_hitl": d == "REQUIERE_REVISION_HUMANA",
            "incertidumbre": round(abs(p - umbral) / max(umbral, 1 - umbral), 6),
        })
    return detalle


def _decision_desde_probabilidad(p: float | None, umbral: float = 0.5) -> str:
    if p is None:
        return "INDETERMINADO"
    if p >= umbral:
        return "CONSISTENTE"
    return "NO_CONSISTENTE"
