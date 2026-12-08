# Spec Delta

## Purpose

Implementa un ciclo controlado de mejora autorrecursiva del algoritmo de discernimiento que
identifica sus debilidades, propone cambios, los evalúa y conserva únicamente las mejoras
demostradas bajo criterios definidos antes de observar los resultados reservados.

## ADDED Requirements

### Requirement: Ciclo de mejora en ocho pasos

El sistema SHALL ejecutar el ciclo de mejora como una secuencia de evaluar la versión base,
diagnosticar debilidades, formular hipótesis, crear una versión nueva, ejecutar pruebas, auditar
adversarialmente, decidir y registrar.

#### Scenario: Ciclo completo

- **GIVEN** una versión base del algoritmo
- **WHEN** se ejecuta el ciclo de mejora
- **THEN** el sistema produce un registro de cada uno de los ocho pasos
- **AND** conserva la versión base sin reemplazarla

#### Scenario: Ciclo sin auditoría adversarial

- **GIVEN** una mejora propuesta
- **WHEN** el ciclo no incluye la auditoría adversarial independiente
- **THEN** el sistema no permite promover la mejora
- **AND** la mantiene como no verificada

### Requirement: Diagnóstico de debilidades

El sistema SHALL diagnosticar errores de interpretación, evidencias insuficientes, contradicciones no
detectadas, falsos positivos, falsos negativos, exceso de confianza, mala calibración, fases
innecesarias, reglas contradictorias, dependencia de variables particulares e inconsistencias entre
agentes.

#### Scenario: Diagnóstico sobre una ejecución

- **GIVEN** los resultados de una ejecución
- **WHEN** el sistema diagnostica sus debilidades
- **THEN** reporta cada debilidad detectada con la evidencia que la sustenta
- **AND** declara las categorías en las que no encontró debilidades

#### Scenario: Debilidad sin evidencia

- **GIVEN** una debilidad conjeturada sin evidencia que la respalde
- **WHEN** el sistema elabora el diagnóstico
- **THEN** la declara como no evidenciada
- **AND** no la presenta como hallazgo

### Requirement: Formulación de hipótesis de mejora

El sistema SHALL exigir que cada propuesta de mejora identifique el problema, la causa probable, la
evidencia, el cambio propuesto, el componente afectado, el efecto esperado, los posibles efectos
adversos, la métrica de comprobación y la condición de rechazo.

#### Scenario: Propuesta completa

- **WHEN** el sistema formula una hipótesis de mejora
- **THEN** registra todos los elementos exigidos
- **AND** la deja lista para su evaluación

#### Scenario: Propuesta sin condición de rechazo

- **GIVEN** una propuesta de mejora que no declara su condición de rechazo
- **WHEN** el sistema la valida
- **THEN** la rechaza por incompleta
- **AND** no la somete a evaluación

### Requirement: Versionado sin reemplazo

El sistema SHALL versionar el algoritmo ante cualquier cambio y MUST NOT reemplazar la versión
anterior, identificando cada variante, configuración, prompt, skill, regla, modelo y contrato.

#### Scenario: Creación de una versión nueva

- **GIVEN** un cambio en el algoritmo o en su configuración
- **WHEN** el sistema lo aplica
- **THEN** produce una versión nueva e identificable
- **AND** la versión anterior permanece disponible y sin modificar

#### Scenario: Comparación entre versiones

- **GIVEN** dos versiones del algoritmo
- **WHEN** el usuario solicita compararlas
- **THEN** el sistema presenta qué cambió entre ellas
- **AND** identifica los componentes afectados

### Requirement: Prohibiciones científicas del automejoramiento

El sistema MUST NOT cambiar etiquetas para mejorar métricas, cambiar umbrales después de observar la
partición de prueba, ajustar el calibrador con la partición de prueba, consultar la partición ciega
para decidir cómo mejorar, eliminar casos difíciles, modificar retrospectivamente las referencias,
escoger métricas favorables ocultando las desfavorables, ni presentar una mejora sintética como
mejora institucional real.

#### Scenario: Cambio de umbral posterior a la observación

- **GIVEN** una partición de prueba ya observada
- **WHEN** se modifica un umbral con base en esa observación
- **THEN** el sistema rechaza el cambio
- **AND** registra el intento

#### Scenario: Partición ciega consultada

- **GIVEN** una partición ciega reservada para la confirmación final
- **WHEN** una decisión de mejora la consulta
- **THEN** el sistema impide la consulta y registra el intento
- **AND** la partición ciega permanece reservada

#### Scenario: Métrica desfavorable omitida

- **GIVEN** un conjunto de métricas evaluadas con resultados mixtos
- **WHEN** el sistema presenta el resultado de la mejora
- **THEN** publica todas las métricas evaluadas
- **AND** no omite las que no favorecen la mejora

### Requirement: Criterio de aceptación multidimensional congelado

El sistema SHALL evaluar la mejora como un problema multidimensional y SHALL congelar y registrar el
criterio de aceptación antes de examinar los resultados reservados.

#### Scenario: Congelamiento previo del criterio

- **GIVEN** una mejora que se va a evaluar
- **WHEN** el sistema prepara la evaluación
- **THEN** registra el criterio de aceptación con su fecha anterior al examen de los resultados reservados
- **AND** toda modificación posterior del criterio queda registrada como tal

#### Scenario: Mejora sustentada solo en una métrica

- **GIVEN** una versión nueva que mejora una única métrica y no las demás dimensiones
- **WHEN** el sistema decide sobre su promoción
- **THEN** no la promueve por esa sola razón
- **AND** declara el resultado como no concluyente o rechazado

#### Scenario: Dimensiones evaluadas

- **WHEN** el sistema evalúa una mejora
- **THEN** considera calidad del discernimiento, capacidad de distinguir casos, calibración, incertidumbre, consistencia, calidad de las evidencias, robustez, trazabilidad, tiempo, costo e intervención humana necesaria
- **AND** registra el resultado de cada dimensión considerada

### Requirement: Registro del resultado del ciclo

El sistema SHALL registrar la versión, los resultados, los cambios y la evidencia de cada ciclo, y
SHALL declarar el resultado como mejora demostrada, mejora rechazada o mejora no concluyente.

#### Scenario: Mejora demostrada

- **GIVEN** una mejora que satisface el criterio congelado
- **WHEN** el sistema concluye el ciclo
- **THEN** la promueve y registra la evidencia que la sustenta
- **AND** conserva la versión base para comparación

#### Scenario: Mejora rechazada o no concluyente

- **GIVEN** una mejora que no satisface el criterio congelado
- **WHEN** el sistema concluye el ciclo
- **THEN** la declara `MEJORA_RECHAZADA` o `MEJORA_NO_CONCLUYENTE` según corresponda
- **AND** registra el resultado sin promover la versión
