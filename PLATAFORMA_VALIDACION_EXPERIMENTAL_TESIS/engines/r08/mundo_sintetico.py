"""Mundo experimental sintetico R08_SYNTHETIC_OFFERING_WORLD.

Genera un proceso artificial de oferta academica con estructura conocida. El diseno
clave para romper la circularidad de R07:

    1. Primero se generan ESTADOS LATENTES no observables por unidad.
    2. Luego se derivan los REGISTROS DE ORIGEN desde esos estados, con ruido.
    3. El oraculo calcula la etiqueta desde los ESTADOS LATENTES, nunca desde los
       registros ni desde las salidas de los jueces.

Los jueces ven registros ruidosos; la referencia ve el estado verdadero. La diferencia
entre ambos ES el error que el experimento mide.

Advertencia: este mundo NO reproduce la operacion institucional. Es un escenario
sintetico con supuestos declarados.
"""

from __future__ import annotations

import random
from dataclasses import dataclass
from typing import Any

from .contratos import (
    DATASET_KIND,
    EXPERIMENT_ID,
    PERIODOS_R08,
    TIPOS_FUENTE_R08,
    RegistroOrigenR08,
    hash_estable,
)

# ---------------------------------------------------------------------------
# Configuracion de los tres escenarios de dificultad
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class ConfiguracionEscenario:
    """Parametros del generador. Un solo generador, tres intensidades."""

    escenario: str
    descripcion: str
    # Probabilidad de que una evidencia requerida NO se registre (ausencia).
    prob_evidencia_ausente: float
    # Probabilidad de que un valor registrado contradiga al estado latente.
    prob_contradiccion: float
    # Desviacion del ruido aplicado a las senales continuas.
    ruido_senal: float
    # Probabilidad de que un juez emita una senal equivocada respecto de su ambito.
    prob_error_juez: float
    # Fraccion de unidades que caen en zona ambigua -> INDETERMINADO.
    frac_indeterminado: float
    # Fraccion de unidades con reglas incompatibles -> CONTRADICTORIO.
    frac_contradictorio: float
    # Fraccion de unidades fuera del alcance de los roles -> FUERA_DE_COMPETENCIA.
    frac_fuera_competencia: float
    # Probabilidad de duplicar un registro de origen (duplicado exacto/semantico).
    prob_duplicado: float


CONFIGURACIONES_R08: dict[str, ConfiguracionEscenario] = {
    "A_IDEAL_CONTROLADO": ConfiguracionEscenario(
        escenario="A_IDEAL_CONTROLADO",
        descripcion=(
            "Evidencias claras, reglas consistentes, pocas contradicciones y ruido "
            "reducido. Es el escenario donde se evalua el objetivo del 75 por ciento."
        ),
        prob_evidencia_ausente=0.05,
        prob_contradiccion=0.015,
        ruido_senal=0.04,
        prob_error_juez=0.05,
        frac_indeterminado=0.02,
        frac_contradictorio=0.01,
        frac_fuera_competencia=0.01,
        prob_duplicado=0.03,
    ),
    "B_REALISTA_SINTETICO": ConfiguracionEscenario(
        escenario="B_REALISTA_SINTETICO",
        descripcion=(
            "Evidencias incompletas, duplicados, contradicciones, relaciones "
            "compartidas y errores de los jueces. Mide robustez."
        ),
        prob_evidencia_ausente=0.20,
        prob_contradiccion=0.12,
        ruido_senal=0.14,
        prob_error_juez=0.18,
        frac_indeterminado=0.08,
        frac_contradictorio=0.06,
        frac_fuera_competencia=0.04,
        prob_duplicado=0.12,
    ),
    "C_ADVERSARIAL": ConfiguracionEscenario(
        escenario="C_ADVERSARIAL",
        descripcion=(
            "Evidencia temporalmente incorrecta, reglas incompatibles, asignaciones "
            "ambiguas, ausencia de documentacion y senales enganosas. Mide "
            "abstencion e incertidumbre."
        ),
        prob_evidencia_ausente=0.35,
        prob_contradiccion=0.28,
        ruido_senal=0.26,
        prob_error_juez=0.32,
        frac_indeterminado=0.16,
        frac_contradictorio=0.14,
        frac_fuera_competencia=0.08,
        prob_duplicado=0.22,
    ),
}

