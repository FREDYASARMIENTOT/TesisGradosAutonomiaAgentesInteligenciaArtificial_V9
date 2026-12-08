"""Pruebas del motor de mejoramiento recursivo.

Verifican las reglas que impiden repetir los defectos medidos en rondas anteriores:
que el criterio pueda fallar, que se congele antes de evaluar, que la versión
anterior se conserve y que sin auditoría adversarial no se promueva nada.
"""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

RAIZ = Path(__file__).resolve().parents[2]
if str(RAIZ) not in sys.path:
    sys.path.insert(0, str(RAIZ))

from engines.discernment.mejora_recursiva import (  # noqa: E402
    CICLOS,
    DIMENSIONES,
    IDENTIFICADOR,
    PROHIBICIONES,
    VEREDICTOS,
    CriterioAceptacion,
    CriterioModificado,
    CriterioNoFalsable,
    Debilidad,
    ErrorDeMejora,
    Hipotesis,
    MotorDeMejoraRecursiva,
    UmbralDimension,
    VersionAlgoritmo,
    catalogo_de_ciclos,
    catalogo_de_prohibiciones,
    verificar_criterio_falsable,
)


# ---------------------------------------------------------------------------
# Ayudas
# ---------------------------------------------------------------------------


def _version_base() -> VersionAlgoritmo:
    return VersionAlgoritmo(
        identificador="R05_ALGORITMO_GENERAL",
        version="1.0.0",
        hash_contenido="a" * 64,
        es_base=True,
    )


def _umbral(
    dimension: str = "calibracion", valor: float = 0.05, comparador: str = "<="
) -> UmbralDimension:
    return UmbralDimension(
        dimension=dimension,
        comparador=comparador,
        valor=valor,
        justificacion="Umbral declarado antes de observar los resultados reservados.",
    )


def _criterio(**extra) -> CriterioAceptacion:
    base = dict(
        version="1.0.0",
        umbrales=(_umbral(),),
        regla_agregacion="todas",
        linea_base="version_base_R05_1.0.0",
        fecha_utc="2026-12-08T00:00:00Z",
    )
    base.update(extra)
    return CriterioAceptacion(**base)


def _hipotesis(**extra) -> Hipotesis:
    base = dict(
        problema="El calibrador no reduce el error de calibración fuera de muestra.",
        causa_probable="Los bloques isotónicos son demasiado gruesos.",
        evidencia="ECE de TEST superior al de la constante trivial.",
        cambio_propuesto="Refinar la granularidad de la entrada al calibrador.",
        componente_afectado="engines/statistics/calibration.py",
        efecto_esperado="Reducir el ECE sin perder discriminación.",
        efectos_adversos=("Puede aumentar el número de bloques degenerados.",),
        metrica_de_comprobacion="ECE de TEST frente a la constante trivial.",
        condicion_de_rechazo="Se rechaza si el ECE no mejora o si el AUC cae.",
    )
    base.update(extra)
    return Hipotesis(**base)


def _motor_abierto():
    motor = MotorDeMejoraRecursiva(_version_base())
    registro = motor.abrir("EJEC-R05-01", _criterio())
    return motor, registro


# ---------------------------------------------------------------------------
# Catálogos
# ---------------------------------------------------------------------------


def test_identificador_del_mecanismo() -> None:
    """El identificador es el que fija el protocolo."""
    assert IDENTIFICADOR == "RECURSIVE_DISCERNMENT_IMPROVEMENT"


def test_ocho_ciclos_en_orden() -> None:
    """El ciclo tiene exactamente ocho pasos, numerados y ordenados."""
    assert len(CICLOS) == 8
    assert [c[0] for c in CICLOS] == list(range(1, 9))
    nombres = [c[1] for c in CICLOS]
    assert nombres == [
        "LINEA_BASE",
        "DIAGNOSTICO",
        "HIPOTESIS",
        "NUEVA_VERSION",
        "EVALUACION",
        "AUDITORIA_ADVERSARIAL",
        "DECISION",
        "REGISTRO",
    ]
    assert len(catalogo_de_ciclos()) == 8


def test_ocho_prohibiciones_declaradas() -> None:
    """Las ocho prohibiciones del protocolo están declaradas."""
    assert len(PROHIBICIONES) == 8
    claves = {c for c, _ in PROHIBICIONES}
    assert "consultar_test_ciego_para_decidir" in claves
    assert "ajustar_calibrador_con_test" in claves
    assert "ocultar_metricas_desfavorables" in claves
    assert len(catalogo_de_prohibiciones()) == 8


