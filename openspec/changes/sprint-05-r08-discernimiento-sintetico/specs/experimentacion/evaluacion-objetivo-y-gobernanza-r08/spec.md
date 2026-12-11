# Delta — evaluacion-objetivo-y-gobernanza-r08

**Capacidad nueva.** Añadida por el change `sprint-05-r08-discernimiento-sintetico`.

---

## ADDED Requirements

### Requirement: Los diez pasos se ejecutan de forma integrada

El sistema SHALL ejecutar los diez pasos del proceso experimental en una misma ejecución, y NO
SHALL considerarse cumplido por la existencia de diez módulos sin conexión entre sí.

#### Scenario: Una ejecución recorre los diez pasos

- **DADO** una ejecución completa de R08
- **CUANDO** se inspecciona su resultado
- **ENTONCES** contiene el resultado publicado de cada uno de los diez pasos

### Requirement: Cada unidad conserva su etapa real alcanzada

El sistema SHALL registrar `etapa_alcanzada` con valores de 1 a 10, junto con
`ultima_etapa_completada`, `fecha_entrada_etapa`, `fecha_salida_etapa`, `estado_etapa`,
`motivo_no_avance`, `resultado_etapa` y `hash_evento`.

El sistema NO SHALL asignar artificialmente la etapa 10 a todos los registros.

#### Scenario: Una unidad detenida conserva su etapa y su motivo

- **DADO** una unidad que se detiene por evidencia insuficiente
- **CUANDO** se registra su trayectoria
- **ENTONCES** conserva la etapa real alcanzada y la razón del bloqueo

#### Scenario: Existen trayectorias completas y detenidas

- **DADO** el conjunto de trayectorias
- **CUANDO** se analiza su distribución
- **ENTONCES** se publican tanto trayectorias que alcanzan el paso 10 como trayectorias con
  detención justificada

### Requirement: Las particiones se construyen por grupos de dependencia

El sistema SHALL separar TRAIN (60 %), VALIDATION (20 %) y TEST (20 %) por grupos de dependencia
y NO SHALL separarlas por registros individuales de una misma unidad.

El sistema SHALL comprobar la presencia de docentes compartidos entre particiones y SHOULD
ejecutar una partición de sensibilidad que impida compartir docentes entre TRAIN y TEST.

#### Scenario: No hay fuga entre particiones

- **DADO** las particiones construidas
- **CUANDO** se verifica su solapamiento
- **ENTONCES** no existe solapamiento de unidades, asignaturas, grupos ni registros repetidos

#### Scenario: Se publica la composición de cada partición

- **DADO** las particiones
- **CUANDO** se publican
- **ENTONCES** se informa su distribución de clases, por nivel, por periodo, número de
  asignaturas, número de docentes y hash

### Requirement: El conjunto de prueba se consume una sola vez por versión

El sistema SHALL implementar un acta del conjunto ciego que impida un segundo consumo y SHALL
publicar el acta con el hash del modelo evaluado.

El sistema NO SHALL utilizar los resultados del conjunto de prueba para seleccionar jueces,
pesos, características, parámetros ni calibradores.

#### Scenario: Un segundo consumo falla

- **DADO** un acta ya consumida
- **CUANDO** se intenta evaluar de nuevo
- **ENTONCES** el intento falla y no produce una nueva evaluación

#### Scenario: El acta queda publicada

- **DADO** la evaluación final reservada
- **CUANDO** se consume
- **ENTONCES** el acta publicada declara el número de evaluaciones y el hash del modelo evaluado

### Requirement: El objetivo del 75 % se evalúa en el escenario ideal y se declara con honestidad

El sistema SHALL evaluar en el conjunto de prueba reservado del escenario ideal y para los casos
evaluables: `balanced_accuracy >= 0.75`, `macro_f1 >= 0.75` y `auc_roc >= 0.75` cuando la
evaluación binaria tenga clases suficientes.

El AUC SHALL calcularse contra la referencia sintética independiente.

El sistema SHALL informar el IC95 agrupado y SHALL declarar si su límite inferior supera o no el
umbral. El sistema NO SHALL declarar que el rendimiento verdadero supera el 75 % si el intervalo
no respalda esa conclusión.

#### Scenario: El objetivo se declara alcanzado o no alcanzado

- **DADO** los resultados del conjunto de prueba
- **CUANDO** se evalúa el objetivo
- **ENTONCES** el sistema emite un veredicto explícito y publica las métricas completas

