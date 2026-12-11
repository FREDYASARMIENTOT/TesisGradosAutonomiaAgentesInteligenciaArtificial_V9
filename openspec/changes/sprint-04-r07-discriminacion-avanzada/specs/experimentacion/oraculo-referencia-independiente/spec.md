# Delta — oraculo-referencia-independiente

**Capacidad nueva.** Añadida por el change `sprint-04-r07-discriminacion-avanzada`.

---

## ADDED Requirements

### Requirement: La referencia se construye sin acceso a predicciones

El sistema DEBE construir la referencia `Y_ref_R07` mediante una función cuya firma
no admita probabilidades, predicciones ni decisiones de autoridad como parámetro.

La ausencia del parámetro DEBE verificarse por prueba automatizada que inspeccione
la firma, no por revisión manual.

#### Scenario: La firma no admite predicciones

- **DADO** el oráculo `construir_referencia_r07`
- **CUANDO** se inspecciona su firma
- **ENTONCES** no existe ningún parámetro cuyo nombre o anotación corresponda a
  una probabilidad, una predicción o una decisión de flujo

#### Scenario: Un intento de pasar predicciones falla

- **DADO** el oráculo
- **CUANDO** se intenta invocarlo con un argumento de predicción
- **ENTONCES** la invocación falla y no se produce ninguna referencia

### Requirement: La referencia es independiente de todos los flujos evaluados

El sistema DEBE verificar que `Y_ref_R07` no cambia cuando se alteran las salidas de
**cualquiera** de los flujos: los cinco jueces, H-SIM, H+A y la decisión de
autoridad.

En R06 la verificación alcanzaba únicamente a los cinco jueces, y la referencia
resultó ser función determinista de la autoridad. Esta capacidad amplía la
verificación a todos los flujos.

#### Scenario: Forzar todos los flujos no altera la referencia

- **DADO** un conjunto de unidades con su referencia calculada
- **CUANDO** se fuerzan los cinco jueces, H-SIM, H+A y la autoridad a valores
  constantes
- **ENTONCES** la referencia permanece idéntica unidad por unidad

### Requirement: La referencia no es función determinista de la autoridad

El sistema DEBE publicar la tasa de discrepancia entre `Y_ref_R07` y la decisión de
la autoridad, y esa tasa DEBE ser estrictamente mayor que cero.

El sistema DEBE publicar la correlación entre ambas, que DEBE ser menor que 1,0.

Si la discrepancia es cero, el experimento DEBE detenerse.

#### Scenario: La discrepancia es mayor que cero

- **DADO** el conjunto evaluado
- **CUANDO** se compara `Y_ref_R07` con la decisión de autoridad
- **ENTONCES** existe al menos una unidad donde difieren, y la tasa se publica

#### Scenario: Dependencia total detiene el experimento

- **DADO** un cálculo donde la discrepancia resulta cero
- **CUANDO** se evalúa el criterio A1
- **ENTONCES** el sistema declara el experimento detenido con el motivo

### Requirement: La rúbrica se congela antes de ejecutar los jueces

El sistema DEBE calcular y publicar el hash de la rúbrica **antes** de producir
cualquier juicio, y ese hash DEBE permanecer idéntico entre iteraciones.

#### Scenario: La rúbrica no cambia entre iteraciones

- **DADO** el hash de la rúbrica publicado en la iteración 0
- **CUANDO** se ejecutan las iteraciones 1 a 3
- **ENTONCES** el hash es idéntico en todas

#### Scenario: Cambiar la rúbrica detiene el experimento

- **DADO** una modificación de la rúbrica entre iteraciones
- **CUANDO** se detecta el cambio de hash
- **ENTONCES** el experimento se detiene y se reporta

### Requirement: La relación de la rúbrica con el uso observado se mide

El sistema DEBE medir y publicar la relación entre la referencia y el uso operativo
observado, mediante el AUC de la referencia frente a la ocupación y la prevalencia
por banda de ocupación.

Si la relación resulta inversa, el sistema DEBE declararlo y NO DEBE presentar la
rúbrica como criterio de calidad institucional.

#### Scenario: Relación inversa declarada