def test_once_dimensiones_declaradas() -> None:
    """La evaluación es multidimensional, no una sola métrica."""
    assert len(DIMENSIONES) == 11
    assert "calibracion" in DIMENSIONES
    assert "trazabilidad" in DIMENSIONES
    assert "intervencion_humana_necesaria" in DIMENSIONES


# ---------------------------------------------------------------------------
# Puerta de falsabilidad — el defecto ADV-R04-07
# ---------------------------------------------------------------------------


def test_criterio_con_umbral_declarado_es_falsable() -> None:
    """Un umbral con justificación puede fallar, de modo que contrasta."""
    r = verificar_criterio_falsable(_criterio())
    assert r["falsable"] is True
    assert r["veredicto"] == "PASA"
    assert r["hallazgos"] == []


def test_criterio_contra_el_maximo_nulo_no_es_falsable() -> None:
    """Regresión ADV-R04-07: comparar contra el máximo nulo NO puede fallar.

    El máximo de la distribución nula crece con el número de réplicas, de modo que
    el estadístico observado nunca lo supera y el contraste no rechaza nada. La
    ronda anterior publicó un criterio así y su resultado permaneció oculto tras
    una apariencia de contraste.
    """
    infalsable = CriterioAceptacion(
        version="0.9.0",
        umbrales=(
            UmbralDimension(
                dimension="capacidad_de_distinguir_casos",
                comparador=">=",
                valor=0.5,
                justificacion="El AUC observado supera max(vector_nulo).",
            ),
        ),
        regla_agregacion="todas",
        linea_base="version_anterior",
        fecha_utc="2026-12-08T00:00:00Z",
    )
    r = verificar_criterio_falsable(infalsable)
    assert r["falsable"] is False
    assert r["veredicto"] == "NO_CUMPLE"
    assert any("no puede fallar" in h for h in r["hallazgos"])


def test_abrir_rechaza_criterio_infalsable() -> None:
    """El motor no permite abrir un ciclo con un criterio que no puede fallar."""
    infalsable = CriterioAceptacion(
        version="0.9.0",
        umbrales=(
            UmbralDimension(
                dimension="calibracion",
                comparador="<=",
                valor=0.1,
                justificacion="Se compara contra percentil_100 de la nula.",
            ),
        ),
        regla_agregacion="todas",
        linea_base="base",
        fecha_utc="2026-12-08T00:00:00Z",
    )
    motor = MotorDeMejoraRecursiva(_version_base())
    with pytest.raises(CriterioNoFalsable, match="no contrasta nada"):
        motor.abrir("EJEC-X", infalsable)


def test_umbral_sin_justificacion_no_es_auditable() -> None:
    """Un umbral sin justificación no puede auditarse por qué ese valor."""
    criterio = CriterioAceptacion(
        version="1.0.0",
        umbrales=(
            UmbralDimension(
                dimension="calibracion", comparador="<=", valor=0.05, justificacion=""
            ),
        ),
        regla_agregacion="todas",
        linea_base="base",
        fecha_utc="2026-12-08T00:00:00Z",
    )
    r = verificar_criterio_falsable(criterio)
    assert r["falsable"] is False
    assert any("no justifica su umbral" in h for h in r["hallazgos"])


def test_criterio_sin_linea_base_se_rechaza() -> None:
    """Sin línea base, una mejora podría declararse contra nada."""
    with pytest.raises(ErrorDeMejora, match="línea base"):
        _criterio(linea_base="")


def test_criterio_con_dimension_desconocida_se_rechaza() -> None:
    """Una dimensión inventada no puede formar parte del criterio."""
    with pytest.raises(ErrorDeMejora, match="no reconocidas"):
        _criterio(
            umbrales=(
                UmbralDimension(
                    dimension="dimension_inventada",
                    comparador="<=",
                    valor=0.1,
                    justificacion="x",
                ),
            )
        )


def test_criterio_sin_umbrales_se_rechaza() -> None:
    """Un criterio sin umbrales no decide nada."""
    with pytest.raises(ErrorDeMejora, match="ningún umbral"):
        _criterio(umbrales=())


def test_regla_de_agregacion_invalida_se_rechaza() -> None:
    """Sin regla de agregación válida la decisión sería narrable a posteriori."""
    with pytest.raises(ErrorDeMejora, match="agregación"):
        _criterio(regla_agregacion="lo_que_convenga")


def test_criterio_tiene_hash_estable() -> None:
    """El criterio se sella con un hash reproducible."""
    a = _criterio()
    b = _criterio()
    assert a.hash_criterio == b.hash_criterio
    assert len(a.hash_criterio) == 64


# ---------------------------------------------------------------------------
# Evaluación del criterio
# ---------------------------------------------------------------------------


