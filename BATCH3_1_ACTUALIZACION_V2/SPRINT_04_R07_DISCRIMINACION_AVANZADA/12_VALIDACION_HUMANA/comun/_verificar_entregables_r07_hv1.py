# -*- coding: utf-8 -*-
"""Verificacion independiente de los entregables R07-HV1.

No reutiliza el generador: relee los archivos escritos y los contrasta entre si,
contra el contrato del nucleo R07 y contra el catalogo de escenarios exigidos.

Uso:
    python _verificar_entregables_r07_hv1.py
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

from openpyxl import load_workbook

BASE = Path(__file__).resolve().parent
JSON_PATH = BASE / "BANCO_CASOS_VALIDACION_HUMANA_R07_HV1.json"
MD_PATH = BASE / "CASOS_CAPACITACION_SINTETICOS_R07_HV1.md"
XLSX_PATH = BASE / "PLANTILLA_CASOS_VALIDACION_HUMANA_R07.xlsx"
GRAN_PATH = BASE / "TABLA_CORRESPONDENCIA_GRANULARIDAD_R07_HV1.md"

MARCA = "CASO_SINTETICO_DE_CAPACITACION_NO_EVALUABLE"
CLAVES = {"creditos", "docentes", "capacidad", "sobrecupo", "inscritos",
          "horario", "aula", "tipo_actividad", "actividades"}
TEMPORALIDADES = {"PREVIA", "POSTERIOR"}
ESTADOS = {"POSITIVA", "NEGATIVA", "AUSENTE", "CONTRADICTORIA", "INSUFICIENTE", "POSTERIOR"}
POSTERIOR_ADMITE = {"POSTERIOR", "AUSENTE", "INSUFICIENTE"}
ESCENARIOS = [
    "REGISTRO_CON_INFORMACION_SUFICIENTE",
    "DATOS_FALTANTES",
    "GRUPO_REPETIDO_EN_VARIOS_BLOQUES",
    "CRUCE_DOCENTE_APARENTE_POR_DUPLICACION",
    "ASIGNATURA_COMPARTIDA",
    "ASIGNATURA_COMBINADA",
    "DEPENDENCIA_TEORIA_PRACTICA",
    "INCOMPATIBILIDAD_ACTIVIDAD_ESPACIO",
    "REGLA_DE_APERTURA_EN_CONFLICTO",
    "EVIDENCIA_POSTERIOR_NO_UTILIZABLE_PARA_DECISION_PREVIA",
    "ESTADO_DE_GRUPO_CONTRADICTORIO_ENTRE_CAMPOS",
    "CASO_QUE_DEBE_ESCALARSE_A_DECANATURA_O_HABITAT",
]

fallos: list[str] = []
ok: list[str] = []


def check(cond: bool, mensaje: str) -> None:
    (ok if cond else fallos).append(mensaje)


# ---------------------------------------------------------------- 1. existencia
for p in (JSON_PATH, MD_PATH, XLSX_PATH, GRAN_PATH):
    check(p.exists() and p.stat().st_size > 0, f"Existe y no esta vacio: {p.name}")

# ---------------------------------------------------------------- 2. JSON valido
try:
    banco = json.loads(JSON_PATH.read_text(encoding="utf-8"))
    ok.append("El JSON parsea con json.loads (sintaxis valida).")
except Exception as exc:  # pragma: no cover
    fallos.append(f"El JSON no parsea: {exc}")
    print("\n".join(fallos))
    sys.exit(1)

check(banco.get("protocolo") == "R07-HV1", "El protocolo declarado es R07-HV1.")
casos = banco["casos"]
check(len(casos) == 12, f"El banco tiene 12 casos (encontrados: {len(casos)}).")

# ---------------------------------------------------------------- 3. escenarios
escenarios_presentes = [c["escenario"] for c in casos]
check(sorted(escenarios_presentes) == sorted(ESCENARIOS),
      "Los 12 escenarios exigidos estan cubiertos, uno por caso, sin repetir.")

# ---------------------------------------------------------------- 4. campos exigidos
CAMPOS = ["id_caso", "marca", "escenario", "periodo", "evidencias",
          "regla_relacionada", "contradicciones", "datos_ausentes",
          "justificacion_inclusion"]
for c in casos:
    faltan = [f for f in CAMPOS if f not in c]
    check(not faltan, f"{c['id_caso']}: tiene los 9 campos exigidos" +
          (f" (faltan {faltan})" if faltan else "."))

# ---------------------------------------------------------------- 5. marca
check(all(c["marca"] == MARCA for c in casos),
      f"Los 12 casos llevan la marca {MARCA}.")
check(all(c.get("evaluable_cientificamente") is False for c in casos),
      "Los 12 casos declaran evaluable_cientificamente = false.")

# ---------------------------------------------------------------- 6. contrato R07
for c in casos:
    for e in c["evidencias"]:
        check(e["tipo"] in CLAVES, f"{c['id_caso']}: clave '{e['tipo']}' pertenece al nucleo R07.")
        check(e["temporalidad"] in TEMPORALIDADES,
              f"{c['id_caso']}: temporalidad '{e['temporalidad']}' valida.")
        check(e["estado"] in ESTADOS, f"{c['id_caso']}: estado '{e['estado']}' valido.")
        if e["temporalidad"] == "POSTERIOR":
            check(e["estado"] in POSTERIOR_ADMITE,
                  f"{c['id_caso']}: evidencia POSTERIOR '{e['tipo']}' con estado admisible.")
        check(bool(e.get("procedencia")), f"{c['id_caso']}: '{e['tipo']}' declara procedencia.")

# ---------------------------------------------------------------- 7. excel
wb = load_workbook(XLSX_PATH)
hojas = wb.sheetnames
for h in ("casos", "evidencias", "diccionario", "capacitacion_sintetica"):
    check(h in hojas, f"El Excel tiene la hoja '{h}'.")

ws_casos = wb["casos"]
enc_casos = [c.value for c in ws_casos[1]]
filas_casos = list(ws_casos.iter_rows(min_row=2, values_only=True))
check(len(filas_casos) == 12, f"Hoja 'casos' con 12 filas de datos (encontradas: {len(filas_casos)}).")

i_id = enc_casos.index("id_caso")
i_esc = enc_casos.index("escenario")
i_mar = enc_casos.index("marca")
ids_excel = [f[i_id] for f in filas_casos]
check(ids_excel == [c["id_caso"] for c in casos],
      "Los id_caso del Excel coinciden, en orden, con los del JSON.")
check([f[i_esc] for f in filas_casos] == escenarios_presentes,
      "Los escenario del Excel coinciden, en orden, con los del JSON.")
check(all(f[i_mar] == MARCA for f in filas_casos), "La marca aparece en las 12 filas del Excel.")

ws_ev = wb["evidencias"]
enc_ev = [c.value for c in ws_ev[1]]
filas_ev = list(ws_ev.iter_rows(min_row=2, values_only=True))
n_ev_json = sum(len(c["evidencias"]) for c in casos)
check(len(filas_ev) == n_ev_json,
      f"Hoja 'evidencias' con {n_ev_json} filas, igual al total del JSON ({len(filas_ev)}).")

i_caso_ev = enc_ev.index("id_caso")
i_tipo = enc_ev.index("tipo")
i_est = enc_ev.index("estado")
i_temp = enc_ev.index("temporalidad")
i_val = enc_ev.index("valor")
i_disp = enc_ev.index("disponible_al_decidir")

# Contraste evidencia por evidencia JSON <-> Excel, en orden.
idx = 0
coincide = True
for c in casos:
    for e in c["evidencias"]:
        f = filas_ev[idx]
        esperado_valor = "NO_DISPONIBLE" if e["valor"] is None else str(e["valor"])
        esperado_disp = "SI" if (e["temporalidad"] == "PREVIA" and e["estado"] != "AUSENTE") else "NO"
        if not (f[i_caso_ev] == c["id_caso"] and f[i_tipo] == e["tipo"]
                and f[i_est] == e["estado"] and f[i_temp] == e["temporalidad"]
                and f[i_val] == esperado_valor and f[i_disp] == esperado_disp):
            coincide = False
            fallos.append(f"Desacuerdo JSON/Excel en {c['id_caso']}/{e['tipo']}: "
                          f"excel=({f[i_caso_ev]},{f[i_tipo]},{f[i_est]},{f[i_temp]},{f[i_val]},{f[i_disp]})")
        idx += 1
check(coincide, "Cada evidencia del Excel coincide con la del JSON en caso, clave, estado, temporalidad, valor y disponibilidad.")

ws_dic = wb["diccionario"]
campos_dic = {r[0] for r in ws_dic.iter_rows(min_row=2, values_only=True)}
check({"id_caso", "marca", "tipo", "estado", "temporalidad"} <= campos_dic,
      "El diccionario documenta los campos estructurales del banco.")

ws_cap = wb["capacitacion_sintetica"]
filas_cap = list(ws_cap.iter_rows(min_row=2, values_only=True))
check(len(filas_cap) == 12, "La hoja 'capacitacion_sintetica' lista los 12 casos.")

# ---------------------------------------------------------------- 8. markdown
md = MD_PATH.read_text(encoding="utf-8")
for c in casos:
    check(c["id_caso"] in md, f"El Markdown incluye {c['id_caso']}.")
    check(c["escenario"] in md, f"El Markdown incluye el escenario de {c['id_caso']}.")
check(md.count(MARCA) >= 12, f"El Markdown repite la marca en los 12 casos (apariciones: {md.count(MARCA)}).")
# Se compara sobre el texto en minusculas a ambos lados: `.lower()` altera
# "R07" -> "r07" y volveria inalcanzable una aguja que conserve la mayuscula.
check("no son validación humana de r07" in md.lower(),
      "El Markdown declara, en su encabezado, que los casos no son validacion humana de R07.")
check("no son observaciones experimentales" in md.lower(),
      "El Markdown declara que los casos no son observaciones experimentales.")
check("puede reportarse como" in md.lower() and "validación humana de r07" in md.lower(),
      "El Markdown prohibe reportar respuestas sobre casos sinteticos como validacion humana.")
check("institucionalizable" in md or "institucionalizado" in md,
      "El Markdown distingue uso posterior de calidad previa.")

# ---------------------------------------------------------------- 9. granularidad
gran = GRAN_PATH.read_text(encoding="utf-8")
for tupla in ["(Periodo, Id. Asignatura, Grupo)",
              "(Plan, Programa, Código, Marca compartida, Marca combinada, Periodo)",
              "(Periodo, Código, Grupo, Actividad, Bloque, Sesión)"]:
    check(tupla in gran, f"La tabla de granularidad declara la tupla {tupla}.")
for nivel in ["fila", "asignatura", "grupo", "actividad", "bloque", "sesión"]:
    check(nivel in gran.lower(), f"La tabla de granularidad distingue el nivel '{nivel}'.")
check("Colisiones" in gran and "Límites" in gran,
      "La tabla de granularidad documenta colisiones y limites.")

# ---------------------------------------------------------------- 10. privacidad
PATRONES = {
    "correo": r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}",
    "documento": r"\b\d{7,11}\b",
    "tratamiento+nombre": r"\b(?:Sr|Sra|Srta|Dr|Dra|Ing)\.?\s+[A-ZÁÉÍÓÚÑ][a-záéíóúñ]+",
}
PROHIBIDOS = ["angelica", "rincon", "espitia", "fredy", "sarmiento", "julio",
              "moreno", "sandra", "guevara", "bojaca", "fabian", "urosario",
              "angélica", "rincón"]

texto_total = json.dumps(banco, ensure_ascii=False) + md + gran
for nombre, patron in PATRONES.items():
    hallados = re.findall(patron, texto_total)
    check(not hallados, f"Sin datos personales tipo '{nombre}' en los entregables." +
          (f" Hallados: {hallados[:5]}" if hallados else ""))

for palabra in PROHIBIDOS:
    check(palabra not in texto_total.lower(),
          f"Sin nombre propio real '{palabra}' en los entregables.")

# Los codigos de asignatura deben ser sinteticos: patron SYN-*.
codigos = set()
for c in casos:
    codigos.add(c["unidad_analitica"]["id_asignatura"])
    codigos.add(c["unidad_analitica"]["grupo"])
malos = [x for x in codigos if not x.startswith("SYN-")]
check(not malos, f"Todos los identificadores de asignatura y grupo son del espacio sintetico SYN-*." +
      (f" No conformes: {malos}" if malos else ""))

# Ningun codigo numerico real de 8 digitos tipo 11010003.
check(not re.search(r"\b11010003\b", texto_total),
      "No aparece el codigo real 11010003 citado en el anexo.")

# ---------------------------------------------------------------- 11. umbrales
u = banco["umbrales_en_conflicto"]
check("85" in u["relato_ECI_R15"] and "40" in u["relato_ECI_R16"]
      and u["observados_consolidado_2025_2"] == [16, 20, 24, 25]
      and "10" in u["relato_quinta_de_mutis_R19"],
      "Los cuatro umbrales en conflicto se conservan sin promediar ni jerarquizar.")
check("NO promedia" in u["nota"] or "NO promedia" in u["nota"].upper(),
      "El banco declara que no promedia los umbrales.")

# ---------------------------------------------------------------- 12. cifras
cif = banco["cifras_documentadas_del_consolidado_2025_2"]
esperadas = {
    "filas_con_codigo": 351, "combinaciones_codigo_grupo_actividad": 216,
    "grupos_repetidos_2_a_10_bloques": 38, "maximo_bloques": 10,
    "suma_ingenua_total_horas": 888, "suma_deduplicada_franja_horas": 573,
    "cupos_suma_por_fila": 6266, "cupos_por_grupo_actividad": 3871,
    "cruces_docente_ingenuos": 154, "cruces_docente_deduplicados": 5,
    "cruces_con_grupo_apagado_o_limitar": 2, "columnas_totales": 118,
    "columnas_vacias": 87, "tipo_docente_HC": 205, "tipo_docente_PL": 102,
    "tipo_docente_AG": 13, "tipo_docente_POSDOC": 1,
    "profesores_planta_distintos": 32, "profesores_hora_catedra_con_asignacion": 37,
    "filas_ofertadas_por_facultad_ciencias_naturales": 326,
    "filas_unidad_SERVICIOS_en_SOLICITADO": 22,
}
for k, v in esperadas.items():
    check(cif.get(k) == v, f"Cifra documentada exacta '{k}' = {v}.")

# ---------------------------------------------------------------- informe
print("=" * 74)
print("VERIFICACION INDEPENDIENTE DE ENTREGABLES R07-HV1")
print("=" * 74)
print(f"Comprobaciones superadas: {len(ok)}")
print(f"Comprobaciones fallidas : {len(fallos)}")
print("-" * 74)
for f in fallos:
    print(f"  FALLO: {f}")
if not fallos:
    print("  Sin fallos. Los entregables son validos y coherentes entre si.")
    print("-" * 74)
    print(f"  Casos                 : {len(casos)}")
    print(f"  Evidencias totales    : {n_ev_json}")
    print(f"  Escenarios cubiertos  : {len(set(escenarios_presentes))} de {len(ESCENARIOS)}")
    print(f"  Hojas del Excel       : {', '.join(hojas)}")
print("=" * 74)
sys.exit(1 if fallos else 0)
