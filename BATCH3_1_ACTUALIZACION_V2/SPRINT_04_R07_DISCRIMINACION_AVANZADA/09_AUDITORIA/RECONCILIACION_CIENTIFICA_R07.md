# RECONCILIACIÓN CIENTÍFICA — R07

**Proyecto:** `TesisGradosAutonomiaAgentesInteligenciaArtificial_V9`
**Sprint:** `SPRINT_04_R07_DISCRIMINACION_AVANZADA` · **Ronda:** R07
**Períodos reconciliados:** 2026-1S y 2026-1E
**Núcleo:** `R07-CORE-1.0.0` · **Semilla:** `20260707`
**Idioma:** español de Colombia (es-CO)
**Autor:** agente `reconciliador` (tarea compartida `task-3`)

> **Regla de autoridad aplicada en todo este documento.** El **JSON de ejecución es la
> fuente de verdad**. Cuando un informe contradice al JSON, gana el JSON y la
> discrepancia se registra. Ninguna discrepancia se resolvió escogiendo la cifra más
> favorable. Ninguna cifra ausente se completó por inferencia: se declara
> **NO VERIFICABLE**.

---

## 0. Estado de partida: qué existía realmente en disco

Antes de reconciliar se verificó el estado del sprint. El resultado condiciona todo el
trabajo y se declara porque contradice la premisa de la tarea.

| Artefacto esperado | Estado encontrado | Acción tomada |
|---|---|---|
| JSON completo de ejecución (10 etapas) | **NO EXISTÍA** | Se regeneró para ambos períodos |
| `06_GRAFICAS/R07_<periodo>/datos_graficas.json` | **NO EXISTÍA** (carpeta `06_GRAFICAS` vacía) | Se generó desde el JSON |
| Figuras PNG | **NO EXISTÍAN** | Se generaron 12 |
| `03_DATASETS/.../MANIFIESTO_DATASET_R07.json` | Existía | Verificado contra el JSON |
| `07_EXPORTACIONES/.../tabla_trazabilidad.json` | Existía, con `filas: []` | Actualizado |

Los JSON regenerados quedaron en
`07_EXPORTACIONES/R07_2026_1S/RESULTADO_R07_2026_1S.json` (82.925 B) y
`07_EXPORTACIONES/R07_2026_1E/RESULTADO_R07_2026_1E.json` (83.142 B). La regeneración
usó los parámetros exigidos por la tarea:

```
python scripts\ejecutar_r07.py --periodo <periodo> --n-unidades 100 \
    --n-bootstrap 1000 --n-benchmark 600 --n-permutaciones 100 --salida <ruta_absoluta>
```

**Los manifiestos de dataset existentes documentan la corrida anterior**
(`--n-bootstrap 300 --n-permutaciones 30`), y esa diferencia explica la mayor parte de
las discrepancias registradas en la sección 2.

---

## 1. Hallazgo 1 — BOOTSTRAP: qué se ejecutó realmente

### 1.1 Qué dice el JSON

```json
"PASO_09_INCERTIDUMBRE": {
  "bootstrap_auc_desarrollo": {
    "metodo_remuestreo": "filas",
    "n_replicas_solicitadas": 1000,
    "n_replicas_validas": 1000
  },
  "unidad_remuestreo": "unidad analitica (no fila)"
}
```

### 1.2 Contradicción interna del JSON

**El JSON se contradice a sí mismo.** `metodo_remuestreo = "filas"` afirma remuestreo de
filas; `unidad_remuestreo = "unidad analitica (no fila)"` afirma lo contrario. Las dos
etiquetas no pueden ser ciertas a la vez.

**Gana `metodo_remuestreo`**, porque es la etiqueta que el motor estadístico escribe a
partir de lo que realmente hizo, mientras que `unidad_remuestreo` es un rótulo fijo que el
ejecutor escribe a mano.

**Evidencia de código.** En `app/services/r07_ejecutor.py` (líneas 394-399) la llamada es:

```python
bootstrap = bootstrap_metrica(
    estadistico, n=len(y_dev), n_replicas=n_bootstrap, semilla=semilla,
)
```

No se pasa el parámetro `grupos`. En `engines/statistics/uncertainty.py` la rama que se
ejecuta es la de `else` (líneas 155-174), que hace
`rng.integers(0, total, size=total)` — remuestreo de **filas** — y devuelve
`metodo_remuestreo = "filas"`.

**Conclusión: se ejecutó bootstrap POR FILAS.** El informe científico acierta al
declararlo en su limitación §9.6. La resolución de hallazgos `A-04`, que dio por correcto
un «bootstrap agrupado por unidad», **es inexacta**: no hubo agrupación alguna.

### 1.3 ¿Existen identificadores para agrupar?

Se ejecutó una sonda sobre las 100 unidades reales de cada período
(`sonda_agrupamiento.py`). Resultado:

| Agrupador candidato | 2026-1S | 2026-1E | Veredicto |
|---|---|---|---|
| `id_asignatura` | 100 no nulos, **90 distintos** | 100 no nulos, **98 distintos** | **DISPONIBLE** |
| `grupo` | 21 distintos | 6 distintos | Disponible, pero no es asignatura |
| `n_docentes_distintos` | 12 distintos (es un **conteo**) | 7 distintos | No identifica al docente |
| `docente` / `id_docente` | **0 no nulos** | **0 no nulos** | **NO DISPONIBLE** |
| `periodo` | 1 valor | 1 valor | Constante, inútil para agrupar |

Estructura de grupos por `id_asignatura` observada: en 2026-1S, 81 asignaturas con 1
unidad, 8 con 2 y 1 con 3 = 90 grupos. En 2026-1E, 96 con 1 y 2 con 2 = 98 grupos.

**Por tanto el bootstrap agrupado SÍ era posible por asignatura.** Se calculó. No se
inventó ninguna estructura: se usó `id_asignatura`, que es un identificador real de la
fuente.

**La agrupación por DOCENTE es NO VERIFICABLE.** La fuente solo informa
`n_docentes_distintos` (un conteo), nunca la identidad del docente. No existe ninguna
columna con el identificador del profesor, de modo que agrupar por docente exigiría
fabricar la estructura de agrupación. **No se hizo.**

### 1.4 Resultado del bootstrap agrupado (recalculado)

Para garantizar que el recálculo es comparable, se reconstruyó la corrida completa con la
misma semilla y se verificó que reproduce **exactamente** las huellas del JSON. Esa
verificación es la prueba de que el bootstrap agrupado se aplica sobre los mismos datos:

| Verificación de reproducción | 2026-1S | 2026-1E |
|---|---|---|
| Huella de partición reconstruida vs JSON | `ac1100ecf2219f93…` **coincide** | `25c5a5334f8b79dc…` **coincide** |
| IC por filas reconstruido vs JSON | `[1.0, 1.0]` **coincide** | `[0.9385, 1.0]` **coincide** |

Resultado del bootstrap del AUC (1.000 réplicas, semilla 20260707, IC percentil 95 %):

| Período | Método | n réplicas | Estimación | Error estándar | IC95 | Ancho IC |
|---|---|---:|---:|---:|---|---:|
| 2026-1S | Por filas (publicado) | 1000 | 1,000000 | 0,000000 | [1,0000, 1,0000] | 0,000000 |
| 2026-1S | **Por grupos `id_asignatura` (73 grupos)** | 1000 | 1,000000 | 0,000000 | [1,0000, 1,0000] | 0,000000 |
| 2026-1E | Por filas (publicado) | 1000 | 0,981735 | 0,018536 | [0,9385, 1,0000] | 0,061523 |
| 2026-1E | **Por grupos `id_asignatura` (80 grupos)** | 1000 | 0,981735 | 0,018829 | [0,9381, 1,0000] | 0,061896 |

