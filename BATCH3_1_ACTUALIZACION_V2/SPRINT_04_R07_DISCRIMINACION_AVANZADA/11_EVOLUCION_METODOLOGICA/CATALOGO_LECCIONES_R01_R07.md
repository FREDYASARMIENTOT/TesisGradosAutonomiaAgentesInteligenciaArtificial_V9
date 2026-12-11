# CATÁLOGO DE LECCIONES ACUMULADAS — R01 a R07

**Repositorio:** `TesisGradosAutonomiaAgentesInteligenciaArtificial_V9`
**Motor:** `SKILL_RIE-1.0.0` · **Ronda incorporada:** `R07`
**Fecha:** 2026-12-10 · **Idioma:** español de Colombia (es-CO)

---

## 1. Resumen

| Medición | Antes de R07 | Después de R07 |
|---|---:|---:|
| Lecciones en el catálogo | **34** | **44** |
| Lecciones inválidas | 0 | **0** |
| Familias cubiertas | 10 (+1 de dominio) | 10 (+1 dominio, +6 de R07) |
| Veredicto de `verificar_catalogo_completo()` | PASA | **PASA** |

**Fuente de verdad en disco:** `PLATAFORMA_VALIDACION_EXPERIMENTAL_TESIS/artifacts/evolucion/LECCIONES_ACUMULADAS.json`
(campo `n_lecciones` = 44, 44 registros, sin identificadores duplicados).

Las 34 lecciones de R01–R06 **no se modificaron**: `persistir_lecciones` conserva el
registro previo cuando el identificador ya existe. La incorporación es estrictamente
aditiva.

---

## 2. Las diez lecciones incorporadas de R07

| ID | Familia | Título | Clasificación | `obs.` | Generalizable |
|---|---|---|---|---:|---|
| `L-R07-01` | REFERENCIA | Una referencia que es función determinista de la autoridad hace circular cualquier comparación de flujos | `LIMITACION_METODOLOGICA` | 1 | no |
| `L-R07-02` | AGENTES | Un juez con varianza pero correlación nula con la referencia no aporta discriminación | `REGLA_GENERALIZABLE` | 2 | sí |
| `L-R07-03` | CALIBRACION | Calibrar no es discriminar: PAV puede mejorar Brier y ECE sin mover el AUC | `REGLA_GENERALIZABLE` | 2 | sí |
| `L-R07-04` | METRICAS | La constante trivial (prevalencia de TRAIN) puede empatar con el combinado y debe publicarse siempre | `REGLA_GENERALIZABLE` | 2 | sí |
| `L-R07-05` | FUGA | Un AUC institucional alto es tautológico: `creditos` sola alcanza 0,9229 contra una rúbrica que la usa | `LIMITACION_METODOLOGICA` | 1 | no |
| `L-R07-06` | TEMPORALIDAD | `inscritos` y la ocupación son evidencia POSTERIOR: no predicen una decisión previa | `REGLA_GENERALIZABLE` | 2 | sí |
| `L-R07-07` | ETICA | Las entrevistas son reconstrucción cualitativa, NO evaluación humana de unidades | `LIMITACION_METODOLOGICA` | 2 | sí |
| `L-R07-08` | UMBRALES | Cuatro umbrales contradictorios (10 / 85 % / 40 % / 16-25) sin jerarquía | `LIMITACION_METODOLOGICA` | 1 | no |
| `L-R07-09` | REFERENCIA_SEMANTICA | Prohibido elevar el peso de ocupación para forzar la rúbrica (corrige «peso 1,5») | `LIMITACION_METODOLOGICA` | 1 | no |
| `L-R07-10` | AGENTES_CORE | Reutilizar un motor no es reescribirlo: configurar, no duplicar | `REGLA_GENERALIZABLE` | 2 | sí |

---

## 3. Correspondencia de campos exigidos por el encargo

El encargo nombra los campos en inglés y el motor los nombra en español. **No se
renombró ningún campo**, porque renombrar identificadores rompería el catálogo
persistido y las pruebas existentes. La correspondencia se declara en un solo lugar
(`guardas_r07.py::EQUIVALENCIA_CAMPOS`) y se expone mediante
`ficha_leccion_r07(leccion_id)`.

