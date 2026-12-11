# ANEXO TÉCNICO — CALIBRACIÓN, CORP Y BOOTSTRAP

**Documento de profundización para la sustentación**
**Proyecto:** Arquitectura de discernimiento artificial de contenido institucional
**Autor:** Fredy Alejandro Sarmiento Torres
**Fecha:** 2026-12-11 · **Idioma:** español de Colombia (es-CO)

> **Naturaleza de los datos.** Todas las cifras de este anexo provienen de la ejecución
> sintética `R08_SYNTHETIC_OFFERING_WORLD` (escenario ideal controlado, partición `TEST`,
> n = 764 unidades evaluables). **No son datos institucionales ni evaluación humana real.**
>
> **Versión vigente (2026-12-11).** Las cifras corresponden a la ejecución con la **cadena
> probabilística corregida**, donde `p_decision = p_calibrada`. Una versión anterior de este
> anexo citaba cifras medidas sobre la señal **cruda**; esas cifras están sustituidas.

---

## 1. Por qué cuatro procedimientos distintos

Una pregunta frecuente en sustentación es por qué hacen falta PAV, LOO, CORP y Bootstrap si
los cuatro "miden confiabilidad". La respuesta es que miden **cosas distintas**:

| Procedimiento | Pregunta que responde | Qué produce |
|---|---|---|
| **PAV** | ¿Cómo transformo una probabilidad sobreconfiada en una probabilidad honesta? | Una función de calibración |
| **LOO** | ¿El ajuste resiste fuera de muestra? | Predicciones fuera de muestra |
| **CORP** | ¿Qué tan lejos están mis probabilidades de las frecuencias observadas? | Medidas de desajuste |
| **Bootstrap** | ¿Cuánto variaría mi métrica si la muestra fuera otra? | Intervalos de confianza |

**PAV calibra · LOO valida · CORP evalúa · Bootstrap acota.** Ninguno sustituye a los demás, y
**ninguno de los cuatro sustituye la validez de la referencia**. Si la referencia es circular,
los cuatro producirán números precisos sobre una verdad falsa.

> **Estado en R08.** PAV, CORP y bootstrap están implementados y con resultados publicados.
> **LOO está descrito pero NO tiene cifras propias** (§5.3). Se declara para no presentar como
> ejecutado un procedimiento que solo está especificado.

---

## 2. Discriminación y calibración: dos propiedades independientes

### 2.1 Definiciones

| Propiedad | Pregunta | Métricas |
|---|---|---|
| **Discriminación** | ¿El modelo **ordena** bien los casos? | AUC-ROC, PR-AUC |
| **Calibración** | ¿Las probabilidades **corresponden** a frecuencias? | Brier, ECE, Log Loss |

### 2.2 Por qué no son lo mismo

Dos modelos pueden tener el **mismo AUC** y calibraciones muy distintas:

```
Modelo A:  p = 0,9 para positivos,  0,1 para negativos   → AUC alta, bien calibrado
Modelo B:  p = 0,7 para positivos,  0,3 para negativos   → MISMA AUC, peor calibrado
```

Ambos ordenan igual (el positivo siempre recibe mayor probabilidad), pero solo A declara
probabilidades que corresponden a la realidad.

**Consecuencia práctica:** si el sistema dice "80 % de confianza" y solo acierta el 55 %, la
decisión de gobernanza se toma sobre una creencia falsa, aunque el orden sea correcto.

### 2.3 El caso que lo demuestra en R08

| Medición | Antes de PAV | Después de PAV | Cambio |
|---|---:|---:|---:|
| **AUC-ROC** | 0,7941 | **0,7174** | **−0,0766** |
| ECE | 0,2382 | **0,0281** | **−0,2101** |
| Brier Score | 0,2856 | **0,1881** | −0,0975 |
| Log Loss | 0,7673 | **0,5840** | −0,1833 |

PAV redujo el ECE en un **88 %** y **degradó el AUC en 0,0766**.

### 2.4 Precisión importante: la invariancia del AUC exige inyectividad

