# -*- coding: utf-8 -*-
"""Genera el banco de casos de capacitacion R07-HV1 y sus entregables derivados.

Este script es la FUENTE UNICA DE VERDAD de los 12 casos sinteticos de
capacitacion. A partir de el se producen, en la misma carpeta:

    BANCO_CASOS_VALIDACION_HUMANA_R07_HV1.json
    CASOS_CAPACITACION_SINTETICOS_R07_HV1.md
    PLANTILLA_CASOS_VALIDACION_HUMANA_R07.xlsx

Reglas de construccion:
  * Los casos son SINTETICOS. Ningun identificador de asignatura, grupo,
    docente, programa o espacio corresponde a un registro real.
  * Las claves de evidencia se toman del nucleo R07 (`engines/r07/contratos.py`):
    creditos, docentes, capacidad, sobrecupo, inscritos, horario, aula,
    tipo_actividad, actividades.
  * Temporalidad: PREVIA | POSTERIOR.
  * Estados: POSITIVA | NEGATIVA | AUSENTE | CONTRADICTORIA | INSUFICIENTE | POSTERIOR.
  * Restriccion de coherencia del nucleo: una evidencia con temporalidad POSTERIOR
    solo admite estado POSTERIOR, AUSENTE o INSUFICIENTE.

Uso:
    python _generar_banco_casos_r07_hv1.py
"""

from __future__ import annotations

import json
import re
import unicodedata
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

# ---------------------------------------------------------------------------
# Constantes del contrato R07 (replicadas aqui; el nucleo es la referencia)
# ---------------------------------------------------------------------------

MARCA = "CASO_SINTETICO_DE_CAPACITACION_NO_EVALUABLE"
VERSION_BANCO = "R07-HV1-BANCO-1.0.0"
PERIODO_SINTETICO = "2026-1S"

TIPOS_EVIDENCIA_VALIDOS = ("PREVIA", "POSTERIOR", "AUSENTE", "INFERIDA")
ESTADOS_EVIDENCIA_VALIDOS = (
    "POSITIVA",
    "NEGATIVA",
    "AUSENTE",
    "CONTRADICTORIA",
    "INSUFICIENTE",
    "POSTERIOR",
)
CLAVES_EVIDENCIA_VALIDAS = (
    "creditos",
    "docentes",
    "capacidad",
    "sobrecupo",
    "inscritos",
    "horario",
    "aula",
    "tipo_actividad",
    "actividades",
)

#: Estados admitidos para una evidencia de temporalidad POSTERIOR.
ESTADOS_ADMITIDOS_POSTERIOR = ("POSTERIOR", "AUSENTE", "INSUFICIENTE")

#: Cifras documentadas del consolidado 2025-2 v5 (30-may-2025). Se citan como
#: evidencia DESCRIPTIVA de ese archivo; no se extrapolan.
CIFRAS_CONSOLIDADO = {
    "filas_con_codigo": 351,
    "combinaciones_codigo_grupo_actividad": 216,
    "grupos_repetidos_2_a_10_bloques": 38,
    "maximo_bloques": 10,
    "suma_ingenua_total_horas": 888,
    "suma_deduplicada_franja_horas": 573,
    "sobrecuente": 1.55,
    "cupos_suma_por_fila": 6266,
    "cupos_por_grupo_actividad": 3871,
    "cruces_docente_ingenuos": 154,
    "cruces_docente_deduplicados": 5,
    "cruces_con_grupo_apagado_o_limitar": 2,
    "columnas_totales": 118,
    "columnas_vacias": 87,
    "tipo_docente_HC": 205,
    "tipo_docente_PL": 102,
    "tipo_docente_AG": 13,
    "tipo_docente_POSDOC": 1,
    "profesores_planta_distintos": 32,
    "profesores_hora_catedra_con_asignacion": 37,
    "filas_ofertadas_por_facultad_ciencias_naturales": 326,
    "filas_unidad_SERVICIOS_en_SOLICITADO": 22,
}

#: Umbrales de apertura EN CONFLICTO. No se promedian ni se elige uno como
#: vigente: el banco los conserva como conflicto abierto.
UMBRALES_EN_CONFLICTO = {
    "relato_quinta_de_mutis_R19": ">10 estudiantes",
    "relato_ECI_R15": "85 % del cupo historico",
    "relato_ECI_R16": "40 % para cancelacion",
    "observados_consolidado_2025_2": [16, 20, 24, 25],
    "nota": (
        "Los umbrales no son jerarquizables con la evidencia disponible. "
        "El banco NO promedia, NO elige uno como vigente y NO los extrapola "
        "a otros periodos."
    ),
}

#: Las 12 reglas de gestion organizacional tal como las enuncia el anexo.
REGLAS_GESTION = {
    "R-01": "periodo/programa/plan/asignatura/grupo/actividad",
    "R-02": "plan vigente",
    "R-03": "espacio corresponde a actividad",
    "R-04": "capacidad >= cupo",
    "R-05": "docente sin doble franja",
    "R-06": "espacio sin doble grupo",
    "R-07": "carga <= tope de categoria",
    "R-08": "creditos coinciden con plan",
    "R-09": "autorizada por instancia competente",
    "R-10": "institucionalizacion exige >=1 nota",
    "R-11": "sin nota = institucionalizable",
    "R-12": "RAG solo tras autorizacion",
}

# ---------------------------------------------------------------------------
# Procedencias sinteticas
# ---------------------------------------------------------------------------

PROC_CONSOLIDADO = "CONSOLIDADO_SINTETICO_CAPACITACION_HV1::hoja=oferta"
PROC_VERSIONADO = "CONSOLIDADO_SINTETICO_CAPACITACION_HV1::bitacora_versionado"
PROC_MALLA = "MALLA_SINTETICA_CAPACITACION_HV1::cuadricula_semestre"
PROC_DEPENDENCIAS = "HOJA_DEPENDENCIAS_SINTETICA_HV1::par_teoria_practica"
PROC_PLAN = "PLAN_SINTETICO_CAPACITACION_HV1::creditos_y_vigencia"
PROC_AUTORIZACION = "ACTO_SINTETICO_CAPACITACION_HV1::autorizacion_oferta"
PROC_NOTAS = "REGISTRO_SINTETICO_CAPACITACION_HV1::notas_del_periodo"
PROC_ESPACIOS = "EXCEL_HABITAT_SINTETICO_CAPACITACION_HV1::asignacion_espacios"
PROC_SERVICIOS = "FORMATO_SERVICIOS_SINTETICO_CAPACITACION_HV1::unidad_prestadora"
PROC_PROYECCION = "PROYECCION_DEMANDA_SINTETICA_CAPACITACION_HV1::por_grupo"


def ev(clave, valor, estado, procedencia, temporalidad, regla, descripcion):
    """Construye una evidencia del banco con las claves del nucleo R07."""
    return {
        "tipo": clave,
        "estado": estado,
        "valor": valor,
        "procedencia": procedencia,
        "temporalidad": temporalidad,
        "regla_relacionada": regla,
        "descripcion": descripcion,
    }


# ---------------------------------------------------------------------------
# Los 12 casos sinteticos
# ---------------------------------------------------------------------------

