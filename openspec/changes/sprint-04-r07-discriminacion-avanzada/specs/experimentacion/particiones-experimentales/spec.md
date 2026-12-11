# Delta — particiones-experimentales

**Capacidad modificada.** Modificada por el change
`sprint-04-r07-discriminacion-avanzada`.

---

## MODIFIED Requirements

### Requirement: El protocolo de evaluación se adapta al tamaño muestral

El sistema DEBE seleccionar el protocolo de evaluación en función del tamaño de
muestra y del balance de clases, y DEBE declarar la elección y su fundamento.

Con N=100 y una prevalencia alta, una partición 60/20/20 deja alrededor de veinte
unidades en la partición de prueba, con muy pocos negativos, lo que produce
intervalos inutilizables.

#### Scenario: Se declara el protocolo y su fundamento

- **DADO** un experimento con N unidades y una prevalencia conocida
- **CUANDO** se define el protocolo
- **ENTONCES** el artefacto declara el protocolo adoptado, su fundamento y el número
  esperado de negativos por partición

#### Scenario: Muestra insuficiente en la partición de prueba

- **DADO** un protocolo que dejaría menos negativos que el mínimo declarado en la
  partición de prueba
- **CUANDO** se evalúa la viabilidad
- **ENTONCES** el sistema adopta validación cruzada anidada y lo declara

### Requirement: El conjunto ciego se evalúa una sola vez

El sistema DEBE reservar un conjunto ciego que NO participe en ninguna decisión de
selección, ajuste o umbral, y DEBE evaluarlo exactamente una vez, con el modelo
congelado.

En R06 la partición de prueba se utilizó para decidir la promoción de la variante
R06A, de modo que dejó de estar reservada.

#### Scenario: El ciego no participa en la selección

- **DADO** varias iteraciones de modelo
- **CUANDO** se selecciona la candidata
- **ENTONCES** el registro muestra que el conjunto ciego no se consultó

#### Scenario: El ciego se evalúa una sola vez

- **DADO** el modelo congelado
- **CUANDO** se evalúa el conjunto ciego
- **ENTONCES** existe un único registro de evaluación y su resultado no se usa para
  modificar el modelo

#### Scenario: Consumir el ciego antes de tiempo invalida la evaluación

- **DADO** un uso del conjunto ciego durante la selección
- **CUANDO** se detecta
- **ENTONCES** la evaluación se declara inválida y se reporta

## ADDED Requirements

### Requirement: Se publica el número real de unidades por partición y por clase

El sistema DEBE publicar, para cada partición, el número de unidades y el número de
positivos y negativos.

#### Scenario: El desglose por clase está disponible

- **DADO** una partición
- **CUANDO** se inspecciona el artefacto
- **ENTONCES** informa el total y el desglose por clase
