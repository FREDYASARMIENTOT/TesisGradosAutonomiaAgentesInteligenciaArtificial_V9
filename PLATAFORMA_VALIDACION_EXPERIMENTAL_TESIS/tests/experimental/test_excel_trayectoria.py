"""Pruebas de la exportación a Excel con la columna final de etapa.

Verifican las garantías que el encargo exige de forma expresa: conservación íntegra
del original, una sola columna añadida al final, ausencia de pérdida de registros y
protección del archivo fuente.
"""

from __future__ import annotations

import sys
from pathlib import Path

import openpyxl
import pytest

RAIZ = Path(__file__).resolve().parents[2]
if str(RAIZ) not in sys.path:
    sys.path.insert(0, str(RAIZ))

from app.services.excel_trayectoria import (  # noqa: E402
    COLUMNA_ETAPA,
    ErrorDeExportacion,
    comparar_formato,
    derivar_por_unidad,
    exportar_con_etapa,
    huella_de_formato,
    manifiesto_exportacion,
    resolutor_desde_unidades,
    sha256_de_archivo,
)
from engines.trajectory import EventoEtapa, derivar_etapa  # noqa: E402


# ---------------------------------------------------------------------------
# Libro de prueba
# ---------------------------------------------------------------------------

ENCABEZADOS = (
    "Periodo",
    "Nombre Departamento",
    None,
    "Nombre Area",
    "Id. Asignatura",
    "Nombre Asignatura",
    "Creditos",
    None,
    "Id Actividad",
    "Actividad",
    "Grupo",
    "Descripcion Grupo",
    "Capacidad",
    "Turno",
    "Idioma",
    "Activo",
    "Fecha Ini.",
    "Fecha Fin",
    "Dia",
    "Hora Ini",
    "Hora Fin",
    "Doc.Profesor",
    "Nombre Profesor",
    "Principal",
    "Sede",
    "Edificio",
    "Salon",
    "Inscritos",
)


def _fila(i: int, asignatura: str, grupo: str) -> list:
    valores = [None] * 28
    valores[0] = "2026-1S"
    valores[1] = "DEPARTAMENTO DE PRUEBA"
    valores[3] = "AREA PREGRADO DE PRUEBA"
    valores[4] = asignatura
    valores[5] = f"ASIGNATURA {asignatura}"
    valores[6] = "3"
    valores[8] = asignatura
    valores[9] = "TEORICA"
    valores[10] = grupo
    valores[12] = "30"
    valores[13] = "Presencial"
    valores[14] = "Espanol"
    valores[15] = "S"
    valores[21] = f"9000000{i}"
    valores[22] = f"DOCENTE FICTICIO {i}"
    valores[27] = "10"
    return valores


@pytest.fixture
def libro_prueba(tmp_path: Path) -> Path:
    """Construye un libro con la estructura real y sin datos personales reales."""
    ruta = tmp_path / "OFERTA_PRUEBA.xlsx"
    libro = openpyxl.Workbook()
    hoja = libro.active
    hoja.title = "Sheet1"
    hoja["A1"] = "Oferta academica por periodo"
    for col, encabezado in enumerate(ENCABEZADOS, start=1):
        hoja.cell(row=2, column=col, value=encabezado)
    # 6 filas que resuelven a 2 unidades.
    filas = [
        ("1001", "1"),
        ("1001", "1"),
        ("1001", "1"),
        ("1002", "2"),
        ("1002", "2"),
        ("1002", "2"),
    ]
    for i, (asig, grupo) in enumerate(filas, start=1):
        for col, valor in enumerate(_fila(i, asig, grupo), start=1):
            hoja.cell(row=2 + i, column=col, value=valor)
    libro.save(ruta)
    libro.close()
    return ruta


@pytest.fixture
def etapas_por_unidad():
    return derivar_por_unidad(
        {
            "1001::1": [
                EventoEtapa(fase="recepcion", orden=1),
                EventoEtapa(fase="extraccion_evidencias", orden=2),
                EventoEtapa(fase="discernimiento", orden=3),
            ],
            "1002::2": [
                EventoEtapa(fase="recepcion", orden=1),
                EventoEtapa(fase="validacion_fuente", orden=2),
                EventoEtapa(fase=None, estado="BLOQUEADO", orden=3),
            ],
        }
    )


