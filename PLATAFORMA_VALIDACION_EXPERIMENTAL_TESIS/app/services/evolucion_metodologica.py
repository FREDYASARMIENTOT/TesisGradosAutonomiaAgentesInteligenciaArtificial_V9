"""Servicio de evolución metodológica: skills, lecciones y propuestas.

Este servicio expone al frontend y a los scripts la información del motor de
mejora autorrecursiva, leyendo **artefactos reales** y no valores de demostración.

Regla que el servicio hace cumplir: la información que publica proviene del motor
y de los archivos persistidos. Si un dato no existe, se declara
``NO_DISPONIBLE`` en lugar de rellenarse con un valor supuesto.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from engines.skills_evolution import (
    CLASIFICACIONES,
    ESTADOS_PROPUESTA,
    FAMILIAS,
    VERSION_MOTOR,
    PropuestaMejora,
    cargar_lecciones_desde_json,
    detectar_contradicciones,
    informe_evolucion,
    inventariar_skills,
    lecciones_r01_r06,
    persistir_lecciones,
    publicar,
    transicionar,
    verificar_catalogo,
)

#: Rondas conocidas de la investigación, con su ficha.
RONDAS: dict[str, dict[str, Any]] = {
    "R01": {
        "identificador": "R01",
        "titulo": "Primera ronda experimental",
        "periodo": "NO_DISPONIBLE_EN_ARTEFACTOS_V9",
        "hipotesis": "NO_DISPONIBLE",
        "estado": "HISTORICA",
        "lecciones": ["L-EVIDENCIA-001", "L-UNIDAD-001", "L-REFERENCIA-001"],
        "nota": "Ronda histórica: sus artefactos no residen en V9. Se conserva como antecedente.",
    },
    "R02": {
        "identificador": "R02",
        "titulo": "Simulación CORP 2026-1E",
        "periodo": "2026-1E",
        "hipotesis": "NO_DISPONIBLE",
        "estado": "HISTORICA",
        "lecciones": ["L-CORP-001", "L-PAV-001"],
        "nota": "Ronda histórica. La aplicación la localiza por evidencia convergente.",
    },
    "R03": {
        "identificador": "R03",
        "titulo": "Integración local del experimento 2026-1E",
        "periodo": "2026-1E",
        "hipotesis": "El experimento puede ejecutarse y consultarse localmente",
        "estado": "CERRADA",
        "lecciones": ["L-UNIDAD-001", "L-CORP-001"],
        "nota": "Sprint 01. 434 pruebas en verde al cierre.",
    },
    "R04": {
        "identificador": "R04",
        "titulo": "Reproducibilidad y remediación de seguridad",
        "periodo": "2026-1S",
        "hipotesis": "La reproducibilidad y la privacidad son verificables",
        "estado": "CERRADA",
        "lecciones": ["L-EVIDENCIA-001", "L-REFERENCIA-002"],
        "nota": "Reintento 01 incorporado.",
    },
    "R05": {
        "identificador": "R05",
        "titulo": "Discernimiento institucional configurable",
        "periodo": "2026-1S y 2026-1E",
        "hipotesis": (
            "El discernimiento puede construirse como capacidad de primera clase, "
            "separando núcleo general y perfil de dominio"
        ),
        "estado": "CERRADA",
        "unidades": {"2026-1S": 4274, "2026-1E": 2123},
        "referencia": "Y_REFERENCIA_SINTETICA",
        "limitacion_principal": "EVALUACION_HUMANA_NO_DISPONIBLE",
        "lecciones": [
            "L-EVIDENCIA-001", "L-REFERENCIA-001", "L-CALIBRACION-001",
            "L-PAV-001", "L-CORP-001", "L-BOOTSTRAP-001", "L-GENERALIZACION-001",
            "L-DOMINIO-001", "L-DOMINIO-002",
        ],
        "nota": "909 pruebas en verde como línea base heredada.",
    },
    "R06": {
        "identificador": "R06",
        "titulo": "Simulación de decisiones, calibración y evaluación",
        "periodo": "2026-1S y 2026-1E",
        "hipotesis": (
            "Un algoritmo de discernimiento puede aproximarse funcionalmente al "
            "criterio de un proceso académico cuando sus probabilidades se evalúan "
            "frente a una referencia de decisiones simuladas"
        ),
        "estado": "EJECUTADA",
        "unidades": {"2026-1S": 240, "2026-1E": 240},
        "universo": {"2026-1S": 4274, "2026-1E": 2123},
        "referencia": "Y_REF_SIMULADA",
        "particiones": {"TRAIN": 0.60, "VALIDATION": 0.20, "TEST": 0.20},
        "referencia_estadistica": "EVALUACION_ESTADISTICA_EJECUTADA",
        "limitacion_principal": "VALIDACION_HUMANA_REAL_PENDIENTE",
        "lecciones": [
            "L-UNIDAD-002", "L-EVIDENCIA-002", "L-TEMPORAL-001", "L-TEMPORAL-002",
            "L-CALIBRACION-002", "L-PAV-002", "L-PAV-003", "L-PAV-004",
            "L-CORP-002", "L-BOOTSTRAP-002", "L-AGENTES-001", "L-AGENTES-002",
            "L-AGENTES-003",
        ],
        "nota": (
            "Se detectaron y corrigieron cinco defectos reales durante la "
            "ejecución. R06A rechazada en 2026-1S y aceptada en 2026-1E."
        ),
    },
}


class ServicioEvolucion:
    """Publica el estado de la evolución metodológica."""

    def __init__(self, raiz_repo: Path) -> None:
        self.raiz = Path(raiz_repo)
        self.plataforma = self.raiz / "PLATAFORMA_VALIDACION_EXPERIMENTAL_TESIS"
        self.dir_artefactos = self.plataforma / "artifacts" / "evolucion"
        self.ruta_lecciones = self.dir_artefactos / "LECCIONES_ACUMULADAS.json"
        self.ruta_propuestas = self.dir_artefactos / "PROPUESTAS_MEJORA.json"

    # -- skills -------------------------------------------------------------

    def inventario_skills(self) -> dict[str, Any]:
        inventario = inventariar_skills(self.raiz)
        return {
            "version_motor": VERSION_MOTOR,
            "n_skills": len(inventario),
            "skills": [s.como_diccionario() for s in inventario],
            "skills_por_nivel": _contar(
                [s.nivel for s in inventario]
            ),
            "fuente": "Recorrido real de .agents/skills; no se inventaron rutas.",
        }

    # -- lecciones ----------------------------------------------------------

    def lecciones(self) -> dict[str, Any]:
        """Devuelve el catálogo acumulado de lecciones.

        Si existe el archivo persistido se usa ese (conserva la historia); si no,
        se usa el catálogo del código como semilla declarada.
        """
        persistidas = cargar_lecciones_desde_json(self.ruta_lecciones)
        origen = "ARCHIVO_PERSISTIDO"
        if not persistidas:
            persistidas = lecciones_r01_r06()
            origen = "CATALOGO_EN_CODIGO"
        verificacion = verificar_catalogo()
        por_clasificacion: dict[str, int] = {}
        por_ronda: dict[str, int] = {}
        for le in persistidas:
            por_clasificacion[le.clasificacion] = (
                por_clasificacion.get(le.clasificacion, 0) + 1
            )
            for r in le.ronda.replace("R", "R").split("-"):
                clave = r.strip()
                if clave:
                    por_ronda[clave] = por_ronda.get(clave, 0) + 1
        return {
            "version_motor": VERSION_MOTOR,
            "origen": origen,
            "n_lecciones": len(persistidas),
            "lecciones": [le.como_diccionario() for le in persistidas],
            "por_clasificacion": dict(sorted(por_clasificacion.items())),
            "por_ronda": dict(sorted(por_ronda.items())),
            "clasificaciones_validas": list(CLASIFICACIONES),
            "familias": FAMILIAS,
            "verificacion_catalogo": verificacion,
        }

    def sembrar_lecciones(self) -> dict[str, Any]:
        """Persiste el catálogo del código sin sobrescribir lo ya registrado."""
        return persistir_lecciones(self.ruta_lecciones, lecciones_r01_r06())

    # -- rondas -------------------------------------------------------------

    def rondas(self) -> dict[str, Any]:
        """Devuelve el historial de rondas con sus fichas."""
        return {
            "n_rondas": len(RONDAS),
            "orden_cronologico": sorted(RONDAS),
            "rondas": [RONDAS[k] for k in sorted(RONDAS)],
            "advertencia": (
                "Los resultados de cada ronda se conservan por separado y no se "
                "mezclan. Una lección nueva no modifica retrospectivamente los "
                "resultados ya publicados."
            ),
        }

    # -- propuestas ---------------------------------------------------------

    def propuestas(self) -> dict[str, Any]:
        if not self.ruta_propuestas.exists():
            return {
                "n_propuestas": 0,
                "propuestas": [],
                "estados_validos": list(ESTADOS_PROPUESTA),
                "nota": (
                    "No hay propuestas persistidas. El motor puede generarlas a "
                    "partir de las lecciones."
                ),
            }
        datos = json.loads(self.ruta_propuestas.read_text(encoding="utf-8"))
        return {
            "n_propuestas": len(datos.get("propuestas", [])),
            "propuestas": datos.get("propuestas", []),
            "estados_validos": list(ESTADOS_PROPUESTA),
        }

    def persistir_propuestas(
        self, propuestas: list[PropuestaMejora]
    ) -> dict[str, Any]:
        """Persiste propuestas conservando las anteriores."""
        self.dir_artefactos.mkdir(parents=True, exist_ok=True)
        existentes: list[dict[str, Any]] = []
        if self.ruta_propuestas.exists():
            existentes = json.loads(
                self.ruta_propuestas.read_text(encoding="utf-8")
            ).get("propuestas", [])
        por_id = {p["propuesta_id"]: p for p in existentes}
        nuevas = 0
        for p in propuestas:
            if p.propuesta_id not in por_id:
                por_id[p.propuesta_id] = p.como_diccionario()
                nuevas += 1
            else:
                # Se actualiza el estado: es la evolución de la propuesta, no una
                # reescritura de la historia.
                por_id[p.propuesta_id] = p.como_diccionario()
        contenido = {
            "version_motor": VERSION_MOTOR,
            "n_propuestas": len(por_id),
            "contradicciones": detectar_contradicciones(propuestas),
            "propuestas": [por_id[k] for k in sorted(por_id)],
        }
        self.ruta_propuestas.write_text(
            json.dumps(contenido, ensure_ascii=False, indent=2), encoding="utf-8"
        )
        return {
            "ruta": str(self.ruta_propuestas),
            "n_totales": len(por_id),
            "n_nuevas": nuevas,
        }

    # -- informe ------------------------------------------------------------

    def informe(self) -> dict[str, Any]:
        lecciones = cargar_lecciones_desde_json(self.ruta_lecciones) \
            or lecciones_r01_r06()
        return informe_evolucion(
            ronda="R06", lecciones=lecciones, propuestas=[],
            inventario=inventariar_skills(self.raiz),
        )

    # -- ciclo automático de cierre de ronda --------------------------------

    def ejecutar_cierre_de_ronda(
        self, ronda: str
    ) -> dict[str, Any]:
        """Ejecuta el cierre metodológico de una ronda cerrada.

        Recolecta artefactos, siembra lecciones y publica el informe. **No**
        promueve ninguna mejora: eso exige pruebas, auditoría y, cuando la
        instrucción es crítica, aprobación del investigador.
        """
        pasos: list[dict[str, Any]] = []

        siembra = self.sembrar_lecciones()
        pasos.append({"paso": "CAPTURAR_Y_CLASIFICAR", **siembra})

        inventario = inventariar_skills(self.raiz)
        pasos.append(
            {
                "paso": "INVENTARIAR_SKILLS",
                "n_skills": len(inventario),
            }
        )

        lecciones = cargar_lecciones_desde_json(self.ruta_lecciones)
        afectadas: dict[str, list[str]] = {}
        for le in lecciones:
            for s in le.skills_afectadas:
                afectadas.setdefault(s, []).append(le.leccion_id)
        pasos.append(
            {
                "paso": "IDENTIFICAR_SKILLS_AFECTADAS",
                "skills_afectadas": {k: len(v) for k, v in sorted(afectadas.items())},
            }
        )

        verificacion = verificar_catalogo()
        pasos.append({"paso": "VERIFICAR_CATALOGO", **verificacion})

        return {
            "ronda": ronda,
            "version_motor": VERSION_MOTOR,
            "pasos": pasos,
            "propuestas_generadas": 0,
            "nota": (
                "El cierre siembra lecciones y verifica el catálogo. Las "
                "propuestas de mejora se generan y se prueban por separado; su "
                "promoción requiere auditoría y, si son críticas, aprobación del "
                "investigador."
            ),
        }


def _contar(valores: list[str]) -> dict[str, int]:
    conteo: dict[str, int] = {}
    for v in valores:
        conteo[v] = conteo.get(v, 0) + 1
    return dict(sorted(conteo.items()))
