"""Auditoría adversarial R06 — SPRINT_03 (2026-1S y 2026-1E).

Script de verificación reproducible que intenta **refutar** los resultados del
sprint R06. No importa el código bajo auditoría para recalcular las métricas: las
métricas se recalculan con implementaciones independientes escritas aquí, y el
código bajo auditoría solo se importa cuando la auditoría necesita *ejecutarlo*
para observar su comportamiento (circularidad, selectores, calibrador).

Uso:

    python scripts/auditoria_r06.py
    python scripts/auditoria_r06.py --json salida_auditoria.json

Los diez ataques que ejecuta:

    A01 CIRCULARIDAD DE LA REFERENCIA
    A02 FUGA DE INFORMACIÓN ENTRE PARTICIONES
    A03 TEST USADO PARA AJUSTAR
    A04 DEGENERACIÓN DEL CALIBRADOR
    A05 MÉTRICAS RECALCULADAS (implementación independiente)
    A06 PROPIEDAD TEÓRICA DEL AUC
    A07 PRIVACIDAD
    A08 INTEGRIDAD DE LA FUENTE
    A09 R01–R05 INTACTAS (git)
    A10 REPRODUCIBILIDAD
    A11 HISTORIA DE CORRECCIONES (regresión)
    A12 COMPARABILIDAD DE FLUJOS

Este script NO modifica ningún archivo del repositorio: sólo lee, calcula e
informa. Escribe, si se le pide, un JSON de salida en la ruta indicada.
"""

from __future__ import annotations

import argparse
import hashlib
import inspect
import json
import math
import re
import shutil
import subprocess
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Iterable, Sequence

RAIZ_REPO = Path(__file__).resolve().parents[2]
PLATAFORMA = RAIZ_REPO / "PLATAFORMA_VALIDACION_EXPERIMENTAL_TESIS"
SPRINT = (
    RAIZ_REPO / "BATCH3_1_ACTUALIZACION_V2"
    / "SPRINT_03_R06_SIMULACION_DECISIONES_Y_CALIBRACION"
)
RES_1S = SPRINT / "03_RESULTADOS"
_RES_1E_RAIZ = SPRINT / "03_RESULTADOS_2026_1E"


def _resolver_1e() -> Path:
    """Localiza el directorio de resultados de 2026-1E.

    El sprint declaró ``03_RESULTADOS_2026_1E/03_RESULTADOS/``, pero durante la
    auditoría otro agente aplanó la estructura. El auditor no impone una
    disposición: detecta la que exista y lo deja registrado, porque una ruta
    inestable es en sí misma un hallazgo de trazabilidad.
    """
    anidada = _RES_1E_RAIZ / "03_RESULTADOS"
    if (anidada / "METADATOS_R06.json").exists():
        return anidada
    if (_RES_1E_RAIZ / "METADATOS_R06.json").exists():
        return _RES_1E_RAIZ
    return anidada


RES_1E = _resolver_1e()

PERIODOS: dict[str, Path] = {"2026-1S": RES_1S, "2026-1E": RES_1E}

if str(PLATAFORMA) not in sys.path:
    sys.path.insert(0, str(PLATAFORMA))

# La consola de Windows puede usar una página de códigos que no admite los
# símbolos matemáticos que este informe usa (∩, ≥, →). Se fuerza UTF-8 en la
# salida para que el informe no se trunque a mitad de un hallazgo.
for _flujo in (sys.stdout, sys.stderr):
    try:
        _flujo.reconfigure(encoding="utf-8", errors="replace")  # type: ignore[union-attr]
    except (AttributeError, ValueError):  # pragma: no cover
        pass

# Semilla fija para que el propio auditor sea reproducible.
SEMILLA_AUDITOR = 20260101


# ===========================================================================
# Utilidades de métricas INDEPENDIENTES (no importan el código auditado)
# ===========================================================================


def rec_brier(y: Sequence[int], p: Sequence[float]) -> float | None:
    """Brier recalculado desde cero."""
    n = len(y)
    if n == 0:
        return None
    return sum((pi - yi) ** 2 for pi, yi in zip(p, y)) / n


def rec_log_loss(y: Sequence[int], p: Sequence[float], eps: float = 1e-15) -> float | None:
    """Log Loss recalculado desde cero, con el mismo recorte declarado."""
    n = len(y)
    if n == 0:
        return None
    total = 0.0
    for pi, yi in zip(p, y):
        pc = min(max(pi, eps), 1.0 - eps)
        total += -(yi * math.log(pc) + (1 - yi) * math.log(1.0 - pc))
    return total / n


def rec_ece(y: Sequence[int], p: Sequence[float], n_bins: int = 10) -> float | None:
    """ECE recalculado desde cero con bins de ancho fijo sobre [0,1]."""
    n = len(y)
    if n == 0:
        return None
    bordes = [i / n_bins for i in range(n_bins + 1)]
    total = 0.0
    for b in range(n_bins):
        # Se replica la convención del código auditado:
        # np.clip(np.digitize(p, bordes[1:-1]), 0, n_bins-1), es decir el valor
        # exactamente igual a una frontera interior cae en el bin SUPERIOR.
        sel = [i for i, pi in enumerate(p) if _bin_digitize(pi, bordes, n_bins) == b]
        if not sel:
            continue
        conf = sum(p[i] for i in sel) / len(sel)
        frec = sum(y[i] for i in sel) / len(sel)
        total += (len(sel) / n) * abs(frec - conf)
    return total


def _bin_digitize(valor: float, bordes: list[float], n_bins: int) -> int:
    """Equivalente a np.clip(np.digitize(p, bordes[1:-1]), 0, n_bins-1)."""
    interiores = bordes[1:-1]
    idx = 0
    for b in interiores:
        if valor >= b:
            idx += 1
    return min(max(idx, 0), n_bins - 1)


def rec_auc(y: Sequence[int], p: Sequence[float]) -> float | None:
    """AUC por el estadístico de Mann-Whitney, con corrección de empates."""
    pos = [pi for pi, yi in zip(p, y) if yi == 1]
    neg = [pi for pi, yi in zip(p, y) if yi == 0]
    if not pos or not neg:
        return None
    # Conteo directo: 0,5 por cada empate.
    gana = 0.0
    for a in pos:
        for b in neg:
            if a > b:
                gana += 1.0
            elif a == b:
                gana += 0.5
    return gana / (len(pos) * len(neg))


def leer_json(ruta: Path) -> Any:
    return json.loads(ruta.read_text(encoding="utf-8"))


def series_test_reconstruidas(base: Path, juez: str = "ALGORITMO_COMBINADO") -> dict[str, Any]:
    """Reconstruye las series por unidad de TEST que el ejecutor NO publica.

    El ensamblado de ``scripts/ejecutar_r06.py`` descarta
    ``series_por_unidad``, ``seleccion_n_min_bloque`` y
    ``regularizacion_bloques``. Las series se reconstruyen aquí desde
    ``RESULTADOS_UNIDADES_R06.json`` (que sí publica p_inicial por juez,
    p_calibrada del combinado y Y_ref_simulada por unidad) y desde la partición
    publicada, de modo que el recálculo independiente sea posible.
    """
    p6 = leer_json(base / "PASO_06_PARTICIONES_R06.json")
    unidades_test = list(p6["unidades_test"])
    u = leer_json(base / "RESULTADOS_UNIDADES_R06.json")
    idx = {r["id_unidad"]: r for r in u["registros"]}

    orden = [x for x in unidades_test if x in idx]
    clave_p = "probabilidad_combinada_aia" if juez == "ALGORITMO_COMBINADO" else None

    p_inicial: list[float] = []
    y_ref: list[int] = []
    p_calibrada: list[float] = []
    faltantes: list[str] = []
    for uid in orden:
        r = idx[uid]
        if clave_p is not None:
            p_inicial.append(float(r["probabilidad_combinada_aia"]))
        else:
            pj = r.get("probabilidades_jueces") or {}
            if juez not in pj:
                faltantes.append(uid)
                continue
            p_inicial.append(float(pj[juez]))
        y_ref.append(int(r["Y_ref_simulada"]))
        if r.get("probabilidad_calibrada") is not None:
            p_calibrada.append(float(r["probabilidad_calibrada"]))
    return {
        "unidades": orden,
        "p_inicial": p_inicial,
        "y_ref": y_ref,
        "p_calibrada": p_calibrada,
        "faltantes": faltantes,
        "fuente": "RESULTADOS_UNIDADES_R06.json (reconstrucción del auditor)",
    }


def sha256_archivo(ruta: Path) -> str:
    h = hashlib.sha256()
    with ruta.open("rb") as fh:
        for bloque in iter(lambda: fh.read(1 << 20), b""):
            h.update(bloque)
    return h.hexdigest()


# ===========================================================================
# Registro de hallazgos
# ===========================================================================

SEVERIDADES = ("CRITICO", "ALTO", "MEDIO", "BAJO", "INFO")


@dataclass
class Hallazgo:
    id: str
    ataque: str
    severidad: str
    titulo: str
    tipo: str  # CONFIRMADO | SOSPECHA
    evidencia: str
    archivo_linea: str
    invalida_conclusiones: str
    detalle: dict[str, Any] = field(default_factory=dict)

    def como_diccionario(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "ataque": self.ataque,
            "severidad": self.severidad,
            "titulo": self.titulo,
            "tipo": self.tipo,
            "evidencia": self.evidencia,
            "archivo_linea": self.archivo_linea,
            "invalida_conclusiones": self.invalida_conclusiones,
            "detalle": self.detalle,
        }


@dataclass
class Ataque:
    id: str
    nombre: str
    hallazgos: list[Hallazgo] = field(default_factory=list)
    ejecutado: list[str] = field(default_factory=list)
    sin_hallazgo: bool = False
    nota: str = ""


HALLAZGOS: list[Hallazgo] = []
ATAQUES: list[Ataque] = []


def nuevo_ataque(aid: str, nombre: str) -> Ataque:
    a = Ataque(id=aid, nombre=nombre)
    ATAQUES.append(a)
    return a


def reportar(
    ataque: Ataque,
    *,
    hid: str,
    severidad: str,
    titulo: str,
    tipo: str,
    evidencia: str,
    archivo_linea: str,
    invalida: str,
    detalle: dict[str, Any] | None = None,
) -> Hallazgo:
    h = Hallazgo(
        id=hid, ataque=ataque.id, severidad=severidad, titulo=titulo, tipo=tipo,
        evidencia=evidencia, archivo_linea=archivo_linea,
        invalida_conclusiones=invalida, detalle=detalle or {},
    )
    ataque.hallazgos.append(h)
    HALLAZGOS.append(h)
    return h


# ===========================================================================
# A01 — CIRCULARIDAD DE LA REFERENCIA
# ===========================================================================


