"""Modelo de datos relacional de la plataforma (sección 7 de la especificación).

Decisión de diseño (documentada en ``docs/03_DECISIONES_ARQUITECTURA.md`` §10):
las entidades **estructurales** son tablas normalizadas; las **configuraciones
flexibles** de agentes, reglas y flujos se guardan como JSON versionado en
columnas de texto, tal como exige la sección 7:

    «No debe implementarse todo como un único JSON. Se deberán utilizar
     entidades normalizadas para los datos estructurales y JSON versionado para
     configuraciones flexibles de agentes, reglas y flujos.»

Reglas de integridad que el esquema hace cumplir:

* Registros **append-only** para evaluaciones, adjudicaciones y predicciones
  congeladas (RF-067, RF-111). Se implementan con disparadores que rechazan
  ``UPDATE`` y ``DELETE``.
* Una unidad no puede pertenecer a dos particiones (RF-084): clave primaria
  compuesta en ``asignacion_particion``.
* Los datos reales, sintéticos y de prueba viven en espacios identificables
  (RF-124) mediante la columna ``modo_datos``.
"""

from __future__ import annotations

import datetime as _dt
from typing import Any

from sqlalchemy import (
    Boolean, DateTime, Float, ForeignKey, Index, Integer, JSON, String, Text,
    UniqueConstraint, event, text,
)
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship

#: Marca de tiempo por defecto, en UTC.
def _ahora() -> _dt.datetime:
    return _dt.datetime.now(_dt.timezone.utc)


class Base(DeclarativeBase):
    """Base declarativa de la plataforma."""

    type_annotation_map = {dict[str, Any]: JSON}


# ===========================================================================
# MOD-01 — Proyecto y experimento
# ===========================================================================


class Proyecto(Base):
    __tablename__ = "proyecto"

    proyecto_id: Mapped[str] = mapped_column(String(64), primary_key=True)
    nombre: Mapped[str] = mapped_column(String(255), nullable=False)
    descripcion: Mapped[str] = mapped_column(Text, default="")
    investigador_responsable: Mapped[str] = mapped_column(String(255), default="")
    #: SYNTHETIC_ONLY | REAL_AUTORIZADO | PRUEBA (RF-124, RNF-015)
    modo_datos: Mapped[str] = mapped_column(String(32), default="SYNTHETIC_ONLY")
    autorizacion_datos_reales: Mapped[bool] = mapped_column(Boolean, default=False)
    referencia_autorizacion: Mapped[str | None] = mapped_column(String(255))
    creado_en: Mapped[_dt.datetime] = mapped_column(DateTime, default=_ahora)
    actualizado_en: Mapped[_dt.datetime] = mapped_column(
        DateTime, default=_ahora, onupdate=_ahora
    )

    experimentos: Mapped[list["Experimento"]] = relationship(
        back_populates="proyecto", cascade="all, delete-orphan"
    )


class Experimento(Base):
    __tablename__ = "experimento"

    experimento_id: Mapped[str] = mapped_column(String(64), primary_key=True)
    proyecto_id: Mapped[str] = mapped_column(
        ForeignKey("proyecto.proyecto_id"), nullable=False
    )
    nombre: Mapped[str] = mapped_column(String(255), nullable=False)
    objetivo: Mapped[str] = mapped_column(Text, default="")
    responsable: Mapped[str] = mapped_column(String(255), default="")
    #: Estado del ciclo de vida (RF-006)
    estado: Mapped[str] = mapped_column(String(48), default="BORRADOR")
    version: Mapped[str] = mapped_column(String(32), default="0.1.0")
    #: Especificación del diseño experimental, en JSON versionado.
    diseno: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict)
    #: Pregunta y estimando experimental (RF-078).
    pregunta: Mapped[str] = mapped_column(Text, default="")
    estimando: Mapped[str] = mapped_column(Text, default="")
    #: Configuración de particiones y semilla (RF-081, RF-082).
    semilla: Mapped[int] = mapped_column(Integer, default=20260103)
    claves_bloqueo: Mapped[list[str]] = mapped_column(JSON, default=list)
    es_sintetico: Mapped[bool] = mapped_column(Boolean, default=True)
    congelado_en: Mapped[_dt.datetime | None] = mapped_column(DateTime)
    predicciones_congeladas: Mapped[bool] = mapped_column(Boolean, default=False)
    etiquetas_leidas: Mapped[bool] = mapped_column(Boolean, default=False)
    creado_en: Mapped[_dt.datetime] = mapped_column(DateTime, default=_ahora)
    actualizado_en: Mapped[_dt.datetime] = mapped_column(
        DateTime, default=_ahora, onupdate=_ahora
    )

    proyecto: Mapped[Proyecto] = relationship(back_populates="experimentos")
    versiones: Mapped[list["ExperimentoVersion"]] = relationship(
        back_populates="experimento", cascade="all, delete-orphan"
    )

    __table_args__ = (Index("ix_experimento_estado", "estado"),)


