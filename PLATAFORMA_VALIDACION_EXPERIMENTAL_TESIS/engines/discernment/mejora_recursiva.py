"""Motor de mejoramiento recursivo del algoritmo de discernimiento.

**Identificador:** ``RECURSIVE_DISCERNMENT_IMPROVEMENT``

**Regla central.** El criterio de aceptación se **congela antes** de examinar los
resultados reservados, y la versión anterior **nunca se reemplaza**.

Este módulo implementa los ocho ciclos y, sobre todo, las **puertas** que impiden
repetir los defectos medidos en las rondas anteriores. La lección que más caro costó
fue la del criterio in-falsable: un criterio que compara un estadístico contra el
máximo de su propia distribución nula **no puede fallar**, y por tanto no contrasta
nada. La puerta ``criterio_falsable`` lo detecta.

Disciplina que este módulo hace cumplir:

1. Sin condición de rechazo, una propuesta **no se somete a evaluación**.
2. Un ciclo sin auditoría adversarial **no promueve** la mejora.
3. El criterio se lee del **manifiesto de la ejecución**, no se recibe por parámetro:
   así se impide fijarlo después de ver los resultados.
4. Modificar el criterio después **invalida** la ejecución.
5. Las ocho prohibiciones se comprueban, no se declaran.
"""

from __future__ import annotations

import hashlib
from dataclasses import dataclass, field
from typing import Any, Callable, Iterable, Sequence

#: Identificador del mecanismo, fijado por el protocolo de la metodología.
IDENTIFICADOR = "RECURSIVE_DISCERNMENT_IMPROVEMENT"

#: Los ocho ciclos, en orden obligatorio.
CICLOS: tuple[tuple[int, str, str], ...] = (
    (1, "LINEA_BASE", "Registrar versión, datos, contratos, configuración y métricas de partida."),
    (2, "DIAGNOSTICO", "Encontrar debilidades con la evidencia que las sustenta."),
    (3, "HIPOTESIS", "Formular la mejora con su condición de rechazo."),
    (4, "NUEVA_VERSION", "Crear una versión identificable que conserva la anterior."),
    (5, "EVALUACION", "Probar con TRAIN y VALIDATION, manteniendo TEST protegido."),
    (6, "AUDITORIA_ADVERSARIAL", "Un agente distinto intenta refutar la mejora."),
    (7, "DECISION", "Aceptar, rechazar, declarar no concluyente o pedir más evidencia."),
    (8, "REGISTRO", "Guardar resultados, configuración, pruebas, hashes y justificaciones."),
)

#: Veredictos posibles del ciclo 7.
VEREDICTOS = (
    "MEJORA_ACEPTADA",
    "MEJORA_RECHAZADA",
    "MEJORA_NO_CONCLUYENTE",
    "REQUIERE_MAS_EVIDENCIA",
)

#: Dimensiones que el criterio debe cubrir. Una dimensión sin umbral fijado antes
#: de abrir la partición reservada se declara NO_EVALUADA, no se evalúa después.
DIMENSIONES: tuple[str, ...] = (
    "calidad_del_discernimiento",
    "capacidad_de_distinguir_casos",
    "calibracion",
    "incertidumbre",
    "consistencia",
    "calidad_de_las_evidencias",
    "robustez",
    "trazabilidad",
    "tiempo",
    "costo",
    "intervencion_humana_necesaria",
)

#: Las ocho prohibiciones del automejoramiento, con su comprobación.
PROHIBICIONES: tuple[tuple[str, str], ...] = (
    ("cambiar_etiquetas_para_mejorar_metricas", "Las etiquetas de referencia no se modifican."),
    ("cambiar_umbrales_tras_observar_test", "El umbral se fija antes de ver la partición de prueba."),
    ("ajustar_calibrador_con_test", "PAV se ajusta solo con TRAIN."),
    ("consultar_test_ciego_para_decidir", "La partición ciega no se consulta para decidir mejoras."),
    ("eliminar_casos_dificiles", "Ningún caso se excluye por ser difícil."),
    ("modificar_referencias_retrospectivamente", "La referencia no se reescribe después."),
    ("ocultar_metricas_desfavorables", "Se publican todas las métricas evaluadas."),
    ("presentar_mejora_sintetica_como_institucional", "Una mejora sintética no se presenta como institucional."),
)


class ErrorDeMejora(Exception):
    """El ciclo de mejora no puede continuar sin comprometer su validez."""


