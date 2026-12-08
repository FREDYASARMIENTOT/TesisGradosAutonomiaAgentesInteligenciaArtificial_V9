# LÍNEA BASE R04 — Estado histórico y qué se conserva

**Proyecto:** `TesisGradosAutonomiaAgentesInteligenciaArtificial_V9`
**Ronda del reintento:** `SPRINT_03_SIMULACION_CORP_2026-1S_R04_REINTENTO_01`
**Ronda auditada de referencia:** `SPRINT_03_SIMULACION_CORP_2026-1S_R04` (V8)
**Fecha UTC:** 2026-12-08 · **Idioma:** español (es-CO) · **Política:** DSH-ES-GLOBAL-001

---

## 1. Verificación de cifras históricas

La instrucción exige **comprobar** las cifras antes de reutilizarlas. Resultado:

| Cifra histórica declarada | Verificado en el artefacto de R04 | Veredicto |
|---|---|---|
| 31.944 actividades | **31.944** | ✅ coincide |
| 4.274 unidades de oferta | **4.274** | ✅ coincide |
| 1.433 grupos independientes | **1.433** asignaturas | ✅ coincide |
| Cinco roles F1–F5 | 5 roles implementados | ✅ coincide |
| AUC TEST experimento A = 0,5914 | **0,5914** IC95 [0,5428; 0,6309] | ✅ coincide |
| ECE TEST antes de calibrar = 0,2707 | **0,2707** | ✅ coincide |
| ECE posterior = 0,0288 | **0,0288** | ✅ coincide |
| 14/14 pruebas de aceptación | **14/14** | ✅ coincide |
| 5/5 mutantes | 5/5 **pero 4 por aserción y 1 por excepción** | ⚠️ mal calificado |
| 238/238 hashes | artefacto declara **259**; el informe cita 238 | ❌ tres generaciones |
| Cero evaluadores humanos reales | **0** — `EVALUACION_HUMANA_NO_DISPONIBLE` | ✅ coincide |
| `INSTITUCIONALIZADO_VERIFICADO` sin instancias | **0 instancias**, declarada inalcanzable | ✅ coincide |

**Conclusión:** las cifras de RESULTADOS son fiables; las cifras de INTEGRIDAD
(hashes, archivos) derivaron a tres generaciones distintas y **no se reutilizan**.

---

## 2. Correcciones que el reintento CONSERVA

Heredadas de R04 y de su enmienda de cierre:

| Práctica | Estado en el reintento |
|---|---|
| Seudonimización HMAC-SHA256 | ✅ claves independientes por dominio |
| Bóveda con DPAPI | ✅ fuera del árbol de trabajo |
| Ausencia de docente = `DOC_SIN_ASIGNAR` | ✅ con control que falla si se viola |
| Referencia sintética separada de la predicción | ✅ archivos distintos |
| Contratos congelados antes de datos | ✅ |
| PAV ajustado solo en TRAIN | ✅ |
| Umbral solo en VALIDATION | ✅ |
| TEST y TEST_CIEGO sin ajuste | ✅ |
| Bootstrap por grupos | ✅ por unidad |
| Auditoría adversarial independiente | ✅ |

**Mejora adicional del reintento:** las particiones se agrupan por **unidad**, de
modo que **todas las versiones de una misma oferta caen en la misma partición**.
R04 no tenía versiones; el reintento sí, y sin este agrupamiento habría fuga entre
versiones de la misma unidad.

---

## 3. Hallazgos históricos y su tratamiento en el reintento

