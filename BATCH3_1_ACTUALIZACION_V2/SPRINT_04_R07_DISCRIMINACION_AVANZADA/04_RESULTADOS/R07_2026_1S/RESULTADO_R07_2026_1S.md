# RESULTADO_R07_2026_1S — R07 · Escenario A y B (2026-1S)

> **Estado:** `NO_VALIDADO_REFERENCIA_INDEPENDIENTE_PENDIENTE`
> **Etiqueta escenario A:** `SIMULACION_SOBRE_DATOS_INSTITUCIONALES_DERIVADOS`
> **Etiqueta escenario B:** `SIMULACION_SINTETICA_CONTROLADA`
> **Núcleo:** `R07-CORE-1.0.0` · **Semilla:** `20260707` · **Hash rúbrica:** `509e869e…9130`
> **JSON completo:** regenerable con `scripts/_generar_artefactos_r07.py`; hash canónico
> del resultado `63898cf7fabd69f04d494b54cc9de7ca020a671229635b163136dc855238a321`.

---

## 1. Escenario A — datos institucionales derivados

**Etiqueta obligatoria:** `SIMULACION_SOBRE_DATOS_INSTITUCIONALES_DERIVADOS`

### 1.1 Fuente y selección

| Aspecto | Valor |
|---|---|
| Fuente | `10_RefeConten\data 25-26\data 26\Oferta academica por 2026-1S.xlsx` |
| SHA-256 antes | `47d76e679735f7e3c2e0b7470a3ea5e1eb4a4b61600ed8490800f6268846e1b0` |
| SHA-256 después | `47d76e679735f7e3c2e0b7470a3ea5e1eb4a4b61600ed8490800f6268846e1b0` |
| Fuente modificada | **No** |
| Universo | 4.274 unidades · 31.944 filas |
| Seleccionadas | **100** (muestreo estratificado, semilla 20260707) |
| Columnas reales | 28 |
| Hash dataset derivado | `3a5a3659649e23c63cb16fb86341fbfbda3794f48d11f37712525131f0c92401` |

Estratos: `creditos=True|docente=True` 58 · `creditos=False|docente=False` 26 ·
`creditos=True|docente=False` 14 · `creditos=False|docente=True` 2.

### 1.2 Paso 1 — Unidad analítica

- **100 unidades**, 100 distintas, 0 duplicadas → `PASA`.
- 22 campos con varianza, **7 constantes excluidos** y declarados.
- 9 llaves contextuales compartidas por más de una unidad histórica: se conservan
  ambas y se declara la ambigüedad; **no se fusionan**.
- 100 unidades declaran ambigüedad de identidad (la fuente no informa plan, marca de
  compartida ni marca de combinada). **No se infiere ninguno.**

### 1.3 Paso 2 — Evidencias

- 900 evidencias: `AUSENTE` 206 · `POSITIVA` 600 · `POSTERIOR` 94.
- Por tipo: `PREVIA` 800 · `POSTERIOR` 100.
- **Advertencia:** la ausencia no equivale a evidencia negativa; `inscritos` y
  ocupación son POSTERIORES y **no se usan como predictores**.

### 1.4 Paso 3 — Trayectorias institucionales

| Aspecto | Valor |
|---|---|
| Trayectorias | 100 |
| Decisión de autoridad | `DEVUELVE_PARA_AJUSTE` 69 · `ESCALA_A_REVISION_HUMANA` 31 |
| Desacuerdos | 442 |
| Determinismo | **PASA** (3 repeticiones idénticas) |
| Umbral | **supuesto declarado**, no regla vigente |

La trayectoria es determinista dada la evidencia: **no interviene ningún sorteo**.
Es la corrección directa del defecto de R06, donde los 4 roles cambiaban de decisión
en 30/30 unidades al cambiar solo la semilla.

### 1.5 Paso 4 — Referencia independiente

