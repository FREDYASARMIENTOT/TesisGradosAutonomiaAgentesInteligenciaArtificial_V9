"""Modelo de datos de la validación humana prospectiva R07-HV1.

Este módulo define el contrato de la extensión humana de R07. Es **independiente**
del núcleo experimental de R07: la validación humana es una actividad nueva,
versionada y diferenciada.

Regla científica central
------------------------

Los validadores serán **personas reales**. Sus respuestas no pueden generarse,
inferirse ni sustituirse. Este módulo no contiene ninguna respuesta: contiene el
contrato que las respuestas deberán cumplir cuando existan.

Distinción epistémica que este módulo hace cumplir
--------------------------------------------------

* **V1** Validación de contenido del proceso — la persona confirma, corrige o
  rechaza la representación de una actividad, secuencia, regla o rol.
* **V2** Validación humana experta de casos — la persona revisa un expediente
  anonimizado y emite un juicio funcional.
* **V3** Validación institucional formal — aprobación por autoridad competente.
  **No se deriva de V1 ni de V2.**

Una validación experta de las coordinadoras **no** es evidencia de que la
Universidad aprobó el sistema. Este módulo nunca produce V3.
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any, Literal, Sequence

# ---------------------------------------------------------------------------
# Versiones y estados
# ---------------------------------------------------------------------------

#: Identificador de la extensión de validación humana.
VERSION_VALIDACION_HUMANA = "R07-HV1"

#: Versión del instrumento. Se congela antes de recoger respuestas.
VERSION_INSTRUMENTO = "R07-HV1-INSTR-1.0.0"

#: Rúbrica con la que se generaron las predicciones comparadas. NO se modifica.
VERSION_RUBRICA_R07 = "RUBRICA_R07_V2.0.0"
HASH_RUBRICA_R07 = "509e869ef69f771b01e9ef675b70ba705cc7d6c3e2593ada2990d104da399130"

#: Estados del ciclo de validación humana.
ESTADO_PROTOCOLO_PREPARADO = "PROTOCOLO_VALIDACION_HUMANA_PREPARADO"
ESTADO_NO_EJECUTADA = "EVALUACION_HUMANA_NO_EJECUTADA"
ESTADO_VALIDACION_EXPERIMENTAL = "VALIDACION_HUMANA_EXPERTA_PROSPECTIVA"

#: Naturaleza de la etiqueta humana. Nunca se convierte en Y_REAL por defecto.
NATURALEZA_ETIQUETA_HUMANA = "Y_HUMAN_EXPERT"

# ---------------------------------------------------------------------------
# Validadores funcionales
# ---------------------------------------------------------------------------

#: Identificadores funcionales. En datasets y estadísticas SOLO se usa el
#: identificador: nunca el nombre ni el correo.
VAL_COORD_CLAUSTRO = "VAL_COORD_CLAUSTRO"
VAL_COORD_QUINTA_MUTIS = "VAL_COORD_QUINTA_MUTIS"
VAL_SECRETARIA_ECI = "VAL_SECRETARIA_ECI"
VAL_HABITAT = "VAL_HABITAT"
VAL_DECANATURA_ECI = "VAL_DECANATURA_ECI"

VALID_ADICIONALES: tuple[str, ...] = (
    VAL_SECRETARIA_ECI, VAL_HABITAT, VAL_DECANATURA_ECI
)

#: Ámbitos funcionales que un validador puede cubrir.
AMBITO_CLAUSTRO = "CLAUSTRO"
AMBITO_QUINTA_MUTIS = "QUINTA_DE_MUTIS"
AMBITO_SECRETARIA = "SECRETARIA_ACADEMICA"
AMBITO_ESPACIOS = "ESPACIOS_HABITAT"
AMBITO_DECANATURA = "DECANATURA"

#: Competencias por validador. Un validador NO evalúa fuera de su ámbito.
COMPETENCIAS: dict[str, tuple[str, ...]] = {
    VAL_COORD_CLAUSTRO: (
        "VALIDACION_PROCESO",
        "CASOS_PLANIFICACION",
        "CASOS_DEMANDA",
        "CASOS_HORARIO",
        "CASOS_CREDITOS",
        "CASOS_SERVICIOS",
    ),
    VAL_COORD_QUINTA_MUTIS: (
        "VALIDACION_PROCESO",
        "CASOS_PLANIFICACION",
        "CASOS_DEMANDA",
        "CASOS_HORARIO",
        "CASOS_CREDITOS",
        "CASOS_SERVICIOS",
        "CASOS_ESPACIOS",
    ),
    VAL_SECRETARIA_ECI: (
        "CASOS_CARGUE",
        "CASOS_REGISTRO",
        "CASOS_RADICACION",
    ),
    VAL_HABITAT: (
        "CASOS_ESPACIOS",
        "CASOS_ASIGNACION_SALON",
    ),
    VAL_DECANATURA_ECI: (
        "CASOS_APROBACION",
        "CASOS_PRESUPUESTO",
        "CASOS_ASIGNACION_DOCENTE",
    ),
}


@dataclass(frozen=True, slots=True)
class ValidadorFuncional:
    """Un validador humano real.

    ``nombre_restricted`` y ``correo_restricted`` se conservan SOLO para el mapa
    de participación y la gestión de la invitación por el investigador. **No**
    entran en datasets, resultados ni estadísticas.
    """

    id_funcional: str
    ambito: str
    rol_documentado: str
    competencias: tuple[str, ...]
    nombre_restricted: str = ""
    correo_restricted: str = ""
    participacion_confirmada: bool = False
    consentimiento_registrado: bool = False
    autorizacion_etica: bool = False

    def __post_init__(self) -> None:
        if not self.id_funcional.startswith("VAL_"):
            raise ValueError(
                f"Identificador funcional inválido: {self.id_funcional!r}. "
                "Debe empezar por VAL_ para no exponer nombres."
            )

    @property
    def habilitado_para_evaluar(self) -> bool:
        """¿Puede esta persona emitir juicios utilizables?

        Requiere participación confirmada, consentimiento registrado y
        autorización ética. Sin los tres, no se recogen ni se usan respuestas.
        """
        return (
            self.participacion_confirmada
            and self.consentimiento_registrado
            and self.autorizacion_etica
        )

    def puede_evaluar(self, competencia: str) -> bool:
        """¿Es competente para este tipo de caso?"""
        return competencia in self.competencias

    def como_diccionario_publico(self) -> dict[str, Any]:
        """Representación sin datos personales, apta para artefactos públicos."""
        return {
            "id_funcional": self.id_funcional,
            "ambito": self.ambito,
            "rol_documentado": self.rol_documentado,
            "competencias": list(self.competencias),
            "participacion_confirmada": self.participacion_confirmada,
            "consentimiento_registrado": self.consentimiento_registrado,
            "autorizacion_etica": self.autorizacion_etica,
            "habilitado_para_evaluar": self.habilitado_para_evaluar,
        }


#: Panel primario. Nombres SOLO para gestión de la invitación por el investigador.
#: La participación NO está confirmada y el consentimiento NO existe todavía.
PANEL_VALIDADORES: tuple[ValidadorFuncional, ...] = (
    ValidadorFuncional(
        id_funcional=VAL_COORD_CLAUSTRO,
        ambito=AMBITO_CLAUSTRO,
        rol_documentado="Coordinación de programas, sede Claustro",
        competencias=COMPETENCIAS[VAL_COORD_CLAUSTRO],
        nombre_restricted="Jeimy Alexandra Sáenz Marulanda",
        correo_restricted="jeimy.saenz@urosario.edu.co",
    ),
    ValidadorFuncional(
        id_funcional=VAL_COORD_QUINTA_MUTIS,
        ambito=AMBITO_QUINTA_MUTIS,
        rol_documentado="Coordinación de programas, sede Quinta de Mutis",
        competencias=COMPETENCIAS[VAL_COORD_QUINTA_MUTIS],
        nombre_restricted="Angélica Johanna Rincón Espitia",
        correo_restricted="angelica.rincon@urosario.edu.co",
    ),
    ValidadorFuncional(
        id_funcional=VAL_SECRETARIA_ECI,
        ambito=AMBITO_SECRETARIA,
        rol_documentado="Secretaría Académica ECI",
        competencias=COMPETENCIAS[VAL_SECRETARIA_ECI],
        nombre_restricted="Juan Pablo Reina Castro",
    ),
    ValidadorFuncional(
        id_funcional=VAL_HABITAT,
        ambito=AMBITO_ESPACIOS,
        rol_documentado="Hábitat, asignación de espacios",
        competencias=COMPETENCIAS[VAL_HABITAT],
        nombre_restricted="Julio César Moreno",
    ),
    ValidadorFuncional(
        id_funcional=VAL_DECANATURA_ECI,
        ambito=AMBITO_DECANATURA,
        rol_documentado="Decanatura ECI",
        competencias=COMPETENCIAS[VAL_DECANATURA_ECI],
        nombre_restricted="Benjamín Raphael Quesada",
    ),
)


# ---------------------------------------------------------------------------
# Escala de valoración
# ---------------------------------------------------------------------------

CLAS_CONSISTENTE = "CONSISTENTE"
CLAS_NO_CONSISTENTE = "NO_CONSISTENTE"
CLAS_INDETERMINADO = "INDETERMINADO"
CLAS_CONTRADICTORIO = "CONTRADICTORIO"
CLAS_FUERA_COMPETENCIA = "FUERA_DE_COMPETENCIA"

CLASIFICACIONES: tuple[str, ...] = (
    CLAS_CONSISTENTE,
    CLAS_NO_CONSISTENTE,
    CLAS_INDETERMINADO,
    CLAS_CONTRADICTORIO,
    CLAS_FUERA_COMPETENCIA,
)

SIGNIFICADO_CLASIFICACION: dict[str, str] = {
    CLAS_CONSISTENTE: (
        "La evidencia presentada respalda la coherencia del caso dentro del "
        "ámbito evaluado."
    ),
    CLAS_NO_CONSISTENTE: (
        "Existe evidencia suficiente de una contradicción o incumplimiento "
        "aplicable."
    ),
    CLAS_INDETERMINADO: "La evidencia no permite emitir un juicio.",
    CLAS_CONTRADICTORIO: (
        "Las fuentes disponibles sostienen afirmaciones incompatibles."
    ),
    CLAS_FUERA_COMPETENCIA: (
        "El caso requiere otra instancia o especialidad."
    ),
}

CONF_BAJA = "BAJA"
CONF_MEDIA = "MEDIA"
CONF_ALTA = "ALTA"
CONFIANZAS: tuple[str, ...] = (CONF_BAJA, CONF_MEDIA, CONF_ALTA)

#: Acciones posibles tras el juicio.
ACC_AVANZAR = "AVANZAR"
ACC_DEVOLVER = "DEVOLVER"
ACC_INDETERMINADO = "DEJAR_INDETERMINADO"
ACC_ESCALAR = "ESCALAR_OTRA_INSTANCIA"
ACCIONES: tuple[str, ...] = (ACC_AVANZAR, ACC_DEVOLVER, ACC_INDETERMINADO, ACC_ESCALAR)

#: Estados de respuesta. Distingue dato ausente de incumplimiento.
EST_EVIDENCIA_SUFICIENTE = "EVIDENCIA_SUFICIENTE"
EST_AUSENCIA_DE_EVIDENCIA = "AUSENCIA_DE_EVIDENCIA"
EST_EVIDENCIA_DE_INCUMPLIMIENTO = "EVIDENCIA_DE_INCUMPLIMIENTO"
EST_EVIDENCIA_CONTRADICTORIA = "EVIDENCIA_CONTRADICTORIA"
EST_EVIDENCIA_POSTERIOR = "EVIDENCIA_POSTERIOR"
ESTADOS_EVIDENCIA_HUMANA: tuple[str, ...] = (
    EST_EVIDENCIA_SUFICIENTE,
    EST_AUSENCIA_DE_EVIDENCIA,
    EST_EVIDENCIA_DE_INCUMPLIMIENTO,
    EST_EVIDENCIA_CONTRADICTORIA,
    EST_EVIDENCIA_POSTERIOR,
)

#: Estado del consentimiento y de la autorización ética.
CONS_PENDIENTE = "PENDIENTE"
CONS_OTORGADO = "OTORGADO"
CONS_RECHAZADO = "RECHAZADO"
CONS_NO_APLICA = "NO_APLICA"

#: Origen de una respuesta. Solo `HUMANA_REAL` es utilizable como evidencia.
ORIGEN_HUMANA_REAL = "HUMANA_REAL"
ORIGEN_SIMULADA = "SIMULADA"


# ---------------------------------------------------------------------------
# Contrato de una evaluación humana
# ---------------------------------------------------------------------------


@dataclass(frozen=True, slots=True)
class EvaluacionHumana:
    """Una evaluación emitida por una persona real sobre un caso.

    Este contrato NO puede instanciarse con respuestas inventadas. El campo
    ``origen_respuesta`` existe para que una prueba de software pueda usar
    ``SIMULADA`` y quede marcada como no evidencia.
    """

    id_evaluacion: str
    id_caso: str
    id_validador_funcional: str
    version_instrumento: str
    version_rubrica: str
    fecha_evaluacion: str
    constructo: Literal["C1", "C2", "C3", "PROCESO"]
    clasificacion: str
    confianza: str
    justificacion: str
    fuentes_consultadas: tuple[str, ...] = ()
    temporalidad_verificada: bool = False
    evidencia_suficiente: bool = False
    estado_evidencia: str = EST_AUSENCIA_DE_EVIDENCIA
    regla_aplicada: str | None = None
    remision_requerida: str | None = None
    accion_sugerida: str = ACC_INDETERMINADO
    observaciones: str = ""
    estado_consentimiento: str = CONS_PENDIENTE
    estado_autorizacion_etica: str = CONS_PENDIENTE
    hash_expediente: str = ""
    hash_respuesta: str = ""
    origen_respuesta: str = ORIGEN_HUMANA_REAL
    es_juicio_individual: bool = True

    def __post_init__(self) -> None:
        if self.clasificacion not in CLASIFICACIONES:
            raise ValueError(
                f"Clasificación inválida {self.clasificacion!r}; "
                f"válidas: {CLASIFICACIONES}"
            )
        if self.confianza not in CONFIANZAS:
            raise ValueError(
                f"Confianza inválida {self.confianza!r}; válidas: {CONFIANZAS}"
            )
        if self.accion_sugerida not in ACCIONES:
            raise ValueError(
                f"Acción inválida {self.accion_sugerida!r}; válidas: {ACCIONES}"
            )
        if self.estado_evidencia not in ESTADOS_EVIDENCIA_HUMANA:
            raise ValueError(
                f"Estado de evidencia inválido {self.estado_evidencia!r}; "
                f"válidos: {ESTADOS_EVIDENCIA_HUMANA}"
            )
        if self.constructo == "C3":
            raise ValueError(
                "El uso operativo (C3) no se somete a juicio de calidad "
                "institucional. No se acepta una evaluación humana sobre C3 "
                "como medida de coherencia."
            )

    @property
    def es_evidencia_utilizable(self) -> bool:
        """¿Puede esta respuesta usarse como evidencia experimental?

        Requiere: origen humano real, consentimiento otorgado y autorización
        ética otorgada. Una respuesta simulada nunca es evidencia.
        """
        return (
            self.origen_respuesta == ORIGEN_HUMANA_REAL
            and self.estado_consentimiento == CONS_OTORGADO
            and self.estado_autorizacion_etica == CONS_OTORGADO
        )

    def como_diccionario(self, *, publico: bool = True) -> dict[str, Any]:
        """Representación serializable.

        Con ``publico=True`` se omiten los campos que podrían exponer datos
        personales o permitir reidentificación.
        """
        d: dict[str, Any] = {
            "id_evaluacion": self.id_evaluacion,
            "id_caso": self.id_caso,
            "id_validador_funcional": self.id_validador_funcional,
            "version_instrumento": self.version_instrumento,
            "version_rubrica": self.version_rubrica,
            "fecha_evaluacion": self.fecha_evaluacion,
            "constructo": self.constructo,
            "clasificacion": self.clasificacion,
            "confianza": self.confianza,
            "justificacion": self.justificacion,
            "fuentes_consultadas": list(self.fuentes_consultadas),
            "temporalidad_verificada": self.temporalidad_verificada,
            "evidencia_suficiente": self.evidencia_suficiente,
            "estado_evidencia": self.estado_evidencia,
            "regla_aplicada": self.regla_aplicada,
            "remision_requerida": self.remision_requerida,
            "accion_sugerida": self.accion_sugerida,
            "observaciones": self.observaciones,
            "estado_consentimiento": self.estado_consentimiento,
            "estado_autorizacion_etica": self.estado_autorizacion_etica,
            "hash_expediente": self.hash_expediente,
            "hash_respuesta": self.hash_respuesta,
            "origen_respuesta": self.origen_respuesta,
            "es_juicio_individual": self.es_juicio_individual,
            "es_evidencia_utilizable": self.es_evidencia_utilizable,
            "naturaleza_etiqueta": NATURALEZA_ETIQUETA_HUMANA,
        }
        if not publico:
            d["_nota_acceso_restringido"] = (
                "Representación completa. Uso restringido al investigador."
            )
        return d


def hash_contenido(obj: Any) -> str:
    """Hash determinista de un contenido serializable."""
    return hashlib.sha256(
        json.dumps(obj, sort_keys=True, ensure_ascii=False, default=str).encode("utf-8")
    ).hexdigest()


def construir_evaluacion(
    *,
    id_caso: str,
    id_validador_funcional: str,
    constructo: str,
    clasificacion: str,
    confianza: str,
    justificacion: str,
    expediente: dict[str, Any],
    id_evaluacion: str | None = None,
    **extra: Any,
) -> EvaluacionHumana:
    """Construye una evaluación humana calculando sus hashes.

    El ``hash_expediente`` vincula la respuesta al expediente exacto que la
    persona vio. El ``hash_respuesta`` sella el contenido de la respuesta.
    """
    h_exp = hash_contenido(expediente)
    cuerpo = {
        "id_caso": id_caso,
        "id_validador_funcional": id_validador_funcional,
        "constructo": constructo,
        "clasificacion": clasificacion,
        "confianza": confianza,
        "justificacion": justificacion,
        "hash_expediente": h_exp,
    }
    return EvaluacionHumana(
        id_evaluacion=id_evaluacion or f"EV-{id_caso}-{id_validador_funcional}",
        id_caso=id_caso,
        id_validador_funcional=id_validador_funcional,
        version_instrumento=VERSION_INSTRUMENTO,
        version_rubrica=VERSION_RUBRICA_R07,
        fecha_evaluacion=extra.pop(
            "fecha_evaluacion", datetime.now(timezone.utc).isoformat()
        ),
        constructo=constructo,  # type: ignore[arg-type]
        clasificacion=clasificacion,
        confianza=confianza,
        justificacion=justificacion,
        hash_expediente=h_exp,
        hash_respuesta=hash_contenido(cuerpo),
        **extra,
    )


# ---------------------------------------------------------------------------
# Verificaciones del protocolo
# ---------------------------------------------------------------------------


def estado_global_validacion_humana() -> dict[str, Any]:
    """Estado real de la validación humana. No afirma lo que no ocurrió."""
    habilitados = [v for v in PANEL_VALIDADORES if v.habilitado_para_evaluar]
    confirmados = [v for v in PANEL_VALIDADORES if v.participacion_confirmada]
    con_consentimiento = [
        v for v in PANEL_VALIDADORES if v.consentimiento_registrado
    ]
    con_etica = [v for v in PANEL_VALIDADORES if v.autorizacion_etica]

    return {
        "version": VERSION_VALIDACION_HUMANA,
        "version_instrumento": VERSION_INSTRUMENTO,
        "version_rubrica_congelada": VERSION_RUBRICA_R07,
        "hash_rubrica_congelada": HASH_RUBRICA_R07,
        "estado": ESTADO_PROTOCOLO_PREPARADO,
        "estado_ejecucion": ESTADO_NO_EJECUTADA,
        "n_validadores_previstos": len(PANEL_VALIDADORES),
        "n_participacion_confirmada": len(confirmados),
        "n_consentimiento_registrado": len(con_consentimiento),
        "n_autorizacion_etica": len(con_etica),
        "n_habilitados_para_evaluar": len(habilitados),
        "n_respuestas_reales_recibidas": 0,
        "etiqueta_humana": NATURALEZA_ETIQUETA_HUMANA,
        "declaraciones_no_emitidas": [
            "VALIDACION_HUMANA_REAL",
            "VALIDACION_INSTITUCIONAL_REAL",
            "INSTITUCIONALIZADO_VERIFICADO",
            "GENERALIZACION_EMPIRICA_ENTRE_DOMINIOS",
            "SUPERIORIDAD_DE_UN_FLUJO",
            "R07_VALIDADO",
        ],
        "advertencia": (
            "El protocolo esta PREPARADO. No se ha contactado a ninguna persona, "
            "no existe consentimiento registrado y no se ha recibido ninguna "
            "respuesta. Las validaciones V1 y V2 que produzcan las coordinadoras "
            "NO constituyen validacion institucional formal (V3)."
        ),
        "sesgo_de_incorporacion": (
            "Los validadores participaron en la reconstruccion del proceso y "
            "pueden haber contribuido a definir los criterios. Sus juicios NO son "
            "una referencia completamente independiente del conocimiento usado en "
            "el diseno. Se declara como sesgo de incorporacion."
        ),
    }
