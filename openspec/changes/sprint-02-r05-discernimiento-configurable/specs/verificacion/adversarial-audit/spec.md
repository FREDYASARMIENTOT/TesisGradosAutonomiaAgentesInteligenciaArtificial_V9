# Spec Delta

## Purpose

Establece la auditoría adversarial independiente que intenta refutar los resultados del sprint,
rechaza la evidencia vacua y emite un veredicto documentado con sus condiciones de levantamiento.

## ADDED Requirements

### Requirement: Independencia del auditor

El sistema SHALL exigir que la auditoría adversarial sea realizada por un agente distinto del
constructor y MUST NOT permitir que un agente apruebe sus propias modificaciones.

#### Scenario: Auditoría por el constructor

- **GIVEN** una modificación producida por un agente
- **WHEN** ese mismo agente intenta aprobarla
- **THEN** el sistema rechaza la aprobación
- **AND** exige un auditor distinto

#### Scenario: Declaración del alcance de la independencia

- **GIVEN** una auditoría realizada sin independencia de modelo
- **WHEN** el sistema publica su resultado
- **THEN** declara que la independencia es de método y no de modelo
- **AND** no la presenta como independencia plena

### Requirement: Rechazo de pruebas vacuamente verdaderas

El sistema SHALL detectar automáticamente las pruebas que no pueden fallar y SHALL rechazar su
presencia en la batería de verificación.

#### Scenario: Prueba que no puede fallar

- **GIVEN** una función de prueba que devuelve un valor verdadero sin ejecutar ninguna aserción
- **WHEN** el sistema analiza la batería
- **THEN** señala esa prueba como vacua
- **AND** la batería no se considera superada mientras exista

#### Scenario: Conteo de pruebas superadas

- **GIVEN** una batería con pruebas vacuamente verdaderas
- **WHEN** el sistema informa el resultado
- **THEN** excluye las pruebas vacuas del conteo de aprobadas
- **AND** declara el número real de pruebas que ejecutaron su aserción

### Requirement: Mutantes que verifican el motor

El sistema SHALL exigir que todo mutante falle al sabotear la función que vigila, de modo que un
mutante no pueda verificarse a sí mismo.

#### Scenario: Mutante tautológico

- **GIVEN** un mutante cuya aserción se satisface por construcción
- **WHEN** el sistema lo evalúa sabotando la función vigilada
- **THEN** el mutante sigue pasando y el sistema lo declara tautológico
- **AND** no lo cuenta como detección válida

#### Scenario: Mutante válido

- **GIVEN** un mutante que altera el comportamiento del motor
- **WHEN** el sistema lo evalúa
- **THEN** la aserción detecta la alteración
- **AND** el mutante se cuenta como detectado

### Requirement: Refutación de las afirmaciones del constructor

El sistema SHALL intentar refutar las afirmaciones del constructor y SHALL registrar tanto las
refutadas como las que resistieron el intento.

#### Scenario: Afirmación refutada

- **GIVEN** una afirmación del constructor sobre un resultado
- **WHEN** el auditor la contrasta con la evidencia
- **THEN** registra la refutación con la evidencia que la sustenta
- **AND** exige una corrección o la retirada de la afirmación

#### Scenario: Afirmación que resiste

- **GIVEN** una afirmación contrastada sin hallazgo
- **WHEN** el auditor concluye su verificación
- **THEN** la registra como verificada sin hallazgo
- **AND** declara el método con el que la verificó

### Requirement: Veredicto con condiciones de levantamiento

El sistema SHALL emitir un veredicto documentado con los hallazgos clasificados por severidad y con
las condiciones necesarias para su levantamiento.

#### Scenario: Auditoría con hallazgos críticos

- **GIVEN** una auditoría que encuentra al menos un hallazgo crítico abierto
- **WHEN** el sistema emite el veredicto
- **THEN** el veredicto impide la aprobación
- **AND** enumera las condiciones exigidas para levantarlo

#### Scenario: Veredicto sin hallazgos críticos

- **GIVEN** una auditoría cuyos hallazgos críticos fueron corregidos y verificados
- **WHEN** el sistema emite el veredicto
- **THEN** declara la aprobación con las limitaciones residuales que subsistan
- **AND** conserva el registro de los hallazgos originales

### Requirement: Corrección con prueba de regresión

El sistema SHALL exigir que todo defecto crítico detectado quede fijado con una prueba de regresión
que falle si el defecto reaparece.

#### Scenario: Defecto crítico corregido

- **GIVEN** un defecto crítico corregido
- **WHEN** el sistema registra la corrección
- **THEN** incorpora una prueba de regresión que lo cubre
- **AND** verifica que la prueba falla si se reintroduce el defecto

#### Scenario: Corrección sin prueba de regresión

- **GIVEN** una corrección de un defecto crítico sin prueba asociada
- **WHEN** el sistema evalúa el cierre
- **THEN** la considera incompleta
- **AND** no permite declarar el defecto cerrado

### Requirement: Integridad del árbol durante la auditoría

El sistema SHALL verificar que la auditoría no modificó los artefactos auditados ni las fuentes
originales.

#### Scenario: Verificación de no modificación

- **GIVEN** una auditoría concluida
- **WHEN** el sistema verifica el árbol auditado
- **THEN** los artefactos conservan sus hashes originales
- **AND** las fuentes originales conservan el suyo

#### Scenario: Artefacto modificado durante la auditoría

- **GIVEN** un artefacto cuyo hash cambió durante la auditoría
- **WHEN** el sistema verifica el árbol
- **THEN** lo declara modificado y señala la ruta
- **AND** la auditoría no se considera concluyente
