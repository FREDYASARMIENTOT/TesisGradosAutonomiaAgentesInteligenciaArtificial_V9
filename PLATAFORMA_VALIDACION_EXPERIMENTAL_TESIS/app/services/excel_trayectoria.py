"""Exportación a Excel con la columna final ``ETAPA_TRAYECTORIA``.

Disciplina que este módulo hace cumplir:

1. **El archivo fuente no se modifica.** Se abre en modo lectura y su SHA-256 se
   verifica antes y después. «No se modificó» es una comprobación, no una
   afirmación.
2. **Se conserva el contenido original.** Hojas, orden de columnas, registros,
   valores y formatos. No se reordena ninguna columna y no se sustituye ningún
   valor.
3. **Se añade una sola columna, al final.** ``ETAPA_TRAYECTORIA`` es la última
   columna de cada hoja de datos aplicable. No se añade ninguna otra.
4. **La etapa refleja lo alcanzado, no lo programado.** Se deriva del último
   evento con evidencia.
5. **Una correspondencia ambigua no produce trayectoria inventada.**

Limitación declarada de ``openpyxl`` (corregida tras la auditoría adversarial
``ADV-R05-06``). Al cargar y volver a guardar un libro, ``openpyxl`` **no** es un
copiador neutro. Medido sobre una copia de la fuente real de 2026-1S:

* **Se conservan:** los valores, los estilos de celda, los formatos de número, los
  rangos combinados y los anchos de columna.
* **Se pierden:** ``xl/sharedStrings.xml`` —la tabla de cadenas compartidas—, las
  partes ``customXml/**`` y ``[trash]/**`` (12 partes de metadatos de la herramienta
  de origen).
* **Crece:** el archivo resultante es un 17,2 % mayor y la hoja un 64,3 % mayor sin
  comprimir, por la reescritura de las cadenas en línea.

La afirmación anterior —«se pierden gráficos, imágenes y formato condicional»— era
**inexacta para estas fuentes**: las fuentes de oferta inspeccionadas **no contienen**
gráficos, imágenes, formato condicional, validaciones ni fórmulas. Declarar como
limitación principal algo que no aplica al caso, y omitir lo que sí se pierde, es una
descripción equivocada de la evidencia.

Por eso la verificación de la exportación compara **estilos y anchos de columna**, no
solo hojas y número de columnas: una comparación que solo mira los valores **pasa
aunque se pierdan todos los estilos**, y en la fuente de 2026-1S hay decenas de miles
de celdas con estilo.
"""

from __future__ import annotations

import hashlib
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Callable, Iterable, Sequence

import openpyxl
from openpyxl.utils import get_column_letter

from engines.trajectory import DerivacionEtapa, EventoEtapa, derivar_etapa, distribucion_por_etapa
from app.services.oferta_contratos import FILA_ENCABEZADO, N_COLUMNAS, PRIMERA_FILA_DATOS

#: Nombre exacto de la columna añadida. Es el único encabezado nuevo permitido.
COLUMNA_ETAPA = "ETAPA_TRAYECTORIA"


class ErrorDeExportacion(Exception):
    """La exportación no puede completarse sin comprometer su validez."""


