"""Cuatro roles humanos SIMULADOS para R08.

ADVERTENCIA QUE GOBIERNA ESTE MODULO
====================================
Estos roles NO son personas. NO son evaluacion humana real. NO sustituyen al
instrumento ``R07-HV1`` ni a ningun comite de etica.

    SIMULACION_NO_OPERATIVA
    NO_VALIDO_PARA_PARTICIPANTES_REALES
    NO_EQUIVALE_A_AUTORIZACION_ETICA_INSTITUCIONAL
    NO_EQUIVALE_A_CONSENTIMIENTO_INFORMADO_REAL

Ningun artefacto declara que una persona acepto, firmo, fue contactada o
participo. Cada rol recibe UNICAMENTE las evidencias de su competencia y sus
respuestas proceden de reglas y parametros reproducibles, no de etiquetas
asignadas manualmente para mejorar metricas.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Mapping, Sequence

from .contratos import (
    ETIQUETAS_ETICAS_R08,
    DecisionRolSimuladoR08,
    EvidenciaR08,
    hash_estable,
)

VERSION_ROLES_R08 = "R08-ROLES-SIMULADOS-1.0.0"

# Regla de adjudicacion artificial. Versionada y explicita.
REGLA_ADJUDICACION_R08 = (
    "R08-ADJ-V1: si todos los roles competentes coinciden, se adopta esa decision. "
    "Si hay desacuerdo, se adopta REQUIERE_REVISION_HUMANA salvo que la mayoria "
    "absoluta de los competentes coincida y ninguno declare CONTRADICTORIO. Si "
    "ningun rol es competente, la decision es FUERA_DE_COMPETENCIA. La adjudicacion "
    "NO borra las decisiones individuales: se publican por separado."
)


@dataclass(frozen=True)
class DefinicionRolR08:
    """Perfil funcional simulado."""

    rol_id: str
    rol_funcional: str
    alcance: str
    evidencias_de_competencia: tuple[str, ...]
    reglas_aplicables: tuple[str, ...]
    tolerancia_incertidumbre: float
    sesgo_simulado: float
    pendiente: float
    descripcion: str


DEFINICIONES_ROLES_R08: tuple[DefinicionRolR08, ...] = (
    DefinicionRolR08(
        rol_id="H-SIM-COORDINACION",
        rol_funcional="COORDINACION_DE_PROGRAMA",
        alcance="Contenido academico del plan: creditos, tipo de asignatura, prerrequisitos.",
        evidencias_de_competencia=("creditos", "tipo_asignatura", "prerrequisito", "plan"),
        reglas_aplicables=("R08-ROL-COORD-001", "R08-ROL-COORD-002"),
        tolerancia_incertidumbre=0.60,
        sesgo_simulado=0.05,
        pendiente=2.4,
        descripcion=(
            "Perfil SIMULADO de coordinacion de programa. Solo se pronuncia sobre el "
            "contenido academico del plan."
        ),
    ),
    DefinicionRolR08(
        rol_id="H-SIM-DECANATURA",
        rol_funcional="DECANATURA",
        alcance="Viabilidad academica agregada: capacidad, franja, espacio, coherencia.",
        evidencias_de_competencia=("capacidad", "franja", "espacio", "horas_semana"),
        reglas_aplicables=("R08-ROL-DEC-001", "R08-ROL-DEC-002"),
        tolerancia_incertidumbre=0.55,
        sesgo_simulado=-0.03,
        pendiente=2.1,
        descripcion=(
            "Perfil SIMULADO de decanatura. Se pronuncia sobre viabilidad academica y "
            "condiciones operativas de la facultad."
        ),
    ),
    DefinicionRolR08(
        rol_id="H-SIM-SECRETARIA",
        rol_funcional="SECRETARIA_ACADEMICA",
        alcance="Registro y trazabilidad: grupo, tipo de grupo, evento de oferta, programa.",
        evidencias_de_competencia=("grupo", "tipo_grupo", "evento_oferta", "programa"),
        reglas_aplicables=("R08-ROL-SEC-001", "R08-ROL-SEC-002"),
        tolerancia_incertidumbre=0.70,
        sesgo_simulado=0.02,
        pendiente=2.0,
        descripcion=(
            "Perfil SIMULADO de secretaria academica. Se pronuncia sobre registro y "
            "trazabilidad documental."
        ),
    ),
    DefinicionRolR08(
        rol_id="H-SIM-REGISTRO",
        rol_funcional="REGISTRO_Y_CONTROL",
        alcance="Autoridad de proceso simulada: reglas aplicables y contradicciones.",
        evidencias_de_competencia=("regla_aplicable", "regla_contradictoria", "grupo"),
        reglas_aplicables=("R08-ROL-REG-001", "R08-ROL-REG-002"),
        tolerancia_incertidumbre=0.40,
        sesgo_simulado=0.0,
        pendiente=3.0,
        descripcion=(
            "Perfil SIMULADO de la autoridad de proceso. Es el rol menos tolerante a "
            "la incertidumbre y el que detecta reglas incompatibles."
        ),
    ),
)


class RolSimuladoR08:
    """Un rol funcional simulado con competencia acotada."""

    def __init__(
        self,
        definicion: DefinicionRolR08,
        *,
        prob_error: float = 0.05,
        semilla: int = 20261208,
    ) -> None:
        self.definicion = definicion
        self.prob_error = prob_error
        # Semilla derivada por rol. Se usa un hash ESTABLE y no hash(): la funcion
        # incorporada se aleatoriza por proceso sobre cadenas, lo que hacia que la
        # misma semilla declarada produjera resultados distintos en cada ejecucion.
        # Detectado por la auditoria adversarial (hallazgo CRITICO-01).
        self._semilla_base = semilla + (
            int(hash_estable({"rol": definicion.rol_id})[:12], 16) % 100000
        )

    @property
    def rol_id(self) -> str:
        return self.definicion.rol_id

    def _error_simulado(self, unidad_id: str) -> float:
        clave = hash_estable(
            {"rol": self.rol_id, "unidad": unidad_id, "semilla": self._semilla_base}
        )
        return (int(clave[:12], 16) % 1000000) / 1000000.0

    def decidir(
        self,
        unidad_id: str,
        evidencias: Mapping[str, EvidenciaR08],
    ) -> DecisionRolSimuladoR08:
        """Emite una decision usando solo las evidencias de su competencia."""
        definicion = self.definicion

        disponibles: list[str] = []
        valores: dict[str, Any] = {}
        citadas: list[str] = []

        for nombre in definicion.evidencias_de_competencia:
            evidencia = evidencias.get(nombre)
            if evidencia is None or not evidencia.es_utilizable_como_predictor:
                continue
            disponibles.append(nombre)
            valores[nombre] = evidencia.valor
            citadas.append(evidencia.evidencia_id)

        # Sin evidencia de su competencia: el rol se abstiene declarando que la
        # unidad esta fuera de su alcance. NO emite un juicio de fondo.
        if not disponibles:
            return DecisionRolSimuladoR08(
                rol_id=self.rol_id,
                rol_funcional=definicion.rol_funcional,
                unidad_analisis_id=unidad_id,
                alcance=definicion.alcance,
                reglas_aplicables=definicion.reglas_aplicables,
                tolerancia_incertidumbre=definicion.tolerancia_incertidumbre,
                sesgo_simulado=definicion.sesgo_simulado,
                evidencias_disponibles=(),
                probabilidad_estimada=None,
                decision="FUERA_DE_COMPETENCIA",
                justificacion=(
                    "Ninguna de las evidencias de competencia del rol esta disponible. "
                    "El rol no emite juicio de fondo."
                ),
                evidencias_citadas=(),
                razon_abstencion="SIN_EVIDENCIA_DE_COMPETENCIA",
            )

        # Contradiccion explicita: una regla incompatible bloquea el acuerdo.
        contradiccion = valores.get("regla_contradictoria")
        if contradiccion:
            return DecisionRolSimuladoR08(
                rol_id=self.rol_id,
                rol_funcional=definicion.rol_funcional,
                unidad_analisis_id=unidad_id,
                alcance=definicion.alcance,
                reglas_aplicables=definicion.reglas_aplicables,
                tolerancia_incertidumbre=definicion.tolerancia_incertidumbre,
                sesgo_simulado=definicion.sesgo_simulado,
                evidencias_disponibles=tuple(disponibles),
                probabilidad_estimada=None,
                decision="CONTRADICTORIO",
                justificacion=(
                    f"Se detectaron {contradiccion} reglas distintas para la misma "
                    "unidad. Una contradiccion abierta impide el juicio."
                ),
                evidencias_citadas=tuple(citadas),
                razon_abstencion="CONTRADICCION_ABIERTA",
            )

        # Senal del rol sobre sus propias evidencias.
        aportes = [self._evaluar(nombre, valores[nombre]) for nombre in disponibles]
        base = sum(aportes) / len(aportes)

        if self._error_simulado(unidad_id) < self.prob_error:
            base = 1.0 - base

        base += definicion.sesgo_simulado
        base = max(0.0, min(1.0, base))

        # Incertidumbre del rol: cobertura y tolerancia declarada.
        esperadas = max(1, len(definicion.evidencias_de_competencia))
        cobertura = len(disponibles) / esperadas
        incertidumbre = (1.0 - cobertura) * definicion.tolerancia_incertidumbre
        incertidumbre += (1.0 - definicion.tolerancia_incertidumbre) * abs(base - 0.5) * 2.0 * 0.0

        probabilidad = max(0.001, min(0.999, base))

        # Decision segun la probabilidad y la tolerancia propia del rol.
        umbral = 0.5

        if incertidumbre > definicion.tolerancia_incertidumbre:
            decision = "INDETERMINADO"
            razon = "INCERTIDUMBRE_SUPERA_TOLERANCIA_DEL_ROL"
            justificacion = (
                f"Incertidumbre {incertidumbre:.3f} superior a la tolerancia "
                f"declarada {definicion.tolerancia_incertidumbre:.3f}."
            )
        elif probabilidad >= umbral:
            decision = "CONSISTENTE"
            razon = ""
            justificacion = (
                f"Evidencias de competencia favorables: "
                + ", ".join(f"{n}={valores[n]}" for n in disponibles)
            )
        else:
            decision = "NO_CONSISTENTE"
            razon = ""
            justificacion = (
                f"Evidencias de competencia desfavorables: "
                + ", ".join(f"{n}={valores[n]}" for n in disponibles)
            )

        return DecisionRolSimuladoR08(
            rol_id=self.rol_id,
            rol_funcional=definicion.rol_funcional,
            unidad_analisis_id=unidad_id,
            alcance=definicion.alcance,
            reglas_aplicables=definicion.reglas_aplicables,
            tolerancia_incertidumbre=definicion.tolerancia_incertidumbre,
            sesgo_simulado=definicion.sesgo_simulado,
            evidencias_disponibles=tuple(disponibles),
            probabilidad_estimada=round(probabilidad, 6),
            decision=decision,
            justificacion=justificacion,
            evidencias_citadas=tuple(citadas),
            razon_abstencion=razon,
        )

    def _evaluar(self, nombre: str, valor: Any) -> float:
        """Evalua una evidencia segun la competencia del rol."""
        if nombre == "creditos":
            try:
                v = float(valor)
            except (TypeError, ValueError):
                return 0.5
            return min(1.0, v / 6.0)
        if nombre in ("capacidad", "horas_semana"):
            try:
                v = float(valor)
            except (TypeError, ValueError):
                return 0.5
            return min(1.0, v / (40.0 if nombre == "capacidad" else 6.0))
        if nombre == "regla_aplicable":
            return 0.1 if valor == "REGLA_INCOMPATIBLE" else 0.9
        if nombre in ("grupo", "tipo_grupo", "evento_oferta", "programa", "plan"):
            return 0.9 if valor else 0.2
        if nombre in ("tipo_asignatura", "franja", "espacio", "prerrequisito"):
            return 0.8 if valor else 0.3
        return 0.5


def ejecutar_roles_simulados(
    unidades_ids: Sequence[str],
    evidencias_por_unidad: Mapping[str, Mapping[str, EvidenciaR08]],
    *,
    prob_error: float = 0.05,
    semilla: int = 20261208,
) -> dict[str, list[DecisionRolSimuladoR08]]:
    """Ejecuta los cuatro roles simulados sobre todas las unidades."""
    roles = [
        RolSimuladoR08(d, prob_error=prob_error, semilla=semilla)
        for d in DEFINICIONES_ROLES_R08
    ]
    resultado: dict[str, list[DecisionRolSimuladoR08]] = {r.rol_id: [] for r in roles}

    for unidad_id in unidades_ids:
        evidencias = evidencias_por_unidad.get(unidad_id, {})
        for rol in roles:
            resultado[rol.rol_id].append(rol.decidir(unidad_id, evidencias))

    return resultado


def adjudicar(
    decisiones: Sequence[DecisionRolSimuladoR08],
) -> dict[str, Any]:
    """Aplica la regla de adjudicacion artificial, versionada y explicita.

    La adjudicacion NO borra las decisiones individuales.
    """
    competentes = [
        d for d in decisiones if d.decision not in ("FUERA_DE_COMPETENCIA",)
    ]

    if not competentes:
        return {
            "regla_adjudicacion": REGLA_ADJUDICACION_R08,
            "decision_adjudicada": "FUERA_DE_COMPETENCIA",
            "n_competentes": 0,
            "n_abstenciones": len(decisiones),
            "justificacion": "Ningun rol resulto competente sobre esta unidad.",
            "desacuerdo": False,
        }

    conteo: dict[str, int] = {}
    for d in competentes:
        conteo[d.decision] = conteo.get(d.decision, 0) + 1

    distintas = set(conteo)
    n = len(competentes)
    hay_contradictorio = "CONTRADICTORIO" in distintas

    if len(distintas) == 1:
        decision = next(iter(distintas))
        justificacion = f"Los {n} roles competentes coinciden en {decision}."
        desacuerdo = False
    else:
        maximo = max(conteo.values())
        ganadores = [k for k, v in conteo.items() if v == maximo]
        mayoria_absoluta = maximo > n / 2
        if mayoria_absoluta and not hay_contradictorio and len(ganadores) == 1:
            decision = ganadores[0]
            justificacion = (
                f"Mayoria absoluta ({maximo}/{n}) en {decision}, sin contradiccion "
                "declarada."
            )
        else:
            decision = "REQUIERE_REVISION_HUMANA"
            justificacion = (
                f"Desacuerdo entre roles competentes: {conteo}. La adjudicacion "
                "artificial remite a revision."
            )
        desacuerdo = True

    return {
        "regla_adjudicacion": REGLA_ADJUDICACION_R08,
        "decision_adjudicada": decision,
        "n_competentes": n,
        "n_abstenciones": len(decisiones) - n,
        "distribucion": conteo,
        "desacuerdo": desacuerdo,
        "justificacion": justificacion,
        "naturaleza": "ADJUDICACION_ARTIFICIAL_SIMULADA",
        "es_decision_humana_real": False,
    }


def resumir_roles(
    decisiones: Mapping[str, Sequence[DecisionRolSimuladoR08]],
) -> dict[str, Any]:
    """Resume el comportamiento de los cuatro roles simulados."""
    from collections import Counter

    por_rol: dict[str, Any] = {}
    for rol_id, lista in decisiones.items():
        probabilidades = [
            d.probabilidad_estimada for d in lista if d.probabilidad_estimada is not None
        ]
        conteo = Counter(d.decision for d in lista)
        por_rol[rol_id] = {
            "n_decisiones": len(lista),
            "distribucion_decisiones": dict(conteo),
            "n_abstenciones": sum(1 for d in lista if d.razon_abstencion),
            "tasa_abstencion": round(
                sum(1 for d in lista if d.razon_abstencion) / len(lista), 6
            )
            if lista
            else None,
            "valores_distintos_probabilidad": len(
                {round(p, 6) for p in probabilidades}
            ),
            "probabilidad_media": round(sum(probabilidades) / len(probabilidades), 6)
            if probabilidades
            else None,
            "aporta_informacion": len({round(p, 6) for p in probabilidades}) > 1,
        }

    # Tasa de desacuerdo entre roles por unidad.
    unidades = sorted({d.unidad_analisis_id for lista in decisiones.values() for d in lista})
    desacuerdos = 0
    for unidad in unidades:
        decisiones_unidad = [
            d for lista in decisiones.values() for d in lista if d.unidad_analisis_id == unidad
        ]
        adjudicacion = adjudicar(decisiones_unidad)
        if adjudicacion["desacuerdo"]:
            desacuerdos += 1

    return {
        "version_roles": VERSION_ROLES_R08,
        "por_rol": por_rol,
        "n_unidades": len(unidades),
        "n_unidades_con_desacuerdo": desacuerdos,
        "tasa_desacuerdo": round(desacuerdos / len(unidades), 6) if unidades else None,
        "etiquetas_eticas": list(ETIQUETAS_ETICAS_R08),
        "declaracion_obligatoria": (
            "Roles humanos SIMULADOS. No es validacion humana real, no equivale a "
            "consentimiento informado real y no equivale a autorizacion etica "
            "institucional. Ninguna persona participo, acepto ni fue contactada."
        ),
        "es_evaluacion_humana_real": False,
        "naturaleza": "SIMULACION_NO_OPERATIVA",
    }


def regla_adjudicacion_publicada() -> dict[str, Any]:
    """Publica la regla de adjudicacion con su hash para trazabilidad."""
    return {
        "version": "R08-ADJ-V1",
        "regla": REGLA_ADJUDICACION_R08,
        "hash_regla": hash_estable({"version": "R08-ADJ-V1", "regla": REGLA_ADJUDICACION_R08}),
        "naturaleza": "REGLA_EXPLICITA_VERSIONADA",
        "nota": (
            "La adjudicacion es artificial y simulada. Conserva las decisiones "
            "individuales y no se presenta como decision institucional."
        ),
    }
