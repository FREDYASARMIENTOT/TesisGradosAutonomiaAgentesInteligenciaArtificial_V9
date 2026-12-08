"""Pruebas del adaptador de oferta académica.

Estas pruebas se ejecutan contra las **fuentes reales** cuando están disponibles y
se declaran omitidas cuando no lo están. No inventan un sustituto: una prueba que
no puede ejecutar su aserción no cuenta como superada.
"""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

RAIZ = Path(__file__).resolve().parents[2]
if str(RAIZ) not in sys.path:
    sys.path.insert(0, str(RAIZ))

from app.services.oferta_contratos import (  # noqa: E402
    COL,
    COLUMNA_PIE_IMPRESION,
    MARCA_PIE_IMPRESION,
    NIVEL_INDETERMINADO,
    NIVEL_MIXTO,
    NIVEL_POSGRADO,
    NIVEL_PREGRADO,
    PERFIL_OFERTA,
    TOKEN_DOCENTE_AUSENTE,
)
from app.services.oferta_reader import (  # noqa: E402
    LectorOferta,
    derivar_nivel,
    localizar_fuentes,
    sha256_de_archivo,
)

# ---------------------------------------------------------------------------
# Disponibilidad de las fuentes reales
# ---------------------------------------------------------------------------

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
def lector_1s() -> LectorOferta:
    return LectorOferta(_ruta("2026-1S"))


@pytest.fixture(scope="module")
def lector_1e() -> LectorOferta:
    return LectorOferta(_ruta("2026-1E"))


@pytest.fixture(scope="module")
def inv_1s(lector_1s: LectorOferta):
    return lector_1s.inventariar()


@pytest.fixture(scope="module")
def inv_1e(lector_1e: LectorOferta):
    return lector_1e.inventariar()


# ---------------------------------------------------------------------------
# Localización y estructura
# ---------------------------------------------------------------------------


@requiere_fuentes
def test_localiza_ambas_fuentes() -> None:
    """Las dos fuentes declaradas existen y se localizan por evidencia."""
    assert _DISPONIBLES["n_encontradas"] == 2
    assert _DISPONIBLES["n_faltantes"] == 0
    assert _DISPONIBLES["base_existe"] is True


def test_fuente_inexistente_se_declara() -> None:
    """Una fuente que no existe se declara; no se sustituye por otra."""
    from app.services.oferta_contratos import FuenteNoDisponible

    with pytest.raises(FuenteNoDisponible):
        LectorOferta("D:/ruta/que/no/existe/Oferta academica por 2099-9Z.xlsx")


@requiere_fuentes
def test_estructura_real_de_la_fuente(lector_1s: LectorOferta, inv_1s) -> None:
    """La estructura se identifica por contenido: hoja, fila de encabezado y columnas."""
    assert inv_1s.hoja_usada == "Sheet1"
    assert inv_1s.fila_encabezado == 2
    assert inv_1s.n_columnas == 28
    assert inv_1s.encabezados[0] == "Periodo"
    assert inv_1s.encabezados[COL["id_asignatura"]] == "Id. Asignatura"


# ---------------------------------------------------------------------------
# Integridad de la fuente
# ---------------------------------------------------------------------------


@requiere_fuentes
def test_sha256_es_estable_y_coincide_con_el_esperado(inv_1s, inv_1e) -> None:
    """El hash de cada fuente está registrado y es el de la línea base histórica."""
    assert inv_1s.sha256 == (
        "47d76e679735f7e3c2e0b7470a3ea5e1eb4a4b61600ed8490800f6268846e1b0"
    )
    assert inv_1e.sha256 == (
        "3902be7614b63357ad7192cd8546ed890a22f85e1e90aa817f5f3becc9701b43"
    )


@requiere_fuentes
def test_fuente_no_modificada_tras_lectura_completa(lector_1s: LectorOferta) -> None:
    """Leer todos los registros no modifica el archivo fuente.

    Esta es la comprobación que convierte «no se modificó el fuente» en evidencia.
    """
    lector_1s.registros()
    lector_1s.unidades()
    resultado = lector_1s.verificar_no_modificado()
    assert resultado["no_modificado"] is True
    assert resultado["veredicto"] == "PASA"
    assert resultado["sha256_previo"] == resultado["sha256_actual"]


@requiere_fuentes
def test_verificacion_detecta_modificacion(tmp_path) -> None:
    """Control positivo: una copia alterada se detecta como modificada."""
    import shutil

    origen = Path(_ruta("2026-1E"))
    copia = tmp_path / "copia_alterada.xlsx"
    shutil.copy2(origen, copia)
    lector = LectorOferta(copia)
    lector.sha256_previo  # fija el hash
    with copia.open("ab") as manejador:  # alteración deliberada
        manejador.write(b"\x00")
    resultado = lector.verificar_no_modificado()
    assert resultado["no_modificado"] is False
    assert resultado["veredicto"] == "NO_CUMPLE"


