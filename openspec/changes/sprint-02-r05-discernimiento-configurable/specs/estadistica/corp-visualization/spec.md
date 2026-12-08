# Spec Delta

## ADDED Requirements

### Requirement: Línea base de la constante trivial junto a toda medida de calibración

La visualización SHALL mostrar, junto a cada medida de calibración publicada, la misma medida para
un predictor constante que usa la prevalencia de entrenamiento, y SHALL declarar explícitamente si
el calibrador la supera.

#### Scenario: Presentación con línea base

- **WHEN** el operador consulta una medida de calibración
- **THEN** ve junto a ella el valor de la constante trivial y la declaración de si lo supera
- **AND** cuando no lo supera, se declara que la medida no acredita calibración lograda

#### Scenario: Línea base ausente en el artefacto

- **WHEN** el artefacto de origen no publica la línea base constante
- **THEN** la interfaz declara esa ausencia como limitación de la evidencia
- **AND** SHALL NOT presentar la medida de calibración como logro sin ella

### Requirement: Declaración visible del calibrador degenerado

La visualización SHALL declarar de forma visible cuándo el calibrador isotónico colapsó a una
constante, y SHALL presentar la discriminación medida sobre la señal cruda en lugar de un valor de
azar aparente.

#### Scenario: Calibrador colapsado

- **GIVEN** un calibrador cuya escalera produjo un único bloque
- **WHEN** la interfaz muestra sus resultados
- **THEN** declara `calibrador_degenerado` y el estado `NO_CALIBRABLE`
- **AND** muestra la discriminación medida sobre la señal sin calibrar

#### Scenario: Discriminación exactamente igual al azar

- **GIVEN** una métrica de discriminación cuyo valor es exactamente el de azar
- **WHEN** la interfaz la muestra
- **THEN** indica si proviene de un calibrador degenerado
- **AND** SHALL NOT presentarla como resultado negativo genuino sin esa declaración

### Requirement: Métricas medidas sobre magnitudes distintas

La visualización SHALL declarar sobre qué señal se calculó cada métrica y SHALL NOT presentar la
discriminación medida sobre la escalera calibrada como directamente comparable con la medida sobre
la señal cruda.

#### Scenario: Presentación conjunta

- **GIVEN** una partición con discriminación y calibración medidas
- **WHEN** la interfaz publica ambas
- **THEN** declara que se miden sobre magnitudes distintas
- **AND** identifica la señal sobre la que se calculó cada una

#### Scenario: Número de valores distintos de la señal

- **GIVEN** una señal que toma pocos valores distintos
- **WHEN** la interfaz muestra sus métricas
- **THEN** declara cuántos valores distintos tiene
- **AND** advierte que las medidas de calibración quedan condicionadas por esa granularidad

### Requirement: Remuestreo declarado con su unidad

La visualización SHALL declarar, para toda medida que provenga de remuestreo, la semilla, el número
de réplicas, la unidad de remuestreo y el número de grupos independientes.

#### Scenario: Intervalo por remuestreo

- **WHEN** la interfaz muestra un intervalo obtenido por remuestreo
- **THEN** declara la semilla, las réplicas, la unidad de remuestreo y los grupos independientes
- **AND** declara que el remuestreo no constituye validación externa

#### Scenario: Remuestreo sobre unidades agrupadas

- **GIVEN** unidades que pertenecen a grupos relacionados
- **WHEN** la interfaz muestra su intervalo
- **THEN** declara que el remuestreo fue por grupos y no por filas
- **AND** SHALL NOT presentarlo como si las unidades fueran independientes
