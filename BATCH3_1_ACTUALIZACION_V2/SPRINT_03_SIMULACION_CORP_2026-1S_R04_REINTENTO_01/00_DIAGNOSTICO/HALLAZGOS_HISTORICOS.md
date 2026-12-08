# HALLAZGOS HISTÓRICOS — Tratamiento en el reintento

**Proyecto:** `TesisGradosAutonomiaAgentesInteligenciaArtificial_V9`
**Ronda:** `SPRINT_03_SIMULACION_CORP_2026-1S_R04_REINTENTO_01`
**Fecha UTC:** 2026-12-08 · **Idioma:** es-CO · **Política:** DSH-ES-GLOBAL-001

---

## Regla de lectura

Un hallazgo **no se declara cerrado porque exista un documento que lo prometa**. Se
declara cerrado cuando existe una **prueba ejecutada** que lo demuestra, o cuando el
diseño lo hace **estructuralmente imposible**.

Estado posible: `CERRADO_CON_PRUEBA` · `CERRADO_POR_DISEÑO` · `DECLARADO_COMO_LIMITACION`
· `ABIERTO` · `NO_APLICA_AL_REINTENTO`.

---

## 1. Hallazgos de R04 y su estado en el reintento

### 1.1 Críticos de la oleada 2 (cerrados en R04)

| ID | Hallazgo | Estado en el reintento | Evidencia |
|---|---|---|---|
| R2-R04-01 | `_validar_campos_firma` ciega a su argumento | `NO_APLICA` | El reintento no usa firmas de campo; valida por rúbrica con evidencia declarada |
| R2-R04-02 | Etiqueta de umbral falsa | `CERRADO_POR_DISEÑO` | Los umbrales son **parámetros de rúbrica declarados** (A=0,45 · B=0,55), no derivados ni reetiquetados |
| R2-R04-03 | Ausencia de docente como identidad | `CERRADO_CON_PRUEBA` | `P03_ausencia_no_identidad` — 15.832 ausencias = 15.832 nulos; 0 tokens HMAC parecen ausencia |

### 1.2 Abiertos o parciales en R04

| ID | Hallazgo | Estado en el reintento | Evidencia |
|---|---|---|---|
| **ADV-R04-07** | Criterio de H0 in-falsable (compara contra el máximo) | **`CERRADO_CON_PRUEBA`** | Se sustituyó por **contraste de permutación preespecificado** con valor-p empírico, 200 réplicas fijadas antes del análisis, error de Monte Carlo y **vector nulo crudo publicado** |
| ADV-R04-08 | Cifra citada no reproducía; nulos ambiguos | `CERRADO_CON_PRUEBA` | El inventario declara **tres universos de filas** explícitos: brutas (31.945), tras descartar columnas no informativas (31.945), útiles (31.944) |
| ADV-R04-05 | Mutantes vacuos en pruebas de rol | `CERRADO_CON_PRUEBA` | 5 mutantes que **mutan el motor** y exigen detección **por aserción**; `ERROR` no cuenta como detección |
| R2-R04-12 | Directorios vacíos | `CERRADO_POR_DISEÑO` | Se verifica que ningún directorio del diseño quede vacío |

### 1.3 Hallazgos de la oleada 3

| ID | Hallazgo | Estado en el reintento | Evidencia |
|---|---|---|---|
| **R3-R04-01** | El verificador escribía en el árbol mientras afirmaba no hacerlo | **`CERRADO_POR_DISEÑO`** | **Fases separadas**: `manifiestos_rt01.py` (escribe) y `verificar_rt01.py` (**solo lectura**, no escribe ningún archivo) |
| **R3-R04-03** | El manifiesto sellaba artefactos volátiles | **`CERRADO_CON_PRUEBA`** | **Hash canónico** que neutraliza campos de tiempo. Prueba: regenerar figuras → 1 hash crudo cambia, **0 canónicos** cambian → sello **PASA** |
| R3-R04-02 | Cifras del informe en tres generaciones | `CERRADO_CON_PRUEBA` | `P25_reproducibilidad` recalcula la prevalencia y la compara con el publicado: coinciden |

### 1.4 Hallazgos latentes de V9

| ID | Hallazgo | Estado en el reintento | Evidencia |
|---|---|---|---|
| **V9-ADV01** | `ERROR` contaba como mutante ejecutable | **`CERRADO_POR_DISEÑO`** | El conteo exige `detectado_por_aserciion`; un `ERROR` se registra como `NO_DETECTA` y **falla el veredicto** |
| **V9-ADV03** | Contradicción artefacto vs informe en experimento B | **`CERRADO_CON_PRUEBA`** | Ver §2 |
| **V9-ADV04** | Dos cifras del componente mayor en experimento C | **`CERRADO_POR_DISEÑO`** | Ver §2 |
| V9-ADV02 | La remediación post-auditoría no fue auditada por un tercero | `DECLARADO_COMO_LIMITACION` | El reintento **sí** somete su trabajo a auditoría adversarial independiente |

---

## 2. Contradicciones resueltas (detalle)

### V9-ADV03 — El experimento B y sus intersecciones

**Verificación ejecutada por recálculo independiente** sobre el parquet crudo de R04:

| Nivel | Intersecciones no nulas | Suma |
|---|---|---|
| unidad | 0/6 | 0 |
| **asignatura** | **6/6** | **651** |
| docente | 6/6 | 308 |

