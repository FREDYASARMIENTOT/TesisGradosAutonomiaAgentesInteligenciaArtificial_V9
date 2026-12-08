"""Pruebas de los controles adversariales.

Principio de estas pruebas: **no basta con verificar que un caso bueno pasa**.
Para cada control se incluye un caso positivo de fallo que demuestra que el
control efectivamente lo detecta. Un control que nunca falla no es un control:
es un adorno.
"""

from __future__ import annotations

import math
import random

import pytest

from engines.adversarial.controls import (
    UMBRALES_PROTOCOLO,
    consolidar_informe,
    entropia,
    evaluar_circularidad,
    evaluar_decidibilidad,
    evaluar_degeneracion,
    informacion_mutua,
    informacion_mutua_condicional,
    informacion_mutua_condicional_corregida,
    informacion_mutua_normalizada,
    permutacion_etiquetas,
)


# ===========================================================================
# Teoría de la información
# ===========================================================================


class TestTeoriaInformacion:
    def test_entropia_de_distribucion_uniforme(self):
        # 4 valores equiprobables = 2 bits exactos.
        assert entropia(["a", "b", "c", "d"] * 25) == pytest.approx(2.0, abs=1e-9)

    def test_entropia_de_valor_unico_es_cero(self):
        assert entropia(["x"] * 50) == 0.0

    def test_entropia_de_lista_vacia(self):
        assert entropia([]) == 0.0

    def test_informacion_mutua_de_variables_independientes(self):
        rng = random.Random(7)
        x = [rng.randrange(6) for _ in range(20000)]
        y = [rng.randrange(6) for _ in range(20000)]
        # Con 20.000 observaciones el sesgo residual es pequeño.
        assert informacion_mutua(x, y) < 0.01

    def test_informacion_mutua_de_variable_consigo_misma(self):
        x = ["a", "b", "c"] * 100
        assert informacion_mutua(x, x) == pytest.approx(entropia(x), abs=1e-9)

    def test_informacion_mutua_normalizada_de_identidad_es_uno(self):
        x = ["a", "b", "c", "d"] * 50
        assert informacion_mutua_normalizada(x, x) == pytest.approx(1.0, abs=1e-9)

    def test_informacion_mutua_normalizada_de_clase_constante_es_none(self):
        # Sin entropía en y, la normalización no está definida: debe devolver
        # None en lugar de inventar un valor.
        assert informacion_mutua_normalizada(["a", "b"], ["z", "z"]) is None

    def test_longitudes_distintas_lanzan_error(self):
        with pytest.raises(Exception):
            informacion_mutua(["a"], ["a", "b"])


class TestCorreccionDeSesgo:
    """El estimador directo de I(X;Y|Z) está sesgado al alza con muchos estratos.

    Estas pruebas documentan por qué existe la corrección: sin ella, el control
    de circularidad produciría falsos positivos sobre bancos válidos.
    """

    def test_datos_independientes_por_construccion_dan_casi_cero(self):
        rng = random.Random(20260103)
        n = 3000
        clases = [f"C{rng.randrange(5)}" for _ in range(n)]
        fenotipos = [f"F{rng.randrange(7)}" for _ in range(n)]
        evidencias = [f"E{rng.randrange(42)}" for _ in range(n)]
        r = informacion_mutua_condicional_corregida(
            clases, fenotipos, evidencias, n_replicas=120
        )
        # Independientes por construcción: el valor corregido debe ser ~0.
        assert r["corregido_bits"] < 0.05, (
            f"El estimador corregido debería ser ~0 y dio "
            f"{r['corregido_bits']}"
        )

    def test_el_estimador_crudo_si_esta_sesgado(self):
        """Demuestra que la corrección es necesaria, no cosmética."""
        rng = random.Random(11)
        n = 2000
        clases = [f"C{rng.randrange(5)}" for _ in range(n)]
        fenotipos = [f"F{rng.randrange(7)}" for _ in range(n)]
        evidencias = [f"E{rng.randrange(40)}" for _ in range(n)]
        crudo = informacion_mutua_condicional(clases, fenotipos, evidencias)
        corregido = informacion_mutua_condicional_corregida(
            clases, fenotipos, evidencias, n_replicas=120
        )["corregido_bits"]
        assert crudo > 0.1, "El estimador crudo debería mostrar sesgo apreciable"
        assert corregido < crudo / 2, (
            "La corrección debería reducir sustancialmente el sesgo"
        )

    def test_detecta_dependencia_real(self):
        """La corrección no debe cegar al control ante circularidad verdadera."""
        rng = random.Random(5)
        n = 2000
        fenotipos = [f"F{rng.randrange(7)}" for _ in range(n)]
        # La clase ES función del fenotipo: circularidad real.
        clases = [f"C{int(f[1:]) % 5}" for f in fenotipos]
        evidencias = [f"E{rng.randrange(40)}" for _ in range(n)]
        r = informacion_mutua_condicional_corregida(
            clases, fenotipos, evidencias, n_replicas=120
        )
        assert r["corregido_bits"] > 0.5, (
            "La dependencia real debe seguir siendo detectable tras la corrección"
        )


