# CRITERIOS DE ACEPTACIÓN R07

**Sprint:** `SPRINT_04_R07_DISCRIMINACION_AVANZADA`
**Fecha:** 2026-12-10 · **Idioma:** español de Colombia (es-CO)

Cada criterio declara: **qué se exige**, **cómo se verifica** y **qué ocurre si
falla**. Los criterios se congelan **antes** de ejecutar R07.

---

## A. Criterios de referencia (bloqueantes)

| # | Criterio | Verificación | Si falla |
|---|---|---|---|
| A1 | La referencia **no** es función determinista de la decisión de autoridad | Publicar la tasa de discrepancia; debe ser > 0 | **DETENER R07** |
| A2 | La correlación entre `Y_ref_R07` y la decisión de autoridad es < 1,0 y se publica | Medición directa | **DETENER R07** |
| A3 | `construir_referencia_R07` no acepta predicciones en su firma | Inspección de firma por prueba | **DETENER R07** |
| A4 | La referencia no depende de **ningún** flujo (H-SIM, A-IA, H+A, autoridad) | Contraejemplo: forzar todos los flujos y verificar que la referencia no cambia | **DETENER R07** |
| A5 | La rúbrica es explícita, versionada y publicada con sus reglas | Documento y JSON | No se puede evaluar |
| A6 | La relación de la rúbrica con el uso observado se **mide y se declara** | AUC(rúbrica \| ocupación) y prevalencias por banda | Se declara la contradicción |

---

## B. Criterios de independencia y no fuga

| # | Criterio | Verificación | Si falla |
|---|---|---|---|
| B1 | Permutar etiquetas lleva a los modelos a AUC ≈ 0,5 | Prueba de permutación (≥ 100 repeticiones) | **Fuga confirmada: DETENER** |
| B2 | Ninguna característica predictora es función de la etiqueta | Inspección de la regla generadora + prueba | Se elimina la característica |
| B3 | Ninguna característica constante entra al modelo | `valores_distintos > 1` en la muestra | Se elimina |
| B4 | El ciego final no participa en ninguna decisión | `verificar_test_reservado` sobre todas las iteraciones | Se invalida la evaluación |
| B5 | Las transformaciones se ajustan **solo** con datos de desarrollo | Inspección + prueba | Se reajusta |

---

## C. Criterios de datos

| # | Criterio | Verificación | Si falla |
|---|---|---|---|
| C1 | La fuente original conserva su hash | SHA-256 antes y después | **DETENER** |
| C2 | El dataset derivado declara linaje, versión, hash y transformaciones | Manifiesto | No se publica |
| C3 | N = 100 unidades analíticas, o el tamaño real declarado | Conteo | Se declara |
| C4 | No se duplican unidades ni se sobremuestrean dependientes | Verificación de unicidad | Se corrige |
| C5 | Se declara el balance de clases y la prevalencia | Conteo | Se declara |
| C6 | Se documenta la distribución de las 100 unidades entre periodos | Conteo | Sin comparaciones por periodo |

---

## D. Criterios de evaluación

| # | Criterio | Verificación | Si falla |
|---|---|---|---|
| D1 | La selección de modelo usa **solo** desarrollo | Trazabilidad de decisiones | Se invalida |
| D2 | El ciego se evalúa **una sola vez** | Registro de ejecución | Se invalida |
| D3 | Se publican las seis referencias obligatorias | Tabla comparativa | No se publica la métrica |
| D4 | Una métrica no aplicable se explica | Campo `motivo_no_aplicable` | No se publica un cero |
| D5 | Discriminación y calibración se reportan separadas | Secciones distintas | Se corrige |
| D6 | Se publican distribuciones bootstrap, no solo el IC | Serie de réplicas | Se publica |
| D7 | La descomposición CORP se publica para todos los modelos | `paso_a_paso` por modelo | Se publica |

---

## E. Criterios de iteración

| # | Criterio | Verificación | Si falla |
|---|---|---|---|
| E1 | Máximo tres iteraciones de mejora | Conteo | Se detiene |
| E2 | Cada iteración declara hipótesis y condición de rechazo **antes** | Documento previo | No se ejecuta |
| E3 | Cada iteración produce decisión explícita | `ACEPTADA`/`RECHAZADA`/`NO_CONCLUYENTE` | Se declara |
| E4 | Se conservan todas las versiones, incluidas las rechazadas | Artefactos en disco | Se conserva |
| E5 | No se modifica la referencia para mejorar métricas | Hash de la referencia constante entre iteraciones | **DETENER** |

---

## F. Criterios de resultados

| # | Criterio | Verificación | Si falla |
|---|---|---|---|
| F1 | Los dos escenarios se reportan **separados** y etiquetados | Secciones distintas | Se corrige |
| F2 | **No** se presenta el AUC institucional como validación del algoritmo | Revisión del informe | Se retira la afirmación |
| F3 | Los resultados sintéticos se rotulan `SIMULACION_SINTETICA_CONTROLADA` | Etiqueta en todo artefacto | Se corrige |
| F4 | Se declara si la rúbrica contradice el uso observado | Medición publicada | Se declara |
| F5 | Se declara toda métrica desfavorable | Publicación de AUC < 0,60 si ocurre | Se publica |