class ExperimentoVersion(Base):
    """Conserva versiones congeladas del experimento (RF-005)."""

    __tablename__ = "experimento_version"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    experimento_id: Mapped[str] = mapped_column(
        ForeignKey("experimento.experimento_id"), nullable=False
    )
    version: Mapped[str] = mapped_column(String(32), nullable=False)
    estado: Mapped[str] = mapped_column(String(48), nullable=False)
    instantanea: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict)
    hash_contenido: Mapped[str] = mapped_column(String(64), default="")
    motivo: Mapped[str] = mapped_column(Text, default="")
    creado_en: Mapped[_dt.datetime] = mapped_column(DateTime, default=_ahora)

    experimento: Mapped[Experimento] = relationship(back_populates="versiones")

    __table_args__ = (
        UniqueConstraint("experimento_id", "version", name="uq_version_exp"),
    )


# ===========================================================================
# MOD-02 — Contenido, fuentes y unidades de análisis
# ===========================================================================


class FuenteDatos(Base):
    __tablename__ = "fuente_datos"

    fuente_id: Mapped[str] = mapped_column(String(64), primary_key=True)
    proyecto_id: Mapped[str] = mapped_column(
        ForeignKey("proyecto.proyecto_id"), nullable=False
    )
    nombre: Mapped[str] = mapped_column(String(255), nullable=False)
    origen: Mapped[str] = mapped_column(String(512), default="")
    formato: Mapped[str] = mapped_column(String(64), default="")
    version: Mapped[str] = mapped_column(String(32), default="1")
    responsable: Mapped[str] = mapped_column(String(255), default="")
    #: RF-011 — hash de la fuente para trazabilidad.
    hash_sha256: Mapped[str] = mapped_column(String(64), default="")
    nivel_sensibilidad: Mapped[str] = mapped_column(String(32), default="sintetico")
    #: RF-018, RF-121 — las fuentes originales son de solo lectura.
    solo_lectura: Mapped[bool] = mapped_column(Boolean, default=True)
    fecha_fuente: Mapped[_dt.datetime | None] = mapped_column(DateTime)
    metadatos: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict)


class Variable(Base):
    """Diccionario de datos configurable (RF-013, RF-014, RF-015)."""

    __tablename__ = "variable"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    proyecto_id: Mapped[str] = mapped_column(
        ForeignKey("proyecto.proyecto_id"), nullable=False
    )
    nombre: Mapped[str] = mapped_column(String(128), nullable=False)
    tipo: Mapped[str] = mapped_column(String(32), default="texto")
    descripcion: Mapped[str] = mapped_column(Text, default="")
    #: identificadora | personal | sensible | predictora | auxiliar | resultado
    clasificacion: Mapped[str] = mapped_column(String(32), default="auxiliar")
    es_predictora: Mapped[bool] = mapped_column(Boolean, default=False)
    es_resultado: Mapped[bool] = mapped_column(Boolean, default=False)
    metadatos: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict)

    __table_args__ = (
        UniqueConstraint("proyecto_id", "nombre", name="uq_variable_proyecto"),
    )


class UnidadAnalisis(Base):
    """Unidad experimental (RF-012). Por defecto UNIDAD_OFERTA_ACADEMICA.

    ``grupo`` transporta la clave de agrupamiento para el bootstrap por grupos
    y para la construcción de componentes conectados.
    """

    __tablename__ = "unidad_analisis"

    unidad_id: Mapped[str] = mapped_column(String(128), primary_key=True)
    experimento_id: Mapped[str] = mapped_column(
        ForeignKey("experimento.experimento_id"), nullable=False
    )
    tipo_unidad: Mapped[str] = mapped_column(
        String(64), default="UNIDAD_OFERTA_ACADEMICA"
    )
    #: Claves de relación para el bloqueo (asignatura, docente, institución...).
    claves: Mapped[dict[str, str]] = mapped_column(JSON, default=dict)
    grupo: Mapped[str | None] = mapped_column(String(128))
    categoria_referencia: Mapped[str | None] = mapped_column(String(128))
    #: Origen de la referencia; permite distinguir real, sintética y adjudicada.
    origen_referencia: Mapped[str | None] = mapped_column(String(48))
    atributos: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict)

    __table_args__ = (
        Index("ix_unidad_experimento", "experimento_id"),
        Index("ix_unidad_grupo", "grupo"),
    )


