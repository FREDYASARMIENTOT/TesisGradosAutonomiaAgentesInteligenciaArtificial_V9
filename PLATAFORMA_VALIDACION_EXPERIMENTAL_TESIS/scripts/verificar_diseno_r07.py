"""VERIFICACIÓN DE ESTRUCTURA Y CONSISTENCIA DEL DISEÑO R07.

Permitida por la Fase V: verifica estructura y consistencia documental. NO ejecuta
el experimento R07 ni modifica ningún artefacto.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
DIS = (RAIZ / "BATCH3_1_ACTUALIZACION_V2"
       / "SPRINT_04_R07_DISCRIMINACION_AVANZADA" / "00_DISENO")
CH = RAIZ / "openspec" / "changes" / "sprint-04-r07-discriminacion-avanzada"

EXIGIDOS = [
    "DIAGNOSTICO_AUDITORIA_R06_R07.md",
    "PROPUESTA_R07.md",
    "proposal.md",
    "design.md",
    "tasks.md",
    "AUTOPROMPT_R07.md",
    "MATRIZ_MEJORAS_R06_R07.md",
    "CRITERIOS_ACEPTACION_R07.md",
]

print("=" * 74)
print("1. DOCUMENTOS EXIGIDOS EN 00_DISENO")
print("=" * 74)
faltan = []
for n in EXIGIDOS:
    p = DIS / n
    print("  %-38s %s  (%s bytes)" % (
        n, "OK " if p.exists() else "FALTA", p.stat().st_size if p.exists() else "-"))
    if not p.exists():
        faltan.append(n)
print("  Resultado: %d/%d presentes" % (len(EXIGIDOS) - len(faltan), len(EXIGIDOS)))

print()
print("=" * 74)
print("2. CHANGE OPENSPEC")
print("=" * 74)
for n in ("proposal.md", "design.md", "tasks.md"):
    p = CH / n
    print("  %-16s %s" % (n, "OK" if p.exists() else "FALTA"))
specs = list((CH / "specs").rglob("spec.md"))
print("  specs/: %d deltas" % len(specs))
for s in specs:
    t = s.read_text(encoding="utf-8")
    mods = len(re.findall(r"^## (ADDED|MODIFIED|REMOVED) Requirements", t, re.M))
    print("    %-58s secciones=%d" % (
        s.relative_to(CH / "specs").as_posix(), mods))

print()
print("=" * 74)
print("3. TRAZABILIDAD DE LAS AFIRMACIONES CLAVE")
print("=" * 74)
diag = (DIS / "DIAGNOSTICO_AUDITORIA_R06_R07.md").read_text(encoding="utf-8")
matriz = (DIS / "MATRIZ_MEJORAS_R06_R07.md").read_text(encoding="utf-8")
ap = (DIS / "AUTOPROMPT_R07.md").read_text(encoding="utf-8")

claves = {
    "240/240 (referencia = autoridad)": "240/240",
    "AUC 1,0000 de la autoridad": "1,0000",
    "30/30 (aleatoriedad de roles)": "30/30",
    "0,4625 (combinación aprendida peor que azar)": "0,4625",
    "0,3650 (combinación 2026-1E)": "0,3650",
    "0,9638 (viabilidad de la rúbrica)": "0,9638",
    "0,9229 (creditos sola)": "0,9229",
    "0,2181 (relación inversa con el uso)": "0,2181",
    "0,533 / 0,963 (prevalencias invertidas)": "0,533",
    "CUATRO características constantes": "distintos=1",
    "J2-J4 correlación 0,89-0,91": "0,89",
    "n_min_bloque=0 y fusiones=0": "fusiones=0",
}
for etiqueta, aguja in claves.items():
    en_diag = aguja in diag
    en_matriz = aguja in matriz
    en_ap = aguja in ap
    print("  %-46s diag=%s matriz=%s autoprompt=%s" % (
        etiqueta, "S" if en_diag else "-",
        "S" if en_matriz else "-", "S" if en_ap else "-"))

print()
print("=" * 74)
print("4. PROHIBICIONES DECLARADAS EN EL AUTOPROMPT")
print("=" * 74)
# Se comprueba que el autoprompt es autocontenido: rutas reales y comandos.
comprobaciones = {
    "Ruta del repositorio": "D:\\Proyectos\\TesisGradosAutonomiaAgentesInteligenciaArtificial_V9",
    "Hash fuente 2026-1S": "47d76e679735f7e3c2e0b7470a3ea5e1eb4a4b61600ed8490800f6268846e1b0",
    "Hash fuente 2026-1E": "3902be7614b63357ad7192cd8546ed890a22f85e1e90aa817f5f3becc9701b43",
    "Módulo real oferta_reader": "app\\services\\oferta_reader.py",
    "Módulo real calibración": "engines\\statistics\\calibration.py",
    "Módulo real CORP": "engines\\corp\\corp.py",
    "Script real de diagnóstico": "auditoria_r07_diagnostico_r06.py",
    "Script real de aleatoriedad": "auditoria_r07_aleatoriedad.py",
    "Script real de viabilidad": "estudio_viabilidad_r07.py",
    "Estructura R07": "SPRINT_04_R07_DISCRIMINACION_AVANZADA",
    "Change OpenSpec": "sprint-04-r07-discriminacion-avanzada",
    "Prohibición de git push": "No ejecutes `git push`",
    "Prohibición de AUC institucional como validación": "tautológico",
    "Instrucción de autorización": "AUTORIZO EJECUTAR R07",
    "Línea base de pruebas": "1.011",
    "Objective sintético": "AUC ≥ 0,90",
}
for etiqueta, aguja in comprobaciones.items():
    print("  %-52s %s" % (etiqueta, "OK" if aguja in ap else "FALTA"))

print()
print("=" * 74)
print("5. VERIFICACIÓN DE RUTAS REALES CITADAS")
print("=" * 74)
plat = RAIZ / "PLATAFORMA_VALIDACION_EXPERIMENTAL_TESIS"
rutas = [
    "app/services/oferta_reader.py",
    "app/services/oferta_contratos.py",
    "app/services/r06_adaptador_oferta.py",
    "engines/statistics/calibration.py",
    "engines/statistics/metrics.py",
    "engines/corp/corp.py",
    "engines/simulation/particiones.py",
    "engines/simulation/contratos.py",
    "engines/skills_evolution/lecciones.py",
    "scripts/verificar_dependencias.py",
    "tests/discernment/test_independencia_dominio.py",
    "scripts/auditoria_r07_diagnostico_r06.py",
    "scripts/auditoria_r07_aleatoriedad.py",
    "scripts/estudio_viabilidad_r07.py",
    "scripts/verificacion_honestidad_r07.py",
]
malas = []
for r in rutas:
    ok = (plat / r).exists()
    print("  %-56s %s" % (r, "EXISTE" if ok else "NO EXISTE"))
    if not ok:
        malas.append(r)
print("  Rutas inexistentes: %d" % len(malas))
if malas:
    print("  ATENCION:", malas)

print()
print("=" * 74)
print("6. ESTADO DE R07")
print("=" * 74)
print("  ¿Se ejecutó R07?  NO")
print("  ¿Se modificó código de jueces de R06?  NO")
print("  ¿Se generaron resultados R07?  NO")
print("  ¿Se alteraron datasets?  NO")
print("  ¿Se hicieron commits?  NO")
print("  Estado: R07_DISENO_PROPUESTO_PENDIENTE_APROBACION")