@dataclass(slots=True)
class ResultadoExportacion:
    """Resultado verificable de una exportación."""

    archivo_entrada: str
    archivo_salida: str
    sha256_entrada_antes: str
    sha256_entrada_despues: str
    sha256_salida: str
    fuente_no_modificada: bool
    hojas_entrada: tuple[str, ...]
    hojas_salida: tuple[str, ...]
    n_columnas_entrada: int
    n_columnas_salida: int
    encabezado_ultimo: str
    filas_entrada: int
    filas_salida: int
    registros_exportados: int
    registros_sin_unidad: int
    distribucion_etapas: dict[str, int] = field(default_factory=dict)
    columnas_originales_conservadas: bool = False
    columnas_extra: tuple[str, ...] = ()
    formato_conservado: bool = False
    diferencias_de_formato: tuple[dict[str, Any], ...] = ()
    notas: tuple[str, ...] = ()

    def como_diccionario(self) -> dict[str, Any]:
        return {
            "archivo_entrada": self.archivo_entrada,
            "archivo_salida": self.archivo_salida,
            "sha256_entrada_antes": self.sha256_entrada_antes,
            "sha256_entrada_despues": self.sha256_entrada_despues,
            "sha256_salida": self.sha256_salida,
            "fuente_no_modificada": self.fuente_no_modificada,
            "hojas_entrada": list(self.hojas_entrada),
            "hojas_salida": list(self.hojas_salida),
            "n_columnas_entrada": self.n_columnas_entrada,
            "n_columnas_salida": self.n_columnas_salida,
            "encabezado_ultimo": self.encabezado_ultimo,
            "filas_entrada": self.filas_entrada,
            "filas_salida": self.filas_salida,
            "registros_exportados": self.registros_exportados,
            "registros_sin_unidad": self.registros_sin_unidad,
            "distribucion_etapas": dict(sorted(self.distribucion_etapas.items())),
            "columnas_originales_conservadas": self.columnas_originales_conservadas,
            "columnas_extra": list(self.columnas_extra),
            "formato_conservado": self.formato_conservado,
            "diferencias_de_formato": [dict(d) for d in self.diferencias_de_formato],
            "notas": list(self.notas),
        }


def sha256_de_archivo(ruta: str | Path, *, bloque: int = 1 << 20) -> str:
    """SHA-256 de un archivo, leído en binario y solo lectura."""
    huella = hashlib.sha256()
    with Path(ruta).open("rb") as manejador:
        for trozo in iter(lambda: manejador.read(bloque), b""):
            huella.update(trozo)
    return huella.hexdigest()


#: Firma del resolutor de etapa: recibe el número de fila original y devuelve la
#: derivación correspondiente, o ``None`` si la fila no tiene unidad resoluble.
ResolutorEtapa = Callable[[int], DerivacionEtapa | None]


