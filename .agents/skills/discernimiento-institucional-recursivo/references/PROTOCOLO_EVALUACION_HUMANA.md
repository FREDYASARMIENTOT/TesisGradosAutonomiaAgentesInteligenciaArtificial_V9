# Protocolo de evaluación humana real

**Propósito.** Definir cómo se registra, cegar y adjudicar la evaluación humana **real** del
discernimiento institucional, y cómo se declara su ausencia.

**Principio rector.** La evaluación humana real es la única que puede sostener
`Y_REFERENCIA_HUMANA_REAL`. **No se simula una persona real.** Un rol humano simulado es un actor
sintético y se declara como tal.

---

## 1. Condición de existencia

La evaluación humana real solo existe cuando hay **evaluadores humanos autorizados y disponibles**:

1. Existe una **designación** de evaluador registrada.
2. La designación está **autorizada** conforme a los permisos y requisitos de privacidad del
   proyecto.
3. El evaluador **aceptó** participar y conoce el protocolo.
4. Se registró su **rol** y su **naturaleza de evaluador** sin incorporar sus datos personales a los
   artefactos.

Si falta cualquiera de estas condiciones, **el flujo humano no se ejecuta** y se declara
`EVALUACION_HUMANA_NO_DISPONIBLE`.

---

## 2. Estructura del flujo

```
Unidad de análisis
      │
      ├──────────────┬──────────────┐
      ▼              ▼              │
 Evaluador A    Evaluador B         │  (cegamiento mutuo)
      │              │              │
      └──────┬───────┘              │
             ▼                      │
      ¿Hay discrepancia?            │
       │            │               │
      NO           SÍ               │
       │            ▼               │
       │     Adjudicador C ─────────┘
       │     (solo información autorizada)
       ▼            ▼
   Resultado    Resultado adjudicado
```

### 2.1 Evaluador A y Evaluador B

Trabajan de manera **independiente** y con **cegamiento**. Cada uno produce, por unidad: decisión,
evidencia considerada, justificación y observaciones.

### 2.2 Adjudicador C

Interviene **únicamente cuando existe discrepancia** entre A y B. Recibe **solo la información
autorizada** para adjudicar y produce una resolución motivada.

---

## 3. Cegamiento

A y B **no deben conocer**:

| Elemento prohibido | Motivo |
|---|---|
| Las predicciones del agente | Evitar anclaje en la máquina |
| La referencia | Evitar copiar la respuesta |
| La respuesta del otro evaluador | Preservar la independencia |
| La probabilidad estimada | Evitar anclaje numérico |
| El resultado de rondas anteriores sobre la misma unidad | Evitar contaminación |

### 3.1 Verificación del cegamiento

La verificación comprueba que **ningún evaluador recibe los campos prohibidos**. Si un evaluador
accede a un campo prohibido:

- La verificación se declara **no superada**.
- **No se permite declarar el cegamiento como cumplido.**

La verificación es una comprobación ejecutada, no una afirmación declarativa.

---

## 4. Adjudicación

### 4.1 Reglas

1. Se adjudica **solo ante discrepancia**. Sin discrepancia, no se registra adjudicación.
2. La adjudicación usa una **regla declarada** antes de conocer los votos.
3. El **constructor de la evaluación no resuelve sus propias discrepancias**.
4. Los **votos previos se conservan sin modificarlos**.
5. Se registra la regla aplicada y la justificación de la resolución.

### 4.2 Registro de la adjudicación

| Campo | Contenido |
|---|---|
| `unit_id` | Unidad adjudicada |
| `evaluator_a_vote` | Voto de A, **sin modificar** |
| `evaluator_b_vote` | Voto de B, **sin modificar** |
| `discrepancy_type` | Naturaleza de la discrepancia |
| `adjudication_rule_id` | Regla declarada aplicada |
| `adjudicator_id` | Adjudicador C |
| `resolution` | Resolución motivada |
| `timestamp` | Marca temporal |

---

## 5. Declaración de no disponibilidad

**`EVALUACION_HUMANA_NO_DISPONIBLE`** se declara cuando no existe autorización o disponibilidad de
evaluadores humanos.

| Situación | Comportamiento |
|---|---|
| No hay evaluadores designados | Se declara el estado; **no se sustituye** por juicio sintético |
| Un flujo requiere evaluación humana y no hay evaluadores | **Se detiene el flujo** y se declara la limitación |
| Existe un circuito sintético | **No se etiqueta como humano** |

**Prohibición:** no se presenta una simulación de Secretaría Académica, Registro y Control ni de
cualquier otra dependencia como evaluación efectuada por funcionarios reales.

---

## 6. Referencia humana real

La evaluación humana real produce `Y_REFERENCIA_HUMANA_REAL`. Reglas:

1. La referencia se **congela** antes de observar los resultados del agente.
2. La referencia humana **no** se deriva de los predictores.
3. Si el diseño no permite el cegamiento completo, se **declara la limitación** y el estimando
   correspondiente.
4. Una referencia humana **parcial** no se presenta como validación completa.

---

## 7. Reporte de la evaluación humana

Todo reporte declara:

1. Número de evaluadores humanos **reales** (puede ser **cero**).
2. Si la evaluación fue **simulada**, **agéntica**, **real** o **no disponible**.
3. La **verificación del cegamiento** y su resultado.
4. Las discrepancias y las adjudicaciones, con los votos previos intactos.
5. La **limitación** que la disponibilidad real impone a las conclusiones.

**Regla de honestidad:** si no hubo evaluación humana real, el reporte lo dice con esas palabras. No
se usa un lenguaje que sugiera participación institucional inexistente.

---

## 8. Checklist

- [ ] Existe designación autorizada y aceptada de evaluadores.
- [ ] Se registró rol y naturaleza sin datos personales.
- [ ] El cegamiento se verificó **ejecutando** la comprobación.
- [ ] A y B no conocen predicciones, referencia ni el voto del otro.
- [ ] La adjudicación ocurre solo ante discrepancia.
- [ ] La regla de adjudicación se declaró antes de conocer los votos.
- [ ] Los votos previos se conservaron sin modificar.
- [ ] Si no hubo evaluadores reales, se declaró `EVALUACION_HUMANA_NO_DISPONIBLE`.
- [ ] No se simuló ninguna persona real.
- [ ] La limitación por ausencia de validación humana está declarada en el reporte.

**Fin del documento.**
