# SKILLS DEL PROYECTO — Inventario, arquitectura por capas y versionamiento

**Repositorio:** `TesisGradosAutonomiaAgentesInteligenciaArtificial_V9`
**Sprint:** `SPRINT_04_EVOLUCION_METODOLOGICA_Y_FRONTEND`
**Motor:** `SKILL_RIE-1.0.0` (SKILL_RECURSIVE_IMPROVEMENT_ENGINE)
**Fecha:** 2026-12-10 · **Idioma:** español de Colombia (es-CO)

---

## 1. Inventario inicial verificado

Inspección real del disco. **No se inventó ninguna ruta.**

| Skill | Ubicación física | Versión | Bytes | Nivel | Estado | Acción |
|---|---|---|---:|---|---|---|
| `discernimiento-institucional-recursivo` | `.agents/skills/discernimiento-institucional-recursivo/SKILL.md` | 1.0.0 | 24.001 | B | Activa | **Actualizar** |
| `openspec` | `.agents/skills/openspec/SKILL.md` | 1.0 | 3.558 | B | Activa | Conservar |
| `openspec-propose` | `.agents/skills/openspec-propose/SKILL.md` | 1.0 | 16.637 | B | Activa | Conservar |
| `openspec-apply-change` | `.agents/skills/openspec-apply-change/SKILL.md` | 1.0 | 11.242 | B | Activa | Conservar |
| `openspec-archive-change` | `.agents/skills/openspec-archive-change/SKILL.md` | 1.0 | 17.989 | B | Activa | Conservar |
| `openspec-explore` | `.agents/skills/openspec-explore/SKILL.md` | 1.0 | 23.408 | B | Activa | Conservar |
| `openspec-sync-specs` | `.agents/skills/openspec-sync-specs/SKILL.md` | 1.0 | 15.761 | B | Activa | Conservar |
| `openspec-update-change` | `.agents/skills/openspec-update-change/SKILL.md` | 1.0 | 11.249 | B | Activa | Conservar |

**Recursos asociados de la skill de discernimiento** (18 archivos):

- `references/` — 9 documentos: arquitectura, lecciones R01–R04, modelo de
  construcción de juicio, protocolos de bootstrap, evaluación agéntica, evaluación
  humana, HITL, mejora recursiva y PAV/CORP.
- `templates/` — 8 plantillas: contrato de discernimiento, fichas de experimento y
  de versión, informes de auditoría y CORP, registros de ejecución, evidencia e
  intervención humana.
- `tests/SKILL_ACCEPTANCE_TESTS.md` — 16 KB de pruebas de aceptación.

### Skills globales fuera del repositorio (`~/.dsh/skills/`)

9 skills de propósito general (Anahata, Superagente, despliegue, Office, etc.).
**No se modifican**: son de alcance global y ajenas a la tesis.

### Hallazgos del inventario

| # | Hallazgo | Impacto |
|---|---|---|
| H1 | **Versiones en formato no uniforme**: `"1.0.0"` frente a `"1.0"` | No comparables entre sí |
| H2 | **Ninguna skill declara lecciones incorporadas** | El conocimiento de R01–R06 no se acumula |
| H3 | **Ninguna skill declara dependencias** | No puede evaluarse el impacto de un cambio |
| H4 | **Ninguna skill declara casos de prueba ejecutables** | No hay control de regresión |
| H5 | **No existe skill rectora de investigación** | Sin contexto general de la tesis |
| H6 | **No existe skill de aprendizaje y mantenimiento** | Sin ciclo de mejora |

---

## 2. Arquitectura por capas

### Nivel A — Skill rectora de investigación

| Identificador | Estado | Responsabilidad |
|---|---|---|
| `tesis-arquitectura-investigacion-recursiva` | **PROPUESTA** | Contexto general de la tesis: hipótesis, objetivos, decisiones metodológicas, artefactos, limitaciones y evolución de las rondas |

**No contiene** reglas técnicas de ningún caso de estudio. Su función es orientar a
las demás.

> **Estado: PROPUESTA, no promovida.** Crear una skill nueva es una decisión
> metodológica crítica que exige aprobación del investigador. El motor la deja
> preparada; no la escribe en `.agents/skills/`.

### Nivel B — Skills metodológicas especializadas

