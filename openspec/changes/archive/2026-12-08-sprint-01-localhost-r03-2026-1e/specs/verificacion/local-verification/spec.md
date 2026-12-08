# Spec Delta — verificacion/local-verification

## Purpose

Establece las pruebas que deben demostrar que la ingesta del experimento externo es
correcta, que los artefactos de origen permanecen intactos, que la privacidad se respeta y
que la proyección local es reconstruible, de modo que el cierre del sprint se sostenga
sobre evidencia ejecutada y no sobre afirmaciones.

## ADDED Requirements

### Requirement: Prueba de identificación del experimento

El sprint SHALL incluir una prueba automatizada que verifique que el sistema identifica
R03 2026-1E por sus metadatos y que rechaza un candidato de otro periodo.

#### Scenario: Identificación correcta

- **WHEN** la prueba solicita el experimento del periodo `2026-1E`
- **THEN** el sistema devuelve el identificador de corrida esperado y la prueba pasa

#### Scenario: Rechazo de otro periodo

- **WHEN** la prueba presenta un candidato cuyo periodo declarado es `2026-1S`
- **THEN** el sistema lo rechaza como R03 2026-1E y la prueba lo confirma

### Requirement: Prueba de integridad de hashes

El sprint SHALL incluir una prueba que recalcule los hashes de los artefactos consumidos y
los compare con el manifiesto, y que verifique que un hash alterado se detecta.

#### Scenario: Manifiesto coherente

- **WHEN** la prueba recalcula los hashes de los artefactos verificados
- **THEN** coinciden con los declarados y la prueba pasa

#### Scenario: Alteración detectada

- **WHEN** la prueba introduce una alteración simulada en una copia de trabajo
- **THEN** el sistema marca el artefacto como alterado y la prueba lo confirma

### Requirement: Prueba de no escritura sobre el origen

El sprint SHALL incluir una prueba que demuestre que la ingesta no modifica los artefactos
de origen. La prueba SHALL comparar el estado del árbol de origen antes y después y SHALL
verificar que no hay archivos nuevos, modificados ni eliminados.

#### Scenario: Origen intacto tras la ingesta

- **WHEN** la prueba ejecuta la ingesta completa y compara hashes y fechas del origen
- **THEN** no hay ninguna diferencia y la prueba pasa

#### Scenario: Escritura rechazada

- **WHEN** la prueba intenta abrir un artefacto de origen en modo de escritura
- **THEN** la operación se rechaza y la prueba lo confirma

### Requirement: Prueba de carga de métricas y de métricas ausentes

El sprint SHALL incluir pruebas que verifiquen la carga de las métricas reales del
experimento y el comportamiento ante una métrica ausente.

#### Scenario: Métricas cargadas

- **WHEN** la prueba consulta las métricas del experimento
- **THEN** los valores coinciden con los del artefacto de origen y la prueba pasa

#### Scenario: Métrica ausente declarada

- **WHEN** la prueba consulta una métrica que el experimento no publica
- **THEN** la respuesta declara `NO_DISPONIBLE_EN_R03` y no contiene ningún valor sustituto

### Requirement: Prueba de separación de datos entre experimentos

El sprint SHALL incluir una prueba que verifique que la consulta de R03 2026-1E no
devuelve cifras de otra ronda ni de otro periodo.

#### Scenario: Consulta acotada al experimento

- **WHEN** la prueba consulta las métricas de R03 2026-1E
- **THEN** todos los valores provienen de artefactos de esa ronda y ninguno de otra

#### Scenario: Periodo distinto no contamina

- **WHEN** existen artefactos de otro periodo accesibles al sistema
- **THEN** no aparecen en la respuesta del experimento consultado y la prueba lo confirma

### Requirement: Prueba de reconstrucción de la proyección local

El sprint SHALL incluir una prueba que elimine la proyección local, la reconstruya desde
los artefactos y verifique que las cifras consultadas coinciden con las anteriores.