#### Scenario: Un objetivo no alcanzado se conserva

- **DADO** un resultado por debajo del umbral
- **CUANDO** se documenta
- **ENTONCES** el resultado se conserva sin alteración y se explica qué condiciones faltaron

### Requirement: La cobertura y la abstención se publican junto al rendimiento

El sistema SHALL publicar la tasa base de PR-AUC, la cobertura del algoritmo, la proporción de
abstenciones, el porcentaje de indeterminados y el porcentaje que requiere revisión humana.

#### Scenario: El rendimiento no se publica aislado

- **DADO** el informe de resultados del objetivo
- **CUANDO** se revisa
- **ENTONCES** incluye cobertura, abstenciones, indeterminados y revisión requerida junto a las
  métricas de rendimiento

### Requirement: Los escenarios no se promedian

El sistema SHALL publicar los escenarios ideal, realista y adversarial por separado y NO SHALL
promediar sus resultados para ocultar resultados adversos.

#### Scenario: Los resultados adversos se publican completos

- **DADO** los resultados de los tres escenarios
- **CUANDO** se presentan
- **ENTONCES** cada escenario aparece con sus propias métricas y no existe un promedio agregado

### Requirement: La gobernanza HITL aplica reglas de incertidumbre y competencia

El sistema SHALL producir las decisiones `APOYAR_PUBLICACION`, `DEVOLVER_PARA_AJUSTE`,
`REQUIERE_REVISION_HUMANA`, `DEJAR_INDETERMINADO` y `ESCALAR_OTRA_INSTANCIA`, respetando las
reglas de incertidumbre y competencia.

El sistema NO SHALL otorgar autoridad institucional por obtener una probabilidad alta.

#### Scenario: Ninguna recomendación adquiere autoridad institucional

- **DADO** las recomendaciones emitidas
- **CUANDO** se verifica cuántas se declaran decisión institucional
- **ENTONCES** el número es cero

#### Scenario: La incertidumbre controla el escalamiento

- **DADO** una unidad con incertidumbre por encima del umbral declarado
- **CUANDO** se aplica la gobernanza
- **ENTONCES** la unidad se remite a revisión humana

### Requirement: Los resultados se denominan sintéticos en todo artefacto

Todo artefacto de resultados SHALL denominarse `RESULTADOS_EXPERIMENTALES_SINTETICOS_R08` y NO
SHALL denominarse resultado institucional real, validación humana real, calidad académica
demostrada ni validación institucional.

#### Scenario: Ningún artefacto afirma validación institucional

- **DADO** el conjunto de artefactos y textos de R08
- **CUANDO** se auditan sus denominaciones y afirmaciones
- **ENTONCES** ninguno afirma validación institucional, humana o académica real

### Requirement: Los artefactos declaran sus declaraciones prohibidas no emitidas

El sistema SHALL publicar la lista de declaraciones prohibidas que NO se emitieron:
`VALIDACION_HUMANA_REAL`, `VALIDACION_INSTITUCIONAL_REAL`, `INSTITUCIONALIZADO_VERIFICADO`,
`GENERALIZACION_EMPIRICA_ENTRE_DOMINIOS`, `SUPERIORIDAD_DE_UN_FLUJO` y `R08_VALIDADO`.

#### Scenario: La lista se publica en el JSON canónico

- **DADO** el JSON canónico de R08
- **CUANDO** se inspecciona
- **ENTONCES** contiene la lista de declaraciones prohibidas no emitidas

### Requirement: Las gráficas se generan desde los resultados de la ejecución

Toda figura SHALL generarse desde las series reales del JSON de resultados y SHALL indicar
periodo, nivel de formación, N, partición, semilla, método, fecha, unidad de análisis y la
naturaleza sintética de los datos.

#### Scenario: Ninguna figura procede de valores supuestos

- **DADO** una figura publicada
- **CUANDO** se verifica su procedencia
- **ENTONCES** sus series existen en el JSON de resultados de la ejecución

### Requirement: La reconciliación entre informe y JSON es automática

El sistema SHALL verificar automáticamente que las cifras publicadas en los informes coinciden
con las del JSON canónico, y SHALL publicar el resultado de la verificación.

#### Scenario: Una discrepancia se detecta

- **DADO** una cifra del informe distinta de la del JSON
- **CUANDO** se ejecuta la reconciliación
- **ENTONCES** la discrepancia se reporta y no se publica el informe como reconciliado