CASOS = [
    # ---------------------------------------------------------------- 01
    {
        "id_caso": "HV1-C01-REGISTRO-SUFICIENTE",
        "escenario": "REGISTRO_CON_INFORMACION_SUFICIENTE",
        "titulo": "Registro completo: todos los campos previos estan poblados",
        "periodo": PERIODO_SINTETICO,
        "unidad_analitica": {
            "periodo": PERIODO_SINTETICO,
            "id_asignatura": "SYN-101",
            "grupo": "SYN-101-G01",
            "actividad": "TEORICA",
            "bloque": "B1",
            "sesion": "S1",
            "unidad_historica": "(2026-1S, SYN-101, SYN-101-G01)",
            "llave_contextual": (
                "SYN-PLAN-01|PROGRAMA_SINTETICO_ALFA|SYN-101|NO_COMPARTIDA|"
                "NO_COMBINADA|2026-1S"
            ),
        },
        "campos_fuente": {
            "periodo": PERIODO_SINTETICO,
            "codigo": "SYN-101",
            "grupo": "SYN-101-G01",
            "actividad": "TEORICA",
            "creditos": 3,
            "cupo": 30,
            "capacidad_espacio": 35,
            "n_docentes": 1,
            "tipo_docente": "PL",
            "n_filas_del_grupo": 1,
            "inicio": "2026-08-03",
            "fin": "2026-11-21",
            "estado_columna": "OFERTADO",
            "estado_etiqueta_grupo": None,
            "estado_observaciones": None,
        },
        "evidencias": [
            ev("creditos", 3, "POSITIVA", PROC_PLAN, "PREVIA", "R-08",
               "El plan sintetico declara 3 creditos; el registro declara 3."),
            ev("docentes", 1, "POSITIVA", PROC_CONSOLIDADO, "PREVIA", "R-01",
               "Un unico docente asignado, tipo de vinculacion declarado."),
            ev("capacidad", 35, "POSITIVA", PROC_CONSOLIDADO, "PREVIA", "R-04",
               "Capacidad declarada del espacio sintetico asignado."),
            ev("sobrecupo", 0, "POSITIVA", PROC_CONSOLIDADO, "PREVIA", "R-04",
               "El cupo declarado (30) no excede la capacidad (35)."),
            ev("inscritos", None, "AUSENTE", PROC_NOTAS, "POSTERIOR", "R-10",
               "Los inscritos del periodo no existen al momento de construir la oferta."),
            ev("horario", 1, "POSITIVA", PROC_MALLA, "PREVIA", "R-05",
               "Una sola franja semanal declarada; no hay simultaneidad."),
            ev("aula", "AULA_SINTETICA-T01", "POSITIVA", PROC_ESPACIOS, "PREVIA", "R-03",
               "Salon teorico asignado por el circuito de espacios, coherente con TEORICA."),
            ev("tipo_actividad", "TEORICA", "POSITIVA", PROC_CONSOLIDADO, "PREVIA", "R-01",
               "Tipo de actividad declarado y no ambiguo."),
            ev("actividades", 1, "POSITIVA", PROC_CONSOLIDADO, "PREVIA", "R-01",
               "Una fila para el grupo: no hay repeticion por bloques."),
        ],
        "regla_relacionada": ["R-01", "R-03", "R-04", "R-05", "R-08"],
        "contradicciones": [],
        "datos_ausentes": [],
        "justificacion_inclusion": (
            "Caso de control positivo. La coordinadora debe reconocer el estado "
            "esperado del instrumento cuando la evidencia previa alcanza: sin "
            "contradicciones y sin ausencias que obliguen a abstenerse."
        ),
        "decision_esperada_del_instrumento": "HABILITADO_PARA_VALORACION_PREVIA",
        "escalamiento": None,
        "reutiliza_patron_de": None,
    },
    # ---------------------------------------------------------------- 02
    {
        "id_caso": "HV1-C02-DATOS-FALTANTES",
        "escenario": "DATOS_FALTANTES",
        "titulo": "Grupo declarado con campos estructuralmente ausentes en la fuente",
        "periodo": PERIODO_SINTETICO,
        "unidad_analitica": {
            "periodo": PERIODO_SINTETICO,
            "id_asignatura": "SYN-102",
            "grupo": "SYN-102-G02",
            "actividad": "PRACTICA",
            "bloque": "B1",
            "sesion": "S1",
            "unidad_historica": "(2026-1S, SYN-102, SYN-102-G02)",
            "llave_contextual": (
                "PLAN_INDETERMINADO|PROGRAMA_INDETERMINADO|SYN-102|"
                "NO_COMPARTIDA|NO_COMBINADA|2026-1S"
            ),
        },
        "campos_fuente": {
            "periodo": PERIODO_SINTETICO,
            "codigo": "SYN-102",
            "grupo": "SYN-102-G02",
            "actividad": "PRACTICA",
            "creditos": None,
            "cupo": 20,
            "capacidad_espacio": None,
            "n_docentes": 0,
            "tipo_docente": None,
            "n_filas_del_grupo": 1,
            "inicio": "2026-08-03",
            "fin": "2026-11-21",
            "estado_columna": "SOLICITADO",
            "estado_etiqueta_grupo": None,
            "estado_observaciones": None,
            "columnas_declaradas_vacias": ["SALON", "CAPACIDAD"],
        },
        "evidencias": [
            ev("creditos", None, "AUSENTE", PROC_PLAN, "PREVIA", "R-08",
               "El plan no esta disponible para esta unidad: sin plan no hay contraste de creditos."),
            ev("docentes", 0, "AUSENTE", PROC_CONSOLIDADO, "PREVIA", "R-01",
               "No hay docente asignado. La ausencia es una condicion de la fuente, no un incumplimiento probado."),
            ev("capacidad", None, "AUSENTE", PROC_CONSOLIDADO, "PREVIA", "R-04",
               "La columna de capacidad esta declarada en el encabezado y vacia en todos los registros."),
            ev("sobrecupo", None, "INSUFICIENTE", PROC_CONSOLIDADO, "PREVIA", "R-04",
               "Sin capacidad no puede emitirse juicio de sobrecupo: el dato no alcanza, no es que no haya sobrecupo."),
            ev("inscritos", None, "AUSENTE", PROC_NOTAS, "POSTERIOR", "R-10",
               "No hay fuente de inscritos para el periodo sintetico."),
            ev("horario", 0, "AUSENTE", PROC_MALLA, "PREVIA", "R-05",
               "La malla no registra franja para este grupo."),
            ev("aula", None, "AUSENTE", PROC_ESPACIOS, "PREVIA", "R-03",
               "El aula convencional se asigna fuera del archivo de oferta (R-25)."),
            ev("tipo_actividad", "PRACTICA", "POSITIVA", PROC_CONSOLIDADO, "PREVIA", "R-03",
               "El unico campo de contexto que si esta declarado."),
            ev("actividades", 1, "POSITIVA", PROC_CONSOLIDADO, "PREVIA", "R-01",
               "Una fila para el grupo."),
        ],
        "regla_relacionada": ["R-01", "R-03", "R-04", "R-08"],
        "contradicciones": [],
        "datos_ausentes": [
            "creditos",
            "docentes",
            "capacidad",
            "horario",
            "aula",
            "inscritos",
            "plan",
        ],
        "justificacion_inclusion": (
            "Ensena la regla epistémica central del nucleo: la ausencia de "
            "evidencia NO es evidencia negativa. La respuesta correcta es "
            "INSUFICIENTE y no una marca de incumplimiento."
        ),
        "decision_esperada_del_instrumento": "INSUFICIENTE_PARA_DECIDIR",
        "escalamiento": None,
        "reutiliza_patron_de": None,
    },
    # ---------------------------------------------------------------- 03
    {
        "id_caso": "HV1-C03-GRUPO-REPETIDO-BLOQUES",
        "escenario": "GRUPO_REPETIDO_EN_VARIOS_BLOQUES",
        "titulo": "El mismo grupo aparece en seis bloques de fechas y se cuenta seis veces",
        "periodo": PERIODO_SINTETICO,
        "unidad_analitica": {
            "periodo": PERIODO_SINTETICO,
            "id_asignatura": "SYN-103",
            "grupo": "SYN-103-G01",
            "actividad": "TEORICA",
            "bloque": "B1..B6",
            "sesion": "S1",
            "unidad_historica": "(2026-1S, SYN-103, SYN-103-G01)",
            "llave_contextual": (
                "SYN-PLAN-03|PROGRAMA_SINTETICO_BETA|SYN-103|NO_COMPARTIDA|"
                "NO_COMBINADA|2026-1S"
            ),
        },
        "campos_fuente": {
            "periodo": PERIODO_SINTETICO,
            "codigo": "SYN-103",
            "grupo": "SYN-103-G01",
            "actividad": "TEORICA",
            "creditos": 4,
            "cupo_por_fila": 25,
            "capacidad_espacio": 30,
            "n_docentes": 1,
            "tipo_docente": "PL",
            "n_filas_del_grupo": 6,
            "inicio": "2026-08-03",
            "fin": "2026-11-21",
            "estado_columna": "OFERTADO",
            "estado_etiqueta_grupo": None,
            "estado_observaciones": None,
            "suma_ingenua_cupos": 150,
            "suma_ingenua_horas": 24,
            "horas_deduplicadas_por_franja": 4,
        },
        "evidencias": [
            ev("creditos", 4, "POSITIVA", PROC_PLAN, "PREVIA", "R-08",
               "El plan sintetico declara 4 creditos; el registro declara 4."),
            ev("docentes", 1, "POSITIVA", PROC_CONSOLIDADO, "PREVIA", "R-01",
               "Un docente para las seis filas: no hay seis asignaciones."),
            ev("capacidad", 30, "POSITIVA", PROC_CONSOLIDADO, "PREVIA", "R-04",
               "Capacidad declarada del espacio sintetico."),
            ev("sobrecupo", 0, "POSITIVA", PROC_CONSOLIDADO, "PREVIA", "R-04",
               "El cupo por grupo-actividad (25) no excede la capacidad (30). La suma por fila (150) si la excederia: es un artefacto de granularidad."),
            ev("inscritos", None, "AUSENTE", PROC_NOTAS, "POSTERIOR", "R-10",
               "Sin inscritos: el periodo no ha comenzado al construir la oferta."),
            ev("horario", 1, "POSITIVA", PROC_MALLA, "PREVIA", "R-05",
               "Una sola franja semanal: los seis bloques comparten la franja."),
            ev("aula", "AULA_SINTETICA-T03", "POSITIVA", PROC_ESPACIOS, "PREVIA", "R-06",
               "Un solo espacio para el grupo: no hay dos grupos en la misma franja."),
            ev("tipo_actividad", "TEORICA", "POSITIVA", PROC_CONSOLIDADO, "PREVIA", "R-01",
               "Tipo de actividad declarado."),
            ev("actividades", 1, "CONTRADICTORIA", PROC_CONSOLIDADO, "PREVIA", "R-01",
               "La unidad declara 6 filas y 1 sola combinacion (codigo, grupo, actividad). La cifra depende de si se cuenta fila o grupo-actividad."),
        ],
        "regla_relacionada": ["R-01", "R-04"],
        "contradicciones": [
            {
                "id": "CT-C03-01",
                "descripcion": (
                    "La unidad tiene 6 filas y 1 sola combinacion (codigo, grupo, "
                    "actividad). Contar filas da 6 grupos y 150 cupos; contar "
                    "grupo-actividad da 1 grupo y 25 cupos."
                ),
                "evidencias_implicadas": ["actividades", "sobrecupo"],
                "regla_en_disputa": "R-01",
                "unidad_que_la_resuelve": "OPERATIVA_2025_2 (Periodo, Codigo, Grupo, Actividad, Bloque, Sesion)",
                "requiere_jerarquizacion_humana": True,
            }
        ],
        "datos_ausentes": ["inscritos"],
        "justificacion_inclusion": (
            "Reproduce el patron dominante del consolidado: 351 filas frente a "
            "216 combinaciones y 38 grupos repetidos en 2 a 10 bloques. Entrena "
            "la distincion fila / grupo-actividad / bloque, que es el mayor "
            "productor de cifras infladas (888 h frente a 573 h; 6.266 cupos "
            "frente a 3.871)."
        ),
        "decision_esperada_del_instrumento": "HABILITADO_CON_DECLARACION_DE_GRANO",
        "escalamiento": None,
        "reutiliza_patron_de": "CIFRAS_CONSOLIDADO_2025_2",
    },
    # ---------------------------------------------------------------- 04
    {
        "id_caso": "HV1-C04-CRUCE-DOCENTE-APARENTE",
        "escenario": "CRUCE_DOCENTE_APARENTE_POR_DUPLICACION",
        "titulo": "154 cruces ingenuos que se reducen a 5 reales al deduplicar",
        "periodo": PERIODO_SINTETICO,
        "unidad_analitica": {
            "periodo": PERIODO_SINTETICO,
            "id_asignatura": "SYN-104",
            "grupo": "SYN-104-G01",
            "actividad": "TEORICA",
            "bloque": "B1..B4",
            "sesion": "S1",
            "unidad_historica": "(2026-1S, SYN-104, SYN-104-G01)",
            "llave_contextual": (
                "SYN-PLAN-04|PROGRAMA_SINTETICO_GAMMA|SYN-104|NO_COMPARTIDA|"
                "NO_COMBINADA|2026-1S"
            ),
        },
        "campos_fuente": {
            "periodo": PERIODO_SINTETICO,
            "codigo": "SYN-104",
            "grupo": "SYN-104-G01",
            "actividad": "TEORICA",
            "creditos": 3,
            "cupo_por_fila": 28,
            "capacidad_espacio": 30,
            "n_docentes": 1,
            "tipo_docente": "HC",
            "n_filas_del_grupo": 4,
            "dias_declarados": ["LUNES", "MIERCOLES", "VIERNES"],
            "franja": "07:00-09:00",
            "cruces_ingenuos_por_fila": 154,
            "cruces_deduplicados_por_docente_dia_franja": 5,
            "cruces_con_grupo_APAGADO_o_LIMITAR": 2,
            "estado_columna": "OFERTADO",
            "estado_etiqueta_grupo": "LIMITAR",
            "estado_observaciones": "NO CERRADO",
        },
        "evidencias": [
            ev("creditos", 3, "POSITIVA", PROC_PLAN, "PREVIA", "R-08",
               "El plan declara 3 creditos; el registro declara 3."),
            ev("docentes", 1, "CONTRADICTORIA", PROC_CONSOLIDADO, "PREVIA", "R-05",
               "El conteo ingenuo sobre las filas reporta 154 cruces; al deduplicar por docente, dia y franja quedan 5 pares, y solo 2 involucran grupos APAGADO o LIMITAR. La mayoria de los 'cruces' son artefactos de granularidad."),
            ev("capacidad", 30, "POSITIVA", PROC_CONSOLIDADO, "PREVIA", "R-04",
               "Capacidad declarada del espacio sintetico."),
            ev("sobrecupo", 0, "POSITIVA", PROC_CONSOLIDADO, "PREVIA", "R-04",
               "El cupo por grupo-actividad (28) no excede la capacidad (30)."),
            ev("inscritos", None, "AUSENTE", PROC_NOTAS, "POSTERIOR", "R-10",
               "Sin inscritos disponibles al construir la oferta."),
            ev("horario", 3, "CONTRADICTORIA", PROC_MALLA, "PREVIA", "R-05",
               "Tres dias declarados en la misma franja para el mismo grupo. No hay solapamiento real dentro del grupo, pero si un conteo repetido si se lee por fila."),
            ev("aula", "AULA_SINTETICA-T04", "POSITIVA", PROC_ESPACIOS, "PREVIA", "R-06",
               "Un espacio para el grupo; sin doble grupo en la franja."),
            ev("tipo_actividad", "TEORICA", "POSITIVA", PROC_CONSOLIDADO, "PREVIA", "R-01",
               "Tipo de actividad declarado."),
            ev("actividades", 1, "POSITIVA", PROC_CONSOLIDADO, "PREVIA", "R-01",
               "Una sola combinacion (codigo, grupo, actividad) para las cuatro filas."),
        ],
        "regla_relacionada": ["R-05", "R-06"],
        "contradicciones": [
            {
                "id": "CT-C04-01",
                "descripcion": (
                    "El chequeo por fila detecta 154 cruces de docente; el chequeo "
                    "deduplicado por (docente, dia, franja) detecta 5, de los cuales "
                    "2 involucran grupos APAGADO o LIMITAR. El 97 % de los conflictos "
                    "son artefactos de la granularidad de la fila."
                ),
                "evidencias_implicadas": ["docentes", "horario"],
                "regla_en_disputa": "R-05",
                "unidad_que_la_resuelve": "OPERATIVA_2025_2 (Periodo, Codigo, Grupo, Actividad, Bloque, Sesion)",
                "requiere_jerarquizacion_humana": True,
            }
        ],
        "datos_ausentes": ["inscritos"],
        "justificacion_inclusion": (
            "Ensena que un cruce detectado sobre filas no es un cruce real. Es el "
            "patron documentado 154 -> 5 y su consecuencia operativa: mover una "
            "franja por un conflicto inexistente tiene costo real."
        ),
        "decision_esperada_del_instrumento": "REQUIERE_DEDUPLICACION_ANTES_DE_JUZGAR",
        "escalamiento": None,
        "reutiliza_patron_de": "CIFRAS_CONSOLIDADO_2025_2",
    },
    # ---------------------------------------------------------------- 05
    {
        "id_caso": "HV1-C05-ASIGNATURA-COMPARTIDA",
        "escenario": "ASIGNATURA_COMPARTIDA",
        "titulo": "Asignatura compartida con codigo distinto por plan y programa principal",
        "periodo": PERIODO_SINTETICO,
        "unidad_analitica": {
            "periodo": PERIODO_SINTETICO,
            "id_asignatura": "SYN-105_ALFA",
            "grupo": "SYN-105-G01",
            "actividad": "TEORICA",
            "bloque": "B1",
            "sesion": "S1",
            "unidad_historica": "(2026-1S, SYN-105_ALFA, SYN-105-G01)",
            "llave_contextual": (
                "SYN-PLAN-05|PROGRAMA_SINTETICO_ALFA|SYN-105_ALFA|COMPARTIDA|"
                "NO_COMBINADA|2026-1S"
            ),
        },
        "campos_fuente": {
            "periodo": PERIODO_SINTETICO,
            "codigo": "SYN-105_ALFA",
            "codigo_equivalente_en_otro_plan": "SYN-105_BETA",
            "grupo": "SYN-105-G01",
            "actividad": "TEORICA",
            "creditos": 3,
            "cupo": 40,
            "capacidad_espacio": 40,
            "n_docentes": 1,
            "tipo_docente": "PL",
            "n_filas_del_grupo": 1,
            "programa_principal": "PROGRAMA_SINTETICO_ALFA",
            "programas_que_la_reciben": [
                "PROGRAMA_SINTETICO_ALFA",
                "PROGRAMA_SINTETICO_BETA",
                "PROGRAMA_SINTETICO_GAMMA",
            ],
            "estado_columna": "OFERTADO",
            "estado_etiqueta_grupo": None,
            "estado_observaciones": None,
        },
        "evidencias": [
            ev("creditos", 3, "CONTRADICTORIA", PROC_PLAN, "PREVIA", "R-08",
               "El plan del programa principal declara 3 creditos; el plan del segundo programa declara 4 para la asignatura equivalente. La discrepancia es de plan, no del registro."),
            ev("docentes", 1, "POSITIVA", PROC_CONSOLIDADO, "PREVIA", "R-01",
               "Un docente asignado para el grupo compartido."),
            ev("capacidad", 40, "POSITIVA", PROC_CONSOLIDADO, "PREVIA", "R-04",
               "Capacidad declarada del espacio sintetico."),
            ev("sobrecupo", 0, "POSITIVA", PROC_CONSOLIDADO, "PREVIA", "R-04",
               "El cupo (40) iguala la capacidad (40): cumple R-04 como igualdad, no como holgura."),
            ev("inscritos", None, "AUSENTE", PROC_NOTAS, "POSTERIOR", "R-10",
               "Sin inscritos: no puede saberse cuantos de cada programa cursaran el grupo."),
            ev("horario", 1, "POSITIVA", PROC_MALLA, "PREVIA", "R-05",
               "Una franja comun que sirve a los tres programas."),
            ev("aula", "AULA_SINTETICA-T05", "POSITIVA", PROC_ESPACIOS, "PREVIA", "R-03",
               "Salon teorico coherente con la actividad."),
            ev("tipo_actividad", "TEORICA", "POSITIVA", PROC_CONSOLIDADO, "PREVIA", "R-01",
               "Tipo de actividad declarado."),
            ev("actividades", 3, "CONTRADICTORIA", PROC_CONSOLIDADO, "PREVIA", "R-01",
               "Un solo grupo que sirve a tres programas. Contarlo por programa da 3 asignaturas; la asignatura compartida es una sola con programa principal declarado."),
        ],
        "regla_relacionada": ["R-01", "R-04", "R-08"],
        "contradicciones": [
            {
                "id": "CT-C05-01",
                "descripcion": (
                    "Un mismo grupo sirve a tres programas y tiene dos codigos "
                    "distintos segun el plan. Sin la marca de compartida, la "
                    "asignatura se cuenta tres veces y el cupo se proyecta tres veces."
                ),
                "evidencias_implicadas": ["actividades", "creditos"],
                "regla_en_disputa": "R-01",
                "unidad_que_la_resuelve": "CONTEXTUAL (Plan, Programa, Codigo, Marca compartida, Marca combinada, Periodo)",
                "requiere_jerarquizacion_humana": True,
            },
            {
                "id": "CT-C05-02",
                "descripcion": (
                    "Los creditos difieren entre planes (3 y 4) para la misma "
                    "asignatura equivalentes. R-08 se evalua contra el plan del "
                    "programa principal; no existe regla que resuelva el desacuerdo "
                    "entre planes."
                ),
                "evidencias_implicadas": ["creditos"],
                "regla_en_disputa": "R-08",
                "unidad_que_la_resuelve": "CONTEXTUAL (Plan) + Decanatura",
                "requiere_jerarquizacion_humana": True,
            },
        ],
        "datos_ausentes": ["inscritos"],
        "justificacion_inclusion": (
            "Reproduce la precision del relato: 'compartida' no es 'combinada'. "
            "Confundirlas altera el conteo de asignaturas y de grupos. El caso "
            "documentado tiene 54 codigos en mas de un programa y codigos "
            "distintos para la misma asignatura."
        ),
        "decision_esperada_del_instrumento": "REQUIERE_MARCA_DE_COMPARTIDA",
        "escalamiento": "DECANATURA",
        "reutiliza_patron_de": None,
    },
    # ---------------------------------------------------------------- 06
    {
        "id_caso": "HV1-C06-ASIGNATURA-COMBINADA",
        "escenario": "ASIGNATURA_COMBINADA",
        "titulo": "Una fila agrupa tres asignaturas; el codigo principal se define por horas",
        "periodo": PERIODO_SINTETICO,
        "unidad_analitica": {
            "periodo": PERIODO_SINTETICO,
            "id_asignatura": "SYN-106_COMBINADA",
            "grupo": "SYN-106-G01",
            "actividad": "TEORICA",
            "bloque": "B1",
            "sesion": "S1",
            "unidad_historica": "(2026-1S, SYN-106_COMBINADA, SYN-106-G01)",
            "llave_contextual": (
                "SYN-PLAN-06|PROGRAMA_SINTETICO_DELTA|SYN-106_COMBINADA|"
                "NO_COMPARTIDA|COMBINADA|2026-1S"
            ),
        },
        "campos_fuente": {
            "periodo": PERIODO_SINTETICO,
            "codigo": "SYN-106_COMBINADA",
            "grupo": "SYN-106-G01",
            "actividad": "TEORICA",
            "creditos": None,
            "cupo": 25,
            "capacidad_espacio": 30,
            "n_docentes": 1,
            "tipo_docente": "HC",
            "n_filas_del_grupo": 1,
            "asignaturas_agrupadas": [
                {"codigo": "SYN-106-A", "horas": 4},
                {"codigo": "SYN-106-B", "horas": 2},
                {"codigo": "SYN-106-C", "horas": 2},
            ],
            "codigo_principal_por_horas": "SYN-106-A",
            "estado_columna": "OFERTADO",
            "estado_etiqueta_grupo": None,
            "estado_observaciones": None,
        },
        "evidencias": [
            ev("creditos", None, "AUSENTE", PROC_PLAN, "PREVIA", "R-08",
               "Una oferta combinada no declara creditos propios: agrupa asignaturas con creditos distintos."),
            ev("docentes", 1, "POSITIVA", PROC_CONSOLIDADO, "PREVIA", "R-01",
               "Un docente dicta el bloque combinado."),
            ev("capacidad", 30, "POSITIVA", PROC_CONSOLIDADO, "PREVIA", "R-04",
               "Capacidad declarada del espacio sintetico."),
            ev("sobrecupo", 0, "POSITIVA", PROC_CONSOLIDADO, "PREVIA", "R-04",
               "El cupo unico (25) no excede la capacidad (30)."),
            ev("inscritos", None, "AUSENTE", PROC_NOTAS, "POSTERIOR", "R-10",
               "Sin inscritos: no puede desagregarse la demanda por asignatura agrupada."),
            ev("horario", 1, "POSITIVA", PROC_MALLA, "PREVIA", "R-05",
               "Una franja para el bloque completo."),
            ev("aula", "AULA_SINTETICA-T06", "POSITIVA", PROC_ESPACIOS, "PREVIA", "R-03",
               "Salon teorico para la actividad combinada."),
            ev("tipo_actividad", "TEORICA", "POSITIVA", PROC_CONSOLIDADO, "PREVIA", "R-01",
               "Tipo de actividad declarado para el bloque."),
            ev("actividades", 3, "CONTRADICTORIA", PROC_CONSOLIDADO, "PREVIA", "R-01",
               "Tres asignaturas en una sola fila. Contar filas da 1 asignatura; contar asignaturas agrupadas da 3. El codigo principal se define por horas (SYN-106-A, 4 h), regla que no esta en el consolidado."),
        ],
        "regla_relacionada": ["R-01", "R-04", "R-08"],
        "contradicciones": [
            {
                "id": "CT-C06-01",
                "descripcion": (
                    "Una fila contiene tres asignaturas. El conteo de asignaturas "
                    "y de creditos depende de si se cuenta la fila o el contenido. "
                    "La regla 'el codigo principal es el de mayor numero de horas' "
                    "no aparece en el consolidado y debe declararse."
                ),
                "evidencias_implicadas": ["actividades", "creditos"],
                "regla_en_disputa": "R-01",
                "unidad_que_la_resuelve": "CONTEXTUAL (Marca combinada) + definicion de codigo principal",
                "requiere_jerarquizacion_humana": True,
            }
        ],
        "datos_ausentes": ["creditos", "inscritos"],
        "justificacion_inclusion": (
            "Separa la oferta combinada de la compartida. Sin la marca de "
            "combinada, una fila se cuenta como asignatura y el cupo se "
            "dimensiona sobre una poblacion equivocada."
        ),
        "decision_esperada_del_instrumento": "REQUIERE_MARCA_DE_COMBINADA_Y_CODIGO_PRINCIPAL",
        "escalamiento": None,
        "reutiliza_patron_de": None,
    },
    # ---------------------------------------------------------------- 07
    {
        "id_caso": "HV1-C07-DEPENDENCIA-TEORIA-PRACTICA",
        "escenario": "DEPENDENCIA_TEORIA_PRACTICA",
        "titulo": "Cada teorico despliega dos practicos y el par arrastra el cupo",
        "periodo": PERIODO_SINTETICO,
        "unidad_analitica": {
            "periodo": PERIODO_SINTETICO,
            "id_asignatura": "SYN-107",
            "grupo": "SYN-107-G01",
            "actividad": "TEORICA",
            "bloque": "B1",
            "sesion": "S1",
            "unidad_historica": "(2026-1S, SYN-107, SYN-107-G01)",
            "llave_contextual": (
                "SYN-PLAN-07|PROGRAMA_SINTETICO_ALFA|SYN-107|NO_COMPARTIDA|"
                "NO_COMBINADA|2026-1S"
            ),
        },
        "campos_fuente": {
            "periodo": PERIODO_SINTETICO,
            "codigo": "SYN-107",
            "grupo": "SYN-107-G01",
            "actividad": "TEORICA",
            "creditos": 4,
            "cupo_teorico": 30,
            "cupo_practico": 15,
            "capacidad_espacio": 32,
            "capacidad_laboratorio": 16,
            "n_docentes": 1,
            "tipo_docente": "PL",
            "n_filas_del_grupo": 1,
            "practicos_dependientes": ["SYN-107-P01", "SYN-107-P02"],
            "pares_apagados": [],
            "estado_columna": "OFERTADO",
            "estado_etiqueta_grupo": None,
            "estado_observaciones": None,
        },
        "evidencias": [
            ev("creditos", 4, "POSITIVA", PROC_PLAN, "PREVIA", "R-08",
               "El plan declara 4 creditos para el componente con practica."),
            ev("docentes", 1, "POSITIVA", PROC_CONSOLIDADO, "PREVIA", "R-01",
               "Un docente titular del teorico; los practicos dependen de el."),
            ev("capacidad", 16, "NEGATIVA", PROC_ESPACIOS, "PREVIA", "R-04",
               "La capacidad del laboratorio sintetico (16) es inferior al cupo del teorico (30). El practico no puede recibir el grupo completo en una sola sesion."),
            ev("sobrecupo", 1, "NEGATIVA", PROC_CONSOLIDADO, "PREVIA", "R-04",
               "El cupo del teorico (30) excede la capacidad del espacio de practica (16). El cupo del teorico no se dimensiona sin sus dos practicos."),
            ev("inscritos", None, "AUSENTE", PROC_NOTAS, "POSTERIOR", "R-10",
               "Sin inscritos: no puede verificarse el reparto teorico/practico."),
            ev("horario", 3, "POSITIVA", PROC_DEPENDENCIAS, "PREVIA", "R-05",
               "Una franja teorica mas dos franjas practicas, sin solapamiento entre ellas."),
            ev("aula", "LAB_SINTETICO-L07", "CONTRADICTORIA", PROC_ESPACIOS, "PREVIA", "R-03",
               "El teorico tiene salon y los dos practicos requieren laboratorio. Si el laboratorio no alcanza, el despliegue obliga a abrir una tercera sesion de practica o a mover la franja."),
            ev("tipo_actividad", "MIXTA_TEORICA_PRACTICA", "CONTRADICTORIA", PROC_DEPENDENCIAS, "PREVIA", "R-03",
               "La unidad se registra como TEORICA pero arrastra dos grupos PRACTICOS: el tipo de actividad del registro no describe la unidad completa."),
            ev("actividades", 3, "POSITIVA", PROC_DEPENDENCIAS, "PREVIA", "R-01",
               "Tres actividades dependientes: 1 teorica y 2 practicas. La hoja de dependencias es un artefacto manual que no tiene contraparte en el consolidado."),
        ],
        "regla_relacionada": ["R-03", "R-04"],
        "contradicciones": [
            {
                "id": "CT-C07-01",
                "descripcion": (
                    "El registro se declara TEORICA, pero el despliegue del par "
                    "exige laboratorio con capacidad 16 para un cupo teorico de 30. "
                    "El tipo de actividad del registro no representa la unidad real."
                ),
                "evidencias_implicadas": ["tipo_actividad", "aula", "capacidad"],
                "regla_en_disputa": "R-03",
                "unidad_que_la_resuelve": "OPERATIVA_2025_2 + hoja de dependencias teoria-practica",
                "requiere_jerarquizacion_humana": True,
            }
        ],
        "datos_ausentes": ["inscritos"],
        "justificacion_inclusion": (
            "Reproduce la regla estructural del anexo: cada teorico despliega dos "
            "practicos (1->1 y 2; 2->3 y 4...) y el par puede estar apagado. "
            "Es la regla de dimensionamiento de cupo que no estaba en el relato."
        ),
        "decision_esperada_del_instrumento": "REQUIERE_DESPLEGUE_TEORIA_PRACTICA",
        "escalamiento": None,
        "reutiliza_patron_de": "REGLA_R-29_HOJA_DEPENDENCIAS",
    },
    # ---------------------------------------------------------------- 08
    {
        "id_caso": "HV1-C08-INCOMPATIBILIDAD-ACTIVIDAD-ESPACIO",
        "escenario": "INCOMPATIBILIDAD_ACTIVIDAD_ESPACIO",
        "titulo": "Practica de laboratorio programada en salon teorico",
        "periodo": PERIODO_SINTETICO,
        "unidad_analitica": {
            "periodo": PERIODO_SINTETICO,
            "id_asignatura": "SYN-108",
            "grupo": "SYN-108-G03",
            "actividad": "PRACTICA",
            "bloque": "B1",
            "sesion": "S2",
            "unidad_historica": "(2026-1S, SYN-108, SYN-108-G03)",
            "llave_contextual": (
                "SYN-PLAN-08|PROGRAMA_SINTETICO_BETA|SYN-108|NO_COMPARTIDA|"
                "NO_COMBINADA|2026-1S"
            ),
        },
        "campos_fuente": {
            "periodo": PERIODO_SINTETICO,
            "codigo": "SYN-108",
            "grupo": "SYN-108-G03",
            "actividad": "PRACTICA",
            "creditos": 2,
            "cupo": 18,
            "capacidad_espacio_asignado": 40,
            "tipo_espacio_asignado": "SALON_TEORICO",
            "tipo_espacio_requerido": "LABORATORIO",
            "n_docentes": 1,
            "tipo_docente": "HC",
            "n_filas_del_grupo": 1,
            "origen_del_dato_de_espacio": "EXCEL_HABITAT",
            "estado_columna": "OFERTADO",
            "estado_etiqueta_grupo": "LIMITAR",
            "estado_observaciones": "REVISAR EN CADA SESION EL SALON QUE LE CORRESPONDE",
        },
        "evidencias": [
            ev("creditos", 2, "POSITIVA", PROC_PLAN, "PREVIA", "R-08",
               "El plan declara 2 creditos para la practica."),
            ev("docentes", 1, "POSITIVA", PROC_CONSOLIDADO, "PREVIA", "R-01",
               "Un docente asignado a la practica."),
            ev("capacidad", 40, "POSITIVA", PROC_ESPACIOS, "PREVIA", "R-04",
               "La capacidad (40) no es el problema: supera el cupo (18). El problema es el tipo de espacio, no el aforo."),
            ev("sobrecupo", 0, "POSITIVA", PROC_CONSOLIDADO, "PREVIA", "R-04",
               "El cupo (18) no excede la capacidad (40). R-04 se cumple."),
            ev("inscritos", None, "AUSENTE", PROC_NOTAS, "POSTERIOR", "R-10",
               "Sin inscritos disponibles al construir la oferta."),
            ev("horario", 1, "POSITIVA", PROC_MALLA, "PREVIA", "R-05",
               "Una sola franja declarada; sin simultaneidad."),
            ev("aula", "AULA_SINTETICA-T08", "NEGATIVA", PROC_ESPACIOS, "PREVIA", "R-03",
               "El espacio asignado es SALON_TEORICO y la actividad es PRACTICA. El espacio no corresponde a la actividad."),
            ev("tipo_actividad", "PRACTICA", "POSITIVA", PROC_CONSOLIDADO, "PREVIA", "R-03",
               "El tipo de actividad si esta declarado y es inequivoco: PRACTICA."),
            ev("actividades", 1, "POSITIVA", PROC_CONSOLIDADO, "PREVIA", "R-01",
               "Una fila para el grupo."),
        ],
        "regla_relacionada": ["R-03", "R-04"],
        "contradicciones": [
            {
                "id": "CT-C08-01",
                "descripcion": (
                    "El espacio asignado proviene del Excel de espacios y el tipo "
                    "de actividad del Excel de oferta. Son dos archivos, dos duenos "
                    "y ninguna llave comun declarada: nada en el proceso obliga a "
                    "reconciliarlos."
                ),
                "evidencias_implicadas": ["aula", "tipo_actividad"],
                "regla_en_disputa": "R-03",
                "unidad_que_la_resuelve": "CIRCUITO_DE_ESPACIOS (coordinacion solicita, Habitat asigna y carga)",
                "requiere_jerarquizacion_humana": False,
            }
        ],
        "datos_ausentes": ["inscritos"],
        "justificacion_inclusion": (
            "Es el modo de falla declarado del circuito de espacios: el salon "
            "cargado por Habitat puede no corresponder a la actividad registrada "
            "por la coordinacion (R-25). El caso aisla R-03 de R-04: el aforo "
            "alcanza y aun asi el registro es incompatible."
        ),
        "decision_esperada_del_instrumento": "NEGATIVO_POR_INCOMPATIBILIDAD_R03",
        "escalamiento": "HABITAT",
        "reutiliza_patron_de": None,
    },
    # ---------------------------------------------------------------- 09
    {
        "id_caso": "HV1-C09-REGLA-APERTURA-EN-CONFLICTO",
        "escenario": "REGLA_DE_APERTURA_EN_CONFLICTO",
        "titulo": "Cuatro umbrales en conflicto y ninguno jerarquizado",
        "periodo": PERIODO_SINTETICO,
        "unidad_analitica": {
            "periodo": PERIODO_SINTETICO,
            "id_asignatura": "SYN-109",
            "grupo": "SYN-109-G01",
            "actividad": "TEORICA",
            "bloque": "B1",
            "sesion": "S1",
            "unidad_historica": "(2026-1S, SYN-109, SYN-109-G01)",
            "llave_contextual": (
                "SYN-PLAN-09|PROGRAMA_SINTETICO_GAMMA|SYN-109|NO_COMPARTIDA|"
                "NO_COMBINADA|2026-1S"
            ),
        },
        "campos_fuente": {
            "periodo": PERIODO_SINTETICO,
            "codigo": "SYN-109",
            "grupo": "SYN-109-G01",
            "actividad": "TEORICA",
            "creditos": 3,
            "cupo_propuesto": 24,
            "capacidad_espacio": 30,
            "demanda_proyectada": 22,
            "cupo_historico": 24,
            "n_docentes": 1,
            "tipo_docente": "PL",
            "n_filas_del_grupo": 1,
            "umbrales_aplicables": [
                {"origen": "relato Quinta de Mutis (R-19)", "valor": ">10 estudiantes"},
                {"origen": "relato ECI (R-15)", "valor": "85 % del cupo historico"},
                {"origen": "relato ECI (R-16)", "valor": "40 % para cancelacion"},
                {"origen": "consolidado 2025-2", "valor": "16, 20, 24, 25 observados"},
            ],
            "estado_columna": "OFERTADO",
            "estado_etiqueta_grupo": None,
            "estado_observaciones": "DEJARLO APAGADO, SI HAY MAS DE 24 ESTUDIANTES NUEVOS, MIGRAMOS LA MITAD",
        },
        "evidencias": [
            ev("creditos", 3, "POSITIVA", PROC_PLAN, "PREVIA", "R-08",
               "El plan declara 3 creditos; el registro declara 3."),
            ev("docentes", 1, "POSITIVA", PROC_CONSOLIDADO, "PREVIA", "R-01",
               "Un docente disponible para el grupo."),
            ev("capacidad", 30, "POSITIVA", PROC_CONSOLIDADO, "PREVIA", "R-04",
               "La capacidad (30) admite el cupo propuesto (24)."),
            ev("sobrecupo", 0, "POSITIVA", PROC_CONSOLIDADO, "PREVIA", "R-04",
               "El cupo (24) no excede la capacidad (30)."),
            ev("inscritos", None, "INSUFICIENTE", PROC_NOTAS, "POSTERIOR", "R-19",
               "Los inscritos reales son posteriores a la decision de apertura. La demanda que gobierna R-19 es PROYECTADA, no observada; su serie y su ventana no fueron declaradas."),
            ev("horario", 1, "POSITIVA", PROC_MALLA, "PREVIA", "R-05",
               "Una franja disponible."),
            ev("aula", "AULA_SINTETICA-T09", "POSITIVA", PROC_ESPACIOS, "PREVIA", "R-03",
               "Salon teorico coherente con la actividad."),
            ev("tipo_actividad", "TEORICA", "POSITIVA", PROC_CONSOLIDADO, "PREVIA", "R-01",
               "Tipo de actividad declarado."),
            ev("actividades", 1, "CONTRADICTORIA", PROC_PROYECCION, "PREVIA", "R-19",
               "Con la demanda proyectada (22): >10 abre; 85 % del cupo historico (20,4) abre; 40 % (9,6) no cancela; los umbrales observados (16, 20, 24, 25) dan respuestas distintas segun cual se aplique. La regla de apertura no es unica."),
        ],
        "regla_relacionada": ["R-19", "R-15", "R-16"],
        "contradicciones": [
            {
                "id": "CT-C09-01",
                "descripcion": (
                    "Cuatro umbrales declarados (>10; 85 % del cupo historico; "
                    "40 % para cancelacion; 16, 20, 24 y 25 observados) producen "
                    "decisiones distintas sobre el mismo grupo. No hay jerarquia "
                    "declarada ni regla de desempate."
                ),
                "evidencias_implicadas": ["actividades", "inscritos"],
                "regla_en_disputa": "R-19",
                "unidad_que_la_resuelve": "DECANATURA + coordinacion de programa (decision institucional)",
                "requiere_jerarquizacion_humana": True,
            }
        ],
        "datos_ausentes": ["serie_y_ventana_de_la_demanda_proyectada", "inscritos"],
        "justificacion_inclusion": (
            "Pone a prueba la tentacion de resolver el conflicto eligiendo un "
            "umbral. El banco NO promedia, NO elige uno como vigente y NO los "
            "extrapola: el caso entrena la abstencion y el escalamiento."
        ),
        "decision_esperada_del_instrumento": "NO_CONCLUYENTE_REQUIERE_JERARQUIZACION",
        "escalamiento": "DECANATURA",
        "reutiliza_patron_de": "UMBRALES_EN_CONFLICTO",
    },
    # ---------------------------------------------------------------- 10
    {
        "id_caso": "HV1-C10-EVIDENCIA-POSTERIOR",
        "escenario": "EVIDENCIA_POSTERIOR_NO_UTILIZABLE_PARA_DECISION_PREVIA",
        "titulo": "La nota y los inscritos llegan despues: no predicen la decision previa",
        "periodo": PERIODO_SINTETICO,
        "unidad_analitica": {
            "periodo": PERIODO_SINTETICO,
            "id_asignatura": "SYN-110",
            "grupo": "SYN-110-G01",
            "actividad": "TEORICA",
            "bloque": "B1",
            "sesion": "S1",
            "unidad_historica": "(2026-1S, SYN-110, SYN-110-G01)",
            "llave_contextual": (
                "SYN-PLAN-10|PROGRAMA_SINTETICO_DELTA|SYN-110|NO_COMPARTIDA|"
                "NO_COMBINADA|2026-1S"
            ),
        },
        "campos_fuente": {
            "periodo": PERIODO_SINTETICO,
            "codigo": "SYN-110",
            "grupo": "SYN-110-G01",
            "actividad": "TEORICA",
            "creditos": 3,
            "cupo": 28,
            "capacidad_espacio": 30,
            "n_docentes": 1,
            "tipo_docente": "PL",
            "n_filas_del_grupo": 1,
            "inscritos_observados_al_cierre": 26,
            "notas_registradas": 24,
            "fecha_de_observacion": "2026-12-15",
            "fecha_de_la_decision_previa": "2026-05-30",
            "estado_columna": "OFERTADO",
            "estado_etiqueta_grupo": None,
            "estado_observaciones": None,
        },
        "evidencias": [
            ev("creditos", 3, "POSITIVA", PROC_PLAN, "PREVIA", "R-08",
               "El plan declara 3 creditos; el registro declara 3."),
            ev("docentes", 1, "POSITIVA", PROC_CONSOLIDADO, "PREVIA", "R-01",
               "Un docente asignado."),
            ev("capacidad", 30, "POSITIVA", PROC_CONSOLIDADO, "PREVIA", "R-04",
               "Capacidad declarada del espacio sintetico."),
            ev("sobrecupo", 0, "POSITIVA", PROC_CONSOLIDADO, "PREVIA", "R-04",
               "El cupo (28) no excede la capacidad (30)."),
            ev("inscritos", 26, "POSTERIOR", PROC_NOTAS, "POSTERIOR", "R-19",
               "Inscritos observados al cierre del periodo. NO estaban disponibles el 30-may-2026, cuando se decidio la apertura. No pueden usarse como predictor de esa decision."),
            ev("horario", 1, "POSITIVA", PROC_MALLA, "PREVIA", "R-05",
               "Una franja declarada antes de publicar."),
            ev("aula", "AULA_SINTETICA-T10", "POSITIVA", PROC_ESPACIOS, "PREVIA", "R-03",
               "Salon teorico coherente con la actividad."),
            ev("tipo_actividad", "TEORICA", "POSITIVA", PROC_CONSOLIDADO, "PREVIA", "R-01",
               "Tipo de actividad declarado."),
            ev("actividades", 1, "POSTERIOR", PROC_NOTAS, "POSTERIOR", "R-10",
               "24 notas registradas: hay al menos una, luego el registro quedo institucionalizado. Es un hecho de uso POSTERIOR, no un atributo de calidad que pudiera haberse conocido al ofertar."),
        ],
        "regla_relacionada": ["R-10", "R-11"],
        "contradicciones": [
            {
                "id": "CT-C10-01",
                "descripcion": (
                    "La evidencia de uso (26 inscritos, 24 notas) es posterior a "
                    "la decision. Usarla para juzgar la calidad de la oferta previa "
                    "introduce fuga temporal: el decisor no pudo conocerla."
                ),
                "evidencias_implicadas": ["inscritos", "actividades"],
                "regla_en_disputa": "R-11",
                "unidad_que_la_resuelve": "FILTRO_DE_TEMPORALIDAD_DEL_NUCLEO (disponible_al_decidir)",
                "requiere_jerarquizacion_humana": False,
            }
        ],
        "datos_ausentes": ["inscritos_al_momento_de_decidir"],
        "justificacion_inclusion": (
            "Es la garantia temporal del nucleo. El adaptador marca 'inscritos' "
            "como POSTERIOR y el discriminador lo rechaza por filtro de constructo "
            "y de tipo. El caso entrena a distinguir 'institucionalizado' de "
            "'bien ofertado': un registro con notas prueba que hubo encuentro, no "
            "que la decision previa fuera acertada."
        ),
        "decision_esperada_del_instrumento": "EVIDENCIA_POSTERIOR_EXCLUIDA_DEL_JUICIO_PREVIO",
        "escalamiento": None,
        "reutiliza_patron_de": None,
    },
    # ---------------------------------------------------------------- 11
    {
        "id_caso": "HV1-C11-ESTADO-CONTRADICTORIO",
        "escenario": "ESTADO_DE_GRUPO_CONTRADICTORIO_ENTRE_CAMPOS",
        "titulo": "El estado del grupo vive en tres lugares con tres semantica distintas",
        "periodo": PERIODO_SINTETICO,
        "unidad_analitica": {
            "periodo": PERIODO_SINTETICO,
            "id_asignatura": "SYN-111",
            "grupo": "SYN-111-G02",
            "actividad": "TEORICA",
            "bloque": "B1",
            "sesion": "S1",
            "unidad_historica": "(2026-1S, SYN-111, SYN-111-G02)",
            "llave_contextual": (
                "SYN-PLAN-11|PROGRAMA_SINTETICO_ALFA|SYN-111|NO_COMPARTIDA|"
                "NO_COMBINADA|2026-1S"
            ),
        },
        "campos_fuente": {
            "periodo": PERIODO_SINTETICO,
            "codigo": "SYN-111",
            "grupo": "SYN-111-G02 - APAGADO",
            "grupo_etiqueta_operativa": "APAGADO",
            "actividad": "TEORICA",
            "creditos": 3,
            "cupo": 22,
            "capacidad_espacio": 25,
            "n_docentes": 1,
            "tipo_docente": "HC",
            "n_filas_del_grupo": 2,
            "estado_columna": "OFERTADO",
            "estado_etiqueta_grupo": "APAGADO",
            "estado_observaciones": "APAGADO // 26,05 SE PRENDE EL GRUPO",
            "columnas_declaradas_vacias": ["ESTADO_UNIFICADO"],
            "transiciones_registradas": [
                {"fecha": "26,05", "cambio": "SE PRENDE EL GRUPO"},
                {"fecha": "30,05", "cambio": "APAGADO"},
            ],
        },
        "evidencias": [
            ev("creditos", 3, "POSITIVA", PROC_PLAN, "PREVIA", "R-08",
               "El plan declara 3 creditos; el registro declara 3."),
            ev("docentes", 1, "POSITIVA", PROC_CONSOLIDADO, "PREVIA", "R-01",
               "Un docente asignado al grupo, con independencia del estado."),
            ev("capacidad", 25, "POSITIVA", PROC_CONSOLIDADO, "PREVIA", "R-04",
               "Capacidad declarada del espacio sintetico."),
            ev("sobrecupo", 0, "POSITIVA", PROC_CONSOLIDADO, "PREVIA", "R-04",
               "El cupo (22) no excede la capacidad (25)."),
            ev("inscritos", None, "AUSENTE", PROC_NOTAS, "POSTERIOR", "R-10",
               "Sin inscritos: no hay forma de saber si el grupo apagado recibio matricula."),
            ev("horario", 1, "INSUFICIENTE", PROC_MALLA, "PREVIA", "R-05",
               "Hay franja declarada, pero un grupo APAGADO no deberia consumir franja. El dato no permite decidir si la franja esta reservada o liberada."),
            ev("aula", "AULA_SINTETICA-T11", "INSUFICIENTE", PROC_ESPACIOS, "PREVIA", "R-06",
               "El espacio figura asignado a un grupo apagado: no se sabe si la asignacion se libero."),
            ev("tipo_actividad", "TEORICA", "POSITIVA", PROC_CONSOLIDADO, "PREVIA", "R-01",
               "Tipo de actividad declarado."),
            ev("actividades", 2, "CONTRADICTORIA", PROC_VERSIONADO, "PREVIA", "R-01",
               "Dos filas con el mismo grupo y dos transiciones de estado registradas como comentario fechado: se prende el 26,05 y se apaga el 30,05. No hay estado unificado ni version anterior conservada."),
        ],
        "regla_relacionada": ["R-01", "R-09"],
        "contradicciones": [
            {
                "id": "CT-C11-01",
                "descripcion": (
                    "La columna ESTADO dice OFERTADO, la etiqueta del GRUPO dice "
                    "APAGADO y OBSERVACIONES registra apagado seguido de 'SE PRENDE "
                    "EL GRUPO'. Tres semanticas superpuestas para un solo hecho, sin "
                    "campo unico ni transicion estructurada (R-30)."
                ),
                "evidencias_implicadas": ["actividades", "horario", "aula"],
                "regla_en_disputa": "R-01",
                "unidad_que_la_resuelve": "PROCESO (un solo campo de estado con transicion registrada)",
                "requiere_jerarquizacion_humana": True,
            }
        ],
        "datos_ausentes": ["estado_unificado", "inscritos"],
        "justificacion_inclusion": (
            "El anexo documenta el estado en tres lugares (ESTADO, etiqueta de "
            "GRUPO y OBSERVACIONES) sin campo unico ni transicion. El caso obliga "
            "a decidir que se hace cuando el mismo hecho tiene tres respuestas."
        ),
        "decision_esperada_del_instrumento": "CONTRADICTORIO_REQUIERE_ESTADO_UNIFICADO",
        "escalamiento": "REGISTRO_Y_CONTROL",
        "reutiliza_patron_de": "REGLA_R-30_ESTADO_DISPERSO",
    },
    # ---------------------------------------------------------------- 12
    {
        "id_caso": "HV1-C12-ESCALAMIENTO-DECANATURA-HABITAT",
        "escenario": "CASO_QUE_DEBE_ESCALARSE_A_DECANATURA_O_HABITAT",
        "titulo": "Cupo que excede la capacidad instalada con dos cadenas sin llave comun",
        "periodo": PERIODO_SINTETICO,
        "unidad_analitica": {
            "periodo": PERIODO_SINTETICO,
            "id_asignatura": "SYN-112",
            "grupo": "SYN-112-G01",
            "actividad": "TEORICA",
            "bloque": "B1",
            "sesion": "S1",
            "unidad_historica": "(2026-1S, SYN-112, SYN-112-G01)",
            "llave_contextual": (
                "SYN-PLAN-12|PROGRAMA_SINTETICO_BETA|SYN-112|COMPARTIDA|"
                "NO_COMBINADA|2026-1S"
            ),
        },
        "campos_fuente": {
            "periodo": PERIODO_SINTETICO,
            "codigo": "SYN-112",
            "grupo": "SYN-112-G01",
            "actividad": "TEORICA",
            "creditos": 4,
            "cupo": 55,
            "capacidad_espacio": 30,
            "n_docentes": 1,
            "tipo_docente": "HC",
            "n_filas_del_grupo": 1,
            "docentes_de_planta_disponibles": 32,
            "docentes_hora_catedra_con_asignacion": 37,
            "horas_semanales_asignadas_al_docente": 22,
            "tope_semanal_de_la_categoria": 12,
            "es_asignatura_de_servicio": True,
            "unidad_prestadora": "UNIDAD_SINTETICA_PRESTADORA",
            "llave_comun_oferta_espacios": None,
            "estado_columna": "OFERTADO",
            "estado_etiqueta_grupo": "LIMITAR",
            "estado_observaciones": "REVISAR EN CADA SESION EL SALON QUE LE CORRESPONDE",
        },
        "evidencias": [
            ev("creditos", 4, "POSITIVA", PROC_PLAN, "PREVIA", "R-08",
               "El plan declara 4 creditos; el registro declara 4. El unico campo sin problema del caso."),
            ev("docentes", 1, "NEGATIVA", PROC_CONSOLIDADO, "PREVIA", "R-07",
               "El docente acumula 22 horas semanales asignadas contra un tope declarado de 12 para su categoria. El caso NO concluye incumplimiento: el tope por categoria no esta citado en su texto normativo y la distribucion (HC 205, PL 102, AG 13, POSDOC 1) no permite inferir la categoria."),
            ev("capacidad", 30, "NEGATIVA", PROC_ESPACIOS, "PREVIA", "R-04",
               "La capacidad instalada (30) es inferior al cupo propuesto (55). La oferta no se puede dictar como esta."),
            ev("sobrecupo", 1, "NEGATIVA", PROC_CONSOLIDADO, "PREVIA", "R-04",
               "El cupo declarado excede la capacidad del espacio asignado."),
            ev("inscritos", None, "AUSENTE", PROC_NOTAS, "POSTERIOR", "R-10",
               "Sin inscritos disponibles al construir la oferta."),
            ev("horario", 1, "INSUFICIENTE", PROC_MALLA, "PREVIA", "R-05",
               "Hay una franja declarada, pero no hay espacio compatible con el cupo: la franja tendria que reabrirse si se asigna otro salon (R-27)."),
            ev("aula", None, "AUSENTE", PROC_ESPACIOS, "PREVIA", "R-03",
               "No hay salon compatible con un cupo de 55. La columna SALON esta declarada y vacia; el aula convencional la asigna Habitat en su propio archivo."),
            ev("tipo_actividad", "TEORICA", "POSITIVA", PROC_CONSOLIDADO, "PREVIA", "R-03",
               "Tipo de actividad declarado."),
            ev("actividades", 1, "INSUFICIENTE", PROC_SERVICIOS, "PREVIA", "R-09",
               "La asignatura es de servicio y la solicitud viaja en el formato propio de la unidad prestadora. La equivalencia con el plan no esta verificada y el estado del grupo aparece como SOLICITADO en el circuito de servicios: falta la autorizacion de la instancia competente."),
        ],
        "regla_relacionada": ["R-03", "R-04", "R-07", "R-09"],
        "contradicciones": [
            {
                "id": "CT-C12-01",
                "descripcion": (
                    "El cupo (55) excede la capacidad del espacio (30) y la carga "
                    "asignada al docente (22 h) excede el tope declarado (12 h). "
                    "Resolver el espacio sin resolver la carga —o al reves— produce "
                    "una oferta que no se puede dictar."
                ),
                "evidencias_implicadas": ["capacidad", "sobrecupo", "docentes"],
                "regla_en_disputa": "R-04",
                "unidad_que_la_resuelve": "HABITAT (espacio) + DECANATURA (cupo y carga)",
                "requiere_jerarquizacion_humana": True,
            },
            {
                "id": "CT-C12-02",
                "descripcion": (
                    "El espacio vive en el Excel de Habitat y el cupo en el Excel "
                    "de oferta. No hay llave comun declarada: la reconciliacion entre "
                    "ambos archivos no esta definida."
                ),
                "evidencias_implicadas": ["aula", "capacidad"],
                "regla_en_disputa": "R-03",
                "unidad_que_la_resuelve": "HABITAT + coordinacion de programa",
                "requiere_jerarquizacion_humana": True,
            },
        ],
        "datos_ausentes": [
            "aula",
            "llave_comun_entre_excel_de_oferta_y_excel_de_espacios",
            "texto_normativo_del_tope_por_categoria",
            "inscritos",
        ],
        "justificacion_inclusion": (
            "El instrumento debe saber cuando NO le corresponde decidir. Aqui "
            "concurren las dos cadenas sin llave comun, el techo de capacidad "
            "instalada y una asignatura de servicio pendiente de equivalencia: "
            "el caso se escala a Decanatura y a Habitat."
        ),
        "decision_esperada_del_instrumento": "ESCALAR_NO_DECIDIR",
        "escalamiento": "DECANATURA_Y_HABITAT",
        "reutiliza_patron_de": "CIRCUITO_DE_ESPACIOS_R-25",
    },
]

