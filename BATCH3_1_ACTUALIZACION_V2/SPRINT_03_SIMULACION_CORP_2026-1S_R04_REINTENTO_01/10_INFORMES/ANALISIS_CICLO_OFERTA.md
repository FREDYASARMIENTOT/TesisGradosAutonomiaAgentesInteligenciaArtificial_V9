# ANÁLISIS DEL CICLO DE OFERTA — R04 REINTENTO 01

**Ronda:** `SPRINT_03_SIMULACION_CORP_2026-1S_R04_REINTENTO_01`
**Fecha UTC:** 2026-12-08 · **Idioma:** es-CO
**Naturaleza:** simulación sintética. **NO** representa el proceso institucional real.

---

## 1. El modelo de dos niveles

La ampliación conceptual del reintento es que el objeto de análisis **no es solo la
unidad de oferta**, sino el **ciclo de vida de su gestión**.

| Nivel | Identificador | Qué representa |
|---|---|---|
| **Nivel 1 — Unidad de oferta** | `UNIDAD_OFERTA_ACADEMICA = Periodo + Id. Asignatura + Grupo` | 4.274 unidades |
| **Nivel 2 — Expediente de gestión** | `expediente_id` | 4.274 expedientes con 15.859 versiones |

**Regla crítica:** las versiones de una misma unidad **permanecen vinculadas**. No se
cuentan como unidades independientes. Esto obliga a que las particiones se agrupen
por unidad, de modo que **todas las versiones de una oferta caigan en la misma
partición**. Sin esa precaución habría **fuga entre versiones**: el mismo expediente
en TRAIN y en TEST.

**Verificación:** 0 unidades en dos particiones (`P18_fuga_particiones`).

---

## 2. Máquina de estados

```
BORRADOR
   │ el coordinador construye
   ▼
PRESENTADA_A_REVISION ──► EN_REVISION
                              │
              ┌───────────────┴───────────────┐
              ▼                               ▼
        (algún evaluador                 (ninguno
         devuelve)                        devuelve)
              │                               │
              ▼                               ▼
          DEVUELTA                  APROBADA_PARA_PUBLICACION
              │                               │
              ▼                               │
          AJUSTADA ──► REVALIDADA ──► CERRADA ◄┘
              │                          │
              │ (máx. 3 ciclos)          │ novedad post-cierre
              ▼                          ▼
      ESCALAMIENTO_REQUERIDO    ENMIENDA_POST_CIERRE
                                         │
                                         ▼
                              REVALIDADA_POST_CIERRE
                                         │
                                         ▼
                              PUBLICADA_PARA_INSCRIPCION
```

**Reglas declaradas:**

1. **El coordinador NO arbitra las discrepancias.** Es el constructor de la oferta:
   no puede ser juez de su propia propuesta.
2. **Las versiones no se sobrescriben.** Cada ajuste crea una versión nueva; la
   versión cerrada se conserva íntegra.
3. **La autoridad de escalamiento no se inventa.** Si el escalamiento exige una
   autoridad no definida en la fuente, se declara `NO_VERIFICABLE`.

---

## 3. Resultados del ciclo

### 3.1 Volumen

| Elemento | Cantidad |
|---|---:|
| Expedientes | 4.274 |
| Versiones totales | 15.859 |
| Devoluciones | 5.025 |
| Ajustes del coordinador | 5.025 |
| Revalidaciones | 5.025 |
| Enmiendas post-cierre | 341 |
| Escalamientos | 679 |

### 3.2 Quién detecta las novedades

| Detección | Cantidad | % del total |
|---|---:|---:|
| Sólo evaluador B (Registro y Control) | 2.008 | 40,0 % |
| Ambos evaluadores | 1.897 | 37,8 % |
| Sólo evaluador A (Secretaría Académica) | 1.120 | 22,3 % |

**Interpretación:** B devuelve más que A porque su rúbrica es **más estricta en la
dimensión operativa** (sensibilidad 0,95 frente a 0,55) y porque el escenario más
frecuente sin novedad (E01, 836 expedientes) incluye casos donde B detecta
capacidad límite que A considera aceptable.

### 3.3 Ciclos necesarios

| Ciclo | Ajustes | Acumulado |
|---|---:|---:|
| 1 | 3.667 | 85,8 % de los expedientes con devolución |
| 2 | 679 | |
| 3 | 679 | |
| **Escalamiento** | **679** | superan el máximo de 3 ciclos |

**Lectura:** el **85,8 %** de los expedientes con novedad se resuelve en **un solo
ciclo**. Un **15,9 %** no se resuelve ni en tres, y escala.

### 3.4 Resultado final

| Indicador | Valor |
|---|---:|
| Aprobados a la primera | **14,20 %** |
| Corregidos tras devolución | **85,80 %** |
| Con novedades residuales | **15,89 %** |
| Publicados para inscripción | 3.595 |
| Escalamiento requerido | 679 |

