# DISEÑO EXPERIMENTAL R06

**Sprint:** `SPRINT_03_R06_SIMULACION_DECISIONES_Y_CALIBRACION`
**Periodos:** `2026-1S` (pregrado) y `2026-1E` (posgrado)
**Versiones:** `R06-1.0.0` y `R06A-1.1.0`
**Idioma:** español de Colombia (es-CO)

---

## 1. Hipótesis

> Un algoritmo de discernimiento institucional puede aproximarse funcionalmente al
> criterio aplicado en un proceso académico cuando reconstruye sus reglas, actores,
> evidencias y decisiones, y cuando sus probabilidades son evaluadas frente a una
> referencia de decisiones simuladas derivada de resultados operativos observables.

**La hipótesis NO implica** que la simulación sea equivalente a una evaluación
humana real. R06 distingue tres niveles y no los confunde:

| Nivel | Nombre | Naturaleza |
|---|---|---|
| 1 | Evidencia institucional observada | Datos reales de los registros de oferta |
| 2 | Decisión humana simulada | Reconstrucción computacional explícitamente rotulada |
| 3 | Juicio artificial | Salida de los cinco jueces antes de contrastar |

La evaluación mide **en qué medida el nivel 3 reproduce el nivel 2**, y en qué
medida el nivel 2 es coherente con el nivel 1. **No** es validación institucional.

---

## 2. Unidad analítica

```
u_i = (Periodo, Id. Asignatura, Grupo)
```

Las 31.946 filas de 2026-1S **no** son 31.946 decisiones independientes. La
unidad de evaluación es la asignatura-grupo-periodo: **4.274** unidades en 2026-1S
y **2.123** en 2026-1E.

Los estudiantes inscritos son la **respuesta observable** a la oferta publicada:
evidencia de uso operativo, **nunca** aprobación institucional ni prueba de calidad.

---

## 3. Tamaño del experimento

Piloto reproducible de hasta **240 unidades** por periodo, seleccionadas por
muestreo estratificado proporcional con suelo de una unidad por estrato presente.

Estratos declarados (seis, todos sostenidos por campos que existen en la fuente):

1. Presencia o ausencia de docente.
2. Créditos: ausentes, cero o positivos.
3. Nivel académico identificable o indeterminado.
4. Existencia de contradicción verificable.
5. Cantidad de inscritos: ausentes, cero o positivos.
6. Disponibilidad de evidencia: suficiente o insuficiente.

**No se fuerza cuota para estratos que no existen.** Se registran universo, tamaño
de muestra, método, distribución por estrato, excluidos, razón de exclusión y
semilla.

### Declaración de limitación

Si el tamaño muestral no permite estimación estable, los resultados se presentan
como **piloto**, no como estimación poblacional. La muestra de 240 unidades con
TEST de ~46 unidades es **pequeña**: los intervalos bootstrap son anchos y se
publican con esa advertencia.

---

## 4. Los diez pasos

| # | Paso | Producto | Disciplina que hace cumplir |
|---|---|---|---|
| 1 | Unidad analítica | `PASO_01_UNIDAD_ANALITICA_R06.json` | Fórmula, sustitución y resultado publicados |
| 2 | Evidencias institucionales | `PASO_02_EVIDENCIAS_R06.json` | Clasificación temporal PREVIA/POSTERIOR/AUSENTE/INFERIDA |
| 3 | Simulación de decisiones | `RESULTADOS_SIMULACION_HUMANA_R06.json` | Cuatro roles con reglas y desacuerdos trazables |
| 4 | Referencia experimental | incluido en el paso 3 | `Y_ref_simulada` sin circularidad |
| 5 | Cinco jueces | `RESULTADOS_JUECES_R06.json` | Se ejecutan **antes** de conocer la referencia |
| 6 | Particiones | `PASO_06_PARTICIONES_R06.json` | 60/20/20 por unidad, sin fuga |
| 7 | PAV | `RESULTADOS_PAV_R06.json` | Ajuste exclusivo en TRAIN, bloques publicados |
| 8 | CORP y métricas | `RESULTADOS_CORP_R06.json` | Línea base constante junto a cada medida |
| 9 | Bootstrap | `RESULTADOS_BOOTSTRAP_R06.json` | Remuestreo por unidad analítica |
| 10 | Mejora R06A | `PASO_10_MEJORA_R06A.json` | Criterio congelado antes de ver TEST |

---

## 5. Los cuatro roles simulados y su respuesta observable

Trayectoria: `Coordinador → Secretaría Académica → Registro y Control → Autoridad`