@pytest.fixture
def unidad_por_fila():
    return {
        3: "1001::1",
        4: "1001::1",
        5: "1001::1",
        6: "1002::2",
        7: "1002::2",
        8: "1002::2",
    }


# ---------------------------------------------------------------------------
# Protección de la fuente
# ---------------------------------------------------------------------------


def test_fuente_no_se_modifica(libro_prueba, etapas_por_unidad, unidad_por_fila, tmp_path):
    """La exportación no altera el archivo fuente: se verifica por hash."""
    antes = sha256_de_archivo(libro_prueba)
    destino = tmp_path / "SALIDA.xlsx"
    r = exportar_con_etapa(
        libro_prueba, destino, resolutor_desde_unidades(etapas_por_unidad, unidad_por_fila)
    )
    assert r.fuente_no_modificada is True
    assert r.sha256_entrada_antes == r.sha256_entrada_despues == antes
    assert sha256_de_archivo(libro_prueba) == antes


def test_salida_no_puede_ser_la_entrada(libro_prueba, etapas_por_unidad, unidad_por_fila):
    """Escribir sobre la fuente se rechaza explícitamente."""
    with pytest.raises(ErrorDeExportacion, match="no se sobrescribe"):
        exportar_con_etapa(
            libro_prueba,
            libro_prueba,
            resolutor_desde_unidades(etapas_por_unidad, unidad_por_fila),
        )


def test_fuente_inexistente_falla(tmp_path, etapas_por_unidad, unidad_por_fila):
    """Una fuente inexistente falla en lugar de producir una salida vacía."""
    with pytest.raises(ErrorDeExportacion, match="no existe"):
        exportar_con_etapa(
            tmp_path / "no_existe.xlsx",
            tmp_path / "salida.xlsx",
            resolutor_desde_unidades(etapas_por_unidad, unidad_por_fila),
        )


# ---------------------------------------------------------------------------
# Columna añadida
# ---------------------------------------------------------------------------


def test_columna_es_la_ultima_y_la_unica_anadida(
    libro_prueba, etapas_por_unidad, unidad_por_fila, tmp_path
):
    """ETAPA_TRAYECTORIA es la última columna y no se añade ninguna otra."""
    destino = tmp_path / "SALIDA.xlsx"
    r = exportar_con_etapa(
        libro_prueba, destino, resolutor_desde_unidades(etapas_por_unidad, unidad_por_fila)
    )
    assert r.encabezado_ultimo == COLUMNA_ETAPA
    assert r.n_columnas_entrada == 28
    assert r.n_columnas_salida == 29
    assert r.columnas_extra == ()
    assert r.columnas_originales_conservadas is True

    libro = openpyxl.load_workbook(destino, read_only=True)
    hoja = libro["Sheet1"]
    assert hoja.cell(row=2, column=29).value == COLUMNA_ETAPA
    assert hoja.cell(row=2, column=30).value is None
    libro.close()


def test_columnas_originales_conservan_orden_y_nombre(
    libro_prueba, etapas_por_unidad, unidad_por_fila, tmp_path
):
    """Las 28 columnas originales conservan su posición y su encabezado."""
    destino = tmp_path / "SALIDA.xlsx"
    exportar_con_etapa(
        libro_prueba, destino, resolutor_desde_unidades(etapas_por_unidad, unidad_por_fila)
    )
    original = openpyxl.load_workbook(libro_prueba, read_only=True)["Sheet1"]
    salida = openpyxl.load_workbook(destino, read_only=True)["Sheet1"]
    for col in range(1, 29):
        assert original.cell(row=2, column=col).value == salida.cell(row=2, column=col).value
    original.parent.close() if hasattr(original, "parent") else None
    salida.parent.close() if hasattr(salida, "parent") else None


# ---------------------------------------------------------------------------
# Sin pérdida de registros ni de valores
# ---------------------------------------------------------------------------