def test_dimension_sin_umbral_se_declara_no_evaluada() -> None:
    """Una dimensión sin umbral congelado NO se evalúa.

    Fijarlo en el momento de evaluar sería elegirlo después de ver el resultado,
    que es exactamente la prohibición del protocolo.
    """
    r = _criterio().evaluar({"calibracion": 0.01, "robustez": 0.9})
    assert r["detalle"]["calibracion"]["estado"] == "CUMPLE"
    assert r["detalle"]["robustez"]["estado"] == "NO_EVALUADA"
    assert "sin umbral congelado" in r["detalle"]["robustez"]["motivo"].lower()
    assert r["detalle"]["trazabilidad"]["estado"] == "NO_EVALUADA"


def test_agregacion_todas_exige_cumplir_todas() -> None:
    """Con regla 'todas', no cumplir una dimensión rechaza la mejora."""
    criterio = _criterio(
        umbrales=(
            _umbral("calibracion", 0.05, "<="),   # menor es mejor
            _umbral("trazabilidad", 0.9, ">="),   # mayor es mejor
        )
    )
    r = criterio.evaluar({"calibracion": 0.01, "trazabilidad": 0.5})
    assert r["acepta"] is False
    assert r["detalle"]["calibracion"]["estado"] == "CUMPLE"
    assert r["detalle"]["trazabilidad"]["estado"] == "NO_CUMPLE"


def test_agregacion_mayoria_permite_una_minoria() -> None:
    """Con regla 'mayoria' basta superar la mitad de las dimensiones evaluadas."""
    criterio = _criterio(
        umbrales=(
            _umbral("calibracion", 0.05, "<="),
            _umbral("trazabilidad", 0.9, ">="),
            _umbral("robustez", 0.8, ">="),
        ),
        regla_agregacion="mayoria",
    )
    r = criterio.evaluar({"calibracion": 0.01, "trazabilidad": 0.5, "robustez": 0.9})
    assert r["acepta"] is True
    assert r["dimensiones_cumplidas"] == 2


def test_sin_mediciones_no_hay_aceptacion() -> None:
    """Sin ninguna dimensión medida no puede declararse una mejora."""
    r = _criterio().evaluar({})
    assert r["acepta"] is False
    assert r["dimensiones_evaluadas"] == 0


# ---------------------------------------------------------------------------
# Ciclos 2 y 3: diagnóstico e hipótesis
# ---------------------------------------------------------------------------


def test_debilidad_sin_evidencia_no_se_presenta_como_hallazgo() -> None:
    """Una conjetura sin evidencia se declara no evidenciada."""
    conjetura = Debilidad(
        categoria="mala_calibracion",
        descripcion="Parece que el calibrador va mal.",
        evidencia="",
        evidenciada=False,
    )
    d = conjetura.como_diccionario()
    assert d["evidenciada"] is False
    assert d["se_presenta_como_hallazgo"] is False


def test_debilidad_con_evidencia_se_presenta() -> None:
    """Una debilidad con evidencia sí es un hallazgo."""
    real = Debilidad(
        categoria="mala_calibracion",
        descripcion="El ECE de TEST supera al de la constante trivial.",
        evidencia="ece_pav=0.0175 > ece_constante=0.0082",
    )
    assert real.como_diccionario()["se_presenta_como_hallazgo"] is True


def test_hipotesis_sin_condicion_de_rechazo_se_rechaza() -> None:
    """Sin condición de rechazo la propuesta no se somete a evaluación."""
    with pytest.raises(ErrorDeMejora, match="condición de rechazo"):
        _hipotesis(condicion_de_rechazo="")


def test_hipotesis_incompleta_se_rechaza() -> None:
    """Los nueve elementos son obligatorios."""
    with pytest.raises(ErrorDeMejora, match="incompleta"):
        _hipotesis(causa_probable="")


def test_hipotesis_sin_efectos_adversos_se_rechaza() -> None:
    """Una propuesta que solo enumera beneficios no es evaluable."""
    with pytest.raises(ErrorDeMejora, match="efectos adversos"):
        _hipotesis(efectos_adversos=())


def test_formular_exige_condicion_de_rechazo() -> None:
    """El motor aplica la regla, no solo el contrato."""
    motor, registro = _motor_abierto()
    with pytest.raises(ErrorDeMejora):
        motor.formular(registro, _hipotesis(condicion_de_rechazo=""))


# ---------------------------------------------------------------------------
# Ciclos 4 a 8: versionado, evaluación, auditoría y decisión
# ---------------------------------------------------------------------------


