"""Verificación consolidada de R07 — evidencia reproducible de los hallazgos.

Consolida las comprobaciones que sustentan las afirmaciones de R07. Se conserva
como evidencia: cada bloque imprime el comando lógico, el resultado y su
interpretación.

Uso:
    python scripts/verificar_r07.py            # todas las verificaciones
    python scripts/verificar_r07.py --rapida   # omite las que leen Excel completo
"""
from __future__ import annotations

import argparse
import inspect
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from engines.r07.contratos import CaracteristicaDerivada, EvidenciaR07
from engines.r07.discriminador import validar_constructos
from engines.r07.jueces_r07 import JUECES, analizar_jueces, ejecutar_jueces
from engines.r07.oraculo import (
    construir_referencia_r07,
    declaracion_oraculo,
    firma_del_oraculo,
    verificar_independencia_temporal_rubrica,
    verificar_invariancia_contrafactual,
)
from engines.r07.rubrica import (
    DIMENSIONES,
    declaracion_rubrica,
    hash_rubrica,
    pesos_por_constructo,
)
from engines.r07.simulacion_r07 import verificar_determinismo


def ev(n, v, t="PREVIA", e="POSITIVA", c="C1"):
    return EvidenciaR07(
        evidencia_id="v." + n, nombre=n, valor=v, tipo=t, estado=e,
        procedencia="VERIFICACION_R07", constructo=c,
    )


def completa():
    return [
        ev("creditos", 3), ev("docentes", 2), ev("capacidad", 30),
        ev("sobrecupo", 0, c="C2"), ev("horario", 1, c="C2"), ev("aula", 1, c="C2"),
    ]


def titulo(n, t):
    print()
    print("=" * 78)
    print(f"{n}. {t}")
    print("=" * 78)


def v1_firma():
    titulo(1, "FIRMA DEL ORACULO: no acepta predicciones (independencia estructural)")
    r = firma_del_oraculo()
    print(f"   parametros reales      : {r['parametros']}")
    print(f"   prohibidos presentes   : {r['parametros_prohibidos_presentes']}")
    print(f"   VEREDICTO              : {r['veredicto']}")
    try:
        construir_referencia_r07(completa(), probabilidades=[0.9])  # type: ignore[call-arg]
        print("   PROBLEMA: acepto un argumento prohibido")
    except TypeError as exc:
        print(f"   inyeccion rechazada    : TypeError ({str(exc)[:60]}...)")


def v2_temporalidad():
    titulo(2, "TEMPORALIDAD: ninguna dimension consume evidencia POSTERIOR (A-01)")
    req = sorted({e for d in DIMENSIONES for e in d.evidencias_requeridas})
    print(f"   evidencias requeridas  : {req}")
    print(f"   'inscritos' requerida? : {'inscritos' in req}")
    con_post = completa() + [ev("inscritos", 25, "POSTERIOR", "POSTERIOR", "C3")]
    r = verificar_independencia_temporal_rubrica(con_post)
    print(f"   posteriores presentes  : {r['evidencias_posteriores_presentes']}")
    print(f"   interseccion prohibida : {r['interseccion_prohibida']}")
    print(f"   VEREDICTO              : {r['veredicto']}")
    cf = verificar_invariancia_contrafactual(completa())
    print(f"   contrafactual          : {cf['veredicto']} (invariante={cf['referencia_invariante']})")


def v3_filtro():
    titulo(3, "FILTRO PREDICTIVO: comprueba constructo Y temporalidad")
    r = validar_constructos([
        CaracteristicaDerivada(nombre="ok", valor=0.5, constructo="C1", origen="j"),
        CaracteristicaDerivada(nombre="c3", valor=0.5, constructo="C3", origen="p"),
        CaracteristicaDerivada(
            nombre="c2_posterior", valor=0.5, constructo="C2", origen="p",
            tipo="POSTERIOR",
        ),
    ])
    print(f"   condiciones verificadas: {r['condiciones_verificadas']}")
    print(f"   permitidas             : {r['permitidas']}")
    for x in r["rechazadas"]:
        print(f"   rechazada              : {x['nombre']} ({x['motivo']})")


def v4_constructos():
    titulo(4, "CONSTRUCTOS: el uso operativo no integra el juicio de calidad")
    p = pesos_por_constructo()
    print(f"   pesos por constructo   : {p}")
    print(f"   C3 en el juicio        : {p['C3']}  <- debe ser 0.0")
    d = declaracion_rubrica()
    print(f"   umbral                 : {d['umbral_referencia']}")
    print(f"   dimensiones esenciales : {d['dimensiones_esenciales']}")
    print(f"   hash rubrica           : {hash_rubrica()}")


