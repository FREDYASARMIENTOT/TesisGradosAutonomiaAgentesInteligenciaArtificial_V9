"""Prueba de regresión de la auditoría adversarial R07.

Falla si REAPARECE el hallazgo crítico A-03: que una evidencia marcada
``POSTERIOR`` (posterior a la publicación de la oferta) altere la referencia
``Y_ref_R07``.

Justificación. La rúbrica ``RUBRICA_R07_V2.0.0`` declara la dimensión
``coherencia_capacidad_inscritos`` (regla ``RUB-C2-002``), que consume la
evidencia ``inscritos``. El adaptador ``app/services/r07_adaptador.py`` marca
``inscritos`` como ``tipo="POSTERIOR"`` porque es una observación posterior a la
publicación. Una etiqueta de *calidad institucional previa a la publicación* no
puede depender de un hecho posterior: hacerlo es fuga de información temporal, el
mismo defecto que invalidó R06.

Uso:

    cd D:\\Proyectos\\TesisGradosAutonomiaAgentesInteligenciaArtificial_V9\\PLATAFORMA_VALIDACION_EXPERIMENTAL_TESIS
    $env:PYTHONIOENCODING = "utf-8"
    python -m pytest ..\\BATCH3_1_ACTUALIZACION_V2\\SPRINT_04_R07_DISCRIMINACION_AVANZADA\\09_AUDITORIA\\evidencias\\test_regresion_auditoria_r07.py -v

Esta prueba es propiedad del AUDITOR. No modifica artefactos del constructor.
"""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

RAIZ_APP = Path(__file__).resolve().parents[4] / "PLATAFORMA_VALIDACION_EXPERIMENTAL_TESIS"
if RAIZ_APP.exists() and str(RAIZ_APP) not in sys.path:
    sys.path.insert(0, str(RAIZ_APP))

from engines.r07 import oraculo, rubrica  # noqa: E402
from engines.r07.contratos import EvidenciaR07  # noqa: E402

#: Evidencias que la rúbrica consume y que el adaptador marca como POSTERIOR.
#: Si el adaptador cambiara la marca temporal, esta prueba debe revisarse: el
#: hallazgo es sobre la coherencia entre la marca temporal y su consumo.
EVIDENCIAS_POSTERIOR_CONSUMIDAS = ("inscritos",)


def _ev(nombre: str, valor: object, tipo: str, estado: str) -> EvidenciaR07:
    return EvidenciaR07(
        evidencia_id=f"regresion.{nombre}",
        nombre=nombre,
        valor=valor,
        tipo=tipo,
        estado=estado,
        procedencia="PRUEBA_REGRESION_AUDITORIA",
        constructo="C1",
    )


def _base(creditos: float = 0.0) -> list[EvidenciaR07]:
    return [
        _ev("creditos", creditos, "PREVIA", "POSITIVA"),
        _ev("docentes", 1, "PREVIA", "POSITIVA"),
        _ev("capacidad", 30, "PREVIA", "POSITIVA"),
        _ev("sobrecupo", 0, "PREVIA", "POSITIVA"),
        _ev("horario", 1, "PREVIA", "POSITIVA"),
        _ev("aula", 0, "PREVIA", "POSITIVA"),
    ]


@pytest.mark.parametrize("nombre_posterior", EVIDENCIAS_POSTERIOR_CONSUMIDAS)
def test_evidencia_posterior_no_altera_la_referencia(nombre_posterior: str) -> None:
    """Una evidencia POSTERIOR no debe cambiar la puntuación ni la etiqueta.

    Si esta prueba falla, REAPARECIÓ el hallazgo crítico A-03: la referencia de
    R07 depende de un hecho posterior a la publicación, de modo que cualquier
    métrica calculada contra ella mide información que no estaba disponible al
    decidir.
    """
    base = _base()
    sin = oraculo.construir_referencia_r07(base, unidad_id="regresion")
    con = oraculo.construir_referencia_r07(
        base + [_ev(nombre_posterior, 9999, "POSTERIOR", "POSTERIOR")],
        unidad_id="regresion",
    )

    assert sin.puntuacion == pytest.approx(con.puntuacion), (
        f"La puntuación de la referencia cambió al variar la evidencia POSTERIOR "
        f"'{nombre_posterior}': {sin.puntuacion} -> {con.puntuacion}. "
        "Existe fuga temporal (hallazgo A-03)."
    )
    assert sin.valor_binario == con.valor_binario, (
        f"La etiqueta de la referencia cambió al variar la evidencia POSTERIOR "
        f"'{nombre_posterior}': {sin.valor_binario} -> {con.valor_binario}. "
        "Existe fuga temporal (hallazgo A-03)."
    )


def test_ninguna_dimension_consumida_es_posterior() -> None:
    """Ninguna dimensión de la rúbrica debe requerir una evidencia POSTERIOR.

    Es la comprobación estructural del mismo defecto: si una dimensión declara
    una evidencia posterior entre sus ``evidencias_requeridas``, la referencia
    incorpora información no disponible al momento de decidir.
    """
    posteriores = set(EVIDENCIAS_POSTERIOR_CONSUMIDAS)
    infractoras = [
        (d.clave, req)
        for d in rubrica.DIMENSIONES
        for req in d.evidencias_requeridas
        if req in posteriores
    ]
    assert not infractoras, (
        "Dimensiones de la rúbrica que consumen evidencia POSTERIOR: "
        f"{infractoras}. La referencia no puede depender de hechos posteriores "
        "a la publicación (hallazgo A-03)."
    )


def test_la_prueba_contrafactual_del_constructor_cubre_lo_que_consume() -> None:
    """La prueba contrafactual oficial debe perturbar lo que la rúbrica lee.

    Si el constructor corrige A-03, esta prueba debe seguir pasando. Si la
    corrección se hace marcando ``inscritos`` como ``PREVIA`` sin justificarlo,
    ``test_ninguna_dimension_consumida_es_posterior`` seguirá fallando y este
    hallazgo debe reabrirse como discusión metodológica.
    """
    evs = _base()
    r = oraculo.verificar_invariancia_contrafactual(evs, unidad_id="regresion")
    assert r["veredicto"] == "PASA", (
        "La prueba contrafactual del oráculo no pasa: la referencia depende de "
        "algo distinto de las evidencias permitidas."
    )


def test_firma_del_oraculo_sin_parametros_prohibidos() -> None:
    """A-01: la firma no acepta probabilidades, predicciones ni decisiones."""
    r = oraculo.firma_del_oraculo()
    assert r["firma_limpia"] is True, (
        f"La firma del oráculo acepta parámetros prohibidos: "
        f"{r['parametros_prohibidos_presentes']}."
    )
    parametros = set(r["parametros"])
    assert parametros <= {"evidencias", "version_rubrica", "unidad_id"}, (
        f"La firma del oráculo expone parámetros no autorizados: {parametros}."
    )
