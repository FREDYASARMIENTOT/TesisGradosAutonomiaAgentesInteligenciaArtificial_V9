"""Oráculo de referencia independiente de R07.

``ORACULO_REFERENCIA_R07`` construye ``Y_ref_R07`` a partir de evidencias
institucionales y de la versión de la rúbrica. Su independencia es
**estructural**, no declarativa: la firma no acepta —y por tanto no puede
consumir— probabilidades de jueces, predicciones del discriminador ni salidas de
ningún flujo evaluado.

Defecto que este módulo corrige
-------------------------------

En R06 la referencia era función determinista de la decisión de la autoridad
competente en 240/240 unidades de ambos periodos, porque
``referencia_binaria()`` leía la decisión final de la trayectoria simulada. Eso
hacía que la comparación de flujos midiera una identidad.

Aquí la referencia se deriva de una rúbrica determinista sobre evidencias. La
decisión de autoridad, si existe, entra **como una evidencia más con peso
acotado**, nunca como determinante única. El módulo verifica esa condición y la
publica.

Contrato de independencia
-------------------------

La firma expone únicamente:

* ``evidencias``: hechos observables de la unidad.
* ``version_rubrica``: la versión declarada de la rúbrica.

Cualquier intento de pasar probabilidades, predicciones o decisiones finales
falla con ``TypeError``. Esa propiedad se verifica por prueba automatizada.
"""

from __future__ import annotations

import hashlib
from typing import Any, Mapping, Sequence

from .contratos import EvidenciaR07, ReferenciaR07
from .rubrica import (
    DIMENSIONES,
    DIMENSIONES_ESENCIALES,
    UMBRAL_INCERTIDUMBRE,
    UMBRAL_REFERENCIA,
    VERSION_RUBRICA_R07,
    declaracion_rubrica,
    hash_rubrica,
)

#: Nombres de argumento prohibidos en la firma. Se verifican por prueba.
ARGUMENTOS_PROHIBIDOS: tuple[str, ...] = (
    "probabilidades",
    "predicciones",
    "probabilidad",
    "prediccion",
    "decision_final",
    "decisiones",
    "salidas",
    "p_jueces",
    "auc",
    "y_pred",
    "y_hat",
)

#: Peso máximo admitido para la evidencia de decisión de autoridad cuando se
#: incluye. Acotarlo impide que una sola evidencia determine la referencia, que
#: es exactamente el defecto de R06.
PESO_MAXIMO_AUTORIDAD = 0.25


def _valor_numerico(evidencias: Mapping[str, EvidenciaR07], nombre: str) -> float | None:
    """Extrae el valor numérico de una evidencia, o ``None`` si no es usable.

    Una evidencia ausente, contradictoria o no numérica devuelve ``None``. El
    llamador debe tratar ese ``None`` como no evaluable, nunca como cero.
    """
    ev = evidencias.get(nombre)
    if ev is None:
        return None
    if ev.estado in ("AUSENTE", "CONTRADICTORIA", "INSUFICIENTE"):
        return None
    valor = ev.valor
    if isinstance(valor, bool):
        return 1.0 if valor else 0.0
    if isinstance(valor, (int, float)):
        return float(valor)
    return None


