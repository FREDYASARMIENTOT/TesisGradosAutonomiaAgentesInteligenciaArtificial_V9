# 01 — Inventario metodológico: rondas de simulación R01, R02, R03

**Proyecto:** Plataforma de Validación Experimental de Tesis
**Fecha:** 2026-12-07
**Estado:** vigente
**Idioma:** es-CO
**Fuente de verdad:** `docs/03_DECISIONES_ARQUITECTURA.md` (§2–§5, §8, §9)
**Método:** reconocimiento de **solo lectura**. Nada de V8 fue modificado.

---

## 0. Qué son R01, R02 y R03 — y qué NO son

**R01, R02 y R03 son RONDAS DE SIMULACIÓN SINTÉTICA**, no reglas, no informes genéricos y no
documentos de diseño.

| Ronda | Ruta real | Archivos | Rol |
|---|---|---:|---|
| **R01** | `BATCH3_1_ACTUALIZACION_V2\SPRINT_03_SIMULACION_CORP_2026-1S_R01` | 80 | Primera ronda sintética; produjo métricas perfectas no interpretables |
| **R02** | `BATCH3_1_ACTUALIZACION_V2\SPRINT_03_SIMULACION_CORP_2026-1E_R02` | 77 | Segunda ronda; la ambigüedad se obtuvo sorteando del «oráculo» |
| **R03** | `BATCH3_1_ACTUALIZACION_V2\SPRINT_03_SIMULACION_CORP_2026-1S_R03` | 95 | **Ronda vigente** |

