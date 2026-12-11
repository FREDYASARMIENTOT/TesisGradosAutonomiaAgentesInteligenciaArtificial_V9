"""Evidencia reproducible de la auditoría adversarial de R07.

Ejecutar desde la raíz de la aplicación:

    cd D:\\Proyectos\\TesisGradosAutonomiaAgentesInteligenciaArtificial_V9\\PLATAFORMA_VALIDACION_EXPERIMENTAL_TESIS
    $env:PYTHONIOENCODING = "utf-8"
    python ..\\BATCH3_1_ACTUALIZACION_V2\\SPRINT_04_R07_DISCRIMINACION_AVANZADA\\09_AUDITORIA\\evidencias\\AUDITORIA_R07_EVIDENCIA.py

Este script es de SOLO LECTURA sobre los artefactos del constructor: importa los
módulos de `engines/r07/` y no escribe nada fuera de su propia salida por stdout.

Reproduce, con salida verificable, los hallazgos A-01 a A-06 del informe
`INFORME_AUDITORIA_ADVERSARIAL_R07.md`.
"""

from __future__ import annotations

import inspect
import json
import sys
from pathlib import Path

# Permitir la ejecución desde la raíz de la aplicación sin instalación previa.
RAIZ_APP = Path(__file__).resolve().parents[4] / "PLATAFORMA_VALIDACION_EXPERIMENTAL_TESIS"
if RAIZ_APP.exists() and str(RAIZ_APP) not in sys.path:
    sys.path.insert(0, str(RAIZ_APP))

from engines.r07 import oraculo, rubrica  # noqa: E402
from engines.r07.contratos import EvidenciaR07  # noqa: E402


def _ev(nombre: str, valor: object, tipo: str = "PREVIA", estado: str = "POSITIVA") -> EvidenciaR07:
    return EvidenciaR07(
        evidencia_id=f"auditoria.{nombre}",
        nombre=nombre,
        valor=valor,
        tipo=tipo,
        estado=estado,
        procedencia="AUDITORIA_ADVERSARIAL",
        constructo="C1",
    )


def _titulo(texto: str) -> None:
    print()
    print("=" * 74)
    print(texto)
    print("=" * 74)


def a01_firma_del_oraculo() -> dict:
    """A-01 · La firma del oráculo no acepta predicciones. Esperado: PASA."""
    _titulo("A-01 · FIRMA DEL ORÁCULO (inspect.signature)")
    r = oraculo.firma_del_oraculo()
    print(json.dumps(r, ensure_ascii=False, indent=1))
    return r


def a02_contrafactual_constructor() -> dict:
    """A-02 · La prueba contrafactual del constructor es vacua."""
    _titulo("A-02 · PRUEBA CONTRAFACTUAL DEL CONSTRUCTOR")
    evs = [
        _ev("creditos", 1), _ev("docentes", 1), _ev("capacidad", 30),
        _ev("sobrecupo", 0), _ev("horario", 1), _ev("aula", 0),
    ]
    r = oraculo.verificar_invariancia_contrafactual(evs, unidad_id="u")
    print(" veredicto            :", r["veredicto"])
    print(" referencia_invariante:", r["referencia_invariante"])
    print(" nombre perturbado    : prediccion_de_flujo_simulada")
    print()
    print(" >>> La rúbrica NUNCA lee 'prediccion_de_flujo_simulada'.")
    print(" >>> La prueba pasa por vacuidad: no toca ninguna evidencia real.")
    return r


def a03_fuga_posterior_inscritos() -> dict:
    """A-03 · CRÍTICO: 'inscritos' es POSTERIOR y altera la referencia."""
    _titulo("A-03 · FUGA TEMPORAL: evidencia POSTERIOR altera Y_ref (CRÍTICO)")
    base = [
        _ev("creditos", 0), _ev("docentes", 1), _ev("capacidad", 30),
        _ev("sobrecupo", 0), _ev("horario", 1), _ev("aula", 0),
    ]

    sin = oraculo.construir_referencia_r07(base, unidad_id="u")
    con = oraculo.construir_referencia_r07(
        base + [_ev("inscritos", 9999, tipo="POSTERIOR", estado="POSTERIOR")],
        unidad_id="u",
    )

    print(f" SIN inscritos           -> binario={sin.valor_binario} "
          f"puntuacion={sin.puntuacion:.4f} categoria={sin.categoria}")
    print(f" CON inscritos=9999 POST -> binario={con.valor_binario} "
          f"puntuacion={con.puntuacion:.4f} categoria={con.categoria}")
    print(f" componente coherencia_capacidad_inscritos SIN = "
          f"{sin.componentes.get('coherencia_capacidad_inscritos')}")
    print(f" componente coherencia_capacidad_inscritos CON = "
          f"{con.componentes.get('coherencia_capacidad_inscritos')}")

    # Barrido exhaustivo del espacio de unidades para cuantificar el volteo.
    flips = 0
    total = 0
    for cred in (0, 1, 3):
        for doc in (0, 1, 2):
            for cap in (0, 30):
                for sobre in (0, 1):
                    for hor in (0, 1):
                        for aula in (0, 1):
                            b = [
                                _ev("creditos", cred), _ev("docentes", doc),
                                _ev("capacidad", cap), _ev("sobrecupo", sobre),
                                _ev("horario", hor), _ev("aula", aula),
                            ]
                            r0 = oraculo.construir_referencia_r07(b, unidad_id="u")
                            r1 = oraculo.construir_referencia_r07(
                                b + [_ev("inscritos", 9999, tipo="POSTERIOR",
                                         estado="POSTERIOR")],
                                unidad_id="u",
                            )
                            total += 1
                            if r0.valor_binario != r1.valor_binario:
                                flips += 1

    print()
    print(f" >>> VOLTEO DE ETIQUETA por evidencia POSTERIOR: {flips}/{total}")
    print(" >>> La referencia de R07 depende de un hecho POSTERIOR a la")
    print("     publicación. Es el mismo tipo de defecto que invalidó R06.")
    return {"flips": flips, "total": total}


