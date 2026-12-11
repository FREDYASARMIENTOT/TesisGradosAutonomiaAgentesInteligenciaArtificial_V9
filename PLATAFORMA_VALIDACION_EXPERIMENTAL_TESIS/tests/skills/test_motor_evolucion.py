"""Pruebas de regresión del motor de mejora autorrecursiva de skills.

Estas pruebas **no** comprueban que las instrucciones sean más extensas: comprueban
que el motor impide los errores que el diseño prohíbe. Cada prueba que falla
señala una vía por la que una mejora injustificada podría promoverse.
"""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

PLATAFORMA = Path(__file__).resolve().parents[2]
if str(PLATAFORMA) not in sys.path:
    sys.path.insert(0, str(PLATAFORMA))

from engines.skills_evolution import (  # noqa: E402
    CLASIFICACIONES,
    ESTADOS_PROPUESTA,
    FAMILIAS,
    Leccion,
    PropuestaMejora,
    auditar_propuesta,
    cargar_lecciones_desde_json,
    detectar_contradicciones,
    ejecutar_pruebas_regresion,
    informe_evolucion,
    inventariar_skills,
    lecciones_r01_r06,
    persistir_lecciones,
    promover,
    publicar,
    transicionar,
    validar_leccion,
    verificar_catalogo,
)


def _propuesta(pid: str = "PM-T", *, critica: bool = False) -> PropuestaMejora:
    return PropuestaMejora(
        propuesta_id=pid,
        skill_afectada="calibracion-pav-corp",
        version_actual="1.0",
        version_propuesta="1.1",
        leccion_origen="L-PAV-003",
        problema="El calibrador emite 0 y 1 y destruye el Log Loss",
        cambio_propuesto="Acotar la escalera con suavizado de Laplace",
        evidencia="Log Loss 0,4681 a 3,1769 medido en R06",
        efecto_esperado="Log Loss estable fuera de muestra",
        riesgo_regresion="Suavizado excesivo con muestras grandes",
        casos_prueba=["no emite 0 ni 1", "monotonia preservada"],
        criterio_aceptacion="No emite 0 ni 1 y sigue siendo monotona",
        requiere_hitl=critica,
    )


def _casos_ok() -> list[dict]:
    return [
        {"nombre": "no emite 0 ni 1", "esperado": True,
         "evaluar": lambda: True, "regresion": True},
        {"nombre": "monotonia preservada", "esperado": True,
         "evaluar": lambda: True, "regresion": True},
    ]


# ---------------------------------------------------------------------------
# Contrato de lecciones
# ---------------------------------------------------------------------------


def test_catalogo_cubre_las_diez_familias_y_es_valido() -> None:
    """El catálogo debe cubrir las diez familias exigidas y no tener inválidas."""
    v = verificar_catalogo()
    assert v["n_invalidas"] == 0, f"lecciones inválidas: {v['detalle_invalidas']}"
    assert v["familias_faltantes"] == [], (
        f"familias sin lecciones: {v['familias_faltantes']}"
    )
    assert v["veredicto"] == "PASA"
    assert v["n_lecciones"] >= 20


def test_leccion_sin_evidencia_no_supera_validacion() -> None:
    """Una lección sin evidencia es una opinión, no una lección."""
    le = Leccion(
        leccion_id="L-X-1", ronda="R06", titulo="Algo",
        descripcion="Descripción suficientemente larga para pasar",
        clasificacion="REGLA_GENERALIZABLE", evidencia="",
        alcance="GENERAL", skills_afectadas=["x"],
    )
    r = validar_leccion(le)
    assert r["valida"] is False
    assert any("evidencia" in p for p in r["problemas"])
    assert r["veredicto"] == "NO_CUMPLE"


