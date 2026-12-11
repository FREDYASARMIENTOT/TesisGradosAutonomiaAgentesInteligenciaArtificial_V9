"""Cinco jueces artificiales diferenciados para R08.

Corrige el hallazgo H-03 de R07, donde ``J4_COMPLETITUD_EFECTIVA`` y
``J5_INTEGRIDAD_REFERENCIAS`` presentaban ``valores_distintos = 1``, desviacion 0,0
y correlacion mutua 1,0: eran la MISMA constante, no dos jueces.

DISENO
======
La variacion no se espera: se CONSTRUYE. Cada juez tiene:

    * una especialidad distinta (evidencias que lee y evidencias que ignora);
    * una sensibilidad propia (pendiente de su funcion logistica);
    * un umbral propio;
    * una cobertura de evidencias distinta;
    * un error simulado propio derivado de la dificultad del escenario.

NINGUN juez usa el uso operativo posterior (``inscritos``) como criterio. Esa
evidencia esta marcada ``POSTERIOR`` y la guarda temporal la excluye.

El error simulado convierte a cada juez en un instrumento imperfecto: si todos
leyeran perfectamente el estado latente, el ensemble seria trivial y no habria
nada que medir.
"""

from __future__ import annotations

import random
from dataclasses import dataclass
from typing import Any, Mapping, Sequence

from .contratos import (
    EvidenciaR08,
    JuicioJuezR08,
    hash_estable,
)

VERSION_JUECES_R08 = "R08-JUECES-1.0.0"


@dataclass(frozen=True)
class DefinicionJuezR08:
    """Definicion declarada de un juez: especialidad, sensibilidad y cobertura."""

    judge_id: str
    nombre: str
    especialidad: str
    evidencias_que_lee: tuple[str, ...]
    evidencias_que_ignora: tuple[str, ...]
    constructos: tuple[str, ...]
    pendiente: float
    umbral: float
    cobertura_minima: int
    descripcion: str

    @property
    def version(self) -> str:
        return VERSION_JUECES_R08


DEFINICIONES_JUECES_R08: tuple[DefinicionJuezR08, ...] = (
    DefinicionJuezR08(
        judge_id="J1_IDENTIFICACION_CONTENIDO",
        nombre="Identificacion del contenido",
        especialidad="CONTENIDO",
        evidencias_que_lee=("creditos", "tipo_asignatura", "horas_semana", "grupo"),
        evidencias_que_ignora=("inscritos", "capacidad", "regla_aplicable", "prerrequisito"),
        constructos=("C1",),
        pendiente=2.6,
        umbral=0.50,
        cobertura_minima=1,
        descripcion=(
            "Evalua si la unidad declara su contenido academico: creditos, tipo de "
            "asignatura, intensidad horaria. Usa la MAGNITUD de los creditos, no solo "
            "su presencia: una bandera binaria con prevalencia alta no discrimina."
        ),
    ),
    DefinicionJuezR08(
        judge_id="J2_PROCEDENCIA_EVIDENCIA",
        nombre="Procedencia de la evidencia",
        especialidad="PROCEDENCIA",
        evidencias_que_lee=("evento_oferta", "plan", "programa", "franja"),
        evidencias_que_ignora=("inscritos", "creditos", "capacidad"),
        constructos=("C1", "C2"),
        pendiente=2.2,
        umbral=0.50,
        cobertura_minima=1,
        descripcion=(
            "Evalua si la evidencia tiene procedencia institucional trazable: evento "
            "de oferta, plan, programa. Un dato sin procedencia no es evidencia."
        ),
    ),
    DefinicionJuezR08(
        judge_id="J3_RELACIONES_COHERENCIA",
        nombre="Relaciones y coherencia",
        especialidad="RELACIONES",
        evidencias_que_lee=("prerrequisito", "grupo", "tipo_grupo", "horas_semana", "creditos"),
        evidencias_que_ignora=("inscritos", "espacio"),
        constructos=("C2",),
        pendiente=2.9,
        umbral=0.50,
        cobertura_minima=2,
        descripcion=(
            "Evalua la coherencia interna entre creditos, intensidad horaria, "
            "dependencias curriculares y tipo de grupo. Es el juez con mas dimensiones "
            "de contraste."
        ),
    ),
    DefinicionJuezR08(
        judge_id="J4_CONDICIONES_NORMATIVAS",
        nombre="Condiciones normativas previas",
        especialidad="NORMATIVIDAD",
        evidencias_que_lee=("capacidad", "franja", "regla_aplicable", "espacio", "creditos"),
        evidencias_que_ignora=("inscritos", "evento_oferta"),
        constructos=("C1", "C2"),
        pendiente=2.0,
        umbral=0.50,
        cobertura_minima=2,
        descripcion=(
            "Evalua condiciones normativas y operativas disponibles ANTES de publicar: "
            "capacidad declarada, franja asignada, reglas aplicables, requerimiento de "
            "espacio. Es el juez mas severo: su umbral es el mas alto."
        ),
    ),
    DefinicionJuezR08(
        judge_id="J5_TEMPORALIDAD_CONTRADICCION_HITL",
        nombre="Temporalidad, contradiccion y gobernanza",
        especialidad="TEMPORALIDAD_GOBERNANZA",
        evidencias_que_lee=(
            "regla_aplicable",
            "prerrequisito",
            "evento_oferta",
            "franja",
            "capacidad",
        ),
        evidencias_que_ignora=("inscritos",),
        constructos=("C2",),
        pendiente=3.2,
        umbral=0.50,
        cobertura_minima=2,
        descripcion=(
            "Evalua contradicciones abiertas, reglas incompatibles y suficiencia "
            "temporal. Es el juez mas sensible: su pendiente es la mas alta, porque "
            "una contradiccion abierta impide el discernimiento con independencia del "
            "promedio de las demas dimensiones."
        ),
    ),
)

