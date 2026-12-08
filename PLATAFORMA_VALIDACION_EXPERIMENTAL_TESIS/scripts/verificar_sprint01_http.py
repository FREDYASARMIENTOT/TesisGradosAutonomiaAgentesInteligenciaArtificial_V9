"""Verificación HTTP del Sprint 01 contra el servicio en marcha.

No basta con recibir HTTP 200: cada comprobación exige **contenido coherente** y lo
contrasta con el artefacto de origen cuando aplica. Un endpoint que responde 200 sin datos
útiles cuenta como fallo.

Uso::

    python scripts/verificar_sprint01_http.py http://127.0.0.1:8077
"""

from __future__ import annotations

import json
import sys
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
if str(RAIZ) not in sys.path:
    sys.path.insert(0, str(RAIZ))

BASE = sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8077"

resultados: list[dict[str, object]] = []


def pedir(ruta: str, texto: bool = False):
    with urllib.request.urlopen(BASE + ruta, timeout=180) as respuesta:
        cuerpo = respuesta.read()
        return respuesta.status, (cuerpo.decode("utf-8", "replace") if texto
                                  else json.loads(cuerpo.decode("utf-8")))


def comprobar(nombre: str, ruta: str, verificacion, texto: bool = False) -> None:
    """Ejecuta una comprobación y registra el resultado con su evidencia."""
    try:
        estado, datos = pedir(ruta, texto=texto)
    except urllib.error.HTTPError as exc:
        resultados.append({
            "prueba": nombre, "ruta": ruta, "estado": "FALLA",
            "evidencia": f"HTTP {exc.code}: {exc.read()[:200]!r}",
        })
        return
    except Exception as exc:  # noqa: BLE001
        resultados.append({
            "prueba": nombre, "ruta": ruta, "estado": "FALLA",
            "evidencia": f"{type(exc).__name__}: {exc}",
        })
        return

    if estado != 200:
        resultados.append({
            "prueba": nombre, "ruta": ruta, "estado": "FALLA",
            "evidencia": f"HTTP {estado}",
        })
        return

    try:
        ok, evidencia = verificacion(datos)
    except Exception as exc:  # noqa: BLE001
        ok, evidencia = False, f"error al verificar: {type(exc).__name__}: {exc}"

    resultados.append({
        "prueba": nombre, "ruta": ruta,
        "estado": "PASA" if ok else "FALLA",
        "evidencia": evidencia,
    })


# --- Verificaciones ---------------------------------------------------------

comprobar(
    "Página principal sirve las vistas del experimento", "/",
    lambda h: (
        'id="vista-experimentos"' in h and 'id="vista-r03"' in h
        and 'id="panel-corp"' in h and 'data-vista="r03"' in h,
        "contiene vista-experimentos, vista-r03, panel-corp y data-vista=r03",
    ),
    texto=True,
)

comprobar(
    "Health del backend con contenido", "/api/salud",
    lambda d: (
        d.get("estado") == "operativa" and bool(d.get("version")),
        f"estado={d.get('estado')} version={d.get('version')} bd={d.get('base_datos')}",
    ),
)

comprobar(
    "Estado del sistema con datos experimentales", "/api/sistema/estado",
    lambda d: (
        d.get("backend") == "operativo" and "datos_experimentales" in d
        and d["datos_experimentales"].get("disponible") is True,
        f"backend={d.get('backend')} datos.disponible="
        f"{d['datos_experimentales'].get('disponible')} "
        f"esquema_al_dia={d.get('esquema_al_dia')}",
    ),
)

comprobar(
    "Endpoint de experimentos lista R03 2026-1E", "/api/experimentos/disponibles",
    lambda d: (
        len(d.get("experimentos", [])) == 1
        and d["experimentos"][0]["periodo"] == "2026-1E"
        and d["experimentos"][0]["origen"] == "DEMO_SINTETICA_CONTROLADA",
        f"{len(d.get('experimentos', []))} disponible(s) · periodo="
        f"{d['experimentos'][0]['periodo']} · descartados="
        f"{len(d.get('candidatos_descartados', []))}",
    ),
)