def test_leccion_con_una_observacion_no_puede_ser_generalizable() -> None:
    """Generalizar desde una sola observación es el error que el contrato prohíbe."""
    le = Leccion(
        leccion_id="L-X-2", ronda="R06", titulo="Algo",
        descripcion="Descripción suficientemente larga para pasar",
        clasificacion="REGLA_GENERALIZABLE",
        evidencia="medido una vez sobre 240 unidades reales",
        alcance="GENERAL", skills_afectadas=["x"],
        generalizable=True, observaciones=1,
    )
    r = validar_leccion(le)
    assert r["valida"] is False
    assert any("generalizable" in p for p in r["problemas"])


def test_clasificacion_desconocida_se_rechaza() -> None:
    le = Leccion(
        leccion_id="L-X-3", ronda="R06", titulo="Algo",
        descripcion="Descripción suficientemente larga para pasar",
        clasificacion="INVENTADA", evidencia="medición real declarada aquí",
        alcance="GENERAL", skills_afectadas=["x"],
    )
    r = validar_leccion(le)
    assert r["valida"] is False
    assert any("clasificación" in p for p in r["problemas"])
    assert "INVENTADA" not in CLASIFICACIONES


# ---------------------------------------------------------------------------
# Guardas de transición de estado
# ---------------------------------------------------------------------------


def test_no_puede_aprobarse_sin_pruebas_de_regresion() -> None:
    """Una mejora no se acepta por estar implementada."""
    p = _propuesta()
    r = transicionar(p, "APROBADA")
    assert r["aplicada"] is False
    assert p.estado == "PROPUESTA"


def test_no_puede_aprobarse_con_pruebas_fallidas() -> None:
    p = _propuesta()
    transicionar(p, "EN_PRUEBAS")
    p.resultado_pruebas = ejecutar_pruebas_regresion(p, casos=[
        {"nombre": "falla a propósito", "esperado": True,
         "evaluar": lambda: False, "regresion": True},
    ])
    assert p.resultado_pruebas["veredicto"] == "NO_CUMPLE"
    r = transicionar(p, "APROBADA")
    assert r["aplicada"] is False
    assert p.estado == "EN_PRUEBAS"


def test_no_puede_aprobarse_sin_auditoria_adversarial() -> None:
    p = _propuesta()
    transicionar(p, "EN_PRUEBAS")
    p.resultado_pruebas = ejecutar_pruebas_regresion(p, casos=_casos_ok())
    assert p.resultado_pruebas["veredicto"] == "PASA"
    r = transicionar(p, "APROBADA")
    assert r["aplicada"] is False
    assert "auditoría" in r["motivo"]


def test_una_propuesta_refutada_no_puede_promoverse() -> None:
    """Si la auditoría encuentra un hallazgo grave, la mejora no se promueve."""
    p = _propuesta()
    transicionar(p, "EN_PRUEBAS")
    p.resultado_pruebas = ejecutar_pruebas_regresion(p, casos=_casos_ok())
    p.resultado_auditoria = auditar_propuesta(p, refutaciones=[
        {"severidad": "CRITICO",
         "descripcion": "El suavizado oculta la degeneración del calibrador"},
    ])
    assert p.resultado_auditoria["refutada"] is True
    r = transicionar(p, "APROBADA")
    assert r["aplicada"] is False
    assert p.estado == "EN_PRUEBAS"


def test_una_instruccion_critica_exige_aprobacion_humana() -> None:
    """La automatización puede proponer; no puede decidir sobre lo crítico."""
    p = _propuesta(critica=True)
    transicionar(p, "EN_PRUEBAS")
    p.resultado_pruebas = ejecutar_pruebas_regresion(p, casos=_casos_ok())
    p.resultado_auditoria = auditar_propuesta(p, refutaciones=[])

    r = promover(p)
    assert r["aplicada"] is False
    assert "HITL" in r["motivo"] or "investigador" in r["motivo"]
    assert p.estado == "EN_PRUEBAS"

    r2 = promover(p, aprobacion_investigador={
        "investigador": "director", "fecha": "2026-12-10"})
    assert r2["aplicada"] is True
    assert p.estado == "APROBADA"