| Rol | Decide | Evidencias que consulta | Puede devolver/escalar |
|---|---|---|---|
| **Coordinador** | Propone, confirma grupo, revisa consistencia | Créditos, docentes, área, horario, aula, actividades | Propone con observación |
| **Secretaría** | Verifica plan de estudios y estructura | Créditos, nivel, nivel mixto, docentes, inscritos | Devuelve, pide aclaración |
| **Registro y Control** | Verifica consistencia y capacidad | Inscritos, capacidad, sobrecupo, activo | Devuelve, mantiene pendiente |
| **Autoridad** | Aprueba, aprueba con observaciones, devuelve, mantiene pendiente, rechaza | Recomendaciones previas, contradicciones, suficiencia | Decide y puede apartarse |

**Regla de diseño explícita:** la autoridad **no** aprueba automáticamente porque
los demás hayan recomendado aprobar. Se modela con reglas propias y puede apartarse
de una recomendación mayoritaria.

**Quinto elemento (no decisor):** la respuesta observable de los estudiantes.

### Valor de las probabilidades

Las probabilidades de decisión de los roles son **parámetros declarados** del
experimento, con fundamento etiquetado:

- `OBSERVADA` — medida sobre la fuente real.
- `DOCUMENTADA` — de un procedimiento institucional descrito en los informes.
- `PARAMETRICA` — fijada por configuración.

**No se presentan como tasas históricas reales.** Así se publica en cada artefacto.

---

## 6. Construcción de `Y_ref_simulada`

**Regla de construcción (congelada antes de ejecutar los jueces):**

```
Y_ref_simulada = 1  <=>  la decisión final adjudicada es APROBAR
                         o APROBAR_CON_OBSERVACIONES
Y_ref_simulada = 0  <=>  DEVOLVER_PARA_AJUSTE, MANTENER_PENDIENTE,
                         RECHAZAR o INDETERMINADO_POR_FALTA_DE_EVIDENCIA
```

Se conservan **además** las categorías originales de decisión: la riqueza no se
reduce al valor binario.

### Adjudicación (no asignación arbitraria)

| Regla | Condición | Decisión final |
|---|---|---|
| ADJ-01 | La autoridad devolvió o rechazó | Esa decisión |
| ADJ-02 | La autoridad mantuvo pendiente | Pendiente |
| ADJ-03 | La autoridad quedó indeterminada | Indeterminada |
| ADJ-04 | La autoridad aprobó con observaciones | Con observaciones |
| ADJ-05 | La autoridad aprobó pero **dos** roles técnicos devolvieron | Se degrada a con observaciones |
| ADJ-06 | La autoridad aprobó sin contradicción técnica unánime | Aprobada |

**ADJ-05 es una decisión de diseño deliberada:** una aprobación contra el criterio
técnico unánime no se registra como aprobación limpia.

### Garantía de no circularidad

`construir_referencia(decisiones)` **no acepta ningún parámetro de predicción**. La
firma no lo permite y una prueba automatizada lo verifica inspeccionando la firma y
reconstruyendo la referencia sin acceso a los jueces.

---

## 7. Particiones experimentales

| Partición | Proporción | 2026-1S (real) | 2026-1E (real) |
|---|---:|---:|---:|
| TRAIN | 60 % | 147 | 148 |
| VALIDATION | 20 % | 47 | 47 |
| TEST | 20 % | 46 | 45 |
| **Total** | | **240** | **240** |

- La separación es **por unidad analítica**, nunca por fila.
- Sello SHA-256 de las particiones publicado.
- Intersección entre particiones verificada **vacía**.
- **TEST permanece reservado**: no se usa para ajustar parámetros, umbrales ni
  calibradores.

Las proporciones observadas no son exactamente 144/48/48 porque el reparto se hace
**dentro de cada estrato** para preservar su composición. Se documenta.

---

## 8. Los cinco jueces artificiales

| Juez | Qué evalúa |
|---|---|
| J1 Identificación del contenido | Contenido identificado y delimitado |
| J2 Procedencia | Calidad y cobertura de la procedencia |
| J3 Relaciones | Coherencia entre evidencias |
| J4 Condiciones institucionales | Completitud de la oferta |
| J5 Uso real y validación | Uso operativo observado |

**Pesos declarados:** J1 0,20 · J2 0,15 · J3 0,20 · J4 0,25 · J5 0,20 (suma 1,0,
verificado por prueba).

### Evidencia continua (corrección del defecto 1)

Los jueces usan magnitudes que **varían** entre unidades: ocupación,
densidad de actividades, créditos relativos a la mediana del periodo, completitud
de campos, cobertura docente y diversidad temporal. Los indicadores binarios se
conservan como componentes pero ya no dominan la señal.