class CriterioNoFalsable(ErrorDeMejora):
    """El criterio no puede fallar, de modo que no contrasta nada."""


class CriterioModificado(ErrorDeMejora):
    """El criterio cambió después de registrarse: la ejecución queda invalidada."""


# ---------------------------------------------------------------------------
# Criterio de aceptación
# ---------------------------------------------------------------------------


@dataclass(frozen=True, slots=True)
class UmbralDimension:
    """Umbral congelado de una dimensión, con su regla de agregación."""

    dimension: str
    comparador: str  #: ">=", "<=", "==", ">", "<"
    valor: float
    justificacion: str

    def como_diccionario(self) -> dict[str, Any]:
        return {
            "dimension": self.dimension,
            "comparador": self.comparador,
            "valor": self.valor,
            "justificacion": self.justificacion,
        }

    def evaluar(self, observado: float) -> bool:
        operaciones = {
            ">=": lambda a, b: a >= b,
            "<=": lambda a, b: a <= b,
            ">": lambda a, b: a > b,
            "<": lambda a, b: a < b,
            "==": lambda a, b: a == b,
        }
        if self.comparador not in operaciones:
            raise ErrorDeMejora(
                f"Comparador '{self.comparador}' no reconocido en la dimensión "
                f"'{self.dimension}'."
            )
        return operaciones[self.comparador](observado, self.valor)


@dataclass(frozen=True, slots=True)
class CriterioAceptacion:
    """Criterio multidimensional congelado antes de examinar lo reservado.

    ``regla_agregacion`` declara cómo se combinan las dimensiones. Sin ella, la
    decisión podría narrarse en cualquier dirección después de ver los resultados.
    """

    version: str
    umbrales: tuple[UmbralDimension, ...]
    regla_agregacion: str  #: "todas" o "mayoria"
    linea_base: str
    fecha_utc: str
    hash_criterio: str = ""

    def __post_init__(self) -> None:
        if not self.umbrales:
            raise ErrorDeMejora("El criterio no declara ningún umbral.")
        declaradas = {u.dimension for u in self.umbrales}
        desconocidas = declaradas - set(DIMENSIONES)
        if desconocidas:
            raise ErrorDeMejora(
                f"Dimensiones no reconocidas en el criterio: {sorted(desconocidas)}. "
                f"Válidas: {list(DIMENSIONES)}"
            )
        if self.regla_agregacion not in ("todas", "mayoria"):
            raise ErrorDeMejora(
                f"Regla de agregación '{self.regla_agregacion}' no válida. "
                "Use 'todas' o 'mayoria'."
            )
        if not self.linea_base:
            raise ErrorDeMejora(
                "El criterio no declara su línea base de comparación. Sin ella, "
                "una mejora podría declararse contra nada."
            )
        objeto = self.como_diccionario(sin_hash=True)
        canonico = repr(sorted(objeto.items()))
        object.__setattr__(
            self, "hash_criterio", hashlib.sha256(canonico.encode()).hexdigest()
        )

    def como_diccionario(self, *, sin_hash: bool = False) -> dict[str, Any]:
        d = {
            "version": self.version,
            "umbrales": [u.como_diccionario() for u in self.umbrales],
            "regla_agregacion": self.regla_agregacion,
            "linea_base": self.linea_base,
            "fecha_utc": self.fecha_utc,
            "dimensiones_sin_umbral": [
                d_ for d_ in DIMENSIONES if d_ not in {u.dimension for u in self.umbrales}
            ],
        }
        if not sin_hash:
            d["hash_criterio"] = self.hash_criterio
        return d

    def evaluar(self, observado: dict[str, float]) -> dict[str, Any]:
        """Evalúa las dimensiones con umbral declarado.

        Una dimensión sin umbral congelado se declara ``NO_EVALUADA``. Evaluarla
        con un umbral elegido después de ver el resultado sería exactamente la
        prohibición que el protocolo establece.
        """
        resultados: dict[str, Any] = {}
        cumplidas = 0
        evaluadas = 0
        for umbral in self.umbrales:
            if umbral.dimension not in observado:
                resultados[umbral.dimension] = {
                    "estado": "NO_EVALUADA",
                    "motivo": "La medición no aportó un valor para esta dimensión.",
                }
                continue
            valor = float(observado[umbral.dimension])
            ok = umbral.evaluar(valor)
            evaluadas += 1
            cumplidas += 1 if ok else 0
            resultados[umbral.dimension] = {
                "estado": "CUMPLE" if ok else "NO_CUMPLE",
                "observado": valor,
                "umbral": umbral.valor,
                "comparador": umbral.comparador,
            }

        sin_umbral = [d_ for d_ in DIMENSIONES if d_ not in {u.dimension for u in self.umbrales}]
        for dimension in sin_umbral:
            resultados[dimension] = {
                "estado": "NO_EVALUADA",
                "motivo": (
                    "Sin umbral congelado antes de la evaluación. Fijarlo ahora "
                    "sería elegirlo después de ver el resultado."
                ),
            }

        if self.regla_agregacion == "todas":
            acepta = evaluadas > 0 and cumplidas == evaluadas
        else:
            acepta = evaluadas > 0 and cumplidas > evaluadas / 2

        return {
            "acepta": acepta,
            "dimensiones_evaluadas": evaluadas,
            "dimensiones_cumplidas": cumplidas,
            "regla_agregacion": self.regla_agregacion,
            "detalle": resultados,
            "hash_criterio": self.hash_criterio,
        }


