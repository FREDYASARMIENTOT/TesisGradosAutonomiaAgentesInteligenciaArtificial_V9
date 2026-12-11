# CHANGELOG — Skills y evolución metodológica

**Motor:** `SKILL_RIE-1.0.0` · **Repositorio:** `TesisGradosAutonomiaAgentesInteligenciaArtificial_V9`
**Idioma:** español de Colombia (es-CO)

Este changelog registra los cambios **aprobados** en las skills y en las
capacidades metodológicas. No se borra ninguna entrada: la historia es parte del
artefacto.

---

## [SKILL_RIE-1.0.0] — 2026-12-10 — Motor de mejora autorrecursiva

**Tipo:** capacidad nueva (nivel D) · **Estado:** IMPLEMENTADO · **Aprobación:** no
requiere (es una herramienta, no una instrucción metodológica)

### Añadido

- `engines/skills_evolution/motor.py` — ciclo de ocho etapas con guardas de calidad.
- `engines/skills_evolution/lecciones.py` — catálogo de 34 lecciones de R01–R06.
- `app/services/evolucion_metodologica.py` — servicio de publicación.
- Rutas `/api/evolucion/*` (8 rutas, aditivas).
- Vista `13. Evolución metodológica` en el frontend, con cinco paneles.

### Guardas implementadas y verificadas por prueba

| Guarda | Prueba |
|---|---|
| Lección sin evidencia no valida | `test_leccion_sin_evidencia_no_supera_validacion` |
| Una observación no basta para generalizar | `test_leccion_con_una_observacion_no_puede_ser_generalizable` |
| No se aprueba sin pruebas de regresión | `test_no_puede_aprobarse_sin_pruebas_de_regresion` |
| No se aprueba sin auditoría adversarial | `test_no_puede_aprobarse_sin_auditoria_adversarial` |
| Una propuesta refutada no se promueve | `test_una_propuesta_refutada_no_puede_promoverse` |
| Lo crítico exige aprobación humana | `test_una_instruccion_critica_exige_aprobacion_humana` |
| La historia de lecciones se conserva | `test_persistir_no_sobrescribe_lecciones_anteriores` |
| Se detectan contradicciones entre propuestas | `test_se_detectan_dos_propuestas_que_aspiran_a_la_misma_version` |

---

## [LECCIONES-R01-R06] — 2026-12-10 — Catálogo inicial

**Tipo:** memoria metodológica · **Estado:** VALIDADO (`verificar_catalogo` → PASA)

### Añadido

34 lecciones con evidencia medida, cubriendo las diez familias exigidas:

| Familia | Lecciones |
|---|---|
| Unidad de análisis | `L-UNIDAD-001`, `L-UNIDAD-002` |
| Evidencia ausente ≠ negativa | `L-EVIDENCIA-001`, `L-EVIDENCIA-002` |
| Referencias independientes | `L-REFERENCIA-001` … `L-REFERENCIA-012` |
| Temporalidad | `L-TEMPORAL-001`, `L-TEMPORAL-002` |
| Calibración | `L-CALIBRACION-001`, `L-CALIBRACION-002` |
| PAV | `L-PAV-001` … `L-PAV-004` |
| CORP | `L-CORP-001`, `L-CORP-002` |
| Bootstrap | `L-BOOTSTRAP-001`, `L-BOOTSTRAP-002` |
| Agentes | `L-AGENTES-001` … `L-AGENTES-003` |
| Generalización | `L-GENERALIZACION-001` |
| Dominio (oferta) | `L-DOMINIO-001`, `L-DOMINIO-002` |

### Origen de las lecciones

- **R05 y anteriores:** 11 lecciones de los informes y auditorías heredados.
- **R06 (ejecución):** 15 lecciones de mediciones propias del sprint.
- **R06 (auditoría adversarial):** 8 lecciones de los hallazgos del auditor.

---

## [CALIBRACION-PAV-CORP] — propuesta `PM-001` — **APROBADA**

**Versión:** 1.x → 1.(x+1) · **Lección de origen:** `L-PAV-003`
**Aprobación humana:** sí (instrucción metodológica crítica)

### Problema

El calibrador isotónico emitía niveles de probabilidad **0 y 1**. Con una sola
observación contraria fuera de muestra, el término de Log Loss se dispara.

### Evidencia

| Medición | Antes | Después |
|---|---:|---:|
| Log Loss de J5 (2026-1S) | 3,1769 | **0,5809** |
| Log Loss de J4 (2026-1S) | 1,1255 | **0,4610** |
| Log Loss de J5 (2026-1E, puro vs regularizado) | 1,7817 | **0,3677** |
| Niveles acotados (2026-1S) | — | 4 (cotas 0,81–0,89) |

### Cambio propuesto

Acotar la escalera con el suavizado de Laplace `(k+1)/(n+2)`, derivado del tamaño
del bloque de ajuste, y regularizar por tamaño mínimo de bloque con `n_min_bloque`
seleccionado **solo con TRAIN y VALIDATION**.