def test_version_nueva_no_reemplaza_la_anterior() -> None:
    """La línea base se conserva tras versionar una mejora."""
    motor, registro = _motor_abierto()
    motor.versionar(registro, "1.1.0", "b" * 64, ["Cambio en el calibrador"])
    assert len(motor.versiones) == 2
    assert motor.versiones[0].version == "1.0.0"
    assert motor.version_por_hash("a" * 64).version == "1.0.0"
    assert motor.version_por_hash("b" * 64).version == "1.1.0"


def test_no_se_puede_versionar_sobre_la_base() -> None:
    """Una mejora exige una versión nueva e identificable."""
    motor, registro = _motor_abierto()
    with pytest.raises(ErrorDeMejora, match="línea base"):
        motor.versionar(registro, "1.0.0", "c" * 64, [])


def test_evaluacion_sin_criterio_congelado_se_rechaza() -> None:
    """Sin criterio congelado no hay evaluación."""
    motor = MotorDeMejoraRecursiva(_version_base())
    registro = motor.abrir("EJEC", _criterio())
    registro.criterio = None
    with pytest.raises(ErrorDeMejora, match="criterio congelado"):
        motor.evaluar(registro, {"calibracion": 0.01}, particion="TEST",
                      calibrador_ajustado_con="TRAIN")


def test_calibrador_ajustado_con_test_viola_la_prohibicion() -> None:
    """Ajustar el calibrador con TEST se registra como violación."""
    motor, registro = _motor_abierto()
    r = motor.evaluar(
        registro, {"calibracion": 0.01}, particion="TEST",
        calibrador_ajustado_con="TEST",
    )
    assert "ajustar_calibrador_con_test" in r["prohibiciones_violadas"]


def test_evaluar_con_test_ciego_viola_la_prohibicion() -> None:
    """Consultar la partición ciega para decidir se registra como violación."""
    motor, registro = _motor_abierto()
    r = motor.evaluar(
        registro, {"calibracion": 0.01}, particion="TEST_CIEGO",
        calibrador_ajustado_con="TRAIN",
    )
    assert "consultar_test_ciego_para_decidir" in r["prohibiciones_violadas"]


def test_sin_auditoria_no_se_promueve() -> None:
    """Un ciclo sin auditoría adversarial queda como requiere más evidencia."""
    motor, registro = _motor_abierto()
    motor.evaluar(registro, {"calibracion": 0.01}, particion="TEST",
                  calibrador_ajustado_con="TRAIN")
    assert motor.decidir(registro) == "REQUIERE_MAS_EVIDENCIA"


def test_mejora_aceptada_con_evidencia_y_auditoria_limpia() -> None:
    """Una mejora que cumple el criterio y resiste la auditoría se acepta."""
    motor, registro = _motor_abierto()
    motor.versionar(registro, "1.1.0", "b" * 64, ["Ajuste"])
    motor.evaluar(registro, {"calibracion": 0.01}, particion="TEST",
                  calibrador_ajustado_con="TRAIN")
    motor.auditar(
        registro,
        auditor_independiente="adversarial-r05",
        refutaciones=[],
        afirmaciones_que_resistieron=["El ECE mejora frente a la constante."],
        metodo="Recálculo independiente desde las probabilidades publicadas.",
    )
    assert motor.decidir(registro) == "MEJORA_ACEPTADA"
    registro_final = motor.registrar(registro)
    assert registro_final["version_promovida"]["version"] == "1.1.0"
    assert registro_final["version_base_conservada"]["version"] == "1.0.0"


def test_refutacion_del_auditor_rechaza_la_mejora() -> None:
    """Si el auditor refuta una afirmación, la mejora se rechaza."""
    motor, registro = _motor_abierto()
    motor.versionar(registro, "1.1.0", "b" * 64, ["Ajuste"])
    motor.evaluar(registro, {"calibracion": 0.01}, particion="TEST",
                  calibrador_ajustado_con="TRAIN")
    motor.auditar(
        registro,
        auditor_independiente="adversarial-r05",
        refutaciones=[{"codigo": "ADV-01", "descripcion": "El ECE no es comparable."}],
        afirmaciones_que_resistieron=[],
        metodo="Recálculo independiente.",
    )
    assert motor.decidir(registro) == "MEJORA_RECHAZADA"


def test_no_cumplir_el_criterio_rechaza_la_mejora() -> None:
    """No superar el criterio congelado rechaza la mejora."""
    motor, registro = _motor_abierto()
    motor.versionar(registro, "1.1.0", "b" * 64, ["Ajuste"])
    motor.evaluar(registro, {"calibracion": 0.9}, particion="TEST",
                  calibrador_ajustado_con="TRAIN")
    motor.auditar(registro, auditor_independiente="a", refutaciones=[],
                  afirmaciones_que_resistieron=[], metodo="m")
    assert motor.decidir(registro) == "MEJORA_RECHAZADA"


