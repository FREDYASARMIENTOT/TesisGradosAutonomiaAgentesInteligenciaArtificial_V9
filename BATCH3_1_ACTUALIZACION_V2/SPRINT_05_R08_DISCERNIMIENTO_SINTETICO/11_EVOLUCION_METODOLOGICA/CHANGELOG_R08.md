# CHANGELOG — R08 · Discernimiento sintético y evaluación integral

**Repositorio:** `TesisGradosAutonomiaAgentesInteligenciaArtificial_V9`
**Sprint:** `SPRINT_05_R08_DISCERNIMIENTO_SINTETICO` · **Ronda:** `R08`
**Estado:** `R08_EJECUTADO_SINTETICO` · **Fecha:** 2026-12-11

---

## [R08] Discernimiento sintético y evaluación integral

### Objetivo

Demostrar la factibilidad técnica de la arquitectura integrada de discernimiento
institucional en un mundo sintético explícito (`R08_SYNTHETIC_OFFERING_WORLD`), y
determinar bajo qué condiciones supera el 75 % de rendimiento en un TEST reservado e
independiente.

### Motivo

R07 cerró con un AUC de **1,0** y error estándar **0,0** que **no medían rendimiento del
algoritmo**: su referencia era una rúbrica determinista sobre las **mismas evidencias** que
el clasificador consumía, 97,94 % reproducible por una sola regla. Además, dos de sus cinco
jueces eran la misma constante (`valores_distintos = 1`, correlación mutua `1,0`) y su
bootstrap publicado fue por filas pese a existir agrupamiento.

R08 no repite el experimento sobre datos sintéticos: **cambia la naturaleza de la
referencia** y **construye la variación de los jueces por diseño**.

### Cambios propuestos e implementados

| # | Cambio | Sustituye a | Hallazgo que corrige |
|---|---|---|---|
| 1 | Referencia desde **estados latentes independientes** | Rúbrica determinista sobre las mismas evidencias | H-01 circularidad |
| 2 | **Bootstrap agrupado** con 584 grupos (180 poblados) | Bootstrap de filas con 73 grupos (6 poblados) | H-02 |
| 3 | **Cinco jueces que varían** por diseño | Dos jueces constantes con correlación 1,0 | H-03 |
| 4 | **Roles humanos simulados** declarados como tales | Instrumento preparado sin ejecutar | H-04 |
| 5 | **CORP** como procedimiento versionado | Ausencia de artefacto CORP | Brecha R07 |
| 6 | **Reconciliación automática** informe ↔ JSON | Verificación manual | H-05 |
| 7 | **Docentes sintéticos** con identidad | Conteo tratado sin identidad | H-06 |
| 8 | **Unidad construida** desde 62.297 registros | Tabla ya agregada | Trazabilidad |

### Componentes afectados

**Código nuevo (`engines/r08/`):**

| Módulo | Responsabilidad |
|---|---|
| `contratos.py` | Contratos de datos y constantes del experimento |
| `mundo_sintetico.py` | `R08_SYNTHETIC_OFFERING_WORLD`: 10 tipos de registro de origen |
| `agregador.py` | `R08_UNIT_AGGREGATOR`: consolidación y trazabilidad |
| `evidencias.py` | Reconstrucción de evidencias y **guarda temporal integrada** |
| `oraculo.py` | `Y_REF_SYNTHETIC_R08` desde estados latentes |
| `roles_humanos.py` | 4 roles **simulados** con competencia acotada |
| `jueces.py` | 5 jueces con especialidad diferenciada |
| `ensemble.py` | Ponderación convexa, selección de umbral y ablación |
| `particiones.py` | Particiones por grupos y **acta del ciego** |
| `pav.py` | Regresión isotónica paso a paso |
| `corp.py` | Evaluación CORP con línea base constante |
| `metricas.py` | Discriminación y calibración separadas |
| `bootstrap_r08.py` | Bootstrap agrupado con vector de réplicas |
| `pipeline.py` | Los **diez pasos integrados** |
| `exportadores.py` | Excel de 16 hojas y manifiestos |
| `figuras.py` | 25 figuras desde el JSON |

**Regla de no regresión:** **ningún módulo de `engines/r07/` fue modificado.** R08 es
aditivo.

**Scripts nuevos:** `ejecutar_r08.py`, `generar_entregables_r08.py`, `reconciliar_r08.py`.

**Pruebas nuevas:** `tests/r08/test_nucleo_r08.py` — **66 pruebas, todas en verde.**

### Datasets sintéticos creados

| Dataset | Filas | Formato |
|---|---:|---|
| `REGISTROS_ORIGEN_R08` | 62.297 | Parquet + CSV |
| `UNIDADES_ANALISIS_R08` | 4.000 | Parquet + CSV |
| `RELACIONES_UNIDAD_DOCENTE_R08` | 3.800+ | Parquet + CSV |
| `EVIDENCIAS_R08` | 68.000 | CSV |
| `DECISIONES_HUMANAS_SIMULADAS_R08` | 16.000 | Parquet + CSV |
| `PROBABILIDADES_JUECES_R08` | 4.000 | Parquet + CSV |
| `TRAYECTORIA_10_PASOS_R08` | 40.000 | Parquet + CSV |
| `RESULTADOS_FINALES_R08` | 4.000 | Parquet + CSV |
| `REPLICAS_BOOTSTRAP_R08` | 1.000 | Parquet + CSV |
| `MUESTRA_30_UNIDADES_R08` | 30 | CSV |

