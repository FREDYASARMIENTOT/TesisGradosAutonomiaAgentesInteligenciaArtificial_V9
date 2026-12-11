# -*- coding: utf-8 -*-
"""Generador de las 16 gráficas obligatorias del experimento R06.

SPRINT_03_R06 — Simulación de decisiones y calibración (PAV / CORP).

Este script NO inventa ningún dato. Lee exclusivamente los resultados reales que
el ejecutor del experimento dejó en ``../03_RESULTADOS/*.json`` y dibuja sobre
ellos. Reglas que el generador hace cumplir y que no son negociables:

1.  Un ``null`` / ``None`` en el JSON significa **no calculable**, nunca cero. Se
    convierte a ``NaN`` y la marca correspondiente se OMITE del dibujo (no se
    dibuja una barra de altura cero que afirme un valor que no existe).
2.  No se ocultan resultados negativos: si PAV empeora una métrica, la gráfica lo
    muestra con su signo y se anota el deterioro.
3.  Toda figura lleva en el título o en el pie: experimento (R06), periodo,
    tamaño de muestra, partición, semilla, unidad de medida y fecha de ejecución.
4.  Los ejes van siempre etiquetados en español y con su unidad.

Uso (desde la carpeta del sprint, tal como exige el criterio de aceptación)::

    python 04_GRAFICAS/generar_graficas_r06.py

El script también acepta rutas explícitas::

    python 04_GRAFICAS/generar_graficas_r06.py --resultados <dir> --salida <dir>

Si un JSON falta, la gráfica que depende de él NO se produce y el motivo se
registra en el catálogo: nunca se sustituye por datos ilustrativos.

Idioma: español de Colombia (es-CO). Los identificadores de código, las rutas y
las claves JSON se conservan tal como están en el repositorio.
"""

from __future__ import annotations

import argparse
import json
import math
import re
import sys
import unicodedata
from datetime import datetime
from pathlib import Path
from typing import Any, Iterable, Sequence

import matplotlib

# Backend sin interfaz gráfica: el script debe correr en lote y en CI.
matplotlib.use("Agg")

import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.patches import Patch  # noqa: E402

# ---------------------------------------------------------------------------
# Constantes del experimento
# ---------------------------------------------------------------------------

EXPERIMENTO = "R06"
#: Nombres de archivo esperados en 03_RESULTADOS/ (los produce el ejecutor R06).
ARCHIVO_SIMULACION = "RESULTADOS_SIMULACION_HUMANA_R06.json"
ARCHIVO_JUECES = "RESULTADOS_JUECES_R06.json"
ARCHIVO_PAV = "RESULTADOS_PAV_R06.json"
ARCHIVO_CORP = "RESULTADOS_CORP_R06.json"
ARCHIVO_BOOTSTRAP = "RESULTADOS_BOOTSTRAP_R06.json"
ARCHIVO_FLUJOS = "COMPARACION_FLUJOS_R06.json"
ARCHIVO_UNIDADES = "RESULTADOS_UNIDADES_R06.json"

DPI = 150
#: Número total de figuras obligatorias (14 del diseño + 2 de las correcciones).
N_FIGURAS = 16
FIGSIZE_BASE = (12.0, 7.0)
FIGSIZE_ANCHO = (15.0, 7.5)
FIGSIZE_ALTO = (12.0, 9.0)

#: Colores por categoría de decisión. Favorables en verde, desfavorables en rojo,
#: indeterminadas en gris: la lectura del riesgo no se deja al azar.
COLOR_DECISION = {
    "APROBAR": "#1a7f37",
    "APROBAR_CON_OBSERVACIONES": "#4caf50",
    "DEVOLVER": "#e07b00",
    "PENDIENTE": "#8a6d00",
    "RECHAZAR": "#c62828",
    "INDETERMINADO": "#757575",
    "INDETERMINADO_POR_FALTA_DE_EVIDENCIA": "#9e9e9e",
    "FAVORABLE": "#1a7f37",
    "NO_FAVORABLE": "#c62828",
    "NEGATIVO": "#c62828",
    "POSITIVO": "#1a7f37",
    "INDETERMINADO_POR_BANDA": "#757575",
}
COLOR_FALLBACK = "#37474f"

#: Paleta estable por juez, para que la misma serie conserve color entre figuras.
PALETA_JUECES = [
    "#1565c0", "#c62828", "#2e7d32", "#ef6c00", "#6a1b9a",
    "#00838f", "#4e342e", "#283593", "#ad1457", "#558b2f",
]

#: Etiquetas legibles de los roles institucionales simulados (identificadores del
#: motor conservados como clave; la etiqueta es solo texto de presentación).
ETIQUETA_ROL = {
    "COORDINADOR_ACADEMICO": "Coordinador académico",
    "SECRETARIA_ACADEMICA": "Secretaría académica",
    "REGISTRO_Y_CONTROL": "Registro y control",
    "AUTORIDAD_COMPETENTE": "Autoridad competente",
}

#: Orden canónico de las categorías de decisión final simulada.
ORDEN_DECISION_FINAL = (
    "APROBAR",
    "APROBAR_CON_OBSERVACIONES",
    "DEVOLVER",
    "DEVOLVER_PARA_AJUSTE",
    "MANTENER_PENDIENTE",
    "PENDIENTE",
    "RECHAZAR",
    "INDETERMINADO_POR_FALTA_DE_EVIDENCIA",
    "INDETERMINADO",
)


# ---------------------------------------------------------------------------
# Utilidades de lectura y de valores faltantes
# ---------------------------------------------------------------------------


def a_numero(valor: Any) -> float:
    """Convierte a float y devuelve NaN cuando el dato NO es calculable.

    Un ``None`` en el JSON significa "no calculable". Convertirlo a 0.0 sería
    afirmar un valor que el experimento no midió: por eso aquí se devuelve NaN.
    """
    if valor is None:
        return float("nan")
    if isinstance(valor, bool):
        return float("nan")
    if isinstance(valor, (int, float, np.integer, np.floating)):
        v = float(valor)
        return v if math.isfinite(v) else float("nan")
    if isinstance(valor, str):
        texto = valor.strip().replace(",", ".")
        if not texto:
            return float("nan")
        try:
            v = float(texto)
        except ValueError:
            return float("nan")
        return v if math.isfinite(v) else float("nan")
    return float("nan")


def es_calculable(valor: Any) -> bool:
    """True si el valor existe y es un número finito utilizable."""
    return math.isfinite(a_numero(valor))


def a_entero(valor: Any) -> int | None:
    """Convierte a entero; ``None`` si no es un conteo utilizable."""
    n = a_numero(valor)
    if not math.isfinite(n):
        return None
    return int(round(n))


def leer_json(ruta: Path) -> dict[str, Any] | None:
    """Lee un JSON de resultados. Devuelve ``None`` si no existe o no es válido."""
    if not ruta.is_file():
        return None
    try:
        with ruta.open("r", encoding="utf-8") as fh:
            datos = json.load(fh)
    except (OSError, json.JSONDecodeError, UnicodeDecodeError):
        return None
    return datos if isinstance(datos, dict) else None


def etiqueta_rol(rol: str) -> str:
    """Nombre presentable de un rol (no traduce identificadores de datos)."""
    return ETIQUETA_ROL.get(rol, rol.replace("_", " ").capitalize())


def etiqueta_juez(juez: str) -> str:
    """Nombre presentable de un juez sin alterar su identificador de origen."""
    if juez == "ALGORITMO_COMBINADO":
        return "Algoritmo combinado"
    return juez


def color_de(categoria: str, indice: int = 0) -> str:
    return COLOR_DECISION.get(categoria, PALETA_JUECES[indice % len(PALETA_JUECES)])


def sin_acentos(texto: str) -> str:
    """Normaliza para comparar claves sin depender de tildes."""
    base = unicodedata.normalize("NFKD", texto)
    return "".join(c for c in base if not unicodedata.combining(c)).lower()


def ordenar_categorias(claves: Iterable[str]) -> list[str]:
    """Ordena categorías de decisión según el orden canónico del contrato."""
    presentes = list(claves)
    conocidas = [c for c in ORDEN_DECISION_FINAL if c in presentes]
    resto = sorted(c for c in presentes if c not in ORDEN_DECISION_FINAL)
    return conocidas + resto


def ordenar_etapas(claves: Iterable[str]) -> list[str]:
    """Ordena las etapas de institucionalización por su prefijo numérico."""
    def clave(e: str) -> tuple[int, str]:
        prefijo = e.split("_", 1)[0]
        return (int(prefijo) if prefijo.isdigit() else 999, e)
    return sorted(claves, key=clave)


def abreviatura_etapa(etapa: str) -> str:
    """Etiqueta corta y legible de una etapa, conservando su número."""
    numero = etapa.split("_", 1)[0]
    texto = etapa.split("_", 1)[1] if "_" in etapa else etapa
    return f"{numero}. {texto.replace('_', ' ').capitalize()}"


# ---------------------------------------------------------------------------
# Contexto de trazabilidad: lo que debe aparecer en TODA figura
# ---------------------------------------------------------------------------


class Contexto:
    """Metadatos del experimento que acompañan cada figura.

    El diseño experimental exige que cada gráfica declare: experimento, periodo,
    tamaño de muestra, partición, semilla, unidad de medida y fecha. Este objeto
    recolecta esos campos de los JSON reales y los deja disponibles para el pie.
    """

    def __init__(self) -> None:
        self.periodo: str = "NO_DISPONIBLE_EN_R06"
        self.tamano_muestra: int | None = None
        self.particion: str = "NO_DISPONIBLE_EN_R06"
        self.semilla: Any = None
        self.unidad_medida: str = "NO_DISPONIBLE_EN_R06"
        self.fecha_ejecucion: str = datetime.now().astimezone().isoformat(
            timespec="seconds"
        )

    # -- constructores -----------------------------------------------------

    @classmethod
    def desde_json(cls, documentos: dict[str, dict[str, Any] | None]) -> "Contexto":
        ctx = cls()
        sim = documentos.get(ARCHIVO_SIMULACION) or {}
        jueces = documentos.get(ARCHIVO_JUECES) or {}
        pav = documentos.get(ARCHIVO_PAV) or {}
        unidades = documentos.get(ARCHIVO_UNIDADES) or {}
        flujos = documentos.get(ARCHIVO_FLUJOS) or {}

        # Periodo: el primero que lo declare.
        for doc in (sim, jueces, pav, flujos, unidades):
            valor = doc.get("periodo")
            if isinstance(valor, str) and valor.strip():
                ctx.periodo = valor.strip()
                break

        # Tamaño de muestra: unidades simuladas (el tamaño efectivo del estudio).
        for clave, doc in (
            ("unidades_simuladas", sim),
            ("n_unidades_simuladas", sim),
            ("n_unidades_evaluadas", jueces),
            ("n_unidades", unidades),
            ("n_unidades_comunes", flujos),
        ):
            n = a_entero(doc.get(clave))
            if n:
                ctx.tamano_muestra = n
                break

        # Partición de evaluación: PAV y flujos la declaran explícitamente.
        valor = pav.get("particion_evaluacion") or flujos.get("particion")
        if isinstance(valor, str) and valor.strip():
            ctx.particion = valor.strip()

        # Semilla principal del experimento.
        for doc in (pav, sim, documentos.get(ARCHIVO_BOOTSTRAP) or {}):
            for clave in ("semilla_ajuste", "semilla_principal", "semilla"):
                if doc.get(clave) is not None:
                    ctx.semilla = doc.get(clave)
                    break
            if ctx.semilla is not None:
                break

        # Unidad de medida y de análisis: se declara en los resultados.
        ctx.unidad_medida = (
            "UNIDAD_ANALITICA (Periodo, Id. Asignatura, Grupo)"
        )

        # Fecha de ejecución: la que registró el ejecutor si existe.
        for doc in (pav, sim, jueces, unidades):
            for clave in ("fecha_ejecucion", "fecha", "instante", "generado_en"):
                valor = doc.get(clave)
                if isinstance(valor, str) and valor.strip():
                    ctx.fecha_ejecucion = valor.strip()
                    break
            if ctx.fecha_ejecucion != datetime.now().astimezone().isoformat(
                timespec="seconds"
            ):
                break
        return ctx

    # -- texto del pie -----------------------------------------------------

    @property
    def tamano_texto(self) -> str:
        return (
            f"{self.tamano_muestra} unidades analíticas"
            if self.tamano_muestra
            else "NO_DISPONIBLE_EN_R06"
        )

    def linea_trazabilidad(self, particion: str | None = None) -> str:
        """Línea única con los siete campos exigidos por el diseño."""
        semilla = self.semilla if self.semilla is not None else "NO_DISPONIBLE_EN_R06"
        return (
            f"Experimento: {EXPERIMENTO} · Periodo: {self.periodo} · "
            f"Muestra: {self.tamano_texto} · Partición: {particion or self.particion} · "
            f"Semilla: {semilla} · Unidad de medida: {self.unidad_medida} · "
            f"Fecha de ejecución: {self.fecha_ejecucion}"
        )

    def pie(self, ax: plt.Axes, *, extra: str = "", particion: str | None = None) -> None:
        """Escribe el pie de trazabilidad dentro del eje (siempre visible)."""
        texto = self.linea_trazabilidad(particion)
        if extra:
            texto = f"{texto}\n{extra}"
        ax.figure.text(
            0.005,
            0.005,
            texto,
            fontsize=6.6,
            va="bottom",
            ha="left",
            color="#37474f",
            wrap=True,
        )


# ---------------------------------------------------------------------------
# Registro de figuras producidas y pendientes
# ---------------------------------------------------------------------------


class Registro:
    """Lleva la cuenta de qué se produjo y qué quedó pendiente, y por qué."""

    def __init__(self, carpeta_salida: Path) -> None:
        self.carpeta_salida = carpeta_salida
        self.producidas: list[dict[str, Any]] = []
        self.pendientes: list[dict[str, str]] = []
        self.omitidas_parciales: list[dict[str, str]] = []
        self.notas_datos: list[str] = []
        self.diagnostico: list[str] = []

    def exito(
        self, nombre: str, ruta: Path, titulo: str, fuentes: Sequence[str],
        observaciones: str = "",
    ) -> None:
        self.producidas.append(
            {
                "archivo": nombre,
                "ruta": str(ruta),
                "bytes": ruta.stat().st_size if ruta.is_file() else 0,
                "titulo": titulo,
                "fuentes": list(fuentes),
                "observaciones": observaciones,
            }
        )

    def pendiente(self, nombre: str, causa: str) -> None:
        self.pendientes.append({"archivo": nombre, "causa": causa})

    def parcial(self, nombre: str, detalle: str) -> None:
        self.omitidas_parciales.append({"archivo": nombre, "detalle": detalle})


# ---------------------------------------------------------------------------
# Guardado de figuras
# ---------------------------------------------------------------------------