| Identificador | Estado real | Notas |
|---|---|---|
| `discernimiento-institucional-recursivo` | **EXISTE** (v1.0.0) | Debe absorber las 32 lecciones de R01–R06 |
| `openspec` + 6 sub-skills | **EXISTEN** (v1.0) | Conservar; el trabajo spec-driven ya está cubierto |
| `diseno-experimental-ia` | **PROPUESTA** | Diseño de particiones, criterios congelados, reserva de TEST |
| `evaluacion-humana-agentes-hitl` | **PROPUESTA** | Flujos humano, agéntico e híbrido con intervención registrada |
| `calibracion-pav-corp` | **PROPUESTA** | PAV, regularización, CORP, línea base constante |
| `estadistica-bootstrap` | **PROPUESTA** | Remuestreo agrupado, intervalos, comparación pareada |
| `arquitectura-multiagente` | **PROPUESTA** | Roles, jueces, diversidad de señal, trazabilidad |
| `evaluacion-adversarial` | **PROPUESTA** | Refutación, pruebas de regresión, congelamiento del árbol |
| `trazabilidad-evidencias-institucionales` | **PROPUESTA** | Procedencia, temporalidad, privacidad |
| `documentacion-cientifica-tesis` | **PROPUESTA** | Informes, limitaciones, matriz de aceptación |

**Decisión de diseño:** no se crean las nueve skills propuestas en esta ronda. Se
declaran como propuestas y se crea **una sola** skill nueva de nivel D, que es la
que resuelve el problema real medido: la ausencia de un ciclo de aprendizaje. Crear
nueve skills sin contenido verificado produciría duplicación, que es justamente lo
que el enunciado prohíbe.

### Nivel C — Configuración por dominio y ronda

| Elemento | Estado | Ubicación |
|---|---|---|
| Perfil de oferta académica | **EXISTE** | `app/services/oferta_contratos.py` |
| Configuración R06 | **EXISTE** | `engines/simulation/contratos.py` |
| Fichas de ronda | **EXISTE** | `app/services/evolucion_metodologica.py::RONDAS` |

Las reglas del dominio **no contaminan** las skills generales: viven en el perfil,
y existe una prueba automatizada de la separación.

### Nivel D — Aprendizaje y mantenimiento

| Identificador | Estado | Responsabilidad |
|---|---|---|
| `SKILL_RECURSIVE_IMPROVEMENT_ENGINE` | **IMPLEMENTADO** | Ciclo de ocho etapas: capturar, interpretar, clasificar, proponer, probar, auditar, promover, publicar |

Es la única capacidad nueva de esta ronda. Vive en
`engines/skills_evolution/` y está cubierta por **24 pruebas**.

---

## 3. Esquema de versionamiento

Toda skill pasa a declarar los quince campos siguientes:

| # | Campo | Obligatorio |
|---|---|---|
| 1 | Identificador | Sí |
| 2 | Nombre | Sí |
| 3 | Versión | Sí |
| 4 | Propósito | Sí |
| 5 | Alcance | Sí |
| 6 | Dependencias | Sí |
| 7 | Entradas | Sí |
| 8 | Salidas | Sí |
| 9 | Instrucciones | Sí |
| 10 | Restricciones | Sí |
| 11 | Casos de prueba | Sí |
| 12 | Lecciones incorporadas | Sí |
| 13 | Cambios respecto a la versión anterior | Sí |
| 14 | Fecha | Sí |
| 15 | Estado y evidencia de aprobación | Sí |

### Reglas de versionamiento

1. **No se borran versiones anteriores.** Cada versión produce una ficha
   `VERSION_<skill>_<version>.json`.
2. **La versión anterior se conserva intacta.** El motor escribe la ficha y el
   changelog; **no reescribe** la skill canónica.
3. **Incremento semántico**: cambio de instrucción metodológica → versión menor;
   corrección de redacción → parche.
4. **Toda versión nueva cita la lección que la motiva** y el artefacto de origen.

---

## 4. Memoria histórica de rondas

| Ronda | Periodo | Referencia | Limitación principal | Lecciones |
|---|---|---|---|---|
| R01 | no disponible | — | — | 3 |
| R02 | 2026-1E | — | — | 2 |
| R03 | 2026-1E | — | — | 2 |
| R04 | 2026-1S | — | — | 2 |
| R05 | 2026-1S y 2026-1E | `Y_REFERENCIA_SINTETICA` | `EVALUACION_HUMANA_NO_DISPONIBLE` | 9 |
| R06 | 2026-1S y 2026-1E | `Y_REF_SIMULADA` | `VALIDACION_HUMANA_REAL_PENDIENTE` | 22 |

**Total: 40 asignaciones de lección a rondas** sobre un catálogo de 32 lecciones
únicas (varias lecciones aplican a más de una ronda).