**Lectura honesta del resultado.** En 2026-1S el bootstrap agrupado **no cambia nada**,
porque el AUC está saturado en 1,000 y todas las réplicas dan 1,000: el intervalo es
degenerado por saturación, no por precisión real. En 2026-1E el intervalo agrupado es
**ligeramente más ancho** (0,061896 frente a 0,061523), es decir, el remuestreo por filas
era **levemente optimista**, en la dirección que la teoría predice.

**La magnitud del efecto es pequeña, y se declara como tal.** No se presenta el resultado
agrupado como una corrección drástica: con 100 unidades y solo 6 asignaturas repetidas en
2026-1S (0 en 2026-1E), la pseudorreplicación disponible es escasa. Agrupar sigue siendo
lo metodológicamente correcto, pero **no rescata la estimación**: el ancho del IC del AUC
en 2026-1S es 0 porque el clasificador separa perfectamente, y eso es consecuencia de la
naturaleza tautológica de la referencia, no de potencia estadística.

**El resultado por filas se conserva** y no se sobrescribe, tal como exige la tarea. El
resultado agrupado se publica **al lado**, en `bootstrap_agrupado.json` y en la hoja
`BOOTSTRAP` del Excel.

---

## 2. Tabla de reconciliación

Convención: **JSON = fuente de verdad**. `VALOR EN JSON` es el de la corrida vigente
regenerada con los parámetros de la tarea. La tabla completa está en
`reconciliacion.json` y en la hoja `RECONCILIACION` del Excel; aquí se reproduce íntegra
para 2026-1S y se anotan las diferencias de 2026-1E.

### 2.1 Cifras que COINCIDEN (22 por período)

| CIFRA | VALOR EN INFORME | VALOR EN JSON | VEREDICTO | ACCIÓN |
|---|---|---|---|---|
| `n_unidades` | 100 | 100 | COINCIDE | Ninguna |
| Referencia positivos/negativos (1S) | 58 / 42 | 58 / 42 | COINCIDE | Ninguna |
| Coincidencia con autoridad (1S) | 0,42 | 0.42 | COINCIDE | Ninguna |
| Indeterminados | 0 | 0 | COINCIDE | Ninguna |
| AUC desarrollo (1S) | 1,000 | 1.0 | COINCIDE | Ninguna |
| Brier desarrollo (1S) | 0,0893 | 0.089316 | COINCIDE | Ninguna |
| ECE desarrollo (1S) | 0,2297 | 0.229662 | COINCIDE | Ninguna |
| CV anidada | 0,971 | 0.971429 | COINCIDE | Ninguna |
| AUC en TEST (ciego) | 1,000 | 1.0 | COINCIDE | Ninguna |
| Brier en TEST (1S) | 0,0599 | 0.059934 | COINCIDE | Ninguna |
| Gobernanza HITL (1S) | 44 / 47 / 9 | `{'APOYAR_PUBLICACION': 44, 'DEVOLVER_PARA_AJUSTE': 47, 'REQUIERE_REVISION_HUMANA': 9}` | COINCIDE | Ninguna |
| Acta del ciego: consumido | una sola vez | `consumido=True n_evaluaciones=1` | COINCIDE | Ninguna |
| Acta del ciego: huella (1S) | `daf40298935e2d3a` | `daf40298935e2d3a` | COINCIDE | Ninguna |
| Acta del ciego: hash modelo (1S) | `f7fe02380e4175f6…` | `f7fe02380e4175f6…` | COINCIDE | Ninguna |
| `hash_fuente` (1S) | `47d76e679735f7e3c…` | `47d76e679735f7e3c…` | COINCIDE | Ninguna |
| `hash_dataset_derivado` (1S) | `3a5a3659649e23c6…` | `3a5a3659649e23c6…` | COINCIDE | Ninguna |
| `hash_rubrica` | `509e869ef69f771b…` | `509e869ef69f771b…` | COINCIDE | Ninguna |
| `hash_modelo` (1S) | `f7fe02380e4175f6…` | `f7fe02380e4175f6…` | COINCIDE | Ninguna |
| Permutación: veredicto | PASA | PASA | COINCIDE | Ninguna |
| Benchmark AUC ruido 0,05 | 0,998 | 0.998578 | COINCIDE | Ninguna |
| Bootstrap: método | «por filas» | `"filas"` | COINCIDE | Se conserva la etiqueta del JSON |
| Bootstrap: IC95 y EE | 1S [1,000; 1,000] EE 0,000 | `[1.0, 1.0]` EE 0.0 | COINCIDE | Ninguna |

