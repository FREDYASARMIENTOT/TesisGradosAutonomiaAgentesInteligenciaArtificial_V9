# Spec Delta — experimentacion/r03-experiment-integration

## Purpose

Establece cómo la plataforma identifica sin ambigüedad el experimento R03 2026-1E, cómo
lee sus artefactos en modo de sólo lectura, cómo verifica su integridad y cómo publica un
inventario trazable, sin modificar el origen ni confundirlo con otra ronda.

## ADDED Requirements

### Requirement: Identificación inequívoca del experimento

El sistema SHALL identificar el experimento por sus metadatos verificables —identificador
de corrida, periodo, origen del escenario, unidad de análisis y fuente estructural— y
SHALL NOT identificarlo por la coincidencia parcial de un nombre de carpeta. Cuando existan
varios candidatos, el sistema SHALL declarar la ambigüedad y resolverla con evidencia.

#### Scenario: Identificación confirmada

- **WHEN** el sistema lee el manifiesto de integridad y la ficha técnica del candidato
- **THEN** confirma que el identificador de corrida, el periodo `2026-1E` y el origen
  declarado coinciden, y registra esa evidencia

#### Scenario: Candidato de otro periodo

- **WHEN** una carpeta contiene `R03` en su nombre pero su periodo declarado es `2026-1S`
- **THEN** el sistema la rechaza como candidata y no la carga como R03 2026-1E

#### Scenario: Ambigüedad entre varios candidatos

- **WHEN** más de una ruta satisface la búsqueda por nombre
- **THEN** el sistema informa la inconsistencia, muestra la evidencia de cada candidato y
  SHALL NOT cargar ninguno hasta que la evidencia determine el correcto

### Requirement: Correspondencia de periodo y unidad de análisis

El sistema SHALL verificar que el periodo declarado por el experimento coincide con el
periodo solicitado y que la unidad de análisis declarada es coherente con la del
manifiesto. Un desajuste SHALL impedir la carga.

#### Scenario: Correspondencia válida

- **WHEN** el periodo solicitado es `2026-1E` y el manifiesto declara `2026-1E`
- **THEN** la carga procede y la correspondencia queda registrada como verificada

#### Scenario: Desajuste de periodo

- **WHEN** el periodo solicitado y el declarado no coinciden
- **THEN** la carga se rechaza con el detalle del desajuste y no se publica ninguna cifra

### Requirement: Adaptador de sólo lectura

El adaptador SHALL abrir los artefactos de origen en modo de sólo lectura y MUST NOT
escribir, mover, renombrar ni eliminar ningún archivo del árbol experimental de origen. El
adaptador SHALL verificar que la ruta de origen es de sólo lectura antes de leer.

#### Scenario: Lectura sin efectos

- **WHEN** se ejecuta la ingesta completa y después se recalculan los hashes del origen
- **THEN** todos los hashes coinciden con los declarados en el manifiesto y no aparece
  ningún archivo nuevo, modificado ni eliminado

#### Scenario: Intento de escritura sobre el origen

- **WHEN** cualquier componente intenta abrir un artefacto de origen en modo de escritura
- **THEN** la operación se rechaza y se registra el intento

### Requirement: Verificación de integridad por manifiesto

El sistema SHALL verificar el hash SHA-256 de cada artefacto consumido contra el valor
declarado en el manifiesto de integridad del experimento. Un artefacto cuyo hash no
coincida SHALL marcarse como alterado y SHALL NOT alimentar ninguna cifra publicada.

#### Scenario: Artefacto íntegro

- **WHEN** el hash recalculado coincide con el declarado
- **THEN** el artefacto se marca como verificado y puede alimentar la interfaz

#### Scenario: Artefacto alterado

- **WHEN** el hash recalculado no coincide con el declarado
- **THEN** el artefacto se marca como alterado, se informa en la interfaz y sus cifras
  quedan excluidas

#### Scenario: Artefacto ausente

- **WHEN** un artefacto declarado en el manifiesto no existe en disco
- **THEN** se registra como ausente con su ruta y el sistema continúa con los demás, sin
  fallar silenciosamente

### Requirement: Tolerancia a archivos ausentes y errores de lectura

El adaptador SHALL distinguir entre artefacto ausente, artefacto ilegible y artefacto con
formato inesperado. En los tres casos SHALL continuar la carga de los artefactos
restantes y SHALL exponer el motivo, en lugar de abortar la consulta completa o inventar
un valor.

#### Scenario: Artefacto esencial ausente

- **WHEN** falta un artefacto esencial —métricas, CORP o manifiesto— para declarar el
  experimento disponible
- **THEN** el experimento se marca como no disponible y se explica qué falta

#### Scenario: Artefacto opcional ausente

- **WHEN** falta un artefacto no esencial, como una figura
- **THEN** el experimento sigue disponible y el campo correspondiente se declara
  `NO_DISPONIBLE_EN_R03`

### Requirement: Proyección local reconstruible

Cuando el sistema use una base de datos local para acelerar las consultas, esa base SHALL
ser una proyección reconstruible desde los artefactos, SHALL declararse como proyección y
SHALL NO incorporar datos personales. La proyección SHALL registrar la fecha de
sincronización y la procedencia de cada cifra, y SHALL poder reconstruirse desde cero sin
alterar el origen.

#### Scenario: Reconstrucción desde los artefactos

- **WHEN** se elimina la proyección local y se solicita reconstruirla
- **THEN** la proyección se regenera a partir de los artefactos de origen y las cifras
  consultadas coinciden con las anteriores

#### Scenario: Procedencia registrada

- **WHEN** se consulta una cifra a través de la proyección
- **THEN** la respuesta incluye el artefacto de origen y la fecha de sincronización

### Requirement: Inventario de artefactos publicable

El sistema SHALL producir un inventario de los artefactos del experimento que registre, por
cada archivo, su ruta relativa, su tipo, su tamaño, su fecha, su hash SHA-256, su estado,
su uso en la interfaz y sus limitaciones. El inventario SHALL NOT contener datos
personales.

#### Scenario: Inventario generado

- **WHEN** se ejecuta la generación del inventario sobre el experimento identificado
- **THEN** se produce el documento con una entrada por artefacto y el resumen de cuántos
  están presentes, ausentes y alterados

#### Scenario: Detección de datos personales en el inventario

- **WHEN** el inventario resultante se somete a la guarda de privacidad
- **THEN** no se encuentra ningún valor que corresponda a una persona real

### Requirement: Declaración del origen sintético

El sistema SHALL declarar en toda respuesta que exponga cifras del experimento que su
origen es sintético y SHALL NOT presentarlas como validación humana, institucional ni
empírica. El sistema SHALL propagar la leyenda obligatoria declarada por el propio
experimento.

#### Scenario: Cifras expuestas con leyenda

- **WHEN** se consulta cualquier métrica del experimento
- **THEN** la respuesta incluye el origen declarado y la leyenda de que la demostración es
  sintética y no representa validación humana real

#### Scenario: Intento de declarar validación real

- **WHEN** se pretende presentar una cifra del experimento como validación institucional
- **THEN** la operación se rechaza por carecer de evaluadores humanos reales y de evidencia
  institucional autorizada