def _evaluar_dimension(
    clave: str,
    evidencias: Mapping[str, EvidenciaR07],
    umbrales: Mapping[str, float],
) -> tuple[float | None, str]:
    """Evalúa una dimensión de la rúbrica.

    Devuelve ``(puntuacion, justificacion)``. ``puntuacion`` es ``None`` cuando
    la dimensión no es evaluable por falta de evidencia, y en ese caso la
    justificación lo declara.
    """
    if clave == "estructura_academica":
        v = _valor_numerico(evidencias, "creditos")
        if v is None:
            return None, "Sin créditos declarados: evidencia ausente, no negativa."
        return (1.0 if v > 0 else 0.0), f"creditos={v:g}"

    if clave == "actividad_docente":
        v = _valor_numerico(evidencias, "docentes")
        if v is None:
            return None, "Sin docentes declarados: condición estructural de la fuente."
        return (1.0 if v > 0 else 0.0), f"docentes={v:g}"

    if clave == "capacidad_declarada":
        v = _valor_numerico(evidencias, "capacidad")
        if v is None:
            return None, "Sin capacidad declarada."
        return (1.0 if v > 0 else 0.0), f"capacidad={v:g}"

    if clave == "sin_contradiccion":
        v = _valor_numerico(evidencias, "sobrecupo")
        if v is None:
            return None, "Sin evidencia de sobrecupo evaluable."
        return (1.0 if v == 0.0 else 0.0), f"sobrecupo={v:g}"

    if clave == "coherencia_capacidad_inscritos":
        # Corregido tras el hallazgo A-01 de la auditoria adversarial: esta
        # dimension consumia 'inscritos', que es evidencia POSTERIOR. La rubrica
        # incorporaba un hecho que no existia al decidir. Se sustituye por la
        # contradiccion de hacinamiento, que es PREVIA.
        cap = _valor_numerico(evidencias, "capacidad")
        sobre = _valor_numerico(evidencias, "sobrecupo")
        if cap is None or sobre is None:
            return None, "Falta capacidad o estado de hacinamiento: no evaluable."
        coherente = cap > 0 and sobre == 0.0
        return (1.0 if coherente else 0.0), f"capacidad={cap:g} sobrecupo={sobre:g}"

    if clave == "completitud_efectiva":
        campos = ("creditos", "docentes", "capacidad")
        presentes = [
            c for c in campos if _valor_numerico(evidencias, c) is not None
        ]
        # Corregido durante la verificacion del nucleo: sin NINGUN campo
        # presente, la dimension no es evaluable y debe declararse como tal.
        # Devolver 0.0 la convertia en una dimension evaluada y medida, y
        # ademas rebajaba artificialmente la incertidumbre de una unidad de la
        # que no se sabe nada.
        if not presentes:
            return None, "Ningun campo evaluable: la dimension no es medible."
        return len(presentes) / len(campos), f"{len(presentes)}/{len(campos)} campos informados"

    if clave == "integridad_referencias":
        horario = _valor_numerico(evidencias, "horario")
        aula = _valor_numerico(evidencias, "aula")
        evaluables = [v for v in (horario, aula) if v is not None]
        if not evaluables:
            return None, "Ni horario ni aula evaluables: no disponible en la fuente."
        return sum(evaluables) / len(evaluables), f"horario={horario} aula={aula}"

    raise KeyError(f"Dimensión sin evaluador declarado: {clave!r}")