**Todos los datasets son `SYNTHETIC`** con `is_real_institutional_record = false`.

### Métricas nuevas

| Métrica | Valor en TEST (escenario A) |
|---|---:|
| AUC-ROC | **0,8059** |
| Balanced Accuracy | **0,7919** |
| Macro-F1 | **0,7870** |
| MCC | 0,5794 |
| PR-AUC | 0,7957 |
| Brier (calibrado) | 0,1813 |
| ECE (calibrado) | 0,0864 |
| Log Loss (calibrado) | 0,7031 |

**Veredicto: `R08_OBJETIVO_75_ALCANZADO_EN_TEST_SINTETICO`**, con el **límite inferior del
IC95 agrupado por encima de 0,75** en las tres métricas.

Los escenarios B (BA 0,6559) y C (BA 0,5817) **no alcanzan** el umbral y se publican sin
alteración.

### Pruebas

| Suite | Resultado |
|---|---|
| `tests/r08/test_nucleo_r08.py` | **66 passed** |
| Validación OpenSpec | **is valid** (exit 0) |
| Reconciliación informe ↔ JSON | **100 % (56/56 cifras)** |

### Auditorías

- **Auditoría previa de R07:** `00_AUDITORIA_PREVIA/AUDITORIA_PREVIA_R07_PARA_R08.md`.
- **Auditoría adversarial de R08:** `09_AUDITORIA/AUDITORIA_ADVERSARIAL_R08.md`, por un
  agente **distinto** del constructor. Independiente de **método**, no de **modelo**.
- **Resolución de hallazgos:** `09_AUDITORIA/RESOLUCION_HALLAZGOS_R08.md`.

### Limitaciones declaradas

1. Resultados **sintéticos**: no son validación institucional ni humana real.
2. **Roles humanos simulados**: ninguna persona participó.
3. **Generalización empírica no demostrada.**
4. Solo **tres de cinco jueces** aportan señal marginal; J3 contribuye cero y J5 reduce el AUC.
5. Las **metas de calibración no se alcanzan** (Brier 0,1813 vs. 0,15; ECE 0,0864 vs. 0,05).
6. El resultado **depende del umbral** (0,7142), seleccionado en desarrollo.
7. **379 docentes compartidos** entre TRAIN y TEST en la partición principal.
8. Sin revisión humana por pares.

### Riesgos

| Riesgo | Severidad | Mitigación aplicada |
|---|---|---|
| Reproducir la circularidad de R07 | Crítico | Prueba de independencia: forzar flujos altera **0** unidades |
| Presentar la simulación como validación humana | Crítico | Rótulos `SIMULADO` + `ValueError` estructural |
| Pérdida de R07 por operación Git | Crítico | **0** commits, **0** operaciones destructivas |
| Uso del TEST en decisiones de diseño | Crítico | Umbral y pesos solo en desarrollo; acta del ciego con `RuntimeError` |
| Referencia degenerada | Alto | Verificación de ambas clases antes de evaluar |

### Estado OpenSpec

`openspec/changes/sprint-05-r08-discernimiento-sintetico/` — **validado** (`openspec
validate` → *is valid*). Artefactos: `proposal.md`, `design.md`, `tasks.md` y **6 deltas**
de especificación.

### Declaraciones prohibidas NO emitidas

```
VALIDACION_HUMANA_REAL · VALIDACION_INSTITUCIONAL_REAL · INSTITUCIONALIZADO_VERIFICADO
GENERALIZACION_EMPIRICA_ENTRE_DOMINIOS · SUPERIORIDAD_DE_UN_FLUJO · R08_VALIDADO
```

### Preparación para GitHub

Los cambios están **en el árbol de trabajo, sin confirmar**. Conforme a las restricciones
del repositorio y del prompt maestro, **no se ejecutó `git commit`, `git push`, `git reset`,
`git clean` ni cambio de rama.**

**R01–R07 permanecen intactas.** Los hashes SHA-256 de los 8 artefactos críticos de R07
fueron registrados antes de cualquier escritura y no cambiaron.

**No se incluyen** datasets sensibles, información personal, `.env`, secretos, tokens,
credenciales ni archivos temporales.

---

## Historial de rondas

| Ronda | Estado | Resultado principal |
|---|---|---|
| R06 | Cerrada | Simulación de decisiones y calibración |
| R07 | Cerrada con hallazgos | Discriminación avanzada · AUC 1,0 **tautológico** declarado |
| **R08** | **Ejecutada (sintética)** | **Objetivo del 75 % alcanzado en TEST sintético, con circularidad corregida** |

> Los registros históricos de R07 **no se alteraron**. Su AUC de 1,0 permanece publicado
> como lo que es: reproducibilidad de una regla determinista.
