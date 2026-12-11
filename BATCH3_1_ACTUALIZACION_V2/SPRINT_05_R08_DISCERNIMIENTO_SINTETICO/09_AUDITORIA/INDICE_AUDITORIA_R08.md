# ÍNDICE DE LA AUDITORÍA ADVERSARIAL R08

**Ronda auditada:** `R08` · **Sprint:** `SPRINT_05_R08_DISCERNIMIENTO_SINTETICO`
**Auditor:** agente `auditor-r08` (distinto del constructor)
**Independencia:** de **MÉTODO**, no de **MODELO** — no hubo revisión humana por pares
**Fecha:** 2026-12-11

---

## 1. Documentos

| Archivo | Contenido |
|---|---|
| `AUDITORIA_ADVERSARIAL_R08.md` | Informe completo (8 hallazgos, 19 verificaciones que pasan) |
| `RECONCILIACION_INFORME_JSON_R08.json` | Reconciliación automática informe ↔ JSON canónico |
| `CORRECCION_CADENA_PROBABILISTICA_R08.md` | Corrección del defecto `p_decision ≠ p_calibrada` |

## 2. Evidencia reproducible del auditor

Los scripts se conservan porque **permiten reproducir cada hallazgo**. No son archivos
temporales: son la prueba de la auditoría.

| Script | Qué verifica |
|---|---|
| `_audit_hashseed.py` / `_audit_hashseed_run.py` | **CRÍTICO-01**: reproducibilidad entre procesos y aleatorización de `hash()` |
| `_audit_repro.py` / `_audit_repro_snapshot.py` | Reproducibilidad del pipeline con semilla fija |
| `_audit_fragilidad.py` | **ALTO-03**: sensibilidad del umbral, meseta frente a pico |
| `_audit_umbral.py` | Selección del umbral y verificación de que no usa TEST |
| `_audit_fuga.py` | Fuga entre particiones y fuga temporal |
| `_audit_metricas_diff.py` | Coherencia de las métricas publicadas |
| `_audit_corp.py` | CORP: versión, partición, línea base constante |
| `_audit_f22.py` | Verificación **numérica** de la figura F22 sin inspección visual |
| `_audit_artefactos.py` | Inventario y hashes de artefactos |
| `_audit_excel.py` | Coherencia del Excel publicado con el JSON |
| `_audit_robustez.py` | Robustez del resultado |
| `_audit_final.py` | Verificación de cierre |
| `_audit_snapshot_r08/` | Snapshot congelado con SHA-256 por archivo del estado auditado |
| `_audit_r08_dump.py` | Volcado de estado (el `.json` de 10 MB es regenerable y no se conserva) |

> **Nota de proceso.** El auditor registró que el constructor modificó el motor **mientras**
> la auditoría estaba en curso, y congeló un snapshot para poder atribuir cada hallazgo a una
> revisión concreta. Ese snapshot se conserva.

## 3. Resumen de hallazgos

| Severidad | N | Estado |
|---|---:|---|
| **CRÍTICO** | 1 | **CORREGIDO** (no reproducibilidad entre procesos) |
| **ALTO** | 2 | 1 declarado (fragilidad del umbral) · 1 declarado (arquitectura inerte) |
| **MEDIO** | 3 | 1 declarado (gobernanza HITL inoperante) · 2 declarados |
| **BAJO** | 2 | Declarados |
| **SIN HALLAZGO** | 19 verificaciones que PASAN | Declaradas explícitamente |

## 4. Lo que la auditoría confirmó como correcto

Entre las verificaciones que **PASAN**, las más relevantes para la defensa del trabajo:

1. **El umbral NO se eligió con TEST.** Confirmado por tres vías independientes: trazado en
   código, recálculo del óptimo sobre TEST (11 de 648 candidatos de desarrollo coinciden a
   <1e-3, lo esperable por azar) y verificación de que `construir_ensemble` solo recibe datos
   de desarrollo.
2. **No hay fuga de particiones ni fuga temporal.**
3. **PAV se ajusta exclusivamente con TRAIN.**
4. **La independencia del oráculo es real:** forzar los flujos altera 0 unidades.
5. **La honestidad del experimento es ejemplar:** declara que es sintético, que las metas de
   calibración no se alcanzan, que B y C fallan y que el escenario A es favorable por
   construcción.

## 5. El veredicto del auditor, y qué hizo el constructor con él

> «Ningún hallazgo invalida que el objetivo se alcanzó. **Pero el valor publicado 0,7919 no es
> sostenible como cifra reproducible y estable.** La afirmación defendible es: *factibilidad
> técnica demostrada, con valor puntual no reproducible y sensible al umbral.*»

**El constructor fue más allá de ese veredicto.** Al corregir el defecto CRÍTICO-01 y
restaurar la cadena probabilística declarada, **el objetivo del 75 % dejó de alcanzarse**
(BA 0,7919 → 0,7030). El resultado favorable se perdió y **se conserva como pérdida**: no se
movió el umbral, no se retorció el calibrador y no se retiraron casos.

**Estado final:** `R08_EJECUTADO_CON_LIMITACIONES` · `R08_OBJETIVO_75_NO_ALCANZADO`.

> **Lección metodológica.** La auditoría adversarial independiente encontró un defecto que el
> constructor no vio y que invalidaba la reproducibilidad del experimento. Sin esa auditoría,
> el trabajo habría publicado como reproducible un resultado que no lo era.
