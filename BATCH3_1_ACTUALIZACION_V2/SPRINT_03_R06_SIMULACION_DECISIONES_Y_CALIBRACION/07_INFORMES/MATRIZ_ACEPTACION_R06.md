# MATRIZ DE ACEPTACIÓN R06

**Sprint:** `SPRINT_03_R06_SIMULACION_DECISIONES_Y_CALIBRACION`
**Fecha:** 2026-12-10 · **Idioma:** español de Colombia (es-CO)

Cada criterio declara **estado**, **evidencia** y **archivo de soporte**. Un
criterio no se marca cumplido sin la evidencia que lo demuestra.

---

## A. Criterios de construcción

| # | Criterio | Estado | Evidencia | Soporte |
|---|---|---|---|---|
| A1 | Simulador de decisiones humanas construido y ejecutado | **CUMPLE** | 960 decisiones en cada periodo | `engines/simulation/roles.py`, `simulador.py` |
| A2 | Cada rol tiene decisiones y evidencias trazables | **CUMPLE** | `validar_trazabilidad` → PASA (0 sin reglas) | `03_RESULTADOS/VERIFICACIONES_R06.json` |
| A3 | Existe referencia independiente de las predicciones | **CUMPLE** | `no_circularidad` → PASA; contraejemplo de la auditoría | `VERIFICACIONES_R06.json` |
| A4 | Se han procesado las unidades seleccionadas | **CUMPLE** | 240 por periodo, 4.274 y 2.123 de universo | `PASO_06_PARTICIONES_R06.json` |
| A5 | Los cinco jueces han generado probabilidades | **CUMPLE** | 5 jueces × 240 unidades; 22 a 72 valores distintos | `RESULTADOS_JUECES_R06.json` |
| A6 | Las particiones están documentadas | **CUMPLE** | 147/47/46 y 148/47/45; sello SHA-256 | `PASO_06_PARTICIONES_R06.json` |
| A7 | PAV ajustado sin fuga de información | **CUMPLE** | `test_reservado` → PASA; `ajustar_pav` rechaza TEST | `VERIFICACIONES_R06.json` |
| A8 | CORP ejecutado correctamente | **CUMPLE** | Tabla de confiabilidad, descomposición de Murphy, residuo | `RESULTADOS_CORP_R06.json` |
| A9 | Brier y ECE calculados paso a paso | **CUMPLE** | Sustitución publicada término a término | `RESULTADOS_PAV_R06.json::paso_a_paso` |
| A10 | Bootstrap genera intervalos reproducibles | **CUMPLE** | 1.000 réplicas, semilla fija, IC95 % | `RESULTADOS_BOOTSTRAP_R06.json` |
| A11 | Se han comparado los tres flujos | **CUMPLE CON SALVEDAD** | Cifras publicadas; **no interpretables** (hallazgo crítico) | `COMPARACION_FLUJOS_R06.json` |
| A12 | Ejemplo de unidad analítica producido | **CUMPLE** | Unidad `11210150::1` anonimizada | `RESULTADOS_UNIDADES_R06.json` |
| A13 | Gráficas reales generadas | **CUMPLE** | **16 PNG**, todos > 10 KB | `04_GRAFICAS/` |
| A14 | Presentación PowerPoint generada | **CUMPLE** | 26 diapositivas, 810 KB, notas en todas | `06_PRESENTACION/` |
| A15 | Pruebas ejecutadas | **CUMPLE** | 102 en R06+skills; **997 en el repositorio** | `tests/r06/`, `tests/skills/` |
| A16 | Limitaciones documentadas | **CUMPLE** | 19 hallazgos de auditoría, **8 conclusiones retiradas** | `LIMITACIONES_R06.md` |
| A17 | Auditoría ha emitido resultado | **CUMPLE** | `APROBADO_CON_OBSERVACIONES` | `08_AUDITORIA/` |

---

## B. Criterios estadísticos

| # | Criterio | Estado | Evidencia |
|---|---|---|---|
| B1 | PAV ajustado **exclusivamente** con TRAIN | **CUMPLE** | Función lanza excepción con TEST; `test_reservado` PASA |
| B2 | Monotonía no decreciente | **CUMPLE** | `monotonia` → PASA en ambos periodos |
| B3 | Bloques isotónicos publicados con tamaño | **CUMPLE** | 18 bloques con `n`, positivos, negativos y frecuencias |
| B4 | Bloques pequeños identificados, no ocultos | **CUMPLE** | Campo `bloque_pequeno` y advertencia publicada |
| B5 | Detección de degeneración | **CUMPLE** | Detecta colapso, bloques insuficientes **y rango estrecho** |
| B6 | Línea base constante junto a cada medida | **CUMPLE** | `linea_base_constante` por juez |
| B7 | AUC declarado no aplicable si falta una clase | **CUMPLE** | `auc_con_aplicabilidad` devuelve `None`, nunca 0 |
| B8 | Log Loss con tratamiento del cero documentado | **CUMPLE** | `eps = 1e-15`; recuento de recortadas publicado |
| B9 | Bootstrap agrupado por unidad | **CUMPLE** | 46 grupos; prueba que difiere del bootstrap por filas |
| B10 | Intervalo que contiene el cero → mejora inconclusa | **CUMPLE** | R06A `MEJORA_RECHAZADA` en 2026-1S |