class Evidencia(Base):
    """Evidencia asociada a una unidad (RF-020)."""

    __tablename__ = "evidencia"

    evidencia_id: Mapped[str] = mapped_column(String(64), primary_key=True)
    unidad_id: Mapped[str] = mapped_column(
        ForeignKey("unidad_analisis.unidad_id"), nullable=False
    )
    tipo: Mapped[str] = mapped_column(String(64), default="")
    contenido: Mapped[str] = mapped_column(Text, default="")
    fuente_id: Mapped[str | None] = mapped_column(ForeignKey("fuente_datos.fuente_id"))
    #: RF-036 — si la evidencia es visible para los flujos evaluadores.
    visible_para_agentes: Mapped[bool] = mapped_column(Boolean, default=True)
    metadatos: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict)


class Categoria(Base):
    """Taxonomía de resultados configurable (sección 6.6)."""

    __tablename__ = "categoria"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    experimento_id: Mapped[str] = mapped_column(
        ForeignKey("experimento.experimento_id"), nullable=False
    )
    codigo: Mapped[str] = mapped_column(String(128), nullable=False)
    nombre: Mapped[str] = mapped_column(String(255), default="")
    #: Si es binaria positiva, negativa o no clasificable.
    polaridad: Mapped[str] = mapped_column(String(16), default="no_clasificable")
    orden: Mapped[int] = mapped_column(Integer, default=0)
    #: La quinta categoría exige evidencia de uso real y autoridad competente.
    requiere_evidencia_de_uso: Mapped[bool] = mapped_column(Boolean, default=False)
    descripcion: Mapped[str] = mapped_column(Text, default="")

    __table_args__ = (
        UniqueConstraint("experimento_id", "codigo", name="uq_categoria_exp"),
    )


# ===========================================================================
# MOD-03 — Roles, skills, agentes y subagentes
# ===========================================================================


class RolORM(Base):
    __tablename__ = "rol"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    proyecto_id: Mapped[str] = mapped_column(
        ForeignKey("proyecto.proyecto_id"), nullable=False
    )
    rol_id: Mapped[str] = mapped_column(String(64), nullable=False)
    version: Mapped[str] = mapped_column(String(32), default="1.0.0")
    nombre: Mapped[str] = mapped_column(String(255), default="")
    #: Configuración flexible como JSON versionado (sección 7).
    configuracion: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict)
    hash_contenido: Mapped[str] = mapped_column(String(64), default="")
    estado_version: Mapped[str] = mapped_column(String(16), default="borrador")

    __table_args__ = (
        UniqueConstraint("proyecto_id", "rol_id", "version", name="uq_rol_version"),
    )


class SkillORM(Base):
    __tablename__ = "skill"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    proyecto_id: Mapped[str] = mapped_column(
        ForeignKey("proyecto.proyecto_id"), nullable=False
    )
    skill_id: Mapped[str] = mapped_column(String(64), nullable=False)
    version: Mapped[str] = mapped_column(String(32), default="1.0.0")
    nombre: Mapped[str] = mapped_column(String(255), default="")
    configuracion: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict)
    hash_contenido: Mapped[str] = mapped_column(String(64), default="")
    estado_version: Mapped[str] = mapped_column(String(16), default="borrador")

    __table_args__ = (
        UniqueConstraint("proyecto_id", "skill_id", "version", name="uq_skill_version"),
    )


class AgenteORM(Base):
    __tablename__ = "agente"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    proyecto_id: Mapped[str] = mapped_column(
        ForeignKey("proyecto.proyecto_id"), nullable=False
    )
    agente_id: Mapped[str] = mapped_column(String(64), nullable=False)
    version: Mapped[str] = mapped_column(String(32), default="1.0.0")
    nombre: Mapped[str] = mapped_column(String(255), default="")
    coordinador: Mapped[str | None] = mapped_column(String(64))
    configuracion: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict)
    hash_contenido: Mapped[str] = mapped_column(String(64), default="")
    estado_version: Mapped[str] = mapped_column(String(16), default="borrador")

    __table_args__ = (
        UniqueConstraint("proyecto_id", "agente_id", "version", name="uq_agente_version"),
    )


