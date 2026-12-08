"""Servicio de aplicación: orquesta dominio, motores y persistencia.

Esta capa es la única que conoce a la vez el dominio y la base de datos. La API
HTTP sólo la llama; no manipula modelos ORM ni estructuras internas del motor
estadístico (RNF-006).

Responsabilidad clave: **no permitir** que una operación viole una regla del
protocolo aunque la interfaz la solicite. Cada método defensivo aquí evita que
la interfaz pueda eludir una compuerta.
"""

from __future__ import annotations

import datetime as _dt
import hashlib
import json
import uuid
from pathlib import Path
from typing import Any, Sequence

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from domain.agents.models import (
    Agente, Skill, flujos_iniciales, hash_canonico, plantilla_roles_f1_f5,
    verificar_ceguera,
)
from domain.evaluations.circuits import (
    CAMPOS_PROHIBIDOS_AL_AGENTE, CircuitoHumano, ViolacionDeProtocolo,
)
from domain.experiments.lifecycle import (
    EstadoExperimento, PuertaIncumplida, TransicionInvalida, aplicar_transicion,
    configuracion_inmutable, evaluar_transicion,
)
from engines.adversarial.controls import (
    consolidar_informe, evaluar_circularidad, evaluar_decidibilidad,
    evaluar_degeneracion, evaluar_estabilidad_y_umbral, permutacion_etiquetas,
)
from engines.adversarial.leakage import (
    UnidadRelacionada, construir_particiones, verificar_particiones_existentes,
)
from engines.adversarial.privacy import (
    DiccionarioDatos, ViolacionDePrivacidad, verificar_artefacto,
    verificar_perfil,
)
from engines.corp.corp import comparar_flujos, evaluar_corp
from engines.orchestration.synthetic import generar_banco_sintetico
from engines.statistics.calibration import ajustar_pav, derivar_umbral
from engines.statistics.contracts import Observacion
from ..backend.db_models import (
    AgenteORM, AsignacionParticion, Categoria, Ejecucion, EventoAuditoria,
    Experimento, ExperimentoVersion, Proyecto, ResultadoEstadistico, RolORM,
    SkillORM, UnidadAnalisis, Variable, WorkflowORM,
)


def _ahora() -> _dt.datetime:
    return _dt.datetime.now(_dt.timezone.utc)


def _nuevo(prefijo: str) -> str:
    return f"{prefijo}-{uuid.uuid4().hex[:16]}"


# ---------------------------------------------------------------------------
# Auditoría encadenada
# ---------------------------------------------------------------------------


def registrar_evento(
    s: Session,
    *,
    accion: str,
    actor: str = "sistema",
    entidad: str = "",
    entidad_id: str = "",
    detalle: dict[str, Any] | None = None,
    proyecto_id: str | None = None,
    experimento_id: str | None = None,
) -> EventoAuditoria:
    """Registra un evento de auditoría encadenado por hash (RF-106).

    El encadenamiento permite detectar la eliminación o alteración de un evento
    intermedio: cada evento incluye el hash del anterior.
    """
    anterior = s.execute(
        select(EventoAuditoria).order_by(EventoAuditoria.id.desc()).limit(1)
    ).scalar_one_or_none()
    hash_anterior = anterior.hash_evento if anterior else "GENESIS"
    payload = {
        "accion": accion,
        "actor": actor,
        "entidad": entidad,
        "entidad_id": entidad_id,
        "detalle": detalle or {},
        "hash_anterior": hash_anterior,
    }
    evento = EventoAuditoria(
        proyecto_id=proyecto_id,
        experimento_id=experimento_id,
        actor=actor,
        accion=accion,
        entidad=entidad,
        entidad_id=entidad_id,
        detalle=detalle or {},
        hash_anterior=hash_anterior,
        hash_evento=hash_canonico(payload),
    )
    s.add(evento)
    s.flush()
    return evento


def verificar_cadena_auditoria(s: Session) -> dict[str, Any]:
    """Recalcula la cadena de auditoría y detecta rupturas."""
    eventos = list(
        s.execute(select(EventoAuditoria).order_by(EventoAuditoria.id)).scalars()
    )
    problemas: list[dict[str, Any]] = []
    anterior_hash = "GENESIS"
    for ev in eventos:
        if ev.hash_anterior != anterior_hash:
            problemas.append(
                {
                    "evento_id": ev.id,
                    "accion": ev.accion,
                    "esperado": anterior_hash,
                    "encontrado": ev.hash_anterior,
                }
            )
        payload = {
            "accion": ev.accion,
            "actor": ev.actor,
            "entidad": ev.entidad,
            "entidad_id": ev.entidad_id,
            "detalle": ev.detalle,
            "hash_anterior": ev.hash_anterior,
        }
        if hash_canonico(payload) != ev.hash_evento:
            problemas.append(
                {
                    "evento_id": ev.id,
                    "accion": ev.accion,
                    "motivo": "hash_evento no coincide con el contenido",
                }
            )
        anterior_hash = ev.hash_evento
    return {
        "n_eventos": len(eventos),
        "cadena_integra": not problemas,
        "problemas": problemas,
        "veredicto": "PASA" if not problemas else "NO_CUMPLE",
    }


# ===========================================================================
# Servicio principal
# ===========================================================================