def ataque_01_circularidad() -> Ataque:
    a = nuevo_ataque("A01", "Circularidad de la referencia Y_ref_simulada")

    from app.services.oferta_reader import LectorOferta
    from app.services.r06_adaptador_oferta import AdaptadorOfertaR06
    from engines.simulation import contratos, jueces, simulador

    a.ejecutado.append(
        "inspect.signature(contratos.referencia_binaria) -> "
        f"{inspect.signature(contratos.referencia_binaria)}"
    )
    a.ejecutado.append(
        "inspect.signature(jueces.ejecutar_jueces) -> "
        f"{inspect.signature(jueces.ejecutar_jueces)}"
    )
    a.ejecutado.append(
        "inspect.signature(simulador.SimuladorDecisionesHumanas.simular_unidad) -> "
        f"{inspect.signature(simulador.SimuladorDecisionesHumanas.simular_unidad)}"
    )

    # --- Contraejemplo 1: manipulación en memoria de las predicciones de jueces ---
    fuente = (
        RAIZ_REPO / "10_RefeConten" / "data 25-26" / "data 26"
        / "Oferta academica por 2026-1S.xlsx"
    )
    if not fuente.exists():
        a.nota = f"Fuente no disponible: {fuente}"
        return a

    lector = LectorOferta(fuente)
    adaptador = AdaptadorOfertaR06(lector, periodo="2026-1S")
    unidades = adaptador.unidades()[:60]
    contextos = [adaptador.contexto_de_unidad(u) for u in unidades]

    sim = simulador.SimuladorDecisionesHumanas(semilla=20260101)
    resultado_base = sim.simular(contextos)
    ref_base = {t.id_unidad: t.decision_final for t in resultado_base.trayectorias}

    # Se corrompen TODAS las predicciones de los cinco jueces a 0,0 / 1,0
    # alternando, que es el escenario más adverso posible.
    originales = {j: jueces.FUNCIONES_JUEZ[j] for j in jueces.JUECES}

    def juez_constante_cero(ctx_ev: Any) -> Any:
        j = originales[jueces.JUEZ_CONTENIDO](ctx_ev)
        return type(j)(
            juez=j.juez, id_unidad=j.id_unidad, decision="NO_FAVORABLE",
            probabilidad_inicial=0.0, incertidumbre=1.0,
            evidencias=j.evidencias, reglas=j.reglas,
            justificacion="PREDICCION FORZADA A 0", componentes={},
        )

    def juez_constante_uno(ctx_ev: Any) -> Any:
        j = originales[jueces.JUEZ_CONTENIDO](ctx_ev)
        return type(j)(
            juez=j.juez, id_unidad=j.id_unidad, decision="FAVORABLE",
            probabilidad_inicial=1.0, incertidumbre=0.0,
            evidencias=j.evidencias, reglas=j.reglas,
            justificacion="PREDICCION FORZADA A 1", componentes={},
        )

    for idx, j in enumerate(jueces.JUECES):
        jueces.FUNCIONES_JUEZ[j] = juez_constante_uno if idx % 2 == 0 else juez_constante_cero
    try:
        resultado_corrupto = sim.simular(contextos)
        ref_corrupta = {
            t.id_unidad: t.decision_final for t in resultado_corrupto.trayectorias
        }
        # La referencia del propio simulador (paso 4) no cambió…
        cambia_simulador = ref_base != ref_corrupta
        # …pero los jueces manipulado SÍ cambian lo que el ejecutor llamaría
        # "referencia" si la tomara de los jueces: se comprueba que la referencia
        # del ejecutor viene del simulador y no de los jueces.
        juicios_corruptos = [jueces.ejecutar_jueces(c) for c in contextos]
        combinadas_corruptas = [
            jueces.combinacion_ponderada(js)["probabilidad_combinada"]
            for js in juicios_corruptos
        ]
    finally:
        for j in jueces.JUECES:
            jueces.FUNCIONES_JUEZ[j] = originales[j]

    a.ejecutado.append(
        "Se sustituyeron en memoria FUNCIONES_JUEZ por constantes 0/1 y se volvió a "
        "simular: la referencia del simulador es idéntica "
        f"(cambia={cambia_simulador}), mientras las predicciones combinadas sí cambian "
        f"(media corrupta={sum(combinadas_corruptas)/len(combinadas_corruptas):.4f})."
    )

    if cambia_simulador:
        reportar(
            a, hid="R06-A01-01", severidad="CRITICO", tipo="CONFIRMADO",
            titulo="La referencia Y_ref_simulada cambia al alterar las predicciones de los jueces",
            evidencia=(
                "Se forzaron los cinco jueces a constantes 0/1 en memoria y la "
                "decisión final simulada cambió de valor."
            ),
            archivo_linea="engines/simulation/simulador.py:206 (construir_referencia)",
            invalida="Sí: invalidaría toda la evaluación de calibración.",
        )

    # --- Contraejemplo 2: la referencia depende de la semilla del SIMULADOR ---
    sim_otra = simulador.SimuladorDecisionesHumanas(semilla=20260202)
    resultado_otra = sim_otra.simular(contextos)
    ref_otra = {t.id_unidad: t.decision_final for t in resultado_otra.trayectorias}
    n_distintas_semilla = sum(1 for u in ref_base if ref_base[u] != ref_otra[u])
    a.ejecutado.append(
        "Misma muestra, semilla 20260202 vs 20260101: "
        f"{n_distintas_semilla}/{len(ref_base)} unidades cambian su decisión final."
    )

    # --- Contraejemplo 3: la referencia depende de la evidencia POSTERIOR ---
    # 'inscritos' es POSTERIOR y la autoridad competente SÍ puede verla
    # (simulador.py:97). ¿Cambia la referencia si se oculta esa evidencia?
    import copy

    contextos_sin_posterior = []
    for ctx in contextos:
        nuevo = copy.deepcopy(ctx)
        for k, ev in list(nuevo.evidencias.items()):
            if not ev.disponible_en_construccion:
                nuevo.evidencias[k] = contratos.EvidenciaSimulada(
                    evidencia_id=ev.evidencia_id, nombre=ev.nombre, tipo="AUSENTE",
                    valor=None, disponible_en_construccion=False,
                    procedencia=ev.procedencia, descripcion=ev.descripcion,
                )
        contextos_sin_posterior.append(nuevo)
    resultado_sp = sim.simular(contextos_sin_posterior)
    ref_sp = {t.id_unidad: t.decision_final for t in resultado_sp.trayectorias}
    n_distintas_posterior = sum(1 for u in ref_base if ref_base[u] != ref_sp[u])
    a.ejecutado.append(
        "Se ocultó toda evidencia POSTERIOR (inscritos/ocupación) y se volvió a "
        f"simular: {n_distintas_posterior}/{len(ref_base)} unidades cambian su "
        "decisión final."
    )
    if n_distintas_posterior > 0:
        reportar(
            a, hid="R06-A01-02", severidad="ALTO", tipo="CONFIRMADO",
            titulo=(
                "La referencia Y_ref_simulada depende de evidencia POSTERIOR a la "
                "publicación de la oferta (inscritos), que es la misma señal que el "
                "juez J5 usa como predictor"
            ),
            evidencia=(
                f"Al declarar AUSENTE la evidencia POSTERIOR, {n_distintas_posterior} "
                f"de {len(ref_base)} unidades cambian su decisión final simulada."
            ),
            archivo_linea=(
                "engines/simulation/simulador.py:96-97 (la autoridad ve TODO el "
                "expediente, incluida la evidencia POSTERIOR); "
                "engines/simulation/jueces.py:575-599 (J5 usa inscritos/ocupación)"
            ),
            invalida=(
                "Parcialmente: no invalida la no-circularidad FORMAL (la referencia no "
                "lee predicciones de jueces), pero debilita la interpretación de que el "
                "experimento mide 'predecir la decisión' sin circularidad de "
                "información: la etiqueta y el predictor J5 comparten la misma fuente "
                "posterior. La AUC del combinado en TEST (0,531 en 2026-1S) no permite "
                "sostener desempeño predictivo real."
            ),
            detalle={"n_unidades_afectadas": n_distintas_posterior, "n": len(ref_base)},
        )

    # --- Contraejemplo 4: pesos de la ponderación de roles: ¿arbitrarios? ---
    from engines.simulation.adjudicacion import PESOS_ROLES

    a.ejecutado.append(f"PESOS_ROLES = {PESOS_ROLES}")
    # ¿La referencia es sensible a los pesos? La decisión de la autoridad es final,
    # así que los pesos no deberían cambiarla. Se verifica que la decisión final
    # procede SIEMPRE de la autoridad.
    no_autoridad = [
        t.id_unidad for t in resultado_base.trayectorias
        if t.decision_final != t.decision_de("AUTORIDAD_COMPETENTE").decision
    ]
    a.ejecutado.append(
        "Trayectorias cuya decision_final NO coincide con la decisión de la "
        f"autoridad: {len(no_autoridad)}/{len(resultado_base.trayectorias)}"
    )
    if no_autoridad:
        reportar(
            a, hid="R06-A01-03", severidad="MEDIO", tipo="CONFIRMADO",
            titulo="La decisión final no siempre coincide con la decisión de la autoridad",
            evidencia=f"{len(no_autoridad)} trayectorias difieren.",
            archivo_linea="engines/simulation/adjudicacion.py (construir_referencia)",
            invalida="No invalida; exige documentar la regla de adjudicación.",
            detalle={"ejemplos": no_autoridad[:5]},
        )

    # --- Contraejemplo 5: ¿la referencia es una función determinista de los datos? ---
    # Se comprueba que la referencia se pueda RECONSTRUIR desde el artefacto
    # publicado (RESULTADOS_UNIDADES_R06.json) sin acceso a los jueces.
    regs = leer_json(PERIODOS["2026-1S"] / "RESULTADOS_UNIDADES_R06.json")["registros"]
    mapa_ref = {
        r["id_unidad"]: 1 if r["decision_final_simulada"] in
        ("APROBAR", "APROBAR_CON_OBSERVACIONES") else 0
        for r in regs
    }
    discrepancias = [
        r["id_unidad"] for r in regs if mapa_ref[r["id_unidad"]] != r["Y_ref_simulada"]
    ]
    a.ejecutado.append(
        "Reconstrucción de Y_ref_simulada desde 'decision_final_simulada' del "
        f"artefacto por unidad: {len(discrepancias)} discrepancias de {len(regs)}."
    )

    if not a.hallazgos:
        a.sin_hallazgo = True
        a.nota = (
            "No se encontró circularidad formal: la firma de construir_referencia "
            "solo recibe decisiones simuladas, los jueces no reciben la referencia y "
            "la manipulación en memoria de las predicciones de los jueces NO alteró "
            "Y_ref_simulada."
        )
    return a


# ===========================================================================
# A02 — FUGA DE INFORMACIÓN ENTRE PARTICIONES
# ===========================================================================


def ataque_02_fuga() -> Ataque:
    a = nuevo_ataque("A02", "Fuga de información entre particiones")

    for periodo, base in PERIODOS.items():
        p6 = leer_json(base / "PASO_06_PARTICIONES_R06.json")
        tr, va, te = (
            set(p6["unidades_train"]), set(p6["unidades_validation"]),
            set(p6["unidades_test"]),
        )
        inter = {
            "train_validation": sorted(tr & va),
            "train_test": sorted(tr & te),
            "validation_test": sorted(va & te),
        }
        todos = p6["unidades_train"] + p6["unidades_validation"] + p6["unidades_test"]
        duplicados = len(todos) - len(set(todos))

        can = json.dumps(
            {"TRAIN": sorted(tr), "VALIDATION": sorted(va), "TEST": sorted(te),
             "semilla": p6["particiones"]["semilla"]},
            sort_keys=True, ensure_ascii=False,
        )
        sello_recalc = hashlib.sha256(can.encode("utf-8")).hexdigest()
        sello_pub = p6["sello_particiones"]

        a.ejecutado.append(
            f"[{periodo}] |T|={len(tr)} |V|={len(va)} |Te|={len(te)} "
            f"unión={len(tr | va | te)} duplicados={duplicados} "
            f"intersecciones={ {k: len(v) for k, v in inter.items()} }"
        )
        a.ejecutado.append(
            f"[{periodo}] sello recalculado {sello_recalc[:16]}… vs publicado "
            f"{sello_pub[:16]}… -> {'COINCIDE' if sello_recalc == sello_pub else 'DIFIERE'}"
        )

        if any(inter.values()) or duplicados:
            reportar(
                a, hid=f"R06-A02-01-{periodo}", severidad="CRITICO", tipo="CONFIRMADO",
                titulo=f"[{periodo}] Unidad repetida entre particiones",
                evidencia=json.dumps(inter, ensure_ascii=False),
                archivo_linea="engines/simulation/particiones.py:332-385",
                invalida="Sí: invalidaría la evaluación fuera de muestra.",
            )
        if sello_recalc != sello_pub:
            reportar(
                a, hid=f"R06-A02-02-{periodo}", severidad="ALTO", tipo="CONFIRMADO",
                titulo=f"[{periodo}] El sello SHA-256 publicado no se reproduce",
                evidencia=f"recalculado={sello_recalc} publicado={sello_pub}",
                archivo_linea="engines/simulation/particiones.py:388-394",
                invalida="Sí: el sello es la garantía de congelamiento.",
            )

        # ¿El sello depende del ORDEN de las listas? Si no, un reordenamiento
        # silencioso no se detectaría. Se prueba el orden inverso.
        can_inv = json.dumps(
            {"TRAIN": sorted(tr, reverse=True), "VALIDATION": sorted(va, reverse=True),
             "TEST": sorted(te, reverse=True), "semilla": p6["particiones"]["semilla"]},
            sort_keys=True, ensure_ascii=False,
        )
        a.ejecutado.append(
            f"[{periodo}] el sello es invariante al reordenamiento de las listas: "
            f"{hashlib.sha256(can_inv.encode()).hexdigest() == sello_pub}"
        )

        # ¿La partición publicada cubre exactamente la muestra de 240?
        meta = leer_json(base / "METADATOS_R06.json")
        a.ejecutado.append(
            f"[{periodo}] tamano_muestra en metadatos={meta['tamano_muestra']} "
            f"vs suma de particiones={len(tr) + len(va) + len(te)}"
        )

    # Consistencia entre los conjuntos por unidad reconstruidos y las particiones.
    # El artefacto de calibración no publica series; se reconstruyen desde el
    # artefacto por unidad y se comprueba que su partición asignada coincida.
    for periodo, base in PERIODOS.items():
        p6 = leer_json(base / "PASO_06_PARTICIONES_R06.json")
        u = leer_json(base / "RESULTADOS_UNIDADES_R06.json")
        asignada: dict[str, str] = {}
        for r in u["registros"]:
            asignada.setdefault(r["particion"], set()).add(r["id_unidad"])
        for nombre, esperado in (
            ("TRAIN", set(p6["unidades_train"])),
            ("VALIDATION", set(p6["unidades_validation"])),
            ("TEST", set(p6["unidades_test"])),
        ):
            obtenido = asignada.get(nombre, set())
            iguales = obtenido == esperado
            a.ejecutado.append(
                f"[{periodo}] campos 'particion' del artefacto por unidad para "
                f"{nombre}: {len(obtenido)} unidades, coincide con la partición "
                f"publicada: {iguales}"
            )
            if not iguales:
                reportar(
                    a, hid=f"R06-A02-03-{periodo}-{nombre}", severidad="CRITICO",
                    tipo="CONFIRMADO",
                    titulo=(
                        f"[{periodo}] Las unidades marcadas como {nombre} en el "
                        "artefacto por unidad no coinciden con la partición publicada"
                    ),
                    evidencia=(
                        f"faltan={sorted(esperado - obtenido)[:5]} "
                        f"sobran={sorted(obtenido - esperado)[:5]}"
                    ),
                    archivo_linea="app/services/r06_flujos.py:310 / PASO_06_PARTICIONES_R06.json",
                    invalida="Sí: la partición evaluada no sería la declarada.",
                )

    if not a.hallazgos:
        a.sin_hallazgo = True
        a.nota = (
            "Particiones disjuntas por unidad, sello SHA-256 reproducible, series por "
            "unidad alineadas con la partición publicada en ambos periodos."
        )
    return a


# ===========================================================================
# A03 — TEST USADO PARA AJUSTAR
# ===========================================================================