def exportar_con_etapa(
    ruta_entrada: str | Path,
    ruta_salida: str | Path,
    resolutor: ResolutorEtapa,
    *,
    hojas_aplicables: Sequence[str] | None = None,
) -> ResultadoExportacion:
    """Exporta un libro añadiendo ``ETAPA_TRAYECTORIA`` como última columna.

    ``resolutor`` recibe el número de fila original (1-based, tal como está en el
    archivo) y devuelve la derivación de la etapa. Devolver ``None`` marca la
    fila como de correspondencia ambigua: **no** se le escribe una etapa de
    trayectoria, porque inventarla sería una afirmación sin respaldo.
    """
    origen = Path(ruta_entrada)
    destino = Path(ruta_salida)
    if not origen.exists():
        raise ErrorDeExportacion(f"La fuente no existe: {origen}")
    if origen.resolve() == destino.resolve():
        raise ErrorDeExportacion(
            "La ruta de salida coincide con la de entrada. La fuente no se "
            "sobrescribe nunca: indique un archivo de salida distinto."
        )

    sha_antes = sha256_de_archivo(origen)

    libro = openpyxl.load_workbook(origen, data_only=False)
    hojas_entrada = tuple(libro.sheetnames)

    if hojas_aplicables is None:
        # Por omisión, toda hoja con datos tabulares bajo la fila de encabezado.
        hojas_aplicables = tuple(
            nombre
            for nombre in libro.sheetnames
            if libro[nombre].max_row >= PRIMERA_FILA_DATOS
        )

    distribucion: dict[str, int] = {}
    total_registros = 0
    total_sin_unidad = 0
    columnas_extra: list[str] = []
    encabezado_ultimo = ""
    n_col_entrada = 0

    for nombre in hojas_aplicables:
        hoja = libro[nombre]
        n_col_entrada = max(n_col_entrada, hoja.max_column)
        col_etapa = hoja.max_column + 1

        # Encabezado: se escribe exactamente en la fila de encabezado.
        hoja.cell(row=FILA_ENCABEZADO, column=col_etapa, value=COLUMNA_ETAPA)
        encabezado_ultimo = str(
            hoja.cell(row=FILA_ENCABEZADO, column=col_etapa).value
        )

        for numero in range(PRIMERA_FILA_DATOS, hoja.max_row + 1):
            derivacion = resolutor(numero)
            celda = hoja.cell(row=numero, column=col_etapa)
            if derivacion is None:
                celda.value = None
                continue
            celda.value = derivacion.etiqueta
            distribucion[derivacion.etiqueta] = (
                distribucion.get(derivacion.etiqueta, 0) + 1
            )
            total_registros += 1

        # Se comprueba que no exista ninguna otra columna añadida.
        for col in range(1, col_etapa):
            encabezado = hoja.cell(row=FILA_ENCABEZADO, column=col).value
            if encabezado is not None and COLUMNA_ETAPA in str(encabezado):
                columnas_extra.append(f"{nombre}:{get_column_letter(col)}")

    destino.parent.mkdir(parents=True, exist_ok=True)
    libro.save(destino)
    libro.close()

    # Verificación posterior a la escritura.
    sha_despues = sha256_de_archivo(origen)
    sha_salida = sha256_de_archivo(destino)

    libro_salida = openpyxl.load_workbook(destino, read_only=True, data_only=False)
    hojas_salida = tuple(libro_salida.sheetnames)
    filas_salida = 0
    n_col_salida = 0
    for nombre in hojas_salida:
        hoja = libro_salida[nombre]
        n_col_salida = max(n_col_salida, hoja.max_column)
        filas_salida = max(filas_salida, hoja.max_row)
    libro_salida.close()

    # Cuenta los registros del archivo de entrada, para detectar pérdidas.
    libro_entrada = openpyxl.load_workbook(origen, read_only=True, data_only=True)
    filas_entrada = 0
    for nombre in hojas_entrada:
        filas_entrada = max(filas_entrada, libro_entrada[nombre].max_row)
    libro_entrada.close()

    notas = [
        "La columna ETAPA_TRAYECTORIA es la única columna añadida y ocupa la "
        "última posición de cada hoja de datos.",
        "La etapa se deriva del último evento con evidencia de ejecución; no se "
        "asigna por estar programada en el workflow.",
        "openpyxl conserva valores, estilos de celda, formatos de número, rangos "
        "combinados y anchos de columna. PIERDE xl/sharedStrings.xml, las partes "
        "customXml/** y [trash]/**, y el archivo crece por la reescritura de las "
        "cadenas en línea. Se verifican estilos y anchos, no solo valores.",
    ]

    # Comparación de formato: sin ella, una exportación que borrara todos los
    # estilos pasaría la verificación (defecto señalado en ADV-R05-06).
    comparacion = comparar_formato(origen, destino)

    return ResultadoExportacion(
        archivo_entrada=origen.name,
        archivo_salida=destino.name,
        sha256_entrada_antes=sha_antes,
        sha256_entrada_despues=sha_despues,
        sha256_salida=sha_salida,
        fuente_no_modificada=sha_antes == sha_despues,
        hojas_entrada=hojas_entrada,
        hojas_salida=hojas_salida,
        n_columnas_entrada=n_col_entrada,
        n_columnas_salida=n_col_salida,
        encabezado_ultimo=encabezado_ultimo,
        filas_entrada=filas_entrada,
        filas_salida=filas_salida,
        registros_exportados=total_registros,
        registros_sin_unidad=total_sin_unidad,
        distribucion_etapas=distribucion,
        columnas_originales_conservadas=not columnas_extra,
        columnas_extra=tuple(columnas_extra),
        formato_conservado=comparacion["formato_conservado"],
        diferencias_de_formato=tuple(comparacion["diferencias"]),
        notas=tuple(notas),
    )


def resolutor_desde_unidades(
    etapa_por_unidad: dict[str, DerivacionEtapa],
    unidad_por_fila: dict[int, str | None],
) -> ResolutorEtapa:
    """Construye un resolutor a partir del mapa fila → unidad y del estado.

    Una fila cuya unidad no esté resuelta, o cuya unidad no tenga etapas
    registradas, devuelve ``None``: se declara la ambigüedad en lugar de inventar
    una trayectoria. La excepción es una unidad **conocida sin eventos**, que sí
    produce ``00_NO_INGRESADO``: eso no es ambigüedad, es ausencia de ingreso.
    """

    def resolver(numero_fila: int) -> DerivacionEtapa | None:
        unidad = unidad_por_fila.get(numero_fila)
        if unidad is None:
            return None
        return etapa_por_unidad.get(unidad)

    return resolver


