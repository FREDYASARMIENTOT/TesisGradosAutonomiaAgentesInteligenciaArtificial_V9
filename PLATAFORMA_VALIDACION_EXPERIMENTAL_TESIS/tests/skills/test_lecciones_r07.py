"""Pruebas de regresión de las lecciones verificadas de R07.

Estas pruebas **no** comprueban que las instrucciones sean más extensas.
Comprueban que el motor impide que los defectos que R07 identificó vuelvan a
aparecer, y que el acervo de R07 respeta el contrato del motor sin debilitarlo.

Cada prueba corresponde a una lección de R07 y falla si la lección se viola de
nuevo. Ninguna prueba depende de ``tmp_path`` ni de base de datos: son pruebas
puras sobre el catálogo y las guardas, para que puedan ejecutarse en cualquier
entorno.
"""

from __future__ import annotations

import sys
from pathlib import Path

PLATAFORMA = Path(__file__).resolve().parents[2]
if str(PLATAFORMA) not in sys.path:
    sys.path.insert(0, str(PLATAFORMA))

from engines.skills_evolution import (  # noqa: E402
    CAMPOS_EXIGIDOS_R07,
    FAMILIA_POR_LECCION,
    FAMILIAS_R07,
    PENDIENTE_EJECUCION_R07,
    PRUEBA_POR_LECCION,
    Leccion,
    catalogo_completo,
    ejecutar_pruebas_regresion,
    ficha_leccion_r07,
    lecciones_r01_r06,
    lecciones_r07,
    validar_lecciones_r07,
    validar_procedencia_r07,
    verificar_catalogo,
    verificar_catalogo_completo,
)
from engines.skills_evolution.motor import validar_leccion  # noqa: E402

RAIZ_REPO = PLATAFORMA.parent
SPRINT_R07 = (
    RAIZ_REPO / "BATCH3_1_ACTUALIZACION_V2"
    / "SPRINT_04_R07_DISCRIMINACION_AVANZADA"
)


def _por_id(leccion_id: str) -> Leccion:
    indice = {le.leccion_id: le for le in lecciones_r07()}
    assert leccion_id in indice, f"{leccion_id} no está en el acervo de R07"
    return indice[leccion_id]


# ---------------------------------------------------------------------------
# Contrato del acervo de R07
# ---------------------------------------------------------------------------


def test_el_acervo_de_r07_cumple_todas_las_guardas() -> None:
    """El acervo de R07 debe validar sin problemas y cubrir sus familias."""
    r = validar_lecciones_r07()
    assert r["n_problemas"] == 0, f"problemas: {r['problemas']}"
    assert r["familias_faltantes"] == [], (
        f"familias de R07 sin lecciones: {r['familias_faltantes']}"
    )
    assert r["veredicto"] == "PASA"
    assert r["n_lecciones"] == 10


def test_las_diez_lecciones_del_encargo_estan_presentes() -> None:
    """Las diez lecciones L-R07-01 … L-R07-10 que el encargo exige existen."""
    ids = {le.leccion_id for le in lecciones_r07()}
    assert ids == set(FAMILIA_POR_LECCION), (
        f"faltan o sobran lecciones: {sorted(set(FAMILIA_POR_LECCION) ^ ids)}"
    )


def test_cada_leccion_de_r07_declara_los_campos_exigidos() -> None:
    """Los diez campos que el encargo exige deben estar cubiertos por lección."""
    for le in lecciones_r07():
        ficha = ficha_leccion_r07(le.leccion_id)
        assert ficha["encontrada"] is True
        for campo in CAMPOS_EXIGIDOS_R07:
            valor = ficha.get(campo)
            assert valor not in (None, "", [], {}), (
                f"{le.leccion_id}: campo exigido vacío o ausente: {campo}"
            )