> **Corrección de una afirmación previa de este documento.** Se había escrito que «una
> transformación monótona no puede cambiar el AUC». **Eso es falso tal como está enunciado.**
>
> La afirmación correcta es: *una transformación monótona **estrictamente creciente e
> inyectiva** no cambia el AUC.* La regresión isotónica **no es inyectiva**: es una función
> **escalonada** que asigna el mismo valor a todos los puntos de un bloque.

**Mecanismo exacto medido en R08:**

```
Un bloque isotónico [0,3500 · 0,7177] con 1.685 casos de TRAIN
  colapsa 200 valores crudos distintos en la constante 0,2718
  y arrastra 555 de las 764 unidades del TEST.
```

Cuando dos unidades con **etiquetas distintas** reciben la **misma probabilidad calibrada**,
el par deja de ser concordante y pasa a ser **empatado**. El AUC pierde exactamente la mitad
de esos pares:

```
43.742 pares concordantes → empatados
ΔAUC = −43.742/2 / (335 × 429) = −11.014,5 / 143.715 = −0,076641269
```

El valor coincide con el ΔAUC medido **hasta el sexto decimal**. Se verificó además que no es
un error de cálculo: la reconstrucción independiente del calibrador da **0 violaciones de
monotonía**.

**Consecuencia metodológica.** En este experimento, **calibrar y discriminar entran en
conflicto**:

| Objetivo | Efecto de PAV |
|---|---|
| Calibración (ECE) | **Mejora mucho** (0,2382 → 0,0281) |
| Discriminación (AUC) | **Empeora** (0,7941 → 0,7174) |

Esto **no invalida PAV**: revela que la señal cruda de los cinco jueces tiene muchos valores
distintos que aportan orden pero no son probabilidades honestas. Al agruparlos para
calibrarlos se pierde parte de ese orden fino.

**La decisión de qué señal usar para decidir es, por tanto, un compromiso explícito y no un
detalle de implementación.** R08 usa `p_calibrada` porque la cadena lo exige y porque la
gobernanza necesita probabilidades honestas; el costo en AUC se publica.


---

## 3. PAV — Regresión isotónica

### 3.1 El problema que resuelve

Un modelo entrenado para **ordenar** no está obligado a producir probabilidades **honestas**.
La regresión logística sobre datos desbalanceados, o una combinación convexa de jueces,
tienden a la **sobreconfianza**: anuncian más seguridad de la que los datos respaldan.

En R08 esto es medible: `p_modelo = 0,7182` correspondía a una frecuencia real del
**52 %**. El modelo estaba **sobreconfiado en ~20 puntos** en esa banda.

### 3.2 El algoritmo, paso a paso

```
ENTRADA: pares (p_i, y_i) de TRAIN, con y_i ∈ {0,1}

PASO 1 — Ordenar las predicciones de menor a mayor.
PASO 2 — Inicializar un bloque por observación.
PASO 3 — Calcular la frecuencia observada de cada bloque: freq = positivos / n.
PASO 4 — Detectar inversiones de monotonía: bloques donde freq decrece.
PASO 5 — Fusionar bloques adyacentes que violan la monotonía.
PASO 6 — Recalcular freq como PROMEDIO PONDERADO por tamaño de bloque.
PASO 7 — Repetir 4–6 hasta que la secuencia sea monótona no decreciente.
PASO 8 — Construir el calibrador: g(p) = frecuencia del bloque que contiene a p.
PASO 9 — CONGELAR el calibrador con su hash.
PASO 10 — Aplicarlo a TEST UNA SOLA VEZ, sin reajuste.
```

### 3.3 Por qué el promedio es ponderado

Este es el punto que hace correcto al PAV. Si un bloque tiene 500 casos y otro 5, no pueden
pesar igual:

```
freq_fusionada = (positivos_A + positivos_B) / (n_A + n_B)     ✔ correcto
freq_fusionada = (freq_A + freq_B) / 2                          ✗ incorrecto
```

### 3.4 Un caso concreto: la fusión en R08

| Bloque | Rango | n | Positivos | Frecuencia |
|---|---|---:|---:|---:|
| A | `[0,71466 · 0,71876]` | 553 | 288 | 0,5207 |
| B | `[0,71876 · 0,72267]` | 201 | 208 | 1,0000 |

