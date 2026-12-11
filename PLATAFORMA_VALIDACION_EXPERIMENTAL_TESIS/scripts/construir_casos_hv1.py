"""Construye el conjunto de casos para la validación humana R07-HV1.

Selecciona unidades reales del universo 2026-1S/1E, las anonimiza y las
estratifica para cubrir los siete tipos de caso exigidos por el protocolo.

Reglas que este script respeta
------------------------------

1. **No reutiliza el ciego de R07.** Su acta ya fue consumida una sola vez. Se
   construye un conjunto nuevo con identificador `CASO_HV-###`.
2. **No expone datos personales.** Los identificadores de asignatura y grupo se
   sustituyen por seudónimos. No se incluye nombre de asignatura.
3. **No muestra predicciones.** El expediente no contiene ninguna salida del
   sistema.
4. **Selección reproducible** con semilla fija y estratos declarados.
5. **Declara lo que no pudo cubrir.**
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import random
import sys
from datetime import datetime, timezone
from typing import Any

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RAIZ)

from app.services.oferta_reader import LectorOferta, localizar_fuentes  # noqa: E402
from app.services.r07_adaptador import adaptar_unidad  # noqa: E402
from engines.r07.oraculo import construir_referencia_r07  # noqa: E402

SEMILLA = 20260707
N_CASOS = 15

#: Estratos exigidos por el protocolo de recolección.
ESTRATOS = {
    "E1_EVIDENCIA_SUFICIENTE": "Evidencia previa suficiente, sin contradicción",
    "E2_EVIDENCIA_AUSENTE": "Faltan campos clave; la ausencia no es incumplimiento",
    "E3_CONTRADICCION": "Presenta contradicción de sobrecupo",
    "E4_EVIDENCIA_POSTERIOR": "Solo se puede juzgar con evidencia posterior",
    "E5_NECESITA_REVISION": "La referencia lo declara no coherente por dimensión esencial",
    "E6_BLOQUE_ACTIVIDAD": "Particularidad de grupo o actividad (varias filas)",
    "E7_AMBIGUEDAD_IDENTIDAD": "La fuente no informa plan ni marcas de compartida/combinada",
}

#: Mapeo de estatus para las reglas que se citan en el expediente.
ESTATUS_REGLA = {
    "RUB-C1-001": "[D] Documentada en la fuente",
    "RUB-C1-002": "[D] Documentada en la fuente",
    "RUB-C1-003": "[D] Documentada en la fuente",
    "RUB-C2-001": "[D] Documentada en la fuente",
    "RUB-C2-002": "[D] Documentada en la fuente",
    "RUB-C2-003": "[R] Relatada en sesión",
    "RUB-C2-004": "[R] Relatada en sesión",
}

#: Umbrales en conflicto, presentados SIN elegir uno como vigente.
UMBRALES_EN_CONFLICTO = [
    {"valor": "mas de 10 estudiantes", "fuente": "Sesion Quinta de Mutis, R-19",
     "estatus": "[R] relatado"},
    {"valor": "85 % del cupo historico", "fuente": "Sesion ECI, R-15",
     "estatus": "[R] relatado"},
    {"valor": "40 % para cancelacion", "fuente": "Sesion ECI, R-16",
     "estatus": "[R] relatado"},
    {"valor": "16, 20, 24, 25 segun el caso", "fuente": "Consolidado 2025-2",
     "estatus": "[D] documentado"},
]


def _seudonimo(prefijo: str, valor: str, sal: str) -> str:
    """Seudónimo estable y no reversible sin la sal."""
    h = hashlib.sha256(f"{sal}|{prefijo}|{valor}".encode("utf-8")).hexdigest()[:8]
    return f"{prefijo}-{h.upper()}"


def recoger_universo(periodo: str) -> list[dict[str, Any]]:
    """Lee el universo real y construye la ficha anonimizada de cada unidad."""
    fuentes = localizar_fuentes()["encontradas"]
    marca = "1E" if "1E" in periodo.upper() else "1S"
    ruta = next(v for k, v in fuentes.items() if marca in k.upper())
    lector = LectorOferta(ruta)

    unidades = []
    for uid in sorted(lector.unidades()):
        campos = lector.campos_de_unidad(uid)
        if not campos.get("disponible"):
            continue
        _, evs = adaptar_unidad(
            uid, campos,
            periodo=campos.get("periodo") or periodo,
            id_asignatura=campos.get("id_asignatura") or "",
            grupo=campos.get("grupo") or "",
        )
        ref = construir_referencia_r07(evs, unidad_id=uid)
        unidades.append({
            "uid": uid,
            "campos": campos,
            "evidencias": [
                {"nombre": e.nombre, "tipo": e.tipo, "estado": e.estado,
                 "valor": e.valor, "constructo": e.constructo,
                 "regla": e.regla_relacionada}
                for e in evs
            ],
            "referencia": {
                "binario": ref.valor_binario,
                "categoria": ref.categoria,
                "puntuacion": round(ref.puntuacion, 4),
                "incertidumbre": round(ref.incertidumbre, 4),
                "reglas": list(ref.reglas_aplicadas),
            },
        })
    return unidades


def rasgos_del_caso(u: dict[str, Any]) -> set[str]:
    """Determina TODOS los rasgos que un caso presenta, no uno solo.

    Corrige un defecto de la primera version: clasificaba cada unidad en un
    estrato **excluyente** mediante una cadena de `return`. Eso hacia que E5
    fuese inalcanzable (todo caso suyo caia antes en E2), que E4 nunca se
    asignara, y que E1 quedara absorbido por E6 y E7.

    Un caso real presenta varios rasgos a la vez. El conjunto de casos debe
    cubrir los siete tipos, y para eso la clasificacion debe ser **acumulativa**.
    """
    c = u["campos"]
    r: set[str] = set()

    ev = {e["nombre"]: e for e in u["evidencias"]}
    creditos = c.get("creditos") or 0
    docentes = c.get("n_docentes_distintos") or 0

    # E1 · evidencia suficiente: los dos campos esenciales presentes y sin
    # contradiccion. Es el caso "limpio" que sirve de referencia.
    if creditos > 0 and docentes > 0 and not c.get("inscritos_superan_capacidad"):
        r.add("E1_EVIDENCIA_SUFICIENTE")

    # E2 · evidencia ausente: falta al menos un campo esencial. La ausencia NO
    # se interpreta como incumplimiento.
    if creditos <= 0 or docentes <= 0:
        r.add("E2_EVIDENCIA_AUSENTE")

    # E3 · contradiccion de sobrecupo (raro: 3 casos en el universo)
    if c.get("inscritos_superan_capacidad"):
        r.add("E3_CONTRADICCION")

    # E4 · evidencia posterior: la unidad solo puede juzgarse si se admite
    # `inscritos`, que es POSTERIOR. Se marca cuando hay inscritos informados.
    if (c.get("inscritos_informados") or 0) > 0:
        r.add("E4_EVIDENCIA_POSTERIOR")

    # E5 · requiere revision: la referencia la declara no coherente. Se evalua
    # de forma INDEPENDIENTE de E2 (antes era inalcanzable).
    if "NO_COHERENTE" in u["referencia"]["categoria"]:
        r.add("E5_NECESITA_REVISION")

    # E6 · particularidad de bloque: el grupo aparece en varias filas.
    if (c.get("n_filas") or 0) > 1:
        r.add("E6_BLOQUE_ACTIVIDAD")

    # E7 · ambiguedad de identidad: la fuente no informa plan ni marcas.
    if not c.get("plan") and not c.get("id_plan"):
        r.add("E7_AMBIGUEDAD_IDENTIDAD")

    # Toda unidad debe pertenecer al menos a un estrato.
    if not r:
        r.add("E1_EVIDENCIA_SUFICIENTE")
    return r


def clasificar_estrato(u: dict[str, Any]) -> str:
    """Estrato principal de una unidad, para el manifiesto.

    Se conserva por compatibilidad, pero la seleccion usa `rasgos_del_caso`,
    que es acumulativo. El orden aqui solo decide la etiqueta dominante.
    """
    rasgos = rasgos_del_caso(u)
    for k in (
        "E3_CONTRADICCION",
        "E5_NECESITA_REVISION",
        "E2_EVIDENCIA_AUSENTE",
        "E6_BLOQUE_ACTIVIDAD",
        "E4_EVIDENCIA_POSTERIOR",
        "E1_EVIDENCIA_SUFICIENTE",
        "E7_AMBIGUEDAD_IDENTIDAD",
    ):
        if k in rasgos:
            return k
    return "E1_EVIDENCIA_SUFICIENTE"


def construir_expediente(
    u: dict[str, Any], idx: int, sal: str, periodo: str, estrato: str
) -> dict[str, Any]:
    """Construye el expediente anonimizado de un caso.

    El expediente NO contiene: predicción, probabilidad, AUC, juicio de otro
    validador ni decisión simulada de un agente.
    """
    c = u["campos"]
    id_caso = f"CASO_HV-{idx:03d}"

    evidencias_exp = []
    for e in u["evidencias"]:
        evidencias_exp.append({
            "nombre": e["nombre"],
            "tipo": e["tipo"],
            "estado": e["estado"],
            "valor": e["valor"],
            "constructo": e["constructo"],
            "regla_relacionada": e["regla"],
            "estatus_regla": ESTATUS_REGLA.get(e["regla"] or "", "[?] Por confirmar"),
            "disponible_al_decidir": e["tipo"] == "PREVIA",
        })

    ausentes = [e["nombre"] for e in u["evidencias"] if e["estado"] == "AUSENTE"]
    contradictorias = [
        "sobrecupo: inscritos superan la capacidad declarada"
    ] if c.get("inscritos_superan_capacidad") else []

    exp = {
        "id_caso": id_caso,
        "marca": "CASO_PARA_VALIDACION_HUMANA",
        "estrato": estrato,
        "estrato_descripcion": ESTRATOS[estrato],
        "periodo": periodo,
        "ambito_funcional": "COORDINACION_DE_PROGRAMA",
        "programa_seudonimo": _seudonimo("PROG", str(c.get("nombre_departamento") or "ND"), sal),
        "asignatura_seudonima": _seudonimo("ASIG", str(c.get("id_asignatura") or "ND"), sal),
        "grupo_seudonimo": _seudonimo("GR", str(c.get("grupo") or "ND"), sal),
        "actividad_seudonima": _seudonimo("ACT", str(c.get("id_actividad") or "ND"), sal),
        "n_filas_de_la_unidad": c.get("n_filas"),
        "evidencias": evidencias_exp,
        "reglas_aplicables": sorted({e["regla"] for e in u["evidencias"] if e["regla"]}),
        "umbrales_en_conflicto": UMBRALES_EN_CONFLICTO,
        "contradicciones": contradictorias,
        "datos_ausentes": ausentes,
        "ambiguedad_identidad": (
            "La fuente no informa plan, marca de compartida ni marca de combinada."
            if not c.get("plan") and not c.get("id_plan") else None
        ),
        "justificacion_inclusion": (
            f"Seleccionado por representar el estrato {estrato}: "
            f"{ESTRATOS[estrato]}."
        ),
        "advertencia": (
            "Expediente anonimizado para validacion humana experta. NO contiene "
            "predicciones del sistema, probabilidades ni metricas. La respuesta "
            "del validador es Y_HUMAN_EXPERT, no Y_REAL."
        ),
    }
    exp["hash_expediente"] = hashlib.sha256(
        json.dumps(exp, sort_keys=True, ensure_ascii=False, default=str).encode("utf-8")
    ).hexdigest()
    return exp


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--periodos", nargs="+", default=["2026-1S", "2026-1E"])
    ap.add_argument("--n-casos", type=int, default=N_CASOS)
    ap.add_argument("--salida", default=None)
    args = ap.parse_args()

    sal = hashlib.sha256(f"R07-HV1|{SEMILLA}".encode()).hexdigest()[:12]
    rng = random.Random(SEMILLA)

    universo: list[dict[str, Any]] = []
    for p in args.periodos:
        universo.extend(recoger_universo(p))

    print(f"Universo combinado: {len(universo)} unidades")

    por_estrato: dict[str, list[dict[str, Any]]] = {k: [] for k in ESTRATOS}
    for u in universo:
        u["rasgos"] = rasgos_del_caso(u)
        for k in ESTRATOS:
            if k in u["rasgos"]:
                por_estrato[k].append(u)

    print("Disponibilidad por estrato (un caso puede pertenecer a varios):")
    for k, v in por_estrato.items():
        print(f"  {k:28s} {len(v):5d}")

    # --- Seleccion por cobertura garantizada de los siete estratos -----------
    #
    # En lugar de "uno por estrato y el resto aleatorio" (que dejaba estratos
    # vacios), se reserva cupo para CADA estrato que exista y se completa con
    # diversidad de rasgos.
    seleccion: list[tuple[dict[str, Any], list[str]]] = []
    ya = set()

    # 1. Un caso por estrato, preferentemente uno que cubra varios estratos.
    for k in ESTRATOS:
        if k in ya:
            continue
        candidatos = [u for u in por_estrato[k] if u["uid"] not in {s[0]["uid"] for s in seleccion}]
        if not candidatos:
            continue
        # Prefiere el candidato que aporte mas rasgos nuevos.
        candidatos.sort(key=lambda u: -len(u["rasgos"] - ya))
        elegido = candidatos[0]
        seleccion.append((elegido, sorted(elegido["rasgos"])))
        ya |= elegido["rasgos"]

    # 2. Completar hasta n_casos maximizando diversidad de rasgos.
    restantes = [u for u in universo if u["uid"] not in {s[0]["uid"] for s in seleccion}]
    rng.shuffle(restantes)
    restantes.sort(key=lambda u: -len(u["rasgos"] - ya))
    for u in restantes:
        if len(seleccion) >= args.n_casos:
            break
        seleccion.append((u, sorted(u["rasgos"])))
        ya |= u["rasgos"]

    seleccion = seleccion[: args.n_casos]
    rng.shuffle(seleccion)

    expedientes = []
    for i, (u, rasgos) in enumerate(seleccion, 1):
        exp = construir_expediente(
            u, i, sal, u["campos"].get("periodo") or "2026-1S",
            rasgos[0] if rasgos else "E1_EVIDENCIA_SUFICIENTE",
        )
        exp["estratos_cubiertos"] = rasgos
        expedientes.append(exp)

    composicion: dict[str, int] = {}
    for e in expedientes:
        for r in e.get("estratos_cubiertos", [e["estrato"]]):
            composicion[r] = composicion.get(r, 0) + 1

    estratos_sin_cubrir = [k for k in ESTRATOS if composicion.get(k, 0) == 0]

    manifiesto = {
        "actividad": "R07-HV1",
        "version_instrumento": "R07-HV1-INSTR-1.0.0",
        "version_rubrica_congelada": "RUBRICA_R07_V2.0.0",
        "hash_rubrica_congelada":
            "509e869ef69f771b01e9ef675b70ba705cc7d6c3e2593ada2990d104da399130",
        "fecha_construccion": datetime.now(timezone.utc).isoformat(),
        "semilla": SEMILLA,
        "sal_seudonimizacion": sal,
        "metodo_seleccion": (
            "Cobertura garantizada por estratos: un caso por cada estrato "
            "existente (prefiriendo el que aporta mas rasgos nuevos), completado "
            "hasta n_casos maximizando diversidad de rasgos. La clasificacion es "
            "ACUMULATIVA: un caso puede cubrir varios estratos."
        ),
        "periodos": args.periodos,
        "universo_total": len(universo),
        "universo_por_estrato": {k: len(v) for k, v in por_estrato.items()},
        "n_casos_seleccionados": len(expedientes),
        "composicion_seleccion": composicion,
        "estratos_cubiertos": sorted([k for k in ESTRATOS if composicion.get(k, 0) > 0]),
        "estratos_sin_cubrir": estratos_sin_cubrir,
        "cobertura_de_estratos": (
            f"{len(ESTRATOS) - len(estratos_sin_cubrir)}/{len(ESTRATOS)}"
        ),
        "estratos_definidos": ESTRATOS,
        "exclusiones": (
            "No se excluyo ningun caso por conveniencia. La seleccion busca "
            "cubrir los siete estratos, no favorecer al algoritmo."
        ),
        "cobertura": round(len(expedientes) / len(universo), 6) if universo else 0.0,
        "no_reutiliza_ciego_r07": True,
        "justificacion_conjunto_nuevo": (
            "El acta del conjunto ciego de R07 ya fue consumida una sola vez. El "
            "protocolo prohibe reutilizarla. Este conjunto es nuevo."
        ),
        "advertencia": (
            "Conjunto de casos PREPARADO para validacion humana. No existen "
            "respuestas. Los validadores no han sido contactados ni han dado "
            "consentimiento."
        ),
    }

    salida = {
        "manifiesto": manifiesto,
        "expedientes": expedientes,
    }

    destino = args.salida or os.path.join(
        RAIZ, "..", "BATCH3_1_ACTUALIZACION_V2",
        "SPRINT_04_R07_DISCRIMINACION_AVANZADA", "12_VALIDACION_HUMANA", "comun",
        "CONJUNTO_CASOS_VALIDACION_HUMANA_R07_HV1.json",
    )
    destino = os.path.abspath(destino)
    os.makedirs(os.path.dirname(destino), exist_ok=True)
    with open(destino, "w", encoding="utf-8") as f:
        json.dump(salida, f, indent=2, ensure_ascii=False)

    print(f"\nEscrito: {destino}")
    print(f"Casos: {len(expedientes)} · composicion: {composicion}")
    print(f"Cobertura: {manifiesto['cobertura']}")
    print(f"Sal de seudonimizacion: {sal}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
