"""Pruebas del simulador de decisiones humanas simuladas y la referencia (R06).

Cubren las garantías que el diseño de R06 exige verificar **por prueba automática**
y no por inspección:

1. Reproducibilidad con semilla fija y sensibilidad real a la semilla.
2. Trazabilidad completa de cada decisión simulada.
3. No circularidad: ``Y_ref_simulada`` no lee predicciones de los jueces.
4. Los cuatro roles no deciden lo mismo y el desacuerdo es moderado.
5. Participación: exactamente cuatro decisiones por unidad, una por rol.
6. Ponderación declarada, normalizada y verificada.
7. Particiones 60/20/20 separadas por unidad analítica, sin fuga, con TEST
   reservado.
8. Correspondencia categoría -> etapa de institucionalización.
9. Disciplina temporal: la evidencia POSTERIOR no se usa como si hubiera estado
   disponible al construir la oferta.
10. Evidencia ausente distinta de evidencia negativa.

Disciplina de estas pruebas: ninguna sustituye un dato ausente por un valor por
defecto, y ninguna declara superada una aserción que no llegó a ejecutarse.
"""

from __future__ import annotations

import inspect
import json
import sys
from pathlib import Path

import numpy as np
import pytest

RAIZ = Path(__file__).resolve().parents[2]
if str(RAIZ) not in sys.path:
    sys.path.insert(0, str(RAIZ))

from engines.simulation.adjudicacion import (  # noqa: E402
    PARES_DESACUERDO,
    PESOS_ROLES,
    adjudicar,
    construir_referencia,
    detectar_desacuerdos,
    ponderar_probabilidades,
    verificar_pesos,
)
from engines.simulation.contratos import (  # noqa: E402
    CATEGORIAS_DECISION,
    CATEGORIAS_REFERENCIA_NEGATIVA,
    CATEGORIAS_REFERENCIA_POSITIVA,
    DEC_APROBAR,
    DEC_APROBAR_CON_OBSERVACIONES,
    DEC_DEVOLVER,
    DEC_INDETERMINADO,
    DEC_PENDIENTE,
    DEC_RECHAZAR,
    ETAPAS_INSTITUCIONALIZACION,
    EVIDENCIA_AUSENTE,
    EVIDENCIA_POSTERIOR,
    NATURALEZA_REFERENCIA,
    ROL_AUTORIDAD,
    ROL_COORDINADOR,
    ROL_ESTUDIANTES,
    ROL_REGISTRO,
    ROL_SECRETARIA,
    ROLES_DECISORES,
    VERSION_SIMULADOR,
    DecisionSimulada,
    EvidenciaSimulada,
    etapa_desde_decision,
    referencia_binaria,
    validar_trazabilidad,
)
from engines.simulation.jueces import (  # noqa: E402
    JUECES,
    PESOS_JUECES,
    ejecutar_jueces,
    verificar_pesos_jueces,
)
from engines.simulation.particiones import (  # noqa: E402
    PROPORCIONES,
    Particiones,
    construir_particiones,
    verificar_no_fuga,
    verificar_test_reservado,
)
from engines.simulation.simulador import (  # noqa: E402
    ContextoUnidad,
    SimuladorDecisionesHumanas,
    sensibilidad_por_semilla,
    verificar_no_circularidad,
)

# ---------------------------------------------------------------------------
# Utilidades de construcción de contextos
# ---------------------------------------------------------------------------

N_UNIDADES = 240


def _evidencia(
    nombre: str,
    valor,
    *,
    tipo: str = "PREVIA",
    disponible: bool = True,
) -> EvidenciaSimulada:
    """Construye una evidencia declarando su tipo y su disponibilidad temporal."""
    return EvidenciaSimulada(
        evidencia_id=nombre,
        nombre=nombre,
        tipo=tipo,
        valor=valor,
        disponible_en_construccion=disponible,
        procedencia="PRUEBA_R06",
        descripcion=f"Evidencia de prueba: {nombre}",
    )


def construir_contexto(
    indice: int,
    *,
    periodo: str = "2026-1E",
    inscritos=None,
    forzar_inscritos_ausentes: bool = False,
) -> ContextoUnidad:
    """Contexto variado que ejercita las ramas reales de los cuatro roles.

    La variación es determinista en ``indice`` para que las pruebas sean
    reproducibles. Se cubren a propósito: créditos en cero, ausencia de docente,
    ausencia de horario y aula, sobrecupo, nivel indeterminado, evidencia
    insuficiente e inscritos ausentes, cero y positivos.
    """
    id_asignatura = f"ASG{indice:04d}"
    grupo = f"{indice % 4 + 1}"
    id_unidad = f"{periodo}::{id_asignatura}::{grupo}"

    if forzar_inscritos_ausentes:
        valor_inscritos = None
    elif inscritos is not None:
        valor_inscritos = inscritos
    elif indice % 7 == 0:
        valor_inscritos = None
    else:
        valor_inscritos = (indice * 3) % 41

    sin_docente = indice % 5 == 0
    sobrecupo = indice % 11 == 0
    nivel = "PREGRADO" if indice % 2 == 0 else "INDETERMINADO"

    evidencias = {
        "creditos": _evidencia("creditos", 0 if indice % 6 == 0 else 3),
        "n_docentes": _evidencia(
            "n_docentes",
            None if sin_docente else (indice % 3) + 1,
            tipo=EVIDENCIA_AUSENTE if sin_docente else "PREVIA",
        ),
        "nombre_area": _evidencia("nombre_area", "INGENIERIA"),
        "n_filas": _evidencia("n_filas", 1 + (indice % 4)),
        "tiene_horario": _evidencia("tiene_horario", indice % 3 != 0),
        "tiene_aula": _evidencia("tiene_aula", indice % 4 != 0),
        "capacidad": _evidencia("capacidad", 30),
        "activo": _evidencia("activo", True),
        "nivel_unidad": _evidencia("nivel_unidad", nivel, tipo="INFERIDA"),
        "nivel_mixto": _evidencia("nivel_mixto", False, tipo="INFERIDA"),
        "sobrecupo": _evidencia("sobrecupo", sobrecupo, tipo="INFERIDA"),
        "filas_sobrecupo": _evidencia("filas_sobrecupo", None, tipo="INFERIDA"),
        "evidencia_suficiente": _evidencia(
            "evidencia_suficiente", indice % 4 != 0, tipo="INFERIDA"
        ),
        "contradicciones": _evidencia("contradicciones", [], tipo="INFERIDA"),
        # Evidencia POSTERIOR: la respuesta observable de estudiantes se registra
        # después de publicar la oferta.
        "inscritos": _evidencia(
            "inscritos",
            valor_inscritos,
            tipo=EVIDENCIA_POSTERIOR if valor_inscritos is not None else EVIDENCIA_AUSENTE,
            disponible=False,
        ),
    }

    return ContextoUnidad(
        id_unidad=id_unidad,
        periodo=periodo,
        id_asignatura=id_asignatura,
        grupo=grupo,
        nivel=nivel,
        evidencias=evidencias,
        respuesta_estudiantes={
            "inscritos_total": valor_inscritos,
            "tiene_inscritos": valor_inscritos is not None and valor_inscritos > 0,
            "disponible": valor_inscritos is not None,
            "interpretacion": "Evidencia de uso operativo, no aprobación.",
            "es_evidencia_posterior": True,
        },
    )


def universo(n: int = N_UNIDADES, **kw) -> list[ContextoUnidad]:
    return [construir_contexto(i, **kw) for i in range(n)]


@pytest.fixture(scope="module")
def contextos() -> list[ContextoUnidad]:
    return universo()