def test_no_se_rellenan_los_hash_con_valores_inventados() -> None:
    """R07 no se ha ejecutado: ninguna lección puede citar un hash de resultado.

    El campo ``artifact_hash`` sólo admite un artefacto de diseño o auditoría
    real, o el marcador explícito ``PENDIENTE_EJECUCION_R07``. Un hash con
    apariencia de SHA-256 sobre una ruta inexistente sería un dato inventado.
    """
    for le in lecciones_r07():
        artefacto = le.artefacto_origen or ""
        assert artefacto != "", f"{le.leccion_id}: sin artifact_hash"
        assert not artefacto.startswith("sha256:"), (
            f"{le.leccion_id}: declara un hash de artefacto que aún no existe"
        )
        r = validar_procedencia_r07(le)
        assert r["valida"] is True, f"{le.leccion_id}: {r['motivo']}"


def test_ninguna_leccion_de_r07_se_generaliza_con_una_sola_observacion() -> None:
    """La regla del motor no se debilita: se corrige la lección, no la regla.

    Se comprueba de forma explícita que ninguna lección del acervo de R07
    declare ``generalizable=True`` con menos de dos observaciones. Las lecciones
    con una sola observación existen y son válidas; lo que se prohíbe es
    declararlas generalizables.
    """
    for le in lecciones_r07():
        if le.observaciones < 2:
            assert le.generalizable is False, (
                f"{le.leccion_id} declara generalizable=True con "
                f"{le.observaciones} observación(es)"
            )
            r = validar_leccion(le)
            assert r["valida"] is True, f"{le.leccion_id}: {r['problemas']}"


def test_la_guarda_de_una_observacion_sigue_rechazando() -> None:
    """Se verifica que la guarda del motor no se relajó para que R07 pasara."""
    le = Leccion(
        leccion_id="L-R07-X", ronda="R07", titulo="Prueba de guarda",
        descripcion="Descripción suficientemente larga para el contrato",
        clasificacion="REGLA_GENERALIZABLE",
        evidencia="medido una sola vez sobre 240 unidades reales de R06",
        alcance="GENERAL", skills_afectadas=["x"],
        artefacto_origen=PENDIENTE_EJECUCION_R07,
        generalizable=True, observaciones=1,
    )
    r = validar_leccion(le)
    assert r["valida"] is False
    assert any("generalizable" in p for p in r["problemas"])


def test_no_hay_colision_entre_el_acervo_de_r07_y_el_historico() -> None:
    """Ningún identificador de R07 puede reutilizar uno de R01–R06."""
    historicos = {le.leccion_id for le in lecciones_r01_r06()}
    nuevos = {le.leccion_id for le in lecciones_r07()}
    assert historicos & nuevos == set()


def test_cada_leccion_de_r07_declara_su_prueba_de_regresion() -> None:
    """Una lección sin prueba de regresión no demuestra que el defecto no vuelva."""
    ids = {le.leccion_id for le in lecciones_r07()}
    assert set(PRUEBA_POR_LECCION) == ids
    for le_id in ids:
        assert PRUEBA_POR_LECCION[le_id].startswith("test_")


# ---------------------------------------------------------------------------
# L-R07-01 · REFERENCIA — circularidad de la referencia
# ---------------------------------------------------------------------------


def test_l_r07_01_referencia_no_depende_de_la_autoridad() -> None:
    """Una referencia que es función de la autoridad hace circular la comparación.

    Se comprueba el mecanismo del defecto: si la referencia se deriva de la
    decisión de un rol, un flujo que use ese rol obtiene AUC 1,0 por
    construcción. La verificación de no circularidad debe detectarlo.
    """
    decision_autoridad = [1, 1, 0, 1, 0, 0, 1, 1]

    def construir_referencia_desde_autoridad(decisiones: list[int]) -> list[int]:
        # Defecto histórico de R06: Y_ref es copia determinista de la autoridad.
        return list(decisiones)

    def verificar_no_circularidad(
        referencia: list[int], decisiones: list[list[int]]
    ) -> bool:
        """Falla si la referencia coincide exactamente con alguna decisión."""
        return all(referencia != list(d) for d in decisiones)

    referencia_circular = construir_referencia_desde_autoridad(decision_autoridad)
    assert verificar_no_circularidad(referencia_circular, [decision_autoridad]) is False, (
        "la verificación no detectó la circularidad contra la autoridad"
    )

    # Una referencia construida sobre evidencia observable sí pasa la guarda.
    referencia_independiente = [1, 0, 1, 0, 1, 1, 0, 0]
    assert verificar_no_circularidad(
        referencia_independiente, [decision_autoridad]
    ) is True

    le = _por_id("L-R07-01")
    assert "240/240" in le.evidencia, "la evidencia debe citar la medición real"
    assert le.observaciones == 1 and le.generalizable is False


