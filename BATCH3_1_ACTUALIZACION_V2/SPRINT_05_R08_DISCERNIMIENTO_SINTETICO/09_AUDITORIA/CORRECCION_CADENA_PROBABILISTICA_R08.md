# CORRECCIÓN DE LA CADENA PROBABILÍSTICA R08

**Sprint:** `SPRINT_05_R08_DISCERNIMIENTO_SINTETICO`
**Fecha:** 2026-12-11
**Alcance:** `engines/r08/` y `scripts/` de R08. **R01–R07 no se modificaron.**
**Veredicto del objetivo:** pasó de `R08_OBJETIVO_75_ALCANZADO_EN_TEST_SINTETICO` a
**`R08_OBJETIVO_75_NO_ALCANZADO`**.

---

## 1. Resumen ejecutivo

La cadena declarada por la especificación era `p_raw → p_modelo → p_calibrada → p_decision`.
La cadena **ejecutada** era `p_raw → p_modelo → p_calibrada` **y luego decidía sobre `p_modelo`**:
el calibrador se calculaba, se publicaba y **no participaba en la decisión**.

El defecto no era cosmético. El umbral se seleccionaba sobre la señal **cruda** y se aplicaba a
esa misma señal, de modo que:

1. `p_decision` era la probabilidad **cruda**, no la calibrada;
2. el informe publicaba como resultado principal el rendimiento de la señal **cruda**;
3. el umbral vivía en la escala comprimida de la combinación convexa `[0,52 · 0,75]`, mientras el
   calibrador producía una escala completamente distinta (`[0,09 · 1,00]`).

Al corregirlo y decidir sobre `p_calibrada`, **el objetivo del 75 % deja de alcanzarse** en el
escenario ideal: Balanced Accuracy `0,7030`, Macro-F1 `0,7031`, AUC-ROC `0,7174`. Se reporta sin
ajustar nada para recuperarlo.

---

## 2. El defecto: cómo se detectó

### 2.1 Comando de reproducción

```powershell
cd PLATAFORMA_VALIDACION_EXPERIMENTAL_TESIS
python -c "import sys; sys.path.insert(0,'.'); from engines.r08.pipeline import ejecutar_pipeline_r08; r=ejecutar_pipeline_r08(escenario='A_IDEAL_CONTROLADO',semilla=20261208,n_unidades_por_periodo=400,n_replicas_bootstrap=50,conservar_vector_bootstrap=False); rows=r.tablas['tabla_resultados']; te=[x for x in rows if x['particion']=='TEST' and x['es_evaluable_binario']]; raw=[x['p_ensemble_raw'] for x in te]; cal=[x['p_ensemble_calibrated'] for x in te]; print('raw min=%.4f max=%.4f' % (min(raw),max(raw))); print('cal min=%.4f max=%.4f' % (min(cal),max(cal)))"
```

### 2.2 Salida real (antes de la corrección)

```
raw min=0.5111 max=0.7561
cal min=0.0909 max=1.0000
```

**Dos escalas distintas.** El umbral se seleccionaba sobre `p_raw` pero el calibrador producía otra
escala. Ésa es la inconsistencia metodológica: la cadena declarada y la cadena ejecutada no
coincidían.

### 2.3 Punto exacto donde se rompía la cadena

En `engines/r08/pipeline.py` (versión `R08-PIPELINE-1.0.0`):

| Línea | Código | Problema |
|---|---|---|
| 346 | `umbral_decision = seleccionar_umbral_decision(y_desarrollo, [p_ensemble_todas[…]])` | El umbral se selecciona sobre la señal **cruda** |
| 493 | `metricas_test = evaluar_completo(y_test, p_test, umbral=…)` | Las métricas principales se calculan sobre la señal **cruda** |
| 851 | `fila["decision_discernimiento"] = _decision_desde_probabilidad(p_raw, umbral)` | La decisión por unidad se toma sobre `p_raw` |
| 552 | `_evaluar_objetivo(metricas_test, …)` | El veredicto del 75 % se emite sobre la señal **cruda** |

`p_test_calibrado` se calculaba (línea 397) y se usaba **solo** para métricas secundarias de
calibración. El calibrador PAV era, en la práctica, **decorativo**.

