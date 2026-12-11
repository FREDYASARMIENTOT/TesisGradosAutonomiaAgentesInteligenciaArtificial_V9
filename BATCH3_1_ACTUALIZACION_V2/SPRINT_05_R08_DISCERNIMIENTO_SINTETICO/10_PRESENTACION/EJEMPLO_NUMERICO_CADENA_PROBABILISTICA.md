# EJEMPLO NUMÉRICO — CADENA PROBABILÍSTICA Y DISCERNIMIENTO

**Documento de apoyo para la sustentación**
**Unidad didáctica:** `CALCULO_I_SIM`
**Unidad real analizada:** `2026-1S::ASIG_PRE_0000::G01`
**Origen de los datos:** ejecución sintética verificable del mundo `R08_SYNTHETIC_OFFERING_WORLD`
**Fecha:** 2026-12-11 · **Idioma:** español de Colombia (es-CO)

---

## 0. Advertencia de naturaleza de los datos

> **Todos los valores de este documento provienen de una ejecución sintética real y
> reproducible, no de datos institucionales.** La unidad `2026-1S::ASIG_PRE_0000::G01`
> corresponde al mundo experimental; su nombre didáctico es `CALCULO_I_SIM`. Ninguna cifra
> describe la Universidad ni a persona alguna.
>
> **No es una evaluación humana real.** No hubo evaluación humana en esta unidad. La
> referencia `Y_REF_SYNTHETIC_R08` procede de estados latentes generados por el simulador,
> no del juicio de una persona.

Cada cifra de este documento se puede reproducir con:

```powershell
cd PLATAFORMA_VALIDACION_EXPERIMENTAL_TESIS
python scripts/ejemplo_numerico_r08.py
```

---

## 1. La unidad de análisis

### 1.1 Definición formal

```
u_i = (periodo, id_asignatura, grupo)
```

### 1.2 Valores de la unidad analizada

| Campo | Valor |
|---|---|
| `unidad_analisis_id` | `2026-1S::ASIG_PRE_0000::G01` |
| `periodo` | `2026-1S` |
| `id_asignatura_sintetico` | `ASIG_PRE_0000` |
| `grupo_sintetico` | `G01` |
| `nivel_formacion` | `PREGRADO` |
| `programa_sintetico_id` | `PROG_PRE_00` |
| `plan_sintetico_id` | `PLAN_PRE_2020` |
| `tipo_asignatura` | `BASICA` |
| `tipo_grupo` | `ESPECIAL` |
| `docente_sintetico_id` | `DOC_SIM_0382` |
| `id_evento_oferta` | `EVT_000001` |
| `n_registros_origen` | **15** |
| `hash_unidad_consolidada` | `1e0bc72d7fcc3f878befe6a17fb09ecb77872a2b7b6641fa5c8dc70d76bbdfbf` |

**Lectura clave:** una unidad analítica **no es una fila**. Esta unidad se construyó a partir
de **15 registros** procedentes de **10 circuitos de información** distintos.

### 1.3 Los 15 registros de origen

| # | `tipo_fuente` | Campo | Valor | Temporalidad |
|---|---|---|---|---|
| 1 | `CATALOGO_ASIGNATURAS` | `creditos` | 3 | `PREVIA` |
| 2 | `CATALOGO_ASIGNATURAS` | `tipo_asignatura` | `BASICA` | `PREVIA` |
| 3 | `GRUPOS` | `grupo` | `G01` | `PREVIA` |
| 4 | `GRUPOS` | `tipo_grupo` | `ESPECIAL` | `PREVIA` |
| 5 | `OFERTA` | `plan` | `PLAN_PRE_2020` | `PREVIA` |
| 6 | `OFERTA` | `programa` | `PROG_PRE_00` | `PREVIA` |
| 7 | `CAPACIDAD` | `capacidad` | 30 | `PREVIA` |
| 8 | `PROGRAMACION` | `franja` | `MANANA` | `PREVIA` |
| 9 | `PROGRAMACION` | `horas_semana` | 4 | `PREVIA` |
| 10 | `ASIGNACION_DOCENTE` | `docente` | `DOC_SIM_0382` | `PREVIA` |
| 11 | `ESPACIOS` | `espacio` | `AULA` | `PREVIA` |
| 12 | `REQUISITOS_CURRICULARES` | `prerrequisito` | *(ausente)* | `PREVIA` |
| 13 | `REGLAS` | `regla_aplicable` | `REGLA_VIGENTE_ESCENARIO` | `PREVIA` |
| 14 | `EVENTOS_DECISIONES` | `evento_oferta` | `EVT_000001` | `PREVIA` |
| 15 | `EVENTOS_DECISIONES` | `inscritos` | 30 | **`POSTERIOR`** ← **excluida del juicio** |