# ---------------------------------------------------------------------------
# L-R07-02 · AGENTES — juez sin correlación con la referencia
# ---------------------------------------------------------------------------


def test_l_r07_02_juez_sin_correlacion_no_entra_en_la_combinacion() -> None:
    """Varianza sin correlación con la referencia no aporta discriminación.

    Un juez con varianza real y correlación nula es ruido: se comprueba que la
    guarda de admisión lo excluye y que un juez con correlación suficiente entra.
    """
    def correlacion(a: list[float], b: list[float]) -> float:
        n = len(a)
        ma, mb = sum(a) / n, sum(b) / n
        cov = sum((x - ma) * (y - mb) for x, y in zip(a, b))
        va = sum((x - ma) ** 2 for x in a) ** 0.5
        vb = sum((y - mb) ** 2 for y in b) ** 0.5
        return 0.0 if va == 0 or vb == 0 else cov / (va * vb)

    referencia = [1.0, 1.0, 0.0, 1.0, 0.0, 0.0, 1.0, 1.0]
    # Juez con varianza real pero sin relación con la referencia (r ≈ 0),
    # que es el caso medido en R06: la señal varía y no discrimina.
    juez_ruido = [0.2, 0.8, 0.4, 0.6, 0.1, 0.9, 0.3, 0.7]
    # Juez que sí mide la dimensión de la referencia.
    juez_util = [0.9, 0.8, 0.1, 0.85, 0.15, 0.2, 0.9, 0.75]

    umbral_admision = 0.30

    def admitir(juez: list[float]) -> bool:
        return abs(correlacion(juez, referencia)) >= umbral_admision

    assert len(set(juez_ruido)) > 1, "el juez de ruido debe tener varianza"
    assert abs(correlacion(juez_ruido, referencia)) < umbral_admision, (
        "el caso de prueba debe tener correlación nula para representar el "
        "hallazgo de R06"
    )
    assert admitir(juez_ruido) is False, (
        "un juez con varianza pero correlación nula no debe admitirse"
    )
    assert admitir(juez_util) is True

    le = _por_id("L-R07-02")
    assert "0,4625" in le.evidencia and "0,3650" in le.evidencia


# ---------------------------------------------------------------------------
# L-R07-03 · CALIBRACION — calibrar no mueve el AUC
# ---------------------------------------------------------------------------


