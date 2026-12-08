# Protocolo PAV y CORP — calibración y evaluación de probabilidades

**Propósito.** Definir cómo se calibra una probabilidad con regresión isotónica (PAV) y cómo se
evalúa su calidad con CORP, sin confundir discriminación, clasificación y calibración.

**Regla central.** Discriminación, clasificación y calibración son **propiedades distintas**. No se
confunden ni se comparan entre sí sin declararlo.

---

## 1. Cadena probabilística

```
p_raw → p_modelo → p_calibrada → p_decision
```

**Invariantes:**

1. **Ninguna probabilidad sobrescribe a otra.** Cada paso conserva su procedencia.
2. Un recálculo se **añade** como nuevo paso; el valor anterior se conserva.
3. Se puede distinguir **cuál se usó para decidir**.
4. PAV se ajusta **exclusivamente con TRAIN**.
5. El umbral se deriva **exclusivamente con VALIDATION**.
6. TEST se usa para evaluación; **TEST_CIEGO permanece reservado**.
7. La discriminación se mide sobre la **señal cruda**.

---

## 2. Particiones

| Partición | Uso permitido |
|---|---|
| **TRAIN** | Ajuste del calibrador y del modelo |
| **VALIDATION** | Derivación del umbral y selección de configuración |
| **TEST** | Evaluación del resultado |
| **TEST_CIEGO** | Confirmación final; **reservado** hasta la decisión |

**Prohibiciones:**

- Ajustar el calibrador con VALIDATION, TEST o TEST_CIEGO.
- Reajustar el calibrador al aplicarlo.
- Consultar TEST_CIEGO para decidir cómo mejorar.
- Cambiar umbrales después de observar TEST.
- Presentar la curva de una partición bajo la etiqueta de otra.

---

## 3. PAV — Pool Adjacent Violators

### 3.1 Procedimiento

1. Ordenar las observaciones de **TRAIN** por probabilidad estimada.
2. Aplicar PAV para obtener una función **monótona no decreciente**.
3. Registrar los **bloques isotónicos** resultantes.
4. **Aplicar** el calibrador a las demás particiones **sin reajustar**.

### 3.2 Qué comprobar y registrar

| Comprobación | Registro |
|---|---|
| Entrenamiento exclusivo en TRAIN | `particion_de_ajuste` |
| Monotonía no decreciente | `monotonia_verificada` + inversiones si las hay |
| Número de bloques | `n_bloques` |
| Casos por bloque | `observaciones_por_bloque` |
| Positivos y negativos por bloque | `positivos_por_bloque`, `negativos_por_bloque` |
| Degeneración | `calibrador_degenerado` |
| Estabilidad | `estabilidad` + réplicas + semilla |
| Reproducibilidad | `version`, `semilla`, `parametros` |
| Evaluación fuera de muestra | métricas por partición |

### 3.3 Degeneración del calibrador

Se declara degenerado cuando:

- La escalera **colapsa a una constante** (un único bloque).
- Se producen **bloques isotónicos insuficientes**.
- Se comprime el rango probabilístico hasta hacer inalcanzables los umbrales.

**Comportamiento obligatorio:** declarar `calibrador_degenerado = true` y estado `NO_CALIBRABLE`, y
**publicar la discriminación medida sobre la señal cruda**, no sobre la constante.

> **Lección medida:** un AUC de **0,5000** exacto se publicó como «resultado negativo genuino» cuando
> era el **colapso del PAV**; la señal cruda daba **0,364716**.

### 3.4 Lo que PAV no preserva

La escalera isotónica es monótona pero **no preserva el AUC** ni el orden estricto entre valores
próximos.

| Métrica | Señal sobre la que se mide |
|---|---|
| ECE, Brier, LogLoss (calibración) | Escalera calibrada |
| **AUC, PR-AUC (discriminación)** | **Señal cruda** |

Medir la discriminación sobre la escalera y compararla con la de la señal cruda es un error de
asociación de métricas.

---

## 4. CORP — evaluación de calibración

### 4.1 Qué evalúa

CORP evalúa la **correspondencia entre probabilidades y frecuencias observadas**.