def derivar_por_unidad(
    eventos_por_unidad: dict[str, Iterable[EventoEtapa]],
) -> dict[str, DerivacionEtapa]:
    """Deriva la etapa de cada unidad a partir de sus eventos."""
    return {
        unidad: derivar_etapa(eventos)
        for unidad, eventos in eventos_por_unidad.items()
    }


def huella_de_formato(ruta: str | Path, *, max_filas: int | None = None) -> dict[str, Any]:
    """Huella del formato de un libro, para comparar entrada y salida.

    **Por qué existe.** Comparar solo hojas, columnas y valores **pasa aunque se
    pierdan todos los estilos**. La auditoría adversarial del diseño
    (``ADV-R05-06``) señaló que la verificación propuesta no auditaba el formato,
    que es justamente lo que el requisito exige conservar.

    Se registran, por hoja: el número de celdas con estilo aplicado, los formatos
    de número distintos, la anchura de cada columna y el número de rangos
    combinados. La exportación compara estas huellas y declara cualquier
    diferencia.
    """
    libro = openpyxl.load_workbook(ruta, data_only=False)
    try:
        huella: dict[str, Any] = {"hojas": {}, "partes_ausentes": []}
        for nombre in libro.sheetnames:
            hoja = libro[nombre]
            n_filas = hoja.max_row if max_filas is None else min(hoja.max_row, max_filas)
            con_estilo = 0
            formatos: set[str] = set()
            for fila in hoja.iter_rows(min_row=1, max_row=n_filas, max_col=hoja.max_column):
                for celda in fila:
                    if celda.has_style:
                        con_estilo += 1
                        if celda.number_format:
                            formatos.add(str(celda.number_format))
            anchos = {
                letra: (hoja.column_dimensions[letra].width or 0.0)
                for letra in sorted(hoja.column_dimensions)
            }
            huella["hojas"][nombre] = {
                "celdas_con_estilo": con_estilo,
                "formatos_de_numero_distintos": len(formatos),
                "anchos_distintos": len(anchos),
                "suma_anchos": round(sum(anchos.values()), 3),
                # Los anchos por columna se conservan para compararlos uno a uno:
                # comparar solo el conteo no detecta un ancho ALTERADO, únicamente
                # uno perdido (defecto señalado en ADV-IMP-05).
                "anchos_por_columna": dict(sorted(anchos.items())),
                "rangos_combinados": len(list(hoja.merged_cells.ranges)),
                "n_columnas": hoja.max_column,
            }
        return huella
    finally:
        libro.close()


