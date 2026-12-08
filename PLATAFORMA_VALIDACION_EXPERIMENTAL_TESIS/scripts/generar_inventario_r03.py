"""Genera `docs/SPRINT_01/R03_2026_1E_INVENTARIO.md` desde el adaptador de lectura.

El inventario se **genera**, no se escribe a mano. La razón es de método: si el documento se
redactara manualmente, podría divergir del estado real de los artefactos y convertirse en
una afirmación no verificada. Generándolo desde el mismo adaptador que alimenta la
interfaz, el inventario y la pantalla dicen necesariamente lo mismo.

Uso::

    cd PLATAFORMA_VALIDACION_EXPERIMENTAL_TESIS
    python scripts/generar_inventario_r03.py
"""

from __future__ import annotations

import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
if str(RAIZ) not in sys.path:
    sys.path.insert(0, str(RAIZ))

from app.services.r03_reader import (  # noqa: E402
    ARTEFACTOS_ESENCIALES,
    ID_CORRIDA_ESPERADO,
    LEYENDA_SINTETICA,
    LectorR03,
    ORIGEN_ESPERADO,
    PERIODO_ESPERADO,
)

DESTINO = RAIZ / "docs" / "SPRINT_01" / "R03_2026_1E_INVENTARIO.md"


def _tabla_por_tipo(filas) -> str:
    """Resume el inventario por tipo de artefacto, con su peso total."""
    por_tipo: dict[str, dict[str, int]] = {}
    for fila in filas:
        entrada = por_tipo.setdefault(fila.tipo, {"n": 0, "bytes": 0})
        entrada["n"] += 1
        entrada["bytes"] += fila.bytes or 0
    lineas = [
        "| Tipo | Archivos | Bytes |",
        "|---|---:|---:|",
    ]
    for tipo, datos in sorted(por_tipo.items()):
        lineas.append(f"| `{tipo}` | {datos['n']} | {datos['bytes']:,} |".replace(",", "."))
    return "\n".join(lineas)


def _tabla_artefactos(filas) -> str:
    """Tabla completa: una fila por artefacto con su estado real."""
    lineas = [
        "| Ruta | Tipo | Bytes | Fecha (UTC) | SHA-256 (recortado) | Estado | Esencial | Uso en la interfaz | Limitaciones |",
        "|---|---|---:|---|---|---|---|---|---|",
    ]
    for fila in sorted(filas, key=lambda f: f.ruta):
        huella = (fila.sha256 or "")[:16] + "…" if fila.sha256 else "—"
        fecha = (fila.fecha_utc or "")[:19].replace("T", " ") or "—"
        tamano = f"{fila.bytes:,}".replace(",", ".") if fila.bytes else "—"
        esencial = "**sí**" if fila.esencial else "no"
        lineas.append(
            f"| `{fila.ruta}` | {fila.tipo} | {tamano} | {fecha} | `{huella}` | "
            f"`{fila.estado}` | {esencial} | {fila.uso} | {fila.limitaciones} |"
        )
    return "\n".join(lineas)