**Equivalencias de 2026-1E, todas COINCIDE:** referencia 38 / 62 · coincidencia con
autoridad 0,62 · AUC desarrollo 0,981 (`0.981333`) · Brier 0,1196 (`0.11961`) · ECE 0,2669
(`0.266864`) · CV anidada 0,960 · TEST AUC 1,000 · Brier TEST 0,1456 (`0.145646`) ·
gobernanza 16 / 70 / 14 · huella del ciego `3e758ef58d24422a` · hash del modelo
`4dff37c9e01e6c84…` · `hash_fuente` `3902be76…` · `hash_dataset_derivado` `189f8477…` ·
Bootstrap IC [0,940, 1,000] EE 0,018.

### 2.2 Cifras que NO coinciden y qué se corrigió (8-9 por período)

| CIFRA | VALOR EN INFORME | VALOR EN JSON | VEREDICTO | ACCIÓN |
|---|---|---|---|---|
| **Permutaciones ejecutadas** | **100** (`INFORME_CIENTIFICO` §5; `RESOLUCION` A-04) **frente a 30** (`RESULTADO_R07` §2) | **100** | **DISCREPANCIA** | Gana el JSON: **100 permutaciones**. El «30» de `RESULTADO_R07` es de la corrida anterior (`--n-permutaciones 30`). **Corregir `RESULTADO_R07_*.md` §2.** |
| **Permutación: AUC medio** | 0,480 (`RESULTADO`) vs 0,4969 (`INFORME_CIENTIFICO`) | **0.496857** | **DISCREPANCIA** | Gana el JSON. La cifra 0,480 está **OBSOLETA** (corrida de 30). `INFORME_CIENTIFICO` acierta. |
| **Permutación: desviación de azar** | 0,020 (`RESULTADO`) vs 0,003 (`INFORME_CIENTIFICO`) | **0.003143** | **DISCREPANCIA** | Gana el JSON. `RESULTADO` usa la cifra obsoleta. |
| **Benchmark AUC ruido 0,05** | 0,998 | **0.998578** | DISCREPANCIA (redondeo) | Gana el JSON: **0,9986**. El informe trunca en vez de redondear. Corregir la tabla §5 del informe científico y §2 de `RESULTADO`. |
| **Benchmark AUC ruido 0,15** | 0,990 | **0.986011** | **DISCREPANCIA REAL** | Gana el JSON: **0,9860**. No es redondeo: 0,990 es una cifra distinta. **Corregir en todos los informes.** |
| **Benchmark AUC ruido 0,30** | 0,971 | **0.965868** | **DISCREPANCIA REAL** | Gana el JSON: **0,9659**. No es redondeo. **Corregir en todos los informes.** |
| **Bootstrap: n réplicas** | 300 (`RESULTADO` §1.10, ambos períodos) | **1000** | **DISCREPANCIA** | Gana el JSON: **1000 réplicas**. El 300 es de la corrida anterior. **Corregir `RESULTADO_R07_*.md` §1.10.** |
| **`unidad_remuestreo`** | no declarada en los informes | `"unidad analitica (no fila)"` | **DISCREPANCIA INTERNA DEL JSON** | El JSON se contradice con `metodo_remuestreo="filas"`. Gana `metodo_remuestreo`. La etiqueta es un rótulo incorrecto del ejecutor. **Registrar y no propagar.** |
| **Bootstrap agrupado** | NO declarado en ningún informe ni en el JSON | **CALCULADO en esta reconciliación** | AGREGADO POR RECONCILIACIÓN | Se calcula por `id_asignatura` y se conserva junto al de filas. |

### 2.3 Veredicto de conjunto

