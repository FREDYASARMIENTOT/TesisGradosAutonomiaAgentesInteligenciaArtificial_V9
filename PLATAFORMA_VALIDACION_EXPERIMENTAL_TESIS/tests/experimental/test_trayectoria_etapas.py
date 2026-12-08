"""Pruebas del catálogo de etapas y de la derivación de la trayectoria.

Se verifica expresamente lo que el encargo exige: que la etapa refleje la última
fase **efectivamente alcanzada**, y que no se asigne por estar programada.
"""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

RAIZ = Path(__file__).resolve().parents[2]
if str(RAIZ) not in sys.path:
    sys.path.insert(0, str(RAIZ))

from engines.trajectory.etapas import (  # noqa: E402
    CATALOGO_ETAPAS,
    CODIGO_BLOQUEADO,
    CODIGO_EVIDENCIA_INSUFICIENTE,
    CODIGO_INDETERMINADO,
    CODIGO_NO_INGRESADO,
    ETAPAS_POR_CODIGO,
    ETAPAS_POR_FASE,
    DerivacionEtapa,
    EventoEtapa,
    catalogo_como_diccionario,
    derivar_etapa,
    distribucion_por_etapa,
    etapa,
    etiqueta,
)

# ---------------------------------------------------------------------------
# Catálogo
# ---------------------------------------------------------------------------


def test_catalogo_tiene_veinticuatro_etapas() -> None:
    """El catálogo cubre los códigos 00 a 23 sin huecos ni repeticiones."""
    codigos = [e.codigo for e in CATALOGO_ETAPAS]
    assert len(codigos) == 24
    assert len(set(codigos)) == 24
    assert codigos == [f"{i:02d}" for i in range(24)]


def test_catalogo_conserva_los_nombres_del_diseno() -> None:
    """Los nombres de etapa son los del catálogo acordado en el diseño."""
    esperados = {
        "00": "NO_INGRESADO",
        "01": "INGESTA",
        "02": "VALIDACION_FUENTE",
        "03": "SEUDONIMIZACION_PRIVACIDAD",
        "04": "PERFILAMIENTO_CALIDAD",
        "05": "UNIDAD_ANALISIS",
        "06": "RECUPERACION_CONTEXTO",
        "07": "EXTRACCION_EVIDENCIAS",
        "08": "TRAZABILIDAD_FUENTES",
        "09": "CONTRASTE_EVIDENCIAS",
        "10": "DETECCION_CONTRADICCIONES",
        "11": "DISCERNIMIENTO",
        "12": "ESTIMACION_PROBABILIDAD",
        "13": "CALIBRACION_ISOTONICA_PAV",
        "14": "EVALUACION_CORP",
        "15": "REVISION_HUMANA_HITL",
        "16": "DICTAMEN",
        "17": "DEVOLUCION_AJUSTE",
        "18": "REVALIDACION",
        "19": "CIERRE",
        "20": "PUBLICABLE",
        "21": "BLOQUEADO",
        "22": "INDETERMINADO",
        "23": "EVIDENCIA_INSUFICIENTE",
    }
    for codigo, nombre in esperados.items():
        assert etapa(codigo).nombre == nombre


def test_etiqueta_une_codigo_y_nombre() -> None:
    """La etiqueta del Excel es CODIGO_NOMBRE."""
    assert etiqueta("00") == "00_NO_INGRESADO"
    assert etiqueta("11") == "11_DISCERNIMIENTO"
    assert etiqueta("13") == "13_CALIBRACION_ISOTONICA_PAV"


def test_codigo_desconocido_falla() -> None:
    """Un código inexistente falla en lugar de devolver una etapa aproximada."""
    with pytest.raises(ValueError, match="no existe en el catálogo"):
        etapa("99")


def test_etapas_de_fase_no_se_repiten() -> None:
    """Cada fase del motor corresponde a una sola etapa."""
    fases = [e.fase for e in CATALOGO_ETAPAS if e.fase is not None]
    assert len(fases) == len(set(fases))
    assert len(ETAPAS_POR_FASE) == len(fases)


def test_catalogo_serializable() -> None:
    """El catálogo se publica como artefacto con su justificación."""
    d = catalogo_como_diccionario()
    assert len(d) == 24
    assert all({"codigo", "nombre", "descripcion", "etiqueta"} <= set(e) for e in d)


# ---------------------------------------------------------------------------
# Derivación: regla central
# ---------------------------------------------------------------------------


def test_sin_eventos_es_no_ingresado() -> None:
    """Sin eventos, el registro no alcanzó ninguna etapa."""
    r = derivar_etapa([])
    assert r.codigo == CODIGO_NO_INGRESADO
    assert r.etiqueta == "00_NO_INGRESADO"
    assert "no se le asigna" in r.motivo.lower()


def test_eventos_sin_evidencia_no_cuentan() -> None:
    """Un evento sin evidencia de ejecución no asigna etapa.

    Este es el control que impide asignar una etapa porque estuviera programada.
    """
    r = derivar_etapa(
        [
            EventoEtapa(fase="ingesta", con_evidencia=False),
            EventoEtapa(fase="discernimiento", con_evidencia=False),
        ]
    )
    assert r.codigo == CODIGO_NO_INGRESADO
    assert r.n_eventos_sin_evidencia == 2
    assert r.n_eventos_considerados == 0