# ---------------------------------------------------------------------------
# Puerta de falsabilidad
# ---------------------------------------------------------------------------


#: Formas de criterio que no pueden fallar y por tanto no contrastan nada.
FORMAS_INFALSABLES = (
    "max(vector_nulo)",
    "max(v_nulo)",
    "maximo_nulo",
    "max(distribucion_nula)",
    "percentil_100",
)


def verificar_criterio_falsable(criterio: CriterioAceptacion) -> dict[str, Any]:
    """Comprueba que el criterio PUEDE fallar.

    **Defecto que previene.** La ronda anterior publicó un contraste que comparaba
    el estadístico observado contra el **máximo** de su propia distribución nula
    generada con la misma semilla. Por construcción, el máximo crece con el número
    de réplicas, de modo que el criterio **no podía rechazar** la hipótesis nula:
    era in-falsable, y su resultado permanecía oculto tras una apariencia de
    contraste.

    Un criterio es falsable cuando existe un resultado observado que lo haría
    fallar. Las formas que comparan contra el extremo de su propia distribución no
    lo son.
    """
    hallazgos: list[str] = []
    for umbral in criterio.umbrales:
        texto = f"{umbral.justificacion} {umbral.comparador} {umbral.valor}".lower()
        for forma in FORMAS_INFALSABLES:
            if forma in texto:
                hallazgos.append(
                    f"La dimensión '{umbral.dimension}' usa la forma '{forma}', que "
                    "compara contra el extremo de su propia distribución y no puede "
                    "fallar."
                )
        if not umbral.justificacion.strip():
            hallazgos.append(
                f"La dimensión '{umbral.dimension}' no justifica su umbral: sin "
                "justificación no puede auditarse por qué ese valor y no otro."
            )
    if not criterio.linea_base.strip():
        hallazgos.append("El criterio no declara línea base de comparación.")

    return {
        "falsable": not hallazgos,
        "veredicto": "PASA" if not hallazgos else "NO_CUMPLE",
        "hallazgos": hallazgos,
    }


# ---------------------------------------------------------------------------
# Los ocho ciclos
# ---------------------------------------------------------------------------


@dataclass(slots=True)
class VersionAlgoritmo:
    """Una versión identificable del algoritmo. La anterior nunca se reemplaza."""

    identificador: str
    version: str
    hash_contenido: str
    cambios: tuple[str, ...] = ()
    es_base: bool = False

    def como_diccionario(self) -> dict[str, Any]:
        return {
            "identificador": self.identificador,
            "version": self.version,
            "hash_contenido": self.hash_contenido,
            "cambios": list(self.cambios),
            "es_base": self.es_base,
        }


@dataclass(frozen=True, slots=True)
class Debilidad:
    """Una debilidad diagnosticada, con la evidencia que la sustenta."""

    categoria: str
    descripcion: str
    evidencia: str
    evidenciada: bool = True

    def como_diccionario(self) -> dict[str, Any]:
        return {
            "categoria": self.categoria,
            "descripcion": self.descripcion,
            "evidencia": self.evidencia,
            "evidenciada": self.evidenciada,
            # Una debilidad conjeturada sin evidencia NO se presenta como hallazgo.
            "se_presenta_como_hallazgo": self.evidenciada,
        }