Cada probabilidad es una **señal cruda**: se conserva sin modificar. Ningún juez
recibe la referencia.

---

## 9. Cadena probabilística

```
p_raw (juez)  →  p_modelo (combinación ponderada)  →  p_calibrada (PAV)  →  p_decision
```

Ninguna etapa sobrescribe a otra. Cada una se publica con su procedencia.

### PAV (paso 7)

- Ajuste **exclusivo** con TRAIN.
- Monotonía no decreciente verificada.
- Bloques isotónicos publicados con tamaño, positivos, negativos y frecuencia.
- Los bloques con n < 5 **se identifican**, no se ocultan.
- Detección de degeneración (`NO_CALIBRABLE`).
- Estabilidad por submuestreo.
- **Regularización** por tamaño mínimo de bloque y **acotación de Laplace**.

### CORP (paso 8)

Brier, ECE, Log Loss, AUC y PR-AUC antes y después de calibrar.

- **Brier** con la sustitución de valores publicada término a término.
- **ECE** con el aporte de cada bloque.
- **Log Loss** con el tratamiento numérico del cero documentado (`eps = 1e-15`).
- **AUC y PR-AUC** solo cuando son matemáticamente aplicables; si no, se declaran
  **no aplicables con su motivo**, nunca como cero.
- **Línea base de la constante trivial** publicada junto a cada medida.

### Bootstrap (paso 9)

- **Agrupado por unidad analítica**, no por fila.
- 1.000 réplicas, semilla fija.
- Intervalos percentiles del 95 %.
- Comparación pareada antes/después.
- Advertencia explícita cuando la muestra es pequeña.

**El bootstrap no es validación externa.** Mide variabilidad bajo remuestreo.

---

## 10. Ronda de ajuste R06A (paso 10)

**Qué cambia:** únicamente la **ponderación de los cinco jueces**. Nada más.

**Qué NO cambia:** la referencia, las etiquetas, las particiones, las decisiones
simuladas, los conjuntos de unidades y el calibrador.

**Ajuste:** búsqueda en rejilla simplex de paso 0,05 sobre **TRAIN+VALIDATION**.
TEST se evalúa **una sola vez** al final.

**Criterio de aceptación congelado antes de examinar TEST:**

> R06A se acepta si y solo si, en TEST:
> 1. el Brier del algoritmo combinado **mejora**, y
> 2. el ECE **no empeora**, y
> 3. el intervalo bootstrap de la diferencia de Brier **no contiene el cero**.

Si no se cumplen las tres, `MEJORA_RECHAZADA`: se conserva R06 y **R06A no se
promueve**. Ambas versiones se publican.

---

## 11. Comparación de los tres flujos

| Flujo | Descripción |
|---|---|
| **H-SIM** | Cuatro roles institucionales simulados |
| **A-IA** | Cinco jueces y motor de discernimiento |
| **H+A** | Los agentes evalúan; lo que supera umbrales de incertidumbre o contradicción se remite a la autoridad simulada |

Se comparan sobre **exactamente las mismas unidades** y **la misma referencia**:
concordancia, desacuerdos, tiempo computacional, revisiones, falsos positivos,
falsos negativos, Brier, ECE, Log Loss y casos indeterminados.

**Si los conjuntos de unidades difieren, no se declara ganador.** Se reporta que el
diseño no permite atribuir la diferencia al flujo.

**H-SIM no equivale a decisiones humanas reales.**

---

## 12. Reproducibilidad

| Parámetro | Valor |
|---|---|
| Semilla principal | `20260101` |
| Semillas de sensibilidad | `20260101`, `20260202`, `20260303` |
| Semilla de partición | `20260101` |
| Semilla de bootstrap | `20260101` |
| Réplicas de bootstrap | 1.000 (final) |
| Versión del simulador | `R06-SIM-1.0.0` |
| Versión del algoritmo | `R06-1.0.0` / `R06A-1.1.0` |

Misma semilla y mismos datos producen resultado idéntico, verificado por prueba.

---

## 13. Salidas por periodo

| Periodo | Carpeta |
|---|---|
| 2026-1S | `03_RESULTADOS/` |
| 2026-1E | `03_RESULTADOS_2026_1E/` |

Cada una con sus manifiestos, semillas, métricas y trazabilidad.

---

## 14. Lo que este diseño NO permite afirmar

- Que las decisiones simuladas sean decisiones humanas reales.
- Que el algoritmo esté validado institucionalmente.
- Que generalice a otros dominios (solo se demuestra **generalidad estructural**).
- Que un flujo sea superior a otro.
- Que 240 unidades permitan una estimación estable: es un **piloto**.
