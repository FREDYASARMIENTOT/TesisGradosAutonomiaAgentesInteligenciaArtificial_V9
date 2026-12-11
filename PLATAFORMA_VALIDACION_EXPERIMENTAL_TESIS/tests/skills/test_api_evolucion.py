"""Pruebas de integración de la API de evolución metodológica (Sprint 04).

Verifican que las rutas responden, que la información proviene de artefactos
reales y que el frontend declara lo ausente en lugar de rellenarlo.
"""

from __future__ import annotations

import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

PLATAFORMA = Path(__file__).resolve().parents[1]
if str(PLATAFORMA) not in sys.path:
    sys.path.insert(0, str(PLATAFORMA))


@pytest.fixture(scope="module")
def cliente():
    from app.backend.main import app

    return TestClient(app)


# ---------------------------------------------------------------------------
# Rutas
# ---------------------------------------------------------------------------


def test_ruta_skills_responde(cliente: TestClient) -> None:
    r = cliente.get("/api/evolucion/skills")
    assert r.status_code == 200, r.text
    d = r.json()
    assert d["n_skills"] >= 5, "no se encontraron skills reales"
    for s in d["skills"]:
        assert s["skill"], "skill sin identificador"
        assert s["ubicacion"], f"{s['skill']} sin ubicación"
        assert s["version"], f"{s['skill']} sin versión"


def test_ruta_lecciones_responde(cliente: TestClient) -> None:
    r = cliente.get("/api/evolucion/lecciones")
    assert r.status_code == 200
    d = r.json()
    assert d["n_lecciones"] >= 20
    for le in d["lecciones"]:
        assert le["evidencia"], f"{le['leccion_id']} sin evidencia"
        assert le["clasificacion"] in d["clasificaciones_validas"]


def test_ruta_rondas_responde(cliente: TestClient) -> None:
    r = cliente.get("/api/evolucion/rondas")
    assert r.status_code == 200
    d = r.json()
    assert d["n_rondas"] >= 6
    orden = d["orden_cronologico"]
    assert orden == sorted(orden), "las rondas no están en orden cronológico"
    assert "R06" in orden


def test_ruta_propuestas_responde(cliente: TestClient) -> None:
    r = cliente.get("/api/evolucion/propuestas")
    assert r.status_code == 200
    d = r.json()
    assert "propuestas" in d
    assert "PROPUESTA" in d["estados_validos"]


def test_ruta_informe_responde(cliente: TestClient) -> None:
    r = cliente.get("/api/evolucion/informe")
    assert r.status_code == 200
    d = r.json()
    assert len(d["ciclos_ejecutados"]) == 8
    assert "investigador" in d["advertencia"]


def test_ruta_panel_consolida_todo(cliente: TestClient) -> None:
    r = cliente.get("/api/evolucion/panel")
    assert r.status_code == 200
    d = r.json()
    for clave in ("skills", "lecciones", "rondas", "propuestas", "informe"):
        assert clave in d, f"el panel no incluye {clave}"
    assert d["skills"]["n_skills"] >= 5
    assert d["lecciones"]["n_lecciones"] >= 20
    assert d["rondas"]["n_rondas"] >= 6


def test_sembrar_lecciones_conserva_la_historia(cliente: TestClient) -> None:
    r1 = cliente.post("/api/evolucion/sembrar-lecciones")
    assert r1.status_code == 200
    d1 = r1.json()
    r2 = cliente.post("/api/evolucion/sembrar-lecciones")
    assert r2.status_code == 200
    d2 = r2.json()
    # La segunda siembra no debe perder lecciones ni duplicarlas.
    assert d2["n_lecciones_totales"] == d1["n_lecciones_totales"]
    assert d2["n_nuevas"] == 0
    assert d2["n_preservadas"] == d2["n_lecciones_totales"]


def test_cierre_de_ronda_exige_el_parametro(cliente: TestClient) -> None:
    r = cliente.post("/api/evolucion/cierre-ronda")
    assert r.status_code == 422, "debe exigir el parámetro ronda"