---

## 3. Decisión tomada y justificación

Se eligió la **Opción 1**, que es la que exige la especificación:

> `p_decision = p_calibrada`. El umbral se selecciona sobre `p_calibrada` en desarrollo
> (TRAIN+VALIDATION) y las métricas de decisión se calculan sobre `p_calibrada` con ese umbral.

### 3.1 Por qué la Opción 1 y no la Opción 2

La Opción 2 (declarar que se decide con la señal cruda y que el calibrador es informativo) es
legítima **solo si existe una transformación adicional justificada**. No la hay, y además la
Opción 2 tendría un coste metodológico concreto y medible:

1. **La especificación no la respalda.** La cadena exigida termina en `p_decision` y la semántica
   declarada es `p_decision = p_calibrada` salvo transformación justificada.
2. **`p_calibrada` es la única señal con significado probabilístico.** La salida del PAV es una
   frecuencia observada: `0,2718` significa «en este bloque, el 27,18 % de las unidades resultó
   positiva». La salida cruda `0,6` es un promedio ponderado de opiniones sin interpretación
   frecuentista. Decidir con la segunda y publicar la primera como calibración deja al lector sin
   saber qué probabilidad gobierna la acción.
3. **El calibrador estaba financiado pero no usado.** Ajustar PAV con TRAIN, publicar sus bloques y
   su hash, y luego no decidir con él es una cadena rota, no una decisión de diseño.
4. **El umbral es una acción, no una probabilidad.** Un umbral convierte una probabilidad en una
   ACCIÓN. Por eso `umbral` no es una etapa de la cadena: se aplica *después* de `p_decision`.

### 3.2 Qué NO se cambió

- **No se tocó PAV.** El calibrador ya se ajustaba correctamente y solo con TRAIN.
- **No se tocó la estimación de pesos** ni la partición por grupos.
- **No se ajustó ningún umbral ni parámetro para recuperar el 75 %.** Los números que se publican
  son los que produce la cadena corregida.
- **No se modificó nada de R01–R07.**

### 3.3 La variante informativa se conserva

Para que el lector pueda reconstruir el resultado anterior se conserva, **marcada como no vigente**,
la variante que decide con la señal cruda (`metricas_variante_cruda_informativa`). No es la regla
del experimento; es evidencia de comparación.

---

## 4. Corrección aplicada

### 4.1 Archivos y cambios

| Archivo | Cambio |
|---|---|
`engines/r08/pipeline.py` | Versión `1.0.0 → 1.1.0`. Umbral sobre `p_calibrada`; métricas de decisión sobre `p_decision`; bootstrap y gobernanza sobre la señal de decisión; columna `p_decision`; declaración `cadena_probabilistica`; verificación de invariancia del AUC; veredicto sobre la señal de decisión |
`engines/r08/ensemble.py` | `seleccionar_umbral_decision` acepta `senal` y la publica: el umbral declara en qué escala se eligió |
`engines/r08/bootstrap_r08.py` | `comparar_filas_vs_grupos` y `bootstrap_por_filas` aceptan `umbral` para que las métricas de clasificación sean comparables entre métodos de remuestreo |
`engines/r08/metricas.py` | Docstring: separa discriminación (orden), clasificación (acción) y calibración |
`engines/r08/pav.py` | Docstring: declara que la decisión usa `p_calibrada` |
`engines/r08/exportadores.py` | Hoja nueva `CADENA_PROBABILISTICA` (16 → 17 hojas); `RESUMEN` publica señal, umbral y su origen; `METRICAS_DISCRIMINACION` distingue rol de cada señal |
`engines/r08/figuras.py` | F11/F12/F13/F15/F23 usan la señal de decisión; F10 declara que el AUC es sobre la señal cruda |
`scripts/ejecutar_r08.py` | El JSON canónico publica `cadena_probabilistica` y las métricas corregidas por escenario |
`scripts/generar_entregables_r08.py` | Salida de consola con AUC crudo, AUC calibrado y métricas de decisión |
`tests/r08/test_nucleo_r08.py` | 5 pruebas nuevas de regresión (66 → 74 pruebas) |

