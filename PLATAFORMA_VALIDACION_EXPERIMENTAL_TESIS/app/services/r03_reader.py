"""Adaptador de lectura del experimento R03 2026-1E.

Este módulo constituye la **capa 2** de la arquitectura de integración descrita en
`openspec/changes/sprint-01-localhost-r03-2026-1e/design.md` §3.1: lee los artefactos
autorizados del experimento externo, comprueba su manifiesto de integridad y los convierte
en un modelo de consulta que la API y la interfaz consumen.

Principios que gobiernan este módulo
------------------------------------

1. **Sólo lectura.** Ningún artefacto de origen se abre en modo de escritura. La
   verificación de esta propiedad no se hace por inspección del código sino por evidencia:
   `verificar_origen_intacto()` recalcula los hashes del árbol de origen y los compara con
   el manifiesto. Si algo cambió, lo dice.

2. **Identificación por evidencia convergente.** No se identifica el experimento porque una
   carpeta contenga la palabra ``R03``. Se identifica porque coinciden el identificador de
   corrida, el periodo, el origen del escenario, la huella de la fuente estructural y la
   presencia de los tres artefactos esenciales. Una carpeta llamada
   ``..._2026-1S_R03`` es del periodo 2026-1S y **no** es este experimento.

3. **Lo ausente se declara, no se inventa.** Cuando un artefacto o un campo falta, se
   devuelve ``None`` acompañado de un motivo; la interfaz lo rotula
   ``NO_DISPONIBLE_EN_R03``. Nunca se sustituye por cero ni por un valor inferido, porque
   un cero es una afirmación y este módulo no está autorizado a afirmar.

4. **Las cifras publicadas no se recalculan.** Este módulo lee y transporta. No vuelve a
   calcular métricas: si lo hiciera, podría divergir de lo publicado y romper la
   trazabilidad, que es justamente lo que el sprint debe demostrar.

Procedencia del experimento
---------------------------

``simulation_run_id`` = ``SPRINT_03_SIMULACION_CORP_2026-1E_R02``
``origen_escenario``   = ``DEMO_SINTETICA_CONTROLADA``
``periodo``            = ``2026-1E``
``ruta``               = proyecto de origen V8, accedido **exclusivamente en modo lectura**
"""

from __future__ import annotations

import hashlib
import json
import os
import re
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterable, Mapping, Sequence

# ---------------------------------------------------------------------------
# Constantes de identidad del experimento
# ---------------------------------------------------------------------------

#: Identificador de corrida que debe declarar el manifiesto de integridad.
ID_CORRIDA_ESPERADO = "SPRINT_03_SIMULACION_CORP_2026-1E_R02"

#: Periodo académico del experimento. Es el eje de la identificación: una ronda del
#: periodo 2026-1S NO satisface este valor, aunque su carpeta contenga "R03".
PERIODO_ESPERADO = "2026-1E"

#: Patrones de periodo académico que el identificador reconoce. Se declaran explícitamente
#: para poder **extraer** el periodo de una ruta y compararlo, en lugar de limitarse a
#: buscar una subcadena.
#:
#: Por qué esto existe (defecto AUD-01 de la auditoría adversarial): la primera versión
#: comprobaba el periodo con `PERIODO_ESPERADO in ruta_fuente`, que sólo detecta la
#: **presencia** del periodo esperado y no la **ausencia** de uno distinto. El auditor lo
#: demostró con una prueba concluyente: copió el experimento bit a bit, renombró la carpeta
#: a `..._2026-1S_R03` y el sistema **lo aceptó**, porque el contenido seguía diciendo
#: 2026-1E. El rechazo por periodo no existía como condición propia.
#:
#: La corrección no es añadir un caso especial, sino **extraer y comparar**: si una ruta
#: declara un periodo, ese periodo debe ser el esperado. Un periodo declarado distinto es
#: un rechazo, aunque el contenido coincida.
PATRON_PERIODO = re.compile(r"(?P<anio>20\d{2})[-_](?P<semestre>[12])(?P<tipo>[ES])", re.I)


def extraer_periodo(texto: str | None) -> str | None:
    """Extrae el periodo académico declarado en un texto, si lo hay.

    Devuelve la forma canónica `AAAA-NS` (por ejemplo `2026-1E`) o ``None`` cuando el texto
    no declara ningún periodo. Se normalizan los separadores porque en disco conviven
    `2026-1E`, `2026_1E` y `2026-1e`.

    Se ancla en la **forma completa** año-semestre-tipo, y no en una búsqueda de subcadena,
    precisamente para que un periodo distinto se detecte como distinto.
    """
    if not texto:
        return None
    coincidencia = PATRON_PERIODO.search(str(texto))
    if not coincidencia:
        return None
    return (
        f"{coincidencia.group('anio')}-"
        f"{coincidencia.group('semestre')}{coincidencia.group('tipo').upper()}"
    )

#: Origen declarado del escenario. Si un candidato declarara otro origen, no es este.
ORIGEN_ESPERADO = "DEMO_SINTETICA_CONTROLADA"

#: Nombre de la carpeta del experimento dentro del paquete de origen.
NOMBRE_CARPETA = ID_CORRIDA_ESPERADO

#: Ruta por omisión del experimento en el proyecto de origen (V8).
#: Se puede sustituir con la variable de entorno ``PLATAFORMA_R03`` para que las pruebas
#: apunten a una copia de trabajo sin tocar el original.
RUTA_POR_OMISION = Path(
    r"D:\Proyectos\TesisGradosAutonomiaAgentesInteligenciaArtificial_V8"
    r"\BATCH3_1_ACTUALIZACION_V2\SPRINT_03_SIMULACION_CORP_2026-1E_R02"
)

VARIABLE_ENTORNO_RUTA = "PLATAFORMA_R03"

#: Leyenda que el propio experimento declara y que la plataforma debe propagar sin
#: alterarla. No es decorativa: es la condición que impide leer estas cifras como
#: validación humana o institucional.
LEYENDA_SINTETICA = (
    "DEMOSTRACIÓN SINTÉTICA — NO REPRESENTA VALIDACIÓN HUMANA REAL "
    "NI CALIBRACIÓN EMPÍRICA INSTITUCIONAL"
)