### Casos de prueba

1. La escalera no emite 0 ni 1.
2. La monotonía no decreciente se preserva.
3. Ninguna observación se elimina ni ninguna etiqueta se modifica.

### Resultado

- Pruebas de regresión: **PASA**
- Auditoría adversarial: **NO REFUTADA**
- Aprobación del investigador: **sí**

### Corrección posterior dentro de la misma línea

- `L-REFERENCIA-011`: se distingue **colapso** de **rango estrecho**. El calibrador
  del combinado cubre solo 0,076 de rango pero mejora el ECE de 0,1872 a 0,0102:
  declararlo `NO_CALIBRABLE` habría descartado un calibrador válido.
- `L-REFERENCIA-012`: la reconstrucción de bloques se corrige para agrupar por
  **nivel** y no por `x`, porque `transformar` interpola y la escalera repite
  niveles en varios puntos.

---

## [ESTADISTICA-BOOTSTRAP] — propuesta `PM-002` — **EN_PRUEBAS**

**Lección de origen:** `L-BOOTSTRAP-002` · **Requiere HITL:** sí

### Problema

Aceptar una mejora por su valor puntual sin comprobar la incertidumbre.

### Cambio propuesto

Exigir que el intervalo de confianza de la diferencia **no contenga el cero** para
declarar la mejora.

### Resultado

- Pruebas de regresión: **PASA** (1/1)
- Auditoría adversarial: **REFUTADA** — hallazgo CRÍTICO: *«el criterio podría
  rechazar mejoras reales con n pequeño»*
- Estado: **EN_PRUEBAS**, no promovida

### Lección derivada

El criterio es correcto como **condición de declaración**, no como condición de
**utilidad**: una mejora puntual real con muestra insuficiente debe declararse
`NO_CONCLUYENTE`, no `RECHAZADA`. Se propone reformular antes de promover.

---

## Defectos corregidos durante R06 (código, no skills)

Estos cambios están en el motor de R06 y **generan lecciones** para el catálogo:

| Defecto | Corrección | Lección |
|---|---|---|
| `tasa_desacuerdo` dividía entre 3 con 4 pares | Denominador = unidades × pares; acotado a [0,1] | `L-AGENTES-002` |
| `frecuencia_observada` mezclaba TRAIN y TEST | Dos campos separados y declarados | `L-REFERENCIA-012` |
| Reconstrucción de bloques perdía 391 de 400 observaciones | Agrupar por nivel, no por `x` | `L-REFERENCIA-012` |
| Ausencia de evidencia superaba al uso observado | Atenuación de la señal por cobertura | `L-EVIDENCIA-002` |
| Bucle de fusión sin tope degradaba el calibrador | Tope de iteraciones y mínimo de bloques | `L-REFERENCIA-006` |
| Degeneración solo detectaba colapso total | Detección de colapso **y** rango estrecho, con tipo | `L-REFERENCIA-011` |
| Decisión registrada sin reglas | Reglas `SIM-SA-005`/`006` y guarda en el simulador | `L-AGENTES-002` |
| El volcado descartaba lo calculado | Publicación completa sin recortes | `L-REFERENCIA-006` |

---

## Pendiente de propuesta (no propuesto aún)

Doce lecciones de la auditoría de R06 **aún no tienen propuesta formal**: el
procedimiento exige que se generen al cerrar el sprint, no durante la ejecución.
Se propondrán para R07:

- `L-REFERENCIA-003`: referencia derivada de un solo rol (circularidad de flujos).
- `L-REFERENCIA-004`: colapso del calibrador no es azar.
- `L-REFERENCIA-005`: el AUC no puede variar bajo transformación monótona.
- `L-REFERENCIA-007`: el criterio de aceptación no se evalúa sobre TEST.
- `L-REFERENCIA-008`: superar la línea base constante es la condición mínima.
- `L-REFERENCIA-009`: congelar el árbol durante la auditoría.
- `L-REFERENCIA-010`: una prueba que no reproduce el defecto no demuestra la
  corrección.

---

## Cómo se agrega una entrada

1. Ejecutar el cierre de la ronda:
   `POST /api/evolucion/cierre-ronda?ronda=R07`
2. Generar la propuesta con su lección de origen y su evidencia.
3. Ejecutar las pruebas de regresión.
4. Solicitar la auditoría adversarial a un agente distinto.
5. Si es crítica, obtener aprobación del investigador.
6. Publicar: el motor escribe la ficha de versión y este changelog.
7. **La skill canónica se modifica solo con autorización explícita.**

---

## Registro de versiones publicadas

| Fecha | Skill | Versión anterior | Versión nueva | Estado |
|---|---|---|---|---|
| 2026-12-10 | `SKILL_RIE` | (no existía) | 1.0.0 | IMPLEMENTADO |
| 2026-12-10 | `calibracion-pav-corp` | 1.x | 1.(x+1) | APROBADA |
| 2026-12-10 | `estadistica-bootstrap` | 1.x | 1.(x+1) | EN_PRUEBAS |