def test_cierre_de_ronda_ejecuta_los_pasos(cliente: TestClient) -> None:
    r = cliente.post("/api/evolucion/cierre-ronda", params={"ronda": "R06"})
    assert r.status_code == 200
    d = r.json()
    pasos = [p["paso"] for p in d["pasos"]]
    assert "CAPTURAR_Y_CLASIFICAR" in pasos
    assert "INVENTARIAR_SKILLS" in pasos
    assert "VERIFICAR_CATALOGO" in pasos
    assert d["propuestas_generadas"] == 0, (
        "el cierre no debe promover ni generar propuestas automáticamente"
    )


# ---------------------------------------------------------------------------
# Contrato con el frontend
# ---------------------------------------------------------------------------


def test_la_vista_de_evolucion_existe_en_el_html(cliente: TestClient) -> None:
    r = cliente.get("/")
    assert r.status_code == 200
    html = r.text
    assert 'id="vista-evolucion"' in html, "falta la sección de evolución"
    assert 'data-vista="evolucion"' in html, "falta el botón de menú"
    assert "app_evolucion.js" in html, "falta el script de la vista"
    for panel in ("evSkills", "evRondas", "evLecciones", "evComparador",
                  "evCiclo"):
        assert f'id="{panel}"' in html, f"falta el panel {panel}"


def test_el_script_de_evolucion_se_sirve(cliente: TestClient) -> None:
    r = cliente.get("/estaticos/app_evolucion.js")
    assert r.status_code == 200
    js = r.text
    # Debe consumir la API de evolución y no introducir datos de demostración.
    assert "/api/evolucion/panel" in js
    assert "/api/evolucion/sembrar-lecciones" in js
    assert "no disponible" in js, "debe declarar lo ausente"
    # No debe redefinir utilidades de app.js.
    for utilidad in ("function pedir", "function esc", "function mostrarError"):
        assert utilidad not in js, f"redefine {utilidad}"


def test_el_css_de_evolucion_se_sirve(cliente: TestClient) -> None:
    r = cliente.get("/estaticos/estilos.css")
    assert r.status_code == 200
    css = r.text
    for clase in (".bloque", ".linea-tiempo", ".ciclo-paso", ".filtro",
                  "table.tabla"):
        assert clase in css, f"falta el estilo {clase}"


# ---------------------------------------------------------------------------
# Invariantes de contenido
# ---------------------------------------------------------------------------


def test_las_rutas_previas_siguen_funcionando(cliente: TestClient) -> None:
    """Las rutas de evolución son aditivas: no rompen las existentes."""
    for ruta in ("/api/salud", "/api/panel", "/api/experimentos/disponibles"):
        r = cliente.get(ruta)
        assert r.status_code == 200, f"{ruta} devolvió {r.status_code}"


def test_el_panel_no_sirve_datos_de_demostracion(cliente: TestClient) -> None:
    """Todo dato del panel debe proceder de artefactos reales."""
    d = cliente.get("/api/evolucion/panel").json()
    assert d["fuente"], "el panel no declara su fuente"

    # La raíz del repositorio se localiza por evidencia, no por suposición: es el
    # directorio que contiene `.agents/skills`, que es donde el servicio dice haber
    # recorrido el disco.
    candidatas = [PLATAFORMA, PLATAFORMA.parent, PLATAFORMA.parent.parent]
    raiz = next(
        (c for c in candidatas if (c / ".agents" / "skills").exists()), None
    )
    assert raiz is not None, (
        "no se localizó el directorio real de skills en ninguna de las raíces "
        f"candidatas: {[str(c) for c in candidatas]}"
    )

    for s in d["skills"]["skills"]:
        ruta = raiz / s["ubicacion"]
        assert ruta.exists(), (
            f"la skill {s['skill']} declara una ruta inexistente: {ruta}"
        )
        assert ruta.is_file(), f"{s['skill']} apunta a un directorio, no a SKILL.md"