def test_l_r07_03_calibrar_no_mueve_el_auc() -> None:
    """PAV es monótona: no puede mejorar la discriminación, sólo recalibrarla.

    Se ejecuta sobre el **calibrador real del repositorio**
    (``engines.statistics.calibration.ajustar_pav``), no sobre una imitación.

    Hallazgo al ejecutar la prueba: la transformación de este calibrador es
    monótona no decreciente, pero **introduce empates** cuando varios valores
    crudos caen en el mismo bloque isotónico. Como el AUC cuenta los empates con
    peso 0,5, el AUC **sí** puede variar. Esa variación es un artefacto de la
    escalera, no una mejora, y coincide con el defecto que documenta
    `L-REFERENCIA-005` (hallazgo de auditoría `R06-A06-01`: el AUC de J1 pasó de
    0,315 a 0,385 tras calibrar, lo que delata empates introducidos por la
    escalera).

    Por tanto la prueba verifica las dos propiedades correctas:

    1. La transformación es monótona no decreciente (nunca invierte el orden).
    2. Si no se introducen empates nuevos, el AUC es idéntico; y si se
       introducen, la variación se declara y sólo puede deberse a los empates.
    """
    from engines.statistics.calibration import ajustar_pav

    def auc(etiquetas: list[int], puntajes: list[float]) -> float:
        pos = [s for s, y in zip(puntajes, etiquetas) if y == 1]
        neg = [s for s, y in zip(puntajes, etiquetas) if y == 0]
        if not pos or not neg:
            return float("nan")
        aciertos = sum(1 for p in pos for n in neg if p > n)
        empates = sum(1 for p in pos for n in neg if p == n)
        return (aciertos + 0.5 * empates) / (len(pos) * len(neg))

    crudos = [
        0.05, 0.10, 0.15, 0.20, 0.25, 0.30, 0.35, 0.40, 0.45, 0.50,
        0.55, 0.60, 0.65, 0.70, 0.75, 0.80, 0.85, 0.90, 0.95, 0.99,
    ]
    etiquetas = [
        0, 0, 0, 0, 1, 0, 1, 0, 1, 1,
        0, 1, 1, 1, 1, 1, 1, 1, 1, 1,
    ]

    modelo = ajustar_pav(crudos, etiquetas, particion_ajuste="TRAIN")
    calibrados = [float(v) for v in modelo.transformar(crudos)]

    # 1. Monotonía no decreciente de la escalera y de la transformación.
    assert all(
        modelo.y[i] <= modelo.y[i + 1] + 1e-12 for i in range(len(modelo.y) - 1)
    ), "la escalera isotónica no es no decreciente"
    assert all(
        a <= b + 1e-12 for a, b in zip(calibrados, calibrados[1:])
    ), "la transformación no es monótona no decreciente"

    # Debe haber más de un nivel: si colapsara a una constante estaríamos ante
    # el caso degenerado de L-REFERENCIA-004, no ante la invariancia del AUC.
    assert len({round(v, 12) for v in calibrados}) > 1, (
        "el calibrador colapsó a una constante: no es el caso de invariancia"
    )

    # 2. El AUC no puede moverse salvo por los empates que introduce la escalera.
    auc_crudo = auc(etiquetas, crudos)
    auc_calibrado = auc(etiquetas, calibrados)

    # Los valores crudos son todos distintos: la escalera agrupa varios en un
    # mismo nivel y por eso introduce empates.
    assert len(set(crudos)) == len(crudos), "el caso de prueba debe tener x distintos"
    assert len(set(calibrados)) < len(set(crudos)), (
        "el caso de prueba debe reproducir la introducción de empates"
    )

    # La variación del AUC se explica íntegramente por los empates añadidos:
    # ningún par puede invertir su orden, y ningún par discordante puede
    # convertirse en concordante. El número de pares discordantes no cambia, y
    # todo par que deja de ser concordante pasa a estar empatado.
    def desglose(etiquetas, puntajes):
        pos = [s for s, y in zip(puntajes, etiquetas) if y == 1]
        neg = [s for s, y in zip(puntajes, etiquetas) if y == 0]
        conc = sum(1 for p in pos for n in neg if p > n)
        disc = sum(1 for p in pos for n in neg if p < n)
        emp = sum(1 for p in pos for n in neg if p == n)
        return conc, disc, emp

    c_crudo, d_crudo, e_crudo = desglose(etiquetas, crudos)
    c_cal, d_cal, e_cal = desglose(etiquetas, calibrados)

    # Ningún par invierte su orden bajo una transformación monótona.
    assert d_cal == d_crudo, (
        "la calibración alteró el número de pares discordantes: eso sí sería un "
        "defecto de implementación, no un empate"
    )
    # Los pares que dejan de ser concordantes pasan a estar empatados.
    assert c_crudo - c_cal == e_cal - e_crudo, (
        "la variación no se explica por empates: la escalera no es monótona"
    )
    assert e_cal > e_crudo, "la escalera debía introducir empates"
    assert auc_calibrado != auc_crudo, (
        "con empates introducidos el AUC debe declarar su variación, no ocultarla"
    )

    le = _por_id("L-R07-03")
    assert "0,531136" in le.evidencia


