# Arquitectura del algoritmo ADI — núcleo general y perfil de dominio

**Propósito.** Definir la separación entre el **núcleo general** del Algoritmo de Discernimiento
Institucional (ADI) y el **perfil de dominio**, de modo que el algoritmo sea reutilizable en
cualquier dominio institucional y el caso de estudio sea un perfil, no el algoritmo.

**Referencia conceptual.** `ADI — ALGORITMO DE DISCERNIMIENTO INSTITUCIONAL`.

---

## 1. Regla estructural

```
┌───────────────────────────────────────────────────────────────┐
│  PERFIL DE DOMINIO        ← lo específico del caso            │
│  entidades, taxonomía, reglas institucionales, umbrales,      │
│  rúbricas, condiciones de publicación                         │
├───────────────────────────────────────────────────────────────┤
│  NÚCLEO GENERAL (ADI)     ← NO conoce ningún dominio          │
│  14 motores independientes del caso de estudio                │
└───────────────────────────────────────────────────────────────┘
```

**Regla de dependencia:** el núcleo **no** conoce ni importa el perfil. El perfil **sí** conoce el
núcleo y lo configura. La flecha de dependencia apunta en un solo sentido.

---

## 2. Nivel A — Núcleo general

### 2.1 Los catorce motores

| # | Motor | Responsabilidad | Entradas | Salidas |
|---|---|---|---|---|
| 1 | Motor de contenido | Modelo genérico de contenido institucional | Documento crudo | Contenido estructurado |
| 2 | Motor de fuentes | Validación de procedencia, integridad y autorización | Fuente declarada | Fuente validada + hash |
| 3 | Modelo de evidencias | Extracción y tipado de evidencias | Contenido estructurado | Evidencias tipadas |
| 4 | Motor de contraste | Comparación de evidencias entre sí | Evidencias | Contraste con resultado |
| 5 | Motor de contradicciones | Detección y registro de incompatibilidades | Contraste | Contradicciones con ambas evidencias |
| 6 | Motor de interpretación | Lectura del contenido a la luz de la evidencia | Evidencias + contradicciones | Interpretación + argumentos |
| 7 | Motor de discernimiento | Formulación del juicio | Interpretación + reglas | Juicio con estado |
| 8 | Motor probabilístico | Estimación de probabilidad | Evidencia + señales | `p_raw` → `p_modelo` |
| 9 | Calibrador (PAV) | Regresión isotónica | `p_modelo` + TRAIN | `p_calibrada` |
| 10 | Evaluador CORP | Correspondencia probabilidad ↔ frecuencia | `p_*` + etiquetas | ECE, Brier, AUC, etc. |
| 11 | Motor de decisión | Decisión final con umbral | `p_calibrada` + política | `p_decision` + dictamen |
| 12 | Motor de reglas | Reglas explícitas y versionadas | Reglas + contexto | Regla aplicada + versión |
| 13 | Registro de trazabilidad | Eventos inmutables del recorrido | Todos los pasos | Trayectoria reconstruible |
| 14 | Intervención humana | Punto configurable de intervención | Decisión del agente | Evento humano independiente |

### 2.2 Prohibición del núcleo

El núcleo **no puede** contener reglas codificadas exclusivamente para:

`asignaturas` · `docentes` · `grupos académicos` · `periodos universitarios` · `oferta académica` ·
`facultades`

**Verificación:** análisis sintáctico automático sobre el código del núcleo, **con control
positivo** (un símbolo infractor introducido a propósito debe hacer fallar la comprobación). No es
una revisión manual.

### 2.3 Independencia del esquema de variables

El núcleo opera sin depender de los **nombres de columna** ni de los **nombres de variable** del caso
de estudio. Si el perfil declara una correspondencia de nombres, el núcleo procesa el contenido sin
modificarse y el resultado es equivalente.

---

## 3. Nivel B — Perfil de dominio

### 3.1 Contrato de perfil

Un perfil declara obligatoriamente:

| Elemento | Descripción |
|---|---|
| `domain_id` | Identificador del dominio institucional |
| `content_type` | Tipo de contenido que se discierne |
| `unit_of_analysis` | Definición de unidad independiente y sus claves |
| `authorized_sources` | Fuentes autorizadas con su hash y su estado |
| `taxonomy` | Categorías del dominio |
| `evidence_types` | Tipos de evidencia admitidos |
| `rules` | Reglas institucionales, comunes y específicas |
| `rubrics` | Rúbricas de evaluación |
| `discernment_categories` | Categorías de resultado |
| `uncertainty_criteria` | Criterios de incertidumbre |
| `thresholds` | Umbrales de decisión |
| `adjudication_policy` | Política de adjudicación de discrepancias |
| `workflows` | Workflows habilitados |
| `traceability_requirements` | Requisitos de trazabilidad |

