"""Catálogo de etapas de trayectoria y su derivación desde eventos con evidencia.

Disciplina que este módulo hace cumplir:

1. **La etapa se deriva del último evento registrado con evidencia de ejecución.**
   No se asigna una etapa porque estuviera programada en el workflow. Presentar
   como alcanzado lo que solo estaba previsto es la afirmación falsa que el
   encargo prohíbe, y es el mismo defecto que la auditoría de la ronda anterior
   detectó al publicar como hallazgo lo que era tautología del diseño.
2. **Un registro sin eventos no alcanzó ninguna etapa:** recibe
   ``00_NO_INGRESADO``.
3. **Los estados de bloqueo e indeterminación conservan la etapa donde
   ocurrieron.** No se pierde el punto del proceso en el que el registro se
   detuvo.
4. **Una etapa que no aplica no se registra como ejecutada.**

Nota sobre la nomenclatura. Los códigos de este catálogo son **estables y no se
renumeran**: una etapa nueva se añade al final con un código nuevo. Renumerar
invalidaría todo Excel ya exportado y toda trayectoria ya registrada.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Iterable

# ---------------------------------------------------------------------------
# Catálogo de etapas
# ---------------------------------------------------------------------------


@dataclass(frozen=True, slots=True)
class Etapa:
    """Una etapa del recorrido, con su código estable y su nombre."""

    codigo: str
    nombre: str
    descripcion: str
    #: Nombre de la fase del motor que produce esta etapa. ``None`` cuando la
    #: etapa es un estado terminal y no una fase ejecutable.
    fase: str | None = None
    #: ``True`` cuando la etapa representa un estado final del registro.
    terminal: bool = False

    def etiqueta(self) -> str:
        """Etiqueta que se escribe en el Excel: ``CODIGO_NOMBRE``."""
        return f"{self.codigo}_{self.nombre}"

    def como_diccionario(self) -> dict[str, Any]:
        return {
            "codigo": self.codigo,
            "nombre": self.nombre,
            "descripcion": self.descripcion,
            "fase": self.fase,
            "terminal": self.terminal,
            "etiqueta": self.etiqueta(),
        }


#: Catálogo inicial. Se valida contra los workflows reales antes de congelarlo.
#: El orden de la tupla es el orden del recorrido.
CATALOGO_ETAPAS: tuple[Etapa, ...] = (
    Etapa(
        "00",
        "NO_INGRESADO",
        "El registro no ingresó al proceso: no existe ningún evento de ejecución para su unidad.",
        fase=None,
        terminal=True,
    ),
    Etapa("01", "INGESTA", "Recepción del contenido de la fuente.", fase="recepcion"),
    Etapa(
        "02",
        "VALIDACION_FUENTE",
        "Verificación de la fuente, su estructura y su integridad.",
        fase="validacion_fuente",
    ),
    Etapa(
        "03",
        "SEUDONIMIZACION_PRIVACIDAD",
        "Sustitución de identificadores personales antes de persistir.",
        fase="seudonimizacion",
    ),
    Etapa(
        "04",
        "PERFILAMIENTO_CALIDAD",
        "Perfilamiento del contenido y medición de su calidad.",
        fase="perfilamiento_calidad",
    ),
    Etapa(
        "05",
        "UNIDAD_ANALISIS",
        "Determinación de la unidad de análisis y resolución de su correspondencia.",
        fase="unidad_analisis",
    ),
    Etapa(
        "06",
        "RECUPERACION_CONTEXTO",
        "Recuperación del contexto necesario para interpretar el contenido.",
        fase="recuperacion_contexto",
    ),
    Etapa(
        "07",
        "EXTRACCION_EVIDENCIAS",
        "Extracción de las evidencias con su procedencia.",
        fase="extraccion_evidencias",
    ),
    Etapa(
        "08",
        "TRAZABILIDAD_FUENTES",
        "Identificación de las fuentes y de su procedencia.",
        fase="trazabilidad_fuentes",
    ),
    Etapa(
        "09",
        "CONTRASTE_EVIDENCIAS",
        "Contraste de las evidencias entre sí.",
        fase="contraste_evidencias",
    ),
    Etapa(
        "10",
        "DETECCION_CONTRADICCIONES",
        "Detección de contradicciones entre evidencias.",
        fase="deteccion_contradicciones",
    ),
    Etapa(
        "11",
        "DISCERNIMIENTO",
        "Interpretación del contenido y formulación del discernimiento.",
        fase="discernimiento",
    ),
    Etapa(
        "12",
        "ESTIMACION_PROBABILIDAD",
        "Estimación de la probabilidad y de la incertidumbre.",
        fase="estimacion_probabilidad",
    ),
    Etapa(
        "13",
        "CALIBRACION_ISOTONICA_PAV",
        "Calibración isotónica mediante PAV.",
        fase="calibracion",
    ),
    Etapa(
        "14",
        "EVALUACION_CORP",
        "Evaluación de la calidad de las probabilidades mediante CORP.",
        fase="evaluacion_corp",
    ),
    Etapa(
        "15",
        "REVISION_HUMANA_HITL",
        "Revisión humana en un punto de intervención configurado.",
        fase="revision_humana",
    ),
    Etapa(
        "16",
        "DICTAMEN",
        "Emisión del dictamen con su justificación.",
        fase="dictamen",
    ),
    Etapa(
        "17",
        "DEVOLUCION_AJUSTE",
        "Devolución para ajuste y corrección del contenido.",
        fase="devolucion_ajuste",
    ),
    Etapa(
        "18",
        "REVALIDACION",
        "Revalidación del contenido ajustado.",
        fase="revalidacion",
    ),
    Etapa("19", "CIERRE", "Cierre del expediente del registro.", fase="cierre"),
    Etapa(
        "20",
        "PUBLICABLE",
        "El registro alcanzó la disposición final de publicación.",
        fase="publicacion",
        terminal=True,
    ),
    Etapa(
        "21",
        "BLOQUEADO",
        "El registro se detuvo por una validación que no superó.",
        fase=None,
        terminal=True,
    ),
    Etapa(
        "22",
        "INDETERMINADO",
        "El registro no alcanzó una conclusión definida.",
        fase=None,
        terminal=True,
    ),
    Etapa(
        "23",
        "EVIDENCIA_INSUFICIENTE",
        "El registro no reunió evidencia suficiente para concluir.",
        fase=None,
        terminal=True,
    ),
)

#: Índice por código, para consulta directa.
ETAPAS_POR_CODIGO: dict[str, Etapa] = {e.codigo: e for e in CATALOGO_ETAPAS}

#: Índice por nombre de fase, para derivar la etapa desde el evento.
ETAPAS_POR_FASE: dict[str, Etapa] = {
    e.fase: e for e in CATALOGO_ETAPAS if e.fase is not None
}

#: Orden numérico del recorrido, para comparar avance entre etapas de fase.
_ORDEN: dict[str, int] = {e.codigo: i for i, e in enumerate(CATALOGO_ETAPAS)}

#: Etapas que representan un estado final y no un avance del recorrido.
ETAPAS_TERMINALES = frozenset(e.codigo for e in CATALOGO_ETAPAS if e.terminal)

#: Códigos de los estados que se registran cuando el recorrido se detiene.
CODIGO_NO_INGRESADO = "00"
CODIGO_BLOQUEADO = "21"
CODIGO_INDETERMINADO = "22"
CODIGO_EVIDENCIA_INSUFICIENTE = "23"


def etapa(codigo: str) -> Etapa:
    """Devuelve la etapa de un código, o falla si el código no existe."""
    if codigo not in ETAPAS_POR_CODIGO:
        raise ValueError(
            f"El código de etapa '{codigo}' no existe en el catálogo. "
            f"Códigos válidos: {sorted(ETAPAS_POR_CODIGO)}"
        )
    return ETAPAS_POR_CODIGO[codigo]


def etiqueta(codigo: str) -> str:
    """Etiqueta lista para escribir en el Excel."""
    return etapa(codigo).etiqueta()


# ---------------------------------------------------------------------------
# Derivación de la etapa desde los eventos
# ---------------------------------------------------------------------------


@dataclass(frozen=True, slots=True)
class EventoEtapa:
    """Lo mínimo que la derivación necesita de un evento experimental.

    Se declara aquí, y no se importa del modelo de datos, para que este módulo
    pueda probarse sin base de datos.
    """

    fase: str | None
    estado: str | None = None
    #: Marca de tiempo; se usa solo para ordenar.
    orden: int = 0
    #: ``True`` cuando el evento aporta evidencia de ejecución real.
    con_evidencia: bool = True


@dataclass(frozen=True, slots=True)
class DerivacionEtapa:
    """Resultado de derivar la etapa de un registro, con su justificación."""

    codigo: str
    etiqueta: str
    motivo: str
    etapa_donde_ocurrio: str | None = None
    n_eventos_considerados: int = 0
    n_eventos_sin_evidencia: int = 0

    def como_diccionario(self) -> dict[str, Any]:
        return {
            "codigo": self.codigo,
            "etapa": self.etiqueta,
            "motivo": self.motivo,
            "etapa_donde_ocurrio": self.etapa_donde_ocurrio,
            "n_eventos_considerados": self.n_eventos_considerados,
            "n_eventos_sin_evidencia": self.n_eventos_sin_evidencia,
        }


#: Estados de evento que expresan un bloqueo o una conclusión no alcanzada.
#:
#: **Nota de vocabulario.** El mapa reconoce tanto los nombres canónicos del
#: catálogo como los que produce el motor de discernimiento. Se declaran los
#: alias en lugar de renombrar los estados del motor, porque renombrar un estado
#: cambiaría el contrato de salida del discernimiento y con él los artefactos ya
#: producidos. Una contradicción abierta no se resuelve: se declara indeterminada,
#: que es lo que significa no haber alcanzado una conclusión.
_ESTADOS_TERMINALES = {
    "BLOQUEADO": CODIGO_BLOQUEADO,
    "INDETERMINADO": CODIGO_INDETERMINADO,
    "EVIDENCIA_INSUFICIENTE": CODIGO_EVIDENCIA_INSUFICIENTE,
    "SIN_EVIDENCIA_SUFICIENTE": CODIGO_EVIDENCIA_INSUFICIENTE,
    "CONTRADICCION_NO_RESUELTA": CODIGO_INDETERMINADO,
    # Alias producidos por el motor de discernimiento.
    "CONTRADICCION_ABIERTA": CODIGO_INDETERMINADO,
}

#: Estados que expresan una conclusión **alcanzada** y que por tanto no detienen
#: el recorrido: la unidad avanza hasta su última fase ejecutada. Se declaran
#: para que no se confundan con un bloqueo ni con una indeterminación.
ESTADOS_CONCLUYENTES = frozenset({"DISCERNIDO", "CONCLUIDO", "RESUELTO"})


def derivar_etapa(eventos: Iterable[EventoEtapa]) -> DerivacionEtapa:
    """Deriva la etapa alcanzada a partir de los eventos con evidencia.

    Reglas, en orden de aplicación:

    1. Sin eventos con evidencia ⇒ ``00_NO_INGRESADO``.
    2. Si el último evento terminal expresa un estado de bloqueo o de conclusión
       no alcanzada, se registra ese estado **conservando la etapa donde
       ocurrió**.
    3. En otro caso, la etapa es la **última fase ejecutada**, que es la de mayor
       avance en el catálogo entre los eventos con evidencia.
    """
    considerados: list[EventoEtapa] = []
    sin_evidencia = 0
    for evento in eventos:
        if evento.con_evidencia:
            considerados.append(evento)
        else:
            sin_evidencia += 1

    if not considerados:
        return DerivacionEtapa(
            codigo=CODIGO_NO_INGRESADO,
            etiqueta=etiqueta(CODIGO_NO_INGRESADO),
            motivo=(
                "No existe ningún evento con evidencia de ejecución para este "
                "registro. No se le asigna una etapa porque estuviera programada."
            ),
            n_eventos_considerados=0,
            n_eventos_sin_evidencia=sin_evidencia,
        )

    # El evento de mayor orden define el estado final; los demás, el avance.
    considerados.sort(key=lambda e: e.orden)
    ultimo = considerados[-1]

    codigo_terminal = None
    if ultimo.estado:
        codigo_terminal = _ESTADOS_TERMINALES.get(str(ultimo.estado).upper())

    # Etapa de mayor avance entre los eventos que corresponden a una fase.
    mejor: Etapa | None = None
    for evento in considerados:
        if evento.fase is None:
            continue
        candidata = ETAPAS_POR_FASE.get(evento.fase)
        if candidata is None:
            continue
        if mejor is None or _ORDEN[candidata.codigo] > _ORDEN[mejor.codigo]:
            mejor = candidata

    if codigo_terminal is not None:
        donde = mejor.etiqueta() if mejor is not None else None
        return DerivacionEtapa(
            codigo=codigo_terminal,
            etiqueta=etiqueta(codigo_terminal),
            motivo=(
                f"El recorrido se detuvo con el estado '{ultimo.estado}'. "
                "Se conserva el estado específico y la etapa donde ocurrió."
            ),
            etapa_donde_ocurrio=donde,
            n_eventos_considerados=len(considerados),
            n_eventos_sin_evidencia=sin_evidencia,
        )

    if mejor is None:
        return DerivacionEtapa(
            codigo=CODIGO_INDETERMINADO,
            etiqueta=etiqueta(CODIGO_INDETERMINADO),
            motivo=(
                "Los eventos registrados no corresponden a ninguna fase del "
                "catálogo. No se les asigna una etapa por aproximación."
            ),
            n_eventos_considerados=len(considerados),
            n_eventos_sin_evidencia=sin_evidencia,
        )

    return DerivacionEtapa(
        codigo=mejor.codigo,
        etiqueta=mejor.etiqueta(),
        motivo=(
            f"Última etapa con evidencia de ejecución: {mejor.nombre}. "
            "Derivada del evento registrado, no de la programación del workflow."
        ),
        n_eventos_considerados=len(considerados),
        n_eventos_sin_evidencia=sin_evidencia,
    )


def distribucion_por_etapa(derivaciones: Iterable[DerivacionEtapa]) -> dict[str, int]:
    """Cuenta cuántos registros quedaron en cada etapa.

    Incluye las etapas con cero registros: una distribución que omite los ceros
    oculta qué etapas no se alcanzaron nunca.
    """
    conteo: dict[str, int] = {e.etiqueta(): 0 for e in CATALOGO_ETAPAS}
    for derivacion in derivaciones:
        conteo[derivacion.etiqueta] = conteo.get(derivacion.etiqueta, 0) + 1
    return conteo


def catalogo_como_diccionario() -> list[dict[str, Any]]:
    """Catálogo completo serializable, para publicarlo como artefacto."""
    return [e.como_diccionario() for e in CATALOGO_ETAPAS]
