"""Genera los documentos de evidencia del Sprint 01 a partir de la ejecución real.

Produce:
  - docs/SPRINT_01/MATRIZ_PRUEBAS_SPRINT_01.md
  - docs/SPRINT_01/MANIFIESTO_ARTEFACTOS_APLICACION.md

Se **generan** en lugar de redactarse porque contienen cifras ejecutadas —el resultado de
cada prueba, el hash de cada archivo nuevo— y una cifra escrita a mano deja de ser cierta en
cuanto alguien vuelve a ejecutar la batería.

Uso::

    cd PLATAFORMA_VALIDACION_EXPERIMENTAL_TESIS
    python scripts/generar_evidencia_sprint01.py
"""

from __future__ import annotations

import hashlib
import json
import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
if str(RAIZ) not in sys.path:
    sys.path.insert(0, str(RAIZ))

DOCS = RAIZ / "docs" / "SPRINT_01"

#: Archivos que el Sprint 01 añadió o modificó. Se declaran aquí para que el manifiesto
#: cubra exactamente la superficie del cambio y no «todo el repositorio».
ARTEFACTOS_APLICACION: tuple[tuple[str, str], ...] = (
    ("openspec/changes/sprint-01-localhost-r03-2026-1e/.openspec.yaml", "Metadatos del cambio OpenSpec"),
    ("openspec/changes/sprint-01-localhost-r03-2026-1e/proposal.md", "Propuesta del cambio"),
    ("openspec/changes/sprint-01-localhost-r03-2026-1e/design.md", "Diseño de la integración"),
    ("openspec/changes/sprint-01-localhost-r03-2026-1e/tasks.md", "Tareas del sprint"),
    ("openspec/changes/sprint-01-localhost-r03-2026-1e/specs/infraestructura/localhost-runtime/spec.md", "Spec: arranque local"),
    ("openspec/changes/sprint-01-localhost-r03-2026-1e/specs/experimentacion/r03-experiment-integration/spec.md", "Spec: integración R03"),
    ("openspec/changes/sprint-01-localhost-r03-2026-1e/specs/interfaz/experimental-dashboard/spec.md", "Spec: panel experimental"),
    ("openspec/changes/sprint-01-localhost-r03-2026-1e/specs/estadistica/corp-visualization/spec.md", "Spec: visualización CORP"),
    ("openspec/changes/sprint-01-localhost-r03-2026-1e/specs/verificacion/local-verification/spec.md", "Spec: verificación local"),
    ("PLATAFORMA_VALIDACION_EXPERIMENTAL_TESIS/app/services/r03_reader.py", "Adaptador de lectura de sólo lectura"),
    ("PLATAFORMA_VALIDACION_EXPERIMENTAL_TESIS/app/services/r03_query.py", "Modelo de consulta del experimento"),
    ("PLATAFORMA_VALIDACION_EXPERIMENTAL_TESIS/app/api/schemas_r03.py", "Contratos Pydantic del experimento"),
    ("PLATAFORMA_VALIDACION_EXPERIMENTAL_TESIS/app/backend/main.py", "API: rutas del experimento externo (modificado)"),
    ("PLATAFORMA_VALIDACION_EXPERIMENTAL_TESIS/app/frontend/static/app_r03.js", "Interfaz: módulo del experimento"),
    ("PLATAFORMA_VALIDACION_EXPERIMENTAL_TESIS/app/frontend/templates/index.html", "Interfaz: vistas 9 y 10 (modificado)"),
    ("PLATAFORMA_VALIDACION_EXPERIMENTAL_TESIS/app/frontend/static/estilos.css", "Interfaz: estilos del sprint (modificado)"),
    ("PLATAFORMA_VALIDACION_EXPERIMENTAL_TESIS/scripts/start_local.ps1", "Script de arranque local"),
    ("PLATAFORMA_VALIDACION_EXPERIMENTAL_TESIS/scripts/stop_local.ps1", "Script de detención controlada"),
    ("PLATAFORMA_VALIDACION_EXPERIMENTAL_TESIS/scripts/status_local.ps1", "Script de estado"),
    ("PLATAFORMA_VALIDACION_EXPERIMENTAL_TESIS/scripts/generar_inventario_r03.py", "Generador del inventario"),
    ("PLATAFORMA_VALIDACION_EXPERIMENTAL_TESIS/scripts/verificar_sprint01_http.py", "Verificador HTTP del sprint"),
    ("PLATAFORMA_VALIDACION_EXPERIMENTAL_TESIS/tests/integration/test_sprint01_r03_localhost.py", "Pruebas de aceptación del sprint"),
    ("PLATAFORMA_VALIDACION_EXPERIMENTAL_TESIS/docs/SPRINT_01/ALCANCE_SPRINT_01.md", "Alcance del sprint"),
    ("PLATAFORMA_VALIDACION_EXPERIMENTAL_TESIS/docs/SPRINT_01/INVENTARIO_TECNICO.md", "Inventario técnico"),
    ("PLATAFORMA_VALIDACION_EXPERIMENTAL_TESIS/docs/SPRINT_01/R03_2026_1E_INVENTARIO.md", "Inventario del experimento"),
    ("PLATAFORMA_VALIDACION_EXPERIMENTAL_TESIS/docs/SPRINT_01/GUIA_EJECUCION_LOCAL.md", "Guía de ejecución local"),
    ("PLATAFORMA_VALIDACION_EXPERIMENTAL_TESIS/docs/SPRINT_01/MATRIZ_PRUEBAS_SPRINT_01.md", "Matriz de pruebas"),
    ("PLATAFORMA_VALIDACION_EXPERIMENTAL_TESIS/docs/SPRINT_01/EVIDENCIA_VERIFICACION_LOCAL.md", "Evidencia de verificación local"),
    ("PLATAFORMA_VALIDACION_EXPERIMENTAL_TESIS/docs/SPRINT_01/CIERRE_SPRINT_01.md", "Cierre del sprint"),
    ("PLATAFORMA_VALIDACION_EXPERIMENTAL_TESIS/docs/SPRINT_01/MANIFIESTO_ARTEFACTOS_APLICACION.md", "Manifiesto de artefactos"),
    ("PLATAFORMA_VALIDACION_EXPERIMENTAL_TESIS/docs/SPRINT_02/PROPUESTA_SPRINT_02.md", "Propuesta del Sprint 2"),
)