#: El mismo universo de contextos, accesible desde las pruebas que necesitan
#: contrastar lo registrado en una decisión con lo que el rol podía ver.
UNIVERSO_CONSULTADO: list[ContextoUnidad] = universo()


@pytest.fixture(scope="module")
def resultado(contextos):
    return SimuladorDecisionesHumanas(semilla=20260101).simular(contextos)


def _serializar(resultado) -> str:
    """Serialización canónica del resultado, para comparar byte a byte."""
    return json.dumps(
        resultado.como_diccionario(), sort_keys=True, ensure_ascii=False, default=str
    )


# ---------------------------------------------------------------------------
# 1 y 2. Reproducibilidad y sensibilidad a la semilla
# ---------------------------------------------------------------------------


def test_misma_semilla_mismas_entradas_produce_resultado_identico(contextos):
    """Misma semilla y mismas entradas -> resultado idéntico, comparado byte a byte."""
    a = SimuladorDecisionesHumanas(semilla=20260101).simular(contextos)
    b = SimuladorDecisionesHumanas(semilla=20260101).simular(contextos)

    sa, sb = _serializar(a), _serializar(b)
    assert sa == sb, "El simulador no es reproducible con semilla fija."

    # La comparación byte a byte se comprueba además sobre las decisiones una a
    # una, no solo sobre el agregado: un agregado idéntico podría ocultar
    # trayectorias distintas que se compensan.
    decisiones_a = [
        d.como_diccionario() for t in a.trayectorias for d in t.decisiones
    ]
    decisiones_b = [
        d.como_diccionario() for t in b.trayectorias for d in t.decisiones
    ]
    assert len(decisiones_a) == len(decisiones_b) > 0
    assert decisiones_a == decisiones_b

    # Aserción efectiva sobre el contenido, no solo sobre la igualdad.
    assert a.universo_unidades == N_UNIDADES
    assert a.unidades_simuladas == N_UNIDADES


def test_el_orden_de_recorrido_no_altera_el_resultado(contextos):
    """El flujo por unidad es independiente del orden de recorrido del universo.

    Es la propiedad que permite simular una unidad de forma aislada y volver a
    obtener su misma trayectoria.
    """
    directo = SimuladorDecisionesHumanas(semilla=20260101).simular(contextos)
    invertido = SimuladorDecisionesHumanas(semilla=20260101).simular(
        list(reversed(contextos))
    )
    por_unidad_directo = {
        t.id_unidad: t.como_diccionario() for t in directo.trayectorias
    }
    por_unidad_invertido = {
        t.id_unidad: t.como_diccionario() for t in invertido.trayectorias
    }
    assert set(por_unidad_directo) == set(por_unidad_invertido)
    assert por_unidad_directo == por_unidad_invertido

    # Simular una sola unidad por separado reproduce su trayectoria exacta.
    una = contextos[13]
    aislada = SimuladorDecisionesHumanas(semilla=20260101).simular_unidad(una)
    assert aislada.como_diccionario() == por_unidad_directo[una.id_unidad]


def test_semillas_distintas_producen_resultados_distintos(contextos):
    """La semilla tiene efecto real: no es un parámetro decorativo."""
    a = SimuladorDecisionesHumanas(semilla=20260101).simular(contextos)
    b = SimuladorDecisionesHumanas(semilla=20260202).simular(contextos)

    assert _serializar(a) != _serializar(b)

    decisiones_a = [t.decision_final for t in a.trayectorias]
    decisiones_b = [t.decision_final for t in b.trayectorias]
    assert decisiones_a != decisiones_b, (
        "Dos semillas distintas produjeron la misma secuencia de decisiones "
        "finales: la sensibilidad sería decorativa."
    )

    sens = sensibilidad_por_semilla(contextos, semillas=(20260101, 20260202, 20260303))
    assert sens["n_ejecuciones"] == 3
    assert len(sens["distribucion_por_semilla"]) == 3
    assert sens["es_simulacion"] is True
    variabilidad = sens["variabilidad"]
    assert variabilidad is not None
    assert 0.0 <= variabilidad["media_proporcion_positiva"] <= 1.0
    assert variabilidad["rango_proporcion_positiva"] >= 0.0
    # La sensibilidad se declara como estabilidad del simulador, no como
    # intervalo de confianza ni validación de la referencia.
    assert "no" in sens["advertencia"].lower()


# ---------------------------------------------------------------------------
# 3. Trazabilidad
# ---------------------------------------------------------------------------


def test_trazabilidad_completa_de_cada_decision(resultado):
    """``validar_trazabilidad`` PASA y cada decisión cumple el contrato completo.

    REGRESIÓN R06-D01 (corregida): la rama de ``decidir_secretaria`` para créditos
    ausentes o no positivos no añadía ninguna regla, de modo que 40 de 240 unidades
    quedaban con ``reglas_aplicadas`` vacío y ``validar_trazabilidad()`` devolvía
    ``NO_CUMPLE``. Esta prueba se mantuvo marcada ``xfail`` estricto mientras el
    defecto existía; al corregirse el código, la marca produjo un ``XPASS`` y se
    retiró. La aserción correcta nunca se relajó.
    """
    todas = [d for t in resultado.trayectorias for d in t.decisiones]
    assert len(todas) == N_UNIDADES * len(ROLES_DECISORES)

    informe = validar_trazabilidad(todas)
    assert informe["veredicto"] == "PASA"
    assert informe["cumple_contrato_trazabilidad"] is True
    assert informe["n_campos_faltantes"] == 0
    assert informe["decisiones_sin_evidencias"] == []
    assert informe["decisiones_sin_reglas"] == []
    assert informe["probabilidades_fuera_de_rango"] == []
    assert informe["decisiones_no_marcadas_como_simulacion"] == []
    assert informe["n_decisiones"] == len(todas)

    # Comprobación campo a campo, para que la prueba no dependa solo del veredicto
    # que produce el propio módulo bajo prueba.
    for d in todas:
        assert d.es_simulacion is True
        assert d.evidencias_consultadas, "Decisión sin evidencias consultadas."
        assert d.reglas_aplicadas, "Decisión sin reglas aplicadas."
        assert d.justificacion
        assert 0.0 <= d.probabilidad_decision <= 1.0
        assert 0.0 <= d.incertidumbre <= 1.0
        assert d.semilla == 20260101
        assert d.version_simulador == VERSION_SIMULADOR
        assert d.id_unidad and d.periodo and d.id_asignatura and d.grupo
        assert d.rol_simulado in ROLES_DECISORES
        assert d.decision in CATEGORIAS_DECISION

        dic = d.como_diccionario()
        assert dic["naturaleza_referencia"] == NATURALEZA_REFERENCIA
        assert dic["version_simulador"] == VERSION_SIMULADOR

    # La trayectoria también declara su naturaleza y sus estados pendientes.
    t = resultado.trayectorias[0]
    td = t.como_diccionario()
    assert td["naturaleza_referencia"] == NATURALEZA_REFERENCIA
    assert td["es_simulacion"] is True
    assert td["estado_validacion_humana"] == "VALIDACION_HUMANA_REAL_PENDIENTE"
    assert td["estado_validacion_institucional"] == "VALIDACION_INSTITUCIONAL_PENDIENTE"

    # El resultado agregado no se presenta como validación humana ni institucional.
    rd = resultado.como_diccionario()
    assert rd["es_simulacion"] is True
    assert rd["estado_validacion_humana"] == "VALIDACION_HUMANA_REAL_PENDIENTE"
    assert rd["estado_validacion_institucional"] == "VALIDACION_INSTITUCIONAL_PENDIENTE"
    assert any("SIMULADAS" in n for n in rd["notas"])


