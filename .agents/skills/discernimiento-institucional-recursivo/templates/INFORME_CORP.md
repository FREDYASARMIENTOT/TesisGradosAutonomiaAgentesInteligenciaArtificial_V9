# Informe CORP — `<experiment_id>` / `<run_id>`

> Plantilla de la skill `discernimiento-institucional-recursivo`. Evalúa la **correspondencia entre
> probabilidades y frecuencias observadas**. Discriminación, clasificación y calibración son
> propiedades **distintas**: no se confunden.

## 1. Identificación

| Campo | Valor |
|---|---|
| `experiment_id` | |
| `run_id` | |
| Versión del algoritmo | |
| Perfil de dominio (versión, hash) | |
| Fecha (UTC) | |
| Evento evaluado | |

## 2. Declaración de señal

| Elemento | Valor |
|---|---|
| Señal de entrada | |
| `n_valores_distintos` | |
| ¿Se usa la palabra «probabilidad»? | SÍ / NO (con salvedad por granularidad) |
| Advertencia de granularidad | |

> Una señal con pocos valores distintos **condiciona** las medidas de calibración. Se declara.

## 3. Calibrador PAV

| Campo | Valor |
|---|---|
| Método | Regresión isotónica por PAV |
| **Partición de ajuste** | TRAIN |
| Aplicado sin reajuste a otras particiones | SÍ |
| `n_bloques` | |
| `observaciones_por_bloque` | |
| `positivos_por_bloque` | |
| `negativos_por_bloque` | |
| `monotonia_verificada` | |
| Inversiones detectadas | |
| `calibrador_degenerado` | |
| Estado si degenera | `NO_CALIBRABLE` |
| Versión del calibrador | |
| Semilla | |
| Parámetros | |
| Réplicas de estabilidad | |
| `estructura_invariante` | |

> **Si el calibrador degenera:** se publica la discriminación sobre la **señal cruda**, no sobre la
> constante.

## 4. Métricas por partición

### TRAIN

| Métrica | Valor | Método | Intervalo | Línea base constante | ¿Supera la base? |
|---|---:|---|---|---:|---|
| ECE | | | | | |
| Brier | | | | | |
| LogLoss | | | | | |
| AUC (señal cruda) | | | | — | — |
| PR-AUC | | | | — | — |
| Brier Skill Score | | | | — | — |
| Resolución | | | | — | — |
| Incertidumbre | | | | — | — |
| Fiabilidad | | | | — | — |

### VALIDATION

| Métrica | Valor | Método | Intervalo | Línea base constante | ¿Supera la base? |
|---|---:|---|---|---:|---|
| ECE | | | | | |
| Brier | | | | | |
| LogLoss | | | | | |
| AUC (señal cruda) | | | | — | — |
| PR-AUC | | | | — | — |
| Brier Skill Score | | | | — | — |

### TEST

| Métrica | Valor | Método | Intervalo | Línea base constante | ¿Supera la base? |
|---|---:|---|---|---:|---|
| ECE | | | | | |
| Brier | | | | | |
| LogLoss | | | | | |
| AUC (señal cruda) | | | | — | — |
| PR-AUC | | | | — | — |
| Brier Skill Score | | | | — | — |

### TEST_CIEGO — `RESERVADO`

> **No se consulta** para decidir cómo mejorar. Si se consulta, se registra el intento y la partición
> permanece reservada.

| Métrica | Valor | Método | Intervalo |
|---|---:|---|---|
| ECE | `RESERVADO` | | |
| Brier | `RESERVADO` | | |
| AUC (señal cruda) | `RESERVADO` | | |

## 5. Diagramas de confiabilidad

| Partición | Total de la tabla | Total declarado de la partición | ¿Coinciden? | Artefacto |
|---|---:|---:|---|---|
| TRAIN | | | | |
| VALIDATION | | | | |
| TEST | | | | |
| TEST_CIEGO | — | — | — | `RESERVADO` |

> Cada figura corresponde a **su** partición y evento. **No** se publica la curva de una partición
> bajo la etiqueta de otra.

## 6. Descomposición de Brier

| Componente | Valor |
|---|---:|
| Fiabilidad (reliability) | |
| Resolución (resolution) | |
| Incertidumbre (uncertainty) | |
| Brier total | |
| ¿La descomposición es interpretable? | |

> Una descomposición que no puede interpretarse se declara como tal; no se presenta como resultado.

## 7. Intervalos y remuestreo

| Métrica | Partición | Método | Unidad de remuestreo | Réplicas | Semilla | Grupos independientes | Intervalo |
|---|---|---|---|---|---:|---|---|
| | | | | | | | |

> **El remuestreo no constituye validación externa.** No se presenta como evidencia de generalización.

## 8. Métricas no calculables

| Métrica | Motivo | Estado |
|---|---|---|
| | | `NO_CALCULABLE` |

> Una métrica no calculable se declara con su motivo. **No se publica un cero en su lugar.**

## 9. Métricas aparentemente perfectas

| Métrica | Valor | ¿Comprobación de degeneración ejecutada? | Causa si aplica |
|---|---:|---|---|
| | | | |

Causas típicas: banco decidible por construcción · predicción de una sola clase · colapso del
calibrador · fuga entre particiones.

## 10. Declaración de correspondencia y separación

| Declaración | Valor |
|---|---|
| Discriminación medida sobre | **señal cruda** |
| Calibración medida sobre | escalera calibrada |
| ¿Comparables entre sí? | NO — magnitudes distintas |
| Partición de ajuste del calibrador | TRAIN |
| Fugas entre particiones detectadas | |

## 11. Resultados por rol, algoritmo y workflow

| Dimensión | Valor | Versión de configuración | Métricas |
|---|---|---|---|
| Por rol | | | |
| Por algoritmo | | | |
| Por workflow | | | |

## 12. Comparación entre versiones

| Versión | Partición | Métrica | Intervalo | ¿El diseño permite atribuir la diferencia? |
|---|---|---|---|---|
| | | | | |

> Una diferencia dentro de los intervalos **no** se declara superioridad.

## 13. Limitaciones

- **Limitaciones declaradas:**
- **Elementos `NO_DISPONIBLE`:**
- **Condiciones de levantamiento:**

## 14. Checklist de cierre

- [ ] La cadena `p_raw → p_modelo → p_calibrada → p_decision` está completa y sin sobrescrituras.
- [ ] PAV se ajustó solo con TRAIN y se aplicó sin reajuste.
- [ ] Se registraron bloques, observaciones y positivos/negativos por bloque.
- [ ] La monotonía se verificó.
- [ ] Se declaró `calibrador_degenerado` si corresponde.
- [ ] El AUC se midió sobre la señal cruda.
- [ ] Cada calibración tiene su línea base constante y la declaración de superación.
- [ ] Se publicó el Brier Skill Score.
- [ ] Cada figura coincide con los datos de su partición.
- [ ] Se declaró `n_valores_distintos`.
- [ ] Las métricas no calculables se declararon sin ceros sustitutos.
- [ ] Los intervalos declaran método, unidad de remuestreo, semilla y réplicas.
- [ ] TEST_CIEGO permanece reservado.
- [ ] No se afirma validación externa por el remuestreo.