---

## C. Criterios de validez

| # | Criterio | Estado | Evidencia |
|---|---|---|---|
| C1 | No hay fuga entre particiones | **CUMPLE** | Intersección vacía; `no_fuga` PASA |
| C2 | La referencia no depende de los jueces | **CUMPLE** | Contraejemplo de la auditoría: forzar jueces no la altera |
| C3 | Los jueces no conocen la referencia | **CUMPLE** | La firma no acepta predicciones |
| C4 | Fuentes originales conservan sus hashes | **CUMPLE** | `no_modificado = True` en ambos periodos |
| C5 | R01–R05 permanecen intactas | **CUMPLE** | `git status` sin cambios en rutas históricas |
| C6 | Métricas calculadas desde resultados guardados | **CUMPLE** | Recálculo independiente por la auditoría (Δ ≤ 3,3e-7) |
| C7 | Gráficas regenerables | **CUMPLE** | `generar_graficas_r06.py` → 16/16 |
| C8 | Sin datos personales en artefactos | **CUMPLE** | 0 PII en 26 JSON y 2 Excel (verificado por auditoría) |

---

## D. Criterios incumplidos o con salvedad

Estos criterios **no se cumplen en su totalidad** y se declaran:

| # | Criterio | Estado | Motivo |
|---|---|---|---|
| D1 | Validación humana real | **NO CUMPLE** | No existen evaluadores autorizados → `VALIDACION_HUMANA_REAL_PENDIENTE` |
| D2 | Validación institucional | **NO CUMPLE** | No existe autoridad que valide → `VALIDACION_INSTITUCIONAL_PENDIENTE` |
| D3 | Estimación estable | **NO CUMPLE** | 240 unidades es **piloto**; TEST de 46 y 45 |
| D4 | El algoritmo supera la línea base | **NO CUMPLE** | No la supera en ECE (ambos periodos) ni en Brier (2026-1E) |
| D5 | Discriminación útil | **NO CUMPLE** | AUC = 0,5311, apenas sobre el azar |
| D6 | Comparación de flujos interpretable | **NO CUMPLE** | Hallazgo crítico: predeterminada por construcción |
| D7 | Regularización de bloques operante | **NO CUMPLE** | `n_min_bloque = 0`, `fusiones = 0` en ambos periodos |
| D8 | TEST permaneció reservado | **NO CUMPLE** | Se consumió en la decisión de promoción de R06A |
| D9 | Generalización empírica | **NO CUMPLE** | Solo generalidad **estructural** |
| D10 | Independencia de modelo del auditor | **NO CUMPLE** | Auditoría de método, no de modelo |

---

## E. Estados declarados

| Estado | Valor | Justificación |
|---|---|---|
| Simulación | `SIMULACION_EJECUTADA` | 960 decisiones trazables por periodo |
| Evaluación estadística | `EVALUACION_ESTADISTICA_EJECUTADA` | PAV, CORP, Brier, ECE, LogLoss, AUC, bootstrap |
| Validación humana | `VALIDACION_HUMANA_REAL_PENDIENTE` | Sin evaluadores reales |
| Validación institucional | `VALIDACION_INSTITUCIONAL_PENDIENTE` | Sin autoridad competente real |
| **`R06_VALIDADO`** | **NO SE DECLARA** | Solo existe una simulación |

---

## F. Declaraciones prohibidas verificadas

| Declaración | ¿Se emitió? |
|---|---|
| `VALIDACION_HUMANA_REAL` | **NO** |
| `VALIDACION_INSTITUCIONAL_REAL` | **NO** |
| `INSTITUCIONALIZADO_VERIFICADO` | **NO** |
| `GENERALIZACION_EMPIRICA_ENTRE_DOMINIOS` | **NO** |
| `SUPERIORIDAD_DE_UN_FLUJO` | **NO** |

---

## G. Resumen cuantitativo

| Categoría | Cumple | Con salvedad | No cumple |
|---|---:|---:|---:|
| Construcción (A) | 16 | 1 | 0 |
| Estadísticos (B) | 10 | 0 | 0 |
| Validez (C) | 8 | 0 | 0 |
| Declarados (D) | — | — | 10 |
| **Total** | **34** | **1** | **10** |

**Veredicto:** R06 **cumple los criterios de ejecución** (34 de 35) y **declara
explícitamente los 10 criterios que no cumple**, todos ellos relativos a validez
externa, utilidad empírica o interpretabilidad — no a la ejecución del
procedimiento.

---

## H. Trazabilidad de esta matriz

| Evidencia citada | Archivo |
|---|---|
| Verificaciones de validez | `03_RESULTADOS/VERIFICACIONES_R06.json` |
| Métricas y bloques | `03_RESULTADOS/RESULTADOS_PAV_R06.json` |
| Decisión R06A | `03_RESULTADOS/PASO_10_MEJORA_R06A.json` |
| Hallazgos críticos | `08_AUDITORIA/AUDITORIA_ADVERSARIAL_R06.md` |
| Conclusiones retiradas | `07_INFORMES/LIMITACIONES_R06.md` §9 |
| Conteo de pruebas | Salida de `python -m pytest` |
| Gráficas | `04_GRAFICAS/` (16 PNG) |
| Presentación | `06_PRESENTACION/` (26 diapositivas) |