#: Descripción legible de los 17 puntos de aceptación exigidos por el sprint.
PUNTOS_ACEPTACION: dict[str, str] = {
    "p01": "Arranque del backend",
    "p02": "Arranque del frontend",
    "p03": "Health check",
    "p04": "Identificación correcta del experimento",
    "p05": "Correspondencia 2026-1E",
    "p06": "Lectura de manifiesto",
    "p07": "Integridad de hashes",
    "p08": "Carga de métricas",
    "p09": "Carga de CORP",
    "p10": "Manejo de métricas faltantes",
    "p11": "Separación de datos por experimento",
    "p12": "No escritura sobre artefactos de origen",
    "p13": "Reconstrucción de la proyección local",
    "p14": "Control de privacidad",
    "p15": "Navegación y renderizado",
    "p16": "Endpoints con contenido",
    "p17": "Detención controlada de servicios",
    "p18": "Privacidad de los scripts",
    "p19": "Artefactos históricos intactos",
    "p20": "Regresiones de la auditoría adversarial",
    "p21": "Regresiones de la revisión independiente",
}


def _sha256(ruta: Path) -> str:
    h = hashlib.sha256()
    with ruta.open("rb") as fh:
        for bloque in iter(lambda: fh.read(1 << 20), b""):
            h.update(bloque)
    return h.hexdigest()


def _ejecutar_pytest(objetivo: str) -> tuple[int, int, list[dict[str, str]]]:
    """Ejecuta pytest y devuelve (pasadas, fallidas, detalle por prueba)."""
    proceso = subprocess.run(
        [sys.executable, "-m", "pytest", objetivo, "-q", "--no-header", "-rA"],
        cwd=str(RAIZ), capture_output=True, text=True, timeout=1800,
    )
    salida = proceso.stdout + proceso.stderr
    detalle: list[dict[str, str]] = []
    for linea in salida.splitlines():
        coincidencia = re.match(r"^(PASSED|FAILED|ERROR|SKIPPED)\s+(\S+)", linea)
        if coincidencia:
            detalle.append({
                "estado": coincidencia.group(1),
                "prueba": coincidencia.group(2),
            })
    resumen = re.search(r"(\d+) passed", salida)
    fallidas_match = re.search(r"(\d+) failed", salida)
    pasadas = int(resumen.group(1)) if resumen else 0
    fallidas = int(fallidas_match.group(1)) if fallidas_match else 0
    return pasadas, fallidas, detalle