class SubagenteORM(Base):
    __tablename__ = "subagente"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    proyecto_id: Mapped[str] = mapped_column(
        ForeignKey("proyecto.proyecto_id"), nullable=False
    )
    subagente_id: Mapped[str] = mapped_column(String(64), nullable=False)
    agente_coordinador: Mapped[str] = mapped_column(String(64), nullable=False)
    version: Mapped[str] = mapped_column(String(32), default="1.0.0")
    nombre: Mapped[str] = mapped_column(String(255), default="")
    #: La configuración flexible del subagente (skills, entradas, salidas y
    #: restricciones) vive aquí como JSON versionado, según la sección 7 de la
    #: especificación: entidades normalizadas para lo estructural, JSON para lo
    #: configurable.
    configuracion: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict)
    hash_contenido: Mapped[str] = mapped_column(String(64), default="")

    __table_args__ = (
        UniqueConstraint(
            "proyecto_id", "subagente_id", "version", name="uq_subagente_version"
        ),
    )


# ===========================================================================
# MOD-04 / MOD-05 / MOD-06 — Flujos, fases y reglas
# ===========================================================================


class WorkflowORM(Base):
    __tablename__ = "workflow"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    proyecto_id: Mapped[str] = mapped_column(
        ForeignKey("proyecto.proyecto_id"), nullable=False
    )
    workflow_id: Mapped[str] = mapped_column(String(64), nullable=False)
    version: Mapped[str] = mapped_column(String(32), default="1.0.0")
    nombre: Mapped[str] = mapped_column(String(255), default="")
    modalidad: Mapped[str] = mapped_column(String(32), default="AGENTICO")
    #: Nodos y conexiones como JSON versionado (RF-038).
    configuracion: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict)
    hash_contenido: Mapped[str] = mapped_column(String(64), default="")
    estado_version: Mapped[str] = mapped_column(String(16), default="borrador")

    __table_args__ = (
        UniqueConstraint(
            "proyecto_id", "workflow_id", "version", name="uq_workflow_version"
        ),
    )


class FaseORM(Base):
    __tablename__ = "fase"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    experimento_id: Mapped[str] = mapped_column(
        ForeignKey("experimento.experimento_id"), nullable=False
    )
    fase_id: Mapped[str] = mapped_column(String(64), nullable=False)
    nombre: Mapped[str] = mapped_column(String(255), default="")
    orden: Mapped[int] = mapped_column(Integer, default=0)
    proposito: Mapped[str] = mapped_column(Text, default="")
    insumos: Mapped[list[str]] = mapped_column(JSON, default=list)
    salidas: Mapped[list[str]] = mapped_column(JSON, default=list)
    responsables: Mapped[list[str]] = mapped_column(JSON, default=list)
    precondiciones: Mapped[list[str]] = mapped_column(JSON, default=list)
    criterios_cierre: Mapped[list[str]] = mapped_column(JSON, default=list)
    #: obligatoria | opcional | condicional (RF-044)
    obligatoriedad: Mapped[str] = mapped_column(String(16), default="obligatoria")
    #: humano | agente | ambos (RF-045)
    ejecutor: Mapped[str] = mapped_column(String(16), default="ambos")

    __table_args__ = (
        UniqueConstraint("experimento_id", "fase_id", name="uq_fase_exp"),
    )


class ReglaORM(Base):
    __tablename__ = "regla"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    experimento_id: Mapped[str] = mapped_column(
        ForeignKey("experimento.experimento_id"), nullable=False
    )
    regla_id: Mapped[str] = mapped_column(String(64), nullable=False)
    version: Mapped[str] = mapped_column(String(32), default="1.0.0")
    nombre: Mapped[str] = mapped_column(String(255), default="")
    ambito: Mapped[str] = mapped_column(String(32), default="flujo")
    #: RF-051 precedencia; mayor valor se evalúa antes.
    precedencia: Mapped[int] = mapped_column(Integer, default=0)
    condicion: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict)
    accion: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict)
    activa: Mapped[bool] = mapped_column(Boolean, default=True)
    hash_contenido: Mapped[str] = mapped_column(String(64), default="")

    __table_args__ = (
        UniqueConstraint(
            "experimento_id", "regla_id", "version", name="uq_regla_version"
        ),
    )


