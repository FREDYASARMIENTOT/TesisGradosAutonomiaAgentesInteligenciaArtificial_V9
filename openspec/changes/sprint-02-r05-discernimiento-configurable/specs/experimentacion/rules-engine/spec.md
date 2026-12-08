# Spec Delta

## Purpose

Define un motor de reglas explícitas y versionadas que gobiernan las decisiones del discernimiento,
detecta contradicciones entre reglas y garantiza que una regla no cambie silenciosamente después de
haber sido aplicada.

## ADDED Requirements

### Requirement: Estructura de una regla

El sistema SHALL representar cada regla con identificador, nombre, descripción, condición, evidencia
requerida, acción, prioridad, alcance, versión, responsable, pruebas y estado.

#### Scenario: Registro de una regla completa

- **WHEN** el usuario define una regla con todos sus elementos
- **THEN** el sistema la registra con su versión y su hash de contenido
- **AND** la deja disponible para el motor de evaluación

#### Scenario: Regla sin condición evaluable

- **GIVEN** una definición de regla cuya condición no es evaluable
- **WHEN** el sistema intenta registrarla
- **THEN** rechaza la regla indicando el defecto
- **AND** no la incorpora al conjunto activo

### Requirement: Evaluación determinista de reglas

El sistema SHALL evaluar las reglas sobre un contexto de discernimiento de forma determinista y
registrar qué reglas se aplicaron en cada decisión.

#### Scenario: Varias reglas aplicables

- **GIVEN** un contexto en el que varias reglas son aplicables
- **WHEN** el motor evalúa las reglas
- **THEN** aplica el orden definido por la prioridad
- **AND** registra todas las reglas evaluadas, aplicadas y descartadas con su motivo

#### Scenario: Misma entrada, mismo resultado

- **GIVEN** un contexto y un conjunto de reglas versionadas
- **WHEN** el motor evalúa dos veces el mismo contexto
- **THEN** produce el mismo resultado en ambas evaluaciones
- **AND** la diferencia entre ejecuciones solo puede provenir de un cambio de versión declarado

### Requirement: Detección de contradicciones entre reglas

El sistema SHALL detectar y reportar las contradicciones entre reglas antes de que se utilicen en
una ejecución.

#### Scenario: Dos reglas con acciones incompatibles

- **GIVEN** dos reglas activas cuyas condiciones pueden satisfacerse simultáneamente con acciones incompatibles
- **WHEN** el sistema analiza el conjunto de reglas
- **THEN** reporta la contradicción identificando ambas reglas y el conflicto
- **AND** no resuelve la contradicción eligiendo una de ellas en silencio

#### Scenario: Conjunto de reglas sin contradicciones

- **GIVEN** un conjunto de reglas coherente
- **WHEN** el sistema analiza el conjunto
- **THEN** informa que no detectó contradicciones
- **AND** lo declara como resultado del análisis, no como ausencia de análisis

### Requirement: Inmutabilidad de la regla usada en una ejecución

El sistema MUST NOT permitir que una regla se modifique silenciosamente después de haber sido
utilizada en una ejecución.

#### Scenario: Modificación posterior a una ejecución

- **GIVEN** una regla aplicada en una ejecución registrada
- **WHEN** el usuario modifica la regla
- **THEN** el sistema crea una versión nueva y conserva la aplicada
- **AND** la ejecución sigue declarando la versión que realmente usó

#### Scenario: Verificación de la regla aplicada

- **GIVEN** una decisión registrada que cita una regla
- **WHEN** el usuario solicita la regla aplicada
- **THEN** el sistema devuelve el contenido exacto de la versión utilizada
- **AND** su hash coincide con el registrado en la decisión

### Requirement: Alcance de las reglas

El sistema SHALL permitir que una regla declare su alcance, de modo que una regla específica de un
contexto no se aplique fuera de él.

#### Scenario: Regla de alcance restringido

- **GIVEN** una regla cuyo alcance es un subconjunto de las unidades
- **WHEN** el motor evalúa una unidad fuera de ese alcance
- **THEN** no aplica esa regla
- **AND** registra que quedó fuera de alcance

#### Scenario: Regla de alcance general

- **GIVEN** una regla declarada de alcance general
- **WHEN** el motor evalúa cualquier unidad del experimento
- **THEN** la considera en la evaluación
- **AND** conserva la misma referencia de regla y versión