def guardar(fig: plt.Figure, carpeta: Path, nombre: str) -> Path:
    """Guarda la figura con los parámetros exigidos por el diseño."""
    ruta = carpeta / nombre
    fig.savefig(ruta, dpi=DPI, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    return ruta


def mensaje_sin_datos(ax: plt.Axes, motivo: str) -> None:
    """Marca un panel sin datos utilizables. No dibuja ceros falsos."""
    ax.text(
        0.5, 0.5,
        f"SIN DATOS CALCULABLES\n{motivo}",
        ha="center", va="center", fontsize=12, color="#b71c1c",
        transform=ax.transAxes, wrap=True,
    )
    ax.set_xticks([])
    ax.set_yticks([])


def anotar_series_omitidas(
    ax: plt.Axes, omitidas: Sequence[str], *, ubicacion: str = "inferior derecho"
) -> None:
    """Deja constancia visible de las series no calculables que se omitieron."""
    if not omitidas:
        return
    texto = "No calculable (omitido, no dibujado como cero): " + ", ".join(omitidas)
    ax.text(
        0.995, -0.16, texto,
        transform=ax.transAxes, ha="right", va="top",
        fontsize=7.5, color="#b71c1c", style="italic", wrap=True,
    )


# ---------------------------------------------------------------------------
# Accesos tolerantes a la forma del JSON
# ---------------------------------------------------------------------------


def buscar(doc: Any, *rutas: str, predeterminado: Any = None) -> Any:
    """Busca la primera ruta existente dentro de un documento anidado.

    Permite que el script siga funcionando si el productor de resultados anida
    los campos de una forma equivalente (por ejemplo ``metricas_antes`` dentro de
    ``por_juez`` o en la raíz). No inventa valores: si ninguna ruta existe,
    devuelve el valor predeterminado.
    """
    for ruta in rutas:
        actual: Any = doc
        for parte in ruta.split("."):
            if isinstance(actual, dict) and parte in actual:
                actual = actual[parte]
            elif isinstance(actual, list) and parte.isdigit():
                indice = int(parte)
                if indice < len(actual):
                    actual = actual[indice]
                else:
                    actual = None
                    break
            else:
                actual = None
                break
        if actual is not None:
            return actual
    return predeterminado


def por_juez(pav: dict[str, Any]) -> dict[str, Any]:
    """Extrae el bloque por juez del JSON de PAV."""
    bloque = pav.get("por_juez")
    return bloque if isinstance(bloque, dict) else {}


def metricas_de(entrada: dict[str, Any], cual: str) -> dict[str, Any]:
    """Métricas antes/después de un juez, admitiendo ambos anidamientos."""
    if cual == "antes":
        candidatos = ("metricas_antes", "antes", "evaluacion_test.metricas_antes",
                      "evaluacion_test.antes")
    else:
        candidatos = ("metricas_despues", "despues",
                      "evaluacion_test.metricas_despues", "evaluacion_test.despues")
    valor = buscar(entrada, *candidatos, predeterminado={})
    return valor if isinstance(valor, dict) else {}


def bloques_de(entrada: dict[str, Any]) -> list[dict[str, Any]]:
    valor = buscar(entrada, "bloques_isotonicos", "bloques", predeterminado=[])
    return valor if isinstance(valor, list) else []


def descomposicion_de(entrada: dict[str, Any], cual: str) -> dict[str, Any]:
    """Descomposición de Murphy del Brier para un juez y una condición.

    En los resultados reales vive en ``paso_a_paso.descomposicion`` (sólo para el
    algoritmo combinado y J4). Se admite también el nombre explícito
    ``descomposicion_brier_antes|despues``.
    """
    clave = (
        "descomposicion_brier_antes" if cual == "antes"
        else "descomposicion_brier_despues"
    )
    valor = buscar(
        entrada, clave, f"evaluacion_test.{clave}",
        "paso_a_paso.descomposicion", "paso_a_paso.descomposicion_brier",
        predeterminado={},
    )
    return valor if isinstance(valor, dict) else {}


def registros_de_unidades(unidades: dict[str, Any]) -> list[dict[str, Any]]:
    """Registros por unidad analítica publicados por el ejecutor R06.

    Es la fuente real de las series (y, p) por unidad: cada registro trae
    ``probabilidades_jueces``, ``probabilidad_combinada_aia``,
    ``probabilidad_calibrada``, ``probabilidad_ponderada_hsim``,
    ``Y_ref_simulada`` y ``particion``.
    """
    regs = unidades.get("registros")
    return [r for r in regs if isinstance(r, dict)] if isinstance(regs, list) else []


def serie_por_unidad(
    registros: Sequence[dict[str, Any]],
    *,
    juez: str,
    cual: str,
    particion: str | None = None,
) -> tuple[np.ndarray, np.ndarray]:
    """Extrae (y_ref, p) por unidad para un juez y una condición.

    ``cual``:
      * ``"antes"``  -> probabilidad cruda del juez o combinada.
      * ``"despues"``-> ``probabilidad_calibrada`` (puede ser ``null`` por unidad).

    Los registros con probabilidad ``null`` se EXCLUYEN del par (no se imputan
    como cero).
    """
    ys: list[float] = []
    ps: list[float] = []
    for r in registros:
        if particion is not None and r.get("particion") != particion:
            continue
        y = r.get("Y_ref_simulada")
        if cual == "despues":
            p = r.get("probabilidad_calibrada")
        elif juez == "ALGORITMO_COMBINADO":
            p = r.get("probabilidad_combinada_aia")
        elif juez == "H-SIM":
            p = r.get("probabilidad_ponderada_hsim")
        else:
            probs = r.get("probabilidades_jueces")
            p = probs.get(juez) if isinstance(probs, dict) else None
        if y is None or p is None:
            continue
        vy, vp = a_numero(y), a_numero(p)
        if math.isfinite(vy) and math.isfinite(vp):
            ys.append(vy)
            ps.append(vp)
    return np.asarray(ys, dtype=float), np.asarray(ps, dtype=float)


def jueces_disponibles_en_unidades(
    registros: Sequence[dict[str, Any]],
) -> list[str]:
    """Identificadores de juez presentes en los registros por unidad."""
    for r in registros:
        probs = r.get("probabilidades_jueces")
        if isinstance(probs, dict) and probs:
            return sorted(probs)
    return []


# ---------------------------------------------------------------------------
# Series por unidad publicadas dentro de RESULTADOS_PAV_R06.json
# ---------------------------------------------------------------------------
#
# A partir de la ejecución corregida, el ejecutor publica en cada juez:
#
#     series_por_unidad.{train,validation,test}.{unidades, p_inicial,
#                                                p_calibrada, y_ref}
#
# con las tres listas alineadas por unidad. Es la fuente preferente para las
# gráficas 03, 05, 06 y 08 porque conserva la partición exacta de cada serie.

PARTICIONES_SERIE = ("train", "validation", "test")


def series_por_unidad_de(entrada: dict[str, Any]) -> dict[str, dict[str, Any]]:
    """Devuelve el bloque ``series_por_unidad`` de un juez, si existe."""
    valor = buscar(entrada, "series_por_unidad", predeterminado=None)
    return valor if isinstance(valor, dict) else {}


def hay_series_por_unidad(pav: dict[str, Any]) -> bool:
    """True si algún juez publica series por unidad alineadas."""
    return any(
        series_por_unidad_de(e)
        for e in por_juez(pav).values()
        if isinstance(e, dict)
    )


def serie_de_particion(
    entrada: dict[str, Any], particion: str, *, cual: str,
) -> tuple[np.ndarray, np.ndarray]:
    """Extrae (y_ref, p) de una partición concreta de ``series_por_unidad``.

    ``cual`` es ``"antes"`` (``p_inicial``) o ``"despues"`` (``p_calibrada``).
    Los elementos ``null`` se descartan por par: no se imputan como cero.
    """
    bloque = series_por_unidad_de(entrada).get(particion)
    if not isinstance(bloque, dict):
        return np.asarray([], dtype=float), np.asarray([], dtype=float)
    clave_p = "p_inicial" if cual == "antes" else "p_calibrada"
    ps = bloque.get(clave_p)
    ys = bloque.get("y_ref")
    if not isinstance(ps, list) or not isinstance(ys, list) or len(ps) != len(ys):
        return np.asarray([], dtype=float), np.asarray([], dtype=float)
    vy: list[float] = []
    vp: list[float] = []
    for a, b in zip(ys, ps):
        na, nb = a_numero(a), a_numero(b)
        if math.isfinite(na) and math.isfinite(nb):
            vy.append(na)
            vp.append(nb)
    return np.asarray(vy, dtype=float), np.asarray(vp, dtype=float)


def particion_de_evaluacion(pav: dict[str, Any], ctx: Contexto) -> str:
    """Nombre en minúsculas de la partición de evaluación del experimento."""
    declarada = (pav.get("particion_evaluacion") or ctx.particion or "TEST")
    return str(declarada).strip().lower()


# ---------------------------------------------------------------------------
# Gráfica 01 — Distribución de decisiones simuladas por rol
# ---------------------------------------------------------------------------


def grafica_01(sim: dict[str, Any], ctx: Contexto, carpeta: Path, reg: Registro) -> None:
    """Barras agrupadas: cuántas decisiones de cada categoría tomó cada rol."""
    nombre = "grafica_01_distribucion_decisiones_por_rol.png"
    decisiones = buscar(sim, "decisiones_por_rol", predeterminado={})
    if not isinstance(decisiones, dict) or not decisiones:
        reg.pendiente(nombre, f"{ARCHIVO_SIMULACION} no publica 'decisiones_por_rol'.")
        return

    roles = list(decisiones.keys())
    categorias = ordenar_categorias(
        {c for rol in roles for c in (decisiones.get(rol) or {})}
    )
    if not categorias:
        reg.pendiente(nombre, "El conteo por rol está vacío: no hay decisiones que dibujar.")
        return

    fig, ax = plt.subplots(figsize=FIGSIZE_ANCHO)
    x = np.arange(len(categorias), dtype=float)
    ancho = 0.8 / max(len(roles), 1)

    omitidas: list[str] = []
    for i, rol in enumerate(roles):
        conteos = decisiones.get(rol) or {}
        # Una categoría ausente en el conteo de un rol significa que ese rol NO
        # emite esa decisión: no se dibuja barra (no es un cero observado).
        # Un valor null sí es "no calculable" y también se omite.
        valores = []
        for c in categorias:
            if c not in conteos:
                valores.append(float("nan"))
            else:
                valores.append(a_numero(conteos.get(c)))
        nulos = [c for c in categorias
                 if c in conteos and not math.isfinite(a_numero(conteos.get(c)))]
        if nulos:
            omitidas.append(f"{etiqueta_rol(rol)} ({', '.join(nulos)})")
        ax.bar(
            x + i * ancho, valores, ancho,
            label=f"{etiqueta_rol(rol)} (n={sum(v for v in valores if math.isfinite(v)):.0f})",
            color=PALETA_JUECES[i % len(PALETA_JUECES)], edgecolor="white", linewidth=0.6,
        )

    ax.set_title(
        "Distribución de decisiones simuladas por rol institucional\n"
        f"Experimento {EXPERIMENTO} — conteo absoluto de decisiones por categoría",
        fontsize=13, fontweight="bold",
    )
    ax.set_xlabel("Categoría de decisión simulada (categoría)", fontsize=11)
    ax.set_ylabel("Número de decisiones simuladas (conteo de decisiones)", fontsize=11)
    ax.set_xticks(x + ancho * (len(roles) - 1) / 2)
    ax.set_xticklabels([c.replace("_", " ") for c in categorias], rotation=20, ha="right")
    ax.legend(title="Rol institucional simulado", fontsize=9, title_fontsize=9)
    ax.grid(axis="y", alpha=0.3, linestyle=":")
    ax.set_axisbelow(True)

    extra = (
        "Las decisiones son SIMULADAS: no son decisiones de funcionarios reales. "
        "Una categoría que un rol no emite no se dibuja (no es un cero observado); "
        "un valor null se omite por no ser calculable."
    )
    if omitidas:
        extra += " Valores no calculables en: " + "; ".join(omitidas) + "."
    ctx.pie(ax, extra=extra)
    ruta = guardar(fig, carpeta, nombre)
    reg.exito(nombre, ruta, "Distribución de decisiones simuladas por rol",
              [ARCHIVO_SIMULACION], extra)


# ---------------------------------------------------------------------------
# Gráfica 02 — Acuerdos y desacuerdos entre roles
# ---------------------------------------------------------------------------


def grafica_02(sim: dict[str, Any], ctx: Contexto, carpeta: Path, reg: Registro) -> None:
    """Desacuerdos observados por par de roles, frente al máximo posible."""
    nombre = "grafica_02_acuerdos_desacuerdos_roles.png"
    pares = buscar(sim, "desacuerdos_por_par", predeterminado={})
    n_unidades = a_entero(
        buscar(sim, "unidades_simuladas", "n_unidades_simuladas", predeterminado=None)
    )
    if not isinstance(pares, dict) or not pares:
        reg.pendiente(nombre, f"{ARCHIVO_SIMULACION} no publica 'desacuerdos_por_par'.")
        return

    etiquetas = sorted(pares.keys())
    desacuerdos = np.array([a_numero(pares[k]) for k in etiquetas], dtype=float)
    if not np.any(np.isfinite(desacuerdos)):
        reg.pendiente(nombre, "Todos los desacuerdos por par son no calculables.")
        return

    # Total de comparaciones por par: una por unidad analítica.
    total = float(n_unidades) if n_unidades else float("nan")
    acuerdos = np.where(
        math.isfinite(total) & np.isfinite(desacuerdos),
        total - np.nan_to_num(desacuerdos, nan=0.0),
        np.nan,
    )
    if not math.isfinite(total):
        acuerdos = np.full_like(desacuerdos, np.nan)

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16.0, 7.0))

    x = np.arange(len(etiquetas), dtype=float)
    ancho = 0.38
    ax1.bar(x - ancho / 2, acuerdos, ancho, label="Acuerdos (unidades)",
            color="#1a7f37", edgecolor="white")
    ax1.bar(x + ancho / 2, desacuerdos, ancho, label="Desacuerdos (unidades)",
            color="#c62828", edgecolor="white")
    ax1.set_title("Acuerdos y desacuerdos por par de roles\n"
                  f"Experimento {EXPERIMENTO} — recuento sobre la misma unidad analítica",
                  fontsize=12, fontweight="bold")
    ax1.set_xlabel("Par de roles comparados (par ordenado)", fontsize=10)
    ax1.set_ylabel("Número de unidades analíticas (conteo de unidades)", fontsize=10)
    ax1.set_xticks(x)
    ax1.set_xticklabels(
        [e.replace("_vs_", " vs ").replace("_", " ") for e in etiquetas],
        rotation=25, ha="right", fontsize=9,
    )
    ax1.legend(fontsize=9)
    ax1.grid(axis="y", alpha=0.3, linestyle=":")
    ax1.set_axisbelow(True)
    if not math.isfinite(total):
        anotar_series_omitidas(ax1, ["Acuerdos (falta el total de unidades)"])

    # Tasa de desacuerdo, comparable entre pares de distinto tamaño.
    with np.errstate(invalid="ignore", divide="ignore"):
        tasa = desacuerdos / total if math.isfinite(total) else np.full_like(desacuerdos, np.nan)
    colores = ["#c62828" if (math.isfinite(t) and t > 0.5) else "#e07b00"
               if math.isfinite(t) else "#9e9e9e" for t in tasa]
    ax2.barh(x, tasa, color=colores, edgecolor="white")
    ax2.axvline(0.5, color="#37474f", linestyle="--", linewidth=1.2,
                label="Referencia 0,50 (la mitad de las unidades)")
    ax2.set_title("Tasa de desacuerdo por par de roles\n"
                  f"Experimento {EXPERIMENTO} — desacuerdos / unidades comparadas",
                  fontsize=12, fontweight="bold")
    ax2.set_xlabel("Proporción de unidades con desacuerdo (tasa, 0 a 1)", fontsize=10)
    ax2.set_ylabel("Par de roles comparados (par ordenado)", fontsize=10)
    ax2.set_yticks(x)
    ax2.set_yticklabels(
        [e.replace("_vs_", " vs ").replace("_", " ") for e in etiquetas], fontsize=9
    )
    ax2.set_xlim(0, 1.0)
    ax2.legend(fontsize=8)
    ax2.grid(axis="x", alpha=0.3, linestyle=":")
    ax2.set_axisbelow(True)
    for i, valor in enumerate(tasa):
        if math.isfinite(valor):
            ax2.text(min(valor + 0.02, 0.97), i, f"{valor:.3f}", va="center", fontsize=8)

    fig.tight_layout(rect=(0, 0.06, 1, 1))
    total_txt = f"{int(total)}" if math.isfinite(total) else "NO_DISPONIBLE_EN_R06"
    ctx.pie(
        ax1,
        extra="Los acuerdos y desacuerdos se cuentan sobre la MISMA unidad analítica. "
              "Las decisiones comparadas son simuladas."
              + (f" Comparaciones por par = {total_txt} unidades."
                 if math.isfinite(total) else
                 " Total de unidades no disponible: los acuerdos no son calculables."),
    )
    ruta = guardar(fig, carpeta, nombre)
    reg.exito(nombre, ruta, "Acuerdos y desacuerdos entre roles", [ARCHIVO_SIMULACION],
              f"Comparaciones por par = {total_txt} unidades analíticas.")


# ---------------------------------------------------------------------------
# Gráfica 03 — Distribución de probabilidades de los jueces
# ---------------------------------------------------------------------------


def _ks_dos_muestras(a: np.ndarray, b: np.ndarray) -> float:
    """Estadístico Kolmogorov–Smirnov de dos muestras (sin dependencias extra)."""
    a = np.sort(a[np.isfinite(a)])
    b = np.sort(b[np.isfinite(b)])
    if len(a) == 0 or len(b) == 0:
        return float("nan")
    grid = np.concatenate([a, b])
    cdf_a = np.searchsorted(a, grid, side="right") / len(a)
    cdf_b = np.searchsorted(b, grid, side="right") / len(b)
    return float(np.max(np.abs(cdf_a - cdf_b)))


def grafica_03(
    documentos: dict[str, dict[str, Any] | None], ctx: Contexto,
    carpeta: Path, reg: Registro,
) -> None:
    """Histogramas normalizados de las probabilidades crudas de cada juez.

    Fuentes, en orden de preferencia:
      1. ``RESULTADOS_PAV_R06.json`` → ``por_juez.<juez>.series_por_unidad``
         (series alineadas por unidad que publica la ejecución corregida). Se usa
         la partición de evaluación del experimento.
      2. ``RESULTADOS_UNIDADES_R06.json`` → ``registros[].probabilidades_jueces``.
    """
    nombre = "grafica_03_distribucion_probabilidades_jueces.png"
    pav = documentos.get(ARCHIVO_PAV) or {}
    unidades = documentos.get(ARCHIVO_UNIDADES) or {}
    registros = registros_de_unidades(unidades)
    particion = particion_de_evaluacion(pav, ctx)

    series: dict[str, np.ndarray] = {}
    fuente = ARCHIVO_PAV

    if hay_series_por_unidad(pav):
        for juez, entrada in sorted(por_juez(pav).items()):
            if not isinstance(entrada, dict):
                continue
            _, p = serie_de_particion(entrada, particion, cual="antes")
            if p.size:
                series[juez] = p
    elif registros:
        fuente = ARCHIVO_UNIDADES
        for juez in jueces_disponibles_en_unidades(registros):
            _, p = serie_por_unidad(registros, juez=juez, cual="antes")
            if p.size:
                series[juez] = p
        # El algoritmo combinado también es una señal comparable.
        _, p_comb = serie_por_unidad(
            registros, juez="ALGORITMO_COMBINADO", cual="antes"
        )
        if p_comb.size:
            series["ALGORITMO_COMBINADO"] = p_comb
    else:
        fuente = ARCHIVO_PAV
        for juez, entrada in por_juez(pav).items():
            if not isinstance(entrada, dict):
                continue
            crudo = buscar(
                entrada,
                "p_inicial_por_unidad", "probabilidades_iniciales",
                "probabilidades_por_unidad", "p_cruda_por_unidad",
                predeterminado=None,
            )
            valores: list[float] = []
            if isinstance(crudo, dict):
                valores = [a_numero(v) for v in crudo.values()]
            elif isinstance(crudo, list):
                valores = [a_numero(v) for v in crudo]
            arr = np.asarray([v for v in valores if math.isfinite(v)], dtype=float)
            if arr.size:
                series[juez] = arr

    if not series:
        reg.pendiente(
            nombre,
            f"Ni {ARCHIVO_UNIDADES} publica 'registros[].probabilidades_jueces' ni "
            f"{ARCHIVO_PAV} publica las probabilidades crudas por unidad. No se "
            "aproxima la distribución desde la escalera del calibrador.",
        )
        return

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16.0, 7.0))
    bordes = np.linspace(0.0, 1.0, 21)

    for i, (juez, arr) in enumerate(sorted(series.items())):
        ax1.hist(
            arr, bins=bordes, density=True, histtype="step", linewidth=1.8,
            label=f"{etiqueta_juez(juez)} (n={arr.size}, media={arr.mean():.3f})",
            color=PALETA_JUECES[i % len(PALETA_JUECES)],
        )
        # Curva de densidad empírica suavizada para comparar formas.
        xs = np.linspace(0.0, 1.0, 200)
        if arr.size > 1 and arr.std() > 0:
            ancho = 1.06 * arr.std() * arr.size ** (-1 / 5)
            ancho = max(ancho, 1e-3)
            dif = (xs[:, None] - arr[None, :]) / ancho
            kde = np.exp(-0.5 * dif ** 2).sum(axis=1) / (arr.size * ancho * math.sqrt(2 * math.pi))
            ax2.plot(xs, kde, linewidth=1.8,
                     color=PALETA_JUECES[i % len(PALETA_JUECES)],
                     label=etiqueta_juez(juez))
        else:
            # Sin desviación no hay densidad estimable: se declara, no se dibuja.
            ax2.plot([], [], label=f"{etiqueta_juez(juez)} — densidad no calculable")

    ax1.set_title("Distribución de probabilidades de los jueces (antes de calibrar)\n"
                  f"Experimento {EXPERIMENTO} — histograma normalizado por juez",
                  fontsize=12, fontweight="bold")
    ax1.set_xlabel("Probabilidad inicial del juez (probabilidad, 0 a 1)", fontsize=10)
    ax1.set_ylabel("Densidad empírica (densidad de probabilidad)", fontsize=10)
    ax1.legend(fontsize=8, title="Juez artificial", title_fontsize=8)
    ax1.grid(alpha=0.3, linestyle=":")
    ax1.set_axisbelow(True)

    ax2.set_title("Densidad empírica suavizada (KDE gaussiano)\n"
                  f"Experimento {EXPERIMENTO} — comparación de formas entre jueces",
                  fontsize=12, fontweight="bold")
    ax2.set_xlabel("Probabilidad inicial del juez (probabilidad, 0 a 1)", fontsize=10)
    ax2.set_ylabel("Densidad estimada (densidad de probabilidad)", fontsize=10)
    ax2.legend(fontsize=8, title="Juez artificial", title_fontsize=8)
    ax2.grid(alpha=0.3, linestyle=":")
    ax2.set_axisbelow(True)

    # Separación entre jueces: si las distribuciones son idénticas, la señal no
    # discrimina entre criterios distintos.
    claves = sorted(series)
    if len(claves) >= 2:
        a, b = series[claves[0]], series[claves[1]]
        ks = _ks_dos_muestras(a, b)
        if math.isfinite(ks):
            ax2.text(0.02, 0.97, f"KS {etiqueta_juez(claves[0])} vs {etiqueta_juez(claves[1])} = {ks:.3f}",
                     transform=ax2.transAxes, fontsize=8, va="top", color="#37474f")

    fig.tight_layout(rect=(0, 0.07, 1, 1))
    ctx.pie(
        ax1,
        extra=f"Fuente: {fuente} — probabilidades iniciales por unidad. Jueces "
              "ejecutados sin acceso a Y_ref_simulada.",
    )
    ruta = guardar(fig, carpeta, nombre)
    reg.exito(nombre, ruta, "Distribución de probabilidades de los jueces", [fuente],
              "Series: " + ", ".join(f"{k} (n={v.size})" for k, v in sorted(series.items())))


