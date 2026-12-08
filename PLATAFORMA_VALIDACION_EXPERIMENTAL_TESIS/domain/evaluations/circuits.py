"""Circuitos de evaluación humana y agéntica (MOD-07, MOD-08).

Requisitos que este módulo hace cumplir:

* **RF-055** a **RF-067** — protocolos humanos, ceguera, adjudicación y registro
  inmutable.
* **RF-068** a **RF-077** — ejecución agéntica, trazabilidad y prohibición de
  usar la referencia como entrada de predicción.
* Regla 6: **no se declara validación humana cuando hay cero evaluadores reales**.
* Regla 8: el agente evaluador no conoce una referencia que debe permanecer ciega.

Distinción explícita y obligatoria de seis naturalezas de evaluación, que la
sección 6.7 exige y que impide confundir una simulación con una persona:

``humano_real`` · ``humano_simulado`` · ``agentico`` · ``sintetico`` ·
``referencia_humana_adjudicada`` · ``institucional_verificado``
"""

from __future__ import annotations

import datetime as _dt
import hashlib
import uuid
from dataclasses import dataclass, field
from typing import Any, Literal, Sequence

#: Naturalezas de evaluación. Mezclarlas es un defecto grave.
TiposEvaluador = Literal[
    "humano_real",
    "humano_simulado",
    "agentico",
    "sintetico",
    "referencia_humana_adjudicada",
    "institucional_verificado",
]

TIPOS_EVALUADOR: tuple[str, ...] = (
    "humano_real", "humano_simulado", "agentico", "sintetico",
    "referencia_humana_adjudicada", "institucional_verificado",
)

#: Etiqueta reservada para bancos sintéticos. Nunca debe confundirse con la
#: verificación institucional real.
CATEGORIA_SINTETICA = "SINTETICO_NO_INSTITUCIONAL"

#: La quinta categoría exige evidencia de uso real y autoridad competente.
CATEGORIA_INSTITUCIONALIZADO_VERIFICADO = "INSTITUCIONALIZADO_VERIFICADO"


class ViolacionDeProtocolo(Exception):
    """Se lanzó una operación que el protocolo prohíbe."""

    def __init__(self, mensaje: str, detalles: dict[str, Any] | None = None) -> None:
        super().__init__(mensaje)
        self.detalles = detalles or {}


def _ahora() -> _dt.datetime:
    return _dt.datetime.now(_dt.timezone.utc)


def _nuevo_id(prefijo: str) -> str:
    return f"{prefijo}-{uuid.uuid4().hex[:16]}"


# ---------------------------------------------------------------------------
# Evaluación humana (RF-055..RF-067)
# ---------------------------------------------------------------------------


@dataclass
class Voto:
    """Un juicio humano con su justificación y su trazabilidad."""

    evaluacion_id: str
    unidad_id: str
    evaluador_id: str
    rol: str  # A | B | C
    categoria: str | None
    justificacion: str = ""
    confianza_declarada: float | None = None
    evidencias_citadas: list[str] = field(default_factory=list)
    es_abstencion: bool = False
    estado_verificacion: str = "VERIFICABLE"  # VERIFICABLE | NO_VERIFICABLE
    protocolo: str = ""
    version_instrumento: str = ""
    ambito: str = "benchmark"  # benchmark | prueba_tecnica
    creado_en: _dt.datetime = field(default_factory=_ahora)

    def __post_init__(self) -> None:
        if self.rol not in ("A", "B", "C"):
            raise ViolacionDeProtocolo(f"Rol de evaluador inválido: {self.rol!r}")
        if self.confianza_declarada is not None and not (
            0.0 <= self.confianza_declarada <= 1.0
        ):
            raise ViolacionDeProtocolo(
                "La confianza declarada debe estar en [0, 1]"
            )
        # RF-065: una abstención o un NO_VERIFICABLE NO se convierte
        # automáticamente en categoría positiva ni negativa.
        if self.es_abstencion and self.categoria is not None:
            raise ViolacionDeProtocolo(
                "Una abstención no puede llevar categoría asignada. Registre la "
                "abstención sin categoría en lugar de forzar un juicio."
            )
        if self.estado_verificacion == "NO_VERIFICABLE" and self.categoria is not None:
            raise ViolacionDeProtocolo(
                "Un registro NO_VERIFICABLE no puede llevar categoría: se "
                "convertiría en un juicio que no se sostiene."
            )
        # La quinta categoría exige evidencia verificable de uso real y autoridad
        # competente. La comprobación vive en la ENTIDAD y no en el circuito:
        # de lo contrario, construir un `Voto` por otra vía —como hace la capa
        # de servicio— eludiría la regla. Ese defecto se detectó al conectar el
        # endpoint de votos y está documentado en CHANGELOG.
        if self.categoria == CATEGORIA_INSTITUCIONALIZADO_VERIFICADO:
            if not self.evidencias_citadas:
                raise ViolacionDeProtocolo(
                    f"La categoría {CATEGORIA_INSTITUCIONALIZADO_VERIFICADO} "
                    "exige evidencia verificable de uso real y autoridad "
                    "competente. No puede asignarse sólo porque el contenido "
                    "parezca institucionalizable."
                )

    def como_diccionario(self) -> dict[str, Any]:
        return {
            "evaluacion_id": self.evaluacion_id,
            "unidad_id": self.unidad_id,
            "evaluador_id": self.evaluador_id,
            "rol": self.rol,
            "categoria": self.categoria,
            "justificacion": self.justificacion,
            "confianza_declarada": self.confianza_declarada,
            "evidencias_citadas": list(self.evidencias_citadas),
            "es_abstencion": self.es_abstencion,
            "estado_verificacion": self.estado_verificacion,
            "protocolo": self.protocolo,
            "version_instrumento": self.version_instrumento,
            "ambito": self.ambito,
            "creado_en": self.creado_en.isoformat(),
        }