### 4.2 El umbral se selecciona sobre la señal de decisión

```python
p_desarrollo_calibrado = cal_ens.aplicar(
    [p_ensemble_todas[posicion[u]] for u in desarrollo]
)
umbral_decision = seleccionar_umbral_decision(
    y_desarrollo, p_desarrollo_calibrado, senal="p_calibrada"
)
```

`desarrollo = TRAIN + VALIDATION`. **TEST no participa.**

### 4.3 La decisión por unidad es la calibrada

```python
fila["p_decision"] = p_cal if p_cal is not None else p_raw
fila["canal_de_decision"] = "p_calibrada" if p_cal is not None else "p_cruda"
fila["decision_discernimiento"] = _decision_desde_probabilidad(fila["p_decision"], umbral)
```

### 4.4 La cadena se declara etapa por etapa

`cadena_probabilistica` publica, para cada etapa, **qué es, de dónde sale, en qué campo se publica
y con qué partición se produce**:

```
p_raw        -> jueces.py::ejecutar_jueces              (vector de 5, todas las particiones)
p_modelo     -> ensemble.py::construir_ensemble          (ajuste: TRAIN + VALIDATION)
p_calibrada  -> pav.py::ajustar_pav                      (ajuste: TRAIN, 19 bloques, monótono)
p_decision   -> identidad: p_decision = p_calibrada      (umbral: TRAIN + VALIDATION)
```

---

## 5. El hallazgo principal: el AUC NO es invariante bajo esta calibración

### 5.1 Qué decía la hipótesis y qué se midió

La hipótesis de partida era que, al ser PAV monótono, `AUC(p_raw) == AUC(p_calibrada)` salvo
empates. **La medición la refuta en el escenario A**, y de forma grande:

| Escenario | AUC señal cruda | AUC señal calibrada | Δ | Veredicto |
|---|---:|---:|---:|---|
| **A · Ideal** | **0,7941** | **0,7174** | **−0,0766** | `AUC_REDUCIDO_POR_CALIBRACION` |
| B · Realista | 0,6437 | 0,6667 | +0,0230 | `INVARIANCIA_CON_EMPATES_INDUCIDOS` |
| C · Adversarial | 0,5649 | 0,5811 | +0,0162 | `INVARIANCIA_CON_EMPATES_INDUCIDOS` |

### 5.2 Por qué ocurre: PAV fusiona un bloque enorme

Un bloque isotónico **no** agrupa un único valor: agrupa un **rango** de probabilidades crudas y le
asigna una sola frecuencia. En el escenario A, el calibrador ajustado en TRAIN tiene **19 bloques**,
y el mayor es:

```
bloque [0.3500, 0.7177]  n=1685  pos=458  neg=1227  frec=0.2718
```

Ese bloque colapsa **200 valores crudos distintos** en la constante `0,2718`. En TEST son **555
unidades de 764** las que reciben ese mismo valor.

La razón por la que PAV lo fusiona es que **la frecuencia empírica NO crece de forma monótona** con
la señal cruda:

| Tramo de la señal cruda | n | Frecuencia observada |
|---|---:|---:|
| `[0,35 · 0,45)` | 10 | 0,4000 |
| `[0,45 · 0,55)` | 269 | 0,3643 |
| `[0,55 · 0,65)` | 1029 | **0,1069** ← inversión |
| `[0,65 · 0,72)` | 1012 | 0,4377 |
| `[0,72 · 0,80)` | 747 | 0,8487 |

PAV exige monotonia. Ante esa inversión real, **fusiona toda la región en un solo bloque**. La
consecuencia es que destruye el orden *interno* de la región, que sí era informativo.

### 5.3 Verificación exacta del efecto

El efecto sobre el AUC queda **exactamente** determinado por cómo cambia la relación de cada par
(positivo, negativo). Medido por conteo directo de pares en TEST:

| Transición de relación | Pares | Efecto |
|---|---:|---:|
| discordante (0) → empatado (0,5) | 21 713 | **+10 856,5** |
| concordante (1) → empatado (0,5) | 43 742 | **−21 871,0** |
| empatado → empatado | 996 | 0 |
| discordante → discordante | 7 382 | 0 |
| concordante → concordante | 69 882 | 0 |
| **Ganancia neta** | | **−11 014,5** |