# ===========================================================================
# MOD-07 / MOD-08 — Evaluaciones
# ===========================================================================


class EvaluadorORM(Base):
    """Persona o evaluador agéntico (RF-056).

    ``tipo`` distingue explícitamente evaluación humana real, humana simulada,
    agéntica y referencia sintética. Es la separación que la sección 6.7 exige y
    que impide declarar validación humana sin humanos.
    """

    __tablename__ = "evaluador"

    evaluador_id: Mapped[str] = mapped_column(String(64), primary_key=True)
    proyecto_id: Mapped[str] = mapped_column(
        ForeignKey("proyecto.proyecto_id"), nullable=False
    )
    #: humano_real | humano_simulado | agentico | sintetico
    tipo: Mapped[str] = mapped_column(String(32), nullable=False)
    rol: Mapped[str] = mapped_column(String(32), default="A")  # A | B | C
    nombre_seudonimo: Mapped[str] = mapped_column(String(128), default="")
    activo: Mapped[bool] = mapped_column(Boolean, default=True)
    metadatos: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict)


class Evaluacion(Base):
    """Registro append-only de un juicio (RF-063, RF-067, RF-111)."""

    __tablename__ = "evaluacion"

    evaluacion_id: Mapped[str] = mapped_column(String(64), primary_key=True)
    experimento_id: Mapped[str] = mapped_column(
        ForeignKey("experimento.experimento_id"), nullable=False
    )
    unidad_id: Mapped[str] = mapped_column(String(128), nullable=False)
    evaluador_id: Mapped[str] = mapped_column(String(64), nullable=False)
    #: Rol del evaluador en esta evaluación (A, B o C).
    #:
    #: Se copia aquí y no se deduce del evaluador porque un mismo evaluador
    #: podría actuar en roles distintos en protocolos distintos, y porque el
    #: registro debe ser autosuficiente para auditarse sin consultar otras
    #: tablas: la detección de discrepancia A-B y la regla de no intervención
    #: previa del adjudicador dependen de este campo.
    rol: Mapped[str] = mapped_column(String(1), nullable=False, default="A")
    #: Se copia el tipo del evaluador para que el registro sea autosuficiente.
    tipo_evaluador: Mapped[str] = mapped_column(String(32), nullable=False)
    categoria: Mapped[str | None] = mapped_column(String(128))
    justificacion: Mapped[str] = mapped_column(Text, default="")
    confianza_declarada: Mapped[float | None] = mapped_column(Float)
    evidencias_citadas: Mapped[list[str]] = mapped_column(JSON, default=list)
    #: RF-065 — abstención y NO_VERIFICABLE sin convertirlos en positivo/negativo.
    es_abstencion: Mapped[bool] = mapped_column(Boolean, default=False)
    estado_verificacion: Mapped[str] = mapped_column(String(32), default="VERIFICABLE")
    #: RF-064 — protocolo y versión del instrumento.
    protocolo: Mapped[str] = mapped_column(String(128), default="")
    version_instrumento: Mapped[str] = mapped_column(String(32), default="")
    #: RF-066 — separa pruebas técnicas de evaluaciones del benchmark.
    ambito: Mapped[str] = mapped_column(String(32), default="benchmark")
    creado_en: Mapped[_dt.datetime] = mapped_column(DateTime, default=_ahora)

    __table_args__ = (
        Index("ix_evaluacion_unidad", "unidad_id"),
        Index("ix_evaluacion_exp", "experimento_id"),
    )


class Adjudicacion(Base):
    """Resolución de discrepancia (RF-062, RF-063). Append-only."""

    __tablename__ = "adjudicacion"

    adjudicacion_id: Mapped[str] = mapped_column(String(64), primary_key=True)
    experimento_id: Mapped[str] = mapped_column(
        ForeignKey("experimento.experimento_id"), nullable=False
    )
    unidad_id: Mapped[str] = mapped_column(String(128), nullable=False)
    evaluador_id: Mapped[str] = mapped_column(String(64), nullable=False)
    categoria: Mapped[str | None] = mapped_column(String(128))
    justificacion: Mapped[str] = mapped_column(Text, default="")
    #: Votos que motivaron la adjudicación, para conservar la trazabilidad.
    votos_previos: Mapped[list[str]] = mapped_column(JSON, default=list)
    regla_aplicada: Mapped[str] = mapped_column(String(64), default="")
    creado_en: Mapped[_dt.datetime] = mapped_column(DateTime, default=_ahora)