### 1.4 Reglas de consolidación aplicadas

| Regla | Aplicación en esta unidad |
|---|---|
| Duplicados exactos | 0 |
| Duplicados semánticos | 0 |
| Contradicciones entre fuentes | 0 |
| Campos ausentes | **2** (`prerrequisito`, y `aula` como campo único) |
| Valores ausentes imputados | **0** — permanecen ausentes |
| Docentes relacionados | 1 (`DOC_SIM_0382`, rol `RESPONSABLE`) |

> **La ausencia no se convierte en cero.** `prerrequisito` está ausente y se registra como
> ausente. No se interpreta como incumplimiento.

### 1.5 Relaciones conservadas

```
2026-1S::ASIG_PRE_0000::G01
   ├── DOC_SIM_0382   (RESPONSABLE)
   ├── PLAN_PRE_2020  (plan de estudios)
   └── PROG_PRE_00    (programa)
```

---

## 2. Evidencias disponibles al momento de decidir

La guarda temporal clasifica cada evidencia. **Solo las `PREVIA` pueden alimentar el juicio.**

| Evidencia | Valor | Tipo | Estado | ¿Predictora? |
|---|---|---|---|---|
| `creditos` | 3 | `PREVIA` | `POSITIVA` | **Sí** |
| `tipo_asignatura` | `BASICA` | `PREVIA` | `POSITIVA` | **Sí** |
| `grupo` | `G01` | `PREVIA` | `POSITIVA` | **Sí** |
| `tipo_grupo` | `ESPECIAL` | `PREVIA` | `POSITIVA` | **Sí** |
| `plan` | `PLAN_PRE_2020` | `PREVIA` | `POSITIVA` | **Sí** |
| `programa` | `PROG_PRE_00` | `PREVIA` | `POSITIVA` | **Sí** |
| `capacidad` | 30 | `PREVIA` | `POSITIVA` | **Sí** |
| `franja` | `MANANA` | `PREVIA` | `POSITIVA` | **Sí** |
| `horas_semana` | 4 | `PREVIA` | `POSITIVA` | **Sí** |
| `espacio` | *(ausente)* | `PREVIA` | `AUSENTE` | **No** (ausente) |
| `prerrequisito` | *(ausente)* | `PREVIA` | `AUSENTE` | **No** (ausente) |
| `regla_aplicable` | `REGLA_VIGENTE_ESCENARIO` | `PREVIA` | `POSITIVA` | **Sí** |
| `evento_oferta` | `EVT_000001` | `PREVIA` | `POSITIVA` | **Sí** |
| `inscritos` | 30 | **`POSTERIOR`** | `POSTERIOR` | **NO — excluida** |

> **Por qué `inscritos` se excluye.** Las inscripciones ocurren **después** de formular y
> publicar la oferta. Usarlas como predictor introduciría información que no existía al
> decidir. Es el defecto que R07 cometió y que R08 corrige con una guarda automatizada cuyo
> veredicto se publica: **`PASA`**.

---

## 3. Los cinco jueces: qué ve cada uno y qué calcula

Cada juez tiene una **especialidad**, una **sensibilidad** propia (pendiente de su función
logística) y una **cobertura mínima** de evidencias.

### 3.1 Juez F1 — Identificación del contenido

| Atributo | Valor |
|---|---|
| Especialidad | `CONTENIDO` |
| Evidencias que lee | `creditos`, `tipo_asignatura`, `horas_semana`, `grupo` |
| Evidencias que ignora | `inscritos`, `capacidad`, `regla_aplicable`, `prerrequisito` |
| Pendiente (sensibilidad) | 2,6 |
| Umbral propio | 0,50 |

**Cálculo en esta unidad:**

