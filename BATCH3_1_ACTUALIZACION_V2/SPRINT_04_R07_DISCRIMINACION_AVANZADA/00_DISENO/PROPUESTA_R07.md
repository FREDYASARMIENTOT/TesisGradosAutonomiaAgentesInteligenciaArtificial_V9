# PROPUESTA R07 — Discriminación avanzada

**Sprint:** `SPRINT_04_R07_DISCRIMINACION_AVANZADA`
**Ronda:** `R07` · **Ronda anterior:** `R06` / `R06A`
**Fecha:** 2026-12-10 · **Idioma:** español de Colombia (es-CO)
**Estado:** `R07_DISENO_PROPUESTO_PENDIENTE_APROBACION`

---

## 1. Problema que R07 corrige

La auditoría de R06 sobre sus artefactos originales demuestra que su referencia
**no dependía de la evidencia**:

| Medición | Valor |
|---|---|
| Correlación de cada juez con `Y_ref_simulada` | entre **−0,058 y +0,083** |
| Unidades cuya decisión cambia al cambiar solo la semilla | **30/30 en los cuatro roles** |
| AUC de una combinación ajustada en TRAIN+VALIDATION, medida en TEST | **0,4625 / 0,3650** (peor que el azar) |
| AUC de la decisión de autoridad contra la referencia | **1,0000 exacto** |

**El AUC ≈ 0,53 de R06 no es un fallo de modelado: es la consecuencia matemática
de evaluar predictores contra una etiqueta aleatoria.**

R07 no puede resolverse ajustando pesos ni umbrales. Exige rediseñar la
referencia y los jueces.

---

## 2. Objetivo

> Construir un discriminador con **capacidad real y demostrable** de separar casos
> positivos y negativos **dentro del escenario que se simula**, sin sacrificar la
> independencia de la referencia, la integridad de los datos ni la evaluación
> reservada.

**Objetivo aspiracional:** AUC ≥ 0,90 en el **benchmark sintético controlado**.

**Advertencia vinculante** (del estudio de viabilidad y de la verificación de
honestidad, ambos ejecutados sobre los datos reales):

Sobre datos institucionales, un AUC ≥ 0,90 es alcanzable pero **tautológico**:
`creditos` sola da AUC 0,9229 contra una rúbrica candidata, y una regla de dos
banderas alcanza un acuerdo de 0,8723. Ese número mediría la capacidad de
reconstruir una regla de umbral, **no** de predecir un resultado institucional.

Además se midió una relación **inversa** con el uso real: las unidades con
ocupación por encima de la mediana tienen prevalencia de rúbrica **0,533**, frente
a **0,963** en las de ocupación baja. La rúbrica candidata aprueba menos las
unidades que los estudiantes más usan.

**Por tanto R07 se compromete a lo siguiente:**

1. Reportar los dos escenarios **por separado**, sin agregarlos.
2. **No** presentar el AUC institucional como validación del algoritmo.
3. **Corregir la rúbrica** para que no contradiga el uso observado, y declarar si
   no es posible.
4. Alcanzar AUC ≥ 0,90 **solo** donde la señal es controlada y conocida.

---

## 3. Los dos escenarios

### Escenario A — Datos institucionales derivados

| Aspecto | Definición |
|---|---|
| Fuente | `10_RefeConten/data 25-26/data 26/Oferta academica por {2026-1S,2026-1E}.xlsx` |
| Unidades | Universo real (4.274 y 2.123); muestra objetivo **100** |
| Transformaciones | Solo derivadas documentadas; la fuente **no se altera** |
| Referencia | `Y_ref_R07` del oráculo determinista |
| Etiqueta de resultados | `SIMULACION_SOBRE_DATOS_INSTITUCIONALES_DERIVADOS` |
| Qué mide | Capacidad de reconstruir la rúbrica sobre evidencia real |
| Qué **no** mide | Rendimiento institucional ni calidad de la oferta |

Dataset derivado con: identificador, versión, linaje, hash, transformaciones,
semilla, reglas y fecha.

### Escenario B — Benchmark sintético controlado

| Aspecto | Definición |
|---|---|
| Regla generadora | **Independiente y conocida**, definida antes de ejecutar los jueces |
| Características | Observables, con señal suficiente y ruido configurable |
| Desacuerdos | Plausibles, generados por reglas declaradas |
| Referencia | Derivada de la regla generadora, **nunca** de predicciones |
| Etiqueta de resultados | `SIMULACION_SINTETICA_CONTROLADA` |
| Qué mide | Capacidad del discriminador en condiciones ideales |
| Qué **no** mide | Rendimiento sobre la Universidad |

**Verificación obligatoria de no fuga:** se demuestra que ninguna característica
predictora es función de la etiqueta ni de las predicciones. Se comprueba por:
(a) inspección de la regla generadora, (b) prueba de que un modelo entrenado con
etiquetas permutadas obtiene AUC ≈ 0,5.

---

## 4. El oráculo independiente