De **31 cifras** verificadas por período: **22 coinciden** y **9 requieren registro**
(8 discrepancias + 1 agregado por reconciliación).

**Ninguna discrepancia se resolvió a favor del informe, y ninguna se resolvió escogiendo
la cifra más favorable.** Dos de ellas (benchmark ruido 0,15 y 0,30) empeoran la cifra
publicada, y aun así se corrigen a favor del JSON.

---

## 3. Hallazgo 2 — PERMUTACIONES efectivamente ejecutadas

| Período | JSON vigente (`escenario_b.prueba_permutacion.n_permutaciones`) | Cifra del informe | Veredicto |
|---|---:|---|---|
| 2026-1S | **100** | 30 (`RESULTADO`) / 100 (`INFORME_CIENTIFICO`) | Gana el JSON: **100** |
| 2026-1E | **100** | 30 (`RESULTADO`) / 100 (`INFORME_CIENTIFICO`) | Gana el JSON: **100** |

**Evidencia de la causa.** El `MANIFIESTO_DATASET_R07.json` de ambos períodos registra el
comando de la corrida anterior:

```
python scripts/ejecutar_r07.py --periodo <periodo> --n-unidades 100 \
    --n-bootstrap 300 --n-benchmark 400 --n-permutaciones 30
```

Ese `--n-permutaciones 30` produjo las cifras 0,480 y desviación 0,020 que aparecen en
`RESULTADO_R07_*.md`. La corrida regenerada con `--n-permutaciones 100` produce
**100 permutaciones**, AUC medio **0,496857** y desviación de azar **0,003143**.

**El veredicto no cambia** (`PASA` en ambos casos), y la corrección **favorece al
informe científico**: su cifra era la correcta. Se registra que la desviación de azar de
la corrida de 30 (0,020) era mayor que la de 100 (0,003), es decir, la corrida con menos
permutaciones daba un resultado **más alejado** del ideal — no se seleccionó el favorable.

---

## 4. Hallazgo 3 — Cifras de AUC, Brier, ECE, CV anidada y TEST

Todas las cifras de discriminación y calibración del escenario A **coinciden exactamente**
entre los informes y el JSON, en ambos períodos (véase §2.1). No se encontró ninguna
discrepancia en AUC, Brier, ECE, CV anidada ni TEST del escenario institucional.

Las únicas discrepancias numéricas están en el **escenario B** (benchmark sintético):
ruido 0,15 (0,990 → 0,986011) y ruido 0,30 (0,971 → 0,965868). Ambas se corrigen a favor
del JSON.

**El escenario B es idéntico entre períodos**, como el propio informe declara: los
`hash_dataset` del benchmark coinciden entre 2026-1S y 2026-1E
(`0197236debcf5e13…`, `4ac8a23255a6e635…`, `907d213954545705…`). Esto confirma que el
benchmark no depende de los datos institucionales.

---

## 5. Hallazgo 4 — HASHES

Verificación de los cuatro hashes publicados contra los calculados ahora:

| Hash | Manifiesto vs JSON (1S) | Manifiesto vs JSON (1E) | Veredicto |
|---|---|---|---|
| `hash_fuente` | idéntico | idéntico | **COINCIDE** |
| `hash_dataset_derivado` | idéntico | idéntico | **COINCIDE** |
| `hash_rubrica` | idéntico | idéntico | **COINCIDE** |
| `hash_modelo` | idéntico | idéntico | **COINCIDE** |

**`hash_rubrica` es idéntico entre períodos**
(`509e869ef69f771b01e9ef675b70ba705cc7d6c3e2593ada2990d104da399130`): la rúbrica está
**congelada** y no se reajustó por período. Es la evidencia de que la referencia no se
adaptó a los datos.

`hash_modelo` **difiere entre períodos** (`f7fe02380e4175f6…` en 1S frente a
`4dff37c9e01e6c84…` en 1E). Es lo esperable: el modelo se ajusta sobre los datos de
desarrollo de cada período. No es una discrepancia.

---

## 6. Hallazgo 5 — CIEGO