```
Δ AUC = −11 014,5 / (335 × 429) = −0,076641269
Δ AUC medido                    = −0,076641269   ✅ coinciden exactamente
```

La pérdida proviene de **43 742 pares concordantes que la calibración volvió empatados**: unidades
que la señal cruda ordenaba correctamente y que el bloque dejó indistinguibles.

### 5.4 Comprobación de que no es un error de cálculo

Se reconstruyó el calibrador de forma independiente (llamando a `ajustar_pav` directamente) y se
recalculó el AUC:

```
AUC crudo (TEST)                 : 0.794085516
AUC calibrado (TEST)             : 0.717444247
AUC calibrado que publica el pipe: 0.717444247
Coinciden                        : True
Bloques                          : 19
Monotono no decreciente          : True
Violaciones de monotonia al aplicar: 0
```

El pipeline calcula correctamente. **La caída del AUC es consecuencia real de la calibración**, no
un defecto de implementación. No es una mejora ni un error: es un **intercambio entre calibración y
resolución**, y la cadena corregida lo hace visible.

### 5.5 Consecuencia metodológica

Esto **refuta la afirmación heredada** —presente en el informe anterior y en el docstring de
`metricas.py`— de que «el AUC sobre `p_calibrada` debe ser idéntico al AUC sobre `p_raw`». Esa
afirmación es **falsa tal como estaba enunciada**: solo se cumple si el calibrador es **inyectivo**
sobre los valores observados, y PAV no lo es por construcción (un bloque es un rango). El código ya
no afirma la igualdad: la **mide**, la **explica** y la **publica**.

---

## 6. Segundo hallazgo: la gobernanza HITL quedó inoperante

Al decidir sobre la señal calibrada, la tasa HITL cayó de **57,1 % a 0 %**. Se investigó en lugar de
aceptarlo:

- La señal calibrada es **discreta**: solo **7 valores distintos** en TEST (una frecuencia por
  bloque).
- La banda de indiferencia es un **intervalo continuo**: `[0,383 · 0,512]`.
- **Ningún valor calibrado cae dentro de la banda.** El valor más frecuente (`0,2718`) agrupa 585
  unidades y está por debajo; el siguiente (`0,6235`) está por encima.

La tasa HITL es cero **por construcción**, no porque el algoritmo esté seguro. Se verificó también
que la amplitud de la banda se deriva de la dispersión de la **señal de decisión** (no de la cruda),
que era un defecto latente que la corrección destapó.

El código ahora publica `gobernanza_operativa: false` y un `diagnostico_banda` que declara el
problema en lugar de presentar un 0 % como control de incertidumbre eficaz.

---

## 7. Pruebas nuevas y su resultado

### 7.1 Las cuatro pruebas exigidas (más una)

En `tests/r08/test_nucleo_r08.py`, clase `TestCadenaProbabilistica`:

| Prueba | Qué verifica |
|---|---|
| `test_p_decision_es_p_calibrada_por_defecto` | La probabilidad de decisión es la calibrada, unidad por unidad; la excepción (`p_cruda`) debe estar declarada |
| `test_auc_invariante_bajo_calibracion_monotona` | El ΔAUC coincide **exactamente** con el calculado por conteo de pares; el veredicto declara cuál de los tres casos ocurre; el bloque responsable está identificado |
| `test_umbral_se_selecciona_en_desarrollo` | La partición de selección no es TEST; el umbral se recalcula solo con desarrollo y coincide; alterar TEST no lo mueve |
| `test_cadena_probabilistica_declarada` | Las cuatro etapas están publicadas con definición, origen y campo; el presupuesto de particiones es correcto |
| `test_metricas_de_decision_usan_la_senal_de_decision` | Las métricas publicadas cuadran con `p_decision` y su umbral; las de discriminación, con la señal cruda |
| `test_gobernanza_usa_la_senal_de_decision` | La banda se centra en el umbral y se deriva de la señal de decisión; si no interseca la señal discreta, la inoperancia se declara |

