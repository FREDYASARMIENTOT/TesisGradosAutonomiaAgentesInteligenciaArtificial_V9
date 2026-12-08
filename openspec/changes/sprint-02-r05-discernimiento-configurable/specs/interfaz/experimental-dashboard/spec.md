# Spec Delta

## MODIFIED Requirements

### Requirement: Módulo de experimentos disponibles

La interfaz SHALL ofrecer un módulo que liste los experimentos disponibles y un selector de rondas
R01, R02, R03, R04 y R05. Por cada ronda SHALL mostrar su identificador, su origen, su estado, su
periodo, su manifiesto de resultados y su nivel de verificación. Al seleccionar una ronda SHALL
cargar exclusivamente los artefactos de esa ronda y de la ejecución elegida. El sistema SHALL NOT
listar como disponible un experimento cuyos artefactos esenciales no existan.

#### Scenario: Experimento disponible

- **WHEN** el operador abre el módulo de experimentos con R03 2026-1E verificado
- **THEN** la lista contiene una entrada con identificador, origen `DEMO_SINTETICA_CONTROLADA`,
  estado declarado, periodo `2026-1E`, manifiesto y nivel de verificación

#### Scenario: Experimento con artefactos esenciales ausentes

- **WHEN** faltan las métricas, el CORP o el manifiesto de un experimento
- **THEN** ese experimento no aparece como disponible y se explica qué artefacto falta

#### Scenario: Listado de otro periodo

- **WHEN** el sistema detecta un experimento de periodo distinto
- **THEN** aparece identificado con su propio periodo y no se mezcla con R03 2026-1E

#### Scenario: Selección de una ronda

- **WHEN** el operador selecciona una de las rondas R01 a R05 en el selector
- **THEN** la interfaz carga únicamente los resultados y artefactos de esa ronda y de la ejecución elegida
- **AND** no muestra cifras de ninguna otra ronda

#### Scenario: Ronda con varias ejecuciones

- **GIVEN** una ronda con más de una ejecución registrada
- **WHEN** el operador accede a esa ronda
- **THEN** la interfaz permite diferenciar las ejecuciones por `run_id`, fecha, versión y periodo

#### Scenario: Ronda histórica de solo lectura

- **GIVEN** una ronda histórica R01 a R04
- **WHEN** el operador la consulta
- **THEN** la interfaz la presenta como evidencia histórica de solo lectura
- **AND** no ofrece ninguna acción que modifique sus artefactos

## ADDED Requirements

### Requirement: Módulo de configuración de los componentes del experimento

La interfaz SHALL ofrecer un módulo que permita configurar roles, skills, agentes, subagentes,
modelos, fases, workflows y reglas, con su versionado y sus restricciones.

#### Scenario: Configuración de un componente

- **WHEN** el operador crea o edita un componente de la configuración
- **THEN** la interfaz registra una versión nueva y muestra su hash de contenido
- **AND** no ofrece ninguna acción que sobrescriba una versión ya utilizada en una ejecución

#### Scenario: Restricción de acceso a la bóveda

- **WHEN** el operador configura un agente
- **THEN** la interfaz no concede acceso a la bóveda ni a fuentes sensibles por omisión
- **AND** la concesión exige una habilitación explícita y registrada

### Requirement: Módulo de ejecución experimental

La interfaz SHALL permitir crear una ejecución, seleccionar sus datos, configurar el algoritmo,
lanzar sus workflows y registrar sus resultados.

#### Scenario: Lanzamiento de una ejecución

- **WHEN** el operador configura y lanza una ejecución
- **THEN** la interfaz registra la ejecución con su configuración versionada y su semilla
- **AND** muestra el avance y el resultado de cada fase

#### Scenario: Ejecución sin configuración completa

- **GIVEN** una ejecución cuya configuración está incompleta
- **WHEN** el operador intenta lanzarla
- **THEN** la interfaz indica exactamente qué elemento falta
- **AND** no completa el elemento con un valor por omisión silencioso

### Requirement: Módulo de discernimiento

La interfaz SHALL permitir consultar las evidencias, las contradicciones, las interpretaciones, las
probabilidades, la incertidumbre y las decisiones de cada unidad evaluada.