- **DADO** una rúbrica cuya prevalencia es menor en las unidades más usadas
- **CUANDO** se mide la relación
- **ENTONCES** el informe declara la inversión y su magnitud

### Requirement: La rúbrica es explícita y versionada

El sistema DEBE definir la rúbrica de forma declarativa, con sus dimensiones, pesos
y reglas de decisión, y DEBE exponer su versión.

#### Scenario: La rúbrica expone sus dimensiones

- **DADO** el módulo de rúbrica
- **CUANDO** se carga la versión declarada
- **ENTONCES** expone cada dimensión con su peso, su evidencia y su regla

### Requirement: Ninguna dimensión de la rúbrica consume evidencia posterior

El sistema DEBE garantizar que ninguna dimensión de la rúbrica requiera evidencia
marcada como POSTERIOR a la publicación.

El sistema DEBE verificar esta propiedad de forma **estructural**, comprobando la
intersección entre el conjunto de evidencias que la rúbrica declara como requeridas y
el conjunto de evidencias que la fuente marca como POSTERIOR.

La verificación DEBE además **perturbar cada evidencia requerida** —no un nombre
fijo— y comprobar que la referencia permanece idéntica para las posteriores.

Si la intersección no es vacía, el sistema DEBE declarar
`NO_CUMPLE_FUGA_TEMPORAL` y la referencia NO DEBE usarse para afirmar capacidad de
anticipar una decisión previa a la publicación.

**Origen.** Este requisito corrige el hallazgo **A-01 (CRÍTICO)** de la auditoría
adversarial de R07. La dimensión `coherencia_capacidad_inscritos` consumía
`inscritos`, que el propio adaptador marca POSTERIOR. La prueba contrafactual
precedente era ciega al defecto porque perturbaba un nombre fijo que la rúbrica nunca
leía, de modo que pasaba por vacuidad.

#### Scenario: La rúbrica no requiere evidencia posterior

- **DADO** una rúbrica que declara sus evidencias requeridas
- **Y** un conjunto de evidencias donde existen posteriores
- **CUANDO** se ejecuta la verificación estructural
- **ENTONCES** la intersección es vacía y el veredicto es `PASA`

#### Scenario: Reintroducir evidencia posterior en la rúbrica es detectado

- **DADO** una rúbrica a la que se le añade una dimensión que requiere `inscritos`
- **CUANDO** se ejecuta la verificación estructural
- **ENTONCES** el veredicto es `NO_CUMPLE_FUGA_TEMPORAL` y `inscritos` aparece en la
  intersección prohibida

### Requirement: El filtro predictivo comprueba constructo y temporalidad

El sistema DEBE excluir como predictores tanto las características de uso operativo
(`C3`) como **cualquier** característica cuya evidencia de origen sea POSTERIOR, con
independencia de su constructo.

Comprobar únicamente el constructo NO es suficiente: una evidencia POSTERIOR mal
etiquetada como `C2` atravesaría el filtro.

#### Scenario: Una característica C2 con evidencia posterior es rechazada

- **DADO** una característica con `constructo='C2'` y `tipo='POSTERIOR'`
- **CUANDO** se valida contra el filtro predictivo
- **ENTONCES** es rechazada con motivo `EVIDENCIA_POSTERIOR`

### Requirement: El uso operativo no integra el juicio de calidad institucional

El sistema DEBE excluir el uso operativo posterior (`C3`) de la puntuación del juicio
de calidad institucional, y DEBE publicar el peso asignado a cada constructo.

El sistema NO DEBE modificar ningún peso con el fin de hacer coincidir la rúbrica con
la ocupación observada.

#### Scenario: El peso de C3 en el juicio es cero

- **DADO** la declaración de la rúbrica
- **CUANDO** se consultan los pesos por constructo
- **ENTONCES** el peso de `C3` es `0.0` y se publica

#### Scenario: Una relación inversa con el uso se reporta, no se corrige

- **DADO** una rúbrica cuya aprobación es menor en las unidades más usadas
- **CUANDO** se detecta la inversión
- **ENTONCES** el sistema la declara como hallazgo y conserva los pesos originales