| Métrica | Propiedad |
|---|---|
| ECE | Calibración (error esperado de calibración) |
| Brier Score | Calibración + discriminación combinadas |
| LogLoss | Calibración + discriminación combinadas |
| AUC | **Discriminación** |
| PR-AUC | **Discriminación** con clases desbalanceadas |
| Descomposición de Brier | Fiabilidad, resolución, incertidumbre |
| Resolución | Capacidad de separar |
| Incertidumbre | Variabilidad base de las etiquetas |
| Diagramas de confiabilidad | Correspondencia visual por banda |
| Intervalos y variabilidad | Precisión de la estimación |

### 4.2 Línea base de la constante trivial

**Toda medida de calibración se publica junto a la de un predictor constante** que usa la
**prevalencia de TRAIN**, y se declara explícitamente **si el calibrador la supera**.

Se publica el **Brier Skill Score** frente a esa base.

> **Lección medida:** un ECE calibrado de **0,0175** no acreditaba calibración porque la constante
> trivial obtenía **0,0082**, menos de la mitad. Publicar un ECE sin la línea base constante es un
> defecto.

Si el calibrador **no supera** la constante: se declara que no la supera y **no se presenta la
medida como evidencia de calibración lograda**.

### 4.3 Correspondencia figura ↔ datos

Cada diagrama de confiabilidad se construye con los datos de **su propia partición y evento**, y su
total **coincide con el total declarado** de la partición.

Una curva cuyos datos no corresponden a la partición que declara **no se publica**, y se declara el
motivo con las cifras que la contradicen.

### 4.4 Granularidad de la señal

Se declara **cuántos valores distintos** tiene la señal de entrada. Con pocos valores distintos:

- Las medidas de calibración quedan **condicionadas por esa granularidad**.
- No se usa la palabra «probabilidad» sin esa salvedad.

> **Lección medida:** se llamó «probabilidad» a una señal de **3 valores discretos**.

### 4.5 Métricas no calculables

Una métrica que no puede calcularse se declara **no calculable con su motivo**. **No se publica un
cero en su lugar.**

### 4.6 Métricas aparentemente perfectas

Toda métrica aparentemente perfecta (AUC 1,0000, Brier 0,000000, LogLoss 0,000000) se somete a
comprobación de degeneración antes de publicarse. Causas típicas:

- Banco **decidible por construcción**.
- Predicción de una sola clase (sensibilidad nula).
- Colapso del calibrador.
- Fuga entre particiones.

---

## 5. Intervalos y remuestreo

Toda métrica se acompaña de **intervalo de confianza** y **medida de variabilidad**, declarando el
**método** empleado.

Con estructura de grupos: se remuestrea **por grupos**, no por filas, y se declara la unidad de
remuestreo y el **número de grupos independientes**.

Ver `PROTOCOLO_BOOTSTRAP.md`.

**El remuestreo no constituye validación externa** y no se presenta como evidencia de
generalización.

---

## 6. Estabilidad y trazabilidad del calibrador

| Elemento | Registro |
|---|---|
| Versión | `version` |
| Semilla | `semilla` |
| Parámetros | `parametros` |
| Réplicas | `n_replicas` |
| Estructura de bloques | `bloques` |
| Invariancia | `estructura_invariante` |
| Reproducibilidad | Elementos que **no** pueden reproducirse, declarados |

Un auditor con la versión, la semilla y los parámetros debe poder **reajustar** el calibrador y
obtener la misma estructura.

---

## 7. Checklist

- [ ] La cadena conserva `p_raw`, `p_modelo`, `p_calibrada`, `p_decision` sin sobrescribir.
- [ ] PAV se ajustó **solo con TRAIN** y se aplicó **sin reajuste**.
- [ ] Se registraron bloques, observaciones y positivos/negativos por bloque.
- [ ] La monotonía se verificó y las inversiones se reportaron.
- [ ] Se declaró `calibrador_degenerado` si corresponde.
- [ ] El AUC se midió sobre la **señal cruda**.
- [ ] Cada medida de calibración tiene su **línea base constante** y la declaración de superación.
- [ ] Se publicó el Brier Skill Score.
- [ ] Cada figura corresponde a **su** partición y su total coincide.
- [ ] Se declaró `n_valores_distintos`.
- [ ] Las métricas no calculables se declararon como tales, sin ceros sustitutos.
- [ ] Los intervalos declaran método, unidad de remuestreo y réplicas.
- [ ] TEST_CIEGO permanece reservado.
- [ ] Ningún umbral cambió tras observar TEST.

**Fin del documento.**
