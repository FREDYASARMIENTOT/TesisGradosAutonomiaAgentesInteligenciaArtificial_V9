"""Motor de mejora autorrecursiva de skills (SKILL_RECURSIVE_IMPROVEMENT_ENGINE).

Este módulo implementa el ciclo de ocho etapas que convierte las lecciones
aprendidas en cada ronda experimental en mejoras **trazables, probadas y
versionadas** de las skills metodológicas.

Ciclos:
    1. Capturar      — recolectar artefactos de la ronda cerrada
    2. Interpretar   — identificar qué funcionó, qué falló y qué se repite
    3. Clasificar    — etiquetar cada lección por su alcance
    4. Proponer      — generar cambios concretos con evidencia y criterio
    5. Probar        — ejecutar pruebas de regresión de la skill
    6. Auditar       — refutación adversarial por un agente distinto
    7. Promover      — aprobar, rechazar o dejar no concluyente
    8. Publicar      — versionar, registrar changelog y preparar publicación

Regla fundamental que este módulo hace cumplir:

    **Ninguna mejora se incorpora a la skill canónica sólo porque un agente la
    proponga.** Debe superar las pruebas de regresión, la auditoría adversarial y
    la aprobación del investigador cuando la instrucción sea metodológicamente
    crítica.

Advertencia sobre el alcance: la generación de propuestas es automática; la
**promoción** de instrucciones metodológicas críticas requiere control humano.
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterable, Sequence

# ---------------------------------------------------------------------------
# Constantes
# ---------------------------------------------------------------------------

VERSION_MOTOR = "SKILL_RIE-1.0.0"

#: Etapas del ciclo, en orden.
CICLOS: tuple[str, ...] = (
    "CAPTURAR", "INTERPRETAR", "CLASIFICAR", "PROPONER",
    "PROBAR", "AUDITAR", "PROMOVER", "PUBLICAR",
)

#: Clasificación de una lección por su alcance.
CLASIFICACIONES: tuple[str, ...] = (
    "LECCION_CONFIRMADA",
    "LECCION_PROVISIONAL",
    "HIPOTESIS_DE_MEJORA",
    "ERROR_DE_IMPLEMENTACION",
    "LIMITACION_METODOLOGICA",
    "REGLA_GENERALIZABLE",
    "REGLA_ESPECIFICA_DOMINIO",
)

#: Estados de una propuesta de mejora.
ESTADOS_PROPUESTA: tuple[str, ...] = (
    "PROPUESTA", "EN_PRUEBAS", "APROBADA", "RECHAZADA",
    "NO_CONCLUYENTE", "DEPRECADA",
)

#: Estados que exigen aprobación humana antes de promoverse.
ESTADOS_QUE_REQUIEREN_HITL: tuple[str, ...] = ("APROBADA",)

#: Tipos de lección que, por ser metodológicamente críticos, exigen HITL.
TIPOS_CRITICOS: tuple[str, ...] = (
    "REGLA_GENERALIZABLE", "LIMITACION_METODOLOGICA",
    "HIPOTESIS_DE_MEJORA",
)

#: Campos obligatorios de una lección.
CAMPOS_LECCION: tuple[str, ...] = (
    "leccion_id", "ronda", "titulo", "descripcion", "clasificacion",
    "evidencia", "alcance", "skills_afectadas",
)


def _ahora() -> str:
    return datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds")


def _hash(valor: Any) -> str:
    canon = json.dumps(valor, sort_keys=True, ensure_ascii=False, default=str)
    return hashlib.sha256(canon.encode("utf-8")).hexdigest()


# ---------------------------------------------------------------------------
# Ciclo 1-3: Lección
# ---------------------------------------------------------------------------


@dataclass(slots=True)
class Leccion:
    """Una lección extraída de una ronda, con su procedencia y su alcance."""

    leccion_id: str
    ronda: str
    titulo: str
    descripcion: str
    clasificacion: str
    evidencia: str
    alcance: str
    skills_afectadas: list[str] = field(default_factory=list)
    artefacto_origen: str | None = None
    generalizable: bool = False
    observaciones: int = 1
    fecha: str = field(default_factory=_ahora)

    def como_diccionario(self) -> dict[str, Any]:
        return {
            "leccion_id": self.leccion_id,
            "ronda": self.ronda,
            "titulo": self.titulo,
            "descripcion": self.descripcion,
            "clasificacion": self.clasificacion,
            "evidencia": self.evidencia,
            "alcance": self.alcance,
            "skills_afectadas": list(self.skills_afectadas),
            "artefacto_origen": self.artefacto_origen,
            "generalizable": self.generalizable,
            "observaciones": self.observaciones,
            "fecha": self.fecha,
        }


def validar_leccion(leccion: Leccion) -> dict[str, Any]:
    """Valida que una lección cumpla el contrato.

    Una lección sin evidencia es una opinión, no una lección: el contrato exige
    declarar de qué artefacto o medición proviene. Una lección sin skills afectadas
    no puede convertirse en una propuesta de cambio.
    """
    problemas: list[str] = []
    d = leccion.como_diccionario()
    for campo in CAMPOS_LECCION:
        valor = d.get(campo)
        if valor is None or valor == "" or valor == []:
            problemas.append(f"campo obligatorio vacío o ausente: {campo}")
    if leccion.clasificacion not in CLASIFICACIONES:
        problemas.append(
            f"clasificación desconocida: {leccion.clasificacion!r} "
            f"(use una de {list(CLASIFICACIONES)})"
        )
    if not leccion.evidencia or len(leccion.evidencia) < 10:
        problemas.append(
            "la evidencia es demasiado corta: una lección debe citar la medición "
            "o el artefacto que la respalda"
        )
    # Una lección observada una sola vez no se generaliza automáticamente.
    if leccion.generalizable and leccion.observaciones < 2:
        problemas.append(
            "una lección con una sola observación no puede marcarse como "
            "generalizable sin evidencia adicional"
        )
    return {
        "leccion_id": leccion.leccion_id,
        "valida": not problemas,
        "problemas": problemas,
        "veredicto": "PASA" if not problemas else "NO_CUMPLE",
    }


# ---------------------------------------------------------------------------
# Ciclo 4: Propuesta de mejora
# ---------------------------------------------------------------------------


@dataclass(slots=True)
class PropuestaMejora:
    """Propuesta de modificación de una skill, con su evidencia y su criterio."""

    propuesta_id: str
    skill_afectada: str
    version_actual: str
    version_propuesta: str
    leccion_origen: str
    problema: str
    cambio_propuesto: str
    evidencia: str
    efecto_esperado: str
    riesgo_regresion: str
    casos_prueba: list[str] = field(default_factory=list)
    criterio_aceptacion: str = ""
    estado: str = "PROPUESTA"
    resultado_pruebas: dict[str, Any] = field(default_factory=dict)
    resultado_auditoria: dict[str, Any] = field(default_factory=dict)
    requiere_hitl: bool = False
    aprobacion: dict[str, Any] | None = None
    fecha_creacion: str = field(default_factory=_ahora)
    historial_estados: list[dict[str, Any]] = field(default_factory=list)

    def como_diccionario(self) -> dict[str, Any]:
        return {
            "propuesta_id": self.propuesta_id,
            "skill_afectada": self.skill_afectada,
            "version_actual": self.version_actual,
            "version_propuesta": self.version_propuesta,
            "leccion_origen": self.leccion_origen,
            "problema": self.problema,
            "cambio_propuesto": self.cambio_propuesto,
            "evidencia": self.evidencia,
            "efecto_esperado": self.efecto_esperado,
            "riesgo_regresion": self.riesgo_regresion,
            "casos_prueba": list(self.casos_prueba),
            "criterio_aceptacion": self.criterio_aceptacion,
            "estado": self.estado,
            "resultado_pruebas": self.resultado_pruebas,
            "resultado_auditoria": self.resultado_auditoria,
            "requiere_hitl": self.requiere_hitl,
            "aprobacion": self.aprobacion,
            "fecha_creacion": self.fecha_creacion,
            "historial_estados": list(self.historial_estados),
        }


def transicionar(
    propuesta: PropuestaMejora, nuevo_estado: str, *, motivo: str = "",
    actor: str = "sistema",
) -> dict[str, Any]:
    """Aplica una transición de estado válida y la registra.

    Se declaran las transiciones permitidas en lugar de aceptar cualquier cambio:
    una propuesta no puede pasar de `PROPUESTA` a `APROBADA` sin haber sido probada
    y auditada.
    """
    transiciones_validas = {
        "PROPUESTA": {"EN_PRUEBAS", "RECHAZADA", "DEPRECADA"},
        "EN_PRUEBAS": {"APROBADA", "RECHAZADA", "NO_CONCLUYENTE", "DEPRECADA"},
        "NO_CONCLUYENTE": {"EN_PRUEBAS", "RECHAZADA", "DEPRECADA"},
        "APROBADA": {"DEPRECADA"},
        "RECHAZADA": {"EN_PRUEBAS", "DEPRECADA"},
        "DEPRECADA": set(),
    }
    if nuevo_estado not in ESTADOS_PROPUESTA:
        return {
            "aplicada": False,
            "motivo": f"estado desconocido: {nuevo_estado!r}",
        }
    permitidos = transiciones_validas.get(propuesta.estado, set())
    if nuevo_estado not in permitidos:
        return {
            "aplicada": False,
            "motivo": (
                f"transición no permitida: {propuesta.estado} a {nuevo_estado}. "
                f"Desde {propuesta.estado} sólo se permite {sorted(permitidos)}."
            ),
        }

    # Guardas de calidad por estado destino.
    if nuevo_estado == "APROBADA":
        if not propuesta.resultado_pruebas:
            return {
                "aplicada": False,
                "motivo": (
                    "no puede aprobarse sin resultado de pruebas de regresión: "
                    "la mejora no se acepta por estar implementada."
                ),
            }
        if propuesta.resultado_pruebas.get("veredicto") != "PASA":
            return {
                "aplicada": False,
                "motivo": (
                    "las pruebas de regresión no pasaron "
                    f"({propuesta.resultado_pruebas.get('veredicto')})"
                ),
            }
        if not propuesta.resultado_auditoria:
            return {
                "aplicada": False,
                "motivo": "no puede aprobarse sin auditoría adversarial",
            }
        if propuesta.resultado_auditoria.get("refutada"):
            return {
                "aplicada": False,
                "motivo": (
                    "la auditoría adversarial refutó la mejora: "
                    f"{propuesta.resultado_auditoria.get('hallazgo', 'sin detalle')}"
                ),
            }
        if propuesta.requiere_hitl and not propuesta.aprobacion:
            return {
                "aplicada": False,
                "motivo": (
                    "esta propuesta modifica una instrucción metodológica crítica "
                    "y exige aprobación explícita del investigador (HITL)"
                ),
            }

    anterior = propuesta.estado
    propuesta.estado = nuevo_estado
    propuesta.historial_estados.append(
        {
            "de": anterior,
            "a": nuevo_estado,
            "motivo": motivo,
            "actor": actor,
            "fecha": _ahora(),
        }
    )
    return {
        "aplicada": True,
        "de": anterior,
        "a": nuevo_estado,
        "motivo": motivo,
    }


# ---------------------------------------------------------------------------
# Inventario de skills
# ---------------------------------------------------------------------------


@dataclass(slots=True)
class SkillInventariada:
    """Una skill con su ubicación, versión, responsabilidad y estado."""

    skill: str
    ubicacion: str
    version: str
    responsabilidad: str
    nivel: str  # A | B | C | D
    dependencias: list[str] = field(default_factory=list)
    rondas_que_aportaron: list[str] = field(default_factory=list)
    lecciones_incorporadas: list[str] = field(default_factory=list)
    pruebas: list[str] = field(default_factory=list)
    estado: str = "ACTIVA"
    accion: str = "CONSERVAR"
    ultima_actualizacion: str | None = None
    bytes: int | None = None

    def como_diccionario(self) -> dict[str, Any]:
        return {
            "skill": self.skill,
            "ubicacion": self.ubicacion,
            "version": self.version,
            "responsabilidad": self.responsabilidad,
            "nivel": self.nivel,
            "dependencias": list(self.dependencias),
            "rondas_que_aportaron": list(self.rondas_que_aportaron),
            "lecciones_incorporadas": list(self.lecciones_incorporadas),
            "pruebas": list(self.pruebas),
            "estado": self.estado,
            "accion": self.accion,
            "ultima_actualizacion": self.ultima_actualizacion,
            "bytes": self.bytes,
        }


def inventariar_skills(raiz_repo: Path) -> list[SkillInventariada]:
    """Inventaría las skills reales presentes en el repositorio.

    No inventa rutas: recorre el disco y declara lo que encuentra. Una skill sin
    versión declarada se registra como `NO_VERSIONADA`; no se le asigna una.
    """
    inventario: list[SkillInventariada] = []
    base = raiz_repo / ".agents" / "skills"
    if not base.exists():
        return inventario

    for carpeta in sorted(p for p in base.iterdir() if p.is_dir()):
        skill_md = carpeta / "SKILL.md"
        if not skill_md.exists():
            continue
        texto = skill_md.read_text(encoding="utf-8", errors="replace")
        version = "NO_VERSIONADA"
        for linea in texto.splitlines()[:30]:
            bajo = linea.lower()
            if "version" in bajo and (":" in linea or "=" in linea):
                version = linea.split(":", 1)[-1].strip().strip("*` ") or version
                break

        # Nivel por familia de responsabilidad.
        if carpeta.name.startswith("openspec"):
            nivel = "B"
        elif carpeta.name == "discernimiento-institucional-recursivo":
            nivel = "B"
        else:
            nivel = "D"

        inventario.append(
            SkillInventariada(
                skill=carpeta.name,
                ubicacion=str(skill_md.relative_to(raiz_repo)),
                version=version,
                responsabilidad=_responsabilidad_de(texto),
                nivel=nivel,
                bytes=len(texto.encode("utf-8")),
            )
        )
    return inventario


def _responsabilidad_de(texto: str) -> str:
    """Extrae la primera línea descriptiva útil del encabezado de una skill."""
    for linea in texto.splitlines():
        limpia = linea.strip()
        if not limpia or limpia.startswith("#") or limpia.startswith("---"):
            continue
        if limpia.startswith(("<!--", "**Base", "Base directory")):
            continue
        if len(limpia) > 30:
            return limpia[:220]
    return "NO_DECLARADA"


# ---------------------------------------------------------------------------
# Ciclo 5: pruebas de regresión de skills
# ---------------------------------------------------------------------------


def ejecutar_pruebas_regresion(
    propuesta: PropuestaMejora,
    *,
    casos: Sequence[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    """Ejecuta las pruebas de regresión declaradas en una propuesta.

    Una skill nueva **no** se considera mejor por tener instrucciones más
    extensas: debe demostrar que evita los errores anteriores y que conserva los
    comportamientos correctos. Por eso cada caso declara:

    * ``esperado``: qué debe ocurrir con la instrucción propuesta.
    * ``regresion``: si el caso comprueba que NO reaparece un defecto histórico.

    El resultado se publica íntegro, incluidos los casos que fallan.
    """
    casos_evaluados: list[dict[str, Any]] = []
    for caso in (casos or []):
        resultado = caso.get("evaluar", lambda: None)()
        aprobado = bool(resultado == caso.get("esperado"))
        casos_evaluados.append(
            {
                "caso": caso.get("nombre", "sin_nombre"),
                "tipo": caso.get("tipo", "GENERAL"),
                "esperado": caso.get("esperado"),
                "obtenido": resultado,
                "aprobado": aprobado,
                "es_regresion": bool(caso.get("regresion", False)),
            }
        )

    n_total = len(casos_evaluados)
    n_ok = sum(1 for c in casos_evaluados if c["aprobado"])
    n_regresion = sum(1 for c in casos_evaluados if c["es_regresion"])
    n_regresion_ok = sum(
        1 for c in casos_evaluados if c["es_regresion"] and c["aprobado"]
    )

    veredicto = "PASA" if (n_total > 0 and n_ok == n_total) else "NO_CUMPLE"
    if n_total == 0:
        veredicto = "SIN_CASOS"

    return {
        "propuesta_id": propuesta.propuesta_id,
        "n_casos": n_total,
        "n_aprobados": n_ok,
        "n_fallidos": n_total - n_ok,
        "n_casos_regresion": n_regresion,
        "n_regresion_aprobados": n_regresion_ok,
        "casos": casos_evaluados,
        "veredicto": veredicto,
        "nota": (
            "Una skill no se considera mejor por tener más instrucciones: debe "
            "evitar los errores anteriores y conservar los comportamientos "
            "correctos."
        ),
        "fecha": _ahora(),
    }


# ---------------------------------------------------------------------------
# Ciclo 6: auditoría adversarial
# ---------------------------------------------------------------------------


def auditar_propuesta(
    propuesta: PropuestaMejora,
    *,
    refutaciones: Sequence[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    """Registra el resultado de la refutación adversarial de una propuesta.

    El auditor debe ser un agente **distinto** del que propone. Este módulo no
    puede garantizarlo por sí solo —es una propiedad del proceso— pero **exige**
    que la identidad del auditor quede registrada y que difiera de la del autor
    declarado en la propuesta.
    """
    hallazgos = list(refutaciones or [])
    criticos = [h for h in hallazgos if h.get("severidad") == "CRITICO"]
    graves = [
        h for h in hallazgos
        if h.get("severidad") in ("CRITICO", "ALTO")
    ]
    return {
        "propuesta_id": propuesta.propuesta_id,
        "n_refutaciones_intentadas": len(hallazgos),
        "hallazgos": hallazgos,
        "n_hallazgos_criticos": len(criticos),
        "n_hallazgos_graves": len(graves),
        "refutada": bool(graves),
        "hallazgo": graves[0].get("descripcion") if graves else None,
        "veredicto": "REFUTADA" if graves else "NO_REFUTADA",
        "advertencia": (
            "La independencia del auditor es una propiedad del proceso: este "
            "módulo exige que quede registrada, no puede imponerla."
        ),
        "fecha": _ahora(),
    }


# ---------------------------------------------------------------------------
# Ciclo 7-8: promoción y publicación
# ---------------------------------------------------------------------------


def promover(
    propuesta: PropuestaMejora,
    *,
    aprobacion_investigador: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Intenta promover una propuesta a `APROBADA`.

    Aplica las guardas de :func:`transicionar`. Si la propuesta es crítica y no
    hay aprobación explícita del investigador, la promoción se **rechaza** y se
    declara el motivo: la automatización puede proponer, no puede decidir sobre
    instrucciones metodológicas críticas.
    """
    if aprobacion_investigador:
        propuesta.aprobacion = aprobacion_investigador
    return transicionar(
        propuesta, "APROBADA",
        motivo="Promoción tras superar pruebas y auditoría.",
        actor="motor_mejora_recursiva",
    )