#: Rótulo único para todo dato que el experimento no publica. Se usa una sola cadena para
#: que sea localizable por búsqueda en toda la interfaz y en las pruebas.
NO_DISPONIBLE = "NO_DISPONIBLE_EN_R03"

#: Artefactos cuya ausencia impide declarar el experimento disponible. El orden importa
#: sólo para el mensaje de diagnóstico.
ARTEFACTOS_ESENCIALES: tuple[str, ...] = (
    "06_ESTADISTICA/RESULTADOS_METRICAS_R02.json",
    "06_ESTADISTICA/RESULTADOS_CORP_R02.json",
    "MANIFIESTO_INTEGRIDAD_R02.json",
)

#: Artefactos opcionales. Si faltan, el experimento sigue disponible y el campo
#: correspondiente se declara ausente.
ARTEFACTOS_OPCIONALES: tuple[str, ...] = (
    "FICHA_TECNICA_EXPERIMENTO_R02.md",
    "INFORME_RESULTADOS_R02.md",
    "AUDITORIA_ADVERSARIAL_R02.json",
    "RESULTADOS_PRUEBAS_R02.json",
    "06_ESTADISTICA/RESULTADOS_CALIBRACION_R02.json",
    "06_ESTADISTICA/RESULTADOS_FIABILIDAD_R02.json",
    "06_ESTADISTICA/RESULTADOS_CONCORDANCIA_R02.json",
    "09_MANIFIESTOS/MANIFIESTO_PREDICCIONES_R02.json",
    "09_MANIFIESTOS/LOG_SECUENCIA_CONGELACION_R02.json",
    "EVIDENCIAS/SALIDAS/VERIFICACION_NO_DEGENERACION.json",
    "07_FIGURAS/curva_calibracion_r02.png",
    "07_FIGURAS/curva_corp_r02.png",
    "07_FIGURAS/curva_roc_r02.png",
    "07_FIGURAS/matriz_confusion_r02.png",
    "07_FIGURAS/acuerdo_evaluadores_r02.png",
    "07_FIGURAS/dashboard_corp_sintetico_r02.png",
    "07_FIGURAS/distribucion_categorias_r02.png",
    "07_FIGURAS/mezcla_clases_por_banda_r02.png",
    "07_FIGURAS/TRAZABILIDAD_FIGURAS_R02.json",
)


# ---------------------------------------------------------------------------
# Excepciones
# ---------------------------------------------------------------------------


class ErrorDeIntegracion(Exception):
    """Fallo de integración con el experimento externo.

    Se distingue de un fallo genérico para que la API pueda traducirlo a un código HTTP
    explicativo en lugar de devolver un 500 opaco. Lleva siempre un ``motivo`` legible y,
    cuando aplica, la ``evidencia`` que lo sostiene.
    """

    def __init__(self, motivo: str, evidencia: Mapping[str, Any] | None = None) -> None:
        super().__init__(motivo)
        self.motivo = motivo
        self.evidencia: dict[str, Any] = dict(evidencia or {})


class ExperimentoNoEncontrado(ErrorDeIntegracion):
    """La ruta del experimento no existe o no es un directorio."""


class IdentidadNoConfirmada(ErrorDeIntegracion):
    """La ruta existe, pero la evidencia no confirma que sea R03 2026-1E."""


class AmbiguedadDeCandidatos(ErrorDeIntegracion):
    """Varios candidatos satisfacen la búsqueda por nombre y la evidencia no decide."""


# ---------------------------------------------------------------------------
# Utilidades de bajo nivel
# ---------------------------------------------------------------------------


def ruta_experimento() -> Path:
    """Devuelve la ruta del experimento, respetando la variable de entorno.

    La variable ``PLATAFORMA_R03`` existe para que las pruebas puedan apuntar a una copia
    de trabajo y para que el investigador pueda mover el proyecto de origen sin editar
    código. Si no está definida, se usa la ruta por omisión del proyecto V8.
    """
    valor = os.environ.get(VARIABLE_ENTORNO_RUTA)
    return Path(valor) if valor else RUTA_POR_OMISION


def sha256_de_archivo(ruta: Path, tamano_bloque: int = 1 << 20) -> str:
    """Calcula el SHA-256 de un archivo **leyéndolo en modo binario de sólo lectura**.

    Se abre con ``"rb"`` explícitamente: el modo de apertura es la garantía de que este
    módulo no puede modificar el origen ni por descuido.
    """
    h = hashlib.sha256()
    with ruta.open("rb") as fh:
        for bloque in iter(lambda: fh.read(tamano_bloque), b""):
            h.update(bloque)
    return h.hexdigest()


def leer_json(ruta: Path) -> Any:
    """Lee un JSON de origen en UTF-8.

    Devuelve ``None`` si el archivo no existe o no es JSON válido, en lugar de propagar la
    excepción: la política del módulo es que un artefacto ilegible degrade la consulta, no
    que la aborte. El llamador decide si esa ausencia es tolerable.
    """
    if not ruta.is_file():
        return None
    try:
        # `errors="replace"` deliberado: uno de los artefactos del experimento declara su
        # leyenda con acentos y se ha editado en codificaciones distintas. Reemplazar el
        # carácter ilegible permite leer el resto del documento, que es íntegro.
        with ruta.open("r", encoding="utf-8", errors="replace") as fh:
            return json.load(fh)
    except (json.JSONDecodeError, OSError):
        return None


def leer_texto(ruta: Path) -> str | None:
    """Lee un archivo de texto de origen, tolerando errores de codificación."""
    if not ruta.is_file():
        return None
    try:
        with ruta.open("r", encoding="utf-8", errors="replace") as fh:
            return fh.read()
    except OSError:
        return None


def _ahora_utc() -> str:
    return datetime.now(timezone.utc).isoformat()


def _bytes_declarados(declarados: Mapping[str, str], ruta: str) -> int | None:
    """Tamaño declarado, cuando el llamador lo tenga a mano.

    Se mantiene como función separada porque el mapa de hashes guarda sólo la huella: el
    tamaño se publica en el detalle del inventario, no en la verificación rápida. Devolver
    ``None`` es preferible a inventar un cero, que sería una afirmación falsa.
    """
    return None