| Aspecto | Valor |
|---|---|
| Versión rúbrica | `RUBRICA_R07_V2.0.0` |
| Hash rúbrica | `509e869ef69f771b01e9ef675b70ba705cc7d6c3e2593ada2990d104da399130` |
| Positivos / negativos | **58 / 42** |
| Indeterminados | 0 |
| Firma del oráculo | **PASA** (sin argumentos prohibidos) |
| Prueba contrafactual | **PASA** |
| Coincidencia con autoridad | **0,42** (42/100) |
| Pesos por constructo | C1 2,5 · C2 2,5 · **C3 0,0** |

**La referencia NO es función determinista de la decisión de autoridad.** En R06 la
coincidencia era 240/240 (1,0000 exacto); aquí es 0,42, y se publica precisamente
para demostrar que existe discrepancia.

**C3 = 0,0 es la corrección científica central.** El diseño previo proponía elevar el
peso del uso operativo a 1,5 para forzar coincidencia con la ocupación observada.
Eso está prohibido: redefiniría calidad institucional como popularidad.

### 1.6 Paso 5 — Cinco jueces

| Juez | Constructo | Valores distintos | Rango | r con referencia |
|---|---|---:|---|---:|
| J1 Estructura académica | C1 | 6 | 0,142–0,950 | **0,493** |
| J2 Cobertura docente | C1 | 21 | 0,147–0,608 | **0,723** |
| J3 Coherencia interna | C2 | 33 | 0,500–0,852 | **0,305** |
| J4 Completitud efectiva | C2 | **1** | 0,818–0,818 | −0,000 |
| J5 Integridad referencias | C2 | **1** | 0,818–0,818 | −0,000 |

- **Redundancia detectada:** J4–J5 correlacionan **1,00** (umbral 0,85).
- **Jueces sin información:** J4 y J5 (constantes, `distintos=1`).

En R06 la correlación juez–referencia estaba entre −0,058 y +0,083. Aquí J2 alcanza
0,723 y J1 0,493. **Dos de los cinco jueces siguen sin aportar señal** y se declaran.

### 1.7 Paso 6 — Viabilidad y particiones

| Aspecto | Valor |
|---|---|
| Estimable | **Sí** (58 positivos / 42 negativos) |
| Ancho IC95 aproximado del AUC | 0,230 |
| TRAIN / VALIDATION / TEST | 60 / 20 / 20 |
| Clases en TEST | 12 positivos / 8 negativos |
| Fuga entre particiones | **Ninguna** (`PASA`) |
| Huella de partición | `ac1100ecf2219f93…` |

Con la prevalencia de R06 (86,7 %) habrían quedado ~13 negativos. La corrección de la
referencia produjo un balance **58/42**, que sí permite estimación.

### 1.8 Paso 7 — Discriminador (selección solo en desarrollo)

| Estrategia | AUC medio (CV desarrollo) | Desv. | Complejidad |
|---|---:|---:|---:|
| **E1 Mejor juez individual** | **1,000** | 0,000 | 1 |
| E4 Modelo simple (1–2 características) | 1,000 | 0,000 | 2 |
| E2 Logística regularizada L2 | 0,976 | 0,037 | 4 |
| E3 Combinación ponderada | 0,938 | 0,048 | 3 |

- **Seleccionada:** `E1_MEJOR_JUEZ_INDIVIDUAL` por **menor complejidad** ante empate.
- Validación cruzada anidada: **0,971**.
- El conjunto ciego **no participó** en la selección.

### 1.9 Paso 8 — Evaluación

**Desarrollo:**

| Flujo | AUC | Brier | ECE | Brier constante |
|---|---:|---:|---:|---:|
| E1 Mejor juez | 1,000 | 0,0893 | 0,2297 | 0,2444 |
| Azar | 0,500 | 0,2500 | 0,0750 | 0,2444 |
| Predictor constante | 0,500 | 0,2444 | 0,0000 | 0,2444 |

**Conjunto reservado (TEST, una sola vez):**