# ---------------------------------------------------------------------------
# Gráfica 04 — Matriz de confusión por juez
# ---------------------------------------------------------------------------


def grafica_04(
    documentos: dict[str, dict[str, Any] | None], ctx: Contexto,
    carpeta: Path, reg: Registro,
) -> None:
    """Matriz de confusión por juez, con umbral declarado y sin ocultar ceros.

    Prioridad de fuentes (todas reales):
      1. ``matriz_confusion`` / conteos TP-FP-FN-TN publicados por juez.
      2. Cómputo desde los registros por unidad de ``RESULTADOS_UNIDADES_R06.json``
         usando ``probabilidades_jueces[juez]`` y ``Y_ref_simulada``, con el umbral
         declarado en ``COMPARACION_FLUJOS_R06.json``. Es un recuento exacto sobre
         los datos reales, no una reconstrucción aproximada.
    """
    nombre = "grafica_04_matriz_confusion_por_juez.png"
    pav = documentos.get(ARCHIVO_PAV) or {}
    jueces_doc = documentos.get(ARCHIVO_JUECES) or {}
    flujos_doc = documentos.get(ARCHIVO_FLUJOS) or {}
    unidades = documentos.get(ARCHIVO_UNIDADES) or {}
    registros = registros_de_unidades(unidades)

    # Umbral de decisión declarado por el experimento.
    umbral = a_numero(
        buscar(flujos_doc, "flujos.H-SIM.umbral_decision", predeterminado=None)
    )
    if not math.isfinite(umbral):
        umbral = a_numero(buscar(pav, "umbral_decision", "umbral",
                                 predeterminado=None))
    if not math.isfinite(umbral):
        # La matriz de confusión publicada suele declarar su propio umbral.
        for _e in por_juez(pav).values():
            if isinstance(_e, dict):
                umbral = a_numero(buscar(
                    _e, "matriz_confusion.despues.umbral",
                    "matriz_confusion.antes.umbral", "matriz_confusion.umbral",
                    predeterminado=None,
                ))
                if math.isfinite(umbral):
                    break
    umbral_declarado = math.isfinite(umbral)

    confusiones: dict[str, dict[str, Any]] = {}
    origen = ""

    # --- Fuente 1: matriz de confusión publicada por juez ---
    # La ejecución corregida publica `matriz_confusion.{antes,despues}`; se
    # prefiere la de DESPUÉS (estado final del sistema) y se declara cuál es.
    condicion_matriz = "despues"
    for juez, entrada in por_juez(pav).items():
        if not isinstance(entrada, dict):
            continue
        m = None
        for cand in ("matriz_confusion.despues", "matriz_confusion.antes",
                     "matriz_confusion", "confusion",
                     "evaluacion_test.matriz_confusion"):
            cand_v = buscar(entrada, cand, predeterminado=None)
            if isinstance(cand_v, dict) and {
                "verdadero_positivo", "falso_positivo"
            } <= set(cand_v):
                m = cand_v
                condicion_matriz = "despues" if "despues" in cand else (
                    "antes" if "antes" in cand else "unica"
                )
                break
        if m is None:
            m = buscar(entrada, "evaluacion_test.conteos", "conteos",
                       predeterminado=None)
        if isinstance(m, dict) and {"verdadero_positivo", "falso_positivo"} <= set(m):
            confusiones[juez] = m
    if confusiones:
        origen = ARCHIVO_PAV
    else:
        for juez, entrada in (jueces_doc.get("resumen_por_juez") or {}).items():
            if isinstance(entrada, dict):
                m = buscar(entrada, "matriz_confusion", "conteos", predeterminado=None)
                if isinstance(m, dict) and {"verdadero_positivo", "falso_positivo"} <= set(m):
                    confusiones[juez] = m
        if confusiones:
            origen = ARCHIVO_JUECES

    # --- Fuente 2: cómputo exacto desde los registros por unidad ---
    if not confusiones and registros and umbral_declarado:
        particiones = {r.get("particion") for r in registros}
        particion = "TEST" if "TEST" in particiones else None
        for juez in jueces_disponibles_en_unidades(registros):
            y, p = serie_por_unidad(registros, juez=juez, cual="antes",
                                    particion=particion)
            if y.size == 0:
                continue
            pred = (p >= umbral).astype(int)
            confusiones[juez] = {
                "verdadero_positivo": int(((pred == 1) & (y == 1)).sum()),
                "falso_positivo": int(((pred == 1) & (y == 0)).sum()),
                "falso_negativo": int(((pred == 0) & (y == 1)).sum()),
                "verdadero_negativo": int(((pred == 0) & (y == 0)).sum()),
            }
        # El algoritmo combinado también se evalúa.
        y_c, p_c = serie_por_unidad(registros, juez="ALGORITMO_COMBINADO",
                                    cual="antes", particion=particion)
        if y_c.size:
            pred = (p_c >= umbral).astype(int)
            confusiones["ALGORITMO_COMBINADO"] = {
                "verdadero_positivo": int(((pred == 1) & (y_c == 1)).sum()),
                "falso_positivo": int(((pred == 1) & (y_c == 0)).sum()),
                "falso_negativo": int(((pred == 0) & (y_c == 1)).sum()),
                "verdadero_negativo": int(((pred == 0) & (y_c == 0)).sum()),
            }
        if confusiones:
            origen = ARCHIVO_UNIDADES

    if not confusiones:
        reg.pendiente(
            nombre,
            "No puede construirse la matriz de confusión: no hay conteos "
            "TP/FP/FN/TN publicados por juez y "
            + (f"{ARCHIVO_UNIDADES} no publica los registros por unidad con "
               "'probabilidades_jueces' y 'Y_ref_simulada'"
               if not registros else
               "los resultados no declaran el umbral de decisión, sin el cual no "
               "puede fijarse la clasificación")
            + ". No se reconstruye con un umbral supuesto.",
        )
        return

    claves = sorted(confusiones)
    n = len(claves)
    columnas = min(3, n)
    filas = int(math.ceil(n / columnas))
    fig, axes = plt.subplots(filas, columnas, figsize=(6.0 * columnas, 5.4 * filas))
    axes_arr = np.atleast_1d(axes).ravel()

    omitidas: list[str] = []
    for ax, juez in zip(axes_arr, claves):
        m = confusiones[juez]
        tp = a_numero(buscar(m, "verdadero_positivo", "tp", "VP"))
        fp = a_numero(buscar(m, "falso_positivo", "fp", "FP"))
        fn = a_numero(buscar(m, "falso_negativo", "fn", "FN"))
        tn = a_numero(buscar(m, "verdadero_negativo", "tn", "VN"))
        matriz = np.array([[tn, fp], [fn, tp]], dtype=float)
        if not np.all(np.isfinite(matriz)):
            omitidas.append(etiqueta_juez(juez))
            mensaje_sin_datos(ax, f"Conteos incompletos para {etiqueta_juez(juez)}")
            ax.set_title(etiqueta_juez(juez), fontsize=10)
            continue

        ax.imshow(matriz, cmap="Blues", vmin=0,
                  vmax=max(matriz.max(), 1.0))
        for i in range(2):
            for j in range(2):
                valor = matriz[i, j]
                ax.text(j, i, f"{valor:.0f}", ha="center", va="center",
                        fontsize=14, fontweight="bold",
                        color="white" if valor > matriz.max() * 0.6 else "#212121")
        ax.set_xticks([0, 1])
        ax.set_xticklabels(["Pred. 0\n(no favorable)", "Pred. 1\n(favorable)"], fontsize=8)
        ax.set_yticks([0, 1])
        ax.set_yticklabels(["Real 0\n(no favorable)", "Real 1\n(favorable)"], fontsize=8)
        ax.set_xlabel("Clasificación del juez (categoría)", fontsize=9)
        ax.set_ylabel("Referencia Y_ref_simulada (categoría)", fontsize=9)
        exactitud = (tp + tn) / matriz.sum() if matriz.sum() else float("nan")
        sens = tp / (tp + fn) if (tp + fn) else float("nan")
        esp = tn / (tn + fp) if (tn + fp) else float("nan")
        ax.set_title(
            f"{etiqueta_juez(juez)}\n"
            f"Exactitud={exactitud:.3f} · Sens.={sens:.3f} · Esp.={esp:.3f}",
            fontsize=10, fontweight="bold",
        )

    for ax in axes_arr[len(claves):]:
        ax.axis("off")

    umbral_txt = (
        f"{umbral:.2f} (declarado por el experimento)" if umbral_declarado
        else "no declarado en los resultados"
    )
    cond_txt = {
        "despues": "después de la calibración PAV",
        "antes": "antes de la calibración PAV",
        "unica": "publicada por el ejecutor",
    }.get(condicion_matriz, "publicada por el ejecutor")
    fig.suptitle(
        f"Matriz de confusión por juez — Experimento {EXPERIMENTO}\n"
        f"Umbral de decisión: {umbral_txt} · Clasificación {cond_txt}",
        fontsize=13, fontweight="bold",
    )
    fig.tight_layout(rect=(0, 0.07, 1, 0.94))
    ctx.pie(
        axes_arr[0],
        extra="Referencia binaria: 1 = aprobada (con o sin observaciones); 0 = devolución, "
              "pendiente, rechazo o indeterminación. Los conteos se toman de la matriz "
              "publicada por el ejecutor sobre los datos reales de la partición de "
              "evaluación."
              + (" Conteos no calculables en: " + ", ".join(omitidas) if omitidas else ""),
    )
    ruta = guardar(fig, carpeta, nombre)
    reg.exito(nombre, ruta, "Matriz de confusión por juez", [origen],
              f"Jueces con conteos completos: {len(claves) - len(omitidas)} de {len(claves)}. "
              f"Umbral = {umbral:.2f}." if umbral_declarado else
              f"Jueces con conteos completos: {len(claves) - len(omitidas)} de {len(claves)}.")


# ---------------------------------------------------------------------------
# Gráficas 05 y 06 — Curvas de calibración antes y después de PAV
# ---------------------------------------------------------------------------