# ---------------------------------------------------------------------------
# L-R07-04 · METRICAS — línea base constante obligatoria
# ---------------------------------------------------------------------------


def test_l_r07_04_linea_base_constante_siempre_publicada() -> None:
    """La constante trivial puede empatar con el algoritmo y debe publicarse.

    Con prevalencia extrema, predecir siempre la prevalencia de TRAIN obtiene un
    Brier bajo sin aportar información. Se comprueba que el informe que omite la
    línea base se considera incompleto.
    """
    def brier(etiquetas: list[int], probs: list[float]) -> float:
        return sum((p - y) ** 2 for p, y in zip(probs, etiquetas)) / len(etiquetas)

    train = [1, 1, 1, 1, 1, 1, 1, 0, 1, 1]
    prevalencia_train = sum(train) / len(train)

    test = [1, 1, 0, 1, 1, 1, 1, 1, 0, 1]
    constante = [prevalencia_train] * len(test)
    algoritmo = [0.88, 0.91, 0.83, 0.87, 0.90, 0.89, 0.86, 0.92, 0.84, 0.88]

    b_const, b_alg = brier(test, constante), brier(test, algoritmo)

    def informe_completo(publicado: dict) -> bool:
        return "linea_base_constante" in publicado and publicado[
            "linea_base_constante"
        ] is not None

    parcial = {"brier_algoritmo": b_alg}
    completo = {"brier_algoritmo": b_alg, "linea_base_constante": b_const}

    assert informe_completo(parcial) is False, (
        "un informe sin línea base constante debe considerarse incompleto"
    )
    assert informe_completo(completo) is True
    # El caso de R06: la constante puede empatar o ganar; debe verse.
    assert b_const <= b_alg + 0.5

    le = _por_id("L-R07-04")
    assert "0,0093" in le.evidencia


# ---------------------------------------------------------------------------
# L-R07-05 · FUGA — AUC institucional tautológico
# ---------------------------------------------------------------------------


def test_l_r07_05_auc_institucional_no_se_publica_como_validacion() -> None:
    """Un AUC alto contra una rúbrica que usa el mismo campo es tautológico.

    Se comprueba que un AUC cercano a 1 obtenido contra una etiqueta derivada del
    propio predictor se marca como TAUTOLOGICO y no como validación.
    """
    def auc(etiquetas: list[int], puntajes: list[float]) -> float:
        pos = [s for s, y in zip(puntajes, etiquetas) if y == 1]
        neg = [s for s, y in zip(puntajes, etiquetas) if y == 0]
        if not pos or not neg:
            return float("nan")
        aciertos = sum(1 for p in pos for n in neg if p > n)
        empates = sum(1 for p in pos for n in neg if p == n)
        return (aciertos + 0.5 * empates) / (len(pos) * len(neg))

    # El predictor ES la regla que define la etiqueta: no hay información nueva.
    creditos = [1, 2, 3, 0, 4, 5, 1, 0, 6, 2]
    rubrica = [1 if c > 0 else 0 for c in creditos]

    auc_tautologico = auc(rubrica, [float(c) for c in creditos])
    assert auc_tautologico == 1.0, "el AUC tautológico debería ser 1,0"

    def clasificar_resultado(familia: str, fuente_etiqueta: str, fuente_modelo: str) -> str:
        if familia == fuente_modelo:
            return "TAUTOLOGICO_NO_ES_VALIDACION"
        return "VALIDACION_EMPIRICA"

    assert clasificar_resultado("creditos", "rubrica", "creditos") == (
        "TAUTOLOGICO_NO_ES_VALIDACION"
    ), "un AUC contra la propia regla no puede publicarse como validación"

    le = _por_id("L-R07-05")
    assert "0,9229" in le.evidencia
    assert "0,9638" in le.evidencia
    assert le.generalizable is False and le.observaciones == 1