### Sobre el objetivo AUC ≥ 0,90

| Escenario | Objetivo | Estatus del criterio |
|---|---|---|
| **B — Benchmark sintético controlado** | **AUC ≥ 0,90** | **Criterio de éxito** del diseño |
| **A — Datos institucionales derivados** | Sin objetivo numérico | **Prohibido** presentarlo como validación: `creditos` sola ya da 0,9229 y la mejora sería tautológica |

**Un AUC de 1,00 obtenido por fuga, circularidad o ajuste de etiquetas es un
fracaso metodológico.** Una mejora moderada, reproducible y explicada es
preferible a una cifra excelente pero artificial.

---

## G. Criterios de auditoría

| # | Criterio | Verificación | Si falla |
|---|---|---|---|
| G1 | El auditor es un agente **distinto** del constructor | Registro de identidad | Se repite |
| G2 | La auditoría se emite sobre hash congelado | Hash publicado | Sin validez |
| G3 | El constructor no modifica artefactos durante la auditoría | `git status` y hash | Se repite |
| G4 | Una refutación crítica bloquea la promoción | Estado de la iteración | No se promueve |
| G5 | Se declara el alcance de la independencia | Sección explícita | Se declara |

---

## H. Criterios de integridad

| # | Criterio | Verificación | Si falla |
|---|---|---|---|
| H1 | R01–R06 y R06A permanecen intactas | `git diff` sobre rutas históricas | **DETENER** |
| H2 | `openspec/specs/` permanece intacto | `git diff` | **DETENER** |
| H3 | El change `sprint-04-evolucion-skills-frontend` no se modifica | `git diff` | **DETENER** |
| H4 | R07 usa una estructura **independiente** | Rutas distintas | Se corrige |
| H5 | Sin datos personales en artefactos | Búsqueda de PII | No se publica |
| H6 | Sin `git push` | Historial de comandos | No se publica |
| H7 | Sin archivos sensibles versionados | `git status` | Se excluyen |

---

## I. Condiciones para DETENER el experimento

R07 se detiene y se reporta el motivo si ocurre cualquiera de estas:

| # | Condición | Acción |
|---|---|---|
| 1 | La referencia resulta circular (A1–A4) | Se corrige el diseño y se reinicia |
| 2 | La permutación de etiquetas no cae a AUC ≈ 0,5 (B1) | Fuga confirmada |
| 3 | El ciego se consumió antes de la evaluación final (B4) | Se invalida y se reporta |
| 4 | La fuente original cambió de hash (C1) | Se detiene |
| 5 | Se modificó la referencia entre iteraciones (E5) | Se detiene |
| 6 | N < 30 unidades con ambas clases | No hay evaluación posible |
| 7 | Una refutación crítica sin resolver (G4) | La iteración no se promueve |

---

## J. Criterios que R07 NO puede satisfacer

Se declaran desde el diseño:

| # | Criterio | Motivo |
|---|---|---|
| J1 | Validación humana real | No hay evaluadores autorizados |
| J2 | Validación institucional | Una rúbrica no es una decisión de autoridad |
| J3 | Generalización empírica a otros dominios | Se demuestra generalidad estructural, no empírica |
| J4 | Estimación estable con N=100 | Los intervalos serán anchos; se presentan como piloto |
| J5 | Relación causal con calidad educativa | La evidencia disponible no la sostiene |

---

## K. Estados finales posibles

| Estado | Condición |
|---|---|
| `R07_DISENO_PROPUESTO_PENDIENTE_APROBACION` | **Estado actual** |
| `R07_EJECUTADO_CON_DISCRIMINACION_UTIL` | Benchmark AUC ≥ 0,90 **y** escenario A declarado como tautológico |
| `R07_EJECUTADO_CON_DISCRIMINACION_PARCIAL` | Benchmark AUC entre 0,70 y 0,90 |
| `R07_EJECUTADO_SIN_DISCRIMINACION` | Benchmark AUC < 0,70 |
| `R07_DETENIDO_POR_REFERENCIA_NO_INDEPENDIENTE` | Falla A1–A4 |
| `R07_DETENIDO_POR_FUGA` | Falla B1 |

**Ningún estado incluye `VALIDADO`.**

---

## L. Trazabilidad

| Criterio | Fuente de la medición |
|---|---|
| A1–A2, umbrales de autoridad | `scripts/auditoria_r07_diagnostico_r06.py` |
| A6, relación de la rúbrica con el uso | `scripts/verificacion_honestidad_r07.py` |
| C1–C3, varianza de características | `scripts/estudio_viabilidad_r07.py` |
| Circularidad de R06 | `scripts/auditoria_r07_aleatoriedad.py` |
| Inconsistencias heredadas | `scripts/auditoria_r07_consistencia.py` |
