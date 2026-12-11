"""AUDITORÍA R06 — ¿Deciden los roles ALEATORIAMENTE o usan la evidencia?

Hipótesis: los roles de R06 eligen su decisión con `rng.choice` sobre tablas de
probabilidad **fijas**, de modo que la evidencia sólo altera la tabla en unos
pocos casos. Si es cierto, la referencia es esencialmente aleatoria condicionada
a la evidencia, y NINGÚN modelo puede predecirla por encima del azar.

Prueba: se generan muchas simulaciones con semillas distintas y se mide cuánto
varía la decisión de un mismo rol para una unidad fija. Si la decisión cambia con
la semilla para la misma evidencia, el rol está decidiendo al azar.
"""

from __future__ import annotations

import sys
from collections import Counter
from pathlib import Path

import numpy as np

RAIZ = Path(__file__).resolve().parents[2]
PLAT = RAIZ / "PLATAFORMA_VALIDACION_EXPERIMENTAL_TESIS"
sys.path.insert(0, str(PLAT))

from app.services.oferta_reader import LectorOferta  # noqa: E402
from app.services.r06_adaptador_oferta import AdaptadorOfertaR06  # noqa: E402
from engines.simulation.simulador import SimuladorDecisionesHumanas  # noqa: E402

FUENTE = (RAIZ / "10_RefeConten" / "data 25-26" / "data 26"
          / "Oferta academica por 2026-1S.xlsx")


def main() -> int:
    lector = LectorOferta(FUENTE)
    adapt = AdaptadorOfertaR06(lector, periodo="2026-1S")

    # Se toman 30 unidades y se simulan con 40 semillas distintas.
    rng = np.random.default_rng(7)
    unidades = adapt.unidades()
    sel = [unidades[int(i)] for i in
           rng.choice(len(unidades), size=30, replace=False)]
    ctxs = [adapt.contexto_de_unidad(u) for u in sel]

    semillas = list(range(1, 41))
    print("=" * 74)
    print("VARIABILIDAD DE LA DECISIÓN ANTE LA SEMILLA (misma unidad, misma evidencia)")
    print("=" * 74)
    print("Si un rol usara la evidencia de forma determinista, su decisión no")
    print("cambiaría al cambiar la semilla. Si cambia, decide al azar.")
    print()

    for rol in ("COORDINADOR_ACADEMICO", "SECRETARIA_ACADEMICA",
                "REGISTRO_Y_CONTROL", "AUTORIDAD_COMPETENTE"):
        cambian = 0
        puras = 0
        for ctx in ctxs:
            decs = set()
            for s in semillas:
                sim = SimuladorDecisionesHumanas(semilla=s)
                t = sim.simular_unidad(ctx)
                d = t.decision_de(rol)
                if d is not None:
                    decs.add(d.decision)
            if len(decs) > 1:
                cambian += 1
            else:
                puras += 1
        print("  %-24s unidades cuya decisión CAMBIA con la semilla: %2d/%d"
              % (rol, cambian, len(ctxs)))
        print("  %-24s unidades con decisión ESTABLE:                %2d/%d"
              % ("", puras, len(ctxs)))

    # Distribución de la decisión de la autoridad entre semillas, agregada.
    print()
    print("=" * 74)
    print("ESTABILIDAD DE LA REFERENCIA ENTRE SEMILLAS")
    print("=" * 74)
    sim = SimuladorDecisionesHumanas(semilla=20260101)
    base = {t.id_unidad: t.decision_final for t in sim.simular(ctxs).trayectorias}
    for s in (20260202, 20260303, 7, 99):
        otro = {t.id_unidad: t.decision_final
                for t in SimuladorDecisionesHumanas(semilla=s).simular(ctxs).trayectorias}
        coinciden = sum(1 for u in base if base[u] == otro[u])
        # Cambios de etiqueta binaria
        pos = ("APROBAR", "APROBAR_CON_OBSERVACIONES")
        y1 = [1 if base[u] in pos else 0 for u in base]
        y2 = [1 if otro[u] in pos else 0 for u in otro]
        iguales_bin = sum(1 for a, b in zip(y1, y2) if a == b)
        print("  semilla %-9d categoría igual: %2d/%d | etiqueta binaria igual: %2d/%d"
              % (s, coinciden, len(base), iguales_bin, len(base)))

    print()
    print("=" * 74)
    print("TAMAÑO DE LA 'TABLA DE PROBABILIDAD' EFECTIVA DE LA AUTORIDAD")
    print("=" * 74)
    # Se cuentan las reglas distintas que la autoridad aplica y su frecuencia.
    reglas = Counter()
    for ctx in ctxs:
        sim = SimuladorDecisionesHumanas(semilla=20260101)
        t = sim.simular_unidad(ctx)
        d = t.decision_de("AUTORIDAD_COMPETENTE")
        for r in d.reglas_aplicadas:
            reglas[r] += 1
    print("  Reglas de la autoridad aplicadas sobre 30 unidades:")
    for r, n in reglas.most_common():
        print("    %-14s %2d" % (r, n))
    print()
    print("  Interpretación: cada regla fija una tabla de probabilidad CONSTANTE.")
    print("  Dentro de una misma regla, la decisión no depende de la evidencia:")
    print("  sólo del sorteo. Por eso ningún modelo puede predecirla.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