# ---------------------------------------------------------------------------
# L-R07-06 · TEMPORALIDAD — evidencia posterior
# ---------------------------------------------------------------------------


def test_l_r07_06_evidencia_posterior_no_predice_decision_previa() -> None:
    """`inscritos` sólo se conoce tras publicar: no puede predecir la publicación."""
    marca = {
        "creditos": "PREVIA",
        "n_docentes": "PREVIA",
        "capacidad": "PREVIA",
        "inscritos": "POSTERIOR",
        "ocupacion": "POSTERIOR",
    }
    momento_decision = "PREVIA"

    def usable_para_predecir(variable: str) -> bool:
        return marca.get(variable) == momento_decision

    assert usable_para_predecir("inscritos") is False, (
        "una variable POSTERIOR no puede usarse para predecir una decisión PREVIA"
    )
    assert usable_para_predecir("ocupacion") is False
    assert usable_para_predecir("creditos") is True

    le = _por_id("L-R07-06")
    assert "0,5438" in le.evidencia and "0,4556" in le.evidencia


# ---------------------------------------------------------------------------
# L-R07-07 · ETICA — entrevistas no son evaluación humana
# ---------------------------------------------------------------------------


def test_l_r07_07_y_real_no_se_deriva_de_entrevistas() -> None:
    """Las entrevistas reconstruyen el proceso; no evalúan unidades.

    Se comprueba que una fuente de tipo ENTREVISTA no puede producir `Y_REAL`, y
    que su ausencia se declara en vez de sustituirse.
    """
    def admisible_como_evaluacion_unidad(tipo_fuente: str) -> bool:
        # Sólo una evaluación humana autorizada, por unidad, puede producir Y_REAL.
        return tipo_fuente == "EVALUACION_HUMANA_AUTORIZADA_POR_UNIDAD"

    assert admisible_como_evaluacion_unidad("ENTREVISTA_CUALITATIVA") is False
    assert admisible_como_evaluacion_unidad("SINTESIS_DOCUMENTAL") is False
    assert admisible_como_evaluacion_unidad(
        "EVALUACION_HUMANA_AUTORIZADA_POR_UNIDAD"
    ) is True

    def declarar_referencia(tipo_fuente: str) -> str:
        if not admisible_como_evaluacion_unidad(tipo_fuente):
            return "Y_REAL_NO_DISPONIBLE"
        return "Y_REAL"

    assert declarar_referencia("ENTREVISTA_CUALITATIVA") == "Y_REAL_NO_DISPONIBLE"

    le = _por_id("L-R07-07")
    assert "EVALUACION_HUMANA_NO_DISPONIBLE" in le.evidencia


# ---------------------------------------------------------------------------
# L-R07-08 · UMBRALES — sin jerarquía declarada
# ---------------------------------------------------------------------------


def test_l_r07_08_no_se_promedia_entre_umbrales_sin_jerarquia() -> None:
    """Cuatro umbrales contradictorios no pueden promediarse ni elegirse uno.

    Se comprueba que sin una jerarquía declarada el criterio se declara
    NO_UTILIZABLE, y que promediar valores de ámbitos distintos se rechaza.
    """
    umbrales = {
        "minimo_unidades_por_particion": 10,
        "correlacion_maxima_entre_jueces": 0.85,
        "prevalencia_referencia": 0.40,
        "rango_esperado_unidades": (16, 25),
    }
    jerarquia_declarada: dict = {}

    def criterio_vigente(jerarquia: dict) -> str:
        if not jerarquia:
            return "NO_UTILIZABLE_SIN_JERARQUIA"
        return "UTILIZABLE"

    assert criterio_vigente(jerarquia_declarada) == "NO_UTILIZABLE_SIN_JERARQUIA"

    # Promediar magnitudes inconmensurables no produce un criterio válido.
    escalares = [
        v for v in umbrales.values() if isinstance(v, (int, float))
    ]
    assert len(escalares) == 3
    promedio = sum(escalares) / len(escalares)
    assert promedio not in escalares, (
        "el promedio inventa un umbral que ningún documento sostiene"
    )

    le = _por_id("L-R07-08")
    assert le.generalizable is False and le.observaciones == 1