| Aspecto | JSON 2026-1S | JSON 2026-1E | Informe | Veredicto |
|---|---|---|---|---|
| `consumido` | `true` | `true` | «una sola vez» | **COINCIDE** |
| `n_evaluaciones` | 1 | 1 | una sola vez | **COINCIDE** |
| `huella` | `daf40298935e2d3a` | `3e758ef58d24422a` | idénticas al informe | **COINCIDE** |
| `hash_modelo_evaluado` | `f7fe02380e4175f6…` | `4dff37c9e01e6c84…` | idénticas al informe | **COINCIDE** |

El acta del ciego **se ejerció realmente** en ambos períodos y su huella es reproducible.
La regla de un solo uso está codificada con `RuntimeError` al segundo consumo
(`engines/r07/protocolo.py`), y el hash del modelo evaluado coincide con el `hash_modelo`
de la etapa 8, lo que confirma que se evaluó el modelo congelado.

---

## 7. Figuras generadas

Todas las series provienen del JSON de ejecución. **No se inventó ninguna serie.** La
declaración completa está en `06_GRAFICAS/datos_graficas.json`
(`figuras_generadas` y `figuras_no_generadas`).

### 7.1 Generadas (12)

| Figura | 2026-1S | 2026-1E | Serie de origen |
|---|:---:|:---:|---|
| F01 Comparación de estrategias | 991×618 px, 55.574 B | 993×618 px, 55.368 B | `PASO_07...comparacion_estrategias.resultados[*].auc_medio` |
| F02 Calibración por bloques | 1099×618 px, 78.814 B | 1099×618 px, 88.065 B | `PASO_08...tabla_desarrollo.resultados[*].calibracion.detalle_ece` |
| F03 Bootstrap: filas vs grupos | 1071×618 px, 60.468 B | 1071×618 px, 62.294 B | `PASO_09...bootstrap_auc_desarrollo` + recálculo agrupado |
| F04 Rendimiento por partición | 1245×668 px, 65.747 B | 1245×668 px, 63.073 B | `PASO_08...tabla_desarrollo` y `tabla_test` |
| F05 Escenario B: ruido y permutación | 840×618 px, 65.395 B | 840×618 px, 65.152 B | `escenario_b.resultados_por_ruido` + `prueba_permutacion` |
| F06 Gobernanza HITL | 1016×618 px, 39.321 B | 1016×618 px, 40.127 B | `PASO_10...gobernanza.distribucion_estados` |

Las 12 tienen firma PNG válida, bloque `IEND` correcto, tamaño > 0 y dimensiones entre
300 y 2400 px de ancho. Verificado con sonda programática.

### 7.2 NO generadas, con motivo (3)

| Figura solicitada | Motivo por el que NO se generó |
|---|---|
| **Curva ROC** | El JSON **no publica los puntos de la curva ROC**. Publica solo el escalar `auc_roc` y la `matriz_confusion`. Con un único punto (FPR, TPR) por flujo no puede trazarse una curva; generarla exigiría **inventar los puntos intermedios**. |
| **Curva Precision-Recall** | El JSON **no publica los puntos de la curva PR**. Publica solo `pr_auc` como escalar y `tasa_base`. Trazar la curva exigiría inventar la serie. |
| **Distribución de réplicas bootstrap** | El JSON publica del bootstrap **únicamente el resumen** (`estimacion_puntual`, `error_estandar`, `intervalo`). **No publica el vector de réplicas**, de modo que no existe serie que histogramar. La figura F03 representa el intervalo, que sí está publicado. |

**Nota sobre F02 (calibración).** La curva de calibración **sí** pudo construirse, porque el
JSON publica `detalle_ece` con `confianza_media` y `frecuencia_observada` por bloque (10
bloques). Esta es precisamente la serie que permite la figura, y su existencia es la razón
por la que la calibración es graficable mientras que ROC y PR no lo son.

**Nota sobre F01.** `comparacion_estrategias.resultados` contiene solo `auc_medio` y
`auc_desviacion` por estrategia; no publica curvas de validación cruzada. La figura F01
representa medias con barras de error, que es lo que el dato permite.