**Fuente de verdad: el ARTEFACTO.** El informe publicaba `asignatura 0/6`, que era
**imposible por construcción**: el experimento B bloquea por **docente**, y una
asignatura con varios docentes queda necesariamente compartida entre particiones.

**Regla adoptada en el reintento:** cada experimento declara qué clave bloquea y qué
coincidencia residual admite por diseño, con su cifra medida. **Nunca se publica un cero
que el diseño no puede producir.**

**Aplicación concreta:** en el reintento **la partición se agrupa por UNIDAD**, no por
asignatura ni por docente. Por eso la coincidencia residual de asignatura y de docente
existe y **se publica**; lo que se garantiza con cero es la **fuga de unidad**
(`P18_fuga_particiones`: 0 unidades en dos particiones).

### V9-ADV04 — El componente mayor del experimento C

**Verificación:** el artefacto de R04 contiene **dos campos distintos**:

| Campo | Valor | Qué mide |
|---|---|---|
| `bloqueo_simultaneo.componente_mayor` | 555 (12,99 %) | medición **previa** a la corrección del token de ausencia |
| `experimento_C_simultaneo.componente_mayor` | **1.603 (37,51 %)** | medición **vigente** |

No eran contradictorios: medían **momentos distintos**. El defecto era de **presentación**
—dos campos vigentes a la vez—, no de cálculo.

**Regla adoptada en el reintento:** un solo valor vigente por métrica. Los valores
superados van a un bloque `historico` rotulado, nunca a un campo que pueda confundirse
con el estado actual.

---

## 3. Defectos detectados DURANTE el reintento (propios)

Se documentan porque **ocultarlos sería repetir el error que la auditoría señaló en R04**.

| ID | Defecto propio | Causa raíz | Corrección | Prueba |
|---|---|---|---|---|
| RT01-01 | El PAV degeneraba con señales de pocos valores únicos: los bins por cuantiles compartían valor y los rangos `[p_min, p_max]` se **solapaban**, dejando la interpolación indefinida y el **ECE sin cambiar** tras calibrar | La rúbrica produce puntajes **discretos** (3–8 valores únicos); el agrupamiento por cuantiles sobre observaciones no respeta los valores | Agrupar por **valor único** → rangos **disjuntos**; fronteras por punto medio | `P20_pav` exige monotonía **y** rangos disjuntos |
| RT01-02 | El ECE de TEST salía **idéntico** al de antes de calibrar | El motor ajustaba el PAV **dentro** del bucle de particiones y descartaba el resultado de TRAIN, de modo que TEST nunca se calibraba | El PAV se ajusta **una vez** en TRAIN y se aplica **sin reajuste** | ECE TEST: **0,4097 → 0,0175** |
| RT01-03 | `P12_ajuste_oferta` reportaba 1.358 «sobrescrituras» de versión | **Criterio de la prueba mal especificado**: comparaba los conjuntos *globales* de orígenes y derivadas, y contaba como sobrescritura que la versión derivada del ciclo N sea el origen del ciclo N+1 — que es la **cadena correcta** | El criterio pasa a ser: `derivada != origen` en cada ajuste, y ninguna derivada con más de un origen | `P12`: 5.025 ajustes, **0** derivadas iguales a su origen, **0** con múltiples orígenes |
| RT01-04 | La ruta de la fuente dejó de resolverse | La carpeta `RefeConten` se **renombró** a `10_RefeConten` | Resolución por **candidatos** con verificación de **SHA-256** antes de usar; si ninguno verifica, se usa el existente para que el verificador reporte el hash real | `P01` + verificación de fuente |

**Nota sobre RT01-03.** Es importante distinguir un **defecto del objeto** de un **defecto
de la prueba**. Aquí la prueba estaba mal especificada: describía como fallo algo que es el
comportamiento correcto de una cadena de corrección. Corregir la prueba **no** encubre el
objeto, porque la verificación resultante es **más estricta** (exige unicidad de versión
derivada y distinción respecto del origen). Se documenta explícitamente para que el auditor
pueda comprobarlo.

---

## 4. Lo que el reintento NO declara

| Declaración | Motivo |
|---|---|
| `VALIDACION_HUMANA_REAL` | Los actores son `SIMULACION_SINTETICA` |
| `VALIDACION_INSTITUCIONAL_REAL` | La fuente es una oferta, no un registro de uso |
| `INSTITUCIONALIZADO_VERIFICADO` | Exige evidencia institucional real de uso y autoridad: **no se emite** |
| Integración de BATCH 9 | El lote no existe |
| Superioridad de un flujo | No se declara ganador sin evidencia |

---

## 5. Limitaciones que permanecen abiertas

| ID | Limitación | Consecuencia |
|---|---|---|
| L1 | No hay evaluadores humanos reales | El flujo humano es **simulado**; no hay comparación humano-vs-máquina |
| L2 | No hay independencia de modelo | El auditor es el mismo modelo: independencia **de método**, no de modelo |
| L3 | La referencia es sintética | Los falsos positivos/negativos se miden contra el oráculo, no contra verdad institucional |
| L4 | Los escenarios no son representativos de frecuencias reales | El banco de desafío **no** estima prevalencia institucional de novedades |
| L5 | Los umbrales de rúbrica son convenciones | Marcados `REGLA_SIMULADA_NO_VERIFICADA` |
| L6 | El ciclo es simulado | No hay evidencia de que el proceso ocurra así en la institución |

Cada limitación se marca con su identificador en los informes finales.