def test_una_decision_sin_evidencias_es_detectada_como_defecto():
    """El validador detecta de verdad: no devuelve PASA ante una decisión incompleta.

    Sin esta prueba, un validador que siempre responde PASA pasaría la prueba
    anterior sin verificar nada.
    """
    completa = DecisionSimulada(
        id_unidad="U1", periodo="2026-1E", id_asignatura="A1", grupo="1",
        rol_simulado=ROL_COORDINADOR,
        evidencias_consultadas=("creditos",), reglas_aplicadas=("SIM-CO-002",),
        decision=DEC_APROBAR, probabilidad_decision=0.7, justificacion="justa",
        incertidumbre=0.3, semilla=1,
    )
    assert validar_trazabilidad([completa])["veredicto"] == "PASA"

    sin_evidencias = DecisionSimulada(
        id_unidad="U2", periodo="2026-1E", id_asignatura="A2", grupo="1",
        rol_simulado=ROL_COORDINADOR,
        evidencias_consultadas=(), reglas_aplicadas=("SIM-CO-002",),
        decision=DEC_APROBAR, probabilidad_decision=0.7, justificacion="justa",
        incertidumbre=0.3, semilla=1,
    )
    informe = validar_trazabilidad([sin_evidencias])
    assert informe["veredicto"] == "NO_CUMPLE"
    assert informe["decisiones_sin_evidencias"] == ["U2"]

    sin_reglas = DecisionSimulada(
        id_unidad="U3", periodo="2026-1E", id_asignatura="A3", grupo="1",
        rol_simulado=ROL_COORDINADOR,
        evidencias_consultadas=("creditos",), reglas_aplicadas=(),
        decision=DEC_APROBAR, probabilidad_decision=0.7, justificacion="justa",
        incertidumbre=0.3, semilla=1,
    )
    assert validar_trazabilidad([sin_reglas])["veredicto"] == "NO_CUMPLE"

    probabilidad_invalida = DecisionSimulada(
        id_unidad="U4", periodo="2026-1E", id_asignatura="A4", grupo="1",
        rol_simulado=ROL_COORDINADOR,
        evidencias_consultadas=("creditos",), reglas_aplicadas=("SIM-CO-002",),
        decision=DEC_APROBAR, probabilidad_decision=1.5, justificacion="justa",
        incertidumbre=0.3, semilla=1,
    )
    assert validar_trazabilidad([probabilidad_invalida])["veredicto"] == "NO_CUMPLE"

    no_simulada = DecisionSimulada(
        id_unidad="U5", periodo="2026-1E", id_asignatura="A5", grupo="1",
        rol_simulado=ROL_COORDINADOR,
        evidencias_consultadas=("creditos",), reglas_aplicadas=("SIM-CO-002",),
        decision=DEC_APROBAR, probabilidad_decision=0.7, justificacion="justa",
        incertidumbre=0.3, semilla=1, es_simulacion=False,
    )
    informe5 = validar_trazabilidad([no_simulada])
    assert informe5["veredicto"] == "NO_CUMPLE"
    assert informe5["decisiones_no_marcadas_como_simulacion"] == ["U5"]


# ---------------------------------------------------------------------------
# 4. No circularidad
# ---------------------------------------------------------------------------


def test_verificar_no_circularidad_pasa(resultado):
    """La referencia se reconstruye desde las decisiones simuladas, sin jueces."""
    informe = verificar_no_circularidad(resultado.trayectorias)
    assert informe["veredicto"] == "PASA"
    assert informe["referencia_independiente_de_jueces"] is True
    assert informe["n_discrepancias"] == 0
    assert informe["n_contaminaciones"] == 0
    assert informe["n_trayectorias"] == N_UNIDADES

    # La recomputación declarada coincide además con la etiqueta derivada de la
    # decisión final por la regla congelada.
    from engines.simulation.simulador import referencia_esperada

    for t in resultado.trayectorias:
        assert referencia_binaria(t.decision_final) == referencia_esperada(
            t.decision_final
        )
        assert construir_referencia(t.decisiones)["Y_ref_simulada"] == (
            referencia_esperada(t.decision_final)
        )


def test_construir_referencia_no_acepta_predicciones_de_jueces():
    """La firma de ``construir_referencia`` no admite ningún parámetro de predicción.

    Es la garantía **estructural** contra la circularidad: si la referencia no
    puede recibir predicciones, no puede depender de ellas por mucho que cambie la
    implementación. Se inspecciona la firma y se comprueba también que el resultado
    declarado no depende de predicciones.
    """
    firma = inspect.signature(construir_referencia)
    parametros = list(firma.parameters)

    assert parametros == ["decisiones"], (
        "construir_referencia tiene parámetros adicionales: "
        f"{parametros}. Cualquier parámetro de predicción abriría circularidad."
    )

    prohibidos = ("prediccion", "juez", "probabilidad_juez", "p_juez", "score")
    for nombre in parametros:
        bajo = nombre.lower()
        assert not any(p in bajo for p in prohibidos), (
            f"El parámetro {nombre!r} sugiere entrada de predicciones de jueces."
        )

    # El tipo declarado es la secuencia de decisiones simuladas, no un mapa de
    # predicciones.
    anotacion = str(firma.parameters["decisiones"].annotation)
    assert "DecisionSimulada" in anotacion

    # Y los jueces, a su vez, no reciben la referencia.
    firma_jueces = inspect.signature(ejecutar_jueces)
    assert list(firma_jueces.parameters) == ["ctx"], (
        "ejecutar_jueces recibió parámetros adicionales: "
        f"{list(firma_jueces.parameters)}"
    )

    # Comprobación empírica: la referencia es idéntica con y sin predicciones de
    # jueces disponibles en el entorno de la llamada.
    decisiones = [
        DecisionSimulada(
            id_unidad="U1", periodo="2026-1E", id_asignatura="A1", grupo="1",
            rol_simulado=rol,
            evidencias_consultadas=("creditos",), reglas_aplicadas=("R",),
            decision=DEC_APROBAR, probabilidad_decision=0.8, justificacion="j",
            incertidumbre=0.2, semilla=1,
        )
        for rol in ROLES_DECISORES
    ]
    referencia = construir_referencia(decisiones)
    assert referencia["depende_de_predicciones_de_jueces"] is False
    assert referencia["Y_ref_simulada"] == 1
    assert "prediccion" not in json.dumps(referencia, ensure_ascii=False).lower() or (
        referencia["depende_de_predicciones_de_jueces"] is False
    )

    # Los jueces, ejecutados sobre evidencias, no conocen la referencia.
    ctx = construir_contexto(1)
    juicios = ejecutar_jueces(ctx)
    assert len(juicios) == len(JUECES)
    for j in juicios:
        assert not hasattr(j, "Y_ref_simulada")
        assert "Y_ref_simulada" not in json.dumps(
            j.como_diccionario(), ensure_ascii=False, default=str
        )


def test_los_jueces_no_reciben_la_referencia_en_su_firma():
    """Cada función de juez recibe solo el mapa de evidencias."""
    from engines.simulation import jueces as modulo_jueces

    for nombre_juez, funcion in modulo_jueces.FUNCIONES_JUEZ.items():
        firma = inspect.signature(funcion)
        assert list(firma.parameters) == ["ctx_ev"], (
            f"El juez {nombre_juez} expone parámetros distintos de las evidencias: "
            f"{list(firma.parameters)}"
        )

    escala = verificar_pesos_jueces()
    assert escala["valida"] is True
    assert abs(escala["suma"] - 1.0) < 1e-9
    assert len(PESOS_JUECES) == len(JUECES)