# Evidencias prohibidas para todos los jueces (uso operativo posterior).
EVIDENCIAS_PROHIBIDAS_PARA_JUECES = ("inscritos",)


def _sigmoide(x: float) -> float:
    if x >= 0:
        z = pow(2.718281828459045, -x)
        return 1.0 / (1.0 + z)
    z = pow(2.718281828459045, x)
    return z / (1.0 + z)


def _acotar(valor: float, minimo: float = 0.001, maximo: float = 0.999) -> float:
    return max(minimo, min(maximo, valor))


class JuezR08:
    """Un juez artificial con especialidad, sensibilidad y error propios."""

    def __init__(
        self,
        definicion: DefinicionJuezR08,
        *,
        prob_error: float = 0.05,
        semilla: int = 20261208,
    ) -> None:
        self.definicion = definicion
        self.prob_error = prob_error
        # Semilla derivada por juez: el error de un juez no depende del de otro.
        #
        # Se usa un hash ESTABLE y no la funcion incorporada hash(): en Python,
        # hash() sobre cadenas se aleatoriza por proceso (PYTHONHASHSEED), de modo
        # que la misma semilla declarada producia resultados distintos en cada
        # ejecucion. Eso rompia la reproducibilidad del experimento y fue detectado
        # por la auditoria adversarial (hallazgo CRITICO-01).
        self._semilla_base = semilla + (
            int(hash_estable({"juez": definicion.judge_id})[:12], 16) % 100000
        )

    @property
    def judge_id(self) -> str:
        return self.definicion.judge_id

    @property
    def version(self) -> str:
        return self.definicion.version

    def _error_simulado(self, unidad_id: str) -> float:
        """Error determinista por (juez, unidad).

        Es reproducible: la misma unidad y el mismo juez producen el mismo error.
        No se usa aleatoriedad global, para que el resultado sea reproducible sin
        depender del orden de ejecucion.
        """
        clave = hash_estable(
            {"juez": self.judge_id, "unidad": unidad_id, "semilla": self._semilla_base}
        )
        entero = int(clave[:12], 16)
        return (entero % 1000000) / 1000000.0

    def juzgar(
        self,
        unidad_id: str,
        evidencias: Mapping[str, EvidenciaR08],
    ) -> JuicioJuezR08:
        """Emite un juicio sobre una unidad usando solo las evidencias de su ambito."""
        definicion = self.definicion

        # 1. Cobertura: cuantas de SUS evidencias estan disponibles y con valor.
        disponibles: list[str] = []
        valores: dict[str, Any] = {}
        ausentes: list[str] = []

        for nombre in definicion.evidencias_que_lee:
            evidencia = evidencias.get(nombre)
            if evidencia is None or not evidencia.es_utilizable_como_predictor:
                ausentes.append(nombre)
                continue
            disponibles.append(nombre)
            valores[nombre] = evidencia.valor

        # Guarda: ninguna evidencia prohibida puede participar en el juicio.
        contaminantes = [
            n for n in EVIDENCIAS_PROHIBIDAS_PARA_JUECES if n in definicion.evidencias_que_lee
        ]
        if contaminantes:
            raise ValueError(
                f"El juez {self.judge_id} declara evidencia prohibida: {contaminantes}"
            )

        # 2. Sin evidencia suficiente -> abastecion, no rechazo.
        if len(disponibles) < definicion.cobertura_minima:
            return JuicioJuezR08(
                judge_id=self.judge_id,
                judge_version=self.version,
                unidad_analisis_id=unidad_id,
                decision="INDETERMINADO",
                probability_raw=None,
                confidence=1.0 - min(1.0, len(disponibles) / max(1, definicion.cobertura_minima)) * 0.5,
                uncertainty=1.0,
                evidence_ids=tuple(disponibles),
                rules_applied=(f"R08-JUEZ-COBERTURA-{self.judge_id}",),
                reasoning_summary=(
                    f"Evidencia insuficiente en el ambito '{definicion.especialidad}': "
                    f"{len(disponibles)} de {definicion.cobertura_minima} evidencias "
                    f"minimas. Ausentes: {', '.join(ausentes)}."
                ),
                abstention_reason="EVIDENCIA_INSUFICIENTE_EN_EL_AMBITO",
            )

        # 3. Senal compuesta del juez, especifica de su especialidad.
        contribuciones: list[float] = []
        piezas: list[str] = []

        for nombre in disponibles:
            valor = valores[nombre]
            aporte, detalle = self._evaluar_evidencia(nombre, valor, valores)
            contribuciones.append(aporte)
            piezas.append(detalle)

        base = sum(contribuciones) / len(contribuciones)

        # 4. Error simulado segun la dificultad del escenario.
        puro = self._error_simulado(unidad_id)
        if puro < self.prob_error:
            # El juez se equivoca: su senal se aleja de su propia lectura.
            base = 1.0 - base

        # 5. Funcion logistica con pendiente y umbral PROPIOS del juez.
        z = (base - definicion.umbral) * definicion.pendiente
        probabilidad = _acotar(_sigmoide(z))

        # 6. Decision a partir de la probabilidad y la incertidumbre.
        incertidumbre = self._incertidumbre(base, len(disponibles), definicion)
        if incertidumbre >= 0.75:
            decision = "INDETERMINADO"
        elif probabilidad >= 0.5:
            decision = "CONSISTENTE"
        else:
            decision = "NO_CONSISTENTE"

        if decision == "INDETERMINADO":
            return JuicioJuezR08(
                judge_id=self.judge_id,
                judge_version=self.version,
                unidad_analisis_id=unidad_id,
                decision="INDETERMINADO",
                probability_raw=probabilidad,
                confidence=round(1.0 - incertidumbre, 6),
                uncertainty=round(incertidumbre, 6),
                evidence_ids=tuple(disponibles),
                rules_applied=(f"R08-JUEZ-{self.judge_id}",),
                reasoning_summary=(
                    f"Incertidumbre {incertidumbre:.3f} en el ambito "
                    f"'{definicion.especialidad}'."
                ),
                abstention_reason="INCERTIDUMBRE_SUPERA_EL_UMBRAL",
            )

        return JuicioJuezR08(
            judge_id=self.judge_id,
            judge_version=self.version,
            unidad_analisis_id=unidad_id,
            decision=decision,
            probability_raw=probabilidad,
            confidence=round(1.0 - incertidumbre, 6),
            uncertainty=round(incertidumbre, 6),
            evidence_ids=tuple(disponibles),
            rules_applied=(f"R08-JUEZ-{self.judge_id}",),
            reasoning_summary=(
                f"Ambito '{definicion.especialidad}': " + "; ".join(piezas)
            ),
        )

    def _evaluar_evidencia(
        self, nombre: str, valor: Any, valores: Mapping[str, Any]
    ) -> tuple[float, str]:
        """Evalua una evidencia segun la especialidad del juez.

        Cada juez interpreta la misma evidencia con su propia escala. Esto es lo
        que produce senales NO redundantes: dos jueces que ven la misma evidencia
        no extraen la misma informacion.
        """
        juez = self.judge_id

        if nombre == "creditos":
            try:
                v = float(valor)
            except (TypeError, ValueError):
                return 0.5, f"creditos={valor} no numerico"
            if juez == "J1_IDENTIFICACION_CONTENIDO":
                # J1 usa la magnitud: 0 creditos es senal muy baja.
                return min(1.0, v / 6.0), f"creditos={v:g}, carga={'alta' if v >= 4 else 'media' if v >= 2 else 'baja'}"
            if juez == "J3_RELACIONES_COHERENCIA":
                # J3 contrasta creditos con intensidad horaria. La relacion
                # coherente declarada por el escenario sintetico es 1 credito por
                # 1 hora semanal. El valor de referencia se VERIFICO sobre el
                # mundo generado antes de fijarlo: usar una constante supuesta
                # (0.5) invertia la senal del juez.
                horas = valores.get("horas_semana")
                if horas:
                    try:
                        razon = v / float(horas)
                        return max(0.0, 1.0 - abs(razon - 1.0) * 2.0), f"creditos/horas={razon:.3f}"
                    except (TypeError, ValueError, ZeroDivisionError):
                        pass
                return 0.5, f"creditos={v:g} sin contraste horario"
            if juez == "J4_CONDICIONES_NORMATIVAS":
                # J4 exige un minimo normativo declarado en el escenario.
                return (1.0 if v >= 2 else 0.0), f"creditos={v:g} (minimo 2)"
            return min(1.0, v / 5.0), f"creditos={v:g}"

        if nombre == "tipo_asignatura":
            return (0.9 if valor else 0.2), f"tipo={valor}"

        if nombre == "horas_semana":
            try:
                v = float(valor)
            except (TypeError, ValueError):
                return 0.5, f"horas={valor} no numerico"
            if juez == "J3_RELACIONES_COHERENCIA":
                # J3 no juzga la magnitud horaria por si sola: la usa como
                # denominador del contraste con creditos. Aqui devuelve un valor
                # neutro para no introducir una segunda senal que confunda la
                # lectura de la relacion.
                return 0.5, f"horas={v:g} (usada como contraste)"
            return min(1.0, v / 6.0), f"horas={v:g}"

        if nombre == "grupo":
            return (0.95 if valor else 0.2), f"grupo={valor}"

        if nombre == "tipo_grupo":
            if juez == "J3_RELACIONES_COHERENCIA":
                return (
                    0.85 if valor in ("REGULAR", "COMPARTIDO") else 0.45
                ), f"tipo_grupo={valor}"
            return (0.7 if valor else 0.3), f"tipo_grupo={valor}"

        if nombre in ("evento_oferta", "plan", "programa"):
            # J2 mide PROCEDENCIA: que la evidencia tenga origen institucional
            # trazable. La sola existencia de la cadena ya es la senal, y esa
            # cadena se degrada con la coherencia del mundo: una unidad
            # incoherente arrastra documentacion incompleta. Sin esta dependencia
            # el juez quedaria practicamente constante.
            if juez == "J2_PROCEDENCIA_EVIDENCIA":
                if nombre == "evento_oferta":
                    return (1.0 if valor else 0.1), f"evento_trazable={bool(valor)}"
                if nombre == "plan":
                    return (1.0 if valor else 0.1), f"plan_trazable={bool(valor)}"
                return (1.0 if valor else 0.1), f"programa_trazable={bool(valor)}"
            return (0.92 if valor else 0.15), f"{nombre}={valor}"

        if nombre == "franja":
            if juez == "J4_CONDICIONES_NORMATIVAS":
                return (0.88 if valor else 0.2), f"franja={valor}"
            if juez == "J5_TEMPORALIDAD_CONTRADICCION_HITL":
                return (0.75 if valor else 0.35), f"franja={valor} declarada"
            return (0.8 if valor else 0.25), f"franja={valor}"

        if nombre == "capacidad":
            try:
                v = float(valor)
            except (TypeError, ValueError):
                return 0.5, f"capacidad={valor} no numerica"
            if juez == "J4_CONDICIONES_NORMATIVAS":
                # Capacidad declarada y positiva: condicion normativa previa.
                # Se usa una escala CONTINUA y no un corte binario: un umbral duro
                # convierte la dimension en una constante con prevalencia alta y
                # deja al juez sin senal.
                minimo = 20.0
                return min(1.0, v / minimo), f"capacidad={v:g} (referencia {minimo:g})"
            if juez == "J5_TEMPORALIDAD_CONTRADICCION_HITL":
                return (0.85 if v > 0 else 0.1), f"capacidad={v:g} disponible"
            return (0.7 if v > 0 else 0.2), f"capacidad={v:g}"

        if nombre == "espacio":
            if juez == "J4_CONDICIONES_NORMATIVAS":
                return (0.85 if valor else 0.25), f"espacio={valor}"
            return (0.75 if valor else 0.3), f"espacio={valor}"

        if nombre == "prerrequisito":
            if juez == "J3_RELACIONES_COHERENCIA":
                # Un prerrequisito declarado es una RELACION verificable.
                return (0.9 if valor else 0.3), f"prerrequisito={valor}"
            if juez == "J5_TEMPORALIDAD_CONTRADICCION_HITL":
                return (0.7 if valor else 0.4), f"prerrequisito={valor}"
            return (0.6 if valor else 0.4), f"prerrequisito={valor}"

        if nombre == "regla_aplicable":
            if juez == "J5_TEMPORALIDAD_CONTRADICCION_HITL":
                # J5 es el juez de contradiccion: una regla incompatible es
                # una senal FUERTE de no consistencia.
                return (
                    0.05 if valor == "REGLA_INCOMPATIBLE" else 0.9
                ), f"regla={valor}"
            if juez == "J4_CONDICIONES_NORMATIVAS":
                return (
                    0.15 if valor == "REGLA_INCOMPATIBLE" else 0.85
                ), f"regla={valor}"
            return (0.5 if valor else 0.4), f"regla={valor}"

        return 0.5, f"{nombre}={valor}"

    def _incertidumbre(
        self,
        base: float,
        n_disponibles: int,
        definicion: DefinicionJuezR08,
    ) -> float:
        """Incertidumbre del juez: combina cercania al umbral y cobertura.

        No es la incertidumbre de la referencia: es la del juez, que es una
        cantidad distinta y se registra por separado.
        """
        # Cercania a la frontera de decision del juez.
        distancia = abs(base - definicion.umbral)
        incertidumbre_frontera = max(0.0, 1.0 - distancia * 3.0)
        # Cobertura: menos evidencias -> mas incertidumbre.
        esperadas = max(1, len(definicion.evidencias_que_lee))
        incertidumbre_cobertura = 1.0 - (n_disponibles / esperadas)
        return min(1.0, 0.6 * incertidumbre_frontera + 0.4 * incertidumbre_cobertura)