Módulo separado: `ORACULO_REFERENCIA_R07`.

### Contrato

**Recibe:** evidencias de origen y características derivadas autorizadas.
**No recibe:** probabilidades de jueces, predicciones del combinado, salidas de
H-SIM/A-IA/H+A, ni la decisión de autoridad como determinante único.
**Produce:** `Y_ref_R07` con categoría original, incertidumbre, reglas aplicadas y
evidencias que la originan.

### Rúbrica (versión 1, corregida)

La rúbrica de la verificación de honestidad resultó **contradictoria con el uso
observado**. R07 la corrige así:

| Dimensión | Peso | Fundamento | Corrección respecto de la candidata |
|---|---:|---|---|
| Estructura académica declarada | 1,0 | `creditos > 0` | Se conserva |
| Actividad docente declarada | 1,0 | `n_docentes > 0` | Se conserva |
| Capacidad declarada y coherente | 0,5 | `capacidad > 0` | Peso reducido |
| Sin contradicción verificable | 1,0 | `sobrecupo = falso` | Se conserva |
| **Uso operativo observado** | **1,5** | `ocupacion` en banda razonable | **Peso elevado y relación corregida** |
| Completitud de campos con varianza | 0,5 | Solo campos no constantes | **Se excluyen los constantes** |
| Coherencia capacidad/inscritos | 0,5 | `inscritos ≤ capacidad` | **Nueva dimensión** |

**Regla de decisión:** `Y_ref_R07 = 1` si la puntuación normalizada ≥ umbral
declarado y versionado.

**Compromiso de honestidad:** si tras la corrección la rúbrica sigue
contradiciendo el uso observado, se **declara** y no se presenta como criterio de
calidad institucional.

### Prueba de independencia (obligatoria, antes de comparar)

1. Permutar las etiquetas y comprobar que los modelos caen a AUC ≈ 0,5.
2. Comprobar que `Y_ref_R07` **no** es función determinista de la decisión de
   autoridad: debe existir al menos un caso donde difieran, y se publica la tasa
   de discrepancia.
3. Comprobar que la correlación entre `Y_ref_R07` y la decisión de autoridad es
   **menor que 1,0** y se declara su valor.
4. Reconstruir la referencia sin acceso a ningún flujo y verificar coincidencia.

**Si la referencia no es independiente, se detiene el experimento.**

---

## 5. Tamaño muestral y protocolo de evaluación

| Aspecto | Definición |
|---|---|
| N objetivo | **100 unidades analíticas** |
| Unidad | `(Periodo, Id. Asignatura, Grupo)` |
| Selección | Estratificada, semilla fija, reproducible |
| Distribución entre periodos | Se documenta; sin comparaciones por periodo sin respaldo |
| Si hay menos de 100 válidas | Se usan las disponibles y se declara el tamaño real |
| Protocolo | **Validación cruzada anidada** (5×3) sobre datos de desarrollo |
| Ciego final | Se reserva si el balance de clases lo permite; si no, se declara |
| Selección de modelo | **Solo** con datos de desarrollo |
| Evaluación final | **Una sola vez**, con el modelo congelado |

**Verificación previa:** con N=100 y una prevalencia estimada del 70 %, se
comprueba que AUC, PR-AUC, PAV, CORP y bootstrap son estimables con utilidad
estadística. Si la distribución de clases impide una evaluación estable, se
propone un diseño alternativo **antes** de ejecutar y se declara la limitación.

---

## 6. Arquitectura del discriminador

```
Evidencias de origen (PREVIA / POSTERIOR / AUSENTE / INFERIDA)
        │
        ├──► Filtro de varianza: se descartan las constantes
        │
        ▼
Características derivadas (solo TRAIN para ajustar transformaciones)
        │
        ├──► Jueces rediseñados J1..J5 (cada uno mide una dimensión de la rúbrica)
        │
        ▼
Combinación: se comparan al menos cuatro estrategias
        │
        ├── Mejor juez individual
        ├── Regresión logística regularizada
        ├── Combinación ponderada con pesos ajustados en desarrollo
        └── Modelo simple (una o dos características)
        │
        ▼
Selección con TRAIN+VALIDATION (nunca TEST)
        │
        ▼
Calibración PAV (ajuste solo en TRAIN) + CORP + Bootstrap
        │
        ▼
Congelar → evaluar UNA vez el ciego reservado
```

**Regla:** cada modificación debe tener hipótesis, fundamento y prueba. No se
introducen modelos complejos por sofisticación.

---

## 7. Las diez etapas