@dataclass
class Evaluador:
    """Un evaluador real o simulado, con su naturaleza explícita."""

    evaluador_id: str
    tipo: str
    rol: str = "A"
    nombre_seudonimo: str = ""
    activo: bool = True

    def __post_init__(self) -> None:
        if self.tipo not in TIPOS_EVALUADOR:
            raise ViolacionDeProtocolo(
                f"Tipo de evaluador desconocido {self.tipo!r}. Válidos: "
                f"{TIPOS_EVALUADOR}"
            )

    @property
    def es_humano_real(self) -> bool:
        return self.tipo == "humano_real"


@dataclass
class ResultadoAdjudicacion:
    adjudicacion_id: str
    unidad_id: str
    evaluador_id: str
    categoria: str | None
    justificacion: str
    votos_previos: list[str] = field(default_factory=list)
    regla_aplicada: str = ""
    creado_en: _dt.datetime = field(default_factory=_ahora)

    def como_diccionario(self) -> dict[str, Any]:
        return {
            "adjudicacion_id": self.adjudicacion_id,
            "unidad_id": self.unidad_id,
            "evaluador_id": self.evaluador_id,
            "categoria": self.categoria,
            "justificacion": self.justificacion,
            "votos_previos": list(self.votos_previos),
            "regla_aplicada": self.regla_aplicada,
            "creado_en": self.creado_en.isoformat(),
        }