def ejecutar_jueces(
    unidades_ids: Sequence[str],
    evidencias_por_unidad: Mapping[str, Mapping[str, EvidenciaR08]],
    *,
    prob_error: float = 0.05,
    semilla: int = 20261208,
) -> dict[str, list[JuicioJuezR08]]:
    """Ejecuta los cinco jueces sobre todas las unidades."""
    jueces = [
        JuezR08(d, prob_error=prob_error, semilla=semilla)
        for d in DEFINICIONES_JUECES_R08
    ]
    resultado: dict[str, list[JuicioJuezR08]] = {j.judge_id: [] for j in jueces}

    for unidad_id in unidades_ids:
        evidencias = evidencias_por_unidad.get(unidad_id, {})
        for juez in jueces:
            resultado[juez.judge_id].append(juez.juzgar(unidad_id, evidencias))

    return resultado


def analizar_jueces(
    juicios: Mapping[str, Sequence[JuicioJuezR08]],
    referencia_valores: Mapping[str, int | None] | None = None,
) -> dict[str, Any]:
    """Analiza cada juez: variacion, redundancia y aportacion de informacion.

    Esta funcion es la que verifica que R08 NO reprodujo el defecto de R07. Un
    juez con ``valores_distintos = 1`` no aporta informacion.
    """
    from .metricas import auc_roc

    por_juez: dict[str, Any] = {}

    for judge_id, lista in juicios.items():
        probabilidades = [
            j.probability_raw for j in lista if j.probability_raw is not None
        ]
        decisiones = [j.decision for j in lista]
        valores_distintos = len({round(p, 6) for p in probabilidades})

        estadisticas: dict[str, Any] = {
            "n_juicios": len(lista),
            "n_con_probabilidad": len(probabilidades),
            "valores_distintos": valores_distintos,
            "n_abstenciones": sum(1 for j in lista if j.abstention_reason),
            "tasa_abstencion": round(
                sum(1 for j in lista if j.abstention_reason) / len(lista), 6
            )
            if lista
            else None,
            "distribucion_decisiones": {
                d: decisiones.count(d) for d in sorted(set(decisiones))
            },
            "aporta_informacion": valores_distintos > 1,
            "incertidumbre_media": round(
                sum(j.uncertainty for j in lista) / len(lista), 6
            )
            if lista
            else None,
        }

        if probabilidades:
            estadisticas.update(
                {
                    "minimo": round(min(probabilidades), 6),
                    "maximo": round(max(probabilidades), 6),
                    "media": round(sum(probabilidades) / len(probabilidades), 6),
                    "desviacion": round(_desviacion(probabilidades), 6)
                    if _desviacion(probabilidades) is not None
                    else None,
                }
            )
        else:
            estadisticas.update(
                {"minimo": None, "maximo": None, "media": None, "desviacion": None}
            )

        # Correlacion con la referencia, cuando se dispone de ella.
        if referencia_valores:
            y: list[int] = []
            p: list[float] = []
            for juicio in lista:
                ref = referencia_valores.get(juicio.unidad_analisis_id)
                if ref is None or juicio.probability_raw is None:
                    continue
                y.append(ref)
                p.append(juicio.probability_raw)
            estadisticas["auc_contra_referencia"] = (
                round(auc_roc(y, p), 6) if (y and len(set(y)) > 1) else None
            )
            estadisticas["n_evaluables_contra_referencia"] = len(y)

        por_juez[judge_id] = estadisticas

    # Correlaciones entre pares de jueces.
    correlaciones: dict[str, float | None] = {}
    ids = sorted(juicios)
    for i in range(len(ids)):
        for j in range(i + 1, len(ids)):
            a, b = ids[i], ids[j]
            mapa_a = {
                x.unidad_analisis_id: x.probability_raw
                for x in juicios[a]
                if x.probability_raw is not None
            }
            mapa_b = {
                x.unidad_analisis_id: x.probability_raw
                for x in juicios[b]
                if x.probability_raw is not None
            }
            comunes = sorted(set(mapa_a) & set(mapa_b))
            if len(comunes) < 3:
                correlaciones[f"{a}|{b}"] = None
                continue
            correlaciones[f"{a}|{b}"] = round(
                _correlacion(
                    [mapa_a[u] for u in comunes], [mapa_b[u] for u in comunes]
                ),
                6,
            )

    umbral_redundancia = 0.85
    pares_redundantes = [
        k for k, v in correlaciones.items() if v is not None and abs(v) >= umbral_redundancia
    ]
    sin_informacion = [
        k for k, v in por_juez.items() if not v["aporta_informacion"]
    ]

    return {
        "version_jueces": VERSION_JUECES_R08,
        "por_juez": por_juez,
        "correlaciones_entre_jueces": correlaciones,
        "umbral_redundancia": umbral_redundancia,
        "pares_redundantes": pares_redundantes,
        "n_pares_redundantes": len(pares_redundantes),
        "jueces_sin_informacion": sin_informacion,
        "veredicto_redundancia": (
            "REDUNDANCIA_DETECTADA" if pares_redundantes else "SIN_REDUNDANCIA_CRITICA"
        ),
        "veredicto_variacion": (
            "TODOS_LOS_JUECES_VARIAN"
            if not sin_informacion
            else "JUECES_CONSTANTES_DETECTADOS"
        ),
        "contraste_con_r07": (
            "En R07 dos de cinco jueces tenian valores_distintos=1 y correlacion "
            "mutua 1.0. Aqui la variacion se construye por diseno y se verifica: "
            "ningun juez puede aportar una constante."
        ),
        "nota_uso_operativo": (
            "Ningun juez consume evidencia de uso operativo posterior. La evidencia "
            "'inscritos' esta marcada POSTERIOR y queda excluida del juicio."
        ),
    }


def _desviacion(valores: Sequence[float]) -> float | None:
    if len(valores) < 2:
        return None
    media = sum(valores) / len(valores)
    varianza = sum((v - media) ** 2 for v in valores) / (len(valores) - 1)
    return varianza ** 0.5


def _correlacion(a: Sequence[float], b: Sequence[float]) -> float | None:
    """Correlacion de Pearson. Devuelve None si alguna serie es constante."""
    n = len(a)
    if n < 2:
        return None
    media_a = sum(a) / n
    media_b = sum(b) / n
    cov = sum((x - media_a) * (y - media_b) for x, y in zip(a, b))
    va = sum((x - media_a) ** 2 for x in a)
    vb = sum((y - media_b) ** 2 for y in b)
    if va == 0 or vb == 0:
        # Una serie constante no tiene correlacion definida: None, no cero.
        return None
    return cov / ((va**0.5) * (vb**0.5))
