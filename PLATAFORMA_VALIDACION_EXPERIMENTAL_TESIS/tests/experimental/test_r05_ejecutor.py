"""Pruebas del ejecutor R05-OFERTA sobre las fuentes reales.

Incluye las **pruebas de regresión** de tres defectos reales detectados al ejecutar
el algoritmo por primera vez:

1. Contradicciones espurias por comparar la **suma** de inscritos contra el
   **máximo** de capacidad. Produjo 2.436 contradicciones en 2026-1S cuando el
   informe oficial reporta 5 filas.
2. Reglas que nunca se aplicaban porque el alcance comodín del núcleo es
   ``GENERAL`` y el perfil declaraba ``comun``.
3. Un contador de evidencias negativas que era código muerto: siempre cero.

Cada defecto queda fijado con una prueba que **falla si reaparece**.
"""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

RAIZ = Path(__file__).resolve().parents[2]
if str(RAIZ) not in sys.path:
    sys.path.insert(0, str(RAIZ))

from app.services.oferta_contratos import (  # noqa: E402
    NIVEL_MIXTO,
    NIVEL_POSGRADO,
    NIVEL_PREGRADO,
)
from app.services.oferta_reader import LectorOferta, localizar_fuentes  # noqa: E402
from app.services.r05_ejecutor import (  # noqa: E402
    FASES_EJECUTADAS,
    FASES_OMITIDAS,
    IDENTIFICADOR_ALGORITMO,
    IDENTIFICADOR_PERFIL,
    NATURALEZA_DE_LA_REFERENCIA,
    EjecutorR05Oferta,
    construir_reglas,
)

_DISPONIBLES = localizar_fuentes()

requiere_fuentes = pytest.mark.skipif(
    _DISPONIBLES["n_encontradas"] == 0,
    reason="Las fuentes reales de oferta no están disponibles en este entorno.",
)


def _ruta(periodo: str) -> str:
    nombre = f"Oferta academica por {periodo}.xlsx"
    if nombre not in _DISPONIBLES["encontradas"]:
        pytest.skip(f"La fuente {nombre} no está disponible.")
    return _DISPONIBLES["encontradas"][nombre]


@pytest.fixture(scope="module")
def ejecucion_1s():
    lector = LectorOferta(_ruta("2026-1S"))
    ejecutor = EjecutorR05Oferta(
        lector, run_id="R05-OFERTA-2026-1S-TEST", periodo="2026-1S"
    )
    return lector, ejecutor.ejecutar()


@pytest.fixture(scope="module")
def ejecucion_1e():
    lector = LectorOferta(_ruta("2026-1E"))
    ejecutor = EjecutorR05Oferta(
        lector, run_id="R05-OFERTA-2026-1E-TEST", periodo="2026-1E"
    )
    return lector, ejecutor.ejecutar()


# ---------------------------------------------------------------------------
# Identidad de la ejecución
# ---------------------------------------------------------------------------


def test_identificadores_de_la_ejecucion(ejecucion_1s) -> None:
    """La ejecución declara su algoritmo, su perfil y la naturaleza de referencia."""
    _, r = ejecucion_1s
    d = r.como_diccionario()
    assert d["algoritmo"] == "R05_ALGORITMO_GENERAL"
    assert d["perfil"] == "R05_OFERTA_ACADEMICA"
    assert d["naturaleza_de_la_referencia"] == "Y_REFERENCIA_SINTETICA"


def test_no_declara_validacion_humana_ni_institucional(ejecucion_1s) -> None:
    """No existen evaluadores humanos ni evidencia institucional: se declara."""
    _, r = ejecucion_1s
    d = r.como_diccionario()
    assert d["n_evaluadores_humanos_reales"] == 0
    assert d["estado_validacion_humana"] == "EVALUACION_HUMANA_NO_DISPONIBLE"
    assert d["estado_validacion_institucional"] == "NO_DISPONIBLE"


@requiere_fuentes
def test_la_fuente_no_se_modifica_al_ejecutar(ejecucion_1s, ejecucion_1e) -> None:
    """Ejecutar el discernimiento completo no altera la fuente."""
    for lector, _ in (ejecucion_1s, ejecucion_1e):
        assert lector.verificar_no_modificado()["no_modificado"] is True