class CircuitoHumano:
    """Gestiona votos A/B independientes y adjudicación C.

    Invariantes que el circuito impone:

    1. El adjudicador **no puede intervenir antes** de que existan los votos
       independientes (RF-062).
    2. Un evaluador no puede votar dos veces la misma unidad.
    3. Los votos son inmutables una vez registrados (RF-063, RF-067).
    4. La adjudicación exige discrepancia previa salvo declaración explícita.
    """

    def __init__(self) -> None:
        self._evaluadores: dict[str, Evaluador] = {}
        self._votos: list[Voto] = []
        self._adjudicaciones: list[ResultadoAdjudicacion] = []
        self._revision_privacidad: dict[str, Any] = {}

    # -- registro ----------------------------------------------------------

    def registrar_evaluador(self, evaluador: Evaluador) -> None:
        self._evaluadores[evaluador.evaluador_id] = evaluador

    @property
    def votos(self) -> tuple[Voto, ...]:
        return tuple(self._votos)

    @property
    def adjudicaciones(self) -> tuple[ResultadoAdjudicacion, ...]:
        return tuple(self._adjudicaciones)

    def n_humanos_reales(self) -> int:
        return sum(1 for e in self._evaluadores.values() if e.es_humano_real)

    # -- votación ----------------------------------------------------------

    def registrar_voto(self, voto: Voto) -> Voto:
        if voto.evaluador_id not in self._evaluadores:
            raise ViolacionDeProtocolo(
                f"El evaluador {voto.evaluador_id!r} no está registrado. "
                "No se aceptan evaluadores anónimos ni inventados."
            )
        evaluador = self._evaluadores[voto.evaluador_id]
        if not evaluador.activo:
            raise ViolacionDeProtocolo(
                f"El evaluador {voto.evaluador_id!r} está inactivo."
            )

        # Un evaluador humano real no puede suplantar otro rol.
        previos = [
            v for v in self._votos
            if v.unidad_id == voto.unidad_id and v.evaluador_id == voto.evaluador_id
        ]
        if previos:
            raise ViolacionDeProtocolo(
                f"El evaluador {voto.evaluador_id!r} ya emitió un voto para la "
                f"unidad {voto.unidad_id!r}. Los votos son inmutables: registre "
                "una corrección como un evento nuevo, no sobrescriba."
            )

        # La categoría institucionalizada verificada exige evidencia de uso real.
        if voto.categoria == CATEGORIA_INSTITUCIONALIZADO_VERIFICADO:
            if not voto.evidencias_citadas:
                raise ViolacionDeProtocolo(
                    f"La categoría {CATEGORIA_INSTITUCIONALIZADO_VERIFICADO} "
                    "exige evidencia verificable de uso real y autoridad "
                    "competente. No puede asignarse sólo porque el contenido "
                    "parezca institucionalizable."
                )
        self._votos.append(voto)
        return voto

    # -- discrepancias y adjudicación --------------------------------------

    def votos_de(self, unidad_id: str) -> list[Voto]:
        return [v for v in self._votos if v.unidad_id == unidad_id]

    def hay_discrepancia(self, unidad_id: str) -> bool:
        """Compara A y B. Una abstención o un NO_VERIFICABLE cuenta como discrepancia.

        No se fuerza coincidencia: si falta un voto o uno es una abstención, no
        puede declararse acuerdo.
        """
        votos = self.votos_de(unidad_id)
        va = [v for v in votos if v.rol == "A"]
        vb = [v for v in votos if v.rol == "B"]
        if not va or not vb:
            return True  # falta un voto: no hay acuerdo que declarar
        a, b = va[0], vb[0]
        if a.es_abstencion or b.es_abstencion:
            return True
        if a.estado_verificacion == "NO_VERIFICABLE" or \
                b.estado_verificacion == "NO_VERIFICABLE":
            return True
        return a.categoria != b.categoria

    def adjudicar(
        self,
        *,
        unidad_id: str,
        evaluador_id: str,
        categoria: str | None,
        justificacion: str,
        regla_aplicada: str = "",
        forzar_sin_discrepancia: bool = False,
        ambito: str = "benchmark",
    ) -> ResultadoAdjudicacion:
        """Registra la adjudicación de C.

        RF-062: el adjudicador sólo interviene cuando se cumplen las
        condiciones establecidas. Por defecto, la condición es que exista
        discrepancia **y** que existan ambos votos independientes.
        """
        votos = self.votos_de(unidad_id)
        roles = {v.rol for v in votos}
        if "A" not in roles or "B" not in roles:
            raise ViolacionDeProtocolo(
                "El adjudicador no puede intervenir antes de que existan los "
                f"votos independientes A y B. Votos presentes: {sorted(roles)}."
            )
        if not self.hay_discrepancia(unidad_id) and not forzar_sin_discrepancia:
            raise ViolacionDeProtocolo(
                "No hay discrepancia entre A y B. Invocar al adjudicador sin "
                "discrepancia requiere declararlo explícitamente."
            )
        # Detección de adjudicaciones duplicadas (RF: control adversarial F).
        previas = [a for a in self._adjudicaciones if a.unidad_id == unidad_id]
        if previas and ambito == "benchmark":
            raise ViolacionDeProtocolo(
                f"Ya existe una adjudicación para la unidad {unidad_id!r}. Las "
                "adjudicaciones son inmutables; registre una corrección como "
                "evento nuevo."
            )
        adjudicacion = ResultadoAdjudicacion(
            adjudicacion_id=_nuevo_id("ADJ"),
            unidad_id=unidad_id,
            evaluador_id=evaluador_id,
            categoria=categoria,
            justificacion=justificacion,
            votos_previos=[v.evaluacion_id for v in votos],
            regla_aplicada=regla_aplicada,
        )
        self._adjudicaciones.append(adjudicacion)
        return adjudicacion

    # -- referencia --------------------------------------------------------

    def referencia_adjudicada(self, unidad_id: str) -> tuple[str | None, str]:
        """Devuelve la categoría de referencia y su origen.

        Origen posible: ``adjudicacion``, ``acuerdo_A_B``, ``voto_unico`` o
        ``sin_referencia``. El origen viaja con el valor para que nadie confunda
        un acuerdo con una adjudicación.
        """
        adjudicaciones = [a for a in self._adjudicaciones if a.unidad_id == unidad_id]
        if adjudicaciones:
            return adjudicaciones[-1].categoria, "adjudicacion"
        votos = self.votos_de(unidad_id)
        va = [v for v in votos if v.rol == "A" and not v.es_abstencion]
        vb = [v for v in votos if v.rol == "B" and not v.es_abstencion]
        if va and vb and va[0].categoria == vb[0].categoria:
            return va[0].categoria, "acuerdo_A_B"
        if len(va) == 1 and not vb:
            return va[0].categoria, "voto_unico"
        return None, "sin_referencia"

    # -- declaración de validación humana ----------------------------------

    def puede_declarar_validacion_humana(self) -> dict[str, Any]:
        """Regla 6: sin evaluadores humanos reales no hay validación humana.

        No importa cuántos votos haya: si los votos provienen de evaluadores
        simulados, la validación humana sigue siendo inexistente.
        """
        n_reales = self.n_humanos_reales()
        votos_reales = sum(
            1 for v in self._votos
            if self._evaluadores.get(v.evaluador_id, Evaluador("x", "sintetico"))
            .es_humano_real
        )
        permitido = n_reales > 0 and votos_reales > 0
        return {
            "permitido": permitido,
            "n_evaluadores_humanos_reales": n_reales,
            "n_votos_de_humanos_reales": votos_reales,
            "n_votos_totales": len(self._votos),
            "motivo": (
                None if permitido
                else (
                    "No existe validación humana: hay "
                    f"{n_reales} evaluadores humanos reales y {votos_reales} "
                    "votos de personas reales. Los votos simulados NO cuentan "
                    "como validación humana."
                )
            ),
            "advertencia": (
                "Los evaluadores de tipo humano_simulado producen votos que "
                "nunca deben presentarse como evaluación humana."
                if any(
                    e.tipo == "humano_simulado" for e in self._evaluadores.values()
                )
                else None
            ),
        }