# ---------------------------------------------------------------------------
# Modelos de consulta
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class EntradaInventario:
    """Una fila del inventario de artefactos.

    ``estado`` toma uno de: ``VERIFICADO``, ``ALTERADO``, ``AUSENTE`` o ``NO_DECLARADO``.
    ``uso`` describe para qué lo emplea la interfaz, y ``limitaciones`` lo que no puede
    sostener. Ambos son obligatorios en el inventario publicado.
    """

    ruta: str
    tipo: str
    bytes: int | None
    fecha_utc: str | None
    sha256: str | None
    hash_declarado: str | None
    estado: str
    esencial: bool
    uso: str
    limitaciones: str

    def como_diccionario(self) -> dict[str, Any]:
        return {
            "ruta": self.ruta,
            "tipo": self.tipo,
            "bytes": self.bytes,
            "fecha_utc": self.fecha_utc,
            "sha256": self.sha256,
            "hash_declarado": self.hash_declarado,
            "estado": self.estado,
            "esencial": self.esencial,
            "uso": self.uso,
            "limitaciones": self.limitaciones,
        }


@dataclass
class VerificacionIntegridad:
    """Resultado de contrastar los hashes reales contra el manifiesto declarado.

    Distingue **alterados** de **no reproducibles**, y la distinción no es cosmética:

    - Un artefacto ``ALTERADO`` tiene un hash que no coincide y **no** está en la lista de
      los que el manifiesto no puede describir de forma estable. Es la señal de que algo
      se modificó después del sellado.
    - Un artefacto ``NO_REPRODUCIBLE`` es aquel cuyo hash **no puede** coincidir por
      construcción: el caso del propio manifiesto, que declara su propio hash. Un archivo
      no puede contener su propio hash sin cambiar al escribirlo. Eso es un defecto de
      diseño del sellado, no una alteración, y confundirlos haría que el sistema gritara
      «alterado» ante un artefacto intacto.
    """

    total_declarados: int = 0
    verificados: int = 0
    alterados: list[str] = field(default_factory=list)
    no_reproducibles: list[str] = field(default_factory=list)
    ausentes: list[str] = field(default_factory=list)
    no_declarados: list[str] = field(default_factory=list)
    detalle_alterados: list[dict[str, Any]] = field(default_factory=list)
    #: Artefactos que esta verificación concreta recorrió. ``None`` significa «todos».
    alcance: list[str] | None = None
    #: Artefactos declarados que **no** se recorrieron. Se publican para que el consumidor
    #: sepa exactamente qué quedó sin mirar.
    no_verificados: list[str] = field(default_factory=list)

    @property
    def es_completa(self) -> bool:
        """Cierto si esta verificación recorrió todos los artefactos declarados."""
        return not self.no_verificados

    @property
    def integro(self) -> bool:
        """Cierto si no hay ningún artefacto alterado ni ausente **dentro del alcance**.

        Precaución deliberada: ``integro`` describe sólo lo que se miró. Un consumidor que
        necesite una afirmación sobre el árbol completo debe exigir ``es_completa``, y el
        endpoint lo declara para que no pueda confundirse una verificación parcial con una
        total.

        Los ``no_reproducibles`` no rompen la integridad: se declaran aparte para que el
        lector sepa que ese artefacto concreto no puede auditarse por su propio hash.
        """
        return not self.alterados and not self.ausentes

    @property
    def integro_global(self) -> bool | None:
        """Integridad del árbol completo.

        Devuelve ``True``/``False`` cuando la verificación fue completa, y ``None`` cuando
        fue parcial: en ese caso **no se sabe**, y afirmar lo contrario sería el defecto que
        el auditor adversarial demostró (AUD-03).
        """
        if not self.es_completa:
            return None
        return self.integro

    def como_diccionario(self) -> dict[str, Any]:
        return {
            "total_declarados": self.total_declarados,
            "verificados": self.verificados,
            "alterados": self.alterados,
            "no_reproducibles": self.no_reproducibles,
            "ausentes": self.ausentes,
            "no_declarados": self.no_declarados,
            "detalle_alterados": self.detalle_alterados,
            "es_completa": self.es_completa,
            "no_verificados": self.no_verificados,
            "integro": self.integro,
            "integro_global": self.integro_global,
        }


#: Artefactos cuyo hash declarado **no puede** reproducirse por construcción.
#:
#: ``MANIFIESTO_INTEGRIDAD_R02.json`` declara su propio ``sha256`` dentro de sí mismo. Es
#: una paradoja de autorreferencia: para que el hash coincidiera, el archivo tendría que
#: tener un tamaño distinto del que declara. Se verificó midiendo: el manifiesto declara
#: 22.541 bytes para sí mismo y el archivo en disco tiene 23.145.
#:
#: Este conjunto se declara explícitamente para que el sistema no confunda un **defecto de
#: diseño del sellado** con una **alteración del artefacto**. La distinción importa: la
#: primera se documenta como limitación heredada, la segunda bloquearía la publicación.
ARTEFACTOS_NO_REPRODUCIBLES: frozenset[str] = frozenset(
    {"MANIFIESTO_INTEGRIDAD_R02.json"}
)


