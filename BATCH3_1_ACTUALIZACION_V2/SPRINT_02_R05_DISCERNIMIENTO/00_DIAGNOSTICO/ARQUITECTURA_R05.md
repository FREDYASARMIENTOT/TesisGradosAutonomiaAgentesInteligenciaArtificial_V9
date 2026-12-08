# ARQUITECTURA R05 — DISCERNIMIENTO CONFIGURABLE EN DOS VERSIONES

**Proyecto:** `TesisGradosAutonomiaAgentesInteligenciaArtificial_V9`
**Sprint:** `SPRINT_02_R05_DISCERNIMIENTO_CONFIGURABLE`
**Cambio OpenSpec:** `sprint-02-r05-discernimiento-configurable` (válido en modo estricto)
**Fecha UTC:** 2026-12-08
**Idioma:** español de Colombia (es-CO)

---

## 1. Objetivo arquitectónico

Separar el **núcleo algorítmico** del discernimiento institucional del **contexto particular de cada
dominio**, de modo que existan dos versiones diferenciadas y no una sola con dos nombres:

| Versión | Identificador | Naturaleza |
|---|---|---|
| **A** | `R05_OFERTA_ACADEMICA` | Perfil especializado sobre el motor general |
| **B** | `R05_ALGORITMO_GENERAL` | Núcleo reutilizable, independiente del caso de estudio |

**Regla de dependencia que se conserva:** `engines` no importa `domain` ni `app`. El núcleo vive en
`engines/`, de modo que queda sometido a la verificación automática ya existente
(`scripts/verificar_dependencias.py`, RNF-006) sin trabajo adicional.

---

## 2. Separación de capas

```
┌──────────────────────────────────────────────────────────────────────┐
│  PRESENTACIÓN                                                        │
│  app/frontend/  ·  selector R01–R05, 11 módulos, SVG sin librerías   │
├──────────────────────────────────────────────────────────────────────┤
│  APLICACIÓN                                                          │
│  app/api/  ·  contratos Pydantic (*Crear / *Salida)                  │
│  app/services/  ·  orquestación, adaptador de oferta, exportación    │
├──────────────────────────────────────────────────────────────────────┤
│  PERFIL DE DOMINIO  ←── AQUÍ vive lo específico del caso académico   │
│  app/services/oferta_contratos.py  ·  PERFIL_OFERTA                  │
│    · Id. Asignatura, Grupo, Docente, Periodo, Facultad               │
│    · unidad de análisis, reglas por nivel, taxonomía                 │
├──────────────────────────────────────────────────────────────────────┤
│  NÚCLEO GENERAL  ←── NO conoce el dominio académico                  │
│  engines/discernment/                                                │
│    contratos · evidencias · contraste · razonamiento                 │
│    trayectoria · decision · perfil · reglas · puertas                │
├──────────────────────────────────────────────────────────────────────┤
│  MOTORES REUTILIZADOS (NO se duplican)                               │
│  engines/statistics/  ·  PAV, métricas, bootstrap, incertidumbre     │
│  engines/corp/        ·  CORP y comparación de flujos                │
│  engines/probability/ ·  cadena p_raw → p_bayes → p_declarada → …    │
│  engines/adversarial/ ·  fuga de particiones, privacidad, controles  │
│  engines/orchestration/ · ejecutor determinista, banco sintético     │
│  engines/trajectory/  ·  catálogo de etapas y derivación             │
└──────────────────────────────────────────────────────────────────────┘
```

---

## 3. Los quince componentes exigidos

El encargo enumera quince componentes. Correspondencia con la implementación:

| # | Componente exigido | Ubicación | Estado |
|---|---|---|---|
| 1 | Motor general de discernimiento | `engines/discernment/trayectoria.py` | Construido |
| 2 | Adaptador de entrada documental | `app/services/oferta_reader.py` | Construido y probado sobre fuentes reales |
| 3 | Modelo genérico de contenido | `engines/discernment/contratos.py` | Construido |
| 4 | Modelo de evidencias | `engines/discernment/evidencias.py` | Construido |
| 5 | Motor de contraste | `engines/discernment/contraste.py` | Construido |
| 6 | Motor de contradicciones | `engines/discernment/contraste.py` | Construido |
| 7 | Motor de razonamiento | `engines/discernment/razonamiento.py` | Construido |
| 8 | Estimador probabilístico | `engines/discernment/decision.py` + `engines/probability/chain.py` | Construido y reutilizado |
| 9 | Calibrador isotónico / PAV | `engines/statistics/calibration.py` | **Reutilizado sin duplicar** |
| 10 | Evaluador CORP | `engines/corp/corp.py` | **Reutilizado sin duplicar** |
| 11 | Motor de reglas configurables | `engines/discernment/reglas.py` | Construido |
| 12 | Gestor de rúbricas | `engines/discernment/decision.py` | Construido |
| 13 | Motor de decisión | `engines/discernment/decision.py` | Construido |
| 14 | Mecanismo de intervención humana | `engines/discernment/trayectoria.py` + `domain/evaluations/circuits.py` | Construido y reutilizado |
| 15 | Registro de trazabilidad | `engines/trajectory/` + `evento_experimental` | Construido |

---

## 4. Las 23 fases de la trayectoria

Cada fase es habilitable y deshabilitable por el workflow. La omisión se registra como `NO_APLICA` o
`NO_DISPONIBLE` con su justificación; **nunca** se presenta una fase omitida como ejecutada.

### 4.1 Fases de preparación

| # | Fase | Propósito |
|---|---|---|
| 1 | Recepción del contenido | Incorporar el contenido desde la fuente |
| 2 | Identificación y delimitación | Determinar qué se evalúa y su alcance |
| 3 | Validación de la fuente | Verificar procedencia, estructura e integridad |
| 4 | Seudonimización y protección | Sustituir identificadores personales |
| 5 | Perfilamiento y calidad de datos | Medir completitud, duplicados e inconsistencias |
| 6 | Determinación de la unidad de análisis | Resolver la correspondencia fila → unidad |

### 4.2 Fases de análisis

| # | Fase | Propósito |
|---|---|---|
| 7 | Recuperación de contexto | Reunir el contexto necesario para interpretar |
| 8 | Extracción de evidencias | Extraer evidencias con su procedencia |
| 9 | Identificación de fuentes y procedencia | Trazar cada evidencia a su origen |
| 10 | Contraste de evidencias | Enfrentar las evidencias entre sí |
| 11 | Detección de contradicciones | Registrar contradicciones con ambas evidencias |
| 12 | Interpretación del contenido | Formular la lectura del contenido |

### 4.3 Fases de decisión y cierre

| # | Fase | Propósito |
|---|---|---|
| 13 | Discernimiento | Formular el juicio con argumentos a favor y en contra |
| 14 | Estimación de probabilidad | Producir la probabilidad |
| 15 | Estimación de incertidumbre | Producir la incertidumbre |
| 16 | Calibración | Ajustar por PAV sobre TRAIN y aplicar sin reajuste |
| 17 | Evaluación CORP | Medir la calidad de las probabilidades |
| 18 | Revisión humana (HITL) | Intervención humana cuando está configurada |
| 19 | Dictamen | Emitir la decisión con su justificación |
| 20 | Devolución y ajuste | Devolver para corrección cuando procede |
| 21 | Revalidación | Revalidar el contenido ajustado |
| 22 | Cierre | Cerrar el expediente |
| 23 | Publicación o disposición final | Determinar la disposición final |

---

## 5. Catálogo de etapas para la exportación

24 códigos estables (`00` a `23`). **Los códigos no se renumeran:** una etapa nueva se añade al final
con un código nuevo, porque renumerar invalidaría todo Excel ya exportado.

| Código | Etapa | | Código | Etapa |
|---|---|---|---|---|
| 00 | `NO_INGRESADO` | | 12 | `ESTIMACION_PROBABILIDAD` |
| 01 | `INGESTA` | | 13 | `CALIBRACION_ISOTONICA_PAV` |
| 02 | `VALIDACION_FUENTE` | | 14 | `EVALUACION_CORP` |
| 03 | `SEUDONIMIZACION_PRIVACIDAD` | | 15 | `REVISION_HUMANA_HITL` |
| 04 | `PERFILAMIENTO_CALIDAD` | | 16 | `DICTAMEN` |
| 05 | `UNIDAD_ANALISIS` | | 17 | `DEVOLUCION_AJUSTE` |
| 06 | `RECUPERACION_CONTEXTO` | | 18 | `REVALIDACION` |
| 07 | `EXTRACCION_EVIDENCIAS` | | 19 | `CIERRE` |
| 08 | `TRAZABILIDAD_FUENTES` | | 20 | `PUBLICABLE` |
| 09 | `CONTRASTE_EVIDENCIAS` | | 21 | `BLOQUEADO` |
| 10 | `DETECCION_CONTRADICCIONES` | | 22 | `INDETERMINADO` |
| 11 | `DISCERNIMIENTO` | | 23 | `EVIDENCIA_INSUFICIENTE` |