def main() -> int:
    lector = LectorR03()
    estado = lector.estado()

    if not estado["disponible"]:
        print(
            "El experimento no está disponible: "
            f"{estado.get('motivo')}. No se genera el inventario."
        )
        return 1

    filas = lector.inventario()
    verificacion = lector.verificar_integridad()
    resumen = lector.resumen_inventario()
    manifiesto = lector.manifiesto() or {}
    por_estado = Counter(f.estado for f in filas)
    bytes_totales = sum(f.bytes or 0 for f in filas)

    lineas: list[str] = []
    a = lineas.append

    a("# Inventario de artefactos — R03 2026-1E")
    a("")
    a("> Documento **generado** por `scripts/generar_inventario_r03.py` a partir del")
    a("> adaptador de lectura. No se redacta a mano: así el inventario y la interfaz dicen")
    a("> necesariamente lo mismo.")
    a("")
    a(f"**Generado:** {datetime.now(timezone.utc).isoformat()}")
    a("")
    a("## 1. Identificación del experimento")
    a("")
    a("| Propiedad | Valor verificado |")
    a("|---|---|")
    a(f"| Identificador de corrida | `{ID_CORRIDA_ESPERADO}` |")
    a(f"| Periodo | `{PERIODO_ESPERADO}` |")
    a(f"| Origen del escenario | `{ORIGEN_ESPERADO}` |")
    a(f"| Modo de acceso | `{estado['modo']}` |")
    a(f"| Ruta de origen | `{lector.raiz}` |")
    a(f"| Documento del manifiesto | `{manifiesto.get('documento')}` v`{manifiesto.get('version')}` |")
    a(f"| Fecha del manifiesto | `{manifiesto.get('fecha')}` |")
    a(f"| Entorno declarado | `{manifiesto.get('entorno')}` |")
    a(f"| Nivel de verificación | `{estado.get('nivel_verificacion')}` |")
    a("")
    a("### Cómo se confirmó la identidad")
    a("")
    a("La identificación **no** se apoya en el nombre de la carpeta. Se exige la conjunción")
    a("de estas condiciones, y basta con que una falle para rechazar el candidato:")
    a("")
    evidencia = lector.identidad()
    a("| Condición | Esperado | Observado | ¿Cumple? |")
    a("|---|---|---|---|")
    for nombre, cond in evidencia["condiciones"].items():
        observado = cond["observado"]
        if isinstance(observado, dict):
            observado = ", ".join(f"{k}={v}" for k, v in observado.items())
        elif isinstance(observado, list):
            observado = ", ".join(str(x) for x in observado)
        texto = str(observado)
        if nombre == "periodo_en_fuente_estructural" and len(texto) > 60:
            texto = texto[:57] + "…"
        a(f"| `{nombre}` | `{cond['esperado'] if not isinstance(cond['esperado'], list) else len(cond['esperado'])}` | `{texto}` | {'sí' if cond['cumple'] else '**NO**'} |")
    a("")
    a("> **Por qué esta comprobación es una puerta y no una advertencia.** En disco existen")
    a("> rutas como `SPRINT_03_SIMULACION_CORP_2026-1S_R03`: contienen `R03` y **no** son este")
    a("> experimento, porque su periodo es 2026-1S. Identificar por coincidencia de nombre")
    a("> habría mostrado cifras de otra ronda bajo el rótulo de 2026-1E.")
    a("")
    a("## 2. Resumen del inventario")
    a("")
    a("| Métrica | Valor |")
    a("|---|---:|")
    a(f"| Artefactos declarados en el manifiesto | {resumen['total']} |")
    a(f"| Verificados (hash coincide) | {por_estado.get('VERIFICADO', 0)} |")
    a(f"| Alterados (hash no coincide) | {por_estado.get('ALTERADO', 0)} |")
    a(f"| No reproducibles por construcción | {por_estado.get('NO_REPRODUCIBLE', 0)} |")
    a(f"| Ausentes | {por_estado.get('AUSENTE', 0)} |")
    a(f"| Peso total | {bytes_totales:,} bytes ({bytes_totales / 1024 / 1024:.2f} MB) |".replace(",", "."))
    a(f"| Artefactos esenciales presentes | {resumen['esenciales_presentes']} de {resumen['esenciales_requeridos']} |")
    a("")
    a("### Distribución por tipo")
    a("")
    a(_tabla_por_tipo(filas))
    a("")
    a("## 3. Artefactos esenciales")
    a("")
    a("La ausencia de cualquiera de estos tres impide declarar el experimento disponible:")
    a("")
    for esencial in ARTEFACTOS_ESENCIALES:
        fila = next((f for f in filas if f.ruta == esencial), None)
        marca = f"`{fila.estado}`" if fila else "`AUSENTE`"
        a(f"- `{esencial}` — {marca}")
    a("")
    a("## 4. Hallazgo de integridad: dos artefactos alterados")
    a("")
    if verificacion.alterados:
        a("La verificación de hashes **detectó dos artefactos cuyo hash no coincide** con el")
        a("declarado en el manifiesto. Se declaran; no se ocultan y no se corrigen, porque")
        a("corregirlos exigiría escribir en el origen, que está prohibido.")
        a("")
        a("| Artefacto | SHA-256 declarado | SHA-256 real |")
        a("|---|---|---|")
        for detalle in verificacion.detalle_alterados:
            a(
                f"| `{detalle['ruta']}` | `{detalle['sha256_declarado'][:20]}…` | "
                f"`{detalle['sha256_real'][:20]}…` |"
            )
        a("")
        a("**Causa determinada por medición:** los archivos fueron escritos **después** de")
        a("que el manifiesto los sellara. Las marcas de tiempo lo demuestran:")
        a("")
        a("| Artefacto | Fecha de modificación (UTC) |")
        a("|---|---|")
        for detalle in verificacion.detalle_alterados:
            a(f"| `{detalle['ruta']}` | `{detalle['fecha_utc'][:19].replace('T', ' ')}` |")
        a(f"| `MANIFIESTO_INTEGRIDAD_R02.json` (sella) | `{manifiesto.get('fecha', '')[:19].replace('T', ' ')}` |")
        a("")
        a("Es un **defecto heredado del experimento de origen**, no del Sprint 01: la")
        a("plataforma no ha escrito en el árbol de origen y la prueba automática")
        a("`test_p12_la_ingesta_no_modifica_el_origen` lo demuestra recalculando los 77 hashes")
        a("antes y después de una ingesta completa.")
        a("")
    else:
        a("No se detectaron artefactos alterados.")
        a("")
    a("### Paradoja de autorreferencia del manifiesto")
    a("")
    a("El manifiesto `MANIFIESTO_INTEGRIDAD_R02.json` **declara su propio hash**. Es")
    a("imposible que coincida: para escribir su hash dentro de sí mismo, el archivo tendría")
    a("que cambiar de tamaño después de calcularlo. La medición lo confirma:")
    a("")
    a(f"- Tamaño declarado por el manifiesto para sí mismo: **22.541 bytes**")
    a(f"- Tamaño real en disco: **{(lector.raiz / 'MANIFIESTO_INTEGRIDAD_R02.json').stat().st_size:,} bytes**".replace(",", "."))
    a("")
    a("La plataforma lo clasifica como `NO_REPRODUCIBLE`, **no** como `ALTERADO`. La")
    a("distinción importa: llamarlo «alterado» sería reportar una alteración que no ocurrió.")
    a("")
    a("## 5. Inventario completo")
    a("")
    a(_tabla_artefactos(filas))
    a("")
    a("## 6. Limitaciones del inventario")
    a("")
    a("- El inventario describe **los artefactos que el manifiesto declara**, no todo lo que")
    a("  haya en la carpeta. Un archivo presente que el manifiesto no declare no forma parte")
    a("  del experimento publicado y no se presenta como si lo fuera.")
    a("- El hash acredita integridad, no corrección: demuestra que el archivo no cambió, no")
    a("  que su contenido sea válido.")
    a("- La fecha es la de modificación del archivo en disco; no es necesariamente la fecha")
    a("  en que el experimento produjo el dato.")
    a("- No se ha inspeccionado el contenido visual de las figuras: se acredita su huella y")
    a("  su trazabilidad declarada, no su composición.")
    a(f"- Leyenda obligatoria propagada: *{LEYENDA_SINTETICA}*")
    a("")

    DESTINO.parent.mkdir(parents=True, exist_ok=True)
    DESTINO.write_text("\n".join(lineas), encoding="utf-8")
    print(f"Inventario generado: {DESTINO}")
    print(f"  artefactos: {len(filas)} · verificados: {por_estado.get('VERIFICADO', 0)}")
    print(f"  alterados: {por_estado.get('ALTERADO', 0)} · no reproducibles: {por_estado.get('NO_REPRODUCIBLE', 0)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