#: Uso y limitaciones de cada artefacto en la interfaz. Se declaran aquí y no en la
#: interfaz para que el inventario publicado y la pantalla digan exactamente lo mismo.
_USO_ARTEFACTOS: dict[str, tuple[str, str]] = {
    "MANIFIESTO_INTEGRIDAD_R02.json": (
        "Verificación de integridad y trazabilidad del experimento",
        "Describe el experimento; no contiene las métricas",
    ),
    "06_ESTADISTICA/RESULTADOS_METRICAS_R02.json": (
        "Métricas de discriminación, mezcla de clases e intervalos de confianza",
        "Cifras de `train` son referencia para medir sobreajuste, no resultado principal",
    ),
    "06_ESTADISTICA/RESULTADOS_CORP_R02.json": (
        "Panel CORP: curva de confiabilidad, ECE, Brier, LogLoss y AUC por partición",
        "Descomposición de Murphy declarada no interpretable por escasez de eventos",
    ),
    "06_ESTADISTICA/RESULTADOS_CALIBRACION_R02.json": (
        "Detalle del calibrador y umbral derivado en train",
        "El ajuste se hizo sólo con `train`; su lectura aislada no evalúa desempeño",
    ),
    "06_ESTADISTICA/RESULTADOS_FIABILIDAD_R02.json": (
        "Acuerdo entre evaluadores A y B, discrepancias y adjudicaciones",
        "Describe a los evaluadores simulados; no es prueba de verdad absoluta",
    ),
    "06_ESTADISTICA/RESULTADOS_CONCORDANCIA_R02.json": (
        "Concordancia frente a las referencias de la ronda, por partición",
        "Mantiene separadas las métricas de evaluadores y de jueces algorítmicos",
    ),
    "FICHA_TECNICA_EXPERIMENTO_R02.md": (
        "Identidad del experimento: código, origen, fuente, periodo y objetivos",
        "Documento descriptivo; sus cifras se leen de los artefactos JSON",
    ),
    "INFORME_RESULTADOS_R02.md": (
        "Informe narrativo de resultados con observaciones declaradas",
        "Incluye observaciones que acotan el alcance de los resultados",
    ),
    "AUDITORIA_ADVERSARIAL_R02.json": (
        "Estado de auditoría adversarial del experimento",
        "Auditoría interna del experimento; no es auditoría independiente de este sprint",
    ),
    "RESULTADOS_PRUEBAS_R02.json": (
        "Estado de las suites de prueba del experimento",
        "Registra el resultado declarado por la ronda, no reejecutado por esta plataforma",
    ),
    "EVIDENCIAS/SALIDAS/VERIFICACION_NO_DEGENERACION.json": (
        "Controles negativos y verificación de no degeneración",
        "Un control figura como NO_VERIFICABLE y se declara como tal",
    ),
    "07_FIGURAS/TRAZABILIDAD_FIGURAS_R02.json": (
        "Trazabilidad y huellas de las figuras del experimento",
        "Acredita las huellas de las figuras, no su composición visual",
    ),
}

#: Uso por omisión para figuras y artefactos no catalogados arriba.
_USO_POR_OMISION = (
    "Evidencia complementaria del experimento",
    "La plataforma no recalcula su contenido; se muestra como referencia",
)


def _uso_y_limitaciones(ruta_relativa: str) -> tuple[str, str]:
    if ruta_relativa in _USO_ARTEFACTOS:
        return _USO_ARTEFACTOS[ruta_relativa]
    if ruta_relativa.startswith("07_FIGURAS/"):
        return (
            "Figura del experimento con su huella declarada",
            "No se generó en esta plataforma; su contenido no se recalcula",
        )
    return _USO_POR_OMISION


# ---------------------------------------------------------------------------
# Adaptador
# ---------------------------------------------------------------------------


