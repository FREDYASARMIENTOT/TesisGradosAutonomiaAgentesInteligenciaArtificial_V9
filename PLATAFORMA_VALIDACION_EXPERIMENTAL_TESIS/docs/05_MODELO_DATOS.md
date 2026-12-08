# 05 — Modelo de datos relacional

**Proyecto:** Plataforma de Validación Experimental de Tesis
**Fecha:** 2026-12-07
**Estado:** vigente
**Idioma:** es-CO
**Fuente de verdad:** `app/backend/db_models.py` (616 líneas) y
`app/backend/database.py` (121 líneas), leídos íntegramente.
**Decisiones que gobiernan:** D-03, D-04, D-05, D-08, D-09, D-10.2
(`docs/03_DECISIONES_ARQUITECTURA.md`).

**Este documento NO declara BATCH 9.** BATCH 9 no existe (D-07).

---

## 1. Alcance y verificación

| Aspecto | Valor verificado |
|---|---|
| Entidades declaradas | **24** `class X(Base)` con `__tablename__` |
| Motor | SQLite vía `sqlite+pysqlite` |
| ORM | SQLAlchemy 2.0.50, estilo `DeclarativeBase` + `Mapped[...]` |
| Disparadores | **8** (`trg_<tabla>_no_update` y `trg_<tabla>_no_delete` × 4 tablas) |
| PRAGMA | `foreign_keys=ON` y `journal_mode=WAL` |
| Ruta por defecto | `data/database/plataforma.db`, sustituible por `PLATAFORMA_BD` |
| Suite | **301 pruebas pasan, `exit 0`** |

Recuento de entidades por grupo, verificado con búsqueda de `__tablename__`:

| Grupo | Entidades | Cantidad |
|---|---|---:|
| MOD-01 Proyecto y experimento | `proyecto`, `experimento`, `experimento_version` | 3 |
| MOD-02 Contenido | `fuente_datos`, `variable`, `unidad_analisis`, `evidencia`, `categoria` | 5 |
| MOD-03 Agentes | `rol`, `skill`, `agente`, `subagente` | 4 |
| MOD-04/05/06 Flujos, fases, reglas | `workflow`, `fase`, `regla` | 3 |
| MOD-07/08 Evaluaciones | `evaluador`, `evaluacion`, `adjudicacion` | 3 |
| MOD-09 Ejecución | `ejecucion`, `prediccion`, `asignacion_particion` | 3 |
| MOD-10/11 Resultados | `resultado_estadistico`, `ejecucion_corp`, `comparacion_flujos` | 3 |
| MOD-13/14 Auditoría y tesis | `evento_auditoria`, `artefacto`, `afirmacion_tesis`, `documento_tesis` | 4 |
| **Total** | | **24** |

---

## 2. Las 24 entidades

Convención: «PK» = clave primaria; «FK» = clave foránea **real** declarada con
`ForeignKey(...)`. Las columnas marcadas **JSON** son `JSON` de SQLAlchemy.

### 2.1 MOD-01 — Proyecto y experimento

| # | Tabla | Propósito | PK | Relaciones (FK reales) |
|---:|---|---|---|---|
| 1 | `proyecto` | Raíz del espacio de trabajo; fija el **modo de datos** | `proyecto_id` `String(64)` | Ninguna. Es la raíz referenciada por 7 tablas |
| 2 | `experimento` | Unidad experimental; estado del ciclo de vida, diseño y semilla | `experimento_id` `String(64)` | `proyecto_id → proyecto.proyecto_id` (NOT NULL). Índice `ix_experimento_estado` |
| 3 | `experimento_version` | Instantáneas congeladas con hash (RF-005) | `id` `Integer` autoincrement | `experimento_id → experimento.experimento_id` (NOT NULL). `UniqueConstraint(experimento_id, version)` = `uq_version_exp` |

**Columnas JSON versionadas:** `experimento.diseno` (especificación del diseño),
`experimento_version.instantanea`.

**Columnas de control del protocolo en `experimento`:**

| Columna | Tipo | Significado |
|---|---|---|
| `estado` | `String(48)` | Estado del ciclo de vida (RF-006), por defecto `BORRADOR` |
| `version` | `String(32)` | Versión del experimento, por defecto `0.1.0` |
| `semilla` | `Integer` | Semilla reproducible (RF-081, RF-082), por defecto `20260103` |
| `claves_bloqueo` | JSON | Claves de bloqueo declaradas |
| `es_sintetico` | `Boolean` | Marca de naturaleza sintética (D-09) |
| `predicciones_congeladas` | `Boolean` | Orden temporal RF-087 |
| `etiquetas_leidas` | `Boolean` | Orden temporal RF-087 |
| `congelado_en` | `DateTime` | Instante de congelación |

### 2.2 MOD-02 — Contenido, fuentes y unidades

