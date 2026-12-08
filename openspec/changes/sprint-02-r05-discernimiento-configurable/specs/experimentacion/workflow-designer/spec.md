# Spec Delta

## Purpose

Permite definir, versionar y comparar el recorrido de una unidad de análisis como un grafo de
fases, decisiones, agentes y transiciones, con rutas alternativas, manejo de errores y puntos de
intervención humana configurables.

## ADDED Requirements

### Requirement: Diseño de workflows como grafo

El sistema SHALL permitir crear un workflow representando nodos, fases, decisiones, agentes y
transiciones, y SHALL validar su estructura antes de permitir su uso.

#### Scenario: Creación de un workflow

- **WHEN** el usuario define un workflow con sus nodos y transiciones
- **THEN** el sistema lo valida y lo registra con su versión y hash de contenido
- **AND** lo deja disponible para asociarlo a una ejecución

#### Scenario: Workflow con transición hacia un nodo inexistente

- **GIVEN** un workflow cuya transición apunta a un nodo que no existe
- **WHEN** el sistema lo valida
- **THEN** rechaza el workflow indicando la transición inválida
- **AND** no permite ejecutarlo

### Requirement: Versionado y clonado de workflows

El sistema SHALL permitir clonar y versionar workflows, conservando cada versión utilizada por una
ejecución sin sobrescribirla.

#### Scenario: Clonado de un workflow existente

- **GIVEN** un workflow registrado
- **WHEN** el usuario lo clona
- **THEN** el sistema crea una copia independiente y editable
- **AND** conserva intacto el original

#### Scenario: Edición de un workflow ya ejecutado

- **GIVEN** un workflow que participó en una ejecución
- **WHEN** el usuario lo edita
- **THEN** el sistema produce una versión nueva
- **AND** la ejecución conserva la referencia a la versión que utilizó

### Requirement: Configuración de fases, dependencias y manejo de errores

El sistema SHALL permitir editar las fases de un workflow, agregar agentes, asignar roles y skills,
establecer dependencias, definir rutas alternativas y configurar el manejo de errores.

#### Scenario: Ruta alternativa ante error

- **GIVEN** un workflow con una ruta alternativa configurada para un error de una fase
- **WHEN** esa fase falla durante la ejecución
- **THEN** el sistema sigue la ruta alternativa configurada
- **AND** registra el error y la ruta tomada

#### Scenario: Fase con dependencia no satisfecha

- **GIVEN** una fase que depende de la salida de otra fase
- **WHEN** el recorrido alcanza la fase sin que su dependencia se haya satisfecho
- **THEN** el sistema no la ejecuta y registra el motivo
- **AND** no presenta la fase como completada

### Requirement: Puntos de intervención humana configurables

El sistema SHALL permitir definir puntos de intervención humana dentro del workflow para
aprobación, rechazo, solicitud de evidencia, solicitud de corrección, revisión de contradicciones,
adjudicación, excepción y cierre.

#### Scenario: Intervención humana configurada

- **GIVEN** un workflow con un punto de intervención humana habilitado
- **WHEN** una unidad alcanza ese punto
- **THEN** el sistema detiene la ejecución automática y registra el estado de espera
- **AND** la intervención queda como evento independiente

#### Scenario: Workflow sin intervención humana

- **GIVEN** un workflow que no configura ningún punto de intervención humana
- **WHEN** una unidad lo recorre por completo
- **THEN** el sistema registra la fase de revisión humana como `NO_APLICA`
- **AND** no declara que hubo revisión humana

### Requirement: Comparación de workflows

El sistema SHALL permitir comparar flujos humano, agéntico, multiagente e híbrido, así como
versiones distintas del algoritmo y workflows con configuraciones diferentes.

#### Scenario: Comparación de dos workflows comparables

- **GIVEN** dos workflows que operan sobre unidades y evidencias comparables
- **WHEN** el usuario los compara
- **THEN** el sistema presenta las diferencias con sus métricas y sus condiciones de comparación
- **AND** declara explícitamente que las condiciones se conservaron

#### Scenario: Workflows con unidades no comparables

- **GIVEN** dos workflows que operan sobre unidades o evidencias no comparables
- **WHEN** el usuario intenta compararlos
- **THEN** el sistema declara que no son comparables y el motivo
- **AND** no emite un veredicto de superioridad

#### Scenario: Comparación sin ganador declarado

- **GIVEN** dos workflows cuyas diferencias no permiten decidir
- **WHEN** el sistema presenta la comparación
- **THEN** no declara un ganador
- **AND** declara que el diseño no permite decidir