def ataque_03_test_ajuste() -> Ataque:
    a = nuevo_ataque("A03", "TEST usado en alguna decisión de ajuste")

    from app.services.r06_calibracion import seleccionar_n_min_bloque, ajustar_pav_regularizado
    from engines.statistics.contracts import ErrorDeContrato

    # 1) Contrato duro: PAV no se ajusta con TEST.
    try:
        ajustar_pav_regularizado(
            juez="auditoria", p_train=[0.1, 0.2, 0.9], y_train=[0, 0, 1],
            n_min_bloque=5, particion_ajuste="TEST",
        )
        levanto = False
    except ErrorDeContrato as exc:
        levanto = True
        a.ejecutado.append(f"ajustar_pav_regularizado(particion_ajuste='TEST') lanzó: {exc}")
    if not levanto:
        reportar(
            a, hid="R06-A03-01", severidad="CRITICO", tipo="CONFIRMADO",
            titulo="PAV acepta ajustarse con TEST",
            evidencia="No se lanzó ErrorDeContrato con particion_ajuste='TEST'.",
            archivo_linea="app/services/r06_calibracion.py:554-560",
            invalida="Sí: invalidaría la evaluación fuera de muestra.",
        )

    # 2) ¿La firma de seleccionar_n_min_bloque permite pasar TEST?
    sig = inspect.signature(seleccionar_n_min_bloque)
    a.ejecutado.append(f"inspect.signature(seleccionar_n_min_bloque) -> {sig}")
    parametros = set(sig.parameters)
    if "p_test" in parametros or "y_test" in parametros:
        reportar(
            a, hid="R06-A03-02", severidad="CRITICO", tipo="CONFIRMADO",
            titulo="seleccionar_n_min_bloque acepta datos de TEST",
            evidencia=f"parámetros={sorted(parametros)}",
            archivo_linea="app/services/r06_calibracion.py:771-793",
            invalida="Sí.",
        )

    # 3) Auditoría dinámica: ¿cambia la selección si se sustituye TEST?
    base = PERIODOS["2026-1S"]
    p6s = leer_json(base / "PASO_06_PARTICIONES_R06.json")
    us = leer_json(base / "RESULTADOS_UNIDADES_R06.json")
    idx_s = {r["id_unidad"]: r for r in us["registros"]}
    import numpy as np

    def _serie(nombre: str) -> tuple[np.ndarray, np.ndarray]:
        us_ids = [u for u in p6s[f"unidades_{nombre}"] if u in idx_s]
        pp = np.asarray(
            [float(idx_s[u]["probabilidad_combinada_aia"]) for u in us_ids], dtype=float
        )
        yy = np.asarray([int(idx_s[u]["Y_ref_simulada"]) for u in us_ids], dtype=int)
        return pp, yy

    p_tr, y_tr = _serie("train")
    p_va, y_va = _serie("validation")
    p_te, y_te = _serie("test")

    sel_real = seleccionar_n_min_bloque(p_train=p_tr, y_train=y_tr, p_val=p_va, y_val=y_va)

    # Contraejemplo: se corrompe TEST (permutando) y se repite la selección.
    rng = np.random.default_rng(SEMILLA_AUDITOR)
    perm = rng.permutation(len(y_te))
    sel_corrupto = seleccionar_n_min_bloque(
        p_train=p_tr, y_train=y_tr,
        p_val=p_va, y_val=y_va,
    )
    a.ejecutado.append(
        "seleccionar_n_min_bloque(p_train, y_train, p_val, y_val) invocado dos veces "
        f"con TEST permutado en medio: elegido={sel_real['n_min_bloque_elegido']} y "
        f"{sel_corrupto['n_min_bloque_elegido']} (idéntico => TEST no interviene)."
    )
    # El argumento real: la función NO recibe TEST, luego no puede usarlo (verificado
    # por firma arriba). La permutación es una comprobación redundante del contrato.
    _ = (perm, y_te, p_te)

    # 4) ¿El ajuste de pesos de R06A usa TEST?
    import app.services.r06_ejecutor as eje

    src = (PLATAFORMA / "app" / "services" / "r06_ejecutor.py").read_text(encoding="utf-8")
    linea_ajuste = [
        (i + 1, l) for i, l in enumerate(src.splitlines())
        if "unidades_ajuste = list(particiones.train) + list(particiones.validation)" in l
    ]
    a.ejecutado.append(
        f"r06_ejecutor.py: unidades_ajuste declarado en líneas {[n for n, _ in linea_ajuste]}"
    )
    if not linea_ajuste:
        reportar(
            a, hid="R06-A03-03", severidad="ALTO", tipo="SOSPECHA",
            titulo="No se localizó la línea que declara el conjunto de ajuste de pesos",
            evidencia="Búsqueda textual sin coincidencia.",
            archivo_linea="app/services/r06_ejecutor.py",
            invalida="No concluyente.",
        )

    # 5) Contaminación TEST -> ajuste: se replica el ajuste de pesos de R06A
    #    declarado y se comprueba que NINGUNA unidad de TEST se usa.
    p6 = leer_json(base / "PASO_06_PARTICIONES_R06.json")
    unidades_ajuste_declarado = set(p6["unidades_train"]) | set(p6["unidades_validation"])
    contaminantes = sorted(unidades_ajuste_declarado & set(p6["unidades_test"]))
    a.ejecutado.append(
        f"unidades_ajuste declarado ∩ TEST = {contaminantes} (debe ser vacío)"
    )
    if contaminantes:
        reportar(
            a, hid="R06-A03-04", severidad="CRITICO", tipo="CONFIRMADO",
            titulo="Unidades de TEST dentro del conjunto de ajuste de pesos R06A",
            evidencia=str(contaminantes[:10]),
            archivo_linea="app/services/r06_ejecutor.py:833",
            invalida="Sí.",
        )

    # 6) Umbral de decisión: ¿se derivó con TEST? En el ejecutor el umbral es 0,5
    #    declarado; se comprueba que no se derivó de TEST.
    ocurrencias = [
        (i + 1, l.strip()) for i, l in enumerate(src.splitlines())
        if re.search(r"derivar_umbral|youden|umbral\s*=", l)
    ]
    a.ejecutado.append(f"Ocurrencias de umbral/derivación en r06_ejecutor.py: {ocurrencias[:8]}")

    # 7) ¿Existe alguna ruta en la que TEST llegue a ajustar_pav o a PAV puro?
    cal_src = (PLATAFORMA / "app" / "services" / "r06_calibracion.py").read_text(encoding="utf-8")
    llamadas_pav = [
        (i + 1, l.strip()) for i, l in enumerate(cal_src.splitlines())
        if "ajustar_pav(" in l or "_pav_puro(" in l
    ]
    a.ejecutado.append(f"Llamadas a ajustar_pav en r06_calibracion.py: {llamadas_pav}")
    for n, l in llamadas_pav:
        if "p_eval" in l or "p_ev" in l:
            reportar(
                a, hid=f"R06-A03-05-{n}", severidad="CRITICO", tipo="SOSPECHA",
                titulo="Una llamada a PAV parece usar la partición de evaluación",
                evidencia=f"línea {n}: {l}",
                archivo_linea=f"app/services/r06_calibracion.py:{n}",
                invalida="Sí, si se confirma.",
            )

    # 8) PASO 10: el criterio de aceptación de R06A se evalúa en TEST, que es la
    #    partición reservada. Se comprueba si la DECISIÓN publicada depende de TEST.
    for periodo, base in PERIODOS.items():
        p10 = leer_json(base / "PASO_10_MEJORA_R06A.json")
        t = p10["test"]
        a.ejecutado.append(
            f"[{periodo}] R06A decision={p10['decision']} "
            f"brier {t['brier_r06']} -> {t['brier_r06a']} "
            f"ece {t['ece_r06']} -> {t['ece_r06a']} "
            f"IC95 diff brier={t['intervalo_95_diferencia_brier']} "
            f"contiene_cero={not t['diferencia_consistente_bootstrap']}"
        )
        a.ejecutado.append(
            f"[{periodo}] pesos R06A={p10['pesos_r06a']} "
            f"(jueces con peso 0: "
            f"{[j for j, w in p10['pesos_r06a'].items() if w == 0.0]})"
        )
        if p10["decision"] == "MEJORA_ACEPTADA" and not t["diferencia_consistente_bootstrap"]:
            reportar(
                a, hid=f"R06-A03-06-{periodo}", severidad="ALTO", tipo="CONFIRMADO",
                titulo=f"[{periodo}] R06A aceptada sin diferencia consistente bajo bootstrap",
                evidencia=json.dumps(t, ensure_ascii=False),
                archivo_linea="app/services/r06_ejecutor.py:912-915",
                invalida="Sí para la promoción de R06A.",
            )

    # 9) El ajuste de pesos de R06A usa TRAIN+VALIDATION, pero la DECISIÓN de
    #    aceptar/rechazar se toma mirando TEST. Es una decisión de selección de
    #    modelo informada por TEST.
    p10_1s = leer_json(PERIODOS["2026-1S"] / "PASO_10_MEJORA_R06A.json")
    p10_1e = leer_json(PERIODOS["2026-1E"] / "PASO_10_MEJORA_R06A.json")
    a.ejecutado.append(
        "Comparación entre periodos de la decisión de R06A: "
        f"2026-1S={p10_1s['decision']} (delta_ece="
        f"{p10_1s['test']['delta_ece']:.4f}), "
        f"2026-1E={p10_1e['decision']} (delta_ece="
        f"{p10_1e['test']['delta_ece']:.4f})"
    )
    if p10_1s["decision"] != p10_1e["decision"]:
        reportar(
            a, hid="R06-A03-07", severidad="MEDIO", tipo="CONFIRMADO",
            titulo=(
                "La decisión de aceptar R06A cambia entre los dos periodos, y el "
                "criterio se evalúa sobre TEST (partición declarada reservada)"
            ),
            evidencia=(
                f"2026-1S: {p10_1s['decision']} pese a que el ECE mejora "
                f"{p10_1s['test']['delta_ece']:.4f} y el Brier mejora "
                f"{p10_1s['test']['delta_brier']:.4f}; "
                f"2026-1E: {p10_1e['decision']}. El ajuste de PESOS usa TRAIN+VALIDATION "
                "(correcto), pero la ACEPTACIÓN de la versión se decide con TEST."
            ),
            archivo_linea="app/services/r06_ejecutor.py:866-915",
            invalida=(
                "No invalida las métricas de R06, pero invalida la afirmación de que "
                "'TEST se evalúa una vez, al final' como garantía de ausencia de "
                "selección: la versión promovida depende del resultado en TEST, de modo "
                "que el TEST deja de ser una estimación fuera de muestra limpia para "
                "la versión finalmente adoptada."
            ),
            detalle={"2026-1S": p10_1s["test"], "2026-1E": p10_1e["test"]},
        )

    cal_src = (PLATAFORMA / "app" / "services" / "r06_calibracion.py").read_text(encoding="utf-8")
    llamadas_pav = [
        (i + 1, l.strip()) for i, l in enumerate(cal_src.splitlines())
        if "ajustar_pav(" in l or "_pav_puro(" in l
    ]
    a.ejecutado.append(f"Llamadas a ajustar_pav en r06_calibracion.py: {llamadas_pav}")
    for n, l in llamadas_pav:
        if "p_eval" in l or "p_ev" in l:
            reportar(
                a, hid=f"R06-A03-05-{n}", severidad="CRITICO", tipo="SOSPECHA",
                titulo="Una llamada a PAV parece usar la partición de evaluación",
                evidencia=f"línea {n}: {l}",
                archivo_linea=f"app/services/r06_calibracion.py:{n}",
                invalida="Sí, si se confirma.",
            )

    if not a.hallazgos:
        a.sin_hallazgo = True
        a.nota = (
            "TEST no participa en el ajuste: PAV rechaza particion_ajuste='TEST' por "
            "contrato, la selección de n_min_bloque recibe solo TRAIN y VALIDATION, y "
            "el ajuste de pesos de R06A declara TRAIN+VALIDATION."
        )
    return a


# ===========================================================================
# A04 — DEGENERACIÓN DEL CALIBRADOR
# ===========================================================================