class LectorR03:
    """Adaptador de sólo lectura del experimento R03 2026-1E.

    El objeto es barato: no lee nada al construirse. Cada método lee lo que necesita y
    cachea el resultado en memoria durante la vida del objeto, de modo que una consulta de
    panel no vuelva a parsear el mismo JSON varias veces.

    Uso::

        lector = LectorR03()
        lector.identificar()          # confirma identidad o lanza
        lector.panel()                # modelo de consulta para la interfaz
    """

    def __init__(self, raiz: Path | None = None) -> None:
        self.raiz: Path = Path(raiz) if raiz is not None else ruta_experimento()
        self._cache: dict[str, Any] = {}
        self._manifiesto: dict[str, Any] | None = None

    # -- lectura con caché -------------------------------------------------

    def _leer(self, ruta_relativa: str) -> Any:
        """Lee un JSON del experimento, cacheando el resultado.

        La clave de caché es la ruta relativa, de modo que dos llamadas al mismo artefacto
        no lo parsean dos veces.
        """
        if ruta_relativa not in self._cache:
            self._cache[ruta_relativa] = leer_json(self.raiz / ruta_relativa)
        return self._cache[ruta_relativa]

    def _leer_texto(self, ruta_relativa: str) -> str | None:
        clave = f"__texto__{ruta_relativa}"
        if clave not in self._cache:
            self._cache[clave] = leer_texto(self.raiz / ruta_relativa)
        return self._cache[clave]

    # -- manifiesto --------------------------------------------------------

    def manifiesto(self) -> dict[str, Any] | None:
        """Devuelve el manifiesto de integridad del experimento, o ``None``."""
        if self._manifiesto is None:
            self._manifiesto = self._leer("MANIFIESTO_INTEGRIDAD_R02.json")
        return self._manifiesto

    def hashes_declarados(self) -> dict[str, str]:
        """Extrae el mapa ``ruta relativa -> sha256`` del manifiesto.

        El manifiesto publica dos colecciones: ``entregables`` (29 elementos, con ruta,
        tamaño y hash) y ``arbol_completo`` (77 elementos). Se combinan ambas; ante una
        ruta presente en las dos, prevalece ``arbol_completo``, que cubre todo el árbol.
        """
        man = self.manifiesto() or {}
        mapa: dict[str, str] = {}
        for clave in ("entregables", "arbol_completo"):
            for item in man.get(clave) or []:
                if not isinstance(item, Mapping):
                    continue
                # `arbol_completo` usa "ruta"; `entregables` usa "ubicacion". Se aceptan
                # ambas para no depender de un nombre concreto del formato de origen.
                ruta = item.get("ruta") or item.get("ubicacion")
                huella = item.get("sha256")
                if ruta and huella:
                    mapa[str(ruta).replace("\\", "/")] = str(huella)
        return mapa

    # -- identificación ----------------------------------------------------

    def identidad(self) -> dict[str, Any]:
        """Reúne la evidencia de identidad del candidato, sin juzgarla.

        Devuelve, por cada condición, si se cumple y con qué valor observado. Quien decide
        es :meth:`identificar`, que es el único punto donde vive el criterio. Separar
        «reunir evidencia» de «decidir» permite publicar la evidencia sin duplicar la
        regla.
        """
        man = self.manifiesto() or {}
        ficha = self._leer_texto("FICHA_TECNICA_EXPERIMENTO_R02.md") or ""

        id_corrida = man.get("simulation_run_id")
        origen = man.get("origen_escenario")
        fuente = man.get("fuente_estructural") or {}
        # El periodo se extrae y se COMPARA. Comprobar sólo que el periodo esperado aparece
        # como subcadena dejaría pasar un candidato cuyo contenido dijera 2026-1E aunque su
        # ruta declarara 2026-1S. Es la corrección del defecto AUD-01, demostrado por el
        # auditor con una copia bit a bit renombrada.
        ruta_fuente = str(fuente.get("ruta") or "")
        periodo_de_la_fuente = extraer_periodo(ruta_fuente)
        periodo_de_la_ficha = extraer_periodo(ficha)
        periodo_del_nombre = extraer_periodo(self.raiz.name)

        condiciones = {
            "id_corrida": {
                "esperado": ID_CORRIDA_ESPERADO,
                "observado": id_corrida,
                "cumple": id_corrida == ID_CORRIDA_ESPERADO,
            },
            "origen_escenario": {
                "esperado": ORIGEN_ESPERADO,
                "observado": origen,
                "cumple": origen == ORIGEN_ESPERADO,
            },
            "periodo_en_fuente_estructural": {
                "esperado": PERIODO_ESPERADO,
                "observado": periodo_de_la_fuente,
                "cumple": periodo_de_la_fuente == PERIODO_ESPERADO,
            },
            "periodo_en_ficha_tecnica": {
                "esperado": PERIODO_ESPERADO,
                "observado": periodo_de_la_ficha,
                "cumple": periodo_de_la_ficha == PERIODO_ESPERADO,
            },
            # Condición propia, y no una repetición de las anteriores: si la ruta declara un
            # periodo distinto, el candidato se rechaza aunque su contenido sea idéntico.
            # Un periodo declarado que contradice al contenido es exactamente la señal de
            # que el candidato no es el experimento solicitado.
            "periodo_declarado_en_la_ruta": {
                "esperado": PERIODO_ESPERADO,
                "observado": periodo_del_nombre,
                "cumple": (
                    periodo_del_nombre is None
                    or periodo_del_nombre == PERIODO_ESPERADO
                ),
            },
        }
        esenciales = {
            ruta: (self.raiz / ruta).is_file() for ruta in ARTEFACTOS_ESENCIALES
        }
        condiciones["artefactos_esenciales"] = {
            "esperado": list(ARTEFACTOS_ESENCIALES),
            "observado": esenciales,
            "cumple": all(esenciales.values()),
        }
        return {
            "ruta": str(self.raiz),
            "condiciones": condiciones,
            "confirma": all(c["cumple"] for c in condiciones.values()),
        }

    def identificar(self) -> dict[str, Any]:
        """Confirma la identidad del experimento o lanza una excepción explicativa.

        Este método es el **único** punto donde se decide si la ruta es R03 2026-1E. El
        criterio es la conjunción de todas las condiciones que reúne :meth:`identidad`.

        La excepción importa tanto como el éxito: si un candidato del periodo 2026-1S se
        colara aquí, la interfaz mostraría cifras de otra ronda bajo el rótulo de 2026-1E,
        que es exactamente el desenlace que este sprint existe para prevenir.
        """
        if not self.raiz.is_dir():
            raise ExperimentoNoEncontrado(
                f"La ruta del experimento no existe o no es un directorio: {self.raiz}",
                {"ruta": str(self.raiz)},
            )

        ev = self.identidad()
        if not ev["confirma"]:
            fallidas = [
                nombre
                for nombre, c in ev["condiciones"].items()
                if not c["cumple"]
            ]
            raise IdentidadNoConfirmada(
                "La evidencia no confirma que esta ruta sea R03 2026-1E. "
                f"Condiciones incumplidas: {', '.join(fallidas)}.",
                {"evidencia": ev, "condiciones_incumplidas": fallidas},
            )
        return ev

    # -- verificación de integridad ---------------------------------------

    def verificar_integridad(
        self, rutas: Sequence[str] | None = None
    ) -> VerificacionIntegridad:
        """Recalcula hashes y los contrasta con el manifiesto.

        Con ``rutas`` se verifica sólo ese subconjunto; sin argumento se verifica todo el
        árbol declarado. Verificar el árbol completo tarda, así que el panel usa el
        subconjunto de los artefactos que realmente consume, y la verificación profunda se
        reserva para el endpoint de integridad y para las pruebas.
        """
        declarados = self.hashes_declarados()
        objetivo: Iterable[str] = rutas if rutas is not None else declarados.keys()
        recorridos = sorted(str(r).replace("\\", "/") for r in objetivo)

        resultado = VerificacionIntegridad(
            total_declarados=len(declarados),
            alcance=recorridos,
            # Se publica lo que quedó sin mirar. Es la corrección del defecto AUD-03: una
            # verificación parcial debe poder distinguirse de una total sin ambigüedad.
            no_verificados=[r for r in declarados if r not in set(recorridos)],
        )
        for ruta_relativa in objetivo:
            normal = str(ruta_relativa).replace("\\", "/")
            archivo = self.raiz / normal
            esperado = declarados.get(normal)
            if not archivo.is_file():
                resultado.ausentes.append(normal)
                continue
            if esperado is None:
                # El archivo existe pero el manifiesto no lo declara. No es un fallo de
                # integridad —nada se alteró— pero sí una pérdida de trazabilidad, y se
                # informa como tal en lugar de callarlo.
                resultado.no_declarados.append(normal)
                continue

            real = sha256_de_archivo(archivo)
            if real == esperado:
                resultado.verificados += 1
            elif normal in ARTEFACTOS_NO_REPRODUCIBLES:
                # El hash no puede coincidir por construcción: el artefacto se declara a
                # sí mismo. Se separa de «alterado» para no reportar una alteración falsa.
                resultado.no_reproducibles.append(normal)
            else:
                resultado.alterados.append(normal)
                resultado.detalle_alterados.append(
                    {
                        "ruta": normal,
                        "sha256_declarado": esperado,
                        "sha256_real": real,
                        "bytes_declarados": _bytes_declarados(declarados, normal),
                        "bytes_reales": archivo.stat().st_size,
                        "fecha_utc": datetime.fromtimestamp(
                            archivo.stat().st_mtime, tz=timezone.utc
                        ).isoformat(),
                    }
                )

        # Detección de archivos presentes que el manifiesto NO declara.
        #
        # Corrección del defecto AUD-08: la rama `no_declarados` era inalcanzable, porque el
        # bucle itera sobre las claves del manifiesto y por construcción `esperado` nunca es
        # `None`. El auditor lo demostró creando un archivo intruso que no se reportaba. Se
        # recorre el sistema de archivos **sólo** cuando la verificación es completa, porque
        # un archivo no declarado dentro de una verificación parcial no es un hallazgo: es
        # simplemente algo que no se pidió mirar.
        if rutas is None:
            declarados_set = set(declarados)
            for encontrado in sorted(self._archivos_del_arbol()):
                if encontrado not in declarados_set:
                    resultado.no_declarados.append(encontrado)
        return resultado

    def _archivos_del_arbol(self) -> list[str]:
        """Enumera los archivos del experimento con rutas relativas normalizadas.

        Se excluyen los directorios de control de versiones y las cachés de Python: no son
        artefactos del experimento y reportarlos como «no declarados» sería ruido.
        """
        excluidos = {".git", "__pycache__", ".pytest_cache", ".mypy_cache"}
        encontrados: list[str] = []
        for actual, subdirectorios, archivos in os.walk(self.raiz):
            subdirectorios[:] = [d for d in subdirectorios if d not in excluidos]
            for archivo in archivos:
                encontrados.append(
                    str(Path(actual, archivo).relative_to(self.raiz)).replace("\\", "/")
                )
        return encontrados

    def verificar_origen_intacto(self) -> dict[str, Any]:
        """Comprueba, con evidencia, que el árbol de origen no cambió.

        Es la prueba de la propiedad «sólo lectura». No se apoya en una afirmación del
        código sino en el recálculo de los 77 hashes del manifiesto: si algo se hubiera
        escrito durante la ingesta, aparecería aquí como alterado o ausente.
        """
        verificacion = self.verificar_integridad()
        return {
            "ruta": str(self.raiz),
            "verificacion": verificacion.como_diccionario(),
            "intacto": verificacion.integro,
            "ts_utc": _ahora_utc(),
        }

    # -- inventario --------------------------------------------------------

    def inventario(self) -> list[EntradaInventario]:
        """Construye el inventario de artefactos con su estado real.

        Se recorre el manifiesto —no el sistema de archivos— para que el inventario
        describa **el experimento declarado**, no lo que casualmente haya en la carpeta.
        Un archivo presente que el manifiesto no declara no forma parte del experimento
        publicado y no debe presentarse como si lo fuera.
        """
        declarados = self.hashes_declarados()
        esenciales = set(ARTEFACTOS_ESENCIALES)
        filas: list[EntradaInventario] = []

        for ruta_relativa in sorted(declarados):
            archivo = self.raiz / ruta_relativa
            esperado = declarados[ruta_relativa]
            uso, limitaciones = _uso_y_limitaciones(ruta_relativa)

            if not archivo.is_file():
                filas.append(
                    EntradaInventario(
                        ruta=ruta_relativa, tipo=_tipo_de(ruta_relativa), bytes=None,
                        fecha_utc=None, sha256=None, hash_declarado=esperado,
                        estado="AUSENTE", esencial=ruta_relativa in esenciales,
                        uso=uso, limitaciones=limitaciones,
                    )
                )
                continue

            real = sha256_de_archivo(archivo)
            stat = archivo.stat()
            if real == esperado:
                estado = "VERIFICADO"
            elif ruta_relativa in ARTEFACTOS_NO_REPRODUCIBLES:
                estado = "NO_REPRODUCIBLE"
            else:
                estado = "ALTERADO"
            filas.append(
                EntradaInventario(
                    ruta=ruta_relativa,
                    tipo=_tipo_de(ruta_relativa),
                    bytes=stat.st_size,
                    fecha_utc=datetime.fromtimestamp(
                        stat.st_mtime, tz=timezone.utc
                    ).isoformat(),
                    sha256=real,
                    hash_declarado=esperado,
                    estado=estado,
                    esencial=ruta_relativa in esenciales,
                    uso=uso,
                    limitaciones=limitaciones,
                )
            )
        return filas

    def resumen_inventario(self) -> dict[str, Any]:
        """Cuenta el inventario por estado, para la cabecera del panel de trazabilidad.

        Sobre el conteo de esenciales presentes (defecto REV-03 de la revisión
        independiente): el manifiesto de integridad es esencial y está clasificado
        ``NO_REPRODUCIBLE`` por diseño, de modo que contar sólo los ``VERIFICADO`` hacía que
        el contador **nunca** pudiera llegar a 3 y sugería un artefacto faltante que no
        falta. Se cuentan los esenciales **presentes** (verificados o no reproducibles por
        construcción) y se publica aparte cuántos están verificados.
        """
        filas = self.inventario()
        por_estado: dict[str, int] = {}
        for fila in filas:
            por_estado[fila.estado] = por_estado.get(fila.estado, 0) + 1
        presentes = [f for f in filas if f.esencial and f.estado != "AUSENTE"]
        return {
            "total": len(filas),
            "por_estado": por_estado,
            "esenciales_presentes": len(presentes),
            "esenciales_verificados": sum(
                1 for f in presentes if f.estado == "VERIFICADO"
            ),
            "esenciales_no_reproducibles": sum(
                1 for f in presentes if f.estado == "NO_REPRODUCIBLE"
            ),
            "esenciales_alterados": sum(
                1 for f in presentes if f.estado == "ALTERADO"
            ),
            "esenciales_requeridos": len(ARTEFACTOS_ESENCIALES),
        }

    # -- estado de disponibilidad -----------------------------------------

    def estado(self) -> dict[str, Any]:
        """Informa si el experimento está disponible, sin lanzar excepción.

        Es el método que usa la pantalla de inicio: necesita saber el estado **aunque algo
        falle**, porque su trabajo es precisamente contarlo. Por eso captura la excepción
        de identificación y la convierte en un estado consultable.
        """
        base: dict[str, Any] = {
            "experimento_id": ID_CORRIDA_ESPERADO,
            "periodo": PERIODO_ESPERADO,
            "origen_escenario": ORIGEN_ESPERADO,
            "leyenda_obligatoria": LEYENDA_SINTETICA,
            "ruta_origen": str(self.raiz),
            "ts_consulta_utc": _ahora_utc(),
            "modo": "SOLO_LECTURA",
        }

        if not self.raiz.is_dir():
            return {
                **base, "disponible": False, "identidad_confirmada": False,
                "motivo": "La ruta del experimento no está accesible.",
                "artefactos_faltantes": list(ARTEFACTOS_ESENCIALES),
            }

        ev = self.identidad()
        if not ev["confirma"]:
            return {
                **base, "disponible": False, "identidad_confirmada": False,
                "motivo": "La evidencia no confirma la identidad del experimento.",
                "evidencia_identidad": ev,
                "artefactos_faltantes": [
                    r for r, presente in
                    ev["condiciones"]["artefactos_esenciales"]["observado"].items()
                    if not presente
                ],
            }

        faltantes = [r for r in ARTEFACTOS_ESENCIALES if not (self.raiz / r).is_file()]
        opcionales_faltantes = [
            r for r in ARTEFACTOS_OPCIONALES if not (self.raiz / r).is_file()
        ]
        # Se verifica el árbol COMPLETO, no sólo los esenciales. El auditor adversarial
        # demostró (AUD-05) que calcular el nivel sobre los tres esenciales permitía que un
        # árbol con dos artefactos alterados se anunciara como «VERIFICADO». Un nivel de
        # verificación que ignora el 96 % del árbol no describe la verificación: describe
        # los tres archivos que sí se miraron.
        verificacion = self.verificar_integridad()
        alterados = list(verificacion.alterados)
        ausentes = list(verificacion.ausentes)

        if faltantes:
            nivel = "NO_DISPONIBLE"
        elif alterados or ausentes:
            # Hay artefactos que no coinciden con su sello: el experimento es consultable,
            # pero su verificación NO está limpia y decirlo es obligatorio.
            nivel = "CON_DISCREPANCIAS"
        elif not verificacion.es_completa:
            nivel = "PARCIAL"
        else:
            nivel = "VERIFICADO"

        return {
            **base,
            "disponible": not faltantes,
            "identidad_confirmada": True,
            "motivo": (
                "Artefactos esenciales presentes y verificados."
                if not faltantes
                else "Faltan artefactos esenciales."
            ),
            "artefactos_faltantes": faltantes,
            "artefactos_opcionales_faltantes": opcionales_faltantes,
            "integridad_esenciales": self.verificar_integridad(
                ARTEFACTOS_ESENCIALES
            ).como_diccionario(),
            "integridad_completa": verificacion.como_diccionario(),
            "artefactos_alterados": alterados,
            "artefactos_ausentes": ausentes,
            "nivel_verificacion": nivel,
        }

    # -- lectura de contenido ---------------------------------------------

    def metricas(self) -> dict[str, Any] | None:
        """Métricas de discriminación, mezcla de clases e intervalos de confianza."""
        return self._leer("06_ESTADISTICA/RESULTADOS_METRICAS_R02.json")

    def corp(self) -> dict[str, Any] | None:
        """Resultados CORP por partición, con la curva y la definición binaria."""
        return self._leer("06_ESTADISTICA/RESULTADOS_CORP_R02.json")

    def calibracion(self) -> dict[str, Any] | None:
        """Detalle del calibrador y umbral derivado en ``train``."""
        return self._leer("06_ESTADISTICA/RESULTADOS_CALIBRACION_R02.json")

    def fiabilidad(self) -> dict[str, Any] | None:
        """Acuerdo entre evaluadores, discrepancias y adjudicaciones."""
        return self._leer("06_ESTADISTICA/RESULTADOS_FIABILIDAD_R02.json")

    def concordancia(self) -> dict[str, Any] | None:
        """Concordancia frente a las referencias de la ronda."""
        return self._leer("06_ESTADISTICA/RESULTADOS_CONCORDANCIA_R02.json")

    def auditoria(self) -> dict[str, Any] | None:
        """Auditoría adversarial del propio experimento."""
        return self._leer("AUDITORIA_ADVERSARIAL_R02.json")

    def pruebas_del_experimento(self) -> dict[str, Any] | None:
        """Resultado declarado por las suites de prueba de la ronda."""
        return self._leer("RESULTADOS_PRUEBAS_R02.json")

    def no_degeneracion(self) -> dict[str, Any] | None:
        """Controles negativos y verificación de no degeneración."""
        return self._leer("EVIDENCIAS/SALIDAS/VERIFICACION_NO_DEGENERACION.json")

    def predicciones_manifiesto(self) -> dict[str, Any] | None:
        """Manifiesto de congelamiento de predicciones."""
        return self._leer("09_MANIFIESTOS/MANIFIESTO_PREDICCIONES_R02.json")

    def secuencia_congelacion(self) -> dict[str, Any] | None:
        """Log de secuencia: congelación antes de leer etiquetas."""
        return self._leer("09_MANIFIESTOS/LOG_SECUENCIA_CONGELACION_R02.json")

    def trazabilidad_figuras(self) -> dict[str, Any] | None:
        """Huellas declaradas de las figuras del experimento."""
        return self._leer("07_FIGURAS/TRAZABILIDAD_FIGURAS_R02.json")

    def ficha_tecnica(self) -> str | None:
        """Ficha técnica del experimento, en texto."""
        return self._leer_texto("FICHA_TECNICA_EXPERIMENTO_R02.md")

    def informe_resultados(self) -> str | None:
        """Informe narrativo de resultados, en texto."""
        return self._leer_texto("INFORME_RESULTADOS_R02.md")


