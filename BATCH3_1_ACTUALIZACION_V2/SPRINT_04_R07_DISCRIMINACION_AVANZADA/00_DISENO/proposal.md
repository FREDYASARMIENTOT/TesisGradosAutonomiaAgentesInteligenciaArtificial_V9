# Proposal — sprint-04-r07-discriminacion-avanzada

**Repositorio:** `TesisGradosAutonomiaAgentesInteligenciaArtificial_V9`
**Sprint:** `SPRINT_04_R07_DISCRIMINACION_AVANZADA`
**Ronda:** `R07` · **Ronda anterior:** `R06` / `R06A`
**Estado:** `R07_DISENO_PROPUESTO_PENDIENTE_APROBACION` — **no implementado**

---

## Why

R06 ejecutó correctamente un procedimiento cuyo diseño impedía obtener
discriminación. La auditoría sobre sus artefactos originales —no sobre resúmenes—
mide la causa raíz:

| Medición | Valor | Fuente |
|---|---|---|
| Correlación de cada juez con `Y_ref_simulada` | −0,058 a +0,083 | `auditoria_r07_diagnostico_r06.py` |
| AUC de la combinación ajustada en TRAIN+VALIDATION, medida en TEST | **0,4625 / 0,3650** | Idem |
| Unidades cuya decisión cambia al cambiar solo la semilla | **30/30 en los 4 roles** | `auditoria_r07_aleatoriedad.py` |
| AUC de la decisión de autoridad contra la referencia | **1,0000 exacto** | `auditoria_r07_diagnostico_r06.py` |
| Evidencia de origen que predice la referencia | ninguna alcanza AUC 0,59 | `auditoria_r07_senal_origen.py` |

**La referencia de R06 es un sorteo.** Cada rol aplica `rng.choice` sobre tablas de
probabilidad constantes; la autoridad usa solo tres reglas con tablas fijas. Dentro
de una regla, la decisión no depende de la evidencia.

El AUC ≈ 0,53 no es un fallo de modelado: es la consecuencia matemática de evaluar
predictores contra una etiqueta aleatoria. Ningún ajuste de pesos, umbrales o
modelos puede corregirlo.

**Corolario:** R07 debe empezar por la referencia, no por el modelo.

---

## What Changes

### 1. Referencia independiente con oráculo determinista

Se crea `ORACULO_REFERENCIA_R07`: una rúbrica determinista, versionada y
publicable que produce `Y_ref_R07` a partir de evidencias observables.

**Corrige el defecto A1/A2:** la referencia deja de ser función determinista de la
decisión de autoridad. Se exige tasa de discrepancia > 0 y correlación < 1,0, ambas
publicadas.

**Corrige el defecto A4:** la verificación de independencia se amplía. En R06 solo
se probaba contra los cinco jueces; ahora se prueba contra **todos** los flujos,
incluidos H-SIM, H+A y la autoridad.

**Límite declarado y medido.** El estudio de viabilidad
(`estudio_viabilidad_r07.py`) muestra que una rúbrica sobre datos institucionales
alcanza AUC 0,9638 en validación cruzada. Pero la verificación de honestidad
(`verificacion_honestidad_r07.py`) demuestra que es **tautológico**: `creditos`
sola da AUC 0,9229 contra esa rúbrica, y una regla de dos banderas acuerda 0,8723.

Además se midió una **relación inversa** con el uso real: prevalencia de rúbrica
0,533 en unidades con ocupación sobre la mediana, frente a 0,963 en las de
ocupación baja. La rúbrica candidata aprueba menos lo que más se usa.

Por eso R07 se compromete a corregir la rúbrica, medir su relación con el uso y
**no presentar el AUC institucional como validación**.

### 2. Dos escenarios separados

| Escenario | Naturaleza | Objetivo |
|---|---|---|
| **A** — Datos institucionales derivados | Hasta 100 unidades reales, referencia por rúbrica | Sin objetivo numérico; se declara tautológico |
| **B** — Benchmark sintético controlado | Regla generadora independiente y conocida | **AUC ≥ 0,90** |

**Prohibido agregar sus métricas o presentar B como rendimiento institucional.**

### 3. Rediseño de los cinco jueces

Los jueces pasan de medir suficiencia formal a medir las **dimensiones de la
rúbrica**. Se eliminan las características constantes (cuatro evidencias tienen
`distintos=1` en 4.274 unidades). Cada juez declara varianza, correlación con la
referencia y aporte individual.

**Corrige:** J2 y J4 correlacionaban 0,89–0,91 entre sí (redundancia medida).

### 4. Sustitución de la ponderación fija

`PESOS_JUECES` y `PESOS_ROLES` se reemplazan por selección de modelo con
TRAIN+VALIDATION. Se comparan al menos cuatro estrategias: mejor juez individual,
regresión logística regularizada, combinación ponderada ajustada y modelo simple.

**Fundamento:** la combinación aprendida de R06 resultó peor que el azar.

### 5. Desactivación de la comparación de flujos