def test_etapa_es_la_ultima_fase_con_evidencia() -> None:
    """La etapa corresponde a la fase de mayor avance con evidencia real."""
    r = derivar_etapa(
        [
            EventoEtapa(fase="recepcion", orden=1),
            EventoEtapa(fase="extraccion_evidencias", orden=2),
            EventoEtapa(fase="discernimiento", orden=3),
        ]
    )
    assert r.codigo == "11"
    assert r.etiqueta == "11_DISCERNIMIENTO"
    assert r.n_eventos_considerados == 3


def test_orden_de_eventos_no_altera_el_resultado() -> None:
    """El resultado depende del avance, no del orden de entrega."""
    eventos = [
        EventoEtapa(fase="recepcion", orden=1),
        EventoEtapa(fase="contraste_evidencias", orden=5),
        EventoEtapa(fase="unidad_analisis", orden=2),
    ]
    a = derivar_etapa(eventos)
    b = derivar_etapa(list(reversed(eventos)))
    assert a.codigo == b.codigo == "09"


def test_fase_no_aplicable_no_asigna_etapa() -> None:
    """Una fase que no aplica no se registra como ejecutada."""
    r = derivar_etapa([EventoEtapa(fase="recepcion", orden=1, con_evidencia=False)])
    assert r.codigo == CODIGO_NO_INGRESADO


def test_fase_desconocida_no_produce_etapa_inventada() -> None:
    """Una fase fuera del catálogo no produce una etapa por aproximación."""
    r = derivar_etapa([EventoEtapa(fase="fase_que_no_existe", orden=1)])
    assert r.codigo == CODIGO_INDETERMINADO
    assert "por aproximación" in r.motivo


# ---------------------------------------------------------------------------
# Derivación: estados de detención
# ---------------------------------------------------------------------------


def test_bloqueo_conserva_la_etapa_donde_ocurrio() -> None:
    """Un bloqueo registra su estado y la etapa en la que se detuvo."""
    r = derivar_etapa(
        [
            EventoEtapa(fase="recepcion", orden=1),
            EventoEtapa(fase="validacion_fuente", orden=2),
            EventoEtapa(fase="perfilamiento_calidad", orden=3),
            EventoEtapa(fase=None, estado="BLOQUEADO", orden=4),
        ]
    )
    assert r.codigo == CODIGO_BLOQUEADO
    assert r.etiqueta == "21_BLOQUEADO"
    assert r.etapa_donde_ocurrio == "04_PERFILAMIENTO_CALIDAD"
    assert "se detuvo" in r.motivo


def test_evidencia_insuficiente_se_conserva_como_estado_propio() -> None:
    """La insuficiencia de evidencia no se convierte en un bloqueo genérico."""
    r = derivar_etapa(
        [
            EventoEtapa(fase="extraccion_evidencias", orden=1),
            EventoEtapa(fase=None, estado="EVIDENCIA_INSUFICIENTE", orden=2),
        ]
    )
    assert r.codigo == CODIGO_EVIDENCIA_INSUFICIENTE
    assert r.etiqueta == "23_EVIDENCIA_INSUFICIENTE"
    assert r.etapa_donde_ocurrio == "07_EXTRACCION_EVIDENCIAS"


def test_contradiccion_no_resuelta_es_indeterminado() -> None:
    """Una contradicción no resuelta produce el estado indeterminado."""
    r = derivar_etapa(
        [
            EventoEtapa(fase="deteccion_contradicciones", orden=1),
            EventoEtapa(fase=None, estado="CONTRADICCION_NO_RESUELTA", orden=2),
        ]
    )
    assert r.codigo == CODIGO_INDETERMINADO


def test_estado_no_reconocido_no_fuerza_bloqueo() -> None:
    """Un estado desconocido no se interpreta como bloqueo."""
    r = derivar_etapa(
        [
            EventoEtapa(fase="discernimiento", orden=1),
            EventoEtapa(fase=None, estado="ESTADO_INESPERADO", orden=2),
        ]
    )
    assert r.codigo == "11"


# ---------------------------------------------------------------------------
# Distribución
# ---------------------------------------------------------------------------


def test_distribucion_incluye_etapas_vacias() -> None:
    """La distribución declara las etapas con cero registros.

    Omitir los ceros ocultaría qué etapas no se alcanzaron nunca.
    """
    derivaciones = [
        DerivacionEtapa("11", "11_DISCERNIMIENTO", "motivo"),
        DerivacionEtapa("11", "11_DISCERNIMIENTO", "motivo"),
        DerivacionEtapa("00", "00_NO_INGRESADO", "motivo"),
    ]
    d = distribucion_por_etapa(derivaciones)
    assert d["11_DISCERNIMIENTO"] == 2
    assert d["00_NO_INGRESADO"] == 1
    assert len(d) == 24
    assert d["20_PUBLICABLE"] == 0


def test_distribucion_suma_los_registros() -> None:
    """La suma de la distribución coincide con el número de registros."""
    derivaciones = [
        DerivacionEtapa("01", "01_INGESTA", "m"),
        DerivacionEtapa("05", "05_UNIDAD_ANALISIS", "m"),
        DerivacionEtapa("21", "21_BLOQUEADO", "m"),
    ]
    d = distribucion_por_etapa(derivaciones)
    assert sum(d.values()) == 3


def test_derivacion_serializable() -> None:
    """La derivación se publica con su motivo y su conteo de eventos."""
    r = derivar_etapa([EventoEtapa(fase="recepcion", orden=1)])
    d = r.como_diccionario()
    assert d["codigo"] == "01"
    assert d["etapa"] == "01_INGESTA"
    assert d["n_eventos_considerados"] == 1
    assert "motivo" in d