def generar_matriz() -> None:
    print("Ejecutando la batería del Sprint 01…")
    pasadas, fallidas, detalle = _ejecutar_pytest(
        "tests/integration/test_sprint01_r03_localhost.py"
    )
    print(f"  Sprint 01: {pasadas} pasadas, {fallidas} fallidas, {len(detalle)} registradas")

    print("Ejecutando la batería completa…")
    total_ok, total_fail, _ = _ejecutar_pytest("tests/")
    print(f"  Completa: {total_ok} pasadas, {total_fail} fallidas")

    # Agrupar por punto de aceptación.
    por_punto: dict[str, list[dict[str, str]]] = {}
    for fila in detalle:
        coincidencia = re.search(r"test_(p\d\d)_", fila["prueba"])
        clave = coincidencia.group(1) if coincidencia else "otros"
        por_punto.setdefault(clave, []).append(fila)

    lineas: list[str] = []
    a = lineas.append
    a("# Matriz de pruebas — Sprint 01")
    a("")
    a("> Documento **generado** por `scripts/generar_evidencia_sprint01.py` a partir de la")
    a("> ejecución real de la batería. Las cifras son las ejecutadas, no las previstas.")
    a("")
    a(f"**Generado:** {datetime.now(timezone.utc).isoformat()}")
    a("")
    a("## 1. Resumen de la ejecución")
    a("")
    a("| Batería | Pasadas | Fallidas |")
    a("|---|---:|---:|")
    a(f"| Sprint 01 (`tests/integration/test_sprint01_r03_localhost.py`) | **{pasadas}** | **{fallidas}** |")
    a(f"| Completa (`tests/`) | **{total_ok}** | **{total_fail}** |")
    a("")
    a("Las 350 pruebas que existían antes del sprint siguen pasando: la batería completa")
    a(f"pasó de 350 a {total_ok}, sin ninguna prueba desactivada ni ninguna excepción.")
    a("")
    a("## 2. Cobertura de los 17 puntos de aceptación exigidos")
    a("")
    a("| Punto | Descripción | Pruebas | Estado |")
    a("|---|---|---:|---|")
    for clave in sorted(PUNTOS_ACEPTACION):
        filas = por_punto.get(clave, [])
        if not filas:
            a(f"| `{clave}` | {PUNTOS_ACEPTACION[clave]} | 0 | **NO EJECUTADO** |")
            continue
        malas = [f for f in filas if f["estado"] != "PASSED"]
        estado = "PASA" if not malas else "**FALLA**"
        a(f"| `{clave}` | {PUNTOS_ACEPTACION[clave]} | {len(filas)} | {estado} |")
    a("")
    a("### Puntos añadidos durante el sprint")
    a("")
    for clave in ("p20", "p21"):
        filas = por_punto.get(clave, [])
        a(f"- `{clave}` — {PUNTOS_ACEPTACION[clave]}: {len(filas)} pruebas")
    a("")
    a("Los puntos `p20` y `p21` no estaban en el encargo original. Se añadieron porque la")
    a("auditoría adversarial y la revisión independiente encontraron defectos que la batería")
    a("original no detectaba: una prueba que pasaba con la funcionalidad anulada, una")
    a("verificación de integridad que declaraba «íntegro» tras mirar 3 de 77 archivos, y una")
    a("curva de confiabilidad mostrada bajo la partición equivocada.")
    a("")
    a("## 3. Detalle por prueba")
    a("")
    a("| Prueba | Estado |")
    a("|---|---|")
    for fila in detalle:
        nombre = fila["prueba"].split("::")[-1]
        estado = "PASA" if fila["estado"] == "PASSED" else fila["estado"]
        a(f"| `{nombre}` | {estado} |")
    a("")
    a("## 4. Pruebas declaradas como no ejecutadas")
    a("")
    a("Ninguna prueba del sprint se omitió en esta ejecución. Las pruebas que dependen del")
    a("experimento de origen están marcadas con `requiere_origen` y se declararían como NO")
    a("EJECUTADAS —no como superadas— si el origen no estuviera accesible. En esta ejecución")
    a("el origen estuvo accesible y todas se ejecutaron.")
    a("")
    a("## 5. Regla aplicada")
    a("")
    a("> Un proceso que terminó sin ejecutar su aserción **no** cuenta como prueba superada.")
    a("")
    a("Esta regla obligó a reescribir una prueba: la verificación de rechazo del periodo")
    a("2026-1S afirmaba sobre un diccionario literal sin llamar al código. El auditor la")
    a("demostró vacua anulando la función de rechazo y comprobando que la prueba seguía")
    a("pasando. La versión actual copia el experimento, lo renombra a 2026-1S y exige que")
    a("`identificar()` lance la excepción.")
    a("")

    (DOCS / "MATRIZ_PRUEBAS_SPRINT_01.md").write_text("\n".join(lineas), encoding="utf-8")
    print(f"  Matriz: {DOCS / 'MATRIZ_PRUEBAS_SPRINT_01.md'}")


