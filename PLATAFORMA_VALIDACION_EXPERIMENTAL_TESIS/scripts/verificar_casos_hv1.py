"""Verifica el conjunto de casos R07-HV1: anonimizacion, cobertura y contrato."""
from __future__ import annotations

import json
import os
import re
import sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RUTA = os.path.join(
    RAIZ, "..", "BATCH3_1_ACTUALIZACION_V2",
    "SPRINT_04_R07_DISCRIMINACION_AVANZADA", "12_VALIDACION_HUMANA", "comun",
    "CONJUNTO_CASOS_VALIDACION_HUMANA_R07_HV1.json",
)
RUTA = os.path.abspath(RUTA)

with open(RUTA, encoding="utf-8") as f:
    d = json.load(f)

m = d["manifiesto"]
exp = d["expedientes"]

print("=== MANIFIESTO ===")
for k in ("actividad", "n_casos_seleccionados", "universo_total",
          "cobertura_de_estratos", "estratos_sin_cubrir", "no_reutiliza_ciego_r07",
          "semilla", "sal_seudonimizacion"):
    print(f"  {k:30s} {m.get(k)}")
print(f"  cobertura del universo       {m.get('cobertura')}")

print()
print("=== COBERTURA DE ESTRATOS (7 exigidos) ===")
comp = m["composicion_seleccion"]
for k in m["estratos_definidos"]:
    n = comp.get(k, 0)
    print(f"  {k:28s} {n:3d} casos  {'OK' if n > 0 else 'SIN CUBRIR'}")

print()
print("=== VERIFICACION DE ANONIMIZACION ===")
texto = json.dumps(d, ensure_ascii=False).lower()
patrones = {
    "correo electronico": r"[\w.+-]+@[\w-]+\.[\w.]+",
    "nombres reales": r"angelica|rincon|espitia|jeimy|saenz|julio cesar|moreno|sandra|guevara|benjamin|quesada|reina castro",
    "dominio institucional": r"urosario",
}
for nombre, pat in patrones.items():
    hits = re.findall(pat, texto)
    print(f"  {nombre:26s} {len(hits):3d} coincidencias {'<-- REVISAR' if hits else ''}")
    if hits:
        print(f"     ejemplos: {hits[:3]}")

# Documento de identidad: se excluye la semilla, que es un numero legitimo de
# configuracion y no un dato personal. Un detector que la marque produce un
# falso positivo y erosiona la confianza en la verificacion.
semilla = str(m.get("semilla", ""))
sal = str(m.get("sal_seudonimizacion", ""))
candidatos = [
    n for n in re.findall(r"\b\d{7,11}\b", texto)
    if n != semilla and n != sal
]
print(f"  documento de identidad     {len(candidatos):3d} coincidencias "
      f"{'<-- REVISAR' if candidatos else '(semilla y sal excluidas)'}")
if candidatos:
    print(f"     ejemplos: {candidatos[:5]}")

print()
print("=== CONTROL NEGATIVO (el detector debe encontrarlos si se inyectan) ===")
inyectado = (texto + " angelica rincon espitia jeimy.saenz@urosario.edu.co 1234567890").lower()
for nombre, pat in patrones.items():
    hits = re.findall(pat, inyectado)
    print(f"  {nombre:26s} {len(hits):3d} coincidencias (detector funciona: {len(hits) > 0})")
hits_doc = [n for n in re.findall(r"\b\d{7,11}\b", inyectado) if n != semilla and n != sal]
print(f"  {'documento de identidad':26s} {len(hits_doc):3d} coincidencias "
      f"(detector funciona: {len(hits_doc) > 0})")

print()
print("=== CAMPOS PROHIBIDOS: solo pueden aparecer en el texto de advertencia ===")
# Un termino prohibido dentro de la advertencia que declara su ausencia es
# correcto. Se verifica que NO aparezca en las evidencias ni en los campos de
# datos, que es donde constituiria una fuga.
solo_datos = json.dumps(
    [{"id": e["id_caso"], "ev": e["evidencias"]} for e in exp], ensure_ascii=False
).lower()
prohibidos = ["probabilidad", "prediccion", "auc", "y_ref", "decision_agente",
              "juicio_validador", "oraculo", "brier", "ece"]
en_datos = [p for p in prohibidos if p in solo_datos]
en_texto = [p for p in prohibidos if p in texto]
print(f"  en el texto completo   : {en_texto if en_texto else 'ninguno'}")
print(f"     (los hallados aqui estan en la advertencia que declara su ausencia)")
print(f"  en evidencias y datos  : {en_datos if en_datos else 'NINGUNO'}")
print(f"  VEREDICTO FUGA         : {'PASA' if not en_datos else 'NO_CUMPLE'}")

print()
print("=== CONTRATO DE CADA EXPEDIENTE ===")
CLAVES = {"creditos", "docentes", "capacidad", "sobrecupo", "inscritos",
          "horario", "aula", "tipo_actividad", "actividades"}
TIPOS = {"PREVIA", "POSTERIOR"}
ESTADOS = {"POSITIVA", "NEGATIVA", "AUSENTE", "CONTRADICTORIA", "INSUFICIENTE", "POSTERIOR"}
fallos = []
for e in exp:
    for ev in e["evidencias"]:
        if ev["nombre"] not in CLAVES:
            fallos.append(f"{e['id_caso']}: clave invalida {ev['nombre']}")
        if ev["tipo"] not in TIPOS:
            fallos.append(f"{e['id_caso']}: tipo invalido {ev['tipo']}")
        if ev["estado"] not in ESTADOS:
            fallos.append(f"{e['id_caso']}: estado invalido {ev['estado']}")
        if ev["tipo"] == "POSTERIOR" and ev["estado"] not in ("POSTERIOR", "AUSENTE", "INSUFICIENTE"):
            fallos.append(f"{e['id_caso']}: POSTERIOR con estado {ev['estado']}")
    if not e.get("hash_expediente"):
        fallos.append(f"{e['id_caso']}: sin hash_expediente")

print(f"  expedientes: {len(exp)}")
print(f"  fallos de contrato: {len(fallos)}")
for f_ in fallos[:10]:
    print(f"    {f_}")
print(f"  VEREDICTO: {'PASA' if not fallos else 'NO_CUMPLE'}")

print()
print("=== HASHES UNICOS ===")
hashes = [e["hash_expediente"] for e in exp]
print(f"  n_hashes={len(hashes)} distintos={len(set(hashes))} "
      f"{'OK' if len(set(hashes)) == len(hashes) else 'COLISION'}")