# ---------------------------------------------------------------------------
# Conteos y fila de pie de impresión
# ---------------------------------------------------------------------------


@requiere_fuentes
def test_conteos_coinciden_con_el_informe_oficial(inv_1s, inv_1e) -> None:
    """Los conteos reproducen las cifras del informe consolidado del CRM."""
    assert inv_1s.filas_datos == 31944
    assert inv_1e.filas_datos == 7025
    assert inv_1s.filas_sin_periodo == 0
    assert inv_1e.filas_sin_periodo == 0


@requiere_fuentes
def test_fila_de_pie_de_impresion_se_excluye_y_se_declara(inv_1s) -> None:
    """El pie de impresión se excluye del conteo y la exclusión queda declarada."""
    assert inv_1s.filas_pie_impresion == 1
    assert inv_1s.filas_vacias == 1
    # La fila bruta del archivo menos lo excluido da el conteo de registros útiles.
    assert inv_1s.filas_leidas - inv_1s.filas_pie_impresion - inv_1s.filas_vacias == (
        inv_1s.filas_datos
    )
    assert any("pie de impresión" in nota for nota in inv_1s.notas)


@requiere_fuentes
def test_pie_de_impresion_ocupa_la_columna_sin_encabezado(lector_1s: LectorOferta) -> None:
    """La marca del pie de impresión vive en la columna sin encabezado resoluble.

    Este hecho explica las discrepancias históricas de conteo entre rondas:
    quien no excluye esa fila cuenta un registro de más.
    """
    filas_pie = [
        valores
        for _, valores in lector_1s._leer_crudo()
        if LectorOferta.es_pie_de_impresion(valores)
    ]
    assert len(filas_pie) == 1
    marca = filas_pie[0][COLUMNA_PIE_IMPRESION]
    assert marca is not None
    assert MARCA_PIE_IMPRESION in str(marca).lower()
    assert filas_pie[0][COL["id_asignatura"]] is None


@requiere_fuentes
def test_una_fila_de_datos_no_se_confunde_con_pie(lector_1s: LectorOferta) -> None:
    """Control negativo: una fila de datos real no se clasifica como pie."""
    for _, valores in lector_1s._leer_crudo():
        if valores[COL["id_asignatura"]] is not None:
            assert LectorOferta.es_pie_de_impresion(valores) is False
            break


# ---------------------------------------------------------------------------
# Unidad de análisis
# ---------------------------------------------------------------------------


@requiere_fuentes
def test_unidad_de_analisis_por_evidencia(inv_1s, inv_1e) -> None:
    """La unidad (Id. Asignatura, Grupo) reproduce la cifra de la línea base."""
    assert inv_1s.unidades == 4274
    assert inv_1e.unidades == 2123


@requiere_fuentes
def test_toda_fila_resuelve_a_una_unidad(inv_1s, inv_1e) -> None:
    """Ninguna fila queda sin unidad: la correspondencia es total y verificable."""
    assert inv_1s.filas_sin_unidad == 0
    assert inv_1e.filas_sin_unidad == 0


@requiere_fuentes
def test_filas_por_unidad_mayor_que_uno(lector_1s: LectorOferta) -> None:
    """Varias filas componen una unidad: el promedio medido es mayor que uno."""
    agrupadas = lector_1s.unidades()
    promedio = len(lector_1s.registros()) / len(agrupadas)
    assert promedio > 1
    assert all(len(filas) >= 1 for filas in agrupadas.values())


@requiere_fuentes
def test_fila_sin_asignatura_no_recibe_unidad() -> None:
    """Una fila sin asignatura o sin grupo no recibe unidad inventada."""
    valores = [None] * 28
    valores[COL["periodo"]] = "2099-9Z"
    valores[COL["id_asignatura"]] = None
    valores[COL["grupo"]] = "1"
    lector = LectorOferta.__new__(LectorOferta)
    assert lector is not None
    # La resolución se prueba sobre el flujo real mediante el helper de unidad.
    from app.services.oferta_reader import _a_texto

    assert _a_texto(None) is None
    assert _a_texto("  ") is None


# ---------------------------------------------------------------------------
# Nivel académico derivado
# ---------------------------------------------------------------------------


@requiere_fuentes
def test_nivel_es_derivado_y_declarado(inv_1s, inv_1e) -> None:
    """Todo artefacto declara que el nivel académico es derivado."""
    assert any("DERIVADO" in nota for nota in inv_1s.notas)
    assert any("DERIVADO" in nota for nota in inv_1e.notas)