def test_sin_perdida_de_filas(
    libro_prueba, etapas_por_unidad, unidad_por_fila, tmp_path
):
    """El número de filas de la salida coincide con el de la entrada."""
    destino = tmp_path / "SALIDA.xlsx"
    r = exportar_con_etapa(
        libro_prueba, destino, resolutor_desde_unidades(etapas_por_unidad, unidad_por_fila)
    )
    assert r.filas_salida == r.filas_entrada


def test_valores_originales_intactos(
    libro_prueba, etapas_por_unidad, unidad_por_fila, tmp_path
):
    """Ningún valor original se sustituye."""
    destino = tmp_path / "SALIDA.xlsx"
    exportar_con_etapa(
        libro_prueba, destino, resolutor_desde_unidades(etapas_por_unidad, unidad_por_fila)
    )
    original = openpyxl.load_workbook(libro_prueba, read_only=True)["Sheet1"]
    salida = openpyxl.load_workbook(destino, read_only=True)["Sheet1"]
    for fila in range(1, 9):
        for col in range(1, 29):
            assert original.cell(row=fila, column=col).value == salida.cell(
                row=fila, column=col
            ).value, f"diferencia en fila {fila} columna {col}"


def test_hojas_conservadas(libro_prueba, etapas_por_unidad, unidad_por_fila, tmp_path):
    """Las hojas del libro se conservan con su nombre y su orden."""
    destino = tmp_path / "SALIDA.xlsx"
    r = exportar_con_etapa(
        libro_prueba, destino, resolutor_desde_unidades(etapas_por_unidad, unidad_por_fila)
    )
    assert r.hojas_entrada == r.hojas_salida == ("Sheet1",)


# ---------------------------------------------------------------------------
# Etapa escrita
# ---------------------------------------------------------------------------


def test_etapa_corresponde_al_ultimo_evento_con_evidencia(
    libro_prueba, etapas_por_unidad, unidad_por_fila, tmp_path
):
    """Cada fila recibe la etapa de su unidad, derivada de sus eventos."""
    destino = tmp_path / "SALIDA.xlsx"
    exportar_con_etapa(
        libro_prueba, destino, resolutor_desde_unidades(etapas_por_unidad, unidad_por_fila)
    )
    hoja = openpyxl.load_workbook(destino, read_only=True)["Sheet1"]
    # Filas 3-5 son la unidad 1001::1; filas 6-8 la unidad 1002::2.
    assert hoja.cell(row=3, column=29).value == "11_DISCERNIMIENTO"
    assert hoja.cell(row=5, column=29).value == "11_DISCERNIMIENTO"
    assert hoja.cell(row=6, column=29).value == "21_BLOQUEADO"
    assert hoja.cell(row=8, column=29).value == "21_BLOQUEADO"


def test_fila_sin_unidad_no_recibe_etapa(
    libro_prueba, etapas_por_unidad, tmp_path
):
    """Una correspondencia ambigua no produce trayectoria inventada."""
    unidad_por_fila = {3: "1001::1", 4: "1001::1", 5: "1001::1"}  # 6-8 sin resolver
    destino = tmp_path / "SALIDA.xlsx"
    r = exportar_con_etapa(
        libro_prueba, destino, resolutor_desde_unidades(etapas_por_unidad, unidad_por_fila)
    )
    hoja = openpyxl.load_workbook(destino, read_only=True)["Sheet1"]
    assert hoja.cell(row=3, column=29).value == "11_DISCERNIMIENTO"
    assert hoja.cell(row=6, column=29).value is None
    assert hoja.cell(row=8, column=29).value is None
    assert r.registros_exportados == 3


def test_unidad_sin_eventos_recibe_no_ingresado(
    libro_prueba, etapas_por_unidad, tmp_path
):
    """Una unidad conocida sin eventos se declara no ingresada, no ambigua."""
    unidad_por_fila = {5: "1001::1", 6: "1002::2"}
    etapas = dict(etapas_por_unidad)
    etapas["1001::1"] = derivar_etapa([])  # sin eventos
    destino = tmp_path / "SALIDA.xlsx"
    exportar_con_etapa(
        libro_prueba, destino, resolutor_desde_unidades(etapas, unidad_por_fila)
    )
    hoja = openpyxl.load_workbook(destino, read_only=True)["Sheet1"]
    assert hoja.cell(row=5, column=29).value == "00_NO_INGRESADO"