| Estado final | Expedientes |
|---|---:|
| `PUBLICADA_PARA_INSCRIPCION` | 3.595 |
| `ESCALAMIENTO_REQUERIDO` | 679 |

---

## 4. Enmiendas posteriores al cierre

Tras el cierre pueden aparecer novedades que obligan a una **enmienda**. En el
reintento se modelan dos tipos sobre **341 expedientes**:

| Tipo | Cantidad | Qué modela |
|---|---:|---|
| `CAMBIO_AULA_POST_CIERRE` | 183 | cambio de espacio que afecta la logística de inscripción |
| `REACTIVACION_GRUPO` | 158 | grupo que vuelve a estar disponible |

**Garantía de trazabilidad:** cada enmienda registra:

- la **versión cerrada conservada** (`version_cerrada_conservada`),
- la **versión enmendada** (`version_enmendada`),
- si **afecta la inscripción**,
- si **requiere revalidación**.

La versión cerrada **nunca se reemplaza silenciosamente**: la enmienda crea una
versión nueva y el historial permite reconstruir qué información estaba disponible
en cada etapa.

---

## 5. Calidad de las correcciones

| Métrica | Valor |
|---|---:|
| Ajustes realizados | 5.025 |
| Novedades atendidas (total) | — ver `AJUSTES_COORDINADOR.jsonl` |
| Corrección parcial | 153 expedientes |
| Reincidencia tras corrección | 110 expedientes |

**Dos patrones de fallo modelados:**

1. **Corrección parcial** (153): el coordinador atiende una de dos novedades. La
   revalidación detecta la restante y el ciclo continúa.
2. **Reincidencia** (110): la novedad reaparece tras una primera corrección. El
   expediente vuelve a ser observado en el ciclo siguiente.

Estos dos patrones son los que producen el **15,89 % de novedades residuales** y, en
última instancia, los **679 escalamientos**.

---

## 6. Trazabilidad

Cada versión registra:

| Campo | Contenido |
|---|---|
| `version_oferta_id` | identificador único de la versión |
| `version_origen` | versión de la que deriva (`None` solo para la inicial) |
| `expediente_id` | expediente al que pertenece |
| `unidad_id` | unidad de oferta (nivel 1) |
| `estado` | estado de la máquina |
| `hash_version` | hash del contenido + origen |
| `cambios` | lista de campos modificados con valor anterior y nuevo |
| `is_synthetic` | **siempre `true`** |

**Verificaciones ejecutadas:**

- `P05_consistencia_versiones`: 15.859 versiones, 0 raíces que no sean `BORRADOR`,
  0 identificadores duplicados.
- `P12_ajuste_oferta`: 5.025 ajustes, **0** versiones derivadas iguales a su origen,
  **0** versiones derivadas con más de un origen, **1 versión nueva por ajuste**.
- `P06_overlay_separado`: 4.498 cambios de overlay, **todos** marcados
  `is_synthetic`; el banco base **no** está marcado como sintético.
- `P13_revalidacion`: 5.025 revalidaciones = 5.025 ajustes.
- `P14_enmienda_post_cierre`: 341 enmiendas, **todas** conservan la versión cerrada.

---

## 7. Advertencia de naturaleza

**Este ciclo es una SIMULACIÓN.**

La fuente 2026-1S es una **fotografía** de la oferta académica. **No contiene** el
historial de devoluciones, correcciones, revalidaciones ni enmiendas que hayan
ocurrido realmente. Por lo tanto:

- Los **ciclos de devolución** son escenarios diseñados, no hechos observados.
- Las **341 enmiendas post-cierre** son sintéticas, no eventos registrados.
- Los **escenarios** no estiman la **frecuencia real** de novedades institucionales.
- Los **actores** son simulaciones: no representan a funcionarios reales.

**Lo que sí es real:** la estructura de la oferta (unidades, asignaturas, grupos,
créditos, capacidades, horarios) proviene de la fuente oficial verificada por
SHA-256. La simulación **opera sobre esa estructura**, no sobre datos inventados.

---

## 8. Conclusión

El modelo de dos niveles permite observar algo que R04 no podía: **cómo un defecto
inicial se propaga o se resuelve a lo largo de un ciclo de revisión**.

Los tres hallazgos principales:

1. **La mayoría de las novedades se resuelve en un ciclo** (85,8 %), lo que sugiere
   que el mecanismo de devolución es efectivo para defectos simples.
2. **Un núcleo duro no se resuelve** (15,9 %): corresponde a correcciones parciales
   y reincidencias, que exigen **más de tres ciclos** o una **autoridad superior**
   que la fuente no define.
3. **La trazabilidad es reconstructible**: para cada expediente puede recuperarse
   qué versión estuvo vigente en cada etapa, qué cambió y por qué.