def test_sin_dimensiones_medidas_el_veredicto_no_es_rechazo() -> None:
    """Distinguir 'no mejora' de 'no se pudo medir' es metodológicamente necesario."""
    motor, registro = _motor_abierto()
    motor.versionar(registro, "1.1.0", "b" * 64, ["Ajuste"])
    motor.evaluar(registro, {}, particion="TEST", calibrador_ajustado_con="TRAIN")
    motor.auditar(registro, auditor_independiente="a", refutaciones=[],
                  afirmaciones_que_resistieron=[], metodo="m")
    assert motor.decidir(registro) == "MEJORA_NO_CONCLUYENTE"


def test_un_ciclo_completo_recorre_los_ocho_pasos() -> None:
    """El ciclo completo registra los ocho nombres en orden."""
    motor, registro = _motor_abierto()
    motor.diagnosticar(registro, [
        Debilidad("mala_calibracion", "ECE alto", "ece=0.2"),
    ])
    motor.formular(registro, _hipotesis())
    motor.versionar(registro, "1.1.0", "b" * 64, ["Ajuste"])
    motor.evaluar(registro, {"calibracion": 0.01}, particion="TEST",
                  calibrador_ajustado_con="TRAIN")
    motor.auditar(registro, auditor_independiente="a", refutaciones=[],
                  afirmaciones_que_resistieron=[], metodo="m")
    motor.decidir(registro)
    resultado = motor.registrar(registro)
    assert registro.ciclos_completados == [
        "LINEA_BASE", "DIAGNOSTICO", "HIPOTESIS", "NUEVA_VERSION",
        "EVALUACION", "AUDITORIA_ADVERSARIAL", "DECISION", "REGISTRO",
    ]
    assert resultado["veredicto"] in VEREDICTOS
    assert resultado["n_versiones"] == 2


def test_auditoria_sin_auditor_se_rechaza() -> None:
    """La auditoría debe declarar quién la realizó."""
    motor, registro = _motor_abierto()
    with pytest.raises(ErrorDeMejora, match="auditor"):
        motor.auditar(registro, auditor_independiente="", refutaciones=[],
                      afirmaciones_que_resistieron=[], metodo="m")


def test_registrar_sin_veredicto_se_rechaza() -> None:
    """No se cierra un ciclo sin decisión."""
    motor, registro = _motor_abierto()
    with pytest.raises(ErrorDeMejora, match="veredicto"):
        motor.registrar(registro)


# ---------------------------------------------------------------------------
# Prohibiciones
# ---------------------------------------------------------------------------


def test_las_ocho_prohibiciones_se_comprueban() -> None:
    """Cada prohibición se declara y se contrasta contra las acciones."""
    motor = MotorDeMejoraRecursiva(_version_base())
    r = motor.verificar_prohibiciones(acciones={})
    assert r["veredicto"] == "PASA"
    assert r["n_violadas"] == 0
    assert len(r["prohibiciones"]) == 8
    assert all(p["estado"] == "RESPETADA" for p in r["prohibiciones"].values())


def test_prohibicion_violada_se_detecta() -> None:
    """Una prohibición violada se señala y hace fallar la comprobación."""
    motor = MotorDeMejoraRecursiva(_version_base())
    r = motor.verificar_prohibiciones(
        acciones={"ocultar_metricas_desfavorables": True}
    )
    assert r["veredicto"] == "NO_CUMPLE"
    assert "ocultar_metricas_desfavorables" in r["violadas"]
    assert r["prohibiciones"]["ocultar_metricas_desfavorables"]["estado"] == "VIOLADA"


def test_prohibicion_no_declarada_cuenta_como_respetada() -> None:
    """Una acción no observada no se presume violada."""
    motor = MotorDeMejoraRecursiva(_version_base())
    r = motor.verificar_prohibiciones(acciones={"eliminar_casos_dificiles": False})
    assert r["prohibiciones"]["eliminar_casos_dificiles"]["ocurrio"] is False
    assert r["veredicto"] == "PASA"


def test_registro_serializable() -> None:
    """El registro del ciclo se publica como artefacto."""
    motor, registro = _motor_abierto()
    d = registro.como_diccionario()
    assert d["identificador"] == IDENTIFICADOR
    assert d["version_base"]["version"] == "1.0.0"
    assert d["criterio"]["hash_criterio"]
    assert "ciclos_completados" in d
