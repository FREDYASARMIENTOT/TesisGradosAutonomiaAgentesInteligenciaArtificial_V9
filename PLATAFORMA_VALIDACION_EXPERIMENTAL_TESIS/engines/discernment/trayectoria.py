"""Trayectoria de discernimiento: las 23 fases y su ejecución selectiva.

La trayectoria es la columna vertebral del algoritmo. Se agrupa en tres bloques:

* **Preparación** (6 fases): recepción, identificación/delimitación, validación
  de fuente, seudonimización, perfilamiento/calidad, unidad de análisis.
* **Análisis** (6 fases): recuperación de contexto, extracción de evidencias,
  trazabilidad de fuentes, contraste, contradicciones, interpretación.
* **Decisión y cierre** (11 fases): discernimiento, probabilidad,
  incertidumbre, calibración, CORP, revisión humana, dictamen, devolución y
  ajuste, revalidación, cierre, publicación.

Cada fase es **habilitable y deshabilitable**. Toda omisión se registra con su
estado —``NO_APLICA`` o ``NO_DISPONIBLE``— y con su justificación. El sistema
**no presenta una fase omitida como ejecutada**, y una fase declarada
``EJECUTADA`` sin evidencia se rechaza en el contrato: una fase sin evidencia de
ejecución no es verificable.

Independencia del dominio: las fases describen operaciones cognitivas y
operativas del discernimiento institucional, no entidades de ningún caso de
estudio. Las reglas que deciden **qué** se valida en cada fase viven en el
perfil.
"""

from __future__ import annotations

from dataclasses import dataclass, replace
from typing import Any, Callable, Mapping, Sequence

from .contratos import (
    ESTADOS_OMISION,
    ErrorDeDiscernimiento,
    FaseTrayectoria,
    ResultadoFase,
)

__all__ = [
    "BLOQUES",
    "EJECUTOR_FASE",
    "FASES",
    "ProgramaFases",
    "TrayectoriaEjecutable",
    "constructor_de_trayectoria",
    "fases_por_bloque",
    "motor_de_trayectoria",
]

#: Ejecutor de una fase. Recibe la unidad y el estado acumulado de la
#: trayectoria; devuelve el resultado de la fase.
EJECUTOR_FASE = Callable[[Any, Mapping[str, Any]], ResultadoFase]


# ---------------------------------------------------------------------------
# Catálogo de las 23 fases
# ---------------------------------------------------------------------------