# ---------------------------------------------------------------------------
# Catalogo de escenarios exigidos (los 12)
# ---------------------------------------------------------------------------

ESCENARIOS_EXIGIDOS = [
    "REGISTRO_CON_INFORMACION_SUFICIENTE",
    "DATOS_FALTANTES",
    "GRUPO_REPETIDO_EN_VARIOS_BLOQUES",
    "CRUCE_DOCENTE_APARENTE_POR_DUPLICACION",
    "ASIGNATURA_COMPARTIDA",
    "ASIGNATURA_COMBINADA",
    "DEPENDENCIA_TEORIA_PRACTICA",
    "INCOMPATIBILIDAD_ACTIVIDAD_ESPACIO",
    "REGLA_DE_APERTURA_EN_CONFLICTO",
    "EVIDENCIA_POSTERIOR_NO_UTILIZABLE_PARA_DECISION_PREVIA",
    "ESTADO_DE_GRUPO_CONTRADICTORIO_ENTRE_CAMPOS",
    "CASO_QUE_DEBE_ESCALARSE_A_DECANATURA_O_HABITAT",
]

# ---------------------------------------------------------------------------
# Validacion
# ---------------------------------------------------------------------------

PATRONES_DATO_PERSONAL = [
    r"@[A-Za-z0-9.-]+\.[A-Za-z]{2,}",           # correo electronico
    r"\b\d{7,11}\b",                             # documento de identidad
    r"\b(?:SR|SRA|SRTA|DR|DRA|ING)\.?\s+[A-Z][a-z]",  # tratamiento + nombre
]

