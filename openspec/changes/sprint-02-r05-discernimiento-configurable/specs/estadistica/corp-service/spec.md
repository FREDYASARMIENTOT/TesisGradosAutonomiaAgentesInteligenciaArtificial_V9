# Spec Delta

## Purpose

Expone la evaluación CORP como servicio reutilizable y configurable, de modo que las métricas de
calidad del discernimiento se obtengan con parámetros declarados sin reimplementar el cálculo.

## ADDED Requirements

### Requirement: Servicio CORP configurable

El sistema SHALL exponer la evaluación CORP como servicio que recibe parámetros de configuración y
reutiliza el motor existente sin reimplementar el cálculo.

#### Scenario: Evaluación con parámetros declarados

- **GIVEN** una partición y un evento definidos
- **WHEN** el usuario configura y ejecuta la evaluación CORP
- **THEN** el servicio devuelve las métricas calculadas por el motor existente
- **AND** registra los parámetros con los que se ejecutó

#### Scenario: Duplicación del cálculo

- **WHEN** se audita la implementación del servicio CORP
- **THEN** el servicio configura parámetros y delega el cálculo en el motor existente
- **AND** no contiene una segunda implementación de las métricas

### Requirement: Conjunto de métricas evaluadas

El servicio SHALL permitir evaluar confiabilidad de las probabilidades, Brier Score, LogLoss, ECE,
AUC, PR-AUC, descomposición de Brier, resolución, incertidumbre, componentes de calibración,
diagramas de confiabilidad, intervalos de confianza, variabilidad y estabilidad por partición.

#### Scenario: Evaluación completa de una partición

- **WHEN** el usuario solicita la evaluación CORP de una partición
- **THEN** el sistema devuelve el conjunto de métricas configurado
- **AND** cada métrica declara experimento, versión, evento, partición y fuente

#### Scenario: Métrica no calculable

- **GIVEN** una partición en la que una métrica no puede calcularse
- **WHEN** el sistema presenta los resultados
- **THEN** declara la métrica como no calculable con su motivo
- **AND** no publica un cero en su lugar

### Requirement: Correspondencia entre cada figura y sus datos

El sistema SHALL garantizar que cada diagrama de confiabilidad corresponde a los datos de su propia
partición y evento, y MUST NOT publicar la curva de una partición bajo la etiqueta de otra.

#### Scenario: Curva de una partición

- **GIVEN** una partición con su tabla de confiabilidad calculada
- **WHEN** el sistema publica su diagrama
- **THEN** el diagrama se construye con los datos de esa partición
- **AND** su total coincide con el total declarado de la partición

#### Scenario: Curva incoherente con su partición

- **GIVEN** una curva cuyos datos no corresponden a la partición que declara
- **WHEN** el sistema intenta publicarla
- **THEN** no la publica y declara el motivo con las cifras que la contradicen
- **AND** no la muestra bajo la etiqueta de esa partición

### Requirement: Resultados por rol, algoritmo y workflow

El servicio SHALL permitir obtener resultados desagregados por rol, por algoritmo y por workflow.

#### Scenario: Desagregación por rol

- **WHEN** el usuario solicita los resultados por rol
- **THEN** el sistema presenta las métricas de cada rol por separado
- **AND** identifica el rol y la versión de su configuración

#### Scenario: Comparación entre versiones del algoritmo

- **GIVEN** dos versiones del algoritmo evaluadas sobre particiones comparables
- **WHEN** el usuario solicita su comparación
- **THEN** el sistema presenta las métricas de ambas con sus intervalos
- **AND** declara si el diseño permite atribuir una diferencia

### Requirement: Intervalos de confianza y variabilidad

El servicio SHALL acompañar las métricas con intervalos de confianza y medidas de variabilidad, y
SHALL declarar el método con el que se calcularon.

#### Scenario: Métrica con intervalo

- **WHEN** el sistema publica una métrica con incertidumbre
- **THEN** publica su intervalo de confianza y el método empleado
- **AND** declara el número de réplicas cuando proviene de remuestreo

#### Scenario: Remuestreo sobre datos con estructura de grupos

- **GIVEN** datos cuyas unidades pertenecen a grupos relacionados
- **WHEN** el sistema calcula su intervalo por remuestreo
- **THEN** remuestrea por grupos y no por filas
- **AND** declara la unidad de remuestreo y el número de grupos independientes

### Requirement: Bootstrap reproducible con trazabilidad

El sistema SHALL registrar en todo remuestreo la semilla, la unidad de remuestreo, el número de
réplicas, los grupos independientes, la métrica evaluada, la distribución de resultados, los
intervalos y el método de cálculo.

#### Scenario: Reproducción de un remuestreo

- **GIVEN** un remuestreo registrado con su semilla y parámetros
- **WHEN** un auditor lo reproduce
- **THEN** obtiene la misma distribución de resultados
- **AND** dispone de todos los parámetros necesarios

#### Scenario: Uso indebido del remuestreo

- **GIVEN** un resultado cuyo intervalo se presenta como validación externa
- **WHEN** el sistema publica ese resultado
- **THEN** declara que el remuestreo no constituye validación externa
- **AND** no lo presenta como evidencia de generalización a otros datos
