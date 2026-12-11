# Delta — evaluacion-calibracion-oferta

**Capacidad modificada.** Modificada por el change
`sprint-04-r07-discriminacion-avanzada`.

---

## MODIFIED Requirements

### Requirement: La calibración se reporta separada de la discriminación

El sistema DEBE reportar la discriminación y la calibración en secciones distintas,
y NO DEBE presentar una mejora de calibración como logro cuando la discriminación
no supera las referencias obligatorias.

En R06 el ECE mejoró de 0,1872 a 0,0102 mientras el AUC permanecía en 0,53. La
calibración era correcta sobre una señal sin información, y presentarla como logro
inducía a error.

#### Scenario: Discriminación y calibración en secciones separadas

- **DADO** un informe de resultados
- **CUANDO** se inspecciona su estructura
- **ENTONCES** las métricas de discriminación y las de calibración aparecen en
  secciones distintas y ninguna las agrega

#### Scenario: Calibración sin discriminación no se presenta como logro

- **DADO** un modelo cuyo AUC no supera la referencia aleatoria
- **CUANDO** su ECE es bajo
- **ENTONCES** el informe declara que la calibración es correcta pero que el modelo
  no discrimina, y no lo presenta como resultado favorable

### Requirement: El criterio de activación de la regularización se publica

El sistema DEBE publicar el valor del parámetro de regularización aplicado y el
número de fusiones ejecutadas.

Si la regularización no se activó, el sistema DEBE declararlo y NO DEBE presentarla
como una corrección efectiva.

En R06 la regularización por tamaño mínimo de bloque se seleccionó como cero en
ambos periodos y no ejecutó ninguna fusión, pero se publicó como corrección.

#### Scenario: Regularización inoperante declarada

- **DADO** un ajuste donde el parámetro seleccionado es cero
- **CUANDO** se publica el resultado
- **ENTONCES** el informe declara que la regularización no actuó en esa muestra

#### Scenario: El parámetro y las fusiones se publican

- **DADO** un ajuste con regularización activa
- **CUANDO** se publica el calibrador
- **ENTONCES** se informan el valor del parámetro, el número de fusiones y los
  bloques resultantes

## ADDED Requirements

### Requirement: Se publican las seis referencias obligatorias

Toda tabla de métricas DEBE incluir, junto al modelo evaluado, las referencias:
discriminación aleatoria, predictor constante, prevalencia de la muestra, mejor
juez individual y algoritmo combinado.

#### Scenario: Las referencias acompañan a la métrica

- **DADO** una tabla de AUC de un modelo
- **CUANDO** se inspecciona
- **ENTONCES** contiene las seis referencias además del modelo

### Requirement: Las distribuciones bootstrap se publican

El sistema DEBE publicar la serie de réplicas del bootstrap, no solo el valor
puntual y el intervalo.

En R06 se publicaban el valor puntual y el intervalo, pero no la distribución, lo
que impedía auditar directamente el remuestreo.

#### Scenario: La serie de réplicas está disponible

- **DADO** un resultado de bootstrap
- **CUANDO** se inspecciona el artefacto
- **ENTONCES** contiene la lista de valores por réplica además del intervalo

### Requirement: La descomposición CORP se publica para todos los modelos

El sistema DEBE publicar la descomposición de la calibración para **cada** modelo
evaluado, no solo para un subconjunto.

En R06 solo dos de seis predictores publicaban la descomposición.

#### Scenario: Todos los modelos publican su descomposición

- **DADO** k modelos evaluados
- **CUANDO** se inspecciona el artefacto CORP
- **ENTONCES** existen k descomposiciones, una por modelo
