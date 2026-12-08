# -*- coding: utf-8 -*-
"""
rutas_rt01.py — Resolución de rutas del reintento R04.

Soporta `RT01_RAIZ_OVERRIDE` para que las pruebas mutantes puedan ejecutarse
contra un árbol mutado sin tocar el árbol real.
"""
from __future__ import annotations

import os
from pathlib import Path

_RAIZ = Path(__file__).resolve().parent.parent
RT = Path(os.environ.get("RT01_RAIZ_OVERRIDE", str(_RAIZ))).resolve()

V9 = Path(r"D:\Proyectos\TesisGradosAutonomiaAgentesInteligenciaArtificial_V9")
V8 = Path(r"D:\Proyectos\TesisGradosAutonomiaAgentesInteligenciaArtificial_V8")

# La carpeta de referencia se renombró de `RefeConten` a `10_RefeConten` durante
# el trabajo. Se resuelve por CANDIDATOS y se verifica el SHA-256 antes de usar,
# de modo que un cambio de nombre no rompe el pipeline ni permite usar un archivo
# equivocado.
_CANDIDATOS_FUENTE = [
    V8 / "10_RefeConten" / "data 25-26" / "data 26" / "Oferta academica por 2026-1S.xlsx",
    V8 / "RefeConten" / "data 25-26" / "data 26" / "Oferta academica por 2026-1S.xlsx",
]
SHA256_FUENTE = "47d76e679735f7e3c2e0b7470a3ea5e1eb4a4b61600ed8490800f6268846e1b0"


def _resolver_fuente() -> Path:
    import hashlib
    for c in _CANDIDATOS_FUENTE:
        if not c.exists():
            continue
        h = hashlib.sha256()
        with open(c, "rb") as f:
            for b in iter(lambda: f.read(1 << 20), b""):
                h.update(b)
        if h.hexdigest() == SHA256_FUENTE:
            return c
    # Ningún candidato verifica: se devuelve el primero existente para que el
    # verificador de fuente produzca el error explícito con su hash real.
    for c in _CANDIDATOS_FUENTE:
        if c.exists():
            return c
    return _CANDIDATOS_FUENTE[0]


FUENTE = _resolver_fuente()
R04_ANTERIOR = V8 / "BATCH3_1_ACTUALIZACION_V2" / "SPRINT_03_SIMULACION_CORP_2026-1S_R04"
BOVEDA = V9 / "_BOVEDA_R04_REINTENTO01"

D00 = RT / "00_DIAGNOSTICO"
D01 = RT / "01_FUENTE_SEUDONIMIZADA"
D02 = RT / "02_ESCENARIOS_SINTETICOS"
D03 = RT / "03_ACTORES_SIMULADOS"
D04 = RT / "04_WORKFLOWS"
D05 = RT / "05_EJECUCIONES"
D06 = RT / "06_ESTADISTICA"
D07 = RT / "07_FIGURAS"
D08 = RT / "08_PRUEBAS"
D09 = RT / "09_AUDITORIA_ADVERSARIAL"
D10 = RT / "10_INFORMES"
D11 = RT / "11_TESIS"
REG = RT / "08_REGISTROS"
SCRIPTS = RT / "scripts"
TESTS = RT / "tests"

SEMILLA = 20260104