NOMBRES_PROPIOS_PROHIBIDOS = [
    "angelica", "rincon", "espitia", "fredy", "sarmiento", "julio cesar",
    "moreno", "sandra", "guevara", "bojaca", "daniel bojaca", "fabian",
]


def validar(casos: list[dict]) -> list[str]:
    """Valida estructura, contratos del nucleo, cobertura y ausencia de datos personales."""
    errores: list[str] = []
    ids = [c["id_caso"] for c in casos]
    if len(ids) != len(set(ids)):
        errores.append("Hay id_caso duplicados.")
    if len(casos) != 12:
        errores.append(f"Se esperaban 12 casos; hay {len(casos)}.")

    escenarios = [c["escenario"] for c in casos]
    if sorted(escenarios) != sorted(ESCENARIOS_EXIGIDOS):
        faltan = set(ESCENARIOS_EXIGIDOS) - set(escenarios)
        sobran = set(escenarios) - set(ESCENARIOS_EXIGIDOS)
        errores.append(f"Cobertura de escenarios incorrecta. Faltan={faltan} Sobran={sobran}")

    for c in casos:
        cid = c["id_caso"]
        if c["marca"] != MARCA:
            errores.append(f"{cid}: marca incorrecta.")
        if not c["evidencias"]:
            errores.append(f"{cid}: sin evidencias.")
        claves = [e["tipo"] for e in c["evidencias"]]
        for k in claves:
            if k not in CLAVES_EVIDENCIA_VALIDAS:
                errores.append(f"{cid}: clave de evidencia invalida {k!r}.")
        if len(claves) != len(set(claves)):
            errores.append(f"{cid}: claves de evidencia repetidas.")
        for e in c["evidencias"]:
            if e["temporalidad"] not in TIPOS_EVIDENCIA_VALIDOS:
                errores.append(f"{cid}: temporalidad invalida {e['temporalidad']!r}.")
            if e["estado"] not in ESTADOS_EVIDENCIA_VALIDOS:
                errores.append(f"{cid}: estado invalido {e['estado']!r}.")
            if e["temporalidad"] == "POSTERIOR" and e["estado"] not in ESTADOS_ADMITIDOS_POSTERIOR:
                errores.append(
                    f"{cid}: evidencia POSTERIOR {e['tipo']!r} no puede declararse {e['estado']!r}."
                )
            if not e.get("procedencia"):
                errores.append(f"{cid}: evidencia {e['tipo']!r} sin procedencia.")
        for r in c["regla_relacionada"]:
            if r not in REGLAS_GESTION and not r.startswith("R-1") and not r.startswith("R-2"):
                errores.append(f"{cid}: regla desconocida {r!r}.")

    # Barrido de datos personales sobre el texto serializado.
    texto = json.dumps(casos, ensure_ascii=False).lower()
    for patron in PATRONES_DATO_PERSONAL:
        for m in re.findall(patron, texto):
            errores.append(f"Posible dato personal detectado: {m!r}")
    for nombre in NOMBRES_PROPIOS_PROHIBIDOS:
        if nombre in texto:
            errores.append(f"Nombre propio prohibido presente en los casos: {nombre!r}")

    return errores