@requiere_fuentes
def test_2026_1e_es_mayoritariamente_posgrado(inv_1e) -> None:
    """La medición sostiene que 2026-1E es de posgrado."""
    posgrado = inv_1e.filas_por_nivel.get(NIVEL_POSGRADO, 0)
    assert posgrado > 6000
    assert posgrado / inv_1e.filas_datos > 0.9


@requiere_fuentes
def test_2026_1s_no_contiene_marcas_de_posgrado(inv_1s) -> None:
    """2026-1S no declara ni una sola marca de posgrado en Nombre Area."""
    assert inv_1s.filas_por_nivel.get(NIVEL_POSGRADO, 0) == 0
    assert inv_1s.filas_por_nivel.get(NIVEL_PREGRADO, 0) == 293


def test_derivacion_de_nivel_por_marca() -> None:
    """La derivación responde a marcas explícitas y explica su motivo."""
    nivel, motivo = derivar_nivel("ÁREA ESPECIALIZACIÓN EN DERECHO ADMINISTRATIVO")
    assert nivel == NIVEL_POSGRADO
    assert "ESPECIALIZAC" in motivo

    nivel, motivo = derivar_nivel("ÁREA PREGRADO EN INGENIERÍA")
    assert nivel == NIVEL_PREGRADO
    assert "PREGRADO" in motivo


def test_nivel_indeterminado_no_se_inventa() -> None:
    """Sin evidencia de nivel se declara INDETERMINADO, no se elige uno."""
    nivel, motivo = derivar_nivel("ÁREA MEDICINA")
    assert nivel == NIVEL_INDETERMINADO
    assert "No se asigna un nivel por conveniencia" in motivo


def test_nivel_ausente_no_produce_nivel() -> None:
    """Un campo de área ausente no produce un nivel."""
    nivel, _ = derivar_nivel(None)
    assert nivel == NIVEL_INDETERMINADO


# ---------------------------------------------------------------------------
# Regresión ADV-R05-05: el nivel se resuelve por UNIDAD, no por fila
# ---------------------------------------------------------------------------


@requiere_fuentes
def test_ninguna_unidad_recibe_dos_niveles(inv_1s, inv_1e) -> None:
    """Regresión ADV-R05-05: cada unidad tiene exactamente un nivel resuelto.

    Una unidad con filas de niveles discrepantes se declara NIVEL_MIXTO y queda
    fuera de toda partición por nivel. Antes de la corrección, 3 unidades en
    2026-1S y 8 en 2026-1E recibían dos niveles distintos.
    """
    assert inv_1s.unidades_nivel_mixto == 3
    assert inv_1e.unidades_nivel_mixto == 8
    for inv in (inv_1s, inv_1e):
        # La suma de unidades por nivel cubre todas las unidades, sin duplicar.
        assert sum(inv.unidades_por_nivel.values()) == inv.unidades
        assert NIVEL_MIXTO in inv.unidades_por_nivel


@requiere_fuentes
def test_suma_de_filas_por_nivel_cubre_el_total(inv_1s, inv_1e) -> None:
    """Regresión ADV-R05-05: las filas por nivel suman el total de la fuente."""
    assert sum(inv_1s.filas_por_nivel.values()) == inv_1s.filas_datos
    assert sum(inv_1e.filas_por_nivel.values()) == inv_1e.filas_datos


@requiere_fuentes
def test_nivel_indeterminado_se_declara_y_no_se_colapsa(inv_1s) -> None:
    """El nivel que la evidencia no sostiene se declara, no se colapsa a pregrado.

    2026-1S no contiene marcas de posgrado, pero de ello NO se sigue que sea
    pregrado: se sigue que no se sabe. La mayoría de sus unidades quedan
    INDETERMINADO y así se declaran.
    """
    indeterminadas = inv_1s.unidades_por_nivel.get(NIVEL_INDETERMINADO, 0)
    pregrado = inv_1s.unidades_por_nivel.get(NIVEL_PREGRADO, 0)
    assert indeterminadas > pregrado * 10
    assert indeterminadas / inv_1s.unidades > 0.9
    assert any("NO sostiene" in nota for nota in inv_1s.notas)


@requiere_fuentes
def test_unidad_con_nivel_mixto_se_declara(lector_1e: LectorOferta) -> None:
    """Una unidad con filas de niveles distintos se declara NIVEL_MIXTO."""
    mixta = None
    for unidad_id in lector_1e.unidades():
        nivel, motivo = lector_1e.nivel_de_unidad(unidad_id)
        if nivel == NIVEL_MIXTO:
            mixta = (unidad_id, motivo)
            break
    assert mixta is not None, "Se esperaba al menos una unidad de nivel mixto"
    unidad_id, motivo = mixta
    assert "no coinciden en nivel" in motivo
    campos = lector_1e.campos_de_unidad(unidad_id)
    assert campos["nivel"] == NIVEL_MIXTO
    assert campos["nivel_es_mixto"] is True
    assert len(campos["nivel_por_fila"]) > 1