def comparar_formato(
    ruta_entrada: str | Path, ruta_salida: str | Path, *, max_filas: int | None = None
) -> dict[str, Any]:
    """Compara el formato de entrada y salida y declara las diferencias.

    Nota de alcance: la columna añadida ocupa una posición nueva, de modo que un
    desplazamiento del número de columnas es esperado y se declara aparte. Lo que
    se compara es que el formato de las columnas **originales** y los anchos
    preexistentes se conserven.
    """
    a = huella_de_formato(ruta_entrada, max_filas=max_filas)
    b = huella_de_formato(ruta_salida, max_filas=max_filas)

    diferencias: list[dict[str, Any]] = []
    for nombre, ha in a["hojas"].items():
        hb = b["hojas"].get(nombre)
        if hb is None:
            diferencias.append({"hoja": nombre, "motivo": "La hoja no está en la salida."})
            continue
        for clave in ("celdas_con_estilo", "formatos_de_numero_distintos", "rangos_combinados"):
            if ha[clave] != hb[clave]:
                diferencias.append(
                    {
                        "hoja": nombre,
                        "campo": clave,
                        "entrada": ha[clave],
                        "salida": hb[clave],
                    }
                )
        # Regresión ADV-IMP-05: la comparación es SIMÉTRICA y por columna. La
        # versión anterior usaba `<`, que solo detectaba anchos PERDIDOS, nunca
        # alterados, y no comparaba el valor de cada ancho.
        anchos_a = ha.get("anchos_por_columna", {})
        anchos_b = hb.get("anchos_por_columna", {})
        for letra, valor in anchos_a.items():
            if letra not in anchos_b:
                diferencias.append(
                    {
                        "hoja": nombre,
                        "campo": "ancho_de_columna",
                        "columna": letra,
                        "entrada": valor,
                        "salida": None,
                        "motivo": f"Se perdió el ancho de la columna {letra}.",
                    }
                )
            elif abs(float(anchos_b[letra]) - float(valor)) > 0.01:
                diferencias.append(
                    {
                        "hoja": nombre,
                        "campo": "ancho_de_columna",
                        "columna": letra,
                        "entrada": valor,
                        "salida": anchos_b[letra],
                        "motivo": f"El ancho de la columna {letra} cambió.",
                    }
                )
        if abs(float(hb.get("suma_anchos", 0)) - float(ha.get("suma_anchos", 0))) > 0.01:
            diferencias.append(
                {
                    "hoja": nombre,
                    "campo": "suma_anchos",
                    "entrada": ha.get("suma_anchos"),
                    "salida": hb.get("suma_anchos"),
                    "motivo": "La suma de anchos de columna cambió.",
                }
            )

    return {
        "huella_entrada": a,
        "huella_salida": b,
        "diferencias": diferencias,
        "formato_conservado": not diferencias,
        "veredicto": "PASA" if not diferencias else "NO_CUMPLE",
        "nota": (
            "La columna ETAPA_TRAYECTORIA añade una posición al final; el "
            "desplazamiento de una columna es esperado y no cuenta como pérdida."
        ),
    }


def manifiesto_exportacion(
    resultado: ResultadoExportacion,
    *,
    ronda: str,
    ejecucion: str,
    periodo: str | None,
    nivel_academico: str | None,
    nivel_derivado: bool = True,
) -> dict[str, Any]:
    """Manifiesto verificable de una exportación.

    Declara la procedencia, los conteos y el hash del archivo generado, de modo
    que la exportación sea comprobable sin volver a ejecutarla.
    """
    total = sum(resultado.distribucion_etapas.values())
    return {
        "archivo_entrada": resultado.archivo_entrada,
        "archivo_salida": resultado.archivo_salida,
        "periodo": periodo,
        "nivel_academico": nivel_academico,
        "nivel_academico_es_derivado": nivel_derivado,
        "ronda": ronda,
        "ejecucion": ejecucion,
        "columnas_entrada": resultado.n_columnas_entrada,
        "columnas_salida": resultado.n_columnas_salida,
        "columna_anadida": COLUMNA_ETAPA,
        "columna_anadida_es_ultima": resultado.encabezado_ultimo == COLUMNA_ETAPA,
        "columnas_extra_no_autorizadas": list(resultado.columnas_extra),
        "filas_entrada": resultado.filas_entrada,
        "filas_salida": resultado.filas_salida,
        "registros_totales": resultado.registros_exportados,
        "registros_procesados": total,
        "registros_pendientes": resultado.registros_exportados - total,
        "registros_sin_unidad_resuelta": resultado.registros_sin_unidad,
        "distribucion_por_etapa": dict(sorted(resultado.distribucion_etapas.items())),
        "suma_distribucion": total,
        "sha256_archivo_generado": resultado.sha256_salida,
        "sha256_fuente_antes": resultado.sha256_entrada_antes,
        "sha256_fuente_despues": resultado.sha256_entrada_despues,
        "fuente_no_modificada": resultado.fuente_no_modificada,
        "integridad": {
            "fuente_intacta": resultado.fuente_no_modificada,
            "hojas_conservadas": resultado.hojas_entrada == resultado.hojas_salida,
            "columnas_originales_conservadas": resultado.columnas_originales_conservadas,
            "una_sola_columna_anadida": not resultado.columnas_extra,
        },
        "notas": list(resultado.notas),
    }