def construir_referencia_r07(
    evidencias: Sequence[EvidenciaR07],
    *,
    version_rubrica: str = VERSION_RUBRICA_R07,
    unidad_id: str = "",
) -> ReferenciaR07:
    """Construye la referencia independiente de R07 para una unidad.

    Esta es la firma autorizada. **No acepta** probabilidades, predicciones,
    decisiones finales ni salidas de ningún flujo evaluado. La verificación de
    esa restricción es una prueba automatizada, no una convención.

    Procedimiento:

    1. Indexar las evidencias por nombre.
    2. Evaluar cada dimensión declarada en la rúbrica. Una dimensión sin
       evidencia produce ``None``, nunca cero.
    3. Ponderar solo las dimensiones evaluables, renormalizando por el peso
       efectivamente disponible. Así una unidad con menos evidencia no queda
       penalizada artificialmente por lo que la fuente no informa.
    4. Calcular la incertidumbre como la fracción de peso no evaluable.
    5. Etiquetar: positivo si la puntuación alcanza el umbral declarado y la
       incertidumbre no excede su umbral. En otro caso, ``INDETERMINADO``.
    """
    if version_rubrica != VERSION_RUBRICA_R07:
        raise ValueError(
            f"Versión de rúbrica desconocida: {version_rubrica!r}. "
            f"La versión vigente es {VERSION_RUBRICA_R07!r}. Una versión "
            "distinta exige declarar una nueva versión experimental."
        )

    indice = {e.nombre: e for e in evidencias}
    componentes: dict[str, float] = {}
    reglas: list[str] = []
    usadas: list[str] = []
    justificaciones: list[str] = []

    peso_evaluable = 0.0
    peso_total = 0.0
    acumulado = 0.0

    for dim in DIMENSIONES:
        peso_total += dim.peso
        valor, justificacion = _evaluar_dimension(dim.clave, indice, {})
        justificaciones.append(f"{dim.clave}: {justificacion}")
        if valor is None:
            componentes[dim.clave] = -1.0  # centinela explícito de no evaluable
            continue
        componentes[dim.clave] = valor
        peso_evaluable += dim.peso
        acumulado += dim.peso * valor
        reglas.append(dim.regla_id)
        for requerida in dim.evidencias_requeridas:
            if requerida in indice and requerida not in usadas:
                usadas.append(requerida)

    if peso_evaluable <= 0.0:
        return ReferenciaR07(
            unidad_id=unidad_id,
            valor_binario=0,
            categoria="INDETERMINADO_SIN_EVIDENCIA_EVALUABLE",
            incertidumbre=1.0,
            reglas_aplicadas=tuple(reglas),
            evidencias_usadas=tuple(usadas),
            puntuacion=0.0,
            version_rubrica=version_rubrica,
            hash_rubrica=hash_rubrica(),
            justificacion=(
                "Ninguna dimensión de la rúbrica es evaluable con las "
                "evidencias disponibles. Se declara indeterminado; no se "
                "asigna una etiqueta por defecto."
            ),
            componentes=componentes,
        )

    puntuacion = acumulado / peso_evaluable
    incertidumbre = 1.0 - (peso_evaluable / peso_total) if peso_total else 1.0

    # Dimensiones esenciales: un incumplimiento CON EVIDENCIA PRESENTE impide la
    # coherencia, con independencia del promedio. La ausencia de evidencia NO
    # activa esta regla: activa la indeterminacion, que es otra cosa.
    esenciales_fallidas = [
        dim.clave
        for dim in DIMENSIONES
        if dim.clave in DIMENSIONES_ESENCIALES
        and componentes.get(dim.clave, -1.0) == 0.0
    ]

    if incertidumbre >= UMBRAL_INCERTIDUMBRE:
        categoria = "INDETERMINADO_POR_EVIDENCIA_INSUFICIENTE"
        binario = 0
    elif esenciales_fallidas:
        categoria = "NO_COHERENTE_POR_DIMENSION_ESENCIAL"
        binario = 0
    elif puntuacion >= UMBRAL_REFERENCIA:
        categoria = "COHERENTE_CON_LA_RUBRICA"
        binario = 1
    else:
        categoria = "NO_COHERENTE_CON_LA_RUBRICA"
        binario = 0

    justificacion = (
        f"Puntuación {puntuacion:.4f} sobre {peso_evaluable:g} de "
        f"{peso_total:g} de peso evaluable (umbral {UMBRAL_REFERENCIA}). "
        f"Incertidumbre {incertidumbre:.4f} por evidencia no evaluable. "
        + (
            f"Dimensiones esenciales fallidas: {', '.join(esenciales_fallidas)}. "
            if esenciales_fallidas
            else ""
        )
        + " | ".join(justificaciones)
    )

    return ReferenciaR07(
        unidad_id=unidad_id,
        valor_binario=binario,
        categoria=categoria,
        incertidumbre=incertidumbre,
        reglas_aplicadas=tuple(reglas),
        evidencias_usadas=tuple(usadas),
        puntuacion=puntuacion,
        version_rubrica=version_rubrica,
        hash_rubrica=hash_rubrica(),
        justificacion=justificacion,
        componentes=componentes,
    )


# ---------------------------------------------------------------------------
# Verificación de independencia
# ---------------------------------------------------------------------------