```
creditos = 3  →  aporte = min(1, 3/6)            = 0,5000
tipo     = BASICA → aporte                        = 0,9000
horas    = 4  →  aporte = min(1, 4/6)             = 0,6667
grupo    = G01 →  aporte                          = 0,9500

base = (0,5000 + 0,9000 + 0,6667 + 0,9500) / 4   = 0,7542
z    = (0,7542 − 0,500) × 2,6                     = 0,6608
p_1  = σ(0,6608) = 1/(1+e^(−0,6608))              = 0,6594
```

### 3.2 Juez F2 — Procedencia y trazabilidad

| Atributo | Valor |
|---|---|
| Especialidad | `PROCEDENCIA` |
| Evidencias que lee | `evento_oferta`, `plan`, `programa`, `franja` |
| Pendiente | 2,2 · **Umbral** 0,50 |

```
evento_oferta = EVT_000001 → aporte = 1,0000  (cadena trazable)
plan          = PLAN_PRE_2020 → aporte = 1,0000
programa      = PROG_PRE_00 → aporte = 1,0000
franja        = MANANA → aporte = 0,8000

base = (1,0000 + 1,0000 + 1,0000 + 0,8000) / 4 = 0,9500
z    = (0,9500 − 0,500) × 2,2 = 0,9900
p_2  = σ(0,9900) = 0,7291
```

### 3.3 Juez F3 — Relaciones y coherencia

| Atributo | Valor |
|---|---|
| Especialidad | `RELACIONES` |
| Evidencias que lee | `prerrequisito`, `grupo`, `tipo_grupo`, `horas_semana`, `creditos` |
| Pendiente | 2,9 · **Umbral** 0,50 |

**Regla de contraste:** la relación coherente del escenario es **1 crédito por 1 hora semanal**.

```
creditos/horas = 3/4 = 0,7500
  aporte = max(0, 1 − |0,75 − 1,00| × 2,0) = 1 − 0,5000 = 0,5000

tipo_grupo = ESPECIAL → aporte = 0,4500
grupo      = G01 → aporte = 0,8500
prerrequisito (AUSENTE) → no entra al promedio
horas_semana → valor neutro 0,5000 (se usa como denominador del contraste)

base = (0,5000 + 0,4500 + 0,8500 + 0,5000) / 4 = 0,5750
z    = (0,5750 − 0,500) × 2,9 = 0,2175
p_3  = σ(0,2175) = 0,5542
```

### 3.4 Juez F4 — Condiciones normativas previas

| Atributo | Valor |
|---|---|
| Especialidad | `NORMATIVIDAD` |
| Evidencias que lee | `capacidad`, `franja`, `regla_aplicable`, `espacio`, `creditos` |
| Pendiente | 2,0 · **Umbral** 0,50 |

```
capacidad = 30 → aporte = min(1, 30/20) = 1,0000
franja    = MANANA → aporte = 0,8800
regla     = REGLA_VIGENTE_ESCENARIO → aporte = 0,8500
espacio (AUSENTE) → no entra
creditos = 3 → aporte = 1,0000  (≥ 2, mínimo declarado)

base = (1,0000 + 0,8800 + 0,8500 + 1,0000) / 4 = 0,9325
z    = (0,9325 − 0,500) × 2,0 = 0,8650
p_4  = σ(0,8650) = 0,7037
```

### 3.5 Juez F5 — Temporalidad, contradicción y gobernanza

| Atributo | Valor |
|---|---|
| Especialidad | `TEMPORALIDAD_GOBERNANZA` |
| Evidencias que lee | `regla_aplicable`, `prerrequisito`, `evento_oferta`, `franja`, `capacidad` |
| Pendiente | 3,2 · **Umbral** 0,50 |

```
regla  = REGLA_VIGENTE_ESCENARIO → aporte = 0,9000  (no es incompatible)
evento = EVT_000001 → aporte = 0,9200
franja = MANANA → aporte = 0,7500
capacidad = 30 → aporte = 0,8500
prerrequisito (AUSENTE) → no entra

base = (0,9000 + 0,9200 + 0,7500 + 0,8500) / 4 = 0,8550
z    = (0,8550 − 0,500) × 3,2 = 1,1360
p_5  = σ(1,1360) = 0,7569
```

### 3.6 Vector de probabilidades originales

```
p_raw = (p_1, p_2, p_3, p_4, p_5) = (0,6594 · 0,7291 · 0,5542 · 0,7037 · 0,7569)
```

