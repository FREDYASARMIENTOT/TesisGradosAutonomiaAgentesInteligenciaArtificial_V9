"""Pruebas del control de fuga entre particiones.

La prueba central reproduce el modo de fallo **verificado** en el proyecto de
origen (``ADV-R03-02``): la disjunción de ``unidad_id`` es cero y, aun así, hay
contaminación masiva por una entidad compartida.
"""

from __future__ import annotations

import pytest

from engines.adversarial.leakage import (
    UnidadRelacionada,
    construir_componentes,
    construir_particiones,
    verificar_particiones_existentes,
)
from engines.statistics.contracts import ErrorDeContrato


def _unidades(n: int = 400, por_asignatura: int = 4) -> list[UnidadRelacionada]:
    """Cada asignatura agrupa varias unidades y tiene un docente."""
    return [
        UnidadRelacionada(
            unidad_id=f"u{i}",
            claves={
                "asignatura": f"A{i // por_asignatura}",
                "docente": f"D{(i // por_asignatura) % 25}",
            },
            categoria=f"C{i % 5}",
        )
        for i in range(n)
    ]


class TestComponentesConectados:
    def test_compartir_una_clave_une_las_unidades(self):
        unidades = [
            UnidadRelacionada("a", {"asignatura": "X"}),
            UnidadRelacionada("b", {"asignatura": "X"}),
            UnidadRelacionada("c", {"asignatura": "Y"}),
        ]
        comp = construir_componentes(unidades, claves_bloqueo=["asignatura"])
        assert len(comp) == 2
        tamanos = sorted(len(v) for v in comp.values())
        assert tamanos == [1, 2]

    def test_la_relacion_es_transitiva(self):
        """Si A comparte asignatura con B y B comparte docente con C, van juntas.

        Sin transitividad, la contaminación indirecta pasaría desapercibida.
        """
        unidades = [
            UnidadRelacionada("a", {"asignatura": "X", "docente": "P1"}),
            UnidadRelacionada("b", {"asignatura": "X", "docente": "P2"}),
            UnidadRelacionada("c", {"asignatura": "Y", "docente": "P2"}),
        ]
        comp = construir_componentes(unidades, claves_bloqueo=["asignatura", "docente"])
        assert len(comp) == 1
        assert len(next(iter(comp.values()))) == 3

    def test_sin_claves_de_bloqueo_falla_por_contrato(self):
        """Bloquear sólo por unidad_id es insuficiente: debe ser imposible."""
        with pytest.raises(ErrorDeContrato) as exc:
            construir_componentes(_unidades(10), claves_bloqueo=[])
        assert "unidad_id" in str(exc.value)


class TestConstruccionDeParticiones:
    def test_produce_cuatro_particiones_sin_fuga(self):
        r = construir_particiones(
            _unidades(400), claves_bloqueo=["asignatura", "docente"], semilla=1
        )
        assert r.metricas["n_unidades"] == 400
        assert set(r.metricas["por_particion"]) == {
            "TRAIN", "VALIDATION", "TEST", "TEST_CIEGO"
        }
        assert r.metricas["peor_contaminacion"]["fraccion_maxima"] == 0.0
        for clave in ("asignatura", "docente"):
            assert set(r.metricas["intersecciones"]["por_clave"][clave].values()) == {0}

    def test_ninguna_unidad_aparece_dos_veces(self):
        r = construir_particiones(_unidades(200), claves_bloqueo=["asignatura"])
        assert len(r.asignacion) == 200
        assert set(r.asignacion.values()) <= {
            "TRAIN", "VALIDATION", "TEST", "TEST_CIEGO"
        }

    def test_un_mismo_componente_no_se_reparte(self):
        """Todas las unidades de un componente deben caer en la misma partición."""
        r = construir_particiones(
            _unidades(200), claves_bloqueo=["asignatura", "docente"]
        )
        por_componente: dict[str, set[str]] = {}
        for uid, particion in r.asignacion.items():
            comp = r.mapa_componente[uid]
            por_componente.setdefault(comp, set()).add(particion)
        for comp, particiones in por_componente.items():
            assert len(particiones) == 1, (
                f"El componente {comp} se repartió entre {particiones}"
            )

    def test_es_reproducible_con_la_misma_semilla(self):
        u1, u2 = _unidades(200), _unidades(200)
        a = construir_particiones(u1, claves_bloqueo=["asignatura"], semilla=42)
        b = construir_particiones(u2, claves_bloqueo=["asignatura"], semilla=42)
        assert a.asignacion == b.asignacion

    def test_distingue_semillas_diferentes(self):
        u1, u2 = _unidades(200), _unidades(200)
        a = construir_particiones(u1, claves_bloqueo=["asignatura"], semilla=1)
        b = construir_particiones(u2, claves_bloqueo=["asignatura"], semilla=2)
        assert a.asignacion != b.asignacion

    def test_rechaza_unidades_duplicadas(self):
        unidades = [
            UnidadRelacionada("x", {"asignatura": "A"}),
            UnidadRelacionada("x", {"asignatura": "B"}),
        ]
        with pytest.raises(ErrorDeContrato):
            construir_particiones(unidades, claves_bloqueo=["asignatura"])

    def test_faltan_particiones_obligatorias(self):
        with pytest.raises(ErrorDeContrato):
            construir_particiones(
                _unidades(50), claves_bloqueo=["asignatura"],
                proporciones={"TRAIN": 0.8, "TEST": 0.2},
            )

    def test_componente_gigante_genera_advertencia(self):
        """Un componente que domina el banco hace inviable la partición."""
        unidades = [UnidadRelacionada(f"u{i}", {"asignatura": "UNICA"})
                    for i in range(100)]
        r = construir_particiones(unidades, claves_bloqueo=["asignatura"])
        codigos = {h["codigo"] for h in r.hallazgos}
        assert "ADV-FUGA-03" in codigos
        assert r.metricas.get("bloqueo_posiblemente_inviable") is True