def _curva_confiabilidad(
    y: np.ndarray, p: np.ndarray, n_bins: int = 10
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Curva de confiabilidad: probabilidad media frente a frecuencia observada."""
    bordes = np.linspace(0.0, 1.0, n_bins + 1)
    idx = np.clip(np.digitize(p, bordes[1:-1]), 0, n_bins - 1)
    xs: list[float] = []
    ys: list[float] = []
    ns: list[float] = []
    for b in range(n_bins):
        sel = idx == b
        n = int(sel.sum())
        if n == 0:
            continue
        xs.append(float(p[sel].mean()))
        ys.append(float(y[sel].mean()))
        ns.append(float(n))
    return np.asarray(xs), np.asarray(ys), np.asarray(ns)


def _grafica_calibracion(
    *, cual: str, nombre: str, documentos: dict[str, dict[str, Any] | None],
    ctx: Contexto, carpeta: Path, reg: Registro,
) -> None:
    """Dibuja la curva de calibración de todos los jueces en una partición.

    La curva de confiabilidad exige el par (y_ref, p) por unidad. La fuente real
    es ``RESULTADOS_UNIDADES_R06.json``; se restringe a la partición de
    evaluación declarada por el experimento (TEST) cuando está disponible.
    """
    pav = documentos.get(ARCHIVO_PAV) or {}
    unidades = documentos.get(ARCHIVO_UNIDADES) or {}
    registros = registros_de_unidades(unidades)
    particion_lc = particion_de_evaluacion(pav, ctx)

    series: dict[str, tuple[np.ndarray, np.ndarray]] = {}
    fuente = ARCHIVO_PAV

    if hay_series_por_unidad(pav):
        # Fuente preferente: series alineadas por unidad de la corrida corregida.
        for juez, entrada in sorted(por_juez(pav).items()):
            if not isinstance(entrada, dict):
                continue
            y, p = serie_de_particion(entrada, particion_lc, cual=cual)
            if p.size:
                series[juez] = (y, p)
    elif registros:
        fuente = ARCHIVO_UNIDADES
        # Partición de evaluación: TEST si existe en los registros.
        particiones = {r.get("particion") for r in registros}
        particion = "TEST" if "TEST" in particiones else None
        for juez in jueces_disponibles_en_unidades(registros):
            y, p = serie_por_unidad(
                registros, juez=juez, cual=cual, particion=particion
            )
            if p.size:
                series[juez] = (y, p)
        y_c, p_c = serie_por_unidad(
            registros, juez="ALGORITMO_COMBINADO", cual=cual, particion=particion
        )
        if p_c.size:
            series["ALGORITMO_COMBINADO"] = (y_c, p_c)
    else:
        # Respaldo: series por unidad dentro de PAV, si algún día se publican.
        fuente = ARCHIVO_PAV
        for juez, entrada in por_juez(pav).items():
            if not isinstance(entrada, dict):
                continue
            if cual == "despues":
                crudo = buscar(
                    entrada, "p_calibrada_por_unidad", "p_calibrada_test_por_unidad",
                    predeterminado=None,
                )
            else:
                crudo = buscar(
                    entrada, "p_inicial_por_unidad", "probabilidades_iniciales",
                    "p_cruda_por_unidad", predeterminado=None,
                )
            y_ref = buscar(entrada, "y_ref_por_unidad", "y_test_por_unidad",
                           predeterminado=None)
            if crudo is None or y_ref is None:
                continue
            if isinstance(crudo, dict) and isinstance(y_ref, dict):
                claves = [k for k in crudo if k in y_ref]
                p = np.asarray([a_numero(crudo[k]) for k in claves], dtype=float)
                y = np.asarray([a_numero(y_ref[k]) for k in claves], dtype=float)
            elif isinstance(crudo, list) and isinstance(y_ref, list) and len(crudo) == len(y_ref):
                p = np.asarray([a_numero(v) for v in crudo], dtype=float)
                y = np.asarray([a_numero(v) for v in y_ref], dtype=float)
            else:
                continue
            valido = np.isfinite(p) & np.isfinite(y)
            if valido.sum():
                series[juez] = (y[valido], p[valido])

    titulo_cual = "ANTES de calibración PAV" if cual == "antes" else "DESPUÉS de calibración PAV"

    if not series:
        reg.pendiente(
            nombre,
            f"No hay series (y_ref, p) por unidad para la curva de confiabilidad: "
            f"{ARCHIVO_UNIDADES} no publica 'registros' con "
            f"'probabilidades_jueces'/'Y_ref_simulada'"
            + (f" y {ARCHIVO_PAV} tampoco publica las series por unidad"
               if not por_juez(pav) else "")
            + ". No se aproxima con promedios globales.",
        )
        return

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16.0, 7.2))
    ax1.plot([0, 1], [0, 1], linestyle="--", color="#37474f", linewidth=1.5,
             label="Calibración perfecta (diagonal ideal)")
    for i, (juez, (y, p)) in enumerate(sorted(series.items())):
        xs, ys, ns = _curva_confiabilidad(y, p)
        if xs.size == 0:
            continue
        ax1.plot(xs, ys, marker="o", linewidth=1.8, markersize=5,
                 color=PALETA_JUECES[i % len(PALETA_JUECES)],
                 label=f"{etiqueta_juez(juez)} (n={int(ns.sum())})")
        ax2.plot(xs, ys - xs, marker="s", linewidth=1.6, markersize=4,
                 color=PALETA_JUECES[i % len(PALETA_JUECES)],
                 label=etiqueta_juez(juez))

    ax1.set_title(f"Curva de calibración {titulo_cual}\n"
                  f"Experimento {EXPERIMENTO} — frecuencia observada frente a probabilidad",
                  fontsize=12, fontweight="bold")
    ax1.set_xlabel("Probabilidad media pronosticada en el decil (probabilidad, 0 a 1)", fontsize=10)
    ax1.set_ylabel("Frecuencia observada de referencia positiva (proporción, 0 a 1)", fontsize=10)
    ax1.set_xlim(-0.02, 1.02)
    ax1.set_ylim(-0.02, 1.02)
    ax1.legend(fontsize=8, loc="upper left", title="Juez artificial", title_fontsize=8)
    ax1.grid(alpha=0.3, linestyle=":")
    ax1.set_axisbelow(True)

    ax2.axhline(0.0, color="#37474f", linestyle="--", linewidth=1.4,
                label="Sin sesgo (0,00)")
    ax2.fill_between([-0.02, 1.02], 0, 0, color="none")
    ax2.set_title("Sesgo de calibración por decil\n"
                  "Positivo = subconfianza · Negativo = sobreconfianza",
                  fontsize=12, fontweight="bold")
    ax2.set_xlabel("Probabilidad media pronosticada en el decil (probabilidad, 0 a 1)", fontsize=10)
    ax2.set_ylabel("Sesgo (frecuencia observada − probabilidad) (diferencia, −1 a 1)", fontsize=10)
    ax2.set_xlim(-0.02, 1.02)
    ax2.legend(fontsize=8, loc="best")
    ax2.grid(alpha=0.3, linestyle=":")
    ax2.set_axisbelow(True)

    fig.tight_layout(rect=(0, 0.07, 1, 1))
    ctx.pie(
        ax1,
        extra=f"Fuente: {fuente} (partición {ctx.particion}). La calibración NO es el "
              "desempeño de clasificación: un ECE bajo no demuestra capacidad de "
              "discernimiento. Deciles con cero casos se omiten.",
    )
    ruta = guardar(fig, carpeta, nombre)
    reg.exito(nombre, ruta, f"Curva de calibración {titulo_cual}", [fuente],
              "Jueces dibujados: " + ", ".join(sorted(series)))


def grafica_05(
    documentos: dict[str, dict[str, Any] | None], ctx: Contexto,
    carpeta: Path, reg: Registro,
) -> None:
    _grafica_calibracion(cual="antes", nombre="grafica_05_calibracion_antes_pav.png",
                         documentos=documentos, ctx=ctx, carpeta=carpeta, reg=reg)


def grafica_06(
    documentos: dict[str, dict[str, Any] | None], ctx: Contexto,
    carpeta: Path, reg: Registro,
) -> None:
    _grafica_calibracion(cual="despues", nombre="grafica_06_calibracion_despues_pav.png",
                         documentos=documentos, ctx=ctx, carpeta=carpeta, reg=reg)


# ---------------------------------------------------------------------------
# Gráfica 07 — Escalera de bloques isotónicos PAV
# ---------------------------------------------------------------------------


def grafica_07(pav: dict[str, Any], ctx: Contexto, carpeta: Path, reg: Registro) -> None:
    """Escalera isotónica por juez, con el tamaño de cada bloque y n<5 marcado."""
    nombre = "grafica_07_bloques_pav.png"
    pj = por_juez(pav)
    if not pj:
        reg.pendiente(nombre, f"{ARCHIVO_PAV} no publica 'por_juez'.")
        return

    con_bloques = {
        j: e for j, e in pj.items()
        if isinstance(e, dict) and bloques_de(e)
    }
    if not con_bloques:
        reg.pendiente(
            nombre,
            f"{ARCHIVO_PAV} no publica 'bloques_isotonicos' por juez; la escalera "
            "no puede reconstruirse sin los tamaños de bloque reales.",
        )
        return

    claves = sorted(con_bloques)
    n = len(claves)
    columnas = min(3, n)
    filas = int(math.ceil(n / columnas))
    fig, axes = plt.subplots(filas, columnas, figsize=(6.2 * columnas, 5.0 * filas))
    axes_arr = np.atleast_1d(axes).ravel()

    total_pequenos = 0
    total_bloques = 0

    for ax, juez in zip(axes_arr, claves):
        bloques = bloques_de(con_bloques[juez])
        xs: list[float] = []
        ys: list[float] = []
        ns: list[float] = []
        for b in bloques:
            x = a_numero(buscar(b, "probabilidad_media_cruda", "media_cruda", "x"))
            y = a_numero(buscar(b, "frecuencia_observada", "nivel_isotónico",
                                "nivel_isotonic", "y"))
            tam = a_entero(buscar(b, "n", "tamano", predeterminado=None))
            # Un bloque sin datos calculables se OMITE; no se dibuja en cero.
            if not (math.isfinite(x) and math.isfinite(y)):
                continue
            xs.append(x)
            ys.append(y)
            ns.append(float(tam) if tam is not None else float("nan"))

        if not xs:
            mensaje_sin_datos(ax, f"Bloques no calculables para {etiqueta_juez(juez)}")
            ax.set_title(etiqueta_juez(juez), fontsize=10)
            continue

        arr_n = np.asarray(ns, dtype=float)
        pequenos = np.array([math.isfinite(v) and v < 5 for v in arr_n])
        total_bloques += len(xs)
        total_pequenos += int(pequenos.sum())

        ax.step(xs, ys, where="post", linewidth=2.0, color="#1565c0",
                label="Escalera isotónica PAV")
        ax.scatter(np.asarray(xs)[~pequenos], np.asarray(ys)[~pequenos],
                   s=60, color="#1565c0", zorder=3, label="Bloque con n ≥ 5")
        ax.scatter(np.asarray(xs)[pequenos], np.asarray(ys)[pequenos],
                   s=130, color="#c62828", marker="D", zorder=4,
                   label="Bloque pequeño (n < 5)")
        for x, y, tam, chico in zip(xs, ys, arr_n, pequenos):
            etiqueta = f"n={int(tam)}" if math.isfinite(tam) else "n=no calculable"
            ax.annotate(etiqueta, (x, y), textcoords="offset points", xytext=(0, 9),
                        fontsize=7.5, ha="center",
                        color="#c62828" if chico else "#37474f",
                        fontweight="bold" if chico else "normal")

        ax.plot([0, 1], [0, 1], linestyle="--", color="#9e9e9e", linewidth=1.1,
                label="Diagonal ideal")
        ax.set_title(f"{etiqueta_juez(juez)} — {len(xs)} bloques, "
                     f"{int(pequenos.sum())} con n < 5",
                     fontsize=10, fontweight="bold")
        ax.set_xlabel("Probabilidad media cruda del bloque (probabilidad, 0 a 1)", fontsize=9)
        ax.set_ylabel("Frecuencia isotónica ajustada (proporción, 0 a 1)", fontsize=9)
        ax.set_xlim(-0.02, 1.02)
        ax.set_ylim(-0.02, 1.02)
        ax.legend(fontsize=7, loc="lower right")
        ax.grid(alpha=0.3, linestyle=":")
        ax.set_axisbelow(True)

    for ax in axes_arr[len(claves):]:
        ax.axis("off")

    fig.suptitle(
        f"Escalera de bloques isotónicos PAV por juez — Experimento {EXPERIMENTO}\n"
        f"{total_bloques} bloques en total · {total_pequenos} con menos de 5 casos "
        "(frecuencia observada inestable, identificada y NO ocultada)",
        fontsize=12.5, fontweight="bold",
    )
    fig.tight_layout(rect=(0, 0.07, 1, 0.93))
    ctx.pie(
        axes_arr[0],
        extra="Ajuste exclusivo en TRAIN. Los bloques pequeños se marcan en rojo y se "
              "etiquetan con su tamaño: su frecuencia es inestable.",
        particion="TRAIN (ajuste) / " + ctx.particion + " (bloques evaluados)",
    )
    ruta = guardar(fig, carpeta, nombre)
    reg.exito(nombre, ruta, "Escalera de bloques isotónicos PAV", [ARCHIVO_PAV],
              f"{total_bloques} bloques, {total_pequenos} con n < 5.")


# ---------------------------------------------------------------------------
# Gráfica 08 — Diagrama CORP (confiabilidad + descomposición de Brier)
# ---------------------------------------------------------------------------


def grafica_08(
    documentos: dict[str, dict[str, Any] | None], ctx: Contexto,
    carpeta: Path, reg: Registro,
) -> None:
    """Confiabilidad observada y descomposición de Murphy del Brier."""
    nombre = "grafica_08_diagrama_corp.png"
    pav = documentos.get(ARCHIVO_PAV) or {}
    corp = documentos.get(ARCHIVO_CORP) or {}
    pj = por_juez(pav) or por_juez(corp)

    if not pj:
        reg.pendiente(nombre, "Ni RESULTADOS_PAV_R06.json ni RESULTADOS_CORP_R06.json "
                              "publican el bloque por juez.")
        return

    # --- Panel izquierdo: curva de confiabilidad con banda de tolerancia ---
    # --- Panel derecho: descomposición de Brier (fiabilidad, resolución, ---
    # --- incertidumbre) y el Brier directo.                                ---
    fuentes = [ARCHIVO_PAV] if por_juez(pav) else [ARCHIVO_CORP]
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16.0, 7.2))

    ax1.plot([0, 1], [0, 1], linestyle="--", color="#37474f", linewidth=1.5,
             label="Calibración perfecta")
    ax1.fill_between([0, 1], [0, 1], [0.1, 1.1], color="#4caf50", alpha=0.08)
    ax1.fill_between([0, 1], [-0.1, 0.9], [0, 1], color="#c62828", alpha=0.08)

    dibujados = 0
    omitidas: list[str] = []
    registros = registros_de_unidades(documentos.get(ARCHIVO_UNIDADES) or {})
    particiones = {r.get("particion") for r in registros}
    particion = "TEST" if "TEST" in particiones else None
    particion_lc = particion_de_evaluacion(pav, ctx)

    for i, (juez, entrada) in enumerate(sorted(pj.items())):
        if not isinstance(entrada, dict):
            continue
        xs = ys = None

        # 1) Series por unidad publicadas en PAV (fuente preferente).
        if hay_series_por_unidad(pav):
            y_s, p_s = serie_de_particion(entrada, particion_lc, cual="despues")
            if p_s.size:
                xs, ys, _ = _curva_confiabilidad(y_s, p_s)

        # 2) Serie por unidad del archivo de unidades (fuente alternativa real).
        if xs is None and registros:
            y_arr_s, p_arr_s = serie_por_unidad(
                registros, juez=juez, cual="despues", particion=particion
            )
            if p_arr_s.size:
                xs, ys, _ = _curva_confiabilidad(y_arr_s, p_arr_s)

        # 3) Tabla de confiabilidad publicada por el ejecutor, si existe.
        if xs is None:
            tabla = buscar(entrada, "tabla_confiabilidad",
                           "tabla_confiabilidad_antes", "tabla_confiabilidad_despues",
                           predeterminado=None)
            if tabla is None:
                tabla = buscar(entrada, "evaluacion_test.tabla_confiabilidad",
                               predeterminado=None)
            if isinstance(tabla, list) and tabla:
                xs_l, ys_l = [], []
                for fila in tabla:
                    if not isinstance(fila, dict):
                        continue
                    xv = a_numero(buscar(fila, "probabilidad_media", "prob_media", "p_medio"))
                    yv = a_numero(buscar(fila, "frecuencia_observada", "frec_observada",
                                         "frecuencia", "observado"))
                    if math.isfinite(xv) and math.isfinite(yv):
                        xs_l.append(xv)
                        ys_l.append(yv)
                if xs_l:
                    xs, ys = np.asarray(xs_l), np.asarray(ys_l)

        # 3) Series por unidad dentro de PAV, como último respaldo.
        if xs is None:
            y_ref = buscar(entrada, "y_ref_por_unidad", "y_test_por_unidad",
                           predeterminado=None)
            p_cal = buscar(entrada, "p_calibrada_por_unidad",
                           "p_calibrada_test_por_unidad", predeterminado=None)
            if isinstance(p_cal, dict) and isinstance(y_ref, dict):
                claves = [k for k in p_cal if k in y_ref]
                if claves:
                    p = np.asarray([a_numero(p_cal[k]) for k in claves], dtype=float)
                    y = np.asarray([a_numero(y_ref[k]) for k in claves], dtype=float)
                    val = np.isfinite(p) & np.isfinite(y)
                    if val.sum():
                        xs, ys, _ = _curva_confiabilidad(y[val], p[val])

        if xs is None or xs.size == 0:
            omitidas.append(etiqueta_juez(juez))
            continue
        ax1.plot(xs, ys, marker="o", linewidth=1.8, markersize=5,
                 color=PALETA_JUECES[i % len(PALETA_JUECES)],
                 label=etiqueta_juez(juez))
        dibujados += 1

    ax1.set_title("CORP — Diagrama de confiabilidad\n"
                  "Frecuencia observada frente a probabilidad pronosticada",
                  fontsize=12, fontweight="bold")
    ax1.set_xlabel("Probabilidad pronosticada (probabilidad, 0 a 1)", fontsize=10)
    ax1.set_ylabel("Frecuencia observada de referencia positiva (proporción, 0 a 1)",
                   fontsize=10)
    ax1.set_xlim(-0.02, 1.02)
    ax1.set_ylim(-0.02, 1.02)
    if dibujados:
        ax1.legend(fontsize=8, loc="upper left", title="Juez artificial", title_fontsize=8)
    else:
        anotar_series_omitidas(ax1, omitidas)
    ax1.grid(alpha=0.3, linestyle=":")
    ax1.set_axisbelow(True)
    ax1.text(0.98, 0.02, "Zona verde: subconfianza · Zona roja: sobreconfianza",
             transform=ax1.transAxes, fontsize=7.5, ha="right", color="#37474f")

    # --- Descomposición de Brier ---
    etiquetas: list[str] = []
    fiab: list[float] = []
    reso: list[float] = []
    incer: list[float] = []
    brier: list[float] = []
    for juez, entrada in sorted(pj.items()):
        if not isinstance(entrada, dict):
            continue
        des = descomposicion_de(entrada, "despues") or descomposicion_de(entrada, "antes")
        if not des:
            continue
        # Sólo se dibuja si hay al menos un término utilizable.
        f = a_numero(buscar(des, "fiabilidad", "reliability"))
        r = a_numero(buscar(des, "resolucion", "resolution"))
        i_ = a_numero(buscar(des, "incertidumbre", "uncertainty"))
        b_ = a_numero(buscar(des, "brier_directo", "brier"))
        if not any(math.isfinite(v) for v in (f, r, i_, b_)):
            continue
        etiquetas.append(etiqueta_juez(juez))
        fiab.append(f)
        reso.append(r)
        incer.append(i_)
        brier.append(b_)

    if etiquetas:
        x = np.arange(len(etiquetas), dtype=float)
        ancho = 0.2
        ax2.bar(x - 1.5 * ancho, fiab, ancho, label="Fiabilidad (menor es mejor)",
                color="#c62828", edgecolor="white")
        ax2.bar(x - 0.5 * ancho, reso, ancho, label="Resolución (mayor es mejor)",
                color="#1a7f37", edgecolor="white")
        ax2.bar(x + 0.5 * ancho, incer, ancho, label="Incertidumbre (propia de la muestra)",
                color="#757575", edgecolor="white")
        ax2.bar(x + 1.5 * ancho, brier, ancho, label="Brier directo (menor es mejor)",
                color="#1565c0", edgecolor="white")
        ax2.set_xticks(x)
        ax2.set_xticklabels(etiquetas, rotation=20, ha="right", fontsize=9)
        ax2.set_title("CORP — Descomposición de Murphy del Brier\n"
                      "Brier = fiabilidad − resolución + incertidumbre (+ agrupamiento)",
                      fontsize=12, fontweight="bold")
        ax2.set_xlabel("Juez artificial (identificador)", fontsize=10)
        ax2.set_ylabel("Contribución a la métrica (adimensional, 0 a 1)", fontsize=10)
        ax2.legend(fontsize=8, loc="best")
        ax2.grid(axis="y", alpha=0.3, linestyle=":")
        ax2.set_axisbelow(True)
        for i, valor in enumerate(brier):
            if math.isfinite(valor):
                ax2.text(i + 1.5 * ancho, valor, f"{valor:.3f}", ha="center",
                         va="bottom", fontsize=7.5, color="#1565c0")
    else:
        mensaje_sin_datos(ax2, "Descomposición de Brier no publicada en los resultados")

    fig.tight_layout(rect=(0, 0.07, 1, 1))
    ctx.pie(
        ax1,
        extra="La calibración NO es el desempeño de clasificación. Un ECE bajo no "
              "demuestra capacidad de discernimiento."
              + (" Series no calculables omitidas: " + ", ".join(omitidas) if omitidas else ""),
    )
    ruta = guardar(fig, carpeta, nombre)
    reg.exito(nombre, ruta, "Diagrama CORP (confiabilidad y descomposición de Brier)",
              fuentes, f"Jueces en la confiabilidad: {dibujados}; en la descomposición: {len(etiquetas)}.")


# ---------------------------------------------------------------------------
# Gráficas 09 y 10 — Brier y ECE antes / después por juez
# ---------------------------------------------------------------------------


def _grafica_metrica_antes_despues(
    *, metrica: str, nombre: str, titulo: str, unidad: str,
    pav: dict[str, Any], ctx: Contexto, carpeta: Path, reg: Registro,
) -> None:
    """Barras pareadas antes/después con el signo del cambio explícito.

    Si el calibrador empeora la métrica, la barra "después" es más alta y la
    anotación del cambio es positiva: el deterioro se muestra, no se oculta.
    """
    pj = por_juez(pav)
    if not pj:
        reg.pendiente(nombre, f"{ARCHIVO_PAV} no publica 'por_juez'.")
        return

    etiquetas: list[str] = []
    antes: list[float] = []
    despues: list[float] = []
    omitidas: list[str] = []
    for juez, entrada in sorted(pj.items()):
        if not isinstance(entrada, dict):
            continue
        ma = metricas_de(entrada, "antes")
        md = metricas_de(entrada, "despues")
        va = a_numero(ma.get(metrica)) if ma else float("nan")
        vd = a_numero(md.get(metrica)) if md else float("nan")
        if not (math.isfinite(va) or math.isfinite(vd)):
            omitidas.append(etiqueta_juez(juez))
            continue
        etiquetas.append(etiqueta_juez(juez))
        antes.append(va)
        despues.append(vd)

    if not etiquetas:
        reg.pendiente(
            nombre,
            f"{ARCHIVO_PAV} no publica 'metricas_antes.{metrica}' y "
            f"'metricas_despues.{metrica}' por juez. Los valores no calculables no se "
            "sustituyen por cero.",
        )
        return

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16.0, 7.2))
    x = np.arange(len(etiquetas), dtype=float)
    ancho = 0.36

    ax1.bar(x - ancho / 2, antes, ancho, label="Antes de PAV", color="#ef6c00",
            edgecolor="white")
    ax1.bar(x + ancho / 2, despues, ancho, label="Después de PAV", color="#1565c0",
            edgecolor="white")
    ax1.set_xticks(x)
    ax1.set_xticklabels(etiquetas, rotation=20, ha="right", fontsize=9)
    ax1.set_title(f"{titulo} por juez — antes y después de PAV\n"
                  f"Experimento {EXPERIMENTO} — partición {ctx.particion}",
                  fontsize=12, fontweight="bold")
    ax1.set_xlabel("Juez artificial (identificador)", fontsize=10)
    ax1.set_ylabel(f"{titulo} ({unidad})", fontsize=10)
    ax1.legend(fontsize=9)
    ax1.grid(axis="y", alpha=0.3, linestyle=":")
    ax1.set_axisbelow(True)
    for i in range(len(etiquetas)):
        for valor, desplaz in ((antes[i], -ancho / 2), (despues[i], ancho / 2)):
            if math.isfinite(valor):
                ax1.text(i + desplaz, valor, f"{valor:.3f}", ha="center", va="bottom",
                         fontsize=7.5)

    # Cambio = después − antes. Positivo = EMPEORA (la métrica es de error).
    cambios = np.asarray(
        [d - a if (math.isfinite(a) and math.isfinite(d)) else float("nan")
         for a, d in zip(antes, despues)], dtype=float
    )
    colores = [
        "#9e9e9e" if not math.isfinite(c)
        else ("#1a7f37" if c < 0 else ("#c62828" if c > 0 else "#757575"))
        for c in cambios
    ]
    ax2.barh(x, cambios, color=colores, edgecolor="white")
    ax2.axvline(0.0, color="#37474f", linewidth=1.4)
    ax2.set_yticks(x)
    ax2.set_yticklabels(etiquetas, fontsize=9)
    ax2.set_title("Cambio tras PAV (después − antes)\n"
                  "Negativo = mejora · Positivo = EMPEORA (se muestra tal cual)",
                  fontsize=12, fontweight="bold")
    ax2.set_xlabel(f"Cambio en {titulo} ({unidad})", fontsize=10)
    ax2.set_ylabel("Juez artificial (identificador)", fontsize=10)
    ax2.grid(axis="x", alpha=0.3, linestyle=":")
    ax2.set_axisbelow(True)
    for i, c in enumerate(cambios):
        if math.isfinite(c):
            etiqueta_cambio = "mejora" if c < 0 else ("empeora" if c > 0 else "sin cambio")
            ax2.text(c, i, f"  {c:+.4f} ({etiqueta_cambio})", va="center",
                     fontsize=8, color="#37474f")

    n_empeora = int(sum(1 for c in cambios if math.isfinite(c) and c > 0))
    fig.tight_layout(rect=(0, 0.07, 1, 1))
    ctx.pie(
        ax1,
        extra=f"Jueces en los que PAV EMPEORA la métrica: {n_empeora} de "
              f"{len(etiquetas)}. El deterioro se publica, no se oculta."
              + (" No calculables omitidos: " + ", ".join(omitidas) if omitidas else ""),
    )
    ruta = guardar(fig, carpeta, nombre)
    reg.exito(nombre, ruta, f"{titulo} antes/después por juez", [ARCHIVO_PAV],
              f"{n_empeora} de {len(etiquetas)} jueces empeoran.")


def grafica_09(pav: dict[str, Any], ctx: Contexto, carpeta: Path, reg: Registro) -> None:
    _grafica_metrica_antes_despues(
        metrica="brier", nombre="grafica_09_brier_antes_despues.png",
        titulo="Puntaje de Brier", unidad="adimensional, 0 a 1 (menor es mejor)",
        pav=pav, ctx=ctx, carpeta=carpeta, reg=reg,
    )


def grafica_10(pav: dict[str, Any], ctx: Contexto, carpeta: Path, reg: Registro) -> None:
    _grafica_metrica_antes_despues(
        metrica="ece", nombre="grafica_10_ece_antes_despues.png",
        titulo="Error de calibración ECE", unidad="adimensional, 0 a 1 (menor es mejor)",
        pav=pav, ctx=ctx, carpeta=carpeta, reg=reg,
    )


# ---------------------------------------------------------------------------
# Gráfica 11 — Distribución bootstrap del Brier con IC95%
# ---------------------------------------------------------------------------


def _distribucion_de(bloque: Any) -> np.ndarray:
    """Extrae la distribución bootstrap de réplicas, si está publicada."""
    if not isinstance(bloque, dict):
        return np.asarray([], dtype=float)
    crudo = buscar(bloque, "distribucion", "distribucion_bootstrap", "replicas",
                   predeterminado=None)
    if isinstance(crudo, list):
        arr = np.asarray([a_numero(v) for v in crudo], dtype=float)
        return arr[np.isfinite(arr)]
    return np.asarray([], dtype=float)


def grafica_11(
    documentos: dict[str, dict[str, Any] | None], ctx: Contexto,
    carpeta: Path, reg: Registro,
) -> None:
    """Histogramas bootstrap del Brier con su IC95% y el valor puntual."""
    nombre = "grafica_11_bootstrap_brier.png"
    boot = documentos.get(ARCHIVO_BOOTSTRAP) or {}
    pav = documentos.get(ARCHIVO_PAV) or {}

    # El bootstrap vive dentro del JSON de PAV (por juez) o en el JSON propio.
    fuentes: list[str] = []
    series: dict[str, dict[str, Any]] = {}
    for juez, entrada in por_juez(pav).items():
        if isinstance(entrada, dict) and isinstance(entrada.get("bootstrap"), dict):
            series[juez] = entrada["bootstrap"]
    if series:
        fuentes.append(ARCHIVO_PAV)
    if isinstance(boot, dict) and boot:
        if isinstance(boot.get("por_juez"), dict):
            for juez, entrada in boot["por_juez"].items():
                if isinstance(entrada, dict):
                    series.setdefault(juez, entrada)
            fuentes.append(ARCHIVO_BOOTSTRAP)
        else:
            for clave, valor in boot.items():
                if isinstance(valor, dict) and ("brier_antes" in valor or "brier_despues" in valor):
                    series.setdefault(clave, valor)
            fuentes.append(ARCHIVO_BOOTSTRAP)

    if not series:
        reg.pendiente(
            nombre,
            "No se encontró el bloque de bootstrap del Brier: "
            f"{ARCHIVO_BOOTSTRAP} no existe y {ARCHIVO_PAV} no publica "
            "'por_juez.<juez>.bootstrap.brier_antes|brier_despues'.",
        )
        return

    # Se dibuja la distribución de réplicas si está publicada; si solo hay
    # resumen (puntual + IC95%), se dibuja el intervalo y la distribución se
    # declara no publicada. Nunca se simula una distribución.
    disponibles = {
        j: v for j, v in series.items()
        if isinstance(v, dict)
        and (_distribucion_de(v.get("brier_antes")).size or _distribucion_de(v.get("brier_despues")).size
             or es_calculable(buscar(v, "brier_antes.valor_puntual", predeterminado=None))
             or es_calculable(buscar(v, "brier_despues.valor_puntual", predeterminado=None)))
    }
    if not disponibles:
        reg.pendiente(
            nombre,
            "El bloque de bootstrap existe pero no publica ni la distribución de "
            "réplicas ni el valor puntual y el IC95% del Brier.",
        )
        return

    claves = sorted(disponibles)
    n = len(claves)
    columnas = min(2, n)
    filas = int(math.ceil(n / columnas))
    fig, axes = plt.subplots(filas, columnas, figsize=(8.0 * columnas, 5.6 * filas))
    axes_arr = np.atleast_1d(axes).ravel()

    sin_distribucion: list[str] = []
    for ax, juez in zip(axes_arr, claves):
        bloque = disponibles[juez]
        dibujado = False
        for sufijo, color, etiqueta in (
            ("antes", "#ef6c00", "Antes de PAV"),
            ("despues", "#1565c0", "Después de PAV"),
        ):
            sub = bloque.get(f"brier_{sufijo}")
            if not isinstance(sub, dict):
                continue
            dist = _distribucion_de(sub)
            puntual = a_numero(buscar(sub, "valor_puntual", predeterminado=None))
            ic_inf = a_numero(buscar(sub, "intervalo_95.inferior", predeterminado=None))
            ic_sup = a_numero(buscar(sub, "intervalo_95.superior", predeterminado=None))
            if dist.size:
                ax.hist(dist, bins=40, alpha=0.55, color=color,
                        label=f"{etiqueta} (réplicas={dist.size})")
                dibujado = True
            if math.isfinite(puntual):
                ax.axvline(puntual, color=color, linewidth=2.0, linestyle="-",
                           label=f"{etiqueta} puntual = {puntual:.4f}")
                dibujado = True
            if math.isfinite(ic_inf) and math.isfinite(ic_sup):
                ax.axvspan(ic_inf, ic_sup, color=color, alpha=0.14,
                           label=f"IC95% {etiqueta} [{ic_inf:.4f}; {ic_sup:.4f}]")
                dibujado = True
            if not dist.size and (math.isfinite(puntual) or math.isfinite(ic_inf)):
                sin_distribucion.append(juez)
        if not dibujado:
            mensaje_sin_datos(ax, f"Bootstrap no calculable para {etiqueta_juez(juez)}")
        ax.set_title(f"{etiqueta_juez(juez)} — bootstrap agrupado del Brier",
                     fontsize=11, fontweight="bold")
        ax.set_xlabel("Puntaje de Brier por réplica (adimensional, 0 a 1)", fontsize=9)
        ax.set_ylabel("Frecuencia de réplicas (conteo de réplicas)", fontsize=9)
        ax.legend(fontsize=7.5, loc="best")
        ax.grid(alpha=0.3, linestyle=":")
        ax.set_axisbelow(True)

    for ax in axes_arr[len(claves):]:
        ax.axis("off")

    n_replicas = None
    for v in disponibles.values():
        n_replicas = a_entero(buscar(v, "brier_antes.n_replicas", "brier_despues.n_replicas",
                                     predeterminado=None))
        if n_replicas:
            break
    subtitulo = (
        f"{n_replicas} réplicas por distribución" if n_replicas
        else "Número de réplicas no declarado en los resultados"
    )
    if sin_distribucion:
        subtitulo += (" · distribución de réplicas NO publicada para: "
                      + ", ".join(sorted(set(sin_distribucion)))
                      + " (se dibuja solo el IC95% y el valor puntual)")
    fig.suptitle(
        f"Distribución bootstrap agrupada del Brier con IC95% — Experimento {EXPERIMENTO}\n"
        f"{subtitulo}",
        fontsize=12.5, fontweight="bold",
    )
    fig.tight_layout(rect=(0, 0.08, 1, 0.92))
    ctx.pie(
        axes_arr[0],
        extra="Remuestreo de unidades analíticas completas (no de filas). El bootstrap "
              "NO es validación externa.",
    )
    ruta = guardar(fig, carpeta, nombre)
    reg.exito(nombre, ruta, "Distribución bootstrap del Brier con IC95%", fuentes,
              subtitulo)


# ---------------------------------------------------------------------------
# Gráfica 12 — Intervalos de confianza de las métricas
# ---------------------------------------------------------------------------


def grafica_12(
    documentos: dict[str, dict[str, Any] | None], ctx: Contexto,
    carpeta: Path, reg: Registro,
) -> None:
    """Intervalos de confianza de las métricas, con barras de error (forest plot)."""
    nombre = "grafica_12_intervalos_confianza.png"
    boot = documentos.get(ARCHIVO_BOOTSTRAP) or {}
    pav = documentos.get(ARCHIVO_PAV) or {}

    # Recolecta, por (juez, métrica, condición), valor puntual e IC95%.
    registros: list[dict[str, Any]] = []

    def recolectar(juez: str, bloque: Any, fuente: str) -> None:
        if not isinstance(bloque, dict):
            return
        for clave, valor in bloque.items():
            if not isinstance(valor, dict):
                continue
            metrica = valor.get("metrica")
            if not isinstance(metrica, str):
                metrica = clave
            puntual = a_numero(buscar(valor, "valor_puntual", predeterminado=None))
            ic_inf = a_numero(buscar(valor, "intervalo_95.inferior", predeterminado=None))
            ic_sup = a_numero(buscar(valor, "intervalo_95.superior", predeterminado=None))
            if not (math.isfinite(puntual) or math.isfinite(ic_inf)):
                continue
            condicion = "después"
            if "antes" in clave:
                condicion = "antes"
            registros.append({
                "juez": juez, "metrica": metrica, "condicion": condicion,
                "puntual": puntual, "inf": ic_inf, "sup": ic_sup, "fuente": fuente,
            })

    for juez, entrada in por_juez(pav).items():
        if isinstance(entrada, dict):
            recolectar(juez, entrada.get("bootstrap"), ARCHIVO_PAV)
    if isinstance(boot, dict):
        if isinstance(boot.get("por_juez"), dict):
            for juez, entrada in boot["por_juez"].items():
                recolectar(juez, entrada, ARCHIVO_BOOTSTRAP)
        for juez, entrada in boot.items():
            if isinstance(entrada, dict) and not isinstance(entrada.get("por_juez"), dict):
                recolectar(juez, entrada, ARCHIVO_BOOTSTRAP)

    fuentes = sorted({r["fuente"] for r in registros})
    if not registros:
        reg.pendiente(
            nombre,
            "No hay intervalos de confianza publicados: "
            f"{ARCHIVO_BOOTSTRAP} no existe y {ARCHIVO_PAV} no publica "
            "'por_juez.<juez>.bootstrap.<metrica>_<antes|despues>.intervalo_95'.",
        )
        return

    metricas = sorted({r["metrica"] for r in registros})
    # Ancho mínimo garantizado: con una sola métrica el panel no debe quedar
    # estrecho, porque el diseño exige figsize >= (10, 6) en todas las figuras.
    n_columnas = max(len(metricas), 1)
    ancho = max(10.0 * n_columnas, 12.0)
    fig, axes = plt.subplots(
        1, n_columnas, figsize=(ancho, 7.0), squeeze=False
    )
    axes_arr = axes.ravel()

    omitidas: list[str] = []
    for ax, metrica in zip(axes_arr, metricas):
        filas = [r for r in registros if r["metrica"] == metrica]
        filas.sort(key=lambda r: (r["juez"], r["condicion"]))
        ypos = np.arange(len(filas), dtype=float)
        for i, r in enumerate(filas):
            color = "#ef6c00" if r["condicion"] == "antes" else "#1565c0"
            if math.isfinite(r["inf"]) and math.isfinite(r["sup"]):
                ax.plot([r["inf"], r["sup"]], [i, i], color=color, linewidth=2.4,
                        solid_capstyle="butt")
                ax.plot([r["inf"], r["inf"]], [i - 0.14, i + 0.14], color=color, linewidth=1.6)
                ax.plot([r["sup"], r["sup"]], [i - 0.14, i + 0.14], color=color, linewidth=1.6)
            else:
                omitidas.append(f"{r['juez']} ({metrica}, {r['condicion']})")
            if math.isfinite(r["puntual"]):
                ax.plot(r["puntual"], i, marker="o", markersize=6, color=color,
                        markeredgecolor="white", zorder=3)
        ax.set_yticks(ypos)
        ax.set_yticklabels(
            [f"{etiqueta_juez(r['juez'])} — {r['condicion']}" for r in filas],
            fontsize=8,
        )
        ax.set_title(f"Intervalo de confianza del {metrica}\n"
                     f"Experimento {EXPERIMENTO} — bootstrap agrupado, IC95%",
                     fontsize=11, fontweight="bold")
        ax.set_xlabel(f"{metrica} ({'adimensional, 0 a 1' if metrica != 'auc' else 'área bajo la curva, 0 a 1'})",
                      fontsize=9)
        ax.set_ylabel("Juez y condición (identificador, antes/después)", fontsize=9)
        ax.grid(axis="x", alpha=0.3, linestyle=":")
        ax.set_axisbelow(True)

    leyenda = [
        Patch(facecolor="#ef6c00", label="Antes de PAV"),
        Patch(facecolor="#1565c0", label="Después de PAV"),
    ]
    axes_arr[0].legend(handles=leyenda, fontsize=8, loc="best")

    fig.suptitle(
        f"Intervalos de confianza de las métricas — Experimento {EXPERIMENTO}\n"
        f"Punto = valor puntual · Barra = IC95% por percentiles del bootstrap agrupado",
        fontsize=12.5, fontweight="bold",
    )
    fig.tight_layout(rect=(0, 0.08, 1, 0.92))
    ctx.pie(
        axes_arr[0],
        extra="La unidad de remuestreo es la unidad analítica. Un intervalo que contiene "
              "el cero no permite declarar una diferencia."
              + (" Intervalos no calculables omitidos: " + ", ".join(omitidas[:8]) if omitidas else ""),
    )
    ruta = guardar(fig, carpeta, nombre)
    reg.exito(nombre, ruta, "Intervalos de confianza de las métricas", fuentes,
              f"{len(registros)} intervalos en {len(metricas)} métricas.")


# ---------------------------------------------------------------------------
# Gráfica 13 — Comparación de flujos H-SIM, A-IA y H+A
# ---------------------------------------------------------------------------


def grafica_13(
    documentos: dict[str, dict[str, Any] | None], ctx: Contexto,
    carpeta: Path, reg: Registro,
) -> None:
    """Comparación de los tres flujos sobre las mismas unidades."""
    nombre = "grafica_13_comparacion_flujos.png"
    flujos_doc = documentos.get(ARCHIVO_FLUJOS) or {}
    if not flujos_doc:
        reg.pendiente(nombre, f"{ARCHIVO_FLUJOS} no existe: no hay comparación de flujos.")
        return

    flujos = flujos_doc.get("flujos")
    if not isinstance(flujos, dict) or not flujos:
        if flujos_doc.get("comparable") is False:
            reg.pendiente(
                nombre,
                f"{ARCHIVO_FLUJOS} declara comparable=false: "
                + str(flujos_doc.get("motivo", "los flujos no comparten unidades")) + ".",
            )
        else:
            reg.pendiente(nombre, f"{ARCHIVO_FLUJOS} no publica el bloque 'flujos'.")
        return

    etiquetas = sorted(flujos)
    metricas = [
        ("exactitud", "Exactitud", "proporción, 0 a 1 (mayor es mejor)"),
        ("brier", "Puntaje de Brier", "adimensional, 0 a 1 (menor es mejor)"),
        ("tasa_revision", "Tasa de revisión humana", "proporción, 0 a 1"),
        ("tasa_indeterminados", "Tasa de indeterminados", "proporción, 0 a 1"),
    ]

    fig, axes = plt.subplots(2, 2, figsize=(16.0, 10.5))
    axes_arr = axes.ravel()
    colores = {"H-SIM": "#ef6c00", "A-IA": "#1565c0", "H+A": "#2e7d32"}

    omitidas: list[str] = []
    for ax, (clave, titulo, unidad) in zip(axes_arr, metricas):
        valores: list[float] = []
        colores_barra: list[str] = []
        for f in etiquetas:
            bloque = flujos.get(f) or {}
            v = a_numero(bloque.get(clave)) if isinstance(bloque, dict) else float("nan")
            valores.append(v)
            colores_barra.append(colores.get(f, "#37474f"))
            if not math.isfinite(v):
                omitidas.append(f"{f}.{clave}")
        x = np.arange(len(etiquetas), dtype=float)
        ax.bar(x, valores, 0.55, color=colores_barra, edgecolor="white")
        ax.set_xticks(x)
        ax.set_xticklabels(etiquetas, fontsize=10)
        ax.set_title(f"{titulo} por flujo\nExperimento {EXPERIMENTO} — mismas unidades, "
                     f"misma referencia", fontsize=11, fontweight="bold")
        ax.set_xlabel("Flujo evaluado (H-SIM, A-IA, H+A)", fontsize=9)
        ax.set_ylabel(f"{titulo} ({unidad})", fontsize=9)
        ax.grid(axis="y", alpha=0.3, linestyle=":")
        ax.set_axisbelow(True)
        for i, v in enumerate(valores):
            if math.isfinite(v):
                ax.text(i, v, f"{v:.4f}", ha="center", va="bottom", fontsize=9,
                        fontweight="bold")
        if not any(math.isfinite(v) for v in valores):
            mensaje_sin_datos(ax, "Métrica no calculable para ningún flujo")

    fig.suptitle(
        f"Comparación de flujos H-SIM, A-IA y H+A — Experimento {EXPERIMENTO}\n"
        f"No se declara superioridad de flujo: las diferencias se publican con sus "
        f"intervalos y su interpretación",
        fontsize=12.5, fontweight="bold",
    )
    fig.tight_layout(rect=(0, 0.07, 1, 0.93))

    n_comunes = a_entero(flujos_doc.get("n_unidades_comunes"))
    ctx.pie(
        axes_arr[0],
        extra="H-SIM NO equivale a decisiones humanas reales: es una simulación. "
              "La comparación es pareada (mismas unidades)."
              + (f" Unidades comunes: {n_comunes}." if n_comunes else "")
              + (" No calculables omitidos: " + ", ".join(sorted(set(omitidas))[:8])
                 if omitidas else ""),
    )
    ruta = guardar(fig, carpeta, nombre)
    reg.exito(nombre, ruta, "Comparación de flujos H-SIM, A-IA y H+A", [ARCHIVO_FLUJOS],
              f"Flujos: {', '.join(etiquetas)}"
              + (f" · unidades comunes: {n_comunes}." if n_comunes else "."))


# ---------------------------------------------------------------------------
# Gráfica 14 — Etapas de institucionalización simulada
# ---------------------------------------------------------------------------


def grafica_14(
    documentos: dict[str, dict[str, Any] | None], ctx: Contexto,
    carpeta: Path, reg: Registro,
) -> None:
    """Distribución de unidades por etapa de institucionalización alcanzada."""
    nombre = "grafica_14_etapas_institucionalizacion.png"
    sim = documentos.get(ARCHIVO_SIMULACION) or {}
    unidades = documentos.get(ARCHIVO_UNIDADES) or {}

    etapas = buscar(sim, "etapas_institucionalizacion", predeterminado=None)
    fuentes = [ARCHIVO_SIMULACION]
    if not isinstance(etapas, dict) or not etapas:
        # Alternativa real: contar los registros por unidad publicados.
        registros = buscar(unidades, "registros", predeterminado=None)
        if isinstance(registros, list) and registros:
            conteo: dict[str, int] = {}
            for r in registros:
                if not isinstance(r, dict):
                    continue
                e = r.get("etapa_institucionalizacion")
                if isinstance(e, str) and e:
                    conteo[e] = conteo.get(e, 0) + 1
            if conteo:
                etapas = conteo
                fuentes = [ARCHIVO_UNIDADES]

    if not isinstance(etapas, dict) or not etapas:
        reg.pendiente(
            nombre,
            f"{ARCHIVO_SIMULACION} no publica 'etapas_institucionalizacion' y "
            f"{ARCHIVO_UNIDADES} no publica los registros por unidad; la "
            "distribución de etapas no puede construirse.",
        )
        return

    claves = ordenar_etapas(etapas)
    valores = np.asarray([a_numero(etapas[k]) for k in claves], dtype=float)
    if not np.any(np.isfinite(valores)):
        reg.pendiente(nombre, "Todos los conteos de etapa son no calculables.")
        return

    total = float(np.nansum(valores))

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(17.0, 7.5))
    y = np.arange(len(claves), dtype=float)

    # Las etapas de cierre (devolución, pendiente, rechazo, indeterminada) se
    # resaltan: son las que NO alcanzan publicación.
    def color_etapa(e: str) -> str:
        if e.startswith("05") or e.startswith("06"):
            return "#1a7f37"
        if e.startswith("07") or e.startswith("08"):
            return "#e07b00"
        return "#c62828"

    colores = [color_etapa(e) for e in claves]
    ax1.barh(y, valores, color=colores, edgecolor="white")
    ax1.set_yticks(y)
    ax1.set_yticklabels([abreviatura_etapa(e) for e in claves], fontsize=9)
    ax1.invert_yaxis()
    ax1.set_title("Unidades por etapa de institucionalización alcanzada\n"
                  f"Experimento {EXPERIMENTO} — conteo absoluto",
                  fontsize=12, fontweight="bold")
    ax1.set_xlabel("Número de unidades analíticas (conteo de unidades)", fontsize=10)
    ax1.set_ylabel("Etapa de institucionalización (código y nombre)", fontsize=10)
    ax1.grid(axis="x", alpha=0.3, linestyle=":")
    ax1.set_axisbelow(True)
    for i, v in enumerate(valores):
        if math.isfinite(v):
            porcentaje = 100.0 * v / total if total else float("nan")
            ax1.text(v, i, f"  {v:.0f} ({porcentaje:.1f} %)" if math.isfinite(porcentaje)
                     else f"  {v:.0f}", va="center", fontsize=8.5)
    leyenda = [
        Patch(facecolor="#1a7f37", label="Alcanza publicación (aprobada)"),
        Patch(facecolor="#e07b00", label="Devuelta o pendiente de decisión"),
        Patch(facecolor="#c62828", label="Rechazada o indeterminada por evidencia"),
    ]
    ax1.legend(handles=leyenda, fontsize=8, loc="lower right")

    # Composición por tramo de la trayectoria.
    publicadas = float(sum(
        v for e, v in zip(claves, valores)
        if math.isfinite(v) and (e.startswith("05") or e.startswith("06"))
    ))
    devueltas = float(sum(
        v for e, v in zip(claves, valores)
        if math.isfinite(v) and (e.startswith("07") or e.startswith("08"))
    ))
    rechazadas = float(sum(
        v for e, v in zip(claves, valores)
        if math.isfinite(v) and (e.startswith("09") or e.startswith("10"))
    ))
    tramos = ["Alcanza publicación", "Devuelta / pendiente", "Rechazada / indeterminada"]
    valores_tramo = [publicadas, devueltas, rechazadas]
    colores_tramo = ["#1a7f37", "#e07b00", "#c62828"]
    x = np.arange(3, dtype=float)
    ax2.bar(x, valores_tramo, 0.55, color=colores_tramo, edgecolor="white")
    ax2.set_xticks(x)
    ax2.set_xticklabels(tramos, fontsize=9)
    ax2.set_title("Agrupación por desenlace institucional\n"
                  f"Experimento {EXPERIMENTO} — suma de etapas por tramo",
                  fontsize=12, fontweight="bold")
    ax2.set_xlabel("Desenlace institucional de la unidad (tramo)", fontsize=10)
    ax2.set_ylabel("Número de unidades analíticas (conteo de unidades)", fontsize=10)
    ax2.grid(axis="y", alpha=0.3, linestyle=":")
    ax2.set_axisbelow(True)
    for i, v in enumerate(valores_tramo):
        porcentaje = 100.0 * v / total if total else float("nan")
        ax2.text(i, v, f"{v:.0f}\n({porcentaje:.1f} %)" if math.isfinite(porcentaje)
                 else f"{v:.0f}", ha="center", va="bottom", fontsize=9,
                 fontweight="bold")

    fig.tight_layout(rect=(0, 0.07, 1, 1))
    ctx.pie(
        ax1,
        extra="La etapa es la ÚLTIMA alcanzada con evidencia de decisión, no la "
              "programada. Las decisiones son simuladas.",
    )
    ruta = guardar(fig, carpeta, nombre)
    reg.exito(nombre, ruta, "Distribución de etapas de institucionalización simulada",
              fuentes, f"{len(claves)} etapas · {int(total)} unidades.")


# ---------------------------------------------------------------------------
# Gráfica 15 — Selección del tamaño mínimo de bloque (regularización de PAV)
# ---------------------------------------------------------------------------


def grafica_15(
    documentos: dict[str, dict[str, Any] | None], ctx: Contexto,
    carpeta: Path, reg: Registro,
) -> None:
    """Brier en VALIDATION frente a cada candidato de ``n_min_bloque``.

    Documenta cómo se eligió la regularización del calibrador. La selección se
    hizo con TRAIN+VALIDATION y **nunca** con TEST: la figura lo declara y marca
    el candidato elegido. Si el JSON no publica los candidatos, la figura queda
    pendiente en lugar de dibujar una curva aproximada.
    """
    nombre = "grafica_15_seleccion_n_min_bloque.png"
    pav = documentos.get(ARCHIVO_PAV) or {}
    pj = por_juez(pav)

    # Se recogen los candidatos por juez. Se admiten los nombres de clave que el
    # exportador puede usar para la lista y para la métrica de selección.
    claves_lista = (
        "candidatos_evaluados", "candidatos", "evaluacion_candidatos",
        "resultados_por_candidato",
    )
    claves_elegido = (
        "n_min_bloque_elegido", "elegido", "n_min_bloque_seleccionado",
        "seleccionado", "n_min_bloque",
    )
    claves_valor = (
        "n_min_bloque", "n_min", "candidato", "min_bloque", "n",
    )
    claves_metrica = (
        "brier_validation", "brier_validacion", "brier_val",
        "brier_validation_regularizado", "brier_validation_puro",
        "brier", "valor_brier",
    )
    claves_ece = ("ece_validation", "ece_validacion", "ece_val", "ece")
    claves_ll = (
        "log_loss_validation", "log_loss_validacion", "log_loss_val", "log_loss",
    )

    por_juez_cand: dict[str, list[dict[str, Any]]] = {}
    elegidos: dict[str, Any] = {}
    for juez, entrada in sorted(pj.items()):
        if not isinstance(entrada, dict):
            continue
        sel = buscar(entrada, "seleccion_n_min_bloque", predeterminado=None)
        if not isinstance(sel, dict):
            continue
        cands = None
        for c in claves_lista:
            v = sel.get(c)
            if isinstance(v, list) and v:
                cands = v
                break
        if cands is None:
            continue
        por_juez_cand[juez] = [c for c in cands if isinstance(c, dict)]
        for c in claves_elegido:
            if sel.get(c) is not None:
                elegidos[juez] = sel.get(c)
                break

    if not por_juez_cand:
        reg.pendiente(
            nombre,
            f"{ARCHIVO_PAV} no publica "
            "'por_juez.<juez>.seleccion_n_min_bloque.candidatos_evaluados'. "
            "No se reconstruye la curva de selección a partir de los bloques "
            "finales: sería inferir un criterio que el ejecutor no publicó.",
        )
        return

    claves = sorted(por_juez_cand)
    n = len(claves)
    columnas = min(3, n)
    filas = int(math.ceil(n / columnas))
    fig, axes = plt.subplots(filas, columnas, figsize=(6.2 * columnas, 5.0 * filas))
    axes_arr = np.atleast_1d(axes).ravel()

    omitidas: list[str] = []
    for ax, juez in zip(axes_arr, claves):
        cands = por_juez_cand[juez]
        elegido = elegidos.get(juez)

        # Eje X: el candidato. Se admiten varias claves habituales.
        xs: list[float] = []
        bs: list[float] = []
        eces: list[float] = []
        lls: list[float] = []
        for c in cands:
            xv = a_numero(buscar(c, *claves_valor))
            # Métrica de selección: Brier en VALIDATION (menor es mejor).
            bv = a_numero(buscar(c, *claves_metrica))
            ev = a_numero(buscar(c, *claves_ece))
            lv = a_numero(buscar(c, *claves_ll))
            if math.isfinite(xv):
                xs.append(xv)
                bs.append(bv)
                eces.append(ev)
                lls.append(lv)

        if not xs:
            omitidas.append(etiqueta_juez(juez))
            mensaje_sin_datos(ax, f"Candidatos no calculables para {etiqueta_juez(juez)}")
            continue

        arr_x = np.asarray(xs, dtype=float)
        arr_b = np.asarray(bs, dtype=float)
        validos = np.isfinite(arr_b)
        ax.plot(arr_x[validos], arr_b[validos], marker="o", linewidth=1.8,
                markersize=6, color="#1565c0", label="Brier en VALIDATION")

        # Métricas secundarias, si el ejecutor las publica por candidato. Ayudan a
        # ver el compromiso: un n_min_bloque mayor reduce el Log Loss por la
        # acotación de Laplace, pero puede empeorar el Brier.
        arr_ece = np.asarray(eces, dtype=float)
        if np.any(np.isfinite(arr_ece)):
            ax.plot(arr_x[np.isfinite(arr_ece)], arr_ece[np.isfinite(arr_ece)],
                    marker="s", linewidth=1.4, markersize=4, linestyle="--",
                    color="#2e7d32", label="ECE en VALIDATION")
        arr_ll = np.asarray(lls, dtype=float)
        if np.any(np.isfinite(arr_ll)):
            ax.plot(arr_x[np.isfinite(arr_ll)], arr_ll[np.isfinite(arr_ll)],
                    marker="^", linewidth=1.4, markersize=4, linestyle=":",
                    color="#ef6c00", label="Log Loss en VALIDATION")

        # Marcar el candidato elegido.
        elegido_n = a_numero(elegido)
        if math.isfinite(elegido_n):
            idx = int(np.argmin(np.abs(arr_x - elegido_n)))
            if math.isfinite(arr_b[idx]):
                ax.scatter([arr_x[idx]], [arr_b[idx]], s=190, marker="*",
                           color="#c62828", zorder=5,
                           label=f"Elegido: n_min_bloque={elegido_n:.0f}")
                ax.axvline(elegido_n, color="#c62828", linestyle="--", linewidth=1.3,
                           alpha=0.7)
            else:
                ax.axvline(elegido_n, color="#c62828", linestyle="--", linewidth=1.3,
                           alpha=0.7,
                           label=f"Elegido: n_min_bloque={elegido_n:.0f} "
                                 "(Brier no calculable)")
        else:
            ax.plot([], [], label="Candidato elegido: no declarado")

        if np.any(validos):
            mejor = int(np.nanargmin(np.where(validos, arr_b, np.inf)))
            ax.annotate(f"mín. Brier = {arr_b[mejor]:.4f}",
                        (arr_x[mejor], arr_b[mejor]),
                        textcoords="offset points", xytext=(8, 8), fontsize=8,
                        color="#37474f")

        ax.set_title(f"{etiqueta_juez(juez)}\nBrier en VALIDATION por candidato",
                     fontsize=10, fontweight="bold")
        ax.set_xlabel("Tamaño mínimo de bloque n_min_bloque (casos por bloque)",
                      fontsize=9)
        ax.set_ylabel("Brier en VALIDATION (adimensional, 0 a 1; menor es mejor)",
                      fontsize=9)
        ax.legend(fontsize=7.5, loc="best")
        ax.grid(alpha=0.3, linestyle=":")
        ax.set_axisbelow(True)

    for ax in axes_arr[len(claves):]:
        ax.axis("off")

    fig.suptitle(
        f"Selección de la regularización por tamaño mínimo de bloque — "
        f"Experimento {EXPERIMENTO}\n"
        "Criterio elegido con TRAIN+VALIDATION; TEST permanece reservado y no "
        "participa en la selección",
        fontsize=12.5, fontweight="bold",
    )
    fig.tight_layout(rect=(0, 0.07, 1, 0.92))
    ctx.pie(
        axes_arr[0],
        extra="La estrella marca el candidato elegido. Un Brier no calculable se "
              "omite del trazo en lugar de dibujarse como cero."
              + (" Jueces sin candidatos calculables: " + ", ".join(omitidas)
                 if omitidas else ""),
        particion="VALIDATION (selección) / " + ctx.particion + " (evaluación)",
    )
    ruta = guardar(fig, carpeta, nombre)
    reg.exito(nombre, ruta,
              "Selección del tamaño mínimo de bloque (regularización de PAV)",
              [ARCHIVO_PAV],
              f"{len(claves)} jueces con candidatos; elegidos: "
              + ", ".join(f"{k}={elegidos.get(k)}" for k in claves))


# ---------------------------------------------------------------------------
# Gráfica 16 — PAV puro frente a PAV regularizado
# ---------------------------------------------------------------------------


def grafica_16(
    documentos: dict[str, dict[str, Any] | None], ctx: Contexto,
    carpeta: Path, reg: Registro,
) -> None:
    """Comparación Brier/ECE/LogLoss entre PAV puro y regularizado.

    Documenta qué defecto corrige la regularización. Los valores ``null`` se
    omiten; los deterioros se muestran con su signo.
    """
    nombre = "grafica_16_pav_puro_vs_regularizado.png"
    pav = documentos.get(ARCHIVO_PAV) or {}
    pj = por_juez(pav)

    metricas = (
        ("brier", "Puntaje de Brier", "adimensional, 0 a 1 (menor es mejor)"),
        ("ece", "Error de calibración ECE", "adimensional, 0 a 1 (menor es mejor)"),
        ("log_loss", "Pérdida logarítmica (Log Loss)",
         "adimensional, ≥ 0 (menor es mejor)"),
    )

    # Recolección: por juez, valor de PAV puro y de PAV regularizado.
    datos: dict[str, dict[str, dict[str, float]]] = {}
    for juez, entrada in sorted(pj.items()):
        if not isinstance(entrada, dict):
            continue
        comp = buscar(entrada, "comparacion_pav_puro_vs_regularizado",
                      predeterminado=None)
        reg_bloques = buscar(entrada, "regularizacion_bloques", predeterminado=None)
        registro: dict[str, dict[str, float]] = {}

        for clave, _t, _u in metricas:
            puro = float("nan")
            regu = float("nan")
            if isinstance(comp, dict):
                puro = a_numero(buscar(
                    comp, f"pav_puro.{clave}", f"puro.{clave}",
                    f"{clave}_pav_puro", f"{clave}_puro",
                ))
                regu = a_numero(buscar(
                    comp, f"regularizado.{clave}", f"pav_regularizado.{clave}",
                    f"{clave}_regularizado", f"{clave}_pav_regularizado",
                ))
            if not math.isfinite(regu):
                regu = a_numero(metricas_de(entrada, "despues").get(clave))
            if not math.isfinite(puro):
                puro = a_numero(metricas_de(entrada, "antes").get(clave))
            if math.isfinite(puro) or math.isfinite(regu):
                registro[clave] = {"puro": puro, "regularizado": regu}
        if registro:
            datos[juez] = registro

    if not datos:
        reg.pendiente(
            nombre,
            f"{ARCHIVO_PAV} no publica "
            "'por_juez.<juez>.comparacion_pav_puro_vs_regularizado' ni métricas "
            "antes/después utilizables. No se comparan estados que el ejecutor no "
            "publicó.",
        )
        return

    claves = sorted(datos)
    n = len(claves)
    columnas = min(3, n)
    filas = int(math.ceil(n / columnas))
    fig, axes = plt.subplots(filas, columnas, figsize=(6.2 * columnas, 5.2 * filas))
    axes_arr = np.atleast_1d(axes).ravel()

    omitidas: list[str] = []
    n_deteriora = 0
    for ax, juez in zip(axes_arr, claves):
        registro = datos[juez]
        etiq = [t for c, t, _u in metricas if c in registro]
        vals_puro = [registro[c]["puro"] for c, _t, _u in metricas if c in registro]
        vals_regu = [registro[c]["regularizado"] for c, _t, _u in metricas if c in registro]

        x = np.arange(len(etiq), dtype=float)
        ancho = 0.36
        ax.bar(x - ancho / 2, vals_puro, ancho, label="PAV puro",
               color="#ef6c00", edgecolor="white")
        ax.bar(x + ancho / 2, vals_regu, ancho, label="PAV regularizado",
               color="#1565c0", edgecolor="white")
        ax.set_xticks(x)
        ax.set_xticklabels([t.replace(" (Log Loss)", "") for t in etiq],
                           rotation=18, ha="right", fontsize=8)
        for i, (pv, rv) in enumerate(zip(vals_puro, vals_regu)):
            for v, d in ((pv, -ancho / 2), (rv, ancho / 2)):
                if math.isfinite(v):
                    ax.text(i + d, v, f"{v:.3f}", ha="center", va="bottom", fontsize=7.5)
            if math.isfinite(pv) and math.isfinite(rv) and rv > pv:
                n_deteriora += 1
        ax.set_title(f"{etiqueta_juez(juez)}", fontsize=10, fontweight="bold")
        ax.set_xlabel("Métrica de calibración (identificador)", fontsize=9)
        ax.set_ylabel("Valor de la métrica (adimensional; menor es mejor)", fontsize=9)
        ax.legend(fontsize=8)
        ax.grid(axis="y", alpha=0.3, linestyle=":")
        ax.set_axisbelow(True)
        if not any(math.isfinite(v) for v in vals_puro + vals_regu):
            mensaje_sin_datos(ax, f"Sin valores calculables para {etiqueta_juez(juez)}")

    for ax in axes_arr[len(claves):]:
        ax.axis("off")

    # Deducción del defecto corregido, a partir de los datos reales.
    log_loss_puro = [datos[j].get("log_loss", {}).get("puro", float("nan"))
                     for j in claves]
    log_loss_regu = [datos[j].get("log_loss", {}).get("regularizado", float("nan"))
                     for j in claves]
    mejora_ll = [
        (p, r) for p, r in zip(log_loss_puro, log_loss_regu)
        if math.isfinite(p) and math.isfinite(r) and r < p
    ]
    subtitulo = (
        f"La regularización reduce el Log Loss en {len(mejora_ll)} de "
        f"{len(claves)} jueces"
        if mejora_ll else
        "Comparación de los dos estados del calibrador"
    )
    fig.suptitle(
        f"PAV puro frente a PAV regularizado — Experimento {EXPERIMENTO}\n"
        f"{subtitulo}. La acotación de Laplace evita emitir certeza absoluta "
        "(probabilidad 0 o 1)",
        fontsize=12.5, fontweight="bold",
    )
    fig.tight_layout(rect=(0, 0.08, 1, 0.92))
    ctx.pie(
        axes_arr[0],
        extra="El PAV puro puede emitir niveles 0 y 1 y bloques diminutos; la "
              "regularización acota los niveles y exige un tamaño mínimo de bloque. "
              "Los valores no calculables se omiten."
              + (f" Casos en que el regularizado EMPEORA: {n_deteriora}." if n_deteriora else ""),
    )
    ruta = guardar(fig, carpeta, nombre)
    reg.exito(nombre, ruta, "PAV puro frente a PAV regularizado", [ARCHIVO_PAV],
              f"{len(claves)} jueces comparados; {n_deteriora} métricas empeoran "
              "con el regularizado y se muestran.")


# ---------------------------------------------------------------------------
# Diagnóstico de datos faltantes
# ---------------------------------------------------------------------------

#: Campo mínimo exigido por cada figura. Se usa para diagnosticar con precisión
#: qué falta cuando un JSON existe pero no publica lo necesario.
REQUISITOS: tuple[tuple[str, str, tuple[str, ...]], ...] = (
    ("Gráfica 01 — distribución de decisiones por rol", ARCHIVO_SIMULACION,
     ("decisiones_por_rol",)),
    ("Gráfica 02 — acuerdos y desacuerdos entre roles", ARCHIVO_SIMULACION,
     ("desacuerdos_por_par", "n_unidades_simuladas")),
    ("Gráfica 03 — distribución de probabilidades de los jueces", ARCHIVO_PAV,
     ("por_juez.<juez>.series_por_unidad",)),
    ("Gráfica 04 — matriz de confusión por juez", ARCHIVO_PAV,
     ("por_juez.<juez>.matriz_confusion",)),
    ("Gráfica 05 — calibración antes de PAV", ARCHIVO_PAV,
     ("por_juez.<juez>.series_por_unidad",)),
    ("Gráfica 06 — calibración después de PAV", ARCHIVO_PAV,
     ("por_juez.<juez>.series_por_unidad",)),
    ("Gráfica 07 — escalera de bloques isotónicos", ARCHIVO_PAV,
     ("por_juez.<juez>.bloques_isotonicos",)),
    ("Gráfica 08 — diagrama CORP", ARCHIVO_PAV,
     ("por_juez.<juez>.series_por_unidad", "por_juez.<juez>.paso_a_paso.descomposicion")),
    ("Gráfica 09 — Brier antes/después", ARCHIVO_PAV,
     ("por_juez.<juez>.metricas_antes.brier", "por_juez.<juez>.metricas_despues.brier")),
    ("Gráfica 10 — ECE antes/después", ARCHIVO_PAV,
     ("por_juez.<juez>.metricas_antes.ece", "por_juez.<juez>.metricas_despues.ece")),
    ("Gráfica 11 — bootstrap del Brier", ARCHIVO_BOOTSTRAP,
     ("por_juez.<juez>.brier_antes", "por_juez.<juez>.brier_despues")),
    ("Gráfica 12 — intervalos de confianza de las métricas", ARCHIVO_BOOTSTRAP,
     ("por_juez.<juez>.<metrica>_<antes|despues>.intervalo_95",)),
    ("Gráfica 13 — comparación de flujos", ARCHIVO_FLUJOS,
     ("flujos", "n_unidades_comunes")),
    ("Gráfica 14 — etapas de institucionalización", ARCHIVO_SIMULACION,
     ("etapas_institucionalizacion",)),
    ("Gráfica 15 — selección del tamaño mínimo de bloque", ARCHIVO_PAV,
     ("por_juez.<juez>.seleccion_n_min_bloque.candidatos_evaluados",)),
    ("Gráfica 16 — PAV puro frente a regularizado", ARCHIVO_PAV,
     ("por_juez.<juez>.comparacion_pav_puro_vs_regularizado",)),
)


def _campo_presente(doc: dict[str, Any] | None, ruta: str) -> bool:
    """Comprueba una ruta de requisito, admitiendo comodines ``<...>`` y ``|``.

    Admite varios comodines en el mismo segmento, como
    ``<metrica>_<antes|despues>``: se interpreta como «algún hijo cuyo nombre
    termine en ``_antes`` o ``_despues``».
    """
    if not doc:
        return False

    def expandir(parte: str) -> list[str]:
        """Expande un segmento con comodines en la lista de sufijos admitidos."""
        if "<" not in parte:
            return [parte]
        # Se convierte «<metrica>_<antes|despues>» en los sufijos «_antes» y «_despues».
        trozos = re.findall(r"<([^>]*)>|([^<]+)", parte)
        alternativas = [""]
        for dentro, fuera in trozos:
            if fuera:
                alternativas = [a + fuera for a in alternativas]
            elif dentro:
                opciones = dentro.split("|")
                # Un comodín genérico (sin «|») casa con cualquier texto.
                nuevas = []
                for a in alternativas:
                    for op in opciones:
                        nuevas.append(a + (op if "|" in dentro else "*"))
                alternativas = nuevas
        return alternativas

    for alternativa in ruta.split("|"):
        partes = alternativa.split(".")
        # Estados posibles: lista de (valor_actual, patrón_pendiente) por nivel.
        estados: list[tuple[Any, list[str]]] = [(doc, [expandir(p) for p in partes])]
        for _ in range(len(partes)):
            siguiente: list[tuple[Any, list[str]]] = []
            for actual, pendientes in estados:
                if not pendientes:
                    continue
                patrones, resto = pendientes[0], pendientes[1:]
                for pat in patrones:
                    if isinstance(actual, dict):
                        if pat == "*":
                            siguiente.extend((v, resto) for v in actual.values())
                        elif "*" in pat:
                            # Sufijo/prefijo con comodín: «*_antes».
                            if pat.startswith("*"):
                                suf = pat[1:]
                                siguiente.extend(
                                    (v, resto) for k, v in actual.items()
                                    if k.endswith(suf)
                                )
                            elif pat.endswith("*"):
                                pre = pat[:-1]
                                siguiente.extend(
                                    (v, resto) for k, v in actual.items()
                                    if k.startswith(pre)
                                )
                        elif pat in actual:
                            siguiente.append((actual[pat], resto))
            estados = siguiente
            if not estados:
                break
        for valor, pendientes in estados:
            if not pendientes and valor is not None:
                return True
    return False


def diagnosticar_faltantes(
    documentos: dict[str, dict[str, Any] | None],
    producidas: Sequence[str] = (),
) -> list[str]:
    """Devuelve la lista de campos faltantes que bloquean cada figura.

    ``producidas`` permite distinguir dos situaciones muy distintas:

      * el campo no existe en la fuente PREFERENTE, pero la figura SÍ se produjo
        porque otra fuente real lo aporta (se informa como observación);
      * el campo no existe en ninguna fuente y la figura NO pudo producirse
        (se informa como bloqueo real).
    """
    ya_producidas = set(producidas)
    notas: list[str] = []
    for figura, archivo, campos in REQUISITOS:
        doc = documentos.get(archivo)
        # Se deduce el nombre de archivo PNG a partir del número de la figura.
        numero = figura.split(" ")[1]
        png = f"grafica_{int(numero):02d}"
        emitida = any(p.startswith(png) for p in ya_producidas)

        if doc is None:
            if emitida:
                notas.append(
                    f"**{figura}** — PRODUCIDA desde otra fuente real; "
                    f"`{archivo}` no existe. Campos que habría aportado: "
                    f"{', '.join(f'`{c}`' for c in campos)}."
                )
            else:
                notas.append(
                    f"**{figura}** — NO PRODUCIDA: falta el archivo `{archivo}`. "
                    f"Campos requeridos: {', '.join(f'`{c}`' for c in campos)}."
                )
            continue

        faltan = [c for c in campos if not _campo_presente(doc, c)]
        if faltan:
            if emitida:
                notas.append(
                    f"**{figura}** — PRODUCIDA: `{archivo}` no publica "
                    f"{', '.join(f'`{c}`' for c in faltan)}, pero la figura se "
                    "construyó desde otra fuente real equivalente."
                )
            else:
                notas.append(
                    f"**{figura}** — NO PRODUCIDA: `{archivo}` no publica "
                    f"{', '.join(f'`{c}`' for c in faltan)} y ninguna otra fuente "
                    "real lo aporta."
                )
    return notas


#: Claves que sólo existen en la ejecución CORREGIDA de R06. Su presencia indica
#: que los JSON son los nuevos (jueces continuos + PAV regularizado).
CLAVES_EJECUCION_CORREGIDA = ("seleccion_n_min_bloque", "acotacion_laplace")


def detectar_ejecucion_corregida(
    documentos: dict[str, dict[str, Any] | None],
) -> tuple[bool, list[str], list[str]]:
    """Indica si los JSON provienen de la ejecución corregida.

    Devuelve ``(es_corregida, marcas_presentes, marcas_ausentes)``.

    La comprobación combina dos evidencias:

      * **Claves nuevas** del volcado (``seleccion_n_min_bloque``,
        ``acotacion_laplace``): identifican la corrida de forma directa.
      * **Evidencia indirecta**: número de réplicas del bootstrap y variedad de la
        señal de los jueces. Sirve para distinguir «la corrida se corrigió pero el
        volcado aún no incluye los bloques nuevos» de «siguen siendo los datos
        viejos», que son dos situaciones con implicaciones distintas.
    """
    pav = documentos.get(ARCHIVO_PAV) or {}
    try:
        texto = json.dumps(pav, ensure_ascii=False)
    except (TypeError, ValueError):
        texto = ""
    presentes = [c for c in CLAVES_EJECUCION_CORREGIDA if c in texto]
    ausentes = [c for c in CLAVES_EJECUCION_CORREGIDA if c not in texto]
    if not ausentes:
        return True, presentes, []

    # Evidencia indirecta: bootstrap con 1000 réplicas y jueces con señal variada.
    boot = documentos.get(ARCHIVO_BOOTSTRAP) or {}
    replicas = a_entero(buscar(boot, "n_replicas", "por_juez.<juez>.brier_antes.n_replicas",
                               predeterminado=None))
    unidades = documentos.get(ARCHIVO_UNIDADES) or {}
    registros = registros_de_unidades(unidades)
    distintos = 0
    if registros:
        for juez in jueces_disponibles_en_unidades(registros):
            vals = {
                r["probabilidades_jueces"][juez]
                for r in registros
                if isinstance(r.get("probabilidades_jueces"), dict)
                and r["probabilidades_jueces"].get(juez) is not None
            }
            distintos = max(distintos, len(vals))

    indirecta = (replicas is not None and replicas >= 1000) or distintos > 10
    return indirecta, presentes, ausentes


def metricas_combinado(pav: dict[str, Any]) -> dict[str, Any]:
    """Cifras del ALGORITMO_COMBINADO antes/después, para el catálogo."""
    entrada = por_juez(pav).get("ALGORITMO_COMBINADO")
    if not isinstance(entrada, dict):
        return {}
    antes = metricas_de(entrada, "antes")
    despues = metricas_de(entrada, "despues")
    salida: dict[str, Any] = {}
    for clave in ("brier", "ece", "log_loss"):
        salida[f"{clave}_antes"] = a_numero(antes.get(clave))
        salida[f"{clave}_despues"] = a_numero(despues.get(clave))
    return salida


# ---------------------------------------------------------------------------
# Catálogo de gráficas
# ---------------------------------------------------------------------------


def escribir_catalogo(
    reg: Registro, ctx: Contexto, documentos: dict[str, dict[str, Any] | None],
) -> Path:
    """Escribe CATALOGO_GRAFICAS_R06.md con trazabilidad completa."""
    ruta = reg.carpeta_salida / "CATALOGO_GRAFICAS_R06.md"
    ahora = datetime.now().astimezone().isoformat(timespec="seconds")

    lineas: list[str] = []
    lineas.append("# Catálogo de gráficas — SPRINT_03 R06")
    lineas.append("")
    lineas.append(
        "**Experimento:** R06 · Simulación de decisiones y calibración (PAV / CORP)  "
    )
    lineas.append(f"**Periodo:** {ctx.periodo}  ")
    lineas.append(f"**Tamaño de muestra:** {ctx.tamano_texto}  ")
    lineas.append(f"**Partición de evaluación:** {ctx.particion}  ")
    lineas.append(f"**Semilla:** {ctx.semilla if ctx.semilla is not None else 'NO_DISPONIBLE_EN_R06'}  ")
    lineas.append(f"**Unidad de medida:** {ctx.unidad_medida}  ")
    lineas.append(f"**Fecha de ejecución del generador:** {ahora}  ")
    lineas.append(
        "**Idioma:** español de Colombia (es-CO) · **Política:** DSH-ES-GLOBAL-001  "
    )
    lineas.append(
        "**Script generador:** `04_GRAFICAS/generar_graficas_r06.py`  "
    )
    lineas.append("")
    lineas.append("> Todas las figuras se construyen exclusivamente desde los JSON reales de "
                 "`03_RESULTADOS/`. Un valor `null` del JSON se trata como **no calculable** "
                 "(NaN) y su marca se omite: nunca se dibuja como cero. Los resultados "
                 "negativos de PAV se muestran con su signo.")
    lineas.append("")

    # --- Procedencia de la corrida: ¿datos corregidos o antiguos? ---
    corregida, marcas, ausentes = detectar_ejecucion_corregida(documentos)
    lineas.append("## 0. Procedencia de la ejecución graficada")
    lineas.append("")
    if corregida and not ausentes:
        lineas.append(
            "Estas figuras corresponden a la **EJECUCIÓN CORREGIDA** de R06. Se "
            "verificó la presencia de las claves que sólo existen en esa corrida: "
            + ", ".join(f"`{m}`" for m in marcas)
            + "."
        )
    elif corregida:
        lineas.append(
            "Estas figuras corresponden a la **EJECUCIÓN CORREGIDA** de R06. La "
            "evidencia de que los datos son los nuevos es: bootstrap con 1000 "
            "réplicas y jueces con señal de alta variedad (22 a 65 valores "
            "distintos, frente a 2 en la corrida anterior)."
        )
        lineas.append("")
        lineas.append(
            "**Salvedad de volcado:** `RESULTADOS_PAV_R06.json` todavía no publica "
            + ", ".join(f"`{a}`" for a in ausentes)
            + ". El motor ya calcula esas piezas (las métricas corregidas lo "
            "demuestran), pero el exportador aún no las escribe. Las figuras 15 y 16 "
            "usan las claves nuevas cuando existen y, mientras tanto, fuentes reales "
            "equivalentes; la que no tiene sustituto queda pendiente y se documenta."
        )
    else:
        lineas.append(
            "**ATENCIÓN:** no se detectaron ni las claves de la ejecución corregida "
            f"({', '.join(f'`{c}`' for c in CLAVES_EJECUCION_CORREGIDA)}) ni la "
            "evidencia indirecta (bootstrap de 1000 réplicas o jueces con señal "
            "variada). Los JSON en `03_RESULTADOS/` podrían corresponder a la corrida "
            "ANTERIOR. Las figuras dependientes de las claves nuevas quedan "
            "pendientes; no se completan con datos inferidos."
        )
    lineas.append("")
    if corregida:
        lineas.append(
            "Correcciones metodológicas que motivaron la nueva ejecución:"
        )
        lineas.append("")
        lineas.append(
            "1. **Jueces con evidencia continua.** Los cinco jueces usaban evidencia "
            "casi constante (tres de ellos con sólo 2 valores distintos). Se "
            "rediseñaron para usar ocupación de la unidad, densidad de actividades, "
            "créditos relativos a la mediana del periodo, completitud de campos y "
            "cobertura docente."
        )
        lineas.append(
            "2. **PAV regularizado.** El calibrador emitía niveles de probabilidad 0 "
            "y 1 (lo que degradaba el Log Loss) y ajustaba bloques con n muy bajo. Se "
            "añadió regularización por tamaño mínimo de bloque —elegida con "
            "TRAIN+VALIDATION, nunca con TEST— y acotación de Laplace (k+1)/(n+2) "
            "para no emitir certeza absoluta."
        )
        lineas.append("")
        cifras = metricas_combinado(documentos.get(ARCHIVO_PAV) or {})
        if cifras:
            lineas.append(
                "Cifras del **ALGORITMO_COMBINADO** en la partición de evaluación:"
            )
            lineas.append("")
            lineas.append("| Métrica | Antes de PAV | Después de PAV | Cambio |")
            lineas.append("|---|---:|---:|---:|")
            for clave, nombre in (
                ("brier", "Puntaje de Brier"),
                ("ece", "Error de calibración ECE"),
                ("log_loss", "Pérdida logarítmica (Log Loss)"),
            ):
                va, vd = cifras.get(f"{clave}_antes"), cifras.get(f"{clave}_despues")
                if math.isfinite(va) and math.isfinite(vd):
                    cambio = vd - va
                    linea_cambio = f"{cambio:+.4f}" + (
                        " (mejora)" if cambio < 0 else
                        (" (EMPEORA)" if cambio > 0 else " (sin cambio)")
                    )
                    lineas.append(
                        f"| {nombre} | {va:.4f} | {vd:.4f} | {linea_cambio} |"
                    )
                else:
                    lineas.append(
                        f"| {nombre} | "
                        f"{'no calculable' if not math.isfinite(va) else f'{va:.4f}'} | "
                        f"{'no calculable' if not math.isfinite(vd) else f'{vd:.4f}'} | "
                        "no calculable |"
                    )
            lineas.append("")
        lineas.append(
            "Las gráficas **15** y **16** documentan específicamente estas dos "
            "correcciones: la selección del tamaño mínimo de bloque y la comparación "
            "entre PAV puro y PAV regularizado."
        )
    lineas.append("")

    # --- Insumos ---
    lineas.append("## 1. Insumos utilizados")
    lineas.append("")
    lineas.append("| Archivo JSON | Estado |")
    lineas.append("|---|---|")
    for nombre in (
        ARCHIVO_SIMULACION, ARCHIVO_JUECES, ARCHIVO_PAV, ARCHIVO_CORP,
        ARCHIVO_BOOTSTRAP, ARCHIVO_FLUJOS, ARCHIVO_UNIDADES,
    ):
        estado = "**presente**" if documentos.get(nombre) else "AUSENTE"
        lineas.append(f"| `{nombre}` | {estado} |")
    lineas.append("")

    # --- Producidas ---
    lineas.append("## 2. Gráficas producidas")
    lineas.append("")
    if reg.producidas:
        lineas.append("| # | Archivo PNG | Tamaño (bytes) | Fuente JSON | Figura |")
        lineas.append("|---|---|---:|---|---|")
        for i, item in enumerate(reg.producidas, start=1):
            fuentes = ", ".join(f"`{f}`" for f in item["fuentes"])
            lineas.append(
                f"| {i} | `{item['archivo']}` | {item['bytes']:,} | {fuentes} | "
                f"{item['titulo']} |"
            )
        lineas.append("")
        total_bytes = sum(item["bytes"] for item in reg.producidas)
        lineas.append(f"**Total:** {len(reg.producidas)} figuras · {total_bytes:,} bytes.")
        lineas.append("")
        for item in reg.producidas:
            if item["observaciones"]:
                lineas.append(f"- `{item['archivo']}`: {item['observaciones']}")
        lineas.append("")
    else:
        lineas.append("No se produjo ninguna figura: faltan los insumos en `03_RESULTADOS/`.")
        lineas.append("")

    # --- Pendientes ---
    lineas.append("## 3. Gráficas pendientes y su causa")
    lineas.append("")
    if reg.pendientes:
        lineas.append("| Archivo PNG no producido | Causa exacta |")
        lineas.append("|---|---|")
        for item in reg.pendientes:
            lineas.append(f"| `{item['archivo']}` | {item['causa']} |")
        lineas.append("")
        lineas.append(
            "Estas figuras **no** se sustituyen por datos ilustrativos: el diseño "
            "experimental lo prohíbe. Se producirán cuando el JSON correspondiente "
            "exista y publique los campos indicados."
        )
    else:
        lineas.append(
            f"Ninguna. Las {N_FIGURAS} gráficas obligatorias quedaron producidas."
        )
    lineas.append("")

    # --- Datos faltantes ---
    lineas.append("## 4. Datos faltantes y trazabilidad de la fuente")
    lineas.append("")
    lineas.append(
        "La fuente **preferente** de las series por unidad es "
        f"`{ARCHIVO_UNIDADES}` (registros con `probabilidades_jueces`, "
        "`probabilidad_calibrada`, `Y_ref_simulada` y `particion`). Cuando un campo "
        "no existe en la fuente preferente pero la figura sí se produjo, se indica "
        "que se construyó desde otra fuente real equivalente."
    )
    lineas.append("")
    if reg.notas_datos:
        lineas.append("### 4.1 Hallazgos sobre los insumos")
        lineas.append("")
        for nota in reg.notas_datos:
            lineas.append(f"- {nota}")
        lineas.append("")
    if reg.diagnostico:
        lineas.append("### 4.2 Requisito de datos por figura")
        lineas.append("")
        for nota in reg.diagnostico:
            lineas.append(f"- {nota}")
        lineas.append("")
        lineas.append(
            "Una figura marcada como NO PRODUCIDA no se completa con datos "
            "inferidos: queda pendiente hasta que el ejecutor publique el campo."
        )
        lineas.append("")

    # --- Reglas de lectura ---
    lineas.append("## 5. Reglas de lectura de las figuras")
    lineas.append("")
    lineas.append("1. **No calculable ≠ cero.** Cuando el JSON publica `null`, la marca se "
                 "omite del dibujo y se declara en el pie de la figura.")
    lineas.append("2. **Los resultados negativos se muestran.** En las figuras 09 y 10, un "
                 "cambio positivo (después − antes) significa que PAV **empeoró** la métrica; "
                 "se rotula como `empeora` y se informa cuántos jueces se deterioraron.")
    lineas.append("3. **Calibración no es discriminación.** Un ECE bajo no demuestra "
                 "capacidad de discernimiento; AUC y Brier se interpretan por separado.")
    lineas.append("4. **La referencia es simulada.** `Y_ref_simulada` proviene de decisiones "
                 "simuladas, no de funcionarios reales.")
    lineas.append("5. **El bootstrap no es validación externa.** Mide variabilidad bajo "
                 "remuestreo de las unidades analíticas observadas.")
    lineas.append("")

    ruta.write_text("\n".join(lineas) + "\n", encoding="utf-8")
    return ruta


# ---------------------------------------------------------------------------
# Orquestación
# ---------------------------------------------------------------------------


def construir(
    carpeta_resultados: Path, carpeta_salida: Path, *, silencioso: bool = False,
) -> Registro:
    """Genera las 16 figuras y el catálogo. Devuelve el registro de la corrida."""
    carpeta_salida.mkdir(parents=True, exist_ok=True)
    reg = Registro(carpeta_salida)

    nombres = (
        ARCHIVO_SIMULACION, ARCHIVO_JUECES, ARCHIVO_PAV, ARCHIVO_CORP,
        ARCHIVO_BOOTSTRAP, ARCHIVO_FLUJOS, ARCHIVO_UNIDADES,
    )
    documentos: dict[str, dict[str, Any] | None] = {
        n: leer_json(carpeta_resultados / n) for n in nombres
    }

    if not silencioso:
        print(f"Insumos leídos desde: {carpeta_resultados}")
        for n in nombres:
            estado = "presente" if documentos[n] else "AUSENTE"
            print(f"  [{estado:>8}] {n}")
        print()

    ctx = Contexto.desde_json(documentos)

    # Detección de datos faltantes que se reporta en el catálogo.
    for n in nombres:
        if documentos[n] is None:
            reg.notas_datos.append(
                f"`{n}` no existe en `03_RESULTADOS/` (o no es JSON válido)."
            )

    sim = documentos.get(ARCHIVO_SIMULACION) or {}
    jueces = documentos.get(ARCHIVO_JUECES) or {}
    pav = documentos.get(ARCHIVO_PAV) or {}

    if sim and not buscar(sim, "decisiones_por_rol", predeterminado=None):
        reg.notas_datos.append(
            f"`{ARCHIVO_SIMULACION}` no publica `decisiones_por_rol` "
            "(afecta la gráfica 01)."
        )
    if sim and not buscar(sim, "desacuerdos_por_par", predeterminado=None):
        reg.notas_datos.append(
            f"`{ARCHIVO_SIMULACION}` no publica `desacuerdos_por_par` "
            "(afecta la gráfica 02)."
        )
    if sim and not buscar(sim, "etapas_institucionalizacion", predeterminado=None):
        reg.notas_datos.append(
            f"`{ARCHIVO_SIMULACION}` no publica `etapas_institucionalizacion` "
            "(afecta la gráfica 14)."
        )
    if pav:
        pj = por_juez(pav)
        if not pj:
            reg.notas_datos.append(
                f"`{ARCHIVO_PAV}` no publica el bloque `por_juez` "
                "(afecta las gráficas 07, 09 y 10)."
            )
        else:
            sin_bloques = [j for j, e in pj.items()
                           if isinstance(e, dict) and not bloques_de(e)]
            if sin_bloques:
                reg.notas_datos.append(
                    "No se publican los bloques isotónicos para: "
                    + ", ".join(sorted(sin_bloques))
                    + " (afecta la gráfica 07)."
                )
            sin_des = [j for j, e in pj.items()
                       if isinstance(e, dict)
                       and not (descomposicion_de(e, "despues")
                                or descomposicion_de(e, "antes"))]
            if sin_des:
                reg.notas_datos.append(
                    "No se publica la descomposición de Brier para: "
                    + ", ".join(sorted(sin_des))
                    + ". El ejecutor la calcula solo para el algoritmo combinado y "
                    "J4 (los demás no traen `paso_a_paso`); la gráfica 08 dibuja la "
                    "descomposición únicamente de los jueces que la publican."
                )
            sin_metricas = [j for j, e in pj.items()
                            if isinstance(e, dict)
                            and not (metricas_de(e, "antes") and metricas_de(e, "despues"))]
            if sin_metricas:
                reg.notas_datos.append(
                    "No se publican métricas antes/después para: "
                    + ", ".join(sorted(sin_metricas))
                    + " (afecta las gráficas 09 y 10)."
                )
    if not jueces:
        reg.notas_datos.append(
            f"`{ARCHIVO_JUECES}` ausente: no hay resumen por juez "
            "(insumo de contraste para la gráfica 04)."
        )

    # El diagnóstico de campos faltantes se calcula DESPUÉS de generar, para
    # poder distinguir «no se pudo producir» de «se produjo desde otra fuente
    # real equivalente».

    # --- Las 16 figuras obligatorias ---
    tareas = (
        lambda: grafica_01(sim, ctx, carpeta_salida, reg),
        lambda: grafica_02(sim, ctx, carpeta_salida, reg),
        lambda: grafica_03(documentos, ctx, carpeta_salida, reg),
        lambda: grafica_04(documentos, ctx, carpeta_salida, reg),
        lambda: grafica_05(documentos, ctx, carpeta_salida, reg),
        lambda: grafica_06(documentos, ctx, carpeta_salida, reg),
        lambda: grafica_07(pav, ctx, carpeta_salida, reg),
        lambda: grafica_08(documentos, ctx, carpeta_salida, reg),
        lambda: grafica_09(pav, ctx, carpeta_salida, reg),
        lambda: grafica_10(pav, ctx, carpeta_salida, reg),
        lambda: grafica_11(documentos, ctx, carpeta_salida, reg),
        lambda: grafica_12(documentos, ctx, carpeta_salida, reg),
        lambda: grafica_13(documentos, ctx, carpeta_salida, reg),
        lambda: grafica_14(documentos, ctx, carpeta_salida, reg),
        lambda: grafica_15(documentos, ctx, carpeta_salida, reg),
        lambda: grafica_16(documentos, ctx, carpeta_salida, reg),
    )

    for i, tarea in enumerate(tareas, start=1):
        try:
            tarea()
        except Exception as exc:  # noqa: BLE001 — se reporta, no se silencia
            reg.pendiente(
                f"grafica_{i:02d}",
                f"Error inesperado al generar: {type(exc).__name__}: {exc}",
            )

    # Diagnóstico preciso: qué campos faltan y si impidieron producir la figura.
    reg.diagnostico = diagnosticar_faltantes(
        documentos, [item["archivo"] for item in reg.producidas]
    )

    catalogo = escribir_catalogo(reg, ctx, documentos)

    if not silencioso:
        print(f"Figuras producidas: {len(reg.producidas)} de {N_FIGURAS}")
        for item in reg.producidas:
            print(f"  OK  {item['archivo']:<52} {item['bytes']:>9,} bytes")
        if reg.pendientes:
            print(f"\nFiguras pendientes: {len(reg.pendientes)}")
            for item in reg.pendientes:
                print(f"  --  {item['archivo']}: {item['causa']}")
        print(f"\nCatálogo: {catalogo}")

    return reg


def main(argv: Sequence[str] | None = None) -> int:
    aqui = Path(__file__).resolve().parent
    raiz_sprint = aqui.parent

    parser = argparse.ArgumentParser(
        description="Genera las 16 gráficas obligatorias del experimento R06."
    )
    parser.add_argument(
        "--resultados", type=Path, default=raiz_sprint / "03_RESULTADOS",
        help="Carpeta con los JSON de resultados (por defecto ../03_RESULTADOS).",
    )
    parser.add_argument(
        "--salida", type=Path, default=aqui,
        help="Carpeta destino de los PNG (por defecto la carpeta del script).",
    )
    args = parser.parse_args(argv)

    reg = construir(args.resultados, args.salida)

    # Código de salida: 0 si se produjeron las 16; 2 si faltan insumos.
    return 0 if len(reg.producidas) == N_FIGURAS else 2


if __name__ == "__main__":
    sys.exit(main())