**Todos los jueces apuntan al MISMO evento objetivo:**

> `Y = 1` ⟺ la unidad cumple los criterios de consistencia definidos por el escenario.

Esto es condición necesaria para poder combinarlos. **No se promedian probabilidades que
representen eventos distintos.**

---

## 4. Combinación: de `p_raw` a `p_modelo`

### 4.1 Los pesos y de dónde salen

Pesos estimados por **rendimiento out-of-fold**, comparados con cuatro métodos alternativos
y seleccionados **solo con TRAIN + VALIDATION**:

| Método | AUC en desarrollo |
|---|---:|
| Pesos uniformes (línea base) | 0,7231 |
| **Rendimiento out-of-fold** | **0,8320** ← seleccionado |
| Optimización restringida | 0,7919 |
| Regresión logística L2 | 0,8179 |
| Stacking | 0,7695 |

**Pesos aplicados:**

```
w_1 = 0,17814724   (J1 · Identificación del contenido)
w_2 = 0,00524475   (J2 · Procedencia)
w_3 = 0,00000000   (J3 · Relaciones)      ← contribución marginal nula
w_4 = 0,39796267   (J4 · Normatividad)
w_5 = 0,41864533   (J5 · Temporalidad)

Σw = 0,17814724 + 0,00524475 + 0 + 0,39796267 + 0,41864533 = 1,00000000  ✔
```

**Los pesos NO se eligieron para obtener una métrica favorable.** Se aprendieron con datos de
desarrollo y el TEST nunca participó en su estimación.

### 4.2 Cálculo de la combinación convexa

```
p_modelo = Σ (w_j × p_j)

= 0,17814724 × 0,6594
+ 0,00524475 × 0,7291
+ 0,00000000 × 0,5542
+ 0,39796267 × 0,7037
+ 0,41864533 × 0,7569

= 0,11747
+ 0,00382
+ 0,00000
+ 0,28005
+ 0,31690

p_modelo = 0,71628
```

| Componente | Contribución |
|---|---:|
| J1 · Identificación del contenido | 0,11747 |
| J2 · Procedencia | 0,00382 |
| J3 · Relaciones | **0,00000** |
| J4 · Condiciones normativas | 0,28005 |
| J5 · Temporalidad y gobernanza | 0,31690 |
| **`p_modelo`** | **`0,71628`** |

> **Observación metodológica honesta.** J3 recibe peso **cero** porque su contribución
> marginal al conjunto es nula. Esto **no** oculta un problema: lo publica. Un juez que varía
> pero no aporta información nueva al conjunto no mejora la decisión.

---

## 5. Calibración: de `p_modelo` a `p_calibrada`

### 5.1 Qué pregunta responde la calibración

> **Cuando el modelo anuncia una probabilidad del 80 %, ¿ocurre aproximadamente en el 80 %
> de los casos comparables?**

Esto es **distinto** de preguntar si el modelo ordena bien los casos. El orden lo mide el
**AUC**; la correspondencia entre probabilidad y frecuencia la mide la **calibración**.

### 5.2 Cómo funciona PAV (regresión isotónica)

| Paso | Operación |
|---|---|
| 1 | Ordenar las predicciones de menor a mayor |
| 2 | Inicializar un bloque por observación |
| 3 | Calcular la frecuencia observada de cada bloque |
| 4 | Detectar bloques donde la frecuencia **decrece** (inversión de monotonía) |
| 5 | Fusionar bloques adyacentes que violan la monotonía |
| 6 | Recalcular la frecuencia como **promedio ponderado** por tamaño de bloque |
| 7 | Repetir hasta que la secuencia sea monótona no decreciente |
| 8 | Congelar el calibrador y aplicarlo sin reajuste |

**El calibrador se ajustó EXCLUSIVAMENTE con `TRAIN`** (`particion_ajuste = "TRAIN"`,
`n_ajuste = 2.301`). El código lanza `ValueError` si se intenta ajustar con `TEST`.

### 5.3 Aplicación a esta unidad

El bloque isotónico que contiene a `p_modelo = 0,71628` es un **bloque grande**:

| Atributo del bloque | Valor |
|---|---|
| Rango del bloque | `[0,3500 · 0,7177]` |
| `n` del bloque | **1.685** |
| Frecuencia observada | **0,27181** |