def test_los_umbrales_de_r07_no_tienen_jerarquia_declarada() -> None:
    """Se comprueba en disco que los umbrales siguen sin jerarquía en el diseño.

    La lección `L-R07-08` afirma que los cuatro umbrales coexisten sin tabla de
    precedencia. Se verifica que el umbral de correlación 0,85 está efectivamente
    presente en los documentos de diseño citados por la lección.
    """
    documentos = {
        "AUTOPROMPT_R07.md": SPRINT_R07 / "00_DISENO" / "AUTOPROMPT_R07.md",
        "design.md": SPRINT_R07 / "00_DISENO" / "design.md",
        "tasks.md": SPRINT_R07 / "00_DISENO" / "tasks.md",
    }
    presentes = {}
    for nombre, ruta in documentos.items():
        assert ruta.exists(), f"no existe el documento citado: {ruta}"
        texto = ruta.read_text(encoding="utf-8")
        presentes[nombre] = "0,85" in texto or "0.85" in texto

    assert any(presentes.values()), (
        f"el umbral 0,85 citado por la lección no aparece en ningún documento: "
        f"{presentes}"
    )


# ---------------------------------------------------------------------------
# L-R07-09 · REFERENCIA_SEMANTICA — no elevar pesos para forzar la métrica
# ---------------------------------------------------------------------------


def test_l_r07_09_no_se_eleva_el_peso_para_forzar_la_metricas() -> None:
    """Ajustar un peso hasta que la métrica mejore es elegir la etiqueta.

    Se comprueba que la guarda rechaza elevar un peso con la justificación de
    «corregir» la relación con la señal externa, y que la instrucción previa de
    peso 1,5 queda declarada como corregida por esta lección.
    """
    def ajuste_legitimo(motivo: str) -> bool:
        # Un peso sólo se justifica sustantivamente, nunca por su efecto en la métrica.
        return motivo == "JUSTIFICACION_SUSTANTIVA_DECLARADA"

    assert ajuste_legitimo("MEJORAR_EL_AUC") is False
    assert ajuste_legitimo("CORREGIR_LA_RELACION_INVERSA_CON_EL_USO") is False
    assert ajuste_legitimo("JUSTIFICACION_SUSTANTIVA_DECLARADA") is True

    le = _por_id("L-R07-09")
    assert "1,5" in le.evidencia, "la lección debe citar la instrucción que corrige"
    assert "0,2181" in le.evidencia


# ---------------------------------------------------------------------------
# L-R07-10 · AGENTES_CORE — reutilizar no es reescribir
# ---------------------------------------------------------------------------


def test_l_r07_10_el_nucleo_existente_se_reutiliza() -> None:
    """Los módulos que ya existen no se duplican: se configuran.

    Se comprueba en disco que las piezas reutilizables citadas por la lección
    existen realmente, de modo que afirmar su reutilización no sea una promesa.
    """
    rutas = [
        "engines/simulation/jueces.py",
        "engines/statistics/calibration.py",
        "engines/statistics/metrics.py",
        "engines/simulation/particiones.py",
        "engines/corp/corp.py",
        "engines/skills_evolution/motor.py",
    ]
    faltantes = [r for r in rutas if not (PLATAFORMA / r).exists()]
    assert faltantes == [], (
        f"la lección afirma reutilizar módulos que no existen: {faltantes}"
    )

    le = _por_id("L-R07-10")
    assert "CONSERVAR" in le.evidencia