**Un perfil incompleto se rechaza** indicando exactamente qué elemento falta. **No se completa un
elemento obligatorio con un valor por omisión silencioso.**

### 3.2 Versionado del perfil

Todo perfil válido se carga registrando su **versión** y su **hash de contenido**. Toda ejecución
declara qué versión de perfil utilizó. Un cambio en el perfil produce una versión nueva; la anterior
permanece disponible.

### 3.3 Ejemplo de perfil — `PERFIL_OFERTA_ACADEMICA`

Perfil del caso universitario. Aporta al núcleo:

- Niveles: **pregrado** y **posgrado**.
- Periodos académicos.
- Asignaturas, grupos, actividades.
- Docentes.
- Evidencias académicas.
- Reglas académicas.
- Condiciones de publicación.

**Ninguna de estas características puede codificarse dentro del núcleo general.** Si aparece una,
la verificación de independencia debe fallar.

---

## 4. Prueba de separación núcleo ↔ perfil

### 4.1 Prueba obligatoria

**El núcleo debe poder ejecutarse sin cargar el perfil de oferta académica**, completando la
trayectoria sobre un perfil genérico.

- **Dado** el núcleo instalado sin el perfil académico,
- **cuando** se ejecuta sobre un perfil genérico válido,
- **entonces** completa la trayectoria de discernimiento y no requiere ninguna dependencia del caso
  académico.

### 4.2 Qué demuestra y qué no demuestra

| Declaración | ¿Sostenida por esta prueba? |
|---|---|
| `GENERALIDAD_ESTRUCTURAL_Y_FUNCIONAL` | **Sí** — el núcleo se ejecuta sin el perfil |
| `GENERALIZACION_EMPIRICA_ENTRE_DOMINIOS` | **No** — exige un segundo dominio institucional real autorizado |

**No confundas generalidad estructural con generalización empírica.** Sin datos de un dominio
independiente, la generalización empírica se declara **no sostenida**.

---

## 5. Adaptación del ADI a un dominio nuevo

Procedimiento para incorporar un dominio institucional distinto:

1. **Definir el dominio** y el tipo de contenido a discernir.
2. **Definir la unidad de análisis** y analizar las relaciones entre registros.
3. **Declarar las fuentes autorizadas** con hash y verificación de existencia.
4. **Declarar la taxonomía** y las categorías de resultado.
5. **Declarar los tipos de evidencia** admitidos y el criterio de suficiencia.
6. **Escribir las reglas** institucionales, separando comunes de específicas.
7. **Definir las rúbricas** y los umbrales de decisión.
8. **Declarar la política de adjudicación** y los requisitos de trazabilidad.
9. **Verificar la completitud del perfil** (rechazo si falta un elemento obligatorio).
10. **Ejecutar la prueba de separación**: el núcleo funciona sin el perfil académico.
11. **Registrar la versión y el hash** del perfil nuevo.
12. **No declarar generalización empírica** sin datos del dominio nuevo.

---

## 6. Reutilización sin duplicación

El ADI **reutiliza** los motores estadísticos y de evaluación existentes en el proyecto en lugar de
reimplementarlos:

- Calibración PAV, métricas, bootstrap e incertidumbre: **motor estadístico existente**.
- Evaluación CORP y comparación de flujos: **motor CORP existente**.
- Cadena probabilística: **motor de probabilidad existente**.
- Controles adversariales: **motor adversarial existente**.

**Regla:** el servicio configura parámetros y **delega** el cálculo. Una segunda implementación de
las métricas es un defecto, no una optimización.

---

## 7. Correspondencia con las capacidades del sistema

El ADI se materializa en las capacidades declaradas por el cambio OpenSpec
`sprint-02-r05-discernimiento-configurable`:

`experiment-registry` · `algorithm-discernment` · `case-study-offer` ·
`general-discernment-engine` · `agent-role-skill-manager` · `workflow-designer` · `rules-engine` ·
`experimental-data-capture` · `probability-calibration` · `corp-service` · `human-in-the-loop` ·
`traceability` · `excel-trajectory-export` · `recursive-improvement` · `adversarial-audit`

Esta skill **orienta** el diseño y el uso de esas capacidades; no las sustituye ni las reimplementa.

**Fin del documento.**