```
p_calibrada = g(0,71628) = 0,27181
```

| Etapa | Valor |
|---|---|
| `p_modelo` | **0,71628** |
| `p_calibrada` | **0,27181** |

> **Interpretación.** En el conjunto de calibración, las unidades con una probabilidad del
> modelo en esa banda resultaron Consistentes en aproximadamente el **27 %** de los casos, no
> en el 72 %. El modelo estaba **muy sobreconfiado**.
>
> **Este bloque es, además, la causa del deterioro del AUC.** Al asignar el mismo valor
> `0,27181` a 1.685 casos, colapsa 200 valores crudos distintos en una constante y arrastra
> 555 de las 764 unidades del TEST. Eso convierte 43.742 pares concordantes en empatados y
> reduce el AUC en `−11.014,5 / (335 × 429) = −0,076641`.

### 5.4 Distinción crítica: calibración ≠ discriminación

| Medición | Antes de PAV (cruda) | Después de PAV (calibrada) | Cambio |
|---|---:|---:|---:|
| **AUC-ROC** | 0,7941 | **0,7174** | **−0,0766** |
| ECE | 0,2382 | **0,0281** | **−0,2101** |
| Brier Score | 0,2856 | **0,1881** | −0,0975 |
| Log Loss | 0,7673 | **0,5840** | −0,1833 |

**PAV mejora sustancialmente la calibración y DEGRADA la discriminación.**

> **Corrección de una afirmación previa.** Se había escrito que «PAV calibra probabilidades y
> prácticamente no mueve el AUC». **Eso es falso tal como está enunciado.** Una transformación
> monótona solo preserva el AUC si es **inyectiva**, y la regresión isotónica **no lo es**: es
> escalonada y asigna el mismo valor a todos los puntos de un bloque.
>
> El bloque de 1.685 casos convierte 43.742 pares concordantes en empatados, y eso reduce el
> AUC exactamente en `−11.014,5 / (335 × 429) = −0,076641`.

**El conflicto es real:** calibración 8,5 veces mejor, discriminación 0,077 peor. La elección
de qué señal decide es un **compromiso explícito**.

---

## 6. Decisión: de `p_calibrada` a `p_decision` y a la acción

### 6.1 La regla de la cadena

```
p_decision = p_calibrada
```

**No se inventa una cuarta transformación estadística.** Un umbral convierte una probabilidad
en una **acción**; no constituye una nueva probabilidad. Si no existe una transformación
adicional justificada por costos, contexto o reglas, entonces `p_decision = p_calibrada`.

### 6.2 El umbral

| Atributo | Valor |
|---|---|
| Umbral | **0,4476** |
| Criterio de selección | *Balanced Accuracy* |
| Partición de ajuste | **`TRAIN`** |
| Valor del criterio en ajuste | 0,8166 |

> **El umbral se seleccionó SOLO con datos de desarrollo.** Elegirlo mirando el conjunto de
> prueba habría invalidado el experimento.

**Advertencia metodológica importante.** La combinación convexa **comprime** las
probabilidades crudas hacia el centro (rango observado `[0,47 · 0,75]`), mientras que el
calibrador las **expande** (`[0,14 · 1,00]`). Por eso el umbral debe seleccionarse **sobre la
misma señal que se usará para decidir**. Un umbral fijo de 0,5 aplicado a la señal cruda
produce una *Balanced Accuracy* de apenas 0,5035 — el umbral cae en el borde de la banda
comprimida y clasifica casi todo igual.

### 6.3 Decisión sobre esta unidad

```
p_decision = 0,27181
umbral     = 0,4476

0,27181 < 0,4476  →  NO supera el umbral de consistencia
```

| Salida | Valor corregido |
|---|---|
| `decision_discernimiento` | **`NO_CONSISTENTE`** |
| `estado_incertidumbre` | `ALTA` (cercano al umbral) |
| `requiere_hitl` | **`true`** |

**Gobernanza aplicada (capa 6).** La banda de indiferencia `[0,6942 · 0,7342]` rodea el
umbral. Esta unidad cae **por debajo** de la banda, por lo que la acción recomendada es
**`DEVOLVER_PARA_AJUSTE`**.

