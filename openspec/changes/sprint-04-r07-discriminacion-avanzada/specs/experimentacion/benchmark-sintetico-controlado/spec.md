# Delta — benchmark-sintetico-controlado

**Capacidad nueva.** Añadida por el change `sprint-04-r07-discriminacion-avanzada`.

---

## ADDED Requirements

### Requirement: El benchmark tiene una regla generadora independiente y publicada

El sistema DEBE generar el benchmark sintético a partir de una regla generadora
explícita, publicada **antes** de ejecutar cualquier juez, y que no dependa de
ninguna predicción del algoritmo evaluado.

#### Scenario: La regla se publica antes de ejecutar

- **DADO** el módulo del benchmark
- **CUANDO** se inicia el escenario B
- **ENTONCES** la regla generadora, sus características y sus pesos están publicados
  y la etiqueta se derivó de ellos

### Requirement: El benchmark verifica la ausencia de fuga por permutación

El sistema DEBE ejecutar al menos cien permutaciones de las etiquetas y comprobar
que el AUC medio resultante es estadísticamente indistinguible de 0,5.

Si el AUC permutado no cae al nivel del azar, el sistema DEBE declarar fuga
confirmada y detener el experimento.

#### Scenario: La permutación lleva al azar

- **DADO** el benchmark con sus etiquetas
- **CUANDO** se permutan las etiquetas cien veces y se reentrena el modelo
- **ENTONCES** el AUC medio está en 0,5 ± 0,05 y su intervalo contiene 0,5

#### Scenario: Fuga detectada detiene el experimento

- **DADO** una permutación cuyo AUC medio se aleja apreciablemente de 0,5
- **CUANDO** se evalúa el criterio B1
- **ENTONCES** el sistema declara fuga y detiene el experimento

### Requirement: El benchmark permite configurar el ruido

El sistema DEBE admitir al menos tres niveles de ruido declarados y DEBE publicar
las métricas obtenidas en cada uno.

El rendimiento DEBE degradarse de forma monótona al aumentar el ruido. Una
degradación no monótona DEBE declararse como anomalía.

#### Scenario: Degradación monótona con el ruido

- **DADO** los tres niveles de ruido
- **CUANDO** se evalúa el discriminador en cada uno
- **ENTONCES** el AUC del nivel de ruido bajo es mayor o igual que el del medio, y
  este mayor o igual que el del alto

### Requirement: El benchmark admite una prevalencia equilibrada

El sistema DEBE permitir una prevalencia objetivo cercana al 50 % de modo que la
discriminación se mida sin confundirla con la prevalencia.

#### Scenario: Prevalencia equilibrada

- **DADO** el benchmark con prevalencia objetivo del 50 %
- **CUANDO** se genera la muestra
- **ENTONCES** la proporción de positivos está dentro de un margen declarado
  alrededor de 0,5

### Requirement: Los resultados sintéticos se rotulan explícitamente

Todo artefacto del escenario B DEBE declarar la etiqueta
`SIMULACION_SINTETICA_CONTROLADA`.

Ningún resultado del escenario B DEBE presentarse como rendimiento alcanzado sobre
la institución ni como resultado de investigación empírica.

#### Scenario: Todo artefacto lleva la etiqueta

- **DADO** un archivo de resultados del escenario B
- **CUANDO** se inspecciona
- **ENTONCES** contiene la etiqueta `SIMULACION_SINTETICA_CONTROLADA`

#### Scenario: Los escenarios no se agregan

- **DADO** los resultados de los escenarios A y B
- **CUANDO** se construye un informe
- **ENTONCES** sus métricas se presentan en secciones separadas y ninguna tabla las
  combina
