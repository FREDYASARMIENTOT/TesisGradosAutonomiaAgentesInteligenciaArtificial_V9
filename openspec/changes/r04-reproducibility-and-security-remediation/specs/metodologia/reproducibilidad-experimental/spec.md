# Spec Delta — metodologia/reproducibilidad-experimental

## Purpose

Define las condiciones que debe cumplir un resultado experimental para considerarse
reproducible, falsable y auditable por un tercero independiente que no confíe en los
artefactos derivados del constructor.

## ADDED Requirements

### Requirement: Contraste estadístico falsable

Todo contraste de hipótesis SHALL definir su estadístico a priori, SHALL emplear una
distribución nula reproducible y SHALL NOT usar como criterio de rechazo un
estadístico cuyo valor crítico crezca con el número de réplicas. Un contraste que se
satisface con probabilidad tendiente a uno al aumentar el cómputo MUST NOT
considerarse una prueba.

#### Scenario: Criterio de máximo no admisible

- **WHEN** un contraste propone rechazar la hipótesis nula cuando el valor observado no
  supera el máximo de las réplicas nulas
- **THEN** el contraste se rechaza por in-falsable y se sustituye por uno basado en
  valor-p empírico

#### Scenario: Contraste conforme

- **WHEN** se especifica un contraste con estadístico declarado a priori y
  distribución nula reproducible
- **THEN** el criterio de rechazo se declara antes del análisis y no se modifica tras
  observar el resultado

### Requirement: Valor-p empírico con error de Monte Carlo

Todo valor-p empírico SHALL calcularse con la corrección que evita el valor cero y
SHALL publicarse junto a su error de Monte Carlo. El número de réplicas SHALL
declararse antes del análisis y SHALL NOT ajustarse una vez conocido el resultado. La
semilla SHALL quedar registrada.

#### Scenario: Publicación del valor-p

- **WHEN** se reporta un valor-p empírico
- **THEN** se publica junto a él el número de réplicas predeclarado, la semilla, el
  error de Monte Carlo y el criterio de rechazo aplicado

#### Scenario: Réplicas suficientes

- **WHEN** se elige el número de réplicas
- **THEN** se justifica por el error de Monte Carlo admisible en la región de
  valores-p de interés, y no por costumbre

### Requirement: Umbrales de dominio declarados como tales

Un umbral que no provenga de una prueba estadística validada SHALL declararse
explícitamente como **convención de dominio**, con su justificación sustantiva, y
MUST NOT presentarse como resultado de la distribución nula.

#### Scenario: Umbral heredado

- **WHEN** un umbral se reutiliza de otra métrica o de una convención previa
- **THEN** se documenta su origen real y se etiqueta como convención de dominio

### Requirement: Replicas nulas publicadas para recálculo independiente

La simulación nula SHALL publicar el vector completo de réplicas y la semilla
empleada, no únicamente sus cuantiles resumen, de modo que un auditor independiente
pueda recalcular el valor-p sin depender del resumen del constructor.

#### Scenario: Auditor recalcula

- **WHEN** un auditor independiente desea verificar un valor-p empírico
- **THEN** dispone de las réplicas crudas y de la semilla y puede reproducir el
  cálculo por sí mismo

### Requirement: Separación entre generación, verificación y sellado

La generación de resultados, la verificación de resultados y el sellado final del
manifiesto SHALL ser operaciones separadas. La verificación SHALL ser de solo lectura.
Los artefactos que un runner regenera MUST NOT sellarse antes de su última ejecución,
y las salidas dinámicas o temporales MUST NOT sobrescribir artefactos sellados.

#### Scenario: Verificar no altera el sello

- **WHEN** se ejecuta el procedimiento de verificación documentado sobre artefactos ya
  sellados
- **THEN** los hashes del manifiesto permanecen idénticos y no aparecen artefactos
  inestables entre ejecuciones consecutivas

#### Scenario: Sellado posterior a la última ejecución

- **WHEN** se sella el manifiesto
- **THEN** se sella después de la última ejecución que modifica artefactos, y los
  productos deterministas se distinguen de los resultados temporales

### Requirement: Coherencia entre informes y artefactos

Toda cifra publicada en un informe SHALL ser trazable a un artefacto y SHALL
recalcularse desde él antes de publicarse. Cuando una cifra corresponda a un
subconjunto del diseño, SHALL calificarse explícitamente como tal.

#### Scenario: Cifra no trazable

- **WHEN** un informe cita un número de hashes, archivos o documentos
- **THEN** el número coincide con el artefacto correspondiente, y si no coincide se
  corrige el informe y no el artefacto

#### Scenario: Resultado parcial mal calificado

- **WHEN** un resultado de independencia se obtuvo solo en uno de varios experimentos
- **THEN** se publica calificado con el experimento al que corresponde, acompañado de
  los resultados residuales de los demás experimentos

### Requirement: Pruebas mutantes efectivas de las pruebas de rol

Cada prueba de rol SHALL ser capaz de detectar una alteración real del comportamiento
del motor. Las pruebas que sólo declaren una intención sin verificar comportamiento
SHALL eliminarse o reescribirse. Un error inesperado MUST NOT contabilizarse como
detección de comportamiento.

#### Scenario: Mutante detectado por aserción

- **WHEN** se altera deliberadamente el comportamiento del motor y se ejecuta la prueba
  de rol correspondiente
- **THEN** la prueba falla por una aserción de comportamiento y la detección se
  registra como tal

#### Scenario: Error inesperado no cuenta como detección

- **WHEN** la prueba falla por una excepción no prevista, como un error de clave
- **THEN** la detección se registra como error inesperado y no como prueba de
  comportamiento superada

#### Scenario: Mutante no detectado

- **WHEN** se aplica una alteración de comportamiento y la prueba de rol sigue pasando
- **THEN** la prueba se reporta como inefectiva y la mutación se registra como no
  detectada

### Requirement: Directorios del diseño sin contenido aparente

Los directorios declarados por el diseño aprobado SHALL contener los artefactos que el
diseño exige, o SHALL eliminarse si no forman parte de él. MUST NOT crearse archivos
vacíos con el único propósito de simular completitud.

#### Scenario: Directorio exigido por el diseño

- **WHEN** un directorio corresponde a un componente declarado por el diseño aprobado
- **THEN** se puebla con sus artefactos reales

#### Scenario: Directorio sin respaldo en el diseño

- **WHEN** un directorio no forma parte del diseño aprobado
- **THEN** se elimina en lugar de rellenarse artificialmente

### Requirement: Cierre adversarial independiente

Las correcciones de un hallazgo SHALL ser verificadas por un agente adversarial que
MUST NOT haber participado en su construcción ni aprobar sus propias correcciones. El
veredicto de la ronda SHALL conservarse como condicional mientras alguna condición
permanezca sin verificar.

#### Scenario: Verificación independiente

- **WHEN** se declara corregido un hallazgo
- **THEN** un agente independiente reejecuta el control y confirma o refuta la
  corrección con evidencia reproducida

#### Scenario: Condiciones no satisfechas

- **WHEN** alguna condición de cierre permanece sin verificar
- **THEN** el veredicto se conserva como condicional y los pendientes quedan
  registrados con su estado