# ---------------------------------------------------------------------------
# Construccion del banco
# ---------------------------------------------------------------------------

def construir_banco() -> dict:
    casos = []
    for c in CASOS:
        caso = dict(c)
        caso["marca"] = MARCA
        caso["naturaleza"] = "SINTETICO_DE_CAPACITACION"
        caso["evaluable_cientificamente"] = False
        caso["advertencia"] = (
            "Caso sintetico de capacitacion. Las respuestas de las coordinadoras "
            "sobre este caso NO son observaciones experimentales y no pueden "
            "reportarse como validacion humana de R07."
        )
        casos.append(caso)

    errores = validar(casos)
    if errores:
        raise SystemExit("Validacion fallida:\n  - " + "\n  - ".join(errores))

    return {
        "version_banco": VERSION_BANCO,
        "protocolo": "R07-HV1",
        "nombre": "Banco de casos para la validacion humana prospectiva R07-HV1",
        "marca_global": MARCA,
        "periodo_sintetico": PERIODO_SINTETICO,
        "idioma": "es-CO",
        "naturaleza": (
            "Casos SINTETICOS de capacitacion. No son observaciones experimentales "
            "y no contienen identificadores reales de asignaturas, docentes, grupos, "
            "programas ni espacios."
        ),
        "advertencia_al_lector": (
            "Ninguna respuesta registrada sobre estos casos puede reportarse como "
            "validacion humana de R07 ni como evidencia institucional. Sirven "
            "unicamente para que las coordinadoras aprendan a usar el instrumento "
            "antes de aplicarlo a casos reales."
        ),
        "uso_previsto": [
            "Sesion de capacitacion previa a la validacion humana prospectiva R07-HV1.",
            "Calibracion del instrumento entre las coordinadoras del proceso.",
            "Verificacion de que el instrumento se entiende igual por distintos evaluadores.",
        ],
        "contrato_evidencias": {
            "claves_validas": list(CLAVES_EVIDENCIA_VALIDAS),
            "temporalidades_validas": ["PREVIA", "POSTERIOR"],
            "estados_validos": list(ESTADOS_EVIDENCIA_VALIDOS),
            "restriccion_temporal": (
                "Una evidencia con temporalidad POSTERIOR solo admite estado "
                "POSTERIOR, AUSENTE o INSUFICIENTE. No puede declararse POSITIVA ni "
                "NEGATIVA: no estaba disponible al decidir."
            ),
            "principio_epistemico": (
                "La ausencia de evidencia NO equivale a evidencia negativa. Un dato "
                "ausente se declara AUSENTE, nunca con un valor cero inferido."
            ),
            "origen_claves": "engines/r07/contratos.py :: EvidenciaR07",
            "origen_derivacion": "app/services/r07_adaptador.py :: adaptar_unidad",
        },
        "reglas_de_gestion_organizacional": [
            {"codigo": k, "enunciado": v} for k, v in REGLAS_GESTION.items()
        ],
        "umbrales_en_conflicto": UMBRALES_EN_CONFLICTO,
        "cifras_documentadas_del_consolidado_2025_2": CIFRAS_CONSOLIDADO,
        "nota_sobre_cifras": (
            "Las cifras son evidencia DESCRIPTIVA del consolidado 2025-2 v5 "
            "(30-may-2025). No se extrapolan a la Universidad ni a otros periodos."
        ),
        "resumen_cobertura": {
            "n_casos": len(casos),
            "n_escenarios_exigidos": len(ESCENARIOS_EXIGIDOS),
            "cobertura_completa": sorted(escenarios_de(casos)) == sorted(ESCENARIOS_EXIGIDOS),
            "indice": [
                {
                    "n": i + 1,
                    "id_caso": c["id_caso"],
                    "escenario": c["escenario"],
                    "titulo": c["titulo"],
                    "decision_esperada_del_instrumento": c["decision_esperada_del_instrumento"],
                    "escalamiento": c["escalamiento"],
                }
                for i, c in enumerate(casos)
            ],
        },
        "casos": casos,
    }


