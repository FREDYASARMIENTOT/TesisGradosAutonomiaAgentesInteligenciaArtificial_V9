"""Verifica el nucleo de validacion humana R07-HV1. Script temporal."""
from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from engines.r07.estadistica_humana import (
    acuerdo_porcentual,
    desacuerdos_por_dimension,
    filtrar_utilizables,
    kappa_cohen,
    resumen_descriptivo,
    verificar_sin_metricas_invalidas,
)
from engines.r07.validacion_humana import (
    CLAS_CONSISTENTE,
    CONF_ALTA,
    CONS_PENDIENTE,
    ORIGEN_SIMULADA,
    PANEL_VALIDADORES,
    VAL_COORD_CLAUSTRO,
    VAL_COORD_QUINTA_MUTIS,
    construir_evaluacion,
    estado_global_validacion_humana,
)

print("=== 1. ESTADO GLOBAL (sin respuestas) ===")
est = estado_global_validacion_humana()
for k in ("estado", "estado_ejecucion", "n_validadores_previstos",
          "n_participacion_confirmada", "n_consentimiento_registrado",
          "n_autorizacion_etica", "n_habilitados_para_evaluar",
          "n_respuestas_reales_recibidas"):
    print(f"  {k:34s} {est[k]}")

print()
print("=== 2. NINGUN VALIDADOR ESTA HABILITADO ===")
for v in PANEL_VALIDADORES:
    print(f"  {v.id_funcional:26s} habilitado={v.habilitado_para_evaluar} "
          f"ambito={v.ambito}")

print()
print("=== 3. SIN RESPUESTAS: las metricas deben ser NO_CALCULABLE ===")
print(f"  resumen: {resumen_descriptivo([])['estado_ejecucion']}")
print(f"  acuerdo: {acuerdo_porcentual([]).como_diccionario()}")
print(f"  kappa  : {kappa_cohen([], validador_a=VAL_COORD_CLAUSTRO, validador_b=VAL_COORD_QUINTA_MUTIS).como_diccionario()}")
print(f"  desacuerdos: {desacuerdos_por_dimension([])['estado']}")

print()
print("=== 4. UNA RESPUESTA SIMULADA NO ES EVIDENCIA ===")
exp = {"id_caso": "SYN-01", "evidencias": ["creditos", "docentes"]}
sim = construir_evaluacion(
    id_caso="SYN-01", id_validador_funcional=VAL_COORD_CLAUSTRO,
    constructo="C1", clasificacion=CLAS_CONSISTENTE, confianza=CONF_ALTA,
    justificacion="Prueba de software", expediente=exp,
    origen_respuesta=ORIGEN_SIMULADA,
)
print(f"  origen              : {sim.origen_respuesta}")
print(f"  es_evidencia_utilizable: {sim.es_evidencia_utilizable}")
print(f"  filtradas de {1}: {len(filtrar_utilizables([sim]))}")
print(f"  resumen con 1 simulada: n_utilizables={resumen_descriptivo([sim])['n_evaluaciones_utilizables']} "
      f"n_simuladas_excluidas={resumen_descriptivo([sim])['n_respuestas_simuladas_excluidas']}")

print()
print("=== 5. SIN CONSENTIMIENTO, NADA ES UTILIZABLE ===")
real_sin_consent = construir_evaluacion(
    id_caso="SYN-01", id_validador_funcional=VAL_COORD_CLAUSTRO,
    constructo="C1", clasificacion=CLAS_CONSISTENTE, confianza=CONF_ALTA,
    justificacion="Sin consentimiento", expediente=exp,
    estado_consentimiento=CONS_PENDIENTE, estado_autorizacion_etica=CONS_PENDIENTE,
)
print(f"  es_evidencia_utilizable: {real_sin_consent.es_evidencia_utilizable}")
print(f"  excluidas por falta de consentimiento: "
      f"{resumen_descriptivo([real_sin_consent])['n_respuestas_sin_consentimiento_excluidas']}")

print()
print("=== 6. C3 NO SE SOMETE A JUICIO DE CALIDAD ===")
try:
    construir_evaluacion(
        id_caso="SYN-02", id_validador_funcional=VAL_COORD_CLAUSTRO,
        constructo="C3", clasificacion=CLAS_CONSISTENTE, confianza=CONF_ALTA,
        justificacion="Uso operativo", expediente=exp,
    )
    print("  PROBLEMA: acepto una evaluacion sobre C3")
except ValueError as exc:
    print(f"  OK, rechazada: {str(exc)[:80]}")

print()
print("=== 7. METRICAS PROHIBIDAS DECLARADAS ===")
v = verificar_sin_metricas_invalidas([])
for k, val in v.items():
    if isinstance(val, dict):
        print(f"  {k}: {val['estado']}")

print()
print("=== 8. HASHES DE TRAZABILIDAD ===")
print(f"  hash_expediente: {sim.hash_expediente[:16]}...")
print(f"  hash_respuesta : {sim.hash_respuesta[:16]}...")
print(f"  version_rubrica: {sim.version_rubrica}")
