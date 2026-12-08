"""Verificación de la plataforma servida por HTTP real.

A diferencia de las pruebas con ``TestClient``, este script habla con un proceso
uvicorn real por red. Es la comprobación de que la aplicación **efectivamente
se despliega y funciona**, no sólo de que las funciones son correctas.
"""

from __future__ import annotations

import json
import sys
import urllib.error
import urllib.request

BASE = sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8077"

#: Sufijo único por ejecución.
#:
#: La verificación corre contra una base de datos persistente, de modo que los
#: identificadores fijos chocarían en la segunda corrida. El sufijo se deriva
#: del instante **y** de un componente aleatorio: con sólo el instante, dos
#: ejecuciones simultáneas producen el mismo sufijo y ambas fallan al crear el
#: proyecto. Ese fallo es del script, no de la plataforma.
import time as _time  # noqa: E402
import uuid as _uuid  # noqa: E402

SUFIJO = f"{_time.strftime('%H%M%S')}-{_uuid.uuid4().hex[:6]}"
RESULTADOS: list[tuple[str, bool, str]] = []


def pedir(ruta: str, metodo: str = "GET", cuerpo: dict | None = None):
    """Petición HTTP que respeta el tipo de contenido de la respuesta.

    No todo lo que sirve la aplicación es JSON: la raíz devuelve HTML y los
    estáticos devuelven JavaScript y CSS. Forzar el análisis como JSON rompería
    la verificación de la interfaz, que es justamente lo que se quiere
    comprobar.
    """
    datos = json.dumps(cuerpo).encode("utf-8") if cuerpo is not None else None
    req = urllib.request.Request(
        BASE + ruta, data=datos, method=metodo,
        headers={
            "Content-Type": "application/json",
            "Accept": "application/json, text/html, */*",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            tipo = r.headers.get("Content-Type", "")
            texto = r.read().decode("utf-8", errors="replace")
            if "json" in tipo and texto:
                return r.status, json.loads(texto)
            return r.status, texto
    except urllib.error.HTTPError as e:
        texto = e.read().decode("utf-8", errors="replace")
        try:
            return e.code, json.loads(texto)
        except Exception:  # noqa: BLE001
            return e.code, texto


def paso(nombre: str, ok: bool, detalle: str = "") -> None:
    RESULTADOS.append((nombre, ok, detalle))
    print(f"[{'OK  ' if ok else 'FALLA'}] {nombre}" + (f" — {detalle}" if detalle else ""))


def main() -> int:
    print("=" * 74)
    print(f"VERIFICACIÓN POR HTTP REAL — {BASE}")
    print("=" * 74)

    codigo, salud = pedir("/api/salud")
    paso("La aplicación responde por red", codigo == 200 and salud["estado"] == "operativa",
         f"HTTP {codigo} · v{salud.get('version')}")

    codigo, html = pedir("/")
    paso("Sirve la interfaz web operativa",
         codigo == 200 and "Plataforma de Validación Experimental" in str(html),
         f"HTTP {codigo} · {len(str(html))} caracteres")

    codigo, js = pedir("/estaticos/app.js")
    paso("Sirve el JavaScript de la interfaz", codigo == 200,
         f"HTTP {codigo} · {len(str(js))} caracteres")

    codigo, hoja = pedir("/estaticos/estilos.css")
    paso("Sirve la hoja de estilos", codigo == 200, f"HTTP {codigo}")

    codigo, _ = pedir("/api/proyectos", "POST", {
        "proyecto_id": f"HTTP-VERIF-{SUFIJO}", "nombre": "Verificación por red",
        "modo_datos": "SYNTHETIC_ONLY",
    })
    paso("Crea un proyecto por red", codigo == 200, f"HTTP {codigo}")

    codigo, _ = pedir("/api/experimentos", "POST", {
        "experimento_id": f"HTTP-E1-{SUFIJO}", "proyecto_id": f"HTTP-VERIF-{SUFIJO}",
        "nombre": "Experimento por red", "objetivo": "Verificar el despliegue",
        "claves_bloqueo": ["asignatura", "docente"],
    })
    paso("Crea un experimento por red", codigo == 200, f"HTTP {codigo}")

    codigo, _ = pedir(f"/api/experimentos/HTTP-E1-{SUFIJO}/diseno", "POST",
                      {"unidad_analisis": "UNIDAD_OFERTA_ACADEMICA"})
    paso("Registra la unidad de análisis", codigo == 200, f"HTTP {codigo}")

    codigo, flujos = pedir(f"/api/proyectos/HTTP-VERIF-{SUFIJO}/flujos/sembrar", "POST", {})
    paso("Siembra los flujos iniciales",
         codigo == 200 and flujos.get("n_creados") == 4,
         f"HTTP {codigo} · {flujos.get('n_creados')} flujos")

    codigo, unidades = pedir(f"/api/experimentos/HTTP-E1-{SUFIJO}/unidades/sinteticas", "POST", {
        "n_unidades": 600, "unidades_por_asignatura": 10, "semilla": 20260103,
    })
    vg = (unidades.get("metricas_generacion") or {}).get("verificacion_generacion", {})
    paso("Genera el banco sintético", codigo == 200,
         f"HTTP {codigo} · n={unidades.get('n_unidades')} · "
         f"independencia={vg.get('cumple_independencia')}")

    codigo, partes = pedir(f"/api/experimentos/HTTP-E1-{SUFIJO}/particiones", "POST", {
        "claves_bloqueo": ["asignatura", "docente"], "semilla": 20260103,
    })
    m = partes.get("metricas", {})
    paso("Construye particiones sin fuga",
         codigo == 200 and m.get("peor_contaminacion", {}).get("fraccion_maxima") == 0.0,
         f"HTTP {codigo} · componentes={m.get('n_componentes')}")

    codigo, adv = pedir(f"/api/experimentos/HTTP-E1-{SUFIJO}/adversarial/informe")
    paso("Ejecuta el informe adversarial",
         codigo == 200 and adv.get("congelacion_permitida") is True,
         f"HTTP {codigo} · veredicto={adv.get('veredicto')}")

    runs = {}
    for modalidad in ("AGENTICO", "HUMANO", "HIBRIDO"):
        codigo, r = pedir(f"/api/experimentos/HTTP-E1-{SUFIJO}/ejecutar", "POST", {
            "modalidad": modalidad,
            "particiones": ["TRAIN", "VALIDATION", "TEST", "TEST_CIEGO"],
        })
        runs[modalidad] = r.get("run_id")
    paso("Ejecuta tres modalidades por red",
         all(runs.values()), f"predicciones={r.get('n_predicciones')}")

    codigo, congel = pedir(
        f"/api/experimentos/HTTP-E1-{SUFIJO}/congelar?run_id={runs['AGENTICO']}", "POST", {})
    paso("Congela las predicciones",
         codigo == 200 and congel.get("n_predicciones", 0) > 0,
         f"HTTP {codigo} · hash={str(congel.get('hash_manifiesto'))[:16]}…")

    codigo, corp = pedir("/api/estadistica/corp", "POST", {
        "experimento_id": f"HTTP-E1-{SUFIJO}", "particion": "TEST", "flujo": "AGENTICO",
        "n_replicas_bootstrap": 400,
    })
    mm = corp.get("metricas", {})
    paso("Calcula métricas CORP por red",
         codigo == 200 and mm.get("auc_roc", {}).get("valor") is not None,
         f"AUC={mm.get('auc_roc', {}).get('valor')} · "
         f"ECE={mm.get('ece', {}).get('valor')} · "
         f"cobertura={mm.get('auc_roc', {}).get('cobertura', {}).get('cobertura')}")

    codigo, comp = pedir("/api/estadistica/comparar-flujos", "POST", {
        "experimento_id": f"HTTP-E1-{SUFIJO}", "flujo_a": "AGENTICO", "flujo_b": "HUMANO",
        "n_replicas": 400,
    })
    paso("Compara flujos por red",
         codigo == 200 and comp.get("comparable") is True,
         f"n_comunes={comp.get('n_comunes')}")

    codigo, priv = pedir("/api/privacidad/verificar", "POST", {
        "filas": [{"nombre_estudiante": "MARIA ALEJANDRA GALVIS CASTRO",
                   "numero_documento": "1013259111"}],
        "clasificacion": {"nombre_estudiante": "personal",
                          "numero_documento": "personal"},
    })
    paso("La compuerta de privacidad bloquea PII por red",
         codigo == 200 and priv.get("permitido") is False,
         f"hallazgos={priv.get('n_hallazgos')}")

    codigo, aud = pedir("/api/auditoria/verificar")
    paso("La cadena de auditoría es íntegra",
         codigo == 200 and aud.get("cadena_integra") is True,
         f"n_eventos={aud.get('n_eventos')}")

    codigo, tesis = pedir(f"/api/tesis/HTTP-E1-{SUFIJO}/construir", "POST", {})
    paso("Construye el documento de tesis por red",
         codigo == 200 and tesis.get("estado_titulo") == "PROVISIONAL",
         f"secciones={len(tesis.get('secciones', {}))}")

    codigo, trans = pedir(f"/api/experimentos/HTTP-E1-{SUFIJO}/transicion", "POST",
                          {"destino": "CERRADO"})
    paso("El sistema bloquea el cierre con condiciones incumplidas",
         trans.get("permitida") is False,
         f"permitida={trans.get('permitida')}")

    print()
    print("=" * 74)
    fallos = [r for r in RESULTADOS if not r[1]]
    print(f"RESULTADO: {len(RESULTADOS) - len(fallos)}/{len(RESULTADOS)} "
          f"verificaciones correctas por HTTP real")
    for nombre, _, detalle in fallos:
        print(f"  - {nombre} ({detalle})")
    print("=" * 74)
    return 0 if not fallos else 1


if __name__ == "__main__":
    raise SystemExit(main())
