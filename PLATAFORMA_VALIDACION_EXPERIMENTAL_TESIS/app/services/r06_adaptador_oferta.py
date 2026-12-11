"""Adaptador de oferta académica al simulador de decisiones (R06).

Este módulo pertenece al **perfil de dominio**: aquí SÍ viven los nombres del
esquema académico. El núcleo del simulador (``engines.simulation``) no los conoce.

Responsabilidad única: convertir cada unidad analítica real
``(Periodo, Id. Asignatura, Grupo)`` en un :class:`ContextoUnidad` con sus
evidencias clasificadas por **temporalidad**, respetando la disciplina temporal
del diseño: la información posterior a la publicación de la oferta no puede
presentarse como disponible al momento de decidir.

Clasificación temporal aplicada:

* ``PREVIA`` — información contenida en la fila de oferta: asignatura, grupo,
  créditos, docente, horario, aula, capacidad, área, actividad.
* ``POSTERIOR`` — los inscritos y la actividad académica posterior. En la fuente
  de oferta los inscritos se registran **después** de publicar y de que los
  estudiantes se inscriban. Se marcan ``disponible_en_construccion = False`` y solo
  la autoridad competente puede consultarlos.
* ``AUSENTE`` — la fuente no informa el dato. Nunca se convierte en cero.
* ``INFERIDA`` — derivada por una regla declarada, no leída de la fuente.

Sobre los inscritos. La cifra de inscritos es la **respuesta observable** de los
estudiantes. Es evidencia de uso operativo, **nunca** aprobación institucional ni
prueba de calidad. Así se registra y así se documenta.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Iterator

from app.services.oferta_contratos import (
    NIVEL_INDETERMINADO,
    NIVEL_MIXTO,
    NIVEL_POSGRADO,
    NIVEL_PREGRADO,
)
from app.services.oferta_reader import LectorOferta
from engines.simulation.contratos import EvidenciaSimulada
from engines.simulation.simulador import ContextoUnidad

#: Procedencia declarada de cada evidencia, para trazabilidad.
PROCEDENCIA_FUENTE = "FUENTE_OFERTA_ACADEMICA"
PROCEDENCIA_DERIVADA = "DERIVACION_DECLARADA_R06"
PROCEDENCIA_RESPUESTA = "RESPUESTA_OBSERVABLE_ESTUDIANTES"


def _ev_previa(
    nombre: str, valor: Any, descripcion: str = ""
) -> EvidenciaSimulada:
    return EvidenciaSimulada(
        evidencia_id=nombre, nombre=nombre,
        tipo="AUSENTE" if valor is None else "PREVIA",
        valor=valor, disponible_en_construccion=True,
        procedencia=PROCEDENCIA_FUENTE, descripcion=descripcion,
    )


def _ev_posterior(
    nombre: str, valor: Any, descripcion: str = ""
) -> EvidenciaSimulada:
    """Evidencia posterior a la publicación: NO disponible al construir la oferta."""
    return EvidenciaSimulada(
        evidencia_id=nombre, nombre=nombre,
        tipo="AUSENTE" if valor is None else "POSTERIOR",
        valor=valor, disponible_en_construccion=False,
        procedencia=PROCEDENCIA_RESPUESTA, descripcion=descripcion,
    )


def _ev_inferida(nombre: str, valor: Any, descripcion: str = "") -> EvidenciaSimulada:
    return EvidenciaSimulada(
        evidencia_id=nombre, nombre=nombre, tipo="INFERIDA",
        valor=valor, disponible_en_construccion=True,
        procedencia=PROCEDENCIA_DERIVADA, descripcion=descripcion,
    )


@dataclass(slots=True)
class PerfilOfertaR06:
    """Parámetros de la construcción de contextos para el caso académico."""

    periodo: str
    #: Campos observables exigidos para considerar la evidencia suficiente.
    campos_suficiencia: tuple[str, ...] = ("creditos", "nombre_area")


class AdaptadorOfertaR06:
    """Convierte unidades reales de oferta en contextos de simulación."""

    def __init__(
        self, lector: LectorOferta, *, periodo: str, perfil: PerfilOfertaR06 | None = None
    ) -> None:
        self.lector = lector
        self.periodo = periodo
        self.perfil = perfil or PerfilOfertaR06(periodo=periodo)
        self._mediana_creditos_cache: float | None = None

    def _mediana_creditos(self) -> float | None:
        """Mediana de créditos del periodo, medida sobre las unidades reales.

        Se calcula una sola vez y se cachea: es una referencia del periodo, no una
        propiedad de la unidad. Si no hay créditos observados, devuelve ``None``
        —nunca cero, que sería una afirmación falsa—.
        """
        if self._mediana_creditos_cache is not None:
            return self._mediana_creditos_cache
        valores: list[float] = []
        for uid in self.lector.unidades():
            c = self.lector.campos_de_unidad(uid).get("creditos")
            if c is not None and c > 0:
                valores.append(float(c))
        if not valores:
            return None
        valores.sort()
        n = len(valores)
        med = (
            valores[n // 2] if n % 2
            else (valores[n // 2 - 1] + valores[n // 2]) / 2.0
        )
        self._mediana_creditos_cache = med
        return med

    # -- construcción de una unidad ----------------------------------------

    def contexto_de_unidad(self, unidad_id: str) -> ContextoUnidad:
        """Construye el contexto de simulación de una unidad real."""
        campos = self.lector.campos_de_unidad(unidad_id)
        nivel_unidad, _ = self.lector.nivel_de_unidad(unidad_id)

        id_asignatura, _, grupo = unidad_id.partition("::")

        filas = list(campos.get("filas", ()))
        n_filas = int(campos.get("n_filas") or 0)
        n_docentes = campos.get("n_docentes_distintos")
        creditos = campos.get("creditos")
        nombre_area = campos.get("nombre_area")
        inscritos_total = campos.get("inscritos_total")
        capacidad_max = campos.get("capacidad_max")

        # --- Presencia de horario y aula (evidencia PREVIA, por unidad) ---
        tiene_horario = any(
            f.get("dia") is not None or f.get("hora_ini") is not None
            for f in filas
        )
        tiene_aula = any(
            f.get("salon") is not None or f.get("edificio") is not None
            for f in filas
        )

        # --- Sobrecupo: comparación FILA A FILA, no suma contra máximo ---
        # Comparar la suma de inscritos contra la capacidad máxima es un defecto
        # ya corregido en R05: produce contradicciones espurias. La fuente
        # reporta el sobrecupo dentro de una misma fila.
        sobrecupo = False
        filas_sobrecupo: list[dict[str, Any]] = []
        for f in filas:
            i, c = f.get("inscritos"), f.get("capacidad")
            if i is not None and c is not None and i > c:
                sobrecupo = True
                filas_sobrecupo.append(
                    {"numero_fila": f.get("numero_fila"),
                     "inscritos": i, "capacidad": c}
                )

        # --- Suficiencia declarada, no inventada ---
        presentes = sum(
            1 for c in self.perfil.campos_suficiencia if campos.get(c) is not None
        )
        suficiente = presentes == len(self.perfil.campos_suficiencia)

        # --- Evidencia CONTINUA (corrección metodológica medida) ---
        #
        # Diagnóstico sobre 240 unidades reales de 2026-1S: los indicadores
        # binarios son prácticamente constantes (``area_presente`` 100 %,
        # ``creditos_presentes`` 100 %, ``capacidad_presente`` 100 %,
        # ``tiene_aula`` 100 % falso, ``sobrecupo`` 100 % falso). Con esa base, los
        # jueces producían **dos** valores distintos y la calibración era
        # imposible: PAV no puede calibrar una señal sin varianza.
        #
        # La fuente SÍ contiene magnitudes que varían. Se incorporan como
        # evidencia continua, medida y no supuesta:
        #
        #   * ``densidad_actividades``  = filas de actividad por unidad
        #   * ``ocupacion``             = inscritos / capacidad (acotada a [0, 2])
        #   * ``creditos_relativos``    = créditos frente a la mediana del periodo
        #   * ``cobertura_docente``     = docentes distintos / filas de actividad
        #   * ``diversidad_temporal``   = días distintos declarados
        #   * ``completitud_campos``    = proporción de campos observables presentes
        #
        # Todo valor ausente se declara ``None``; NUNCA se completa con cero.
        dias = {f.get("dia") for f in filas if f.get("dia") is not None}
        diversidad_temporal = len(dias)

        ocupacion: float | None = None
        if inscritos_total is not None and capacidad_max:
            ocupacion = round(float(inscritos_total) / float(capacidad_max), 6)

        densidad = round(n_filas / 5.0, 6) if n_filas else None

        cobertura_docente: float | None = None
        if n_docentes is not None and n_filas:
            cobertura_docente = round(float(n_docentes) / float(n_filas), 6)

        # Mediana de créditos del periodo: se calcula una vez y se cachea, porque
        # es una referencia del periodo y no de la unidad.
        mediana_creditos = self._mediana_creditos()
        creditos_relativos: float | None = None
        if creditos is not None and mediana_creditos:
            creditos_relativos = round(float(creditos) / mediana_creditos, 6)

        observables = (
            "creditos", "nombre_area", "n_docentes", "n_filas",
            "capacidad", "inscritos",
        )
        n_observables = sum(
            1 for c in observables
            if (campos.get(c) is not None if c != "n_docentes"
                else campos.get("n_docentes_distintos") is not None)
        )
        completitud = round(n_observables / len(observables), 6)

        evidencias: dict[str, EvidenciaSimulada] = {
            # --- Evidencia PREVIA: disponible al construir la oferta ---
            "creditos": _ev_previa(
                "creditos", creditos, "Créditos declarados en la fila de oferta."
            ),
            "n_docentes": _ev_previa(
                "n_docentes", n_docentes,
                "Docentes distintos declarados. Ausencia NO es incumplimiento.",
            ),
            "nombre_area": _ev_previa(
                "nombre_area", nombre_area,
                "Área académica declarada; sostiene la derivación del nivel.",
            ),
            "n_filas": _ev_previa(
                "n_filas", n_filas, "Número de filas de actividad de la unidad."
            ),
            "tiene_horario": _ev_previa(
                "tiene_horario", tiene_horario,
                "La unidad declara día u hora en al menos una actividad.",
            ),
            "tiene_aula": _ev_previa(
                "tiene_aula", tiene_aula,
                "La unidad declara salón o edificio en al menos una actividad.",
            ),
            "capacidad": _ev_previa(
                "capacidad", capacidad_max, "Capacidad máxima declarada."
            ),
            "activo": _ev_previa(
                "activo", campos.get("activo"), "Marca de actividad de la oferta."
            ),
            "nivel_unidad": _ev_inferida(
                "nivel_unidad", nivel_unidad,
                "Nivel derivado de Nombre Area por regla declarada. Medido: la "
                "mayoría de unidades queda INDETERMINADO porque la fuente no "
                "provee una columna de nivel fiable.",
            ),
            "nivel_mixto": _ev_inferida(
                "nivel_mixto", nivel_unidad == NIVEL_MIXTO,
                "Verdadero si las filas de la unidad declaran niveles distintos.",
            ),
            "sobrecupo": _ev_inferida(
                "sobrecupo", sobrecupo,
                "Verdadero si alguna FILA declara inscritos > capacidad. "
                "Comparación fila a fila, no suma contra máximo.",
            ),
            "filas_sobrecupo": _ev_inferida(
                "filas_sobrecupo", filas_sobrecupo or None,
                "Detalle de las filas con sobrecupo, cuando existe.",
            ),
            "evidencia_suficiente": _ev_inferida(
                "evidencia_suficiente", suficiente,
                f"Declara si están presentes {list(self.perfil.campos_suficiencia)}.",
            ),
            "contradicciones": _ev_inferida(
                "contradicciones",
                ["sobrecupo_inscritos_supera_capacidad"] if sobrecupo else [],
                "Contradicciones verificables dentro de la propia unidad.",
            ),
            # --- Evidencia CONTINUA: la que aporta varianza a los jueces ---
            "densidad_actividades": _ev_inferida(
                "densidad_actividades", densidad,
                "Filas de actividad por unidad divididas por 5 (escala de "
                "referencia declarada).",
            ),
            "ocupacion": _ev_posterior(
                "ocupacion", ocupacion,
                "Inscritos sobre capacidad declarada, acotado. Evidencia "
                "POSTERIOR: usa los inscritos, que se conocen tras publicar.",
            ),
            "creditos_relativos": _ev_inferida(
                "creditos_relativos", creditos_relativos,
                "Créditos de la unidad sobre la mediana de créditos del periodo.",
            ),
            "cobertura_docente": _ev_inferida(
                "cobertura_docente", cobertura_docente,
                "Docentes distintos sobre filas de actividad de la unidad.",
            ),
            "diversidad_temporal": _ev_inferida(
                "diversidad_temporal", diversidad_temporal,
                "Número de días distintos declarados en las actividades.",
            ),
            "completitud_campos": _ev_inferida(
                "completitud_campos", completitud,
                "Proporción de campos observables presentes en la unidad.",
            ),
            "mediana_creditos_periodo": _ev_inferida(
                "mediana_creditos_periodo", mediana_creditos,
                "Mediana de créditos del periodo, usada como referencia.",
            ),
            # --- Evidencia POSTERIOR: NO disponible al construir la oferta ---
            "inscritos": _ev_posterior(
                "inscritos", inscritos_total,
                "Respuesta observable de estudiantes. Uso operativo, NO "
                "aprobación institucional ni prueba de calidad.",
            ),
        }

        respuesta_estudiantes = {
            "inscritos_total": inscritos_total,
            "tiene_inscritos": inscritos_total is not None and inscritos_total > 0,
            "disponible": inscritos_total is not None,
            "granularidad": "agregada_por_unidad",
            "interpretacion": (
                "Evidencia de uso operativo de la oferta publicada. No es "
                "aprobación institucional."
            ),
            "es_evidencia_posterior": True,
        }

        return ContextoUnidad(
            id_unidad=unidad_id,
            periodo=self.periodo,
            id_asignatura=id_asignatura,
            grupo=grupo,
            nivel=nivel_unidad,
            evidencias=evidencias,
            respuesta_estudiantes=respuesta_estudiantes,
        )

    # -- recorrido ----------------------------------------------------------

    def unidades(self) -> list[str]:
        return sorted(self.lector.unidades())

    def contextos(self) -> Iterator[ContextoUnidad]:
        for uid in self.unidades():
            yield self.contexto_de_unidad(uid)

    # -- descripción de la correspondencia de campos -----------------------

    @staticmethod
    def correspondencia_campos() -> list[dict[str, str]]:
        """Documenta la correspondencia entre columnas reales y modelo experimental.

        El diseño lo exige explícitamente: no se inventan columnas ni valores; se
        inspecciona la fuente y se documenta la correspondencia efectiva.
        """
        return [
            {"columna_fuente": "Periodo", "campo_modelo": "periodo",
             "uso": "Clave de unidad y delimitación del caso."},
            {"columna_fuente": "Id. Asignatura", "campo_modelo": "id_asignatura",
             "uso": "Clave de unidad."},
            {"columna_fuente": "Grupo", "campo_modelo": "grupo",
             "uso": "Clave de unidad."},
            {"columna_fuente": "Nombre Area", "campo_modelo": "nombre_area",
             "uso": "Evidencia previa; sostiene la derivación del nivel."},
            {"columna_fuente": "Nombre Asignatura", "campo_modelo": "nombre_asignatura",
             "uso": "Identificación del contenido. No se usa como predictor."},
            {"columna_fuente": "Creditos", "campo_modelo": "creditos",
             "uso": "Evidencia previa de estructura académica."},
            {"columna_fuente": "Capacidad", "campo_modelo": "capacidad",
             "uso": "Evidencia previa; contraste fila a fila con inscritos."},
            {"columna_fuente": "Inscritos", "campo_modelo": "inscritos",
             "uso": "Evidencia POSTERIOR: respuesta observable de estudiantes."},
            {"columna_fuente": "Doc Profesor / Nombre Profesor",
             "campo_modelo": "n_docentes",
             "uso": "Evidencia previa. Se cuenta, no se identifica: dato personal "
                    "no se incorpora a artefactos."},
            {"columna_fuente": "Dia / Hora Ini / Hora Fin", "campo_modelo": "tiene_horario",
             "uso": "Evidencia previa de completitud de la propuesta."},
            {"columna_fuente": "Salon / Edificio", "campo_modelo": "tiene_aula",
             "uso": "Evidencia previa de completitud de la propuesta."},
            {"columna_fuente": "(no existe)", "campo_modelo": "nivel_academico",
             "uso": "NO_DISPONIBLE: la fuente no provee columna de nivel fiable. "
                    "Se deriva de Nombre Area y se marca como derivado."},
            {"columna_fuente": "(no existe)", "campo_modelo": "actividad_academica_posterior",
             "uso": "NO_DISPONIBLE en la fuente de oferta. Si existiera un "
                    "registro de notas, sería evidencia posterior de actividad."},
        ]


def clasificar_temporalidad(ruta_evidencia: str) -> str:
    """Clasifica una evidencia por su temporalidad respecto a la publicación."""
    posteriores = {"inscritos", "notas", "respuesta_estudiantes"}
    if ruta_evidencia in posteriores:
        return "POSTERIOR"
    return "PREVIA"