| Campo del encargo | Campo del motor | Ejemplo (`L-R07-05`) |
|---|---|---|
| `lesson_id` | `leccion_id` | `L-R07-05` |
| `origin_round` | `ronda` | `R07` |
| `artifact_hash` | `artefacto_origen` | `SPRINT_04_R07_.../00_DISENO/MATRIZ_MEJORAS_R06_R07.md::4` |
| `family` | (derivado) | `FUGA` |
| `scope` | `alcance` | `GENERAL` |
| `reproducibility` | (derivado) | `REPRODUCIBLE_CON_SCRIPT_verificacion_honestidad_r07` |
| `status` | `clasificacion` | `LIMITACION_METODOLOGICA` |
| `affected_skill` | `skills_afectadas` | `["diseno-experimental-ia", "discernimiento-institucional-recursivo"]` |
| `regression_test` | (derivado) | `test_l_r07_05_auc_institucional_no_se_publica_como_validacion` |
| `investigator_approval` | (derivado) | `PENDIENTE_APROBACION_INVESTIGADOR` |

---

## 4. Procedencia: qué se pudo verificar y qué no

### 4.1 Estado real de R07

**R07 no se ha ejecutado.** Sus directorios de trabajo están **vacíos**, verificado en
disco:

```
00_DISENO          → 8 documentos (lleno)
01_ORACULO         → vacío
02_ALGORITMO       → vacío
03_DATASETS        → vacío
04_RESULTADOS      → vacío
05_ITERACIONES     → vacío
06_GRAFICAS        → vacío
07_EXPORTACIONES   → vacío
08_INFORMES        → vacío
09_AUDITORIA       → vacío
10_PRESENTACION    → vacío
```

### 4.2 Consecuencia sobre `artifact_hash`

**No se inventó ningún hash.** Cada `artifact_hash` apunta a un artefacto **de diseño o
de auditoría que existe físicamente**, o al marcador explícito
`PENDIENTE_EJECUCION_R07`. En la incorporación actual **ninguna** lección usó el
marcador: las diez se apoyan en documentos que existen en disco.

| Lección | Artefacto citado | ¿Existe? |
|---|---|---|
| `L-R07-01` | `00_DISENO/DIAGNOSTICO_AUDITORIA_R06_R07.md` §4.3 | sí |
| `L-R07-02` | `00_DISENO/DIAGNOSTICO_AUDITORIA_R06_R07.md` §4.1 y §4.4 | sí |
| `L-R07-03` | `SPRINT_03_R06.../03_RESULTADOS/RESULTADOS_PAV_R06.json` | sí |
| `L-R07-04` | `SPRINT_03_R06.../08_AUDITORIA/AUDITORIA_ADVERSARIAL_R06.md` | sí |
| `L-R07-05` | `00_DISENO/MATRIZ_MEJORAS_R06_R07.md` §4 | sí |
| `L-R07-06` | `00_DISENO/DIAGNOSTICO_AUDITORIA_R06_R07.md` §4.1 | sí |
| `L-R07-07` | `00_DISENO/AUTOPROMPT_R07.md` §1 | sí |
| `L-R07-08` | `00_DISENO/AUTOPROMPT_R07.md` y `design.md` | sí |
| `L-R07-09` | `00_DISENO/design.md` §D4 | sí |
| `L-R07-10` | `00_DISENO/MATRIZ_MEJORAS_R06_R07.md` §1-9 | sí |

> **Pendiente declarado.** Cuando R07 se ejecute, cada lección deberá sustituir su
> artefacto de diseño por el **hash SHA-256 del artefacto de resultado** real. Hasta
> entonces, la trazabilidad de R07 es de diseño, no de ejecución, y así queda
> declarado.

---

## 5. Distribución por familia

### 5.1 Familias históricas (R01–R06) — sin cambios

| Familia | Lecciones |
|---|---|
| UNIDAD | `L-UNIDAD-001`, `L-UNIDAD-002` |
| EVIDENCIA | `L-EVIDENCIA-001`, `L-EVIDENCIA-002` |
| REFERENCIA | `L-REFERENCIA-001` … `L-REFERENCIA-012` |
| TEMPORALIDAD | `L-TEMPORAL-001`, `L-TEMPORAL-002` |
| CALIBRACION | `L-CALIBRACION-001`, `L-CALIBRACION-002` |
| PAV | `L-PAV-001` … `L-PAV-004` |
| CORP | `L-CORP-001`, `L-CORP-002` |
| BOOTSTRAP | `L-BOOTSTRAP-001`, `L-BOOTSTRAP-002` |
| AGENTES | `L-AGENTES-001` … `L-AGENTES-003` |
| GENERALIZACION | `L-GENERALIZACION-001` |
| DOMINIO_OFERTA_ACADEMICA | `L-DOMINIO-001`, `L-DOMINIO-002` |