def test_transicion_no_permitida_se_rechaza() -> None:
    """No se puede saltar de PROPUESTA a APROBADA ni reabrir lo deprecado."""
    p = _propuesta()
    r = transicionar(p, "APROBADA")
    assert r["aplicada"] is False
    p.estado = "DEPRECADA"
    r2 = transicionar(p, "EN_PRUEBAS")
    assert r2["aplicada"] is False


def test_estado_desconocido_se_rechaza() -> None:
    p = _propuesta()
    r = transicionar(p, "INVENTADO")
    assert r["aplicada"] is False
    assert "INVENTADO" not in ESTADOS_PROPUESTA


def test_historial_de_estados_se_conserva() -> None:
    p = _propuesta()
    transicionar(p, "EN_PRUEBAS")
    p.resultado_pruebas = ejecutar_pruebas_regresion(p, casos=_casos_ok())
    p.resultado_auditoria = auditar_propuesta(p, refutaciones=[])
    transicionar(p, "APROBADA")
    historial = [(h["de"], h["a"]) for h in p.historial_estados]
    assert historial == [("PROPUESTA", "EN_PRUEBAS"), ("EN_PRUEBAS", "APROBADA")]


# ---------------------------------------------------------------------------
# Pruebas de regresión de skills
# ---------------------------------------------------------------------------


def test_pruebas_de_regresion_declaran_casos_historicos() -> None:
    p = _propuesta()
    r = ejecutar_pruebas_regresion(p, casos=_casos_ok())
    assert r["n_casos"] == 2
    assert r["n_casos_regresion"] == 2
    assert r["n_regresion_aprobados"] == 2
    assert r["veredicto"] == "PASA"


def test_sin_casos_la_skill_no_se_declara_mejor() -> None:
    """Una skill no mejora por no tener pruebas: se declara SIN_CASOS."""
    p = _propuesta()
    r = ejecutar_pruebas_regresion(p, casos=[])
    assert r["veredicto"] == "SIN_CASOS"
    assert r["n_casos"] == 0


def test_pruebas_fallidas_se_publican_no_se_ocultan() -> None:
    p = _propuesta()
    r = ejecutar_pruebas_regresion(p, casos=[
        {"nombre": "ok", "esperado": 1, "evaluar": lambda: 1},
        {"nombre": "falla", "esperado": 1, "evaluar": lambda: 2},
    ])
    assert r["n_fallidos"] == 1
    assert r["veredicto"] == "NO_CUMPLE"
    fallidos = [c for c in r["casos"] if not c["aprobado"]]
    assert len(fallidos) == 1
    assert fallidos[0]["obtenido"] == 2


# ---------------------------------------------------------------------------
# Persistencia e historia
# ---------------------------------------------------------------------------


def test_persistir_no_sobrescribe_lecciones_anteriores(tmp_path: Path) -> None:
    """Reescribir la historia de rondas anteriores está prohibido."""
    destino = tmp_path / "lecciones.json"
    catalogo = lecciones_r01_r06()
    r1 = persistir_lecciones(destino, catalogo[:5])
    assert r1["n_lecciones_totales"] == 5
    r2 = persistir_lecciones(destino, catalogo)
    assert r2["n_lecciones_totales"] == len(catalogo)
    assert r2["n_preservadas"] == 5
    assert r2["n_nuevas"] == len(catalogo) - 5
    recargadas = cargar_lecciones_desde_json(destino)
    ids = {le.leccion_id for le in recargadas}
    assert {le.leccion_id for le in catalogo[:5]} <= ids