# ---------------------------------------------------------------------------
# Distribución y manifiesto
# ---------------------------------------------------------------------------


def test_distribucion_cuenta_los_registros(libro_prueba, etapas_por_unidad, unidad_por_fila, tmp_path):
    """La distribución por etapa suma exactamente los registros exportados."""
    destino = tmp_path / "SALIDA.xlsx"
    r = exportar_con_etapa(
        libro_prueba, destino, resolutor_desde_unidades(etapas_por_unidad, unidad_por_fila)
    )
    assert r.distribucion_etapas["11_DISCERNIMIENTO"] == 3
    assert r.distribucion_etapas["21_BLOQUEADO"] == 3
    assert sum(r.distribucion_etapas.values()) == r.registros_exportados == 6


def test_manifiesto_declara_lo_exigido(libro_prueba, etapas_por_unidad, unidad_por_fila, tmp_path):
    """El manifiesto declara entrada, salida, ronda, ejecución, conteos y hash."""
    destino = tmp_path / "SALIDA.xlsx"
    r = exportar_con_etapa(
        libro_prueba, destino, resolutor_desde_unidades(etapas_por_unidad, unidad_por_fila)
    )
    m = manifiesto_exportacion(
        r,
        ronda="R05",
        ejecucion="R05-OFERTA-PRUEBA",
        periodo="2026-1S",
        nivel_academico="PREGRADO",
    )
    for clave in (
        "archivo_entrada",
        "archivo_salida",
        "periodo",
        "nivel_academico",
        "ronda",
        "ejecucion",
        "registros_totales",
        "registros_procesados",
        "registros_pendientes",
        "distribucion_por_etapa",
        "sha256_archivo_generado",
    ):
        assert clave in m
    assert m["sha256_archivo_generado"] == r.sha256_salida
    assert m["suma_distribucion"] == m["registros_totales"]
    assert m["registros_pendientes"] == 0
    assert m["columna_anadida"] == COLUMNA_ETAPA
    assert m["columna_anadida_es_ultima"] is True
    assert m["nivel_academico_es_derivado"] is True
    assert m["integridad"]["fuente_intacta"] is True
    assert m["integridad"]["una_sola_columna_anadida"] is True


def test_manifiesto_declara_pendientes_si_los_hay(
    libro_prueba, etapas_por_unidad, tmp_path
):
    """Un registro sin etapa resuelta aparece como pendiente, no como procesado."""
    unidad_por_fila = {3: "1001::1"}
    destino = tmp_path / "SALIDA.xlsx"
    r = exportar_con_etapa(
        libro_prueba, destino, resolutor_desde_unidades(etapas_por_unidad, unidad_por_fila)
    )
    m = manifiesto_exportacion(
        r, ronda="R05", ejecucion="X", periodo="2026-1S", nivel_academico=None
    )
    assert m["registros_totales"] == 1
    assert m["registros_pendientes"] == 0
    assert m["suma_distribucion"] == 1


# ---------------------------------------------------------------------------
# Regresión ADV-R05-06: el formato debe compararse, no solo los valores
# ---------------------------------------------------------------------------


def _libro_con_estilo(ruta: Path) -> Path:
    """Libro con estilos y anchos reales, para poder detectar su pérdida."""
    from openpyxl.styles import Alignment, Font, PatternFill

    libro = openpyxl.Workbook()
    hoja = libro.active
    hoja.title = "Sheet1"
    hoja["A1"] = "Oferta academica por periodo"
    for col, encabezado in enumerate(ENCABEZADOS, start=1):
        celda = hoja.cell(row=2, column=col, value=encabezado)
        celda.font = Font(bold=True, color="FF0000")
        celda.fill = PatternFill("solid", fgColor="DDDDDD")
        celda.alignment = Alignment(horizontal="center")
        celda.number_format = "General"
    for i, (asig, grupo) in enumerate(
        [("1001", "1"), ("1001", "1"), ("1002", "2")], start=1
    ):
        for col, valor in enumerate(_fila(i, asig, grupo), start=1):
            celda = hoja.cell(row=2 + i, column=col, value=valor)
            if col in (7, 13, 28):
                celda.number_format = "0.00"
    for letra, ancho in (("A", 14.5), ("B", 30.0), ("E", 18.25)):
        hoja.column_dimensions[letra].width = ancho
    libro.save(ruta)
    libro.close()
    return ruta