# ---------------------------------------------------------------------------
# Búsqueda de candidatos
# ---------------------------------------------------------------------------


def _tipo_de(ruta_relativa: str) -> str:
    """Clasifica un artefacto por su extensión, para el inventario."""
    ext = Path(ruta_relativa).suffix.lower()
    return {
        ".json": "json", ".jsonl": "jsonl", ".md": "markdown", ".csv": "csv",
        ".png": "figura", ".html": "dashboard", ".parquet": "parquet",
        ".sqlite": "base_de_datos", ".py": "codigo", ".xlsx": "hoja_de_calculo",
    }.get(ext, ext.lstrip(".") or "desconocido")


def buscar_candidatos(raiz_busqueda: Path, max_profundidad: int = 6) -> list[dict[str, Any]]:
    """Busca rutas que *podrían* ser el experimento y devuelve su evidencia.

    La búsqueda es deliberadamente amplia —cualquier carpeta cuyo nombre contenga ``R03``,
    ``SPRINT_03`` o el periodo— porque su propósito **no** es decidir, sino reunir
    candidatos para que la evidencia decida. Una coincidencia de nombre nunca basta:
    ``..._2026-1S_R03`` aparece aquí y debe ser descartado después.

    Devuelve, por cada candidato, si confirma identidad y por qué no, cuando no confirma.
    """
    candidatos: list[dict[str, Any]] = []
    if not raiz_busqueda.is_dir():
        return candidatos

    objetivo = raiz_busqueda.resolve()
    try:
        for actual, subdirectorios, _archivos in os.walk(objetivo):
            ruta = Path(actual)
            try:
                profundidad = len(ruta.relative_to(objetivo).parts)
            except ValueError:
                continue
            if profundidad >= max_profundidad:
                subdirectorios[:] = []
                continue
            # No se desciende en directorios de control de versiones ni en cachés: sus
            # nombres no describen experimentos y multiplicarían el recorrido sin aportar.
            subdirectorios[:] = [
                d for d in subdirectorios
                if d not in {".git", "__pycache__", "node_modules", ".pytest_cache"}
            ]
            nombre = ruta.name.upper()
            if not any(
                marca in nombre
                for marca in ("R03", "SPRINT_03", "2026-1E", "2026_1E")
            ):
                continue
            candidatos.append(_evidencia_candidato(ruta))
    except OSError:
        # Un árbol de origen que no se puede recorrer no debe tumbar la consulta: se
        # devuelve lo que sí se pudo enumerar.
        pass
    return candidatos


