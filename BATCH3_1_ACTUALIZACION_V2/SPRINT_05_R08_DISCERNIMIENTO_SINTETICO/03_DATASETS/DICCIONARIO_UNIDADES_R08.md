# DICCIONARIO DE UNIDADES — R08

**Mundo experimental:** `R08_SYNTHETIC_OFFERING_WORLD`
**Dataset:** `UNIDADES_ANALISIS_R08` · **Registros:** `REGISTROS_ORIGEN_R08`
**Versión:** `R08-DICC-1.0.0` · **Fecha:** 2026-12-11

> **Datos SINTÉTICOS.** Ningún registro corresponde a una persona ni a una operación
> institucional real. Los periodos `2026-1S` y `2026-1E` son etiquetas de escenario.

---

## 1. Unidad analítica

```
u_i = (periodo, id_asignatura_sintetico, grupo_sintetico)
```

| Propiedad | Valor verificado |
|---|---|
| Unidades | **4.000** |
| Claves duplicadas | **0** |
| Claves mal formadas | **0** |
| Veredicto de integridad | **PASA** |

Un registro de origen **no** es una unidad independiente y no se cuenta como tal.

---

## 2. Campos de `UNIDADES_ANALISIS_R08`

| Campo | Tipo | Descripción |
|---|---|---|
| `unidad_analisis_id` | texto | Clave compuesta `periodo::asignatura::grupo` |
| `periodo` | texto | `2026-1S` o `2026-1E` — **etiqueta de escenario sintético** |
| `id_asignatura_sintetico` | texto | Identificador sintético, p. ej. `ASIG_PRE_0000` |
| `grupo_sintetico` | texto | `G01`, `G02`, … |
| `nivel_formacion` | texto | `PREGRADO` o `POSGRADO` |
| `programa_sintetico_id` | texto | Programa sintético |
| `plan_sintetico_id` | texto | Plan de estudios sintético |
| `tipo_asignatura` | texto | `OBLIGATORIA`, `ELECTIVA`, `BASICA` |
| `tipo_grupo` | texto | `REGULAR`, `COMPARTIDO`, `ESPECIAL` |
| `docente_sintetico_id` | texto | Docente principal (`DOC_SIM_*`); puede ser nulo |
| `id_evento_oferta` | texto | Evento de oferta sintético |
| `estado_oferta` | texto | Estado en el escenario |
| `escenario` | texto | `A_IDEAL_CONTROLADO`, `B_REALISTA_SINTETICO`, `C_ADVERSARIAL` |
| `n_registros_origen` | entero | Cuántos registros originaron la unidad |
| `n_fuentes` | entero | Cuántos tipos de fuente distintos aportaron |
| `n_docentes_asignados` | entero | **Conteo** de docentes (no identidad) |
| `n_eventos` | entero | Eventos asociados |
| `n_evidencias` | entero | Evidencias previas |
| `n_contradicciones` | entero | Contradicciones entre fuentes |
| `n_campos_ausentes` | entero | Campos sin dato (**no** convertidos en cero) |
| `n_duplicados_exactos` | entero | Duplicados exactos detectados |
| `n_duplicados_semanticos` | entero | Duplicados semánticos detectados |
| `registros_agrupados` | texto | Identificadores de los registros consolidados |
| `regla_agrupacion_aplicada` | texto | `R08-AGG-V1` |
| `hash_unidad_consolidada` | texto | Hash del contenido observable |
| `estado_latente` | texto | Marca del caso especial del mundo |
| `attr_*` | varios | Atributos consolidados (ver §4) |

### 2.1 Advertencia sobre `n_docentes_asignados`

`n_docentes_asignados` es un **conteo**. **No es una identidad.** La identidad de cada
docente vive en `RELACIONES_UNIDAD_DOCENTE_R08`. Convertir la lista de docentes en un
conteo y después tratar ese conteo como identidad fue un defecto identificado en R07
(hallazgo H-06) que aquí se evita por diseño.

---

## 3. Campos de `REGISTROS_ORIGEN_R08`

| Campo | Descripción |
|---|---|
| `registro_origen_id` | Identificador único del registro |
| `tipo_fuente` | Uno de los **10** circuitos de información |
| `unidad_analisis_id` | Unidad a la que pertenece |
| `clave_natural_fuente` | Clave de la fuente original |
| `fecha_disponibilidad` | Cuándo el dato estuvo disponible |
| `fecha_registro` | Cuándo se registró |
| `valor` | Valor observado; `null` si ausente |
| `estado_evidencia` | `POSITIVA`, `AUSENTE`, `POSTERIOR`, `CONTRADICTORIA`, `INSUFICIENTE` |
| `temporalidad` | `PREVIA` o `POSTERIOR` |
| `procedencia` | Circuito de origen |
| `version_fuente` | `R08-SYNTH-FUENTE-1.0.0` |
| `hash_registro` | SHA-256 estable del registro |
| `nombre_campo` | Campo que representa |
| `es_duplicado_exacto` | Marca de duplicado exacto |
| `es_duplicado_semantico` | Marca de duplicado semántico |

