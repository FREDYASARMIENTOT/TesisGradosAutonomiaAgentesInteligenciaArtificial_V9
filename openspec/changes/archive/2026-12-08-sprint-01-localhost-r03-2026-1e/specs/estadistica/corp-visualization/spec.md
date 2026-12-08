# Spec Delta — estadistica/corp-visualization

## Purpose

Establece cómo se presentan los resultados CORP de un experimento externo ya calibrado, de
modo que la discriminación y la calibración se lean como dos propiedades distintas y que
ninguna cifra se presente sin su partición, su fuente y su estado de validez.

## ADDED Requirements

### Requirement: Separación entre discriminación y calibración

La interfaz SHALL presentar las métricas de discriminación y las de calibración como
propiedades distintas y SHALL NOT inferir una a partir de la otra. La interfaz SHALL
declarar explícitamente que un AUC alto no demuestra calibración ni un ECE bajo demuestra
discernimiento.

#### Scenario: Presentación separada

- **WHEN** el operador consulta el panel CORP
- **THEN** el AUC y las métricas de discriminación aparecen en un bloque y el ECE, el Brier
  y el LogLoss en otro, con la advertencia de que miden propiedades distintas

#### Scenario: Lectura conjunta indebida

- **WHEN** se pretende declarar calibración a partir del AUC
- **THEN** la afirmación se rechaza y se remite a la métrica de calibración correspondiente

### Requirement: Curva de confiabilidad con incertidumbre

La visualización SHALL dibujar la curva de confiabilidad a partir de los bloques reales del
artefacto CORP, mostrando la probabilidad pronosticada frente a la frecuencia observada, e
SHALL incluir el intervalo de confianza declarado por bloque cuando el artefacto lo
provea.

#### Scenario: Bloques disponibles

- **WHEN** el artefacto CORP declara bloques con probabilidad mínima, máxima, tamaño,
  frecuencia estimada e intervalo
- **THEN** la curva se construye con esos bloques y se dibuja el intervalo junto a cada
  punto

#### Scenario: Bloque sin intervalo

- **WHEN** un bloque no declara intervalo de confianza
- **THEN** se dibuja el punto sin intervalo y se declara que la incertidumbre de ese bloque
  no está disponible

### Requirement: Métricas CORP declaradas con su partición

Toda métrica CORP mostrada SHALL declarar la partición a la que corresponde, el tamaño de
esa partición y la fuente del dato. La interfaz SHALL NOT mezclar en un mismo bloque
cifras de particiones distintas sin declararlo.

#### Scenario: Métrica por partición

- **WHEN** el operador consulta el ECE de una partición
- **THEN** ve el valor, la partición, su tamaño y la advertencia de que las cifras de
  evaluación son las que sostienen la afirmación

#### Scenario: Métrica global

- **WHEN** el artefacto expone un valor global además de los valores por partición
- **THEN** la interfaz declara de qué partición proviene ese valor global

### Requirement: Resultado antes y después de la calibración

La visualización SHALL mostrar, cuando el artefacto los declare, los valores previos y
posteriores a la calibración para el ECE y el Brier, y SHALL declarar la mejora observada.
La visualización SHALL declarar además que el ajuste se realizó únicamente con la partición
de entrenamiento.

#### Scenario: Valores previos y posteriores presentes

- **WHEN** el artefacto declara ECE y Brier antes y después
- **THEN** ambos pares se muestran de forma comparable y se declara la diferencia

#### Scenario: Mejora no declarada

- **WHEN** el artefacto no declara valores previos
- **THEN** la interfaz muestra `NO_DISPONIBLE_EN_R03` en el valor previo y SHALL NOT
  deducirlo

### Requirement: Descomposición declarada como análisis complementario

Cuando el artefacto CORP exponga una descomposición de la puntuación de Brier, la interfaz
SHALL mostrarla junto con la advertencia del propio artefacto sobre su interpretabilidad y
SHALL NOT presentarla como conclusión confirmatoria.

#### Scenario: Descomposición con advertencia

- **WHEN** el bloque de descomposición incluye una advertencia sobre tamaño de bloque y
  escasez de eventos
- **THEN** la interfaz reproduce la advertencia y rotula la descomposición como análisis
  complementario no confirmatorio

#### Scenario: Residuo declarado

- **WHEN** el artefacto declara el residuo entre la puntuación y la suma de sus componentes
- **THEN** la interfaz lo muestra y SHALL NOT ocultarlo

### Requirement: Declaración de validez de cada figura

Cada elemento visual del panel CORP SHALL indicar el experimento, la partición, la variable
objetivo, la fuente, el estado de validez, la fecha y la versión. Un elemento cuyo origen
no pueda establecerse SHALL declararse como no trazable en lugar de mostrarse.

#### Scenario: Elemento trazable

- **WHEN** un elemento visual declara experimento, partición, variable objetivo, fuente,
  estado de validez, fecha y versión
- **THEN** se muestra con esa declaración visible

#### Scenario: Elemento sin origen establecido

- **WHEN** no puede establecerse a qué experimento corresponde una figura
- **THEN** no se muestra dentro del panel y se registra como no trazable

### Requirement: Definición binaria declarada

La visualización SHALL declarar la definición binaria empleada por el CORP —qué categorías
se consideran positivas, cuáles negativas y cuáles no clasificables— y SHALL indicar que
las categorías no clasificables se excluyen del binario y se reportan aparte con su
cobertura.

#### Scenario: Definición publicada junto a las cifras

- **WHEN** el operador consulta cualquier métrica binaria CORP
- **THEN** ve la definición binaria empleada y la advertencia de que las categorías no
  clasificables se reportan por separado

#### Scenario: Cobertura de los no clasificables

- **WHEN** el experimento contiene unidades no clasificables
- **THEN** la interfaz muestra cuántas quedaron fuera del binario, para que ninguna métrica
  binaria se lea sin su cobertura

### Requirement: Sin recálculo de las métricas del experimento

La plataforma SHALL mostrar las métricas tal como fueron publicadas por el experimento y
SHALL NOT recalcularlas ni sustituirlas por las de su propio motor estadístico. Cuando la
plataforma calcule una métrica propia, SHALL rotularla como cálculo de la plataforma y
mantenerla separada de la cifra publicada.

#### Scenario: Cifra publicada mostrada

- **WHEN** el operador consulta una métrica de R03 2026-1E
- **THEN** el valor mostrado coincide exactamente con el valor del artefacto de origen

#### Scenario: Cálculo propio rotulado

- **WHEN** la plataforma calcula una métrica complementaria con su propio motor
- **THEN** la presenta rotulada como cálculo de la plataforma, distinta de la cifra
  publicada del experimento