# Reglas diferenciadas por nivel de formacion. Pregrado y posgrado NO comparten
# proceso: se declaran reglas distintas.
REGLAS_NIVEL_R08: dict[str, dict[str, Any]] = {
    "PREGRADO": {
        "n_asignaturas_por_programa": 24,
        "creditos_rango": (2, 5),
        "capacidad_rango": (15, 45),
        "grupos_por_asignatura_rango": (1, 4),
        "franjas": ("MANANA", "TARDE", "NOCHE"),
        "requiere_espacio_tipo": ("AULA", "LABORATORIO"),
        "dependencias_curriculares": True,
        "actividades": ("TEORICA", "PRACTICA", "TEORICO_PRACTICA"),
        "excepcion_habitual": "GRUPO_COMPARTIDO_ENTRE_PROGRAMAS",
    },
    "POSGRADO": {
        "n_asignaturas_por_programa": 12,
        "creditos_rango": (3, 6),
        "capacidad_rango": (8, 25),
        "grupos_por_asignatura_rango": (1, 2),
        "franjas": ("NOCHE", "SABATINA"),
        "requiere_espacio_tipo": ("AULA", "SEMINARIO"),
        "dependencias_curriculares": False,
        "actividades": ("SEMINARIO", "INVESTIGACION", "TESIS"),
        "excepcion_habitual": "ASIGNATURA_CON_DOCENTE_EXTERNO",
    },
}


@dataclass
class MundoSinteticoR08:
    """Resultado de generar el mundo: registros de origen y estados latentes."""

    registros: list[RegistroOrigenR08]
    estados_latentes: dict[str, dict[str, Any]]
    unidades_esperadas: list[dict[str, Any]]
    docentes: list[dict[str, Any]]
    relaciones_unidad_docente: list[dict[str, Any]]
    parametros: dict[str, Any]
    semilla: int
    escenario: str

    @property
    def hash_mundo(self) -> str:
        return hash_estable(
            {
                "experiment_id": EXPERIMENT_ID,
                "escenario": self.escenario,
                "semilla": self.semilla,
                "n_registros": len(self.registros),
                "n_unidades": len(self.unidades_esperadas),
                "parametros": self.parametros,
            }
        )


def _sigmoide(x: float) -> float:
    if x >= 0:
        z = pow(2.718281828459045, -x)
        return 1.0 / (1.0 + z)
    z = pow(2.718281828459045, x)
    return z / (1.0 + z)


def _acotar(valor: float, minimo: float = 0.0, maximo: float = 1.0) -> float:
    return max(minimo, min(maximo, valor))