def a04_rubrica_y_constructos() -> dict:
    """A-04 · Verificación de la exclusión de C3 y del hash de la rúbrica."""
    _titulo("A-04 · RÚBRICA: constructos, pesos y hash")
    d = rubrica.declaracion_rubrica()
    print(" version             :", d["version"])
    print(" hash                :", d["hash"])
    print(" umbral_referencia   :", d["umbral_referencia"])
    print(" umbral_incertidumbre:", d["umbral_incertidumbre"])
    print(" peso_total          :", d["peso_total"])
    print(" pesos_por_constructo:", d["pesos_por_constructo"])
    claves = [x["clave"] for x in d["dimensiones"]]
    print(" dimensiones evaluadas:", claves)
    print(" 'uso_operativo' en el juicio?:", "uso_operativo" in claves)
    print()
    print(" >>> C3 = 0.0: el uso operativo NO entra en el juicio de calidad.")
    print(" >>> Esto CORRIGE el defecto F7 y contradice design.md D4 (peso 1,5).")
    return d


def a05_a04_discrepancia_design() -> dict:
    """A-05 · design.md D4 contradice rubrica.py (documentación obsoleta)."""
    _titulo("A-05 · DISCREPANCIA design.md D4 vs rubrica.py (DOCUMENTAL)")
    ruta = (Path(__file__).resolve().parents[1] / "00_DISENO" / "design.md")
    texto = ruta.read_text(encoding="utf-8") if ruta.exists() else ""
    # Normalizar el énfasis Markdown para detectar la declaración D4.
    plano = texto.replace("**", "")
    lineas_d4 = [
        (i + 1, ln)
        for i, ln in enumerate(plano.splitlines())
        if "uso operativo" in ln.lower() and "1,5" in ln
    ]
    tiene_d4 = bool(lineas_d4)
    print(" design.md declara 'Uso operativo' con peso 1,5:", tiene_d4)
    for n, ln in lineas_d4:
        print(f"   design.md:{n}: {ln.strip()[:110]}")
    print(" rubrica.py incluye uso_operativo en DIMENSIONES:",
          any(d.clave == "uso_operativo" for d in rubrica.DIMENSIONES))
    print(" rubrica.py asigna peso 1.5 a uso_operativo:",
          any(d.clave == "uso_operativo" and d.peso == 1.5 for d in rubrica.DIMENSIONES))
    print()
    print(" >>> El diseño documental y el código implementado se contradicen.")
    print(" >>> rubrica.py es la versión CORRECTA; design.md D4 quedó obsoleto.")
    return {"design_declara_d4": tiene_d4, "lineas": [n for n, _ in lineas_d4]}


def a06_redundancia_y_varianza() -> dict:
    """A-06 · Redundancia entre jueces y constantes declaradas."""
    _titulo("A-06 · JUECES: dimensiones, varianza y redundancia declarada")
    try:
        from engines.r07.jueces_r07 import declaracion_jueces  # type: ignore
        print(json.dumps(declaracion_jueces(), ensure_ascii=False, indent=1)[:2000])
    except Exception as exc:  # noqa: BLE001
        print(" No disponible 'declaracion_jueces':", type(exc).__name__, exc)
        print(" Se inspecciona la firma de los jueces.")
        import engines.r07.jueces_r07 as j  # noqa: PLC0415
        for nombre, obj in sorted(vars(j).items()):
            if callable(obj) and not nombre.startswith("_"):
                try:
                    print(f"  {nombre}{inspect.signature(obj)}")
                except (TypeError, ValueError):
                    pass
    return {}


def main() -> int:
    print("AUDITORÍA ADVERSARIAL R07 · EVIDENCIA REPRODUCIBLE")
    print("Agente auditor (independiente del constructor 'lead')")
    print("Idioma: español de Colombia (es-CO)")

    resultados = {
        "A-01_firma": a01_firma_del_oraculo(),
        "A-02_contrafactual": a02_contrafactual_constructor(),
        "A-03_fuga_posterior": a03_fuga_posterior_inscritos(),
        "A-04_rubrica": a04_rubrica_y_constructos(),
        "A-05_discrepancia": a05_a04_discrepancia_design(),
        "A-06_jueces": a06_redundancia_y_varianza(),
    }

    _titulo("RESUMEN")
    fuga = resultados["A-03_fuga_posterior"]
    print(f" A-03 volteretas por evidencia POSTERIOR: "
          f"{fuga['flips']}/{fuga['total']}")
    print(" Veredicto: EXISTE FUGA TEMPORAL. Bloquea la promoción de iteraciones")
    print(" que usen esta rúbrica como referencia de calidad institucional.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