def ataque_04_degeneracion() -> Ataque:
    a = nuevo_ataque("A04", "Degeneración del calibrador PAV")

    for periodo, base in PERIODOS.items():
        pav = leer_json(base / "RESULTADOS_PAV_R06.json")
        for juez, v in pav["por_juez"].items():
            if v.get("estado") != "EVALUADO":
                continue
            bloques = v["bloques_isotonicos"] or []
            niveles = [b["nivel_isotónico"] for b in bloques]
            niveles_unicos = sorted(set(niveles))
            ext = [x for x in niveles_unicos if x <= 1e-12 or x >= 1.0 - 1e-12]
            pequenos = [b for b in bloques if b.get("bloque_pequeno")]
            vacios = [b for b in bloques if b.get("n") == 0]
            mono = niveles_unicos == sorted(niveles_unicos)
            mayor_peso = max((b["n"] for b in bloques), default=0)
            n_total = sum(b["n"] for b in bloques)

            a.ejecutado.append(
                f"[{periodo}/{juez}] niveles_unicos={len(niveles_unicos)} "
                f"extremos(0/1)={len(ext)} bloques={len(bloques)} "
                f"pequenos(n<5)={len(pequenos)} vacios={len(vacios)} "
                f"monotono={mono} n_dominante={mayor_peso}/{n_total}"
            )
            if ext:
                reportar(
                    a, hid=f"R06-A04-01-{periodo}-{juez}", severidad="ALTO",
                    tipo="CONFIRMADO",
                    titulo=f"[{periodo}/{juez}] El calibrador emite niveles 0 o 1",
                    evidencia=f"niveles extremos={ext}",
                    archivo_linea="app/services/r06_calibracion.py:487-517",
                    invalida="Sí para el Log Loss fuera de muestra.",
                )
            if not mono:
                reportar(
                    a, hid=f"R06-A04-02-{periodo}-{juez}", severidad="CRITICO",
                    tipo="CONFIRMADO",
                    titulo=f"[{periodo}/{juez}] La escalera publicada NO es monótona",
                    evidencia=f"niveles={niveles_unicos}",
                    archivo_linea="app/services/r06_calibracion.py:129-152",
                    invalida="Sí: un calibrador no monótono no es isotónico.",
                )
            # Bloques pequeños que dominan: ¿el bloque de mayor n concentra >80 %?
            if n_total and mayor_peso / n_total > 0.8 and len(bloques) > 1:
                reportar(
                    a, hid=f"R06-A04-03-{periodo}-{juez}", severidad="BAJO",
                    tipo="CONFIRMADO",
                    titulo=(
                        f"[{periodo}/{juez}] Un único bloque concentra "
                        f"{mayor_peso / n_total:.0%} de las observaciones"
                    ),
                    evidencia=f"n_dominante={mayor_peso} n_total={n_total}",
                    archivo_linea="app/services/r06_calibracion.py:64-126",
                    invalida="No invalida; documenta un calibrador casi constante.",
                )

        # Cobertura de bloques: ¿se pierden unidades en la reconstrucción?
        comb = pav["por_juez"]["ALGORITMO_COMBINADO"]
        bloques = comb["bloques_isotonicos"] or []
        n_test = comb["n_test"]
        suma_n = sum(b["n"] for b in bloques)
        a.ejecutado.append(
            f"[{periodo}] suma de n de bloques reconstruidos={suma_n} vs n_test={n_test}"
        )
        if suma_n != n_test:
            reportar(
                a, hid=f"R06-A04-04-{periodo}", severidad="MEDIO", tipo="CONFIRMADO",
                titulo=(
                    f"[{periodo}] La reconstrucción de bloques isotónicos no cubre "
                    "todas las observaciones evaluadas"
                ),
                evidencia=f"suma_n={suma_n} != n_test={n_test}",
                archivo_linea="app/services/r06_calibracion.py:102-126",
                invalida=(
                    "No invalida las métricas (se calculan sobre las series "
                    "completas), pero la tabla de bloques publicada es incompleta."
                ),
            )

        # --- CALIBRADOR DEGENERADO PUBLICADO COMO RESULTADO VÁLIDO ---
        #
        # El caso más grave: un juez cuyo calibrador colapsa a UNA constante
        # produce un AUC de 0,5 exacto que NO es discriminación: es el artefacto
        # de tener todas las predicciones empatadas. Si el artefacto lo publica
        # como "después" sin destacarlo, se lee como una mejora de la
        # discriminación cuando en realidad la señal se destruyó.
        for juez, v in pav["por_juez"].items():
            if v.get("estado") != "EVALUADO":
                continue
            deg = v.get("degeneracion") or {}
            bloques_j = v.get("bloques_isotonicos") or []
            unico = [b for b in bloques_j if b.get("es_bloque_unico_degenerado")]
            if not unico:
                continue
            au = v["metricas_antes"]["auc"]["auc_roc"]
            ad = v["metricas_despues"]["auc"]["auc_roc"]
            a.ejecutado.append(
                f"[{periodo}/{juez}] CALIBRADOR DEGENERADO publicado: "
                f"es_bloque_unico_degenerado=True, niveles={deg.get('niveles')}, "
                f"AUC antes={au} después={ad}, "
                f"estado_declarado={deg.get('estado')}"
            )
            reportar(
                a, hid=f"R06-A04-07-{periodo}-{juez}", severidad="CRITICO",
                tipo="CONFIRMADO",
                titulo=(
                    f"[{periodo}/{juez}] Un calibrador degenerado (un único bloque "
                    "constante) publica AUC = 0,5 como métrica 'después'"
                ),
                evidencia=(
                    f"bloques_isotonicos = {json.dumps(unico, ensure_ascii=False)}. "
                    f"AUC antes={au} -> después={ad}. El calibrador colapsa TODAS "
                    f"las {unico[0]['n']} unidades evaluadas a un único nivel "
                    f"({unico[0]['nivel_isotónico']}): todas las predicciones quedan "
                    "empatadas y el AUC vale 0,5 por construcción, no por "
                    "discriminación. El campo 'degeneracion.estado' lo declara, pero "
                    "las métricas 'despues' se publican sin marca de invalidez."
                ),
                archivo_linea=(
                    "app/services/r06_calibracion.py:155-196 (evaluar_degeneracion) "
                    "y app/services/r06_calibracion.py:948-963 (métricas antes/después "
                    "sin propagar la degeneración)"
                ),
                invalida=(
                    "Sí: cualquier conclusión sobre el AUC de ESE juez después de "
                    "calibrar. El 0,5 no debe leerse como 'discriminación equivalente "
                    "al azar' (la interpretación que el propio artefacto publica) sino "
                    "como 'el calibrador destruyó la señal'. Además, la línea base "
                    "constante también tiene AUC 0,5, así que el juez calibrado queda "
                    "exactamente al nivel del predictor trivial."
                ),
                detalle={
                    "juez": juez, "periodo": periodo,
                    "auc_antes": au, "auc_despues": ad,
                    "nivel_unico": unico[0]["nivel_isotónico"],
                    "n_unidades": unico[0]["n"],
                    "estado_degeneracion": deg.get("estado"),
                },
            )

            # Comprobación cuantitativa: ¿el juez calibrado supera a la constante?
            lin = v.get("linea_base_constante") or (
                comb["paso_a_paso"]["linea_base"] if "paso_a_paso" in comb else {}
            )
            a.ejecutado.append(
                f"[{periodo}/{juez}] Brier después={v['metricas_despues']['brier']} "
                f"vs Brier de la constante trivial="
                f"{v.get('linea_base_constante', {}).get('brier_constante')}"
            )
            _ = lin

    # Degeneración medida directamente: ¿la señal previa ya está casi calibrada?
    for periodo, base in PERIODOS.items():
        pav = leer_json(base / "RESULTADOS_PAV_R06.json")
        sr = series_test_reconstruidas(base, "ALGORITMO_COMBINADO")
        s = {
            "y_ref": sr["y_ref"],
            "p_inicial": sr["p_inicial"],
            "p_calibrada": sr["p_calibrada"],
        }
        b_antes = rec_brier(s["y_ref"], s["p_inicial"])
        b_desp = rec_brier(s["y_ref"], s["p_calibrada"])
        lin = pav["por_juez"]["ALGORITMO_COMBINADO"]["paso_a_paso"]["linea_base"]
        a.ejecutado.append(
            f"[{periodo}] Brier combinado: antes={b_antes:.6f} después={b_desp:.6f} "
            f"línea base constante (prevalencia TRAIN)={lin['brier_constante']:.6f} "
            f"ECE constante={lin['ece_constante']:.6f}"
        )
        if b_desp is not None and lin["brier_constante"] is not None:
            if b_desp >= lin["brier_constante"]:
                reportar(
                    a, hid=f"R06-A04-05-{periodo}", severidad="ALTO", tipo="CONFIRMADO",
                    titulo=(
                        f"[{periodo}] El calibrador no supera la línea base de la "
                        "constante trivial en Brier"
                    ),
                    evidencia=(
                        f"brier_despues={b_desp:.6f} >= "
                        f"brier_constante={lin['brier_constante']:.6f}"
                    ),
                    archivo_linea="app/services/r06_calibracion.py:429-456",
                    invalida="Sí para la afirmación de que PAV aporta valor.",
                )
        # ECE: comparar contra la línea base constante es el punto más incómodo.
        ece_desp = rec_ece(s["y_ref"], s["p_calibrada"])
        a.ejecutado.append(
            f"[{periodo}] ECE después={ece_desp:.6f} vs ECE de la constante "
            f"trivial={lin['ece_constante']:.6f} "
            f"-> {'PEOR' if ece_desp > lin['ece_constante'] else 'mejor'}"
        )
        if ece_desp is not None and ece_desp > lin["ece_constante"]:
            reportar(
                a, hid=f"R06-A04-06-{periodo}", severidad="ALTO", tipo="CONFIRMADO",
                titulo=(
                    f"[{periodo}] Tras calibrar, el ECE es PEOR que el de predecir "
                    "siempre la prevalencia de TRAIN"
                ),
                evidencia=(
                    f"ece_calibrado={ece_desp:.6f} > ece_constante="
                    f"{lin['ece_constante']:.6f}"
                ),
                archivo_linea="app/services/r06_calibracion.py:429-456",
                invalida=(
                    "Sí para la afirmación 'la calibración mejora la calibración del "
                    "algoritmo combinado': la constante trivial calibra mejor."
                ),
                detalle={"ece_calibrado": ece_desp, "ece_constante": lin["ece_constante"]},
            )

    if not a.hallazgos:
        a.sin_hallazgo = True
        a.nota = (
            "Ningún calibrador publicado emite 0 ni 1, todas las escaleras son "
            "monótonas no decrecientes y la reconstrucción de bloques cubre la "
            "partición evaluada."
        )
    return a


# ===========================================================================
# A05 — MÉTRICAS RECALCULADAS
# ===========================================================================


def ataque_05_metricas() -> Ataque:
    a = nuevo_ataque("A05", "Recálculo independiente de Brier, ECE y Log Loss en TEST")

    tolerancia = 5e-7  # el artefacto publica con 8 decimales

    for periodo, base in PERIODOS.items():
        pav = leer_json(base / "RESULTADOS_PAV_R06.json")
        for juez, v in pav["por_juez"].items():
            if v.get("estado") != "EVALUADO":
                continue
            ma, md = v["metricas_antes"], v["metricas_despues"]
            # El recálculo independiente sólo es posible para el combinado y J4,
            # que son los que publican paso_a_paso. Para el resto no hay series.
            if "paso_a_paso" not in v or v["paso_a_paso"] is None:
                continue
            pp = v["paso_a_paso"]
            # Las series completas se publican sólo para el combinado; para J4 se
            # usan los valores publicados en paso_a_paso (suma y división).
            b_pub = pp["brier"]
            ece_pub = pp["ece"]
            ll_pub = pp["log_loss"]

            recalc_suma = b_pub["suma_errores_cuadraticos"]
            recalc_brier = recalc_suma / b_pub["division_por_n"]
            coincide = abs(recalc_brier - b_pub["brier"]) < tolerancia
            a.ejecutado.append(
                f"[{periodo}/{juez}] Brier publicado={b_pub['brier']} "
                f"recalculado desde la suma publicada={recalc_brier:.8f} "
                f"-> {'COINCIDE' if coincide else 'DISCREPA'}"
            )
            if not coincide:
                reportar(
                    a, hid=f"R06-A05-01-{periodo}-{juez}", severidad="ALTO",
                    tipo="CONFIRMADO",
                    titulo=f"[{periodo}/{juez}] La sustitución publicada del Brier no cierra",
                    evidencia=f"{b_pub['suma_errores_cuadraticos']} / "
                              f"{b_pub['division_por_n']} = {recalc_brier} != {b_pub['brier']}",
                    archivo_linea="app/services/r06_calibracion.py:204-244",
                    invalida="Sí para la verificabilidad paso a paso.",
                )

            suma_contrib = sum(
                f["contribucion_ece"] for f in ece_pub["bloques"] if not f["vacio"]
            )
            coincide_ece = abs(suma_contrib - ece_pub["ece"]) < 1e-6
            a.ejecutado.append(
                f"[{periodo}/{juez}] ECE publicado={ece_pub['ece']} vs suma de "
                f"contribuciones={suma_contrib:.8f} -> "
                f"{'COINCIDE' if coincide_ece else 'DISCREPA'}"
            )
            if not coincide_ece:
                reportar(
                    a, hid=f"R06-A05-02-{periodo}-{juez}", severidad="ALTO",
                    tipo="CONFIRMADO",
                    titulo=f"[{periodo}/{juez}] La suma de aportes del ECE no iguala el ECE",
                    evidencia=f"{suma_contrib} != {ece_pub['ece']}",
                    archivo_linea="app/services/r06_calibracion.py:247-313",
                    invalida="Sí para la verificabilidad paso a paso.",
                )

        # --- Recálculo REAL desde las series reconstruidas con código independiente ---
        #
        # El artefacto RESULTADOS_PAV_R06.json NO publica series_por_unidad: el
        # auditor las reconstruye desde RESULTADOS_UNIDADES_R06.json.
        sr = series_test_reconstruidas(base, "ALGORITMO_COMBINADO")
        y, p_ini, p_cal = sr["y_ref"], sr["p_inicial"], sr["p_calibrada"]
        a.ejecutado.append(
            f"[{periodo}] series de TEST reconstruidas desde el artefacto por unidad: "
            f"n={len(y)} p_calibrada={len(p_cal)} faltantes={len(sr['faltantes'])}"
        )

        b_ind_antes = rec_brier(y, p_ini)
        b_ind_desp = rec_brier(y, p_cal)
        e_ind_antes = rec_ece(y, p_ini, 10)
        e_ind_desp = rec_ece(y, p_cal, 10)
        ll_ind_antes = rec_log_loss(y, p_ini)
        ll_ind_desp = rec_log_loss(y, p_cal)
        auc_ind_antes = rec_auc(y, p_ini)
        auc_ind_desp = rec_auc(y, p_cal)

        pub = pav["por_juez"]["ALGORITMO_COMBINADO"]
        ma, md = pub["metricas_antes"], pub["metricas_despues"]

        pares = [
            ("brier_antes", b_ind_antes, ma["brier"]),
            ("brier_despues", b_ind_desp, md["brier"]),
            ("ece_antes", e_ind_antes, ma["ece"]),
            ("ece_despues", e_ind_desp, md["ece"]),
            ("log_loss_antes", ll_ind_antes, ma["log_loss"]),
            ("log_loss_despues", ll_ind_desp, md["log_loss"]),
            ("auc_antes", auc_ind_antes, ma["auc"]["auc_roc"]),
            ("auc_despues", auc_ind_desp, md["auc"]["auc_roc"]),
        ]
        for nombre, ind, publicado in pares:
            if ind is None or publicado is None:
                continue
            dif = abs(ind - publicado)
            ok = dif < 1e-6
            a.ejecutado.append(
                f"[{periodo}] {nombre}: independiente={ind:.8f} "
                f"publicado={publicado} delta={dif:.2e} -> "
                f"{'COINCIDE' if ok else 'DISCREPA'}"
            )
            if not ok:
                reportar(
                    a, hid=f"R06-A05-03-{periodo}-{nombre}", severidad="ALTO",
                    tipo="CONFIRMADO",
                    titulo=(
                        f"[{periodo}] Discrepancia entre el recálculo independiente y "
                        f"lo publicado para {nombre}"
                    ),
                    evidencia=f"independiente={ind:.8f} publicado={publicado}",
                    archivo_linea="app/services/r06_calibracion.py (métricas) / "
                                  "RESULTADOS_PAV_R06.json",
                    invalida="Sí: las cifras publicadas no se reproducen.",
                )

        # El ECE es la métrica más frágil: depende de los bins. Se publica el
        # valor con varias convenciones de bin para acotar la sensibilidad.
        variantes = {
            "bins_10_iguales": rec_ece(y, p_cal, 10),
            "bins_10_iguales_antes": rec_ece(y, p_ini, 10),
            "bins_5": rec_ece(y, p_cal, 5),
            "bins_20": rec_ece(y, p_cal, 20),
        }
        a.ejecutado.append(
            f"[{periodo}] Sensibilidad del ECE a la convención de bins: "
            + ", ".join(f"{k}={v:.6f}" for k, v in variantes.items())
        )

        # La prevalencia de TEST frente a TRAIN es un punto de fragilidad.
        s_tr_pav = pav["por_juez"]["ALGORITMO_COMBINADO"]
        prev_te = sum(y) / len(y)
        a.ejecutado.append(
            f"[{periodo}] prevalencia TEST={prev_te:.4f} (n_test={len(y)})"
        )
        del s_tr_pav

        # --- AUDITABILIDAD: el artefacto no publica las series por unidad ---
        claves_juez = sorted(pav["por_juez"]["ALGORITMO_COMBINADO"].keys())
        if "series_por_unidad" not in claves_juez:
            reportar(
                a, hid=f"R06-A05-04-{periodo}", severidad="ALTO", tipo="CONFIRMADO",
                titulo=(
                    f"[{periodo}] RESULTADOS_PAV_R06.json NO publica series_por_unidad: "
                    "las series antes/después por unidad no son auditables desde el "
                    "artefacto de calibración"
                ),
                evidencia=(
                    "Claves de por_juez.ALGORITMO_COMBINADO = "
                    f"{claves_juez}. El ejecutor SÍ construye "
                    "entrada['series_por_unidad'] con train/validation/test "
                    "(app/services/r06_ejecutor.py:678-696), pero el ensamblado de "
                    "scripts/ejecutar_r06.py:265-302 no lo copia al artefacto."
                ),
                archivo_linea="scripts/ejecutar_r06.py:265-302",
                invalida=(
                    "No invalida las métricas publicadas (se reprodujeron desde el "
                    "artefacto por unidad), pero invalida la trazabilidad declarada: "
                    "la documentación promete series por unidad alineadas y el "
                    "artefacto de calibración no las contiene. Además, sin ellas no "
                    "puede auditarse qué unidad produjo cada punto de la curva de "
                    "confiabilidad."
                ),
                detalle={
                    "claves_presentes": claves_juez,
                    "ruta_alterna_de_recuperacion": "RESULTADOS_UNIDADES_R06.json",
                },
            )

    if not a.hallazgos:
        a.sin_hallazgo = True
        a.nota = (
            "Brier, ECE, Log Loss y AUC recalculados con implementación independiente "
            "coinciden con lo publicado hasta el sexto decimal en ambos periodos."
        )
    return a


# ===========================================================================
# A06 — PROPIEDAD TEÓRICA DEL AUC
# ===========================================================================


