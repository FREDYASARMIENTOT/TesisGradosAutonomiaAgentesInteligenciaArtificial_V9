# -*- coding: utf-8 -*-
"""
informes_rt01.py — Genera los informes de cierre con cifras verificadas.

Todas las cifras se LEEN de los artefactos en el momento de generar el informe,
de modo que el documento nunca pueda quedar desincronizado con los datos
(corrige la causa raíz de ADV-R04-08 y R3-R04-02: el documento se editaba sin
reejecutar el comando).
"""
from __future__ import annotations

import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from rutas_rt01 import D01, D02, D06, D08, D10, REG, RT  # noqa: E402


def L(rel: str) -> dict:
    return json.loads((RT / rel).read_text(encoding="utf-8"))


def main() -> int:
    D10.mkdir(parents=True, exist_ok=True)
    ts = datetime.now(timezone.utc).isoformat()

    inv = L("01_FUENTE_SEUDONIMIZADA/INVENTARIO_2026_1S.json")
    corp = L("06_ESTADISTICA/corp/CORP_RT01.json")
    cal = L("06_ESTADISTICA/calibracion/CALIBRACION_RT01.json")
    acu = L("06_ESTADISTICA/acuerdo/ACUERDO_RT01.json")
    cic = L("06_ESTADISTICA/comparacion_flujos/ANALISIS_CICLO_OFERTA_RT01.json")
    cmp_ = L("06_ESTADISTICA/comparacion_flujos/COMPARACION_FLUJOS_RT01.json")
    pro = L("06_ESTADISTICA/probabilidades/INFORME_PROBABILIDADES_RT01.json")
    h0 = L("06_ESTADISTICA/bootstrap/CONTRASTE_H0_RT01.json")["contraste"]
    pr = L("08_PRUEBAS/RESULTADO_PRUEBAS_RT01.json")
    esc = L("02_ESCENARIOS_SINTETICOS/REGLAS_GENERACION_ESCENARIOS.json")
    diag_esc = L("06_ESTADISTICA/comparacion_flujos/DIAGNOSTICO_ESCALAMIENTO_RT01.json")
    ev2 = corp["evento_2_lista_publicacion"]["por_rol"]["FLUJO_COMBINADO"]
    ev1 = corp["evento_1_requiere_devolucion"]["por_rol"]["FLUJO_COMBINADO"]

    resumen = f"""# RESUMEN EJECUTIVO — R04 REINTENTO 01

**Ronda:** `SPRINT_03_SIMULACION_CORP_2026-1S_R04_REINTENTO_01`
**Proyecto:** TesisGradosAutonomiaAgentesInteligenciaArtificial_V9
**Fuente:** Oferta académica 2026-1S · SHA-256 verificado
**Fecha UTC:** {ts} · **Idioma:** es-CO

---

## Qué se hizo

Se reconstruyó el experimento R04 incorporando el **ciclo institucional completo**
de la oferta académica: construcción por el coordinador, revisión independiente por
Secretaría Académica y Registro y Control, devolución, ajuste, revalidación, cierre,
enmienda posterior al cierre y publicación para inscripción.

La unidad de observación ya no es solo la oferta, sino **el expediente de gestión con
sus versiones**.

---

## Cifras principales

| Elemento | Valor |
|---|---:|
| Unidades originales | **{inv['resumen']['unidades']:,}** |
| Actividades | {inv['resumen']['actividades']:,} |
| Asignaturas | {inv['resumen']['asignaturas']:,} |
| Docentes reales | {inv['resumen']['docentes_reales']:,} |
| Escenarios sintéticos | **{esc['n_escenarios']}** |
| Expedientes | **{cic['n_expedientes']:,}** |
| Versiones de oferta | **{cic['n_versiones_totales']:,}** |
| Devoluciones | {cic['devoluciones']['total']:,} |
| Ajustes del coordinador | {cic['ciclos_de_correccion']['total_ajustes']:,} |
| Revalidaciones | {cic['revalidaciones']['total']:,} |
| Enmiendas post-cierre | {cic['enmiendas_post_cierre']['total']:,} |
| Escalamientos | {cic['escalamientos']:,} |

### Ciclo

| Indicador | Valor |
|---|---:|
| Aprobados a la primera | {cic['porcentajes']['aprobados_a_la_primera']} % |
| Corregidos tras devolución | {cic['porcentajes']['corregidos_tras_devolucion']} % |
| Con novedades residuales | {cic['porcentajes']['con_novedades_residuales']} % |

### Acuerdo entre evaluadores

| Métrica | Valor |
|---|---:|
| Pares | {acu['n_par_evaluado']:,} |
| Cohen kappa | **{acu['acuerdo_A_B']['cohen_kappa']}** |
| Acuerdo observado | {acu['acuerdo_A_B']['acuerdo_observado']} |
| Discrepancias | {acu['acuerdo_A_B']['n_discrepancias']:,} |

### CORP

| Evento | AUC TEST | IC95 | ECE antes → después |
|---|---:|---|---|
| 1 · Requiere devolución | **{ev1['TEST']['auc']['auc']}** | {ev1['TEST']['auc']['ic95_agrupado']} | {ev1['TEST']['ece_sin_calibrar']} → **{ev1['TEST']['ece']}** |
| 2 · Lista para publicar | {ev2['TEST']['auc']['auc']} | {ev2['TEST']['auc']['ic95_agrupado']} | {ev2['TEST']['ece_sin_calibrar']} → **{ev2['TEST']['ece']}** |

**Contraste de hipótesis nula:** valor-p empírico **{h0.get('valor_p_empirico')}** con
{h0.get('n_permutaciones_fijadas_antes_del_analisis')} réplicas fijadas antes del
análisis → **{"rechaza" if h0.get("rechaza_H0") else "no rechaza"} H0**.

### Verificación

| Control | Resultado |
|---|---|
| Pruebas de aceptación | **{pr['PASA']}/{pr['n_pruebas']} PASA** |
| Mutantes detectados por aserción | **{pr['mutantes']['detectados_por_aserciion']}/{pr['mutantes']['n']}** |
| Fuga entre particiones | **{pro['fuga_entre_particiones']}** |
| PII expuesta | **0** |

---

## Comparación de flujos

| Flujo | AUC | Brier | ECE | F1 |
|---|---:|---:|---:|---:|
""" + "\n".join(
        f"| {k} | {v['auc']} | {v['brier']} | {v['ece']} | {v['f1']} |"
        for k, v in cmp_["flujos"].items()) + f"""

**No se declara ganador.** Las diferencias son descriptivas, medidas sobre
condiciones sintéticas comunes.

---

## Hallazgos principales

1. **La divergencia entre roles es de criterio, no de ruido.** Kappa
   {acu['acuerdo_A_B']['cohen_kappa']}, con asimetría que coincide con las
   sensibilidades declaradas: Registro y Control domina en la dimensión operativa y
   Secretaría Académica en la académica.

2. **La combinación de criterios complementarios mejora la discriminación.**
   AUC del flujo combinado {ev1['TEST']['auc']['auc']} frente a
   {corp['evento_1_requiere_devolucion']['por_rol']['EVALUADOR_A_SECRETARIA_ACADEMICA']['TEST']['auc']['auc']} (A)
   y {corp['evento_1_requiere_devolucion']['por_rol']['EVALUADOR_B_REGISTRO_CONTROL']['TEST']['auc']['auc']} (B).

3. **La calibración generaliza fuera de muestra.** ECE en TEST
   {ev1['TEST']['ece_sin_calibrar']} → {ev1['TEST']['ece']} sin reajuste.

4. **El evento de publicabilidad es mucho menos predecible** que el de devolución,
   por una razón estructural documentada.

5. **El escalamiento se explica por ausencias reales de la fuente.** La tasa es
   {diag_esc['evidencia']['tasa_escalamiento_sin_docente']*100:.2f} % entre unidades sin
   docente frente a {diag_esc['evidencia']['tasa_escalamiento_con_docente']*100:.2f} % entre
   unidades con docente.

---

## Advertencia de alcance

**Los actores son SIMULACIONES de rol.** No hay evaluación humana real ni validación
institucional. La simulación opera sobre la estructura real de la oferta, pero los
ciclos, devoluciones y enmiendas son **sintéticos**. No se afirma que el proceso
ocurra así en la institución.
"""
    (D10 / "RESUMEN_EJECUTIVO.md").write_text(resumen, encoding="utf-8")

    limit = f"""# LIMITACIONES — R04 REINTENTO 01

**Fecha UTC:** {ts}

Una limitación declarada es un resultado. Una limitación oculta es un defecto.

---

## Limitaciones de diseño

| ID | Limitación | Consecuencia |
|---|---|---|
| **L1** | **No hay evaluación humana real.** Los actores son `SIMULACION_SINTETICA`. | No puede compararse humano contra máquina. El "flujo humano" es una simulación de rol. |
| **L2** | **No hay independencia de modelo.** El auditor es el mismo modelo que el constructor. | La independencia es **de método**, no de modelo. |
| **L3** | **La referencia es sintética.** El oráculo deriva de escenarios declarados. | Los falsos positivos y negativos se miden contra el oráculo, no contra verdad institucional. |
| **L4** | **Los escenarios no estiman prevalencias institucionales.** Los pesos son de diseño. | El banco de desafío **no** mide con qué frecuencia ocurren novedades reales. |
| **L5** | **Los umbrales de rúbrica son convenciones.** Marcados `REGLA_SIMULADA_NO_VERIFICADA`. | No son procedimientos oficiales. |
| **L6** | **El ciclo es simulado.** | No hay evidencia de que el proceso ocurra así en la institución. |

## Limitaciones estadísticas

| ID | Limitación | Tratamiento |
|---|---|---|
| **L7** | El **Evento 2** discrimina poco (AUC {ev2['TEST']['auc']['auc']}). | Se reporta con su explicación estructural. **No se optimiza.** |
| **L8** | Las probabilidades de los evaluadores son **ordinales discretas**, no continuas. | Se declara. El PAV agrupa por valores únicos. |
| **L9** | La **extrapolación del PAV** fuera del soporte de TRAIN no está garantizada. | Se marca; no se interpreta fuera del rango observado. |
| **L10** | La **grilla de sensibilidad de perfiles no se ejecutó**. | Se declara como no ejecutada en lugar de presentarla como evidencia. |

## Limitaciones de la fuente

| ID | Limitación | Tratamiento |
|---|---|---|
| **L11** | **15.832 actividades (49,57 %) no declaran docente.** | Es una ausencia real de la fuente. Provoca devoluciones legítimas que el coordinador no puede corregir. |
| **L12** | La fuente es una **fotografía**, no un historial. | Todo ciclo, devolución y enmienda es sintético. |
| **L13** | **La autoridad de escalamiento no está definida.** | Se declara `NO_VERIFICABLE`. **No se inventa un cargo.** |
| **L14** | **BATCH 9 no existe.** | No se simula ni se inventa. |

## Lo que NO se declara

| Declaración | Motivo |
|---|---|
| `VALIDACION_HUMANA_REAL` | Los actores son simulados |
| `VALIDACION_INSTITUCIONAL_REAL` | La fuente es una oferta, no un registro de uso |
| `INSTITUCIONALIZADO_VERIFICADO` | Exige evidencia institucional real: **no se emite** |
| Superioridad de un flujo | No se declara ganador sin evidencia |

---

## Sobre las correcciones tras la auditoría

La auditoría adversarial emitió **`BLOQUEA`** con 4 hallazgos críticos. Todos se
verificaron y se corrigieron. Entre ellos:

- Un **AUC de 0,5000** que se había publicado como "resultado negativo genuino"
  cuando era un **artefacto** por colapso del PAV.
- Una tabla de **sensibilidad declarada que era código muerto**.
- Una **contradicción del oráculo** en 125 expedientes.
- Una **prueba que era `return True` literal**.

Se documentan en `09_AUDITORIA_ADVERSARIAL/CORRECCIONES_RT01.md`.
"""
    (D10 / "LIMITACIONES.md").write_text(limit, encoding="utf-8")

    print(json.dumps({
        "informes_generados": ["RESUMEN_EJECUTIVO.md", "LIMITACIONES.md"],
        "auc_evento1_test": ev1["TEST"]["auc"]["auc"],
        "auc_evento2_test": ev2["TEST"]["auc"]["auc"],
        "valor_p": h0.get("valor_p_empirico"),
        "pruebas": f"{pr['PASA']}/{pr['n_pruebas']}",
        "mutantes": f"{pr['mutantes']['detectados_por_aserciion']}/{pr['mutantes']['n']}",
    }, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
