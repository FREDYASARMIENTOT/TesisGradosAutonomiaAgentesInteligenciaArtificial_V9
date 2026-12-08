"""Pruebas del registro de rondas R01–R05.

Verifican lo que el encargo exige de forma expresa: que las rondas se diferencien
por sus diez identificadores, que no se mezclen sus resultados, y que ninguna
métrica ausente se complete con un valor inferido.
"""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

RAIZ = Path(__file__).resolve().parents[2]
if str(RAIZ) not in sys.path:
    sys.path.insert(0, str(RAIZ))

from app.services.registro_rondas import (  # noqa: E402
    CUMPLE,
    NO_APLICA,
    NO_CUMPLE,
    NO_DISPONIBLE,
    NO_DOCUMENTADO,
    R04_ORIGINAL,
    R04_REINTENTO,
    R05,
    RONDAS,
    VALIDACION_AGENTICA,
    VALIDACION_HUMANA,
    VALIDACION_INSTITUCIONAL,
    VALIDACION_SINTETICA,
    catalogo,
    listado_para_selector,
    por_ronda,
    verificar_unicidad,
)


# ---------------------------------------------------------------------------
# Identificadores diferenciados
# ---------------------------------------------------------------------------


def test_unicidad_de_identificadores_logicos() -> None:
    """No hay dos rondas con el mismo identificador lógico."""
    r = verificar_unicidad()
    assert r["veredicto"] == "PASA"
    assert r["duplicados"] == {}
    assert r["n_rondas"] == 6


def test_los_diez_identificadores_estan_presentes() -> None:
    """Cada ronda declara los diez identificadores que no son intercambiables."""
    claves = {
        "identificador_logico",
        "nombre_fisico_carpeta",
        "identificador_interno_ejecucion",
        "periodo_academico",
        "origen_de_los_datos",
        "alcance_de_la_muestra",
        "tipo_de_referencia",
        "estado_de_validacion",
        "version_del_algoritmo",
        "fecha_de_ejecucion",
    }
    for ronda in catalogo():
        assert claves <= set(ronda["identificadores"]), (
            f"A {ronda['ronda']} le faltan identificadores."
        )


def test_r04_original_y_reintento_son_distintos() -> None:
    """R04 original y su reintento permanecen identificables por separado.

    Es una exigencia explícita: deben poder distinguirse como ejecuciones
    distintas, aunque compartan el periodo.
    """
    assert R04_ORIGINAL.identificadores.logico != R04_REINTENTO.identificadores.logico
    assert R04_ORIGINAL.identificadores.carpeta_fisica != (
        R04_REINTENTO.identificadores.carpeta_fisica
    )
    assert R04_ORIGINAL.identificadores.fecha_ejecucion != (
        R04_REINTENTO.identificadores.fecha_ejecucion
    )
    assert R04_ORIGINAL.auditoria["veredicto"] != R04_REINTENTO.auditoria["veredicto"]


def test_r02_conserva_su_identificador_interno_distinto() -> None:
    """R02 declara un identificador interno que NO coincide con su carpeta.

    Su carpeta se llama «..._2026-1E_R02» pero su manifiesto declara
    «SIM_R02_2026-1E_V1». Ambos valores se conservan por separado en lugar de
    forzar su coincidencia.
    """
    r02 = por_ronda("R02")
    assert r02 is not None
    assert r02.identificadores.carpeta_fisica == "SPRINT_03_SIMULACION_CORP_2026-1E_R02"
    assert r02.identificadores.run_id == "SIM_R02_2026-1E_V1"
    assert r02.identificadores.run_id not in r02.identificadores.carpeta_fisica


def test_r03_no_se_confunde_con_el_sufijo_r02() -> None:
    """R03 conserva su identificador acreditado y no hereda el sufijo de otra.

    Su carpeta histórica contiene el sufijo de otra ronda; el identificador
    lógico es el que acreditan sus manifiestos.
    """
    r03 = por_ronda("R03")
    assert r03 is not None
    assert r03.identificadores.logico == "R03"
    assert r03.identificadores.periodo == "2026-1S"


# ---------------------------------------------------------------------------
# Separación de resultados entre rondas
# ---------------------------------------------------------------------------


def test_las_rondas_no_mezclan_sus_periodos() -> None:
    """R02 es el único con periodo 2026-1E entre las históricas."""
    periodos = {r.identificadores.logico: r.identificadores.periodo for r in RONDAS}
    assert periodos["R01"] == "2026-1S"
    assert periodos["R02"] == "2026-1E"
    assert periodos["R03"] == "2026-1S"
    assert periodos["R04"] == "2026-1S"
    assert periodos["R04-RT01"] == "2026-1S"


def test_r05_declara_ambos_periodos() -> None:
    """R05 procesa los dos periodos, y lo declara."""
    assert "2026-1S" in R05.identificadores.periodo
    assert "2026-1E" in R05.identificadores.periodo
    assert "2026-1S" in R05.resultados
    assert "2026-1E" in R05.resultados