### 5.1 Regla de derivación de la etapa

```
etapa(registro) =
    00_NO_INGRESADO            si no existe ningún evento con evidencia
    21_BLOQUEADO               si el último evento terminal expresa bloqueo
    23_EVIDENCIA_INSUFICIENTE  si expresa insuficiencia de evidencia
    22_INDETERMINADO           si expresa contradicción no resuelta
    <última fase con evidencia> en cualquier otro caso
```

**La etapa se deriva del evento, no de la programación del workflow.** Un registro cuya unidad no
pueda resolverse **no recibe etapa**: se declara la ambigüedad en lugar de inventar su trayectoria.

---

## 6. Las cuatro puertas heredadas de la auditoría de R04

La auditoría adversarial de la ronda anterior emitió veredicto `BLOQUEA` con 17 hallazgos, 4
críticos, todos `ABIERTO`. R05 convierte cada defecto crítico en una **puerta que falla** si el
defecto reaparece, con su control positivo.

| Puerta | Defecto real medido | Comportamiento |
|---|---|---|
| `linea_base_constante` | El ECE calibrado (0,0175) **no** acreditaba calibración: una constante trivial obtenía 0,0082 | Exige publicar el ECE de la constante trivial junto a todo ECE y declarar si lo supera |
| `calibrador_degenerado` | Un **AUC 0,5000** publicado como «resultado negativo genuino» era **colapso del calibrador**; la señal cruda daba 0,364716 | Declara `NO_CALIBRABLE` con `calibrador_degenerado` y publica la discriminación de la **señal cruda** |
| `coherencia_oraculo_tipada` | La regla del oráculo fallaba en **125 de 4.274** expedientes por comparar un valor **serializado** (`'SIN_DATO'`) contra `None` | Compara el valor **nativo**, no el serializado |
| `sin_pruebas_vacuas` | Una prueba era literalmente **`return True`**: no podía fallar y contaba como evidencia | Detección **por AST**; la batería se rechaza mientras exista una prueba vacua |

---

## 7. Cadena probabilística

```
p_raw ──► p_modelo ──► p_calibrada ──► p_decision
  │           │             │              │
  │           │             │              └─ umbral derivado SOLO en VALIDATION
  │           │             └─ PAV ajustado SOLO en TRAIN, aplicado sin reajuste
  │           └─ agregación de señales por fase
  └─ señal del motor de evidencias
```

**Invariantes:**

1. Ninguna probabilidad sobrescribe a otra: cada paso se conserva con su procedencia.
2. PAV se ajusta **exclusivamente** con `TRAIN`. `ajustar_pav` **rechaza** otra partición.
3. El umbral se deriva **exclusivamente** con `VALIDATION`.
4. `TEST` se usa para evaluación; `TEST_CIEGO` permanece reservado.
5. La **discriminación se mide sobre la señal cruda**; la escalera solo se usa para ECE y Brier,
   porque **no preserva el AUC**.

---

## 8. Captura de datos experimentales

Cada evento registra: `experiment_id`, `run_id`, `record_id`, `unit_id`, `workflow_id` y su versión,
`phase_id` y su versión, `agent_id`, `role_id`, `skill_id` y su versión, `model_id` y su versión,
referencias de entrada, salida y evidencia, `rule_id`, `probability_raw`, `probability_calibrated`,
`uncertainty`, `decision`, `actor_type`, marcas de inicio y fin, `duration`, `error` y
`artifact_hash`.

**Inmutabilidad.** La tabla se incorpora a `TABLAS_APPEND_ONLY` con disparadores que **rechazan
`UPDATE` y `DELETE`**, y encadena `hash_anterior`/`hash_evento` como ya hace `evento_auditoria`.
Las correcciones se registran como **eventos nuevos**, nunca como sobrescrituras.