#: Catálogo canónico. El orden de esta tupla **es** el orden de la trayectoria.
FASES: tuple[FaseTrayectoria, ...] = (
    # -- Preparación ------------------------------------------------------
    FaseTrayectoria(
        fase_id="recepcion",
        numero=1,
        nombre="Recepción",
        bloque="preparacion",
        descripcion=(
            "Recibir el contenido con su fuente declarada y registrar la "
            "constancia de entrada. Sin recepción registrada no hay origen "
            "trazable."
        ),
        requiere_datos=("contenido", "fuente"),
        salidas=("contenido_recibido",),
    ),
    FaseTrayectoria(
        fase_id="identificacion_delimitacion",
        numero=2,
        nombre="Identificación y delimitación",
        bloque="preparacion",
        descripcion=(
            "Identificar qué es el contenido y delimitar su alcance: qué queda "
            "dentro de la unidad evaluada y qué fuera."
        ),
        insumos=("contenido_recibido",),
        requiere_datos=("contenido",),
        salidas=("alcance_delimitado",),
    ),
    FaseTrayectoria(
        fase_id="validacion_fuente",
        numero=3,
        nombre="Validación de la fuente",
        bloque="preparacion",
        descripcion=(
            "Comprobar que la fuente está autorizada por el perfil y que el "
            "contenido proviene de ella. Una fuente no autorizada detiene el "
            "recorrido en lugar de producir un resultado sin respaldo."
        ),
        insumos=("alcance_delimitado",),
        requiere_datos=("fuente",),
        salidas=("fuente_validada",),
    ),
    FaseTrayectoria(
        fase_id="seudonimizacion",
        numero=4,
        nombre="Seudonimización y protección",
        bloque="preparacion",
        descripcion=(
            "Sustituir los identificadores directos antes de que el contenido "
            "llegue a cualquier fase que produzca artefactos. La ausencia de un "
            "identificador se distingue de la identidad de una persona."
        ),
        insumos=("fuente_validada",),
        salidas=("contenido_protegido",),
    ),
    FaseTrayectoria(
        fase_id="perfilamiento_calidad",
        numero=5,
        nombre="Perfilamiento y calidad de datos",
        bloque="preparacion",
        descripcion=(
            "Caracterizar los datos y medir su calidad. La calidad se declara "
            "por campo observado; un campo ausente se cuenta como ausencia y "
            "nunca como defecto de la unidad evaluada."
        ),
        insumos=("contenido_protegido",),
        salidas=("perfil_datos", "informe_calidad"),
    ),
    FaseTrayectoria(
        fase_id="unidad_analisis",
        numero=6,
        nombre="Determinación de la unidad de análisis",
        bloque="preparacion",
        descripcion=(
            "Determinar la unidad sobre la que se emitirá el discernimiento. "
            "La unidad debe quedar determinada antes de continuar: sin unidad "
            "el resultado no es consultable ni contrastable."
        ),
        insumos=("perfil_datos",),
        salidas=("unidad_determinada",),
    ),
    # -- Análisis ---------------------------------------------------------
    FaseTrayectoria(
        fase_id="recuperacion_contexto",
        numero=7,
        nombre="Recuperación de contexto",
        bloque="analisis",
        descripcion=(
            "Recuperar el contexto necesario para leer la unidad. El contexto "
            "que no se recupere se declara ausente, no se supone."
        ),
        insumos=("unidad_determinada",),
        salidas=("contexto",),
    ),
    FaseTrayectoria(
        fase_id="extraccion_evidencias",
        numero=8,
        nombre="Extracción de evidencias",
        bloque="analisis",
        descripcion=(
            "Extraer las evidencias con su procedencia y clasificarlas. Una "
            "ausencia de información se clasifica como evidencia ausente y NO "
            "como evidencia negativa."
        ),
        insumos=("contexto",),
        salidas=("evidencias",),
    ),
    FaseTrayectoria(
        fase_id="trazabilidad_fuentes",
        numero=9,
        nombre="Trazabilidad de fuentes",
        bloque="analisis",
        descripcion=(
            "Vincular cada evidencia con la fuente y el contenido de los que "
            "proviene, y declarar las procedencias incompletas."
        ),
        insumos=("evidencias",),
        salidas=("procedencias",),
    ),
    FaseTrayectoria(
        fase_id="contraste",
        numero=10,
        nombre="Contraste de evidencias",
        bloque="analisis",
        descripcion=(
            "Confrontar las evidencias entre sí. Un contraste que no puede "
            "establecerse queda indeterminado y no se declara concordancia."
        ),
        insumos=("procedencias",),
        salidas=("contrastes",),
    ),
    FaseTrayectoria(
        fase_id="contradicciones",
        numero=11,
        nombre="Detección de contradicciones",
        bloque="analisis",
        descripcion=(
            "Registrar las contradicciones con ambas evidencias y sus "
            "referencias. El motor NO resuelve la contradicción eligiendo una "
            "de las dos."
        ),
        insumos=("contrastes",),
        salidas=("contradicciones",),
    ),
    FaseTrayectoria(
        fase_id="interpretacion",
        numero=12,
        nombre="Interpretación del contenido",
        bloque="analisis",
        descripcion=(
            "Construir la interpretación con argumentos a favor y en contra. "
            "Los argumentos en contra se conservan en la salida."
        ),
        insumos=("contradicciones", "contrastes"),
        salidas=("interpretacion", "argumentos"),
    ),
    # -- Decisión y cierre ------------------------------------------------
    FaseTrayectoria(
        fase_id="discernimiento",
        numero=13,
        nombre="Discernimiento",
        bloque="decision_cierre",
        descripcion=(
            "Emitir el estado de discernimiento a partir de la interpretación y "
            "del nivel de suficiencia. Una unidad con información insuficiente "
            "no se presenta como decisión sustentada."
        ),
        insumos=("interpretacion",),
        salidas=("estado_discernimiento",),
    ),
    FaseTrayectoria(
        fase_id="probabilidad",
        numero=14,
        nombre="Estimación de probabilidad",
        bloque="decision_cierre",
        descripcion=(
            "Estimar la probabilidad conservando su procedencia. La cadena no "
            "sobrescribe ninguna probabilidad anterior."
        ),
        insumos=("estado_discernimiento",),
        salidas=("probabilidad",),
    ),
    FaseTrayectoria(
        fase_id="incertidumbre",
        numero=15,
        nombre="Estimación de incertidumbre",
        bloque="decision_cierre",
        descripcion=(
            "Estimar la incertidumbre por separado de la probabilidad. Ambas "
            "conviven; ninguna sustituye a la otra."
        ),
        insumos=("probabilidad",),
        salidas=("incertidumbre",),
    ),
    FaseTrayectoria(
        fase_id="calibracion",
        numero=16,
        nombre="Calibración",
        bloque="decision_cierre",
        descripcion=(
            "Aplicar el calibrador ya ajustado y declarar el error de "
            "calibración junto a la línea base de la constante trivial. Un "
            "calibrador colapsado se declara NO_CALIBRABLE."
        ),
        insumos=("probabilidad",),
        requiere_datos=("probabilidad",),
        salidas=("probabilidad_calibrada", "metricas_calibracion"),
    ),
    FaseTrayectoria(
        fase_id="corp",
        numero=17,
        nombre="Evaluación CORP",
        bloque="decision_cierre",
        descripcion=(
            "Evaluar confiabilidad, resolución y estabilidad reutilizando el "
            "motor CORP existente. No se reimplementan sus métricas."
        ),
        insumos=("probabilidad_calibrada",),
        salidas=("informe_corp",),
    ),
    FaseTrayectoria(
        fase_id="revision_humana",
        numero=18,
        nombre="Revisión humana",
        bloque="decision_cierre",
        descripcion=(
            "Intervención humana registrada como evento independiente que "
            "NUNCA sobrescribe el resultado del agente. Cuando no está "
            "configurada se registra la omisión con su justificación."
        ),
        insumos=("informe_corp",),
        salidas=("revision",),
    ),
    FaseTrayectoria(
        fase_id="dictamen",
        numero=19,
        nombre="Dictamen",
        bloque="decision_cierre",
        descripcion=(
            "Emitir el dictamen con su justificación, la regla aplicada y su "
            "versión, y las contradicciones abiertas que lo afectan."
        ),
        insumos=("revision", "informe_corp"),
        salidas=("dictamen",),
    ),
    FaseTrayectoria(
        fase_id="devolucion_ajuste",
        numero=20,
        nombre="Devolución y ajuste",
        bloque="decision_cierre",
        descripcion=(
            "Registrar la devolución y el ajuste solicitado. Una devolución es "
            "un evento nuevo; no reescribe el dictamen anterior."
        ),
        insumos=("dictamen",),
        salidas=("devolucion",),
    ),
    FaseTrayectoria(
        fase_id="revalidacion",
        numero=21,
        nombre="Revalidación",
        bloque="decision_cierre",
        descripcion=(
            "Reevaluar tras el ajuste conservando el dictamen previo. La "
            "revalidación produce un resultado nuevo; no sobrescribe el "
            "anterior."
        ),
        insumos=("devolucion",),
        salidas=("revalidacion",),
    ),
    FaseTrayectoria(
        fase_id="cierre",
        numero=22,
        nombre="Cierre",
        bloque="decision_cierre",
        descripcion=(
            "Declarar el cierre con su estado. Un cierre no equivale a una "
            "publicación: son decisiones distintas y se registran por separado."
        ),
        insumos=("revalidacion", "dictamen"),
        salidas=("estado_cierre",),
    ),
    FaseTrayectoria(
        fase_id="publicacion",
        numero=23,
        nombre="Publicación o disposición final",
        bloque="decision_cierre",
        descripcion=(
            "Declarar explícitamente la disposición final del contenido. La "
            "disposición final es siempre explícita; no se deduce del cierre."
        ),
        insumos=("estado_cierre",),
        salidas=("disposicion_final",),
    ),
)