def test_los_resultados_de_r05_son_los_medidos() -> None:
    """Las cifras de R05 coinciden con la ejecución real."""
    r = R05.resultados
    assert r["2026-1S"]["registros"] == 31944
    assert r["2026-1S"]["unidades"] == 4274
    assert r["2026-1E"]["registros"] == 7025
    assert r["2026-1E"]["unidades"] == 2123
    assert r["total_eventos"] == 89558
    assert r["total_unidades"] == 6397


def test_la_ronda_inexistente_devuelve_none() -> None:
    """Un identificador que no existe no produce una ronda aproximada."""
    assert por_ronda("R99") is None


# ---------------------------------------------------------------------------
# Métricas ausentes declaradas
# ---------------------------------------------------------------------------


def test_logloss_de_r02_se_declara_no_disponible() -> None:
    """Una métrica que la ronda no publica se declara, no se estima."""
    r02 = por_ronda("R02")
    assert r02 is not None
    assert r02.resultados["logloss"] == NO_DISPONIBLE
    assert "motivo_logloss" in r02.resultados


def test_un_dato_ausente_se_declara_y_no_se_sustituye_por_cero() -> None:
    """Regresión: un dato que la ronda no publica se declara, no se rellena.

    **Distinción que la prueba respeta.** R01 publicó ``logloss = 0,0`` como valor
    **real**, y lo declaró artefacto de un banco decidible por construcción: no es
    un cero que sustituya a un dato ausente. R02, en cambio, **no publica** LogLoss
    en su artefacto de métricas, y por eso su valor es ``NO_DISPONIBLE`` con su
    motivo.

    La prueba verifica lo que importa: que un dato ausente se declare como tal, y
    no que ningún cero pueda aparecer legítimamente como medición.
    """
    r02 = por_ronda("R02")
    assert r02 is not None
    assert r02.resultados["logloss"] == NO_DISPONIBLE
    assert r02.resultados["motivo_logloss"].strip(), (
        "Declarar NO_DISPONIBLE sin motivo no es una declaración: es un vacío."
    )

    # R01 sí publicó un cero, pero como artefacto declarado, no como sustituto.
    r01 = por_ronda("R01")
    assert r01 is not None
    assert r01.resultados["logloss_post"] == 0.0
    assert "ARTEFACTOS DEL DISEÑO" in r01.resultados["advertencia"], (
        "Un cero publicado sin declarar que es artefacto del diseño se leería como "
        "un resultado válido."
    )


def test_ninguna_metrica_ausente_carece_de_motivo() -> None:
    """Toda métrica marcada NO_DISPONIBLE declara por qué lo está."""
    for ronda in RONDAS:
        for clave, valor in ronda.resultados.items():
            if valor != NO_DISPONIBLE:
                continue
            motivos = [
                k for k in ronda.resultados
                if k.startswith("motivo") or k.startswith("razon")
            ]
            assert motivos, (
                f"{ronda.identificadores.logico}: '{clave}' está NO_DISPONIBLE sin "
                "declarar el motivo."
            )


def test_las_cifras_de_r01_se_declaran_artefactos() -> None:
    """Las métricas perfectas de R01 se declaran artefactos del diseño."""
    r01 = por_ronda("R01")
    assert r01 is not None
    assert r01.resultados["auc_test"] == 1.0
    assert "ARTEFACTOS DEL DISEÑO" in r01.resultados["advertencia"]


def test_r03_declara_que_su_ece_empeora() -> None:
    """R03 declara honestamente que su ECE empeora en TEST."""
    r03 = por_ronda("R03")
    assert r03 is not None
    assert r03.resultados["ece_despues_test"] > r03.resultados["ece_antes_test"]
    assert "EMPEORA" in r03.resultados["lectura_honesta"]


# ---------------------------------------------------------------------------
# Prerrequisitos con sus cinco estados
# ---------------------------------------------------------------------------


def test_los_prerrequisitos_usan_los_cinco_estados() -> None:
    """Los estados de prerrequisito son los declarados, sin otros."""
    validos = {CUMPLE, NO_CUMPLE, NO_DISPONIBLE, NO_DOCUMENTADO, NO_APLICA}
    for ronda in RONDAS:
        for p in ronda.prerrequisitos:
            assert p.estado in validos, (
                f"{ronda.identificadores.logico}: estado '{p.estado}' no reconocido."
            )


def test_r01_declara_su_bootstrap_no_documentado() -> None:
    """Una laguna documental se declara en lugar de suponerse."""
    r01 = por_ronda("R01")
    assert r01 is not None
    estados = {p.nombre: p.estado for p in r01.prerrequisitos}
    assert estados["Semilla del bootstrap"] == NO_DOCUMENTADO
    assert estados["Unidad de remuestreo"] == NO_DOCUMENTADO


