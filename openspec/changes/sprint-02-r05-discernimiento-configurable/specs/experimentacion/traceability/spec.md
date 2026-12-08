# Spec Delta

## Purpose

Permite recorrer la trayectoria completa de cada unidad de análisis, desde la fuente hasta la
decisión final, consultando cada paso con su agente, regla, evidencia, hash y resultado, por ronda,
por ejecución y por registro individual.

## ADDED Requirements

### Requirement: Recorrido de la trayectoria completa

El sistema SHALL permitir recorrer cada ejecución desde la fuente hasta el resultado final,
representando la secuencia fuente, unidad, contenido, evidencia, agente, discernimiento,
probabilidad, calibración, evaluación CORP, revisión, decisión y cierre.

#### Scenario: Recorrido de una unidad

- **WHEN** el usuario abre la trayectoria de una unidad
- **THEN** el sistema presenta los pasos de su recorrido en orden
- **AND** cada paso es consultable individualmente

#### Scenario: Paso no alcanzado

- **GIVEN** una unidad que no alcanzó un paso de la trayectoria
- **WHEN** el usuario consulta ese paso
- **THEN** el sistema indica que no se alcanzó y su motivo
- **AND** no presenta el paso como ejecutado

### Requirement: Detalle consultable de cada paso

El sistema SHALL permitir abrir el detalle de cada paso con su entrada, salida, agente, rol, skill,
modelo, regla, workflow, marca temporal, hash, evidencia, resultado y estado.

#### Scenario: Detalle de un paso

- **WHEN** el usuario abre el detalle de un paso
- **THEN** el sistema muestra todos los elementos registrados para ese paso
- **AND** permite seguir la referencia hasta el artefacto correspondiente

#### Scenario: Elemento no disponible en un paso

- **GIVEN** un paso cuyo registro no dispone de un elemento del detalle
- **WHEN** el usuario consulta ese elemento
- **THEN** el sistema lo declara no disponible con su motivo
- **AND** no lo completa con un valor inferido

### Requirement: Trazabilidad por ronda, ejecución y registro

El sistema SHALL ofrecer la trazabilidad en los tres niveles de ronda, ejecución y registro
individual.

#### Scenario: Trazabilidad por ejecución

- **WHEN** el usuario consulta la trazabilidad de una ejecución
- **THEN** el sistema presenta sus unidades y el estado de cada una
- **AND** permite descender al detalle de un registro concreto

#### Scenario: Trazabilidad por registro individual

- **GIVEN** un registro identificado por su identificador
- **WHEN** el usuario lo consulta
- **THEN** el sistema reconstruye su recorrido completo
- **AND** lo vincula con la ronda y la ejecución a las que pertenece

### Requirement: Correspondencia entre la salida exportada y la trayectoria

El sistema SHALL garantizar que la etapa registrada en la exportación coincide exactamente con el
registro de eventos y con la trayectoria que muestra el portal.

#### Scenario: Verificación de correspondencia

- **GIVEN** una fila del archivo exportado con su etapa
- **WHEN** el usuario consulta el registro correspondiente en el portal
- **THEN** la etapa coincide exactamente con la registrada en los eventos
- **AND** permite reconstruir el recorrido desde el identificador del registro

#### Scenario: Divergencia entre exportación y eventos

- **GIVEN** una divergencia entre la etapa exportada y el registro de eventos
- **WHEN** el sistema la detecta
- **THEN** la reporta como defecto
- **AND** no presenta la exportación como válida

### Requirement: Verificación de integridad de la trayectoria

El sistema SHALL permitir verificar que los artefactos referenciados por una trayectoria no han sido
alterados.

#### Scenario: Artefacto de la trayectoria alterado

- **GIVEN** una trayectoria que referencia un artefacto cuyo hash cambió
- **WHEN** el usuario verifica la trayectoria
- **THEN** el sistema señala el artefacto alterado
- **AND** declara el alcance de la verificación realizada

#### Scenario: Trayectoria con artefacto ausente

- **GIVEN** una trayectoria que referencia un artefacto que ya no existe
- **WHEN** el usuario verifica la trayectoria
- **THEN** el sistema declara el artefacto ausente
- **AND** conserva el resto de la trayectoria consultable