def v5_decision():
    titulo(5, "DECISION DEL ORACULO: separa clases y respeta la ausencia")
    casos = {
        "completa": completa(),
        "sin evidencia": [],
        "esenciales fallidas": [
            ev("creditos", 0), ev("docentes", 0), ev("capacidad", 30),
            ev("sobrecupo", 0, c="C2"), ev("horario", 1, c="C2"),
        ],
        "creditos ausente (no negativa)": [
            ev("creditos", None, e="AUSENTE"), ev("docentes", 2), ev("capacidad", 30),
            ev("sobrecupo", 0, c="C2"), ev("horario", 1, c="C2"),
        ],
    }
    for nombre, evs in casos.items():
        r = construir_referencia_r07(evs, unidad_id="x")
        print(f"   {nombre:32s} bin={r.valor_binario} punt={r.puntuacion:.4f} "
              f"incert={r.incertidumbre:.2f} {r.categoria}")


def v6_determinismo():
    titulo(6, "DETERMINISMO: la trayectoria no depende del azar (R06 fallaba esto)")
    evs = completa() + [ev("demanda_estimada", 18)]
    r = verificar_determinismo(evs, repeticiones=5)
    print(f"   repeticiones           : {r['n_repeticiones']}")
    print(f"   firmas identicas       : {r['determinista']}")
    print(f"   VEREDICTO              : {r['veredicto']}")


def v7_real():
    titulo(7, "DATOS REALES: guarda de temporalidad y tautologia del AUC")
    from app.services.oferta_reader import LectorOferta, localizar_fuentes
    from app.services.r07_adaptador import adaptar_unidad

    fuentes = localizar_fuentes()["encontradas"]
    ruta = next(v for k, v in fuentes.items() if "1S" in k.upper())
    lector = LectorOferta(ruta)

    fallos, n = 0, 0
    etiquetas, doc = [], []
    for uid in sorted(lector.unidades())[:300]:
        campos = lector.campos_de_unidad(uid)
        if not campos.get("disponible"):
            continue
        _, evs = adaptar_unidad(
            uid, campos, periodo=campos.get("periodo") or "2026-1S",
            id_asignatura=campos.get("id_asignatura") or "",
            grupo=campos.get("grupo") or "",
        )
        n += 1
        g = verificar_independencia_temporal_rubrica(evs)
        if g["veredicto"] != "PASA":
            fallos += 1
        etiquetas.append(construir_referencia_r07(evs, unidad_id=uid).valor_binario)
        # Se usa la BANDERA CRUDA, no la salida del juez: el juez aplica una
        # sigmoide y comprimirla contra 0,5 daria un acuerdo espurio.
        doc.append(1 if (campos.get("n_docentes_distintos") or 0) > 0 else 0)

    print(f"   unidades verificadas   : {n}")
    print(f"   fallos de temporalidad : {fallos}")
    print(f"   VEREDICTO              : {'PASA' if fallos == 0 else 'NO_CUMPLE'}")

    acuerdo = sum(1 for a, b in zip(doc, etiquetas) if a == b) / len(etiquetas)
    print(f"   acuerdo regla 'docentes>0' con la referencia: {acuerdo:.4f} (n={n})")
    print("   NOTA: el corte por prefijo ordenado NO es una muestra aleatoria; la")
    print("   cifra publicada en los informes es la del UNIVERSO COMPLETO: 0,9794.")
    if acuerdo > 0.95:
        print("   -> TAUTOLOGIA CONFIRMADA: el AUC alto mide reconstruir la regla,")
        print("      no calidad institucional independiente.")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--rapida", action="store_true", help="omite verificaciones sobre Excel")
    args = ap.parse_args()

    print("VERIFICACION CONSOLIDADA DE R07")
    print(f"Nucleo: {declaracion_oraculo()['identificador']} · "
          f"rubrica {declaracion_rubrica()['version']}")

    v1_firma()
    v2_temporalidad()
    v3_filtro()
    v4_constructos()
    v5_decision()
    v6_determinismo()
    if not args.rapida:
        v7_real()

    print()
    print("=" * 78)
    print("Todas las verificaciones estructurales de R07 completadas.")
    print("=" * 78)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