def test_r01_declara_que_las_particiones_no_aplican() -> None:
    """Una partición que la ronda no usó se declara NO_APLICA, no NO_CUMPLE."""
    r01 = por_ronda("R01")
    assert r01 is not None
    estados = {p.nombre: p.estado for p in r01.prerrequisitos}
    assert estados["Particiones TRAIN/TEST"] == NO_APLICA


def test_r04_reintento_declara_su_grilla_no_ejecutada() -> None:
    """Una grilla declarada y no ejecutada se marca NO_CUMPLE."""
    estados = {p.nombre: p.estado for p in R04_REINTENTO.prerrequisitos}
    assert estados["Grilla de sensibilidad"] == NO_CUMPLE


def test_r05_declara_sus_prerrequisitos_no_disponibles() -> None:
    """R05 declara lo que no tiene, sin simularlo."""
    estados = {p.nombre: p.estado for p in R05.prerrequisitos}
    assert estados["Evaluadores humanos"] == NO_DISPONIBLE
    assert estados["Evidencia institucional"] == NO_DISPONIBLE
    assert estados["Calibración PAV/CORP"] == NO_DISPONIBLE


# ---------------------------------------------------------------------------
# Validación con estados independientes
# ---------------------------------------------------------------------------


def test_las_cuatro_validaciones_tienen_estado_propio() -> None:
    """Cada naturaleza de validación tiene su estado, sin derivarse de otra."""
    for ronda in RONDAS:
        naturalezas = {v.naturaleza for v in ronda.validaciones}
        assert naturalezas == {
            VALIDACION_SINTETICA,
            VALIDACION_AGENTICA,
            VALIDACION_HUMANA,
            VALIDACION_INSTITUCIONAL,
        }, f"{ronda.identificadores.logico} no declara las cuatro naturalezas."


def test_ninguna_ronda_declara_validacion_humana() -> None:
    """Ninguna ronda tuvo evaluadores humanos reales.

    Se declara de forma uniforme: una ronda con validación sintética y agéntica
    puede no tenerla humana, y los estados no se derivan unos de otros.
    """
    for ronda in RONDAS:
        humana = next(
            v for v in ronda.validaciones if v.naturaleza == VALIDACION_HUMANA
        )
        assert humana.estado == NO_DISPONIBLE, (
            f"{ronda.identificadores.logico} declara validación humana sin evaluadores."
        )


def test_ninguna_ronda_declara_validacion_institucional() -> None:
    """La categoría institucional no se emite en ninguna ronda."""
    for ronda in RONDAS:
        institucional = next(
            v for v in ronda.validaciones if v.naturaleza == VALIDACION_INSTITUCIONAL
        )
        assert institucional.estado == NO_DISPONIBLE


def test_r05_declara_su_naturaleza_de_referencia() -> None:
    """R05 declara que su referencia es sintética, no humana."""
    assert R05.identificadores.tipo_referencia == "Y_REFERENCIA_SINTETICA"


# ---------------------------------------------------------------------------
# Selección desde el portal
# ---------------------------------------------------------------------------


def test_el_selector_lista_todas_las_rondas() -> None:
    """El selector incluye R01 a R05 más el reintento de R04."""
    listado = listado_para_selector()
    identificadores = [r["ronda"] for r in listado]
    assert "R01" in identificadores
    assert "R02" in identificadores
    assert "R03" in identificadores
    assert "R04" in identificadores
    assert "R04-RT01" in identificadores
    assert "R05" in identificadores
    assert len(listado) == 6


def test_una_ronda_no_consultable_declara_su_motivo() -> None:
    """Una ronda que no es consultable se muestra con su motivo, no se oculta."""
    listado = listado_para_selector()
    no_consultables = [r for r in listado if not r["consultable"]]
    assert no_consultables, "Se esperaba al menos una ronda no consultable."
    for r in no_consultables:
        assert r["motivo_no_consultable"], (
            f"{r['ronda']} no es consultable y no declara por qué."
        )


def test_las_rondas_historicas_declaran_sus_ejecuciones() -> None:
    """Cada ronda declara al menos una ejecución con su run_id."""
    for ronda in RONDAS:
        assert ronda.ejecuciones, f"{ronda.identificadores.logico} no declara ejecuciones."
        for e in ronda.ejecuciones:
            assert "run_id" in e
            assert "periodo" in e


def test_la_ficha_incluye_lo_exigido() -> None:
    """La ficha de una ronda contiene los catorce elementos exigidos."""
    for ronda in catalogo():
        for clave in (
            "ronda", "nombre", "objetivo", "periodo", "tipo_datos", "origen",
            "estado", "version_algoritmo", "fecha", "responsable", "resultados",
            "limitaciones", "auditoria", "prerrequisitos",
        ):
            assert clave in ronda, f"La ficha de {ronda.get('ronda')} no declara {clave}."


def test_r05_esta_marcada_como_consultable() -> None:
    """R05 es consultable: sus artefactos residen en este repositorio."""
    assert R05.consultable is True
    r05 = next(r for r in listado_para_selector() if r["ronda"] == "R05")
    assert r05["consultable"] is True
    assert r05["motivo_no_consultable"] is None