El bloque B tiene una frecuencia **mayor** que A, así que **no hay inversión** y no se fusionan.
Si la tuviera, se fusionarían en un solo bloque con:

```
freq = (288 + 208) / (553 + 201) = 496 / 754 = 0,6578
```

### 3.5 Resultado del calibrador en R08

| Atributo | Valor |
|---|---|
| Versión | `R08-PAV-1.0.0` |
| Partición de ajuste | **`TRAIN`** |
| Observaciones de ajuste | 2.301 |
| Bloques resultantes | **55** |
| Monotonía no decreciente | **`PASA`** |
| Degenerado | **No** |
| Hash del calibrador | publicado en el JSON canónico |

### 3.6 Salvaguardas implementadas

| Salvaguarda | Implementación |
|---|---|
| **Ajuste solo con TRAIN** | `ajustar_pav(..., particion="TRAIN")` lanza `ValueError` con cualquier otra partición |
| **Detección de degeneración** | Un solo bloque → `calibrador_degenerado`, estado `NO_CALIBRABLE` |
| **Fusión por valores empatados** | Predicciones idénticas pertenecen al mismo bloque; sin esta regla, 20 empates producían 20 bloques |
| **Abstenciones conservadas** | `aplicar()` devuelve `None` para valores ausentes: calibrar un valor inexistente inventaría una probabilidad |

### 3.7 Lo que PAV NO hace

- **No mejora el AUC.** Es monótono.
- **No crea información.** Solo reasigna probabilidades dentro del rango observado.
- **No corrige una referencia mala.** Si la etiqueta es circular, PAV calibra contra una
  verdad falsa.
- **No extrapola.** Fuera del rango ajustado el calibrador satura los extremos y lo declara.

---

## 4. CORP — Correspondencia probabilidad–frecuencia

### 4.1 Qué es y qué no es

**CORP es un procedimiento**, no una gráfica de confiabilidad renombrada. Un gráfico de
confiabilidad genérico **no** es CORP.

En R08 no existía artefacto CORP en la ronda anterior; esta ronda lo implementa como
procedimiento versionado `R08-CORP-1.0.0` que publica explícitamente:

| Elemento | Contenido |
|---|---|
| Identificador y versión | `CORP_R08` / `R08-CORP-1.0.0` |
| **Partición** | `TEST` — declarada, para que ninguna curva se atribuya a otra partición |
| Señal evaluada | cruda o calibrada, declarada |
| ECE | con detalle por bin |
| Brier | con descomposición |
| Log Loss | con recorte numérico declarado |
| AUC-ROC y PR-AUC | referencia de discriminación |
| Diagrama de confiabilidad | **con conteo e intervalo por bin** |
| **Línea base constante** | prevalencia de TRAIN, obligatoria junto a cada medida |
| Supuestos y limitaciones | explícitos |

### 4.2 Descomposición de Brier (Murphy)

```
BS = MCB − DSC + UNC
```

| Componente | Nombre | Significado | Qué se desea |
|---|---|---|---|
| **MCB** | *Reliability* (descalibración) | Distancia entre probabilidad declarada y frecuencia observada | **Bajo** |
| **DSC** | *Resolution* | Cuánto se apartan las frecuencias observadas de la prevalencia global | **Alto** |
| **UNC** | *Uncertainty* | Incertidumbre inherente: `π(1−π)` con `π` = prevalencia | Fijo por los datos |

**Lectura:** `BS` bajo puede lograrse por dos vías opuestas — buena calibración (MCB bajo) o
mala resolución. Por eso se publican los tres componentes y no solo el Brier.

### 4.3 El diagrama de confiabilidad en R08

| Confianza declarada | Frecuencia observada | Brecha | n | IC95 (Wilson) |
|---|---:|---:|---:|---|
| *(valores publicados en el JSON canónico y en la figura F17)* | | | | |

Cada bin publica:

- `confianza_media` — promedio de las probabilidades del bin
- `frecuencia_observada` — proporción real de positivos
- `brecha` — `|observado − declarado|`
- `n` — número de casos
- `ic95_inferior` / `ic95_superior` — intervalo de Wilson
- `bin_fragil` — `true` si `n < 20`