**Decisión de diseño relevante.** La captura usa **tabla propia** y no añade columnas a `prediccion`,
porque `prediccion` es append-only: enriquecerla fallaría con `ABORT` en tiempo de ejecución.

---

## 9. Exportación Excel

```
FUENTE (solo lectura)  ──►  copia del libro  ──►  + columna ETAPA_TRAYECTORIA (última)
      │                            │                          │
      │                            │                          └─ una sola columna, al final
      │                            └─ hojas, orden, valores y formatos conservados
      └─ SHA-256 verificado antes y después: no se modifica
```

**Garantías verificadas por prueba:**

| Garantía | Cómo se verifica |
|---|---|
| Fuente sin modificar | SHA-256 antes y después, más rechazo explícito de escribir sobre la entrada |
| Sin pérdida de registros | Número de filas de entrada y de salida |
| Valores originales intactos | Comparación celda a celda de las 28 columnas originales |
| Orden de columnas conservado | Comparación de encabezados posición a posición |
| Una sola columna añadida | Es la última y `columnas_extra` queda vacío |
| Etapa fiel al evento | Coincidencia con el último evento con evidencia |
| Correspondencia ambigua | La fila no recibe etapa |

---

## 10. Portal

Once módulos sobre la identidad visual del Sprint 1, **sin rediseño integral**:

| Módulo | Contenido |
|---|---|
| 1. Inicio | Estado de backend, frontend, base de datos, experimentos, validación y servicios estadísticos |
| 2. Experimentos | **Selector R01, R02, R03, R04 y R05** con ficha y prerrequisitos por ronda |
| 3. Algoritmos | Comparación de versiones históricas, R05-OFERTA y R05-GENERAL |
| 4. Configuración | Roles, agentes, subagentes, skills, modelos, reglas, fases y workflows |
| 5. Ejecución experimental | Crear ejecución, seleccionar datos, configurar, lanzar y registrar |
| 6. Discernimiento | Evidencias, contradicciones, interpretaciones, probabilidades e incertidumbre |
| 7. Calibración y CORP | Antes y después, bloques isotónicos, diagramas, indicadores e intervalos |
| 8. Comparador | Algoritmos, roles, agentes, workflows y flujos de evaluación |
| 9. Trayectoria | Recorrido de cada registro por todas las fases |
| 10. Exportaciones | Excel con `ETAPA_TRAYECTORIA` y su manifiesto |
| 11. Auditoría y trazabilidad | Hashes, evidencia, cambios, versiones, controles y limitaciones |

**Restricción de regresión respetada.** El registro multi-ronda es **aditivo**: las constantes
actuales de identidad de R03 permanecen con sus nombres y valores como perfil de su ronda, de modo
que las pruebas del Sprint 1 siguen pasando sin modificación.

---

## 11. Seguridad y privacidad

| Principio | Implementación |
|---|---|
| Mínimo privilegio | Acceso a la bóveda y a fuentes sensibles **denegado por omisión** |
| Seudonimización | HMAC-SHA256 **antes** de que un identificador abandone la memoria |
| Ausencia ≠ identidad | Token `DOC_SIN_ASIGNAR` distinto de todo seudónimo |
| Compuerta de escritura | La privacidad se verifica **antes** de registrar un artefacto |
| Solo lectura de la fuente | Apertura en modo binario; hash verificado antes y después |
| Sin secretos | La configuración de modelos rechaza credenciales |
| Trazabilidad | Cadena de eventos encadenada por hash, verificable |

---

## 12. Estado de la implementación

| Componente | Estado |
|---|---|
| Cambio OpenSpec | **Válido en modo estricto** (S2-01) |
| Núcleo `engines/discernment/` | En construcción por subagente dedicado |
| Adaptador de oferta | **Construido y probado** contra las fuentes reales |
| Catálogo de etapas y derivación | **Construido y probado** |
| Exportación Excel | **Construido y probado** |
| Batería de pruebas | **523 pasan, 0 fallan** (línea base 434) |
| Fuentes 2026-1S / 2026-1E | **Verificadas y sin modificar** |
| Histórico R01–R04 | **Intacto** |
| Commits y push | **0** |

---

**Fin de la arquitectura.** Las decisiones y sus alternativas están en `design.md` del cambio
OpenSpec; este documento describe la estructura resultante y su correspondencia con los quince
componentes, las 23 fases y las cuatro puertas exigidas.