---

## 8. Exportaciones

| Archivo | Ruta | Contenido |
|---|---|---|
| Excel 2026-1S | `07_EXPORTACIONES/R07_2026_1S/TRAZABILIDAD_R07_2026_1S.xlsx` (15.543 B) | 6 hojas |
| Excel 2026-1E | `07_EXPORTACIONES/R07_2026_1E/TRAZABILIDAD_R07_2026_1E.xlsx` (15.680 B) | 6 hojas |
| JSON canónico 2026-1S | `07_EXPORTACIONES/R07_2026_1S/RESULTADO_R07_2026_1S.json` (82.925 B) | 10 etapas completas |
| JSON canónico 2026-1E | `07_EXPORTACIONES/R07_2026_1E/RESULTADO_R07_2026_1E.json` (83.142 B) | 10 etapas completas |
| Trazabilidad 1S | `07_EXPORTACIONES/R07_2026_1S/tabla_trazabilidad.json` | Actualizada |
| Trazabilidad 1E | `07_EXPORTACIONES/R07_2026_1E/tabla_trazabilidad.json` | Actualizada |

Hojas del Excel: `RESUMEN` (30 cifras con su clave JSON de origen) · `TRAZABILIDAD`
(trayectorias, particiones, jueces) · `RECONCILIACION` (31 filas con veredicto y color) ·
`BOOTSTRAP` (filas vs grupos) · `HASHES` · `PERMUTACIONES`.

**Verificación de coherencia del Excel.** Se cargó con `openpyxl` y se comprobó que las
cifras de la hoja `RESUMEN` coinciden con el JSON (p. ej. `universo_unidades` = 4.274 en
1S y 2.123 en 1E; `estado_global` = `NO_VALIDADO_REFERENCIA_INDEPENDIENTE_PENDIENTE`).

**Sobre la columna `filas` de `tabla_trazabilidad.json`.** Los conteos de resumen que ya
estaban publicados se verificaron contra el JSON y **coinciden los tres**
(`referencia`, `trayectorias`, `gobernanza`: `True` en ambos períodos). La lista `filas`
permanece vacía **por ausencia de dato**, no por omisión: el JSON de ejecución no publica
el detalle por unidad. Se declara explícitamente en el campo `nota_filas` en lugar de
inventar las filas.

---

## 9. Cifras declaradas NO VERIFICABLE

| Cifra | Motivo |
|---|---|
| **Bootstrap agrupado por DOCENTE** | La fuente **no contiene la identidad del docente**. Solo informa `n_docentes_distintos` (un conteo: 12 valores distintos en 1S, 7 en 1E). Agrupar por docente exigiría **fabricar la estructura de agrupación**. Se declara la limitación y no se calcula. |
| **Filas por unidad analítica** | El JSON de ejecución **no publica el detalle por unidad**. `PASO_10` solo expone el agregado de gobernanza. No puede reconstruirse sin volver a ejecutar el pipeline. Se declara. |
| **Puntos de las curvas ROC y PR** | No publicados por el JSON. No reconstruibles. Declarados como figuras no generadas. |
| **Vector de réplicas del bootstrap** | No publicado por el JSON. Solo el resumen. |
| **«16/144 volteos» del auditor (A-01)** | La propia `RESOLUCION_HALLAZGOS_R07.md` declara una discrepancia entre el barrido del auditor (16/144) y el del constructor (0/144), atribuida al alcance de la perturbación. **No es verificable** con los artefactos en disco: no se conserva el detalle del barrido. Se declara tal como el propio documento lo registra. |

---

## 10. Limitaciones de esta reconciliación

1. **Los JSON fueron regenerados, no recuperados.** El JSON completo de ejecución no
   existía en disco. La reconciliación compara los informes contra una **corrida nueva**
   con los parámetros exigidos por la tarea (`--n-bootstrap 1000 --n-permutaciones 100`),
   no contra la corrida que produjo los informes
   (`--n-bootstrap 300 --n-permutaciones 30`, según el manifiesto). Por eso varias
   discrepancias son de **parámetro de corrida**, no de cálculo. Se registran como
   discrepancias porque el criterio de la tarea es que el JSON vigente manda.