> **DEFECTO DETECTADO Y CORREGIDO EN ESTA UNIDAD.** La ejecución original de R08 publicó
> `decision_discernimiento = CONSISTENTE` para esta unidad, porque comparaba `p_modelo`
> (0,71628) con el umbral en lugar de `p_calibrada` (0,27181). Es decir: **declaraba la cadena
> `p_raw → p_modelo → p_calibrada → p_decision` pero decidía sobre `p_modelo`.**
>
> Esta unidad es la demostración más clara del defecto, porque **cambia de clase según qué
> señal se use**:
>
> | Señal usada para decidir | Valor | ¿Supera 0,4476? | Decisión |
> |---|---:|---|---|
> | `p_modelo` (cruda) — **incorrecta** | 0,71628 | Sí | `CONSISTENTE` ✗ |
> | `p_calibrada` — **correcta** | 0,27181 | No | `NO_CONSISTENTE` ✓ |
>
> Con la señal **incorrecta** el algoritmo **falla** esta unidad (la referencia dice
> `NO_CONSISTENTE`). Con la señal **correcta** el algoritmo **acierta**.
>
> El defecto fue detectado por verificación independiente durante la preparación de esta
> presentación, y está documentado en
> `09_AUDITORIA/CORRECCION_CADENA_PROBABILISTICA_R08.md`.

**Verificación reproducible:** `python scripts/ejemplo_numerico_r08.py` comprueba las seis
condiciones de coherencia y las declara todas `PASA`.

---

## 7. Trayectoria completa de la unidad

```
┌─────────────────────────────────────────────────────────────────────────┐
│ 15 REGISTROS DE ORIGEN  (10 circuitos de información)                   │
│   · catálogo · grupos · oferta · capacidad · programación                │
│   · asignación docente · espacios · requisitos · reglas · eventos        │
└───────────────────────────────┬─────────────────────────────────────────┘
                                │  R08-AGG-V1 (consolidación)
                                │  · ausentes permanecen ausentes
                                │  · 1 relación docente conservada
                                ▼
┌─────────────────────────────────────────────────────────────────────────┐
│ 1 UNIDAD ANALÍTICA                                                      │
│   2026-1S::ASIG_PRE_0000::G01                                           │
│   hash: 1e0bc72d7fcc3f878befe6a17fb09ecb77872a2b7b6641fa5c8dc70d76bbdfbf│
└───────────────────────────────┬─────────────────────────────────────────┘
                                │  Evidencias + guarda temporal
                                │  · 13 PREVIAS · 2 ausentes
                                │  · inscritos (POSTERIOR) EXCLUIDA
                                ▼
┌─────────────────────────────────────────────────────────────────────────┐
│ 5 JUECES ESPECIALIZADOS                                                 │
│   p_raw = (0,6594 · 0,7291 · 0,5542 · 0,7037 · 0,7569)                  │
└───────────────────────────────┬─────────────────────────────────────────┘
                                │  Combinación convexa  Σ(w_j × p_j)
                                │  w = (0,1781 · 0,0052 · 0,0000 · 0,3980 · 0,4186)
                                ▼
┌─────────────────────────────────────────────────────────────────────────┐
│ p_modelo = 0,71628                                                      │
└───────────────────────────────┬─────────────────────────────────────────┘
                                │  Calibración isotónica PAV
                                │  bloques ajustados SOLO en TRAIN
                                │  bloque [0,3500 · 0,7177], n = 1.685
                                ▼
┌─────────────────────────────────────────────────────────────────────────┐
│ p_calibrada = 0,27181                                                   │
└───────────────────────────────┬─────────────────────────────────────────┘
                                │  p_decision = p_calibrada
                                │  umbral = 0,4476  (seleccionado en TRAIN)
                                ▼
┌─────────────────────────────────────────────────────────────────────────┐
│ DECISIÓN: NO_CONSISTENTE                                                │
│ Gobernanza: DEVOLVER_PARA_AJUSTE   ·   banda HITL inoperante            │
└───────────────────────────────┬─────────────────────────────────────────┘
                                │  Comparación (evaluación, no insumo)
                                ▼
┌─────────────────────────────────────────────────────────────────────────┐
│ REFERENCIA INDEPENDIENTE: Y_ref = 0  (NO_CONSISTENTE)                   │
│ Origen: estados latentes del escenario. NO proviene de ningún juez.     │
│ → El algoritmo ACERTÓ en esta unidad.                                   │
└─────────────────────────────────────────────────────────────────────────┘
```