def escenarios_de(casos: list[dict]) -> set[str]:
    return {c["escenario"] for c in casos}


# ---------------------------------------------------------------------------
# Entregable 1: Markdown
# ---------------------------------------------------------------------------

def tabla_evidencias_md(caso: dict) -> str:
    lineas = [
        "| tipo | estado | valor | temporalidad | procedencia | regla |",
        "|---|---|---|---|---|---|",
    ]
    for e in caso["evidencias"]:
        valor = e["valor"]
        if valor is None:
            valor_txt = f"NO_DISPONIBLE ({e['estado']})"
        else:
            valor_txt = str(valor).replace("|", "\\|")
        lineas.append(
            f"| `{e['tipo']}` | {e['estado']} | {valor_txt} | {e['temporalidad']} | "
            f"`{e['procedencia']}` | {e['regla_relacionada']} |"
        )
    return "\n".join(lineas)


def generar_markdown(banco: dict) -> str:
    casos = banco["casos"]
    p = []
    p.append("# Casos de capacitación sintéticos · validación humana R07-HV1")
    p.append("")
    p.append(f"**Protocolo:** `{banco['protocolo']}` · **Versión del banco:** `{banco['version_banco']}`")
    p.append("")
    p.append(f"**Marca obligatoria de todos los casos:** `{MARCA}`")
    p.append("")
    p.append(
        "**Naturaleza:** casos **SINTÉTICOS** de capacitación. No son observaciones "
        "experimentales, no son validación humana de R07 y no contienen identificadores "
        "reales de asignaturas, docentes, grupos, programas ni espacios. Las respuestas "
        "que las coordinadoras registren sobre ellos sirven para aprender a usar el "
        "instrumento, no como evidencia del estudio."
    )
    p.append("")
    p.append("---")
    p.append("")
    p.append("## 1. Para qué sirve este documento")
    p.append("")
    for u in banco["uso_previsto"]:
        p.append(f"- {u}")
    p.append("")
    p.append("### 1.1 Regla de uso")
    p.append("")
    p.append(
        "> Ninguna respuesta registrada sobre estos 12 casos puede reportarse como "
        "validación humana de R07 ni como evidencia institucional. Si una coordinadora "
        "responde un caso sintético, esa respuesta se archiva como **ejercicio de "
        "capacitación** y se separa de las respuestas sobre casos reales."
    )
    p.append("")
    p.append("### 1.2 Convención de códigos")
    p.append("")
    p.append(
        "Todos los identificadores son inventados y verificables como irreales: "
        "asignaturas `SYN-1xx`, grupos `SYN-1xx-Gxx`, espacios `AULA_SINTETICA-Txx` y "
        "`LAB_SINTETICO-Lxx`, programas `PROGRAMA_SINTETICO_*`, planes `SYN-PLAN-xx`, "
        "unidades prestadoras `UNIDAD_SINTETICA_*`. Ninguno corresponde a un registro real."
    )
    p.append("")
    p.append("---")
    p.append("")
    p.append("## 2. Contrato de evidencias del núcleo R07")
    p.append("")
    p.append("| Dimensión | Valores admitidos |")
    p.append("|---|---|")
    p.append(f"| Claves de evidencia | {', '.join('`'+k+'`' for k in banco['contrato_evidencias']['claves_validas'])} |")
    p.append(f"| Temporalidad | {', '.join('`'+t+'`' for t in banco['contrato_evidencias']['temporalidades_validas'])} |")
    p.append(f"| Estados | {', '.join('`'+e+'`' for e in banco['contrato_evidencias']['estados_validos'])} |")
    p.append("")
    p.append(f"**Restricción temporal.** {banco['contrato_evidencias']['restriccion_temporal']}")
    p.append("")
    p.append(f"**Principio epistémico.** {banco['contrato_evidencias']['principio_epistemico']}")
    p.append("")
    p.append(
        f"Las claves provienen de `{banco['contrato_evidencias']['origen_claves']}` y su "
        f"derivación desde una unidad real está en "
        f"`{banco['contrato_evidencias']['origen_derivacion']}`."
    )
    p.append("")
    p.append("---")
    p.append("")
    p.append("## 3. Las 12 reglas de gestión organizacional")
    p.append("")
    p.append("| Código | Enunciado |")
    p.append("|---|---|")
    for r in banco["reglas_de_gestion_organizacional"]:
        p.append(f"| {r['codigo']} | {r['enunciado']} |")
    p.append("")
    p.append("---")
    p.append("")
    p.append("## 4. Umbrales en conflicto (no se promedian ni se elige uno)")
    p.append("")
    u = banco["umbrales_en_conflicto"]
    p.append("| Origen | Umbral declarado |")
    p.append("|---|---|")
    p.append(f"| Relato Quinta de Mutis (R-19) | {u['relato_quinta_de_mutis_R19']} |")
    p.append(f"| Relato ECI (R-15) | {u['relato_ECI_R15']} |")
    p.append(f"| Relato ECI (R-16) | {u['relato_ECI_R16']} |")
    p.append(f"| Observados en el consolidado 2025-2 | {', '.join(str(x) for x in u['observados_consolidado_2025_2'])} |")
    p.append("")
    p.append(f"**Nota.** {u['nota']}")
    p.append("")
    p.append("---")
    p.append("")
    p.append("## 5. Índice de cobertura de los 12 escenarios")
    p.append("")
    p.append("| # | id_caso | Escenario | Decisión esperada del instrumento | Escalamiento |")
    p.append("|---|---|---|---|---|")
    for it in banco["resumen_cobertura"]["indice"]:
        p.append(
            f"| {it['n']} | `{it['id_caso']}` | `{it['escenario']}` | "
            f"`{it['decision_esperada_del_instrumento']}` | {it['escalamiento'] or '—'} |"
        )
    p.append("")
    p.append(
        f"**Cobertura completa:** {len(casos)} de "
        f"{banco['resumen_cobertura']['n_escenarios_exigidos']} escenarios exigidos."
    )
    p.append("")
    p.append("---")
    p.append("")
    p.append("## 6. Los 12 casos")
    p.append("")
    for i, c in enumerate(casos, start=1):
        ua = c["unidad_analitica"]
        p.append(f"### Caso {i} · `{c['id_caso']}`")
        p.append("")
        p.append(f"**Escenario:** `{c['escenario']}`  ")
        p.append(f"**Título:** {c['titulo']}  ")
        p.append(f"**Marca:** `{c['marca']}`  ")
        p.append(f"**Periodo:** `{c['periodo']}`  ")
        p.append(f"**Evaluable científicamente:** **No** (`{c['evaluable_cientificamente']}`)")
        p.append("")
        p.append("**Unidad analítica (sintética)**")
        p.append("")
        p.append("| Campo | Valor |")
        p.append("|---|---|")
        p.append(f"| Periodo | `{ua['periodo']}` |")
        p.append(f"| Id. Asignatura | `{ua['id_asignatura']}` |")
        p.append(f"| Grupo | `{ua['grupo']}` |")
        p.append(f"| Actividad | `{ua['actividad']}` |")
        p.append(f"| Bloque | `{ua['bloque']}` |")
        p.append(f"| Sesión | `{ua['sesion']}` |")
        p.append(f"| Unidad histórica | `{ua['unidad_historica']}` |")
        p.append(f"| Llave contextual | `{ua['llave_contextual']}` |")
        p.append("")
        p.append("**Evidencias**")
        p.append("")
        p.append(tabla_evidencias_md(c))
        p.append("")
        p.append("**Reglas relacionadas:** " + ", ".join(f"`{r}`" for r in c["regla_relacionada"]))
        p.append("")
        p.append(f"**Decision esperada del instrumento:** `{c['decision_esperada_del_instrumento']}`")
        p.append("")
        if c["escalamiento"]:
            p.append(f"**Escalamiento:** `{c['escalamiento']}`")
            p.append("")
        p.append("**Contradicciones**")
        p.append("")
        if c["contradicciones"]:
            for ct in c["contradicciones"]:
                p.append(f"- `{ct['id']}` · {ct['descripcion']}")
                p.append(f"  - Evidencias implicadas: {', '.join('`'+x+'`' for x in ct['evidencias_implicadas'])}")
                p.append(f"  - Regla en disputa: `{ct['regla_en_disputa']}`")
                p.append(f"  - Unidad que la resuelve: {ct['unidad_que_la_resuelve']}")
                p.append(
                    f"  - ¿Requiere jerarquización humana?: "
                    f"**{'Sí' if ct['requiere_jerarquizacion_humana'] else 'No'}**"
                )
        else:
            p.append("- Ninguna. Es el caso de control del banco.")
        p.append("")
        p.append("**Datos ausentes**")
        p.append("")
        if c["datos_ausentes"]:
            for d in c["datos_ausentes"]:
                p.append(f"- `{d}`")
        else:
            p.append("- Ninguno.")
        p.append("")
        p.append(f"**Justificación de inclusión.** {c['justificacion_inclusion']}")
        p.append("")
        p.append("---")
        p.append("")

    p.append("## 7. Cifras documentadas que fundamentan los casos")
    p.append("")
    p.append(
        "| Cifra | Valor | Casos que la reproducen |")
    p.append("|---|---|---|")
    p.append("| Filas con código (consolidado 2025-2 v5) | 351 | `HV1-C03`, `HV1-C04` |")
    p.append("| Combinaciones (código, grupo, actividad) | 216 | `HV1-C03` |")
    p.append("| Grupos repetidos en 2 a 10 bloques | 38 | `HV1-C03` |")
    p.append("| Suma ingenua de TOTAL HORAS | 888 h | `HV1-C03` |")
    p.append("| Suma deduplicada por franja | 573 h | `HV1-C03` |")
    p.append("| Cupos sumados por fila | 6.266 | `HV1-C03` |")
    p.append("| Cupos por grupo-actividad | 3.871 | `HV1-C03` |")
    p.append("| Cruces de docente ingenuos | 154 | `HV1-C04` |")
    p.append("| Cruces deduplicados (docente, día, franja) | 5 | `HV1-C04` |")
    p.append("| Pares con grupo APAGADO o LIMITAR | 2 | `HV1-C04`, `HV1-C11` |")
    p.append("| Columnas del consolidado | 118 (87 vacías) | `HV1-C02`, `HV1-C08` |")
    p.append("| Tipo de docente HC / PL / AG / POSDOC | 205 / 102 / 13 / 1 | `HV1-C12` |")
    p.append("| Profesores de planta / hora cátedra | 32 / 37 | `HV1-C12` |")
    p.append("| Filas ofertadas por Ciencias Naturales | 326 de 351 | `HV1-C05`, `HV1-C06` |")
    p.append("| Filas de la unidad SERVICIOS en SOLICITADO | 22 | `HV1-C02`, `HV1-C12` |")
    p.append("")
    p.append(
        "Las cifras describen **ese** archivo (2025-2 v5, 30-may-2025). No son "
        "estimaciones del periodo ni de la Universidad y no se extrapolan."
    )
    p.append("")
    p.append("---")
    p.append("")
    p.append("## 8. Advertencia final")
    p.append("")
    p.append(
        "Estos casos son **sintéticos**. Su uso es exclusivamente de capacitación. "
        "Cualquier reporte que los presente como validación humana de R07, como "
        "evidencia institucional o como observación experimental incurre en una "
        "afirmación falsa."
    )
    p.append("")
    return "\n".join(p) + "\n"