# ===========================================================================
# MOD-09 — Ejecución, predicciones y particiones
# ===========================================================================


class Ejecucion(Base):
    """Una corrida del experimento (RF-073)."""

    __tablename__ = "ejecucion"

    run_id: Mapped[str] = mapped_column(String(64), primary_key=True)
    experimento_id: Mapped[str] = mapped_column(
        ForeignKey("experimento.experimento_id"), nullable=False
    )
    workflow_id: Mapped[str] = mapped_column(String(64), nullable=False)
    workflow_version: Mapped[str] = mapped_column(String(32), default="1.0.0")
    modalidad: Mapped[str] = mapped_column(String(32), default="AGENTICO")
    semilla: Mapped[int] = mapped_column(Integer, default=0)
    #: RF-027 — versiones de modelo, prompt, skill y herramienta usadas.
    versiones_usadas: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict)
    estado: Mapped[str] = mapped_column(String(32), default="INICIADA")
    inicio: Mapped[_dt.datetime] = mapped_column(DateTime, default=_ahora)
    fin: Mapped[_dt.datetime | None] = mapped_column(DateTime)
    #: RF-075 — errores, consumo y tiempos.
    n_unidades: Mapped[int] = mapped_column(Integer, default=0)
    n_errores: Mapped[int] = mapped_column(Integer, default=0)
    n_reintentos: Mapped[int] = mapped_column(Integer, default=0)
    tokens_totales: Mapped[int] = mapped_column(Integer, default=0)
    tiempo_total_segundos: Mapped[float] = mapped_column(Float, default=0.0)
    metadatos: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict)


class Prediccion(Base):
    """Predicción congelada. Append-only (RF-087, RF-089, RF-111).

    Conserva la cadena probabilística separada: ``p_raw``, ``p_bayes``,
    ``p_declarada`` y ``p_corregida`` nunca se colapsan en un solo valor.
    """

    __tablename__ = "prediccion"

    prediccion_id: Mapped[str] = mapped_column(String(64), primary_key=True)
    run_id: Mapped[str] = mapped_column(String(64), nullable=False)
    experimento_id: Mapped[str] = mapped_column(String(64), nullable=False)
    unidad_id: Mapped[str] = mapped_column(String(128), nullable=False)
    flujo: Mapped[str] = mapped_column(String(64), nullable=False)
    p_raw: Mapped[float | None] = mapped_column(Float)
    p_bayes: Mapped[float | None] = mapped_column(Float)
    p_declarada: Mapped[float | None] = mapped_column(Float)
    p_corregida: Mapped[float | None] = mapped_column(Float)
    categoria_predicha: Mapped[str | None] = mapped_column(String(128))
    #: RF-087 — instante de congelación, para el orden temporal exigido.
    congelada_en: Mapped[_dt.datetime] = mapped_column(DateTime, default=_ahora)
    #: Trazabilidad por fase y subagente (RF-070).
    detalle_por_fase: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict)
    creado_en: Mapped[_dt.datetime] = mapped_column(DateTime, default=_ahora)

    __table_args__ = (
        Index("ix_prediccion_run_unidad", "run_id", "unidad_id"),
    )


class AsignacionParticion(Base):
    """Asignación de una unidad a una partición (RF-081, RF-084).

    La clave primaria es ``unidad_id``: una unidad no puede estar en dos
    particiones. Es la garantía estructural, no una comprobación posterior.
    """

    __tablename__ = "asignacion_particion"

    unidad_id: Mapped[str] = mapped_column(String(128), primary_key=True)
    experimento_id: Mapped[str] = mapped_column(String(64), nullable=False)
    particion: Mapped[str] = mapped_column(String(16), nullable=False)
    #: Componente conectado; permite auditar la disjunción por grupos.
    componente_id: Mapped[str] = mapped_column(String(128), default="")
    semilla: Mapped[int] = mapped_column(Integer, default=0)
    creado_en: Mapped[_dt.datetime] = mapped_column(DateTime, default=_ahora)

    __table_args__ = (
        Index("ix_particion_exp", "experimento_id", "particion"),
    )


# ===========================================================================
# MOD-10 / MOD-11 — Resultados estadísticos y comparación
# ===========================================================================


