"""Dominio de agentes, roles, skills, subagentes y flujos (MOD-03, MOD-04).

Requisitos que este módulo sostiene:

* **RF-021** a **RF-030** — creación, versionado y prueba de agentes y skills.
* **RF-031** a **RF-040** — diseño de flujos sin tocar código.
* La plantilla F1–F5 es una **plantilla inicial configurable**, no una
  estructura obligatoria. Ningún flujo tiene que usar los cinco roles.
* **RF-030 / RF-054** — una versión no cambia durante una ejecución congelada.

Decisión de diseño: toda entidad es **inmutable una vez publicada** (``version``
publicada = congelada). Cambiar algo exige publicar una versión nueva. Esto hace
la reproducibilidad estructural en lugar de depender de disciplina.
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass, field
from typing import Any, Literal, Sequence

# ---------------------------------------------------------------------------
# Utilidades de versionado
# ---------------------------------------------------------------------------


def hash_canonico(datos: Any) -> str:
    """Hash estable e insensible al orden de claves.

    Se serializa con claves ordenadas y sin espacios para que el mismo contenido
    produzca siempre el mismo hash, sin importar cómo se construyó el objeto.
    """
    serializado = json.dumps(
        datos, sort_keys=True, ensure_ascii=False, separators=(",", ":"),
        default=str,
    )
    return hashlib.sha256(serializado.encode("utf-8")).hexdigest()


EstadoVersion = Literal["borrador", "publicada", "retirada"]


@dataclass
class Versionado:
    """Mixin de versionado para entidades configurables."""

    version: str = "1.0.0"
    estado_version: EstadoVersion = "borrador"
    hash_contenido: str | None = None
    padre: str | None = None  # versión de la que deriva

    def publicar(self, contenido: Any) -> str:
        """Publica la versión y fija su hash. Inmutable a partir de aquí."""
        if self.estado_version == "publicada":
            raise ValueError(
                f"La versión {self.version} ya está publicada y es inmutable. "
                "Publique una versión nueva."
            )
        self.hash_contenido = hash_canonico(contenido)
        self.estado_version = "publicada"
        return self.hash_contenido

    @property
    def es_editable(self) -> bool:
        return self.estado_version == "borrador"


# ---------------------------------------------------------------------------
# Skill (RF: cada skill tiene nombre, versión, objetivo, alcance, instrucciones,
# entradas, salidas, reglas, herramientas, casos de prueba, restricciones y
# criterios de aceptación)
# ---------------------------------------------------------------------------


@dataclass
class CasoDePrueba:
    """Caso de prueba de una skill (RF-029)."""

    nombre: str
    entrada: dict[str, Any]
    salida_esperada: dict[str, Any]
    descripcion: str = ""

    def como_diccionario(self) -> dict[str, Any]:
        return {
            "nombre": self.nombre,
            "entrada": self.entrada,
            "salida_esperada": self.salida_esperada,
            "descripcion": self.descripcion,
        }


@dataclass
class Skill(Versionado):
    """Una competencia con instrucciones, contratos y criterios de aceptación."""

    skill_id: str = ""
    nombre: str = ""
    objetivo: str = ""
    alcance: str = ""
    instrucciones: str = ""
    entradas_requeridas: list[str] = field(default_factory=list)
    salidas_estructuradas: list[str] = field(default_factory=list)
    reglas_comportamiento: list[str] = field(default_factory=list)
    herramientas_autorizadas: list[str] = field(default_factory=list)
    restricciones: list[str] = field(default_factory=list)
    criterios_aceptacion: list[str] = field(default_factory=list)
    casos_de_prueba: list[CasoDePrueba] = field(default_factory=list)
    requiere_probabilidad: bool = False

    def contenido(self) -> dict[str, Any]:
        return {
            "skill_id": self.skill_id,
            "nombre": self.nombre,
            "objetivo": self.objetivo,
            "alcance": self.alcance,
            "instrucciones": self.instrucciones,
            "entradas_requeridas": sorted(self.entradas_requeridas),
            "salidas_estructuradas": sorted(self.salidas_estructuradas),
            "reglas_comportamiento": sorted(self.reglas_comportamiento),
            "herramientas_autorizadas": sorted(self.herramientas_autorizadas),
            "restricciones": sorted(self.restricciones),
            "criterios_aceptacion": sorted(self.criterios_aceptacion),
            "requiere_probabilidad": self.requiere_probabilidad,
        }

    def como_diccionario(self) -> dict[str, Any]:
        return {
            **self.contenido(),
            "version": self.version,
            "estado_version": self.estado_version,
            "hash_contenido": self.hash_contenido,
            "casos_de_prueba": [c.como_diccionario() for c in self.casos_de_prueba],
        }


# ---------------------------------------------------------------------------
# Rol
# ---------------------------------------------------------------------------


@dataclass
class Rol(Versionado):
    """Responsabilidad dentro del flujo.

    La plantilla F1–F5 es configurable: estos valores son un punto de partida,
    no una obligación. ``orden_sugerido`` es sólo una sugerencia de secuencia.
    """

    rol_id: str = ""
    nombre: str = ""
    funcion: str = ""
    resultado_esperado: str = ""
    orden_sugerido: int = 0
    skills: list[str] = field(default_factory=list)  # skill_id@version

    def contenido(self) -> dict[str, Any]:
        return {
            "rol_id": self.rol_id,
            "nombre": self.nombre,
            "funcion": self.funcion,
            "resultado_esperado": self.resultado_esperado,
            "orden_sugerido": self.orden_sugerido,
            "skills": sorted(self.skills),
        }

    def como_diccionario(self) -> dict[str, Any]:
        return {
            **self.contenido(),
            "version": self.version,
            "estado_version": self.estado_version,
            "hash_contenido": self.hash_contenido,
        }


def plantilla_roles_f1_f5() -> list[Rol]:
    """Plantilla inicial F1–F5 (configurable, no obligatoria).

    Corresponde a la tabla de la sección 6.3 de la especificación. El
    investigador puede renombrar, reordenar, eliminar o añadir roles.
    """
    return [
        Rol(
            rol_id="F1", nombre="Identificación y delimitación",
            funcion="Identificar y delimitar el objeto de discernimiento",
            resultado_esperado="Identificación del objeto y alcance",
            orden_sugerido=1,
        ),
        Rol(
            rol_id="F2", nombre="Fuentes y contexto",
            funcion="Consultar fuentes y aportar contexto verificable",
            resultado_esperado="Evidencias, fuentes y contexto",
            orden_sugerido=2,
        ),
        Rol(
            rol_id="F3", nombre="Contraste e interpretación",
            funcion="Contrastar evidencias e interpretar hallazgos",
            resultado_esperado="Contradicciones, consistencias y vacíos",
            orden_sugerido=3,
        ),
        Rol(
            rol_id="F4", nombre="Institucionalizabilidad",
            funcion="Determinar la posibilidad dentro del alcance de oferta",
            resultado_esperado="Juicio dentro del alcance definido",
            orden_sugerido=4,
        ),
        Rol(
            rol_id="F5", nombre="Uso y autoridad",
            funcion="Verificar el uso real y la autoridad competente",
            resultado_esperado="Evidencia de uso real y autoridad",
            orden_sugerido=5,
        ),
    ]


# ---------------------------------------------------------------------------
# Agente y subagente
# ---------------------------------------------------------------------------


@dataclass
class ConfiguracionModelo:
    """Parámetros de inferencia (RF-026).

    ``proveedor`` y ``modelo`` son libres a propósito: RNF-013 prohíbe depender
    obligatoriamente de un proveedor de modelos. El valor por defecto es el
    transporte simulado, que permite ejecutar la demostración sin red (RNF-014).
    """

    proveedor: str = "simulado"
    modelo: str = "simulado-determinista"
    temperatura: float = 0.0
    max_tokens: int | None = None
    semilla: int | None = None
    parametros_extra: dict[str, Any] = field(default_factory=dict)

    def como_diccionario(self) -> dict[str, Any]:
        return {
            "proveedor": self.proveedor,
            "modelo": self.modelo,
            "temperatura": self.temperatura,
            "max_tokens": self.max_tokens,
            "semilla": self.semilla,
            "parametros_extra": dict(self.parametros_extra),
        }


@dataclass
class Agente(Versionado):
    """Un agente configurable: rol(es) + skill(s) + herramientas (RF-021, RF-022)."""

    agente_id: str = ""
    nombre: str = ""
    roles: list[str] = field(default_factory=list)
    skills: list[str] = field(default_factory=list)  # skill_id@version
    instrucciones_sistema: str = ""
    herramientas_permitidas: list[str] = field(default_factory=list)
    restricciones: list[str] = field(default_factory=list)
    entradas: list[str] = field(default_factory=list)
    salidas: list[str] = field(default_factory=list)
    criterios_calidad: list[str] = field(default_factory=list)
    dependencias: list[str] = field(default_factory=list)  # agente_id
    subagentes: list[str] = field(default_factory=list)  # agente_id
    coordinador: str | None = None
    modelo: ConfiguracionModelo = field(default_factory=ConfiguracionModelo)
    interoperabilidad: list[str] = field(default_factory=list)  # MCP, A2A...
    zona_datos_permitida: str = "ZONA2_SEUDONIMIZADA"

    def contenido(self) -> dict[str, Any]:
        return {
            "agente_id": self.agente_id,
            "nombre": self.nombre,
            "roles": sorted(self.roles),
            "skills": sorted(self.skills),
            "instrucciones_sistema": self.instrucciones_sistema,
            "herramientas_permitidas": sorted(self.herramientas_permitidas),
            "restricciones": sorted(self.restricciones),
            "entradas": sorted(self.entradas),
            "salidas": sorted(self.salidas),
            "criterios_calidad": sorted(self.criterios_calidad),
            "dependencias": sorted(self.dependencias),
            "subagentes": sorted(self.subagentes),
            "coordinador": self.coordinador,
            "modelo": self.modelo.como_diccionario(),
            "interoperabilidad": sorted(self.interoperabilidad),
            "zona_datos_permitida": self.zona_datos_permitida,
        }

    def como_diccionario(self) -> dict[str, Any]:
        return {
            **self.contenido(),
            "version": self.version,
            "estado_version": self.estado_version,
            "hash_contenido": self.hash_contenido,
        }


# ---------------------------------------------------------------------------
# Flujo de trabajo: nodos y conexiones (RF-031..RF-040)
# ---------------------------------------------------------------------------

TipoNodo = Literal[
    "agente", "subagente", "skill", "evaluacion_humana", "condicion", "regla",
    "transformacion_datos", "decision", "adjudicacion", "calculo_estadistico",
    "punto_control", "fin",
]

TIPOS_NODO: tuple[str, ...] = (
    "agente", "subagente", "skill", "evaluacion_humana", "condicion", "regla",
    "transformacion_datos", "decision", "adjudicacion", "calculo_estadistico",
    "punto_control", "fin",
)


@dataclass
class Nodo:
    """Un paso del flujo."""

    nodo_id: str
    tipo: str
    nombre: str = ""
    referencia: str | None = None  # agente_id, skill_id, regla_id...
    entradas: list[str] = field(default_factory=list)
    salidas: list[str] = field(default_factory=list)
    #: RF-036 — qué información puede consultar este nodo.
    campos_visibles: list[str] = field(default_factory=list)
    campos_ocultos: list[str] = field(default_factory=list)
    parametros: dict[str, Any] = field(default_factory=dict)
    #: RF-035 — reintentos, límites, excepciones y tiempos máximos.
    reintentos_maximos: int = 0
    tiempo_maximo_segundos: float | None = None
    obligatorio: bool = True
    posicion: tuple[float, float] = (0.0, 0.0)

    def __post_init__(self) -> None:
        if self.tipo not in TIPOS_NODO:
            raise ValueError(
                f"Tipo de nodo desconocido {self.tipo!r}. Válidos: {TIPOS_NODO}"
            )

    def como_diccionario(self) -> dict[str, Any]:
        return {
            "nodo_id": self.nodo_id,
            "tipo": self.tipo,
            "nombre": self.nombre,
            "referencia": self.referencia,
            "entradas": list(self.entradas),
            "salidas": list(self.salidas),
            "campos_visibles": list(self.campos_visibles),
            "campos_ocultos": list(self.campos_ocultos),
            "parametros": dict(self.parametros),
            "reintentos_maximos": self.reintentos_maximos,
            "tiempo_maximo_segundos": self.tiempo_maximo_segundos,
            "obligatorio": self.obligatorio,
            "posicion": list(self.posicion),
        }


@dataclass
class Conexion:
    """Dependencia o transferencia de información entre nodos."""

    origen: str
    destino: str
    condicion: str | None = None
    etiqueta: str = ""

    def como_diccionario(self) -> dict[str, Any]:
        return {
            "origen": self.origen,
            "destino": self.destino,
            "condicion": self.condicion,
            "etiqueta": self.etiqueta,
        }


@dataclass
class ValidacionFlujo:
    valido: bool
    errores: list[str] = field(default_factory=list)
    advertencias: list[str] = field(default_factory=list)
    orden_topologico: list[str] = field(default_factory=list)

    def como_diccionario(self) -> dict[str, Any]:
        return {
            "valido": self.valido,
            "errores": list(self.errores),
            "advertencias": list(self.advertencias),
            "orden_topologico": list(self.orden_topologico),
        }


@dataclass
class Workflow(Versionado):
    """Un flujo de trabajo completo (RF-031..RF-040)."""

    workflow_id: str = ""
    nombre: str = ""
    modalidad: str = "AGENTICO"  # HUMANO | AGENTICO | HIBRIDO | MULTIAGENTE
    descripcion: str = ""
    nodos: list[Nodo] = field(default_factory=list)
    conexiones: list[Conexion] = field(default_factory=list)
    variables_autorizadas: list[str] = field(default_factory=list)
    parametros: dict[str, Any] = field(default_factory=dict)

    # -- Validación estructural (RF-033, RF-037) ----------------------------

    def validar(self) -> ValidacionFlujo:
        """Valida entradas/salidas, alcanzabilidad y ausencia de ciclos."""
        errores: list[str] = []
        advertencias: list[str] = []
        ids = [n.nodo_id for n in self.nodos]

        duplicados = sorted({i for i in ids if ids.count(i) > 1})
        if duplicados:
            errores.append(f"Identificadores de nodo duplicados: {duplicados}")
        if not self.nodos:
            errores.append("El flujo no tiene nodos")

        conjunto = set(ids)
        for c in self.conexiones:
            if c.origen not in conjunto:
                errores.append(
                    f"La conexión referencia un origen inexistente: {c.origen!r}"
                )
            if c.destino not in conjunto:
                errores.append(
                    f"La conexión referencia un destino inexistente: {c.destino!r}"
                )
            if c.origen == c.destino:
                errores.append(f"Auto-conexión en el nodo {c.origen!r}")

        if errores:
            return ValidacionFlujo(valido=False, errores=errores)

        # Orden topológico (Kahn). Un ciclo impide ejecutar el flujo.
        entrantes: dict[str, int] = {i: 0 for i in ids}
        adyacencia: dict[str, list[str]] = {i: [] for i in ids}
        for c in self.conexiones:
            adyacencia[c.origen].append(c.destino)
            entrantes[c.destino] += 1
        cola = sorted(i for i in ids if entrantes[i] == 0)
        orden: list[str] = []
        while cola:
            actual = cola.pop(0)
            orden.append(actual)
            for siguiente in sorted(adyacencia[actual]):
                entrantes[siguiente] -= 1
                if entrantes[siguiente] == 0:
                    cola.append(siguiente)
        if len(orden) != len(ids):
            erroneos = sorted(set(ids) - set(orden))
            errores.append(
                f"El flujo contiene un ciclo. Nodos implicados: {erroneos}"
            )
            return ValidacionFlujo(
                valido=False, errores=errores, advertencias=advertencias
            )

        # Alcanzabilidad desde las raíces.
        alcanzables = set(orden)
        inalcanzables = sorted(set(ids) - alcanzables)
        if inalcanzables:
            advertencias.append(
                f"Nodos no alcanzables desde ninguna raíz: {inalcanzables}"
            )

        # Coherencia de entradas/salidas entre nodos conectados: toda salida
        # consumida debe haber sido producida antes.
        producidas: set[str] = set()
        for nodo_id in orden:
            nodo = next(n for n in self.nodos if n.nodo_id == nodo_id)
            faltantes = [e for e in nodo.entradas if e not in producidas]
            if faltantes:
                advertencias.append(
                    f"El nodo {nodo_id!r} consume entradas no producidas por "
                    f"ningún nodo anterior: {faltantes}"
                )
            producidas.update(nodo.salidas)

        if not any(n.tipo == "fin" for n in self.nodos):
            advertencias.append(
                "El flujo no declara un nodo de fin. Se acepta, pero la "
                "terminación queda implícita."
            )
        return ValidacionFlujo(
            valido=True, errores=errores, advertencias=advertencias,
            orden_topologico=orden,
        )

    def nodos_que_consultan(self, campo: str) -> list[str]:
        """Nodos que pueden ver un campo. Base del control de ceguera (RF-058)."""
        return [
            n.nodo_id for n in self.nodos
            if campo in n.campos_visibles or (
                not n.campos_visibles and campo not in n.campos_ocultos
            )
        ]

    def como_diccionario(self) -> dict[str, Any]:
        return {
            "workflow_id": self.workflow_id,
            "nombre": self.nombre,
            "modalidad": self.modalidad,
            "descripcion": self.descripcion,
            "nodos": [n.como_diccionario() for n in self.nodos],
            "conexiones": [c.como_diccionario() for c in self.conexiones],
            "variables_autorizadas": list(self.variables_autorizadas),
            "parametros": dict(self.parametros),
            "version": self.version,
            "estado_version": self.estado_version,
            "hash_contenido": self.hash_contenido,
        }

    def contenido(self) -> dict[str, Any]:
        d = self.como_diccionario()
        for k in ("version", "estado_version", "hash_contenido"):
            d.pop(k, None)
        return d


# ---------------------------------------------------------------------------
# Flujos experimentales iniciales (sección 6.4 de la especificación)
# ---------------------------------------------------------------------------


def flujo_humano() -> Workflow:
    """Flujo A — Humano: evaluador A, evaluador B independiente, adjudicador C.

    Ceguera declarada de forma completa: A no ve el voto de B ni la
    adjudicación de C; B no ve el voto de A ni la adjudicación de C. Sin
    declarar ``voto_c`` como oculto, A y B podrían consultar la adjudicación y
    la independencia sería sólo nominal.
    """
    nodos = [
        Nodo("n1", "evaluacion_humana", "Evaluación A",
             parametros={"evaluador": "A", "independiente": True},
             entradas=["unidad"], salidas=["voto_a"],
             campos_ocultos=["prediccion_agente", "voto_b", "voto_c",
                             "categoria_referencia"]),
        Nodo("n2", "evaluacion_humana", "Evaluación B",
             parametros={"evaluador": "B", "independiente": True},
             entradas=["unidad"], salidas=["voto_b"],
             campos_ocultos=["prediccion_agente", "voto_a", "voto_c",
                             "categoria_referencia"]),
        Nodo("n3", "condicion", "¿Discrepancia A-B?",
             entradas=["voto_a", "voto_b"], salidas=["discrepancia"],
             campos_ocultos=["prediccion_agente"]),
        Nodo("n4", "adjudicacion", "Adjudicación C",
             parametros={"evaluador": "C"},
             entradas=["voto_a", "voto_b"], salidas=["voto_c"],
             campos_ocultos=["prediccion_agente", "categoria_referencia"]),
        Nodo("n5", "punto_control", "Registro append-only",
             entradas=["voto_a", "voto_b", "voto_c"], salidas=["registro"]),
        Nodo("n6", "fin", "Resultado del flujo"),
    ]
    conexiones = [
        Conexion("n1", "n3"), Conexion("n2", "n3"),
        Conexion("n3", "n4", condicion="discrepancia == True"),
        Conexion("n1", "n5"), Conexion("n2", "n5"),
        Conexion("n4", "n5"), Conexion("n5", "n6"),
    ]
    return Workflow(
        workflow_id="FLUJO_A_HUMANO", nombre="Flujo A — Humano",
        modalidad="HUMANO",
        descripcion=(
            "Dos evaluaciones humanas independientes con adjudicación cuando el "
            "protocolo la establece. Conserva votos originales y adjudicación."
        ),
        nodos=nodos, conexiones=conexiones,
    )


def flujo_agentico() -> Workflow:
    """Flujo B — Agéntico: coordinador + agentes especializados + agregación."""
    nodos = [
        Nodo("n1", "agente", "Coordinador", referencia=None,
             entradas=["unidad", "evidencia_autorizada"],
             salidas=["plan"], campos_ocultos=["categoria_referencia"]),
        Nodo("n2", "subagente", "Fase F1", referencia="F1",
             entradas=["plan"], salidas=["senal_f1"],
             campos_ocultos=["categoria_referencia"]),
        Nodo("n3", "subagente", "Fase F2", referencia="F2",
             entradas=["plan"], salidas=["senal_f2"],
             campos_ocultos=["categoria_referencia"]),
        Nodo("n4", "transformacion_datos", "Combinar señales",
             entradas=["senal_f1", "senal_f2"], salidas=["p_raw"]),
        Nodo("n5", "decision", "Decisión con umbral",
             entradas=["p_raw"], salidas=["decision", "p_declarada"]),
        Nodo("n6", "punto_control", "Trazabilidad de la ejecución",
             entradas=["p_raw", "decision"], salidas=["run_id"]),
        Nodo("n7", "fin", "Resultado del flujo"),
    ]
    conexiones = [
        Conexion("n1", "n2"), Conexion("n1", "n3"),
        Conexion("n2", "n4"), Conexion("n3", "n4"),
        Conexion("n4", "n5"), Conexion("n5", "n6"), Conexion("n6", "n7"),
    ]
    return Workflow(
        workflow_id="FLUJO_B_AGENTICO", nombre="Flujo B — Agéntico",
        modalidad="AGENTICO",
        descripcion=(
            "Coordinador con agentes especializados por fase, agregación de "
            "señales y decisión con probabilidad declarada."
        ),
        nodos=nodos, conexiones=conexiones,
    )


def flujo_hibrido() -> Workflow:
    """Flujo C — Híbrido HITL: propuesta agéntica + revisión humana."""
    nodos = [
        Nodo("n1", "agente", "Análisis agéntico inicial",
             entradas=["unidad", "evidencia_autorizada"],
             salidas=["propuesta", "incertidumbre"],
             campos_ocultos=["categoria_referencia"]),
        Nodo("n2", "punto_control", "Propuesta con evidencias",
             entradas=["propuesta", "incertidumbre"],
             salidas=["propuesta_auditable"]),
        Nodo("n3", "evaluacion_humana", "Revisión humana",
             entradas=["propuesta_auditable"],
             salidas=["aceptacion", "justificacion"],
             campos_ocultos=["categoria_referencia"]),
        Nodo("n4", "regla", "Regla de aceptación/modificación/rechazo",
             entradas=["aceptacion"], salidas=["decision_final"]),
        Nodo("n5", "punto_control", "Registro de la intervención",
             entradas=["decision_final", "justificacion"],
             salidas=["registro_hitl"]),
        Nodo("n6", "fin", "Resultado del flujo"),
    ]
    conexiones = [
        Conexion("n1", "n2"), Conexion("n2", "n3"), Conexion("n3", "n4"),
        Conexion("n4", "n5"), Conexion("n5", "n6"),
    ]
    return Workflow(
        workflow_id="FLUJO_C_HIBRIDO", nombre="Flujo C — Híbrido HITL",
        modalidad="HIBRIDO",
        descripcion=(
            "Los agentes producen una propuesta con evidencias e incertidumbre; "
            "el humano acepta, modifica o rechaza. Se registra la intervención "
            "y su justificación."
        ),
        nodos=nodos, conexiones=conexiones,
    )


def flujo_multiagente() -> Workflow:
    """Flujo D — Agéntico multiagente con auditor independiente."""
    nodos = [
        Nodo("n1", "agente", "Rol especializado 1", referencia="F1",
             entradas=["unidad"], salidas=["senal_1"],
             campos_ocultos=["categoria_referencia"]),
        Nodo("n2", "agente", "Rol especializado 2", referencia="F2",
             entradas=["unidad"], salidas=["senal_2"],
             campos_ocultos=["categoria_referencia"]),
        Nodo("n3", "transformacion_datos", "Contrato de intercambio",
             entradas=["senal_1", "senal_2"], salidas=["senales_combinadas"]),
        Nodo("n4", "decision", "Juicio final",
             entradas=["senales_combinadas"], salidas=["juicio", "p_declarada"]),
        Nodo("n5", "agente", "Auditor independiente",
             entradas=["juicio", "senales_combinadas"], salidas=["hallazgos"],
             campos_ocultos=["categoria_referencia"],
             parametros={"independiente_del_constructor": True}),
        Nodo("n6", "fin", "Resultado del flujo"),
    ]
    conexiones = [
        Conexion("n1", "n3"), Conexion("n2", "n3"), Conexion("n3", "n4"),
        Conexion("n4", "n5"), Conexion("n5", "n6"),
    ]
    return Workflow(
        workflow_id="FLUJO_D_MULTIAGENTE", nombre="Flujo D — Multiagente",
        modalidad="MULTIAGENTE",
        descripcion=(
            "Varios roles especializados intercambian resultados mediante "
            "contratos definidos; un auditor independiente examina la "
            "trazabilidad y las posibles fallas."
        ),
        nodos=nodos, conexiones=conexiones,
    )


def flujos_iniciales() -> list[Workflow]:
    """Los cuatro flujos experimentales iniciales, configurables."""
    return [flujo_humano(), flujo_agentico(), flujo_hibrido(), flujo_multiagente()]


# ---------------------------------------------------------------------------
# Validación de ceguera (RF-058, regla 8)
# ---------------------------------------------------------------------------


def verificar_ceguera(
    workflow: Workflow,
    *,
    nodos_ciegos: Sequence[str],
    campos_prohibidos: Sequence[str],
) -> dict[str, Any]:
    """Verifica que los nodos ciegos no puedan consultar campos prohibidos.

    Motivo: la regla 8 prohíbe que el agente evaluador conozca una referencia
    que debe permanecer ciega, y RF-058 exige ceguera de A y B respecto de las
    predicciones de los agentes y del otro evaluador.

    Semántica de ``campos_prohibidos``
    ----------------------------------
    Un nodo **produce** sus propias salidas; verificar un nodo contra su propio
    resultado no es una comprobación de ceguera, es un error de uso. Por eso
    este verificador **ignora** todo campo prohibido que el propio nodo declare
    como salida, y lo reporta en ``campos_excluidos_por_ser_salida_propia`` para
    que la decisión quede explícita y auditable en lugar de silenciosa.

    Si se quiere comprobar que un nodo no ve el voto de OTRO evaluador, ese voto
    debe figurar en ``campos_prohibidos`` y no ser salida del nodo evaluado.
    """
    violaciones: list[dict[str, Any]] = []
    excluidos: dict[str, list[str]] = {}
    for nodo in workflow.nodos:
        if nodo.nodo_id not in nodos_ciegos:
            continue
        propios = set(nodo.salidas)
        for campo in campos_prohibidos:
            if campo in propios:
                # El nodo genera este campo: no es fuga, es su propio resultado.
                excluidos.setdefault(nodo.nodo_id, []).append(campo)
                continue
            visible_explicito = campo in nodo.campos_visibles
            no_oculto = campo not in nodo.campos_ocultos
            # Si no hay lista blanca y el campo no está oculto, el nodo lo ve.
            lo_ve = visible_explicito or (not nodo.campos_visibles and no_oculto)
            if lo_ve:
                violaciones.append(
                    {
                        "nodo_id": nodo.nodo_id,
                        "nombre": nodo.nombre,
                        "campo": campo,
                        "motivo": (
                            "El campo aparece en campos_visibles"
                            if visible_explicito
                            else "El campo no está en campos_ocultos y el nodo "
                                 "no declara lista blanca"
                        ),
                    }
                )
    return {
        "cumple": not violaciones,
        "nodos_ciegos_verificados": list(nodos_ciegos),
        "campos_prohibidos": list(campos_prohibidos),
        "campos_excluidos_por_ser_salida_propia": excluidos,
        "violaciones": violaciones,
        "veredicto": "PASA" if not violaciones else "NO_CUMPLE",
    }


def campos_prohibidos_para_evaluador(
    workflow: Workflow, nodo_evaluador: str
) -> list[str]:
    """Deriva los campos que un evaluador NO debe ver, según el propio flujo.

    Se consideran prohibidos: la salida de los nodos de evaluación humana
    distintos del evaluado y la salida de los nodos agénticos cuando el
    protocolo exige ceguera respecto de las predicciones de los agentes.
    """
    prohibidos: set[str] = set()
    for nodo in workflow.nodos:
        if nodo.nodo_id == nodo_evaluador:
            continue
        if nodo.tipo in ("evaluacion_humana", "agente", "subagente", "decision"):
            prohibidos.update(nodo.salidas)
        if nodo.tipo == "adjudicacion":
            prohibidos.update(nodo.salidas)
    return sorted(prohibidos)
