# ITERACIONES DE R07 — registro real

**Sprint:** `SPRINT_04_R07_DISCRIMINACION_AVANZADA`
**Núcleo:** `R07-CORE-1.0.0` · **Semilla:** `20260707`
**Idioma:** español de Colombia (es-CO)

> Este documento registra **qué iteraciones se ejecutaron realmente**, cuáles no, y por
> qué. No se declara una iteración que no se haya corrido ni se inventa un resultado.

---

## 1. Resumen de iteraciones

| Iteración | Hipótesis | Estado real | Motivo |
|---|---|---|---|
| **0 — Línea base** | Medir el punto de partida | **EJECUTADA** | — |
| **1 — Estructural** | Jueces alineados con la rúbrica discriminan más | **EJECUTADA** (como corrección de defectos) | Sustituida por la corrección de D-01 y A-01 |
| **2 — Metodológica** | Una combinación ajustada supera al mejor juez | **NO EJECUTADA** | La comparación de las 4 estrategias ya la responde: E1 gana |
| **3 — Refinamiento** | Calibración y umbral | **NO EJECUTADA** | Sin justificación estadística una vez saturado el AUC |

**No se forzaron las tres iteraciones.** Ejecutar iteraciones sin hipótesis con
probabilidad de éxito habría producido sobreajuste, no conocimiento.

---

## 2. Iteración 0 — Línea base

### Hipótesis
Medir el punto de partida antes de cualquier mejora.

### Ejecución

| Aspecto | 2026-1S | 2026-1E |
|---|---|---|
| Universo | 4.274 unidades | 2.123 unidades |
| Muestra | 100 | 100 |
| Referencia (pos/neg) | **100 / 0** ← degenerada | — |
| Rúbrica sobre el universo | 4.272 aprobadas de 4.274 (99,95 %) | — |
| AUC calculable | **No** (una sola clase) | **No** |

### Resultado: **DETECTÓ UN DEFECTO CRÍTICO**

La primera corrida produjo una referencia **degenerada**. Sin dos clases, el AUC no es
calculable y toda la evaluación discriminativa queda no estimable.

### Decisión: **RECHAZADA** — se corrige y se repite

La línea base no era un punto de partida válido: era un diseño defectuoso.

---

## 3. Iteración 1 — Estructural (corrección de defectos)

### Hipótesis
La referencia degenerada y la fuga temporal son defectos de **regla**, no de datos.
Corregirlos restituye la posibilidad de discriminar.

### Defecto D-01 — Referencia degenerada

**Causa medida.** `puntuacion = Σ(peso·valor) / peso_evaluable`. Una dimensión no
evaluable salía del **denominador** y no penalizaba:

| Caso | Puntuación | Etiqueta |
|---|---:|---|
| `creditos=3`, `docentes=2` (todo presente) | 1,0000 | COHERENTE |
| Sin créditos ni docentes declarados (**menos** evidencia) | 0,8889 | COHERENTE |
| `creditos=0` **y** `docentes=0` (dos incumplimientos) | **0,6000** | COHERENTE ← supera el umbral 0,60 |

**La ausencia se premiaba sobre el incumplimiento documentado.**

**Corrección por regla, no por dato:**

1. Umbral `0,60` → **`0,75`**.
2. **Dimensiones esenciales** (`estructura_academica`, `actividad_docente`): un
   incumplimiento **con evidencia presente** impide la coherencia, con independencia del
   promedio. La **ausencia** no activa la regla: activa la indeterminación.

**Efecto sobre el universo (4.274 unidades):**

| Categoría | n | % |
|---|---:|---:|
| `COHERENTE_CON_LA_RUBRICA` | 2.465 | 57,7 % |
| `NO_COHERENTE_POR_DIMENSION_ESENCIAL` | 1.806 | 42,3 % |
| `NO_COHERENTE_CON_LA_RUBRICA` | 3 | 0,1 % |

### Defecto D-02 (A-01) — Fuga temporal en la rúbrica

**Causa medida.** La dimensión `coherencia_capacidad_inscritos` consumía `inscritos`,
marcada `POSTERIOR` por el propio adaptador. El filtro `validar_constructos` comprobaba
`constructo` y **nunca** `tipo`, de modo que una evidencia posterior etiquetada `C2`
atravesaba el filtro. Y la prueba contrafactual era **ciega**: perturbaba un nombre fijo
que la rúbrica no lee.

**Corrección:**

1. `inscritos` **eliminada** de la rúbrica; sustituida por `sobrecupo` (PREVIA).
2. Filtro reindexado por **`tipo`** además de `constructo`.
3. Nueva verificación **estructural** que perturba **cada** evidencia requerida.

**Verificación de que la corrección es real, no cosmética:**

