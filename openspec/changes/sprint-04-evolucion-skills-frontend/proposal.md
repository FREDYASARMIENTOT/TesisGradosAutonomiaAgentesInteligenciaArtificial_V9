# Proposal — sprint-04-evolucion-skills-frontend

**Repositorio:** `TesisGradosAutonomiaAgentesInteligenciaArtificial_V9`
**Sprint:** `SPRINT_04_EVOLUCION_METODOLOGICA_Y_FRONTEND`
**Alcance:** skills de investigación, motor de mejora autorrecursiva, plataforma web
**Estado:** propuesto

---

## Why

Las rondas R01–R06 produjeron **conocimiento metodológico que hoy sólo existe
disperso**: en informes de cierre, en auditorías, en encabezados de módulos y en el
historial de conversaciones. Las skills del repositorio no lo incorporan.

Estado verificado antes de intervenir:

| Elemento | Estado medido |
|---|---|
| Skills en `.agents/skills/` | **8** (1 de discernimiento, 7 de OpenSpec) |
| Skills con versión declarada | 8 (formato no uniforme: `"1.0.0"` y `"1.0"`) |
| Lecciones incorporadas a las skills | **0 verificables** |
| Motor de versionamiento de skills | **NO EXISTE** |
| Pruebas de regresión de skills | **NO EXISTEN** |
| Panel de evolución en el frontend | **NO EXISTE** |
| Rutas de API de evolución | **NO EXISTEN** (0 de 60 rutas) |

Consecuencias concretas:

1. **El conocimiento no se acumula.** Una sesión nueva de DSH Desktop no sabe que
   los jueces sin varianza destruyen la calibración, ni que PAV puede empeorar el
   resultado fuera de muestra, ni que un intervalo que contiene el cero declara la
   mejora inconclusa. Cada ronda puede repetir el mismo defecto.
2. **No hay control de calidad de las skills.** Nada impide que una skill
   incorpore una regla ambigua, contradictoria o metodológicamente incorrecta.
3. **La evolución no es visible.** El frontend muestra experimentos y artefactos,
   pero no cómo ha evolucionado el método ni qué se aprendió en cada ronda.
4. **No hay versión ni reversibilidad.** Sin versionamiento no puede compararse una
   versión anterior con una nueva ni revertirse un cambio.

R06 aportó, además, **cinco defectos reales corregidos** y **24 lecciones con
evidencia**: material suficiente para demostrar que el ciclo de aprendizaje puede
operar sobre hechos medidos y no sobre opiniones.

## What Changes

### 1. Motor de mejora autorrecursiva de skills (`SKILL_RIE-1.0.0`)

Capacidad nueva `engines/skills_evolution/` que implementa el ciclo de ocho etapas:

```
CAPTURAR → INTERPRETAR → CLASIFICAR → PROPONER → PROBAR → AUDITAR → PROMOVER → PUBLICAR
```

Con garantías verificadas por prueba:

- Una lección **sin evidencia** no supera la validación.
- Una lección con **una sola observación** no puede declararse generalizable.
- Una propuesta **no puede aprobarse** sin pruebas de regresión en verde.
- Una propuesta **no puede aprobarse** sin auditoría adversarial.
- Una propuesta **refutada** por la auditoría no puede promoverse.
- Una instrucción **metodológicamente crítica** exige aprobación explícita del
  investigador (HITL).
- La **historia se conserva**: persistir lecciones no sobrescribe las anteriores.
- Se **detectan contradicciones** entre propuestas sobre la misma skill.

### 2. Catálogo de lecciones R01–R06

24 lecciones extraídas de **mediciones y artefactos**, cubriendo las diez familias
exigidas: unidad de análisis, evidencia ausente frente a negativa, referencias
independientes, temporalidad, calibración, PAV, CORP, bootstrap, agentes y
generalización.

Cada lección declara: identificador, ronda, título, descripción, clasificación,
**evidencia con la cifra medida**, alcance, skills afectadas y artefacto de origen.

### 3. Arquitectura de skills por capas

- **Nivel A** — skill rectora de investigación (contexto, hipótesis, evolución).
- **Nivel B** — skills metodológicas especializadas.
- **Nivel C** — configuración por dominio y ronda.
- **Nivel D** — aprendizaje y mantenimiento (el motor de mejora).

### 4. Versionamiento y memoria metodológica

Cada skill pasa a declarar: identificador, versión, propósito, alcance,
dependencias, entradas, salidas, restricciones, casos de prueba, lecciones
incorporadas, cambios respecto a la versión anterior, fecha, estado y evidencia de
aprobación.

**No se borran versiones anteriores.** La modificación de la skill canónica queda
**pendiente de autorización** del investigador: el motor escribe la ficha de
versión y el changelog, no reescribe la skill.

