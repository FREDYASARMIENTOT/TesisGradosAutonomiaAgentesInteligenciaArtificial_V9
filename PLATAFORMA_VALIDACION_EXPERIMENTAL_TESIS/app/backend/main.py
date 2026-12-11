"""Aplicación FastAPI de la Plataforma de Validación Experimental de Tesis.

Arranque local (RNF-014)::

    python -m uvicorn app.backend.main:app --reload

La aplicación sirve tanto la API JSON como la interfaz web operativa. No hay
paso de compilación de frontend: la decisión está documentada en
``docs/03_DECISIONES_ARQUITECTURA.md`` §10 — ``pnpm`` no está instalado en el
entorno y el protocolo prohíbe introducir infraestructura sin necesidad
demostrada.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import json

from fastapi import Depends, FastAPI, HTTPException, Query
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session

from ..services.platform_service import ServicioPlataforma, verificar_cadena_auditoria
from .database import (
    crear_esquema, crear_fabrica, crear_motor, ruta_bd_desde_entorno, sesion,
)
from .db_models import Experimento, Proyecto
from .migraciones import aplicar_migraciones, verificar_esquema
from ..api import schemas as S
# El contrato del estado del sistema vive en su propio módulo porque pertenece al cambio
# `sprint-01-localhost-r03-2026-1e` y no debe mezclarse con los esquemas del flujo de
# escritura. Se importa con alias para que la ruta lo declare sin ambigüedad.
from ..api.schemas_r03 import EstadoSistema as SistemaEstadoSalida

# Se importa aquí y no dentro de cada endpoint porque la traducción de errores
# (`_manejar`) necesita conocer el tipo para devolver el código HTTP correcto.
from engines.adversarial.privacy import ViolacionDePrivacidad

RAIZ = Path(__file__).resolve().parents[2]
DIRECTORIO_PLANTILLAS = RAIZ / "app" / "frontend" / "templates"
DIRECTORIO_ESTATICOS = RAIZ / "app" / "frontend" / "static"

VERSION_PLATAFORMA = "0.1.0"

# La ruta de la base de datos se toma del entorno (PLATAFORMA_BD) para que la
# aplicación pueda apuntarse a otra base sin tocar el código: lo necesitan la
# demostración integral y las pruebas, que deben aislarse de los datos de
# trabajo.
motor = crear_motor(ruta_bd_desde_entorno())
crear_esquema(motor)
# `create_all` no altera tablas existentes. Si la base viene de una versión
# anterior, faltan columnas y las escrituras fallan con un error opaco. La
# migración se aplica al arrancar y es idempotente y no destructiva.
_informe_migracion = aplicar_migraciones(motor)

#: Fábrica de sesiones de la aplicación. Es un punto de sustitución deliberado:
#: las pruebas cambian la base de datos sin volver a importar ni re-registrar la
#: aplicación, y un despliegue futuro puede apuntar a otro motor sin tocar el
#: código de las rutas.
_fabrica = crear_fabrica(motor)

app = FastAPI(
    title="Plataforma de Validación Experimental de Tesis",
    description=(
        "Plataforma web configurable para diseñar, ejecutar y validar "
        "experimentalmente arquitecturas de discernimiento con agentes de IA y "
        "evaluación CORP. Todos los datos de demostración son sintéticos."
    ),
    version=VERSION_PLATAFORMA,
)

if DIRECTORIO_ESTATICOS.exists():
    app.mount(
        "/estaticos", StaticFiles(directory=str(DIRECTORIO_ESTATICOS)), name="estaticos"
    )
plantillas = Jinja2Templates(directory=str(DIRECTORIO_PLANTILLAS))


def obtener_sesion():
    """Dependencia de sesión.

    Usa la fábrica vigente en lugar del motor directamente, de modo que
    sustituir ``_fabrica`` redirige toda la aplicación a otra base de datos sin
    volver a registrar las rutas.
    """
    with sesion(motor, fabrica=_fabrica) as s:
        yield s


def servicio(s: Session = Depends(obtener_sesion)) -> ServicioPlataforma:
    return ServicioPlataforma(s)


def _manejar(exc: Exception) -> HTTPException:
    """Traduce excepciones de dominio a respuestas HTTP explicativas.

    Se devuelve el mensaje real, no uno genérico: cuando el sistema rechaza una
    operación por una regla metodológica, el usuario debe saber exactamente cuál.
    """
    from domain.evaluations.circuits import ViolacionDeProtocolo
    from domain.experiments.lifecycle import PuertaIncumplida, TransicionInvalida
    from engines.statistics.contracts import ErrorDeContrato
    from engines.adversarial.privacy import ViolacionDePrivacidad

    if isinstance(exc, (PuertaIncumplida, TransicionInvalida)):
        return HTTPException(status_code=409, detail=str(exc))
    if isinstance(exc, (ViolacionDeProtocolo, ViolacionDePrivacidad)):
        return HTTPException(status_code=422, detail=str(exc))
    if isinstance(exc, ErrorDeContrato):
        return HTTPException(status_code=422, detail=str(exc))
    if isinstance(exc, ValueError):
        return HTTPException(status_code=400, detail=str(exc))
    return HTTPException(status_code=500, detail=f"{type(exc).__name__}: {exc}")


# ===========================================================================
# Salud y panel
# ===========================================================================


@app.get("/api/salud", response_model=S.SaludSalida, tags=["sistema"])
def salud(s: Session = Depends(obtener_sesion)) -> Any:
    from sqlalchemy import func, select

    return S.SaludSalida(
        estado="operativa",
        version=VERSION_PLATAFORMA,
        base_datos="sqlite",
        n_proyectos=s.execute(
            select(func.count()).select_from(Proyecto)
        ).scalar_one(),
        n_experimentos=s.execute(
            select(func.count()).select_from(Experimento)
        ).scalar_one(),
    )


@app.get("/api/salud/esquema", tags=["sistema"])
def salud_esquema() -> Any:
    """Informa si el esquema de la base está al día respecto al modelo.

    Expuesto a propósito: si una base quedara desactualizada, el síntoma sería
    un error opaco en una escritura cualquiera. Mejor poder preguntarlo.
    """
    return {
        "migracion_al_arranque": _informe_migracion,
        "estado_actual": verificar_esquema(motor),
    }


@app.get("/api/panel", tags=["sistema"])
def panel(svc: ServicioPlataforma = Depends(servicio)) -> Any:
    return svc.resumen_panel()


@app.get("/api/auditoria/verificar", tags=["auditoría"])
def verificar_auditoria(s: Session = Depends(obtener_sesion)) -> Any:
    return verificar_cadena_auditoria(s)


# ===========================================================================
# Proyectos y experimentos
# ===========================================================================


@app.post("/api/proyectos", tags=["proyectos"])
def crear_proyecto(datos: S.ProyectoCrear, svc: ServicioPlataforma = Depends(servicio)):
    try:
        p = svc.crear_proyecto(datos.model_dump())
        return {
            "proyecto_id": p.proyecto_id, "nombre": p.nombre,
            "modo_datos": p.modo_datos,
        }
    except Exception as exc:  # noqa: BLE001
        raise _manejar(exc) from exc


@app.get("/api/proyectos", tags=["proyectos"])
def listar_proyectos(svc: ServicioPlataforma = Depends(servicio)) -> Any:
    return [
        {
            "proyecto_id": p.proyecto_id, "nombre": p.nombre,
            "descripcion": p.descripcion, "modo_datos": p.modo_datos,
            "investigador_responsable": p.investigador_responsable,
            "autorizacion_datos_reales": p.autorizacion_datos_reales,
        }
        for p in svc.listar_proyectos()
    ]


@app.post("/api/experimentos", tags=["experimentos"])
def crear_experimento(
    datos: S.ExperimentoCrear, svc: ServicioPlataforma = Depends(servicio)
):
    try:
        e = svc.crear_experimento(datos.model_dump())
        return {
            "experimento_id": e.experimento_id, "estado": e.estado,
            "nombre": e.nombre, "semilla": e.semilla,
        }
    except Exception as exc:  # noqa: BLE001
        raise _manejar(exc) from exc


@app.get("/api/experimentos/{experimento_id}/contexto", tags=["experimentos"])
def contexto_experimento(
    experimento_id: str, svc: ServicioPlataforma = Depends(servicio)
) -> Any:
    try:
        return svc.contexto_experimento(experimento_id)
    except Exception as exc:  # noqa: BLE001
        raise _manejar(exc) from exc


@app.post("/api/experimentos/{experimento_id}/transicion", tags=["experimentos"])
def transicionar(
    experimento_id: str, datos: S.TransicionSolicitud,
    svc: ServicioPlataforma = Depends(servicio),
) -> Any:
    """Intenta una transición de estado. Las puertas deciden, no el cliente."""
    return svc.transicionar(experimento_id, datos.destino)


@app.post("/api/experimentos/{experimento_id}/diseno", tags=["experimentos"])
def actualizar_diseno(
    experimento_id: str, cambios: dict[str, Any],
    svc: ServicioPlataforma = Depends(servicio),
) -> Any:
    try:
        return svc.actualizar_diseno(experimento_id, cambios)
    except Exception as exc:  # noqa: BLE001
        raise _manejar(exc) from exc


# ===========================================================================
# Contenido
# ===========================================================================


@app.post("/api/experimentos/{experimento_id}/unidades/sinteticas", tags=["contenido"])
def generar_unidades(
    experimento_id: str, datos: S.UnidadSinteticaSolicitud,
    svc: ServicioPlataforma = Depends(servicio),
) -> Any:
    try:
        return svc.generar_unidades_sinteticas(experimento_id, datos.model_dump())
    except Exception as exc:  # noqa: BLE001
        raise _manejar(exc) from exc


@app.post("/api/proyectos/{proyecto_id}/variables", tags=["contenido"])
def registrar_variable(
    proyecto_id: str, datos: S.VariableCrear,
    svc: ServicioPlataforma = Depends(servicio),
) -> Any:
    try:
        v = svc.registrar_variable(proyecto_id, datos.model_dump())
        return {"nombre": v.nombre, "clasificacion": v.clasificacion}
    except Exception as exc:  # noqa: BLE001
        raise _manejar(exc) from exc


# ===========================================================================
# Flujos
# ===========================================================================


@app.post("/api/proyectos/{proyecto_id}/flujos/sembrar", tags=["flujos"])
def sembrar_flujos(proyecto_id: str, svc: ServicioPlataforma = Depends(servicio)):
    try:
        creados = svc.sembrar_flujos_iniciales(proyecto_id)
        return {"n_creados": len(creados), "flujos": [
            {"workflow_id": w["workflow_id"], "modalidad": w["modalidad"],
             "hash": w["hash_contenido"][:16]} for w in creados
        ]}
    except Exception as exc:  # noqa: BLE001
        raise _manejar(exc) from exc


@app.get("/api/proyectos/{proyecto_id}/flujos", tags=["flujos"])
def listar_flujos(proyecto_id: str, svc: ServicioPlataforma = Depends(servicio)):
    return [
        {
            "workflow_id": w.workflow_id, "nombre": w.nombre,
            "modalidad": w.modalidad, "version": w.version,
            "hash": (w.hash_contenido or "")[:16],
        }
        for w in svc.listar_flujos(proyecto_id)
    ]


@app.post("/api/flujos/{workflow_id}/ceguera", tags=["flujos"])
def verificar_ceguera(
    workflow_id: str, datos: S.CegueraSolicitud,
    svc: ServicioPlataforma = Depends(servicio),
) -> Any:
    try:
        return svc.verificar_ceguera_flujo(
            workflow_id, datos.nodos_ciegos, datos.campos_prohibidos
        )
    except Exception as exc:  # noqa: BLE001
        raise _manejar(exc) from exc


# ===========================================================================
# Particiones y ejecución
# ===========================================================================


@app.post("/api/experimentos/{experimento_id}/particiones", tags=["particiones"])
def construir_particiones(
    experimento_id: str, datos: S.ParticionSolicitud,
    svc: ServicioPlataforma = Depends(servicio),
) -> Any:
    try:
        return svc.construir_particiones(experimento_id, datos.model_dump())
    except Exception as exc:  # noqa: BLE001
        raise _manejar(exc) from exc


@app.post("/api/experimentos/{experimento_id}/ejecutar", tags=["ejecución"])
def ejecutar(
    experimento_id: str, parametros: dict[str, Any],
    svc: ServicioPlataforma = Depends(servicio),
) -> Any:
    try:
        return svc.ejecutar_flujo_experimento(experimento_id, parametros)
    except Exception as exc:  # noqa: BLE001
        raise _manejar(exc) from exc


@app.post("/api/experimentos/{experimento_id}/congelar", tags=["ejecución"])
def congelar(
    experimento_id: str, run_id: str = Query(...),
    svc: ServicioPlataforma = Depends(servicio),
) -> Any:
    try:
        return svc.congelar_predicciones(experimento_id, run_id)
    except Exception as exc:  # noqa: BLE001
        raise _manejar(exc) from exc


@app.post("/api/experimentos/{experimento_id}/leer-etiquetas", tags=["ejecución"])
def leer_etiquetas(
    experimento_id: str, svc: ServicioPlataforma = Depends(servicio)
) -> Any:
    try:
        return svc.registrar_lectura_etiquetas(experimento_id)
    except Exception as exc:  # noqa: BLE001
        raise _manejar(exc) from exc


# ===========================================================================
# Adversarial
# ===========================================================================


@app.post("/api/adversarial/decidibilidad", tags=["adversarial"])
def decidibilidad(datos: S.DecidibilidadSolicitud) -> Any:
    from engines.adversarial.controls import evaluar_decidibilidad

    try:
        return evaluar_decidibilidad(
            datos.firmas, datos.clases, umbrales=datos.umbrales
        ).como_diccionario()
    except Exception as exc:  # noqa: BLE001
        raise _manejar(exc) from exc


@app.post("/api/adversarial/circularidad", tags=["adversarial"])
def circularidad(datos: S.CircularidadSolicitud) -> Any:
    from engines.adversarial.controls import evaluar_circularidad

    try:
        return evaluar_circularidad(
            datos.clases, datos.fenotipos, datos.evidencias,
            umbral_bits=datos.umbral_bits,
        ).como_diccionario()
    except Exception as exc:  # noqa: BLE001
        raise _manejar(exc) from exc


@app.post("/api/adversarial/permutacion", tags=["adversarial"])
def permutacion(datos: S.PermutacionSolicitud) -> Any:
    from engines.adversarial.controls import permutacion_etiquetas

    try:
        return permutacion_etiquetas(
            datos.probabilidades, datos.etiquetas,
            n_replicas=datos.n_replicas, semilla=datos.semilla,
        )
    except Exception as exc:  # noqa: BLE001
        raise _manejar(exc) from exc


@app.get("/api/experimentos/{experimento_id}/adversarial/informe", tags=["adversarial"])
def informe_adversarial(
    experimento_id: str, svc: ServicioPlataforma = Depends(servicio)
) -> Any:
    try:
        return svc.informe_adversarial(experimento_id)
    except Exception as exc:  # noqa: BLE001
        raise _manejar(exc) from exc


@app.post("/api/privacidad/verificar", tags=["privacidad"])
def verificar_privacidad(
    datos: S.PrivacidadSolicitud, svc: ServicioPlataforma = Depends(servicio)
) -> Any:
    try:
        return svc.verificar_privacidad(datos.filas, datos.clasificacion)
    except Exception as exc:  # noqa: BLE001
        raise _manejar(exc) from exc


# ===========================================================================
# Estadística
# ===========================================================================


@app.post("/api/estadistica/corp", tags=["estadística"])
def corp(datos: S.CORPSolicitud, svc: ServicioPlataforma = Depends(servicio)) -> Any:
    try:
        return svc.calcular_corp(datos.experimento_id, datos.model_dump())
    except Exception as exc:  # noqa: BLE001
        raise _manejar(exc) from exc


@app.post("/api/estadistica/comparar-flujos", tags=["estadística"])
def comparar(datos: S.ComparacionSolicitud, svc: ServicioPlataforma = Depends(servicio)):
    try:
        return svc.comparar_flujos(datos.experimento_id, datos.model_dump())
    except Exception as exc:  # noqa: BLE001
        raise _manejar(exc) from exc


# ===========================================================================
# Fases y reglas (MOD-05, MOD-06)
# ===========================================================================


@app.post("/api/experimentos/{experimento_id}/fases", tags=["fases"])
def crear_fase(
    experimento_id: str, datos: S.FaseCrear,
    svc: ServicioPlataforma = Depends(servicio),
) -> Any:
    """Crea una fase experimental dinámica (RF-041..RF-045)."""
    try:
        f = svc.crear_fase(experimento_id, datos.model_dump())
        return {"fase_id": f.fase_id, "orden": f.orden,
                "obligatoriedad": f.obligatoriedad, "ejecutor": f.ejecutor}
    except Exception as exc:  # noqa: BLE001
        raise _manejar(exc) from exc


@app.get("/api/experimentos/{experimento_id}/fases", tags=["fases"])
def listar_fases(
    experimento_id: str, svc: ServicioPlataforma = Depends(servicio)
) -> Any:
    return [
        {"fase_id": f.fase_id, "nombre": f.nombre, "orden": f.orden,
         "obligatoriedad": f.obligatoriedad, "ejecutor": f.ejecutor,
         "proposito": f.proposito, "insumos": f.insumos, "salidas": f.salidas,
         "responsables": f.responsables, "precondiciones": f.precondiciones,
         "criterios_cierre": f.criterios_cierre}
        for f in svc.listar_fases(experimento_id)
    ]


@app.post("/api/experimentos/{experimento_id}/reglas", tags=["reglas"])
def crear_regla(
    experimento_id: str, datos: S.ReglaCrear,
    svc: ServicioPlataforma = Depends(servicio),
) -> Any:
    """Crea una regla configurable con hash, para que su cambio exija versión."""
    try:
        r = svc.crear_regla(experimento_id, datos.model_dump())
        return {"regla_id": r.regla_id, "version": r.version,
                "precedencia": r.precedencia, "activa": r.activa,
                "hash_contenido": r.hash_contenido}
    except Exception as exc:  # noqa: BLE001
        raise _manejar(exc) from exc


@app.get("/api/experimentos/{experimento_id}/reglas", tags=["reglas"])
def listar_reglas(
    experimento_id: str, svc: ServicioPlataforma = Depends(servicio)
) -> Any:
    return [
        {"regla_id": r.regla_id, "nombre": r.nombre, "version": r.version,
         "ambito": r.ambito, "precedencia": r.precedencia, "activa": r.activa,
         "condicion": r.condicion, "accion": r.accion,
         "hash_contenido": r.hash_contenido}
        for r in svc.listar_reglas(experimento_id)
    ]


# ===========================================================================
# Subagentes (MOD-03)
# ===========================================================================


@app.post("/api/proyectos/{proyecto_id}/subagentes", tags=["agentes"])
def crear_subagente(
    proyecto_id: str, datos: S.SubagenteCrear,
    svc: ServicioPlataforma = Depends(servicio),
) -> Any:
    """Crea un subagente asociado a un agente coordinador (RF-023, RF-024)."""
    try:
        sub = svc.crear_subagente(proyecto_id, datos.model_dump())
        return {"subagente_id": sub.subagente_id,
                "agente_coordinador": sub.agente_coordinador,
                "hash_contenido": sub.hash_contenido}
    except Exception as exc:  # noqa: BLE001
        raise _manejar(exc) from exc


# ===========================================================================
# Evaluación humana (MOD-07)
# ===========================================================================


@app.post("/api/proyectos/{proyecto_id}/evaluadores", tags=["evaluación humana"])
def registrar_evaluador(
    proyecto_id: str, datos: S.EvaluadorCrear,
    svc: ServicioPlataforma = Depends(servicio),
) -> Any:
    """Registra un evaluador con su naturaleza explícita (RF-056)."""
    try:
        e = svc.registrar_evaluador(proyecto_id, datos.model_dump())
        return {"evaluador_id": e.evaluador_id, "tipo": e.tipo, "rol": e.rol}
    except Exception as exc:  # noqa: BLE001
        raise _manejar(exc) from exc


@app.post("/api/experimentos/{experimento_id}/votos", tags=["evaluación humana"])
def registrar_voto(
    experimento_id: str, datos: S.VotoCrear,
    svc: ServicioPlataforma = Depends(servicio),
) -> Any:
    """Registra un voto humano aplicando todas las invariantes del protocolo."""
    try:
        v = svc.registrar_voto(experimento_id, datos.model_dump())
        return {"evaluacion_id": v.evaluacion_id, "rol": v.rol,
                "categoria": v.categoria, "tipo_evaluador": v.tipo_evaluador,
                "es_abstencion": v.es_abstencion,
                "estado_verificacion": v.estado_verificacion}
    except Exception as exc:  # noqa: BLE001
        raise _manejar(exc) from exc


@app.get("/api/experimentos/{experimento_id}/unidades/{unidad_id}/votos",
         tags=["evaluación humana"])
def estado_votos(
    experimento_id: str, unidad_id: str,
    svc: ServicioPlataforma = Depends(servicio),
) -> Any:
    """Informa si hay discrepancia entre A y B (RF-061)."""
    return svc.estado_votos_unidad(experimento_id, unidad_id)


@app.post("/api/experimentos/{experimento_id}/adjudicaciones",
          tags=["evaluación humana"])
def adjudicar(
    experimento_id: str, datos: S.AdjudicacionCrear,
    svc: ServicioPlataforma = Depends(servicio),
) -> Any:
    """Registra la adjudicación del evaluador C (RF-062, RF-063)."""
    try:
        a = svc.adjudicar(experimento_id, datos.model_dump())
        return {"adjudicacion_id": a.adjudicacion_id, "unidad_id": a.unidad_id,
                "categoria": a.categoria, "regla_aplicada": a.regla_aplicada}
    except Exception as exc:  # noqa: BLE001
        raise _manejar(exc) from exc


@app.get("/api/experimentos/{experimento_id}/validacion-humana",
         tags=["evaluación humana"])
def validacion_humana(
    experimento_id: str, svc: ServicioPlataforma = Depends(servicio)
) -> Any:
    """Informa si puede declararse validación humana (regla 6)."""
    return svc.validacion_humana(experimento_id)


# ===========================================================================
# Fuentes y evidencias (MOD-02)
# ===========================================================================


@app.post("/api/proyectos/{proyecto_id}/fuentes", tags=["contenido"])
def registrar_fuente(
    proyecto_id: str, datos: S.FuenteCrear,
    svc: ServicioPlataforma = Depends(servicio),
) -> Any:
    """Registra una fuente de datos de solo lectura (RF-009, RF-011)."""
    try:
        f = svc.registrar_fuente(proyecto_id, datos.model_dump())
        return {"fuente_id": f.fuente_id, "nombre": f.nombre,
                "solo_lectura": f.solo_lectura,
                "nivel_sensibilidad": f.nivel_sensibilidad}
    except Exception as exc:  # noqa: BLE001
        raise _manejar(exc) from exc


@app.get("/api/proyectos/{proyecto_id}/fuentes", tags=["contenido"])
def listar_fuentes(
    proyecto_id: str, svc: ServicioPlataforma = Depends(servicio)
) -> Any:
    return [
        {"fuente_id": f.fuente_id, "nombre": f.nombre, "origen": f.origen,
         "formato": f.formato, "hash_sha256": f.hash_sha256,
         "nivel_sensibilidad": f.nivel_sensibilidad,
         "solo_lectura": f.solo_lectura}
        for f in svc.listar_fuentes(proyecto_id)
    ]


@app.post("/api/experimentos/{experimento_id}/evidencias", tags=["contenido"])
def registrar_evidencia(
    experimento_id: str, datos: S.EvidenciaCrear,
    svc: ServicioPlataforma = Depends(servicio),
) -> Any:
    """Registra una evidencia asociada a una unidad (RF-020)."""
    try:
        e = svc.registrar_evidencia(experimento_id, datos.model_dump())
        return {"evidencia_id": e.evidencia_id, "unidad_id": e.unidad_id,
                "visible_para_agentes": e.visible_para_agentes}
    except Exception as exc:  # noqa: BLE001
        raise _manejar(exc) from exc


# ===========================================================================
# Tesis
# ===========================================================================


@app.post("/api/tesis/{experimento_id}/construir", tags=["tesis"])
def construir_tesis(
    experimento_id: str, svc: ServicioPlataforma = Depends(servicio),
    incluir_titulos: bool = Query(True),
    guardar: bool = Query(False),
) -> Any:
    """Construye el documento de tesis.

    El servicio actúa como *proveedor de contexto*: reúne los datos y el
    constructor —que vive en ``domain`` y es puro respecto de la persistencia—
    los transforma en documento.

    Con ``guardar=true`` se persiste una versión del documento junto con sus
    afirmaciones y su estado de soporte (RF-102). El título se guarda siempre
    como ``PROVISIONAL``.
    """
    from domain.thesis.builder import construir_documento

    try:
        documento = construir_documento(
            svc, experimento_id, incluir_titulos=incluir_titulos
        )
        if guardar:
            doc = svc.guardar_documento_tesis(experimento_id, documento)
            documento["documento_guardado"] = {
                "id": doc.id, "version": doc.version,
                "estado_titulo": doc.estado_titulo,
            }
        return documento
    except Exception as exc:  # noqa: BLE001
        raise _manejar(exc) from exc


# ===========================================================================
# Artefactos y trazabilidad (MOD-13)
# ===========================================================================


@app.post("/api/experimentos/{experimento_id}/artefactos", tags=["auditoría"])
def registrar_artefacto(
    experimento_id: str, ruta: str = Query(...),
    tipo: str = Query("informe"), descripcion: str = Query(""),
    svc: ServicioPlataforma = Depends(servicio),
) -> Any:
    """Registra un artefacto existente con su hash (RF-107).

    El archivo se lee de la ruta indicada y se verifica su privacidad antes de
    registrarlo. Si la verificación falla, el registro se rechaza: es la
    decisión D-04 aplicada al registro de artefactos.
    """
    from pathlib import Path as _Path

    from engines.adversarial.privacy import (
        DiccionarioDatos, detectar_pii_en_valor, verificar_artefacto,
    )

    try:
        archivo = _Path(ruta)
        if not archivo.exists():
            raise ValueError(f"La ruta {ruta!r} no existe")
        contenido = archivo.read_bytes()
        texto = contenido.decode("utf-8", errors="replace")

        # Compuerta de privacidad sobre el contenido textual del artefacto.
        #
        # Se analiza en dos niveles, porque un artefacto no es una tabla:
        #
        # 1. Por PATRÓN, sobre cada línea. Detecta correos, teléfonos y cadenas
        #    de 6 a 10 dígitos que parezcan documentos, sin importar cómo se
        #    llamen las columnas.
        # 2. Por ETIQUETA, buscando nombres de columna protegida seguidos de un
        #    valor. Cubre el caso de un volcado con encabezados.
        lineas = [ln for ln in texto.splitlines() if ln.strip()]
        dicc = DiccionarioDatos()
        sospechosas: list[dict[str, Any]] = []
        for i, linea in enumerate(lineas[:50000]):
            patron = detectar_pii_en_valor(linea)
            if patron is not None:
                sospechosas.append(
                    {"linea": i + 1, "patron": patron,
                     "muestra": linea[:40]}
                )
        if sospechosas:
            raise ViolacionDePrivacidad(
                f"El artefacto {ruta!r} contiene {len(sospechosas)} líneas con "
                "valores que parecen datos personales. El registro se bloquea.",
                {"hallazgos": sospechosas[:20]},
            )

        # Nivel 2: encabezado + fila, cuando el artefacto es tabular en texto.
        if len(lineas) >= 2 and ("\t" in lineas[0] or "," in lineas[0]):
            separador = "\t" if "\t" in lineas[0] else ","
            encabezados = [c.strip().strip('"') for c in lineas[0].split(separador)]
            for columna in encabezados:
                bajo = columna.lower()
                if any(s in bajo for s in ("nombre", "documento", "cedula",
                                           "cédula", "correo", "estudiante",
                                           "profesor", "docente", "telefono")):
                    dicc.clasificar(columna, "personal")
            if dicc.columnas_protegidas():
                filas = []
                for linea in lineas[1:5000]:
                    valores = [v.strip().strip('"')
                               for v in linea.split(separador)]
                    filas.append(dict(zip(encabezados, valores)))
                verificacion = verificar_artefacto(filas, diccionario=dicc)
                if not verificacion.permitido:
                    raise ViolacionDePrivacidad(
                        f"El artefacto {ruta!r} publica "
                        f"{len(verificacion.hallazgos)} valores de columnas "
                        "protegidas. El registro se bloquea.",
                        verificacion.como_diccionario(),
                    )

        a = svc.registrar_artefacto(
            experimento_id=experimento_id, tipo=tipo, ruta=str(archivo),
            descripcion=descripcion, contenido=contenido,
            verificado_privacidad=True,
        )
        return {"artefacto_id": a.artefacto_id, "hash_sha256": a.hash_sha256,
                "verificado_privacidad": a.verificado_privacidad}
    except Exception as exc:  # noqa: BLE001
        raise _manejar(exc) from exc


@app.get("/api/experimentos/{experimento_id}/artefactos", tags=["auditoría"])
def listar_artefactos(
    experimento_id: str, svc: ServicioPlataforma = Depends(servicio)
) -> Any:
    return [
        {"artefacto_id": a.artefacto_id, "tipo": a.tipo, "ruta": a.ruta,
         "hash_sha256": a.hash_sha256,
         "verificado_privacidad": a.verificado_privacidad,
         "descripcion": a.descripcion}
        for a in svc.listar_artefactos(experimento_id)
    ]


@app.get("/api/experimentos/{experimento_id}/artefactos/verificar", tags=["auditoría"])
def verificar_artefactos(
    experimento_id: str, svc: ServicioPlataforma = Depends(servicio)
) -> Any:
    """Recalcula los hashes y detecta alteraciones en los artefactos."""
    return svc.verificar_artefactos(experimento_id)


# ===========================================================================
# Experimento externo R03 2026-1E (Sprint 01)
# ===========================================================================
#
# Estas rutas son la **capa 5** de la arquitectura de integración del cambio
# `sprint-01-localhost-r03-2026-1e`. Consumen el adaptador de sólo lectura
# (`app/services/r03_reader.py`) a través del modelo de consulta
# (`app/services/r03_query.py`) y no tocan ninguna de las rutas anteriores.
#
# Decisión de diseño: el experimento externo NO se carga en las tablas de escritura. Se
# lee de su origen en cada consulta, con caché en memoria durante la vida de la petición.
# Así la procedencia queda intacta y no hay dos fuentes de verdad que puedan divergir.
#
# Si el experimento no está disponible, estas rutas responden 503 con el motivo y la
# evidencia: un 404 sugeriría que la ruta no existe, cuando lo que ocurre es que el
# experimento no puede servirse.


def _consulta_r03() -> Any:
    """Construye la fachada de consulta del experimento externo.

    Se instancia por petición en lugar de compartirse: el lector cachea en memoria y una
    instancia de larga vida podría servir cifras de un artefacto que cambió en disco. El
    coste es bajo porque la caché vive lo que dura la petición.
    """
    from ..services.r03_query import ConsultaR03
    from ..services.r03_reader import LectorR03

    return ConsultaR03(LectorR03())


def _exigir_experimento(consulta: Any) -> None:
    """Aborta con 503 explicativo si el experimento no está disponible.

    Se comprueba la identidad antes de servir cualquier cifra: mostrar datos de una ronda
    del periodo 2026-1S bajo el rótulo de 2026-1E es el desenlace que este sprint existe
    para prevenir, de modo que la comprobación es una puerta, no una advertencia.
    """
    estado = consulta.lector.estado()
    if not estado["disponible"]:
        raise HTTPException(
            status_code=503,
            detail={
                "motivo": estado.get("motivo"),
                "experimento_esperado": estado["experimento_id"],
                "periodo_esperado": estado["periodo"],
                "ruta_origen": estado["ruta_origen"],
                "artefactos_faltantes": estado.get("artefactos_faltantes") or [],
                "evidencia_identidad": estado.get("evidencia_identidad"),
            },
        )


@app.get("/api/sistema/estado", response_model=SistemaEstadoSalida, tags=["sistema"])
def estado_sistema(s: Session = Depends(obtener_sesion)) -> Any:
    """Estado unificado del sistema para la pantalla de inicio.

    Reúne backend, base de datos, versión y estado de los datos experimentales en una sola
    respuesta. La pantalla necesita poder decir *por qué* los datos no están disponibles,
    así que este endpoint nunca falla por esa causa: la informa.
    """
    from datetime import datetime, timezone

    from sqlalchemy import func, select

    from ..api.schemas_r03 import EstadoSistema

    consulta = _consulta_r03()
    datos = consulta.estado_datos()

    n_proyectos = s.execute(select(func.count()).select_from(Proyecto)).scalar_one()
    n_experimentos = s.execute(
        select(func.count()).select_from(Experimento)
    ).scalar_one()

    # El estado del esquema se consulta de verdad (defecto REV-06 de la revisión
    # independiente: el campo se devolvía codificado como `None`, de modo que la pantalla de
    # inicio no podía informar lo que el contrato prometía). `verificar_esquema` ya existe y
    # compara el modelo con las tablas reales.
    #
    # Sobre la clave que se lee: el informe usa `veredicto` con valor `PASA`, no un booleano
    # `al_dia`. La primera versión de esta corrección buscaba `al_dia`, obtenía `None` y
    # habría publicado `False` —es decir, «esquema desactualizado»— sobre una base que está
    # al día. Es el mismo error que la corrección pretendía arreglar, cometido un nivel más
    # abajo; se detectó al comprobar el valor contra `/api/salud/esquema`, que sí informa
    # `PASA`.
    try:
        informe_esquema = verificar_esquema(motor)
        veredicto = str(informe_esquema.get("veredicto", "")).upper()
        esquema_al_dia = (
            veredicto == "PASA" if veredicto else None
        )
        detalle_esquema = informe_esquema
    except Exception as exc:  # noqa: BLE001
        # No poder verificar el esquema es información, no un fallo de la consulta.
        esquema_al_dia = None
        detalle_esquema = {"error": f"{type(exc).__name__}: {exc}"}

    return EstadoSistema(
        plataforma="Plataforma de Validación Experimental de Tesis",
        version=VERSION_PLATAFORMA,
        backend="operativo",
        base_datos="sqlite",
        estado_base_datos="operativa",
        esquema_al_dia=esquema_al_dia,
        detalle_esquema=detalle_esquema,
        n_proyectos=n_proyectos,
        n_experimentos=n_experimentos,
        datos_experimentales=datos,
        ts_utc=datetime.now(timezone.utc).isoformat(),
    )


@app.get("/api/experimentos/disponibles", tags=["experimentos"])
def experimentos_disponibles(incluir_candidatos: bool = Query(True)) -> Any:
    """Lista los experimentos consultables y los candidatos evaluados.

    Con ``incluir_candidatos`` se publican también los candidatos que la identificación
    descartó —por ejemplo, una ronda del periodo 2026-1S cuyo nombre contiene `R03`—. Es
    deliberado: hace visible que la identificación fue un acto de evidencia y no de
    coincidencia de nombre.
    """
    consulta = _consulta_r03()
    candidatos = None
    if incluir_candidatos:
        from ..services.r03_reader import buscar_candidatos, ruta_experimento

        candidatos = buscar_candidatos(ruta_experimento().parents[2])
    return consulta.listar_experimentos(candidatos)


@app.get("/api/r03/estado", tags=["R03 2026-1E"])
def r03_estado() -> Any:
    """Estado de disponibilidad e identidad del experimento R03 2026-1E."""
    return _consulta_r03().estado_datos()


@app.get("/api/r03/panel", tags=["R03 2026-1E"])
def r03_panel() -> Any:
    """Panel del experimento: resumen, unidades, particiones, métricas e intervalos."""
    consulta = _consulta_r03()
    _exigir_experimento(consulta)
    return consulta.panel()


@app.get("/api/r03/metricas", tags=["R03 2026-1E"])
def r03_metricas() -> Any:
    """Métricas por partición, intervalos de confianza y objetivos medidos."""
    consulta = _consulta_r03()
    _exigir_experimento(consulta)
    panel = consulta.panel()
    return {
        "experimento_id": panel.experimento_id,
        "metricas_por_particion": [
            m.model_dump() for m in panel.metricas_por_particion
        ],
        "intervalos": [i.model_dump() for i in panel.intervalos],
        "objetivos": [o.model_dump() for o in panel.objetivos],
        "metricas_ausentes": [a.model_dump() for a in panel.metricas_ausentes],
        "fiabilidad": panel.fiabilidad,
        "concordancia": panel.concordancia,
        "controles_negativos": panel.controles_negativos,
        "leyenda_obligatoria": panel.leyenda_obligatoria,
        "ts_consulta_utc": panel.ts_consulta_utc,
    }


@app.get("/api/r03/corp", tags=["R03 2026-1E"])
def r03_corp() -> Any:
    """Panel CORP: curva de confiabilidad, ECE, Brier, LogLoss y AUC por partición."""
    consulta = _consulta_r03()
    _exigir_experimento(consulta)
    return consulta.corp()


@app.get("/api/r03/particiones", tags=["R03 2026-1E"])
def r03_particiones() -> Any:
    """Particiones del experimento, con la declaración de anidamiento."""
    consulta = _consulta_r03()
    _exigir_experimento(consulta)
    panel = consulta.panel()
    return {
        "experimento_id": panel.experimento_id,
        "particiones": [p.model_dump() for p in panel.particiones],
        "nota": (
            "`test_ciego` es subconjunto de `test`: se declara como tal y no se presenta "
            "como conjunto independiente."
        ),
    }


@app.get("/api/r03/manifiesto", tags=["R03 2026-1E"])
def r03_manifiesto() -> Any:
    """Manifiesto de integridad del experimento y mapa de hashes declarados."""
    consulta = _consulta_r03()
    _exigir_experimento(consulta)
    return consulta.manifiesto_salida()


@app.get("/api/r03/integridad", tags=["R03 2026-1E"])
def r03_integridad(profundo: bool = Query(True)) -> Any:
    """Verifica la integridad de los artefactos contra el manifiesto.

    Por omisión verifica **el árbol completo** (77 artefactos), que es lo que hace útil la
    respuesta: una verificación de integridad que responde «íntegro» tras mirar 3 de 77
    archivos es evidencia engañosa. El auditor adversarial lo demostró (defecto AUD-03): el
    endpoint somero devolvía `intacto: True` sobre un árbol con 2 artefactos alterados,
    mientras declaraba `total_declarados: 77`.

    Con `profundo=false` se verifica sólo el subconjunto esencial, para cuando se necesita
    una respuesta rápida. En ese caso la respuesta declara `es_completa: false`,
    `integro_global: null` y la lista de lo que quedó sin verificar, de modo que un
    consumidor no pueda confundir una comprobación parcial con una total.
    """
    from datetime import datetime, timezone

    from ..services.r03_reader import ARTEFACTOS_ESENCIALES

    consulta = _consulta_r03()
    _exigir_experimento(consulta)
    lector = consulta.lector
    verificacion = lector.verificar_integridad(
        None if profundo else ARTEFACTOS_ESENCIALES
    )
    return {
        "experimento_id": consulta.estado_datos().experimento_id,
        "ruta_origen": str(lector.raiz),
        "profundo": profundo,
        "integridad": verificacion.como_diccionario(),
        "intacto": verificacion.integro,
        # `intacto_global` es `null` cuando la verificación fue parcial: no se sabe, y
        # decir `true` sería afirmar más de lo que se comprobó.
        "intacto_global": verificacion.integro_global,
        "es_completa": verificacion.es_completa,
        "ts_utc": datetime.now(timezone.utc).isoformat(),
    }


@app.get("/api/r03/trazabilidad", tags=["R03 2026-1E"])
def r03_trazabilidad() -> Any:
    """Trazabilidad: manifiesto, inventario con hashes, pruebas, auditoría y límites."""
    consulta = _consulta_r03()
    _exigir_experimento(consulta)
    return consulta.trazabilidad()


@app.get("/api/r03/inventario", tags=["R03 2026-1E"])
def r03_inventario() -> Any:
    """Inventario de artefactos con su estado real de verificación."""
    consulta = _consulta_r03()
    _exigir_experimento(consulta)
    lector = consulta.lector
    return {
        "experimento_id": consulta.estado_datos().experimento_id,
        "resumen": lector.resumen_inventario(),
        "artefactos": [f.como_diccionario() for f in lector.inventario()],
    }


# ===========================================================================
# Interfaz web
# ===========================================================================


@app.get("/", response_class=HTMLResponse, include_in_schema=False)
def inicio():
    return HTMLResponse(LEER_INDEX())


# ---------------------------------------------------------------------------
# Registro de rondas R01–R05 (Sprint 02)
# ---------------------------------------------------------------------------


@app.get("/api/rondas", tags=["rondas"])
def listar_rondas() -> dict[str, Any]:
    """Listado de rondas para el selector del portal.

    Incluye las rondas no consultables con su motivo: una ronda que existe pero no
    puede consultarse desde aquí es información, no un vacío que se oculte.
    """
    from app.services.registro_rondas import listado_para_selector, verificar_unicidad

    return {
        "rondas": listado_para_selector(),
        "verificacion_unicidad": verificar_unicidad(),
        "nota": (
            "Cada ronda carga exclusivamente sus propios resultados. Los diez "
            "identificadores se conservan diferenciados para no atribuir a una "
            "ronda las cifras de otra."
        ),
    }


@app.get("/api/rondas/{ronda}", tags=["rondas"])
def ficha_de_ronda(ronda: str) -> dict[str, Any]:
    """Ficha completa de una ronda: identificadores, resultados, prerrequisitos.

    Devuelve 404 si el identificador no existe, en lugar de una ficha aproximada:
    una ronda inventada sería una atribución falsa.
    """
    from app.services.registro_rondas import por_ronda

    encontrada = por_ronda(ronda)
    if encontrada is None:
        raise HTTPException(
            status_code=404,
            detail=(
                f"La ronda '{ronda}' no existe en el registro. Consulte /api/rondas "
                "para ver los identificadores disponibles."
            ),
        )
    return encontrada.como_diccionario()


@app.get("/api/r05/estado", tags=["R05"])
def estado_r05() -> dict[str, Any]:
    """Estado de la ronda R05 y de sus exportaciones.

    Verifica la existencia real de los archivos generados y declara los conjuntos
    que la fuente no provee, en lugar de presentar la ronda como completa.
    """
    from app.services.registro_rondas import R05

    # La raíz del repositorio se resuelve subiendo desde este archivo, sin fijar
    # una ruta absoluta del equipo del investigador. `app/backend/main.py` está a
    # tres niveles de la aplicación y cuatro de la raíz del repositorio.
    raiz_repo = Path(__file__).resolve().parents[3]
    base = raiz_repo / "BATCH3_1_ACTUALIZACION_V2" / "SPRINT_02_R05_DISCERNIMIENTO"
    exportaciones = base / "06_EXPORTACIONES"
    archivos: list[dict[str, Any]] = []
    if exportaciones.exists():
        for ruta in sorted(exportaciones.glob("*.xlsx")):
            archivos.append(
                {
                    "archivo": ruta.name,
                    "bytes": ruta.stat().st_size,
                    "existe": True,
                }
            )
    manifiestos = []
    if exportaciones.exists():
        for ruta in sorted(exportaciones.glob("*_MANIFIESTO.json")):
            try:
                manifiestos.append(json.loads(ruta.read_text(encoding="utf-8")))
            except (json.JSONDecodeError, OSError):
                manifiestos.append({"archivo": ruta.name, "error": "No se pudo leer."})

    return {
        "ronda": R05.como_diccionario(),
        "artefactos_en_disco": archivos,
        "n_artefactos": len(archivos),
        "manifiestos": manifiestos,
        "carpeta_artefactos": str(base),
        "carpeta_existe": base.exists(),
        "nota": (
            "Los archivos Excel permanecen en disco y están excluidos del control "
            "de versiones: son entregables locales del investigador."
        ),
    }


# ---------------------------------------------------------------------------
# Evolución metodológica: skills, lecciones, rondas y mejoras recursivas
#
# Estas rutas publican el estado real del motor de mejora autorrecursiva. La
# información proviene de artefactos persistidos y del recorrido real del disco:
# no se sirven valores de demostración.
# ---------------------------------------------------------------------------

from ..services.evolucion_metodologica import ServicioEvolucion  # noqa: E402

RAIZ_REPOSITORIO = Path(__file__).resolve().parents[3]
SERVICIO_EVOLUCION = ServicioEvolucion(RAIZ_REPOSITORIO)


@app.get("/api/evolucion/skills", tags=["evolución metodológica"])
def evolucion_skills() -> dict[str, Any]:
    """Inventario real de las skills del repositorio, con versión y estado."""
    return SERVICIO_EVOLUCION.inventario_skills()


@app.get("/api/evolucion/lecciones", tags=["evolución metodológica"])
def evolucion_lecciones() -> dict[str, Any]:
    """Catálogo acumulado de lecciones aprendidas, con su procedencia."""
    return SERVICIO_EVOLUCION.lecciones()


@app.get("/api/evolucion/rondas", tags=["evolución metodológica"])
def evolucion_rondas() -> dict[str, Any]:
    """Historial de rondas R01...Rn con su ficha metodológica."""
    return SERVICIO_EVOLUCION.rondas()


@app.get("/api/evolucion/propuestas", tags=["evolución metodológica"])
def evolucion_propuestas() -> dict[str, Any]:
    """Propuestas de mejora de skills con su estado y trazabilidad."""
    return SERVICIO_EVOLUCION.propuestas()


@app.get("/api/evolucion/informe", tags=["evolución metodológica"])
def evolucion_informe() -> dict[str, Any]:
    """Informe de evolución metodológica de la última ronda cerrada."""
    return SERVICIO_EVOLUCION.informe()


@app.get("/api/evolucion/panel", tags=["evolución metodológica"])
def evolucion_panel() -> dict[str, Any]:
    """Panel consolidado: una sola llamada para la vista de evolución."""
    skills = SERVICIO_EVOLUCION.inventario_skills()
    lecciones = SERVICIO_EVOLUCION.lecciones()
    rondas = SERVICIO_EVOLUCION.rondas()
    propuestas = SERVICIO_EVOLUCION.propuestas()
    informe = SERVICIO_EVOLUCION.informe()
    return {
        "skills": skills,
        "lecciones": lecciones,
        "rondas": rondas,
        "propuestas": propuestas,
        "informe": informe,
        "fuente": "Artefactos reales persistidos y recorrido de disco.",
        "advertencia": (
            "La generación de propuestas es automática; la promoción de "
            "instrucciones metodológicas críticas requiere aprobación del "
            "investigador."
        ),
    }


@app.post("/api/evolucion/sembrar-lecciones", tags=["evolución metodológica"])
def evolucion_sembrar_lecciones() -> dict[str, Any]:
    """Persiste el catálogo de lecciones sin sobrescribir la historia previa."""
    return SERVICIO_EVOLUCION.sembrar_lecciones()


@app.post("/api/evolucion/cierre-ronda", tags=["evolución metodológica"])
def evolucion_cierre_ronda(
    ronda: str = Query(..., description="Identificador de la ronda, p. ej. R06"),
) -> dict[str, Any]:
    """Ejecuta el cierre metodológico de una ronda.

    Siembra lecciones, inventaría skills y verifica el catálogo. **No promueve**
    ninguna mejora: eso exige pruebas, auditoría y, si es crítica, aprobación.
    """
    return SERVICIO_EVOLUCION.ejecutar_cierre_de_ronda(ronda)


def LEER_INDEX() -> str:  # noqa: N802
    ruta = DIRECTORIO_PLANTILLAS / "index.html"
    if not ruta.exists():
        return (
            "<h1>Plataforma de Validación Experimental de Tesis</h1>"
            "<p>La interfaz no está disponible. Consulte /docs para la API.</p>"
        )
    return ruta.read_text(encoding="utf-8")


@app.exception_handler(Exception)
async def manejador_generico(_peticion: Any, exc: Exception) -> JSONResponse:
    """Devuelve el error real en lugar de un 500 opaco (RNF-012)."""
    return JSONResponse(
        status_code=500,
        content={"detail": f"{type(exc).__name__}: {exc}"},
    )