| # | Tabla | Propósito | PK | Relaciones (FK reales) |
|---:|---|---|---|---|
| 4 | `fuente_datos` | Fuente con hash SHA-256 y nivel de sensibilidad | `fuente_id` `String(64)` | `proyecto_id → proyecto.proyecto_id` (NOT NULL) |
| 5 | `variable` | Diccionario de datos configurable (RF-013..RF-015) | `id` autoincrement | `proyecto_id → proyecto.proyecto_id`. `UniqueConstraint(proyecto_id, nombre)` = `uq_variable_proyecto` |
| 6 | `unidad_analisis` | Unidad experimental (RF-012) | `unidad_id` `String(128)` | `experimento_id → experimento.experimento_id` (NOT NULL). Índices `ix_unidad_experimento`, `ix_unidad_grupo` |
| 7 | `evidencia` | Evidencia asociada a una unidad (RF-020) | `evidencia_id` `String(64)` | `unidad_id → unidad_analisis.unidad_id` (NOT NULL); `fuente_id → fuente_datos.fuente_id` (NULL) |
| 8 | `categoria` | Taxonomía de resultados (sección 6.6) | `id` autoincrement | `experimento_id → experimento.experimento_id`. `UniqueConstraint(experimento_id, codigo)` = `uq_categoria_exp` |

**Columnas clave de `unidad_analisis`.** `claves` (**JSON**) transporta las claves
de relación para el bloqueo; `grupo` es la clave de agrupamiento para el
bootstrap por grupos (D-08) y para los componentes conectados (D-03);
`origen_referencia` distingue `sintetica` de real y adjudicada.

**Columnas clave de `categoria`.** `polaridad` ∈ {`positiva`, `negativa`,
`no_clasificable`}; `requiere_evidencia_de_uso` marca la **quinta categoría**
`INSTITUCIONALIZADO_VERIFICADO` (D-05, ADV-R03-11).

### 2.3 MOD-03 — Roles, skills, agentes y subagentes

Las cuatro tablas comparten el patrón de **JSON versionado**: `version` +
`estado_version` + `hash_contenido` + `configuracion` (JSON).

| # | Tabla | Propósito | PK | Relaciones (FK reales) |
|---:|---|---|---|---|
| 9 | `rol` | Responsabilidad dentro del flujo | `id` autoincrement | `proyecto_id → proyecto.proyecto_id`. `UniqueConstraint(proyecto_id, rol_id, version)` = `uq_rol_version` |
| 10 | `skill` | Competencia con instrucciones y criterios | `id` autoincrement | `proyecto_id → proyecto.proyecto_id`. `uq_skill_version` |
| 11 | `agente` | Agente configurable (RF-021, RF-022) | `id` autoincrement | `proyecto_id → proyecto.proyecto_id`. `uq_agente_version`. `coordinador` es `String(64)` **sin FK** (referencia lógica a `agente_id`) |
| 12 | `subagente` | Subagente dependiente de un coordinador | `id` autoincrement | `proyecto_id → proyecto.proyecto_id`. `uq_subagente_version`. `agente_coordinador` es `String(64)` **sin FK** |

> **Nota de integridad.** `agente.coordinador`, `subagente.agente_coordinador` y
> varias columnas `*_id` de las tablas de resultados (por ejemplo
> `prediccion.run_id`, `resultado_estadistico.experimento_id`) son **referencias
> lógicas sin `ForeignKey`**. La integridad de esas referencias la sostiene la
> capa de servicio, no el motor. Se declara explícitamente para no presentar como
> garantía estructural lo que no lo es.

### 2.4 MOD-04 / MOD-05 / MOD-06 — Flujos, fases y reglas

| # | Tabla | Propósito | PK | Relaciones (FK reales) |
|---:|---|---|---|---|
| 13 | `workflow` | Flujo de trabajo completo (RF-031..RF-040) | `id` autoincrement | `proyecto_id → proyecto.proyecto_id`. `uq_workflow_version`. `modalidad` ∈ {`AGENTICO`, `HUMANO`, `HIBRIDO`, `MULTIAGENTE`} |
| 14 | `fase` | Fase del experimento (RF-044, RF-045) | `id` autoincrement | `experimento_id → experimento.experimento_id`. `UniqueConstraint(experimento_id, fase_id)` = `uq_fase_exp` |
| 15 | `regla` | Regla configurable con precedencia (RF-051) | `id` autoincrement | `experimento_id → experimento.experimento_id`. `uq_regla_version` |

**`fase`** normaliza listas como columnas JSON: `insumos`, `salidas`,
`responsables`, `precondiciones`, `criterios_cierre`. Añade `obligatoriedad`
(`obligatoria` | `opcional` | `condicional`) y `ejecutor` (`humano` | `agente` |
`ambos`).

**`regla`** guarda `condicion` y `accion` como **JSON**, con `ambito`,
`precedencia` («mayor valor se evalúa antes», RF-051) y `activa`.

### 2.5 MOD-07 / MOD-08 — Evaluaciones

| # | Tabla | Propósito | PK | Relaciones (FK reales) |
|---:|---|---|---|---|
| 16 | `evaluador` | Persona o evaluador agéntico (RF-056) | `evaluador_id` `String(64)` | `proyecto_id → proyecto.proyecto_id` (NOT NULL) |
| 17 | `evaluacion` | **Append-only.** Un juicio (RF-063, RF-067, RF-111) | `evaluacion_id` `String(64)` | `experimento_id → experimento.experimento_id` (NOT NULL). `unidad_id` y `evaluador_id` son `String` **sin FK**. Índices `ix_evaluacion_unidad`, `ix_evaluacion_exp` |
| 18 | `adjudicacion` | **Append-only.** Resolución de discrepancia (RF-062) | `adjudicacion_id` `String(64)` | `experimento_id → experimento.experimento_id` (NOT NULL) |