### 5. Frontend: espacio de evolución metodológica

Sección nueva con cinco paneles:

1. **Panel de skills** — versión, responsabilidad, lecciones, dependencias, estado.
2. **Historial de rondas** — línea de tiempo R01…Rn con ficha por ronda.
3. **Panel de lecciones** — catálogo con clasificación, evidencia y procedencia.
4. **Comparador de versiones** — skill/agente/regla/configuración anterior frente a
   la nueva, con métricas antes y después.
5. **Panel de mejoras recursivas** — el ciclo visualizado con el estado de cada
   propuesta.

Los datos provienen de **artefactos reales** vía API. No se sirven valores de
demostración: si un dato no existe, se declara `NO_DISPONIBLE`.

### 6. API de evolución

Seis rutas nuevas: `/api/evolucion/{skills,lecciones,rondas,propuestas,informe,panel}`
y dos de acción: `sembrar-lecciones` y `cierre-ronda`.

### 7. Cierre automático de ronda

Procedimiento reutilizable que se ejecuta al cerrar R07, R08 y siguientes:
recolecta artefactos, siembra lecciones, inventaría skills, identifica skills
afectadas y verifica el catálogo.

## Capabilities

### New Capabilities

- `evolucion-skills-recursiva`: ciclo de ocho etapas con guardas de calidad
  verificadas por prueba.
- `catalogo-lecciones-metodologicas`: lecciones con evidencia obligatoria y
  clasificación por alcance.
- `versionamiento-skills`: fichas de versión, changelog y conservación de la
  historia.
- `panel-evolucion-frontend`: cinco paneles que hacen visible la evolución.

### Modified Capabilities

- `experimental-dashboard`: se añade el espacio de evolución metodológica sin
  rediseñar la aplicación existente.

## Impact

### Archivos nuevos

```
PLATAFORMA_VALIDACION_EXPERIMENTAL_TESIS/
  engines/skills_evolution/
    __init__.py          Exportación del paquete
    motor.py             Ciclo de ocho etapas, guardas y versionamiento
    lecciones.py         Catálogo R01-R06 con evidencia medida
  app/services/
    evolucion_metodologica.py   Servicio que publica skills, lecciones y rondas
  app/frontend/static/
    app_evolucion.js     Paneles de la vista de evolución
  tests/skills/
    test_motor_evolucion.py     Pruebas de regresión del motor
```

### Archivos modificados

- `app/backend/main.py` — se añaden las rutas `/api/evolucion/*` (aditivo).
- `app/frontend/templates/index.html` — se añade la sección de evolución.
- `app/frontend/static/estilos.css` — estilos de los paneles nuevos.

Ninguna ruta existente se modifica ni se elimina.

`BATCH3_1_ACTUALIZACION_V2/SPRINT_04_EVOLUCION_METODOLOGICA/` — el sprint
documental: skills versionadas, changelog, propuestas, pruebas y auditoría.

### Riesgos declarados

| # | Riesgo | Control |
|---|---|---|
| 1 | Automatizar la promoción de reglas metodológicas | HITL obligatorio en tipos críticos, verificado por prueba |
| 2 | Generalizar desde una sola observación | El contrato lo prohíbe y la prueba lo verifica |
| 3 | Reescribir la historia de rondas anteriores | Persistencia que conserva lo previo; prueba de no sobrescritura |
| 4 | Skills más extensas presentadas como mejores | Una skill sólo mejora si evita errores previos, con pruebas de regresión |
| 5 | Servir datos de demostración en el frontend | La API lee artefactos reales; lo ausente se declara `NO_DISPONIBLE` |
| 6 | Regresión en la plataforma existente | Las rutas son aditivas; se ejecuta la batería completa |

## What is NOT changing

- No se modifica ninguna fuente de `10_RefeConten`.
- No se alteran R01–R05 ni sus resultados publicados.
- No se reescribe la historia de las rondas anteriores.
- No se publica información institucional sensible ni datos personales.
- No se ejecutan `git push --force` ni reescritura de historia.
- No se modifica silenciosamente el comportamiento de componentes existentes.

## Criterios de aceptación

| Criterio | Verificación |
|---|---|
| El ciclo de ocho etapas funciona | Prueba de recorrido completo |
| Una propuesta sin pruebas no se aprueba | Prueba de guarda |
| Una propuesta refutada no se promueve | Prueba de guarda |
| Los tipos críticos exigen HITL | Prueba de guarda |
| La historia de lecciones se conserva | Prueba de doble persistencia |
| El catálogo cubre las diez familias | `verificar_catalogo()` en PASA |
| Las rutas de evolución responden | Prueba de integración de API |
| El frontend consume datos reales | Prueba de contrato de la API |
| La batería existente sigue en verde | `pytest` sin regresiones |