@requiere_fuentes
def test_se_captura_un_evento_por_fase_y_unidad(ejecucion_1s) -> None:
    """Cada fase ejecutada deja un evento por unidad: la captura es completa."""
    _, r = ejecucion_1s
    for fase in FASES_EJECUTADAS:
        assert r.eventos_por_fase[fase] == r.unidades, (
            f"La fase '{fase}' registró {r.eventos_por_fase[fase]} eventos para "
            f"{r.unidades} unidades."
        )


@requiere_fuentes
def test_las_fases_omitidas_se_declaran_con_motivo(ejecucion_1s) -> None:
    """Una fase no ejecutada se declara con su estado y su justificación."""
    _, r = ejecucion_1s
    assert len(r.fases_omitidas) == len(FASES_OMITIDAS)
    for fase, estado, motivo in r.fases_omitidas:
        assert estado in ("NO_APLICA", "NO_DISPONIBLE")
        assert motivo.strip(), f"La omisión de '{fase}' no declara motivo."
    fases = {f for f, _, _ in r.fases_omitidas}
    assert "revision_humana" in fases
    assert "calibracion" in fases


# ---------------------------------------------------------------------------
# Regresión 1: contradicciones espurias por suma contra máximo
# ---------------------------------------------------------------------------


@requiere_fuentes
def test_sin_contradicciones_espurias_por_suma_contra_maximo(ejecucion_1s, ejecucion_1e) -> None:
    """Regresión: la contradicción se detecta por fila, no por suma contra máximo.

    El defecto comparaba ``inscritos_total`` (suma de las filas de la unidad)
    contra ``capacidad_max`` (máximo). Una unidad con cinco filas de 10 inscritos
    sobre 30 de capacidad daba ``50 > 30`` y se marcaba como contradicción sin
    serlo: eso produjo 2.436 contradicciones en 2026-1S.

    El informe oficial del CRM reporta **5 filas** con inscritos superiores a la
    capacidad en 2026-1S y **0** en 2026-1E. La detección por unidad debe quedar
    en ese orden de magnitud, no en miles.
    """
    _, r1s = ejecucion_1s
    _, r1e = ejecucion_1e
    assert r1s.contradicciones_detectadas <= 20, (
        f"2026-1S detectó {r1s.contradicciones_detectadas} contradicciones; el "
        "informe oficial reporta 5 filas. Se está comparando suma contra máximo."
    )
    assert r1e.contradicciones_detectadas == 0, (
        f"2026-1E detectó {r1e.contradicciones_detectadas} contradicciones; el "
        "informe oficial reporta 0 filas."
    )


@requiere_fuentes
def test_el_detalle_por_fila_esta_disponible(ejecucion_1s) -> None:
    """La unidad expone el detalle por fila, que es lo que permite comparar bien."""
    lector, _ = ejecucion_1s
    unidad = next(iter(lector.unidades()))
    campos = lector.campos_de_unidad(unidad)
    assert "filas" in campos
    assert len(campos["filas"]) == campos["n_filas"]
    for fila in campos["filas"]:
        assert {"numero_fila", "inscritos", "capacidad"} <= set(fila)


# ---------------------------------------------------------------------------
# Regresión 2: reglas que nunca se aplicaban
# ---------------------------------------------------------------------------


def test_el_alcance_comodin_del_nucleo_es_GENERAL() -> None:
    """Regresión: el comodín del motor es ``GENERAL``, no ``comun``.

    El perfil declaraba ``alcance="comun"`` y el motor solo reconoce ``GENERAL``
    como alcance general, de modo que **ninguna regla se aplicaba** y el resultado
    publicaba un diccionario vacío sin explicar por qué.
    """
    reglas = construir_reglas()
    generales = [r for r in reglas if r.alcance == "GENERAL"]
    assert len(generales) >= 3, "Las reglas comunes deben declarar alcance GENERAL."
    assert not [r for r in reglas if r.alcance == "comun"], (
        "Ninguna regla puede declarar 'comun': el motor no lo reconoce como "
        "alcance general y la regla nunca se aplicaría."
    )