| Flujo | AUC | Brier | n |
|---|---:|---:|---:|
| E1 Mejor juez | **1,000** | 0,0599 | 20 |
| Azar | 0,500 | 0,2500 | 20 |
| Predictor constante | 0,500 | 0,2400 | 20 |

**Acta del ciego:** consumido **una sola vez**, huella `daf40298935e2d3a`,
hash del modelo `f7fe02380e4175f6…`.

`recall@10 %`: 8 revisadas, 8 positivos capturados de 46 → recall 0,174,
**precision 1,000**.

### 1.10 Paso 9 — Incertidumbre

- Método: bootstrap **por filas**, IC percentil, **1.000 réplicas**, semilla 20260707.
- AUC puntual 1,000 · IC95 [1,000, 1,000] · error estándar 0,000.
- **Advertencia del motor:** los intervalos por filas son optimistas si existen
  grupos relacionados.
- **Recalculado agrupado por `id_asignatura`** (**73 grupos**): IC95 [1,000, 1,000].
  El intervalo **no mejora** porque está **saturado** por el AUC = 1,0, no porque la
  precisión sea alta.
- **Agrupación por docente: NO VERIFICABLE.** La fuente informa
  `n_docentes_distintos` (un conteo), nunca la identidad del docente. **No se fabricó**
  la estructura de agrupación.

*Discrepancia declarada: el JSON contiene `metodo_remuestreo="filas"` y a la vez
`unidad_remuestreo="unidad analitica (no fila)"`. Gana la primera, que es la etiqueta que
el motor estadístico escribe según lo que realmente ejecutó; la segunda es un rótulo fijo
del ejecutor.*

### 1.11 Paso 10 — Gobernanza HITL

| Estado | n |
|---|---:|
| `APOYAR_PUBLICACION` | 44 |
| `DEVOLVER_PARA_AJUSTE` | 47 |
| `REQUIERE_REVISION_HUMANA` | 9 |

- Tasa de escalamiento: **0,09**.
- **Sin autoridad institucional otorgada:** `PASA`.

---

## 2. Escenario B — benchmark sintético controlado

**Etiqueta obligatoria:** `SIMULACION_SINTETICA_CONTROLADA`

| Ruido | AUC (CV 5 pliegues) | Prevalencia | Objetivo ≥ 0,90 |
|---|---:|---:|---|
| 0,05 | **0,9986** | 0,4925 | Sí |
| 0,15 | **0,9860** | 0,4975 | Sí |
| 0,30 | **0,9659** | 0,5025 | Sí |

**Prueba de permutación (no fuga):** 100 permutaciones, AUC medio **0,496857**,
desviación de azar **0,003143** ≤ tolerancia 0,05 → **`PASA`**.

*Cifras corregidas por la reconciliación científica (véase
`09_AUDITORIA/RECONCILIACION_CIENTIFICA_R07.md`). El informe citaba 0,998 / 0,990 / 0,971
y 30 permutaciones con AUC 0,480, de una corrida anterior con `--n-permutaciones 30`. Las
cifras vigentes del JSON son **peores** y aun así se adoptan.*

Ruido monótono y prevalencia equilibrada, como exige el diseño. **Veredicto del
benchmark: `PASA`.**

---

## 3. ADVERTENCIA VINCULANTE — naturaleza tautológica del AUC institucional

**Ninguna cifra de esta sección puede presentarse como validación del algoritmo.**

El AUC = 1,000 del escenario A **no demuestra capacidad de anticipar una decisión
institucional**. Se midió la causa sobre el **universo completo (4.274 unidades)**:

| Comprobación | Resultado |
|---|---|
| Acuerdo de la regla `docentes>0` con la referencia | **0,9794** |
| Positivos por referencia / por la regla simple | 2.465 (57,7 %) / 2.553 (59,7 %) |
| Desacuerdos | 88, **todos** del tipo (referencia=0, regla=1) |
| AUC de `docentes>0` contra la referencia | 0,9674 (sobre un corte de 400) |