comprobar(
    "Estado de R03 identifica el experimento", "/api/r03/estado",
    lambda d: (
        d.get("disponible") is True and d.get("identidad_confirmada") is True
        and d.get("periodo") == "2026-1E" and d.get("modo") == "SOLO_LECTURA",
        f"disponible={d.get('disponible')} identidad={d.get('identidad_confirmada')} "
        f"periodo={d.get('periodo')} verificacion={d.get('nivel_verificacion')}",
    ),
)

comprobar(
    "Panel de R03 con particiones y métricas", "/api/r03/panel",
    lambda d: (
        len(d.get("particiones", [])) == 3
        and len(d.get("metricas_por_particion", [])) == 3
        and d.get("unidades_evaluadas") == 1065
        and d.get("origen_unidades_evaluadas"),
        f"{len(d.get('particiones', []))} particiones · "
        f"{len(d.get('metricas_por_particion', []))} métricas · "
        f"unidades={d.get('unidades_evaluadas')}",
    ),
)

comprobar(
    "El panel declara que test_ciego es subconjunto de test", "/api/r03/particiones",
    lambda d: (
        any(p["nombre"] == "test_ciego" and p.get("subconjunto_de") == "test"
            for p in d.get("particiones", [])),
        "test_ciego.subconjunto_de=test",
    ),
)

comprobar(
    "Métricas con intervalos de confianza", "/api/r03/metricas",
    lambda d: (
        any(i["nombre"] == "auc" and i.get("ic_wilson") for i in d.get("intervalos", []))
        and any(i["nombre"] == "sensibilidad" and i.get("ic_wilson")
                for i in d.get("intervalos", [])),
        f"{len(d.get('intervalos', []))} intervalos declarados",
    ),
)

comprobar(
    "CORP publica la curva coherente y descarta las incoherentes", "/api/r03/corp",
    lambda d: (
        any(c["disponible"] for c in d.get("curvas", []))
        and all(
            sum(p.get("n_bloque") or 0 for p in c["puntos"])
            == d["particiones"].get(c["particion"])
            for c in d.get("curvas", []) if c["disponible"]
        )
        and len(d.get("curvas_descartadas", [])) >= 1
        and d.get("cobertura_no_clasificables") == 263,
        f"{sum(1 for c in d.get('curvas', []) if c['disponible'])} curva(s) publicada(s), "
        f"{len(d.get('curvas_descartadas', []))} descartada(s), "
        f"cobertura_no_clasificables={d.get('cobertura_no_clasificables')}",
    ),
)

comprobar(
    "CORP declara la definición binaria completa", "/api/r03/corp",
    lambda d: (
        d.get("definicion_binaria")
        and d["definicion_binaria"]["positivo"]
        and d["definicion_binaria"]["negativo"]
        and d["definicion_binaria"]["no_clasificables"],
        "positivo/negativo/no_clasificables declarados",
    ),
)

comprobar(
    "CORP compara antes y después de calibrar", "/api/r03/corp",
    lambda d: (
        all(
            c["ece_antes"] > c["ece_despues"]
            for c in d.get("comparacion_antes_despues", [])
            if c.get("ece_antes") is not None and c.get("ece_despues") is not None
        ),
        f"{len(d.get('comparacion_antes_despues', []))} particiones con ECE antes > después",
    ),
)

comprobar(
    "Manifiesto publica los hashes declarados", "/api/r03/manifiesto",
    lambda d: (
        len(d.get("hashes", {})) >= 70
        and d.get("manifiesto", {}).get("simulation_run_id")
        == "SPRINT_03_SIMULACION_CORP_2026-1E_R02",
        f"{len(d.get('hashes', {}))} hashes · "
        f"id={d.get('manifiesto', {}).get('simulation_run_id')}",
    ),
)

comprobar(
    "Integridad verifica el árbol completo por omisión", "/api/r03/integridad",
    lambda d: (
        d.get("profundo") is True and d.get("es_completa") is True
        and d["integridad"]["verificados"] >= 70
        and d["integridad"]["no_verificados"] == [],
        f"verificados={d['integridad']['verificados']} de "
        f"{d['integridad']['total_declarados']} · alterados="
        f"{len(d['integridad']['alterados'])} · no_reproducibles="
        f"{len(d['integridad']['no_reproducibles'])}",
    ),
)

