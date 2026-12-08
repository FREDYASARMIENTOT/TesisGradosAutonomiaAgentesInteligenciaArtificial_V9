"""Pruebas de aceptación del Sprint 01 — consulta del experimento externo R03 2026-1E.

Estas pruebas corresponden al cambio OpenSpec `sprint-01-localhost-r03-2026-1e` y cubren
los 17 puntos de prueba exigidos por el sprint.

Tres principios gobiernan este archivo:

1. **Las pruebas no escriben en el origen.** El experimento R03 2026-1E vive en el
   proyecto V8 y se accede exclusivamente en modo lectura. La prueba de no-escritura
   recalcula los hashes del árbol de origen antes y después y compara: es la única forma de
   demostrar la propiedad, porque afirmarla en un comentario no la demuestra.

2. **Una prueba que no ejecuta su aserción no cuenta como superada.** No hay `skip` sin
   motivo declarado ni `try/except` que convierta un fallo en un silencio.

3. **La separación de periodos es una puerta, no una advertencia.** La prueba de identidad
   no comprueba sólo que R03 2026-1E se identifica: comprueba además que una ronda del
   periodo 2026-1S es **rechazada**. Sin esa segunda mitad, la prueba pasaría aunque el
   sistema cargara cualquier cosa.

Sobre `PLATAFORMA_R03`: las pruebas que necesitan una copia de trabajo fijan esa variable
de entorno a un directorio temporal. Nunca apuntan a una copia que se escriba dentro del
origen real.
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

RAIZ_APP = Path(__file__).resolve().parents[2]
if str(RAIZ_APP) not in sys.path:
    sys.path.insert(0, str(RAIZ_APP))

from app.services.r03_reader import (  # noqa: E402
    ARTEFACTOS_ESENCIALES,
    ARTEFACTOS_NO_REPRODUCIBLES,
    ID_CORRIDA_ESPERADO,
    LEYENDA_SINTETICA,
    NO_DISPONIBLE,
    ORIGEN_ESPERADO,
    PERIODO_ESPERADO,
    IdentidadNoConfirmada,
    LectorR03,
    sha256_de_archivo,
)


# ---------------------------------------------------------------------------
# Utilidades de las pruebas
# ---------------------------------------------------------------------------


def _origen_disponible() -> bool:
    """Indica si el experimento de origen está accesible en este equipo."""
    return (LectorR03().raiz / "MANIFIESTO_INTEGRIDAD_R02.json").is_file()


requiere_origen = pytest.mark.skipif(
    not _origen_disponible(),
    reason=(
        "El experimento de origen R03 2026-1E no está accesible. Las pruebas de ingesta "
        "se declaran NO EJECUTADAS en lugar de simularse."
    ),
)

#: Candidato del periodo 2026-1S. Se nombra `R03` a propósito: es exactamente el caso que
#: la identificación debe rechazar, y tenerlo como dato de prueba evita que la prueba de
#: rechazo se escriba contra un caso trivial.
CANDIDATO_OTRO_PERIODO = {
    "ruta": r"D:\...\SPRINT_03_SIMULACION_CORP_2026-1S_R03",
    "nombre": "SPRINT_03_SIMULACION_CORP_2026-1S_R03",
    "periodo_aparente": "2026-1S",
    "simulation_run_id": "SPRINT_03_SIMULACION_CORP_2026-1S_R03",
    "origen_escenario": "DEMO_SINTETICA_CONTROLADA",
    "es_r03_2026_1e": False,
    "confirma_identidad": False,
    "condiciones_incumplidas": ["id_corrida", "periodo_en_fuente_estructural"],
}


@pytest.fixture(scope="module")
def lector() -> LectorR03:
    return LectorR03()


@pytest.fixture(scope="module")
def consulta():
    from app.services.r03_query import ConsultaR03

    return ConsultaR03(LectorR03())


@pytest.fixture()
def copia_origen(tmp_path: Path) -> Path:
    """Copia de trabajo del experimento, para pruebas que necesitan alterar algo.

    Se copia sólo lo necesario —el manifiesto y los tres esenciales— porque copiar 40 MB
    por prueba sería lento y no aportaría: lo que se prueba es la lógica de verificación,
    no el contenido de los artefactos grandes.
    """
    destino = tmp_path / ID_CORRIDA_ESPERADO
    destino.mkdir(parents=True)
    for relativo in (
        "MANIFIESTO_INTEGRIDAD_R02.json",
        *ARTEFACTOS_ESENCIALES,
        "FICHA_TECNICA_EXPERIMENTO_R02.md",
    ):
        origen = LectorR03().raiz / relativo
        if origen.is_file():
            (destino / relativo).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(origen, destino / relativo)
    return destino


# ---------------------------------------------------------------------------
# P1 — Arranque del backend
# ---------------------------------------------------------------------------


def test_p01_el_modulo_de_aplicacion_importa_sin_error():
    """El backend debe poder importarse, que es la condición de todo lo demás."""
    from app.backend.main import app

    assert app is not None
    assert app.title == "Plataforma de Validación Experimental de Tesis"


def test_p01_la_version_de_la_aplicacion_esta_declarada():
    from app.backend.main import VERSION_PLATAFORMA

    assert VERSION_PLATAFORMA
    assert isinstance(VERSION_PLATAFORMA, str)


# ---------------------------------------------------------------------------
# P2/P3 — Salud con contenido (no sólo código HTTP)
# ---------------------------------------------------------------------------


def test_p02_salud_responde_con_contenido_coherente():
    from fastapi.testclient import TestClient

    from app.backend.main import app

    with TestClient(app) as cliente:
        respuesta = cliente.get("/api/salud")
    assert respuesta.status_code == 200
    datos = respuesta.json()
    # No basta con el código: se exige el contenido.
    assert datos["estado"] == "operativa"
    assert datos["base_datos"] == "sqlite"
    assert datos["version"]


def test_p03_estado_del_sistema_incluye_los_datos_experimentales():
    from fastapi.testclient import TestClient

    from app.backend.main import app

    with TestClient(app) as cliente:
        datos = cliente.get("/api/sistema/estado").json()
    assert datos["backend"] == "operativo"
    assert datos["version"]
    assert "datos_experimentales" in datos
    # El estado de los datos se publica SIEMPRE, incluso si no están disponibles: la
    # pantalla de inicio necesita poder decir por qué.
    assert "disponible" in datos["datos_experimentales"]
    assert "motivo" in datos["datos_experimentales"]


# ---------------------------------------------------------------------------
# P4 — Identificación correcta del experimento
# ---------------------------------------------------------------------------


@requiere_origen
def test_p04_el_experimento_se_identifica_por_evidencia_convergente(lector):
    evidencia = lector.identificar()
    assert evidencia["confirma"] is True
    condiciones = evidencia["condiciones"]
    assert condiciones["id_corrida"]["observado"] == ID_CORRIDA_ESPERADO
    assert condiciones["origen_escenario"]["observado"] == ORIGEN_ESPERADO
    assert condiciones["artefactos_esenciales"]["cumple"] is True
    # Todas las condiciones deben cumplirse, no sólo algunas.
    assert all(c["cumple"] for c in condiciones.values())


@requiere_origen
def test_p04_la_identidad_no_depende_del_nombre_de_la_carpeta(lector):
    """La evidencia debe bastar sin mirar el nombre de la carpeta."""
    evidencia = lector.identidad()
    # Las condiciones son de contenido: identificador, origen, periodo de la fuente y
    # presencia de esenciales. Ninguna es «el nombre contiene R03».
    assert "nombre" not in json.dumps(evidencia["condiciones"]).lower()


# ---------------------------------------------------------------------------
# P5 — Correspondencia 2026-1E y rechazo de otro periodo
# ---------------------------------------------------------------------------


@requiere_origen
def test_p05_el_periodo_declarado_es_2026_1e(lector):
    estado = lector.estado()
    assert estado["periodo"] == PERIODO_ESPERADO


def test_p05_un_candidato_de_2026_1s_es_rechazado(copia_origen, tmp_path):
    """Una ronda del periodo 2026-1S NO es R03 2026-1E.

    Esta prueba **ejecuta el código de identificación**; no compara un literal escrito a
    mano.

    Historia del defecto AUD-01, porque importa para entender por qué la prueba es así: la
    primera versión afirmaba sobre un diccionario literal `CANDIDATO_OTRO_PERIODO` sin
    llamar nunca a `LectorR03`. El auditor adversarial lo demostró de forma concluyente:
    anuló la comprobación en `identificar()` —de modo que el sistema **nunca** rechazaba
    nada— y la prueba seguía pasando. Una prueba que pasa con la funcionalidad desactivada
    no es evidencia de nada.

    La prueba actual construye el caso real: copia **bit a bit** el experimento y renombra
    la carpeta con el periodo 2026-1S. El contenido sigue diciendo 2026-1E, de modo que sólo
    una comprobación del periodo **declarado en la ruta** puede rechazarlo.
    """
    destino = tmp_path / "SPRINT_03_SIMULACION_CORP_2026-1S_R03"
    shutil.copytree(copia_origen, destino)

    lector = LectorR03(destino)
    evidencia = lector.identidad()

    # El contenido del manifiesto sigue siendo el del experimento correcto: por eso
    # `id_corrida` cumple. Lo que debe fallar es la condición del periodo declarado.
    assert evidencia["condiciones"]["id_corrida"]["cumple"] is True, (
        "La copia debía conservar el contenido del original"
    )
    condicion_periodo = evidencia["condiciones"]["periodo_declarado_en_la_ruta"]
    assert condicion_periodo["observado"] == "2026-1S", (
        "El periodo debía extraerse de la ruta como 2026-1S"
    )
    assert condicion_periodo["cumple"] is False
    assert evidencia["confirma"] is False, (
        "El sistema NO debe confirmar la identidad de una copia declarada como 2026-1S"
    )

    # Y `identificar()` debe negarse explícitamente.
    with pytest.raises(IdentidadNoConfirmada):
        lector.identificar()

    # El original, en cambio, sigue confirmando: la condición nueva no rompió el caso bueno.
    original = LectorR03(copia_origen)
    assert original.identidad()["confirma"] is True


def test_p05_el_periodo_se_extrae_y_no_se_busca_como_subcadena():
    """Regresión de la causa raíz de AUD-01.

    La comprobación anterior era `PERIODO_ESPERADO in ruta`, que detecta la **presencia**
    del periodo esperado pero no la **ausencia** de uno distinto. La corrección extrae el
    periodo y lo compara.
    """
    from app.services.r03_reader import extraer_periodo

    assert extraer_periodo("SPRINT_03_SIMULACION_CORP_2026-1E_R02") == "2026-1E"
    assert extraer_periodo("SPRINT_03_SIMULACION_CORP_2026-1S_R03") == "2026-1S"
    assert extraer_periodo("Oferta academica por 2026-1E.xlsx") == "2026-1E"
    # Normalización de separadores y de caja.
    assert extraer_periodo("ruta/2026_1e/") == "2026-1E"
    # Sin periodo declarado no se inventa uno.
    assert extraer_periodo("carpeta_sin_periodo") is None
    assert extraer_periodo("") is None
    assert extraer_periodo(None) is None
    # Un periodo distinto se detecta como distinto, no como «contiene el esperado».
    assert extraer_periodo("ronda_2026-2S") != PERIODO_ESPERADO


def test_p05_una_ruta_inexistente_no_confirma_identidad(tmp_path):
    lector = LectorR03(tmp_path / "no_existe")
    estado = lector.estado()
    assert estado["disponible"] is False
    assert estado["identidad_confirmada"] is False
    with pytest.raises(Exception):
        lector.identificar()


def test_p05_una_carpeta_vacia_no_confirma_identidad(tmp_path):
    """Una carpeta que existe pero no tiene los artefactos no es el experimento."""
    carpeta = tmp_path / ID_CORRIDA_ESPERADO
    carpeta.mkdir()
    lector = LectorR03(carpeta)
    assert lector.identidad()["confirma"] is False
    with pytest.raises(IdentidadNoConfirmada):
        lector.identificar()


def test_p05_el_candidato_de_2026_1s_publicado_es_coherente_con_la_realidad():
    """El literal que se publica en el listado debe describir un rechazo real.

    La prueba anterior afirmaba sobre este literal sin comprobar nada más. Ahora se
    conserva el literal —lo usa la prueba del listado— pero se verifica que sus valores
    concuerden con lo que `extraer_periodo` y la identificación producen, de modo que no
    pueda quedar desincronizado del comportamiento real.
    """
    from app.services.r03_reader import extraer_periodo

    assert extraer_periodo(CANDIDATO_OTRO_PERIODO["nombre"]) == "2026-1S"
    assert CANDIDATO_OTRO_PERIODO["periodo_aparente"] == "2026-1S"
    assert CANDIDATO_OTRO_PERIODO["periodo_aparente"] != PERIODO_ESPERADO
    assert CANDIDATO_OTRO_PERIODO["simulation_run_id"] != ID_CORRIDA_ESPERADO
    assert CANDIDATO_OTRO_PERIODO["es_r03_2026_1e"] is False


# ---------------------------------------------------------------------------
# P6 — Lectura del manifiesto
# ---------------------------------------------------------------------------


@requiere_origen
def test_p06_el_manifiesto_se_lee_y_declara_su_identidad(lector):
    manifiesto = lector.manifiesto()
    assert manifiesto is not None
    assert manifiesto["simulation_run_id"] == ID_CORRIDA_ESPERADO
    assert manifiesto["origen_escenario"] == ORIGEN_ESPERADO
    assert manifiesto["marca_obligatoria"] == LEYENDA_SINTETICA


@requiere_origen
def test_p06_el_manifiesto_declara_hashes_utilizables(lector):
    hashes = lector.hashes_declarados()
    assert len(hashes) >= 70
    for relativo in ARTEFACTOS_ESENCIALES:
        assert relativo in hashes
        assert len(hashes[relativo]) == 64


# ---------------------------------------------------------------------------
# P7 — Integridad de hashes y detección de alteración
# ---------------------------------------------------------------------------


@requiere_origen
def test_p07_los_artefactos_esenciales_estan_verificados(lector):
    verificacion = lector.verificar_integridad(ARTEFACTOS_ESENCIALES)
    assert verificacion.ausentes == []
    assert verificacion.verificados >= 2


@requiere_origen
def test_p07_el_manifiesto_se_clasifica_como_no_reproducible_y_no_como_alterado(lector):
    """El manifiesto declara su propio hash: no puede coincidir por construcción.

    Clasificarlo como «alterado» sería reportar una alteración falsa. La prueba fija la
    distinción para que no se pierda en un refactor futuro.
    """
    verificacion = lector.verificar_integridad()
    assert "MANIFIESTO_INTEGRIDAD_R02.json" in verificacion.no_reproducibles
    assert "MANIFIESTO_INTEGRIDAD_R02.json" not in verificacion.alterados
    assert ARTEFACTOS_NO_REPRODUCIBLES == frozenset(
        {"MANIFIESTO_INTEGRIDAD_R02.json"}
    )


def test_p07_una_alteracion_real_se_detecta(copia_origen):
    """Alterar un byte de un artefacto debe hacer saltar la verificación."""
    objetivo = copia_origen / "06_ESTADISTICA/RESULTADOS_METRICAS_R02.json"
    lector = LectorR03(copia_origen)
    antes = lector.verificar_integridad(
        ["06_ESTADISTICA/RESULTADOS_METRICAS_R02.json"]
    )
    assert antes.alterados == [], "La copia debía empezar íntegra"

    datos = json.loads(objetivo.read_text(encoding="utf-8"))
    datos["documento"] = "ALTERADO_POR_LA_PRUEBA"
    objetivo.write_text(json.dumps(datos, ensure_ascii=False), encoding="utf-8")

    lector2 = LectorR03(copia_origen)
    despues = lector2.verificar_integridad(
        ["06_ESTADISTICA/RESULTADOS_METRICAS_R02.json"]
    )
    assert "06_ESTADISTICA/RESULTADOS_METRICAS_R02.json" in despues.alterados
    assert despues.integro is False


def test_p07_un_artefacto_ausente_se_distingue_de_uno_alterado(copia_origen):
    (copia_origen / "06_ESTADISTICA/RESULTADOS_CORP_R02.json").unlink()
    verificacion = LectorR03(copia_origen).verificar_integridad(ARTEFACTOS_ESENCIALES)
    assert "06_ESTADISTICA/RESULTADOS_CORP_R02.json" in verificacion.ausentes
    assert "06_ESTADISTICA/RESULTADOS_CORP_R02.json" not in verificacion.alterados


# ---------------------------------------------------------------------------
# P8 — Carga de métricas
# ---------------------------------------------------------------------------


@requiere_origen
def test_p08_las_metricas_coinciden_exactamente_con_el_artefacto(consulta):
    """La plataforma transporta las cifras; no las recalcula.

    Se compara contra el artefacto de origen leído directamente: si la plataforma
    recalculara, esta igualdad exacta fallaría y la trazabilidad se rompería.
    """
    origen = json.loads(
        (LectorR03().raiz / "06_ESTADISTICA/RESULTADOS_CORP_R02.json").read_text(
            encoding="utf-8", errors="replace"
        )
    )
    por_particion = {i["particion"]: i for i in origen["por_particion"]}
    panel = consulta.panel()

    assert panel.metricas_por_particion, "El panel no trajo métricas"
    for metrica in panel.metricas_por_particion:
        esperado = por_particion[metrica.particion]
        assert metrica.auc == esperado["auc"]
        assert metrica.sensibilidad == esperado["sensibilidad"]
        assert metrica.ece == esperado["ece_despues"]
        assert metrica.brier == esperado["brier_despues"]


@requiere_origen
def test_p08_los_valores_clave_del_experimento_son_los_publicados(consulta):
    """Fija las cifras publicadas por la ronda para detectar una ingesta equivocada."""
    panel = consulta.panel()
    test = next(m for m in panel.metricas_por_particion if m.particion == "test")
    assert test.n == 400
    assert test.auc == pytest.approx(0.820533, abs=1e-6)
    assert test.sensibilidad == pytest.approx(0.697248, abs=1e-6)
    assert test.ece == pytest.approx(0.032859, abs=1e-6)
    assert test.brier == pytest.approx(0.112604, abs=1e-6)


@requiere_origen
def test_p08_las_particiones_declaran_su_anidamiento(consulta):
    panel = consulta.panel()
    por_nombre = {p.nombre: p for p in panel.particiones}
    assert por_nombre["train"].n == 665
    assert por_nombre["test"].n == 400
    assert por_nombre["test_ciego"].n == 120
    # `test_ciego` es subconjunto de `test`: declararlo es lo que impide presentarlo como
    # validación externa independiente.
    assert por_nombre["test_ciego"].subconjunto_de == "test"
    assert por_nombre["test"].subconjunto_de is None


# ---------------------------------------------------------------------------
# P9 — Carga de CORP
# ---------------------------------------------------------------------------


@requiere_origen
def test_p09_la_curva_tiene_bloques_con_intervalos(consulta):
    """La curva publicada debe traer bloques con sus intervalos exactos.

    Nota tras REV-01: sólo se examinan las curvas **publicadas**. La versión original de esta
    prueba iteraba sobre todas las curvas exigiendo puntos, y pasaba porque no comprobaba
    que los puntos fueran los de su propia partición. Ahora la coherencia la verifica
    `test_p21_rev01_...`, y aquí se comprueba la forma de lo que sí se publica.
    """
    corp = consulta.corp()
    assert corp.curvas, "El panel CORP no trajo curvas"
    publicadas = [c for c in corp.curvas if c.disponible]
    assert publicadas, "Ninguna curva se publicó; se esperaba al menos la de `train`"
    for curva in publicadas:
        assert curva.puntos, f"La curva de {curva.particion} no tiene puntos"
        assert curva.metodo
        # El intervalo exacto por bloque es lo que permite leer la incertidumbre.
        con_intervalo = [p for p in curva.puntos if p.ic_clopper_pearson]
        assert con_intervalo, f"La curva de {curva.particion} no trae intervalos"


@requiere_origen
def test_p09_la_comparacion_antes_y_despues_esta_presente(consulta):
    corp = consulta.corp()
    assert corp.comparacion_antes_despues
    test = next(
        c for c in corp.comparacion_antes_despues if c["particion"] == "test"
    )
    assert test["ece_antes"] > test["ece_despues"], (
        "La calibración debía mejorar el ECE en `test`"
    )
    assert test["brier_antes"] > test["brier_despues"]


@requiere_origen
def test_p09_la_definicion_binaria_se_declara(consulta):
    corp = consulta.corp()
    definicion = corp.definicion_binaria
    assert definicion is not None
    assert definicion.positivo
    assert definicion.negativo
    # Las categorías no clasificables se excluyen del binario y se reportan aparte.
    assert definicion.no_clasificables


@requiere_origen
def test_p09_se_declara_que_discriminacion_y_calibracion_son_distintas(consulta):
    corp = consulta.corp()
    texto = " ".join(corp.advertencias).lower()
    assert "auc" in texto and "ece" in texto
    assert "no demuestra" in texto


@requiere_origen
def test_p09_no_se_mezclan_figuras_de_otro_experimento(consulta):
    """Toda figura del inventario debe pertenecer a la ronda identificada."""
    trazabilidad = consulta.trazabilidad()
    figuras = [f for f in trazabilidad.inventario if f.tipo == "figura"]
    assert figuras, "El inventario no incluye figuras"
    for figura in figuras:
        assert "_r02" in figura.ruta, (
            f"La figura {figura.ruta} no pertenece a la ronda R02 de 2026-1E"
        )


# ---------------------------------------------------------------------------
# P10 — Manejo de métricas ausentes
# ---------------------------------------------------------------------------


@requiere_origen
def test_p10_la_metrica_ausente_se_declara_con_su_rotulo(consulta):
    panel = consulta.panel()
    nombres = {a.nombre for a in panel.metricas_ausentes}
    assert "tamano_efectivo" in nombres
    for ausente in panel.metricas_ausentes:
        assert ausente.estado == NO_DISPONIBLE
        assert ausente.motivo, "Toda métrica ausente debe declarar su motivo"


def test_p10_el_rotulo_de_ausente_es_unico_y_localizable():
    """Un solo rótulo permite localizarlo por búsqueda en toda la interfaz."""
    assert NO_DISPONIBLE == "NO_DISPONIBLE_EN_R03"


def test_p10_una_metrica_ausente_nunca_se_sustituye_por_cero(tmp_path):
    """Faltando el CORP, el panel debe declarar la ausencia, no inventar un cero."""
    carpeta = tmp_path / ID_CORRIDA_ESPERADO
    carpeta.mkdir()
    for relativo in ("MANIFIESTO_INTEGRIDAD_R02.json", *ARTEFACTOS_ESENCIALES):
        origen = LectorR03().raiz / relativo
        if origen.is_file():
            (carpeta / relativo).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(origen, carpeta / relativo)
    (carpeta / "06_ESTADISTICA/RESULTADOS_CORP_R02.json").unlink()

    estado = LectorR03(carpeta).estado()
    assert estado["disponible"] is False
    assert "06_ESTADISTICA/RESULTADOS_CORP_R02.json" in estado["artefactos_faltantes"]


# ---------------------------------------------------------------------------
# P11 — Separación de datos por experimento y periodo
# ---------------------------------------------------------------------------


@requiere_origen
def test_p11_toda_cifra_proviene_del_experimento_identificado(consulta):
    panel = consulta.panel()
    assert panel.experimento_id == ID_CORRIDA_ESPERADO
    assert panel.periodo == PERIODO_ESPERADO
    for procedencia in panel.procedencia:
        assert "_R02" in procedencia.artefacto, (
            f"La procedencia {procedencia.artefacto} no es de la ronda identificada"
        )


@requiere_origen
def test_p11_el_listado_publica_los_candidatos_descartados(consulta):
    """El descarte de otro periodo debe quedar visible, no silencioso."""
    listado = consulta.listar_experimentos([CANDIDATO_OTRO_PERIODO])
    assert len(listado.experimentos) == 1
    assert listado.experimentos[0].periodo == PERIODO_ESPERADO
    assert len(listado.candidatos_descartados) == 1
    assert listado.candidatos_descartados[0]["periodo_aparente"] == "2026-1S"


@requiere_origen
def test_p11_el_listado_marca_el_origen_sintetico(consulta):
    listado = consulta.listar_experimentos([])
    assert listado.experimentos[0].origen == ORIGEN_ESPERADO


def test_p11_la_leyenda_sintetica_se_propaga_en_las_respuestas():
    """Toda respuesta con cifras debe declarar que el origen es sintético."""
    from fastapi.testclient import TestClient

    from app.backend.main import app

    if not _origen_disponible():
        pytest.skip("Origen no accesible: la propagación de la leyenda no es verificable.")

    with TestClient(app) as cliente:
        panel = cliente.get("/api/r03/panel").json()
        corp = cliente.get("/api/r03/corp").json()
        estado = cliente.get("/api/r03/estado").json()
    for datos in (panel, corp, estado):
        assert datos["leyenda_obligatoria"] == LEYENDA_SINTETICA
    # Y la leyenda debe decir lo que tiene que decir.
    assert "SINTÉTICA" in LEYENDA_SINTETICA
    assert "NO REPRESENTA VALIDACIÓN HUMANA REAL" in LEYENDA_SINTETICA


# ---------------------------------------------------------------------------
# P12 — No escritura sobre los artefactos de origen
# ---------------------------------------------------------------------------


@requiere_origen
def test_p12_la_ingesta_no_modifica_el_origen():
    """Recalcula los hashes del árbol completo antes y después de una ingesta.

    Es la prueba de la propiedad «sólo lectura». No se apoya en una afirmación del código:
    si algo se hubiera escrito, aparecería aquí como alterado o ausente.
    """
    lector = LectorR03()
    antes = lector.verificar_integridad()

    # Ingesta completa: identificación, inventario, panel, CORP y trazabilidad.
    from app.services.r03_query import ConsultaR03

    consulta = ConsultaR03(LectorR03())
    consulta.panel()
    consulta.corp()
    consulta.trazabilidad()
    consulta.manifiesto_salida()
    LectorR03().inventario()

    despues = LectorR03().verificar_integridad()
    assert despues.verificados == antes.verificados
    assert despues.alterados == antes.alterados
    assert despues.ausentes == antes.ausentes
    assert despues.no_reproducibles == antes.no_reproducibles


@requiere_origen
def test_p12_el_adaptador_abre_los_archivos_en_modo_binario_de_lectura():
    """Verifica en el código fuente que no hay apertura en modo de escritura.

    Es una comprobación estática. No sustituye a la prueba por hashes —que es la que
    demuestra el hecho— pero detecta una regresión antes de que llegue a ejecutarse.
    """
    fuente = (RAIZ_APP / "app/services/r03_reader.py").read_text(encoding="utf-8")
    for prohibido in ('open("w"', "open('w'", 'open("a"', "open('a'", '"r+"', "'r+'",
                      'write_text', 'write_bytes', "unlink(", "shutil.rmtree"):
        assert prohibido not in fuente, (
            f"El adaptador de sólo lectura contiene una operación de escritura: {prohibido}"
        )


def test_p12_la_prueba_de_alteracion_escribio_solo_en_la_copia(copia_origen):
    """La copia de trabajo debe estar fuera del árbol de origen real."""
    origen = LectorR03().raiz.resolve()
    copia = copia_origen.resolve()
    assert origen != copia
    assert origen not in copia.parents, (
        "La copia de trabajo no debe estar dentro del árbol de origen"
    )


# ---------------------------------------------------------------------------
# P13 — Reconstrucción de la proyección local
# ---------------------------------------------------------------------------


@requiere_origen
def test_p13_la_consulta_es_reconstruible_y_determinista(consulta):
    """Dos consultas independientes deben producir las mismas cifras.

    Es la propiedad que hace segura una proyección local: si la proyección se corrompiera,
    reconstruirla desde los artefactos devolvería exactamente lo mismo.
    """
    from app.services.r03_query import ConsultaR03

    primera = consulta.panel()
    segunda = ConsultaR03(LectorR03()).panel()

    assert primera.experimento_id == segunda.experimento_id
    assert primera.unidades_evaluadas == segunda.unidades_evaluadas
    claves = lambda p: sorted(  # noqa: E731
        (m.particion, m.auc, m.ece, m.brier) for m in p.metricas_por_particion
    )
    assert claves(primera) == claves(segunda)


@requiere_origen
def test_p13_la_consulta_no_deja_estado_persistido_en_el_origen(tmp_path):
    """La consulta no crea archivos junto a los artefactos de origen."""
    lector = LectorR03()
    antes = {p.name for p in lector.raiz.iterdir()}
    from app.services.r03_query import ConsultaR03

    ConsultaR03(LectorR03()).panel()
    despues = {p.name for p in lector.raiz.iterdir()}
    assert antes == despues


# ---------------------------------------------------------------------------
# P14 — Control de privacidad
# ---------------------------------------------------------------------------


@requiere_origen
def test_p14_las_respuestas_de_la_api_no_contienen_datos_personales():
    """La API no debe devolver valores que parezcan datos personales.

    Enfoque de la prueba, y por qué no es un raspado de texto
    ---------------------------------------------------------

    La primera versión buscaba `\\b\\d{6,10}\\b` en el cuerpo completo de la respuesta.
    Produjo tres falsos positivos seguidos —`20261207` (semilla del bootstrap), `875395`
    (microsegundos de una marca de tiempo) y `359076` (tamaño en bytes de un artefacto)—
    porque **el cuerpo incluye metadatos estructurales que son números legítimos**.

    El problema no era el patrón: era inspeccionar texto serializado, donde un número no
    tiene tipo ni contexto. La corrección es recorrer el JSON **por estructura** y
    examinar sólo los valores de tipo cadena, que es donde puede viajar un dato personal.
    Un entero que representa un tamaño, un conteo o una semilla no puede ser un documento,
    y tratarlo como sospechoso haría que la prueba fallara por diseño.

    Se conserva además el control positivo: la prueba comprueba que el detector **sí**
    encuentra un dato personal cuando se le presenta uno, para que no pase por vacío.
    """
    import re

    from fastapi.testclient import TestClient

    from app.backend.main import app

    patron_correo = re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+")
    # Un documento colombiano plausible: 6 a 10 dígitos, sin ser un año ni una fracción.
    patron_documento = re.compile(r"^\d{6,10}$")

    def valores_de_texto(nodo, ruta=""):
        """Recorre el JSON y devuelve sólo los valores de tipo cadena, con su ruta."""
        if isinstance(nodo, dict):
            for clave, valor in nodo.items():
                yield from valores_de_texto(valor, f"{ruta}.{clave}")
        elif isinstance(nodo, list):
            for indice, valor in enumerate(nodo):
                yield from valores_de_texto(valor, f"{ruta}[{indice}]")
        elif isinstance(nodo, str):
            yield ruta, nodo

    with TestClient(app) as cliente:
        respuestas = {
            "panel": cliente.get("/api/r03/panel").json(),
            "corp": cliente.get("/api/r03/corp").json(),
            "metricas": cliente.get("/api/r03/metricas").json(),
            "inventario": cliente.get("/api/r03/inventario").json(),
            "trazabilidad": cliente.get("/api/r03/trazabilidad").json(),
        }

    for nombre, datos in respuestas.items():
        for ruta, valor in valores_de_texto(datos):
            coincidencia = patron_correo.search(valor)
            assert not coincidencia, (
                f"Posible correo en '{nombre}{ruta}': {coincidencia.group(0)}"
            )
            # El valor completo debe ser un documento: `359076` dentro de una ruta o de un
            # nombre de artefacto no lo es, pero una cadena que ES el número, sí.
            if patron_documento.match(valor.strip()):
                anos = ("19", "20")
                assert valor.strip().startswith(anos), (
                    f"Posible documento en '{nombre}{ruta}': {valor}"
                )

    # Control positivo: el detector debe encontrar un dato personal cuando existe. Sin
    # esto, la prueba pasaría también si el detector estuviera roto.
    ejemplo = "contacto: persona@ejemplo.test documento 1234567890"
    assert patron_correo.search(ejemplo) is not None
    assert patron_documento.match("1234567890") is not None


def test_p14_la_guarda_de_privacidad_del_repositorio_no_es_modificada_por_esta_bateria():
    """La batería no debe alterar la guarda de privacidad del repositorio.

    Historia del defecto, detectado al revisar el estado de Git tras ejecutar la batería: la
    primera versión de esta prueba **ejecutaba** `scripts/verificar_sin_datos_reales.py` para
    comprobar que seguía funcionando. La guarda, en su forma actual, **se reescribe a sí
    misma**: sustituye sus propios valores de referencia por los ficticios y destruye sus
    fixtures, de modo que la segunda ejecución ya no protege nada. Es exactamente el defecto
    `ADV-R03-01` documentado en
    `openspec/changes/r04-reproducibility-and-security-remediation/proposal.md`, cuya
    corrección pertenece a ese cambio y **no** a este sprint.

    Invocarla desde aquí tenía un efecto medible: `git status` mostraba el archivo como
    modificado, es decir, **la batería del Sprint 01 escribía en el repositorio**. Se detectó,
    se revirtió con `git checkout` y se corrigió la prueba.

    La prueba actual verifica lo que sí es responsabilidad de este sprint: que la batería no
    altere ese archivo. La corrección de la guarda —que sea de sólo lectura y que no contenga
    valores personales— es una de las condiciones abiertas de `r04`.
    """
    import hashlib
    import subprocess

    guion = RAIZ_APP / "scripts/verificar_sin_datos_reales.py"
    if not guion.is_file():
        pytest.skip("La guarda de privacidad del repositorio no está presente.")

    def huella() -> str:
        return hashlib.sha256(guion.read_bytes()).hexdigest()

    antes = huella()

    # Comprobación estática: ninguna prueba de este archivo debe **ejecutar** la guarda.
    #
    # La primera versión de esta comprobación buscaba las líneas que contuvieran
    # `verificar_sin_datos_reales` y `subprocess`, y se encontraba a sí misma: la línea que
    # hace la búsqueda contiene ambos textos. Es un defecto clásico de la verificación
    # por búsqueda de texto sobre el propio archivo que la contiene. Se corrige excluyendo
    # esta función y buscando la construcción real de una invocación.
    lineas = Path(__file__).read_text(encoding="utf-8").splitlines()
    dentro_de_esta_prueba = False
    invocaciones: list[str] = []
    for linea in lineas:
        if linea.strip().startswith("def test_p14_la_guarda_de_privacidad"):
            dentro_de_esta_prueba = True
            continue
        if dentro_de_esta_prueba and linea.startswith("def "):
            dentro_de_esta_prueba = False
        if dentro_de_esta_prueba:
            continue
        # Se busca una invocación efectiva, no una mención en un comentario.
        if "sys.executable" in linea and "verificar_sin_datos_reales" in linea:
            invocaciones.append(linea.strip())
    assert not invocaciones, (
        "Esta batería no debe ejecutar la guarda: se reescribe a sí misma y modificaría el "
        f"repositorio. Invocaciones encontradas: {invocaciones}"
    )

    # Y se confirma que la guarda no cambió durante la ejecución de esta batería.
    assert huella() == antes, (
        "La guarda de privacidad cambió durante la ejecución de la batería"
    )

    # Comprobación informativa del estado de Git, sin fallar si hay cambios previos ajenos al
    # sprint: el objetivo es que la batería no introduzca cambios, no auditar el árbol.
    try:
        resultado = subprocess.run(
            ["git", "status", "--porcelain", "--",
             str(guion.relative_to(RAIZ_APP.parent)).replace("\\", "/")],
            cwd=str(RAIZ_APP.parent), capture_output=True, text=True, timeout=60,
        )
        if resultado.returncode == 0 and resultado.stdout.strip():
            pytest.fail(
                "La batería dejó la guarda de privacidad modificada en Git: "
                f"{resultado.stdout.strip()}"
            )
    except (FileNotFoundError, subprocess.SubprocessError):
        # Sin Git disponible la comprobación anterior ya cubrió lo esencial.
        pass


@requiere_origen
def test_p14_el_inventario_no_reproduce_contenido_de_datos(consulta):
    """El inventario publica rutas y hashes, no el contenido de los artefactos."""
    trazabilidad = consulta.trazabilidad()
    for fila in trazabilidad.inventario:
        # Los campos publicados son estructurales: ruta, tipo, tamaño, hash, uso.
        assert not hasattr(fila, "contenido")
        assert fila.ruta
        assert fila.uso


# ---------------------------------------------------------------------------
# P15 — Navegación y renderizado
# ---------------------------------------------------------------------------


def test_p15_la_pagina_principal_sirve_las_vistas_del_experimento():
    from fastapi.testclient import TestClient

    from app.backend.main import app

    with TestClient(app) as cliente:
        html = cliente.get("/").text
    assert 'id="vista-experimentos"' in html
    assert 'id="vista-r03"' in html
    assert 'id="panel-corp"' in html
    assert 'id="panel-trazabilidad"' in html
    assert 'data-vista="r03"' in html
    assert "9. Experimentos" in html
    assert "10. Panel R03 2026-1E" in html


def test_p15_los_recursos_de_la_interfaz_se_sirven():
    from fastapi.testclient import TestClient

    from app.backend.main import app

    with TestClient(app) as cliente:
        for recurso in ("/estaticos/app.js", "/estaticos/app_r03.js",
                        "/estaticos/estilos.css"):
            respuesta = cliente.get(recurso)
            assert respuesta.status_code == 200, f"{recurso} no se sirve"
            assert len(respuesta.content) > 500, f"{recurso} está vacío"


def test_p15_el_modulo_r03_no_redefine_las_utilidades_compartidas():
    """El módulo nuevo debe consumir las utilidades de app.js, no duplicarlas."""
    fuente = (RAIZ_APP / "app/frontend/static/app_r03.js").read_text(encoding="utf-8")
    for prohibido in ("function pedir(", "function esc(", "function mensaje(",
                      "function ocupar(", "async function mostrarError("):
        assert prohibido not in fuente, (
            f"app_r03.js redefine {prohibido}, lo que duplicaría lógica compartida"
        )


def test_p15_la_curva_se_dibuja_con_svg_sin_dependencias_externas():
    fuente = (RAIZ_APP / "app/frontend/static/app_r03.js").read_text(encoding="utf-8")
    assert "dibujarCurva" in fuente
    assert "<svg" in fuente
    # Sin bibliotecas externas y sin paso de compilación (decisión D-10).
    assert "cdn." not in fuente
    assert "import " not in fuente


def test_p15_la_interfaz_no_expone_rutas_absolutas_como_enlace():
    """La navegación no debe depender de rutas locales inaccesibles."""
    fuente = (RAIZ_APP / "app/frontend/static/app_r03.js").read_text(encoding="utf-8")
    # No debe construir enlaces `file://` ni `href` a rutas del sistema de archivos.
    assert "file://" not in fuente
    assert "href=\"D:" not in fuente and "href='D:" not in fuente


# ---------------------------------------------------------------------------
# P16 — Endpoints del sprint con contenido
# ---------------------------------------------------------------------------


RUTAS_SPRINT = [
    "/api/sistema/estado",
    "/api/experimentos/disponibles",
    "/api/r03/estado",
    "/api/r03/panel",
    "/api/r03/metricas",
    "/api/r03/corp",
    "/api/r03/particiones",
    "/api/r03/manifiesto",
    "/api/r03/integridad",
    "/api/r03/trazabilidad",
    "/api/r03/inventario",
]


@pytest.mark.parametrize("ruta", RUTAS_SPRINT)
def test_p16_los_endpoints_responden_con_contenido(ruta):
    """Cada endpoint debe responder con datos, no sólo con un código de éxito."""
    from fastapi.testclient import TestClient

    from app.backend.main import app

    with TestClient(app) as cliente:
        respuesta = cliente.get(ruta)
    assert respuesta.status_code == 200, f"{ruta} respondió {respuesta.status_code}"
    assert len(respuesta.content) > 40, f"{ruta} devolvió un cuerpo vacío"
    datos = respuesta.json()
    assert datos, f"{ruta} devolvió un objeto vacío"


@requiere_origen
def test_p16_ninguna_ruta_previa_cambio_de_comportamiento():
    """Las 44 rutas del flujo de escritura deben seguir registradas."""
    from app.backend.main import app

    rutas = {r.path for r in app.routes}
    for previa in (
        "/api/salud", "/api/panel", "/api/proyectos", "/api/experimentos",
        "/api/estadistica/corp", "/api/privacidad/verificar",
        "/api/experimentos/{experimento_id}/artefactos",
    ):
        assert previa in rutas, f"La ruta previa {previa} desapareció"


# ---------------------------------------------------------------------------
# P17 — Detención controlada
# ---------------------------------------------------------------------------


def test_p17_el_script_de_detencion_no_termina_procesos_ajenos():
    """El script debe negarse a terminar un proceso cuya identidad no confirma.

    Se verifica en el código: la comprobación de nombre de proceso debe existir y debe
    impedir la detención cuando no es Python. Terminar «el PID del archivo» sin verificar
    mataría un proceso ajeno si Windows hubiera reciclado el número.
    """
    fuente = (RAIZ_APP / "scripts/stop_local.ps1").read_text(encoding="utf-8")
    assert "ProcessName" in fuente
    assert "Forzar" in fuente
    assert "no lo inició este script" in fuente or "podría ser un proceso ajeno" in fuente


def test_p17_el_script_de_arranque_exige_loopback():
    fuente = (RAIZ_APP / "scripts/start_local.ps1").read_text(encoding="utf-8")
    assert "127.0.0.1" in fuente
    assert "0.0.0.0" in fuente, (
        "El script debe mencionar 0.0.0.0 para poder rechazarlo explícitamente"
    )
    assert "loopback" in fuente.lower()


def test_p17_el_script_de_arranque_comprueba_el_puerto_antes_de_arrancar():
    fuente = (RAIZ_APP / "scripts/start_local.ps1").read_text(encoding="utf-8")
    assert "Probar-PuertoOcupado" in fuente
    assert "Get-NetTCPConnection" in fuente


def test_p17_el_script_de_arranque_verifica_la_salud_con_contenido():
    fuente = (RAIZ_APP / "scripts/start_local.ps1").read_text(encoding="utf-8")
    assert "api/salud" in fuente
    assert "operativa" in fuente, (
        "El arranque debe exigir estado operativo, no sólo una respuesta HTTP"
    )


# ---------------------------------------------------------------------------
# P18 — Privacidad y sólo lectura de los scripts
# ---------------------------------------------------------------------------


def test_p18_los_scripts_no_contienen_datos_personales():
    import re

    for guion in ("start_local.ps1", "stop_local.ps1", "status_local.ps1"):
        fuente = (RAIZ_APP / "scripts" / guion).read_text(encoding="utf-8")
        assert not re.search(r"[\w.+-]+@[\w-]+\.[\w.]+", fuente), (
            f"{guion} contiene lo que parece un correo"
        )
        for marcador in ("password", "contraseña", "api_key", "apikey", "token=",
                         "secret"):
            assert marcador not in fuente.lower(), (
                f"{guion} contiene lo que parece una credencial: {marcador}"
            )


def test_p18_los_scripts_documentan_como_detener_el_servicio():
    for guion in ("start_local.ps1", "status_local.ps1"):
        fuente = (RAIZ_APP / "scripts" / guion).read_text(encoding="utf-8")
        assert "stop_local.ps1" in fuente, (
            f"{guion} no documenta cómo detener el servicio"
        )


# ---------------------------------------------------------------------------
# P20 — Regresiones de la auditoría adversarial (Ciclo 4)
# ---------------------------------------------------------------------------
#
# Cada prueba de esta sección fija un defecto que el auditor adversarial demostró. Se
# escriben para que el defecto no pueda reaparecer en un refactor futuro.


@requiere_origen
def test_p20_aud03_la_integridad_por_omision_verifica_el_arbol_completo():
    """AUD-03: el endpoint somero declaraba `intacto: True` tras mirar 3 de 77 archivos.

    Es evidencia engañosa: una verificación que responde «íntegro» sin haber mirado el 96 %
    del árbol no describe la integridad del árbol.
    """
    from fastapi.testclient import TestClient

    from app.backend.main import app

    with TestClient(app) as cliente:
        completa = cliente.get("/api/r03/integridad").json()
        parcial = cliente.get("/api/r03/integridad?profundo=false").json()

    # Por omisión: verificación completa y veredicto sin ambigüedad.
    assert completa["profundo"] is True
    assert completa["es_completa"] is True
    assert completa["integridad"]["no_verificados"] == []
    assert completa["integridad"]["verificados"] >= 70

    # Somera: se declara parcial y NO afirma integridad global.
    assert parcial["es_completa"] is False
    assert parcial["intacto_global"] is None, (
        "Una verificación parcial no puede afirmar la integridad del árbol completo"
    )
    assert len(parcial["integridad"]["no_verificados"]) > 50, (
        "Debe declararse explícitamente qué quedó sin verificar"
    )


@requiere_origen
def test_p20_aud05_el_nivel_de_verificacion_no_oculta_alteraciones():
    """AUD-05: el árbol con 2 artefactos alterados se anunciaba como «VERIFICADO».

    El nivel se calculaba sólo sobre los 3 artefactos esenciales. Un nivel que ignora el
    96 % del árbol no describe la verificación.
    """
    lector = LectorR03()
    estado = lector.estado()
    verificacion = lector.verificar_integridad()

    if verificacion.alterados or verificacion.ausentes:
        assert estado["nivel_verificacion"] != "VERIFICADO", (
            "No puede declararse VERIFICADO con artefactos alterados o ausentes"
        )
        assert estado["nivel_verificacion"] == "CON_DISCREPANCIAS"
        assert estado["artefactos_alterados"] == verificacion.alterados
    else:
        assert estado["nivel_verificacion"] == "VERIFICADO"


@requiere_origen
def test_p20_aud04_el_valor_derivado_declara_su_origen(consulta):
    """AUD-04: `unidades_evaluadas` se derivaba sin declararlo."""
    panel = consulta.panel()
    assert panel.unidades_evaluadas is not None
    assert panel.origen_unidades_evaluadas, (
        "Todo valor debe declarar si lo publica el experimento o lo deriva la plataforma"
    )
    # Se verificó que el manifiesto de predicciones no publica el total, de modo que el
    # valor es necesariamente derivado y así debe declararse.
    assert "derivado_por_la_plataforma" in panel.origen_unidades_evaluadas
    # Y el valor derivado debe ser correcto: coincide con el declarado por la ronda.
    assert panel.unidades_evaluadas == 1065


@requiere_origen
def test_p20_aud06_cada_metrica_declara_su_procedencia(consulta):
    """AUD-06: `MetricasParticion` no tenía campos de procedencia."""
    panel = consulta.panel()
    for metrica in panel.metricas_por_particion:
        assert metrica.artefacto_origen == (
            "06_ESTADISTICA/RESULTADOS_CORP_R02.json"
        )
        assert metrica.particion
    # El artefacto publica `corte` y `fuente` por partición; antes se descartaban.
    assert any(m.corte for m in panel.metricas_por_particion)
    assert any(m.fuente_declarada for m in panel.metricas_por_particion)


@requiere_origen
def test_p20_aud07_la_cobertura_de_no_clasificables_se_reporta(consulta):
    """AUD-07: la nota prometía reportar la cobertura y la cobertura no se reportaba."""
    corp = consulta.corp()
    definicion = corp.definicion_binaria
    assert definicion is not None
    assert definicion.no_clasificables, "Debe declarar las categorías no clasificables"
    assert corp.cobertura_no_clasificables is not None, (
        "La cobertura de las categorías no clasificables debe publicarse"
    )
    assert corp.cobertura_no_clasificables > 0
    # Y debe declararse su fuente, porque no viene del artefacto CORP.
    texto = " ".join(corp.advertencias)
    assert "RESULTADOS_FIABILIDAD_R02.json" in texto


def test_p20_aud08_los_archivos_no_declarados_se_detectan(copia_origen):
    """AUD-08: la rama `no_declarados` era inalcanzable (código muerto)."""
    intruso = copia_origen / "ARCHIVO_INTRUSO_NO_DECLARADO.json"
    intruso.write_text('{"intruso": true}', encoding="utf-8")

    verificacion = LectorR03(copia_origen).verificar_integridad()
    assert "ARCHIVO_INTRUSO_NO_DECLARADO.json" in verificacion.no_declarados, (
        "Un archivo presente que el manifiesto no declara debe reportarse"
    )


def test_p20_aud08_la_verificacion_parcial_no_reporta_intrusos(copia_origen):
    """Un intruso no es un hallazgo dentro de una verificación parcial: no se miró."""
    (copia_origen / "ARCHIVO_INTRUSO_NO_DECLARADO.json").write_text(
        "{}", encoding="utf-8"
    )
    verificacion = LectorR03(copia_origen).verificar_integridad(ARTEFACTOS_ESENCIALES)
    assert verificacion.no_declarados == []
    assert verificacion.es_completa is False


@requiere_origen
def test_p20_la_alteracion_conocida_esta_documentada_y_acotada():
    """Las alteraciones heredadas deben estar acotadas exactamente a lo medido.

    Esta prueba **no** normaliza el defecto: fija que sólo esos dos artefactos estén
    alterados, de modo que la aparición de un tercero haga fallar la suite. El auditor
    observó que la versión anterior del sprint codificaba las alteraciones como tolerables;
    mantener el conjunto cerrado y comentado es distinto de tolerarlas en silencio.
    """
    verificacion = LectorR03().verificar_integridad()
    alterados_medidos = {
        "RESULTADOS_PRUEBAS_R02.json",
        "10_PRUEBAS/RESULTADOS_PRUEBAS_SUBAGENTE_3_R02.json",
    }
    assert set(verificacion.alterados) == alterados_medidos, (
        "El conjunto de artefactos alterados cambió respecto a lo medido y documentado. "
        f"Observado: {sorted(verificacion.alterados)}"
    )
    # Su causa está medida: se escribieron DESPUÉS de que el manifiesto los sellara.
    for detalle in verificacion.detalle_alterados:
        assert detalle["sha256_declarado"] != detalle["sha256_real"]
        assert detalle["fecha_utc"], "Debe registrarse la fecha de modificación"
    assert verificacion.no_reproducibles == ["MANIFIESTO_INTEGRIDAD_R02.json"]


# ---------------------------------------------------------------------------
# P21 — Regresiones de la revisión independiente (Ciclo 4)
# ---------------------------------------------------------------------------
#
# Cada prueba fija un defecto que el revisor independiente demostró midiendo. El más grave
# (REV-01) era invisible para la suite original porque ésta comprobaba que la curva tuviera
# puntos, no que los puntos fueran los de su propia partición.


@requiere_origen
def test_p21_rev01_ninguna_curva_se_publica_si_no_cuadra_con_su_particion(consulta):
    """REV-01: el artefacto publica la curva de `train` para las tres particiones.

    Se midió: las tres listas de bloques son idénticas y suman 665 unidades y 170 eventos
    —las cifras de `train`— mientras `test` declara 400/109 y `test_ciego` 120/36.

    Mostrar esa lista bajo la etiqueta `test` sería presentar la curva de una partición como
    si fuera la de otra. La plataforma debe **no publicarla** y declarar el motivo.
    """
    corp = consulta.corp()
    particiones = corp.particiones

    for curva in corp.curvas:
        if curva.disponible:
            # Una curva publicada debe cuadrar con los totales de su propia partición.
            suma = sum(p.n_bloque or 0 for p in curva.puntos)
            n_particion = particiones.get(curva.particion)
            assert suma == n_particion, (
                f"La curva de `{curva.particion}` suma {suma} unidades pero la partición "
                f"declara {n_particion}: se estaría publicando la curva de otra partición"
            )
            suma_eventos = sum(p.eventos or 0 for p in curva.puntos)
            assert suma_eventos == curva.n_eventos, (
                f"La curva de `{curva.particion}` suma {suma_eventos} eventos pero "
                f"declara {curva.n_eventos}"
            )
        else:
            assert curva.motivo, "Una curva no publicada debe declarar su motivo"
            assert curva.puntos == [], (
                "Una curva no publicada no debe traer puntos: la interfaz los dibujaría"
            )


@requiere_origen
def test_p21_rev01_las_curvas_descartadas_se_declaran_con_sus_cifras(consulta):
    """El descarte debe ser explícito y verificable, no silencioso."""
    corp = consulta.corp()
    descartadas = {d["particion"]: d for d in corp.curvas_descartadas}

    # Se midió que `test` y `test_ciego` reciben la lista de bloques de `train`.
    assert "test" in descartadas
    assert "test_ciego" in descartadas
    for nombre in ("test", "test_ciego"):
        detalle = descartadas[nombre]
        assert detalle["suma_unidades_de_los_bloques"] == 665, (
            f"La lista de bloques de `{nombre}` suma las unidades de `train`"
        )
        assert detalle["suma_eventos_de_los_bloques"] == 170
        assert corp.particiones[nombre] != 665, (
            f"La partición `{nombre}` no tiene 665 unidades: la curva no le corresponde"
        )
    # `train` sí es coherente consigo misma.
    assert "train" not in descartadas
    entrenamiento = next(c for c in corp.curvas if c.particion == "train")
    assert entrenamiento.disponible is True
    assert sum(p.n_bloque or 0 for p in entrenamiento.puntos) == 665


@requiere_origen
def test_p21_rev01_la_advertencia_del_descarte_es_legible(consulta):
    corp = consulta.corp()
    texto = " ".join(corp.advertencias)
    assert "curva de confiabilidad de `test` NO se publica" in texto
    assert "no corresponde a esta partición" in texto


@requiere_origen
def test_p21_rev02_las_unidades_declaran_su_procedencia_real(consulta):
    """REV-02: la interfaz atribuía el valor al manifiesto de predicciones, que no lo tiene."""
    panel = consulta.panel()
    assert panel.origen_unidades_evaluadas
    # Se verificó que el manifiesto de predicciones no publica el total, de modo que el valor
    # es derivado y debe declararse como tal.
    assert "derivado_por_la_plataforma" in panel.origen_unidades_evaluadas
    # Y el valor derivado debe ser correcto.
    assert panel.unidades_evaluadas == 1065


@requiere_origen
def test_p21_rev03_el_conteo_de_esenciales_puede_llegar_al_total(lector):
    """REV-03: `esenciales_presentes` nunca podía llegar a 3 por cómo se contaba.

    El manifiesto de integridad es esencial y está clasificado `NO_REPRODUCIBLE` por diseño;
    contar sólo los `VERIFICADO` sugería un artefacto faltante que no falta.
    """
    resumen = lector.resumen_inventario()
    assert resumen["esenciales_presentes"] == resumen["esenciales_requeridos"], (
        "Todos los esenciales están presentes; el conteo debe reflejarlo"
    )
    assert resumen["esenciales_requeridos"] == 3
    # El desglose permite distinguir verificado de no reproducible.
    assert resumen["esenciales_verificados"] + resumen["esenciales_no_reproducibles"] + (
        resumen["esenciales_alterados"]
    ) == resumen["esenciales_presentes"]


@requiere_origen
def test_p21_rev04_los_metadatos_vienen_del_artefacto_de_resultados(consulta):
    """REV-04: la fecha de la ronda mostraba la del sello, que es posterior."""
    panel = consulta.panel()
    resumen = panel.resumen
    corp_raw = consulta.lector.corp() or {}
    man = consulta.lector.manifiesto() or {}

    assert resumen.documento == corp_raw.get("documento")
    assert resumen.fecha == corp_raw.get("ts_utc")
    assert resumen.fecha != man.get("fecha"), (
        "La fecha de la ronda no debe ser la del manifiesto de integridad"
    )
    # Y el manifiesto se conserva aparte, para no perder el dato.
    assert resumen.fecha_manifiesto == man.get("fecha")
    assert resumen.fuente_metadatos


@requiere_origen
def test_p21_rev06_el_estado_del_esquema_se_consulta_de_verdad():
    """REV-06: `esquema_al_dia` se devolvía codificado como `None`."""
    from fastapi.testclient import TestClient

    from app.backend.main import app

    with TestClient(app) as cliente:
        estado = cliente.get("/api/sistema/estado").json()
        esquema = cliente.get("/api/salud/esquema").json()

    assert estado["esquema_al_dia"] is not None, (
        "El estado del esquema debe consultarse, no codificarse como desconocido"
    )
    # Debe concordar con el endpoint que ya informaba el veredicto.
    veredicto = esquema["estado_actual"]["veredicto"]
    assert estado["esquema_al_dia"] is (veredicto == "PASA")
    assert estado["estado_base_datos"]


@requiere_origen
def test_p21_rev07_la_cobertura_de_no_clasificables_se_expone_estructurada(consulta):
    """REV-07: el campo existía en el contrato pero la interfaz no lo leía."""
    corp = consulta.corp()
    assert corp.cobertura_no_clasificables == 263
    fuente = (RAIZ_APP / "app/frontend/static/app_r03.js").read_text(encoding="utf-8")
    assert "cobertura_no_clasificables" in fuente, (
        "La interfaz debe leer la cobertura, no sólo recibirla"
    )


@requiere_origen
def test_p21_rev01_la_interfaz_no_dibuja_curvas_no_disponibles():
    """La interfaz debe respetar `disponible` y mostrar el motivo del descarte."""
    fuente = (RAIZ_APP / "app/frontend/static/app_r03.js").read_text(encoding="utf-8")
    assert "cu.disponible" in fuente
    assert "curvas_descartadas" in fuente
    assert "curva no publicada" in fuente


@requiere_origen
def test_p21_el_modulo_declara_la_coherencia_de_la_curva():
    """La puerta de coherencia debe existir y ser la que decide."""
    fuente = (RAIZ_APP / "app/services/r03_query.py").read_text(encoding="utf-8")
    assert "_curva_es_coherente" in fuente
    assert "no se publica" in fuente


# ---------------------------------------------------------------------------
# P19 — El experimento histórico permanece intacto
# ---------------------------------------------------------------------------


@requiere_origen
def test_p19_el_manifiesto_original_no_fue_modificado():
    """El manifiesto de R03 conserva el hash y el tamaño que declara su propia ronda."""
    ruta = LectorR03().raiz / "MANIFIESTO_INTEGRIDAD_R02.json"
    datos = json.loads(ruta.read_text(encoding="utf-8", errors="replace"))

    # El manifiesto no debe haber sido regenerado por esta plataforma: si se hubiera
    # reescrito, su fecha sería la de hoy y su contenido habría cambiado.
    assert datos["documento"] == "MANIFIESTO_INTEGRIDAD_R02"
    assert datos["version"] == "1.0"
    assert datos["simulation_run_id"] == ID_CORRIDA_ESPERADO
    # El sello de la ronda es anterior a la existencia de este sprint.
    assert datos["fecha"].startswith("2026-12-08")


@requiere_origen
def test_p19_los_artefactos_historicos_conservan_sus_hashes_declarados():
    """Los artefactos que la plataforma no consume también deben seguir íntegros.

    Nota sobre el alcance, tras la observación del auditor adversarial (AUD-05): esta prueba
    comprueba que **no aparezcan alteraciones nuevas**; no declara que las dos existentes
    sean aceptables. El conjunto está cerrado y su causa medida, y
    `test_p20_la_alteracion_conocida_esta_documentada_y_acotada` fija la igualdad exacta de
    modo que un tercer artefacto alterado haga fallar la batería.
    """
    verificacion = LectorR03().verificar_integridad()
    alterados_esperados = {
        "RESULTADOS_PRUEBAS_R02.json",
        "10_PRUEBAS/RESULTADOS_PRUEBAS_SUBAGENTE_3_R02.json",
    }
    assert set(verificacion.alterados) <= alterados_esperados, (
        "Aparecieron artefactos alterados que la ronda no declaraba: "
        f"{set(verificacion.alterados) - alterados_esperados}"
    )
    assert verificacion.ausentes == [], "Faltan artefactos del experimento histórico"
    assert verificacion.no_declarados == [], (
        "Aparecieron archivos en el árbol de origen que el manifiesto no declara: "
        f"{verificacion.no_declarados}"
    )