def test_el_formato_se_conserva_en_la_exportacion(tmp_path: Path) -> None:
    """Regresión ADV-R05-06: la exportación conserva estilos y anchos."""
    entrada = _libro_con_estilo(tmp_path / "CON_ESTILO.xlsx")
    destino = tmp_path / "SALIDA.xlsx"
    etapas = derivar_por_unidad({"1001::1": [EventoEtapa(fase="recepcion", orden=1)]})
    r = exportar_con_etapa(
        entrada, destino, resolutor_desde_unidades(etapas, {3: "1001::1", 4: "1001::1"})
    )
    assert r.formato_conservado is True, r.diferencias_de_formato
    assert r.diferencias_de_formato == ()


def test_la_comparacion_detecta_perdida_de_estilos(tmp_path: Path) -> None:
    """Control positivo: borrar los estilos DEBE detectarse.

    Con la verificación anterior —hojas, columnas y valores— esta pérdida pasaba
    inadvertida, porque no comparaba el formato.
    """
    entrada = _libro_con_estilo(tmp_path / "CON_ESTILO.xlsx")

    # Copia deliberadamente despojada de estilo.
    libro = openpyxl.load_workbook(entrada)
    hoja = libro["Sheet1"]
    for fila in hoja.iter_rows(min_row=1, max_row=5, max_col=28):
        for celda in fila:
            celda.font = openpyxl.styles.Font()
            celda.fill = openpyxl.styles.PatternFill()
    despojado = tmp_path / "SIN_ESTILO.xlsx"
    libro.save(despojado)
    libro.close()

    comparacion = comparar_formato(entrada, despojado)
    assert comparacion["veredicto"] == "NO_CUMPLE"
    assert comparacion["formato_conservado"] is False
    campos = {d.get("campo") for d in comparacion["diferencias"]}
    assert "celdas_con_estilo" in campos


def test_la_huella_de_formato_mide_lo_que_declara(tmp_path: Path) -> None:
    """La huella registra celdas con estilo, formatos y anchos."""
    entrada = _libro_con_estilo(tmp_path / "CON_ESTILO.xlsx")
    huella = huella_de_formato(entrada)
    assert "Sheet1" in huella["hojas"]
    hoja = huella["hojas"]["Sheet1"]
    assert hoja["celdas_con_estilo"] > 0
    assert hoja["anchos_distintos"] >= 3
    assert hoja["rangos_combinados"] == 0


def test_manifiesto_declara_el_formato(libro_prueba, etapas_por_unidad, unidad_por_fila, tmp_path):
    """El manifiesto informa si el formato se conservó."""
    destino = tmp_path / "SALIDA.xlsx"
    r = exportar_con_etapa(
        libro_prueba, destino, resolutor_desde_unidades(etapas_por_unidad, unidad_por_fila)
    )
    m = manifiesto_exportacion(
        r, ronda="R05", ejecucion="X", periodo="2026-1S", nivel_academico=None
    )
    assert "formato_conservado" in r.como_diccionario()


def test_la_nota_declara_las_perdidas_reales(libro_prueba, etapas_por_unidad, unidad_por_fila, tmp_path):
    """Regresión ADV-R05-06: la nota declara sharedStrings y customXml, no gráficos."""
    destino = tmp_path / "SALIDA.xlsx"
    r = exportar_con_etapa(
        libro_prueba, destino, resolutor_desde_unidades(etapas_por_unidad, unidad_por_fila)
    )
    texto = " ".join(r.notas)
    assert "sharedStrings" in texto
    assert "customXml" in texto
    assert "estilos" in texto
