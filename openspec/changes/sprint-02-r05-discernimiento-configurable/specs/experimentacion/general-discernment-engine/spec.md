# Spec Delta

## Purpose

Define el núcleo algorítmico reutilizable del discernimiento institucional, independiente de
cualquier dominio particular, de modo que un caso de estudio se incorpore como perfil
configurable y no como código acoplado.

## ADDED Requirements

### Requirement: Separación entre núcleo algorítmico y contexto de dominio

El sistema SHALL separar el motor general de discernimiento del adaptador de entrada documental,
el modelo genérico de contenido y el perfil de cada dominio, de modo que el núcleo pueda
ejecutarse sin el perfil de oferta académica.

#### Scenario: Ejecución del núcleo sin el perfil académico

- **GIVEN** el núcleo general instalado sin el perfil de oferta académica
- **WHEN** se ejecuta sobre un perfil genérico
- **THEN** el sistema completa la trayectoria de discernimiento
- **AND** no requiere ninguna dependencia del caso académico

#### Scenario: Perfil de oferta ausente

- **GIVEN** un entorno donde el perfil de oferta no está disponible
- **WHEN** se invoca el motor general
- **THEN** el motor opera con normalidad sobre cualquier otro perfil válido
- **AND** no falla por la ausencia del perfil académico

### Requirement: Ausencia de reglas codificadas del dominio en el núcleo

El núcleo general MUST NOT contener reglas codificadas exclusivamente para asignaturas, docentes,
grupos académicos, periodos universitarios, oferta académica ni facultades.

#### Scenario: Inspección del núcleo

- **WHEN** se audita el código del núcleo general
- **THEN** no se encuentra ninguna referencia a las entidades del dominio académico
- **AND** la comprobación se ejecuta como prueba automatizada, no como revisión manual

#### Scenario: Dependencia introducida por descuido

- **GIVEN** una modificación que introduce en el núcleo una referencia a una entidad académica
- **WHEN** se ejecuta la verificación de independencia
- **THEN** la verificación falla y señala el símbolo infractor
- **AND** la modificación no se acepta como válida

### Requirement: Independencia del esquema de variables del caso académico

El sistema SHALL operar sin depender de los nombres de columna ni de los nombres de variable del
caso de estudio de oferta académica.

#### Scenario: Documento genérico sin columnas académicas

- **GIVEN** un documento de un dominio distinto sin ninguna columna del esquema académico
- **WHEN** el núcleo lo procesa con un perfil adecuado
- **THEN** el sistema produce un discernimiento trazable
- **AND** no requiere renombrar el documento a la estructura académica

#### Scenario: Renombrado de columnas del caso académico

- **GIVEN** una fuente del caso académico con sus columnas renombradas
- **WHEN** el perfil declara la nueva correspondencia
- **THEN** el sistema procesa el contenido sin modificar el núcleo
- **AND** el resultado es equivalente al obtenido con los nombres originales

### Requirement: Contrato de perfil de dominio configurable

El sistema SHALL admitir perfiles configurables que definan dominio institucional, tipo de
contenido, unidad de análisis, fuentes autorizadas, taxonomía, tipos de evidencia, reglas,
rúbricas, categorías de discernimiento, criterios de incertidumbre, umbrales, política de
adjudicación, workflows y requisitos de trazabilidad.

#### Scenario: Perfil incompleto

- **GIVEN** un perfil al que le falta un elemento obligatorio
- **WHEN** el sistema intenta cargarlo
- **THEN** rechaza el perfil e indica exactamente qué elemento falta
- **AND** no completa el elemento con un valor por omisión silencioso

#### Scenario: Perfil versionado

- **GIVEN** un perfil válido
- **WHEN** el sistema lo carga
- **THEN** registra su versión y su hash de contenido
- **AND** toda ejecución declara qué versión de perfil utilizó

### Requirement: Declaración del alcance de generalidad

El sistema SHALL declarar el alcance de la generalidad demostrada, distinguiendo la generalidad
estructural y funcional de la generalización empírica entre dominios.

#### Scenario: Ausencia de segundo dominio real

- **GIVEN** que no existe un segundo dominio institucional real autorizado
- **WHEN** el sistema informa su alcance
- **THEN** declara generalidad estructural y funcional demostrada
- **AND** declara explícitamente que no se ha demostrado generalización empírica entre dominios

#### Scenario: Afirmación de generalización sin datos

- **WHEN** cualquier artefacto del sistema afirma generalización empírica entre dominios
- **THEN** la afirmación requiere datos de un dominio independiente que la respalden
- **AND** sin ellos se declara no sostenida
