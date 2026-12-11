# Delta — simulacion-decisiones-humanas

**Capacidad modificada.** Modificada por el change
`sprint-04-r07-discriminacion-avanzada`.

---

## MODIFIED Requirements

### Requirement: La decisión simulada depende de la evidencia

La probabilidad de decisión de cada rol DEBE depender de los valores observados de
la evidencia, y NO DEBE ser una tabla constante aplicada mediante un sorteo.

Para la misma evidencia, la decisión DEBE ser estable entre semillas; la semilla
solo DEBE modelar el ruido declarado, cuya magnitud DEBE publicarse.

En R06 cada rol aplicaba una tabla de probabilidad constante: se midió que la
decisión cambiaba en **30 de 30 unidades** al cambiar únicamente la semilla,
manteniendo la evidencia idéntica. La referencia resultante era un sorteo.

#### Scenario: La decisión no cambia con la semilla para la misma evidencia

- **DADO** una unidad con su evidencia
- **CUANDO** se simula con varias semillas
- **ENTONCES** la decisión del rol es la misma salvo por el ruido declarado, cuya
  tasa se publica

#### Scenario: El rol discrimina entre unidades distintas

- **DADO** dos unidades con evidencia distinta
- **CUANDO** se simula el mismo rol
- **ENTONCES** la probabilidad de decisión difiere entre ellas de forma coherente
  con la evidencia

### Requirement: La ponderación de roles no se usa como referencia

La ponderación de las probabilidades de los roles NO DEBE utilizarse como referencia
de evaluación.

Con tablas constantes, ponderar las salidas de los roles equivale a ponderar ruido.
Además, la ponderación incluye a la autoridad, y en R06 la referencia era función
determinista de esa misma autoridad, de modo que la comparación medía identidad.

#### Scenario: La referencia no deriva de la ponderación de roles

- **DADO** la trayectoria de una unidad
- **CUANDO** se construye la referencia
- **ENTONCES** la referencia no es la ponderación de las probabilidades de los roles

## REMOVED Requirements

### Requirement: Comparación de los flujos H-SIM, A-IA y H+A

**Motivo de retiro.** Medición que lo respalda: el AUC de la decisión de autoridad
contra la referencia de R06 es **1,0000 exacto**; H-SIM, que pondera a la autoridad,
alcanza 0,8699; y H+A la sustituye directamente. La comparación mide una identidad
por construcción, no una diferencia atribuible a un flujo.

En consecuencia, no pueden sostenerse afirmaciones de superioridad, equivalencia o
mejora entre flujos, y la comparación se sustituye por una comparación entre
iteraciones del discriminador.