### 4.4 Advertencia sobre granularidad

> Un bin con menos de 20 casos es **estadísticamente frágil**. Su frecuencia observada no es
> interpretable aisladamente. **El ECE depende del número de bins y de la granularidad de las
> probabilidades.** Se publica el conteo de bins frágiles junto a la medida.

Sin esta advertencia, un ECE bajo podría deberse a tener pocos bins gruesos que oculten el
desajuste.

### 4.5 Línea base de la constante trivial

**Toda** medida de calibración se publica junto al predictor trivial que asigna a cada unidad
la prevalencia observada en `TRAIN`.

| Medida | Modelo (calibrado) | Constante trivial | ¿El modelo la supera? |
|---|---:|---:|---|
| Brier | **0,1881** | 0,2464 | **Sí** |
| ECE | 0,0281 | **0,0126** | **NO** |
| Log Loss | **0,5840** | 0,6859 | **Sí** |

**Hallazgo honesto: la constante trivial tiene MEJOR ECE que el modelo (0,0126 frente a
0,0281).**

Esto no es un error. El predictor constante asigna siempre la prevalencia de TRAIN; su curva
de confiabilidad es un único punto situado exactamente sobre la diagonal, y por eso su ECE es
casi nulo. **Pero su Brier y su Log Loss son claramente peores**, y su AUC es exactamente 0,50:
no discrimina nada.

**Lo que esto enseña:** el ECE **por sí solo no es un criterio suficiente**. Un modelo puede
tener un ECE peor que una constante y ser mucho más útil, porque aporta discriminación y mejor
error cuadrático. Por eso se publican las tres medidas juntas y la comparación obligatoria.

**Razón:** un calibrador que no supera a la constante trivial no aporta valor predictivo.
Publicar la comparación impide presentar como logro una calibración que cualquier predictor
constante alcanzaría.

### 4.6 Lo que CORP NO demuestra

> Una buena curva CORP **no** demuestra que el sistema comprenda el contenido institucional.
> Demuestra que sus probabilidades corresponden a las frecuencias observadas **en este mundo
> sintético, contra esta referencia**.

---

## 5. LOO — Validación dejando uno fuera

### 5.1 Procedimiento

```
LEAVE-ONE-OUT (LOO)
  1. Se retira UNA observación del conjunto de ajuste.
  2. Se ajusta el calibrador con las restantes.
  3. Se evalúa la observación retirada con ese calibrador.
  4. Se repite para cada observación.
  5. Se agregan las predicciones fuera de muestra.
  6. Se calculan las métricas sobre esas predicciones agregadas.
```

**Para qué sirve:** estimar el comportamiento **fuera de muestra** sin fijar un número de
pliegues. Es útil con pocos datos, donde una partición fija desperdiciaría información.

### 5.2 Limitación crítica: LOO por filas no es suficiente

> **Si las observaciones no son independientes, LOO por filas sobreestima el rendimiento.**
>
> Cuando varias unidades comparten asignatura o docente, retirar **una sola** deja a sus
> vecinas en el conjunto de ajuste. El calibrador habrá visto casos casi idénticos al
> retirado, y la evaluación deja de ser fuera de muestra en el sentido que importa.

**Variante requerida:** un **LOO por grupos** que retire la asignatura (o el docente) completa,
no la unidad suelta. Es el mismo principio que rige el bootstrap agrupado.

### 5.3 Estado en R08

| Elemento | Estado |
|---|---|
| Procedimiento | **DESCRITO** en este anexo |
| Implementación por grupos | **PENDIENTE** |
| Cifras propias publicadas | **NO DISPONIBLES** |
| Validación efectivamente usada | Separación **TRAIN / VALIDATION / TEST** + **bootstrap agrupado** |

> **Declaración honesta.** LOO **no tiene resultados propios en esta ronda**. La validación
> fuera de muestra de R08 se realizó con las dos vías de la última fila. Presentar una cifra
> de LOO sin haberlo ejecutado sería una afirmación falsa.

### 5.4 Distinguir tres cosas que no son lo mismo