**Separación de naturalezas.** `evaluador.tipo` ∈ {`humano_real`,
`humano_simulado`, `agentico`, `sintetico`}; `evaluacion.tipo_evaluador` **copia**
ese valor para que el registro sea autosuficiente. Los seis estados de evaluación
de `domain/evaluations/circuits.py` añaden `referencia_humana_adjudicada` e
`institucionalizado_verificado`. **Esta separación es la que impide declarar
validación humana sin humanos** (regla 6, D-09).

**Columnas de protocolo en `evaluacion`:** `es_abstencion` (RF-065: una
abstención no se convierte en positivo ni negativo), `estado_verificacion`
(`VERIFICABLE` | `NO_VERIFICABLE`), `protocolo` y `version_instrumento` (RF-064),
`ambito` (`benchmark` | `prueba_tecnica`, RF-066).

### 2.6 MOD-09 — Ejecución, predicciones y particiones

| # | Tabla | Propósito | PK | Relaciones (FK reales) |
|---:|---|---|---|---|
| 19 | `ejecucion` | Una corrida del experimento (RF-073) | `run_id` `String(64)` | `experimento_id → experimento.experimento_id` (NOT NULL). `workflow_id` sin FK |
| 20 | `prediccion` | **Append-only.** Predicción congelada (RF-087, RF-089) | `prediccion_id` `String(64)` | Sin FK. Índice compuesto `ix_prediccion_run_unidad` |
| 21 | `asignacion_particion` | Unidad → partición (RF-081, RF-084) | **`unidad_id` (PK simple)** | Sin FK. Índice `ix_particion_exp` sobre `(experimento_id, particion)` |

**`prediccion` conserva la cadena separada.** Cuatro columnas independientes que
**nunca se colapsan en un solo valor**: `p_raw`, `p_bayes`, `p_declarada`,
`p_corregida` (todas `Float` nullable). Añade `categoria_predicha`,
`congelada_en` (RF-087: el orden temporal) y `detalle_por_fase` (**JSON**,
trazabilidad por fase y subagente, RF-070).

**`ejecucion` registra el coste operacional** (RF-075): `n_unidades`,
`n_errores`, `n_reintentos`, `tokens_totales`, `tiempo_total_segundos`, y
`versiones_usadas` (**JSON**, RF-027).

### 2.7 MOD-10 / MOD-11 — Resultados estadísticos y comparación

| # | Tabla | Propósito | PK | Relaciones (FK reales) |
|---:|---|---|---|---|
| 22 | `resultado_estadistico` | Métrica con su cobertura (D-05) | `id` autoincrement | Sin FK |
| 23 | `ejecucion_corp` | Análisis CORP (MOD-10, sección 6.10.C) | `id` autoincrement | Sin FK |
| 24 | `comparacion_flujos` | Comparación experimental entre flujos (MOD-11) | `id` autoincrement | Sin FK |

**`resultado_estadistico` materializa la decisión D-05.** La cobertura vive en
columnas propias, obligatorias por diseño del servicio, junto al valor:

| Columna | Tipo | Papel |
|---|---|---|
| `metrica` | `String(64)` | Nombre de la métrica |
| `valor` | `Float` nullable | `NULL` cuando no es calculable |
| `n` | `Integer` | n evaluado |
| `n_total` | `Integer` | n total de la partición |
| `n_excluido` | `Integer` | n excluido |
| `cobertura` | `Float` | `n / n_total` |
| `ic_inferior`, `ic_superior` | `Float` nullable | Intervalo de confianza |
| `metodo_ic` | `String(64)` nullable | Método declarado explícitamente |
| `motivo_no_calculable` | `Text` nullable | Por qué no hay número |

**`ejecucion_corp`** guarda `tabla_confiabilidad`, `descomposicion_brier`,
`calibracion_antes`, `calibracion_despues` y `trazabilidad_transformaciones`
(todas **JSON**).

**`comparacion_flujos`** registra `flujo_a`, `flujo_b`, `particion`, `diseno`
(`pareado` | `independiente` | `por_grupos`, RF-093), `n_pares`, `comparable`
(`Boolean`) y `motivo_no_comparable`. La columna `comparable` es la que permite
**no declarar ganador** cuando el diseño no lo permite (sección 6.11).

### 2.8 MOD-13 / MOD-14 — Auditoría, artefactos y tesis

| # | Tabla | Propósito | PK | Relaciones (FK reales) |
|---:|---|---|---|---|
| 25 | `evento_auditoria` | **Append-only.** Acciones críticas (RF-106, RF-111) | `id` autoincrement | Sin FK. Índices `ix_auditoria_exp`, `ix_auditoria_accion` |
| 26 | `artefacto` | Documento, figura o exportación con hash (RF-107) | `artefacto_id` `String(64)` | Sin FK |
| 27 | `afirmacion_tesis` | Afirmación con su evidencia (RF-101..RF-105) | `id` autoincrement | Sin FK |
| 28 | `documento_tesis` | Versión del documento de tesis (RF-102) | `id` autoincrement | Sin FK |

**`evento_auditoria` encadena por hash.** `hash_anterior` + `hash_evento`
permiten detectar la eliminación o alteración de un evento intermedio. El primer
evento usa la cadena literal `"GENESIS"` como `hash_anterior`
(`platform_service.py:86`).