**La referencia es 97,94 % reproducible por una sola bandera.** El AUC alto mide la
capacidad de **reconstruir una regla determinista** construida sobre las mismas
evidencias que el modelo recibe. No mide calidad institucional independiente.

Nótese además que J2 (cobertura docente) es el juez seleccionado, y mide exactamente
`docentes`. El resultado es **esperable por construcción**, no un hallazgo empírico.

> **Nota de precisión.** Mediciones sobre cortes parciales del universo (400 unidades)
> dieron 0,9925. La cifra que se publica es la del universo completo, porque un corte por
> identificador ordenado **no es una muestra aleatoria**: agrupa por código de asignatura
> y plan.

---

## 4. Defecto crítico corregido durante la ejecución

La primera ejecución produjo una **referencia degenerada**: 100 positivos / 0
negativos, con la rúbrica aprobando 4.272 de 4.274 unidades (99,95 %).

**Causa medida.** La puntuación se calcula como `Σ(peso·valor) / peso_evaluable`. Una
dimensión no evaluable sale del denominador y **no cuenta como cero**, de modo que una
unidad con menos evidencia obtenía puntuación igual o mayor que una con incumplimiento
documentado. El umbral 0,60 no separaba nada.

**Corrección aplicada** (regla, no dato):

1. Umbral elevado a **0,75**.
2. Añadidas **dimensiones esenciales** (`estructura_academica`, `actividad_docente`):
   un incumplimiento **con evidencia presente** impide la coherencia con
   independencia del promedio. La **ausencia** de evidencia no activa esta regla:
   activa la indeterminación.

Efecto sobre el universo completo: 4.274 → **2.465 coherentes (57,7 %)** y
**1.806 no coherentes por dimensión esencial (42,3 %)**, más 3 no coherentes.

---

## 5. Hallazgo crítico de la auditoría adversarial (A-01)

La auditoría adversarial independiente detectó y **verifiqué** un defecto crítico:

- La dimensión `coherencia_capacidad_inscritos` (`RUB-C2-002`) consumía **`inscritos`**,
  que el propio adaptador marca como `tipo="POSTERIOR"`.
- El filtro `validar_constructos` comprobaba `constructo == "C3"` y **nunca** `tipo`;
  como `inscritos` iba etiquetada `C2`, atravesaba el filtro.
- La prueba contrafactual oficial era **ciega**: perturbaba un nombre fijo que la
  rúbrica no lee → pasaba por vacuidad.

**Resolución aplicada:**

1. `inscritos` **eliminada** de la rúbrica; sustituida por `sobrecupo` (PREVIA).
2. `validar_constructos` reindexado por **`tipo`** además de `constructo`.
3. Nueva verificación estructural `verificar_independencia_temporal_rubrica`, que
   perturba **cada evidencia requerida** y comprueba la intersección con las
   posteriores. Se verificó que **detecta** el defecto al reintroducirlo
   (`NO_CUMPLE_FUGA_TEMPORAL`, intersección `['inscritos']`) y que **pasa** con la
   rúbrica corregida.

---

## 6. Declaraciones prohibidas NO emitidas

`VALIDACION_HUMANA_REAL` · `VALIDACION_INSTITUCIONAL_REAL` ·
`INSTITUCIONALIZADO_VERIFICADO` · `GENERALIZACION_EMPIRICA_ENTRE_DOMINIOS` ·
`SUPERIORIDAD_DE_UN_FLUJO` · `R07_VALIDADO`

**Estado global:** `NO_VALIDADO_REFERENCIA_INDEPENDIENTE_PENDIENTE`

---

## 7. Separación de escenarios

`verificar_separacion_escenarios` → **`PASA`**.

Prohibido agregar las métricas de A y B, o presentar B como rendimiento sobre la
institución. El benchmark es un ejercicio de funcionamiento en condiciones
controladas, no un resultado empírico.