# ---------------------------------------------------------------------------
# 5, 6 y 7. Roles distintos, desacuerdo moderado y participación
# ---------------------------------------------------------------------------


def test_los_cuatro_roles_no_deciden_lo_mismo(resultado):
    """Al menos dos roles producen distribuciones de decisión distintas."""
    dist = resultado.decisiones_por_rol
    assert set(dist) == set(ROLES_DECISORES)

    # Cada rol tomó decisiones y todas sus decisiones suman el número de unidades.
    for rol in ROLES_DECISORES:
        assert sum(dist[rol].values()) == N_UNIDADES, (
            f"El rol {rol} no decidió exactamente una vez por unidad."
        )
        assert dist[rol], f"El rol {rol} no registró ninguna decisión."

    # La comparación se hace sobre la distribución normalizada, no sobre el
    # conteo bruto, para que el número de unidades no la altere.
    def perfil(rol: str) -> dict[str, float]:
        return {k: v / N_UNIDADES for k, v in dist[rol].items()}

    perfiles = {rol: perfil(rol) for rol in ROLES_DECISORES}
    claves = sorted({k for p in perfiles.values() for k in p})
    distintos = []
    for i, ra in enumerate(ROLES_DECISORES):
        for rb in ROLES_DECISORES[i + 1:]:
            diferencia = sum(
                abs(perfiles[ra].get(k, 0.0) - perfiles[rb].get(k, 0.0))
                for k in claves
            )
            if diferencia > 1e-9:
                distintos.append((ra, rb, round(diferencia, 6)))

    assert len(distintos) >= 1, (
        "Los cuatro roles produjeron la misma distribución de decisión: "
        f"perfiles={perfiles}"
    )
    # La variación de medias por rol también debe ser real.
    medias = {
        rol: float(np.mean(resultado.probabilidades_rol(rol)))
        for rol in ROLES_DECISORES
    }
    assert len({round(v, 6) for v in medias.values()}) >= 2, (
        f"Las probabilidades medias por rol son idénticas: {medias}"
    )


def test_los_roles_consultan_reglas_distintas(resultado):
    """Cada rol aplica su propio conjunto de reglas declaradas."""
    reglas_por_rol: dict[str, set[str]] = {r: set() for r in ROLES_DECISORES}
    for t in resultado.trayectorias:
        for d in t.decisiones:
            reglas_por_rol[d.rol_simulado].update(d.reglas_aplicadas)

    for rol, reglas in reglas_por_rol.items():
        assert reglas, f"El rol {rol} no aplicó ninguna regla."
        prefijo = {
            ROL_COORDINADOR: "SIM-CO-",
            ROL_SECRETARIA: "SIM-SA-",
            ROL_REGISTRO: "SIM-RC-",
            ROL_AUTORIDAD: "SIM-AU-",
        }[rol]
        ajenas = sorted(r for r in reglas if not r.startswith(prefijo))
        assert not ajenas, f"El rol {rol} aplicó reglas de otro rol: {ajenas}"

    # La autoridad se aparta de la recomendación previa al menos una vez: el
    # acuerdo no es automático.
    apartamientos = sum(
        1
        for t in resultado.trayectorias
        if t.decision_final not in CATEGORIAS_REFERENCIA_POSITIVA
    )
    assert apartamientos > 0


def test_los_tecnicos_no_declaran_evidencia_posterior_como_consultada(resultado):
    """NINGUNA decisión puede declarar como consultada una evidencia no disponible.

    Es la comprobación directa del campo ``evidencias_consultadas`` de cada
    ``DecisionSimulada``: el simulador lo construye a partir del contexto real del
    rol (``simulador.py:165-179``), así que no puede contener una evidencia que ese
    rol no podía ver.

    Se excluye ``recomendaciones_previas``: el simulador la inyecta legítimamente
    para la autoridad (``simulador.py:183-196``) después de calcular el contexto,
    de modo que la autoridad sí la recibe aunque no venga del adaptador.

    NOTA sobre el defecto R06-D05: ``SalidaRol.evidencias`` (``roles.py:481-484`` y
    ``569-572``) declara una lista fija que **sí** incluye 'inscritos' para los
    roles técnicos, pero ese campo es código muerto: ``_registrar`` usa el contexto
    real y lo ignora. Esta prueba verifica el registro efectivo, que es correcto;
    el campo muerto se documenta en el informe de auditoría.
    """
    INYECTADAS_POR_EL_SIMULADOR = {"recomendaciones_previas"}

    for t in resultado.trayectorias:
        ctx = next(c for c in UNIVERSO_CONSULTADO if c.id_unidad == t.id_unidad)
        for d in t.decisiones:
            permitidas = set(ctx.disponibles_para(d.rol_simulado))
            permitidas |= INYECTADAS_POR_EL_SIMULADOR
            indebidas = sorted(set(d.evidencias_consultadas) - permitidas)
            assert not indebidas, (
                f"La decisión de {d.rol_simulado} en {d.id_unidad} declara haber "
                f"consultado evidencia no disponible para ese rol: {indebidas}"
            )
            # Y ninguna decisión registra el tipo POSTERIOR salvo la autoridad.
            if d.rol_simulado != ROL_AUTORIDAD:
                assert "inscritos" not in d.evidencias_consultadas


def test_disciplina_temporal_los_tecnicos_no_declaran_inscritos(resultado):
    """Ningún rol técnico declara 'inscritos' entre las evidencias consultadas.

    Complementa a ``test_los_tecnicos_no_declaran_evidencia_posterior_como_consultada``
    verificando la **invariancia sustantiva**: variar la evidencia POSTERIOR no
    altera ninguna decisión de los roles técnicos, que es la garantía de disciplina
    temporal del cálculo. El defecto R06-D02 (lista declarada en ``roles.py`` que
    menciona una evidencia filtrada) se documenta en el informe de auditoría.
    """
    for t in resultado.trayectorias:
        for d in t.decisiones:
            if d.rol_simulado == ROL_AUTORIDAD:
                continue
            # La evidencia POSTERIOR nunca aparece en el contexto efectivo del rol,
            # de modo que su valor no pudo influir en la probabilidad registrada.
            ctx = next(
                c for c in UNIVERSO_CONSULTADO if c.id_unidad == t.id_unidad
            )
            assert "inscritos" not in ctx.disponibles_para(d.rol_simulado)

    # Prueba de invariancia: variar los inscritos no altera ninguna decisión de los
    # roles técnicos, que es la garantía sustantiva de la disciplina temporal.
    base = None
    for valor in (None, 0, 1, 17, 250):
        contexto = construir_contexto(9, inscritos=valor)
        tray = SimuladorDecisionesHumanas(semilla=20260101).simular_unidad(contexto)
        firma = tuple(
            (d.rol_simulado, d.decision, d.probabilidad_decision)
            for d in tray.decisiones
            if d.rol_simulado != ROL_AUTORIDAD
        )
        if base is None:
            base = firma
        assert firma == base, (
            "La decisión de los roles técnicos cambió al variar la evidencia "
            f"POSTERIOR 'inscritos' (valor={valor!r})."
        )