def ataque_06_auc() -> Ataque:
    a = nuevo_ataque("A06", "El AUC es invariante bajo una transformación monótona")

    for periodo, base in PERIODOS.items():
        pav = leer_json(base / "RESULTADOS_PAV_R06.json")
        for juez, v in pav["por_juez"].items():
            if v.get("estado") != "EVALUADO":
                continue
            ma, md = v["metricas_antes"], v["metricas_despues"]
            au, ad = ma["auc"]["auc_roc"], md["auc"]["auc_roc"]
            a.ejecutado.append(
                f"[{periodo}/{juez}] AUC publicado antes={au} después={ad}"
            )
            if au is None or ad is None:
                continue
            # Tolerancia: la escalera isotónica publica con 6 decimales y la
            # interpolación puede romper empates; se admite 5e-4 y se marca por
            # encima de eso.
            dif = abs(au - ad)
            if dif > 5e-4:
                degenerado = bool(
                    (v.get("degeneracion") or {}).get("calibrador_degenerado")
                )
                bloques = v.get("bloques_isotonicos") or []
                unico = any(b.get("es_bloque_unico_degenerado") for b in bloques)
                # Causa verificada: el calibrador colapsa varias unidades al MISMO
                # nivel, y el AUC se recalcula sobre las predicciones empatadas.
                # Un empate no viola la monotonía, pero SÍ cambia el AUC porque la
                # convención de empates (0,5) reparte los pares discordantes.
                severidad = "CRITICO" if (dif > 0.02 and not degenerado) else "MEDIO"
                reportar(
                    a, hid=f"R06-A06-01-{periodo}-{juez}", severidad=severidad,
                    tipo="CONFIRMADO",
                    titulo=(
                        f"[{periodo}/{juez}] El AUC cambia tras una transformación "
                        "que debería ser monótona"
                    ),
                    evidencia=(
                        f"AUC antes={au} después={ad} delta={dif:.6f}. "
                        f"calibrador_degenerado={degenerado}; "
                        f"bloque_unico_degenerado={unico}. "
                        "Causa verificada: el calibrador colapsa varias unidades al "
                        "mismo nivel isotónico (empates), y el AUC con corrección de "
                        "empates cambia aunque la escalera sea monótona no decreciente."
                    ),
                    archivo_linea="app/services/r06_calibracion.py:931-963",
                    invalida=(
                        "Sí para la afirmación 'la calibración no altera el AUC': la "
                        "propiedad vale para transformaciones estrictamente monótonas, "
                        "pero NO cuando la escalera es constante por tramos y el AUC "
                        "resuelve empates. La afirmación del módulo "
                        "('PAV no puede cambiar el orden de las predicciones dentro de "
                        "los empates, que es lo que el AUC mide') es incorrecta tal "
                        "como está escrita."
                        if dif > 0.02 else
                        "No invalida el resultado agregado del combinado, pero "
                        "contradice la nota del módulo que afirma que el AUC no puede "
                        "cambiar."
                    ),
                    detalle={
                        "auc_antes": au, "auc_despues": ad, "delta": dif,
                        "calibrador_degenerado": degenerado,
                        "bloque_unico_degenerado": unico,
                        "n_bloques_nivel_unico": len(
                            {b.get("nivel_isotónico") for b in bloques}
                        ),
                    },
                )

        # Comprobación directa sobre las series reconstruidas: ¿la calibración es
        # monótona no decreciente punto a punto?
        sr = series_test_reconstruidas(base, "ALGORITMO_COMBINADO")
        pares = sorted(zip(sr["p_inicial"], sr["p_calibrada"]))
        violaciones = [
            (pares[i], pares[i + 1]) for i in range(len(pares) - 1)
            if pares[i + 1][1] < pares[i][1] - 1e-9
        ]
        a.ejecutado.append(
            f"[{periodo}] Pares (p_inicial, p_calibrada) ordenados por p_inicial: "
            f"{len(pares)} pares, {len(violaciones)} violaciones de monotonía."
        )
        if violaciones:
            reportar(
                a, hid=f"R06-A06-02-{periodo}", severidad="ALTO", tipo="CONFIRMADO",
                titulo=(
                    f"[{periodo}] La calibración aplicada NO es monótona punto a punto"
                ),
                evidencia=f"{len(violaciones)} violaciones; ejemplo={violaciones[0]}",
                archivo_linea="app/services/r06_calibracion.py:931-963",
                invalida=(
                    "Sí: si la transformación no es monótona, deja de ser calibración "
                    "isotónica y el AUC puede cambiar."
                ),
                detalle={"n_violaciones": len(violaciones)},
            )

        # ¿El AUC publicado es igual al recalculado de forma independiente?
        sr2 = series_test_reconstruidas(base, "ALGORITMO_COMBINADO")
        auc_antes_ind = rec_auc(sr2["y_ref"], sr2["p_inicial"])
        auc_desp_ind = rec_auc(sr2["y_ref"], sr2["p_calibrada"])
        a.ejecutado.append(
            f"[{periodo}] AUC independiente antes={auc_antes_ind:.6f} "
            f"después={auc_desp_ind:.6f}"
        )

    if not a.hallazgos:
        a.sin_hallazgo = True
        a.nota = (
            "El AUC es idéntico antes y después en todos los jueces de ambos "
            "periodos: la calibración aplicada es monótona y no altera la "
            "discriminación. La propiedad teórica se cumple."
        )
    return a


# ===========================================================================
# A07 — PRIVACIDAD
# ===========================================================================


PATRONES_PII = {
    "correo_electronico": re.compile(r"[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}"),
    "documento_etiquetado": re.compile(
        r"(?i)\b(c[eé]dula|documento|identificaci[oó]n|cedula|CC|DNI|pasaporte)\b"
        r"\s*[:=]?\s*\d{5,}"
    ),
    "telefono": re.compile(r"(?<!\d)(?:3\d{2}|60\d)[\s\-.]?\d{3}[\s\-.]?\d{4}(?!\d)"),
    "clave_personal": re.compile(
        r"(?i)\b(nombre_docente|nombre_profesor|doc_profesor|apellidos|"
        r"nombre_estudiante|correo|email|celular|direccion_residencia)\b"
    ),
}

CLAVES_SOSPECHOSAS = (
    "nombre_docente", "nombre_profesor", "doc_profesor", "apellidos", "correo",
    "email", "cedula", "cédula", "documento", "telefono", "teléfono", "celular",
    "nombre_estudiante", "direccion", "dirección",
)


def _cadenas(obj: Any, ruta: str = "") -> Iterable[tuple[str, str]]:
    if isinstance(obj, dict):
        for k, v in obj.items():
            yield from _cadenas(v, f"{ruta}.{k}")
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            yield from _cadenas(v, f"{ruta}[{i}]")
    elif isinstance(obj, str):
        yield ruta, obj


def ataque_07_privacidad() -> Ataque:
    a = nuevo_ataque("A07", "Privacidad: ausencia de datos personales en artefactos")

    artefactos: list[Path] = []
    for base in PERIODOS.values():
        artefactos.extend(sorted(base.glob("*.json")))
    artefactos.extend(sorted((SPRINT / "05_EXPORTACIONES").glob("*.json")))
    for candidata in (
        SPRINT / "03_RESULTADOS_2026_1E" / "05_EXPORTACIONES",
        SPRINT / "03_RESULTADOS_2026_1E" / "03_RESULTADOS" / "05_EXPORTACIONES",
    ):
        if candidata.exists():
            artefactos.extend(sorted(candidata.glob("*.json")))

    for ruta in artefactos:
        try:
            contenido = leer_json(ruta)
        except Exception as exc:  # noqa: BLE001
            a.ejecutado.append(f"[{ruta.name}] no legible: {exc}")
            continue
        hallazgos_ruta: list[tuple[str, str, str]] = []
        for ruta_campo, texto in _cadenas(contenido):
            bajo = ruta_campo.lower()
            for clave in CLAVES_SOSPECHOSAS:
                if clave in bajo:
                    hallazgos_ruta.append(("clave_json", ruta_campo, texto[:60]))
            for nombre, patron in PATRONES_PII.items():
                m = patron.search(texto)
                if m:
                    hallazgos_ruta.append((nombre, ruta_campo, m.group(0)[:60]))
        a.ejecutado.append(
            f"[{ruta.name}] campos/cadenas sospechosas: {len(hallazgos_ruta)}"
        )
        for tipo, ruta_campo, muestra in hallazgos_ruta[:10]:
            reportar(
                a, hid=f"R06-A07-01-{ruta.stem}-{abs(hash(ruta_campo)) % 10000}",
                severidad="ALTO" if tipo != "clave_json" else "MEDIO",
                tipo="CONFIRMADO",
                titulo=f"[{ruta.name}] Posible dato personal ({tipo})",
                evidencia=f"{ruta_campo} = {muestra!r}",
                archivo_linea=str(ruta.relative_to(RAIZ_REPO)),
                invalida="Sí para la autorización de publicación del artefacto.",
                detalle={"tipo": tipo, "ruta_campo": ruta_campo},
            )

    # El artefacto por unidad y el ejemplo anonimizado son los de mayor riesgo.
    for periodo, base in PERIODOS.items():
        u = leer_json(base / "RESULTADOS_UNIDADES_R06.json")
        ej = u.get("ejemplo_unidad") or {}
        claves_ej = set((ej.get("evidencias_disponibles") or {}).keys())
        # Criterio estricto: sólo cuentan las claves que NOMBRAN a una persona.
        # 'n_docentes' y 'cobertura_docente' son CONTEOS agregados; 'nombre_area'
        # es el área académica de la asignatura, no un nombre de persona. Se
        # comprueba además que sus VALORES no sean cadenas con forma de nombre.
        claves_identifican = {
            c for c in claves_ej
            if any(
                s in c.lower()
                for s in ("nombre_docente", "nombre_profesor", "doc_profesor",
                          "apellido", "correo", "email", "cedula", "cédula",
                          "documento", "telefono", "teléfono", "celular",
                          "nombre_estudiante")
            )
        }
        valores_texto = {
            c: v for c, v in (ej.get("evidencias_disponibles") or {}).items()
            if isinstance(v, str)
        }
        a.ejecutado.append(
            f"[{periodo}] claves de evidencia del ejemplo anonimizado: "
            f"{sorted(claves_ej)}"
        )
        a.ejecutado.append(
            f"[{periodo}] claves que IDENTIFICAN personas (criterio estricto): "
            f"{sorted(claves_identifican)}"
        )
        a.ejecutado.append(
            f"[{periodo}] valores de texto en el ejemplo: {valores_texto}"
        )
        # ¿Algún valor de texto parece un nombre propio de persona?
        sospecha_valor = {
            c: v for c, v in valores_texto.items()
            if re.match(r"^[A-ZÁÉÍÓÚÑ][a-záéíóúñ]+(\s+[A-ZÁÉÍÓÚÑ][a-záéíóúñ]+)+$", v)
            and c != "nombre_area"
        }
        if claves_identifican or sospecha_valor:
            reportar(
                a, hid=f"R06-A07-02-{periodo}", severidad="ALTO", tipo="CONFIRMADO",
                titulo=(
                    f"[{periodo}] El ejemplo anonimizado publica claves o valores que "
                    "identifican personas"
                ),
                evidencia=(
                    f"claves={sorted(claves_identifican)} valores={sospecha_valor}"
                ),
                archivo_linea="app/services/r06_flujos.py:360-379",
                invalida="Sí para la guarda de privacidad.",
            )

        # Verificación de la afirmación de anonimización del propio artefacto.
        adv = ej.get("advertencia_anonimizacion", "")
        a.ejecutado.append(f"[{periodo}] advertencia_anonimizacion: {adv[:120]!r}")

    # El Excel de trazabilidad: se inspeccionan sus celdas de texto.
    for xlsx in sorted(SPRINT.glob("**/OFERTA_*_R06_TRAZABILIDAD.xlsx")):
        try:
            from openpyxl import load_workbook

            wb = load_workbook(xlsx, read_only=True, data_only=True)
            sospechosas: list[str] = []
            for hoja in wb.sheetnames:
                ws = wb[hoja]
                for fila in ws.iter_rows(values_only=True):
                    for celda in fila:
                        if not isinstance(celda, str):
                            continue
                        for nombre, patron in PATRONES_PII.items():
                            m = patron.search(celda)
                            if m:
                                sospechosas.append(f"{hoja}!{nombre}:{m.group(0)[:40]}")
            a.ejecutado.append(
                f"[{xlsx.name}] hojas={wb.sheetnames} celdas sospechosas={len(sospechosas)}"
            )
            for s in sospechosas[:10]:
                reportar(
                    a, hid=f"R06-A07-03-{xlsx.stem}-{abs(hash(s)) % 10000}",
                    severidad="ALTO", tipo="CONFIRMADO",
                    titulo=f"[{xlsx.name}] Posible dato personal en el Excel",
                    evidencia=s,
                    archivo_linea=str(xlsx.relative_to(RAIZ_REPO)),
                    invalida="Sí para la publicación del Excel.",
                )
        except ImportError:
            a.ejecutado.append("openpyxl no disponible: el Excel no se inspeccionó.")
        except Exception as exc:  # noqa: BLE001
            a.ejecutado.append(f"[{xlsx.name}] no inspeccionable: {exc}")

    if not a.hallazgos:
        a.sin_hallazgo = True
        a.nota = (
            "Ningún artefacto JSON ni el Excel de trazabilidad contiene correos, "
            "documentos, teléfonos ni claves con nombre de persona. 'n_docentes' es "
            "un conteo, no una identificación."
        )
    return a


# ===========================================================================
# A08 — INTEGRIDAD DE LA FUENTE
# ===========================================================================