**`afirmacion_tesis` impide el soporte falso.** `tipo_afirmacion` ∈ {`observado`,
`sintetico`, `inferencia`, `hipotesis`, `propuesta`, `limitacion`} y
`estado_soporte` por defecto **`PENDIENTE_DE_SOPORTE`** (RF-104).

**`documento_tesis`** fuerza `estado_titulo = "PROVISIONAL"` por defecto
(sección 6.12, Etapa 6).

### 2.9 Índices declarados

| Índice | Tabla | Columnas |
|---|---|---|
| `ix_experimento_estado` | `experimento` | `estado` |
| `ix_unidad_experimento` | `unidad_analisis` | `experimento_id` |
| `ix_unidad_grupo` | `unidad_analisis` | `grupo` |
| `ix_evaluacion_unidad` | `evaluacion` | `unidad_id` |
| `ix_evaluacion_exp` | `evaluacion` | `experimento_id` |
| `ix_prediccion_run_unidad` | `prediccion` | `(run_id, unidad_id)` |
| `ix_particion_exp` | `asignacion_particion` | `(experimento_id, particion)` |
| `ix_auditoria_exp` | `evento_auditoria` | `experimento_id` |
| `ix_auditoria_accion` | `evento_auditoria` | `accion` |

### 2.10 Restricciones de unicidad declaradas

| Restricción | Tabla | Columnas |
|---|---|---|
| `uq_version_exp` | `experimento_version` | `(experimento_id, version)` |
| `uq_variable_proyecto` | `variable` | `(proyecto_id, nombre)` |
| `uq_categoria_exp` | `categoria` | `(experimento_id, codigo)` |
| `uq_rol_version` | `rol` | `(proyecto_id, rol_id, version)` |
| `uq_skill_version` | `skill` | `(proyecto_id, skill_id, version)` |
| `uq_agente_version` | `agente` | `(proyecto_id, agente_id, version)` |
| `uq_subagente_version` | `subagente` | `(proyecto_id, subagente_id, version)` |
| `uq_workflow_version` | `workflow` | `(proyecto_id, workflow_id, version)` |
| `uq_fase_exp` | `fase` | `(experimento_id, fase_id)` |
| `uq_regla_version` | `regla` | `(experimento_id, regla_id, version)` |

---

## 3. Diagrama de relaciones agrupado por módulo

```
┌─ MOD-01 PROYECTO Y EXPERIMENTO ──────────────────────────────────────────────┐
│                                                                              │
│   ┌──────────────┐            ┌───────────────────┐   ┌───────────────────┐  │
│   │   proyecto   │◄───────────│   experimento     │◄──│ experimento_      │  │
│   │  PK proyecto │  1     N   │ PK experimento_id │1 N│ version           │  │
│   │     _id      │            │ FK proyecto_id    │   │ PK id             │  │
│   │  modo_datos  │            │ estado · semilla  │   │ uq(exp_id,version)│  │
│   └──────┬───────┘            │ diseno [JSON]     │   └───────────────────┘  │
│          │                    └─────────┬─────────┘                          │
└──────────┼──────────────────────────────┼────────────────────────────────────┘
           │                              │
   ┌───────┼──────────────┬───────────────┼──────────────┬───────────────┐
   │       │              │               │              │               │
   ▼       ▼              ▼               ▼              ▼               ▼
┌──────────────────┐ ┌──────────┐ ┌──────────────┐ ┌──────────┐ ┌─────────────┐
│ MOD-02 CONTENIDO │ │MOD-03    │ │MOD-04/05/06  │ │MOD-07/08 │ │MOD-09       │
│                  │ │AGENTES   │ │FLUJOS·FASES· │ │EVALUAC.  │ │EJECUCIÓN    │
│ fuente_datos ────┼─┤          │ │REGLAS        │ │          │ │             │
│ variable         │ │ rol      │ │              │ │evaluador │ │ ejecucion   │
│ unidad_analisis  │ │ skill    │ │ workflow     │ │evaluacion│ │ prediccion  │
│ evidencia ───────┘ │ agente   │ │ fase         │ │adjudicac.│ │ asignacion_ │
│ categoria        │ │subagente │ │ regla        │ │          │ │ particion   │
└────────┬─────────┘ └──────────┘ └──────────────┘ └──────────┘ └──────┬──────┘
         │                                                             │
         │   (unidad_analisis es referenciada por evidencia)           │
         ▼                                                             ▼
┌──────────────────────────────────┐  ┌──────────────────────────────────────┐
│ MOD-13/14 AUDITORÍA Y TESIS      │  │ MOD-10/11 RESULTADOS                 │
│                                  │  │                                      │
│ evento_auditoria  (append-only)  │  │ resultado_estadistico                │
│   hash_anterior → hash_evento    │  │   valor + n + n_total + n_excluido   │
│ artefacto         (hash_sha256)  │  │   + cobertura + ic_* + metodo_ic     │
│ afirmacion_tesis                 │  │ ejecucion_corp                       │
│ documento_tesis   (PROVISIONAL)  │  │ comparacion_flujos                   │
└──────────────────────────────────┘  └──────────────────────────────────────┘
```

### 3.1 Tablas append-only (marcadas arriba)