# ---------------------------------------------------------------------------
# Circuito agéntico (RF-068..RF-077)
# ---------------------------------------------------------------------------


@dataclass
class ResultadoFase:
    fase_id: str
    agente_id: str
    senal: float | None
    categoria_sugerida: str | None = None
    justificacion: str = ""
    herramientas_usadas: list[str] = field(default_factory=list)
    error: str | None = None
    tiempo_segundos: float = 0.0
    tokens: int = 0

    def como_diccionario(self) -> dict[str, Any]:
        return {
            "fase_id": self.fase_id,
            "agente_id": self.agente_id,
            "senal": self.senal,
            "categoria_sugerida": self.categoria_sugerida,
            "justificacion": self.justificacion,
            "herramientas_usadas": list(self.herramientas_usadas),
            "error": self.error,
            "tiempo_segundos": self.tiempo_segundos,
            "tokens": self.tokens,
        }


@dataclass
class ResultadoAgentico:
    """Resultado de una ejecución agéntica (RF-068..RF-075)."""

    run_id: str
    unidad_id: str
    flujo: str
    fases: list[ResultadoFase] = field(default_factory=list)
    p_raw: float | None = None
    p_declarada: float | None = None
    categoria_predicha: str | None = None
    entradas_registradas: dict[str, Any] = field(default_factory=dict)
    versiones_usadas: dict[str, Any] = field(default_factory=dict)
    error: str | None = None
    creado_en: _dt.datetime = field(default_factory=_ahora)

    def como_diccionario(self) -> dict[str, Any]:
        return {
            "run_id": self.run_id,
            "unidad_id": self.unidad_id,
            "flujo": self.flujo,
            "fases": [f.como_diccionario() for f in self.fases],
            "p_raw": self.p_raw,
            "p_declarada": self.p_declarada,
            "categoria_predicha": self.categoria_predicha,
            "entradas_registradas": dict(self.entradas_registradas),
            "versiones_usadas": dict(self.versiones_usadas),
            "error": self.error,
            "creado_en": self.creado_en.isoformat(),
        }


#: Campos que un agente evaluador NUNCA debe recibir como entrada.
CAMPOS_PROHIBIDOS_AL_AGENTE: tuple[str, ...] = (
    "categoria_referencia",
    "voto_a",
    "voto_b",
    "voto_c",
    "adjudicacion",
    "verdad_referencia",
)


def verificar_entradas_agente(datos: dict[str, Any]) -> dict[str, Any]:
    """Comprueba que no se filtre la referencia a la entrada de un agente.

    Motivo: **RF-076** prohíbe usar la etiqueta de referencia o los votos
    humanos como entrada de predicción, salvo autorización expresa del
    protocolo. La regla 8 lo prohíbe de forma absoluta cuando la referencia
    debe permanecer ciega.

    En el proyecto de origen, ``ADV-R03-04`` documentó un «oráculo» que leía la
    misma columna que el predictor: circularidad pura.
    """
    filtrados = sorted(set(datos) & set(CAMPOS_PROHIBIDOS_AL_AGENTE))
    return {
        "limpio": not filtrados,
        "campos_filtrados": filtrados,
        "veredicto": "PASA" if not filtrados else "NO_CUMPLE",
        "motivo": (
            None if not filtrados
            else (
                f"La entrada del agente contiene campos prohibidos: {filtrados}. "
                "Esto produciría circularidad: el agente reproduciría la "
                "referencia sin discernir."
            )
        ),
    }