### 7.2 Resultado

```
python -m pytest tests/r08 -q
74 passed in 10.25s
```

**66 pruebas antes → 74 después.** Todas pasan.

### 7.3 Prueba de que la regresión detecta el defecto

Se reintrodujo el defecto a propósito (umbral sobre la señal cruda + `p_decision = p_raw`) y se
ejecutaron las pruebas nuevas:

```
FAILED test_p_decision_es_p_calibrada_por_defecto
FAILED test_umbral_se_selecciona_en_desarrollo
FAILED test_metricas_de_decision_usan_la_senal_de_decision
3 failed, 2 passed
```

**Las pruebas fallan si el defecto reaparece.** El código se restauró y la suite volvió a 74
`passed`.

---

## 8. Métricas antes y después

### 8.1 Escenario A · Ideal controlado (TEST reservado, n = 764)

| Métrica | ANTES (señal cruda) | DESPUÉS (señal de decisión) | Cambio |
|---|---:|---:|---:|
| **AUC-ROC (señal cruda)** | **0,8059** | **0,7941** | −0,0118 |
| **AUC-ROC (señal calibrada)** | 0,8046 | **0,7174** | −0,0872 |
| **PR-AUC (señal cruda)** | 0,7957 | 0,7948 | −0,0009 |
| **Balanced Accuracy** | **0,7919** | **0,7030** | **−0,0889** |
| **Macro-F1** | **0,7870** | **0,7031** | **−0,0839** |
| **MCC** | 0,5794 | 0,4518 | −0,1276 |
| Precisión | 0,7282 | 0,8038 | +0,0756 |
| Recall | 0,8239 | 0,5015 | −0,3224 |
| F1 | 0,7731 | 0,6222 | −0,1509 |
| Brier | 0,2864 | **0,1881** | −0,0983 |
| ECE | 0,2416 | **0,0281** | −0,2135 |
| Log Loss | 0,7692 | **0,5840** | −0,1852 |
| Umbral | 0,7142 | 0,4476 | — |
| Partición del umbral | TRAIN | **TRAIN** | sin cambio |
| Matriz de confusión | — | TP=168 FP=41 TN=388 FN=167 | — |
| Tasa HITL | 57,1 % | 0 % (inoperante, declarado) | −57,1 pp |

**Lectura.** La calibración **mejora mucho** las tres medidas de calibración (ECE 0,2416 → 0,0281)
y **empeora** las de decisión. El motivo es que el umbral se aplica ahora sobre una señal con solo
7 valores distintos: al colapsar 555 unidades al mismo valor `0,2718`, el umbral las manda todas a
la misma clase y el recall cae de 0,82 a 0,50.

### 8.2 Intervalos de confianza agrupados (escenario A, sobre la señal de decisión)

| Métrica | Media | Error estándar | IC95 | ¿Límite inferior > 0,75? |
|---|---:|---:|---|---|
| AUC-ROC | 0,7172 | 0,0157 | [0,6888 · 0,7478] | **No** |
| PR-AUC | 0,7431 | 0,0220 | [0,6966 · 0,7828] | — |
| **Balanced Accuracy** | 0,7027 | 0,0156 | **[0,6736 · 0,7330]** | **No** |
| **Macro-F1** | 0,7025 | 0,0176 | **[0,6702 · 0,7372]** | **No** |
| MCC | 0,4509 | 0,0317 | [0,3915 · 0,5137] | — |
| Brier | 0,1882 | 0,0081 | [0,1724 · 0,2032] | — |
| ECE | 0,0335 | 0,0140 | [0,0095 · 0,0622] | — |
| Log Loss | 0,5836 | 0,0396 | [0,5202 · 0,6763] | — |

1.000 réplicas válidas, 0 descartadas, remuestreo de grupos completos por
`id_asignatura_sintetico`.

### 8.3 Los tres escenarios (señal de decisión corregida)