### 7.1 Salida completa entregada por el sistema

| Campo | Valor |
|---|---|
| `unidad_analisis_id` | `2026-1S::ASIG_PRE_0000::G01` |
| `y_ref_synthetic` | `0` (`NO_CONSISTENTE`) |
| `p_j1` … `p_j5` | 0,6594 · 0,7291 · 0,5542 · 0,7037 · 0,7569 |
| `w_j1` … `w_j5` | 0,1781 · 0,0052 · 0,0000 · 0,3980 · 0,4186 |
| `p_ensemble_raw` (`p_modelo`) | **0,71628** |
| `p_ensemble_calibrated` (`p_calibrada`) | **0,27181** |
| `decision_discernimiento` | `NO_CONSISTENTE` *(corregido)* |
| `estado_incertidumbre` | `ALTA` |
| `requiere_hitl` | `false` (banda inoperante) |
| `decision_hitl` | `DEVOLVER_PARA_AJUSTE` |
| `particion` | `TEST` |
| `etapa_alcanzada` | `10` |

**Trazabilidad del acierto:** referencia `NO_CONSISTENTE` · decisión `NO_CONSISTENTE` →
**coincide**. Con la señal cruda, el sistema habría fallado esta unidad.

---

## 8. Interpretación honesta de este ejemplo

### 8.1 Qué ilustra

1. **Una unidad analítica se construye**, no se hereda: 15 registros → 1 unidad.
2. **La procedencia se conserva** registro por registro.
3. **La ausencia permanece ausente** y no se convierte en cero.
4. **La evidencia posterior se excluye** del juicio.
5. **Cinco jueces con especialidades distintas** producen cinco probabilidades distintas.
6. **Los pesos se aprenden fuera del TEST** y se publican.
7. **La calibración corrige la sobreconfianza** (0,71628 → 0,27181).
8. **La decisión usa la probabilidad calibrada** y un umbral justificado.
9. **La referencia es independiente** y se usa para evaluar, no para construir.

### 8.2 Qué NO ilustra

1. **No es una evaluación humana.** La referencia es sintética.
2. **No es un resultado institucional.** La unidad pertenece al mundo experimental.
3. **No demuestra que el sistema comprenda el contenido.** Demuestra que aplica reglas y
   produce una probabilidad calibrada.
4. **Un acierto no es evidencia de validez.** Aquí el algoritmo acertó; eso no prueba nada
   sobre su rendimiento global, que se mide sobre 764 unidades del TEST.

### 8.3 El hallazgo que este ejemplo expone

Con `p_modelo = 0,71628` situado **por encima** del umbral 0,4476, y `p_calibrada = 0,27181`
situada **por debajo**, esta unidad **cambia de clase según qué señal se use para decidir**.

Esto demuestra por qué es indispensable que la cadena esté declarada de forma explícita y
coherente: **usar la señal cruda o la calibrada no es un detalle de implementación, es una
decisión metodológica con consecuencias medibles.** R08 declara la cadena completa y publica
ambas señales para que el lector pueda verificarlo.

---

## 9. Reproducción

```powershell
cd PLATAFORMA_VALIDACION_EXPERIMENTAL_TESIS
python scripts/ejemplo_numerico_r08.py
```

El script extrae esta unidad del dataset real de la ejecución, recalcula cada paso y verifica
que los valores coinciden con los publicados.

**Fuentes de datos:**

| Artefacto | Ruta |
|---|---|
| Resultados por unidad | `03_DATASETS/RESULTADOS_FINALES_R08.csv` |
| Registros de origen | `03_DATASETS/REGISTROS_ORIGEN_R08.csv` |
| Evidencias | `03_DATASETS/EVIDENCIAS_R08.csv` |
| Relaciones docente | `03_DATASETS/RELACIONES_UNIDAD_DOCENTE_R08.csv` |
| Decisiones simuladas | `03_DATASETS/DECISIONES_HUMANAS_SIMULADAS_R08.csv` |
| JSON canónico | `07_EXPORTACIONES/RESULTADOS_EXPERIMENTALES_SINTETICOS_R08.json` |
