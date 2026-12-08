# Modelo de construcción del juicio institucional

**Propósito.** Definir la trayectoria por la que el ADI construye un juicio institucional: las fases
operativas, su configurabilidad, las reglas de omisión y las dimensiones que no deben mezclarse.

---

## 1. Trayectoria conceptual

```
CONTENIDO → EVIDENCIA → CONTRASTE → INTERPRETACIÓN → DISCERNIMIENTO
         → INCERTIDUMBRE → PROBABILIDAD → CALIBRACIÓN → REVISIÓN → DECISIÓN
```

La trayectoria separa explícitamente el **hecho observado**, la **evidencia documentada**, la
**inferencia del algoritmo**, la **probabilidad estimada**, la **incertidumbre**, la
**contradicción**, la **información insuficiente**, la **decisión humana** y la **decisión
institucional verificada**.

---

## 2. Las 24 fases operativas

### 2.1 Bloque de preparación (1–6)

| # | Fase | Propósito | Evidencia mínima de ejecución |
|---|---|---|---|
| 1 | Recepción | Incorporar el contenido desde la fuente | Referencia de fuente + hash |
| 2 | Identificación y delimitación | Determinar qué se evalúa y su alcance | Delimitación declarada |
| 3 | Validación de fuente | Verificar procedencia, estructura e integridad | Hash verificado + resultado |
| 4 | Protección de datos | Seudonimizar y proteger identificadores personales | Registro de protección sin datos personales |
| 5 | Calidad y suficiencia | Medir completitud, duplicados e inconsistencias | Perfil de calidad con cifras |
| 6 | Unidad de análisis | Resolver la correspondencia fila → unidad | Unidad declarada + relaciones |

> **Regla del bloque:** la **unidad de análisis queda determinada antes de continuar**. Particionar
> sin haber resuelto la unidad es un defecto estructural.

> **Regla de privacidad:** la protección de datos (fase 4) ocurre **antes** del perfilamiento
> (fase 5) y **antes** de entregar cualquier dato a un agente.

### 2.2 Bloque de análisis (7–12)

| # | Fase | Propósito | Evidencia mínima de ejecución |
|---|---|---|---|
| 7 | Recuperación de contexto | Reunir el contexto necesario para interpretar | Contexto recuperado y citado |
| 8 | Extracción de evidencias | Extraer evidencias con su procedencia | Lista de evidencias tipadas |
| 9 | Procedencia | Trazar cada evidencia a su origen | Referencia por evidencia |
| 10 | Contraste | Enfrentar las evidencias entre sí | Resultado del contraste |
| 11 | Contradicciones | Registrar contradicciones con ambas evidencias | Contradicción con sus dos referencias |
| 12 | Interpretación | Formular la lectura del contenido | Interpretación + argumentos |

> **Regla de contraste:** una contradicción **no se resuelve** por elección arbitraria de una de las
> dos evidencias. Se registra con ambas y con sus referencias.

### 2.3 Bloque de decisión (13–18)

| # | Fase | Propósito | Evidencia mínima de ejecución |
|---|---|---|---|
| 13 | Discernimiento | Formular el juicio con argumentos a favor y en contra | Juicio + ambos tipos de argumento |
| 14 | Estimación probabilística | Producir la probabilidad | `p_raw` / `p_modelo` con procedencia |
| 15 | Incertidumbre | Producir la incertidumbre | Valor + método |
| 16 | Calibración | Ajustar por PAV sobre TRAIN y aplicar sin reajuste | Bloques + monotonía + partición de ajuste |
| 17 | CORP | Medir la calidad de las probabilidades | Métricas + línea base constante |
| 18 | Evaluación humana | Intervención humana cuando está configurada | Evento humano o `NO_APLICA` |

### 2.4 Bloque de cierre (19–24)

| # | Fase | Propósito | Evidencia mínima de ejecución |
|---|---|---|---|
| 19 | Dictamen | Emitir la decisión con su justificación | Decisión + justificación |
| 20 | Devolución | Devolver para corrección cuando procede | Devolución registrada o `NO_APLICA` |
| 21 | Ajuste | Ajustar el contenido según la devolución | Ajuste registrado |
| 22 | Revalidación | Revalidar el contenido ajustado | Revalidación con evidencia |
| 23 | Cierre | Cerrar el expediente | Estado de cierre |
| 24 | Publicación o disposición final | Determinar la disposición final | Disposición declarada explícitamente |

> **Regla de cierre:** la disposición final **queda declarada explícitamente**. No se cierra un
> expediente sin declarar qué se hizo con él.

---

## 3. Configurabilidad y omisión de fases

### 3.1 La trayectoria es configurable

**No todos los casos ejecutan las 24 fases.** Un workflow habilita o deshabilita cada fase.

### 3.2 Estados de omisión

| Estado | Cuándo se usa |
|---|---|
| `NO_APLICA` | El workflow deshabilitó la fase; no corresponde al caso |
| `NO_DISPONIBLE` | Faltan los datos que la fase requiere |
| `NO_EJECUTADA` | La fase estaba programada y no se ejecutó |

### 3.3 Reglas de omisión

1. Toda fase omitida se registra **con su estado y su justificación**.
2. **Nunca se presenta una fase omitida como ejecutada.**
3. **No se registra como terminada una fase que solamente estaba programada.**
4. Una fase no disponible conserva el motivo y el recorrido continúa según lo configurado.

### 3.4 Ejemplos