@requiere_fuentes
def test_las_reglas_se_aplican_de_verdad(ejecucion_1s, ejecucion_1e) -> None:
    """Regresión: las reglas declaradas se aplican y su conteo es medible."""
    _, r1s = ejecucion_1s
    _, r1e = ejecucion_1e
    assert r1s.reglas_aplicadas, "Ninguna regla se aplicó en 2026-1S."
    assert r1e.reglas_aplicadas, "Ninguna regla se aplicó en 2026-1E."
    assert r1s.reglas_aplicadas.get("R05-OF-001", 0) > 0
    assert r1e.reglas_aplicadas.get("R05-OF-001", 0) > 0


@requiere_fuentes
def test_las_reglas_especificas_no_cruzan_de_nivel(ejecucion_1s, ejecucion_1e) -> None:
    """Una regla específica de un nivel NO se aplica al otro nivel.

    Es la comprobación de que el alcance se respeta: la regla de posgrado no
    aparece en 2026-1S y la de pregrado no aparece en 2026-1E.
    """
    _, r1s = ejecucion_1s
    _, r1e = ejecucion_1e
    assert r1s.reglas_aplicadas.get("R05-OF-010", 0) == 0, (
        "La regla específica de POSGRADO se aplicó a unidades de 2026-1S."
    )
    assert r1e.reglas_aplicadas.get("R05-OF-011", 0) == 0, (
        "La regla específica de PREGRADO se aplicó a unidades de 2026-1E."
    )
    assert r1s.reglas_aplicadas.get("R05-OF-011", 0) > 0
    assert r1e.reglas_aplicadas.get("R05-OF-010", 0) > 0


@requiere_fuentes
def test_las_reglas_descartadas_declaran_su_motivo(ejecucion_1s) -> None:
    """Una regla que no se aplica declara por qué, en lugar de quedar en silencio."""
    _, r = ejecucion_1s
    assert r.reglas_descartadas
    motivos_validos = (
        "FUERA_DE_ALCANCE",
        "EVIDENCIA_REQUERIDA_AUSENTE",
        "CONDICION_NO_EVALUABLE",
        "CONDICION_NO_CUMPLIDA",
        "ESTADO_",
    )
    for regla_id, motivo in r.reglas_descartadas.items():
        assert any(m in motivo for m in motivos_validos), (
            f"El descarte de {regla_id} no declara un motivo reconocido: {motivo}"
        )


# ---------------------------------------------------------------------------
# Regresión 3: contador de evidencias negativas que era código muerto
# ---------------------------------------------------------------------------


@requiere_fuentes
def test_evidencia_ausente_y_negativa_son_distintas(ejecucion_1s) -> None:
    """Regresión: ambos contadores miden cosas distintas y no son siempre cero.

    El contador de evidencias negativas nunca se incrementaba: era código muerto
    que aparentaba una medición inexistente. Y la distinción es la regla central
    del algoritmo: una ausencia **no** es una negativa.
    """
    _, r = ejecucion_1s
    assert r.evidencias_ausentes > 0, "Se esperaban ausencias de dato."
    # Regresión ADV-IMP-07: los dos contadores provienen de rutas de código
    # independientes —evidencia negativa es un booleano por unidad; la
    # contradicción se detecta recorriendo las filas—. Se verifican por separado
    # en lugar de fijar su igualdad como si fuera un contrato del diseño.
    assert r.evidencias_negativas > 0, (
        "El contador de evidencias negativas volvió a ser código muerto."
    )
    assert r.contradicciones_detectadas > 0
    # La relación esperada se declara: en esta fuente, cada unidad con sobrecupo
    # produce exactamente una contradicción y una evidencia negativa. Si un
    # refactor cambiara alguna de las dos rutas, esta aserción lo señala.
    assert r.evidencias_negativas == r.contradicciones_detectadas, (
        "La relación entre evidencia negativa y contradicción cambió. No es "
        "necesariamente un defecto: revise si el cambio es intencional y "
        "actualice la expectativa declarada."
    )