| ID | Hallazgo | Estado histórico | Tratamiento en el reintento |
|---|---|---|---|
| R2-R04-01 | `_validar_campos_firma` ciega a su argumento | CERRADO | Validación estricta desde el diseño |
| R2-R04-02 | Etiqueta de umbral falsa | CERRADO | Estados de umbral declarados con sus campos de soporte |
| R2-R04-03 | Ausencia de docente como identidad | CERRADO | Control en el origen que **aborta** si ocurre |
| ADV-R04-03 | Categoría 5 fabricada por sorteo | CERRADO | El reintento **no emite** esa categoría: exige evidencia institucional real |
| **ADV-R04-07** | Criterio de H0 in-falsable (compara contra el máximo) | **ABIERTO** | **CORREGIDO**: contraste preespecificado con valor-p empírico y vector nulo crudo |
| **ADV-R04-08** | Cifra citada no reproducía | CERRADO_PARCIAL | Se declaran **tres universos de filas** explícitos |
| ADV-R04-05 | Mutantes vacuos en pruebas de rol | CERRADO_PARCIAL | Mutantes que **mutan el motor** y exigen detección por aserción |
| **ADV-R04-09 / V9-ADV03** | Contradicción artefacto vs informe en experimento B | **ABIERTO** | **RESUELTO**: ver §4 |
| **V9-ADV04** | Dos cifras para el componente mayor del experimento C | **ABIERTO** | **RESUELTO**: ver §4 |
| R3-R04-01 | El verificador escribía en el árbol | ABIERTO | Verificación separada de generación y de sellado |
| R3-R04-03 | Manifiesto sellaba artefactos volátiles | ABIERTO | Hash canónico que ignora marcas de tiempo |
| V9-ADV01 | `ERROR` contaba como ejecutable en mutantes | ABIERTO | `ERROR` se trata como **no detección** |

---

## 4. Contradicciones resueltas en el diagnóstico

### V9-ADV03 — El experimento B y sus intersecciones por asignatura

**Contradicción reportada.** El artefacto de particiones registraba para el
experimento B intersecciones **no nulas por asignatura** (152, 162, 116, 93, 67,
61 — total 651), mientras el informe publicaba `asignatura 0/6`.

**Verificación independiente ejecutada.** Recalculé las 18 intersecciones desde el
parquet crudo:

| Nivel | No nulas | Suma |
|---|---|---|
| unidad | 0/6 | 0 |
| **asignatura** | **6/6** | **651** |
| docente | 6/6 | 308 |

**Fuente de verdad: el ARTEFACTO.** El informe estaba equivocado.

**Causa raíz.** El experimento B bloquea por **docente**. Que dos particiones
compartan asignaturas no es un defecto: es **consecuencia necesaria** del diseño.
Una asignatura puede tener varios docentes; al bloquear por docente, esos docentes
caen en particiones distintas y la asignatura queda compartida. Publicar
`asignatura 0/6` era **imposible por construcción**.

**Regla que se adopta en el reintento:** cada experimento declara **qué clave
bloquea** y **qué coincidencia residual admite por diseño**, con su cifra medida.
Nunca se publica un cero que el diseño no puede producir.

### V9-ADV04 — El componente mayor del experimento C

**Contradicción.** El informe y el README publicaban cifras distintas.

**Verificación.** El artefacto `RESULTADO_PARTICIONES_R04.json` registra:

| Campo | Valor |
|---|---|
| `experimento_C_simultaneo.componente_mayor` | **1.603** (37,51 %) |
| `bloqueo_simultaneo.componente_mayor` | 555 (12,99 %) |

Los dos campos **no son contradictorios: miden cosas distintas** en momentos
distintos del cómputo:

- `bloqueo_simultaneo` (555) es la medición **previa** a la corrección del token
  de ausencia, conservada como traza histórica.
- `experimento_C_simultaneo` (1.603) es la medición **vigente** tras la corrección.

**Fuente de verdad: el campo vigente (1.603 / 37,51 %).** La cifra 12,99 %
corresponde a un estado superado.

**Regla que se adopta en el reintento:** los artefactos publican **un solo** valor
vigente por métrica; los valores superados van a un bloque `historico` rotulado,
nunca en campos que un lector pueda confundir con el estado actual.

---

## 5. Lo que el reintento NO puede heredar

| Elemento | Motivo |
|---|---|
| Las cifras de integridad de R04 | Derivaron a tres generaciones |
| El criterio anticircularidad con umbral 0,20 | No lo produce ninguna simulación; es convención heredada |
| La comparación con flujo humano | R04 no tuvo evaluadores; el reintento **tampoco** |
| La categoría `INSTITUCIONALIZADO_VERIFICADO` | Exige evidencia institucional real, no simulable |

---

## 6. Advertencia de alcance del reintento

El reintento **simula** el ciclo institucional (coordinador, secretaría, registro).
Eso permite estudiar el **proceso**, pero **no** constituye:

- validación humana real;
- validación institucional real;
- evidencia de que el proceso ocurrió en la institución.

Los actores son `SIMULACION_SINTETICA`. Ninguna cifra del reintento se presenta
como medición de la institución.
