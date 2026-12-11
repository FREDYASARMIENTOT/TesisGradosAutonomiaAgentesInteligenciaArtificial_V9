# REGLAS DE AGRUPACIÓN — R08

**Módulo:** `R08_UNIT_AGGREGATOR` · **Regla:** `R08-AGG-V1`
**Versión:** `R08-REGLAS-1.0.0` · **Fecha:** 2026-12-11

> **Datos SINTÉTICOS.** Ninguna regla aquí descrita corresponde a normativa institucional
> real. Son reglas del mundo experimental `R08_SYNTHETIC_OFFERING_WORLD`.

---

## 1. Regla de agrupación aplicada

```
R08-AGG-V1:
  Agrupar por (periodo, id_asignatura_sintetico, grupo_sintetico).
  Atributos únicos      = último valor por fecha_disponibilidad, desempate por procedencia.
  Atributos multivaluados = conjunto de valores distintos, ordenado.
  Valores ausentes      = se conservan como ausentes (nunca cero).
  Contradicción         = dos fuentes distintas declaran valores distintos para el mismo campo único.
```

---

## 2. Las diez operaciones obligatorias

| # | Operación | Implementación | Verificación |
|---|---|---|---|
| 1 | Identificar duplicados exactos | `es_duplicado_exacto` + `n_duplicados_exactos` | 887 detectados (A) |
| 2 | Identificar duplicados semánticos | `es_duplicado_semantico` + `n_duplicados_semanticos` | 895 detectados (A) |
| 3 | Agrupar por la clave de unidad | `defaultdict` sobre `unidad_analisis_id` | 4.000 unidades |
| 4 | Separar únicos de multivaluados | `CAMPOS_MULTIVALUADOS` | 3 campos multivaluados |
| 5 | Conservar la cantidad de registros originales | `n_registros_origen` | 62.297 conservados |
| 6 | Conservar las fuentes de cada atributo | `fuentes` + `n_fuentes` | 10 tipos |
| 7 | Detectar contradicciones entre fuentes | `contradicciones` + `n_contradicciones` | 57 detectadas (A) |
| 8 | Mantener ausentes como ausentes | `None` explícito | 15.341 campos ausentes |
| 9 | No sustituir desconocidos por cero | Sin imputación | Verificado por prueba |
| 10 | Registrar las reglas aplicadas | `regla_agrupacion_aplicada` | `R08-AGG-V1` |

---

## 3. Orden determinista

El orden de consolidación es **estable y reproducible**:

```python
orden = (fecha_disponibilidad, procedencia, registro_origen_id)
```

Se ordena la lista completa antes de consolidar. De este modo el "último valor" es
determinista y no depende del orden de lectura de los archivos.

---

## 4. Atributos únicos

Para cada campo único se recogen todos los valores no nulos:

| Caso | Acción |
|---|---|
| Todos ausentes | El atributo queda `None` y se cuenta en `n_campos_ausentes` |
| Todos iguales | Se adopta ese valor |
| Valores distintos de **una misma** procedencia | Se adopta el último ordenado; **no** se declara contradicción |
| Valores distintos de **procedencias distintas** | Se declara **contradicción** y se conserva con sus fuentes |

### 4.1 Regla de resolución de contradicción

> Se adopta el valor de la fuente con fecha de disponibilidad más reciente.
> **No se promedia, no se elige por conveniencia y no se descarta en silencio.**

La contradicción queda publicada en `AGREGACION_REGISTROS_R08` y en la hoja `AGREGACION`
del Excel, con sus valores y sus fuentes.

---

## 5. Atributos multivaluados

`docente`, `espacio` y `regla_aplicable` se tratan **siempre** como multivaluados, incluso
si presentan un solo valor.

**Razón:** convertir una lista de docentes en un conteo y después tratar ese conteo como
identidad fue el hallazgo H-06 de R07. Tratar el campo como multivaluado desde el inicio
hace imposible ese error.

Los valores se conservan como `<campo>_multiple` con una lista ordenada distinta.

---

## 6. Tratamiento de la ausencia

**Regla inquebrantable:** un valor ausente permanece ausente.

| Prohibido | Motivo |
|---|---|
| Sustituir por `0` | Un cero donde no hay dato es una afirmación falsa |
| Sustituir por el promedio | Inventa un valor observado |
| Sustituir por el valor más frecuente | Inventa un valor observado |
| Interpretar la ausencia como incumplimiento | La ausencia de evidencia no es evidencia negativa |

**Verificado por prueba:** `test_ausencia_no_se_convierte_en_cero`.

---

## 7. Tratamiento de duplicados

**No se elimina ninguna fila original.**

`n_duplicados_eliminados_del_conjunto_derivado = 0`.

Los duplicados:

1. Se **marcan** con `es_duplicado_exacto` o `es_duplicado_semantico`.
2. Se **cuentan** por unidad y en el resumen global.
3. **Permanecen** en `REGISTROS_ORIGEN_R08`.
4. Aportan a `n_registros_origen`, porque efectivamente existen en el origen.

**Razón:** eliminar registros en silencio destruiría la trazabilidad y permitiría fabricar
un tamaño de muestra. Se conservan y se declaran.

---

## 8. Clave de la unidad

```
unidad_analisis_id = "{periodo}::{id_asignatura_sintetico}::{grupo_sintetico}"
```

**Garantías verificadas:**

| Garantía | Resultado |
|---|---|
| Unicidad | 0 duplicados |
| Forma correcta (3 partes) | 0 mal formadas |
| Coherencia con los campos | Las 3 partes coinciden con `periodo`, `id_asignatura_sintetico` y `grupo_sintetico` |
| Estabilidad durante la ejecución | La clave no cambia |

La asignación de identidad en el mundo usa una **descomposición exacta en bloques**, no
asignación aleatoria. Con asignación aleatoria dos unidades colisionarían en la misma clave
y la unicidad se perdería — se detectó y corrigió durante la construcción.

---

## 9. Reglas de privacidad en la agregación

| Regla | Estado |
|---|---|
| Sin datos personales en ningún artefacto | **Cumplida y verificada** |
| Sin nombres, correos ni documentos | **Cumplida y verificada** |
| Identificadores `DOC_SIM_*` generados | **Cumplidos** |
| Sin claves de seudonimización expuestas | **Cumplida** |
| Sin reconstrucción de identidad por agregación | **Cumplida** |

---

## 10. Trazabilidad

Cada unidad consolidada conserva:

- `n_registros_origen` — cuántos registros la originaron
- `n_fuentes` — cuántas fuentes distintas
- `n_contradicciones` — cuántas contradicciones abiertas
- `n_campos_ausentes` — cuántos campos sin dato
- `n_duplicados_exactos` / `n_duplicados_semanticos`
- `registros_agrupados` — identificadores de los registros (primeros 20)
- `regla_agrupacion_aplicada` — la regla aplicada
- `hash_unidad_consolidada` — SHA-256 estable del contenido observable

**Una unidad es reconstruible desde sus registros.** La muestra de 30 unidades publicada en
`MUESTRA_30_UNIDADES_R08.csv` se extrae de la salida real del simulador y permite verificar
la consolidación registro por registro.