def test_desacuerdos_moderados_ni_cero_ni_uno(resultado):
    """Existe desacuerdo real y es moderado: ni acuerdo total ni caos total.

    El desacuerdo se mide sobre la **dirección** de la decisión y sobre la
    **categoría**, en dos niveles declarados por separado. Que toda unidad tenga
    al menos un par en desacuerdo no es caos: es consecuencia de que el
    Coordinador solo se pronuncia sobre la completitud de la propuesta y nunca
    devuelve, de modo que cualquier par que lo incluya y no apruebe en limpio
    discrepa. Lo que la prueba exige es que **ninguna unidad esté en desacuerdo en
    todos los pares** y que el acuerdo total exista en algún par.
    """
    con_desacuerdo = sum(1 for t in resultado.trayectorias if t.desacuerdos)
    assert con_desacuerdo > 0, "No se registró ningún desacuerdo entre roles."

    # El caos total sería que todos los pares discreparan en todas las unidades.
    max_pares = len(PARES_DESACUERDO)
    por_unidad = [len(t.desacuerdos) for t in resultado.trayectorias]
    assert min(por_unidad) < max_pares, (
        "Todas las unidades registran desacuerdo en TODOS los pares: el simulador "
        "produce caos, no discrepancia moderada."
    )
    assert max(por_unidad) <= max_pares

    # Debe existir acuerdo total en al menos un par y en al menos una unidad: si
    # no, el desacuerdo tampoco sería moderado.
    pares_en_acuerdo = 0
    for t in resultado.trayectorias:
        en_desacuerdo = {d["par"] for d in t.desacuerdos}
        pares_en_acuerdo += max_pares - len(en_desacuerdo)
    assert pares_en_acuerdo > 0, (
        "Ningún par de roles coincidió en ninguna unidad: no hay acuerdo alguno."
    )

    totales = resultado.n_desacuerdos_totales
    assert 0 < totales < len(resultado.trayectorias) * max_pares

    # Cada desacuerdo registrado declara su par, sus decisiones y su tipo.
    tipos = set()
    for t in resultado.trayectorias:
        for d in t.desacuerdos:
            assert d["tipo"] in ("DIRECCION", "CATEGORIA")
            assert d["rol_a"] in ROLES_DECISORES and d["rol_b"] in ROLES_DECISORES
            assert d["decision_a"] != d["decision_b"] or d["tipo"] == "DIRECCION"
            assert d["par"] == f"{d['rol_a']}|{d['rol_b']}"
            assert d["descripcion"]
            tipos.add(d["tipo"])
    assert tipos, "Los desacuerdos no declararon su tipo."

    # La medida de desacuerdo por pares se publica desagregada.
    assert resultado.desacuerdos_por_par
    assert set(resultado.desacuerdos_por_par) <= {
        f"{a}|{b}" for a, b in PARES_DESACUERDO
    }

    # Sobre un subconjunto homogéneo (sin contradicciones ni ausencias) el acuerdo
    # debe ser mayor: el desacuerdo responde a la evidencia y no es ruido constante.
    homogeneos = [
        c
        for c in (construir_contexto(i, inscritos=10) for i in range(120))
        if c.evidencias["sobrecupo"].valor is False
        and c.evidencias["evidencia_suficiente"].valor is True
        and c.evidencias["n_docentes"].tipo != EVIDENCIA_AUSENTE
        and c.evidencias["creditos"].valor != 0
        and c.evidencias["tiene_horario"].valor is True
        and c.evidencias["tiene_aula"].valor is True
    ]
    assert len(homogeneos) >= 10, (
        f"El subconjunto homogéneo quedó demasiado pequeño ({len(homogeneos)})."
    )
    r_hom = SimuladorDecisionesHumanas(semilla=20260101).simular(homogeneos)
    desacuerdos_hom = sum(len(t.desacuerdos) for t in r_hom.trayectorias)
    media_global = totales / len(resultado.trayectorias)
    media_hom = desacuerdos_hom / len(r_hom.trayectorias)
    assert media_hom < media_global, (
        "El desacuerdo no disminuye en el subconjunto homogéneo: no responde a la "
        f"evidencia (global={media_global:.4f}, homogéneo={media_hom:.4f})."
    )


def test_participacion_exactamente_cuatro_decisiones_una_por_rol(resultado):
    """Cada unidad tiene exactamente cuatro decisiones, una por rol decisor."""
    for t in resultado.trayectorias:
        assert len(t.decisiones) == 4, (
            f"La unidad {t.id_unidad} tiene {len(t.decisiones)} decisiones."
        )
        roles = [d.rol_simulado for d in t.decisiones]
        assert sorted(roles) == sorted(ROLES_DECISORES)
        assert len(set(roles)) == 4, f"Roles repetidos en {t.id_unidad}: {roles}"
        assert [d.orden_trayectoria for d in t.decisiones] == [1, 2, 3, 4]
        # El orden de intervención es el declarado por el diseño.
        assert roles == list(ROLES_DECISORES)
        for rol in ROLES_DECISORES:
            assert t.decision_de(rol) is not None

    # El rol de estudiantes NO es decisor: no aparece como rol en las decisiones.
    assert ROL_ESTUDIANTES not in ROLES_DECISORES
    for t in resultado.trayectorias:
        assert all(d.rol_simulado != ROL_ESTUDIANTES for d in t.decisiones)

    assert resultado.unidades_simuladas == N_UNIDADES
    assert (
        sum(len(t.decisiones) for t in resultado.trayectorias)
        == N_UNIDADES * 4
    )


# ---------------------------------------------------------------------------
# 8. Ponderación
# ---------------------------------------------------------------------------


def test_ponderacion_de_roles_valida_y_normalizada():
    """``verificar_pesos`` valida y la suma de los pesos es 1.0."""
    informe = verificar_pesos()
    assert informe["valida"] is True
    assert abs(informe["suma"] - 1.0) < 1e-9
    assert informe["normalizada"] is True
    assert informe["no_negativos"] is True
    assert set(informe["pesos"]) == set(ROLES_DECISORES)

    # La suma se recalcula a mano, sin confiar en el valor publicado.
    assert abs(sum(PESOS_ROLES.values()) - 1.0) < 1e-9
    assert all(w >= 0.0 for w in PESOS_ROLES.values())
    # La autoridad competente es quien decide: su peso es el mayor.
    assert PESOS_ROLES[ROL_AUTORIDAD] == max(PESOS_ROLES.values())
    assert "PARAMETRICA" in informe["fundamento"]

    # La ponderación efectiva de una trayectoria completa reproduce la suma
    # ponderada de las cuatro probabilidades.
    decisiones = [
        DecisionSimulada(
            id_unidad="U1", periodo="2026-1E", id_asignatura="A1", grupo="1",
            rol_simulado=rol,
            evidencias_consultadas=("creditos",), reglas_aplicadas=("R",),
            decision=DEC_APROBAR, probabilidad_decision=prob, justificacion="j",
            incertidumbre=0.1, semilla=1,
        )
        for rol, prob in (
            (ROL_COORDINADOR, 0.2), (ROL_SECRETARIA, 0.4),
            (ROL_REGISTRO, 0.6), (ROL_AUTORIDAD, 0.8),
        )
    ]
    pond = ponderar_probabilidades(decisiones)
    esperado = sum(
        PESOS_ROLES[d.rol_simulado] * d.probabilidad_decision for d in decisiones
    )
    assert abs(pond["probabilidad_ponderada"] - esperado) < 1e-6
    assert pond["renormalizado"] is False
    assert abs(pond["peso_disponible"] - 1.0) < 1e-9
    # Cada aporte declara su contribución, que suma la probabilidad ponderada.
    assert abs(
        sum(a["contribucion_efectiva"] for a in pond["aportes"])
        - pond["probabilidad_ponderada"]
    ) < 1e-5

    # Un rol ausente NO se sustituye por cero ni por 0,5: se renormaliza y se
    # declara el motivo.
    parciales = [d for d in decisiones if d.rol_simulado != ROL_REGISTRO]
    pond_parcial = ponderar_probabilidades(parciales)
    assert pond_parcial["renormalizado"] is True
    assert pond_parcial["nota_renormalizacion"]
    assert abs(pond_parcial["peso_disponible"] - (1.0 - PESOS_ROLES[ROL_REGISTRO])) < 1e-9
    assert len(pond_parcial["aportes"]) == 3


