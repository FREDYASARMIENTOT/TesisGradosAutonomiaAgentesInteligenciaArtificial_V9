# Spec Delta

## ADDED Requirements

### Requirement: Prueba de preservación del histórico R01 a R04

El sprint SHALL incluir una prueba que verifique que los artefactos de las rondas R01 a R04
conservan los hashes que tenían antes de la ejecución del sprint, con su estado de verificación
declarado por ronda.

#### Scenario: Histórico intacto

- **WHEN** la prueba recalcula los hashes de los artefactos históricos
- **THEN** coinciden con los registrados antes de la ejecución del sprint
- **AND** la prueba declara el número de archivos verificados y los que no verifican

#### Scenario: Artefacto histórico con discrepancia preexistente

- **GIVEN** un artefacto histórico cuyo hash ya no coincidía antes del sprint
- **WHEN** la prueba evalúa su estado
- **THEN** lo clasifica con su estado propio, distinto de una alteración causada por el sprint
- **AND** SHALL NOT presentarlo como íntegramente verificado

### Requirement: Prueba de la verificación de prerrequisitos

El sprint SHALL incluir una prueba que verifique que el sistema informa el estado de cada
prerrequisito de una ronda y que no completa un vacío documental con un valor supuesto.

#### Scenario: Prerrequisito no documentado

- **WHEN** la prueba consulta un prerrequisito que la ronda no documentó
- **THEN** el sistema responde `NO_DOCUMENTADO` y la prueba lo confirma

#### Scenario: Intento de completar un vacío

- **WHEN** la prueba verifica que ningún prerrequisito ausente recibe un valor inferido
- **THEN** todos los ausentes figuran con su estado explícito y la prueba pasa

### Requirement: Prueba de no fuga entre particiones

El sprint SHALL incluir una prueba que verifique que ninguna unidad, expediente ni versión
pertenece a más de una partición, y que el agrupamiento se hizo por unidad.

#### Scenario: Particiones disjuntas

- **WHEN** la prueba recalcula la pertenencia de cada unidad a las particiones
- **THEN** ninguna unidad aparece en dos particiones y la prueba pasa

#### Scenario: Fuga introducida

- **GIVEN** una unidad forzada artificialmente en dos particiones
- **WHEN** la prueba ejecuta la verificación de fuga
- **THEN** la detección falla y señala la unidad infractora

### Requirement: Prueba de monotonía y no degeneración del calibrador

El sprint SHALL incluir pruebas que verifiquen que la función isotónica es monótona no decreciente y
que un calibrador degenerado se detecta y se declara como no calibrable.

#### Scenario: Monotonía verificada

- **WHEN** la prueba recorre la escalera isotónica de un calibrador ajustado
- **THEN** ninguna probabilidad decrece respecto de la anterior y la prueba pasa

#### Scenario: Calibrador degenerado detectado

- **GIVEN** un ajuste que produce un único bloque
- **WHEN** la prueba evalúa la calibración
- **THEN** el sistema lo declara `NO_CALIBRABLE` y la prueba lo confirma

### Requirement: Prueba de fuga de información en la calibración

El sprint SHALL incluir una prueba que verifique que el calibrador se ajustó únicamente con la
partición de entrenamiento y que no se reajustó con las particiones de evaluación.

#### Scenario: Ajuste restringido

- **WHEN** la prueba solicita ajustar el calibrador con una partición distinta de la de entrenamiento
- **THEN** el sistema rechaza la operación y la prueba lo confirma

#### Scenario: Sin reajuste en la evaluación

- **WHEN** la prueba compara el calibrador aplicado a cada partición
- **THEN** todas las particiones usan el mismo calibrador y la prueba pasa

### Requirement: Prueba de correspondencia entre fila del Excel y unidad de análisis

El sprint SHALL incluir una prueba que verifique que cada fila del archivo exportado corresponde a
una unidad de análisis resuelta y que la etapa exportada coincide con el registro de eventos.

#### Scenario: Correspondencia verificada

- **WHEN** la prueba recorre las filas del archivo exportado
- **THEN** cada fila tiene su unidad resuelta y su etapa coincide con el último evento registrado
- **AND** el número de filas del archivo coincide con el declarado en el manifiesto

#### Scenario: Correspondencia ambigua