```
   ┌────────────┐  ┌───────────────┐  ┌────────────┐  ┌──────────────────┐
   │ evaluacion │  │ adjudicacion  │  │ prediccion │  │ evento_auditoria │
   └─────┬──────┘  └──────┬────────┘  └─────┬──────┘  └────────┬─────────┘
         │                │                 │                  │
         └────────────────┴────────┬────────┴──────────────────┘
                                   ▼
              trg_<tabla>_no_update  +  trg_<tabla>_no_delete
                    RAISE(ABORT, 'Registro append-only: …')
```

---

## 4. Decisión de diseño: normalizado + JSON versionado

La sección 7 de la especificación lo exige literalmente, y `db_models.py:1-10`
la cita en su cabecera:

> «No debe implementarse todo como un único JSON. Se deberán utilizar entidades
> normalizadas para los datos estructurales y JSON versionado para
> configuraciones flexibles de agentes, reglas y flujos.»

### 4.1 Por qué NO un único JSON

Un solo documento JSON habría sido más rápido de escribir, pero habría destruido
exactamente lo que el protocolo necesita:

| Requisito | Por qué un JSON único lo impide |
|---|---|
| **RF-084** — una unidad no puede estar en dos particiones | Requiere una **clave primaria** sobre `unidad_id`; un JSON no la impone |
| **RF-067 / RF-111** — inmutabilidad de evaluaciones y predicciones | Requiere **disparadores SQL** sobre una tabla real; no hay disparadores sobre un campo JSON |
| **RF-081** — reproducibilidad de la semilla | Requiere unicidad de `unidad_id` por experimento |
| **RF-093** — comparabilidad por unidades comunes | Requiere poder **unir** y **contar** por `unidad_id`: es una operación relacional |
| **RF-106** — cadena de auditoría verificable | Requiere orden por `id` autoincrement y comparación de hashes fila a fila |
| Índices de consulta | `ix_particion_exp`, `ix_prediccion_run_unidad` no existen sobre un JSON |

### 4.2 Por qué SÍ JSON para lo flexible

| Columna JSON | Tabla | Por qué es JSON y no columnas |
|---|---|---|
| `diseno` | `experimento` | Especificación del diseño: cambia de forma entre experimentos |
| `instantanea` | `experimento_version` | Copia congelada de estructura variable |
| `claves` | `unidad_analisis` | Las claves de bloqueo **las declara el investigador** (`asignatura`, `docente`, institución…); nº variable |
| `atributos` | `unidad_analisis` | Atributos por unidad no conocidos de antemano (`fenotipo`, `evidencia`, …) |
| `configuracion` | `rol`, `skill`, `agente`, `subagente`, `workflow` | Configuraciones flexibles de agentes y flujos: la especificación las nombra explícitamente |
| `condicion`, `accion` | `regla` | Reglas configurables sin tocar el esquema |
| `insumos`, `salidas`, `responsables`, `precondiciones`, `criterios_cierre` | `fase` | Listas de longitud variable |
| `detalle_por_fase` | `prediccion` | Trazabilidad por fase y subagente (RF-070) |
| `versiones_usadas` | `ejecucion` | Versiones de modelo, prompt, skill y herramienta (RF-027) |
| `metadatos` | varias | Espacio de extensión explícito |

### 4.3 Cómo se versiona el JSON

Las cinco entidades configurables comparten **el mismo contrato de versionado**,
que es lo que hace la reproducibilidad estructural en vez de nominal:

| Columna | Tipo | Papel |
|---|---|---|
| `version` | `String(32)` | Versión semántica, por defecto `1.0.0` |
| `estado_version` | `String(16)` | `borrador` \| `publicada` \| `retirada` |
| `hash_contenido` | `String(64)` | SHA-256 **canónico** del contenido |
| `configuracion` | JSON | El contenido flexible |

El hash es **canónico e insensible al orden de claves**: `hash_canonico()` en
`domain/agents/models.py:28` serializa con `sort_keys=True`,
`ensure_ascii=False` y `separators=(",", ":")`. Está probado:
`test_el_hash_es_estable_ante_el_orden_de_claves`.

`Versionado.publicar()` (`models.py:53`) **rechaza republicar** una versión ya
publicada y exige publicar una nueva. Así, RF-030 y RF-054 —«una versión no
cambia durante una ejecución congelada»— son una propiedad del objeto, no una
disciplina del programador.

---

## 5. Las cuatro tablas append-only

### 5.1 Cuáles son y qué protegen

`db_models.py:728-733` declara la tupla que gobierna todo:

```python
TABLAS_APPEND_ONLY: tuple[str, ...] = (
    "evaluacion",
    "adjudicacion",
    "prediccion",
    "evento_auditoria",
)
```

| Tabla | Qué protege | Requisito |
|---|---|---|
| `evaluacion` | El juicio emitido por un evaluador | RF-063, RF-067, RF-111 |
| `adjudicacion` | La resolución de una discrepancia | RF-062, RF-063 |
| `prediccion` | La predicción congelada antes de leer etiquetas | RF-087, RF-089, RF-111 |
| `evento_auditoria` | La traza de la acción crítica | RF-106, RF-111 |

### 5.2 Los disparadores que lo hacen cumplir