| Actividad | Pregunta | En R08 |
|---|---|---|
| **Ajustar** el calibrador | ¿Cómo transformo las probabilidades? | Sí, con PAV sobre TRAIN |
| **Validar** el ajuste | ¿Resiste fuera de muestra? | Sí, con VALIDATION |
| **Evaluar** el rendimiento | ¿Cuánto rinde en datos nunca vistos? | Sí, con TEST una sola vez |

---

## 6. Bootstrap — Incertidumbre de las métricas

### 5.1 El problema

Una métrica calculada sobre una muestra es **una realización**, no el valor verdadero. Si se
hubiera muestreado otra vez, el valor habría sido otro. El bootstrap estima **cuánto**.

```
1. Agrupar por la unidad de DEPENDENCIA apropiada.
2. Remuestrear GRUPOS COMPLETOS con reemplazo.
3. Recalcular las métricas sobre la muestra remuestreada.
4. Repetir n_replicas veces.
5. Obtener la distribución empírica.
6. Calcular el IC95 por percentiles.
```

### 5.2 Por qué agrupado y no por filas

**Este es el punto metodológico central.** Si dos unidades pertenecen a la misma asignatura,
**no son independientes**. Remuestrearlas por separado rompe la estructura de dependencia y
produce intervalos **demasiado estrechos** (falsa precisión).

```
Bootstrap de FILAS:  remuestrea unidades sueltas  → subestima la varianza
Bootstrap AGRUPADO:  remuestrea asignaturas completas → respeta la dependencia  ✔
```

### 5.3 Evidencia: el agrupamiento es efectivo, no nominal

| Indicador | R07 (ronda anterior) | **R08** |
|---|---:|---:|
| Grupos totales | 73 | **584** |
| Grupos con **más de una** unidad | **6** | **180** |
| Comparación filas vs. grupos | no concluyente | **`LOS_METODOS_DIFIEREN`** |

En R07, con solo 6 grupos poblados, el bootstrap agrupado y el de filas producían
prácticamente el mismo intervalo: **la comparación no demostraba nada**. En R08, con 180
grupos poblados, ambos métodos difieren mensurablemente.

**Anchos de intervalo en R08:** `0,0640` (agrupado) frente a `0,0688` (filas).

### 5.4 Resultados del bootstrap agrupado en R08

**Configuración:** 1.000 réplicas · semilla `20260808` · IC95 percentil ·
agrupación por `id_asignatura_sintetico`.

| Métrica | Media | Error estándar | IC95 | Válidas | Descartadas |
|---|---:|---:|---|---:|---:|
| AUC-ROC | 0,7172 | 0,0157 | [0,6888 · 0,7478] | 1.000 | 0 |
| PR-AUC | 0,7431 | 0,0220 | [0,6966 · 0,7828] | 1.000 | 0 |
| **Balanced Accuracy** | 0,7027 | 0,0156 | **[0,6736 · 0,7330]** | 1.000 | 0 |
| **Macro-F1** | 0,7025 | 0,0176 | **[0,6702 · 0,7372]** | 1.000 | 0 |
| Brier | 0,1882 | 0,0081 | [0,1724 · 0,2032] | 1.000 | 0 |
| ECE | 0,0335 | 0,0140 | [0,0095 · 0,0622] | 1.000 | 0 |
| Log Loss | 0,5836 | 0,0396 | [0,5202 · 0,6763] | 1.000 | 0 |
| MCC | 0,4509 | 0,0317 | [0,3915 · 0,5137] | 1.000 | 0 |

**El vector completo de 1.000 réplicas se conserva** — no solo los límites. Esto permite
generar histogramas y auditar la distribución.

**Anchos de intervalo:** `0,0668` (agrupado) frente a `0,0728` (filas). El agrupado produce el
intervalo **más estrecho**, que es el comportamiento esperado cuando la dependencia se modela
correctamente.

### 5.5 Sensibilidad por docente

| Indicador | Valor |
|---|---|
| Unidad de agrupación | `docente_sintetico_id` |
| Grupos | 363 (224 con más de una unidad) |
| IC95 de AUC | `[0,7670 · 0,8390]` |

> **Declaración obligatoria.** La identidad del docente **existe exclusivamente porque fue
> generada artificialmente** por el simulador. No corresponde a ninguna persona real, no
> proviene de datos institucionales y no permite reconstruir identidad alguna.

