# Spec Delta

## Purpose

Permite configurar sin editar código los roles, skills, agentes, subagentes y modelos que
intervienen en un experimento, con versionado, condiciones de uso declaradas y restricciones
verificables.

## ADDED Requirements

### Requirement: Gestión de roles

El sistema SHALL permitir crear, editar y desactivar roles, asignarles responsabilidades, definir
sus entradas y salidas, asociarles criterios de evaluación, configurar sus restricciones y
vincularlos con agentes.

#### Scenario: Creación de un rol

- **WHEN** el usuario define un rol con sus responsabilidades, entradas, salidas y criterios
- **THEN** el sistema lo registra con su versión y su hash de contenido
- **AND** queda disponible para asociarlo a un agente

#### Scenario: Desactivación de un rol en uso

- **GIVEN** un rol referenciado por una ejecución ya registrada
- **WHEN** el usuario lo desactiva
- **THEN** el sistema impide su uso en ejecuciones nuevas
- **AND** conserva intacta la referencia de la ejecución anterior

#### Scenario: Edición de un rol ya utilizado

- **GIVEN** un rol que participó en una ejecución
- **WHEN** el usuario lo edita
- **THEN** el sistema produce una versión nueva
- **AND** no sobrescribe la versión que la ejecución utilizó

### Requirement: Gestión de skills

El sistema SHALL permitir registrar skills, versionarlas, asociarlas a roles, definir sus
instrucciones y parámetros, establecer sus condiciones de uso, registrar sus cambios y ejecutar
sus pruebas.

#### Scenario: Asociación de una skill a un rol

- **WHEN** el usuario asocia una skill a un rol
- **THEN** el sistema registra la asociación con la versión de la skill
- **AND** la deja disponible para los agentes que tengan ese rol

#### Scenario: Cambio de una skill versionada

- **GIVEN** una skill con versión publicada
- **WHEN** se modifica su contenido
- **THEN** el sistema crea una versión nueva y conserva la anterior
- **AND** registra el cambio con su justificación

### Requirement: Diseño de agentes y subagentes

El sistema SHALL permitir configurar el agente principal, los agentes especializados y los
subagentes, junto con su jerarquía, dependencias, responsabilidades, herramientas, memoria
autorizada, modelo, parámetros, restricciones y contratos de comunicación.

#### Scenario: Jerarquía con subagentes

- **GIVEN** un agente con subagentes dependientes
- **WHEN** el sistema valida la configuración
- **THEN** verifica que la jerarquía y las dependencias son acíclicas y coherentes
- **AND** rechaza una configuración con dependencia circular

#### Scenario: Subagente sin modelo asignado

- **GIVEN** un subagente cuya configuración no declara modelo
- **WHEN** se intenta usar en una ejecución
- **THEN** el sistema lo rechaza indicando el elemento faltante
- **AND** no le asigna un modelo por defecto implícito

### Requirement: Restricción de acceso a fuentes sensibles

El sistema SHALL denegar por omisión el acceso de todo agente a fuentes sensibles y a la bóveda
criptográfica, y SHALL exigir una habilitación explícita para concederlo.

#### Scenario: Agente nuevo sin habilitación

- **WHEN** se registra un agente nuevo
- **THEN** su configuración no incluye acceso a fuentes sensibles ni a la bóveda
- **AND** el acceso solo se concede mediante una habilitación explícita y registrada

#### Scenario: Intento de acceso no habilitado

- **GIVEN** un agente sin habilitación de acceso a la bóveda
- **WHEN** una ejecución intenta leer de la bóveda
- **THEN** el sistema deniega el acceso y registra el intento
- **AND** no expone el contenido protegido

### Requirement: Configuración de modelos

El sistema SHALL permitir registrar la configuración de los modelos disponibles, incluyendo
proveedor, nombre, versión, parámetros, contexto, herramientas, restricciones, fecha de
configuración y pruebas efectuadas.

#### Scenario: Registro de un modelo

- **WHEN** el usuario registra un modelo con su proveedor, versión y parámetros
- **THEN** el sistema lo almacena con su fecha de configuración
- **AND** queda disponible para asignarlo a un agente

#### Scenario: Intento de almacenar un secreto

- **GIVEN** un campo de configuración de modelo que contiene una credencial
- **WHEN** el sistema valida la entrada
- **THEN** rechaza el almacenamiento del secreto
- **AND** no lo persiste ni lo muestra en la interfaz ni en los manifiestos