**Regla de inmutabilidad:** una lección nueva puede modificar la forma de trabajar
en rondas futuras, pero **no** puede cambiar retrospectivamente los resultados ya
publicados.

---

## 5. Contenido de las 32 lecciones

Distribuidas en las diez familias exigidas:

| Familia | Lecciones | Nº |
|---|---|---:|
| Unidad de análisis y granularidad | `L-UNIDAD-001`, `L-UNIDAD-002` | 2 |
| Evidencia ausente frente a negativa | `L-EVIDENCIA-001`, `L-EVIDENCIA-002` | 2 |
| Referencias independientes | `L-REFERENCIA-001` … `L-REFERENCIA-010` | 10 |
| Temporalidad de las evidencias | `L-TEMPORAL-001`, `L-TEMPORAL-002` | 2 |
| Calibración probabilística | `L-CALIBRACION-001`, `L-CALIBRACION-002` | 2 |
| PAV y regresión isotónica | `L-PAV-001` … `L-PAV-004` | 4 |
| CORP y métricas | `L-CORP-001`, `L-CORP-002` | 2 |
| Bootstrap | `L-BOOTSTRAP-001`, `L-BOOTSTRAP-002` | 2 |
| Mejora de agentes | `L-AGENTES-001` … `L-AGENTES-003` | 3 |
| Generalización | `L-GENERALIZACION-001` | 1 |
| **Específicas de dominio** (oferta académica) | `L-DOMINIO-001`, `L-DOMINIO-002` | 2 |

**Verificación:** `verificar_catalogo()` → **PASA** (32 válidas, 0 inválidas,
0 familias faltantes).

### Clasificación por alcance

| Clasificación | Nº |
|---|---:|
| `REGLA_GENERALIZABLE` | 25 |
| `ERROR_DE_IMPLEMENTACION` | 3 |
| `LIMITACION_METODOLOGICA` | 4 |

---

## 6. Cómo se incorporan las lecciones (proceso)

**Ninguna lección se incorpora automáticamente a una skill canónica.** El
procedimiento es:

1. La lección se extrae de una medición o de un artefacto y se valida
   (`validar_leccion`).
2. Se identifica la skill afectada.
3. Se genera una **propuesta** con problema, cambio, evidencia, efecto esperado,
   riesgo de regresión, casos de prueba y criterio de aceptación.
4. Se ejecutan las **pruebas de regresión**.
5. Un agente distinto realiza la **auditoría adversarial**.
6. Se **promueve** sólo si: pruebas en verde, auditoría no refutada y, si es
   crítica, aprobación del investigador.
7. Se **publica**: ficha de versión y changelog. La skill canónica se modifica
   únicamente con autorización explícita.

---

## 7. Estado de las propuestas tras R06

| Propuesta | Skill | Estado | Motivo |
|---|---|---|---|
| Añadir acotación de Laplace y mínimo de bloque | `calibracion-pav-corp` | **APROBADA** (con aprobación del investigador) | Corrige la explosión del Log Loss |
| Exigir que el intervalo no contenga el cero | `estadistica-bootstrap` | **EN_PRUEBAS** | Refutada en auditoría: el criterio podría rechazar mejoras reales con n pequeño |

Doce lecciones adicionales de la auditoría de R06 quedan **pendientes de
propuesta**: se propondrán al cerrar el sprint, no durante la ejecución.

---

## 8. Lo que este sprint NO hace

- **No crea skills nuevas** en `.agents/skills/` sin autorización. La skill rectora
  y las nueve metodológicas quedan **propuestas**.
- **No modifica** la skill canónica existente: escribe fichas de versión y
  changelog.
- **No elimina** ninguna skill ni versión anterior.
- **No fusiona** skills existentes: las de OpenSpec tienen responsabilidades
  distintas y verificadas.
- **No publica** en Git sin autorización.

---

## 9. Trazabilidad

| Afirmación | Artefacto |
|---|---|
| Inventario de 8 skills | `GET /api/evolucion/skills` |
| 32 lecciones con evidencia | `engines/skills_evolution/lecciones.py` |
| Catálogo verificado PASA | `verificar_catalogo()` |
| Lecciones persistidas | `artifacts/evolucion/LECCIONES_ACUMULADAS.json` |
| Motor de ocho ciclos | `engines/skills_evolution/motor.py` |
| 24 pruebas del motor | `tests/skills/test_motor_evolucion.py` |
| 14 pruebas de API | `tests/skills/test_api_evolucion.py` |