2. **Las cifras de la sección 3 del informe (medición sobre el universo completo:
   0,9794, 2.465 / 2.553, 88 desacuerdos, AUC 0,9674)** **no se verificaron**. El JSON de
   ejecución no las contiene: son mediciones del constructor sobre las 4.274 unidades
   fuera de las 10 etapas. Requerirían una corrida aparte sobre el universo completo, que
   excede esta tarea. **Quedan como no verificadas, no como correctas ni incorrectas.**
3. **No se modificó ningún informe.** La zona de escritura asignada excluye `04_RESULTADOS/`
   y `08_INFORMES/`. Las correcciones se **registran** aquí y en el Excel; su aplicación a
   los informes corresponde a los agentes que trabajan en esas rutas.
4. **El bootstrap agrupado tiene efecto pequeño y se declara como tal.** Con 6 asignaturas
   repetidas en 2026-1S y 0 en 2026-1E, la pseudorreplicación evitable es escasa. La
   corrección es metodológicamente correcta pero **no cambia las conclusiones**.
5. **No se ejecutó `git commit` ni `git push`.** Todo el trabajo permanece en el árbol de
   trabajo.
6. **No se pudieron inspeccionar visualmente los PNG** con el modelo de este agente (sin
   capacidad de entrada de imagen). La verificación fue programática: firma PNG, bloque
   `IEND`, dimensiones y tamaño. **Recomendación:** que un agente con capacidad visual o
   el investigador revise F02 y F04, las de mayor densidad gráfica.
7. **La auditoría sigue siendo independiente de método, no de modelo.** Esta
   reconciliación comparte el modelo subyacente con el constructor. No sustituye revisión
   humana por pares.

---

## 11. Declaraciones prohibidas — no emitidas

`VALIDACION_HUMANA_REAL` · `VALIDACION_INSTITUCIONAL_REAL` ·
`INSTITUCIONALIZADO_VERIFICADO` · `GENERALIZACION_EMPIRICA_ENTRE_DOMINIOS` ·
`SUPERIORIDAD_DE_UN_FLUJO` · `R07_VALIDADO`

**Estado global:** `NO_VALIDADO_REFERENCIA_INDEPENDIENTE_PENDIENTE`

Ninguna cifra de esta reconciliación constituye validación humana ni institucional. El AUC
del escenario A es **tautológico** y no se presenta como validación del algoritmo. Los
escenarios A y B **no se agregan**.

---

## Anexo A — Artefactos y scripts de esta reconciliación

| Artefacto | Ruta |
|---|---|
| JSON de ejecución 1S | `07_EXPORTACIONES/R07_2026_1S/RESULTADO_R07_2026_1S.json` |
| JSON de ejecución 1E | `07_EXPORTACIONES/R07_2026_1E/RESULTADO_R07_2026_1E.json` |
| Tabla de reconciliación | `07_EXPORTACIONES/_regen/reconciliacion.json` |
| Bootstrap agrupado | `07_EXPORTACIONES/_regen/bootstrap_agrupado.json` |
| Series de las figuras | `06_GRAFICAS/datos_graficas.json` |
| Sonda de agrupamiento | `07_EXPORTACIONES/_regen/sonda_agrupamiento.py` |
| Cálculo del bootstrap agrupado | `07_EXPORTACIONES/_regen/bootstrap_agrupado_r07.py` |
| Generación de figuras | `07_EXPORTACIONES/_regen/generar_figuras_r07.py` |
| Generación del Excel | `07_EXPORTACIONES/_regen/generar_excel_r07.py` |
| Reconciliación automática | `07_EXPORTACIONES/_regen/reconciliar_cifras_r07.py` |
| Registro crudo de las corridas | `07_EXPORTACIONES/_regen/log_1S.txt`, `log_1E.txt` |