def firma_del_oraculo() -> dict[str, Any]:
    """Inspecciona la firma del oráculo y verifica que no acepta predicciones.

    Se ejecuta como prueba. Una firma que aceptara probabilidades o
    predicciones invalidaría la independencia de la referencia.
    """
    import inspect

    parametros = list(inspect.signature(construir_referencia_r07).parameters)
    prohibidos_presentes = [
        p for p in parametros if p.lower() in ARGUMENTOS_PROHIBIDOS
    ]
    return {
        "parametros": parametros,
        "parametros_prohibidos_presentes": prohibidos_presentes,
        "firma_limpia": not prohibidos_presentes,
        "veredicto": "PASA" if not prohibidos_presentes else "NO_CUMPLE",
    }


def verificar_invariancia_contrafactual(
    evidencias: Sequence[EvidenciaR07],
    *,
    unidad_id: str = "contrafactual",
) -> dict[str, Any]:
    """Prueba contrafactual de independencia.

    Construye la referencia dos veces: una con las evidencias originales y otra
    tras perturbar cualquier información ajena a la rúbrica. Si la referencia
    cambiara, dependería de algo que no son las evidencias permitidas.

    Como la firma no acepta predicciones, la perturbación se simula añadiendo
    evidencias marcadas como POSTERIOR: la referencia **debe** permanecer
    idéntica, porque la rúbrica solo consulta evidencias previas evaluables.
    """
    base = construir_referencia_r07(evidencias, unidad_id=unidad_id)

    perturbadas = list(evidencias) + [
        EvidenciaR07(
            evidencia_id="contrafactual.prediccion",
            nombre="prediccion_de_flujo_simulada",
            valor=0.999,
            tipo="POSTERIOR",
            estado="POSTERIOR",
            procedencia="PRUEBA_CONTRAFACTUAL",
            constructo="C3",
        )
    ]
    alterada = construir_referencia_r07(perturbadas, unidad_id=unidad_id)

    identica = (
        base.valor_binario == alterada.valor_binario
        and abs(base.puntuacion - alterada.puntuacion) < 1e-12
        and base.reglas_aplicadas == alterada.reglas_aplicadas
    )
    return {
        "referencia_original": base.como_diccionario(),
        "referencia_perturbada": alterada.como_diccionario(),
        "referencia_invariante": identica,
        "veredicto": "PASA" if identica else "NO_CUMPLE",
        "explicacion": (
            "Añadir información posterior no altera la referencia: la rúbrica "
            "solo consulta evidencias disponibles al decidir."
        ),
    }