H-SIM alcanza AUC 0,8699 **porque pondera a la autoridad**, y la referencia de R06
**es** la autoridad. La comparación no es informativa. Se sustituye por una
comparación entre **iteraciones del discriminador**.

### 6. Protocolo de evaluación adaptado a N=100

Partición 60/20/20 deja 20 unidades en TEST. Se adopta **validación cruzada
anidada** (5×3) sobre datos de desarrollo, con ciego reservado si el balance lo
permite y evaluado **una sola vez**.

**Corrige:** R06 consumió TEST en la promoción de R06A.

### 7. Regla de calibración verificable

La regularización por `n_min_bloque` **nunca actuó** en R06 (`n_min_bloque=0`,
`fusiones=0` en ambos periodos). Se sustituye por un criterio verificable, cuya
activación se publica.

**Corrige:** declarar una regularización inoperante crea la impresión de un control
que no existe.

---

## Capabilities

### New Capabilities

- `oraculo-referencia-independiente`: rúbrica determinista, versionada y
  verificablemente independiente de todos los flujos.
- `benchmark-sintetico-controlado`: regla generadora independiente con
  verificación de no fuga por permutación.
- `discriminador-r07`: selección de modelo en desarrollo con ciego reservado.
- `dataset-derivado-trazable`: linaje, versión, hash y transformaciones.

### Modified Capabilities

- `simulacion-decisiones-humanas`: la probabilidad de los roles pasa a depender de
  la evidencia.
- `evaluacion-calibracion-oferta`: la calibración deja de ser el centro; se separa
  de la discriminación y se añade un criterio de activación verificable.
- `particiones-experimentales`: se añade validación cruzada anidada y ciego único.

### Removed Capabilities

- `comparacion-flujos-hsim-aia-ha`: retirada por circularidad demostrada
  (AUC(autoridad) = 1,0000).

---

## Impact

### Archivos nuevos (previstos)

```
BATCH3_1_ACTUALIZACION_V2/SPRINT_04_R07_DISCRIMINACION_AVANZADA/
  00_DISENO/      8 documentos (esta fase)
  01_ORACULO/     ORACULO_REFERENCIA_R07 + rúbrica versionada
  02_ALGORITMO/   Jueces rediseñados + discriminador
  03_DATASETS/    Dataset derivado + benchmark sintético + manifiestos
  04_RESULTADOS/  Los diez pasos
  05_ITERACIONES/ Iteraciones 0 a 3
  06_GRAFICAS/    Curvas ROC, PR, calibración, bootstrap
  07_EXPORTACIONES/ Excel de trazabilidad
  08_INFORMES/    Ejecutivo, científico, limitaciones, matriz, cierre
  09_AUDITORIA/   Auditoría adversarial por iteración
  10_PRESENTACION/ PPTX con notas

PLATAFORMA_VALIDACION_EXPERIMENTAL_TESIS/
  engines/r07/            Oráculo, benchmark y discriminador (núcleo)
  app/services/r07_*.py   Adaptador, ejecutor y exportación
  tests/r07/              Pruebas unitarias, integración y no fuga
```

### Archivos protegidos

- R01–R06 y R06A completos.
- `10_RefeConten` completo.
- `openspec/specs/**`.
- `SPRINT_04_EVOLUCION_METODOLOGICA` y `sprint-04-evolucion-skills-frontend`.
- `engines/skills_evolution/`.
- Bóveda de seudonimización.

---

## Riesgos

| # | Riesgo | Control |
|---|---|---|
| 1 | Presentar AUC alto institucional como validación | Etiquetado separado; se declara tautológico |
| 2 | Circularidad de la nueva referencia | Prueba A1–A4 antes de comparar; detiene el experimento |
| 3 | Fuga en el benchmark | Permutación → AUC ≈ 0,5 |
| 4 | N=100 insuficiente | Estudio de estimabilidad previo; CV anidada |
| 5 | Sobreajuste por iteraciones | Tres máximo; selección solo en desarrollo |
| 6 | Optimizar el número en lugar del método | Condiciones de rechazo declaradas antes |
| 7 | Rúbrica que contradice el uso | Medición y declaración obligatorias |

---

## Criterios de aceptación

Detalle completo en
`SPRINT_04_R07_DISCRIMINACION_AVANZADA/00_DISENO/CRITERIOS_ACEPTACION_R07.md`.

Esenciales: referencia independiente demostrada · no fuga por permutación ·
escenarios separados · ciego evaluado una sola vez · versiones rechazadas
conservadas · métricas no aplicables explicadas · sin validación humana ni
institucional declarada.

---

## What is NOT changing

- No se modifica ninguna fuente de `10_RefeConten`.
- No se alteran R01–R06 ni sus resultados.
- No se reescribe la historia de rondas anteriores.
- No se publican datos personales ni información institucional sensible.
- No se ejecuta `git push` ni reescritura de historia.
- No se modifica el change `sprint-04-evolucion-skills-frontend`.

---

## Estado

**Este change NO está implementado.** Se redacta en la fase de diseño y queda
pendiente de aprobación del investigador. La ejecución requiere la instrucción
explícita `AUTORIZO EJECUTAR R07`.