#### Scenario: Reconstrucción fiel

- **WHEN** la prueba reconstruye la proyección y vuelve a consultar las métricas
- **THEN** los valores coinciden con los de la primera consulta y la prueba pasa

#### Scenario: Proyección declarada

- **WHEN** la prueba consulta metadatos de la proyección
- **THEN** la respuesta la identifica como proyección local reconstruible con su fecha de
  sincronización y su procedencia

### Requirement: Prueba de privacidad

El sprint SHALL incluir una prueba que verifique que la ingesta y el inventario no exponen
datos personales, y que la guarda de privacidad del repositorio sigue detectando un caso
positivo de control.

#### Scenario: Ingesta sin datos personales

- **WHEN** la prueba somete las respuestas de la API y el inventario a la detección de
  datos personales
- **THEN** no encuentra ningún valor correspondiente a una persona real

#### Scenario: Control positivo de la guarda

- **WHEN** la prueba presenta a la guarda un caso positivo deliberado
- **THEN** la guarda lo detecta y la prueba lo confirma

### Requirement: Prueba de arranque, salud y detención

El sprint SHALL incluir pruebas que verifiquen que el backend arranca, que el endpoint de
salud responde con contenido coherente y que la detención controlada deja el puerto libre.

#### Scenario: Backend arranca y responde

- **WHEN** la prueba inicia el servicio y consulta el endpoint de salud
- **THEN** recibe estado operativo, tipo de base de datos y versión, y la prueba pasa

#### Scenario: Detención controlada

- **WHEN** la prueba detiene el servicio con el script de detención
- **THEN** el proceso termina, el archivo de estado se limpia y el puerto queda libre

#### Scenario: Detención que no mata procesos ajenos

- **WHEN** el puerto está ocupado por un proceso no iniciado por el script
- **THEN** el script de detención se niega a terminarlo y la prueba lo confirma

### Requirement: Prueba de navegación y de renderizado

El sprint SHALL incluir pruebas que verifiquen que las vistas del módulo de experimentos
cargan y que el panel CORP renderiza sus elementos a partir de datos reales.

#### Scenario: Vistas servidas

- **WHEN** la prueba solicita la página principal y los recursos de la interfaz
- **THEN** se sirven correctamente y contienen las vistas del experimento

#### Scenario: Panel CORP renderizado

- **WHEN** la prueba consulta los datos del panel CORP
- **THEN** recibe los bloques de la curva con sus intervalos y la definición binaria, y la
  prueba lo confirma

### Requirement: Verificación HTTP con contenido y no sólo con código

La verificación del despliegue local SHALL comprobar el contenido de las respuestas y SHALL
NOT considerar superada una comprobación por recibir un código HTTP de éxito. Una respuesta
que no contenga los datos esperados SHALL contar como fallo.

#### Scenario: Respuesta coherente

- **WHEN** se consulta un endpoint del experimento
- **THEN** la respuesta contiene los campos esperados con valores coherentes con el
  artefacto de origen

#### Scenario: Código de éxito sin contenido

- **WHEN** un endpoint responde con código de éxito pero sin los datos esperados
- **THEN** la verificación lo cuenta como fallo y lo informa

### Requirement: Reporte de resultados de las pruebas

El sprint SHALL registrar el resultado de cada prueba con su identificador, su descripción,
su estado, su evidencia y su observación. El reporte SHALL declarar explícitamente las
pruebas no ejecutadas y SHALL NOT contar como superada una prueba que terminó sin ejecutar
su aserción.

#### Scenario: Resultado registrado por prueba

- **WHEN** concluye la batería de aceptación
- **THEN** el reporte contiene una fila por prueba con su estado y su evidencia

#### Scenario: Prueba no ejecutada declarada

- **WHEN** una prueba no puede ejecutarse en el entorno disponible
- **THEN** se registra como no ejecutada con su causa y no se cuenta como superada