#: Bloques de la trayectoria, en orden.
BLOQUES: tuple[str, ...] = ("preparacion", "analisis", "decision_cierre")


def fases_por_bloque(bloque: str) -> tuple[FaseTrayectoria, ...]:
    """Devuelve las fases de un bloque, en orden."""
    if bloque not in BLOQUES:
        raise ErrorDeDiscernimiento(
            f"Bloque de fases desconocido: {bloque!r}. Válidos: {BLOQUES}."
        )
    return tuple(f for f in FASES if f.bloque == bloque)


#: Índice por identificador, para consultas y para validar entradas.
_POR_ID: Mapping[str, FaseTrayectoria] = {f.fase_id: f for f in FASES}


def obtener_fase(fase_id: str) -> FaseTrayectoria:
    """Devuelve la declaración de una fase canónica."""
    try:
        return _POR_ID[fase_id]
    except KeyError:
        raise ErrorDeDiscernimiento(
            f"Fase desconocida: {fase_id!r}. Las fases canónicas son "
            f"{len(FASES)}: {tuple(_POR_ID)}."
        ) from None


# ---------------------------------------------------------------------------
# Programa de fases (habilitación/deshabilitación)
# ---------------------------------------------------------------------------


@dataclass(frozen=True, slots=True)
class ProgramaFases:
    """Configuración de qué fases se ejecutan y cuáles se omiten.

    Un workflow se expresa como un ``ProgramaFases``: habilita o deshabilita
    cada fase y **declara por qué** deshabilita cada una. No se admite
    deshabilitar sin motivo, ni deshabilitar una fase que otra necesita sin
    declararlo.
    """

    #: Motivos de omisión por fase deshabilitada. Es obligatorio para cada una.
    motivos_omision: Mapping[str, str]
    #: Fases deshabilitadas. Se deriva de ``motivos_omision``.
    deshabilitadas: frozenset[str]
    #: Fases habilitadas explícitamente. Por omisión, todas menos las
    #: deshabilitadas.
    habilitadas: frozenset[str]

    @staticmethod
    def completo() -> "ProgramaFases":
        """Programa que habilita las 23 fases."""
        todas = frozenset(f.fase_id for f in FASES)
        return ProgramaFases(
            motivos_omision={}, deshabilitadas=frozenset(), habilitadas=todas
        )

    @staticmethod
    def desde_deshabilitadas(
        motivos_omision: Mapping[str, str],
    ) -> "ProgramaFases":
        """Construye un programa a partir de las fases deshabilitadas.

        Exige un motivo por cada fase deshabilitada y rechaza identificadores
        que no correspondan a ninguna fase canónica: un nombre mal escrito
        deshabilitaría silenciosamente nada, y la fase se ejecutaría cuando el
        workflow decía omitirla.
        """
        desconocidas = sorted(set(motivos_omision) - set(_POR_ID))
        if desconocidas:
            raise ErrorDeDiscernimiento(
                f"El programa de fases deshabilita fases inexistentes: "
                f"{desconocidas}. Un identificador mal escrito no deshabilita "
                "nada y la fase se ejecutaría sin declararlo."
            )
        sin_motivo = sorted(
            f for f, motivo in motivos_omision.items() if not motivo or not motivo.strip()
        )
        if sin_motivo:
            raise ErrorDeDiscernimiento(
                f"Fases deshabilitadas sin motivo: {sin_motivo}. Toda omisión "
                "debe declarar su justificación."
            )
        deshabilitadas = frozenset(motivos_omision)
        return ProgramaFases(
            motivos_omision=dict(motivos_omision),
            deshabilitadas=deshabilitadas,
            habilitadas=frozenset(_POR_ID) - deshabilitadas,
        )

    @property
    def n_fases(self) -> int:
        return len(FASES)

    def esta_habilitada(self, fase_id: str) -> bool:
        return fase_id in self.habilitadas

    def motivo(self, fase_id: str) -> str | None:
        """Motivo de omisión declarado, o ``None`` si la fase está habilitada."""
        return self.motivos_omision.get(fase_id)

    def como_diccionario(self) -> dict[str, Any]:
        return {
            "n_fases": self.n_fases,
            "habilitadas": sorted(self.habilitadas),
            "deshabilitadas": sorted(self.deshabilitadas),
            "motivos_omision": dict(self.motivos_omision),
        }


