# Delta — calibracion-corp-y-bootstrap-agrupado-r08

**Capacidad nueva.** Añadida por el change `sprint-05-r08-discernimiento-sintetico`.

Esta capacidad corrige el hallazgo H-02 de la auditoría previa de R08: en R07 el bootstrap
publicado fue `metodo_remuestreo = "filas"` pese a existir agrupamiento por asignatura, y solo
6 de 80 unidades compartían grupo.

---

## ADDED Requirements

### Requirement: PAV se implementa paso a paso y se ajusta solo con TRAIN

El sistema SHALL implementar la regresión isotónica mediante el algoritmo PAV: ordenar las
predicciones, inicializar bloques, calcular frecuencias observadas, identificar inversiones de
monotonía, fusionar bloques adyacentes, calcular promedios ponderados, repetir hasta obtener
monotonía, construir el calibrador, congelarlo y evaluarlo en TEST una sola vez.

El calibrador SHALL ajustarse sin utilizar el conjunto de prueba. El sistema SHOULD preferir
probabilidades out-of-fold de TRAIN para reducir el optimismo.

#### Scenario: El calibrador es monótono no decreciente

- **DADO** el calibrador ajustado
- **CUANDO** se evalúa sobre su rango de entrada
- **ENTONCES** la función resultante es monótona no decreciente

#### Scenario: El calibrador se ajusta sin el conjunto de prueba

- **DADO** el proceso de ajuste
- **CUANDO** se audita qué partición consumió
- **ENTONCES** consumió únicamente TRAIN

#### Scenario: La calibración no se presenta como mejora de discriminación

- **DADO** el informe de resultados de PAV
- **CUANDO** se revisa la interpretación publicada
- **ENTONCES** declara que PAV calibra probabilidades y no garantiza mejorar el AUC

### Requirement: El calibrador publica su estructura completa

El sistema SHALL registrar por juez y por ensemble: probabilidad original, probabilidad
calibrada, número de bloques, tamaño de bloques, valores de corte, frecuencia observada, función
isotónica y hash del calibrador.

#### Scenario: La estructura del calibrador es verificable

- **DADO** un calibrador construido
- **CUANDO** se inspecciona su registro
- **ENTONCES** declara bloques, cortes, frecuencias y hash

### Requirement: El sistema detecta y declara un calibrador degenerado

Si el calibrador colapsa a una constante o produce bloques insuficientes, el sistema SHALL
declarar `calibrador_degenerado` y estado `NO_CALIBRABLE`, y SHALL publicar la discriminación
sobre la señal cruda.

#### Scenario: Un calibrador degenerado se declara

- **DADO** un ajuste que produce un único bloque
- **CUANDO** se evalúa el calibrador
- **ENTONCES** el sistema declara la degeneración y no publica una mejora inexistente

### Requirement: CORP se implementa como procedimiento propio

El sistema SHALL implementar el método CORP correspondiente y SHALL documentar su
implementación, versión, datos, partición, método, supuestos, resultado y limitaciones.

El sistema NO SHALL sustituir CORP por una curva de confiabilidad genérica con ese nombre.

#### Scenario: CORP tiene artefacto propio

- **DADO** los artefactos de evaluación
- **CUANDO** se busca CORP
- **ENTONCES** existe un artefacto identificado como CORP con su método y versión declarados

#### Scenario: La curva publicada corresponde a su partición

- **DADO** las curvas de calibración publicadas
- **CUANDO** se verifica su procedencia
- **ENTONCES** cada curva declara la partición sobre la que fue calculada

### Requirement: Toda medida de calibración se publica con su línea base constante

El sistema SHALL publicar junto a cada medida de calibración la de la constante trivial —
el predictor que usa la prevalencia de TRAIN— y SHALL declarar si el calibrador la supera.

#### Scenario: La línea base acompaña a la medida

- **DADO** una medida de calibración publicada
- **CUANDO** se inspecciona su registro
- **ENTONCES** incluye la medida de la constante trivial y la comparación declarada

### Requirement: Una medida no calculable se declara no calculable

El sistema NO SHALL publicar un cero en lugar de una medida que no puede calcularse.

#### Scenario: Una métrica no aplicable no se publica como cero

- **DADO** una partición donde una métrica no es estimable
- **CUANDO** se publican los resultados
- **ENTONCES** la métrica aparece declarada como no calculable con su motivo

### Requirement: Bootstrap agrupado con la unidad de agrupación declarada

El sistema SHALL implementar bootstrap agrupado por `id_asignatura_sintetico`, remuestreando
grupos completos y reconstruyendo la muestra sin romper la dependencia interna.

El sistema SHALL ejecutar además una evaluación de sensibilidad agrupada por
`docente_sintetico_id`, y SHALL declarar que esa identidad existe porque fue generada
artificialmente.

#### Scenario: Los grupos se remuestrean completos

- **DADO** el procedimiento de bootstrap agrupado
- **CUANDO** se ejecuta una réplica
- **ENTONCES** se remuestrean grupos completos y no filas sueltas

#### Scenario: La identidad sintética se declara

- **DADO** el resultado de la sensibilidad por docente
- **CUANDO** se publica
- **ENTONCES** declara que la identidad del docente es artificial y no corresponde a persona real

### Requirement: El bootstrap conserva el vector completo de réplicas

El sistema SHALL conservar y publicar el vector de réplicas, además de la distribución, el error
estándar, el IC95, el número de réplicas válidas y descartadas con su motivo, la semilla, el
método de remuestreo y la unidad de agrupación.

#### Scenario: Las réplicas permiten construir histogramas

- **DADO** el resultado del bootstrap
- **CUANDO** se buscan las réplicas individuales
- **ENTONCES** el vector completo está disponible y no solo los límites del intervalo

#### Scenario: Las réplicas descartadas se justifican

- **DADO** un bootstrap con réplicas descartadas
- **CUANDO** se publica el resultado
- **ENTONCES** se informa cuántas se descartaron y por qué motivo

### Requirement: El bootstrap no se presenta como validación externa

El sistema SHALL declarar que el bootstrap no constituye validación externa ni evidencia de
generalización.

#### Scenario: La declaración acompaña al resultado

- **DADO** el resultado del bootstrap publicado
- **CUANDO** se revisa su interpretación
- **ENTONCES** declara explícitamente que no es validación externa