comprobar(
    "Integridad parcial no afirma integridad global",
    "/api/r03/integridad?profundo=false",
    lambda d: (
        d.get("es_completa") is False and d.get("intacto_global") is None
        and len(d["integridad"]["no_verificados"]) > 50,
        f"es_completa={d.get('es_completa')} intacto_global={d.get('intacto_global')} "
        f"no_verificados={len(d['integridad']['no_verificados'])}",
    ),
)

comprobar(
    "Trazabilidad con inventario completo", "/api/r03/trazabilidad",
    lambda d: (
        len(d.get("inventario", [])) == 77
        and d.get("solo_lectura") is True
        and d.get("resumen_inventario", {}).get("esenciales_presentes") == 3
        and len(d.get("limitaciones", [])) >= 5,
        f"{len(d.get('inventario', []))} artefactos · "
        f"esenciales={d.get('resumen_inventario', {}).get('esenciales_presentes')}/"
        f"{d.get('resumen_inventario', {}).get('esenciales_requeridos')} · "
        f"{len(d.get('limitaciones', []))} limitaciones",
    ),
)

comprobar(
    "Inventario con uso y limitaciones por artefacto", "/api/r03/inventario",
    lambda d: (
        len(d.get("artefactos", [])) == 77
        and all(a.get("uso") and a.get("limitaciones") for a in d["artefactos"]),
        f"{len(d.get('artefactos', []))} artefactos, todos con uso y limitaciones",
    ),
)

comprobar(
    "Toda métrica declara su artefacto de origen", "/api/r03/panel",
    # Se accede al diccionario correcto: `metricas_por_particion` es una lista de objetos
    # (cada uno con `artefacto_origen`), mientras `procedencia` es la lista de bloques
    # verificados. La primera versión de esta comprobación iteraba sobre el campo
    # equivocado y fallaba con un AttributeError propio de la comprobación, no de la
    # aplicación: un falso positivo del verificador.
    lambda d: (
        all(m.get("artefacto_origen") for m in d.get("metricas_por_particion", []))
        and all(p.get("artefacto") for p in d.get("procedencia", [])),
        f"{len(d.get('metricas_por_particion', []))} métricas y "
        f"{len(d.get('procedencia', []))} bloques, todos con artefacto de origen",
    ),
)

comprobar(
    "La leyenda sintética se propaga en las respuestas", "/api/r03/panel",
    lambda d: (
        "SINTÉTICA" in (d.get("leyenda_obligatoria") or "")
        and "NO REPRESENTA VALIDACIÓN HUMANA REAL" in (d.get("leyenda_obligatoria") or ""),
        d.get("leyenda_obligatoria", "")[:80],
    ),
)

comprobar(
    "Recursos estáticos del módulo servidos", "/estaticos/app_r03.js",
    lambda t: (
        len(t) > 20000 and "dibujarCurva" in t and "curvas_descartadas" in t,
        f"{len(t)} bytes",
    ),
    texto=True,
)

comprobar(
    "Estilos del sprint servidos", "/estaticos/estilos.css",
    lambda t: ("panel-interno" in t and "no-disponible" in t, f"{len(t)} bytes"),
    texto=True,
)


# --- Informe -----------------------------------------------------------------

pasadas = sum(1 for r in resultados if r["estado"] == "PASA")
fallidas = len(resultados) - pasadas

print("=" * 78)
print(f"VERIFICACIÓN HTTP DEL SPRINT 01 — {BASE}")
print("=" * 78)
for r in resultados:
    marca = "PASA " if r["estado"] == "PASA" else "FALLA"
    print(f"{marca} {r['prueba']}")
    print(f"       {r['ruta']}")
    print(f"       {r['evidencia']}")
print("=" * 78)
print(f"RESULTADO: {pasadas} PASA · {fallidas} FALLA · {len(resultados)} comprobaciones")
print("=" * 78)

salida = RAIZ / "artifacts" / "audit" / "verificacion_sprint01_http.json"
salida.parent.mkdir(parents=True, exist_ok=True)
salida.write_text(
    json.dumps(
        {
            "documento": "VERIFICACION_SPRINT01_HTTP",
            "base": BASE,
            "ts_utc": datetime.now(timezone.utc).isoformat(),
            "total": len(resultados),
            "pasadas": pasadas,
            "fallidas": fallidas,
            "resultados": resultados,
        },
        ensure_ascii=False, indent=2,
    ),
    encoding="utf-8",
)
print(f"Evidencia: {salida}")

raise SystemExit(1 if fallidas else 0)
