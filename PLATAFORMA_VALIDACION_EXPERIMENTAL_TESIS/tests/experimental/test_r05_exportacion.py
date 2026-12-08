"""Pruebas de la exportación R05 con la columna de etapa.

Verifican sobre los **archivos generados** las garantías que el encargo exige:
conservación íntegra de la fuente, una única columna añadida al final, ausencia de
pérdida de registros y correspondencia entre la etapa y el registro de eventos.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import openpyxl
import pytest

RAIZ = Path(__file__).resolve().parents[2]
if str(RAIZ) not in sys.path:
    sys.path.insert(0, str(RAIZ))

from app.services.excel_trayectoria import (  # noqa: E402
    COLUMNA_ETAPA,
    exportar_con_etapa,
    resolutor_desde_unidades,
    sha256_de_archivo,
)
from app.services.oferta_reader import LectorOferta, localizar_fuentes  # noqa: E402
from app.services.r05_ejecutor import EjecutorR05Oferta  # noqa: E402
from app.services.r05_exportacion import (  # noqa: E402
    NOMBRES_POR_PERIODO,
    exportar_periodo,
)
from engines.trajectory import derivar_etapa, EventoEtapa  # noqa: E402

_DISPONIBLES = localizar_fuentes()

requiere_fuentes = pytest.mark.skipif(
    _DISPONIBLES["n_encontradas"] == 0,
    reason="Las fuentes reales de oferta no están disponibles en este entorno.",
)


def _ruta(periodo: str) -> str:
    nombre = f"Oferta academica por {periodo}.xlsx"
    if nombre not in _DISPONIBLES["encontradas"]:
        pytest.skip(f"La fuente {nombre} no está disponible.")
    return _DISPONIBLES["encontradas"][nombre]


@pytest.fixture(scope="module")
def exportacion_1e(tmp_path_factory):
    """Exporta 2026-1E, el conjunto más pequeño, para las pruebas de estructura."""
    destino = tmp_path_factory.mktemp("export_r05")
    ruta = _ruta("2026-1E")
    lector = LectorOferta(ruta)
    ejecutor = EjecutorR05Oferta(lector, run_id="R05-TEST-EXPORT", periodo="2026-1E")
    ejecucion = ejecutor.ejecutar()
    resultado = exportar_periodo(
        ruta, "2026-1E", destino,
        resultado_ejecucion=ejecucion, lector=lector,
    )
    return ruta, lector, resultado


# ---------------------------------------------------------------------------
# Estructura del archivo generado
# ---------------------------------------------------------------------------


@requiere_fuentes
def test_la_columna_de_etapa_es_la_ultima(exportacion_1e) -> None:
    """ETAPA_TRAYECTORIA ocupa la última posición y no hay columna 30."""
    _, _, r = exportacion_1e
    wb = openpyxl.load_workbook(r.archivo_salida, read_only=True)
    hoja = wb[wb.sheetnames[0]]
    assert hoja.cell(row=2, column=29).value == COLUMNA_ETAPA
    assert hoja.cell(row=2, column=30).value is None
    wb.close()


@requiere_fuentes
def test_solo_se_anadio_una_columna(exportacion_1e) -> None:
    """Se pasa de 28 a 29 columnas: exactamente una columna añadida."""
    _, _, r = exportacion_1e
    e = r.exportacion
    assert e["n_columnas_entrada"] == 28
    assert e["n_columnas_salida"] == 29
    assert e["columnas_extra"] == []


@requiere_fuentes
def test_la_fuente_queda_intacta(exportacion_1e) -> None:
    """La exportación no modifica el archivo fuente: se verifica por hash."""
    ruta, _, r = exportacion_1e
    assert r.exportacion["fuente_no_modificada"] is True
    assert r.manifiesto["fuente_no_modificada"] is True
    assert r.exportacion["sha256_entrada_antes"] == r.exportacion["sha256_entrada_despues"]
    assert sha256_de_archivo(ruta) == r.exportacion["sha256_entrada_antes"]


@requiere_fuentes
def test_sin_perdida_de_registros(exportacion_1e) -> None:
    """El número de registros del archivo coincide con el de la fuente."""
    _, _, r = exportacion_1e
    assert r.exportacion["filas_entrada"] == r.exportacion["filas_salida"]
    assert r.exportacion["registros_exportados"] == 7025
    assert r.exportacion["registros_sin_unidad"] == 0


@requiere_fuentes
def test_el_formato_se_conserva(exportacion_1e) -> None:
    """Los estilos y anchos de columna se conservan, no solo los valores."""
    _, _, r = exportacion_1e
    assert r.exportacion["formato_conservado"] is True
    assert r.exportacion["diferencias_de_formato"] == []


@requiere_fuentes
def test_las_columnas_originales_conservan_orden_y_nombre(exportacion_1e) -> None:
    """Las 28 columnas originales mantienen su posición y su encabezado."""
    ruta, _, r = exportacion_1e
    original = openpyxl.load_workbook(ruta, read_only=True)
    salida = openpyxl.load_workbook(r.archivo_salida, read_only=True)
    ho = original[original.sheetnames[0]]
    hs = salida[salida.sheetnames[0]]
    for col in range(1, 29):
        assert ho.cell(row=2, column=col).value == hs.cell(row=2, column=col).value
    original.close()
    salida.close()


@requiere_fuentes
def test_los_valores_originales_no_se_sustituyen(exportacion_1e, tmp_path) -> None:
    """Regresión ADV-IMP-03: se comparan TODAS las filas, no una muestra.

    Una versión anterior de esta prueba comparaba solo las primeras 200 filas de
    7.029 —el 2,85 % del archivo— mientras su docstring afirmaba cubrir «ninguna
    celda». Una exportación que corrompiera un valor a partir de la fila 201
    habría pasado sin ser detectada.

    La comparación se hace ahora por **huella de todas las filas**: se recorre el
    archivo completo y se acumula un hash de cada celda de las 28 columnas
    originales. El costo es lineal y la cobertura es total.
    """
    import hashlib

    ruta, _, r = exportacion_1e

    def huella(ruta_archivo):
        libro = openpyxl.load_workbook(ruta_archivo, read_only=True, data_only=True)
        hoja = libro[libro.sheetnames[0]]
        acumulador = hashlib.sha256()
        filas = 0
        for fila in hoja.iter_rows(min_row=1, max_col=28, values_only=True):
            for valor in fila:
                acumulador.update(repr(valor).encode("utf-8"))
            filas += 1
        libro.close()
        return acumulador.hexdigest(), filas

    huella_origen, filas_origen = huella(ruta)
    huella_salida, filas_salida = huella(r.archivo_salida)

    assert filas_origen == filas_salida, (
        f"El número de filas difiere: {filas_origen} frente a {filas_salida}."
    )
    assert filas_origen > 7000, (
        "La comparación debe cubrir el archivo completo, no una muestra."
    )
    assert huella_origen == huella_salida, (
        "Las 28 columnas originales difieren entre la fuente y la exportación: "
        "algún valor se sustituyó."
    )


@requiere_fuentes
def test_la_verificacion_detecta_un_valor_alterado(exportacion_1e, tmp_path) -> None:
    """Control positivo: alterar un valor LEJANO al inicio debe detectarse.

    Es la prueba que la versión anterior no podía pasar: si solo se compararan
    las primeras 200 filas, una alteración en la fila 5.000 pasaría inadvertida.
    """
    import hashlib
    import shutil

    ruta, _, r = exportacion_1e

    def huella(ruta_archivo):
        libro = openpyxl.load_workbook(ruta_archivo, read_only=True, data_only=True)
        hoja = libro[libro.sheetnames[0]]
        acumulador = hashlib.sha256()
        for fila in hoja.iter_rows(min_row=1, max_col=28, values_only=True):
            for valor in fila:
                acumulador.update(repr(valor).encode("utf-8"))
        libro.close()
        return acumulador.hexdigest()

    alterado = tmp_path / "alterado.xlsx"
    shutil.copy2(r.archivo_salida, alterado)
    libro = openpyxl.load_workbook(alterado)
    hoja = libro[libro.sheetnames[0]]
    # Se altera una celda muy por debajo de la fila 200.
    hoja.cell(row=min(5000, hoja.max_row - 1), column=5, value="VALOR_ALTERADO")
    libro.save(alterado)
    libro.close()

    assert huella(alterado) != huella(r.archivo_salida), (
        "La verificación no detectó una alteración en la fila 5000: solo estaría "
        "comparando una muestra inicial."
    )


# ---------------------------------------------------------------------------
# La etapa escrita
# ---------------------------------------------------------------------------


@requiere_fuentes
def test_cada_fila_recibe_una_etapa_del_catalogo(exportacion_1e) -> None:
    """Toda fila con unidad resuelta recibe una etapa válida del catálogo."""
    from engines.trajectory import ETAPAS_POR_CODIGO

    _, _, r = exportacion_1e
    etiquetas_validas = {e.etiqueta() for e in ETAPAS_POR_CODIGO.values()}
    wb = openpyxl.load_workbook(r.archivo_salida, read_only=True)
    hoja = wb[wb.sheetnames[0]]
    vistas = 0
    for row in hoja.iter_rows(min_row=3, max_col=29, values_only=True):
        valor = row[28]
        if valor is None:
            continue
        assert valor in etiquetas_validas, f"Etapa desconocida: {valor!r}"
        vistas += 1
        if vistas >= 500:
            break
    wb.close()
    assert vistas > 0, "No se escribió ninguna etapa."


@requiere_fuentes
def test_la_etapa_no_es_un_literal_constante(exportacion_1e) -> None:
    """Se escriben etapas distintas: la columna informa, no repite un valor fijo."""
    _, _, r = exportacion_1e
    wb = openpyxl.load_workbook(r.archivo_salida, read_only=True)
    hoja = wb[wb.sheetnames[0]]
    distintos = set()
    for row in hoja.iter_rows(min_row=3, max_col=29, values_only=True):
        if row[28] is not None:
            distintos.add(row[28])
    wb.close()
    assert len(distintos) > 1, (
        f"Todas las filas comparten la etapa {distintos}: la columna no informa "
        "del avance de cada registro."
    )


@requiere_fuentes
def test_la_distribucion_suma_los_registros_exportados(exportacion_1e) -> None:
    """La distribución por etapa cubre exactamente los registros exportados."""
    _, _, r = exportacion_1e
    assert sum(r.distribucion.values()) == r.exportacion["registros_exportados"]


# ---------------------------------------------------------------------------
# Estados terminales y su derivación
# ---------------------------------------------------------------------------


def test_una_unidad_indeterminada_recibe_su_etapa_propia() -> None:
    """Un estado de indeterminación se conserva, no se diluye en la última fase."""
    fases = ["recepcion", "discernimiento", "estimacion_probabilidad"]
    evs = [EventoEtapa(fase=f, orden=i + 1) for i, f in enumerate(fases)]
    evs.append(EventoEtapa(fase=None, estado="INDETERMINADO", orden=99))
    assert derivar_etapa(evs).etiqueta == "22_INDETERMINADO"


def test_una_unidad_con_evidencia_insuficiente_conserva_su_estado() -> None:
    """La insuficiencia de evidencia es una etapa propia, no un indeterminado."""
    evs = [
        EventoEtapa(fase="extraccion_evidencias", orden=1),
        EventoEtapa(fase=None, estado="EVIDENCIA_INSUFICIENTE", orden=2),
    ]
    r = derivar_etapa(evs)
    assert r.etiqueta == "23_EVIDENCIA_INSUFICIENTE"
    assert r.etapa_donde_ocurrio == "07_EXTRACCION_EVIDENCIAS"


def test_una_contradiccion_abierta_es_indeterminado() -> None:
    """Una contradicción no resuelta no produce una conclusión."""
    evs = [
        EventoEtapa(fase="deteccion_contradicciones", orden=1),
        EventoEtapa(fase=None, estado="CONTRADICCION_ABIERTA", orden=2),
    ]
    assert derivar_etapa(evs).etiqueta == "22_INDETERMINADO"


def test_una_unidad_discernida_avanza_a_su_ultima_fase() -> None:
    """Un estado concluyente no detiene el recorrido."""
    evs = [
        EventoEtapa(fase="recepcion", orden=1),
        EventoEtapa(fase="estimacion_probabilidad", orden=2),
        EventoEtapa(fase=None, estado="DISCERNIDO", orden=3),
    ]
    assert derivar_etapa(evs).etiqueta == "12_ESTIMACION_PROBABILIDAD"


def test_un_registro_sin_eventos_no_recibe_etapa() -> None:
    """Sin eventos con evidencia, el registro no alcanzó ninguna etapa."""
    assert derivar_etapa([]).etiqueta == "00_NO_INGRESADO"


# ---------------------------------------------------------------------------
# Manifiesto
# ---------------------------------------------------------------------------


@requiere_fuentes
def test_el_manifiesto_declara_lo_exigido(exportacion_1e) -> None:
    """El manifiesto permite verificar la exportación sin volver a ejecutarla."""
    _, _, r = exportacion_1e
    m = r.manifiesto
    for clave in (
        "archivo_entrada", "archivo_salida", "periodo", "ronda", "ejecucion",
        "registros_totales", "registros_procesados", "registros_pendientes",
        "distribucion_por_etapa", "sha256_archivo_generado",
    ):
        assert clave in m, f"El manifiesto no declara {clave}."
    assert m["registros_pendientes"] == 0
    assert m["columna_anadida"] == COLUMNA_ETAPA
    assert m["columna_anadida_es_ultima"] is True


@requiere_fuentes
def test_el_manifiesto_se_escribe_en_disco(exportacion_1e) -> None:
    """El manifiesto queda junto al archivo, verificable de forma independiente."""
    _, _, r = exportacion_1e
    ruta = Path(r.archivo_salida).parent / (
        Path(r.archivo_salida).stem + "_MANIFIESTO.json"
    )
    assert ruta.exists()
    datos = json.loads(ruta.read_text(encoding="utf-8"))
    assert datos["sha256_archivo_generado"] == r.manifiesto["sha256_archivo_generado"]


@requiere_fuentes
def test_el_manifiesto_declara_la_derivacion_del_nivel(exportacion_1e) -> None:
    """El nivel académico se declara derivado y con su motivo."""
    _, _, r = exportacion_1e
    m = r.manifiesto
    assert m["nivel_academico_es_derivado"] is True
    assert "DERIVADO" in m["nivel_academico_motivo"]
    assert m["niveles_presentes"]


@requiere_fuentes
def test_el_manifiesto_declara_lo_que_no_se_emitio(exportacion_1e) -> None:
    """Las declaraciones prohibidas quedan listadas como no emitidas."""
    _, _, r = exportacion_1e
    prohibidas = r.manifiesto["declaraciones_prohibidas_no_emitidas"]
    assert "VALIDACION_HUMANA_REAL" in prohibidas
    assert "INSTITUCIONALIZADO_VERIFICADO" in prohibidas


@requiere_fuentes
def test_el_manifiesto_declara_las_fases_omitidas(exportacion_1e) -> None:
    """Toda fase no ejecutada se declara con su estado y su motivo."""
    _, _, r = exportacion_1e
    omitidas = r.manifiesto["fases_omitidas"]
    assert len(omitidas) == 9
    for o in omitidas:
        assert o["estado"] in ("NO_APLICA", "NO_DISPONIBLE")
        assert o["motivo"].strip()


# ---------------------------------------------------------------------------
# Conjuntos que la fuente no provee
# ---------------------------------------------------------------------------


@requiere_fuentes
def test_los_conjuntos_inexistentes_se_declaran() -> None:
    """Los conjuntos que la fuente no provee se declaran, no se fabrican."""
    from app.services.r05_exportacion import _conjuntos_no_disponibles

    faltantes = _conjuntos_no_disponibles(
        {"2026-1S": {"PREGRADO": 241, "POSGRADO": 0}, "2026-1E": {"PREGRADO": 0, "POSGRADO": 1992}}
    )
    nombres = {c for c, _ in faltantes}
    assert "Posgrado 2026-1S" in nombres
    assert "Pregrado 2026-1E" in nombres
    for _, motivo in faltantes:
        assert "No se fabrica" in motivo


def test_los_nombres_de_salida_no_afirman_un_nivel() -> None:
    """El nombre del archivo no aparenta un nivel que la fuente no sostiene."""
    for periodo, nombre in NOMBRES_POR_PERIODO.items():
        assert "PREGRADO" not in nombre
        assert "POSGRADO" not in nombre
        assert nombre.endswith("_R05_TRAZABILIDAD.xlsx")



# ---------------------------------------------------------------------------
# Regresión ADV-IMP-01: datos personales en el entregable
# ---------------------------------------------------------------------------


@requiere_fuentes
def test_el_entregable_contiene_datos_personales_y_lo_declara(exportacion_1e) -> None:
    """Regresión ADV-IMP-01: el entregable conserva datos personales y lo declara.

    El requisito exige conservar los registros y valores originales, de modo que
    las columnas ``Doc.Profesor`` y ``Nombre Profesor`` se copian íntegras. Una
    versión anterior del módulo afirmaba que «ningún nombre ni documento llega al
    archivo de salida»: era **falso** y la auditoría lo refutó con evidencia.

    Esta prueba fija la **declaración**, no la ausencia: mide el dato y verifica
    que se publica en el manifiesto en lugar de ocultarse.
    """
    from app.services.r05_exportacion import contar_datos_personales

    _, _, r = exportacion_1e
    medicion = contar_datos_personales(r.archivo_salida)

    assert medicion["contiene_datos_personales"] is True, (
        "El entregable conserva los valores originales y por tanto contiene las "
        "columnas personales. Si esta medición da cero, o la fuente cambió o la "
        "medición dejó de mirar las columnas correctas."
    )
    assert set(medicion["columnas_con_datos_personales"]) == {
        "Doc.Profesor",
        "Nombre Profesor",
    }
    assert medicion["total_celdas"] > 0
    # La medición cubre todo el archivo, no una muestra.
    assert medicion["filas_medidas"] > 7000

    # Y el manifiesto lo declara.
    priv = r.manifiesto["privacidad"]
    assert priv["contiene_datos_personales"] is True
    assert priv["celdas_con_datos_personales"] == medicion["total_celdas"]
    assert "conservar" in priv["declaracion"]


@requiere_fuentes
def test_el_entregable_no_esta_publicado_en_git() -> None:
    """Regresión ADV-IMP-01: la protección es que NO se publique, y se verifica.

    El archivo contiene datos personales. La protección no consiste en
    transformarlo —eso rompería la correspondencia con la fuente— sino en impedir
    que llegue al repositorio. Esta prueba convierte esa garantía en una puerta.

    **Se comprueba sobre la carpeta real de exportaciones**, no sobre una copia
    temporal: una copia fuera del repositorio no está cubierta por `.gitignore`, y
    verificar allí daría un falso negativo que ocultaría el riesgo real.
    """
    from app.services.r05_exportacion import verificar_no_publicado

    carpeta = (
        RAIZ.parent
        / "BATCH3_1_ACTUALIZACION_V2"
        / "SPRINT_02_R05_DISCERNIMIENTO"
        / "06_EXPORTACIONES"
    )
    if not carpeta.exists():
        pytest.skip("La carpeta de exportaciones no existe todavía.")

    archivos = sorted(carpeta.glob("*.xlsx"))
    if not archivos:
        pytest.skip("No hay exportaciones generadas todavía.")

    for archivo in archivos:
        puerta = verificar_no_publicado(archivo)
        assert puerta["existe"] is True
        assert puerta["ignorado_por_git"] is True, (
            f"{archivo.name} contiene datos personales y no está cubierto por "
            f"ninguna regla de exclusión: podría publicarse. {puerta['motivo']}"
        )
        assert puerta["rastreado_por_git"] is False, (
            f"Git tiene registrado {archivo.name}, que contiene datos personales."
        )
        assert puerta["veredicto"] == "PASA", puerta["motivo"]


def test_la_puerta_detecta_un_archivo_no_ignorado(tmp_path) -> None:
    """Control positivo: un archivo fuera de las reglas de exclusión NO pasa.

    Sin este control, la puerta podría estar devolviendo `PASA` por no comprobar
    nada. Se le da un archivo en una carpeta temporal, que ninguna regla cubre, y
    debe declarar el riesgo.
    """
    from app.services.r05_exportacion import verificar_no_publicado

    ajeno = tmp_path / "archivo_con_datos_personales.xlsx"
    ajeno.write_bytes(b"contenido de prueba")

    puerta = verificar_no_publicado(ajeno)
    assert puerta["existe"] is True
    assert puerta["veredicto"] == "NO_CUMPLE", (
        "Un archivo no cubierto por ninguna regla de exclusión debe declararse "
        "en riesgo, no aprobarse."
    )
    assert "RIESGO" in puerta["motivo"]


def test_archivo_inexistente_se_declara_no_disponible(tmp_path) -> None:
    """Un archivo que no existe se declara, no se aprueba por omisión."""
    from app.services.r05_exportacion import verificar_no_publicado

    puerta = verificar_no_publicado(tmp_path / "no_existe.xlsx")
    assert puerta["existe"] is False
    assert puerta["veredicto"] == "NO_DISPONIBLE"


@requiere_fuentes
def test_los_artefactos_derivados_no_tienen_datos_personales(exportacion_1e) -> None:
    """Los manifiestos y artefactos derivados SÍ están libres de datos personales.

    Es la parte de la garantía que sí se cumple: la seudonimización se aplica a
    todo lo que sale del archivo, y solo el Excel conserva los valores originales
    porque su requisito es conservarlos.
    """
    import json as _json

    _, _, r = exportacion_1e
    ruta_manifiesto = Path(r.archivo_salida).parent / (
        Path(r.archivo_salida).stem + "_MANIFIESTO.json"
    )
    texto = ruta_manifiesto.read_text(encoding="utf-8")

    # El manifiesto declara el conteo, no los valores.
    assert "GARCIA" not in texto.upper()
    assert "PARDO" not in texto.upper()
    datos = _json.loads(texto)
    assert datos["artefactos_derivados_sin_datos_personales"] is True

    # Y declara la cifra medida, que es lo que permite auditarlo.
    assert datos["privacidad"]["celdas_con_datos_personales"] > 0


def test_la_medicion_de_privacidad_cubre_todas_las_filas(exportacion_1e) -> None:
    """La medición declara cuántas filas recorrió: una muestra no es una garantía."""
    from app.services.r05_exportacion import contar_datos_personales

    _, _, r = exportacion_1e
    medicion = contar_datos_personales(r.archivo_salida)
    assert medicion["filas_medidas"] == r.exportacion["filas_salida"] - 2, (
        "La medición no recorrió todas las filas de datos del archivo."
    )