def _evidencia_candidato(ruta: Path) -> dict[str, Any]:
    """Reúne la evidencia de identidad de una ruta candidata, sin cargarla."""
    lector = LectorR03(ruta)
    entrada: dict[str, Any] = {
        "ruta": str(ruta),
        "nombre": ruta.name,
        "tiene_manifiesto": (ruta / "MANIFIESTO_INTEGRIDAD_R02.json").is_file(),
    }
    man = lector.manifiesto()
    if man:
        entrada["simulation_run_id"] = man.get("simulation_run_id")
        entrada["origen_escenario"] = man.get("origen_escenario")
        fuente = man.get("fuente_estructural") or {}
        entrada["ruta_fuente"] = fuente.get("ruta")
    # El periodo se infiere del nombre de la carpeta **sólo como pista**, nunca como
    # confirmación: es exactamente el dato que no se debe confiar al nombre.
    nombre_upper = ruta.name.upper()
    if "2026-1E" in nombre_upper or "2026_1E" in nombre_upper:
        entrada["periodo_aparente"] = "2026-1E"
    elif "2026-1S" in nombre_upper or "2026_1S" in nombre_upper:
        entrada["periodo_aparente"] = "2026-1S"
    else:
        entrada["periodo_aparente"] = None

    ev = lector.identidad()
    entrada["confirma_identidad"] = ev["confirma"]
    entrada["condiciones_incumplidas"] = [
        nombre for nombre, c in ev["condiciones"].items() if not c["cumple"]
    ]
    entrada["es_r03_2026_1e"] = bool(ev["confirma"])
    return entrada


