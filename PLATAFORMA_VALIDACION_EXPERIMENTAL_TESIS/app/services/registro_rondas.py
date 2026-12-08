"""Registro de rondas experimentales R01 a R05.

Este módulo es la **fuente única** de la información de cada ronda para el portal.
Su propósito es que el usuario pueda seleccionar una ronda y ver **exclusivamente**
sus resultados, sin mezclarlos con los de otra.

**Los diez identificadores que no son intercambiables.** El encargo lo exige de
forma expresa, y hay razones medidas para ello: entre las rondas históricas existe
una carpeta cuyo nombre físico no coincide con su identificador interno de
ejecución, dos rondas cuyo nombre de carpeta comparte sufijo, y una ronda cuyo
nombre de carpeta contiene el sufijo de otra. Confundirlos produciría atribuir a
una ronda las cifras de otra, que es el defecto que el Sprint 1 se construyó para
prevenir.

**Lo ausente se declara.** Cada ronda histórica tiene lagunas documentales
—semillas de bootstrap no registradas, métricas no publicadas, integridad con
discrepancias—. Se declaran `NO_DOCUMENTADO` o `NO_DISPONIBLE` con su motivo; no
se completan con valores inferidos.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

#: Estados posibles de un prerrequisito o de un dato.
CUMPLE = "CUMPLE"
NO_CUMPLE = "NO_CUMPLE"
NO_DISPONIBLE = "NO_DISPONIBLE"
NO_DOCUMENTADO = "NO_DOCUMENTADO"
NO_APLICA = "NO_APLICA"

#: Estados de validación, independientes entre sí.
VALIDACION_SINTETICA = "SINTETICA"
VALIDACION_AGENTICA = "AGENTICA"
VALIDACION_HUMANA = "HUMANA"
VALIDACION_INSTITUCIONAL = "INSTITUCIONAL"


@dataclass(frozen=True, slots=True)
class Identificadores:
    """Los diez identificadores que deben permanecer diferenciados.

    Confundirlos atribuiría a una ronda los resultados de otra.
    """

    logico: str
    carpeta_fisica: str
    run_id: str
    periodo: str
    origen_datos: str
    alcance_muestra: str
    tipo_referencia: str
    estado_validacion: str
    version_algoritmo: str
    fecha_ejecucion: str

    def como_diccionario(self) -> dict[str, str]:
        return {
            "identificador_logico": self.logico,
            "nombre_fisico_carpeta": self.carpeta_fisica,
            "identificador_interno_ejecucion": self.run_id,
            "periodo_academico": self.periodo,
            "origen_de_los_datos": self.origen_datos,
            "alcance_de_la_muestra": self.alcance_muestra,
            "tipo_de_referencia": self.tipo_referencia,
            "estado_de_validacion": self.estado_validacion,
            "version_del_algoritmo": self.version_algoritmo,
            "fecha_de_ejecucion": self.fecha_ejecucion,
        }


@dataclass(frozen=True, slots=True)
class Prerrequisito:
    """Un prerrequisito de la ronda, con su estado y su motivo."""

    nombre: str
    estado: str
    detalle: str

    def como_diccionario(self) -> dict[str, str]:
        return {"nombre": self.nombre, "estado": self.estado, "detalle": self.detalle}


@dataclass(frozen=True, slots=True)
class Validacion:
    """Estado de una naturaleza de validación, con su evidencia."""

    naturaleza: str
    estado: str
    evidencia: str

    def como_diccionario(self) -> dict[str, str]:
        return {
            "naturaleza": self.naturaleza,
            "estado": self.estado,
            "evidencia": self.evidencia,
        }


@dataclass(frozen=True, slots=True)
class Ronda:
    """Una ronda experimental, con su ficha completa."""

    identificadores: Identificadores
    nombre: str
    objetivo: str
    tipo_datos: str
    estado: str
    responsable: str
    resultados: dict[str, Any] = field(default_factory=dict)
    limitaciones: tuple[str, ...] = ()
    auditoria: dict[str, Any] = field(default_factory=dict)
    prerrequisitos: tuple[Prerrequisito, ...] = ()
    validaciones: tuple[Validacion, ...] = ()
    ejecuciones: tuple[dict[str, Any], ...] = ()
    seleccionable: bool = True
    consultable: bool = False

    def como_diccionario(self) -> dict[str, Any]:
        return {
            "ronda": self.identificadores.logico,
            "nombre": self.nombre,
            "objetivo": self.objetivo,
            "periodo": self.identificadores.periodo,
            "tipo_datos": self.tipo_datos,
            "origen": self.identificadores.origen_datos,
            "estado": self.estado,
            "version_algoritmo": self.identificadores.version_algoritmo,
            "fecha": self.identificadores.fecha_ejecucion,
            "responsable": self.responsable,
            "identificadores": self.identificadores.como_diccionario(),
            "resultados": self.resultados,
            "limitaciones": list(self.limitaciones),
            "auditoria": self.auditoria,
            "prerrequisitos": [p.como_diccionario() for p in self.prerrequisitos],
            "validaciones": [v.como_diccionario() for v in self.validaciones],
            "ejecuciones": list(self.ejecuciones),
            "seleccionable": self.seleccionable,
            "consultable": self.consultable,
        }


def _validaciones_historicas(ronda: str, evidencia: str) -> tuple[Validacion, ...]:
    """Las cuatro naturalezas de validación de una ronda histórica.

    Ninguna ronda histórica tuvo evaluadores humanos reales ni evidencia
    institucional: se declara, no se supone.
    """
    return (
        Validacion(VALIDACION_SINTETICA, CUMPLE, evidencia),
        Validacion(VALIDACION_AGENTICA, CUMPLE, "Actores sintéticos con semilla declarada."),
        Validacion(
            VALIDACION_HUMANA,
            NO_DISPONIBLE,
            "Cero evaluadores humanos reales en la ronda. Declarado por su propia documentación.",
        ),
        Validacion(
            VALIDACION_INSTITUCIONAL,
            NO_DISPONIBLE,
            "Sin evidencia institucional autorizada. La categoría no se emite.",
        ),
    )


# ---------------------------------------------------------------------------
# R01
# ---------------------------------------------------------------------------

R01 = Ronda(
    identificadores=Identificadores(
        logico="R01",
        carpeta_fisica="SPRINT_03_SIMULACION_CORP_2026-1S_R01",
        run_id="SPRINT_03_SIMULACION_CORP_2026-1S_R01",
        periodo="2026-1S",
        origen_datos="DEMO_SINTETICA_CONTROLADA",
        alcance_muestra="600 unidades (500 benchmark + 100 robustez)",
        tipo_referencia="Y_REFERENCIA_SINTETICA",
        estado_validacion="SINTETICA_Y_AGENTICA",
        version_algoritmo="NO_DOCUMENTADO",
        fecha_ejecucion="NO_DOCUMENTADO",
    ),
    nombre="Ronda demostrativa del circuito CORP",
    objetivo="Demostrar el circuito CORP con actores sintéticos sobre la oferta 2026-1S.",
    tipo_datos="SINTETICO",
    estado="DEMO_CORP_SINTETICA_COMPLETA_CON_OBSERVACIONES",
    responsable="Subagentes del proyecto de origen",
    resultados={
        "auc_test": 1.0,
        "brier_post": 0.0,
        "logloss_post": 0.0,
        "ece_post": 0.0,
        "advertencia": (
            "Estas cifras son ARTEFACTOS DEL DISEÑO, declarados por la propia ronda: "
            "el banco es decidible por construcción (225 firmas producen 1 etiqueta) y "
            "la señal toma solo 8 valores. NO son comparables con las demás rondas."
        ),
        "sensibilidad_por_decision": 0.0,
        "fuente": "RESULTADOS_CALIBRACION_SIM.json",
    },
    limitaciones=(
        "El banco es decidible por construcción: AUC 1,0 no mide discernimiento.",
        "La separación fuera de muestra es vacua.",
        "Cuatro artefactos con hash que no verifica, por auto-referencia del sellado.",
    ),
    auditoria={
        "integridad": "72/76 hashes coinciden; 4 no verifican",
        "patron": "Los 4 son artefactos escritos después del sellado del manifiesto.",
    },
    prerrequisitos=(
        Prerrequisito("Fuente de datos", CUMPLE, "Oferta 2026-1S como referencia estructural."),
        Prerrequisito("Particiones TRAIN/TEST", NO_APLICA, "Usó benchmark/robustez y LOO/k-fold."),
        Prerrequisito("Semilla", CUMPLE, "20260101"),
        Prerrequisito("Semilla del bootstrap", NO_DOCUMENTADO, "No registrada en los artefactos."),
        Prerrequisito("Unidad de remuestreo", NO_DOCUMENTADO, "No declarada."),
        Prerrequisito("Evaluadores humanos", NO_DISPONIBLE, "Cero."),
    ),
    validaciones=_validaciones_historicas("R01", "Actores sintéticos declarados."),
    ejecuciones=(
        {
            "run_id": "SPRINT_03_SIMULACION_CORP_2026-1S_R01",
            "fecha": "NO_DOCUMENTADO",
            "version": "NO_DOCUMENTADO",
            "periodo": "2026-1S",
            "nota": "Única ejecución registrada.",
        },
    ),
    consultable=False,
)

# ---------------------------------------------------------------------------
# R02
# ---------------------------------------------------------------------------

R02 = Ronda(
    identificadores=Identificadores(
        logico="R02",
        carpeta_fisica="SPRINT_03_SIMULACION_CORP_2026-1E_R02",
        run_id="SIM_R02_2026-1E_V1",
        periodo="2026-1E",
        origen_datos="DEMO_SINTETICA_CONTROLADA",
        alcance_muestra="1.065 unidades (de 2.123 reales)",
        tipo_referencia="Y_REFERENCIA_SINTETICA",
        estado_validacion="SINTETICA_Y_AGENTICA",
        version_algoritmo="NO_DOCUMENTADO",
        fecha_ejecucion="NO_DOCUMENTADO",
    ),
    nombre="Banco de casos ambiguos",
    objetivo="Construir un banco NO decidible donde el sistema deba dudar y discrepar.",
    tipo_datos="SINTETICO",
    estado="DEMO_R02_FIABILIDAD_DEMOSTRADA",
    responsable="Subagentes del proyecto de origen",
    resultados={
        "auc_test": 0.8205,
        "auc_train": 0.8008,
        "auc_test_ciego": 0.8034,
        "brier_post": 0.1126,
        "ece_post": 0.0329,
        "logloss": NO_DISPONIBLE,
        "motivo_logloss": "El artefacto de métricas de R02 no contiene el campo log_loss.",
        "sensibilidad": 0.6972,
        "especificidad": 0.8488,
        "fuente": "RESULTADOS_METRICAS_R02.json y RESULTADOS_CALIBRACION_R02.json",
    },
    limitaciones=(
        "test_ciego está CONTENIDO en test: no es validación externa independiente.",
        "La verdad del banco proviene de su propio generador.",
        "LogLoss no publicado.",
    ),
    auditoria={
        "integridad": "74/77 hashes coinciden; 3 no verifican",
        "patron": "Escritos después del sellado del manifiesto.",
    },
    prerrequisitos=(
        Prerrequisito("Fuente de datos", CUMPLE, "Oferta 2026-1E, 7.025 filas."),
        Prerrequisito("Particiones", CUMPLE, "train 665 · test 400 · test_ciego 120"),
        Prerrequisito("Anidamiento de particiones", NO_CUMPLE, "test_ciego ⊂ test: declarado."),
        Prerrequisito("Semilla", CUMPLE, "20260107"),
        Prerrequisito("PAV", CUMPLE, "Ajustado solo con train (665), 32 bloques."),
        Prerrequisito("Semilla del bootstrap", CUMPLE, "20261207, 2.000 réplicas."),
        Prerrequisito("Unidad de remuestreo", NO_DOCUMENTADO, "No declarada en el artefacto."),
        Prerrequisito("Evaluadores humanos", NO_DISPONIBLE, "Cero."),
    ),
    validaciones=_validaciones_historicas("R02", "Banco generado con semilla declarada."),
    ejecuciones=(
        {
            "run_id": "SIM_R02_2026-1E_V1",
            "fecha": "NO_DOCUMENTADO",
            "version": "NO_DOCUMENTADO",
            "periodo": "2026-1E",
            "nota": (
                "El identificador interno NO coincide con el nombre de la carpeta. "
                "Se conservan ambos por separado."
            ),
        },
    ),
    consultable=True,
)

# ---------------------------------------------------------------------------
# R03
# ---------------------------------------------------------------------------

R03 = Ronda(
    identificadores=Identificadores(
        logico="R03",
        carpeta_fisica="SPRINT_03_SIMULACION_CORP_2026-1S_R03",
        run_id="NO_DECLARADO",
        periodo="2026-1S",
        origen_datos="SINTETICO",
        alcance_muestra="1.544 unidades en el banco",
        tipo_referencia="Y_REFERENCIA_SINTETICA",
        estado_validacion="SINTETICA_Y_AGENTICA",
        version_algoritmo="NO_DOCUMENTADO",
        fecha_ejecucion="NO_DOCUMENTADO",
    ),
    nombre="Evaluación adversarial y calibración CORP",
    objetivo="Evaluación adversarial, discernimiento y calibración CORP sobre 2026-1S.",
    tipo_datos="SINTETICO",
    estado="DEMO_CORP_R03_COMPLETA_CON_OBSERVACIONES",
    responsable="Subagentes del proyecto de origen",
    resultados={
        "auc_test": 0.6616,
        "auc_train": 0.7662,
        "auc_validation": 0.7235,
        "auc_test_ciego": 0.6602,
        "logloss_test": 0.9711,
        "ece_antes_test": 0.0648,
        "ece_despues_test": 0.0883,
        "lectura_honesta": (
            "El ECE EMPEORA en TEST (0,0648 → 0,0883). La ronda lo declara en lugar "
            "de ocultarlo. Es la lectura más honesta de las cinco rondas."
        ),
        "fuente": "RESULTADOS_METRICAS_R03.json",
    },
    limitaciones=(
        "Circularidad residual crítica: I(clase;fenotipo|evidencia) = 0,5227 frente al criterio ≤ 0,05.",
        "Los tamaños de partición de los artefactos NO coinciden entre sí ni con el informe.",
        "Dos valores de cobertura binaria (0,6023 y 0,6108) para la misma ronda.",
        "BATCH 9 no existe.",
    ),
    auditoria={
        "integridad": "90/90 hashes coinciden: la única ronda con integridad perfecta.",
        "discrepancia": "Tres valores distintos de tamaño de partición entre artefactos e informe.",
    },
    prerrequisitos=(
        Prerrequisito("Fuente de datos", CUMPLE, "Oferta 2026-1S."),
        Prerrequisito("Particiones", CUMPLE, "TRAIN 923 · VAL 235 · TEST 232 · CIEGO 154"),
        Prerrequisito("Fuga entre particiones", CUMPLE, "18 intersecciones nulas, veredicto PASA."),
        Prerrequisito("Semilla", CUMPLE, "20260103"),
        Prerrequisito("PAV", CUMPLE, "Ajustado solo con TRAIN (566), 47 bloques."),
        Prerrequisito("Semilla del bootstrap", NO_DOCUMENTADO, "No registrada."),
        Prerrequisito("Evaluadores humanos", NO_DISPONIBLE, "Cero."),
    ),
    validaciones=_validaciones_historicas("R03", "Banco sintético con 17 estratos."),
    ejecuciones=(
        {
            "run_id": "NO_DECLARADO",
            "fecha": "NO_DOCUMENTADO",
            "version": "NO_DOCUMENTADO",
            "periodo": "2026-1S",
            "nota": "No declara un campo de identificador interno de ejecución.",
        },
    ),
    consultable=True,
)

# ---------------------------------------------------------------------------
# R04 original
# ---------------------------------------------------------------------------

R04_ORIGINAL = Ronda(
    identificadores=Identificadores(
        logico="R04",
        carpeta_fisica="SPRINT_03_SIMULACION_CORP_2026-1S_R04",
        run_id="NO_DECLARADO",
        periodo="2026-1S",
        origen_datos="SINTETICO",
        alcance_muestra="4.274 unidades desde 31.944 actividades",
        tipo_referencia="Y_REFERENCIA_SINTETICA",
        estado_validacion="SINTETICA_Y_AGENTICA",
        version_algoritmo="NO_DOCUMENTADO",
        fecha_ejecucion="NO_DOCUMENTADO",
    ),
    nombre="Reconstrucción con protección de datos desde el origen",
    objetivo="Reconstruir el experimento con protección de datos y auditoría con autoridad de bloqueo.",
    tipo_datos="SINTETICO",
    estado="R04_COMPLETADO_CON_LIMITACIONES",
    responsable="Cinco roles F1–F5 y cuatro subagentes",
    resultados={
        "auc_test": 0.5914,
        "ic95_auc_test": [0.5428, 0.6309],
        "brier_post": 0.206872,
        "logloss": 0.603231,
        "ece_antes": 0.270696,
        "ece_despues": 0.028803,
        "sensibilidad": 0.0,
        "umbral_youden": 0.26,
        "fuente": "RESUMEN_A_por_asignatura_R04.json",
    },
    limitaciones=(
        "Sin validación humana ni institucional.",
        "Discriminación modesta: AUC ≈ 0,59.",
        "El decisor no clasifica con el umbral contractual.",
        "Tres generaciones distintas de cifras de integridad (203 / 238 / 259).",
    ),
    auditoria={
        "veredicto": "APRUEBA_CON_CONDICIONES",
        "integridad": "258/259 hashes coinciden; 1 no verifica.",
        "cifras_de_integridad": "NO_REUTILIZABLES: tres generaciones distintas.",
    },
    prerrequisitos=(
        Prerrequisito("Fuente de datos", CUMPLE, "Oferta 2026-1S, SHA-256 verificado."),
        Prerrequisito("Particiones", CUMPLE, "TRAIN 2.564 · VAL 641 · TEST 641 · CIEGO 428"),
        Prerrequisito("Semilla", CUMPLE, "Declarada por rol."),
        Prerrequisito("PAV", CUMPLE, "Solo TRAIN, 20 bloques, no invariante."),
        Prerrequisito("Bootstrap agrupado", CUMPLE, "Por ASIGNATURA_TOKEN, 2.000 réplicas."),
        Prerrequisito("Semilla del bootstrap", NO_DOCUMENTADO, "No registrada."),
        Prerrequisito("Evaluadores humanos", NO_DISPONIBLE, "Cero."),
    ),
    validaciones=_validaciones_historicas("R04", "Cinco roles sintéticos F1–F5."),
    ejecuciones=(
        {
            "run_id": "NO_DECLARADO",
            "fecha": "NO_DOCUMENTADO",
            "version": "NO_DOCUMENTADO",
            "periodo": "2026-1S",
            "nota": "Ejecución original. No debe confundirse con R04 reintento.",
        },
    ),
    consultable=True,
)

# ---------------------------------------------------------------------------
# R04 reintento
# ---------------------------------------------------------------------------

R04_REINTENTO = Ronda(
    identificadores=Identificadores(
        logico="R04-RT01",
        carpeta_fisica="SPRINT_03_SIMULACION_CORP_2026-1S_R04_REINTENTO_01",
        run_id="R04_REINTENTO_01 (sufijo interno _RT01)",
        periodo="2026-1S",
        origen_datos="SIMULACION_SINTETICA_DE_ROLES",
        alcance_muestra="4.274 expedientes y 15.859 versiones",
        tipo_referencia="Y_REFERENCIA_SINTETICA",
        estado_validacion="SINTETICA_Y_AGENTICA",
        version_algoritmo="1.0.0 (implícita)",
        fecha_ejecucion="2026-12-08",
    ),
    nombre="Ciclo institucional completo como objeto de estudio",
    objetivo="Reintento que incorpora el ciclo institucional completo al objeto de estudio.",
    tipo_datos="SINTETICO",
    estado="R04_REINTENTO_COMPLETADO_SIMULACION_ROLES",
    responsable="Cuatro actores simulados con dos rúbricas invertidas",
    resultados={
        "evento_1_auc_test": 0.928872,
        "evento_1_ic95": [0.908482, 0.947516],
        "evento_1_ece_antes": 0.284817,
        "evento_1_ece_despues": 0.015613,
        "evento_2_auc_test": 0.515601,
        "valor_p_empirico": 0.004975,
        "replicas_h0": 200,
        "cohen_kappa": -0.021882,
        "fuente": "CORP_RT01.json y CONTRASTE_H0_RT01.json",
    },
    limitaciones=(
        "Los actores son SIMULACION_SINTETICA: no hay evaluación humana real.",
        "El Evento 2 discrimina poco: AUC 0,5156.",
        "Grilla de sensibilidad declarada y no ejecutada.",
        "17 hallazgos de auditoría adversaria, 4 críticos, todos abiertos.",
    ),
    auditoria={
        "veredicto": "BLOQUEA",
        "integridad": "135/135 hashes coinciden: integridad perfecta.",
        "hallazgos": "17 hallazgos: 4 críticos, 6 altos, 5 medios, 2 bajos.",
        "hallazgos_destacados": (
            "Un AUC 0,5000 publicado como resultado negativo era el COLAPSO del "
            "calibrador PAV. El ECE no superaba al de una constante trivial."
        ),
    },
    prerrequisitos=(
        Prerrequisito("Fuente de datos", CUMPLE, "Oferta 2026-1S, SHA-256 verificado."),
        Prerrequisito("Particiones", CUMPLE, "Agrupadas por unidad; fuga entre particiones = 0."),
        Prerrequisito("PAV", CUMPLE, "Solo TRAIN, 8 bloques."),
        Prerrequisito("Bootstrap agrupado", CUMPLE, "Por unidad, 2.000 réplicas."),
        Prerrequisito("Semilla del bootstrap", NO_DOCUMENTADO, "No registrada."),
        Prerrequisito("Evaluadores humanos", NO_DISPONIBLE, "Cero."),
        Prerrequisito("Grilla de sensibilidad", NO_CUMPLE, "Declarada y no ejecutada."),
    ),
    validaciones=_validaciones_historicas("R04-RT01", "Cuatro actores simulados declarados."),
    ejecuciones=(
        {
            "run_id": "R04_REINTENTO_01",
            "fecha": "2026-12-08",
            "version": "1.0.0",
            "periodo": "2026-1S",
            "nota": "Ejecución distinta de R04 original. Se conservan ambas.",
        },
    ),
    consultable=True,
)

# ---------------------------------------------------------------------------
# R05
# ---------------------------------------------------------------------------

R05 = Ronda(
    identificadores=Identificadores(
        logico="R05",
        carpeta_fisica="SPRINT_02_R05_DISCERNIMIENTO",
        run_id="R05-OFERTA-2026-1S-V1 / R05-OFERTA-2026-1E-V1",
        periodo="2026-1S y 2026-1E",
        origen_datos="OFERTA_ACADEMICA_REAL",
        alcance_muestra="6.397 unidades desde 38.969 registros",
        tipo_referencia="Y_REFERENCIA_SINTETICA",
        estado_validacion="SINTETICA_Y_AGENTICA",
        version_algoritmo="R05_ALGORITMO_GENERAL 1.0.0 + perfil R05_OFERTA_ACADEMICA 1.0.0",
        fecha_ejecucion="2026-12-08",
    ),
    nombre="Discernimiento institucional configurable",
    objetivo=(
        "Construir el algoritmo de discernimiento en dos versiones: un núcleo general "
        "independiente del dominio y un perfil especializado en oferta académica."
    ),
    tipo_datos="REAL (oferta académica, solo lectura)",
    estado="R05_EJECUTADO_SOBRE_FUENTES_REALES",
    responsable="AGENTE_ARQUITECTO_PRINCIPAL_SPRINT_02_R05",
    resultados={
        "2026-1S": {
            "registros": 31944,
            "unidades": 4274,
            "eventos": 59836,
            "decisiones": {
                "DISCERNIDO": 241,
                "INDETERMINADO": 4030,
                "CONTRADICCION_ABIERTA": 3,
            },
            "unidades_nivel_mixto": 3,
            "fuente_no_modificada": True,
        },
        "2026-1E": {
            "registros": 7025,
            "unidades": 2123,
            "eventos": 29722,
            "decisiones": {
                "DISCERNIDO": 1992,
                "INDETERMINADO": 128,
                "EVIDENCIA_INSUFICIENTE": 3,
            },
            "unidades_nivel_mixto": 8,
            "fuente_no_modificada": True,
        },
        "total_eventos": 89558,
        "total_unidades": 6397,
    },
    limitaciones=(
        "El nivel académico es DERIVADO: la fuente no contiene columna de nivel.",
        "El 94,3 % de las unidades de 2026-1S queda INDETERMINADO.",
        "Dos de los cuatro conjuntos del diseño son NO_DISPONIBLE en la fuente.",
        "La probabilidad es una señal de suficiencia, no una probabilidad calibrada.",
        "Nueve fases no se ejecutan y se declaran con su motivo.",
        "Sin evaluación humana ni institucional.",
    ),
    auditoria={
        "veredicto": "EN_CURSO — auditoría adversarial de la implementación ejecutándose",
        "diseno": "BLOQUEA con 3 críticos, atendidos; 1 refutado con medición por dos métodos.",
        "integridad_fuentes": "SHA-256 idéntico antes y después de todo el procesamiento.",
    },
    prerrequisitos=(
        Prerrequisito("Fuente de datos", CUMPLE, "42 Excel localizados en 10_RefeConten."),
        Prerrequisito("Verificación por hash", CUMPLE, "SHA-256 antes y después: idéntico."),
        Prerrequisito("Unidad de análisis", CUMPLE, "(Id. Asignatura, Grupo): 4.274 y 2.123."),
        Prerrequisito("Correspondencia fila-unidad", CUMPLE, "0 filas sin unidad en ambas fuentes."),
        Prerrequisito("Reglas versionadas", CUMPLE, "5 reglas con alcance común y por nivel."),
        Prerrequisito("Captura de eventos", CUMPLE, "89.558 eventos con los campos del contrato."),
        Prerrequisito("Exportación", CUMPLE, "Dos Excel con ETAPA_TRAYECTORIA como última columna."),
        Prerrequisito("Evaluadores humanos", NO_DISPONIBLE, "DP-12 no resuelta. No se simulan."),
        Prerrequisito("Evidencia institucional", NO_DISPONIBLE, "DP-11. No se emite la categoría."),
        Prerrequisito("Calibración PAV/CORP", NO_DISPONIBLE, "Sin referencia calibrable en esta ronda."),
    ),
    validaciones=(
        Validacion(VALIDACION_SINTETICA, CUMPLE, "Escenarios declarados; reglas versionadas."),
        Validacion(VALIDACION_AGENTICA, CUMPLE, "Ejecución por fases con eventos capturados."),
        Validacion(
            VALIDACION_HUMANA,
            NO_DISPONIBLE,
            "EVALUACION_HUMANA_NO_DISPONIBLE: sin evaluadores autorizados (DP-12).",
        ),
        Validacion(
            VALIDACION_INSTITUCIONAL,
            NO_DISPONIBLE,
            "Sin evidencia institucional autorizada. INSTITUCIONALIZADO_VERIFICADO no se emite.",
        ),
    ),
    ejecuciones=(
        {
            "run_id": "R05-OFERTA-2026-1S-V1",
            "fecha": "2026-12-08",
            "version": "1.0.0",
            "periodo": "2026-1S",
            "registros": 31944,
        },
        {
            "run_id": "R05-OFERTA-2026-1E-V1",
            "fecha": "2026-12-08",
            "version": "1.0.0",
            "periodo": "2026-1E",
            "registros": 7025,
        },
    ),
    consultable=True,
)


#: Registro completo. El orden es el de presentación en el portal.
RONDAS: tuple[Ronda, ...] = (R01, R02, R03, R04_ORIGINAL, R04_REINTENTO, R05)


def catalogo() -> list[dict[str, Any]]:
    """Catálogo de todas las rondas, con su ficha completa."""
    return [r.como_diccionario() for r in RONDAS]


def por_ronda(identificador: str) -> Ronda | None:
    """Devuelve una ronda por su identificador lógico, o ``None`` si no existe."""
    for ronda in RONDAS:
        if ronda.identificadores.logico == identificador:
            return ronda
    return None


def listado_para_selector() -> list[dict[str, Any]]:
    """Listado compacto para el selector: solo lo que la interfaz necesita.

    Incluye las rondas no consultables con su motivo, en lugar de ocultarlas: una
    ronda que existe pero no es consultable es información, no un vacío.
    """
    return [
        {
            "ronda": r.identificadores.logico,
            "nombre": r.nombre,
            "periodo": r.identificadores.periodo,
            "estado": r.estado,
            "seleccionable": r.seleccionable,
            "consultable": r.consultable,
            "n_ejecuciones": len(r.ejecuciones),
            "motivo_no_consultable": (
                None
                if r.consultable
                else "Los artefactos de esta ronda residen en el repositorio histórico V8 "
                "y se consultan en modo de solo lectura desde su ruta original."
            ),
        }
        for r in RONDAS
    ]


def verificar_unicidad() -> dict[str, Any]:
    """Verifica que no haya dos rondas con el mismo identificador lógico.

    Es la comprobación que impide que dos rondas se confundan entre sí.
    """
    vistos: dict[str, int] = {}
    for ronda in RONDAS:
        clave = ronda.identificadores.logico
        vistos[clave] = vistos.get(clave, 0) + 1
    duplicados = {k: v for k, v in vistos.items() if v > 1}
    return {
        "n_rondas": len(RONDAS),
        "identificadores": sorted(vistos),
        "duplicados": duplicados,
        "veredicto": "PASA" if not duplicados else "NO_CUMPLE",
    }