Raíz común: `D:\Proyectos\TesisGradosAutonomiaAgentesInteligenciaArtificial_V8\BATCH3_1_ACTUALIZACION_V2\`

**Marca obligatoria de R03**, presente en `PLAN_R03.md` y en el acta de cierre:

> `DEMOSTRACIÓN SINTÉTICA — NO REPRESENTA VALIDACIÓN HUMANA REAL NI CALIBRACIÓN EMPÍRICA INSTITUCIONAL`

**Principio de aislamiento declarado** (`PLAN_R03.md` §1): R03 vive en espacio propio y **no
sobrescribe R01 ni R02**.

---

## 1. El informe adversarial R03: veredicto y hallazgos críticos

| Atributo | Valor verificado |
|---|---|
| Ruta | `...SPRINT_03_SIMULACION_CORP_2026-1S_R03\00_DIAGNOSTICO\INFORME_AGENTE_ADVERSARIAL_R03.md` |
| Extensión | 101.484 bytes |
| Veredicto | **`BLOQUEA`** (`:19`) |
| Fundamento del bloqueo (`:21`) | El diseño no puede producir un resultado interpretable **y** ya contiene una fuga de datos personales reales |

### 1.1 Hallazgos críticos

| Código | Severidad | Descripción verificada |
|---|---|---|
| `ADV-R03-01` | CRÍTICA | Fuga de datos personales reales en artefactos de R03: **17 nombres + 17 documentos** de docentes UR sin seudonimizar. Causa raíz `ADV-R03-13`: el perfilador `perfilar_fuente_2026_1S.py` emite `top_valores` y `ejemplos` de **todas** las columnas, sin lista de exclusión |
| `ADV-R03-02` | CRÍTICA | La disjunción de particiones propuesta es falsa: **fuga por asignatura**. Sobre la fuente real de 4.275 unidades hay 1.434 asignaturas distintas; **662 asignaturas (81,9 % de las unidades) tienen más de una unidad**, hasta **59 unidades de una misma asignatura**. TRAIN∩TEST comparte una mediana de **291 asignaturas** y una mediana de **1.272 unidades de TRAIN (49,6 %)** pertenecen a asignaturas también presentes en TEST, **pese a que la disjunción de `unidad_id` es cero** |
| `ADV-R03-03` | CRÍTICA | Banco decidible por construcción: sobre la fuente real, **cualquier firma razonable da `I(clase;firma)/H = 1,000` y `discordancia = 0,0000`**; 25 combinaciones etiqueta × firma medidas; `pureza_maxima_firma = 1,0000` en 6 de las 25 combinaciones |
| `ADV-R03-04` | CRÍTICA | El «oráculo» de R02 **no lee la evidencia**: es una tabla fija de probabilidades indexada sólo por `fenotipo_documental`, es decir, **un dado**. El predictor lee la misma variable que la referencia |
| `ADV-R03-05` | CRÍTICA | **No existe control negativo ni prueba de degeneración**: la «métrica perfecta» no sería distinguible de un artefacto. Control propio del auditor: nulo permutado media **0,5003**, p95 **0,5284**, banco real **1,0000** |

### 1.2 Hallazgos ALTA relevantes

| Código | Materia |
|---|---|
| `ADV-R03-07` | Fuga por **docente compartido** (1.193 docentes distintos) y reconstrucción de `Id. Asignatura` desde `Id Actividad`, `Nombre Asignatura` y `Descripción Grupo` (2.227 valores distintos). La verificación correcta son **18 intersecciones** (3 claves × 6 pares), no 6 |
| `ADV-R03-08` | Predictor constante `capacidad_estado` (1 único valor en 1.065 unidades) y **kappa binaria 1,0 conviviendo con 204 discrepancias** concentradas todas en la celda `[INDETERMINADO, NO_INSTITUCIONALIZABLE]`, con 263 no clasificables excluidos |
| `ADV-R03-10` | Configuración de decisión inexistente y banda de indiferencia eliminada *a posteriori* en R02 |
| `ADV-R03-13` | Causa raíz de la PII en el perfilador; el defecto se regenera en cada ejecución |

### 1.3 Hallazgos MEDIA / BAJA

| Código | Materia |
|---|---|
| `ADV-R03-09` | Cifras del diagnóstico sin respaldo: la kappa 0,4441 **no aparece en ningún artefacto de R02** (los reales son binaria 1,0 y ponderada lineal 5×5 0,6145) |
| `ADV-R03-11` | La quinta categoría `INSTITUCIONALIZADO_VERIFICADO` es trivializable |
| `ADV-R03-12` | Carpetas vacías y orden de congelación |
| `ADV-R03-14` | **BATCH 9 declarado sin existir** |

### 1.4 Segunda oleada (auditoría final, `AUDITORIA_ADVERSARIAL_FINAL_R03.json`)

Veredicto de la segunda oleada: **`APRUEBA_CON_CONDICIONES`**; dictamen
`DEMO_CORP_R03_COMPLETA_CON_OBSERVACIONES`. Conteo: 1 CRÍTICA, 2 ALTA, 5 MEDIA y 3 BAJA nuevas.

| Código | Severidad | Hallazgo verificado |
|---|---|---|
| `ADV2-R03-01` | **CRÍTICA** | **Circularidad residual.** `I(clase;disponibles) = 0,511494` — **11 veces** `I(clase;fenotipo) = 0,045228`. El artefacto publicaba otra cantidad (`I(clase;evidencia ∣ fenotipo) = 0,983639`) con `cumple: true`. **El valor correcto es `I(clase;fenotipo ∣ evidencia) = 0,517373 bits`**, frente al criterio declarado de **0,05 bits → `CUMPLE = False`**. 59/250 (23,6 %) de `EVIDENCIA_INSUFICIENTE` se producen por la vía `disponibles`. `I(disponibles_det;fenotipo) = 1,726930` |
| `ADV2-R03-02` | ALTA | El control negativo por permutación **no controla el mecanismo de circularidad realmente presente**: permutar etiquetas destruye la relación `p_corregida ← etiqueta` pero **conserva intacta** la relación `etiqueta ← hechos` que comparten oráculo y predictor |
| `ADV2-R03-03` | ALTA | Pruebas vacuas: P4.5 se titula «prueba unitaria de adjudicación forzada» pero su única aserción es que **no** hay adjudicaciones forzadas; la matriz cita **6 archivos de prueba que no existen** |
| `ADV2-R03-04` | MEDIA | ECE **empeora** en TEST (0,0733 → 0,0906) mientras mejora espectacularmente en TRAIN (0,0972 → 0,0014): la calibración isotónica no generaliza con este tamaño |
| `ADV2-R03-06` | MEDIA | El manifiesto de integridad tiene un hash que no corresponde al archivo declarado (`ACTA_CIERRE_R03.json` figura con `122b7eae…` y su hash real es `57db287f…`) y no cubre el árbol completo |
| `ADV2-R03-07` | MEDIA | `TEST_CIEGO` con n=91: amplitud del IC95 de Wilson para sensibilidad **0,2465**; el conjunto es ciego respecto del ajuste, **no respecto de la selección previa** |
| `ADV2-R03-08` | MEDIA | **Pseudorreplicación**: 1.544 unidades / 644 asignaturas = 2,398; en TEST **3,22 unidades por asignatura**. Los IC tratan n=144 como independiente |

**Estado de los cinco críticos previos** (segunda oleada): `ADV-R03-01/-13` → CERRADO;
`ADV-R03-02/-07` → CERRADO; `ADV-R03-03` → CERRADO; `ADV-R03-04` → **PARCIAL**;
`ADV-R03-05` → CERRADO.

**Limitaciones declaradas por el propio auditor:**

- No re-ejecutó la cadena completa (`ejecutar_r03_completo.py`) para no sobrescribir artefactos sellados.
- No hizo inspección visual humana de las figuras; su verificación de leyendas es **instrumental**.
- No logró reconstruir por qué **15 unidades** `INSTITUCIONALIZADO_VERIFICADO` no muestran ningún documento portador de los hechos exigidos.

---

## 2. Taxonomía de 5 categorías con conteos reales del banco R03

Conteos verificados sobre `01_DATOS\BANCO_R03.csv` (1.544 filas) y coincidentes con
`01_DATOS\METRICAS_DECIDIBILIDAD_R03.json`.

| Categoría | n | Proporción |
|---|---:|---:|
| `NO_INSTITUCIONALIZABLE_EN_ALCANCE_OFERTA` | **397** | 25,71 % |
| `INDETERMINADO` | **396** | 25,65 % |
| `INSTITUCIONALIZABLE_EN_ALCANCE_OFERTA` | **374** | 24,22 % |
| `EVIDENCIA_INSUFICIENTE` | **205** | 13,28 % |
| `INSTITUCIONALIZADO_VERIFICADO` | **172** | 11,14 % |
| **Total** | **1.544** | 100 % |

Entropía de la clase: `H_clase = 2,2422797049995356` bits — verificado en dos artefactos
independientes.

**Advertencia metodológica asociada (D-05).** `INSTITUCIONALIZADO_VERIFICADO` es trivializable
(`ADV-R03-11`) y una kappa binaria de 1,0 convivió con 204 discrepancias porque la métrica
**excluía las categorías no binarias** (`ADV-R03-08`). La plataforma no puede devolver una métrica
binaria sin su objeto `Cobertura`.

---

## 3. Resultados de R03

### 3.1 Métricas por partición

Fuente: `04_ESTADISTICA\RESULTADOS_METRICAS_R03.json`.

| Partición | n evaluado | Positivos | Negativos | AUC |
|---|---:|---:|---:|---:|
| `TRAIN` | **566** | 323 | 243 | **0,7703** |
| `VALIDATION` | **136** | 81 | 58 | **0,7081** |
| `TEST` | **144** | 92 | 54 | **0,6616** |
| `TEST_CIEGO` | **91** | 50 | 42 | **0,6602** |

> **Nota de procedencia.** Las cifras anteriores son **las que fija
> `03_DECISIONES_ARQUITECTURA.md`**. En el mismo artefacto de R03 conviven otras dos lecturas, y
> la discrepancia es en sí un defecto documental ya señalado:
>
> - `n` del bloque de métricas: `TRAIN 566`, `VALIDATION 139`, `TEST 146`, `TEST_CIEGO 92`.
> - `n=136` / `n=144` / `n=91` corresponden al **subconjunto binariamente clasificable**.
> - Tamaños de partición declarados en `MANIFIESTO_PARTICIONES_R03.json`: `923 / 235 / 232 / 154`.
> - AUC del control `C4_train_vs_test`: TRAIN **0,7661646854973309**, TEST **0,6616344605475041**.
> - La auditoría de segunda oleada declara AUC TEST **0,653846** y AUC TEST_CIEGO **0,6520**.
>
> La discrepancia de `n` (1.544 declarado vs 1.143 reportado) **no está reconciliada**. Ver §6.

### 3.2 Umbral operativo

| Atributo | Valor verificado |
|---|---|
| `t*` | **0,640625** |
| Derivado en | **`VALIDATION`** (único) |
| Regla positiva | `p_corregida >= t*` |
| `gamma_sobreconfianza` | 1,35 |
| Contraste de honestidad | Derivarlo en TRAIN daría 0,5625; en TEST 0,5; en TEST_CIEGO 0,5625 → la derivación **es específica de VALIDATION** |
| Coherencia | 0 incoherencias entre `decision_final` y `p_corregida >= t*` sobre las 1.544 unidades |
| Bloques PAV | **47** sobre `n_train_pav = 566` |

### 3.3 Parámetros reproducibles

| Parámetro | Valor |
|---|---|
| Semilla | **20260103** |
| Esquema de partición | `BLOQUEO_POR_ASIGNATURA_Y_DOCENTE` |
| Bloques del grafo | **644** sobre 1.544 unidades |
| Proporciones objetivo | 60 / 15 / 15 / 10 |
| Intersecciones verificadas | **24 = 0** (4 claves × 6 pares), `total_intersecciones_no_vacias: 0`, veredicto `PASA` |
| Réplicas de permutación | **2.000** |
| SHA-256 de la fuente | `47d76e679735f7e3c2e0b7470a3ea5e1eb4a4b61600ed8490800f6268846e1b0` |
| `valores_distintos_p_raw` | 1.161 (global) |
| `valores_distintos_p_corregida` | 13 (global) |

### 3.4 Cobertura binaria

| Métrica | Valor |
|---|---:|
| Total | 1.544 |
| No clasificables | 601 |
| **Cobertura** | **0,6107512953367875 (61,08 %)** |

> `03_DECISIONES_ARQUITECTURA.md` consigna **60,23 %**. La auditoría de segunda oleada consigna
> **0,6023316062176166** con 930 de 1.544 clasificables y 614 no clasificables. El artefacto
> `RESULTADOS_METRICAS_R03.json` contiene `0,6107512953367875` con 601 no clasificables.
> **Las tres cifras no coinciden entre sí.** Se registran tal como aparecen y se marca la
> discrepancia como `NO_VERIFICADO` en cuanto a cuál es la vigente.

**Ninguna unidad clasificable es una muestra aleatoria de la oferta.** Si la clasificabilidad
correlaciona con el fenotipo —y correlaciona, vía `disponibles`— el AUC describe a los
clasificables, no a la oferta.

---

## 4. Los 7 controles vinculantes: umbral y valor medido

Fuente: `PLAN_R03.md` §5 (`:93-102`), `04_ESTADISTICA\CONTROLES_DEGENERACION_R03.json` y
`00_DIAGNOSTICO\INFORME_AGENTE_ADVERSARIAL_R03.md`.

| # | Control | Umbral | Valor medido | Estado |
|---|---|---:|---:|---|
| **C1** | Pureza media por masa | ≤ 0,80 | **0,2791** | **PASA** |
| **C2** | Fracción de pares discordantes | ≥ 0,30 | **0,7804** | **PASA** |
| **C3** | Información mutua normalizada `I(clase;firma)/H` | ≤ 0,60 | **0,0200** | **PASA** |
| **C4** | Exceso sobre azar | ≤ 0,20 | **0,0304** | **PASA** |
| **C5** | `I(clase;fenotipo ∣ evidencia)` | ≤ 0,05 bits | **0,5227** | **NO CUMPLE** |
| **C6** | Intersecciones entre particiones | = 0 | **0** | **PASA** |
| **C7** | n ≥ 30 por categoría en `TEST` | ≥ 30 | **PASA** | **PASA** |

### 4.1 Lectura crítica de cada control

- **C1, C2, C3, C4** — `PASA`. Estos cuatro son los que `PLAN_R03.md` presenta como umbrales de
  decidibilidad y coinciden con la firma oficial `F0_terna_fenotipos` de
  `METRICAS_DECIDIBILIDAD_R03.json`.
- **C5** — **`NO CUMPLE`, y la ronda lo sabe**: el propio artefacto declara
  `"criterio_cumple": false` con el valor **0,5227256095093177** (0,5227 redondeado).
  `PLAN_R03.md` publica otro criterio —`I(clase;evidencia ∣ fenotipo) > 0 → 0,9836`— que **no es
  el criterio declarado**. La segunda oleada fija el valor correcto en **0,517373 bits**
  (`ADV2-R03-01`). Es el **riesgo `R-11`, abierto**.
- **C6** — `PASA` con **24 intersecciones = 0** sobre 4 claves × 6 pares. El informe previo exigía
  **18** (3 claves × 6 pares); la ronda verificó 24. Cierra `ADV-R03-02` y `ADV-R03-07`.
- **C7** — `PASA`. Las cinco categorías presentes en TEST con `n ≥ 30`:
  `INSTITUCIONALIZABLE 56, NO_INSTITUCIONALIZABLE 52, INDETERMINADO 52,
  EVIDENCIA_INSUFICIENTE 36, INSTITUCIONALIZADO_VERIFICADO 36`.
  Contrasta con R02, que tenía **0 unidades en dos categorías**.

### 4.2 Controles adicionales del artefacto

| Control | Criterio | Resultado | Estado |
|---|---|---|---|
| `C1_diversidad_p_raw` | ≥ 50 valores distintos | 1.161 (R01: 8; R02: 290) | PASA |
| `C2_mezcla_bandas` | bandas puras = 0 | 0 puras, 7 mixtas | PASA |
| `C3_pav_sensible` | PAV no invariante | 120/120 retiradas alteran la mezcla | PASA |
| `C4_train_vs_test` | TEST no debe superar a TRAIN | diferencia 0,1045; TEST no mejor | PASA |
| `C5_control_negativo_permutacion` | AUC real > p95 del nulo | real 0,6616 > p95 0,5790 (2.000 réplicas) | PASA con reserva `ADV2-R03-02` |
| `C6_decidibilidad` | los 4 umbrales | los 4 cumplen | PASA |
| `C7_alertas_de_perfeccion` | 0 sospechas | 0 | PASA |

**Veredicto global del artefacto:** `PASA`.

### 4.3 Firmas alternativas evaluadas

Cinco firmas medidas sobre el mismo banco. **Una de ellas FALLA.**

| Firma | `I/H` | Pureza media | Discordantes | Exceso | Veredicto |
|---|---:|---:|---:|---:|---|
| `F0_terna_fenotipos` (oficial) | 0,0172 | 0,2927 | 0,7754 | 0,0356 | PASA |
| `F1_doc_esp` | 0,0095 | 0,2869 | 0,7780 | 0,0298 | PASA |
| `F2_documentos_disponibles` | 0,2094 | 0,4223 | 0,7806 | 0,1652 | PASA |
| `F3_firma_amplia` | 0,4425 | 0,5570 | 0,7815 | **0,2999** | **FALLA** |

> `F2_documentos_disponibles` es precisamente la firma que expone la vía `disponibles` de
> `ADV2-R03-01`: su `I/H` es **12 veces** el de la firma oficial y su exceso sobre azar es
> **4,6 veces** mayor. El banco no es igualmente robusto ante todas las firmas.

---

## 5. Verificaciones que PASARON

Declaradas por la auditoría de segunda oleada. Se transcriben porque delimitan qué **sí** quedó
demostrado.

| Materia | Resultado | Detalle |
|---|---|---|
| Disjunción de particiones | PASA | 24 intersecciones recalculadas desde el banco congelado = 0 todas; 0 discrepancias al recalcular con la semilla declarada |
| Decidibilidad desde el banco congelado | PASA (tol. 1e-6) | `F0`: `I/H=0,019975`, pureza `0,279145`, discordancia `0,780370`, exceso `0,030440`; coincidencia exacta en 4 firmas × 4 métricas |
| PAV ajustado solo en TRAIN | PASA | Reajuste desde cero con TRAIN clasificable (n=559): 47 bloques, idéntico; la máxima diferencia absoluta entre `p_corregida` recalculada y publicada es `0,000e+00` en las 1.544 unidades |
| `t*` derivado solo en VALIDATION | PASA | Youden sobre VALIDATION da `t*=0,640625`, idéntico al declarado y al de SQLite |
| Umbral aplicado == declarado | PASA | Coincidencia al dígito en JSON, configuración y SQLite; 0 incoherencias |
| Control negativo por permutación | PASA con reserva | Reproducido con 2.000 réplicas: real 0,653846, nulo media 0,499207, p95 0,581527 |
| TRAIN ∩ evaluación = 0 | PASA | 0 unidades y 0 asignaturas; los 107 registros de adjudicación no contienen etiqueta, probabilidad ni predicción |
| Circuito ciego y guarda del oráculo | PASA | `MARCADORES_PROHIBIDOS` y `IntentoDeLecturaDeOraculo` efectivamente capturado; 3.088 votos, 3.088 `voto_id` únicos, 1.544 por evaluador |
| Adjudicación solo con discrepancia real | PASA | 107 unidades con discrepancia y exactamente 107 adjudicaciones; 0 votos originales modificados |
| Categorías alcanzables en TEST | PASA | Las 5 categorías con `n ≥ 30` |
| Sin parches de etiquetas a mano | PASA | R02 sí parcheaba (`garantía P3`); R03 no |
| Leyenda obligatoria en figuras | PASA (instrumental) | Inspección visual humana **pendiente** |
| **BATCH 9 ausente** | **CONFIRMADO** | 11 directorios `BATCH*`; no existe `BATCH9` ni variante. `MANIFIESTO_INTEGRIDAD_R03.json` declara `batch9.disponible=false` |
| Reproducibilidad declarada 13/13 | PASA en cuanto al registro | **No** como re-ejecución `end-to-end`: el auditor no re-ejecutó la cadena |

Ronda cerrada con: **30 pruebas PASA, 0 FALLA, 0 REVISAR**; 14 mejoras adversariales propuestas,
14 aceptadas, 14 implementadas.

---

## 6. Deuda abierta

| # | Deuda | Evidencia | Estado |
|---|---|---|---|
| 1 | **R-11 — circularidad residual**: `I(clase;fenotipo ∣ evidencia) = 0,5227 > 0,05` | `METRICAS_DECIDIBILIDAD_R03.json` → `criterio_cumple: false`; `ADV2-R03-01` (CRÍTICA, valor correcto 0,517373) | **ABIERTA / crítica** |
| 2 | **Pseudorreplicación**: 3,22 unidades por asignatura en TEST; 2,398 global | `ADV2-R03-08` (MEDIA) | **ABIERTA** |
| 3 | **Contradicciones C-17 / C-18 sobre la unidad de análisis** | `01_Documental\REGISTRO_CONTRADICCIONES.md:356` y `:369`: coexisten **cuatro formulaciones** distintas de la unidad; el rector fija el concepto y **no resuelve el grano** (351 filas ↔ 216 grupos-actividad; sobrecuente × 1,55) | **ABIERTA / crítica** |
| 4 | **8 decisiones D1–D8 sin firma** | `DECISIONES_V1.md` tabla de firma (`:203-212`): D1…D8 con columnas «Firma» y «Fecha» vacías | **ABIERTA** |
| 5 | **Discrepancia de `n` no reconciliada**: 1.544 declarado vs 1.143 reportado | `MANIFIESTO_PARTICIONES_R03.json` (923/235/232/154) frente a los `n` de las métricas | **ABIERTA** |
| 6 | Discrepancia de cobertura binaria: 60,23 % / 60,233 % / 61,08 % | tres artefactos con tres cifras | **ABIERTA / `NO_VERIFICADO`** |
| 7 | `TEST_CIEGO` con n=91 y amplitud de IC95 = 0,2465 | `ADV2-R03-07` | **ABIERTA** |
| 8 | La calibración isotónica no generaliza: ECE empeora en TEST | `ADV2-R03-04` | **ABIERTA** |
| 9 | Manifiesto de integridad con hash que no verifica y cobertura incompleta | `ADV2-R03-06` | **ABIERTA** |
| 10 | Seis archivos de prueba citados que **no existen** | `ADV2-R03-03` (ALTA) | **ABIERTA** |
| 11 | 15 unidades `INSTITUCIONALIZADO_VERIFICADO` sin documento portador identificable | límite declarado por el auditor | **`NO_VERIFICADO`** |
| 12 | Reproducibilidad 13/13 verificada sólo como consistencia del registro | límite declarado por el auditor | **`NO_SE_PUDO_VERIFICAR`** |
| 13 | Inspección visual humana de las figuras | límite declarado por el auditor | **PENDIENTE** |

---

## 7. Cero resultados empíricos en V8 (por diseño)

Hallazgo **H-09**, `EXISTE_Y_VERIFICADO`.

| Elemento | Estado verificado |
|---|---|
| Resultados empíricos | **0** |
| Flujo humano ejecutado | **NO** |
| Evaluadores humanos reales | **0** (`R-02`, CRÍTICA) |
| `VERDAD_V1.csv` | **NO EXISTE** |
| Fiabilidades empíricas | **NO EXISTEN** |
| Tasas base empíricas | **NO EXISTEN** |
| Columna `probabilidad_fiabilidad` del Excel de diagnóstico | `"NO CALCULABLE — no existe juez ni p_declarada: el experimento no se ejecutó"` |

El acta de cierre de R03 lo declara explícitamente en `no_se_declara`:
`Y_REAL_DISPONIBLE`, `EVALUADORES_REALES_REGISTRADOS`, `CORP_REAL_EVALUADA`,
`CALIBRACION_INSTITUCIONAL_CONFIRMADA`.

**Consecuencia directa — D-09.** La plataforma arranca en modo `SYNTHETIC_ONLY` y **no puede**
declarar validación humana cuando el número de evaluadores humanos reales es cero.

---

## 8. Qué debe construir la plataforma para no repetir estos defectos

Cada defecto verificado se relaciona con la decisión de arquitectura que lo mitiga.

| Defecto verificado en V8 | Evidencia | Decisión que lo mitiga | Cómo lo mitiga en la plataforma |
|---|---|---|---|
| Fuga de PII **en el camino más transitado** (el perfilador) | `ADV-R03-01`, `ADV-R03-13` | **D-04** | Compuerta de escritura en `engines\adversarial\privacy.py`: `verificar_artefacto`, `verificar_perfil` y `perfil_seguro` bloquean la escritura. Incluye **caso positivo** de prueba |
| Disjunción falsa por asignatura compartida | `ADV-R03-02`, `ADV-R03-07` | **D-03** | `construir_particiones` en `leakage.py` agrupa por **componentes conectados** (union-find) y asigna el grupo completo. Si no caben cuatro particiones útiles, **bloquea** en lugar de declarar independencia |
| Comprobación que se detenía en «valores compartidos» | `ADV-R03-02` | **D-03** | `_medir_intersecciones` reporta `valores_compartidos` **y** `unidades_contaminadas` por clave y par; el veredicto depende de la **contaminación efectiva** |
| Banco decidible por construcción | `ADV-R03-03` | **D-02** | `evaluar_decidibilidad` en `controls.py` es **puerta bloqueante**: `I/H ≤ 0,60`, pureza ≤ 0,80, discordantes ≥ 0,30, exceso ≤ 0,20 |
| Referencia circular / oráculo que es un dado | `ADV-R03-04`, `ADV2-R03-01` | **D-02**, **REQ-04** | `evaluar_circularidad` mide `I(clase;fenotipo ∣ evidencia)` contra 0,05 bits y emite `ADV-CIR-01` con severidad `critico` |
| Métrica perfecta indistinguible de artefacto | `ADV-R03-05` | **D-02** | `evaluar_degeneracion` (8 alertas `ADV-DEG-*`) y `permutacion_etiquetas` (2.000 réplicas, semilla 20260103) |
| Control negativo que no controla el mecanismo presente | `ADV2-R03-02` | **D-02** | `consolidar_informe` agrega controles; un solo `BLOQUEA` impide congelar. La permutación se acompaña de la circularidad condicional, no la sustituye |
| Métrica binaria sin cobertura | `ADV-R03-08` | **D-05** | `ResultadoMetrica` exige `Cobertura` como campo **obligatorio** (`contracts.py`); no existe constructor sin ella |
| Quinta categoría trivializable | `ADV-R03-11` | **D-05** | La compuerta de autoridad del producto impide asignar `INSTITUCIONALIZADO_VERIFICADO` por apariencia; `CATEGORIA_SINTETICA` está reservada y `validar_categorias_conocidas` impide mezclarla |
| Pseudorreplicación / IC demasiado estrechos | `ADV2-R03-08`, `R-11` | **D-08** | `bootstrap_metrica` remuestrea **grupos completos** por defecto cuando hay agrupamiento; `tamano_efectivo()` reporta nominal y efectivo |
| Ajuste con TEST | Diseño de R03 | **D-02** | `ajustar_pav` y `derivar_umbral` **rechazan** particiones distintas de `TRAIN`/`VALIDATION`; `TrazabilidadTransformacion` prohíbe `TEST` en transformaciones que afectan decisiones |
| Declarar validación humana sin humanos | `H-09` | **D-09** | `_v_evaluadores_humanos` y `_v_sin_datos_reales_sin_autorizacion` en `lifecycle.py`; seis estados de evaluación separados |
| Declarar integraciones inexistentes | `ADV-R03-14`, `H-07` | **D-07** | Prohibición documentada: toda afirmación de integración debe apuntar a un archivo real y verificable. **`BATCH 9` no existe y no se declara** |
| Manifiesto con hash que no verifica | `ADV2-R03-06` | **D-06**, **D-10** | Reimplementación limpia con hash canónico contrastado contra `BATCH0\HASH\hash_canonico.py` |
| Pruebas vacuas y archivos citados inexistentes | `ADV2-R03-03` | **D-10.5** | `pytest`, y regla: toda prueba debe ejercer la ruta que afirma cubrir |
| 113 rutas absolutas y duplicación | `H-06` | **D-06** | Reimplementación con paquete instalable; contraste numérico contra los módulos verificados de V8 |
| Conteos de pruebas hardcodeados | `verificar_todo.py:18-33` | **D-10.5** | `pytest` elimina los conteos fijos |
| Cero resultados empíricos leídos como hallazgo | `H-09` | **D-09**, **D-01** | Modo sintético marcado de extremo a extremo; tensión de alcance declarada en `docs/11_LIMITACIONES_CONOCIDAS.md` |

---

## 9. Lo que NO se pudo verificar

| # | Elemento | Clasificación |
|---|---|---|
| 1 | Cuál de las tres cifras de cobertura binaria (60,23 % / 60,233 % / 61,08 %) es la vigente | `NO_VERIFICADO` |
| 2 | Reconciliación entre 1.544 declarado y 1.143 reportado | `NO_VERIFICADO` |
| 3 | Las 15 unidades `INSTITUCIONALIZADO_VERIFICADO` sin documento portador | `NO_VERIFICADO` |
| 4 | Reproducibilidad `end-to-end` de la cadena de R03 (13/13) | `NO_SE_PUDO_VERIFICAR` |
| 5 | Inspección visual humana de las figuras de R03 | `NO_SE_PUDO_VERIFICAR` (pendiente) |
| 6 | Procedencia y autoría de los scripts internos `_aud*_r03_*.py` | `NO_SE_PUDO_VERIFICAR` |
| 7 | Contenido de la skill `skill-rol-integracion-batch9-r03` | `NO_SE_PUDO_VERIFICAR` |
| 8 | Si `R-11` tiene solución dentro del diseño actual del generador | `NO_SE_PUDO_VERIFICAR` — es `REQ-04`, decisión del investigador |
| 9 | Existencia de `BATCH9` | **Verificado como AUSENTE**; no es un `NO_SE_PUDO_VERIFICAR` |

**Este documento no declara BATCH 9.** El lote máximo existente es `BATCH8_INTEGRACION`.