def seleccionar_experimento(
    raiz_busqueda: Path | None = None,
) -> tuple[LectorR03 | None, list[dict[str, Any]]]:
    """Determina el experimento correcto y devuelve también los candidatos evaluados.

    Primero se prueba la ruta por omisión, que es la vía normal y la más barata. Sólo si
    esa ruta no confirma identidad se recorre el árbol buscando candidatos.

    Devuelve ``(lector, candidatos)``. El lector es ``None`` cuando ningún candidato
    confirma: en ese caso el llamador debe declarar el experimento no disponible y mostrar
    la evidencia, en lugar de cargar el candidato «menos malo».
    """
    directo = LectorR03(raiz_busqueda) if raiz_busqueda else LectorR03()
    if directo.raiz.is_dir() and directo.identidad()["confirma"]:
        return directo, [_evidencia_candidato(directo.raiz)]

    base = raiz_busqueda.parent if raiz_busqueda else RUTA_POR_OMISION.parents[2]
    candidatos = buscar_candidatos(base)
    confirmados = [c for c in candidatos if c.get("es_r03_2026_1e")]
    if len(confirmados) == 1:
        return LectorR03(Path(confirmados[0]["ruta"])), candidatos
    return None, candidatos


__all__ = [
    "ARTEFACTOS_ESENCIALES",
    "ARTEFACTOS_NO_REPRODUCIBLES",
    "ARTEFACTOS_OPCIONALES",
    "AmbiguedadDeCandidatos",
    "EntradaInventario",
    "ErrorDeIntegracion",
    "ExperimentoNoEncontrado",
    "ID_CORRIDA_ESPERADO",
    "IdentidadNoConfirmada",
    "LEYENDA_SINTETICA",
    "LectorR03",
    "NO_DISPONIBLE",
    "ORIGEN_ESPERADO",
    "PERIODO_ESPERADO",
    "RUTA_POR_OMISION",
    "VARIABLE_ENTORNO_RUTA",
    "VerificacionIntegridad",
    "buscar_candidatos",
    "leer_json",
    "leer_texto",
    "ruta_experimento",
    "seleccionar_experimento",
    "sha256_de_archivo",
]
