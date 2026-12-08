# Spec Delta

## Purpose

Mantiene separadas la evaluación humana, la agéntica y la híbrida, permitiendo registrar la
intervención humana como evento independiente que nunca sobrescribe el resultado previo de un
agente.

## ADDED Requirements

### Requirement: Registro de evaluadores humanos autorizados

El sistema SHALL permitir registrar evaluadores humanos autorizados con sus decisiones, evidencias
y observaciones, gestionando su identidad conforme a los permisos y requisitos de privacidad.

#### Scenario: Registro de un evaluador humano

- **WHEN** se registra un evaluador humano autorizado
- **THEN** el sistema lo identifica con su rol y su naturaleza de evaluador
- **AND** no incorpora sus datos personales a los artefactos

#### Scenario: Evaluador con identidad no autorizada

- **GIVEN** una designación de evaluador sin autorización registrada
- **WHEN** se intenta incorporarlo a una evaluación
- **THEN** el sistema lo rechaza
- **AND** mantiene el estado de evaluación humana como no disponible

### Requirement: Cegamiento de evaluadores

El sistema SHALL aplicar el cegamiento de los evaluadores de acuerdo con el protocolo experimental y
SHALL verificar que se cumple.

#### Scenario: Evaluador con acceso a información prohibida

- **GIVEN** un flujo que declara cegamiento entre evaluadores
- **WHEN** el sistema verifica la ceguera
- **THEN** comprueba que ningún evaluador recibe los campos prohibidos
- **AND** señala cualquier campo que viole el cegamiento

#### Scenario: Verificación de ceguera fallida

- **GIVEN** una configuración en la que un evaluador accede a un campo prohibido
- **WHEN** el sistema verifica la ceguera
- **THEN** declara la verificación como no superada
- **AND** no permite declarar el cegamiento como cumplido

### Requirement: Declaración de la evaluación humana no disponible

El sistema SHALL declarar `EVALUACION_HUMANA_NO_DISPONIBLE` cuando no exista autorización o
disponibilidad de evaluadores humanos, y MUST NOT simular personas reales.

#### Scenario: Ausencia de evaluadores humanos

- **GIVEN** que no existen evaluadores humanos designados
- **WHEN** se consulta el estado de la evaluación humana
- **THEN** el sistema declara `EVALUACION_HUMANA_NO_DISPONIBLE`
- **AND** no sustituye la evaluación humana por juicio sintético

#### Scenario: Flujo humano sin evaluadores

- **GIVEN** un experimento que requiere un flujo humano
- **WHEN** no hay evaluadores humanos disponibles
- **THEN** el sistema detiene ese flujo y declara la limitación
- **AND** no etiqueta como humano un flujo que no lo es

### Requirement: Conservación separada de la decisión de cada agente

El sistema SHALL conservar por separado la decisión de cada agente, registrando su identificador de
ejecución, agente, rol, skill, modelo, versión, evidencias, probabilidad, justificación,
incertidumbre, tiempo y resultado.

#### Scenario: Consulta de la decisión de un agente

- **WHEN** el usuario consulta la decisión de un agente concreto
- **THEN** el sistema muestra su justificación, su probabilidad y su incertidumbre
- **AND** identifica la skill, el rol y el modelo empleados con su versión

#### Scenario: Varios agentes sobre la misma unidad

- **GIVEN** una unidad evaluada por varios agentes
- **WHEN** el usuario consulta sus resultados
- **THEN** el sistema conserva cada decisión por separado
- **AND** no las promedia en un único resultado sin declararlo

### Requirement: Intervención humana como evento independiente

El sistema SHALL registrar cada intervención humana como un evento independiente de la salida del
agente, y MUST NOT sobrescribir el resultado previo del agente con la decisión humana.

#### Scenario: Intervención sobre una decisión automática

- **GIVEN** una decisión producida por un agente
- **WHEN** un humano interviene sobre ella
- **THEN** el sistema conserva la decisión del agente y registra la intervención como evento aparte
- **AND** permite consultar ambas por separado

#### Scenario: Tipos de intervención

- **WHEN** un humano interviene en un punto configurable
- **THEN** el sistema registra el tipo de intervención entre aprobación, rechazo, solicitud de evidencia, solicitud de corrección, revisión de contradicciones, adjudicación, excepción y cierre
- **AND** asocia la intervención a la unidad y a la ejecución correspondientes

### Requirement: Adjudicación de discrepancias

El sistema SHALL permitir adjudicar discrepancias entre evaluadores mediante una regla declarada, sin
que el constructor de la evaluación resuelva las discrepancias por sí mismo.

#### Scenario: Adjudicación con regla declarada

- **GIVEN** una discrepancia entre dos evaluadores
- **WHEN** se registra una adjudicación
- **THEN** el sistema registra la regla aplicada y la justificación
- **AND** conserva los votos previos sin modificarlos

#### Scenario: Ausencia de discrepancia

- **GIVEN** una unidad sin discrepancia entre evaluadores
- **WHEN** se intenta adjudicar
- **THEN** el sistema informa que no hay discrepancia que adjudicar
- **AND** no registra una adjudicación innecesaria