| Escenario | AUC (cruda) | AUC (calibrada) | Δ | Bal. Acc. | Macro-F1 | MCC | Brier | ECE | Estado |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| **A · Ideal** | 0,7941 | 0,7174 | **−0,0766** | **0,7030** | **0,7031** | 0,4518 | 0,1881 | 0,0281 | `R08_OBJETIVO_75_NO_ALCANZADO` |
| B · Realista | 0,6437 | 0,6667 | +0,0230 | 0,6368 | 0,6371 | 0,2806 | 0,2137 | 0,0081 | `R08_OBJETIVO_75_NO_ALCANZADO` |
| C · Adversarial | 0,5649 | 0,5811 | +0,0162 | 0,5776 | 0,5643 | 0,1696 | 0,2497 | 0,0761 | `R08_OBJETIVO_75_NO_ALCANZADO` |

Los tres escenarios se publican **sin promediar**.

---

## 9. ¿Cambió el veredicto del 75 %?

**SÍ.** Y se reporta sin atenuación.

| | Objetivo (≥ 0,75) | Antes | Después | ¿Cumple ahora? |
|---|---:|---:|---:|---|
| Balanced Accuracy | 0,75 | 0,7919 | **0,7030** | **No** |
| Macro-F1 | 0,75 | 0,7870 | **0,7031** | **No** |
| AUC-ROC (señal de decisión) | 0,75 | 0,8059 | **0,7174** | **No** |

**Estado: `R08_OBJETIVO_75_NO_ALCANZADO`.**

**No se ajustó nada para recuperarlo.** El umbral no se movió a mano, no se reentrenó el calibrador,
no se cambiaron pesos ni particiones, no se retiraron casos. Lo que se publica es exactamente lo que
produce la cadena corregida.

### 9.1 Qué significa este resultado

El resultado anterior del 75 % **no era un logro del algoritmo calibrado**: era el rendimiento de la
señal **cruda**, con un umbral ajustado expresamente sobre esa misma señal en desarrollo. La cifra
era aritméticamente correcta pero **metodológicamente mal etiquetada**: se presentaba como el
rendimiento de la cadena `p_raw → p_modelo → p_calibrada → p_decision` cuando en realidad medía
`p_raw → p_modelo → umbral`.

Al restaurar la cadena declarada aparece el hallazgo principal:

> **La calibración isotónica de esta señal no mejora la decisión: la degrada.** En el escenario A,
> PAV corrige excelentemente la calibración (ECE 0,2416 → 0,0281) pero, al fusionar 200 valores
> crudos en un solo bloque, destruye la resolución que la decisión necesitaba.

Esto **no invalida R08**; lo hace más informativo. Ahora se sabe algo que antes estaba oculto: en
este mundo sintético, **calibración y capacidad de decisión están en conflicto**, y el conflicto se
puede medir.

### 9.2 Lectura honesta: el resultado es peor, no mejor

Se declara explícitamente para que no haya ambigüedad:

- Las cifras del informe **empeoran**.
- La calibración **mejora mucho**; la decisión **empeora mucho**.
- La verificación que se esperaba confirmatoria (invariancia del AUC) **resultó refutatoria**.
- El objetivo del 75 % **se pierde**.

Nada de esto se compensa con un cambio de umbral, de métrica principal ni de escenario.

---

## 10. Cambios en los entregables

| Artefacto | Cambio |
|---|---|
| JSON canónico | Nueva sección `cadena_probabilistica` (por escenario) y métricas corregidas en `comparacion_escenarios` |
| Excel de trazabilidad | **16 → 17 hojas**: se añade `CADENA_PROBABILISTICA`; `RESUMEN` publica señal de decisión, umbral y su origen; `METRICAS_DISCRIMINACION` distingue el rol de cada señal |
| Datasets | `RESULTADOS_FINALES_R08` y `PONDERACION_ENSEMBLE` incluyen `p_decision` y `canal_de_decision` |
| Figuras | 25 figuras. F11/F12/F13/F15/F23 usan la señal de decisión; F10 declara que el AUC es sobre la señal cruda |
| Manifiesto | Hashes recalculados (44 artefactos) |

Ejecución completa:

```
python scripts/generar_entregables_r08.py --unidades 2000 --replicas 1000
[R08] Figuras generadas: 25
[R08] Completado en 92.9s
[R08] Artefactos con hash: 44
```

---

## 11. Determinismo