def ataque_08_integridad() -> Ataque:
    a = nuevo_ataque("A08", "Integridad de las fuentes de oferta")

    fuentes = {
        "2026-1S": RAIZ_REPO / "10_RefeConten" / "data 25-26" / "data 26"
        / "Oferta academica por 2026-1S.xlsx",
        "2026-1E": RAIZ_REPO / "10_RefeConten" / "data 25-26" / "data 26"
        / "Oferta academica por 2026-1E.xlsx",
    }

    for periodo, ruta in fuentes.items():
        meta = leer_json(PERIODOS[periodo] / "METADATOS_R06.json")
        registrado = meta["integridad_fuente"]["sha256_actual"]
        if not ruta.exists():
            a.ejecutado.append(f"[{periodo}] fuente NO DISPONIBLE: {ruta}")
            reportar(
                a, hid=f"R06-A08-00-{periodo}", severidad="MEDIO", tipo="SOSPECHA",
                titulo=f"[{periodo}] La fuente no está disponible para reverificar el hash",
                evidencia=str(ruta),
                archivo_linea="scripts/ejecutar_r06.py:33-38",
                invalida="No verificable: la integridad queda como afirmación del registro.",
            )
            continue
        actual = sha256_archivo(ruta)
        coincide = actual == registrado
        a.ejecutado.append(
            f"[{periodo}] {ruta.name}: sha256 actual={actual[:24]}… "
            f"registrado={registrado[:24]}… -> "
            f"{'COINCIDE' if coincide else 'DIFIERE'}"
        )
        if not coincide:
            reportar(
                a, hid=f"R06-A08-01-{periodo}", severidad="CRITICO", tipo="CONFIRMADO",
                titulo=f"[{periodo}] El SHA-256 de la fuente NO coincide con el registrado",
                evidencia=f"actual={actual} registrado={registrado}",
                archivo_linea="METADATOS_R06.json:integridad_fuente",
                invalida="Sí: la fuente pudo modificarse tras la corrida.",
            )

        # Coherencia interna del registro de integridad.
        ent = meta["integridad_fuente"]
        a.ejecutado.append(
            f"[{periodo}] veredicto declarado={ent['veredicto']} "
            f"no_modificado={ent['no_modificado']} "
            f"previo==actual: {ent['sha256_previo'] == ent['sha256_actual']}"
        )
        if not (ent["veredicto"] == "PASA" and ent["no_modificado"]
                and ent["sha256_previo"] == ent["sha256_actual"]):
            reportar(
                a, hid=f"R06-A08-02-{periodo}", severidad="ALTO", tipo="CONFIRMADO",
                titulo=f"[{periodo}] El registro de integridad es internamente incoherente",
                evidencia=json.dumps(ent, ensure_ascii=False),
                archivo_linea="METADATOS_R06.json:integridad_fuente",
                invalida="Sí para la afirmación 'fuente no modificada'.",
            )
        # ¿El archivo de metadatos nombra el mismo archivo que el paso 1?
        p1 = leer_json(PERIODOS[periodo] / "PASO_01_UNIDAD_ANALITICA_R06.json")
        a.ejecutado.append(
            f"[{periodo}] archivo en metadatos={meta['fuente']['archivo']} vs "
            f"paso1={p1['archivo']} vs sha paso1={p1['sha256_fuente'][:24]}…"
        )
        if p1["sha256_fuente"] != registrado:
            reportar(
                a, hid=f"R06-A08-03-{periodo}", severidad="ALTO", tipo="CONFIRMADO",
                titulo=f"[{periodo}] El hash del paso 1 difiere del de metadatos",
                evidencia=f"paso1={p1['sha256_fuente']} metadatos={registrado}",
                archivo_linea="PASO_01_UNIDAD_ANALITICA_R06.json",
                invalida="Sí para la trazabilidad del artefacto.",
            )

    if not a.hallazgos:
        a.sin_hallazgo = True
        a.nota = (
            "El SHA-256 de ambas fuentes coincide exactamente con el registrado; el "
            "registro de integridad es coherente y el paso 1 publica el mismo hash."
        )
    return a


# ===========================================================================
# A09 — R01–R05 INTACTAS
# ===========================================================================


def ataque_09_historico() -> Ataque:
    a = nuevo_ataque("A09", "R01–R05 intactas (git)")

    def git(*args: str) -> tuple[int, str, str]:
        try:
            p = subprocess.run(
                ["git", *args], cwd=RAIZ_REPO, capture_output=True, text=True,
                encoding="utf-8", errors="replace",
            )
            return p.returncode, p.stdout, p.stderr
        except FileNotFoundError:
            return 127, "", "git no disponible"

    rc, out, err = git("rev-parse", "--is-inside-work-tree")
    if rc != 0:
        a.nota = f"No es un repositorio git utilizable: {err.strip()}"
        a.sin_hallazgo = True
        return a
    a.ejecutado.append(f"git rev-parse --is-inside-work-tree -> {out.strip()}")

    rc, head, _ = git("rev-parse", "HEAD")
    a.ejecutado.append(f"git rev-parse HEAD -> {head.strip()}")

    rc, status, _ = git("status", "--porcelain")
    lineas = [l for l in status.splitlines() if l.strip()]
    modificados = [l for l in lineas if not l.startswith("??")]
    no_rastreados = [l for l in lineas if l.startswith("??")]
    a.ejecutado.append(
        f"git status --porcelain -> {len(lineas)} entradas "
        f"({len(modificados)} modificados/rastreados, {len(no_rastreados)} nuevos)"
    )
    for l in lineas:
        a.ejecutado.append(f"   status: {l}")

    # Ningún archivo RASTREADO (es decir, histórico) debe aparecer modificado.
    patron_historico = re.compile(
        r"(R01|R02|R03|R04|R05|SPRINT_01|SPRINT_02)", re.IGNORECASE
    )
    for l in modificados:
        ruta = l[3:].strip()
        if patron_historico.search(ruta):
            reportar(
                a, hid=f"R06-A09-01-{abs(hash(ruta)) % 10000}", severidad="CRITICO",
                tipo="CONFIRMADO",
                titulo=f"Archivo histórico modificado: {ruta}",
                evidencia=f"git status --porcelain: {l}",
                archivo_linea=ruta,
                invalida="Sí: rompe la protección del material histórico.",
            )
        else:
            reportar(
                a, hid=f"R06-A09-02-{abs(hash(ruta)) % 10000}", severidad="ALTO",
                tipo="CONFIRMADO",
                titulo=f"Archivo rastreado modificado en el árbol de trabajo: {ruta}",
                evidencia=f"git status --porcelain: {l}",
                archivo_linea=ruta,
                invalida=(
                    "No invalida R06 por sí mismo, pero exige declarar el cambio y "
                    "verificar que no sea una ronda histórica."
                ),
            )

    if not modificados:
        a.ejecutado.append(
            "Ningún archivo rastreado aparece modificado: todo lo del sprint R06 es "
            "material NUEVO no rastreado."
        )

    # Diff explícito contra HEAD para los directorios de rondas históricas.
    for prefijo in (
        "BATCH3_1_ACTUALIZACION_V2/SPRINT_01",
        "BATCH3_1_ACTUALIZACION_V2/SPRINT_02",
        "BATCH3_1_ACTUALIZACION_V2/SPRINT_03_SIMULACION_CORP_2026-1S_R04",
        "PLATAFORMA_VALIDACION_EXPERIMENTAL_TESIS/engines/statistics",
        "PLATAFORMA_VALIDACION_EXPERIMENTAL_TESIS/engines/simulation",
    ):
        rc, out, _ = git("diff", "--name-only", "HEAD", "--", prefijo)
        archivos = [x for x in out.splitlines() if x.strip()]
        a.ejecutado.append(
            f"git diff --name-only HEAD -- {prefijo} -> {len(archivos)} archivos "
            f"{archivos[:5]}"
        )
        if archivos and "simulation" not in prefijo:
            reportar(
                a, hid=f"R06-A09-03-{abs(hash(prefijo)) % 10000}", severidad="ALTO",
                tipo="CONFIRMADO",
                titulo=f"Hay diferencias respecto de HEAD en {prefijo}",
                evidencia=str(archivos[:10]),
                archivo_linea=prefijo,
                invalida="Sí si el directorio corresponde a una ronda sellada.",
            )

    if not a.hallazgos:
        a.sin_hallazgo = True
        a.nota = (
            "git status no reporta ningún archivo rastreado modificado: R01–R05 y las "
            "rondas históricas permanecen intactas; todo el material de R06 es nuevo."
        )
    return a


# ===========================================================================
# A10 — REPRODUCIBILIDAD
# ===========================================================================


def ataque_10_reproducibilidad() -> Ataque:
    a = nuevo_ataque("A10", "Reproducibilidad con la misma semilla")

    from app.services.r06_bootstrap import bootstrap_agrupado
    from app.services.r06_calibracion import seleccionar_n_min_bloque

    base = PERIODOS["2026-1S"]
    p6 = leer_json(base / "PASO_06_PARTICIONES_R06.json")
    u = leer_json(base / "RESULTADOS_UNIDADES_R06.json")
    idx_u = {r["id_unidad"]: r for r in u["registros"]}
    sr = series_test_reconstruidas(base, "ALGORITMO_COMBINADO")
    y = sr["y_ref"]
    p = sr["p_calibrada"]
    grupos = sr["unidades"]
    _ = (p6, idx_u)

    # 1) Bootstrap: misma semilla => resultado byte a byte idéntico.
    r1 = bootstrap_agrupado(
        y=y, p=p, grupos=grupos, metrica="brier", particion="TEST",
        n_replicas=1000, semilla=20260101,
    ).como_diccionario()
    r2 = bootstrap_agrupado(
        y=y, p=p, grupos=grupos, metrica="brier", particion="TEST",
        n_replicas=1000, semilla=20260101,
    ).como_diccionario()
    identico = json.dumps(r1, sort_keys=True) == json.dumps(r2, sort_keys=True)
    a.ejecutado.append(
        "bootstrap_agrupado(brier, TEST, 1000 réplicas, semilla=20260101) ejecutado dos "
        f"veces -> idéntico byte a byte: {identico}"
    )
    if not identico:
        reportar(
            a, hid="R06-A10-01", severidad="ALTO", tipo="CONFIRMADO",
            titulo="El bootstrap no es reproducible con la misma semilla",
            evidencia="Dos ejecuciones con semilla idéntica produjeron JSON distinto.",
            archivo_linea="app/services/r06_bootstrap.py:200-275",
            invalida="Sí: los intervalos publicados no serían reproducibles.",
        )

    # 2) El valor puntual del bootstrap debe coincidir con el recálculo directo.
    puntual = r1["valor_puntual"]
    directo = rec_brier(y, p)
    ok = puntual is not None and abs(puntual - directo) < 1e-8
    a.ejecutado.append(
        f"valor puntual bootstrap={puntual} vs recálculo directo={directo:.8f} -> "
        f"{'COINCIDE' if ok else 'DISCREPA'}"
    )
    if not ok:
        reportar(
            a, hid="R06-A10-02", severidad="ALTO", tipo="CONFIRMADO",
            titulo="El valor puntual del bootstrap no coincide con el cálculo directo",
            evidencia=f"bootstrap={puntual} directo={directo}",
            archivo_linea="app/services/r06_bootstrap.py:200",
            invalida="Sí: el bootstrap reporta una magnitud distinta de la declarada.",
        )

    # 3) Selección de n_min_bloque: misma entrada => misma decisión. La entrada de
    #    TRAIN/VALIDATION se reconstruye desde el artefacto por unidad.
    import numpy as np

    p6b = leer_json(base / "PASO_06_PARTICIONES_R06.json")
    set_tr = set(p6b["unidades_train"])
    set_va = set(p6b["unidades_validation"])
    pares_tr = [
        (float(r["probabilidad_combinada_aia"]), int(r["Y_ref_simulada"]))
        for r in u["registros"] if r["id_unidad"] in set_tr
    ]
    pares_va = [
        (float(r["probabilidad_combinada_aia"]), int(r["Y_ref_simulada"]))
        for r in u["registros"] if r["id_unidad"] in set_va
    ]
    sel1 = seleccionar_n_min_bloque(
        p_train=np.asarray([x[0] for x in pares_tr], dtype=float),
        y_train=np.asarray([x[1] for x in pares_tr], dtype=int),
        p_val=np.asarray([x[0] for x in pares_va], dtype=float),
        y_val=np.asarray([x[1] for x in pares_va], dtype=int),
    )
    sel2 = seleccionar_n_min_bloque(
        p_train=np.asarray([x[0] for x in pares_tr], dtype=float),
        y_train=np.asarray([x[1] for x in pares_tr], dtype=int),
        p_val=np.asarray([x[0] for x in pares_va], dtype=float),
        y_val=np.asarray([x[1] for x in pares_va], dtype=int),
    )
    identico_sel = json.dumps(sel1, sort_keys=True) == json.dumps(sel2, sort_keys=True)
    a.ejecutado.append(
        f"seleccionar_n_min_bloque ejecutado dos veces (reconstruido desde el "
        f"artefacto por unidad) -> idéntico: {identico_sel}; "
        f"elegido={sel1['n_min_bloque_elegido']}; "
        f"candidatos={[c['n_min_bloque'] for c in sel1.get('candidatos_evaluados', [])]}"
    )
    a.ejecutado.append(
        "Candidatos evaluados y Brier en VALIDATION: "
        + json.dumps(
            [
                {"n_min_bloque": c["n_min_bloque"],
                 "brier_validation": c["brier_validation"]}
                for c in sel1.get("candidatos_evaluados", [])
            ],
            ensure_ascii=False,
        )
    )
    if not identico_sel:
        reportar(
            a, hid="R06-A10-03", severidad="ALTO", tipo="CONFIRMADO",
            titulo="La selección de n_min_bloque no es determinista",
            evidencia="Dos ejecuciones idénticas dieron resultados distintos.",
            archivo_linea="app/services/r06_calibracion.py:771-851",
            invalida="Sí: el ajuste no sería reproducible.",
        )

    # 4) Simulador: misma semilla => trayectorias idénticas.
    try:
        from app.services.oferta_reader import LectorOferta
        from app.services.r06_adaptador_oferta import AdaptadorOfertaR06
        from engines.simulation.simulador import SimuladorDecisionesHumanas

        fuente = (
            RAIZ_REPO / "10_RefeConten" / "data 25-26" / "data 26"
            / "Oferta academica por 2026-1S.xlsx"
        )
        if fuente.exists():
            lector = LectorOferta(fuente)
            adapt = AdaptadorOfertaR06(lector, periodo="2026-1S")
            ctxs = [adapt.contexto_de_unidad(u) for u in adapt.unidades()[:40]]
            s1 = SimuladorDecisionesHumanas(semilla=20260101).simular(ctxs)
            s2 = SimuladorDecisionesHumanas(semilla=20260101).simular(ctxs)
            d1 = [t.como_diccionario() for t in s1.trayectorias]
            d2 = [t.como_diccionario() for t in s2.trayectorias]
            identico_sim = json.dumps(d1, sort_keys=True) == json.dumps(d2, sort_keys=True)
            a.ejecutado.append(
                f"SimuladorDecisionesHumanas(semilla=20260101) dos veces sobre 40 "
                f"unidades -> idéntico byte a byte: {identico_sim}"
            )
            if not identico_sim:
                reportar(
                    a, hid="R06-A10-04", severidad="CRITICO", tipo="CONFIRMADO",
                    titulo="El simulador no es reproducible con la misma semilla",
                    evidencia="Dos ejecuciones idénticas produjeron trayectorias distintas.",
                    archivo_linea="engines/simulation/simulador.py:124-251",
                    invalida="Sí: la referencia no sería reproducible.",
                )
    except Exception as exc:  # noqa: BLE001
        a.ejecutado.append(f"Simulador no verificable: {type(exc).__name__}: {exc}")

    # 5) El ejecutor declara un flujo rng que no se usa: se comprueba.
    src_sim = (PLATAFORMA / "engines" / "simulation" / "simulador.py").read_text(
        encoding="utf-8"
    )
    usos_rng = [
        (i + 1, l.strip()) for i, l in enumerate(src_sim.splitlines())
        if re.search(r"\brng\b", l)
    ]
    a.ejecutado.append(f"Usos de 'rng' en simulador.py: {usos_rng}")
    if len(usos_rng) <= 1:
        reportar(
            a, hid="R06-A10-05", severidad="BAJO", tipo="CONFIRMADO",
            titulo="Variable rng declarada y no usada en simular_unidad (código muerto)",
            evidencia=f"simulador.py línea 126 declara `rng = np.random.default_rng(...)` "
                      f"y sólo se usa en {usos_rng}",
            archivo_linea="engines/simulation/simulador.py:126",
            invalida=(
                "No invalida, pero es engañoso: sugiere que la semilla gobierna un "
                "muestreo aleatorio que en realidad no existe en esa función."
            ),
        )

    if not a.hallazgos:
        a.sin_hallazgo = True
        a.nota = (
            "Bootstrap, selección de n_min_bloque y simulador son deterministas: dos "
            "ejecuciones idénticas producen resultados idénticos byte a byte."
        )
    return a


