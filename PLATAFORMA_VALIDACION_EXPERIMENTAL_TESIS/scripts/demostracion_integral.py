"""Demostración integral de extremo a extremo (Fase 9).

Recorre el flujo completo exigido por los criterios de aceptación globales
(sección 11): crear proyecto y experimento, generar contenido sintético,
construir flujos, particionar con verificación de fuga, ejecutar, congelar,
calcular métricas CORP, ejecutar controles adversariales, comparar flujos y
construir el documento de tesis.

Se ejecuta contra la aplicación real mediante ``TestClient``, de modo que lo que
se prueba es exactamente lo que se sirve por HTTP.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ))

from app.backend.database import crear_esquema, crear_motor  # noqa: E402

PASOS: list[tuple[str, bool, str]] = []


def paso(nombre: str, ok: bool, detalle: str = "") -> None:
    PASOS.append((nombre, ok, detalle))
    marca = "OK  " if ok else "FALLA"
    print(f"[{marca}] {nombre}" + (f" — {detalle}" if detalle else ""))


def main() -> int:
    import os
    import tempfile

    # Base de datos temporal para que la demostración sea reproducible y no
    # contamine los datos de trabajo.
    #
    # IMPORTANTE: la variable de entorno debe fijarse ANTES de que el módulo
    # `app.backend.main` se importe, porque ese módulo crea el motor a nivel de
    # módulo. Si ya estaba importado, se recarga y se descarta la sesión previa.
    tmp = Path(tempfile.mkdtemp(prefix="plataforma_demo_"))
    ruta_bd = tmp / "demo.db"
    os.environ["PLATAFORMA_BD"] = str(ruta_bd)

    import importlib

    for nombre in ("app.backend.database", "app.backend.db_models",
                   "app.backend.main"):
        if nombre in sys.modules:
            del sys.modules[nombre]
    from app.backend import database  # noqa: F401

    from fastapi.testclient import TestClient
    from app.backend import main as modulo_main
    cliente = TestClient(modulo_main.app)

    print("=" * 78)
    print("DEMOSTRACIÓN INTEGRAL — PLATAFORMA DE VALIDACIÓN EXPERIMENTAL DE TESIS")
    print("=" * 78)
    print(f"Base de datos temporal: {ruta_bd}")
    print()

    # --- 1. Salud ---------------------------------------------------------
    r = cliente.get("/api/salud")
    salud = r.json()
    paso("1. La aplicación responde con base de datos limpia",
         r.status_code == 200 and salud.get("n_proyectos") == 0
         and salud.get("n_experimentos") == 0,
         f"proyectos={salud.get('n_proyectos')} "
         f"experimentos={salud.get('n_experimentos')}")

    # --- 2. Crear proyecto sin modificar código ---------------------------
    r = cliente.post("/api/proyectos", json={
        "proyecto_id": "DEMO-TESIS", "nombre": "Demostración de discernimiento",
        "descripcion": "Proyecto de demostración con datos sintéticos",
        "investigador_responsable": "Investigador principal",
        "modo_datos": "SYNTHETIC_ONLY", "autorizacion_datos_reales": False,
    })
    paso("2. Crear un proyecto sin modificar código",
         r.status_code == 200, str(r.json().get("modo_datos")))

    # --- 2b. El sistema rechaza datos reales sin autorización -------------
    r = cliente.post("/api/proyectos", json={
        "proyecto_id": "MAL", "nombre": "Intento sin autorización",
        "modo_datos": "REAL_AUTORIZADO", "autorizacion_datos_reales": False,
    })
    paso("2b. Rechaza datos reales sin autorización (REQ-01)",
         r.status_code in (400, 422), f"HTTP {r.status_code}")

    # --- 3. Crear experimento --------------------------------------------
    r = cliente.post("/api/experimentos", json={
        "experimento_id": "EXP-DEMO", "proyecto_id": "DEMO-TESIS",
        "nombre": "Comparación de flujos de discernimiento",
        "objetivo": "Comparar flujos humano, agéntico e híbrido en discriminación y calibración",
        "pregunta": "¿Un flujo agéntico produce resultados más consistentes que uno humano?",
        "estimando": "Diferencia de exactitud frente a referencia independiente",
        "claves_bloqueo": ["asignatura", "docente"],
    })
    paso("3. Crear un experimento en estado BORRADOR",
         r.status_code == 200, f"estado={r.json().get('estado')}")

    # --- 4. Puerta de aceptación: sin objetivo no avanza ------------------
    r = cliente.post("/api/experimentos", json={
        "experimento_id": "EXP-SIN-OBJ", "proyecto_id": "DEMO-TESIS",
        "nombre": "Sin objetivo",
    })
    r = cliente.post("/api/experimentos/EXP-SIN-OBJ/transicion",
                     json={"destino": "EN_CONFIGURACION"})
    paso("4. Bloquea el avance si falta el objetivo (RF-007)",
         r.status_code == 200 and not r.json()["permitida"],
         f"permitida={r.json()['permitida']}")

    # --- 5. Transición válida --------------------------------------------
    r = cliente.post("/api/experimentos/EXP-DEMO/transicion",
                     json={"destino": "EN_CONFIGURACION"})
    paso("5. Permite avanzar cuando la puerta se cumple",
         r.status_code == 200 and r.json()["permitida"],
         f"estado destino={r.json()['destino']}")

    # --- 6. Generar contenido sintético ----------------------------------
    r = cliente.post("/api/experimentos/EXP-DEMO/unidades/sinteticas", json={
        "n_unidades": 600, "unidades_por_asignatura": 10, "semilla": 20260103,
        "generar_decidible": False,
    })
    vg = r.json()["metricas_generacion"].get("verificacion_generacion", {})
    paso("6. Genera un banco sintético con referencia honesta",
         r.status_code == 200 and vg.get("cumple_independencia") is True,
         f"n={r.json()['n_unidades']} · I(clase;fen|evid)="
         f"{vg.get('I_clase_fenotipo_dado_evidencia_bits')}")

    # --- 7. El banco decidible es detectado ------------------------------
    cliente.post("/api/experimentos", json={
        "experimento_id": "EXP-MALO", "proyecto_id": "DEMO-TESIS",
        "nombre": "Banco decidible a propósito",
        "objetivo": "Verificar que el control detecta un banco inválido",
        "claves_bloqueo": ["asignatura", "docente"],
    })
    cliente.post("/api/experimentos/EXP-MALO/unidades/sinteticas", json={
        "n_unidades": 600, "unidades_por_asignatura": 10, "semilla": 20260103,
        "generar_decidible": True,
    })
    r = cliente.get("/api/experimentos/EXP-MALO/adversarial/informe")
    paso("7. Detecta y bloquea un banco decidible por construcción",
         r.status_code == 200 and r.json()["veredicto"] == "BLOQUEA",
         f"veredicto={r.json()['veredicto']}")

    # --- 8. Sembrar flujos ------------------------------------------------
    r = cliente.post("/api/proyectos/DEMO-TESIS/flujos/sembrar")
    paso("8. Construye al menos tres flujos: humano, agéntico e híbrido",
         r.status_code == 200 and r.json()["n_creados"] >= 3,
         f"n_creados={r.json().get('n_creados')}")

    # --- 9. Ceguera de evaluadores ---------------------------------------
    r = cliente.post("/api/flujos/FLUJO_A_HUMANO/ceguera",
                     json={"nodos_ciegos": ["n1", "n2"]})
    paso("9. Verifica la ceguera de los evaluadores A y B (RF-058)",
         r.status_code == 200 and r.json()["cumple"] is True,
         f"veredicto={r.json().get('veredicto')}")

    # --- 10. Particiones por componentes conectados ----------------------
    r = cliente.post("/api/experimentos/EXP-DEMO/particiones", json={
        "claves_bloqueo": ["asignatura", "docente"], "semilla": 20260103,
    })
    m = r.json()["metricas"]
    peor = m.get("peor_contaminacion", {}).get("fraccion_maxima")
    paso("10. Construye cuatro particiones sin fuga por claves de bloqueo",
         r.status_code == 200 and peor == 0.0 and len(m["por_particion"]) == 4,
         f"componentes={m['n_componentes']} · contaminación={peor}")

    # --- 11. Ejecutar flujos ---------------------------------------------
    runs = {}
    for modalidad in ("HUMANO", "AGENTICO", "HIBRIDO", "MULTIAGENTE"):
        r = cliente.post("/api/experimentos/EXP-DEMO/ejecutar", json={
            "modalidad": modalidad,
            "particiones": ["TRAIN", "VALIDATION", "TEST", "TEST_CIEGO"],
        })
        runs[modalidad] = r.json().get("run_id")
    paso("11. Ejecuta las cuatro modalidades sobre unidades comunes",
         all(runs.values()),
         f"predicciones por corrida={r.json()['n_predicciones']}")

    # --- 12. Congelar predicciones ---------------------------------------
    r = cliente.post(
        f"/api/experimentos/EXP-DEMO/congelar?run_id={runs['AGENTICO']}",
        json={})
    paso("12. Congela las predicciones antes de leer etiquetas (RF-087)",
         r.status_code == 200 and r.json()["n_predicciones"] > 0,
         f"hash={str(r.json().get('hash_manifiesto'))[:16]}…")

    # --- 13. Inmutabilidad estructural -----------------------------------
    from app.backend.database import verificar_append_only

    motor = modulo_main.motor
    checks = [verificar_append_only(motor, t)
              for t in ("evaluacion", "adjudicacion", "prediccion",
                        "evento_auditoria")]
    paso("13. Los registros críticos son append-only a nivel de motor",
         all(c["veredicto"] == "PASA" for c in checks),
         "disparadores UPDATE/DELETE activos en 4 tablas")

    # --- 14. Congelación antes de leer etiquetas -------------------------
    r = cliente.post("/api/experimentos/EXP-DEMO/leer-etiquetas", json={})
    paso("14. Registra la lectura de etiquetas después de congelar",
         r.status_code == 200 and r.json()["etiquetas_leidas"] is True)

    # --- 15. Métricas CORP -----------------------------------------------
    r = cliente.post("/api/estadistica/corp", json={
        "experimento_id": "EXP-DEMO", "particion": "TEST",
        "flujo": "AGENTICO", "n_bins": 10, "n_replicas_bootstrap": 400,
    })
    mm = r.json().get("metricas", {})
    auc = mm.get("auc_roc", {}).get("valor")
    cob = mm.get("auc_roc", {}).get("cobertura", {})
    paso("15. Calcula métricas de discriminación y calibración con cobertura",
         r.status_code == 200 and auc is not None,
         f"AUC={auc} · brier={mm.get('brier', {}).get('valor')} · "
         f"ECE={mm.get('ece', {}).get('valor')} · cobertura={cob.get('cobertura')}")

    # --- 16. La métrica binaria declara lo que excluyó -------------------
    excl = cob.get("excluidas_por_categoria", {})
    paso("16. La métrica binaria declara las categorías que excluyó (D-05)",
         "n_excluido" in cob and "cobertura" in cob,
         f"n_total={cob.get('n_total')} evaluado={cob.get('n_evaluado')} "
         f"excluido={cob.get('n_excluido')}")

    # --- 17. Bootstrap por grupos ----------------------------------------
    inc = r.json().get("incertidumbre_auc", {})
    paso("17. La incertidumbre se calcula por grupos contra la pseudorreplicación",
         inc.get("usa_bootstrap_por_grupos") is True and inc.get("intervalo"),
         f"IC={[round(v, 4) for v in (inc.get('intervalo') or [])]}")

    # --- 18. Comparación de flujos ---------------------------------------
    r = cliente.post("/api/estadistica/comparar-flujos", json={
        "experimento_id": "EXP-DEMO", "flujo_a": "AGENTICO",
        "flujo_b": "HUMANO", "particion": "TEST", "n_replicas": 400,
    })
    d = r.json().get("diferencia_accuracy", {})
    paso("18. Compara dos flujos sobre unidades comunes e informa la diferencia",
         r.status_code == 200 and r.json().get("comparable") is True,
         f"dif={d.get('diferencia_puntual')} · "
         f"IC={[round(v, 4) for v in (d.get('intervalo') or [])]}")

    # --- 19. Control negativo por permutación ----------------------------
    r = cliente.post("/api/adversarial/permutacion", json={
        "probabilidades": [round(0.05 + 0.9 * ((i * 37) % 100) / 100, 4)
                           for i in range(300)],
        "etiquetas": [1 if (i * 37) % 100 > 55 else 0 for i in range(300)],
        "n_replicas": 300, "semilla": 20260103,
    })
    paso("19. Ejecuta el control negativo por permutación de etiquetas",
         r.status_code == 200 and "auc_nulo_p95" in r.json(),
         f"AUC real={round(r.json()['auc_real'], 4)} · "
         f"p95 nulo={round(r.json()['auc_nulo_p95'], 4)} · "
         f"supera={r.json()['supera_nulo']}")

    # --- 20. Compuerta de privacidad con caso positivo -------------------
    r = cliente.post("/api/privacidad/verificar", json={
        "filas": [{"unidad_id": "U1",
                   "nombre_estudiante": "MARIA ALEJANDRA GALVIS CASTRO",
                   "numero_documento": "1013259111"}],
        "clasificacion": {"unidad_id": "identificadora",
                          "nombre_estudiante": "personal",
                          "numero_documento": "personal"},
    })
    paso("20. La compuerta de privacidad bloquea datos personales (caso positivo)",
         r.status_code == 200 and r.json()["permitido"] is False,
         f"hallazgos={r.json().get('n_hallazgos')}")

    # --- 21. Auditoría encadenada ----------------------------------------
    r = cliente.get("/api/auditoria/verificar")
    paso("21. La cadena de auditoría es íntegra y verificable",
         r.status_code == 200 and r.json()["cadena_integra"] is True,
         f"n_eventos={r.json().get('n_eventos')}")

    # --- 22. Construcción de tesis ---------------------------------------
    r = cliente.post("/api/tesis/EXP-DEMO/construir", json={})
    cuerpo = r.json()
    if r.status_code != 200 or "markdown" not in cuerpo:
        print(f"    [detalle del fallo] HTTP {r.status_code}: "
              f"{json.dumps(cuerpo, ensure_ascii=False)[:400]}")
        cuerpo = {"markdown": "", "secciones": {}, "afirmaciones_sin_soporte": [],
                  "vacios_de_evidencia": [], "estado_titulo": None}
    paso("22. Construye el documento de tesis desde el experimento",
         r.status_code == 200 and "markdown" in r.json()
         and cuerpo.get("estado_titulo") == "PROVISIONAL",
         f"título={cuerpo.get('estado_titulo')} · "
         f"secciones={len(cuerpo.get('secciones', {}))}")

    paso("23. Marca las afirmaciones sin evidencia como PENDIENTE_DE_SOPORTE",
         len(cuerpo.get("afirmaciones_sin_soporte", [])) > 0
         and "PENDIENTE_DE_SOPORTE" in cuerpo["markdown"],
         f"n_sin_soporte={len(cuerpo.get('afirmaciones_sin_soporte', []))}")

    # --- 24. No declara validación humana sin humanos --------------------
    paso("24. No declara validación humana: hay 0 evaluadores humanos reales",
         "0 evaluadores humanos reales" in cuerpo["markdown"]
         or "No existen evaluadores humanos reales" in cuerpo["markdown"],
         "limitación declarada en el documento")

    # --- 25. El sistema bloquea el avance con condiciones incumplidas ----
    r = cliente.post("/api/experimentos/EXP-DEMO/transicion",
                     json={"destino": "CERRADO"})
    paso("25. Bloquea la declaración de éxito con condiciones incumplidas",
         r.status_code in (200, 409)
         and (r.json().get("permitida") is False or "detail" in r.json()),
         f"permitida={r.json().get('permitida')}")

    # --- 26. El banco decidible no puede congelarse ----------------------
    cliente.post("/api/experimentos/EXP-MALO/particiones",
                 json={"claves_bloqueo": ["asignatura", "docente"],
                       "semilla": 20260103})
    r = cliente.post("/api/experimentos/EXP-MALO/transicion",
                     json={"destino": "EN_CONFIGURACION"})
    r2 = cliente.post("/api/experimentos/EXP-MALO/transicion",
                      json={"destino": "EN_REVISION_METODOLOGICA"})
    paso("26. Un banco con hallazgos críticos no avanza hacia la congelación",
         r2.json().get("permitida") is False,
         f"permitida={r2.json().get('permitida')}")

    # --- Resumen ----------------------------------------------------------
    print()
    print("=" * 78)
    fallos = [p for p in PASOS if not p[1]]
    print(f"RESULTADO: {len(PASOS) - len(fallos)}/{len(PASOS)} pasos correctos")
    if fallos:
        print("\nPasos con falla:")
        for nombre, _, detalle in fallos:
            print(f"  - {nombre} ({detalle})")
    print("=" * 78)

    salida = RAIZ / "artifacts" / "audit" / "resultado_demostracion.json"
    salida.parent.mkdir(parents=True, exist_ok=True)
    salida.write_text(
        json.dumps(
            {
                "pasos": [
                    {"nombre": n, "correcto": ok, "detalle": d}
                    for n, ok, d in PASOS
                ],
                "total": len(PASOS),
                "correctos": len(PASOS) - len(fallos),
                "fallos": len(fallos),
                "veredicto": "PASA" if not fallos else "NO_CUMPLE",
            },
            ensure_ascii=False, indent=2,
        ),
        encoding="utf-8",
    )
    print(f"Evidencia escrita en: {salida}")
    return 0 if not fallos else 1


if __name__ == "__main__":
    raise SystemExit(main())