Se ejecutó el pipeline tres veces con parámetros idénticos y se compararon 18 campos:

```
OK   hash_resultado         : "a1a10d3b633cda4f782c8ae53bec54e6812a3973f6cebd5a07ed452dba5da3da"
OK   hash_calibrador        : "f7dddc80eded3faba71e61f25156b653a69e3cda81ad4bd7080444c9c4f4ba14"
OK   n_bloques              : 19
OK   umbral                 : 0.44763344
OK   auc_crudo              : 0.7940855164735762
OK   auc_cal                : 0.7174442472949936
OK   delta_auc              : -0.0766412691785826
... (18/18 sin diferencias)
```

Los resultados son **reproducibles**. La diferencia observada entre corridas iniciales provenía de
`n_unidades_por_periodo` (400 frente a 2000), no de inestabilidad.

---

## 12. Limitaciones declaradas

1. **Todo es sintético.** Mide factibilidad técnica en un mundo cuyos supuestos son declarados. No
   es validación institucional ni humana real.
2. **El calibrador no es inyectivo.** Un bloque isotónico es un rango, de modo que induce empates.
   Esto no es un defecto de implementación, pero limita la resolución de la señal de decisión.
3. **El resultado depende del umbral**, seleccionado en desarrollo sobre `p_calibrada`. Se publica y
   se justifica; no se ajustó con TEST.
4. **La gobernanza HITL queda inoperante** en el escenario A: la banda continua no interseca la señal
   discreta. Se declara como limitación de gobernanza, no como control eficaz.
5. **Un solo calibrador y una sola señal.** No se exploraron alternativas (p. ej. calibración por
   segmentos, que podría reducir el colapso de bloques). Se deja como trabajo futuro declarado.
6. **Auditoría independiente de método, no de modelo.** Este informe lo produce el mismo agente que
   aplicó la corrección; no hubo revisión humana por pares.

---

## 13. Próximos pasos propuestos (no ejecutados)

Ninguno de estos pasos se implementó: requieren decisión del investigador y cambiarían contratos.

1. **Reducir el colapso de bloques.** Evaluar calibración por segmentos (nivel, periodo) o suavizado
   isotónico, y medir el efecto sobre la resolución de la señal de decisión.
2. **Rediseñar la gobernanza** para salidas discretas: la banda de indiferencia debería expresarse
   como «las N clases calibradas más próximas al umbral», no como un intervalo continuo.
3. **Reformular el AUC de la señal cruda.** Dado que la señal cruda **no es monótona** respecto de la
   frecuencia observada, su AUC sobreestima la utilidad de la señal para decidir. Conviene publicar
   junto a él una medida de **monotonía** (p. ej. el número de inversiones por tramo).
4. **Rediseñar los jueces** para producir señales mejor ordenadas: la inversión de frecuencia entre
   los tramos `[0,55 · 0,65)` y `[0,65 · 0,72)` es la causa última de todo el problema.

---

## Anexo A — Comandos ejecutados

```powershell
# Reproducción del defecto (antes de corregir)
python -c "... ejecutar_pipeline_r08(...) ..."     # raw [0.5111, 0.7561] / cal [0.0909, 1.0000]

# Pruebas
python -m pytest tests/r08 -q                      # 74 passed

# Prueba de regresión (defecto reintroducido a propósito)
python _verificar_regresion_tmp.py                 # 3 failed, 2 passed

# Entregables
python scripts/generar_entregables_r08.py --unidades 2000 --replicas 1000
                                                   # 25 figuras, 17 hojas, 44 artefactos, 92.9 s
```

## Anexo B — Declaraciones prohibidas NO emitidas

```
VALIDACION_HUMANA_REAL
VALIDACION_INSTITUCIONAL_REAL
INSTITUCIONALIZADO_VERIFICADO
GENERALIZACION_EMPIRICA_ENTRE_DOMINIOS
SUPERIORIDAD_DE_UN_FLUJO
R08_VALIDADO
```

Ninguna se emitió. El resultado del 75 % **no se alcanza** y así se declara. La corrección **no**
autoriza a presentar R08 como validado, ni el mundo sintético como institución real.