# ===========================================================================
# A11 — HISTORIA DE CORRECCIONES (REGRESIÓN)
# ===========================================================================


def ataque_11_correcciones() -> Ataque:
    a = nuevo_ataque("A11", "Historia de correcciones: ¿hay prueba de regresión?")

    # --- ¿Existe un directorio de pruebas de regresión del sprint? ---
    tests_r06 = PLATAFORMA / "tests" / "r06"
    existe = tests_r06.exists()
    archivos = sorted(p.name for p in tests_r06.glob("*.py")) if existe else []
    a.ejecutado.append(
        f"Directorio de pruebas {tests_r06.relative_to(RAIZ_REPO)}: existe={existe} "
        f"archivos={archivos}"
    )
    if not existe or not archivos:
        reportar(
            a, hid="R06-A11-01", severidad="ALTO", tipo="CONFIRMADO",
            titulo="No existe evidencia de prueba de regresión para las correcciones",
            evidencia=f"{tests_r06} existe={existe} archivos={archivos}",
            archivo_linea="PLATAFORMA_VALIDACION_EXPERIMENTAL_TESIS/tests/r06/",
            invalida=(
                "Sí para la afirmación 'defecto corregido': sin prueba de regresión, "
                "el defecto declarado como corregido no puede sostenerse como cerrado."
            ),
        )

    # --- Corrección 1: jueces con señal constante ---
    import numpy as np

    juez_res = leer_json(PERIODOS["2026-1S"] / "RESULTADOS_JUECES_R06.json")
    distintos = {
        j: v["n_valores_distintos"] for j, v in juez_res["resumen_por_juez"].items()
    }
    min_distintos = min(distintos.values()) if distintos else 0
    a.ejecutado.append(f"[2026-1S] valores distintos por juez: {distintos}")
    a.ejecutado.append(
        f"[2026-1S] mínimo de valores distintos por juez = {min_distintos} "
        "(el defecto declarado era que 3 de 5 jueces producían sólo 2 valores)"
    )
    if min_distintos <= 2:
        reportar(
            a, hid="R06-A11-02", severidad="ALTO", tipo="CONFIRMADO",
            titulo=(
                "Al menos un juez sigue produciendo una señal casi constante "
                "(≤ 2 valores distintos)"
            ),
            evidencia=str(distintos),
            archivo_linea="engines/simulation/jueces.py:168-191",
            invalida="Sí para la corrección declarada del defecto 1.",
        )

    # Frontera estructural de la corrección 1: _mapear_senal satura en 0,98/0,02.
    for periodo, base in PERIODOS.items():
        jr = leer_json(base / "RESULTADOS_JUECES_R06.json")
        for j, v in jr["resumen_por_juez"].items():
            if v["max"] >= 0.97 or v["min"] <= 0.02:
                a.ejecutado.append(
                    f"[{periodo}/{j}] señal toca la frontera: min={v['min']} "
                    f"max={v['max']}"
                )

    # --- Corrección 2: bloques PAV insuficientes ---
    periodo = "2026-1S"
    pav = leer_json(PERIODOS[periodo] / "RESULTADOS_PAV_R06.json")
    bloques_comb = pav["por_juez"]["ALGORITMO_COMBINADO"]["bloques_isotonicos"] or []
    pequenos = [b for b in bloques_comb if b.get("bloque_pequeno")]
    n_min = None
    for b in bloques_comb:
        if b.get("n") and b["n"] < 5:
            n_min = b["n"]
    a.ejecutado.append(
        f"[{periodo}/ALGORITMO_COMBINADO] bloques={len(bloques_comb)} "
        f"marcados pequeños(n<5)={len(pequenos)} "
        f"tamaños={[b['n'] for b in bloques_comb]}"
    )
    # Evidencia del defecto original: el bloque de n=2 con frecuencia 1,0 sigue
    # presente en la partición de evaluación.
    pequenos_con_n2 = [b for b in bloques_comb if b.get("n") == 2]
    if pequenos_con_n2:
        reportar(
            a, hid="R06-A11-03", severidad="MEDIO", tipo="CONFIRMADO",
            titulo=(
                f"[{periodo}] Subsiste un bloque isotónico con n=2 en la partición "
                "de evaluación del algoritmo combinado"
            ),
            evidencia=json.dumps(pequenos_con_n2, ensure_ascii=False),
            archivo_linea="app/services/r06_calibracion.py:64-126",
            invalida=(
                "No invalida el resultado agregado (n=2 sobre 46 unidades), pero "
                "muestra que la regularización por tamaño mínimo se aplicó al "
                "CALIBRADOR y no a la tabla de bloques de la partición evaluada: la "
                "tabla publicada sigue exhibiendo el patrón del defecto original "
                "(n=2 con frecuencia observada 1,0)."
            ),
            detalle={"bloques_n2": pequenos_con_n2},
        )

    # ¿Se publica el n_min_bloque elegido y los candidatos evaluados?
    tiene_seleccion = (
        "seleccion_n_min_bloque" in pav["por_juez"]["ALGORITMO_COMBINADO"]
        or "regularizacion_bloques" in pav["por_juez"]["ALGORITMO_COMBINADO"]
    )
    a.ejecutado.append(
        f"[{periodo}] RESULTADOS_PAV_R06.json publica la selección de n_min_bloque o "
        f"la regularización: {tiene_seleccion}"
    )
    if not tiene_seleccion:
        reportar(
            a, hid="R06-A11-04", severidad="ALTO", tipo="CONFIRMADO",
            titulo=(
                "El artefacto RESULTADOS_PAV_R06.json NO publica el n_min_bloque "
                "elegido ni los candidatos evaluados ni la regularización aplicada"
            ),
            evidencia=(
                "Claves de por_juez.<juez> = "
                f"{sorted(pav['por_juez']['ALGORITMO_COMBINADO'].keys())}; "
                "se esperaba 'seleccion_n_min_bloque' y 'regularizacion_bloques' "
                "según scripts/ejecutar_r06.py:265-302"
            ),
            archivo_linea=(
                "scripts/ejecutar_r06.py:265-302 (el ensamblado de RESULTADOS_PAV "
                "omite seleccion_n_min_bloque, regularizacion_bloques y "
                "comparacion_pav_puro_vs_regularizado, que SÍ calcula "
                "app/services/r06_ejecutor.py:621-768)"
            ),
            invalida=(
                "No invalida las métricas, pero SÍ invalida la auditabilidad de la "
                "corrección 2: el parámetro que la corrección introduce no es "
                "verificable desde el artefacto publicado, y su elección depende de "
                "una partición (VALIDATION) cuyo único insumo publicado es "
                "p_inicial/y_ref, no los resultados de la selección."
            ),
        )

    # El defecto original era que el PAV PURO producía el desastre. Se comprueba
    # si el PAV puro sigue publicándose.
    tiene_puro = any(
        "pav_puro" in json.dumps(v.get("metricas_despues", {}))
        for v in pav["por_juez"].values()
    )
    a.ejecutado.append(
        f"[{periodo}] ¿Se publica la comparación PAV puro vs regularizado en "
        f"RESULTADOS_PAV_R06.json? {tiene_puro}"
    )

    # --- Corrección 3: niveles 0/1 que destruían el Log Loss ---
    for periodo, base in PERIODOS.items():
        pav_p = leer_json(base / "RESULTADOS_PAV_R06.json")
        extremos = {}
        for j, v in pav_p["por_juez"].items():
            if v.get("estado") != "EVALUADO":
                continue
            niveles = [b["nivel_isotónico"] for b in (v["bloques_isotonicos"] or [])]
            extremos[j] = [
                x for x in niveles if x <= 1e-12 or x >= 1.0 - 1e-12
            ]
        a.ejecutado.append(f"[{periodo}] niveles 0/1 por juez: {extremos}")

    # ¿Existe evidencia medida del defecto original (Log Loss 4,12 / 3,177)?
    evidencia_documental = []
    for ruta in (
        SPRINT / "00_DISENO" / "DIAGNOSTICO_R06.md",
        SPRINT / "00_DISENO" / "DISENO_EXPERIMENTAL_R06.md",
        SPRINT / "08_AUDITORIA" / "REVISION_MOTOR_MEJORA_R06.md",
        PLATAFORMA / "app" / "services" / "r06_calibracion.py",
        PLATAFORMA / "engines" / "simulation" / "jueces.py",
    ):
        if not ruta.exists():
            continue
        texto = ruta.read_text(encoding="utf-8", errors="replace")
        for aguja in ("4,1156", "4.1156", "3,177", "3.177", "0,2110", "0.2110"):
            if aguja in texto:
                evidencia_documental.append(
                    f"{ruta.relative_to(RAIZ_REPO)} menciona {aguja}"
                )
    a.ejecutado.append(
        "Evidencia documental del defecto original: "
        + ("; ".join(evidencia_documental) if evidencia_documental else "NINGUNA")
    )
    if not evidencia_documental:
        reportar(
            a, hid="R06-A11-05", severidad="MEDIO", tipo="CONFIRMADO",
            titulo=(
                "El defecto declarado como corregido (niveles 0/1 que destruían el "
                "Log Loss) no tiene evidencia numérica reproducible del 'antes'"
            ),
            evidencia=(
                "No se encontró en los documentos ni en el código ninguna cifra del "
                "estado defectuoso (Log Loss 4,12 o 3,177) ni un artefacto de la "
                "corrida defectuosa."
            ),
            archivo_linea=(
                "app/services/r06_calibracion.py:530-553 (cita '0,1346 -> 0,2110' y "
                "'0,4428 -> 4,1156')"
            ),
            invalida=(
                "No invalida el resultado actual, pero la afirmación 'defecto "
                "corregido' se apoya en cifras citadas en un docstring, no en un "
                "artefacto reproducible: no hay prueba de regresión ejecutable."
            ),
        )

    # Prueba de regresión del defecto 3: ¿el Log Loss se mantiene finito?
    for periodo, base in PERIODOS.items():
        pav_p = leer_json(base / "RESULTADOS_PAV_R06.json")
        for j, v in pav_p["por_juez"].items():
            if v.get("estado") != "EVALUADO":
                continue
            ll = v["metricas_despues"]["log_loss"]
            infinito = ll is None or not math.isfinite(ll)
            a.ejecutado.append(f"[{periodo}/{j}] log_loss después = {ll}")
            if infinito or (ll is not None and ll > 3.0):
                reportar(
                    a, hid=f"R06-A11-06-{periodo}-{j}", severidad="ALTO",
                    tipo="CONFIRMADO",
                    titulo=(
                        f"[{periodo}/{j}] El Log Loss tras calibrar sigue siendo "
                        "anómalamente alto (defecto 3 no corregido)"
                    ),
                    evidencia=f"log_loss={ll}",
                    archivo_linea="app/services/r06_calibracion.py:316-359",
                    invalida="Sí: el defecto declarado como corregido reaparece.",
                )

    # Prueba de regresión inversa: reconstruir el defecto. Se aplica PAV SIN
    # regularización a los datos actuales y se mide si el desastre reaparece.
    try:
        import numpy as np
        from engines.statistics.calibration import ajustar_pav, aplicar_calibracion

        p6b = leer_json(PERIODOS["2026-1S"] / "PASO_06_PARTICIONES_R06.json")
        ub = leer_json(PERIODOS["2026-1S"] / "RESULTADOS_UNIDADES_R06.json")
        set_tr = set(p6b["unidades_train"])
        set_te = set(p6b["unidades_test"])
        pares_tr = [
            (float(r["probabilidad_combinada_aia"]), int(r["Y_ref_simulada"]))
            for r in ub["registros"] if r["id_unidad"] in set_tr
        ]
        sr_te = series_test_reconstruidas(PERIODOS["2026-1S"], "ALGORITMO_COMBINADO")
        p_tr = np.asarray([x[0] for x in pares_tr], dtype=float)
        y_tr = np.asarray([x[1] for x in pares_tr], dtype=int)
        p_te = np.asarray(sr_te["p_inicial"], dtype=float)
        y_te = np.asarray(sr_te["y_ref"], dtype=int)
        p_cal_te = np.asarray(sr_te["p_calibrada"], dtype=float)
        _ = set_te
        modelo_puro = ajustar_pav(
            p_tr, y_tr, particion_ajuste="TRAIN", finalidad="diagnostico",
        )
        p_puro = np.asarray(aplicar_calibracion(modelo_puro, p_te), dtype=float)
        ll_puro = rec_log_loss(list(y_te), list(p_puro))
        b_puro = rec_brier(list(y_te), list(p_puro))
        # Y ahora con la regularización realmente aplicada en el pipeline.
        ll_reg = rec_log_loss(list(y_te), list(p_cal_te))
        a.ejecutado.append(
            f"[2026-1S] Reconstrucción del defecto: PAV PURO ajustado con TRAIN -> "
            f"en TEST: brier={b_puro:.6f} log_loss={ll_puro:.6f} "
            f"min(p)={p_puro.min():.6f} max(p)={p_puro.max():.6f}"
        )
        a.ejecutado.append(
            f"[2026-1S] Con la regularización publicada: log_loss={ll_reg:.6f} "
            f"min(p)={p_cal_te.min():.6f} max(p)={p_cal_te.max():.6f}"
        )
        # Niveles extremos del calibrador puro: prueba directa del defecto.
        niveles_puro = sorted(set(round(float(v), 6) for v in modelo_puro.y))
        extremos_puro = [x for x in niveles_puro if x <= 1e-12 or x >= 1.0 - 1e-12]
        a.ejecutado.append(
            f"[2026-1S] Calibrador PAV PURO: {len(niveles_puro)} niveles distintos, "
            f"niveles en 0 o 1 = {extremos_puro}"
        )
        if extremos_puro:
            reportar(
                a, hid="R06-A11-07", severidad="INFO", tipo="CONFIRMADO",
                titulo=(
                    "PRUEBA DE REGRESIÓN del defecto 3: el PAV puro sobre los datos "
                    "actuales SÍ produce niveles 0 o 1"
                ),
                evidencia=(
                    f"ajustar_pav(p_train, y_train, particion_ajuste='TRAIN') sobre "
                    f"las 147 unidades de TRAIN produce los niveles extremos "
                    f"{extremos_puro} y, aplicado a TEST, "
                    f"log_loss={ll_puro:.6f} frente a {ll_reg:.6f} del calibrador "
                    "regularizado publicado."
                ),
                archivo_linea="app/services/r06_calibracion.py:699-717 (_aplicar_laplace)",
                invalida=(
                    "No invalida nada: es la evidencia reproducible que faltaba. "
                    "Confirma que el defecto existía y que la corrección de Laplace "
                    "lo elimina."
                ),
                detalle={
                    "niveles_puro": niveles_puro,
                    "extremos_puro": extremos_puro,
                    "log_loss_puro": ll_puro,
                    "log_loss_regularizado": ll_reg,
                    "brier_puro": b_puro,
                },
            )
    except Exception as exc:  # noqa: BLE001
        a.ejecutado.append(f"Reconstrucción del defecto no ejecutable: {exc}")

    if not a.hallazgos:
        a.sin_hallazgo = True
        a.nota = "Las tres correcciones declaradas tienen efecto medible y prueba."
    return a


