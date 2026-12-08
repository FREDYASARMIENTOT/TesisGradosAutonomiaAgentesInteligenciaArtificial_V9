# Spec Delta

## Purpose

Genera una copia de salida en formato Excel de cada conjunto de oferta procesado, que conserva
íntegramente el contenido original y añade como última columna la etapa de trayectoria alcanzada por
cada registro.

## ADDED Requirements

### Requirement: Conservación íntegra del contenido original

El sistema SHALL generar un archivo de salida nuevo que conserve las hojas originales, el orden
original de las columnas, los registros originales, los valores originales y los formatos, sin
modificar el archivo fuente.

#### Scenario: Generación de la salida

- **GIVEN** un archivo de oferta autorizado
- **WHEN** el sistema genera su salida
- **THEN** el archivo de salida conserva las hojas, el orden de columnas, los registros y los valores originales
- **AND** el archivo fuente permanece sin cambios, verificado por su hash

#### Scenario: Modificación del archivo fuente

- **GIVEN** una ejecución de exportación completada
- **WHEN** el sistema verifica el archivo fuente
- **THEN** su hash coincide con el registrado antes de la exportación
- **AND** si no coincide, el sistema declara el defecto

### Requirement: Columna única de etapa al final

El sistema SHALL añadir una única columna nueva denominada `ETAPA_TRAYECTORIA` al final de cada hoja
de datos aplicable, y MUST NOT reordenar las columnas existentes ni añadir otras columnas.

#### Scenario: Posición de la columna añadida

- **WHEN** el sistema escribe la columna de etapa
- **THEN** `ETAPA_TRAYECTORIA` es la última columna de la hoja
- **AND** las columnas originales conservan su orden y su nombre

#### Scenario: Adición de columnas adicionales

- **WHEN** se audita el archivo de salida
- **THEN** la única columna añadida respecto al original es `ETAPA_TRAYECTORIA`
- **AND** no existe ninguna otra columna nueva

### Requirement: Etapa correspondiente a la última fase alcanzada

El sistema SHALL registrar en cada celda la última etapa efectivamente alcanzada por ese registro,
con evidencia de su ejecución, y MUST NOT asignar una etapa por estar programada.

#### Scenario: Registro que completó el proceso

- **GIVEN** un registro cuya trayectoria alcanzó la publicación
- **WHEN** el sistema escribe su etapa
- **THEN** la celda indica la etapa final alcanzada con su código
- **AND** coincide con el último evento registrado para ese registro

#### Scenario: Registro que no ingresó al proceso

- **GIVEN** un registro que no ingresó al proceso
- **WHEN** el sistema escribe su etapa
- **THEN** la celda indica `00_NO_INGRESADO`
- **AND** no le asigna una etapa posterior

#### Scenario: Registro detenido por una validación

- **GIVEN** un registro detenido por una validación
- **WHEN** el sistema escribe su etapa
- **THEN** la celda indica el estado de bloqueo y la etapa donde ocurrió
- **AND** conserva el estado específico si se detuvo por insuficiencia o contradicción

#### Scenario: Etapa que no aplica

- **GIVEN** un registro para el que una etapa no aplica
- **WHEN** el sistema determina su etapa
- **THEN** no registra esa etapa como ejecutada
- **AND** registra la última etapa que sí se ejecutó

### Requirement: Correspondencia entre fila y unidad de análisis

El sistema SHALL resolver la correspondencia entre cada fila original y su unidad de análisis antes
de propagar un estado de trayectoria, y MUST NOT inventar la trayectoria de una fila cuya
correspondencia sea ambigua.

#### Scenario: Fila con varias actividades

- **GIVEN** un registro que contiene varias actividades
- **WHEN** el sistema resuelve su correspondencia con la unidad de análisis
- **THEN** determina la unidad antes de propagar el estado
- **AND** registra la correspondencia aplicada

#### Scenario: Correspondencia ambigua

- **GIVEN** una fila cuya correspondencia con una unidad no puede resolverse con evidencia
- **WHEN** el sistema determina su etapa
- **THEN** no le asigna una trayectoria inventada
- **AND** la declara como ambigua con su motivo

### Requirement: Manifiesto de exportación verificable

El sistema SHALL generar un manifiesto de exportación que permita verificar archivo de entrada,
archivo de salida, periodo, nivel académico, ronda, ejecución, número de registros, número de
registros procesados, número de registros pendientes, distribución por etapa y hash del archivo
generado.

#### Scenario: Consulta del manifiesto

- **WHEN** el usuario consulta el manifiesto de una exportación
- **THEN** el sistema muestra los elementos declarados con sus valores
- **AND** el hash del archivo generado permite verificar su integridad

#### Scenario: Distribución por etapa

- **GIVEN** una exportación completada
- **WHEN** el sistema publica su manifiesto
- **THEN** informa cuántos registros quedaron en cada etapa
- **AND** la suma de la distribución coincide con el número de registros del archivo

### Requirement: Nomenclatura ajustada a la fuente real

El sistema SHALL nombrar cada archivo de salida de acuerdo con el archivo realmente encontrado, y
MUST NOT generar un archivo que aparente contener un periodo o un nivel académico ausente en la
fuente.

#### Scenario: Nivel académico derivado

- **GIVEN** un conjunto cuyo nivel académico fue derivado y no proviene de un campo de la fuente
- **WHEN** el sistema nombra y describe el archivo de salida
- **THEN** declara que el nivel es derivado y con qué regla
- **AND** no lo presenta como un campo nativo de la fuente

#### Scenario: Periodo o nivel inexistente en la fuente

- **GIVEN** un periodo o nivel académico que la fuente no contiene
- **WHEN** el sistema prepara las exportaciones
- **THEN** no genera un archivo para ese periodo o nivel
- **AND** declara su ausencia con el motivo
