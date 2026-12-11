# Delta — oraculo-sintetico-independiente

**Capacidad nueva.** Añadida por el change `sprint-05-r08-discernimiento-sintetico`.

Esta capacidad corrige el hallazgo H-01 de la auditoría previa de R08: en R07 la referencia era
97,94 % reproducible por una sola regla sobre las mismas evidencias que el discriminador
consumía.

---

## ADDED Requirements

### Requirement: La referencia se genera desde estados latentes independientes

El sistema SHALL generar `Y_REF_SYNTHETIC_R08` desde estados latentes no observables
(`calidad_academica_latente`, `coherencia_normativa_latente`, `viabilidad_operativa_latente`) y
las reglas de verdad declaradas del escenario.

Los registros de origen SHALL derivarse de los estados latentes con ruido declarado. La etiqueta
NO SHALL calcularse a partir de los registros de origen ni de ninguna evidencia que un juez lea.

#### Scenario: La etiqueta no es función de los registros

- **DADO** un mundo sintético generado
- **CUANDO** se examina la traza de generación de una unidad
- **ENTONCES** la etiqueta depende de los estados latentes y de reglas de verdad, y no de los
  valores de los registros de origen observables

#### Scenario: Los estados latentes no son accesibles a los jueces

- **DADO** el contrato de evidencia que reciben los cinco jueces
- **CUANDO** se inspeccionan los nombres de sus campos
- **ENTONCES** ninguno expone un estado latente

### Requirement: La referencia es independiente de los cinco jueces y del ensemble

El sistema SHALL verificar por prueba automatizada que alterar las salidas de cualquiera de los
cinco jueces, del ensemble, del algoritmo combinado o de los roles humanos simulados NO altera
`Y_REF_SYNTHETIC_R08`.

#### Scenario: Forzar todos los flujos a constante no altera la referencia

- **DADO** un conjunto de unidades con su referencia calculada
- **CUANDO** se fuerzan los cinco jueces, el ensemble, el algoritmo y los cuatro roles a valores
  constantes
- **ENTONCES** la referencia permanece idéntica unidad por unidad

#### Scenario: Un intento de pasar predicciones falla

- **DADO** el oráculo `construir_referencia_r08`
- **CUANDO** se inspecciona su firma y se intenta invocarlo con un argumento de probabilidad o
  predicción
- **ENTONCES** la firma no admite tal parámetro y la invocación falla sin producir referencia

### Requirement: La referencia se congela antes de ejecutar los jueces

El sistema SHALL calcular y publicar el hash de la referencia **antes** de producir cualquier
juicio de juez o probabilidad de ensemble.

#### Scenario: El hash precede a los jueces

- **DADO** el orden de construcción del pipeline
- **CUANDO** se registra el hash de la referencia
- **ENTONCES** ese hash existe antes de que se emita el primer juicio

### Requirement: La referencia conserva categorías y no fuerza una partición binaria

El sistema SHALL conservar las categorías originales (`CONSISTENTE`, `NO_CONSISTENTE`,
`INDETERMINADO`, `CONTRADICTORIO`, `FUERA_DE_COMPETENCIA`) y SHALL generar una variable binaria
auxiliar solo cuando esté metodológicamente justificada.

`INDETERMINADO` y `FUERA_DE_COMPETENCIA` NO SHALL convertirse automáticamente en negativos.

#### Scenario: Ningún indeterminado se convierte en negativo

- **DADO** un conjunto con unidades indeterminadas
- **CUANDO** se construye la variable binaria auxiliar
- **ENTONCES** las unidades indeterminadas quedan fuera del cálculo binario y se cuentan aparte

#### Scenario: Se publica el motivo de exclusión

- **DADO** unidades excluidas del cálculo binario
- **CUANDO** se publican las métricas
- **ENTONCES** se informa cuántas fueron excluidas y por qué

### Requirement: La referencia declara su procedencia completa

El sistema SHALL publicar para cada unidad: código de regla generadora, estado latente, etiqueta
resultante, evidencias que permiten verificarla, versión del generador, semilla, hash y nivel de
dificultad.

#### Scenario: Toda unidad tiene traza de generación

- **DADO** el conjunto de unidades sintéticas
- **CUANDO** se inspecciona cualquier unidad
- **ENTONCES** su registro incluye regla, estado latente, versión, semilla y hash

### Requirement: El sistema detecta una referencia degenerada

El sistema SHALL verificar la presencia de ambas clases antes de calcular métricas binarias.

Si falta una clase, el sistema SHALL declarar el experimento no evaluable con su motivo, y NO
SHALL publicar un AUC.

#### Scenario: Una sola clase detiene la evaluación binaria

- **DADO** una referencia con una sola clase presente
- **CUANDO** se intenta evaluar
- **ENTONCES** el sistema declara `REFERENCIA_DEGENERADA` y no publica AUC