### 3.1 Los diez tipos de fuente

| # | `tipo_fuente` | Contenido |
|---|---|---|
| 1 | `CATALOGO_ASIGNATURAS` | Créditos, tipo de asignatura |
| 2 | `GRUPOS` | Grupo, tipo de grupo |
| 3 | `OFERTA` | Plan, programa |
| 4 | `CAPACIDAD` | Cupos |
| 5 | `PROGRAMACION` | Franja, horas semanales |
| 6 | `ASIGNACION_DOCENTE` | Docente asignado |
| 7 | `ESPACIOS` | Requerimiento de espacio |
| 8 | `REQUISITOS_CURRICULARES` | Prerrequisitos |
| 9 | `REGLAS` | Regla aplicable y su estado |
| 10 | `EVENTOS_DECISIONES` | Evento de oferta |

---

## 4. Atributos consolidados

### 4.1 Atributos únicos

Se adopta el valor del registro **con fecha de disponibilidad más reciente** una vez
ordenados. Si dos fuentes declaran valores distintos, se registra una **contradicción**.

`creditos`, `tipo_asignatura`, `grupo`, `tipo_grupo`, `plan`, `programa`, `capacidad`,
`franja`, `horas_semana`, `prerrequisito`, `evento_oferta`, `inscritos`

### 4.2 Atributos multivaluados

Se conservan como **listas ordenadas de valores distintos**. No se colapsan en conteos.

| Atributo | Significado |
|---|---|
| `docente_multiple` | Identidades `DOC_SIM_*` relacionadas |
| `espacio_multiple` | Espacios requeridos |
| `regla_aplicable_multiple` | Reglas aplicables |

### 4.3 Semántica de la ausencia

| Situación | Representación |
|---|---|
| Campo no informado por ninguna fuente | `null` + contado en `n_campos_ausentes` |
| Campo informado como `null` | `null`, estado `AUSENTE` |
| Campo nunca poblado en el mundo | `null` con procedencia `NO_APLICA_NIVEL` |

**Un valor ausente nunca se convierte en cero.** La ausencia de evidencia **no** es
evidencia negativa.

---

## 5. Campos de `RELACIONES_UNIDAD_DOCENTE_R08`

| Campo | Descripción |
|---|---|
| `unidad_analisis_id` | Unidad relacionada |
| `docente_sintetico_id` | Identidad sintética `DOC_SIM_*` |
| `rol_docente` | `RESPONSABLE` o `CO_RESPONSABLE` |
| `area_sintetica` | Área simulada |
| `estado_elegibilidad` | `SIMULADO` |
| `es_identidad_real` | Siempre `false` |

**458 unidades tienen múltiples docentes.** Cada relación es una fila. 450 docentes
sintéticos, **448 con más de una unidad asignada** (hasta 20), lo que permite demostrar el
bootstrap agrupado por docente.

---

## 6. Perfiles de docente sintético

| Campo | Descripción |
|---|---|
| `docente_sintetico_id` | `DOC_SIM_0001` … `DOC_SIM_0450` |
| `area_sintetica` | Área simulada |
| `perfil_elegibilidad` | Elegibilidad simulada |
| `experiencia_simulada` | 0–1 |
| `disponibilidad_simulada` | 0–1 |
| `carga_simulada` | 0–1 |
| `n_asignaturas_asignadas` | Asignaturas distintas asignadas |
| `n_grupos_asignados` | Grupos asignados |
| `confianza_evidencia` | 0–1 |
| `estado_elegibilidad` | `SIMULADO` |
| `es_identidad_real` | Siempre `false` |

**Garantía verificada por prueba:** ningún perfil contiene nombre, correo, documento ni
identificador personal.

---

## 7. Advertencia de uso

> El identificador sintético de docente existe **exclusivamente porque fue generado**. No
> corresponde a ninguna persona, no se infiere de datos reales y no permite reconstruir
> identidad alguna. Se usa para estudiar agrupamiento, dependencia y estabilidad, que es
> precisamente lo que R07 no podía hacer teniendo solo un conteo.