# ---------------------------------------------------------------------------
# Entregable 3: Excel
# ---------------------------------------------------------------------------

AZUL = "1F3864"
GRIS = "F2F2F2"


def encabezar(hoja, columnas: list[str]) -> None:
    hoja.append(columnas)
    for i, _ in enumerate(columnas, start=1):
        c = hoja.cell(row=1, column=i)
        c.font = Font(bold=True, color="FFFFFF")
        c.fill = PatternFill("solid", fgColor=AZUL)
        c.alignment = Alignment(vertical="center", wrap_text=True)
    hoja.freeze_panes = "A2"


def ajustar_anchos(hoja, anchos: dict) -> None:
    for letra, ancho in anchos.items():
        hoja.column_dimensions[letra].width = ancho


def generar_excel(banco: dict, ruta: Path) -> None:
    wb = Workbook()
    casos = banco["casos"]

    # --- hoja: casos -----------------------------------------------------
    ws = wb.active
    ws.title = "casos"
    encabezar(ws, [
        "id_caso", "marca", "escenario", "titulo", "periodo",
        "id_asignatura", "grupo", "actividad", "bloque", "sesion",
        "unidad_historica", "llave_contextual",
        "regla_relacionada", "contradicciones", "datos_ausentes",
        "decision_esperada_del_instrumento", "escalamiento",
        "evaluable_cientificamente", "justificacion_inclusion",
    ])
    for c in casos:
        ua = c["unidad_analitica"]
        ws.append([
            c["id_caso"], c["marca"], c["escenario"], c["titulo"], c["periodo"],
            ua["id_asignatura"], ua["grupo"], ua["actividad"], ua["bloque"], ua["sesion"],
            ua["unidad_historica"], ua["llave_contextual"],
            ", ".join(c["regla_relacionada"]),
            " | ".join(f"{ct['id']}: {ct['descripcion']}" for ct in c["contradicciones"]) or "NINGUNA",
            ", ".join(c["datos_ausentes"]) or "NINGUNO",
            c["decision_esperada_del_instrumento"], c["escalamiento"] or "NO_APLICA",
            "NO", c["justificacion_inclusion"],
        ])
    ajustar_anchos(ws, {
        "A": 34, "B": 44, "C": 46, "D": 48, "E": 12, "F": 18, "G": 18,
        "H": 22, "I": 10, "J": 8, "K": 30, "L": 60, "M": 20, "N": 70,
        "O": 40, "P": 46, "Q": 24, "R": 20, "S": 70,
    })
    for fila in ws.iter_rows(min_row=2):
        for celda in fila:
            celda.alignment = Alignment(vertical="top", wrap_text=True)

    # --- hoja: evidencias -------------------------------------------------
    ws2 = wb.create_sheet("evidencias")
    encabezar(ws2, [
        "id_caso", "n", "tipo", "estado", "valor", "temporalidad",
        "procedencia", "regla_relacionada", "descripcion", "disponible_al_decidir",
    ])
    for c in casos:
        for n, e in enumerate(c["evidencias"], start=1):
            disponible = "SI" if (e["temporalidad"] == "PREVIA" and e["estado"] != "AUSENTE") else "NO"
            ws2.append([
                c["id_caso"], n, e["tipo"], e["estado"],
                "NO_DISPONIBLE" if e["valor"] is None else str(e["valor"]),
                e["temporalidad"], e["procedencia"], e["regla_relacionada"],
                e["descripcion"], disponible,
            ])
    ajustar_anchos(ws2, {
        "A": 34, "B": 5, "C": 16, "D": 18, "E": 52, "F": 14,
        "G": 56, "H": 18, "I": 80, "J": 22,
    })
    for fila in ws2.iter_rows(min_row=2):
        for celda in fila:
            celda.alignment = Alignment(vertical="top", wrap_text=True)

    # --- hoja: diccionario ------------------------------------------------
    ws3 = wb.create_sheet("diccionario")
    encabezar(ws3, ["campo", "hoja", "tipo", "dominio_o_formato", "obligatorio", "descripcion"])
    dic = [
        ("id_caso", "casos", "texto", "HV1-C01..HV1-C12", "SI", "Identificador único del caso sintético."),
        ("marca", "casos", "texto", MARCA, "SI", "Marca obligatoria de caso sintético no evaluable."),
        ("escenario", "casos", "texto", "12 escenarios exigidos", "SI", "Escenario de capacitación que el caso reproduce."),
        ("titulo", "casos", "texto", "texto libre", "SI", "Título legible del caso."),
        ("periodo", "casos", "texto", PERIODO_SINTETICO, "SI", "Periodo sintético. No corresponde a un periodo real ofertado."),
        ("id_asignatura", "casos", "texto", "SYN-1xx", "SI", "Código de asignatura inventado."),
        ("grupo", "casos", "texto", "SYN-1xx-Gxx", "SI", "Código de grupo inventado."),
        ("actividad", "casos", "texto", "TEORICA | PRACTICA | MIXTA_TEORICA_PRACTICA", "SI", "Tipo de actividad declarado."),
        ("bloque", "casos", "texto", "B1..B6", "SI", "Bloque académico por fechas de inicio y fin."),
        ("sesion", "casos", "texto", "S1 | S2", "SI", "Sesión dentro del bloque."),
        ("unidad_historica", "casos", "texto", "(Periodo, Id. Asignatura, Grupo)", "SI", "Unidad de R05/R06, conservada para continuidad."),
        ("llave_contextual", "casos", "texto", "Plan|Programa|Código|Compartida|Combinada|Periodo", "SI", "Llave contextual enriquecida del adaptador R07."),
        ("regla_relacionada", "casos", "texto", "R-01..R-12", "SI", "Reglas de gestión organizacional implicadas."),
        ("contradicciones", "casos", "texto", "texto libre", "SI", "Contradicciones declaradas. 'NINGUNA' es un valor válido."),
        ("datos_ausentes", "casos", "texto", "texto libre", "SI", "Datos ausentes. 'NINGUNO' es un valor válido."),
        ("decision_esperada_del_instrumento", "casos", "texto", "enum", "SI", "Salida esperada del instrumento sobre el caso."),
        ("escalamiento", "casos", "texto", "NO_APLICA | DECANATURA | HABITAT | REGISTRO_Y_CONTROL | DECANATURA_Y_HABITAT", "SI", "Instancia a la que debe escalarse el caso."),
        ("evaluable_cientificamente", "casos", "texto", "NO", "SI", "Siempre NO. El caso no produce observaciones experimentales."),
        ("justificacion_inclusion", "casos", "texto", "texto libre", "SI", "Por qué el caso está en el banco."),
        ("n", "evidencias", "entero", "1..9", "SI", "Orden de la evidencia dentro del caso."),
        ("tipo", "evidencias", "texto", ", ".join(CLAVES_EVIDENCIA_VALIDAS), "SI", "Clave de evidencia del núcleo R07."),
        ("estado", "evidencias", "texto", ", ".join(ESTADOS_EVIDENCIA_VALIDOS), "SI", "Estado epistémico de la evidencia."),
        ("valor", "evidencias", "texto/número", "valor o NO_DISPONIBLE", "SI", "Valor observado. NO_DISPONIBLE indica ausencia declarada, nunca cero inferido."),
        ("temporalidad", "evidencias", "texto", "PREVIA | POSTERIOR", "SI", "Disponibilidad respecto de la decisión."),
        ("procedencia", "evidencias", "texto", "PROC_*", "SI", "Artefacto sintético del que proviene el dato."),
        ("descripcion", "evidencias", "texto", "texto libre", "SI", "Lectura de la evidencia."),
        ("disponible_al_decidir", "evidencias", "texto", "SI | NO", "SI", "Derivado: PREVIA y no AUSENTE."),
    ]
    for fila in dic:
        ws3.append(list(fila))
    ajustar_anchos(ws3, {"A": 34, "B": 12, "C": 14, "D": 62, "E": 14, "F": 90})
    for fila in ws3.iter_rows(min_row=2):
        for celda in fila:
            celda.alignment = Alignment(vertical="top", wrap_text=True)

    # --- hoja: capacitacion_sintetica -------------------------------------
    ws4 = wb.create_sheet("capacitacion_sintetica")
    encabezar(ws4, ["n", "id_caso", "escenario", "titulo", "que_debe_aprender_la_coordinadora",
                    "decision_esperada_del_instrumento", "escalamiento", "marca"])
    aprendizaje = {
        "REGISTRO_CON_INFORMACION_SUFICIENTE": "Reconocer el estado esperado cuando la evidencia previa alcanza, sin inventar ausencias.",
        "DATOS_FALTANTES": "No convertir una ausencia en incumplimiento: AUSENTE no es NEGATIVA.",
        "GRUPO_REPETIDO_EN_VARIOS_BLOQUES": "Distinguir fila, grupo-actividad y bloque antes de contar cupos u horas.",
        "CRUCE_DOCENTE_APARENTE_POR_DUPLICACION": "Deduplicar por docente, día y franja antes de declarar un cruce.",
        "ASIGNATURA_COMPARTIDA": "No confundir compartida con combinada; usar la marca y el programa principal.",
        "ASIGNATURA_COMBINADA": "No contar una fila como una asignatura cuando agrupa varias.",
        "DEPENDENCIA_TEORIA_PRACTICA": "Dimensionar el cupo del teórico con sus prácticos desplegados.",
        "INCOMPATIBILIDAD_ACTIVIDAD_ESPACIO": "Separar R-03 (tipo de espacio) de R-04 (aforo): un aforo suficiente no salva un espacio incompatible.",
        "REGLA_DE_APERTURA_EN_CONFLICTO": "Abstenerse y escalar cuando cuatro umbrales dan respuestas distintas.",
        "EVIDENCIA_POSTERIOR_NO_UTILIZABLE_PARA_DECISION_PREVIA": "No usar lo que se supo después para juzgar lo que se decidió antes.",
        "ESTADO_DE_GRUPO_CONTRADICTORIO_ENTRE_CAMPOS": "Declarar CONTRADICTORIA cuando tres campos dicen cosas distintas del mismo hecho.",
        "CASO_QUE_DEBE_ESCALARSE_A_DECANATURA_O_HABITAT": "Reconocer que el instrumento no decide sobre espacios ni sobre cupo institucional.",
    }
    for i, c in enumerate(casos, start=1):
        ws4.append([
            i, c["id_caso"], c["escenario"], c["titulo"],
            aprendizaje[c["escenario"]],
            c["decision_esperada_del_instrumento"],
            c["escalamiento"] or "NO_APLICA",
            c["marca"],
        ])
    ajustar_anchos(ws4, {"A": 5, "B": 34, "C": 46, "D": 48, "E": 80, "F": 46, "G": 24, "H": 44})
    for fila in ws4.iter_rows(min_row=2):
        for celda in fila:
            celda.alignment = Alignment(vertical="top", wrap_text=True)

    wb.save(ruta)


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main() -> None:
    base = Path(__file__).resolve().parent
    banco = construir_banco()

    ruta_json = base / "BANCO_CASOS_VALIDACION_HUMANA_R07_HV1.json"
    ruta_md = base / "CASOS_CAPACITACION_SINTETICOS_R07_HV1.md"
    ruta_xlsx = base / "PLANTILLA_CASOS_VALIDACION_HUMANA_R07.xlsx"

    ruta_json.write_text(
        json.dumps(banco, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    ruta_md.write_text(generar_markdown(banco), encoding="utf-8")
    generar_excel(banco, ruta_xlsx)

    print(f"OK  {ruta_json.name}")
    print(f"OK  {ruta_md.name}")
    print(f"OK  {ruta_xlsx.name}")
    print(f"Casos: {banco['resumen_cobertura']['n_casos']} · "
          f"cobertura completa: {banco['resumen_cobertura']['cobertura_completa']}")


if __name__ == "__main__":
    main()