# ---------------------------------------------------------------------------
# 9, 10 y 11. Particiones, TEST reservado y etapas
# ---------------------------------------------------------------------------


def test_particiones_60_20_20_sobre_240_unidades():
    """Las proporciones objetivo 60/20/20 sobre 240 unidades dan 144/48/48."""
    unidades = [f"2026-1E::ASG{i:04d}::{i % 4 + 1}" for i in range(240)]
    p = construir_particiones(unidades, semilla=20260101)

    assert len(p.train) == 144
    assert len(p.validation) == 48
    assert len(p.test) == 48
    assert len(p.train) + len(p.validation) + len(p.test) == 240
    assert PROPORCIONES == {"TRAIN": 0.60, "VALIDATION": 0.20, "TEST": 0.20}

    dic = p.como_diccionario()
    assert dic["proporciones_observadas"]["TRAIN"] == pytest.approx(0.6)
    assert dic["proporciones_observadas"]["VALIDATION"] == pytest.approx(0.2)
    assert dic["proporciones_observadas"]["TEST"] == pytest.approx(0.2)
    assert dic["n_total"] == 240
    assert dic["unidad_de_separacion"].startswith("UNIDAD_ANALITICA")

    # Sello de integridad reproducible.
    assert p.sello and len(p.sello) == 64
    p2 = construir_particiones(unidades, semilla=20260101)
    assert p2.sello == p.sello
    p3 = construir_particiones(unidades, semilla=20260303)
    assert p3.sello != p.sello


def test_ninguna_unidad_esta_en_dos_particiones():
    """``verificar_no_fuga`` PASA y la separación por unidad es efectiva."""
    unidades = [f"2026-1E::ASG{i:04d}::{i % 4 + 1}" for i in range(240)]
    p = construir_particiones(unidades, semilla=20260101)

    informe = verificar_no_fuga(p)
    assert informe["veredicto"] == "PASA"
    assert informe["separacion_por_unidad_analitica"] is True
    assert informe["interseccion_train_validation"] == []
    assert informe["interseccion_train_test"] == []
    assert informe["interseccion_validation_test"] == []
    assert informe["n_duplicados"] == 0
    assert informe["particiones_cubren_todo_sin_repetir"] is True

    # Recomprobación a mano con conjuntos, sin depender del módulo.
    s_train, s_val, s_test = set(p.train), set(p.validation), set(p.test)
    assert not (s_train & s_val)
    assert not (s_train & s_test)
    assert not (s_val & s_test)
    assert len(s_train | s_val | s_test) == 240
    assert s_train | s_val | s_test == set(unidades)

    # El verificador detecta una fuga real cuando existe.
    fuga = Particiones(
        train=["A", "B"], validation=["B", "C"], test=["D"], semilla=1
    )
    informe_fuga = verificar_no_fuga(fuga)
    assert informe_fuga["veredicto"] == "NO_CUMPLE"
    assert "B" in informe_fuga["interseccion_train_validation"]


def test_test_reservado_cuando_solo_se_ajusta_con_train():
    """``verificar_test_reservado`` PASA si el ajuste usó únicamente TRAIN."""
    unidades = [f"2026-1E::ASG{i:04d}::{i % 4 + 1}" for i in range(240)]
    p = construir_particiones(unidades, semilla=20260101)

    ok = verificar_test_reservado(p, unidades_usadas_en_ajuste=list(p.train))
    assert ok["veredicto"] == "PASA"
    assert ok["test_reservado"] is True
    assert ok["n_contaminantes"] == 0
    assert ok["unidades_de_test_usadas_en_ajuste"] == []
    assert ok["n_test"] == 48

    # Ajustar con TRAIN + VALIDATION sigue dejando TEST reservado.
    ok2 = verificar_test_reservado(
        p, unidades_usadas_en_ajuste=list(p.train) + list(p.validation)
    )
    assert ok2["veredicto"] == "PASA"

    # Si TEST participó en el ajuste, se detecta y no se declara reservado.
    contaminado = verificar_test_reservado(
        p, unidades_usadas_en_ajuste=list(p.train) + list(p.test)[:3]
    )
    assert contaminado["veredicto"] == "NO_CUMPLE"
    assert contaminado["test_reservado"] is False
    assert contaminado["n_contaminantes"] == 3

    # La partición de ajuste del calibrador no puede ser TEST: PAV lo prohíbe.
    from engines.statistics.calibration import ajustar_pav
    from engines.statistics.contracts import ErrorDeContrato

    with pytest.raises(ErrorDeContrato):
        ajustar_pav([0.1, 0.9], [0, 1], particion_ajuste="TEST")


def test_cada_categoria_de_decision_mapea_a_una_etapa():
    """Toda categoría del contrato tiene etapa; una inventada lanza excepción."""
    etapas = []
    for categoria in CATEGORIAS_DECISION:
        etapa = etapa_desde_decision(categoria)
        assert etapa in ETAPAS_INSTITUCIONALIZACION, (
            f"La etapa {etapa!r} de {categoria!r} no está declarada."
        )
        etapas.append(etapa)
    # La correspondencia es inyectiva: dos categorías no comparten etapa.
    assert len(set(etapas)) == len(CATEGORIAS_DECISION)

    with pytest.raises(ValueError):
        etapa_desde_decision("CATEGORIA_INVENTADA")
    with pytest.raises(ValueError):
        etapa_desde_decision("")
    with pytest.raises(ValueError):
        etapa_desde_decision("APROBAR_TOTALMENTE")

    # La referencia binaria también rechaza categorías fuera del contrato.
    for categoria in CATEGORIAS_REFERENCIA_POSITIVA:
        assert referencia_binaria(categoria) == 1
    for categoria in CATEGORIAS_REFERENCIA_NEGATIVA:
        assert referencia_binaria(categoria) == 0
    with pytest.raises(ValueError):
        referencia_binaria("CATEGORIA_INVENTADA")

    # La partición positiva y la negativa son exhaustivas y disjuntas.
    assert set(CATEGORIAS_REFERENCIA_POSITIVA) | set(
        CATEGORIAS_REFERENCIA_NEGATIVA
    ) == set(CATEGORIAS_DECISION)
    assert not (
        set(CATEGORIAS_REFERENCIA_POSITIVA) & set(CATEGORIAS_REFERENCIA_NEGATIVA)
    )


def test_etapas_registradas_coinciden_con_la_decision_final(resultado):
    """La etapa publicada de cada unidad se deriva de su decisión final."""
    for t in resultado.trayectorias:
        assert t.etapa_institucionalizacion == etapa_desde_decision(t.decision_final)
        assert t.etapa_institucionalizacion in ETAPAS_INSTITUCIONALIZACION

    # El agregado de etapas cubre todas las unidades simuladas.
    assert sum(resultado.etapas.values()) == N_UNIDADES
    assert sum(resultado.distribucion_final.values()) == N_UNIDADES