class CircuitoAgentico:
    """Ejecuta y registra evaluaciones agénticas con trazabilidad completa."""

    def __init__(self, run_id: str, flujo: str, *, semilla: int = 0) -> None:
        self.run_id = run_id
        self.flujo = flujo
        self.semilla = semilla
        self._resultados: list[ResultadoAgentico] = []
        self._versiones: dict[str, Any] = {}

    @property
    def resultados(self) -> tuple[ResultadoAgentico, ...]:
        return tuple(self._resultados)

    def registrar_versiones(self, versiones: dict[str, Any]) -> None:
        """RF-027: registra versión de modelo, prompt, skill y herramienta."""
        self._versiones = dict(versiones)

    def ejecutar_unidad(
        self,
        *,
        unidad_id: str,
        entradas: dict[str, Any],
        fases: Sequence[ResultadoFase],
        agregador: Any | None = None,
        categorizador: Any | None = None,
    ) -> ResultadoAgentico:
        """Ejecuta una unidad y devuelve el resultado con su trazabilidad.

        Se verifica primero que las entradas no contengan campos prohibidos. Si
        los contienen, **no se ejecuta**: es mejor no producir un resultado que
        producir uno circular.
        """
        verificacion = verificar_entradas_agente(entradas)
        if not verificacion["limpio"]:
            resultado = ResultadoAgentico(
                run_id=self.run_id, unidad_id=unidad_id, flujo=self.flujo,
                error=verificacion["motivo"],
                entradas_registradas={"RECHAZADO": verificacion["campos_filtrados"]},
                versiones_usadas=dict(self._versiones),
            )
            self._resultados.append(resultado)
            return resultado

        resultado = ResultadoAgentico(
            run_id=self.run_id, unidad_id=unidad_id, flujo=self.flujo,
            fases=list(fases), entradas_registradas=dict(entradas),
            versiones_usadas=dict(self._versiones),
        )
        senales = [f.senal for f in fases if f.senal is not None]
        errores = [f.error for f in fases if f.error]
        if errores:
            resultado.error = "; ".join(str(e) for e in errores)

        if senales and agregador is not None:
            try:
                resultado.p_raw = float(agregador(senales))
            except Exception as exc:  # noqa: BLE001
                resultado.error = f"Fallo en la agregación: {exc}"
        elif senales:
            resultado.p_raw = sum(senales) / len(senales)

        if resultado.p_raw is not None and categorizador is not None:
            resultado.categoria_predicha = categorizador(resultado.p_raw)

        self._resultados.append(resultado)
        return resultado

    def resumen(self) -> dict[str, Any]:
        con_error = [r for r in self._resultados if r.error]
        tiempos = [f.tiempo_segundos for r in self._resultados for f in r.fases]
        tokens = [f.tokens for r in self._resultados for f in r.fases]
        return {
            "run_id": self.run_id,
            "flujo": self.flujo,
            "n_unidades": len(self._resultados),
            "n_errores": len(con_error),
            "n_sin_senal": sum(1 for r in self._resultados if r.p_raw is None),
            "tiempo_total_segundos": round(sum(tiempos), 6) if tiempos else None,
            "tokens_totales": sum(tokens) if tokens else None,
            "versiones_usadas": dict(self._versiones),
            "semilla": self.semilla,
        }


# ---------------------------------------------------------------------------
# Huella de la ejecución (reproducibilidad)
# ---------------------------------------------------------------------------


def huella_ejecucion(
    *,
    configuracion: dict[str, Any],
    versiones: dict[str, Any],
    semilla: int,
    unidad_ids: Sequence[str],
) -> str:
    """Huella reproducible de una ejecución (RNF-005).

    Dos ejecuciones con la misma configuración, las mismas versiones, la misma
    semilla y las mismas unidades producen la misma huella.
    """
    import json

    payload = json.dumps(
        {
            "configuracion": configuracion,
            "versiones": versiones,
            "semilla": semilla,
            "unidades": sorted(unidad_ids),
        },
        sort_keys=True, ensure_ascii=False, separators=(",", ":"), default=str,
    )
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()
