# Delta — jueces-diferenciados-y-ensemble-r08

**Capacidad nueva.** Añadida por el change `sprint-05-r08-discernimiento-sintetico`.

Esta capacidad corrige el hallazgo H-03 de la auditoría previa de R08: en R07 los jueces
`J4_COMPLETITUD_EFECTIVA` y `J5_INTEGRIDAD_REFERENCIAS` presentaban `valores_distintos = 1`,
desviación 0,0 y correlación mutua 1,0, es decir, eran la misma constante.

---

## ADDED Requirements

### Requirement: Cinco jueces con especialidad, sensibilidad y cobertura diferenciadas

El sistema SHALL construir cinco jueces artificiales cuyas especialidades cubran en conjunto:
identificación del contenido, procedencia de la evidencia, relaciones y coherencia, condiciones
normativas y operativas previas, y temporalidad, contradicciones, incertidumbre y gobernanza.

La variación de cada juez SHALL proceder de su especialización, su sensibilidad, su cobertura de
evidencias y su error simulado.

#### Scenario: Todo juez produce más de un valor

- **DADO** el conjunto de juicios emitidos por los cinco jueces
- **CUANDO** se cuentan los valores distintos por juez
- **ENTONCES** cada juez presenta más de un valor distinto y la verificación se publica

#### Scenario: La especialidad se declara y se respeta

- **DADO** la definición de cada juez
- **CUANDO** se inspeccionan las evidencias que consume
- **ENTONCES** cada juez declara su especialidad y consume las evidencias de su ámbito

### Requirement: Ningún juez usa el uso operativo posterior como criterio

El sistema NO SHALL emplear el uso operativo posterior a la publicación como criterio de calidad
normativa o semántica en ningún juez.

#### Scenario: El uso operativo queda fuera del juicio

- **DADO** las evidencias disponibles para los cinco jueces
- **CUANDO** se audita su uso
- **ENTONCES** ninguna dimensión de juicio consume evidencia de uso operativo posterior

### Requirement: Cada juez produce un contrato completo por unidad

Cada juez SHALL producir para cada unidad: `judge_id`, `judge_version`, `decision`,
`probability_raw`, `confidence`, `uncertainty`, `evidence_ids`, `rules_applied`,
`reasoning_summary`, `abstention_reason` y `execution_hash`.

#### Scenario: El contrato de juicio está completo

- **DADO** los juicios emitidos
- **CUANDO** se verifica la presencia de los campos del contrato
- **ENTONCES** todos los campos están presentes y ninguno se completa con un valor inferido

### Requirement: La contribución individual y la redundancia se miden

El sistema SHALL medir por juez: AUC individual, PR-AUC, Brier, ECE, Log Loss, Balanced Accuracy,
Macro-F1, MCC, variabilidad, correlación con los demás jueces, aporte marginal al modelo
combinado y resultado de su ablación.

Cuando un juez no aporte señal independiente, el sistema SHALL informar el hallazgo y NO SHALL
alterar sus resultados después de conocer el conjunto de prueba.

#### Scenario: La ablación deja fuera un juez a la vez

- **DADO** el ensemble con los cinco jueces
- **CUANDO** se ejecuta la ablación
- **ENTONCES** existe un resultado por cada juez excluido y el efecto sobre el rendimiento se
  publica

#### Scenario: Un juez redundante se informa, no se oculta

- **DADO** dos jueces con correlación por encima del umbral declarado
- **CUANDO** se analiza la redundancia
- **ENTONCES** el par se reporta y la limitación se registra

### Requirement: La combinación de probabilidades es explícita y reproducible

El sistema SHALL combinar las probabilidades originales mediante una combinación convexa
`P_ensemble = Σ(w_j × p_j)` sujeta a `w_j >= 0` y `Σw_j = 1`.

El sistema SHALL conservar la contribución de cada juez y SHALL publicar los pesos aplicados.

#### Scenario: Los pesos son válidos

- **DADO** el vector de pesos estimado
- **CUANDO** se verifica
- **ENTONCES** todos los pesos son no negativos y suman uno

#### Scenario: La combinación se reproduce

- **DADO** las probabilidades originales y los pesos publicados
- **CUANDO** se recalcula la combinación
- **ENTONCES** el resultado coincide con el publicado dentro de la tolerancia declarada

### Requirement: La ponderación se estima fuera del conjunto de prueba

El sistema SHALL estimar los pesos comparando al menos: pesos uniformes como línea base,
regresión logística regularizada, stacking, optimización restringida y ponderación por
rendimiento out-of-fold.

La selección del método SHALL realizarse únicamente con datos de entrenamiento y validación.
El sistema NO SHALL ajustar pesos con el conjunto de prueba.

#### Scenario: El conjunto de prueba no participa en la selección

- **DADO** el proceso de selección del método de ponderación
- **CUANDO** se audita qué datos consumió
- **ENTONCES** solo consumió TRAIN y VALIDATION

### Requirement: La tabla de resultados por unidad existe como dataset

El sistema SHALL publicar como dataset —no solo como tabla de informe— una fila por unidad con
`unidad_analisis_id`, `periodo`, `nivel_formacion`, `y_ref_synthetic`, las decisiones y
probabilidades de los cinco jueces, los pesos, `p_ensemble_raw`, `p_ensemble_calibrated`,
`decision_discernimiento`, `estado_incertidumbre`, `requiere_hitl` y `etapa_alcanzada`.

#### Scenario: La tabla existe como artefacto

- **DADO** los artefactos de R08
- **CUANDO** se busca la tabla de resultados por unidad
- **ENTONCES** existe como archivo de datos con una fila por unidad y las columnas declaradas