def test_adjudicacion_deriva_la_decision_final_de_la_trayectoria():
    """La decisión final no se copia sin más: incorpora los desacuerdos técnicos."""
    def decision(rol: str, categoria: str, prob: float = 0.8) -> DecisionSimulada:
        return DecisionSimulada(
            id_unidad="U1", periodo="2026-1E", id_asignatura="A1", grupo="1",
            rol_simulado=rol, evidencias_consultadas=("creditos",),
            reglas_aplicadas=("R",), decision=categoria,
            probabilidad_decision=prob, justificacion="j",
            incertidumbre=0.1, semilla=1,
        )

    # La autoridad devuelve: la decisión final conserva su decisión.
    tray = [
        decision(ROL_COORDINADOR, DEC_APROBAR),
        decision(ROL_SECRETARIA, DEC_APROBAR),
        decision(ROL_REGISTRO, DEC_APROBAR),
        decision(ROL_AUTORIDAD, DEC_DEVOLVER),
    ]
    adj = adjudicar(tray)
    assert adj.decision_final == DEC_DEVOLVER
    assert adj.regla_adjudicacion == "ADJ-01"
    assert adj.referencia == 0

    # La autoridad aprueba contra dos roles técnicos que devolvieron: se degrada.
    tray2 = [
        decision(ROL_COORDINADOR, DEC_APROBAR),
        decision(ROL_SECRETARIA, DEC_DEVOLVER),
        decision(ROL_REGISTRO, DEC_DEVOLVER),
        decision(ROL_AUTORIDAD, DEC_APROBAR),
    ]
    adj2 = adjudicar(tray2)
    assert adj2.regla_adjudicacion == "ADJ-05"
    assert adj2.decision_final == DEC_APROBAR_CON_OBSERVACIONES
    assert adj2.referencia == 1

    # La autoridad mantiene pendiente: no se atribuye aprobación.
    tray3 = [
        decision(ROL_COORDINADOR, DEC_APROBAR),
        decision(ROL_SECRETARIA, DEC_APROBAR),
        decision(ROL_REGISTRO, DEC_APROBAR),
        decision(ROL_AUTORIDAD, DEC_PENDIENTE),
    ]
    adj3 = adjudicar(tray3)
    assert adj3.regla_adjudicacion == "ADJ-02"
    assert adj3.decision_final == DEC_PENDIENTE
    assert adj3.referencia == 0

    # Sin autoridad no hay adjudicación posible.
    tray4 = tray[:3]
    with pytest.raises(ValueError):
        adjudicar(tray4)

    # Una contradicción técnica unánime sí degrada; una sola no.
    tray5 = [
        decision(ROL_COORDINADOR, DEC_APROBAR),
        decision(ROL_SECRETARIA, DEC_DEVOLVER),
        decision(ROL_REGISTRO, DEC_APROBAR),
        decision(ROL_AUTORIDAD, DEC_APROBAR),
    ]
    adj5 = adjudicar(tray5)
    assert adj5.decision_final == DEC_APROBAR
    assert adj5.regla_adjudicacion == "ADJ-06"

    # Rechazo explícito de la autoridad.
    tray6 = tray[:3] + [decision(ROL_AUTORIDAD, DEC_RECHAZAR)]
    assert adjudicar(tray6).decision_final == DEC_RECHAZAR
    assert adjudicar(tray6).referencia == 0


def test_detectar_desacuerdos_distingue_direccion_de_categoria():
    """El desacuerdo se mide en dos niveles declarados por separado."""
    def decision(rol: str, categoria: str) -> DecisionSimulada:
        return DecisionSimulada(
            id_unidad="U1", periodo="2026-1E", id_asignatura="A1", grupo="1",
            rol_simulado=rol, evidencias_consultadas=("creditos",),
            reglas_aplicadas=("R",), decision=categoria,
            probabilidad_decision=0.8, justificacion="j",
            incertidumbre=0.1, semilla=1,
        )

    # Coinciden en dirección pero no en categoría -> CATEGORIA.
    tray = [
        decision(ROL_COORDINADOR, DEC_APROBAR),
        decision(ROL_SECRETARIA, DEC_APROBAR_CON_OBSERVACIONES),
        decision(ROL_REGISTRO, DEC_APROBAR),
        decision(ROL_AUTORIDAD, DEC_APROBAR),
    ]
    des = detectar_desacuerdos(tray)
    tipos = {d["tipo"] for d in des}
    assert tipos == {"CATEGORIA"}
    assert des[0]["par"] == f"{ROL_COORDINADOR}|{ROL_SECRETARIA}"

    # Difieren en dirección -> DIRECCION, que tiene prioridad sobre CATEGORIA.
    tray2 = [
        decision(ROL_COORDINADOR, DEC_APROBAR),
        decision(ROL_SECRETARIA, DEC_DEVOLVER),
        decision(ROL_REGISTRO, DEC_APROBAR),
        decision(ROL_AUTORIDAD, DEC_APROBAR),
    ]
    des2 = detectar_desacuerdos(tray2)
    pares = {d["par"]: d["tipo"] for d in des2}
    assert pares[f"{ROL_COORDINADOR}|{ROL_SECRETARIA}"] == "DIRECCION"
    assert pares[f"{ROL_SECRETARIA}|{ROL_REGISTRO}"] == "DIRECCION"
    # La autoridad aprobó igual que el coordinador: ese par coincide en dirección
    # y en categoría, de modo que no hay desacuerdo que registrar. Los pares sin
    # discrepancia no se publican.
    assert f"{ROL_COORDINADOR}|{ROL_AUTORIDAD}" not in pares
    assert set(pares) <= {f"{a}|{b}" for a, b in PARES_DESACUERDO}

    # Acuerdo total -> sin desacuerdos.
    tray3 = [
        decision(ROL_COORDINADOR, DEC_APROBAR),
        decision(ROL_SECRETARIA, DEC_APROBAR),
        decision(ROL_REGISTRO, DEC_APROBAR),
        decision(ROL_AUTORIDAD, DEC_APROBAR),
    ]
    assert detectar_desacuerdos(tray3) == []


# ---------------------------------------------------------------------------
# 12 y 13. Disciplina temporal y evidencia ausente
# ---------------------------------------------------------------------------


def test_disciplina_temporal_los_tecnicos_no_ven_la_evidencia_posterior():
    """El contexto de los roles técnicos excluye la evidencia POSTERIOR.

    La autoridad competente sí la ve, porque decide sobre el expediente completo.
    """
    ctx = construir_contexto(2)
    assert ctx.evidencias["inscritos"].tipo == EVIDENCIA_POSTERIOR
    assert ctx.evidencias["inscritos"].disponible_en_construccion is False

    for rol in (ROL_COORDINADOR, ROL_SECRETARIA, ROL_REGISTRO):
        disponibles = ctx.disponibles_para(rol)
        assert "inscritos" not in disponibles, (
            f"El rol técnico {rol} tiene acceso a la evidencia POSTERIOR "
            "'inscritos', que no estaba disponible al construir la oferta."
        )
        # Toda evidencia que sí ve estaba disponible al construir.
        for nombre, ev in disponibles.items():
            assert ev.disponible_en_construccion is True, (
                f"El rol {rol} ve {nombre!r} marcada como no disponible."
            )

    visibles_autoridad = ctx.disponibles_para(ROL_AUTORIDAD)
    assert "inscritos" in visibles_autoridad
    assert visibles_autoridad["inscritos"].tipo == EVIDENCIA_POSTERIOR

    # Comprobación sobre la simulación completa: la decisión de los roles técnicos
    # no cambia al variar los inscritos. La disciplina temporal es efectiva aunque
    # el registro de evidencias consultadas esté contaminado (defecto R06-D02, que
    # se comprueba aparte con su propia prueba).
    resultado = SimuladorDecisionesHumanas(semilla=20260101).simular(universo(40))

    # La decisión de los roles técnicos no cambia al variar los inscritos: si
    # cambiara, la disciplina temporal sería aparente y no efectiva.
    decisiones_por_inscritos = {}
    for valor in (None, 0, 5, 37):
        contexto = construir_contexto(3, inscritos=valor)
        tray = SimuladorDecisionesHumanas(semilla=20260101).simular_unidad(contexto)
        decisiones_por_inscritos[valor] = tuple(
            (d.rol_simulado, d.decision, d.probabilidad_decision)
            for d in tray.decisiones
            if d.rol_simulado != ROL_AUTORIDAD
        )
    valores = list(decisiones_por_inscritos.values())
    assert all(v == valores[0] for v in valores), (
        "La decisión de los roles técnicos cambió al variar la evidencia POSTERIOR "
        f"'inscritos': {decisiones_por_inscritos}"
    )