- **Workflow sin intervención humana:** la fase 18 se registra `NO_APLICA` conservando la
  justificación (no hay intervención humana configurada).
- **Unidad sin los datos que una fase requiere:** la fase se registra `NO_DISPONIBLE` con el motivo.

---

## 4. Dimensiones que NO deben mezclarse

Nunca combines estas cinco dimensiones en un único campo:

| Dimensión | Ejemplos |
|---|---|
| **Estado del discernimiento** | `DISCERNIDO`, `INDETERMINADO`, `EVIDENCIA_INSUFICIENTE`, `CONTRADICCION_ABIERTA`, `REQUIERE_REVISION_HUMANA`, `BLOQUEADO`, `NO_APLICA`, `NO_EVALUADO` |
| **Etapa de la trayectoria** | Fase 1–24 efectivamente alcanzada |
| **Decisión final** | Resultado del dictamen |
| **Resultado de evaluación** | Métricas de CORP y de comparación |
| **Estado de validación** | Sintética, agéntica, humana, híbrida, no disponible |

**Consecuencia:** un registro puede estar en fase 17 (CORP) con estado `CONTRADICCION_ABIERTA`, sin
decisión final, con evaluación sintética y validación humana no disponible. Colapsar eso en un
«resultado: negativo» es un defecto de modelado.

---

## 5. Nivel de suficiencia de la evidencia

| Nivel | Significado |
|---|---|
| `SUFICIENTE` | La evidencia sostiene la interpretación |
| `PARCIAL` | La evidencia sostiene una interpretación limitada |
| `INSUFICIENTE` | La evidencia no sostiene conclusión |
| `AUSENTE` | No hay evidencia para el aspecto evaluado |

**Distingue siempre `EVIDENCIA_AUSENTE` de `EVIDENCIA_NEGATIVA`:**

- `EVIDENCIA_AUSENTE` — la fuente no informa el campo. **No demuestra falsedad ni incumplimiento.**
- `EVIDENCIA_NEGATIVA` — una evidencia **contradice explícitamente** lo afirmado.

---

## 6. Trazabilidad del recorrido

La trayectoria consultable sigue la secuencia:

```
FUENTE → UNIDAD → CONTENIDO → EVIDENCIA → AGENTE → DISCERNIMIENTO
       → PROBABILIDAD → CALIBRACIÓN → CORP → REVISIÓN → DECISIÓN → CIERRE
```

Se ofrece en tres niveles: **ronda**, **ejecución** y **registro individual**.

| Regla | Comportamiento |
|---|---|
| Paso no alcanzado | Se indica que no se alcanzó y su motivo; no se presenta como ejecutado |
| Elemento no disponible | Se declara no disponible con su motivo; **no se completa con un valor inferido** |
| Integridad | Se verifica que los artefactos referenciados conservan su hash; se declara el alcance |

---

## 7. Separación de naturalezas de conclusión

Toda conclusión se etiqueta con **una** de estas naturalezas:

| Naturaleza | Cuándo |
|---|---|
| `HECHO_OBSERVADO` | Dato presente en la fuente, verificado |
| `EVIDENCIA_DOCUMENTADA` | Documento que respalda una afirmación |
| `INFERENCIA_DEL_ALGORITMO` | Resultado producido por el motor |
| `PROBABILIDAD_ESTIMADA` | Valor probabilístico con su procedencia |
| `INCERTIDUMBRE` | Medida de la incertidumbre asociada |
| `CONTRADICCION` | Dos evidencias incompatibles |
| `INFORMACION_INSUFICIENTE` | No hay evidencia para concluir |
| `DECISION_HUMANA` | Juicio de una persona autorizada |
| `DECISION_INSTITUCIONAL_VERIFICADA` | Decisión institucional con evidencia autorizada |

**Regla:** un resultado producido por inferencia del motor se etiqueta como
`INFERENCIA_DEL_ALGORITMO` y **no** se presenta como hecho observado ni como decisión institucional.

---

## 8. Contrato de salida por registro

Cada salida de discernimiento conserva el contrato estructurado descrito en la skill principal
(§7). Los grupos de campos son: **identificación**, **procedencia**, **configuración**, **juicio**,
**probabilidad**, **resultado** y **cierre**.

**Reglas de ausencia:**

- Los campos que no correspondan quedan **explícitamente identificados**.
- Un elemento de procedencia ausente se declara no disponible con su motivo.
- **La ausencia de datos no se convierte automáticamente en una conclusión negativa.**
- No se inventan eventos faltantes.

---

## 9. Checklist de ejecución de la trayectoria

- [ ] La unidad de análisis se determinó **antes** de particionar.
- [ ] La protección de datos ocurrió **antes** del perfilamiento.
- [ ] Cada evidencia tiene procedencia trazable y hash.
- [ ] Las contradicciones se registraron con **ambas** evidencias.
- [ ] Los argumentos **en contra** están registrados y no omitidos.
- [ ] El nivel de suficiencia está declarado por aspecto evaluado.
- [ ] `EVIDENCIA_AUSENTE` y `EVIDENCIA_NEGATIVA` están diferenciadas.
- [ ] Las fases omitidas están declaradas con su estado y su justificación.
- [ ] Ninguna fase programada figura como terminada sin evidencia de ejecución.
- [ ] Las cinco dimensiones están en campos separados.
- [ ] La disposición final está declarada explícitamente.
- [ ] La trayectoria es reconstruible desde el identificador del registro.

**Fin del documento.**