```
rúbrica correcta   -> PASA
rúbrica defectuosa -> NO_CUMPLE_FUGA_TEMPORAL   (intersección: ['inscritos'])
```

### Resultado de la iteración

| Aspecto | Antes | Después |
|---|---|---|
| Referencia 2026-1S | 100 / 0 | **58 / 42** |
| Referencia 2026-1E | — | **38 / 62** |
| AUC calculable | No | Sí |
| Correlación juez–referencia | ≈ 0 | **0,31 – 0,72** |
| Guarda de temporalidad | Ciega | **PASA** en 100/100 unidades |

### Decisión: **ACEPTADA**

La hipótesis se confirma: corregir la referencia restituye la señal. Las correlaciones
juez–referencia pasan de ≈ 0 a 0,31–0,72.

---

## 4. Iteración 2 — Metodológica: **NO EJECUTADA**

### Hipótesis propuesta
Una combinación ajustada de jueces supera al mejor juez individual.

### Por qué no se ejecutó

La comparación de las **cuatro estrategias** ya responde la pregunta directamente:

| Estrategia | Complejidad | AUC 2026-1S | AUC 2026-1E |
|---|---:|---:|---:|
| **E1 Mejor juez individual** | 1 | **1,000** | **0,981** |
| E4 Modelo simple | 2 | 1,000 | 0,981 |
| E2 Logística regularizada L2 | 4 | 0,976 | 0,963 |
| E3 Combinación ponderada | 3 | 0,938 | 0,817 |

**El modelo más simple gana en ambos periodos.** La combinación aprendida (E2) **no
supera** al mejor juez y en 2026-1E queda claramente por debajo (0,963 frente a 0,981).

### Decisión: **NO EJECUTADA — sin justificación**

Ejecutar una iteración cuya pregunta ya está respondida habría añadido complejidad sin
conocimiento. Se declara en lugar de simularse.

### Hallazgo asociado
Que gane el modelo **más simple** no es un defecto: con cinco jueces de los cuales **dos
son constantes** (J4 y J5, `valores_distintos=1`, correlación 1,00 entre sí), la
combinación no aporta información que el mejor juez no tenga.

---

## 5. Iteración 3 — Refinamiento: **NO EJECUTADA**

### Hipótesis propuesta
Refinar calibración, umbrales o representación.

### Por qué no se ejecutó

1. **El AUC está saturado en 1,000** en el escenario institucional. No hay margen de
   mejora, y la saturación es **tautológica**, no un logro.
2. **La calibración es irrelevante aquí**: con AUC = 1,0 la calibración no cambia la
   capacidad discriminativa.
3. **El refinamiento no tendría hipótesis falsable.** Sin una condición de rechazo
   declarada de antemano, cualquier ajuste parecería una mejora.

### Decisión: **NO EJECUTADA — sin justificación estadística**

---

## 6. Lo que la ausencia de iteraciones significa

No ejecutar las iteraciones 2 y 3 **no es un incumplimiento**. El diseño autoriza hasta
tres y exige que cada una tenga hipótesis y condición de rechazo declaradas antes.

| Iteración | ¿Tenía hipótesis falsable? | ¿Se ejecutó? |
|---|---|---|
| 0 | Sí | Sí |
| 1 | Sí | Sí |
| 2 | La pregunta ya estaba respondida | **No** |
| 3 | No | **No** |

**Declarar que no se ejecutaron es más honesto que ejecutarlas para aparentar rigor.**

---

## 7. Estado del discriminador tras las iteraciones

| Aspecto | Valor |
|---|---|
| Estrategia seleccionada | `E1_MEJOR_JUEZ_INDIVIDUAL` (menor complejidad ante empate) |
| CV anidada (desarrollo) | 0,971 (1S) · 0,960 (1E) |
| AUC en TEST (una sola vez) | 1,000 · 1,000 |
| Fuente de la saturación | **Tautología**: la referencia es 97,94 % reproducible por `docentes>0` |
| Conclusión | El AUC alto mide **reconstruir una regla determinista**, no calidad institucional |

---

## 8. Lecciones registradas

| # | Lección | Familia |
|---|---|---|
| 1 | Una referencia degenerada (una sola clase) hace la evaluación no estimable; hay que detectarla **antes** de calcular métricas | REFERENCIA |
| 2 | Una dimensión no evaluable que sale del denominador **premia la ausencia** sobre el incumplimiento | METRICAS |
| 3 | Un filtro que comprueba `constructo` pero no `tipo` no protege la temporalidad | TEMPORALIDAD |
| 4 | Una prueba contrafactual que perturba un nombre fijo puede pasar por vacuidad | FUGA |
| 5 | Si el modelo más simple gana, la complejidad añadida no aporta | AGENTES |
| 6 | No ejecutar una iteración sin hipótesis falsable es una decisión metodológica, no una omisión | METODOLOGIA |