def test_lecciones_cargadas_conservan_su_evidencia(tmp_path: Path) -> None:
    destino = tmp_path / "lecciones.json"
    persistir_lecciones(destino, lecciones_r01_r06())
    recargadas = cargar_lecciones_desde_json(destino)
    assert recargadas, "no se recargó ninguna lección"
    for le in recargadas:
        assert le.evidencia, f"{le.leccion_id} perdió su evidencia"
        assert le.skills_afectadas, f"{le.leccion_id} perdió sus skills"


# ---------------------------------------------------------------------------
# Contradicciones
# ---------------------------------------------------------------------------


def test_se_detectan_dos_propuestas_que_aspiran_a_la_misma_version() -> None:
    a = _propuesta("PM-A")
    b = _propuesta("PM-B")
    conts = detectar_contradicciones([a, b])
    assert any(c["tipo"] == "VERSION_DUPLICADA" for c in conts)


def test_propuestas_sobre_skills_distintas_no_contradicen() -> None:
    a = _propuesta("PM-A")
    b = _propuesta("PM-B")
    b.skill_afectada = "estadistica-bootstrap"
    conts = detectar_contradicciones([a, b])
    assert conts == []


# ---------------------------------------------------------------------------
# Publicación
# ---------------------------------------------------------------------------


def test_no_se_publica_lo_que_no_esta_aprobado(tmp_path: Path) -> None:
    p = _propuesta()
    r = publicar(p, directorio_skills=tmp_path)
    assert r["publicada"] is False
    assert p.estado != "APROBADA"


def test_publicar_no_modifica_la_skill_canonica(tmp_path: Path) -> None:
    """El motor escribe la ficha de versión; la skill canónica exige autorización."""
    p = _propuesta(critica=True)
    transicionar(p, "EN_PRUEBAS")
    p.resultado_pruebas = ejecutar_pruebas_regresion(p, casos=_casos_ok())
    p.resultado_auditoria = auditar_propuesta(p, refutaciones=[])
    promover(p, aprobacion_investigador={"investigador": "director"})

    changelog = tmp_path / "CHANGELOG.md"
    r = publicar(p, directorio_skills=tmp_path, changelog=changelog)
    assert r["publicada"] is True
    assert r["skill_canonica_modificada"] is False
    assert Path(r["ficha"]).exists()
    assert changelog.exists()
    texto = changelog.read_text(encoding="utf-8")
    assert p.skill_afectada in texto
    assert p.version_propuesta in texto


# ---------------------------------------------------------------------------
# Inventario real
# ---------------------------------------------------------------------------


def test_inventario_lee_skills_reales_del_repositorio() -> None:
    """El inventario no inventa rutas: recorre el disco."""
    raiz = PLATAFORMA.parent
    inventario = inventariar_skills(raiz)
    assert len(inventario) >= 5, "no se encontraron skills reales"
    nombres = {s.skill for s in inventario}
    assert "discernimiento-institucional-recursivo" in nombres
    for s in inventario:
        assert Path(raiz / s.ubicacion).exists(), f"ruta inexistente: {s.ubicacion}"
        assert s.version, f"{s.skill} sin versión declarada"


# ---------------------------------------------------------------------------
# Informe de evolución
# ---------------------------------------------------------------------------


def test_informe_de_evolucion_declara_la_advertencia_de_hitl() -> None:
    lecciones = lecciones_r01_r06()
    inf = informe_evolucion(
        ronda="R06", lecciones=lecciones,
        propuestas=[_propuesta(critica=True)],
        inventario=inventariar_skills(PLATAFORMA.parent),
    )
    assert inf["ronda"] == "R06"
    assert inf["n_lecciones"] == len(lecciones)
    assert len(inf["ciclos_ejecutados"]) == 8
    assert "investigador" in inf["advertencia"]
    assert "PM-T" in inf["propuestas_que_requieren_hitl"]


def test_las_diez_familias_estan_declaradas() -> None:
    assert len(FAMILIAS) == 10
    v = verificar_catalogo()
    assert set(v["familias_declaradas"]) == set(v["familias_cubiertas"])