Se instal **8 disparadores** (2 por tabla) en `_crear_disparadores_append_only()`
(`db_models.py:736`), que corre en el evento `after_create` del metadato
(`db_models.py:767`) y se **reafirman** en `crear_esquema()`
(`database.py:68-94`) para esquemas preexistentes:

```sql
CREATE TRIGGER IF NOT EXISTS trg_<tabla>_no_update
BEFORE UPDATE ON <tabla>
BEGIN
    SELECT RAISE(ABORT,
        'Registro append-only: <tabla> no admite UPDATE.');
END;

CREATE TRIGGER IF NOT EXISTS trg_<tabla>_no_delete
BEFORE DELETE ON <tabla>
BEGIN
    SELECT RAISE(ABORT,
        'Registro append-only: <tabla> no admite DELETE.');
END;
```

**Los disparadores se crean por tabla, con nombre derivado**, de modo que
`verificar_append_only()` (`database.py:117`) puede auditar su existencia real
consultando `sqlite_master`:

```sql
SELECT name FROM sqlite_master WHERE type='trigger' AND tbl_name = :t
```

y comprobar `tiene_update = any(d.endswith("_no_update"))` y
`tiene_delete = any(d.endswith("_no_delete"))`, devolviendo veredicto `PASA`
solo si existen ambos.

### 5.3 Por qué la inmutabilidad es estructural y no una convención

**La diferencia es la que decidió el diseño.** Una convención de código («no
llames a `UPDATE` sobre esta tabla») falla en cuanto alguien escribe un script de
mantenimiento; un disparador falla en el motor, para todos los caminos.

El motivo está citado literalmente en `db_models.py:739-742`:

> «Motivo: la inmutabilidad debe ser estructural, no una convención de código. En
> el proyecto de origen, **`ADV-R03-06`** encontró una copia de respaldo con **16
> adjudicaciones reales** frente a un registro oficial de **0 bytes**: sin
> inmutabilidad estructural, un registro puede desaparecer sin dejar rastro.»

De ahí las tres propiedades que la plataforma obtiene y una convención no daría:

| Propiedad | Convención de código | Disparador SQL |
|---|---|---|
| Protege ante código nuevo o ajeno | No | **Sí** — el motor rechaza |
| Protege ante un script de mantenimiento | No | **Sí** |
| Es auditable por un tercero | No | **Sí** — `verificar_append_only()` lee `sqlite_master` |
| Deja rastro del intento | No | **Sí** — `RAISE(ABORT)` con mensaje explícito |

La prueba se ejecuta en dos niveles: `tests/integration/test_api.py` y el paso 13
de `scripts/demostracion_integral.py`, que verifica las cuatro tablas:

```python
checks = [verificar_append_only(motor, t)
          for t in ("evaluacion", "adjudicacion", "prediccion",
                    "evento_auditoria")]
paso("13. Los registros críticos son append-only a nivel de motor",
     all(c["veredicto"] == "PASA" for c in checks),
     "disparadores UPDATE/DELETE activos en 4 tablas")
```

### 5.4 Limitación declarada de los disparadores

`_al_crear_esquema` envuelve la creación en `try/except Exception: pass`
(`db_models.py:767-775`) con este comentario: «Motor sin soporte de disparadores
SQLite: la aplicación comprueba la inmutabilidad también en la capa de
servicio». Es decir: **si el motor no soporta disparadores, la creación del
esquema no falla silenciosamente al usuario, pero la protección degrada a la capa
de servicio**. Se declara aquí porque es una degradación real, no teórica.

### 5.5 Qué NO son append-only

Ninguna otra de las 20 tablas restantes tiene disparadores. En particular
`resultado_estadistico`, `comparacion_flujos`, `ejecucion_corp` y `artefacto`
**admiten** `UPDATE` y `DELETE`. Se declara para no atribuir a todo el esquema una
garantía que solo tienen cuatro tablas.

---

## 6. La clave primaria de `asignacion_particion`

`db_models.py:555-574`:

```python
class AsignacionParticion(Base):
    """Asignación de una unidad a una partición (RF-081, RF-084).

    La clave primaria es ``unidad_id``: una unidad no puede estar en dos
    particiones. Es la garantía estructural, no una comprobación posterior.
    """

    __tablename__ = "asignacion_particion"

    unidad_id: Mapped[str] = mapped_column(String(128), primary_key=True)
    experimento_id: Mapped[str] = mapped_column(String(64), nullable=False)
    particion: Mapped[str] = mapped_column(String(16), nullable=False)
    componente_id: Mapped[str] = mapped_column(String(128), default="")
    semilla: Mapped[int] = mapped_column(Integer, default=0)
    creado_en: Mapped[datetime] = mapped_column(DateTime, default=_ahora)

    __table_args__ = (
        Index("ix_particion_exp", "experimento_id", "particion"),
    )
```

### 6.1 Por qué una PK simple sobre `unidad_id` impide la doble pertenencia

La clave primaria de una tabla relacional implica **unicidad** y **no nulidad**.
Con `unidad_id` como única columna de la PK:

1. **Un segundo `INSERT` con el mismo `unidad_id` viola la PK** y el motor lo
   rechaza. No existe forma de que una unidad quede registrada dos veces.
2. **No puede existir una fila sin `unidad_id`**: la no nulidad de la PK impide
   una asignación huérfana.
