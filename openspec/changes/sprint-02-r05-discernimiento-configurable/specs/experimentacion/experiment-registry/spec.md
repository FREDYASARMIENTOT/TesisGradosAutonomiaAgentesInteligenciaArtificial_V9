# Spec Delta

## Purpose

Registra y diferencia las rondas y ejecuciones experimentales R01–R05 de modo que cada una cargue
exclusivamente sus propios resultados y artefactos, distinguiendo los ocho identificadores que no
son intercambiables y declarando el estado de cada prerrequisito.

## ADDED Requirements

### Requirement: Diferenciación de los identificadores de una ronda

El sistema SHALL distinguir y almacenar por separado, para toda ronda, el identificador lógico de
ronda, el nombre físico de la carpeta, el identificador interno de ejecución, el periodo
académico, el origen de los datos, el alcance de la muestra, el tipo de referencia, el estado de
validación, la versión del algoritmo y la fecha de ejecución.

#### Scenario: Dos ejecuciones con nombre de carpeta similar

- **GIVEN** que existen una ronda y un reintento de esa misma ronda con carpetas de nombre similar
- **WHEN** se consulta el registro de experimentos
- **THEN** el sistema los presenta como ejecuciones distintas, cada una con su `run_id`, fecha y versión
- **AND** no fusiona sus resultados en una sola entrada

#### Scenario: Identificador interno distinto del nombre de carpeta

- **GIVEN** una ejecución cuyo identificador interno no coincide con el nombre de su carpeta
- **WHEN** se consulta la ficha de la ronda
- **THEN** el sistema muestra ambos valores por separado
- **AND** conserva el identificador acreditado por el manifiesto

### Requirement: Catálogo de rondas R01 a R05

El sistema SHALL exponer un catálogo con las rondas R01, R02, R03, R04 y R05, seleccionable desde
el portal, donde cada ronda declara su identificador, nombre, objetivo, periodo, alcance, tipo de
datos, origen, estado, versión del algoritmo, fecha, responsable, resultados, limitaciones y
auditoría.

#### Scenario: Selección de una ronda

- **WHEN** el usuario selecciona una ronda en el selector
- **THEN** el sistema carga exclusivamente los resultados y artefactos de esa ronda y de la ejecución elegida
- **AND** no mezcla resultados de otras rondas

#### Scenario: Ronda con varias ejecuciones

- **GIVEN** una ronda con más de una ejecución registrada
- **WHEN** el usuario accede a esa ronda
- **THEN** el sistema permite diferenciarlas por `run_id`, fecha, versión y periodo

#### Scenario: Métrica no publicada por la ronda

- **GIVEN** una ronda que no publica una métrica determinada
- **WHEN** se consulta esa métrica
- **THEN** el sistema muestra `NO_DISPONIBLE` con su motivo
- **AND** no completa el valor con una estimación ni con cero

### Requirement: Independencia de los estados de validación

El sistema SHALL mantener estados independientes y separados para la validación sintética,
agéntica, humana e institucional de cada ronda, sin derivar uno de otro.

#### Scenario: Ronda sin evaluadores humanos

- **GIVEN** una ronda sin evaluadores humanos designados
- **WHEN** se consulta su estado de validación
- **THEN** el sistema declara `EVALUACION_HUMANA_NO_DISPONIBLE`
- **AND** mantiene su estado sintético y agéntico según su propia evidencia

#### Scenario: Validación institucional sin evidencia autorizada

- **GIVEN** que no existe evidencia institucional autorizada
- **WHEN** se consulta el estado institucional
- **THEN** el sistema no emite la categoría `INSTITUCIONALIZADO_VERIFICADO`
- **AND** declara la ausencia de evidencia como limitación

### Requirement: Consulta de prerrequisitos de una ronda

El sistema SHALL permitir consultar qué necesitó cada ronda para ejecutarse, incluidos fuente de
datos, contratos, configuración, referencia, particiones, roles, agentes, skills, modelos, reglas,
workflows, umbrales, dependencias, pruebas previas y autorizaciones.

#### Scenario: Estado de un prerrequisito

- **WHEN** el usuario consulta los prerrequisitos de una ronda
- **THEN** cada prerrequisito muestra uno de los estados `CUMPLE`, `NO_CUMPLE`, `NO_DISPONIBLE`, `NO_DOCUMENTADO` o `NO_APLICA`
- **AND** el sistema no completa un vacío documental mediante una suposición

#### Scenario: Prerrequisito no documentado

- **GIVEN** una ronda histórica que no documentó la semilla de su bootstrap
- **WHEN** se consulta ese prerrequisito
- **THEN** el sistema lo declara `NO_DOCUMENTADO`
- **AND** no lo infiere del resto de los artefactos

### Requirement: Preservación del histórico R01 a R04

El sistema SHALL tratar las rondas R01 a R04 como evidencia histórica de solo lectura, sin
modificar sus artefactos, sus manifiestos ni sus resultados.

#### Scenario: Intento de escritura sobre una ronda histórica

- **GIVEN** una ronda histórica sellada
- **WHEN** cualquier operación intenta modificar sus artefactos
- **THEN** el sistema rechaza la operación
- **AND** registra el intento sin alterar el árbol histórico

#### Scenario: Artefacto histórico con discrepancia

- **GIVEN** un artefacto histórico cuyas cifras discrepan de su informe
- **WHEN** se consulta ese artefacto
- **THEN** el sistema lo presenta con la discrepancia declarada
- **AND** no lo presenta como íntegramente verificado