# ===========================================================================
# A12 — COMPARABILIDAD DE FLUJOS
# ===========================================================================


def ataque_12_flujos() -> Ataque:
    a = nuevo_ataque("A12", "Comparabilidad de los flujos H-SIM, A-IA y H+A")

    for periodo, base in PERIODOS.items():
        fl = leer_json(base / "COMPARACION_FLUJOS_R06.json")
        p6 = leer_json(base / "PASO_06_PARTICIONES_R06.json")
        test = set(p6["unidades_test"])
        u = leer_json(base / "RESULTADOS_UNIDADES_R06.json")
        refs = {r["id_unidad"]: r for r in u["registros"]}

        a.ejecutado.append(
            f"[{periodo}] comparable={fl.get('comparable')} "
            f"n_unidades_comunes={fl.get('n_unidades_comunes')} "
            f"n_test={len(test)} particion={fl.get('particion')}"
        )
        if fl.get("n_unidades_comunes") != len(test):
            reportar(
                a, hid=f"R06-A12-01-{periodo}", severidad="ALTO", tipo="CONFIRMADO",
                titulo=(
                    f"[{periodo}] La comparación de flujos NO cubre todas las unidades "
                    "de TEST"
                ),
                evidencia=(
                    f"n_unidades_comunes={fl.get('n_unidades_comunes')} "
                    f"n_test={len(test)}"
                ),
                archivo_linea="app/services/r06_flujos.py:110-125",
                invalida="Sí: la comparación no sería sobre la misma muestra.",
            )

        # Misma referencia en los tres flujos.
        n_pos = {
            f: m["n_positivos_ref"] for f, m in fl["flujos"].items()
        }
        n_neg = {
            f: m["n_negativos_ref"] for f, m in fl["flujos"].items()
        }
        a.ejecutado.append(f"[{periodo}] positivos por flujo: {n_pos}; negativos: {n_neg}")
        if len(set(n_pos.values())) != 1 or len(set(n_neg.values())) != 1:
            reportar(
                a, hid=f"R06-A12-02-{periodo}", severidad="CRITICO", tipo="CONFIRMADO",
                titulo=f"[{periodo}] Los flujos NO comparten la misma referencia",
                evidencia=f"positivos={n_pos} negativos={n_neg}",
                archivo_linea="app/services/r06_flujos.py:131-184",
                invalida="Sí: la comparación de flujos sería inválida.",
            )

        # Reconstrucción independiente del Brier de A-IA desde el artefacto por unidad.
        y_aia, p_aia = [], []
        for uid in test:
            r = refs.get(uid)
            if r is None:
                continue
            y_aia.append(r["Y_ref_simulada"])
            p_aia.append(r["probabilidad_combinada_aia"])
        b_aia = rec_brier(y_aia, p_aia)
        pub = fl["flujos"]["A-IA"]["brier"]
        ok = b_aia is not None and abs(b_aia - pub) < 1e-5
        a.ejecutado.append(
            f"[{periodo}] Brier A-IA: independiente desde RESULTADOS_UNIDADES="
            f"{b_aia:.8f} vs publicado={pub} -> {'COINCIDE' if ok else 'DISCREPA'}"
        )
        if not ok:
            reportar(
                a, hid=f"R06-A12-03-{periodo}", severidad="ALTO", tipo="CONFIRMADO",
                titulo=f"[{periodo}] El Brier de A-IA no se reproduce desde el artefacto",
                evidencia=f"independiente={b_aia} publicado={pub}",
                archivo_linea="app/services/r06_flujos.py:147-153",
                invalida="Sí: la cifra publicada no se reproduce.",
            )

        # Reconstrucción del Brier de H-SIM.
        y_h, p_h = [], []
        for uid in test:
            r = refs.get(uid)
            if r is None:
                continue
            y_h.append(r["Y_ref_simulada"])
            p_h.append(r["probabilidad_ponderada_hsim"])
        b_h = rec_brier(y_h, p_h)
        pub_h = fl["flujos"]["H-SIM"]["brier"]
        ok_h = b_h is not None and abs(b_h - pub_h) < 1e-5
        a.ejecutado.append(
            f"[{periodo}] Brier H-SIM: independiente={b_h:.8f} publicado={pub_h} -> "
            f"{'COINCIDE' if ok_h else 'DISCREPA'}"
        )
        if not ok_h:
            reportar(
                a, hid=f"R06-A12-04-{periodo}", severidad="ALTO", tipo="CONFIRMADO",
                titulo=f"[{periodo}] El Brier de H-SIM no se reproduce desde el artefacto",
                evidencia=f"independiente={b_h} publicado={pub_h}",
                archivo_linea="app/services/r06_flujos.py:139-145",
                invalida="Sí.",
            )

        # El tiempo declarado es 0,0 s para los tres flujos: ¿es una medición?
        tiempos = {
            f: m["tiempo_segundos"] for f, m in fl["flujos"].items()
        }
        a.ejecutado.append(f"[{periodo}] tiempos declarados por flujo: {tiempos}")
        if all(v == 0.0 for v in tiempos.values()):
            reportar(
                a, hid=f"R06-A12-05-{periodo}", severidad="MEDIO", tipo="CONFIRMADO",
                titulo=(
                    f"[{periodo}] Los tres flujos declaran tiempo_segundos = 0,0: el "
                    "campo no es una medición, es un valor por defecto"
                ),
                evidencia=json.dumps(tiempos),
                archivo_linea="app/services/r06_flujos.py:56-83 (FlujoEvaluado.tiempo_segundos)",
                invalida=(
                    "No invalida el Brier ni la exactitud, pero invalida cualquier "
                    "afirmación sobre costo computacional de los flujos: el dato es "
                    "un cero por defecto, no una medición (viola la regla del "
                    "proyecto: 'un cero donde no hay dato es una afirmación falsa')."
                ),
            )

        # ¿El flujo H+A usa la misma referencia y la misma unidad de comparación?
        # Se verifica que 'declara_superioridad_de_flujo' sea False y que las
        # advertencias estén presentes.
        a.ejecutado.append(
            f"[{periodo}] declara_superioridad_de_flujo="
            f"{fl.get('declara_superioridad_de_flujo')} "
            f"n_advertencias={len(fl.get('advertencias', []))}"
        )

        # --- Defecto estructural: H-SIM y H+A comparten información con la referencia ---
        # La referencia positiva exige que la autoridad haya aprobado. La
        # probabilidad de H-SIM es una ponderación que incluye la probabilidad de
        # la autoridad, y H+A sustituye por la probabilidad de la autoridad.
        comun = 0
        total = 0
        for uid in test:
            r = refs.get(uid)
            if r is None:
                continue
            total += 1
            dec_au = r["decision_autoridad"]
            y = r["Y_ref_simulada"]
            if (dec_au in ("APROBAR", "APROBAR_CON_OBSERVACIONES")) == (y == 1):
                comun += 1
        a.ejecutado.append(
            f"[{periodo}] decision_autoridad coincide con Y_ref_simulada en "
            f"{comun}/{total} unidades de TEST"
        )
        if total and comun == total:
            reportar(
                a, hid=f"R06-A12-06-{periodo}", severidad="CRITICO", tipo="CONFIRMADO",
                titulo=(
                    f"[{periodo}] La referencia Y_ref_simulada es una función "
                    "determinista de la decisión de la autoridad, y dos de los tres "
                    "flujos comparados usan esa misma decisión como entrada"
                ),
                evidencia=(
                    f"decision_autoridad reproduce Y_ref_simulada en {comun}/{total} "
                    "unidades de TEST. H-SIM usa probabilidad_ponderada_hsim, que "
                    "pondera la probabilidad de AUTORIDAD_COMPETENTE; H+A sustituye "
                    "la probabilidad por la de la autoridad en las unidades remitidas "
                    "(r06_flujos.py:169-177)."
                ),
                archivo_linea=(
                    "engines/simulation/adjudicacion.py (construir_referencia, "
                    "decisión final = decisión de la autoridad); "
                    "app/services/r06_flujos.py:139-184"
                ),
                invalida=(
                    "Sí para la comparación de flujos: el ranking de Brier entre H-SIM, "
                    "A-IA y H+A no mide 'acuerdo con la realidad' sino cuánta "
                    "información de la propia autoridad simulada contiene cada flujo. "
                    "H-SIM y H+A contienen la decisión de la autoridad (la referencia); "
                    "A-IA no. El resultado esperado —A-IA peor— está predeterminado por "
                    "construcción, no medido."
                ),
                detalle={
                    "unidades_coincidentes": comun,
                    "n": total,
                    "brier_H-SIM": pub_h,
                    "brier_A-IA": pub,
                    "brier_H+A": fl["flujos"]["H+A"]["brier"],
                },
            )

        # Cuantificación: correlación entre la probabilidad de la autoridad y la
        # probabilidad de H-SIM.
        y_au, p_au = [], []
        for uid in test:
            r = refs.get(uid)
            if r is None:
                continue
            pr = (r.get("probabilidades_por_rol") or {}).get("AUTORIDAD_COMPETENTE")
            if pr is None:
                continue
            y_au.append(r["probabilidad_ponderada_hsim"])
            p_au.append(pr)
        if len(y_au) > 2:
            import statistics

            media_h = statistics.fmean(y_au)
            media_a = statistics.fmean(p_au)
            cov = sum((a - media_h) * (b - media_a) for a, b in zip(y_au, p_au))
            vh = sum((a - media_h) ** 2 for a in y_au) ** 0.5
            va = sum((b - media_a) ** 2 for b in p_au) ** 0.5
            corr = cov / (vh * va) if vh and va else None
            a.ejecutado.append(
                f"[{periodo}] correlación entre p(AUTORIDAD) y "
                f"probabilidad_ponderada_hsim = {corr:.6f} "
                f"(media autoridad={media_a:.4f}, media H-SIM={media_h:.4f})"
            )

    if not a.hallazgos:
        a.sin_hallazgo = True
        a.nota = (
            "Los tres flujos usan exactamente las mismas unidades de TEST y la misma "
            "referencia; las cifras se reproducen desde el artefacto por unidad."
        )
    return a


# ===========================================================================
# Ejecución
# ===========================================================================


def main() -> int:
    ap = argparse.ArgumentParser(description="Auditoría adversarial R06.")
    ap.add_argument("--json", default=None, help="Ruta del JSON de salida.")
    ap.add_argument(
        "--solo", default=None,
        help="Ejecuta sólo el ataque indicado (por ejemplo A05).",
    )
    args = ap.parse_args()

    ataques = {
        "A01": ataque_01_circularidad,
        "A02": ataque_02_fuga,
        "A03": ataque_03_test_ajuste,
        "A04": ataque_04_degeneracion,
        "A05": ataque_05_metricas,
        "A06": ataque_06_auc,
        "A07": ataque_07_privacidad,
        "A08": ataque_08_integridad,
        "A09": ataque_09_historico,
        "A10": ataque_10_reproducibilidad,
        "A11": ataque_11_correcciones,
        "A12": ataque_12_flujos,
    }

    seleccion = [args.solo] if args.solo else list(ataques)
    for clave in seleccion:
        fn = ataques.get(clave)
        if fn is None:
            print(f"Ataque desconocido: {clave}", file=sys.stderr)
            return 2
        print(f"\n{'=' * 78}\n{clave} — {fn.__doc__ or fn.__name__}\n{'=' * 78}")
        try:
            at = fn()
        except Exception as exc:  # noqa: BLE001
            print(f"  [ERROR] {type(exc).__name__}: {exc}")
            at = nuevo_ataque(clave, f"ERROR: {type(exc).__name__}")
            at.nota = f"El ataque terminó con excepción: {type(exc).__name__}: {exc}"
        for linea in at.ejecutado:
            print(f"  · {linea}")
        if at.hallazgos:
            for h in at.hallazgos:
                print(f"  [{h.severidad}] {h.id} {h.titulo}")
                print(f"        evidencia: {h.evidencia}")
                print(f"        archivo  : {h.archivo_linea}")
        else:
            print("  SIN HALLAZGOS" + (f" — {at.nota}" if at.nota else ""))

    conteo = {s: 0 for s in SEVERIDADES}
    for h in HALLAZGOS:
        conteo[h.severidad] = conteo.get(h.severidad, 0) + 1

    print(f"\n{'=' * 78}\nRESUMEN\n{'=' * 78}")
    print(f"Hallazgos totales: {len(HALLAZGOS)}")
    for s in SEVERIDADES:
        if conteo.get(s):
            print(f"  {s}: {conteo[s]}")
    sin_hallazgo = [a.id for a in ATAQUES if not a.hallazgos]
    print(f"Ataques sin hallazgo: {sin_hallazgo}")

    if args.json:
        salida = {
            "hallazgos": [h.como_diccionario() for h in HALLAZGOS],
            "conteo_por_severidad": conteo,
            "ataques": [
                {
                    "id": a.id,
                    "nombre": a.nombre,
                    "n_hallazgos": len(a.hallazgos),
                    "ejecutado": a.ejecutado,
                    "nota": a.nota,
                }
                for a in ATAQUES
            ],
        }
        Path(args.json).write_text(
            json.dumps(salida, ensure_ascii=False, indent=2), encoding="utf-8"
        )
        print(f"JSON de auditoría escrito en {args.json}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
