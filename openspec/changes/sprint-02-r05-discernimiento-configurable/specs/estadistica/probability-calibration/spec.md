# Spec Delta

## Purpose

Integra la cadena probabilística del discernimiento conservando cada probabilidad y su procedencia,
con calibración isotónica ajustada exclusivamente en entrenamiento y con detección explícita de
calibradores degenerados.

## ADDED Requirements

### Requirement: Cadena probabilística con procedencia preservada

El sistema SHALL conservar la secuencia `p_raw → p_modelo → p_calibrada → p_decision`, registrando
cada probabilidad con su procedencia, y MUST NOT sobrescribir una probabilidad anterior.

#### Scenario: Consulta de la cadena completa

- **WHEN** el usuario consulta la probabilidad de una unidad
- **THEN** el sistema muestra cada probabilidad de la cadena junto con su procedencia
- **AND** permite distinguir cuál se usó para decidir

#### Scenario: Recálculo de una probabilidad

- **GIVEN** una unidad con su cadena ya registrada
- **WHEN** se produce un nuevo valor por un cambio de configuración
- **THEN** el sistema lo añade como un nuevo paso de la cadena
- **AND** conserva el valor anterior sin reemplazarlo

### Requirement: Ajuste del calibrador restringido a entrenamiento

El sistema SHALL ajustar el calibrador isotónico exclusivamente con la partición de entrenamiento, y
MUST NOT ajustarlo con las particiones de validación, prueba ni prueba ciega.

#### Scenario: Intento de ajuste con prueba

- **WHEN** se solicita ajustar el calibrador con una partición distinta de la de entrenamiento
- **THEN** el sistema rechaza la operación indicando la partición no permitida
- **AND** no produce un calibrador

#### Scenario: Aplicación sin reajuste

- **GIVEN** un calibrador ajustado en entrenamiento
- **WHEN** el sistema lo aplica a validación, prueba y prueba ciega
- **THEN** aplica el mismo calibrador sin reajustarlo
- **AND** registra la partición de ajuste en cada aplicación

### Requirement: Registro de bloques isotónicos y verificación de monotonía

El sistema SHALL registrar los bloques isotónicos del calibrador con sus observaciones y SHALL
verificar que la función resultante es monótona no decreciente.

#### Scenario: Bloques registrados

- **GIVEN** un calibrador ajustado
- **WHEN** el usuario consulta su estructura
- **THEN** el sistema muestra cada bloque con sus observaciones y su probabilidad
- **AND** permite reconstruir la transformación sin reajustar

#### Scenario: Verificación de monotonía

- **GIVEN** un calibrador ajustado
- **WHEN** el sistema verifica su monotonía
- **THEN** confirma que la secuencia de probabilidades es no decreciente
- **AND** si encuentra una inversión, lo reporta como defecto

### Requirement: Detección de calibrador degenerado

El sistema SHALL detectar cuándo el calibrador colapsa a una constante o produce un número
insuficiente de bloques, y en ese caso SHALL declararlo no calibrable y publicar la discriminación
medida sobre la señal sin calibrar.

#### Scenario: Calibrador que colapsa a una constante

- **GIVEN** un ajuste cuyo resultado es un único bloque
- **WHEN** el sistema evalúa la calibración
- **THEN** declara `calibrador_degenerado` y el estado `NO_CALIBRABLE`
- **AND** publica la discriminación medida sobre la señal cruda, no sobre la constante

#### Scenario: Discriminación nula aparente

- **GIVEN** una métrica de discriminación que resulta exactamente igual al valor de azar
- **WHEN** el sistema la publica
- **THEN** indica si proviene de un calibrador degenerado
- **AND** no la presenta como un resultado negativo genuino sin esa declaración

### Requirement: Línea base de la constante trivial

El sistema SHALL publicar, junto a toda medida de calibración, la medida correspondiente a un
predictor constante que usa la prevalencia de entrenamiento, y SHALL declarar si el calibrador la
supera.

#### Scenario: Publicación del error de calibración

- **WHEN** el sistema publica una medida de calibración de una partición
- **THEN** publica junto a ella la misma medida para el predictor constante
- **AND** declara explícitamente si el calibrador la supera

#### Scenario: Calibrador que no supera la constante

- **GIVEN** un calibrador cuya medida de calibración es peor que la del predictor constante
- **WHEN** el sistema presenta el resultado
- **THEN** declara que no la supera
- **AND** no presenta la medida como evidencia de calibración lograda

### Requirement: Estabilidad y trazabilidad del calibrador

El sistema SHALL medir la estabilidad del calibrador y registrar su versión, semilla y parámetros.

#### Scenario: Medición de estabilidad

- **GIVEN** un calibrador ajustado
- **WHEN** el sistema mide su estabilidad
- **THEN** registra el resultado con el número de réplicas y la semilla empleados
- **AND** declara si la estructura de bloques resultó invariante

#### Scenario: Reproducción del calibrador

- **GIVEN** un calibrador registrado con su versión, semilla y parámetros
- **WHEN** un auditor solicita reproducirlo
- **THEN** el sistema dispone de todos los datos necesarios para reajustarlo
- **AND** declara cualquier elemento que no pueda reproducirse

### Requirement: Separación entre discriminación y calibración

El sistema SHALL medir la discriminación sobre la señal sin calibrar y MUST NOT presentar la
discriminación medida sobre la escalera calibrada como comparable con la anterior.

#### Scenario: Publicación conjunta de métricas

- **GIVEN** una partición con discriminación y calibración medidas
- **WHEN** el sistema publica ambas
- **THEN** declara que se miden sobre magnitudes distintas y no son directamente comparables
- **AND** identifica sobre qué señal se calculó cada una

#### Scenario: Declaración del número de valores distintos

- **GIVEN** una señal de entrada que toma pocos valores distintos
- **WHEN** el sistema publica sus métricas
- **THEN** declara cuántos valores distintos tiene la señal
- **AND** advierte que las medidas de calibración quedan condicionadas por esa granularidad