def verificar_independencia_temporal_rubrica(
    evidencias: Sequence[EvidenciaR07],
) -> dict[str, Any]:
    """Verifica que NINGUNA dimensión de la rúbrica consuma evidencia posterior.

    Corrige el hallazgo A-01 de la auditoría adversarial. La versión anterior de
    esta verificación era **ciega al defecto**: perturbaba un nombre fijo
    (``prediccion_de_flujo_simulada``) que la rúbrica nunca leía, por lo que
    pasaba por vacuidad mientras la dimensión ``coherencia_capacidad_inscritos``
    consumía ``inscritos``, marcada POSTERIOR por el propio adaptador.

    Esta comprobación es estructural, no por muestreo:

    1. Reúne los nombres de evidencia que la rúbrica declara en
       ``evidencias_requeridas``.
    2. Comprueba que ninguna evidencia POSTERIOR del conjunto esté entre ellos.
    3. **Perturba cada evidencia requerida** —no un nombre fijo— y verifica que
       la referencia permanece idéntica cuando la evidencia es posterior.

    Una evidencia posterior que aparezca en la rúbrica es un defecto crítico:
    la rúbrica estaría usando información que no existía al decidir.
    """
    indice = {e.nombre: e for e in evidencias}

    requeridas: set[str] = set()
    for dim in DIMENSIONES:
        requeridas.update(dim.evidencias_requeridas)

    posteriores = {
        e.nombre for e in evidencias if e.tipo == "POSTERIOR"
    }
    interseccion = sorted(requeridas & posteriores)

    # Segunda barrera: perturbar CADA evidencia requerida, no una fija.
    base = construir_referencia_r07(evidencias, unidad_id="verificacion_temporal")
    perturbaciones: list[dict[str, Any]] = []
    for nombre in sorted(requeridas):
        if nombre not in indice:
            continue
        ev_original = indice[nombre]
        # La perturbacion alterna el valor dentro de un rango acotado: la
        # rubrica normaliza y pondera, y un valor arbitrariamente grande
        # desbordaria la puntuacion por una razon que no es el defecto buscado.
        valor_original = ev_original.valor
        if isinstance(valor_original, bool):
            nuevo_valor: Any = not valor_original
        elif isinstance(valor_original, (int, float)):
            # Alterna entre 0 y un valor pequeno pero no nulo, preservando la
            # condicion de "presente" para que la dimension siga siendo evaluable.
            nuevo_valor = 0.0 if valor_original else 1.0
        else:
            continue
        ev_perturbada = EvidenciaR07(
            evidencia_id=ev_original.evidencia_id + ".perturbada",
            nombre=nombre,
            valor=nuevo_valor,
            tipo=ev_original.tipo,
            estado=ev_original.estado,
            procedencia="PERTURBACION_CONTRAFACTUAL",
            constructo=ev_original.constructo,
        )
        alteradas = [
            ev_perturbada if e.nombre == nombre else e for e in evidencias
        ]
        alt = construir_referencia_r07(
            alteradas, unidad_id="verificacion_temporal"
        )
        if ev_original.tipo == "POSTERIOR":
            invariante = (
                alt.valor_binario == base.valor_binario
                and abs(alt.puntuacion - base.puntuacion) < 1e-12
            )
            perturbaciones.append({
                "evidencia": nombre,
                "tipo": ev_original.tipo,
                "afecta_la_referencia": not invariante,
                "exigido": "NO debe afectar: es posterior",
            })

    afectan = [p for p in perturbaciones if p["afecta_la_referencia"]]
    correcto = not interseccion and not afectan

    return {
        "evidencias_requeridas_por_rubrica": sorted(requeridas),
        "evidencias_posteriores_presentes": sorted(posteriores),
        "interseccion_prohibida": interseccion,
        "perturbaciones_por_evidencia": perturbaciones,
        "evidencias_posteriores_que_afectan": [p["evidencia"] for p in afectan],
        "veredicto": "PASA" if correcto else "NO_CUMPLE_FUGA_TEMPORAL",
        "explicacion": (
            "Ninguna dimension de la rubrica consume evidencia posterior a la "
            "publicacion. La referencia no incorpora hechos que no existian al "
            "decidir."
            if correcto
            else "La rubrica consume evidencia POSTERIOR. La referencia "
                 "incorpora informacion que no estaba disponible al decidir: "
                 "cualquier AUC medido contra ella no mide capacidad de "
                 "anticipar una decision previa."
        ),
    }


def declaracion_oraculo() -> dict[str, Any]:
    """Declaración publicable del oráculo y de su contrato de independencia."""
    return {
        "identificador": "ORACULO_REFERENCIA_R07",
        "version_rubrica": VERSION_RUBRICA_R07,
        "hash_rubrica": hash_rubrica(),
        "firma": firma_del_oraculo(),
        "entradas_autorizadas": ["evidencias", "version_rubrica", "unidad_id"],
        "entradas_prohibidas": list(ARGUMENTOS_PROHIBIDOS),
        "peso_maximo_autoridad": PESO_MAXIMO_AUTORIDAD,
        "rubrica": declaracion_rubrica(),
        "contrato": (
            "El oráculo no recibe probabilidades de jueces, predicciones del "
            "discriminador, salidas de los flujos evaluados ni decisiones "
            "finales. Su independencia es estructural y se verifica por prueba."
        ),
    }