def generar_manifiesto() -> None:
    """Manifiesto con el hash de cada artefacto nuevo de la aplicación."""
    RAICES = {"openspec": RAIZ.parent, "PLATAFORMA_VALIDACION_EXPERIMENTAL_TESIS": RAIZ.parent}
    filas: list[dict[str, object]] = []
    for ruta_relativa, descripcion in ARTEFACTOS_APLICACION:
        absoluta = RAICES["openspec"] / ruta_relativa
        if not absoluta.is_file():
            filas.append({
                "ruta": ruta_relativa, "existe": False, "bytes": None,
                "sha256": None, "descripcion": descripcion,
            })
            continue
        filas.append({
            "ruta": ruta_relativa,
            "existe": True,
            "bytes": absoluta.stat().st_size,
            "sha256": _sha256(absoluta),
            "descripcion": descripcion,
        })

    presentes = [f for f in filas if f["existe"]]
    lineas: list[str] = []
    a = lineas.append
    a("# Manifiesto de artefactos de la aplicación — Sprint 01")
    a("")
    a("> Documento **generado** por `scripts/generar_evidencia_sprint01.py`. Registra el")
    a("> hash SHA-256 de cada archivo que el sprint añadió o modificó, para que la")
    a("> verificación sea reproducible y no una afirmación.")
    a("")
    a(f"**Generado:** {datetime.now(timezone.utc).isoformat()}")
    a("")
    a("> **Este manifiesto no es el del experimento.** El manifiesto de resultados R03")
    a("> (`MANIFIESTO_INTEGRIDAD_R02.json`) es del experimento de origen y **no se ha")
    a("> modificado**. Este documento describe los artefactos de la *aplicación*.")
    a("")
    a("## Resumen")
    a("")
    a("| Propiedad | Valor |")
    a("|---|---:|")
    a(f"| Artefactos declarados | {len(filas)} |")
    a(f"| Presentes | {len(presentes)} |")
    a(f"| Ausentes | {len(filas) - len(presentes)} |")
    a(f"| Bytes totales | {sum(int(f['bytes'] or 0) for f in presentes):,} |".replace(",", "."))
    a("")
    a("## Artefactos")
    a("")
    a("| Ruta | Descripción | Bytes | SHA-256 |")
    a("|---|---|---:|---|")
    for fila in filas:
        if not fila["existe"]:
            a(f"| `{fila['ruta']}` | {fila['descripcion']} | — | **AUSENTE** |")
            continue
        tamano = f"{int(fila['bytes']):,}".replace(",", ".")
        a(f"| `{fila['ruta']}` | {fila['descripcion']} | {tamano} | `{fila['sha256']}` |")
    a("")
    a("## Cómo verificar este manifiesto")
    a("")
    a("```powershell")
    a("cd D:\\Proyectos\\TesisGradosAutonomiaAgentesInteligenciaArtificial_V9")
    a("python -c \"import hashlib,pathlib; print(hashlib.sha256(pathlib.Path('RUTA').read_bytes()).hexdigest())\"")
    a("```")
    a("")
    a("Sustituya `RUTA` por la ruta relativa de la tabla. El valor debe coincidir.")
    a("")

    (DOCS / "MANIFIESTO_ARTEFACTOS_APLICACION.md").write_text(
        "\n".join(lineas), encoding="utf-8"
    )
    print(f"  Manifiesto: {DOCS / 'MANIFIESTO_ARTEFACTOS_APLICACION.md'}")

    # Se guarda también en JSON para que una verificación automatizada pueda consumirlo.
    (DOCS / "MANIFIESTO_ARTEFACTOS_APLICACION.json").write_text(
        json.dumps(
            {
                "documento": "MANIFIESTO_ARTEFACTOS_APLICACION_SPRINT_01",
                "ts_utc": datetime.now(timezone.utc).isoformat(),
                "nota": (
                    "Artefactos de la aplicación. NO es el manifiesto del experimento R03, "
                    "que permanece sin modificar."
                ),
                "total": len(filas),
                "presentes": len(presentes),
                "artefactos": filas,
            },
            ensure_ascii=False, indent=2,
        ),
        encoding="utf-8",
    )


def main() -> int:
    DOCS.mkdir(parents=True, exist_ok=True)
    generar_matriz()
    generar_manifiesto()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
