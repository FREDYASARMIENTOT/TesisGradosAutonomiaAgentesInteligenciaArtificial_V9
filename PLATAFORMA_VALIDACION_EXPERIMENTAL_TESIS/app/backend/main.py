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
# Interfaz web
# ===========================================================================


@app.get("/", response_class=HTMLResponse, include_in_schema=False)
def inicio():
    return HTMLResponse(LEER_INDEX())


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