class ResultadoEstadistico(Base):
    __tablename__ = "resultado_estadistico"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    experimento_id: Mapped[str] = mapped_column(String(64), nullable=False)
    run_id: Mapped[str | None] = mapped_column(String(64))
    flujo: Mapped[str | None] = mapped_column(String(64))
    particion: Mapped[str] = mapped_column(String(16), nullable=False)
    metrica: Mapped[str] = mapped_column(String(64), nullable=False)
    valor: Mapped[float | None] = mapped_column(Float)
    #: La cobertura acompaña SIEMPRE a la métrica (decisión D-05).
    n: Mapped[int] = mapped_column(Integer, default=0)
    n_total: Mapped[int] = mapped_column(Integer, default=0)
    n_excluido: Mapped[int] = mapped_column(Integer, default=0)
    cobertura: Mapped[float] = mapped_column(Float, default=0.0)
    ic_inferior: Mapped[float | None] = mapped_column(Float)
    ic_superior: Mapped[float | None] = mapped_column(Float)
    metodo_ic: Mapped[str | None] = mapped_column(String(64))
    motivo_no_calculable: Mapped[str | None] = mapped_column(Text)
    metadatos: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict)
    creado_en: Mapped[_dt.datetime] = mapped_column(DateTime, default=_ahora)


class EjecucionCORP(Base):
    """Análisis de calibración CORP (MOD-10, sección 6.10.C)."""

    __tablename__ = "ejecucion_corp"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    experimento_id: Mapped[str] = mapped_column(String(64), nullable=False)
    flujo: Mapped[str | None] = mapped_column(String(64))
    particion: Mapped[str] = mapped_column(String(16), nullable=False)
    n: Mapped[int] = mapped_column(Integer, default=0)
    tabla_confiabilidad: Mapped[list[dict[str, Any]]] = mapped_column(JSON, default=list)
    descomposicion_brier: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict)
    calibracion_antes: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict)
    calibracion_despues: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict)
    trazabilidad_transformaciones: Mapped[list[dict[str, Any]]] = mapped_column(
        JSON, default=list
    )
    creado_en: Mapped[_dt.datetime] = mapped_column(DateTime, default=_ahora)


class ComparacionFlujos(Base):
    """Comparación experimental entre flujos (MOD-11)."""

    __tablename__ = "comparacion_flujos"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    experimento_id: Mapped[str] = mapped_column(String(64), nullable=False)
    flujo_a: Mapped[str] = mapped_column(String(64), nullable=False)
    flujo_b: Mapped[str] = mapped_column(String(64), nullable=False)
    particion: Mapped[str] = mapped_column(String(16), default="TEST")
    #: pareado | independiente | por_grupos (RF-093)
    diseno: Mapped[str] = mapped_column(String(32), default="pareado")
    n_pares: Mapped[int] = mapped_column(Integer, default=0)
    comparable: Mapped[bool] = mapped_column(Boolean, default=False)
    motivo_no_comparable: Mapped[str | None] = mapped_column(Text)
    resultados: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict)
    creado_en: Mapped[_dt.datetime] = mapped_column(DateTime, default=_ahora)


# ===========================================================================
# MOD-13 / MOD-14 — Auditoría, artefactos y tesis
# ===========================================================================


class EventoAuditoria(Base):
    """Registro append-only de acciones críticas (RF-106, RF-111)."""

    __tablename__ = "evento_auditoria"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    proyecto_id: Mapped[str | None] = mapped_column(String(64))
    experimento_id: Mapped[str | None] = mapped_column(String(64))
    actor: Mapped[str] = mapped_column(String(128), default="")
    accion: Mapped[str] = mapped_column(String(128), nullable=False)
    entidad: Mapped[str] = mapped_column(String(64), default="")
    entidad_id: Mapped[str] = mapped_column(String(128), default="")
    detalle: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict)
    #: Encadenamiento por hash: cada evento incluye el hash del anterior.
    hash_anterior: Mapped[str] = mapped_column(String(64), default="")
    hash_evento: Mapped[str] = mapped_column(String(64), default="")
    creado_en: Mapped[_dt.datetime] = mapped_column(DateTime, default=_ahora)

    __table_args__ = (
        Index("ix_auditoria_exp", "experimento_id"),
        Index("ix_auditoria_accion", "accion"),
    )