- **GIVEN** una fila cuya correspondencia con una unidad no puede resolverse
- **WHEN** la prueba evalúa su etapa
- **THEN** el sistema la declara ambigua y no le asigna una trayectoria inventada

### Requirement: Prueba de exportación sin pérdida de registros

El sprint SHALL incluir una prueba que verifique que la exportación conserva el número de registros,
el orden de las columnas y los valores originales, y que añade únicamente la columna final de etapa.

#### Scenario: Sin pérdida de registros

- **WHEN** la prueba compara el número de registros del archivo de entrada y del de salida
- **THEN** coinciden y la prueba pasa

#### Scenario: Columna de etapa al final

- **WHEN** la prueba inspecciona los encabezados del archivo de salida
- **THEN** la última columna es `ETAPA_TRAYECTORIA` y las columnas originales conservan su orden
- **AND** no existe ninguna otra columna añadida

#### Scenario: Fuente protegida tras la exportación

- **WHEN** la prueba recalcula el hash del archivo fuente
- **THEN** coincide con el registrado antes de la exportación y la prueba lo confirma

### Requirement: Prueba de independencia del núcleo respecto del dominio académico

El sprint SHALL incluir una prueba automatizada que verifique que el núcleo general no contiene
referencias a entidades del dominio académico.

#### Scenario: Núcleo independiente

- **WHEN** la prueba analiza el código del núcleo general
- **THEN** no encuentra referencias a asignaturas, docentes, grupos, periodos ni facultades
- **AND** la prueba pasa

#### Scenario: Dependencia introducida

- **GIVEN** una modificación que introduce en el núcleo una referencia a una entidad académica
- **WHEN** la prueba ejecuta la verificación
- **THEN** falla y señala el símbolo infractor

### Requirement: Prueba de ejecución del núcleo sin el perfil académico

El sprint SHALL incluir una prueba que ejecute el núcleo general sobre un perfil distinto del de
oferta académica y verifique que completa la trayectoria.

#### Scenario: Ejecución con perfil genérico

- **WHEN** la prueba ejecuta el núcleo sobre un perfil sin relación con la oferta académica
- **THEN** el sistema completa la trayectoria de discernimiento y produce un resultado trazable
- **AND** la prueba pasa sin cargar el perfil académico

### Requirement: Rechazo de pruebas vacuas

El sprint SHALL incluir una verificación automatizada que detecte las pruebas que no pueden fallar y
SHALL NOT contarlas como superadas.

#### Scenario: Batería sin pruebas vacuas

- **WHEN** la verificación analiza la batería de pruebas
- **THEN** no encuentra pruebas vacuas y la verificación pasa
- **AND** el conteo informado corresponde a pruebas que ejecutaron su aserción

#### Scenario: Prueba vacua introducida

- **GIVEN** una prueba que devuelve un valor verdadero sin aserción
- **WHEN** la verificación analiza la batería
- **THEN** la señala y la batería no se considera superada

### Requirement: Verificación del recorrido completo en localhost

El sprint SHALL incluir una verificación por red contra el servicio local que recorra el sistema
completo, exigiendo contenido real en cada respuesta y no solo un código de éxito.

#### Scenario: Recorrido completo

- **WHEN** la verificación recorre el servicio local por red
- **THEN** cada comprobación exige contenido real en la respuesta y la verificación informa cuántas superó
- **AND** declara el número de verificaciones ejecutadas

#### Scenario: Respuesta sin contenido

- **GIVEN** un punto de la API que responde con un código de éxito y sin contenido
- **WHEN** la verificación lo comprueba
- **THEN** no lo cuenta como verificación superada

### Requirement: Control positivo de los defectos heredados

El sprint SHALL incluir un control positivo por cada defecto crítico heredado de las rondas
anteriores, de modo que la puerta que lo previene se demuestre fallando cuando el defecto se
reintroduce.

#### Scenario: Defecto reintroducido

- **GIVEN** una puerta que previene un defecto crítico heredado
- **WHEN** la prueba reintroduce deliberadamente el defecto
- **THEN** la puerta falla y la prueba lo detecta

#### Scenario: Ausencia de control positivo

- **GIVEN** una puerta sin control positivo asociado
- **WHEN** se audita la cobertura de las puertas
- **THEN** la falta se reporta como cobertura incompleta
- **AND** la puerta no se declara verificada