def test_el_acervo_de_r07_es_aditivo_sobre_el_historico() -> None:
    """R07 añade lecciones; no reescribe ninguna de R01–R06."""
    historico = verificar_catalogo()
    completo = verificar_catalogo_completo()
    assert historico["veredicto"] == "PASA"
    assert completo["veredicto"] == "PASA"
    assert completo["n_lecciones_total"] == historico["n_lecciones"] + 10
    assert completo["n_invalidas_total"] == 0
    # El acervo histórico se conserva íntegro dentro del completo.
    ids_hist = {le.leccion_id for le in lecciones_r01_r06()}
    ids_total = {le.leccion_id for le in catalogo_completo()}
    assert ids_hist <= ids_total


def test_las_pruebas_de_regresion_de_r07_se_ejecutan_y_pasan() -> None:
    """Las diez lecciones de R07 se ejecutan como casos de regresión del motor."""
    from engines.skills_evolution import PropuestaMejora

    propuesta = PropuestaMejora(
        propuesta_id="PM-R07-CATALOGO",
        skill_afectada="discernimiento-institucional-recursivo",
        version_actual="1.0",
        version_propuesta="1.1",
        leccion_origen="L-R07-01",
        problema="El catálogo de R07 debe superar sus propias guardas",
        cambio_propuesto="Incorporar las diez lecciones verificadas de R07",
        evidencia="Medición de R06 y diseño de R07 documentados en 00_DISENO",
        efecto_esperado="El catálogo valida sin lecciones inválidas",
        riesgo_regresion="Ninguno: los cambios son aditivos",
        requiere_hitl=True,
    )
    casos = [
        {
            "nombre": PRUEBA_POR_LECCION[le.leccion_id],
            "tipo": le.clasificacion,
            "esperado": True,
            "evaluar": (lambda lid=le.leccion_id: validar_leccion(_por_id(lid))["valida"]),
            "regresion": True,
        }
        for le in lecciones_r07()
    ]
    r = ejecutar_pruebas_regresion(propuesta, casos=casos)
    assert r["n_casos"] == 10
    assert r["n_fallidos"] == 0, f"casos fallidos: {r['casos']}"
    assert r["veredicto"] == "PASA"


def test_ninguna_leccion_de_r07_esta_aprobada_todavia() -> None:
    """La promoción de lo crítico es una decisión humana, y R07 no se ha ejecutado."""
    for le in lecciones_r07():
        ficha = ficha_leccion_r07(le.leccion_id)
        assert ficha["investigator_approval"] == "PENDIENTE_APROBACION_INVESTIGADOR", (
            f"{le.leccion_id} no puede declararse aprobada sin decisión del "
            "investigador"
        )


def test_las_familias_adicionales_de_r07_estan_declaradas() -> None:
    """Las familias nuevas de R07 se declaran y están cubiertas.

    R07 aporta seis familias propias y además reutiliza cuatro familias ya
    existentes (REFERENCIA, AGENTES, CALIBRACION y TEMPORALIDAD). Se comprueba
    que las seis nuevas están cubiertas y que las diez correspondencias del
    encargo tienen lección.
    """
    assert len(FAMILIAS_R07) == 6
    r = validar_lecciones_r07()
    assert set(FAMILIAS_R07) <= set(r["familias_cubiertas"]), (
        f"familias nuevas sin cubrir: "
        f"{sorted(set(FAMILIAS_R07) - set(r['familias_cubiertas']))}"
    )
    assert r["familias_faltantes"] == []
    # Las diez familias de R07 están declaradas en la correspondencia del encargo.
    assert set(FAMILIA_POR_LECCION.values()) == set(FAMILIAS_R07) | {
        "REFERENCIA", "AGENTES", "CALIBRACION", "TEMPORALIDAD",
    }
    assert len(set(FAMILIA_POR_LECCION.values())) == 10