class TestDeteccionDeFuga:
    """El corazón del control: reproducir y detectar el fallo de ADV-R03-02."""

    def test_detecta_fuga_por_asignatura_con_unidad_id_disjunto(self):
        unidades = _unidades(400, por_asignatura=4)
        # Partición por fila: cada asignatura se reparte entre particiones.
        mal = {
            u.unidad_id: ["TRAIN", "VALIDATION", "TEST", "TEST_CIEGO"][i % 4]
            for i, u in enumerate(unidades)
        }
        r = verificar_particiones_existentes(
            mal, unidades, claves_bloqueo=["asignatura", "docente"]
        )
        # Lo que hacía pasar el control en el proyecto de origen:
        assert set(r.metricas["intersecciones"]["por_unidad_id"].values()) == {0}
        # Lo que el control correcto sí detecta:
        assert r.veredicto == "BLOQUEA"
        assert r.bloquea_ejecucion is True
        assert r.metricas["peor_contaminacion"]["fraccion_maxima"] > 0.5
        assert r.metricas["peor_contaminacion"]["clave"] in ("asignatura", "docente")
        assert any(h["codigo"] == "ADV-FUGA-01" for h in r.hallazgos)

    def test_la_fraccion_de_contaminacion_no_excede_uno(self):
        """Regresión: un doble conteo producía fracciones del 200 %."""
        unidades = _unidades(400, por_asignatura=4)
        mal = {u.unidad_id: ["TRAIN", "TEST"][i % 2] for i, u in enumerate(unidades)}
        r = verificar_particiones_existentes(
            mal, unidades, claves_bloqueo=["asignatura"]
        )
        contaminacion = r.metricas["intersecciones"]["contaminacion_por_clave"]
        assert "asignatura" in contaminacion
        for detalle in contaminacion["asignatura"].values():
            for k, v in detalle.items():
                if k.startswith("fraccion_contaminada_"):
                    assert v is None or 0.0 <= v <= 1.0, f"{k} fuera de rango: {v}"

    def test_una_particion_correcta_pasa_la_verificacion(self):
        unidades = _unidades(400)
        construida = construir_particiones(
            unidades, claves_bloqueo=["asignatura", "docente"]
        )
        verificada = verificar_particiones_existentes(
            construida.asignacion, unidades,
            claves_bloqueo=["asignatura", "docente"],
        )
        assert verificada.veredicto == "PASA"
        assert verificada.metricas["peor_contaminacion"]["fraccion_maxima"] == 0.0

    def test_exige_que_todas_las_unidades_esten_asignadas(self):
        unidades = _unidades(50)
        with pytest.raises(ErrorDeContrato):
            verificar_particiones_existentes(
                {"u0": "TRAIN"}, unidades, claves_bloqueo=["asignatura"]
            )

    def test_rechaza_unidades_desconocidas(self):
        with pytest.raises(ErrorDeContrato):
            verificar_particiones_existentes(
                {"fantasma": "TRAIN"}, _unidades(10), claves_bloqueo=["asignatura"]
            )


class TestUmbralesDeTamano:
    def test_advierte_categorias_con_n_insuficiente_en_test(self):
        # 40 unidades y 20 categorías: ninguna alcanza n>=30 en TEST.
        unidades = [
            UnidadRelacionada(
                f"u{i}", {"asignatura": f"A{i}"}, categoria=f"C{i % 20}"
            )
            for i in range(40)
        ]
        r = construir_particiones(
            unidades, claves_bloqueo=["asignatura"], n_minimo_por_categoria=30
        )
        codigos = {h["codigo"] for h in r.hallazgos}
        assert "ADV-FUGA-02" in codigos