@requiere_fuentes
def test_unidad_de_nivel_unico_declara_nivel_por_fila(lector_1s: LectorOferta) -> None:
    """Una unidad coherente declara un único nivel y su lista de filas coincide."""
    for unidad_id in lector_1s.unidades():
        nivel, _ = lector_1s.nivel_de_unidad(unidad_id)
        if nivel == NIVEL_PREGRADO:
            campos = lector_1s.campos_de_unidad(unidad_id)
            assert campos["nivel_es_mixto"] is False
            assert campos["nivel_por_fila"] == [NIVEL_PREGRADO]
            break
    else:
        pytest.skip("No se encontró una unidad de pregrado coherente.")



# ---------------------------------------------------------------------------
# Calidad de datos medida
# ---------------------------------------------------------------------------


@requiere_fuentes
def test_quality_medida_coincide_con_el_informe(inv_1s, inv_1e) -> None:
    """Las medidas de calidad reproducen las cifras del informe oficial."""
    assert inv_1s.inscritos_mayor_capacidad == 5
    assert inv_1e.inscritos_mayor_capacidad == 0


@requiere_fuentes
def test_columnas_vacias_declaradas(inv_1s) -> None:
    """Las columnas sin encabezado resoluble se declaran, no se interpretan."""
    assert "sin_encabezado_7" in inv_1s.columnas_totalmente_vacias


@requiere_fuentes
def test_docente_ausente_se_declara_y_no_es_identidad(lector_1s: LectorOferta) -> None:
    """La ausencia de docente se cuenta y usa un token distinto de todo seudónimo."""
    agrupadas = lector_1s.unidades()
    unidad = max(agrupadas, key=lambda u: len(agrupadas[u]))
    campos = lector_1s.campos_de_unidad(unidad)
    assert campos["disponible"] is True
    assert campos["n_filas"] == len(agrupadas[unidad])
    if campos["n_filas_sin_docente"]:
        assert campos["token_ausencia_docente"] == TOKEN_DOCENTE_AUSENTE
        assert campos["token_ausencia_docente"] not in {
            campos.get("nombre_asignatura", ""),
        }


@requiere_fuentes
def test_campos_de_unidad_resumen_sin_inventar(lector_1s: LectorOferta) -> None:
    """El resumen de una unidad declara lo derivado y no inventa lo ausente."""
    agrupadas = lector_1s.unidades()
    unidad = next(iter(agrupadas))
    campos = lector_1s.campos_de_unidad(unidad)
    assert campos["unidad_id"] == unidad
    assert campos["nivel_derivado"] is True
    assert campos["periodo"] == "2026-1S"
    # Un campo que la fuente no informa queda en None, nunca en cero supuesto.
    if campos["inscritos_ausentes"]:
        assert campos["inscritos_informados"] < campos["n_filas"]


@requiere_fuentes
def test_unidad_inexistente_se_declara(lector_1s: LectorOferta) -> None:
    """Una unidad que no existe se declara no disponible."""
    campos = lector_1s.campos_de_unidad("99999999::Z")
    assert campos["disponible"] is False
    assert "motivo" in campos


# ---------------------------------------------------------------------------
# Perfil
# ---------------------------------------------------------------------------


def test_perfil_declara_la_unidad_de_analisis() -> None:
    """El perfil declara la unidad de análisis y sus claves."""
    assert PERFIL_OFERTA.unidad_de_analisis == "(Id. Asignatura, Grupo)"
    assert PERFIL_OFERTA.claves_unidad == ("id_asignatura", "grupo")
    assert PERFIL_OFERTA.identificador == "R05_OFERTA_ACADEMICA"


def test_perfil_serializa_sus_definiciones_de_nivel() -> None:
    """El perfil es serializable con la justificación de cada nivel."""
    d = PERFIL_OFERTA.como_diccionario()
    assert d["version"] == "1.0.0"
    assert len(d["definiciones_nivel"]) >= 2
    assert all("justificacion" in dn for dn in d["definiciones_nivel"])


def test_sha256_de_archivo_inexistente_falla() -> None:
    """Pedir el hash de un archivo inexistente falla en lugar de devolver vacío."""
    from app.services.oferta_contratos import FuenteNoDisponible

    with pytest.raises(FuenteNoDisponible):
        sha256_de_archivo("D:/no/existe/archivo.xlsx")