class GeneradorMundoR08:
    """Genera el mundo sintetico completo para un escenario."""

    def __init__(
        self,
        escenario: str = "A_IDEAL_CONTROLADO",
        semilla: int = 20261208,
        n_unidades_por_periodo: int = 2000,
        n_docentes: int = 450,
    ) -> None:
        if escenario not in CONFIGURACIONES_R08:
            raise ValueError(f"escenario no permitido: {escenario}")
        self.config = CONFIGURACIONES_R08[escenario]
        self.escenario = escenario
        self.semilla = semilla
        self.n_unidades_por_periodo = n_unidades_por_periodo
        self.n_docentes = n_docentes
        self._rng = random.Random(semilla)

    # -- Paso 1: perfiles docentes sinteticos --------------------------------

    def _generar_docentes(self) -> list[dict[str, Any]]:
        """Perfiles DOC_SIM_* estables y distintos.

        NO contienen nombres, correos, documentos ni dato personal alguno. El
        identificador existe exclusivamente porque fue generado.
        """
        areas = (
            "CIENCIAS_BASICAS",
            "INGENIERIA_APLICADA",
            "CIENCIAS_SOCIALES",
            "HUMANIDADES",
            "SALUD",
            "ECONOMIA_ADMINISTRACION",
        )
        docentes: list[dict[str, Any]] = []
        for i in range(1, self.n_docentes + 1):
            docentes.append(
                {
                    "docente_sintetico_id": f"DOC_SIM_{i:04d}",
                    "area_sintetica": areas[i % len(areas)],
                    "perfil_elegibilidad": self._rng.choice(
                        ("ELEGIBLE", "ELEGIBLE", "ELEGIBLE_CON_RESTRICCION", "NO_ELEGIBLE")
                    ),
                    "experiencia_simulada": round(self._rng.uniform(0.1, 1.0), 4),
                    "disponibilidad_simulada": round(self._rng.uniform(0.2, 1.0), 4),
                    "carga_simulada": round(self._rng.uniform(0.0, 1.0), 4),
                    "n_asignaturas_asignadas": 0,
                    "n_grupos_asignados": 0,
                    "confianza_evidencia": round(self._rng.uniform(0.5, 1.0), 4),
                    "estado_elegibilidad": "SIMULADO",
                    "es_identidad_real": False,
                    "naturaleza": "PERFIL_DOCENTE_SINTETICO",
                }
            )
        return docentes

    # -- Paso 2: unidades esperadas y estados latentes -----------------------

    def _generar_unidades(self, docentes: list[dict[str, Any]]) -> list[dict[str, Any]]:
        """Genera la identidad de cada unidad y sus estados latentes.

        Los estados latentes son la unica fuente de verdad. Se generan ANTES que
        cualquier registro observable.

        La identidad se asigna por DESCOMPOSICION EXACTA en bloques para
        garantizar simultaneamente dos propiedades que el experimento necesita:

        1. **Clave unica:** ninguna combinacion (periodo, asignatura, grupo) se
           repite. La clave compuesta es inequivoca por contrato.
        2. **Agrupamiento poblado:** muchas asignaturas reunen varios grupos y
           muchos docentes reunen varias unidades. Sin esto, el bootstrap
           agrupado seria nominal, que es exactamente el defecto de R07 (73
           grupos para 80 unidades, 6 con mas de una unidad).

        La misma asignatura aparece en ambos periodos: eso crea la dependencia
        entre periodos que el experimento debe declarar y controlar.
        """
        n_bloques = max(1, self.n_unidades_por_periodo // 4)
        if n_bloques == 0:
            n_bloques = 1

        # Asignaturas por nivel, calculadas para que los bloques encajen exactos.
        n_asig_pregrado = 4 * n_bloques
        n_asig_posgrado = 4 * n_bloques

        unidades: list[dict[str, Any]] = []
        contador_global = 0

        for periodo in PERIODOS_R08:
            for indice in range(self.n_unidades_por_periodo):
                contador_global += 1
                nivel = "PREGRADO" if indice % 2 == 0 else "POSGRADO"
                reglas = REGLAS_NIVEL_R08[nivel]
                rango_grupos = reglas["grupos_por_asignatura_rango"]
                n_grupos = rango_grupos[1]

                indice_nivel = indice // 2
                if nivel == "PREGRADO":
                    # 2 grupos distintos por asignatura.
                    idx_asig = 2 * (indice_nivel // n_grupos) + (indice_nivel % n_grupos)
                else:
                    # 1 grupo por asignatura: el posgrado abre menos grupos.
                    idx_asig = indice_nivel

                id_asignatura = f"ASIG_{nivel[:3]}_{idx_asig:04d}"
                grupo = f"G{(indice_nivel % n_grupos) + 1:02d}"

                programa = f"PROG_{nivel[:3]}_{idx_asig % 12:02d}"
                plan = f"PLAN_{nivel[:3]}_{2020 + (idx_asig % 6)}"
                # --- Estados latentes (no observables) ---
                # Tres dimensiones continuas en [0,1].
                calidad = _acotar(self._rng.gauss(0.62, 0.19))
                coherencia = _acotar(self._rng.gauss(0.60, 0.20))
                viabilidad = _acotar(self._rng.gauss(0.65, 0.18))

                # Asignacion de casos especiales.
                u = self._rng.random()
                if u < self.config.frac_indeterminado:
                    especial = "INDETERMINADO"
                elif u < self.config.frac_indeterminado + self.config.frac_contradictorio:
                    especial = "CONTRADICTORIO"
                elif (
                    u
                    < self.config.frac_indeterminado
                    + self.config.frac_contradictorio
                    + self.config.frac_fuera_competencia
                ):
                    especial = "FUERA_DE_COMPETENCIA"
                else:
                    especial = "ORDINARIO"

                # La zona ambigua hace que el estado latente no determine la
                # categoria: es indeterminacion genuina del mundo, no ruido.
                if especial == "INDETERMINADO":
                    calidad = _acotar(0.5 + self._rng.gauss(0.0, 0.05))
                    coherencia = _acotar(0.5 + self._rng.gauss(0.0, 0.05))

                docente = docentes[self._rng.randrange(len(docentes))]

                unidades.append(
                    {
                        "unidad_analisis_id": (
                            f"{periodo}::{id_asignatura}::{grupo}"
                        ),
                        "periodo": periodo,
                        "id_asignatura_sintetico": id_asignatura,
                        "grupo_sintetico": grupo,
                        "nivel_formacion": nivel,
                        "programa_sintetico_id": programa,
                        "plan_sintetico_id": plan,
                        "tipo_asignatura": self._rng.choice(
                            ("OBLIGATORIA", "ELECTIVA", "BASICA")
                        ),
                        "tipo_grupo": self._rng.choice(("REGULAR", "COMPARTIDO", "ESPECIAL")),
                        "docente_sintetico_id": docente["docente_sintetico_id"],
                        "id_evento_oferta": f"EVT_{contador_global:06d}",
                        "estado_oferta": "EN_CONSTRUCCION",
                        "escenario": self.escenario,
                        # Estados latentes
                        "_lat_calidad": round(calidad, 6),
                        "_lat_coherencia": round(coherencia, 6),
                        "_lat_viabilidad": round(viabilidad, 6),
                        "_lat_especial": especial,
                        "_reglas_nivel": reglas,
                    }
                )

        return unidades

    # -- Paso 3: derivar registros de origen desde los estados latentes ------

    def _derivar_registros(
        self,
        unidades: list[dict[str, Any]],
        docentes: list[dict[str, Any]],
    ) -> tuple[list[RegistroOrigenR08], dict[str, dict[str, Any]]]:
        """Deriva los diez tipos de registro de origen.

        Cada valor observable depende del estado latente MAS ruido declarado. La
        etiqueta NO se calcula aqui: se calcula en el oraculo desde el estado
        latente.
        """
        registros: list[RegistroOrigenR08] = []
        relaciones: list[dict[str, Any]] = []
        contador = [0]

        def _nuevo_id(prefijo: str) -> str:
            contador[0] += 1
            return f"{prefijo}_{contador[0]:07d}"

        # Mapa de docentes para actualizar carga.
        por_id = {d["docente_sintetico_id"]: d for d in docentes}

        for unidad in unidades:
            uid = unidad["unidad_analisis_id"]
            periodo = unidad["periodo"]
            reglas = unidad["_reglas_nivel"]
            calidad = unidad["_lat_calidad"]
            coherencia = unidad["_lat_coherencia"]
            viabilidad = unidad["_lat_viabilidad"]
            cfg = self.config

            def _ausente() -> bool:
                return self._rng.random() < cfg.prob_evidencia_ausente

            def _contradice() -> bool:
                return self._rng.random() < cfg.prob_contradiccion

            def _ruido() -> float:
                return self._rng.gauss(0.0, cfg.ruido_senal)

            def _emitir(
                tipo_fuente: str,
                campo: str,
                valor: Any,
                estado: str = "POSITIVA",
                temporalidad: str = "PREVIA",
                procedencia: str = "",
                fecha: str = "",
            ) -> None:
                registros.append(
                    RegistroOrigenR08(
                        registro_origen_id=_nuevo_id(tipo_fuente[:4]),
                        tipo_fuente=tipo_fuente,
                        unidad_analisis_id=uid,
                        clave_natural_fuente=f"{uid}|{campo}",
                        fecha_disponibilidad=fecha or f"{periodo}-07-15T08:00:00-05:00",
                        fecha_registro=f"{periodo}-07-20T08:00:00-05:00",
                        valor=valor,
                        estado_evidencia=estado,
                        procedencia=procedencia or tipo_fuente,
                        version_fuente="R08-SYNTH-FUENTE-1.0.0",
                        temporalidad=temporalidad,
                        nombre_campo=campo,
                    )
                )

            # 1. CATALOGO_ASIGNATURAS -- creditos y tipo
            creditos_lat = int(
                round(
                    reglas["creditos_rango"][0]
                    + calidad
                    * (reglas["creditos_rango"][1] - reglas["creditos_rango"][0])
                )
            )
            if _ausente():
                _emitir("CATALOGO_ASIGNATURAS", "creditos", None, "AUSENTE")
            else:
                creditos_obs = creditos_lat
                if _contradice():
                    # Contradiccion: el registro contradice el estado latente.
                    creditos_obs = max(0, creditos_lat - 3)
                _emitir("CATALOGO_ASIGNATURAS", "creditos", creditos_obs)
            _emitir("CATALOGO_ASIGNATURAS", "tipo_asignatura", unidad["tipo_asignatura"])

            # 2. GRUPOS -- identificacion del grupo
            _emitir("GRUPOS", "grupo", unidad["grupo_sintetico"])
            _emitir("GRUPOS", "tipo_grupo", unidad["tipo_grupo"])

            # 3. OFERTA -- existencia y plan.
            #
            # La trazabilidad documental depende de la COHERENCIA latente: una
            # unidad incoherente arrastra expediente incompleto. Sin esta
            # dependencia el juez de procedencia quedaria casi constante, que es
            # el defecto de R07 (dos jueces con valores_distintos=1).
            trazable = coherencia >= 0.42 or _contradice() is False and self._rng.random() > 0.25
            if trazable:
                _emitir("OFERTA", "plan", unidad["plan_sintetico_id"])
                _emitir("OFERTA", "programa", unidad["programa_sintetico_id"])
            else:
                _emitir("OFERTA", "plan", None, "AUSENTE", procedencia="EXPEDIENTE_INCOMPLETO")
                _emitir(
                    "OFERTA",
                    "programa",
                    None,
                    "AUSENTE",
                    procedencia="EXPEDIENTE_INCOMPLETO",
                )

            # 4. CAPACIDAD -- cupos. La contradiccion se declara en una SEGUNDA
            # fuente distinta: para que exista contradiccion entre fuentes hacen
            # falta dos fuentes que declaren valores incompatibles. Si solo se
            # alterara el valor de la fuente unica, no habria contradiccion, sino
            # un valor distinto del estado latente (que es otra cosa).
            cap_min, cap_max = reglas["capacidad_rango"]
            capacidad_lat = int(round(cap_min + viabilidad * (cap_max - cap_min)))
            if _ausente():
                _emitir("CAPACIDAD", "capacidad", None, "AUSENTE")
            else:
                _emitir("CAPACIDAD", "capacidad", capacidad_lat)
                if _contradice():
                    # Segunda fuente con un valor incompatible. Se conserva la
                    # contradiccion; no se promedia ni se descarta en silencio.
                    _emitir(
                        "OFERTA",
                        "capacidad",
                        max(1, capacidad_lat - 12),
                        "CONTRADICTORIA",
                        procedencia="OFERTA_VERSION_ANTERIOR",
                        fecha=f"{periodo}-06-01T08:00:00-05:00",
                    )

            # 5. PROGRAMACION -- franja y duracion
            if _ausente():
                _emitir("PROGRAMACION", "franja", None, "AUSENTE")
            else:
                franja = reglas["franjas"][
                    int(abs(_ruido()) * 10) % len(reglas["franjas"])
                ]
                _emitir("PROGRAMACION", "franja", franja)
            if _ausente():
                _emitir("PROGRAMACION", "horas_semana", None, "AUSENTE")
            else:
                horas = 2 + int(round(calidad * 4 + _ruido() * 2))
                _emitir("PROGRAMACION", "horas_semana", max(1, horas))

            # 6. ASIGNACION_DOCENTE -- identidad del docente (relacion)
            if _ausente():
                _emitir("ASIGNACION_DOCENTE", "docente", None, "AUSENTE")
            else:
                docente_id = unidad["docente_sintetico_id"]
                _emitir("ASIGNACION_DOCENTE", "docente", docente_id)
                perfil = por_id.get(docente_id)
                if perfil is not None:
                    perfil["n_grupos_asignados"] += 1
                    relaciones.append(
                        {
                            "unidad_analisis_id": uid,
                            "docente_sintetico_id": docente_id,
                            "rol_docente": "RESPONSABLE",
                            "area_sintetica": perfil["area_sintetica"],
                            "estado_elegibilidad": perfil["estado_elegibilidad"],
                            "es_identidad_real": False,
                        }
                    )

                # Una fraccion de unidades declara un SEGUNDO docente. Esto
                # demuestra que la relacion multiple se conserva como relacion y
                # no se colapsa en un conteo que despues se trate como identidad.
                # Ocurre con mas frecuencia en pregrado (grupo compartido).
                prob_segundo = 0.18 if unidad["nivel_formacion"] == "PREGRADO" else 0.07
                if self._rng.random() < prob_segundo:
                    otro = docentes[self._rng.randrange(len(docentes))]
                    otro_id = otro["docente_sintetico_id"]
                    if otro_id != docente_id:
                        _emitir(
                            "ASIGNACION_DOCENTE",
                            "docente",
                            otro_id,
                            procedencia="ASIGNACION_DOCENTE_SECUNDARIA",
                        )
                        otro["n_grupos_asignados"] += 1
                        relaciones.append(
                            {
                                "unidad_analisis_id": uid,
                                "docente_sintetico_id": otro_id,
                                "rol_docente": "CO_RESPONSABLE",
                                "area_sintetica": otro["area_sintetica"],
                                "estado_elegibilidad": otro["estado_elegibilidad"],
                                "es_identidad_real": False,
                            }
                        )

            # 7. ESPACIOS -- requerimiento de espacio
            if _ausente():
                _emitir("ESPACIOS", "espacio", None, "AUSENTE")
            else:
                espacio = reglas["requiere_espacio_tipo"][
                    int(abs(_ruido()) * 10) % len(reglas["requiere_espacio_tipo"])
                ]
                _emitir("ESPACIOS", "espacio", espacio)

            # 8. REQUISITOS_CURRICULARES -- dependencia previa
            if reglas["dependencias_curriculares"]:
                if _ausente():
                    _emitir("REQUISITOS_CURRICULARES", "prerrequisito", None, "AUSENTE")
                else:
                    _emitir(
                        "REQUISITOS_CURRICULARES",
                        "prerrequisito",
                        f"PRE_{int(coherencia * 10):02d}",
                    )
            else:
                _emitir(
                    "REQUISITOS_CURRICULARES",
                    "prerrequisito",
                    None,
                    "AUSENTE",
                    procedencia="NO_APLICA_NIVEL",
                )

            # 9. REGLAS -- reglas aplicables y su estado.
            #
            # La regla observable depende de la COHERENCIA latente: una unidad
            # coherente tiene su regla vigente; una incoherente tiene una regla
            # incompatible. De este modo la incoherencia del mundo es observable
            # y no un atributo oculto que ningun juez pueda leer.
            if coherencia < 0.5 or _contradice():
                _emitir(
                    "REGLAS",
                    "regla_aplicable",
                    "REGLA_INCOMPATIBLE",
                    "CONTRADICTORIA",
                )
            else:
                _emitir("REGLAS", "regla_aplicable", "REGLA_VIGENTE_ESCENARIO")

            # 10. EVENTOS_DECISIONES -- evento de oferta
            _emitir("EVENTOS_DECISIONES", "evento_oferta", unidad["id_evento_oferta"])

            # --- Evidencia POSTERIOR: uso operativo. Nunca predictora. ---
            # Se genera para demostrar la guarda temporal.
            inscritos_lat = int(round(capacidad_lat * _acotar(0.5 + self._rng.gauss(0.35, 0.3))))
            _emitir(
                "EVENTOS_DECISIONES",
                "inscritos",
                max(0, inscritos_lat),
                "POSTERIOR",
                temporalidad="POSTERIOR",
                procedencia="USO_OPERATIVO_POSTERIOR",
                fecha=f"{periodo}-12-01T08:00:00-05:00",
            )

        # --- Duplicados declarados: exactos y semanticos ---
        # No se eliminan silenciosamente; se marcan y se cuentan.
        nuevos: list[RegistroOrigenR08] = []
        for registro in registros:
            nuevos.append(registro)
            if self._rng.random() < self.config.prob_duplicado:
                es_exacto = self._rng.random() < 0.5
                nuevos.append(
                    RegistroOrigenR08(
                        registro_origen_id=_nuevo_id("DUP"),
                        tipo_fuente=registro.tipo_fuente,
                        unidad_analisis_id=registro.unidad_analisis_id,
                        clave_natural_fuente=(
                            registro.clave_natural_fuente
                            if es_exacto
                            else registro.clave_natural_fuente + "|v2"
                        ),
                        fecha_disponibilidad=registro.fecha_disponibilidad,
                        fecha_registro=registro.fecha_registro,
                        valor=registro.valor,
                        estado_evidencia=registro.estado_evidencia,
                        procedencia=registro.procedencia + ("_DUPLICADO" if es_exacto else "_FUENTE2"),
                        version_fuente=registro.version_fuente,
                        temporalidad=registro.temporalidad,
                        nombre_campo=registro.nombre_campo,
                        es_duplicado_exacto=es_exacto,
                        es_duplicado_semantico=not es_exacto,
                    )
                )
        registros = nuevos

        # Actualiza n_asignaturas_asignadas por docente.
        asignaturas_por_docente: dict[str, set[str]] = {}
        for relacion in relaciones:
            asignaturas_por_docente.setdefault(relacion["docente_sintetico_id"], set()).add(
                relacion["unidad_analisis_id"].split("::")[1]
            )
        for docente_id, asignaturas in asignaturas_por_docente.items():
            por_id[docente_id]["n_asignaturas_asignadas"] = len(asignaturas)

        latentes = {
            u["unidad_analisis_id"]: {
                "calidad_academica_latente": u["_lat_calidad"],
                "coherencia_normativa_latente": u["_lat_coherencia"],
                "viabilidad_operativa_latente": u["_lat_viabilidad"],
                "especial": u["_lat_especial"],
                "nivel_formacion": u["nivel_formacion"],
                "periodo": u["periodo"],
            }
            for u in unidades
        }

        self._relaciones_tmp = relaciones
        return registros, latentes

    # -- API publica ---------------------------------------------------------

    def generar(self) -> MundoSinteticoR08:
        """Genera el mundo completo: docentes, unidades, registros y latentes."""
        docentes = self._generar_docentes()
        unidades = self._generar_unidades(docentes)
        registros, latentes = self._derivar_registros(unidades, docentes)

        # Estado latente asignado por el oraculo; aqui solo se transporta.
        for unidad in unidades:
            unidad["estado_latente"] = unidad["_lat_especial"]

        parametros = {
            "escenario": self.escenario,
            "descripcion": self.config.descripcion,
            "semilla": self.semilla,
            "n_unidades_por_periodo": self.n_unidades_por_periodo,
            "n_unidades_totales": len(unidades),
            "n_registros_origen": len(registros),
            "n_docentes_sinteticos": len(docentes),
            "niveles": list(REGLAS_NIVEL_R08.keys()),
            "reglas_por_nivel": REGLAS_NIVEL_R08,
            "configuracion_dificultad": {
                "prob_evidencia_ausente": self.config.prob_evidencia_ausente,
                "prob_contradiccion": self.config.prob_contradiccion,
                "ruido_senal": self.config.ruido_senal,
                "prob_error_juez": self.config.prob_error_juez,
                "frac_indeterminado": self.config.frac_indeterminado,
                "frac_contradictorio": self.config.frac_contradictorio,
                "frac_fuera_competencia": self.config.frac_fuera_competencia,
                "prob_duplicado": self.config.prob_duplicado,
            },
            "tipos_fuente": list(TIPOS_FUENTE_R08),
            "dataset_kind": DATASET_KIND,
            "experiment_id": EXPERIMENT_ID,
            "is_real_institutional_record": False,
            "advertencia": (
                "Mundo experimental SINTETICO. Los periodos 2026-1S y 2026-1E se usan "
                "como etiquetas de escenario. Ningun registro corresponde a una persona "
                "ni a una operacion institucional real."
            ),
        }

        return MundoSinteticoR08(
            registros=registros,
            estados_latentes=latentes,
            unidades_esperadas=unidades,
            docentes=docentes,
            relaciones_unidad_docente=getattr(self, "_relaciones_tmp", []),
            parametros=parametros,
            semilla=self.semilla,
            escenario=self.escenario,
        )