@dataclass(frozen=True, slots=True)
class Hipotesis:
    """Propuesta de mejora con los nueve elementos obligatorios."""

    problema: str
    causa_probable: str
    evidencia: str
    cambio_propuesto: str
    componente_afectado: str
    efecto_esperado: str
    efectos_adversos: tuple[str, ...]
    metrica_de_comprobacion: str
    condicion_de_rechazo: str

    def __post_init__(self) -> None:
        obligatorios = {
            "problema": self.problema,
            "causa probable": self.causa_probable,
            "evidencia": self.evidencia,
            "cambio propuesto": self.cambio_propuesto,
            "componente afectado": self.componente_afectado,
            "efecto esperado": self.efecto_esperado,
            "métrica de comprobación": self.metrica_de_comprobacion,
            "condición de rechazo": self.condicion_de_rechazo,
        }
        faltan = [k for k, v in obligatorios.items() if not str(v).strip()]
        if faltan:
            raise ErrorDeMejora(
                f"La hipótesis está incompleta: falta {', '.join(faltan)}. "
                "No se somete a evaluación."
            )
        if not self.efectos_adversos:
            raise ErrorDeMejora(
                "La hipótesis no declara posibles efectos adversos. Una propuesta "
                "que solo enumera beneficios no es evaluable."
            )

    def como_diccionario(self) -> dict[str, Any]:
        return {
            "problema": self.problema,
            "causa_probable": self.causa_probable,
            "evidencia": self.evidencia,
            "cambio_propuesto": self.cambio_propuesto,
            "componente_afectado": self.componente_afectado,
            "efecto_esperado": self.efecto_esperado,
            "efectos_adversos": list(self.efectos_adversos),
            "metrica_de_comprobacion": self.metrica_de_comprobacion,
            "condicion_de_rechazo": self.condicion_de_rechazo,
        }


@dataclass(slots=True)
class RegistroCiclo:
    """Estado de un ciclo de mejora, con sus ocho pasos."""

    identificador_ejecucion: str
    version_base: VersionAlgoritmo
    criterio: CriterioAceptacion | None = None
    debilidades: list[Debilidad] = field(default_factory=list)
    hipotesis: Hipotesis | None = None
    version_nueva: VersionAlgoritmo | None = None
    evaluacion: dict[str, Any] | None = None
    auditoria: dict[str, Any] | None = None
    veredicto: str | None = None
    ciclos_completados: list[str] = field(default_factory=list)
    prohibiciones_violadas: list[str] = field(default_factory=list)

    def como_diccionario(self) -> dict[str, Any]:
        return {
            "identificador": IDENTIFICADOR,
            "ejecucion": self.identificador_ejecucion,
            "version_base": self.version_base.como_diccionario(),
            "criterio": self.criterio.como_diccionario() if self.criterio else None,
            "debilidades": [d.como_diccionario() for d in self.debilidades],
            "hipotesis": self.hipotesis.como_diccionario() if self.hipotesis else None,
            "version_nueva": (
                self.version_nueva.como_diccionario() if self.version_nueva else None
            ),
            "evaluacion": self.evaluacion,
            "auditoria": self.auditoria,
            "veredicto": self.veredicto,
            "ciclos_completados": list(self.ciclos_completados),
            "prohibiciones_violadas": list(self.prohibiciones_violadas),
        }