### 5.2 Familias nuevas de R07

| Familia | Descripción | Lección |
|---|---|---|
| `FUGA` | Fuga de etiqueta y tautología del AUC institucional | `L-R07-05` |
| `METRICAS` | Métricas y líneas base obligatorias | `L-R07-04` |
| `ETICA` | Ética de la evidencia cualitativa | `L-R07-07` |
| `UMBRALES` | Jerarquía y contradicción de umbrales | `L-R07-08` |
| `REFERENCIA_SEMANTICA` | Semántica de la referencia frente al uso operativo | `L-R07-09` |
| `AGENTES_CORE` | Reutilización del núcleo existente | `L-R07-10` |

Además, R07 aporta lecciones a cuatro familias ya existentes: `REFERENCIA`
(`L-R07-01`), `AGENTES` (`L-R07-02`), `CALIBRACION` (`L-R07-03`) y `TEMPORALIDAD`
(`L-R07-06`).

---

## 6. Guardas nuevas (aditivas)

El módulo `guardas_r07.py` **añade** comprobaciones. No modifica la firma ni la
semántica de ninguna guarda existente de `motor.py`.

| # | Guarda | Qué impide |
|---|---|---|
| 1 | Procedencia obligatoria | Un `artifact_hash` que no sea un artefacto real ni el marcador de pendiente |
| 2 | Sin generalización prematura | Declarar `generalizable=True` con una sola observación |
| 3 | Unicidad | Identificadores duplicados o que colisionen con R01–R06 |
| 4 | Cobertura de familias | Una familia declarada de R07 sin ninguna lección |
| 5 | Las diez lecciones del encargo | Omitir cualquiera de `L-R07-01` … `L-R07-10` |
| 6 | Prueba de regresión declarada | Una lección sin prueba que la verifique |
| 7 | Aprobación declarada | Una lección crítica sin estado de aprobación del investigador |

### 6.1 La guarda del motor NO se debilitó

El encargo advierte que un `generalizable=True` con una sola observación es
**correctamente rechazado**. Se respetó: **la lección se corrigió, no la regla.**

Cuatro lecciones de R07 se declaran con `observaciones = 1` y
`generalizable = False`, y se documenta el motivo en el propio código:

- `L-R07-01`: el hallazgo 240/240 es de la auditoría de R06, todavía no observado de
  nuevo en una ronda ejecutada.
- `L-R07-05`: el 0,9229 es un estudio de honestidad previo; R07 aún no lo replicó.
- `L-R07-08`: la contradicción de umbrales se verifica por lectura documental.
- `L-R07-09`: la instrucción «peso 1,5» se corrige por lectura documental.

La prueba `test_la_guarda_de_una_observacion_sigue_rechazando` comprueba de forma
explícita que la regla del motor **sigue rechazando** ese caso, para que nadie pueda
debilitarla en el futuro «para que R07 pase».

---

## 7. Trazabilidad de la incorporación

| Elemento | Ruta |
|---|---|
| Lecciones nuevas | `PLATAFORMA_VALIDACION_EXPERIMENTAL_TESIS/engines/skills_evolution/lecciones_r07.py` |
| Guardas nuevas | `PLATAFORMA_VALIDACION_EXPERIMENTAL_TESIS/engines/skills_evolution/guardas_r07.py` |
| Exportaciones del paquete | `PLATAFORMA_VALIDACION_EXPERIMENTAL_TESIS/engines/skills_evolution/__init__.py` |
| Pruebas de regresión | `PLATAFORMA_VALIDACION_EXPERIMENTAL_TESIS/tests/skills/test_lecciones_r07.py` |
| Catálogo persistido | `PLATAFORMA_VALIDACION_EXPERIMENTAL_TESIS/artifacts/evolucion/LECCIONES_ACUMULADAS.json` |
| Documentación | este directorio `11_EVOLUCION_METODOLOGICA/` |

**Ninguna lección de R07 está aprobada.** Las diez declaran
`investigator_approval = PENDIENTE_APROBACION_INVESTIGADOR`. La promoción de
instrucciones metodológicas críticas es una decisión humana, y el motor la exige.