# ===========================================================================
# Decidibilidad
# ===========================================================================


class TestDecidibilidad:
    def test_banco_decidible_es_bloqueado(self):
        """Caso positivo: la firma determina la clase (precedente ADV-R03-03)."""
        n = 600
        firmas = [f"F{i % 150}" for i in range(n)]
        clases = [f"C{(i % 150) % 3}" for i in range(n)]
        r = evaluar_decidibilidad(firmas, clases)
        assert r.veredicto == "BLOQUEA"
        assert r.metricas["informacion_mutua_normalizada"] == pytest.approx(1.0)
        assert r.metricas["pureza_media_por_masa"] == pytest.approx(1.0)
        assert r.metricas["fraccion_pares_discordantes"] == pytest.approx(0.0)
        codigos = {h.codigo for h in r.hallazgos}
        assert any("informacion_mutua" in c for c in codigos)
        assert any("discordantes" in c for c in codigos)

    def test_banco_independiente_pasa(self):
        rng = random.Random(3)
        n = 3000
        firmas = [f"F{i % 300}" for i in range(n)]
        clases = [f"C{rng.randrange(3)}" for _ in range(n)]
        r = evaluar_decidibilidad(firmas, clases)
        assert r.veredicto == "PASA"
        assert r.metricas["informacion_mutua_normalizada"] < 0.60
        assert r.metricas["fraccion_pares_discordantes"] >= 0.30

    def test_clase_con_entropia_cero_es_hallazgo_critico(self):
        r = evaluar_decidibilidad(["F1"] * 50, ["C1"] * 50)
        assert r.veredicto == "BLOQUEA"
        assert any(h.codigo == "ADV-DEC-entropia-nula" for h in r.hallazgos)

    def test_banco_vacio_no_aplica(self):
        r = evaluar_decidibilidad([], [])
        assert r.veredicto == "NO_APLICA"

    def test_los_umbrales_aplicados_quedan_registrados(self):
        r = evaluar_decidibilidad(["F1", "F2"], ["C1", "C2"])
        umbrales = r.metricas["umbrales_aplicados"]
        assert umbrales["informacion_mutua_normalizada_max"] == 0.60
        assert umbrales["pureza_media_por_masa_max"] == 0.80
        assert umbrales["fraccion_pares_discordantes_min"] == 0.30


# ===========================================================================
# Circularidad
# ===========================================================================


class TestCircularidad:
    def test_dependencia_del_fenotipo_es_bloqueada(self):
        """Caso positivo: reproduce la circularidad medida en ADV2-R03-01."""
        rng = random.Random(1)
        n = 1500
        fenotipos = [f"P{i % 7}" for i in range(n)]
        clases = [f"C{(i % 7) % 3}" for i in range(n)]
        evidencias = [f"E{rng.randrange(0, 5)}" for _ in range(n)]
        r = evaluar_circularidad(clases, fenotipos, evidencias)
        assert r.veredicto == "BLOQUEA"
        assert r.metricas["I_clase_fenotipo_dado_evidencia_bits"] > 0.05

    def test_referencia_independiente_pasa(self):
        rng = random.Random(20260103)
        n = 3000
        clases = [f"C{rng.randrange(5)}" for _ in range(n)]
        fenotipos = [f"F{rng.randrange(7)}" for _ in range(n)]
        evidencias = [f"E{rng.randrange(42)}" for _ in range(n)]
        r = evaluar_circularidad(clases, fenotipos, evidencias)
        assert r.veredicto == "PASA", (
            f"No debería acusar circularidad a datos independientes; "
            f"corregido={r.metricas['I_clase_fenotipo_dado_evidencia_bits']}"
        )

    def test_reporta_crudo_y_corregido(self):
        """La decisión debe ser auditable: se exponen ambos valores."""
        rng = random.Random(4)
        n = 800
        r = evaluar_circularidad(
            [f"C{rng.randrange(3)}" for _ in range(n)],
            [f"F{rng.randrange(5)}" for _ in range(n)],
            [f"E{rng.randrange(20)}" for _ in range(n)],
        )
        assert "I_clase_fenotipo_dado_evidencia_bits_crudo" in r.metricas
        assert "sesgo_muestra_finita_bits" in r.metricas
        assert "n_estratos_evidencia" in r.metricas