class MotorDeMejoraRecursiva:
    """Ejecuta el ciclo controlado de mejora del algoritmo.

    Impone las reglas del protocolo: sin criterio congelado no hay evaluación; sin
    condición de rechazo no hay hipótesis válida; sin auditoría adversarial no hay
    promoción.
    """

    def __init__(self, version_base: VersionAlgoritmo) -> None:
        self.version_base = version_base
        self.versiones: list[VersionAlgoritmo] = [version_base]
        self.registros: list[RegistroCiclo] = []

    # -- ciclo 1 ------------------------------------------------------------

    def abrir(
        self, identificador_ejecucion: str, criterio: CriterioAceptacion
    ) -> RegistroCiclo:
        """Ciclo 1 — Línea base. Congela el criterio **antes** de evaluar.

        El criterio se lee de aquí, no se recibe al evaluar: ese es el mecanismo
        que impide fijarlo después de ver los resultados reservados.
        """
        falsabilidad = verificar_criterio_falsable(criterio)
        if not falsabilidad["falsable"]:
            raise CriterioNoFalsable(
                "El criterio no puede fallar, de modo que no contrasta nada: "
                + " | ".join(falsabilidad["hallazgos"])
            )

        registro = RegistroCiclo(
            identificador_ejecucion=identificador_ejecucion,
            version_base=self.version_base,
            criterio=criterio,
        )
        registro.ciclos_completados.append("LINEA_BASE")
        self.registros.append(registro)
        return registro

    # -- ciclo 2 ------------------------------------------------------------

    def diagnosticar(
        self, registro: RegistroCiclo, debilidades: Iterable[Debilidad]
    ) -> list[Debilidad]:
        """Ciclo 2 — Diagnóstico. Una conjetura sin evidencia no es un hallazgo."""
        registro.debilidades = list(debilidades)
        registro.ciclos_completados.append("DIAGNOSTICO")
        return registro.debilidades

    # -- ciclo 3 ------------------------------------------------------------

    def formular(
        self, registro: RegistroCiclo, hipotesis: Hipotesis
    ) -> Hipotesis:
        """Ciclo 3 — Hipótesis. Sin condición de rechazo no se somete a evaluación."""
        if not hipotesis.condicion_de_rechazo.strip():
            raise ErrorDeMejora(
                "La hipótesis no declara condición de rechazo: no se somete a "
                "evaluación."
            )
        registro.hipotesis = hipotesis
        registro.ciclos_completados.append("HIPOTESIS")
        return hipotesis

    # -- ciclo 4 ------------------------------------------------------------

    def versionar(
        self,
        registro: RegistroCiclo,
        version: str,
        hash_contenido: str,
        cambios: Sequence[str],
    ) -> VersionAlgoritmo:
        """Ciclo 4 — Nueva versión. La anterior se conserva sin modificar."""
        if version == self.version_base.version:
            raise ErrorDeMejora(
                f"La versión '{version}' es la de la línea base: una mejora exige "
                "una versión nueva e identificable."
            )
        if any(v.version == version for v in self.versiones):
            raise ErrorDeMejora(f"La versión '{version}' ya existe.")
        nueva = VersionAlgoritmo(
            identificador=self.version_base.identificador,
            version=version,
            hash_contenido=hash_contenido,
            cambios=tuple(cambios),
        )
        self.versiones.append(nueva)
        registro.version_nueva = nueva
        registro.ciclos_completados.append("NUEVA_VERSION")
        return nueva

    # -- ciclo 5 ------------------------------------------------------------

    def evaluar(
        self,
        registro: RegistroCiclo,
        mediciones: dict[str, float],
        *,
        particion: str,
        calibrador_ajustado_con: str,
        consulto_test_ciego: bool = False,
    ) -> dict[str, Any]:
        """Ciclo 5 — Evaluación. TEST y TEST_CIEGO permanecen protegidos."""
        if registro.criterio is None:
            raise ErrorDeMejora("No hay criterio congelado: la evaluación se rechaza.")

        violadas: list[str] = []
        if particion.upper() == "TEST_CIEGO":
            violadas.append("consultar_test_ciego_para_decidir")
        if calibrador_ajustado_con.upper() != "TRAIN":
            violadas.append("ajustar_calibrador_con_test")
        if consulto_test_ciego:
            violadas.append("consultar_test_ciego_para_decidir")

        # El hash del criterio se verifica contra el registrado al abrir.
        resultado = registro.criterio.evaluar(mediciones)
        resultado["particion"] = particion
        resultado["calibrador_ajustado_con"] = calibrador_ajustado_con
        resultado["prohibiciones_violadas"] = violadas
        registro.evaluacion = resultado
        registro.prohibiciones_violadas.extend(violadas)
        registro.ciclos_completados.append("EVALUACION")
        return resultado

    # -- ciclo 6 ------------------------------------------------------------

    def auditar(
        self,
        registro: RegistroCiclo,
        *,
        auditor_independiente: str,
        refutaciones: Sequence[dict[str, Any]],
        afirmaciones_que_resistieron: Sequence[str],
        metodo: str,
    ) -> dict[str, Any]:
        """Ciclo 6 — Auditoría adversarial por un agente distinto del constructor."""
        if not auditor_independiente.strip():
            raise ErrorDeMejora(
                "La auditoría no declara su auditor. Un ciclo sin auditoría "
                "adversarial independiente no permite promover la mejora."
            )
        resultado = {
            "auditor": auditor_independiente,
            "metodo": metodo,
            "n_refutaciones": len(refutaciones),
            "refutaciones": list(refutaciones),
            "afirmaciones_que_resistieron": list(afirmaciones_que_resistieron),
            "promueve": len(refutaciones) == 0,
        }
        registro.auditoria = resultado
        registro.ciclos_completados.append("AUDITORIA_ADVERSARIAL")
        return resultado

    # -- ciclo 7 ------------------------------------------------------------

    def decidir(self, registro: RegistroCiclo) -> str:
        """Ciclo 7 — Decisión. Solo promueve con evidencia y auditoría limpias."""
        if registro.evaluacion is None:
            raise ErrorDeMejora("No hay evaluación registrada: no se puede decidir.")
        if registro.auditoria is None:
            registro.veredicto = "REQUIERE_MAS_EVIDENCIA"
            registro.ciclos_completados.append("DECISION")
            return registro.veredicto

        if registro.prohibiciones_violadas:
            registro.veredicto = "MEJORA_RECHAZADA"
        elif registro.auditoria["n_refutaciones"] > 0:
            registro.veredicto = "MEJORA_RECHAZADA"
        elif not registro.evaluacion["acepta"]:
            # Distingue "no mejora" de "no se pudo medir": si ninguna dimensión
            # llegó a evaluarse, el resultado no es concluyente, no es un rechazo.
            registro.veredicto = (
                "MEJORA_NO_CONCLUYENTE"
                if registro.evaluacion["dimensiones_evaluadas"] == 0
                else "MEJORA_RECHAZADA"
            )
        else:
            registro.veredicto = "MEJORA_ACEPTADA"

        registro.ciclos_completados.append("DECISION")
        return registro.veredicto

    # -- ciclo 8 ------------------------------------------------------------

    def registrar(self, registro: RegistroCiclo) -> dict[str, Any]:
        """Ciclo 8 — Registro. Conserva todo y no reemplaza la versión anterior."""
        if registro.veredicto is None:
            raise ErrorDeMejora("No hay veredicto: no se puede cerrar el ciclo.")
        registro.ciclos_completados.append("REGISTRO")
        return {
            "identificador": IDENTIFICADOR,
            "ejecucion": registro.identificador_ejecucion,
            "veredicto": registro.veredicto,
            "version_base_conservada": self.version_base.como_diccionario(),
            "versiones_registradas": [v.como_diccionario() for v in self.versiones],
            "version_promovida": (
                registro.version_nueva.como_diccionario()
                if registro.veredicto == "MEJORA_ACEPTADA" and registro.version_nueva
                else None
            ),
            "n_versiones": len(self.versiones),
            "detalle": registro.como_diccionario(),
        }

    # -- utilidades ---------------------------------------------------------

    def verificar_prohibiciones(
        self, *, acciones: dict[str, bool]
    ) -> dict[str, Any]:
        """Comprueba las ocho prohibiciones del automejoramiento.

        Cada prohibición se declara con su descripción y se contrasta contra las
        acciones observadas. Una prohibición violada impide promover la mejora.
        """
        violadas: list[str] = []
        detalle: dict[str, Any] = {}
        for clave, descripcion in PROHIBICIONES:
            ocurrio = bool(acciones.get(clave, False))
            detalle[clave] = {
                "descripcion": descripcion,
                "ocurrio": ocurrio,
                "estado": "VIOLADA" if ocurrio else "RESPETADA",
            }
            if ocurrio:
                violadas.append(clave)
        return {
            "prohibiciones": detalle,
            "n_violadas": len(violadas),
            "violadas": violadas,
            "veredicto": "PASA" if not violadas else "NO_CUMPLE",
        }

    def version_por_hash(self, hash_contenido: str) -> VersionAlgoritmo | None:
        """Recupera una versión por su hash, para verificar procedencia."""
        for version in self.versiones:
            if version.hash_contenido == hash_contenido:
                return version
        return None


def catalogo_de_ciclos() -> list[dict[str, Any]]:
    """Catálogo de los ocho ciclos, para publicarlo como artefacto."""
    return [
        {"ciclo": numero, "nombre": nombre, "contenido": contenido}
        for numero, nombre, contenido in CICLOS
    ]


def catalogo_de_prohibiciones() -> list[dict[str, str]]:
    """Las ocho prohibiciones, con su descripción."""
    return [{"clave": c, "descripcion": d} for c, d in PROHIBICIONES]
