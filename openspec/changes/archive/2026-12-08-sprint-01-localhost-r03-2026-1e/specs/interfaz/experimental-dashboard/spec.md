# Spec Delta — interfaz/experimental-dashboard

## Purpose

Establece qué debe mostrar la interfaz web al consultar un experimento externo ya
ejecutado: su módulo de experimentos, su panel de resumen, sus particiones, sus métricas de
discriminación y calibración, sus controles negativos, su estado de auditoría y sus hashes,
con trazabilidad de cada cifra hacia el artefacto que la respalda.

## ADDED Requirements

### Requirement: Módulo de experimentos disponibles

La interfaz SHALL ofrecer un módulo que liste los experimentos disponibles. Por cada
experimento SHALL mostrar su identificador, su origen, su estado, su periodo, su manifiesto
de resultados y su nivel de verificación. El sistema SHALL NOT listar como disponible un
experimento cuyos artefactos esenciales no existan.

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

### Requirement: Panel de resumen del experimento

La interfaz SHALL mostrar un panel de R03 2026-1E con el resumen de ejecución, el número de
unidades evaluadas, el tamaño efectivo cuando esté disponible, las particiones, los roles y
agentes ejecutados, las probabilidades, los resultados de evaluación, las métricas de
discriminación, las métricas de calibración, los intervalos de confianza, los controles
negativos, el estado de auditoría y los hashes de los artefactos.

#### Scenario: Panel con datos reales

- **WHEN** el operador abre el panel de R03 2026-1E
- **THEN** cada sección muestra el valor real leído del artefacto correspondiente y declara
  su partición y su fuente

#### Scenario: Métrica no disponible

- **WHEN** una métrica solicitada no existe en los artefactos del experimento
- **THEN** la interfaz muestra `NO_DISPONIBLE_EN_R03` en ese campo y SHALL NOT completarlo
  con un valor inferido, estimado ni de otro experimento

### Requirement: Trazabilidad de cada cifra

Toda cifra mostrada SHALL poder rastrearse a un artefacto de origen. La interfaz SHALL
indicar, por cada bloque de cifras, el artefacto del que provienen, la partición a la que
corresponden y el estado de verificación de ese artefacto.

#### Scenario: Cifra rastreable

- **WHEN** el operador consulta el detalle de una cifra
- **THEN** ve el artefacto de origen, la partición, el denominador y el estado de
  verificación del artefacto

#### Scenario: Cifra sin origen verificado

- **WHEN** una cifra proviene de un artefacto cuyo hash no coincide con el manifiesto
- **THEN** la interfaz la marca como no verificada y explica la discrepancia

### Requirement: Declaración de particiones y sus relaciones

La interfaz SHALL mostrar las particiones del experimento con su tamaño, y SHALL declarar
explícitamente cuando una partición es subconjunto de otra en lugar de presentarla como
conjunto independiente.

#### Scenario: Partición anidada declarada

- **WHEN** una partición de evaluación es subconjunto de otra
- **THEN** la interfaz lo declara y SHALL NOT presentarla como validación externa
  independiente

### Requirement: Panel CORP con datos reales de la ejecución

La interfaz SHALL presentar la evaluación CORP del experimento con la curva de
confiabilidad, las probabilidades pronosticadas frente a las frecuencias observadas, el ECE,
el Brier, el LogLoss y el AUC, y SHALL mostrar el resultado antes y después de la
calibración. Cada elemento SHALL declarar el experimento, la partición, la variable
objetivo, la fuente, el estado de validez, la fecha y la versión.

#### Scenario: Curva de confiabilidad renderizada

- **WHEN** el operador abre el panel CORP de R03 2026-1E
- **THEN** la curva se dibuja a partir de los bloques reales del artefacto CORP con sus
  intervalos de confianza, y se declara la partición y el método

#### Scenario: Comparación antes y después

- **WHEN** el artefacto declara valores de calibración previos y posteriores
- **THEN** ambos se muestran de forma comparable y se declara que el ajuste se hizo sólo
  con la partición de entrenamiento

#### Scenario: Descomposición no interpretable

- **WHEN** el artefacto advierte que la descomposición no es interpretable por tamaño de
  bloque o escasez de eventos
- **THEN** la interfaz reproduce esa advertencia junto a los componentes y SHALL NOT
  presentarlos como conclusión

#### Scenario: Figura de otro experimento

- **WHEN** una figura disponible corresponde a una ronda distinta de R03 2026-1E
- **THEN** la interfaz SHALL NOT mostrarla dentro del panel CORP de este experimento

### Requirement: Panel de trazabilidad y sólo lectura

La interfaz SHALL permitir consultar el manifiesto, los archivos principales, los hashes, el
estado de las pruebas, el estado de auditoría, las limitaciones y los enlaces a informes.
La interfaz MUST NOT ofrecer ninguna acción que modifique los artefactos históricos.

#### Scenario: Consulta de trazabilidad

- **WHEN** el operador abre el panel de trazabilidad
- **THEN** ve el manifiesto, los hashes verificados, el estado de las pruebas y de la
  auditoría, y las limitaciones declaradas

#### Scenario: Ausencia de acciones de escritura

- **WHEN** se inspeccionan las acciones ofrecidas en las vistas del experimento externo
- **THEN** ninguna permite escribir, mover, renombrar ni eliminar artefactos del origen

### Requirement: Declaración visible del entorno sintético

La interfaz SHALL mostrar de forma visible que los datos del experimento son sintéticos y
SHALL NOT presentarlos como validación humana real ni institucional. La leyenda SHALL
permanecer visible en las vistas que expongan cifras.

#### Scenario: Leyenda presente

- **WHEN** el operador navega por las vistas del experimento
- **THEN** la leyenda de demostración sintética permanece visible junto a las cifras

### Requirement: Navegación sin dependencia de archivos inaccesibles

La navegación del módulo de experimentos y de sus paneles SHALL funcionar con los recursos
servidos por la propia aplicación. La interfaz SHALL NOT depender de rutas locales del
sistema de archivos para renderizar, ni exponer rutas absolutas del equipo del
investigador.

#### Scenario: Navegación completa

- **WHEN** el operador recorre el menú y los paneles del experimento
- **THEN** todas las vistas cargan sin errores críticos en consola y sin solicitar recursos
  de rutas absolutas locales

#### Scenario: Recurso no servido

- **WHEN** un recurso complementario no está disponible
- **THEN** la vista lo declara como no disponible y continúa siendo navegable