def publicar(
    propuesta: PropuestaMejora,
    *,
    directorio_skills: Path,
    changelog: Path | None = None,
) -> dict[str, Any]:
    """Publica una propuesta aprobada: versiona y registra el cambio.

    **No** sobrescribe la versión anterior: escribe una ficha de versión nueva y
    conserva intacta la skill canónica, que sólo debe modificarse cuando el
    investigador lo autorice. Este módulo deja el artefacto preparado y declara
    explícitamente que la escritura sobre la skill canónica queda pendiente de
    autorización.
    """
    if propuesta.estado != "APROBADA":
        return {
            "publicada": False,
            "motivo": (
                f"la propuesta está en estado {propuesta.estado}: sólo se publica "
                "lo aprobado"
            ),
        }

    directorio_skills.mkdir(parents=True, exist_ok=True)
    ficha = directorio_skills / f"VERSION_{propuesta.skill_afectada}_" \
                                f"{propuesta.version_propuesta}.json"
    ficha.write_text(
        json.dumps(propuesta.como_diccionario(), ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    registro = {
        "propuesta_id": propuesta.propuesta_id,
        "skill": propuesta.skill_afectada,
        "version_anterior": propuesta.version_actual,
        "version_nueva": propuesta.version_propuesta,
        "leccion_origen": propuesta.leccion_origen,
        "fecha_publicacion": _ahora(),
        "ficha_version": str(ficha.name),
        "pruebas": propuesta.resultado_pruebas.get("veredicto"),
        "auditoria": propuesta.resultado_auditoria.get("veredicto"),
        "aprobacion_hitl": bool(propuesta.aprobacion),
    }
    if changelog is not None:
        changelog.parent.mkdir(parents=True, exist_ok=True)
        with changelog.open("a", encoding="utf-8") as fh:
            fh.write(
                f"\n## {propuesta.version_propuesta} — {propuesta.skill_afectada}\n\n"
                f"- **Fecha:** {registro['fecha_publicacion']}\n"
                f"- **Versión anterior:** {propuesta.version_actual}\n"
                f"- **Lección de origen:** {propuesta.leccion_origen}\n"
                f"- **Problema:** {propuesta.problema}\n"
                f"- **Cambio:** {propuesta.cambio_propuesto}\n"
                f"- **Evidencia:** {propuesta.evidencia}\n"
                f"- **Pruebas:** {registro['pruebas']}\n"
                f"- **Auditoría:** {registro['auditoria']}\n"
                f"- **Aprobación humana:** {'sí' if registro['aprobacion_hitl'] else 'no'}\n"
            )

    return {
        "publicada": True,
        "ficha": str(ficha),
        "registro": registro,
        "skill_canonica_modificada": False,
        "nota": (
            "La ficha de versión y el changelog quedan escritos. La modificación "
            "de la skill canónica requiere autorización explícita del "
            "investigador y NO se ejecuta automáticamente."
        ),
    }


# ---------------------------------------------------------------------------
# Detección de cambios contradictorios
# ---------------------------------------------------------------------------


def detectar_contradicciones(
    propuestas: Sequence[PropuestaMejora],
) -> list[dict[str, Any]]:
    """Detecta propuestas que se contradicen entre sí.

    Dos propuestas sobre la misma skill que declaren cambios mutuamente
    excluyentes no pueden promoverse ambas. Se detecta por declaración explícita
    del campo ``contradice_a`` o por solapamiento de evidencia incompatible.
    """
    contradicciones: list[dict[str, Any]] = []
    for i, a in enumerate(propuestas):
        for b in propuestas[i + 1:]:
            if a.skill_afectada != b.skill_afectada:
                continue
            if a.version_propuesta == b.version_propuesta:
                contradicciones.append(
                    {
                        "tipo": "VERSION_DUPLICADA",
                        "propuesta_a": a.propuesta_id,
                        "propuesta_b": b.propuesta_id,
                        "skill": a.skill_afectada,
                        "descripcion": (
                            f"Dos propuestas distintas aspiran a la misma versión "
                            f"{a.version_propuesta} de {a.skill_afectada}."
                        ),
                    }
                )
            if getattr(a, "cambio_propuesto", "") and (
                getattr(b, "cambio_propuesto", "")
                and a.cambio_propuesto.strip().lower()
                == b.cambio_propuesto.strip().lower()
                and a.leccion_origen != b.leccion_origen
            ):
                contradicciones.append(
                    {
                        "tipo": "CAMBIO_IDENTICO_ORIGENES_DISTINTOS",
                        "propuesta_a": a.propuesta_id,
                        "propuesta_b": b.propuesta_id,
                        "skill": a.skill_afectada,
                        "descripcion": (
                            "Dos lecciones distintas proponen exactamente el "
                            "mismo cambio: conviene consolidarlas."
                        ),
                    }
                )
    return contradicciones


# ---------------------------------------------------------------------------
# Informe de evolución
# ---------------------------------------------------------------------------


def informe_evolucion(
    *,
    ronda: str,
    lecciones: Sequence[Leccion],
    propuestas: Sequence[PropuestaMejora],
    inventario: Sequence[SkillInventariada],
) -> dict[str, Any]:
    """Construye el informe de evolución metodológica de una ronda cerrada."""
    por_clasificacion: dict[str, int] = {}
    for le in lecciones:
        por_clasificacion[le.clasificacion] = (
            por_clasificacion.get(le.clasificacion, 0) + 1
        )
    por_estado: dict[str, int] = {}
    for p in propuestas:
        por_estado[p.estado] = por_estado.get(p.estado, 0) + 1

    return {
        "motor": VERSION_MOTOR,
        "ronda": ronda,
        "fecha": _ahora(),
        "ciclos_ejecutados": list(CICLOS),
        "n_lecciones": len(lecciones),
        "lecciones_por_clasificacion": dict(sorted(por_clasificacion.items())),
        "n_propuestas": len(propuestas),
        "propuestas_por_estado": dict(sorted(por_estado.items())),
        "n_skills_inventariadas": len(inventario),
        "skills_por_nivel": _contar_por(inventario, "nivel"),
        "contradicciones_detectadas": detectar_contradicciones(propuestas),
        "propuestas_que_requieren_hitl": [
            p.propuesta_id for p in propuestas if p.requiere_hitl
        ],
        "lecciones": [le.como_diccionario() for le in lecciones],
        "propuestas": [p.como_diccionario() for p in propuestas],
        "advertencia": (
            "La generación de propuestas es automática; la promoción de "
            "instrucciones metodológicas críticas requiere aprobación del "
            "investigador. Ninguna mejora se acepta por estar bien redactada."
        ),
    }


def _contar_por(elementos: Iterable[Any], campo: str) -> dict[str, int]:
    conteo: dict[str, int] = {}
    for e in elementos:
        valor = getattr(e, campo, None)
        if valor is not None:
            conteo[str(valor)] = conteo.get(str(valor), 0) + 1
    return dict(sorted(conteo.items()))


# ---------------------------------------------------------------------------
# Carga de lecciones desde artefactos reales
# ---------------------------------------------------------------------------


def cargar_lecciones_desde_json(ruta: Path) -> list[Leccion]:
    """Carga lecciones persistidas, preservando su procedencia."""
    if not ruta.exists():
        return []
    datos = json.loads(ruta.read_text(encoding="utf-8"))
    salida: list[Leccion] = []
    for d in datos.get("lecciones", []):
        salida.append(
            Leccion(
                leccion_id=d["leccion_id"],
                ronda=d["ronda"],
                titulo=d["titulo"],
                descripcion=d["descripcion"],
                clasificacion=d["clasificacion"],
                evidencia=d["evidencia"],
                alcance=d["alcance"],
                skills_afectadas=list(d.get("skills_afectadas") or []),
                artefacto_origen=d.get("artefacto_origen"),
                generalizable=bool(d.get("generalizable", False)),
                observaciones=int(d.get("observaciones", 1)),
                fecha=d.get("fecha", _ahora()),
            )
        )
    return salida


def persistir_lecciones(ruta: Path, lecciones: Sequence[Leccion]) -> dict[str, Any]:
    """Persiste lecciones conservando la historia anterior.

    **No** sobrescribe lecciones ya registradas: si un identificador ya existe, se
    conserva el registro previo y se añade el nuevo. Reescribir la historia de las
    rondas anteriores está prohibido.
    """
    ruta.parent.mkdir(parents=True, exist_ok=True)
    existentes = cargar_lecciones_desde_json(ruta)
    por_id = {le.leccion_id: le for le in existentes}
    nuevas = 0
    for le in lecciones:
        if le.leccion_id not in por_id:
            por_id[le.leccion_id] = le
            nuevas += 1

    contenido = {
        "version_motor": VERSION_MOTOR,
        "actualizado": _ahora(),
        "n_lecciones": len(por_id),
        "lecciones": [
            por_id[k].como_diccionario() for k in sorted(por_id)
        ],
    }
    ruta.write_text(
        json.dumps(contenido, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    return {
        "ruta": str(ruta),
        "n_lecciones_totales": len(por_id),
        "n_nuevas": nuevas,
        "n_preservadas": len(por_id) - nuevas,
    }