3. La garantía **no depende de que el código la compruebe**. Es una propiedad del
   esquema: cualquier escritor, incluidas herramientas externas, la respeta.

La consecuencia es que **RF-084** («una unidad no puede pertenecer a dos
particiones») se cumple **por construcción**, no por validación previa.

### 6.2 Cómo se respeta en la práctica

`ServicioPlataforma.construir_particiones` (`platform_service.py:547`) usa
`self.s.merge(...)` en lugar de `self.s.add(...)`:

```python
for uid, particion in resultado.asignacion.items():
    self.s.merge(
        AsignacionParticion(
            unidad_id=uid, experimento_id=experimento_id,
            particion=particion,
            componente_id=resultado.mapa_componente.get(uid, ""),
            semilla=int(parametros.get("semilla", exp.semilla)),
        )
    )
```

`merge` resuelve por PK: si la unidad ya existía, **actualiza** en lugar de
insertar una segunda fila. Combinado con la PK, el resultado es que reconstruir
particiones con otra semilla **reasigna** sin duplicar. El comentario del servicio
lo explica: «La asignación se persiste SIEMPRE, incluso si bloquea: el auditor
necesita ver exactamente qué se propuso y por qué se rechazó».

### 6.3 La segunda garantía: `componente_id`

`componente_id` guarda el identificador del componente conectado que produjo la
asignación. Permite **auditar la disjunción por grupos**: si todas las unidades de
un mismo `componente_id` comparten `particion`, la disjunción por claves de
bloqueo se sostiene. Es la columna que hace verificable D-03 a posteriori.

### 6.4 Lo que la PK NO garantiza

| No garantiza | Por qué | Dónde se cubre |
|---|---|---|
| Que la unidad pertenezca al experimento de la fila | No hay FK a `unidad_analisis` | Capa de servicio |
| Que `particion` sea una de las cuatro válidas | No hay `CHECK` | `leakage.construir_particiones` valida las proporciones |
| Que la disjunción sea **por claves de bloqueo** | La PK solo mira `unidad_id` | `_medir_intersecciones` y `_peor_contaminacion` (ADV-R03-02) |
| Que existan las cuatro particiones | Una PK no cuenta filas | Puerta **G-07** en `lifecycle.py` |

> **Punto crítico y ya verificado en el proyecto de origen.** La disjunción por
> `unidad_id` es **necesaria pero no suficiente**: `ADV-R03-02` documentó 49,6 %
> de TRAIN contaminado **con disjunción de `unidad_id` igual a cero**. La PK de
> esta tabla resuelve el primer problema; el segundo lo resuelve
> `engines/adversarial/leakage.py`, y la prueba
> `test_detecta_fuga_por_asignatura_con_unidad_id_disjunto` comprueba
> explícitamente que las intersecciones por `unidad_id` son todas 0 **y** que el
> veredicto es `BLOQUEA`.

---

## 7. Cómo migrar a PostgreSQL

La migración es una **ruta declarada**, no un requisito (D-10.2). Se documenta
qué cambia y qué no.

### 7.1 Qué CAMBIA

| # | Elemento | SQLite (actual) | PostgreSQL (destino) | Motivo |
|---|---|---|---|---|
| 1 | **Motor / URL** | `sqlite+pysqlite:///<ruta>` | `postgresql+psycopg://usuario@host/bd` | Cambia el dialecto |
| 2 | **Creación del motor** | `crear_motor()` con `Path(...).parent.mkdir()` | Sin gestión de archivos: la BD es un servicio | Desaparece el manejo de rutas |
| 3 | **PRAGMA** | `foreign_keys=ON`, `journal_mode=WAL` | **Se eliminan**: son sintaxis SQLite. Las FK son nativas y el WAL no aplica | Los `PRAGMA` no existen en PostgreSQL |
| 4 | **Tipo JSON** | `JSON` (texto almacenado) | **`JSONB`** — binario, indexable con GIN, consultable con operadores `@>`, `?`, `->>` | PostgreSQL ofrece `JSONB`; SQLAlchemy lo expone con `postgresql.JSONB` |
| 5 | **Disparadores** | `CREATE TRIGGER … BEFORE UPDATE … SELECT RAISE(ABORT, …)` | `CREATE TRIGGER … BEFORE UPDATE … EXECUTE FUNCTION <fn>()` con `RAISE EXCEPTION` en PL/pgSQL | La sintaxis de disparador y el mecanismo de aborto difieren |
| 6 | **Sintaxis de FK** | `PRAGMA foreign_keys=ON` lo activa | Nativo y siempre activo | No hay que activarlo |
| 7 | **Autoincrement** | `INTEGER PRIMARY KEY AUTOINCREMENT` implícito | `GENERATED BY DEFAULT AS IDENTITY` o `SERIAL` | SQLAlchemy `Integer, autoincrement=True` lo traduce |
| 8 | **`String(n)` sin límite** | No se aplica | `VARCHAR(n)` **sí se aplica** | Hay que revisar longitudes: `String(512)` en `artefacto.ruta` y `fuente_datos.origen` |
| 9 | **Concurrencia** | Un escritor (WAL permite lectores) | MVCC completo | Mejora la concurrencia |
| 10 | **`verificar_append_only()`** | Lee `sqlite_master` | Debe leer `pg_trigger` / `information_schema.triggers` | Cambia la consulta de auditoría |
| 11 | **Tipos `DateTime` con zona** | `DateTime` sin `timezone=True` | Conviene `TIMESTAMPTZ` | `_ahora()` ya devuelve UTC con `timezone.utc`, pero la columna no guarda la zona |