| # | Etapa | Producto | Verificación |
|---|---|---|---|
| 1 | Unidad analítica | `PASO_01_*.json` | Granularidad, exclusiones, distribución |
| 2 | Evidencias | `PASO_02_*.json` | Seis tipos distinguidos |
| 3 | Trayectorias institucionales | `PASO_03_*.json` | Roles, desacuerdos, reglas, trazabilidad |
| 4 | Referencia independiente | `PASO_04_*.json` | Prueba de independencia superada |
| 5 | Cinco jueces | `PASO_05_*.json` | Varianza, correlación, redundancia, aporte |
| 6 | Particiones y protocolo | `PASO_06_*.json` | Sin fuga; ciego reservado |
| 7 | Discriminador | `PASO_07_*.json` | Selección solo con desarrollo |
| 8 | Calibración y evaluación | `PASO_08_*.json` | PAV, CORP, métricas; discriminación separada de calibración |
| 9 | Incertidumbre y bootstrap | `PASO_09_*.json` | Unidad analítica respetada |
| 10 | Iteración y selección | `PASO_10_*.json` | Ciego evaluado una sola vez |

---

## 8. Iteraciones

| Iteración | Hipótesis | Cambio | Condición de rechazo |
|---|---|---|---|
| **0 — Línea base** | El diseño inicial mide el punto de partida | Ninguno | — |
| **1 — Estructural** | Los jueces alineados con la rúbrica discriminan más que los de suficiencia formal | Rediseño de J1..J5 y filtrado de constantes | Si el AUC del mejor juez no sube de 0,70, se rechaza |
| **2 — Metodológica** | Una combinación ajustada supera al mejor juez individual | Modelo ajustado en desarrollo | Si no supera al mejor juez, se rechaza y se conserva el simple |
| **3 — Refinamiento** | Solo si las anteriores mejoran de forma reproducible | Calibración y umbral | Si la mejora no se replica en el ciego, se rechaza |

**Máximo tres iteraciones de mejora** (0 a 3). Cada una produce: hipótesis,
cambios, justificación, versión, métricas de desarrollo, comparación, pruebas,
auditoría y decisión (`ACEPTADA` / `RECHAZADA` / `NO_CONCLUYENTE`).

Se conservan **todas** las versiones, incluidas las desfavorables.

---

## 9. Métricas

### Discriminación
ROC-AUC · PR-AUC · prevalencia · balanced accuracy · precision · recall · F1 ·
MCC · matriz de confusión · curvas ROC y PR.

### Calibración
Brier · ECE · Log Loss · antes y después de PAV · descomposición CORP ·
resolución · confiabilidad · **línea base constante**.

### Incertidumbre
Bootstrap agrupado · IC 95 % · diferencias entre modelos · sensibilidad a la
semilla · sensibilidad a la composición de la muestra.

**Referencias obligatorias en toda tabla:** azar (AUC 0,50) · predictor constante ·
prevalencia · mejor juez individual · combinación · algoritmo mejorado.

Una métrica no aplicable **se explica**; **nunca** se sustituye por cero.

---

## 10. Auditoría adversarial

Agente **distinto** del constructor, por iteración, sobre **hash congelado**.

Ataques obligatorios: fuga de información · dependencia predictores–referencia ·
circularidad · sesgo de selección · sobreajuste · variables constantes ·
redundancia · saturación · AUC artificialmente alto · ajuste de etiquetas · ajuste
de umbrales sobre TEST · errores de ponderación · reproducibilidad · CORP ·
bootstrap · comparaciones injustas · alteración de fuentes.

**Una refutación crítica bloquea la promoción de esa iteración.**

---

## 11. Riesgos

| # | Riesgo | Control |
|---|---|---|
| 1 | Presentar un AUC alto institucional como validación | Etiquetado separado; `creditos` sola ya da 0,92 → se declara tautológico |
| 2 | Circularidad de la nueva referencia | Prueba de independencia antes de comparar; el experimento se detiene si falla |
| 3 | Fuga en el benchmark | Permutación de etiquetas → AUC ≈ 0,5 |
| 4 | N=100 insuficiente | Estudio previo de estimabilidad; CV anidada; se declara |
| 5 | Alta prevalencia | Línea base constante y balanced accuracy junto al AUC |
| 6 | Sobreajuste por iteraciones | Tres iteraciones máximo; selección en desarrollo |
| 7 | Rúbrica que contradice el uso | Se verifica y se declara la relación inversa medida |
| 8 | Optimizar el número en lugar del método | Condiciones de rechazo declaradas **antes** de ejecutar |

---

## 12. Criterios de aceptación

Detalle en `CRITERIOS_ACEPTACION_R07.md`. Los esenciales:

1. La referencia se demuestra independiente de **todos** los flujos.
2. El benchmark demuestra no fuga por permutación.
3. Los dos escenarios se reportan **separados**.
4. El ciego se evalúa **una sola vez**.
5. Cada iteración tiene hipótesis y condición de rechazo declaradas.
6. Las versiones rechazadas se conservan y se publican.
7. Toda métrica no aplicable se explica.
8. R07 **no** declara validación humana ni institucional.

---

## 13. Estado

`R07_DISENO_PROPUESTO_PENDIENTE_APROBACION`

**No se ejecuta el experimento** hasta recibir la instrucción explícita:
`AUTORIZO EJECUTAR R07`.