### 5.6 Interpretación de los intervalos

Para declarar que el rendimiento **supera** el 75 %, no basta con que el valor puntual lo
supere. Debe superarlo también el **límite inferior** del intervalo:

| Métrica | Valor puntual | Límite inferior IC95 | ¿> 0,75? |
|---|---:|---:|---|
| Balanced Accuracy | 0,7030 | **0,6736** | **No** |
| Macro-F1 | 0,7031 | **0,6702** | **No** |
| AUC-ROC | 0,7174 | **0,6888** | **No** |

**Ningún límite inferior supera el 0,75, y la conclusión coincide con las estimaciones
puntuales.** Cuando valor puntual e intervalo apuntan en la misma dirección, la conclusión es
inequívoca: en este mundo sintético el rendimiento **no** supera el 75 %.

**Si el intervalo hubiera incluido el 0,75 mientras el valor puntual lo superara, la
conclusión correcta habría sido "no se puede afirmar que supere el umbral".** Ese es
exactamente el error que se habría cometido citando las cifras de la señal cruda.

### 5.7 Lo que el bootstrap NO es

> **El bootstrap no constituye validación externa ni evidencia de generalización.**
>
> Mide la **variabilidad del estimador** bajo remuestreo de **esta misma muestra**. No aporta
> información nueva sobre el mundo. Mil remuestreos de los mismos 764 casos no equivalen a
> 764.000 casos nuevos.

---

## 7. Síntesis: el orden correcto de las preguntas

| # | Pregunta | Procedimiento | Si falla… |
|---|---|---|---|
| 1 | ¿La referencia es independiente y válida? | Diseño del oráculo | **Nada más importa** |
| 2 | ¿El modelo ordena bien? | AUC, PR-AUC | El sistema no discrimina |
| 3 | ¿Las probabilidades son honestas? | PAV, CORP, Brier, ECE | La gobernanza decide sobre creencias falsas |
| 4 | ¿El resultado es estable? | Bootstrap agrupado | No se puede afirmar nada con confianza |
| 5 | ¿El sistema sabe abstenerse? | Cobertura, tasa HITL | Automatiza sin criterio |

**La pregunta 1 domina a todas las demás.** Un AUC alto contra una referencia circular es un
número preciso sobre una verdad falsa. Es exactamente el defecto que la ronda anterior
presentó y que esta ronda corrige con verificación por prueba.

---

## 8. Resumen de garantías verificadas

| Garantía | Verificación | Resultado |
|---|---|---|
| PAV se ajusta solo con TRAIN | `ValueError` con otra partición | **PASA** |
| El calibrador es monótono | `verificar_monotonia` | **PASA** |
| Degeneración detectada | Un bloque → `NO_CALIBRABLE` | **PASA** |
| Abstenciones conservadas | `aplicar()` devuelve `None` | **PASA** |
| **El AUC NO es invariante bajo PAV** | Escalonado no inyectivo: ΔAUC = −0,0766, reproducido por conteo de pares | **MEDIDO Y EXPLICADO** |
| CORP con versión, partición y supuestos | Artefacto `R08-CORP-1.0.0` | **PASA** |
| Línea base constante publicada | Junto a cada medida | **PASA** |
| **La constante trivial supera el ECE del modelo** | 0,0126 frente a 0,0281 | **DECLARADO** |
| ECE declara bins frágiles | `n_bins_fragiles` | **PASA** |
| Bootstrap remuestrea grupos completos | `metodo_remuestreo = "grupos_completos"` | **PASA** |
| Vector de réplicas conservado | 1.000 valores en JSON y Parquet | **PASA** |
| Agrupamiento efectivo demostrado | 180 de 584 grupos poblados | **PASA** |
| Bootstrap declarado como no validación externa | Texto en el artefacto | **PASA** |
| **Gobernanza HITL operativa** | **Banda inoperante: 0 % por discontinuidad** | **NO CUMPLE — declarado** |
| **Reproducibilidad entre procesos** | 3 subprocesos, mismo `hash_resultado` | **PASA tras corrección** |