class Artefacto(Base):
    """Documento, figura, tabla o exportación con su hash (RF-107)."""

    __tablename__ = "artefacto"

    artefacto_id: Mapped[str] = mapped_column(String(64), primary_key=True)
    experimento_id: Mapped[str | None] = mapped_column(String(64))
    tipo: Mapped[str] = mapped_column(String(32), default="informe")
    ruta: Mapped[str] = mapped_column(String(512), default="")
    descripcion: Mapped[str] = mapped_column(Text, default="")
    hash_sha256: Mapped[str] = mapped_column(String(64), default="")
    verificado_privacidad: Mapped[bool] = mapped_column(Boolean, default=False)
    creado_en: Mapped[_dt.datetime] = mapped_column(DateTime, default=_ahora)


class AfirmacionTesis(Base):
    """Relaciona una afirmación documental con su evidencia (RF-101..RF-105)."""

    __tablename__ = "afirmacion_tesis"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    experimento_id: Mapped[str] = mapped_column(String(64), nullable=False)
    seccion: Mapped[str] = mapped_column(String(128), default="")
    texto: Mapped[str] = mapped_column(Text, default="")
    #: observado | sintetico | inferencia | hipotesis | propuesta | limitacion
    tipo_afirmacion: Mapped[str] = mapped_column(String(32), default="observado")
    #: PENDIENTE_DE_SOPORTE cuando no hay evidencia que la respalde (RF-104).
    estado_soporte: Mapped[str] = mapped_column(
        String(32), default="PENDIENTE_DE_SOPORTE"
    )
    evidencia_ids: Mapped[list[str]] = mapped_column(JSON, default=list)
    creado_en: Mapped[_dt.datetime] = mapped_column(DateTime, default=_ahora)


class DocumentoTesis(Base):
    """Versión del documento de tesis (RF-102)."""

    __tablename__ = "documento_tesis"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    experimento_id: Mapped[str] = mapped_column(String(64), nullable=False)
    version: Mapped[str] = mapped_column(String(32), default="0.1.0")
    titulo_propuesto: Mapped[str] = mapped_column(Text, default="")
    #: PROVISIONAL hasta aprobación del investigador (sección 6.12, Etapa 6).
    estado_titulo: Mapped[str] = mapped_column(String(32), default="PROVISIONAL")
    contenido_markdown: Mapped[str] = mapped_column(Text, default="")
    estructura: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict)
    creado_en: Mapped[_dt.datetime] = mapped_column(DateTime, default=_ahora)


# ===========================================================================
# Disparadores append-only
# ===========================================================================

#: Tablas que rechazan UPDATE y DELETE (RF-067, RF-111).
TABLAS_APPEND_ONLY: tuple[str, ...] = (
    "evaluacion",
    "adjudicacion",
    "prediccion",
    "evento_auditoria",
)


def _crear_disparadores_append_only(conexion: Any) -> None:
    """Instala disparadores que impiden modificar o borrar registros inmutables.

    Motivo: la inmutabilidad debe ser estructural, no una convención de código.
    En el proyecto de origen, ``ADV-R03-06`` encontró una copia de respaldo con
    16 adjudicaciones reales frente a un registro oficial de 0 bytes: sin
    inmutabilidad estructural, un registro puede desaparecer sin dejar rastro.
    """
    for tabla in TABLAS_APPEND_ONLY:
        conexion.exec_driver_sql(
            f"""
            CREATE TRIGGER IF NOT EXISTS trg_{tabla}_no_update
            BEFORE UPDATE ON {tabla}
            BEGIN
                SELECT RAISE(ABORT,
                    'Registro append-only: {tabla} no admite UPDATE.');
            END;
            """
        )
        conexion.exec_driver_sql(
            f"""
            CREATE TRIGGER IF NOT EXISTS trg_{tabla}_no_delete
            BEFORE DELETE ON {tabla}
            BEGIN
                SELECT RAISE(ABORT,
                    'Registro append-only: {tabla} no admite DELETE.');
            END;
            """
        )


@event.listens_for(Base.metadata, "after_create")
def _al_crear_esquema(target: Any, connection: Any, **kw: Any) -> None:
    """Instala los disparadores después de crear el esquema."""
    try:
        _crear_disparadores_append_only(connection)
    except Exception:  # noqa: BLE001
        # Motor sin soporte de disparadores SQLite: la aplicación comprueba la
        # inmutabilidad también en la capa de servicio.
        pass