# ---------------------------------------------------------------------------
# Recorrido
# ---------------------------------------------------------------------------


class TrayectoriaEjecutable:
    """Ejecuta la trayectoria de una unidad fase por fase.

    El recorrido es determinista: las fases se procesan en el orden canónico y
    cada una produce exactamente un ``ResultadoFase``. No hay omisiones
    implícitas: una fase deshabilitada, o una fase cuyos datos faltan, produce
    su registro con estado y justificación. El resultado del recorrido siempre
    tiene **23 registros**, uno por fase, de modo que la ausencia de una fase es
    visible como registro y nunca como silencio.
    """

    def __init__(
        self,
        programa: ProgramaFases | None = None,
        *,
        ejecutores: Mapping[str, EJECUTOR_FASE] | None = None,
    ) -> None:
        self.programa = programa or ProgramaFases.completo()
        self.ejecutores: dict[str, EJECUTOR_FASE] = dict(ejecutores or {})

    def con_ejecutor(self, fase_id: str, ejecutor: EJECUTOR_FASE) -> "TrayectoriaEjecutable":
        """Devuelve una trayectoria nueva con un ejecutor adicional.

        No muta la instancia: dos unidades no deben compartir ejecutores por
        accidente.
        """
        obtener_fase(fase_id)
        ejecutores = dict(self.ejecutores)
        ejecutores[fase_id] = ejecutor
        return TrayectoriaEjecutable(self.programa, ejecutores=ejecutores)

    def _datos_faltantes(
        self, fase: FaseTrayectoria, disponibles: Mapping[str, Any]
    ) -> tuple[str, ...]:
        """Datos que la fase requiere y no están disponibles.

        Un dato presente con valor ``None`` cuenta como faltante: no está
        disponible, aunque la clave exista.
        """
        return tuple(
            nombre
            for nombre in fase.requiere_datos
            if disponibles.get(nombre) is None
        )

    def ejecutar(
        self,
        unidad: Any,
        *,
        disponibles: Mapping[str, Any] | None = None,
    ) -> tuple[ResultadoFase, ...]:
        """Recorre las 23 fases y devuelve un resultado por fase.

        Precedencia de estados:

        1. Fase **deshabilitada** -> ``NO_APLICA`` con el motivo del programa.
        2. Fase habilitada cuyos **datos requeridos faltan** -> ``NO_DISPONIBLE``
           con el motivo y la lista de datos faltantes.
        3. Fase habilitada con ejecutor registrado -> se invoca al ejecutor.
        4. Fase habilitada sin ejecutor -> ``PARCIAL``: la fase se alcanzó, no
           se omitió, y no produjo evidencia. No se declara ``EJECUTADA``.
        """
        entorno: dict[str, Any] = dict(disponibles or {})
        unidad_id = getattr(unidad, "unidad_id", None) or str(unidad)
        resultados: list[ResultadoFase] = []

        for fase in FASES:
            if not self.programa.esta_habilitada(fase.fase_id):
                resultados.append(
                    ResultadoFase(
                        fase_id=fase.fase_id,
                        unidad_id=unidad_id,
                        estado="NO_APLICA",
                        justificacion=self.programa.motivo(fase.fase_id),
                        orden=fase.numero,
                    )
                )
                continue

            faltantes = self._datos_faltantes(fase, entorno)
            if faltantes:
                resultados.append(
                    ResultadoFase(
                        fase_id=fase.fase_id,
                        unidad_id=unidad_id,
                        estado="NO_DISPONIBLE",
                        justificacion=(
                            f"La fase se alcanzó y no pudo ejecutarse: faltan "
                            f"los datos {list(faltantes)}. La falta de "
                            "información no equivale a incumplimiento; se "
                            "declara la no disponibilidad."
                        ),
                        motivo_no_disponible=(
                            "Datos requeridos no disponibles: "
                            f"{list(faltantes)}."
                        ),
                        datos_faltantes=faltantes,
                        orden=fase.numero,
                    )
                )
                continue

            ejecutor = self.ejecutores.get(fase.fase_id)
            if ejecutor is None:
                resultados.append(
                    ResultadoFase(
                        fase_id=fase.fase_id,
                        unidad_id=unidad_id,
                        estado="PARCIAL",
                        justificacion=(
                            "La fase está habilitada y sus datos están "
                            "disponibles, pero no se registró un ejecutor para "
                            "ella. No se declara EJECUTADA: una fase sin "
                            "evidencia de ejecución no es verificable."
                        ),
                        orden=fase.numero,
                    )
                )
                continue

            resultado = ejecutor(unidad, entorno)
            if resultado.fase_id != fase.fase_id:
                raise ErrorDeDiscernimiento(
                    f"El ejecutor de la fase {fase.fase_id!r} devolvió un "
                    f"resultado con fase_id {resultado.fase_id!r}. Un resultado "
                    "mal identificado corrompe la traza de la trayectoria."
                )
            resultados.append(replace(resultado, orden=fase.numero))

        return tuple(resultados)

    def ejecutar_con_registro(
        self,
        unidad: Any,
        *,
        disponibles: Mapping[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Recorre la trayectoria y devuelve los resultados con su resumen.

        El resumen separa explícitamente las dos omisiones: ``NO_APLICA`` es una
        decisión de configuración; ``NO_DISPONIBLE`` es una carencia de datos.
        Agruparlas ocultaría cuál de las dos ocurrió.
        """
        resultados = self.ejecutar(unidad, disponibles=disponibles)
        por_estado: dict[str, int] = {}
        for r in resultados:
            por_estado[r.estado] = por_estado.get(r.estado, 0) + 1

        no_aplica = [r for r in resultados if r.estado == "NO_APLICA"]
        no_disponible = [r for r in resultados if r.estado == "NO_DISPONIBLE"]

        return {
            "unidad_id": getattr(unidad, "unidad_id", None) or str(unidad),
            "n_fases": len(resultados),
            "resultados": [r.como_diccionario() for r in resultados],
            "por_estado": por_estado,
            "fases_ejecutadas": [
                r.fase_id for r in resultados if r.se_ejecuto
            ],
            "omisiones_no_aplica": [
                {"fase_id": r.fase_id, "justificacion": r.justificacion}
                for r in no_aplica
            ],
            "omisiones_no_disponible": [
                {
                    "fase_id": r.fase_id,
                    "motivo": r.motivo_no_disponible,
                    "datos_faltantes": list(r.datos_faltantes),
                }
                for r in no_disponible
            ],
            "n_omisiones": len(no_aplica) + len(no_disponible),
            "omision_como_registro": True,
            "declaracion": (
                "Toda omisión queda registrada con su justificación. Ninguna "
                "fase omitida se presenta como ejecutada."
            ),
        }

    def ultima_fase_con_evidencia(
        self, resultados: Sequence[ResultadoFase]
    ) -> ResultadoFase | None:
        """Última fase con evidencia de ejecución, en orden canónico.

        Es la base de la derivación de la etapa de trayectoria: la etapa se
        deriva del último evento **con evidencia**, no del workflow programado
        (decisión D-R05-11). Devuelve ``None`` si ninguna fase produjo
        evidencia; no devuelve la última fase a secas, porque eso afirmaría una
        ejecución que no ocurrió.
        """
        con_evidencia = [r for r in resultados if r.se_ejecuto]
        if not con_evidencia:
            return None
        return max(con_evidencia, key=lambda r: r.orden or 0)


def motor_de_trayectoria(
    programa: ProgramaFases | None = None,
    *,
    ejecutores: Mapping[str, EJECUTOR_FASE] | None = None,
) -> TrayectoriaEjecutable:
    """Constructor de una trayectoria ejecutable."""
    return TrayectoriaEjecutable(programa, ejecutores=ejecutores)


def constructor_de_trayectoria() -> tuple[FaseTrayectoria, ...]:
    """Devuelve el catálogo canónico completo, para inspección."""
    return FASES


#: Estados de omisión reexportados para comodidad del llamador.
ESTADOS_DE_OMISION: tuple[str, ...] = ESTADOS_OMISION