# ===========================================================================
# Degeneración
# ===========================================================================


class TestDegeneracion:
    def test_auc_perfecto_genera_alerta(self):
        r = evaluar_degeneracion(auc=0.995)
        assert r.veredicto == "NO_CUMPLE"
        assert any(h.codigo == "ADV-DEG-01" for h in r.hallazgos)

    def test_ece_y_brier_sospechosos_generan_alerta(self):
        r = evaluar_degeneracion(ece=0.001, brier=0.01)
        codigos = {h.codigo for h in r.hallazgos}
        assert "ADV-DEG-02" in codigos
        assert "ADV-DEG-03" in codigos

    def test_umbral_degenerado_genera_alerta(self):
        r = evaluar_degeneracion(tasa_positivos_umbral=1.0)
        assert any(h.codigo == "ADV-DEG-05" for h in r.hallazgos)

    def test_probabilidades_degeneradas_generan_alerta(self):
        r = evaluar_degeneracion(valores_distintos_p_raw=8)
        assert any(h.codigo == "ADV-DEG-06" for h in r.hallazgos)

    def test_pav_invariante_genera_alerta(self):
        r = evaluar_degeneracion(pav_invariante=True)
        assert any(h.codigo == "ADV-DEG-07" for h in r.hallazgos)

    def test_metricas_sanas_no_generan_alerta(self):
        r = evaluar_degeneracion(
            auc=0.72, ece=0.08, brier=0.18, pureza_maxima=0.5,
            tasa_positivos_umbral=0.4, valores_distintos_p_raw=500,
        )
        assert r.veredicto == "PASA"
        assert r.hallazgos == []

    def test_las_alertas_no_modifican_los_datos(self):
        """Una alerta marca, no corrige: los valores de entrada no cambian."""
        r = evaluar_degeneracion(auc=0.99)
        assert r.metricas["auc"] == 0.99


# ===========================================================================
# Control negativo por permutación
# ===========================================================================


class TestPermutacion:
    def test_senal_real_supera_el_nulo(self):
        rng = random.Random(20260103)
        n = 400
        etiquetas, probs = [], []
        for _ in range(n):
            y = rng.randrange(2)
            etiquetas.append(y)
            probs.append(min(0.99, max(0.01, 0.25 + 0.5 * y + rng.gauss(0, 0.1))))
        r = permutacion_etiquetas(probs, etiquetas, n_replicas=200, semilla=1)
        assert r["supera_nulo"] is True
        assert r["auc_real"] > r["auc_nulo_p95"]

    def test_ruido_puro_no_supera_el_nulo(self):
        """Caso positivo inverso: sin señal, el AUC no debe superar el nulo."""
        rng = random.Random(99)
        n = 300
        etiquetas = [rng.randrange(2) for _ in range(n)]
        probs = [rng.random() for _ in range(n)]
        r = permutacion_etiquetas(probs, etiquetas, n_replicas=300, semilla=7)
        assert r["supera_nulo"] is False
        assert r["veredicto"] == "NO_CUMPLE"

    def test_usa_las_replicas_y_semilla_del_protocolo(self):
        r = permutacion_etiquetas([0.1, 0.9] * 50, [0, 1] * 50, n_replicas=150)
        assert r["replicas_solicitadas"] == 150
        assert r["semilla"] == int(UMBRALES_PROTOCOLO["semilla_permutacion"])


# ===========================================================================
# Informe consolidado
# ===========================================================================


class TestInformeConsolidado:
    def test_un_bloqueo_detiene_la_congelacion(self):
        n = 400
        malo = evaluar_decidibilidad(
            [f"F{i % 100}" for i in range(n)],
            [f"C{(i % 100) % 3}" for i in range(n)],
        )
        informe = consolidar_informe([malo])
        assert informe["veredicto"] == "BLOQUEA"
        assert informe["congelacion_permitida"] is False

    def test_todo_en_verde_permite_congelar(self):
        rng = random.Random(3)
        n = 3000
        bueno = evaluar_decidibilidad(
            [f"F{i % 300}" for i in range(n)],
            [f"C{rng.randrange(3)}" for _ in range(n)],
        )
        informe = consolidar_informe([bueno])
        assert informe["veredicto"] == "PASA"
        assert informe["congelacion_permitida"] is True

    def test_el_informe_incluye_contexto_y_resumen(self):
        informe = consolidar_informe(
            [evaluar_degeneracion(auc=0.5)], contexto={"experimento_id": "E1"}
        )
        assert informe["contexto"]["experimento_id"] == "E1"
        assert informe["resumen"]["n_controles"] == 1