### 7.2 Qué **NO** cambia

| # | Elemento | Por qué se conserva |
|---|---|---|
| 1 | **Las 24 entidades y sus nombres de tabla** | El modelo es portable: `__tablename__` no depende del dialecto |
| 2 | **Las claves primarias** | Incluida la PK de `asignacion_particion`: la garantía de RF-084 se conserva idéntica |
| 3 | **Todas las FK declaradas** | Se traducen 1:1 |
| 4 | **Las 10 restricciones de unicidad** | Se traducen 1:1 |
| 5 | **Los 9 índices** | Se traducen 1:1 |
| 6 | **La semántica de las 4 tablas append-only** | **Sigue siendo estructural**: cambia la sintaxis del disparador, no la garantía. La inmutabilidad no se degrada a convención |
| 7 | **El contenido de las columnas JSON** | El *contenido* no cambia; cambia el tipo de almacenamiento. `hash_canonico()` opera sobre el diccionario Python, no sobre el texto de la BD, de modo que **los hashes se conservan idénticos** |
| 8 | **`hash_canonico()` y el versionado** | Independientes del motor: operan sobre objetos Python |
| 9 | **Toda la capa de dominio** (`domain/`) | No toca la base de datos (con la excepción diferida ya declarada en `builder.py`) |
| 10 | **Todo el motor estadístico** (`engines/`) | Cero dependencia de la base de datos |
| 11 | **Las 301 pruebas** | Salvo las que consultan `sqlite_master` |
| 12 | **El contrato de las 26 rutas** | La API no cambia |
| 13 | **La decisión D-10.2** | SQLite sigue siendo correcto para la demostración local (RNF-014) |

### 7.3 Trabajo concreto para migrar

| Paso | Acción | Archivo afectado |
|---:|---|---|
| 1 | Añadir `psycopg[binary]` a `requirements.txt` | `requirements.txt` |
| 2 | Parametrizar `crear_motor()` por dialecto, sin los `PRAGMA` | `app/backend/database.py` |
| 3 | Reescribir `_crear_disparadores_append_only()` en PL/pgSQL | `app/backend/db_models.py` |
| 4 | Cambiar las columnas JSON a `postgresql.JSONB` con `with_variant` | `app/backend/db_models.py` |
| 5 | Reescribir la consulta de `verificar_append_only()` | `app/backend/database.py` |
| 6 | Revisar longitudes de `String(n)` | `app/backend/db_models.py` |
| 7 | Introducir Alembic (hoy no hay herramienta de migración) | Nuevo |
| 8 | Añadir `timezone=True` a las columnas `DateTime` | `app/backend/db_models.py` |

> **Advertencia de honestidad.** Los 8 pasos anteriores son **trabajo pendiente
> identificado**, no trabajo realizado. **Ninguna prueba se ha ejecutado contra
> PostgreSQL** y no existe configuración de PostgreSQL en el repositorio. El
> estado de la migración es: **NO_IMPLEMENTADO / NO_VERIFICADO**.

---

## 8. Cómo verificar este documento

```powershell
# 1. Las 24 entidades y sus nombres de tabla
Select-String -Path app\backend\db_models.py -Pattern '^class \w+\(Base\)|__tablename__'

# 2. Las 4 tablas append-only
Select-String -Path app\backend\db_models.py -Pattern 'TABLAS_APPEND_ONLY' -Context 0,6

# 3. Los disparadores realmente instalados en una base creada
python -c "
import sys; sys.path.insert(0,'.')
from app.backend.database import crear_motor, crear_esquema, verificar_append_only
m = crear_motor(en_memoria=True); crear_esquema(m)
for t in ('evaluacion','adjudicacion','prediccion','evento_auditoria'):
    print(verificar_append_only(m, t))
"

# 4. La suite completa (301 pruebas)
python -m pytest -q
```

---

## 9. Limitaciones declaradas

| # | Limitación | Estado |
|---|---|---|
| 1 | 8 tablas creadas **sin endpoint que las escriba**: `fase`, `regla`, `evidencia`, `artefacto`, `ejecucion_corp`, `comparacion_flujos`, `afirmacion_tesis`, `documento_tesis` | Verificado |
| 2 | Varias columnas `*_id` son referencias **lógicas sin FK** (`prediccion.run_id`, `resultado_estadistico.experimento_id`, `agente.coordinador`, `subagente.agente_coordinador`) | Verificado |
| 3 | Los disparadores degradan a la capa de servicio si el motor no los soporta (`try/except` silencioso) | Verificado |
| 4 | Solo 4 de 24 tablas son append-only | Verificado |
| 5 | Sin herramienta de migración de esquema (no hay Alembic) | Verificado |
| 6 | La columna `particion` no tiene `CHECK` de valores válidos | Verificado |
| 7 | La migración a PostgreSQL **no se ha ejecutado ni probado** | `NO_VERIFICADO` |
| 8 | No hay autenticación ni RBAC: cualquier proceso local escribe | Fuera del alcance de la primera versión |