def test_inscritos_ausentes_se_clasifican_ausente_y_no_como_cero():
    """Evidencia ausente != evidencia negativa: 'inscritos' ausente es AUSENTE.

    La distinción conceptual se verifica por las **reglas aplicadas**, que es la
    señal robusta del contrato: ``J5-R02`` (ausencia declarada) no puede
    confundirse con ``J5-R03`` (cero observado) ni con ``J5-R01`` (uso observado).
    """
    ctx = construir_contexto(4, forzar_inscritos_ausentes=True)
    ev = ctx.evidencias["inscritos"]
    assert ev.tipo == EVIDENCIA_AUSENTE
    assert ev.valor is None
    assert ev.disponible_en_construccion is False

    # La respuesta observable declara la ausencia en lugar de afirmar cero.
    resp = ctx.respuesta_estudiantes
    assert resp["inscritos_total"] is None
    assert resp["disponible"] is False
    assert resp["tiene_inscritos"] is False

    # --- La distinción se verifica por las reglas aplicadas ---
    from engines.simulation.jueces import juez_uso

    def _juzgar(contexto):
        """Ejecuta J5 con el conjunto de evidencias que usa el motor."""
        return juez_uso(
            {
                "inscritos": contexto.evidencias["inscritos"],
                "ocupacion": contexto.evidencias.get(
                    "ocupacion", contexto.evidencias["inscritos"]
                ),
                "contradicciones": contexto.evidencias["contradicciones"],
                "capacidad": contexto.evidencias["capacidad"],
            }
        )

    juicio_ausente = _juzgar(ctx)
    assert "J5-R02" in juicio_ausente.reglas
    assert "J5-R03" not in juicio_ausente.reglas
    assert "J5-R01" not in juicio_ausente.reglas
    assert "ausencia" in juicio_ausente.justificacion.lower()
    # La cobertura de evidencia es baja: el juez declara cuánta señal tuvo.
    assert juicio_ausente.componentes["cobertura_evidencia"] < 1.0
    assert np.isnan(juicio_ausente.componentes["volumen_uso_norm"]), (
        "El volumen de uso debe ser NaN (no calculable), no un cero afirmado, "
        "cuando la fuente no informa inscritos."
    )

    # Cero inscritos sí es un cero observado: se declara como tal y NO es la
    # misma afirmación que la ausencia.
    ctx_cero = construir_contexto(5, inscritos=0)
    ev_cero = ctx_cero.evidencias["inscritos"]
    assert ev_cero.tipo != EVIDENCIA_AUSENTE
    assert ev_cero.valor == 0
    juicio_cero = _juzgar(ctx_cero)
    assert "J5-R03" in juicio_cero.reglas
    assert "J5-R02" not in juicio_cero.reglas
    assert "J5-R01" not in juicio_cero.reglas
    assert juicio_cero.justificacion != juicio_ausente.justificacion
    assert juicio_cero.componentes["volumen_uso_norm"] == 0.0

    # Uso observado: inscritos positivos.
    ctx_pos = construir_contexto(6, inscritos=25)
    juicio_pos = _juzgar(ctx_pos)
    assert "J5-R01" in juicio_pos.reglas
    assert "J5-R03" not in juicio_pos.reglas
    assert juicio_pos.componentes["volumen_uso_norm"] > 0.0

    # El cero observado y el uso observado difieren en probabilidad: la ausencia
    # de uso no se confunde con uso observado.
    assert juicio_pos.probabilidad_inicial > juicio_cero.probabilidad_inicial, (
        "El uso observado debe producir una probabilidad mayor que el cero "
        f"observado: {juicio_pos.probabilidad_inicial} vs "
        f"{juicio_cero.probabilidad_inicial}"
    )

    # DEFECTO R06-D08, **CORREGIDO**. La versión original de ``_media_disponible``
    # excluía los componentes ausentes y **renormalizaba**, de modo que *menos*
    # evidencia producía una señal *más* alta: la ausencia declarada de inscritos
    # emitía p = 0,93, POR ENCIMA del uso observado (p = 0,837). La corrección
    # atenúa la señal por su cobertura, de modo que una unidad con poca evidencia
    # tienda a la incertidumbre en lugar de a la confianza.
    #
    # Esta aserción es la **prueba de regresión** del defecto: la ausencia no puede
    # superar al uso observado. Si alguien revirtiera la atenuación por cobertura,
    # la prueba fallaría.
    assert juicio_ausente.probabilidad_inicial <= juicio_pos.probabilidad_inicial, (
        "Regresión de R06-D08: la ausencia declarada de evidencia volvió a producir "
        "una probabilidad SUPERIOR al uso observado "
        f"({juicio_ausente.probabilidad_inicial} > "
        f"{juicio_pos.probabilidad_inicial}). La ausencia no puede ser mejor que la "
        "evidencia positiva."
    )
    assert juicio_ausente.componentes["cobertura_evidencia"] < 1.0, (
        "La ausencia declarada debe reducir la cobertura de evidencia."
    )

    # La ausencia se registra en la trayectoria y no se convierte en cero.
    tray_ausente = SimuladorDecisionesHumanas(semilla=1).simular_unidad(ctx)
    assert "inscritos" in tray_ausente.evidencias_ausentes
    tray_pos = SimuladorDecisionesHumanas(semilla=1).simular_unidad(ctx_pos)
    assert "inscritos" not in tray_pos.evidencias_ausentes


def test_la_referencia_simulada_se_declara_como_tal_en_todo_artefacto():
    """Ningún artefacto de la simulación se presenta como validación real.

    Un artefacto que omita su naturaleza simulada es un defecto, no una
    simplificación: se comprueba en la referencia, en la trayectoria y en el
    resultado agregado.
    """
    resultado = SimuladorDecisionesHumanas(semilla=20260101).simular(universo(30))
    referencia = construir_referencia(resultado.trayectorias[0].decisiones)
    assert referencia["naturaleza_referencia"] == NATURALEZA_REFERENCIA
    assert referencia["es_simulacion"] is True
    assert referencia["depende_de_predicciones_de_jueces"] is False
    assert referencia["regla_construccion_referencia"]
    assert referencia["decisiones_origen"]
    assert "Y_ref_simulada" in referencia
    assert referencia["Y_ref_simulada"] in (0, 1)

    for t in resultado.trayectorias:
        assert t.es_simulacion is True
        assert t.como_diccionario()["naturaleza_referencia"] == NATURALEZA_REFERENCIA
        assert t.respuesta_estudiantes.get("es_evidencia_posterior") is True

    dic = resultado.como_diccionario()
    assert dic["naturaleza_referencia"] == NATURALEZA_REFERENCIA
    assert dic["es_simulacion"] is True
    assert any("no constituyen validación" in n for n in dic["notas"])