#### Scenario: Consulta del discernimiento de una unidad

- **WHEN** el operador abre el discernimiento de una unidad
- **THEN** la interfaz muestra sus evidencias, sus argumentos a favor y en contra, sus contradicciones, su probabilidad y su incertidumbre
- **AND** distingue la evidencia ausente de la evidencia negativa

### Requirement: Módulo de calibración y CORP

La interfaz SHALL permitir consultar los resultados antes y después de la calibración, los bloques
isotónicos, los diagramas de confiabilidad, los indicadores y los intervalos.

#### Scenario: Consulta de la calibración

- **WHEN** el operador abre el módulo de calibración
- **THEN** la interfaz muestra la cadena de probabilidades con su procedencia y los bloques del calibrador
- **AND** declara la partición de ajuste y la partición evaluada

#### Scenario: Calibrador degenerado

- **GIVEN** un calibrador que colapsó a una constante
- **WHEN** la interfaz muestra su resultado
- **THEN** lo declara como no calibrable y muestra la discriminación sobre la señal cruda
- **AND** no presenta el valor de azar como resultado negativo genuino

### Requirement: Módulo comparador

La interfaz SHALL permitir comparar algoritmos, roles, agentes, workflows y flujos de evaluación,
declarando si las condiciones de comparación se conservaron.

#### Scenario: Comparación de dos configuraciones

- **WHEN** el operador compara dos configuraciones
- **THEN** la interfaz presenta sus diferencias con sus métricas e intervalos
- **AND** declara si las unidades y evidencias comparadas son comparables

#### Scenario: Comparación que no permite decidir

- **GIVEN** una comparación cuyo diseño no permite atribuir diferencias
- **WHEN** la interfaz presenta el resultado
- **THEN** no declara un ganador
- **AND** declara que el diseño no permite decidir

### Requirement: Módulo de trayectoria

La interfaz SHALL permitir recorrer cada registro a través de todas las fases de su recorrido, desde
la fuente hasta la decisión final.

#### Scenario: Recorrido de un registro

- **WHEN** el operador abre la trayectoria de un registro
- **THEN** la interfaz presenta sus pasos en orden con su agente, rol, skill, modelo, regla, marca temporal, hash y resultado
- **AND** declara los pasos no alcanzados con su motivo

### Requirement: Módulo de exportaciones

La interfaz SHALL permitir generar los archivos de oferta académica procesada con la columna final
`ETAPA_TRAYECTORIA` y consultar su manifiesto de exportación.

#### Scenario: Generación de una exportación

- **WHEN** el operador solicita la exportación de un conjunto procesado
- **THEN** la interfaz genera el archivo y muestra su manifiesto con la distribución por etapa
- **AND** permite descargar el archivo generado

#### Scenario: Conjunto no disponible en la fuente

- **GIVEN** un conjunto que la fuente no provee
- **WHEN** el operador consulta las exportaciones
- **THEN** la interfaz declara ese conjunto como no disponible con su motivo
- **AND** no ofrece un archivo que aparente contenerlo

### Requirement: Módulo de auditoría y trazabilidad

La interfaz SHALL permitir consultar los hashes, la evidencia, los cambios, las versiones, los
controles y las limitaciones del experimento.

#### Scenario: Consulta de la auditoría

- **WHEN** el operador abre el módulo de auditoría
- **THEN** la interfaz muestra el veredicto, los hallazgos por severidad y sus condiciones de levantamiento
- **AND** permite rastrear cada hallazgo hasta su evidencia

### Requirement: Preservación de la identidad visual y los componentes existentes

La interfaz SHALL conservar la identidad visual y los componentes reutilizables establecidos y
MUST NOT someter el producto a un rediseño integral.

#### Scenario: Verificación de continuidad visual

- **WHEN** se comparan las vistas nuevas con las del Sprint 1
- **THEN** comparten la misma estructura de navegación, los mismos componentes y los mismos estilos base
- **AND** las vistas del Sprint 1 siguen operando sin cambios

#### Scenario: Carga de los módulos nuevos

- **WHEN** el operador recorre los módulos nuevos
- **THEN** cargan sin errores críticos en consola
- **AND** las utilidades compartidas del Sprint 1 siguen disponibles sin redefinirse