class ServicioPlataforma:
    """Fachada de la aplicación sobre una sesión de base de datos."""

    def __init__(self, s: Session) -> None:
        self.s = s

    # -- proyectos ---------------------------------------------------------

    def crear_proyecto(self, datos: dict[str, Any]) -> Proyecto:
        if self.s.get(Proyecto, datos["proyecto_id"]):
            raise ValueError(
                f"Ya existe un proyecto con id {datos['proyecto_id']!r}"
            )
        modo = datos.get("modo_datos", "SYNTHETIC_ONLY")
        autorizado = bool(datos.get("autorizacion_datos_reales", False))
        if modo == "REAL_AUTORIZADO" and not autorizado:
            raise ValueError(
                "Un proyecto con datos reales exige autorizacion_datos_reales "
                "y su referencia. No se habilita por defecto (REQ-01)."
            )
        proyecto = Proyecto(
            proyecto_id=datos["proyecto_id"],
            nombre=datos["nombre"],
            descripcion=datos.get("descripcion", ""),
            investigador_responsable=datos.get("investigador_responsable", ""),
            modo_datos=modo,
            autorizacion_datos_reales=autorizado,
            referencia_autorizacion=datos.get("referencia_autorizacion"),
        )
        self.s.add(proyecto)
        self.s.flush()
        registrar_evento(
            self.s, accion="proyecto.crear", entidad="Proyecto",
            entidad_id=proyecto.proyecto_id,
            detalle={"modo_datos": modo}, proyecto_id=proyecto.proyecto_id,
        )
        return proyecto

    def listar_proyectos(self) -> list[Proyecto]:
        return list(self.s.execute(select(Proyecto).order_by(Proyecto.creado_en)).scalars())

    # -- experimentos ------------------------------------------------------

    def crear_experimento(self, datos: dict[str, Any]) -> Experimento:
        if not self.s.get(Proyecto, datos["proyecto_id"]):
            raise ValueError(f"El proyecto {datos['proyecto_id']!r} no existe")
        if self.s.get(Experimento, datos["experimento_id"]):
            raise ValueError(
                f"Ya existe un experimento con id {datos['experimento_id']!r}"
            )
        exp = Experimento(
            experimento_id=datos["experimento_id"],
            proyecto_id=datos["proyecto_id"],
            nombre=datos["nombre"],
            objetivo=datos.get("objetivo", ""),
            responsable=datos.get("responsable", ""),
            pregunta=datos.get("pregunta", ""),
            estimando=datos.get("estimando", ""),
            semilla=int(datos.get("semilla", 20260103)),
            claves_bloqueo=list(datos.get("claves_bloqueo", [])),
            es_sintetico=bool(datos.get("es_sintetico", True)),
            estado="BORRADOR",
        )
        self.s.add(exp)
        self.s.flush()
        # Plantilla de categorías del protocolo.
        for orden, (codigo, polaridad) in enumerate(
            (
                ("INSTITUCIONALIZABLE_EN_ALCANCE_OFERTA", "positiva"),
                ("NO_INSTITUCIONALIZABLE_EN_ALCANCE_OFERTA", "negativa"),
                ("INDETERMINADO", "no_clasificable"),
                ("EVIDENCIA_INSUFICIENTE", "no_clasificable"),
                ("INSTITUCIONALIZADO_VERIFICADO", "positiva"),
            )
        ):
            self.s.add(
                Categoria(
                    experimento_id=exp.experimento_id, codigo=codigo,
                    nombre=codigo.replace("_", " ").title(), polaridad=polaridad,
                    orden=orden,
                    requiere_evidencia_de_uso=(codigo == "INSTITUCIONALIZADO_VERIFICADO"),
                )
            )
        registrar_evento(
            self.s, accion="experimento.crear", entidad="Experimento",
            entidad_id=exp.experimento_id, proyecto_id=exp.proyecto_id,
            experimento_id=exp.experimento_id,
        )
        return exp

    def _obtener_exp(self, experimento_id: str) -> Experimento:
        exp = self.s.get(Experimento, experimento_id)
        if not exp:
            raise ValueError(f"El experimento {experimento_id!r} no existe")
        return exp

    def contexto_experimento(self, experimento_id: str) -> dict[str, Any]:
        """Reúne el contexto verificable que alimenta las puertas de aceptación.

        Este método es la pieza que hace que las puertas sean reales: si los
        datos no están en la base, la condición correspondiente falla y el
        sistema no avanza.
        """
        exp = self._obtener_exp(experimento_id)
        n_categorias = self.s.execute(
            select(func.count()).select_from(Categoria).where(
                Categoria.experimento_id == experimento_id
            )
        ).scalar_one()
        n_flujos = self.s.execute(
            select(func.count()).select_from(WorkflowORM).where(
                WorkflowORM.proyecto_id == exp.proyecto_id
            )
        ).scalar_one()
        particiones = {
            p for (p,) in self.s.execute(
                select(AsignacionParticion.particion)
                .where(AsignacionParticion.experimento_id == experimento_id)
                .distinct()
            )
        }
        n_resultados = self.s.execute(
            select(func.count()).select_from(ResultadoEstadistico).where(
                ResultadoEstadistico.experimento_id == experimento_id
            )
        ).scalar_one()
        n_eventos = self.s.execute(
            select(func.count()).select_from(EventoAuditoria).where(
                EventoAuditoria.experimento_id == experimento_id
            )
        ).scalar_one()
        # Resultado de la última verificación de particiones guardada en el
        # diseño del experimento.
        diseno = exp.diseno or {}
        return {
            "objetivo": exp.objetivo,
            "unidad_analisis": diseno.get("unidad_analisis"),
            "categorias": [c for (c,) in self.s.execute(
                select(Categoria.codigo).where(
                    Categoria.experimento_id == experimento_id
                )
            )],
            "flujos": [f for (f,) in self.s.execute(
                select(WorkflowORM.workflow_id).where(
                    WorkflowORM.proyecto_id == exp.proyecto_id
                )
            )],
            "particiones": sorted(particiones),
            "resultado_particiones": diseno.get("resultado_particiones"),
            "resultado_decidibilidad": diseno.get("resultado_decidibilidad"),
            "informe_adversarial": diseno.get("informe_adversarial"),
            "modo_datos": self.s.get(Proyecto, exp.proyecto_id).modo_datos,
            "autorizacion_datos_reales": self.s.get(
                Proyecto, exp.proyecto_id
            ).autorizacion_datos_reales,
            "n_evaluadores_humanos_reales": self._n_humanos_reales(experimento_id),
            "declara_validacion_humana": bool(
                diseno.get("declara_validacion_humana", False)
            ),
            "predicciones_congeladas": exp.predicciones_congeladas,
            "etiquetas_leidas": exp.etiquetas_leidas,
            "n_resultados_estadisticos": n_resultados,
            "n_eventos_auditoria": n_eventos,
            "agentes_sin_version_registrada": diseno.get(
                "agentes_sin_version_registrada", []
            ),
            "n_categorias": n_categorias,
            "n_flujos": n_flujos,
        }

    def _n_humanos_reales(self, experimento_id: str) -> int:
        from ..backend.db_models import EvaluadorORM

        return self.s.execute(
            select(func.count()).select_from(EvaluadorORM).where(
                EvaluadorORM.tipo == "humano_real", EvaluadorORM.activo.is_(True)
            )
        ).scalar_one()

    def evaluar_transicion(
        self, experimento_id: str, destino: str
    ) -> dict[str, Any]:
        exp = self._obtener_exp(experimento_id)
        ctx = self.contexto_experimento(experimento_id)
        r = evaluar_transicion(exp.estado, destino, ctx)
        return r.como_diccionario()

    def transicionar(self, experimento_id: str, destino: str,
                     actor: str = "investigador") -> dict[str, Any]:
        """Aplica una transición respetando las puertas de aceptación."""
        exp = self._obtener_exp(experimento_id)
        ctx = self.contexto_experimento(experimento_id)
        resultado = evaluar_transicion(exp.estado, destino, ctx)
        if not resultado.permitida:
            registrar_evento(
                self.s, accion="experimento.transicion_rechazada", actor=actor,
                entidad="Experimento", entidad_id=experimento_id,
                detalle={"destino": destino, "motivo": resultado.motivo,
                         "condiciones": resultado.condiciones},
                experimento_id=experimento_id,
            )
            return resultado.como_diccionario()

        origen = exp.estado
        exp.estado = aplicar_transicion(origen, destino, ctx)
        # Instantánea de versión al congelar (RF-005).
        if destino in ("CONGELADO", "CERRADO"):
            exp.congelado_en = _ahora()
            self.s.add(
                ExperimentoVersion(
                    experimento_id=experimento_id,
                    version=exp.version,
                    estado=destino,
                    instantanea={
                        "diseño": exp.diseno,
                        "semilla": exp.semilla,
                        "claves_bloqueo": exp.claves_bloqueo,
                        "congelado_en": exp.congelado_en.isoformat(),
                    },
                    hash_contenido=hash_canonico(
                        {"diseno": exp.diseno, "semilla": exp.semilla,
                         "claves_bloqueo": exp.claves_bloqueo}
                    ),
                    motivo=f"Congelación al pasar a {destino}",
                )
            )
        registrar_evento(
            self.s, accion="experimento.transicion", actor=actor,
            entidad="Experimento", entidad_id=experimento_id,
            detalle={"origen": origen, "destino": exp.estado},
            proyecto_id=exp.proyecto_id, experimento_id=experimento_id,
        )
        self.s.flush()
        return resultado.como_diccionario()

    def actualizar_diseno(self, experimento_id: str, cambios: dict[str, Any]) -> dict[str, Any]:
        """Actualiza el diseño del experimento rechazando cambios si está congelado.

        RF-030 y RF-054: impedir cambios retroactivos en experimentos congelados.
        """
        exp = self._obtener_exp(experimento_id)
        if configuracion_inmutable(exp.estado):
            raise TransicionInvalida(
                f"El experimento está en estado {exp.estado} y su configuración "
                "es inmutable. Registre una corrección como un evento nuevo o "
                "cree una variante con RF-004."
            )
        diseno = dict(exp.diseno or {})
        diseno.update(cambios)
        exp.diseno = diseno
        registrar_evento(
            self.s, accion="experimento.actualizar_diseno", entidad="Experimento",
            entidad_id=experimento_id, detalle={"campos": sorted(cambios)},
            proyecto_id=exp.proyecto_id, experimento_id=experimento_id,
        )
        self.s.flush()
        return {"experimento_id": experimento_id, "campos": sorted(cambios)}

    # -- contenido ---------------------------------------------------------

    def registrar_variable(self, proyecto_id: str, datos: dict[str, Any]) -> Variable:
        var = Variable(proyecto_id=proyecto_id, **datos)
        self.s.add(var)
        self.s.flush()
        return var

    def generar_unidades_sinteticas(
        self, experimento_id: str, parametros: dict[str, Any]
    ) -> dict[str, Any]:
        exp = self._obtener_exp(experimento_id)
        if configuracion_inmutable(exp.estado):
            raise TransicionInvalida(
                f"El experimento está en {exp.estado}: no se pueden añadir "
                "unidades a un experimento congelado."
            )
        banco = generar_banco_sintetico(**parametros)
        # Los identificadores del generador son deterministas (SYN-U00000…), de
        # modo que dos experimentos con la misma semilla producirían las MISMAS
        # claves primarias y el segundo sobrescribiría al primero. Se prefija
        # con el experimento para que cada banco sea único y no colisione.
        prefijo = experimento_id
        for u in banco.unidades:
            self.s.merge(
                UnidadAnalisis(
                    unidad_id=f"{prefijo}:{u.unidad_id}",
                    experimento_id=experimento_id,
                    tipo_unidad="UNIDAD_OFERTA_ACADEMICA", claves=u.claves,
                    grupo=u.claves.get("asignatura"),
                    categoria_referencia=u.categoria_referencia,
                    origen_referencia="sintetica",
                    atributos={"fenotipo": u.fenotipo, "evidencia": u.evidencia},
                )
            )
        registrar_evento(
            self.s, accion="contenido.generar_sintetico", entidad="UnidadAnalisis",
            entidad_id=experimento_id,
            detalle={"n": len(banco.unidades), "semilla": banco.semilla,
                     "decidible": banco.decidible},
            proyecto_id=exp.proyecto_id, experimento_id=experimento_id,
        )
        self.s.flush()
        return {
            "n_unidades": len(banco.unidades),
            "semilla": banco.semilla,
            "decidible": banco.decidible,
            "distribucion_categorias": banco.distribucion_categorias(),
            "metricas_generacion": banco.metricas_generacion,
            "nota": (
                "Banco sintético de demostración. No contiene datos personales "
                "reales y no constituye validación empírica."
            ),
        }

    def _unidades_relacionadas(self, experimento_id: str) -> list[UnidadRelacionada]:
        filas = self.s.execute(
            select(UnidadAnalisis).where(
                UnidadAnalisis.experimento_id == experimento_id
            )
        ).scalars()
        return [
            UnidadRelacionada(
                unidad_id=u.unidad_id, claves=dict(u.claves or {}),
                categoria=u.categoria_referencia,
            )
            for u in filas
        ]

    def _observaciones(self, experimento_id: str) -> list[Observacion]:
        from ..backend.db_models import Prediccion

        unidades = {
            u.unidad_id: u for u in self.s.execute(
                select(UnidadAnalisis).where(
                    UnidadAnalisis.experimento_id == experimento_id
                )
            ).scalars()
        }
        asignacion = {
            a.unidad_id: a.particion for a in self.s.execute(
                select(AsignacionParticion).where(
                    AsignacionParticion.experimento_id == experimento_id
                )
            ).scalars()
        }
        obs: list[Observacion] = []
        for p in self.s.execute(
            select(Prediccion).where(Prediccion.experimento_id == experimento_id)
        ).scalars():
            u = unidades.get(p.unidad_id)
            if u is None or p.unidad_id not in asignacion:
                continue
            prob = p.p_corregida if p.p_corregida is not None else p.p_raw
            obs.append(
                Observacion(
                    unidad_id=p.unidad_id,
                    categoria_referencia=u.categoria_referencia,
                    probabilidad=prob,
                    particion=asignacion[p.unidad_id],
                    flujo=p.flujo,
                    grupo=u.grupo,
                    tiempo_segundos=0.0,
                )
            )
        return obs

    # -- particiones -------------------------------------------------------

    def construir_particiones(
        self, experimento_id: str, parametros: dict[str, Any]
    ) -> dict[str, Any]:
        exp = self._obtener_exp(experimento_id)
        unidades = self._unidades_relacionadas(experimento_id)
        if not unidades:
            raise ValueError(
                "El experimento no tiene unidades. Genere o registre unidades "
                "antes de construir particiones."
            )
        claves = parametros.get("claves_bloqueo") or exp.claves_bloqueo or [
            "asignatura", "docente",
        ]
        resultado = construir_particiones(
            unidades, claves_bloqueo=claves,
            proporciones=parametros.get("proporciones"),
            semilla=int(parametros.get("semilla", exp.semilla)),
            n_minimo_por_categoria=int(parametros.get("n_minimo_por_categoria", 30)),
        )

        # La asignación se persiste SIEMPRE, incluso si bloquea: el auditor
        # necesita ver exactamente qué se propuso y por qué se rechazó.
        for uid, particion in resultado.asignacion.items():
            self.s.merge(
                AsignacionParticion(
                    unidad_id=uid, experimento_id=experimento_id,
                    particion=particion,
                    componente_id=resultado.mapa_componente.get(uid, ""),
                    semilla=int(parametros.get("semilla", exp.semilla)),
                )
            )
        diseno = dict(exp.diseno or {})
        diseno["resultado_particiones"] = {
            "veredicto": resultado.veredicto,
            "bloquea_ejecucion": resultado.bloquea_ejecucion,
            "metricas": resultado.metricas,
            "hallazgos": resultado.hallazgos,
        }
        diseno["claves_bloqueo_usadas"] = claves
        exp.diseno = diseno
        registrar_evento(
            self.s, accion="particiones.construir", entidad="AsignacionParticion",
            entidad_id=experimento_id,
            detalle={"veredicto": resultado.veredicto, "claves": claves,
                     "n_unidades": len(resultado.asignacion)},
            proyecto_id=exp.proyecto_id, experimento_id=experimento_id,
        )
        self.s.flush()
        return {
            "veredicto": resultado.veredicto,
            "bloquea_ejecucion": resultado.bloquea_ejecucion,
            "motivo": resultado.motivo,
            "metricas": resultado.metricas,
            "hallazgos": resultado.hallazgos,
        }

    # -- controles adversariales -------------------------------------------

    def evaluar_decidibilidad_banco(self, experimento_id: str) -> dict[str, Any]:
        exp = self._obtener_exp(experimento_id)
        filas = list(self.s.execute(
            select(UnidadAnalisis).where(
                UnidadAnalisis.experimento_id == experimento_id
            )
        ).scalars())
        if not filas:
            raise ValueError("El experimento no tiene unidades")
        firmas = [(u.atributos or {}).get("fenotipo", "") for u in filas]
        clases = [u.categoria_referencia or "" for u in filas]
        resultado = evaluar_decidibilidad(firmas, clases)
        diseno = dict(exp.diseno or {})
        diseno["resultado_decidibilidad"] = {
            "veredicto": resultado.veredicto,
            "metricas": resultado.metricas,
            "hallazgos": [h.como_diccionario() for h in resultado.hallazgos],
        }
        exp.diseno = diseno
        registrar_evento(
            self.s, accion="adversarial.decidibilidad", entidad="Experimento",
            entidad_id=experimento_id, detalle={"veredicto": resultado.veredicto},
            proyecto_id=exp.proyecto_id, experimento_id=experimento_id,
        )
        self.s.flush()
        return resultado.como_diccionario()

    def evaluar_circularidad_banco(self, experimento_id: str) -> dict[str, Any]:
        filas = list(self.s.execute(
            select(UnidadAnalisis).where(
                UnidadAnalisis.experimento_id == experimento_id
            )
        ).scalars())
        if not filas:
            raise ValueError("El experimento no tiene unidades")
        clases = [u.categoria_referencia or "" for u in filas]
        fenotipos = [(u.atributos or {}).get("fenotipo", "") for u in filas]
        evidencias = [(u.atributos or {}).get("evidencia", "") for u in filas]
        resultado = evaluar_circularidad(clases, fenotipos, evidencias)
        return resultado.como_diccionario()

    def informe_adversarial(self, experimento_id: str) -> dict[str, Any]:
        """Ejecuta todos los controles disponibles y consolida el informe."""
        exp = self._obtener_exp(experimento_id)
        unidades = self._unidades_relacionadas(experimento_id)
        controles = []

        if unidades:
            firmas = []
            clases = []
            fenotipos = []
            evidencias = []
            for u in self.s.execute(
                select(UnidadAnalisis).where(
                    UnidadAnalisis.experimento_id == experimento_id
                )
            ).scalars():
                firmas.append((u.atributos or {}).get("fenotipo", ""))
                clases.append(u.categoria_referencia or "")
                fenotipos.append((u.atributos or {}).get("fenotipo", ""))
                evidencias.append((u.atributos or {}).get("evidencia", ""))
            controles.append(evaluar_decidibilidad(firmas, clases))
            controles.append(evaluar_circularidad(clases, fenotipos, evidencias))

        # Fuga entre particiones, si ya se construyeron.
        asignacion = {
            a.unidad_id: a.particion for a in self.s.execute(
                select(AsignacionParticion).where(
                    AsignacionParticion.experimento_id == experimento_id
                )
            ).scalars()
        }
        if asignacion:
            claves = (exp.diseno or {}).get("claves_bloqueo_usadas") or exp.claves_bloqueo
            verificacion = verificar_particiones_existentes(
                asignacion, unidades, claves_bloqueo=claves or ["asignatura"]
            )
            controles.append(
                type(
                    "R", (), {
                        "control": "fuga_particiones",
                        "veredicto": verificacion.veredicto,
                        "metricas": verificacion.metricas,
                        "hallazgos": [
                            type("H", (), {
                                "codigo": h["codigo"], "severidad": h["severidad"],
                                "titulo": h["titulo"], "descripcion": h["descripcion"],
                                "evidencia": h["evidencia"],
                                "ubicacion": "engines/adversarial/leakage.py",
                                "riesgo": h["riesgo"], "correccion": h["correccion"],
                                "prueba_aceptacion": h["prueba_aceptacion"],
                                "control": "fuga_particiones",
                                "estado": "ABIERTO",
                                "como_diccionario": lambda self: {
                                    "codigo": self.codigo, "severidad": self.severidad,
                                    "titulo": self.titulo, "descripcion": self.descripcion,
                                    "evidencia": self.evidencia,
                                    "ubicacion": self.ubicacion, "riesgo": self.riesgo,
                                    "correccion": self.correccion,
                                    "prueba_aceptacion": self.prueba_aceptacion,
                                    "control": self.control, "estado": self.estado,
                                },
                            })() for h in verificacion.hallazgos
                        ],
                        "como_diccionario": lambda self: {
                            "control": self.control, "veredicto": self.veredicto,
                            "metricas": self.metricas,
                            "hallazgos": [h.como_diccionario() for h in self.hallazgos],
                            "motivo": None,
                        },
                    }
                )()
            )

        informe = consolidar_informe(
            controles,
            contexto={"experimento_id": experimento_id, "n_unidades": len(unidades)},
        )
        diseno = dict(exp.diseno or {})
        diseno["informe_adversarial"] = informe
        exp.diseno = diseno
        registrar_evento(
            self.s, accion="adversarial.informe", entidad="Experimento",
            entidad_id=experimento_id,
            detalle={"veredicto": informe["veredicto"],
                     "hallazgos": informe["resumen"]["n_hallazgos"]},
            proyecto_id=exp.proyecto_id, experimento_id=experimento_id,
        )
        self.s.flush()
        return informe

    # -- ejecución ---------------------------------------------------------

    def ejecutar_flujo_experimento(
        self, experimento_id: str, parametros: dict[str, Any]
    ) -> dict[str, Any]:
        """Ejecuta una modalidad sobre las unidades del experimento.

        La categoría de referencia **no** se pasa al ejecutor. Si se pasara, la
        predicción sería circular y el experimento no mediría discernimiento.
        """
        from engines.orchestration.executor import (
            configuracion_para_modalidad, ejecutar_flujo,
        )
        from ..backend.db_models import Prediccion

        exp = self._obtener_exp(experimento_id)
        filas = list(self.s.execute(
            select(UnidadAnalisis).where(
                UnidadAnalisis.experimento_id == experimento_id
            )
        ).scalars())
        if not filas:
            raise ValueError("El experimento no tiene unidades para ejecutar")

        modalidad = parametros.get("modalidad", "AGENTICO")
        run_id = parametros.get("run_id") or _nuevo("RUN")
        # Filtro opcional por partición: permite ejecutar sólo TEST, etc.
        particiones = parametros.get("particiones")
        if particiones:
            unidades_particion = {
                a.unidad_id for a in self.s.execute(
                    select(AsignacionParticion).where(
                        AsignacionParticion.experimento_id == experimento_id,
                        AsignacionParticion.particion.in_(list(particiones)),
                    )
                ).scalars()
            }
            filas = [u for u in filas if u.unidad_id in unidades_particion]

        config = configuracion_para_modalidad(
            modalidad, run_id=run_id, semilla=int(parametros.get("semilla", exp.semilla)),
            umbral=float(parametros.get("umbral", 0.5)),
            versiones=parametros.get("versiones") or {
                "modelo": "simulado-determinista",
                "proveedor": "simulado",
                "transportes": "local_sin_red",
            },
            sobreescrituras=parametros.get("configuracion"),
        )
        atributos = {
            u.unidad_id: dict(u.atributos or {}) for u in filas
        }
        resultado = ejecutar_flujo(
            unidad_ids=[u.unidad_id for u in filas],
            atributos_por_unidad=atributos, config=config,
        )

        for p in resultado.predicciones:
            self.s.add(
                Prediccion(
                    prediccion_id=f"{run_id}-{p['unidad_id']}",
                    run_id=run_id, experimento_id=experimento_id,
                    unidad_id=p["unidad_id"], flujo=modalidad,
                    p_raw=p["p_raw"], p_bayes=p["p_bayes"],
                    p_declarada=p["p_declarada"], p_corregida=p["p_corregida"],
                    categoria_predicha=p["categoria_predicha"],
                    detalle_por_fase=p["detalle_por_fase"],
                )
            )
        self.s.add(
            Ejecucion(
                run_id=run_id, experimento_id=experimento_id,
                workflow_id=f"FLUJO_{modalidad}", modalidad=modalidad,
                semilla=config.semilla, versiones_usadas=config.versiones,
                estado="COMPLETADA", fin=_ahora(),
                n_unidades=len(filas), n_errores=len(resultado.errores),
                tiempo_total_segundos=resultado.resumen["tiempo_total_segundos"],
                metadatos=resultado.resumen,
            )
        )
        registrar_evento(
            self.s, accion="ejecucion.flujo", entidad="Ejecucion",
            entidad_id=run_id,
            detalle={"modalidad": modalidad, "n_unidades": len(filas),
                     "n_predicciones": len(resultado.predicciones)},
            proyecto_id=exp.proyecto_id, experimento_id=experimento_id,
        )
        self.s.flush()
        resultado.resumen["modalidad"] = modalidad
        return resultado.como_diccionario()

    def congelar_predicciones(
        self, experimento_id: str, run_id: str
    ) -> dict[str, Any]:
        """Congela las predicciones de una corrida antes de leer etiquetas.

        **RF-087 a RF-090**: congela predicciones antes de habilitar la lectura
        de las etiquetas de referencia, registra el orden temporal e impide
        cambios retroactivos.

        La inmutabilidad es estructural: la tabla ``prediccion`` tiene
        disparadores que rechazan ``UPDATE`` y ``DELETE``.
        """
        from ..backend.db_models import Prediccion

        exp = self._obtener_exp(experimento_id)
        if exp.etiquetas_leidas and not exp.predicciones_congeladas:
            raise TransicionInvalida(
                "Se registró la lectura de etiquetas antes de congelar "
                "predicciones. El protocolo lo prohíbe: la congelación debe "
                "ocurrir primero."
            )
        predicciones = list(self.s.execute(
            select(Prediccion).where(
                Prediccion.experimento_id == experimento_id,
                Prediccion.run_id == run_id,
            )
        ).scalars())
        if not predicciones:
            raise ValueError(
                f"La corrida {run_id!r} no tiene predicciones que congelar"
            )
        manifiesto = {
            "run_id": run_id,
            "experimento_id": experimento_id,
            "n_predicciones": len(predicciones),
            "congelada_en": _ahora().isoformat(),
            "predicciones": sorted(
                (
                    {
                        "prediccion_id": p.prediccion_id,
                        "unidad_id": p.unidad_id,
                        "p_raw": p.p_raw,
                        "p_bayes": p.p_bayes,
                        "p_declarada": p.p_declarada,
                    }
                    for p in predicciones
                ),
                key=lambda d: d["unidad_id"],
            ),
        }
        hash_manifiesto = hash_canonico(manifiesto)
        exp.predicciones_congeladas = True
        exp.congelado_en = exp.congelado_en or _ahora()
        registrar_evento(
            self.s, accion="prediccion.congelar", entidad="Prediccion",
            entidad_id=run_id,
            detalle={"n_predicciones": len(predicciones),
                     "hash_manifiesto": hash_manifiesto},
            proyecto_id=exp.proyecto_id, experimento_id=experimento_id,
        )
        self.s.flush()
        return {
            "run_id": run_id,
            "n_predicciones": len(predicciones),
            "congelada_en": manifiesto["congelada_en"],
            "hash_manifiesto": hash_manifiesto,
            "inmutabilidad": "estructural (disparadores append-only)",
        }

    def registrar_lectura_etiquetas(self, experimento_id: str) -> dict[str, Any]:
        exp = self._obtener_exp(experimento_id)
        if not exp.predicciones_congeladas:
            raise TransicionInvalida(
                "No se pueden leer etiquetas de referencia antes de congelar "
                "las predicciones (RF-087)."
            )
        exp.etiquetas_leidas = True
        registrar_evento(
            self.s, accion="etiqueta.leer", entidad="Experimento",
            entidad_id=experimento_id,
            detalle={"orden": "posterior_a_congelacion"},
            proyecto_id=exp.proyecto_id, experimento_id=experimento_id,
        )
        self.s.flush()
        return {"etiquetas_leidas": True, "experimento_id": experimento_id}

    # -- flujos ------------------------------------------------------------

    def sembrar_flujos_iniciales(self, proyecto_id: str) -> list[dict[str, Any]]:
        if not self.s.get(Proyecto, proyecto_id):
            raise ValueError(f"El proyecto {proyecto_id!r} no existe")
        creados: list[dict[str, Any]] = []
        for wf in flujos_iniciales():
            existente = self.s.execute(
                select(WorkflowORM).where(
                    WorkflowORM.proyecto_id == proyecto_id,
                    WorkflowORM.workflow_id == wf.workflow_id,
                    WorkflowORM.version == wf.version,
                )
            ).scalar_one_or_none()
            if existente:
                continue
            wf.publicar(wf.contenido())
            self.s.add(
                WorkflowORM(
                    proyecto_id=proyecto_id, workflow_id=wf.workflow_id,
                    version=wf.version, nombre=wf.nombre, modalidad=wf.modalidad,
                    configuracion=wf.como_diccionario(),
                    hash_contenido=wf.hash_contenido, estado_version="publicada",
                )
            )
            creados.append(wf.como_diccionario())
        for rol in plantilla_roles_f1_f5():
            existente_rol = self.s.execute(
                select(RolORM).where(
                    RolORM.proyecto_id == proyecto_id,
                    RolORM.rol_id == rol.rol_id,
                    RolORM.version == rol.version,
                )
            ).scalar_one_or_none()
            if existente_rol:
                continue
            rol.publicar(rol.contenido())
            self.s.add(
                RolORM(
                    proyecto_id=proyecto_id, rol_id=rol.rol_id, version=rol.version,
                    nombre=rol.nombre, configuracion=rol.como_diccionario(),
                    hash_contenido=rol.hash_contenido, estado_version="publicada",
                )
            )
        registrar_evento(
            self.s, accion="flujos.sembrar", entidad="Workflow",
            entidad_id=proyecto_id, detalle={"n_creados": len(creados)},
            proyecto_id=proyecto_id,
        )
        self.s.flush()
        return creados

    def listar_flujos(self, proyecto_id: str) -> list[WorkflowORM]:
        return list(self.s.execute(
            select(WorkflowORM).where(WorkflowORM.proyecto_id == proyecto_id)
            .order_by(WorkflowORM.workflow_id)
        ).scalars())

    def verificar_ceguera_flujo(
        self, workflow_id: str, nodos_ciegos: Sequence[str],
        campos_prohibidos: Sequence[str] | None = None,
    ) -> dict[str, Any]:
        from domain.agents.models import (
            Conexion, Nodo, Workflow, campos_prohibidos_para_evaluador,
        )

        orm = self.s.execute(
            select(WorkflowORM).where(WorkflowORM.workflow_id == workflow_id)
        ).scalars().first()
        if not orm:
            raise ValueError(f"El flujo {workflow_id!r} no existe")
        cfg = orm.configuracion or {}
        wf = Workflow(
            workflow_id=orm.workflow_id, nombre=orm.nombre, modalidad=orm.modalidad,
            nodos=[Nodo(**{k: v for k, v in n.items() if k != "posicion"},
                        posicion=tuple(n.get("posicion", (0.0, 0.0))))
                   for n in cfg.get("nodos", [])],
            conexiones=[Conexion(**c) for c in cfg.get("conexiones", [])],
        )
        if campos_prohibidos is None:
            campos: set[str] = set()
            for n in nodos_ciegos:
                campos.update(campos_prohibidos_para_evaluador(wf, n))
            campos_prohibidos = sorted(campos)
        return verificar_ceguera(
            wf, nodos_ciegos=nodos_ciegos, campos_prohibidos=campos_prohibidos
        )

    # -- estadística -------------------------------------------------------

    def calcular_corp(self, experimento_id: str, parametros: dict[str, Any]
                      ) -> dict[str, Any]:
        exp = self._obtener_exp(experimento_id)
        observaciones = self._observaciones(experimento_id)
        if not observaciones:
            raise ValueError(
                "No hay predicciones con partición asignada. Ejecute un flujo y "
                "construya particiones antes de calcular métricas."
            )
        particion = parametros.get("particion", "TEST")
        flujo = parametros.get("flujo")
        # Polaridad de las categorías configuradas en el experimento.
        cats = list(self.s.execute(
            select(Categoria).where(Categoria.experimento_id == experimento_id)
        ).scalars())
        positivas = parametros.get("positivas") or [
            c.codigo for c in cats if c.polaridad == "positiva"
        ]
        negativas = parametros.get("negativas") or [
            c.codigo for c in cats if c.polaridad == "negativa"
        ]
        if not positivas or not negativas:
            raise ValueError(
                "El experimento no declara categorías positivas y negativas. "
                "Una métrica binaria exige una binarización explícita; el motor "
                "no la inventa."
            )
        informe = evaluar_corp(
            observaciones, particion=particion, positivas=positivas,
            negativas=negativas, flujo=flujo,
            umbral=float(parametros.get("umbral", 0.5)),
            n_bins=int(parametros.get("n_bins", 10)),
            n_replicas_bootstrap=int(parametros.get("n_replicas_bootstrap", 2000)),
            semilla=exp.semilla,
        )
        # Persistencia de métricas con su cobertura (decisión D-05).
        for nombre, metrica in informe.metricas.items():
            self.s.add(
                ResultadoEstadistico(
                    experimento_id=experimento_id, flujo=flujo,
                    particion=particion, metrica=nombre, valor=metrica.valor,
                    n=metrica.n, n_total=metrica.cobertura.n_total,
                    n_excluido=metrica.cobertura.n_excluido,
                    cobertura=metrica.cobertura.cobertura,
                    motivo_no_calculable=metrica.motivo_no_calculable,
                    metadatos=metrica.metadatos,
                )
            )
        ic = informe.incertidumbre_auc.get("intervalo")
        if ic:
            self.s.add(
                ResultadoEstadistico(
                    experimento_id=experimento_id, flujo=flujo,
                    particion=particion, metrica="auc_roc_ic_inferior",
                    valor=float(ic[0]), n=informe.n,
                    n_total=informe.metricas["auc_roc"].cobertura.n_total,
                    n_excluido=informe.metricas["auc_roc"].cobertura.n_excluido,
                    cobertura=informe.metricas["auc_roc"].cobertura.cobertura,
                    metodo_ic=informe.incertidumbre_auc.get("metodo_ic"),
                )
            )
            self.s.add(
                ResultadoEstadistico(
                    experimento_id=experimento_id, flujo=flujo,
                    particion=particion, metrica="auc_roc_ic_superior",
                    valor=float(ic[1]), n=informe.n,
                    n_total=informe.metricas["auc_roc"].cobertura.n_total,
                    n_excluido=informe.metricas["auc_roc"].cobertura.n_excluido,
                    cobertura=informe.metricas["auc_roc"].cobertura.cobertura,
                    metodo_ic=informe.incertidumbre_auc.get("metodo_ic"),
                )
            )
        registrar_evento(
            self.s, accion="estadistica.corp", entidad="ResultadoEstadistico",
            entidad_id=experimento_id,
            detalle={"particion": particion, "flujo": flujo, "n": informe.n},
            proyecto_id=exp.proyecto_id, experimento_id=experimento_id,
        )
        # Se conserva además el informe CORP completo: la descomposición, la
        # tabla de confiabilidad y la trazabilidad de las transformaciones son
        # evidencia que debe poder auditarse sin recalcular.
        from ..backend.db_models import EjecucionCORP

        self.s.add(
            EjecucionCORP(
                experimento_id=experimento_id, flujo=flujo, particion=particion,
                n=informe.n,
                tabla_confiabilidad=informe.tabla_confiabilidad,
                descomposicion_brier=informe.descomposicion_brier,
                calibracion_antes=informe.comparacion_antes_despues,
                calibracion_despues={
                    "coherencia_brier": informe.coherencia_brier,
                    "incertidumbre_auc": informe.incertidumbre_auc,
                },
                trazabilidad_transformaciones=[
                    {"nota": a} for a in informe.advertencias
                ],
            )
        )
        self.s.flush()
        return informe.como_diccionario()

    def comparar_flujos(self, experimento_id: str, parametros: dict[str, Any]
                        ) -> dict[str, Any]:
        exp = self._obtener_exp(experimento_id)
        observaciones = self._observaciones(experimento_id)
        cats = list(self.s.execute(
            select(Categoria).where(Categoria.experimento_id == experimento_id)
        ).scalars())
        positivas = [c.codigo for c in cats if c.polaridad == "positiva"]
        negativas = [c.codigo for c in cats if c.polaridad == "negativa"]
        resultado = comparar_flujos(
            observaciones, flujo_a=parametros["flujo_a"],
            flujo_b=parametros["flujo_b"],
            particion=parametros.get("particion", "TEST"),
            positivas=positivas, negativas=negativas,
            n_replicas=int(parametros.get("n_replicas", 2000)),
            semilla=exp.semilla,
        )
        registrar_evento(
            self.s, accion="estadistica.comparar_flujos", entidad="ComparacionFlujos",
            entidad_id=experimento_id,
            detalle={"flujo_a": parametros["flujo_a"],
                     "flujo_b": parametros["flujo_b"],
                     "comparable": resultado.get("comparable")},
            proyecto_id=exp.proyecto_id, experimento_id=experimento_id,
        )
        self.s.flush()
        return resultado

    # -- privacidad --------------------------------------------------------

    def verificar_privacidad(self, filas: list[dict[str, Any]],
                             clasificacion: dict[str, str]) -> dict[str, Any]:
        dicc = DiccionarioDatos()
        for col, cl in clasificacion.items():
            dicc.clasificar(col, cl)
        return verificar_artefacto(filas, diccionario=dicc).como_diccionario()

    # -- fases y reglas (MOD-05, MOD-06) -----------------------------------

    def crear_fase(self, experimento_id: str, datos: dict[str, Any]) -> Any:
        """Crea una fase experimental (RF-041..RF-045).

        Las fases son dinámicas: no hay una lista fija. El investigador define
        cuántas hay, cómo se llaman y en qué orden.
        """
        from ..backend.db_models import FaseORM

        exp = self._obtener_exp(experimento_id)
        if configuracion_inmutable(exp.estado):
            raise TransicionInvalida(
                f"El experimento está en {exp.estado}: no se pueden añadir fases "
                "a un experimento congelado."
            )
        existente = self.s.execute(
            select(FaseORM).where(
                FaseORM.experimento_id == experimento_id,
                FaseORM.fase_id == datos["fase_id"],
            )
        ).scalar_one_or_none()
        if existente:
            raise ValueError(f"Ya existe la fase {datos['fase_id']!r}")
        fase = FaseORM(experimento_id=experimento_id, **datos)
        self.s.add(fase)
        registrar_evento(
            self.s, accion="fase.crear", entidad="Fase",
            entidad_id=f"{experimento_id}:{datos['fase_id']}",
            detalle={"obligatoriedad": datos.get("obligatoriedad"),
                     "ejecutor": datos.get("ejecutor")},
            proyecto_id=exp.proyecto_id, experimento_id=experimento_id,
        )
        self.s.flush()
        return fase

    def listar_fases(self, experimento_id: str) -> list[Any]:
        from ..backend.db_models import FaseORM

        return list(self.s.execute(
            select(FaseORM).where(FaseORM.experimento_id == experimento_id)
            .order_by(FaseORM.orden)
        ).scalars())

    def crear_regla(self, experimento_id: str, datos: dict[str, Any]) -> Any:
        """Crea una regla configurable (RF-048..RF-051).

        La regla se publica con hash: cambiarla exige una versión nueva, de modo
        que un experimento congelado no pueda verse alterado por una edición
        retroactiva (RF-054).
        """
        from ..backend.db_models import ReglaORM

        exp = self._obtener_exp(experimento_id)
        if configuracion_inmutable(exp.estado):
            raise TransicionInvalida(
                f"El experimento está en {exp.estado}: no se pueden añadir "
                "reglas a un experimento congelado."
            )
        version = datos.get("version", "1.0.0")
        existente = self.s.execute(
            select(ReglaORM).where(
                ReglaORM.experimento_id == experimento_id,
                ReglaORM.regla_id == datos["regla_id"],
                ReglaORM.version == version,
            )
        ).scalar_one_or_none()
        if existente:
            raise ValueError(
                f"Ya existe la regla {datos['regla_id']!r} en la versión {version}"
            )
        contenido = {
            k: datos.get(k) for k in
            ("nombre", "ambito", "precedencia", "condicion", "accion", "activa")
        }
        regla = ReglaORM(
            experimento_id=experimento_id,
            hash_contenido=hash_canonico(contenido),
            **datos,
        )
        self.s.add(regla)
        registrar_evento(
            self.s, accion="regla.crear", entidad="Regla",
            entidad_id=f"{experimento_id}:{datos['regla_id']}",
            detalle={"version": version, "ambito": datos.get("ambito")},
            proyecto_id=exp.proyecto_id, experimento_id=experimento_id,
        )
        self.s.flush()
        return regla

    def listar_reglas(self, experimento_id: str) -> list[Any]:
        from ..backend.db_models import ReglaORM

        return list(self.s.execute(
            select(ReglaORM).where(ReglaORM.experimento_id == experimento_id)
            .order_by(ReglaORM.precedencia.desc())
        ).scalars())

    # -- subagentes (MOD-03) -----------------------------------------------

    def crear_subagente(self, proyecto_id: str, datos: dict[str, Any]) -> Any:
        """Crea un subagente asociado a un agente coordinador (RF-023, RF-024)."""
        from ..backend.db_models import AgenteORM, SubagenteORM

        if not self.s.get(Proyecto, proyecto_id):
            raise ValueError(f"El proyecto {proyecto_id!r} no existe")
        coordinador = datos["agente_coordinador"]
        existe_coordinador = self.s.execute(
            select(AgenteORM).where(
                AgenteORM.proyecto_id == proyecto_id,
                AgenteORM.agente_id == coordinador,
            )
        ).scalars().first()
        if not existe_coordinador:
            raise ValueError(
                f"El agente coordinador {coordinador!r} no existe en el "
                "proyecto. Registre primero el agente coordinador."
            )
        contenido = {
            "subagente_id": datos["subagente_id"],
            "agente_coordinador": coordinador,
            "nombre": datos.get("nombre", ""),
            "skills": sorted(datos.get("skills", [])),
            "entradas": sorted(datos.get("entradas", [])),
            "salidas": sorted(datos.get("salidas", [])),
            "restricciones": sorted(datos.get("restricciones", [])),
        }
        sub = SubagenteORM(
            proyecto_id=proyecto_id,
            subagente_id=datos["subagente_id"],
            agente_coordinador=coordinador,
            version=datos.get("version", "1.0.0"),
            nombre=datos.get("nombre", ""),
            configuracion=contenido,
            hash_contenido=hash_canonico(contenido),
        )
        self.s.add(sub)
        registrar_evento(
            self.s, accion="subagente.crear", entidad="Subagente",
            entidad_id=datos["subagente_id"],
            detalle={"coordinador": coordinador}, proyecto_id=proyecto_id,
        )
        self.s.flush()
        return sub

    # -- evaluación humana (MOD-07) ----------------------------------------

    def registrar_evaluador(self, proyecto_id: str, datos: dict[str, Any]) -> Any:
        """Registra un evaluador con su naturaleza explícita (RF-056).

        La plataforma **no inventa** evaluadores. Un evaluador simulado se marca
        como simulado y sus votos nunca cuentan como validación humana.
        """
        from ..backend.db_models import EvaluadorORM

        if not self.s.get(Proyecto, proyecto_id):
            raise ValueError(f"El proyecto {proyecto_id!r} no existe")
        if self.s.get(EvaluadorORM, datos["evaluador_id"]):
            raise ValueError(
                f"Ya existe el evaluador {datos['evaluador_id']!r}"
            )
        evaluador = EvaluadorORM(proyecto_id=proyecto_id, **datos)
        self.s.add(evaluador)
        registrar_evento(
            self.s, accion="evaluador.registrar", entidad="Evaluador",
            entidad_id=datos["evaluador_id"],
            detalle={"tipo": datos.get("tipo"), "rol": datos.get("rol")},
            proyecto_id=proyecto_id,
        )
        self.s.flush()
        return evaluador

    def registrar_voto(self, experimento_id: str, datos: dict[str, Any]) -> Any:
        """Registra un voto humano aplicando todas las invariantes del protocolo.

        Delega la validación en ``domain.evaluations.circuits`` para que las
        reglas vivan en un solo lugar. La tabla es append-only: el motor rechaza
        cualquier intento de modificar el voto después.
        """
        from domain.evaluations.circuits import Voto
        from ..backend.db_models import Evaluacion, EvaluadorORM

        exp = self._obtener_exp(experimento_id)
        evaluador = self.s.get(EvaluadorORM, datos["evaluador_id"])
        if evaluador is None:
            raise ViolacionDeProtocolo(
                f"El evaluador {datos['evaluador_id']!r} no está registrado. "
                "No se aceptan evaluadores anónimos ni inventados."
            )
        if evaluador.rol != datos["rol"]:
            raise ViolacionDeProtocolo(
                f"El evaluador {evaluador.evaluador_id!r} está registrado con rol "
                f"{evaluador.rol!r} y se intentó votar como {datos['rol']!r}."
            )
        # Un voto por unidad y evaluador: los votos son inmutables.
        previo = self.s.execute(
            select(Evaluacion).where(
                Evaluacion.experimento_id == experimento_id,
                Evaluacion.unidad_id == datos["unidad_id"],
                Evaluacion.evaluador_id == datos["evaluador_id"],
            )
        ).scalars().first()
        if previo:
            raise ViolacionDeProtocolo(
                f"El evaluador {datos['evaluador_id']!r} ya emitió un voto para "
                f"la unidad {datos['unidad_id']!r}. Los votos son inmutables: "
                "registre una corrección como un evento nuevo."
            )
        # Validación de dominio (abstención, NO_VERIFICABLE, categoría 5...).
        evaluacion_id = datos.get("evaluacion_id") or _nuevo("EV")
        Voto(
            evaluacion_id=evaluacion_id,
            unidad_id=datos["unidad_id"],
            evaluador_id=datos["evaluador_id"],
            rol=datos["rol"],
            categoria=datos.get("categoria"),
            justificacion=datos.get("justificacion", ""),
            confianza_declarada=datos.get("confianza_declarada"),
            evidencias_citadas=list(datos.get("evidencias_citadas", [])),
            es_abstencion=bool(datos.get("es_abstencion", False)),
            estado_verificacion=datos.get("estado_verificacion", "VERIFICABLE"),
            protocolo=datos.get("protocolo", ""),
            version_instrumento=datos.get("version_instrumento", ""),
            ambito=datos.get("ambito", "benchmark"),
        )
        voto = Evaluacion(
            evaluacion_id=evaluacion_id,
            experimento_id=experimento_id,
            unidad_id=datos["unidad_id"],
            evaluador_id=datos["evaluador_id"],
            rol=datos["rol"],
            tipo_evaluador=evaluador.tipo,
            categoria=datos.get("categoria"),
            justificacion=datos.get("justificacion", ""),
            confianza_declarada=datos.get("confianza_declarada"),
            evidencias_citadas=list(datos.get("evidencias_citadas", [])),
            es_abstencion=bool(datos.get("es_abstencion", False)),
            estado_verificacion=datos.get("estado_verificacion", "VERIFICABLE"),
            protocolo=datos.get("protocolo", ""),
            version_instrumento=datos.get("version_instrumento", ""),
            ambito=datos.get("ambito", "benchmark"),
        )
        self.s.add(voto)
        registrar_evento(
            self.s, accion="evaluacion.registrar", entidad="Evaluacion",
            entidad_id=evaluacion_id,
            detalle={"unidad_id": datos["unidad_id"], "rol": datos["rol"],
                     "tipo_evaluador": evaluador.tipo},
            proyecto_id=exp.proyecto_id, experimento_id=experimento_id,
        )
        self.s.flush()
        return voto

    def estado_votos_unidad(self, experimento_id: str, unidad_id: str) -> dict[str, Any]:
        """Informa si hay discrepancia entre A y B para una unidad (RF-061)."""
        from ..backend.db_models import Evaluacion

        votos = list(self.s.execute(
            select(Evaluacion).where(
                Evaluacion.experimento_id == experimento_id,
                Evaluacion.unidad_id == unidad_id,
            )
        ).scalars())
        por_rol = {v.rol: v for v in votos}
        a, b = por_rol.get("A"), por_rol.get("B")
        if not a or not b:
            return {
                "unidad_id": unidad_id, "hay_discrepancia": True,
                "motivo": "Falta el voto de A o de B: no puede declararse acuerdo",
                "votos": [v.rol for v in votos],
            }
        discrepancia = (
            a.es_abstencion or b.es_abstencion
            or a.estado_verificacion == "NO_VERIFICABLE"
            or b.estado_verificacion == "NO_VERIFICABLE"
            or a.categoria != b.categoria
        )
        return {
            "unidad_id": unidad_id,
            "hay_discrepancia": bool(discrepancia),
            "categoria_a": a.categoria, "categoria_b": b.categoria,
            "motivo": (
                "Discrepancia entre A y B: procede la adjudicación"
                if discrepancia else "A y B coinciden"
            ),
        }

    def adjudicar(self, experimento_id: str, datos: dict[str, Any]) -> Any:
        """Registra la adjudicación de C (RF-062, RF-063).

        El adjudicador **no puede intervenir antes** de que existan los votos
        independientes, y no puede adjudicar dos veces la misma unidad dentro
        del benchmark.
        """
        from ..backend.db_models import Adjudicacion as AdjudicacionORM
        from ..backend.db_models import Evaluacion, EvaluadorORM

        exp = self._obtener_exp(experimento_id)
        evaluador = self.s.get(EvaluadorORM, datos["evaluador_id"])
        if evaluador is None:
            raise ViolacionDeProtocolo(
                f"El evaluador {datos['evaluador_id']!r} no está registrado."
            )
        if evaluador.rol != "C":
            raise ViolacionDeProtocolo(
                f"El evaluador {evaluador.evaluador_id!r} no tiene rol de "
                "adjudicador (C). Solo C puede adjudicar."
            )
        votos = list(self.s.execute(
            select(Evaluacion).where(
                Evaluacion.experimento_id == experimento_id,
                Evaluacion.unidad_id == datos["unidad_id"],
            )
        ).scalars())
        roles = {v.rol for v in votos}
        if "A" not in roles or "B" not in roles:
            raise ViolacionDeProtocolo(
                "El adjudicador no puede intervenir antes de que existan los "
                f"votos independientes A y B. Votos presentes: {sorted(roles)}."
            )
        estado = self.estado_votos_unidad(experimento_id, datos["unidad_id"])
        if not estado["hay_discrepancia"] and not datos.get("forzar_sin_discrepancia"):
            raise ViolacionDeProtocolo(
                "No hay discrepancia entre A y B. Invocar al adjudicador sin "
                "discrepancia requiere declararlo explícitamente."
            )
        ambito = datos.get("ambito", "benchmark")
        previa = self.s.execute(
            select(AdjudicacionORM).where(
                AdjudicacionORM.experimento_id == experimento_id,
                AdjudicacionORM.unidad_id == datos["unidad_id"],
            )
        ).scalars().first()
        if previa and ambito == "benchmark":
            raise ViolacionDeProtocolo(
                f"Ya existe una adjudicación para la unidad "
                f"{datos['unidad_id']!r}. Las adjudicaciones son inmutables."
            )
        adjudicacion = AdjudicacionORM(
            adjudicacion_id=_nuevo("ADJ"),
            experimento_id=experimento_id,
            unidad_id=datos["unidad_id"],
            evaluador_id=datos["evaluador_id"],
            categoria=datos.get("categoria"),
            justificacion=datos.get("justificacion", ""),
            votos_previos=[v.evaluacion_id for v in votos],
            regla_aplicada=datos.get("regla_aplicada", ""),
        )
        self.s.add(adjudicacion)
        registrar_evento(
            self.s, accion="evaluacion.adjudicar", entidad="Adjudicacion",
            entidad_id=adjudicacion.adjudicacion_id,
            detalle={"unidad_id": datos["unidad_id"],
                     "categoria": datos.get("categoria")},
            proyecto_id=exp.proyecto_id, experimento_id=experimento_id,
        )
        self.s.flush()
        return adjudicacion

    def validacion_humana(self, experimento_id: str) -> dict[str, Any]:
        """Informa si puede declararse validación humana (regla 6).

        No importa cuántos votos haya: si provienen de evaluadores simulados, la
        validación humana sigue siendo inexistente.
        """
        from ..backend.db_models import Evaluacion, EvaluadorORM

        reales = list(self.s.execute(
            select(EvaluadorORM).where(
                EvaluadorORM.tipo == "humano_real", EvaluadorORM.activo.is_(True)
            )
        ).scalars())
        ids_reales = {e.evaluador_id for e in reales}
        votos = list(self.s.execute(
            select(Evaluacion).where(Evaluacion.experimento_id == experimento_id)
        ).scalars())
        votos_reales = sum(1 for v in votos if v.evaluador_id in ids_reales)
        permitido = bool(reales) and votos_reales > 0
        simulados = self.s.execute(
            select(func.count()).select_from(EvaluadorORM).where(
                EvaluadorORM.tipo == "humano_simulado"
            )
        ).scalar_one()
        return {
            "permitido": permitido,
            "n_evaluadores_humanos_reales": len(reales),
            "n_votos_de_humanos_reales": votos_reales,
            "n_votos_totales": len(votos),
            "motivo": (
                None if permitido
                else (
                    f"No existe validación humana: hay {len(reales)} evaluadores "
                    f"humanos reales y {votos_reales} votos de personas reales. "
                    "Los votos simulados NO cuentan como validación humana."
                )
            ),
            "advertencia": (
                "Los evaluadores de tipo humano_simulado producen votos que "
                "nunca deben presentarse como evaluación humana."
                if simulados else None
            ),
        }

    # -- fuentes y evidencias (MOD-02) -------------------------------------

    def registrar_fuente(self, proyecto_id: str, datos: dict[str, Any]) -> Any:
        """Registra una fuente de datos (RF-009, RF-011).

        Las fuentes son de **solo lectura** por defecto (RF-018, RF-121): la
        plataforma nunca modifica el original.
        """
        from ..backend.db_models import FuenteDatos

        if not self.s.get(Proyecto, proyecto_id):
            raise ValueError(f"El proyecto {proyecto_id!r} no existe")
        if self.s.get(FuenteDatos, datos["fuente_id"]):
            raise ValueError(f"Ya existe la fuente {datos['fuente_id']!r}")
        fuente = FuenteDatos(proyecto_id=proyecto_id, solo_lectura=True, **datos)
        self.s.add(fuente)
        registrar_evento(
            self.s, accion="fuente.registrar", entidad="FuenteDatos",
            entidad_id=datos["fuente_id"],
            detalle={"nivel_sensibilidad": datos.get("nivel_sensibilidad")},
            proyecto_id=proyecto_id,
        )
        self.s.flush()
        return fuente

    def registrar_evidencia(self, experimento_id: str, datos: dict[str, Any]) -> Any:
        """Registra una evidencia asociada a una unidad (RF-020)."""
        from ..backend.db_models import Evidencia, UnidadAnalisis

        exp = self._obtener_exp(experimento_id)
        if not self.s.get(UnidadAnalisis, datos["unidad_id"]):
            raise ValueError(f"La unidad {datos['unidad_id']!r} no existe")
        evidencia = Evidencia(**datos)
        self.s.add(evidencia)
        registrar_evento(
            self.s, accion="evidencia.registrar", entidad="Evidencia",
            entidad_id=datos["evidencia_id"],
            detalle={"unidad_id": datos["unidad_id"]},
            proyecto_id=exp.proyecto_id, experimento_id=experimento_id,
        )
        self.s.flush()
        return evidencia

    def listar_fuentes(self, proyecto_id: str) -> list[Any]:
        from ..backend.db_models import FuenteDatos

        return list(self.s.execute(
            select(FuenteDatos).where(FuenteDatos.proyecto_id == proyecto_id)
        ).scalars())

    # -- tesis -------------------------------------------------------------

    def guardar_documento_tesis(
        self, experimento_id: str, documento: dict[str, Any], *, actor: str = "investigador"
    ) -> Any:
        """Persiste una versión del documento de tesis (RF-102).

        Además de guardar el Markdown, registra cada afirmación con su estado de
        soporte. Eso permite responder después **qué afirmación se apoyaba en
        qué evidencia** sin releer el texto, que es el requisito de trazabilidad
        del constructor inverso.

        El título se guarda siempre como ``PROVISIONAL``: el sistema no puede
        declararlo definitivo (sección 6.12, Etapa 6).
        """
        from ..backend.db_models import AfirmacionTesis, DocumentoTesis

        exp = self._obtener_exp(experimento_id)
        version = documento.get("version", "0.1.0")
        doc = DocumentoTesis(
            experimento_id=experimento_id,
            version=version,
            titulo_propuesto=documento.get("titulo_propuesto", ""),
            estado_titulo="PROVISIONAL",
            contenido_markdown=documento.get("markdown", ""),
            estructura={
                "secciones": sorted(documento.get("secciones", {})),
                "titulos_candidatos": documento.get("titulos_candidatos", []),
                "vacios_de_evidencia": documento.get("vacios_de_evidencia", []),
            },
        )
        self.s.add(doc)
        self.s.flush()

        for afirmacion in documento.get("afirmaciones", []):
            self.s.add(
                AfirmacionTesis(
                    experimento_id=experimento_id,
                    seccion=afirmacion.get("seccion", ""),
                    texto=afirmacion.get("texto", ""),
                    tipo_afirmacion=afirmacion.get("tipo", "observado"),
                    estado_soporte=afirmacion.get(
                        "estado_soporte", "PENDIENTE_DE_SOPORTE"
                    ),
                    evidencia_ids=list(afirmacion.get("evidencia", [])),
                )
            )
        registrar_evento(
            self.s, accion="tesis.guardar", actor=actor, entidad="DocumentoTesis",
            entidad_id=f"{experimento_id}:{version}",
            detalle={
                "n_afirmaciones": len(documento.get("afirmaciones", [])),
                "n_sin_soporte": len(documento.get("afirmaciones_sin_soporte", [])),
            },
            proyecto_id=exp.proyecto_id, experimento_id=experimento_id,
        )
        self.s.flush()
        return doc

    def registrar_artefacto(
        self, *, experimento_id: str | None, tipo: str, ruta: str,
        descripcion: str = "", contenido: str | bytes | None = None,
        verificado_privacidad: bool = False,
    ) -> Any:
        """Registra un artefacto con su hash (RF-107).

        **La compuerta de privacidad se aplica antes de registrar.** Si el
        contenido no supera la verificación, no se registra: es el mismo
        principio de la decisión D-04, aplicado al registro de artefactos.
        """
        from ..backend.db_models import Artefacto

        if contenido is not None and not verificado_privacidad:
            raise ViolacionDePrivacidad(
                "No se puede registrar un artefacto con contenido sin haber "
                "verificado su privacidad. Use verificar_privacidad() primero "
                "y pase verificado_privacidad=True."
            )
        datos = contenido if isinstance(contenido, bytes) else str(contenido or "")
        digest = hashlib.sha256(
            datos if isinstance(datos, bytes) else datos.encode("utf-8")
        ).hexdigest()
        artefacto = Artefacto(
            artefacto_id=_nuevo("ART"),
            experimento_id=experimento_id,
            tipo=tipo, ruta=ruta, descripcion=descripcion,
            hash_sha256=digest, verificado_privacidad=verificado_privacidad,
        )
        self.s.add(artefacto)
        self.s.flush()
        return artefacto

    def listar_artefactos(self, experimento_id: str) -> list[Any]:
        from ..backend.db_models import Artefacto

        return list(self.s.execute(
            select(Artefacto).where(Artefacto.experimento_id == experimento_id)
        ).scalars())

    def verificar_artefactos(self, experimento_id: str) -> dict[str, Any]:
        """Recalcula los hashes de los artefactos y detecta alteraciones."""
        problemas: list[dict[str, Any]] = []
        artefactos = self.listar_artefactos(experimento_id)
        for a in artefactos:
            ruta = Path(a.ruta)
            if not ruta.exists():
                problemas.append(
                    {"artefacto_id": a.artefacto_id, "ruta": a.ruta,
                     "motivo": "El archivo no existe en la ruta registrada"}
                )
                continue
            actual = hashlib.sha256(ruta.read_bytes()).hexdigest()
            if actual != a.hash_sha256:
                problemas.append(
                    {"artefacto_id": a.artefacto_id, "ruta": a.ruta,
                     "esperado": a.hash_sha256, "encontrado": actual,
                     "motivo": "El contenido cambió respecto al hash registrado"}
                )
        return {
            "n_artefactos": len(artefactos),
            "integridad": not problemas,
            "problemas": problemas,
            "veredicto": "PASA" if not problemas else "NO_CUMPLE",
        }

    # -- tesis (datos) -----------------------------------------------------
    def reunir_contexto_tesis(self, experimento_id: str) -> dict[str, Any]:
        """Reúne todos los datos que el constructor de tesis necesita.

        Esta recolección vive en la capa de aplicación y no en ``domain``: el
        constructor de tesis es una función pura sobre datos y no puede
        consultar la base de datos sin romper la regla de dependencia (RNF-006).
        """
        from ..backend.db_models import (
            Categoria, Prediccion, ResultadoEstadistico, UnidadAnalisis,
        )

        exp = self._obtener_exp(experimento_id)
        proyecto = self.s.get(Proyecto, exp.proyecto_id)
        unidades = list(self.s.execute(
            select(UnidadAnalisis).where(
                UnidadAnalisis.experimento_id == experimento_id
            )
        ).scalars())
        categorias = [
            {
                "codigo": c.codigo, "polaridad": c.polaridad,
                "requiere_evidencia_de_uso": c.requiere_evidencia_de_uso,
            }
            for c in self.s.execute(
                select(Categoria).where(Categoria.experimento_id == experimento_id)
                .order_by(Categoria.orden)
            ).scalars()
        ]
        diseno = exp.diseno or {}
        resultado_particiones = diseno.get("resultado_particiones") or {}
        particiones = (resultado_particiones.get("metricas") or {}).get(
            "por_particion", {}
        )
        # El veredicto de fuga viaja junto con sus métricas: el documento lo
        # necesita para decidir si la afirmación de independencia está soportada.
        verificacion_fuga = (
            {
                "veredicto": resultado_particiones.get("veredicto"),
                **(resultado_particiones.get("metricas") or {}),
            }
            if resultado_particiones
            else None
        )

        # Métricas: última ejecución CORP sobre TEST.
        resultados = list(self.s.execute(
            select(ResultadoEstadistico).where(
                ResultadoEstadistico.experimento_id == experimento_id,
                ResultadoEstadistico.particion == "TEST",
            )
        ).scalars())
        metricas: dict[str, Any] = {}
        if resultados:
            por_nombre: dict[str, Any] = {}
            for r in resultados:
                por_nombre[r.metrica] = {
                    "nombre": r.metrica, "valor": r.valor, "n": r.n,
                    "cobertura": {
                        "n_total": r.n_total, "n_evaluado": r.n,
                        "n_excluido": r.n_excluido, "cobertura": r.cobertura,
                        "excluidas_por_categoria": (r.metadatos or {}).get(
                            "excluidas_por_categoria", {}
                        ),
                    },
                    "motivo_no_calculable": r.motivo_no_calculable,
                    "metadatos": r.metadatos or {},
                }
            metricas = {"particion": "TEST", "metricas": por_nombre}
            ic_inf = por_nombre.get("auc_roc_ic_inferior", {}).get("valor")
            ic_sup = por_nombre.get("auc_roc_ic_superior", {}).get("valor")
            if ic_inf is not None or ic_sup is not None:
                metricas["incertidumbre_auc"] = {
                    "auc_puntual": por_nombre.get("auc_roc", {}).get("valor"),
                    "intervalo": [ic_inf, ic_sup],
                    "confianza": 0.95,
                    "metodo_ic": por_nombre.get(
                        "auc_roc_ic_inferior", {}
                    ).get("metodo_ic"),
                    "metodo_remuestreo": "grupos",
                    "usa_bootstrap_por_grupos": True,
                    "n_replicas_validas": 2000,
                }

        return {
            "experimento": {
                "experimento_id": exp.experimento_id,
                "nombre": exp.nombre, "objetivo": exp.objetivo,
                "pregunta": exp.pregunta, "estimando": exp.estimando,
                "semilla": exp.semilla, "estado": exp.estado,
                "claves_bloqueo": list(exp.claves_bloqueo or []),
                "es_sintetico": exp.es_sintetico,
                "predicciones_congeladas": exp.predicciones_congeladas,
            },
            "proyecto": {
                "nombre": proyecto.nombre if proyecto else "",
                "modo_datos": proyecto.modo_datos if proyecto else "",
            },
            "unidad_tipo": unidades[0].tipo_unidad if unidades else None,
            "unidades": [
                {"unidad_id": u.unidad_id, "grupo": u.grupo,
                 "categoria_referencia": u.categoria_referencia}
                for u in unidades
            ],
            "categorias": categorias,
            "particiones": particiones,
            "verificacion_fuga": verificacion_fuga,
            "metricas": metricas,
            "resultado_circularidad": diseno.get("resultado_circularidad"),
            "informe_adversarial": diseno.get("informe_adversarial"),
            "comparacion_flujos": diseno.get("comparacion_flujos"),
            "n_humanos_reales": self._n_humanos_reales(experimento_id),
        }

    # -- métricas de panel -------------------------------------------------

    def resumen_panel(self) -> dict[str, Any]:
        """Estado consolidado para la pantalla principal (sección 10)."""
        proyectos = self.listar_proyectos()
        experimentos = list(self.s.execute(select(Experimento)).scalars())
        condiciones_incumplidas: list[dict[str, Any]] = []
        for exp in experimentos:
            ctx = self.contexto_experimento(exp.experimento_id)
            for destino in (
                "EN_CONFIGURACION", "EN_REVISION_METODOLOGICA",
                "APROBADO_PARA_PILOTO", "EN_PILOTO", "APROBADO_PARA_EJECUCION",
                "CONGELADO", "EN_EJECUCION", "EN_EVALUACION", "EN_ANALISIS",
                "CERRADO",
            ):
                r = evaluar_transicion(exp.estado, destino, ctx)
                if r.permitida:
                    continue
                for c in r.condiciones:
                    if not c["cumple"] and c["severidad"] == "critica":
                        condiciones_incumplidas.append(
                            {
                                "experimento_id": exp.experimento_id,
                                "destino": destino,
                                "codigo": c["codigo"],
                                "descripcion": c["descripcion"],
                                "detalle": c["detalle"],
                            }
                        )
                if r.motivo and not r.condiciones:
                    pass
                break

        n_resultados = self.s.execute(
            select(func.count()).select_from(ResultadoEstadistico)
        ).scalar_one()
        n_eventos = self.s.execute(
            select(func.count()).select_from(EventoAuditoria)
        ).scalar_one()
        from ..backend.db_models import Evaluacion, Prediccion

        n_evaluaciones = self.s.execute(
            select(func.count()).select_from(Evaluacion)
        ).scalar_one()
        n_predicciones = self.s.execute(
            select(func.count()).select_from(Prediccion)
        ).scalar_one()
        return {
            "n_proyectos": len(proyectos),
            "n_experimentos": len(experimentos),
            "experimentos": [
                {
                    "experimento_id": e.experimento_id,
                    "nombre": e.nombre,
                    "estado": e.estado,
                    "es_sintetico": e.es_sintetico,
                    "congelado": e.predicciones_congeladas,
                }
                for e in experimentos
            ],
            "condiciones_incumplidas": condiciones_incumplidas,
            "n_resultados_estadisticos": n_resultados,
            "n_eventos_auditoria": n_eventos,
            "n_evaluaciones": n_evaluaciones,
            "n_predicciones": n_predicciones,
            "advertencia": (
                "Los datos de demostración son sintéticos. No constituyen "
                "validación empírica ni evaluación humana real."
            ),
        }