@requiere_fuentes
def test_la_ausencia_de_docente_no_es_incumplimiento(ejecucion_1s, ejecucion_1e) -> None:
    """La ausencia de docente produce evidencia AUSENTE, nunca negativa.

    Entre el 40 % y el 61 % de las unidades no declaran docente. Convertirlo en
    incumplimiento sería el defecto que el encargo prohíbe de forma expresa.
    """
    for lector, r in (ejecucion_1s, ejecucion_1e):
        sin_docente = 0
        for unidad in lector.unidades():
            campos = lector.campos_de_unidad(unidad)
            if campos["n_docentes_distintos"] == 0:
                sin_docente += 1
        assert sin_docente > 0, "Se esperaban unidades sin docente declarado."
        # Aunque hay muchas unidades sin docente, las negativas son mínimas y
        # corresponden solo a contradicciones verificables.
        assert r.evidencias_negativas < sin_docente


# ---------------------------------------------------------------------------
# Nivel académico y estados del discernimiento
# ---------------------------------------------------------------------------


@requiere_fuentes
def test_las_unidades_de_nivel_mixto_se_declaran(ejecucion_1s, ejecucion_1e) -> None:
    """Las unidades con nivel discrepante se cuentan y no reciben un nivel."""
    _, r1s = ejecucion_1s
    _, r1e = ejecucion_1e
    assert r1s.unidades_nivel_mixto == 3
    assert r1e.unidades_nivel_mixto == 8
    assert r1s.unidades_por_nivel.get(NIVEL_MIXTO) == 3
    assert r1e.unidades_por_nivel.get(NIVEL_MIXTO) == 8


@requiere_fuentes
def test_los_estados_de_discernimiento_son_no_binarios(ejecucion_1s, ejecucion_1e) -> None:
    """El estado del discernimiento no es una clasificación binaria."""
    estados_validos = {
        "DISCERNIDO",
        "INDETERMINADO",
        "EVIDENCIA_INSUFICIENTE",
        "CONTRADICCION_ABIERTA",
    }
    for _, r in (ejecucion_1s, ejecucion_1e):
        assert r.decisiones, "No se registró ningún estado de discernimiento."
        assert set(r.decisiones) <= estados_validos
        # La suma de estados cubre todas las unidades.
        assert sum(r.decisiones.values()) == r.unidades


@requiere_fuentes
def test_la_probabilidad_cubra_todas_las_unidades(ejecucion_1s) -> None:
    """Cada unidad tiene su probabilidad cruda registrada en el rango válido."""
    _, r = ejecucion_1s
    assert len(r.probabilidades) == r.unidades
    for valor in r.probabilidades.values():
        assert 0.0 <= valor <= 1.0


@requiere_fuentes
def test_los_eventos_declaran_sus_campos_obligatorios(ejecucion_1s) -> None:
    """Todo evento declara los identificadores del contrato de captura."""
    _, r = ejecucion_1s
    for evento in r.eventos[:200]:
        d = evento.como_diccionario()
        for clave in (
            "experiment_id",
            "run_id",
            "record_id",
            "unit_id",
            "workflow_id",
            "phase_id",
            "actor_type",
            "artifact_hash",
        ):
            assert d[clave] is not None, f"El evento no declara {clave}."
        # Los campos que no corresponden quedan en None de forma explícita.
        assert "error" in d


@requiere_fuentes
def test_las_unidades_por_nivel_suman_el_total(ejecucion_1s, ejecucion_1e) -> None:
    """La distribución por nivel cubre todas las unidades sin duplicar."""
    for _, r in (ejecucion_1s, ejecucion_1e):
        assert sum(r.unidades_por_nivel.values()) == r.unidades


@requiere_fuentes
def test_2026_1e_es_posgrado_y_2026_1s_no_lo_es(ejecucion_1s, ejecucion_1e) -> None:
    """La medición de nivel se sostiene: 1E tiene posgrado, 1S no."""
    _, r1s = ejecucion_1s
    _, r1e = ejecucion_1e
    assert r1e.unidades_por_nivel.get(NIVEL_POSGRADO, 0) > 1500
    assert r1s.unidades_por_nivel.get(NIVEL_POSGRADO, 0) == 0
