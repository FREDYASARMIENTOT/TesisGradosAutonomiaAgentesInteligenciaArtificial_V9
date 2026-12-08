# Spec Delta

## Purpose

Captura de forma estructurada los datos de cada evento experimental, de modo que sea posible
reconstruir qué hizo cada agente, en qué orden, bajo qué configuración y con qué resultado, sin
permitir modificaciones silenciosas.

## ADDED Requirements

### Requirement: Campos del evento experimental

El sistema SHALL registrar cada evento experimental con los identificadores de experimento,
ejecución, registro, unidad, workflow y su versión, fase y su versión, agente, rol, skill y su
versión, modelo y su versión, referencias de entrada, salida y evidencia, regla aplicada,
probabilidad cruda, probabilidad calibrada, incertidumbre, decisión, tipo de actor, marcas de
inicio y fin, duración, error y hash del artefacto.

#### Scenario: Evento completo

- **WHEN** se captura un evento experimental
- **THEN** el sistema almacena todos los campos aplicables con sus valores reales
- **AND** los campos no aplicables quedan como nulos explícitos o con un estado documentado

#### Scenario: Campo no aplicable

- **GIVEN** un evento para el que un campo del contrato no aplica
- **WHEN** el sistema lo persiste
- **THEN** registra el campo como nulo explícito o con su estado documentado
- **AND** no le asigna un valor inventado

### Requirement: Reconstrucción del orden de la ejecución

El sistema SHALL permitir reconstruir el orden en que ocurrieron los eventos de una unidad, junto
con la configuración vigente y el resultado de cada uno.

#### Scenario: Reconstrucción de una unidad

- **WHEN** el usuario consulta los eventos de una unidad
- **THEN** el sistema los presenta en orden cronológico
- **AND** cada evento muestra la configuración bajo la que se produjo

#### Scenario: Eventos con la misma marca temporal

- **GIVEN** varios eventos de una unidad con la misma marca temporal
- **WHEN** el sistema los presenta
- **THEN** mantiene un orden determinista y lo declara
- **AND** no presenta un orden arbitrario como si fuera el orden real

### Requirement: Registro inmutable de eventos

El sistema SHALL proteger el registro de eventos contra modificaciones silenciosas y SHALL
conservar el registro original ante cualquier corrección.

#### Scenario: Corrección de un evento

- **GIVEN** un evento registrado que requiere corrección
- **WHEN** se aplica la corrección
- **THEN** el sistema registra un evento nuevo que referencia al anterior
- **AND** conserva intacto el evento original

#### Scenario: Intento de modificación directa

- **WHEN** una operación intenta modificar o eliminar un evento ya registrado
- **THEN** el sistema rechaza la operación
- **AND** registra el intento sin alterar el evento

### Requirement: Verificación de integridad del registro de eventos

El sistema SHALL permitir verificar la integridad del registro de eventos y detectar cualquier
alteración de la secuencia.

#### Scenario: Registro íntegro

- **GIVEN** un registro de eventos sin alteraciones
- **WHEN** el usuario solicita su verificación
- **THEN** el sistema informa que la secuencia es íntegra
- **AND** declara el alcance de lo verificado

#### Scenario: Registro alterado

- **GIVEN** un registro en el que un evento fue alterado
- **WHEN** el usuario solicita su verificación
- **THEN** el sistema detecta y señala el evento alterado
- **AND** no declara el registro como íntegro

### Requirement: Ausencia de datos personales en el registro

El sistema MUST NOT incorporar datos personales a los eventos experimentales ni a los artefactos
derivados de ellos.

#### Scenario: Evento con referencia a una persona

- **GIVEN** un evento cuya entrada contiene un identificador personal
- **WHEN** el sistema lo captura
- **THEN** sustituye el identificador por su seudónimo antes de persistirlo
- **AND** la referencia de entrada apunta al artefacto seudonimizado
