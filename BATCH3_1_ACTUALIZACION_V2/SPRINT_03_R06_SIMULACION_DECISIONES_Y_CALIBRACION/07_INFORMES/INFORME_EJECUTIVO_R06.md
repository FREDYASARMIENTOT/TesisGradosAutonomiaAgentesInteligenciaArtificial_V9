# INFORME EJECUTIVO R06

**Sprint:** `SPRINT_03_R06_SIMULACION_DECISIONES_Y_CALIBRACION`
**Rondas:** `R06` y `R06A` · **Periodos:** `2026-1S` y `2026-1E`
**Fecha:** 2026-12-10 · **Idioma:** español de Colombia (es-CO)

---

## En una página

R06 construye una **referencia de decisiones humanas simuladas** a partir de las
huellas observables de la operación institucional y evalúa contra ella las
probabilidades de cinco jueces artificiales, ejecutando el procedimiento completo
de diez pasos sobre datos reales de dos periodos.

**El resultado principal es metodológico, no empírico.** R06 demuestra que el ciclo
completo —simular, referenciar, particionar, calibrar, evaluar y auditar— es
**ejecutable, reproducible y auditable**. No demuestra que el algoritmo sea
institucionalmente válido.

### Cifras centrales

| Indicador | 2026-1S | 2026-1E |
|---|---:|---:|
| Universo de unidades | 4.274 | 2.123 |
| Muestra del experimento | 240 | 240 |
| Particiones TRAIN/VALIDATION/TEST | 147 / 47 / 46 | 148 / 47 / 45 |
| Decisiones simuladas | 960 | 960 |
| Brier del combinado: antes → después | 0,1498 → **0,1129** | 0,1791 → **0,1019** |
| ECE del combinado: antes → después | 0,1872 → **0,0102** | 0,3058 → **0,0725** |
| Jueces que empeoran tras calibrar | **0 de 6** | **0 de 6** |
| Decisión sobre R06A | `MEJORA_RECHAZADA` | `MEJORA_ACEPTADA` |
| Fuente modificada | **No** | **No** |
| Veredicto de auditoría | `APROBADO_CON_OBSERVACIONES` | — |

---

## 1. Qué se heredó de R05

| Elemento | Estado |
|---|---|
| Lector de oferta y contratos de perfil | Reutilizado sin modificar |
| Motor estadístico (PAV, métricas, incertidumbre) | Reutilizado sin modificar |
| Servicio CORP y motor de reglas | Reutilizado sin modificar |
| Línea base de pruebas | **909 pasan, 0 fallan** antes de escribir código de R06 |
| Rondas R01–R05 | **Intactas** (verificado por `git status`) |

R05 dejó declarada, correctamente, su limitación central:
`Y_REFERENCIA_SINTETICA` y `EVALUACION_HUMANA_NO_DISPONIBLE`. **Sin referencia no
puede calcularse calibración.** R06 resuelve esa carencia por la vía de la
simulación explícita.

---

## 2. Qué se mejoró en R06

1. **Referencia experimental independiente**, verificada como no circular por
   prueba automatizada.
2. **Calibración efectivamente ejecutada** sobre datos reales, con ajuste exclusivo
   en TRAIN.
3. **CORP ejecutado** sobre las particiones reales, con línea base constante
   obligatoria junto a cada medida.
4. **Bootstrap agrupado por unidad analítica** con 1.000 réplicas e intervalos
   percentiles del 95 %.
5. **Comparación de tres flujos** sobre las mismas unidades (con la salvedad
   crítica de la auditoría, ver §6).
6. **Exportación Excel** con la etapa alcanzada por registro y la tabla de
   probabilidades por agente con ponderación final.
7. **Presentación PowerPoint** de 26 diapositivas con notas del expositor en todas.
8. **Cinco defectos reales detectados y corregidos**, con su medición.
9. **Motor de mejora autorrecursiva de skills** y **32 lecciones** extraídas de
   R01–R06 con evidencia medida.

---

## 3. Qué decisiones humanas se simularon

Cuatro roles decisores, en trayectoria:

```
Coordinador académico → Secretaría académica → Registro y Control → Autoridad competente
```

| Rol | Qué decide | Peso en la ponderación |
|---|---|---:|
| Coordinador | Propone asignatura, grupo, profesor, horario | 0,15 |
| Secretaría | Verifica plan de estudios y estructura | 0,25 |
| Registro y Control | Verifica consistencia y capacidad | 0,25 |
| Autoridad | Aprueba, devuelve, mantiene pendiente, rechaza | 0,35 |

**Decisión de diseño explícita:** la autoridad **no** aprueba automáticamente
porque los demás hayan recomendado aprobar. Tiene reglas propias y puede apartarse
de una recomendación mayoritaria.

**Quinto elemento no decisor:** la respuesta observable de los estudiantes, usada
como evidencia de uso operativo, **nunca** como aprobación institucional.

---

## 4. Cómo se construyó la referencia

**Regla congelada antes de ejecutar los jueces:**

```
Y_ref_simulada = 1  ⇔  APROBAR o APROBAR_CON_OBSERVACIONES
Y_ref_simulada = 0  ⇔  DEVOLVER, PENDIENTE, RECHAZAR o INDETERMINADO
```

Se conservan además las categorías originales de decisión.

**Adjudicación derivada, no asignada.** Seis reglas explícitas. La destacada:
si la autoridad aprueba pero **dos** roles técnicos devolvieron, la decisión final
**se degrada** a aprobación con observaciones (ADJ-05).

**Garantía de no circularidad:** `construir_referencia` no acepta ningún parámetro
de predicción. La auditoría lo verificó por contraejemplo: forzar los cinco jueces
a constantes 0/1 **no altera** `Y_ref_simulada`.

---

## 5. Cuántas unidades y decisiones

| Concepto | 2026-1S | 2026-1E |
|---|---:|---:|
| Filas leídas | 31.946 | 7.027 |
| Unidades del universo | 4.274 | 2.123 |
| Muestra (estratificada, semilla 20260101) | 240 | 240 |
| Decisiones simuladas (240 × 4 roles) | 960 | 960 |
| Desacuerdos registrados | 414 | 312 |
| Tasa de desacuerdo | 0,431 | 0,325 |
| Casos indeterminados | 0 | 1 |

### Distribución de la decisión final simulada (2026-1S)

| Categoría | Unidades | % |
|---|---:|---:|
| APROBAR | 133 | 55,4 |
| APROBAR_CON_OBSERVACIONES | 73 | 30,4 |
| DEVOLVER_PARA_AJUSTE | 28 | 11,7 |
| MANTENER_PENDIENTE | 5 | 2,1 |
| RECHAZAR | 1 | 0,4 |

Prevalencia de referencia positiva: **85,8 %**. Es un hecho que condiciona todo el
experimento.

---

## 6. Los cinco jueces y sus probabilidades

| Juez | Peso | Media (2026-1S) | Valores distintos |
|---|---:|---:|---:|
| J1 Identificación del contenido | 0,20 | 0,655 | 38 |
| J2 Procedencia | 0,15 | 0,600 | 22 |
| J3 Relaciones | 0,20 | 0,354 | 72 |
| J4 Condiciones institucionales | 0,25 | 0,835 | 29 |
| J5 Uso real y autoridad | 0,20 | 0,861 | 65 |

**Cegamiento verificado:** los jueces se ejecutan antes de conocer la referencia y
la función de juicio no tiene parámetro por el que pueda entrar.

---

## 7. Cómo se ejecutó PAV

- Ajuste **exclusivo con TRAIN** (147 y 148 unidades). La función **lanza excepción**
  si se intenta ajustar con TEST.
- Selección de `n_min_bloque` **con TRAIN + VALIDATION**; se publican los **6
  candidatos evaluados** en ambos periodos.
- Escalera acotada con **suavizado de Laplace** `(k+1)/(n+2)`.
- Monotonía no decreciente verificada: **PASA**.
- Calibrador congelado y aplicado a VALIDATION y TEST sin reajuste.

### Bloques isotónicos — qué se publica

Por bloque: nivel isotónico, tamaño, positivos, negativos, probabilidad media
cruda, **frecuencia observada en ajuste** y **en evaluación** (separadas tras la
corrección del defecto D04), y la marca de bloque pequeño.

---

## 8. Resultados de Brier, ECE y Log Loss (TEST)

### 2026-1S

| Juez | Brier antes | Brier después | ECE antes | ECE después | Log Loss |
|---|---:|---:|---:|---:|---:|
| J1 | 0,1719 | **0,1136** | 0,2346 | **0,0296** | 0,543 → 0,427 |
| J2 | 0,1860 | **0,1112** | 0,2714 | **0,0420** | 0,576 → 0,423 |
| J3 | 0,3870 | **0,1178** | 0,4852 | **0,0655** | 1,033 → 0,443 |
| J4 | 0,1238 | **0,1139** | 0,1209 | **0,0829** | 0,473 → 0,461 |
| J5 | 0,1206 | **0,1182** | 0,0788 | **0,0653** | 0,468 → 0,581 |
| **Combinado** | **0,1498** | **0,1129** | **0,1872** | **0,0102** | **0,498 → 0,425** |

**Ninguno de los seis predictores empeora el Brier.** Antes de las correcciones,
4 de 6 empeoraban.

### Línea base constante (obligatoria)

| Métrica | Algoritmo | Constante trivial | Veredicto |
|---|---:|---:|---|
| Brier 2026-1S | 0,1129 | 0,1291 | Supera |
| **ECE 2026-1S** | **0,0102** | **0,0093** | **NO supera** |
| Brier 2026-1E | 0,1019 | 0,0989 | **NO supera** |

### Discriminación

| Métrica | Valor |
|---|---:|
| AUC del combinado (2026-1S) | **0,5311** |
| PR-AUC (2026-1S) | 0,8525 |
| Tasa base de positivos | 0,848 |

**El algoritmo calibra pero apenas discrimina.** El PR-AUC de 0,85 es engañoso sin
la tasa base: 0,848.

---

## 9. Ronda de ajuste R06A

**Criterio congelado antes de examinar TEST:** Brier mejora **y** ECE no empeora
**y** el intervalo bootstrap de la diferencia de Brier no contiene el cero.

| Periodo | Brier R06 | Brier R06A | IC de la diferencia | Decisión |
|---|---:|---:|---|---|
| 2026-1S | 0,1498 | 0,1360 | [−0,0505 · +0,0104] | **RECHAZADA** |
| 2026-1E | 0,1791 | 0,1302 | no contiene el cero | **ACEPTADA** |

**Contraste honesto.** En 2026-1S la mejora puntual es real pero **no distinguible
del ruido** con 46 unidades. En 2026-1E sí es consistente. Se publican ambos
resultados y no se elige el favorable. Cuando se rechaza, **R06 se conserva**.

---

## 10. Comparación de flujos — CON SALVEDAD CRÍTICA

> **La auditoría adversarial demostró que esta comparación no es interpretable.**
> `Y_ref_simulada` es función determinista de la decisión de la **autoridad** en
> **240/240 unidades** de ambos periodos. H-SIM pondera a la autoridad y H+A la
> sustituye, de modo que la comparación está **predeterminada por construcción**.
> Las cifras se publican por trazabilidad; **no se interpretan**.

| Flujo | Exactitud | Brier | Revisiones | Indeterminados |
|---|---:|---:|---:|---:|
| H-SIM | 0,7174 | 0,1845 | 0 | 0 |
| A-IA | 0,8696 | 0,1498 | 0 | 19 |
| H+A | 0,8261 | 0,1418 | 19 | 0 |

---

## 11. Ejemplo de unidad analítica

Unidad `11210150::1` (2026-1S, nivel PREGRADO), anonimizada por clave académica:

| Rol | Decisión simulada | Regla aplicada |
|---|---|---|
| Coordinador | APROBAR_CON_OBSERVACIONES | `SIM-CO-003` (créditos en cero) |
| Secretaría | MANTENER_PENDIENTE | `SIM-SA-005` |
| Registro y Control | APROBAR | `SIM-RC-004` |
| Autoridad | APROBAR_CON_OBSERVACIONES | `SIM-AU-006` (desacuerdo) |

**Etapa alcanzada:** `06_APROBADA_CON_OBSERVACIONES` · **`Y_ref_simulada = 1`**

Fue la unidad que reveló el **defecto D** (decisión sin reglas registradas).

---

## 12. Nivel de institucionalización simulado

Diez etapas. La etapa de una unidad es la **última alcanzada con evidencia de
decisión**, no la programada. Una unidad cuya autoridad no decidió **no** alcanza
la etapa de aprobación.

---

## 13. Mejoras introducidas

| # | Mejora | Efecto medido |
|---|---|---|
| 1 | Evidencia continua en los jueces | Valores distintos de 2 a entre 22 y 72 |
| 2 | Selección de `n_min_bloque` sin TEST | 6 candidatos publicados por juez |
| 3 | Acotación de Laplace | Log Loss de J5: 3,177 → 0,581 |
| 4 | Separación de frecuencias de bloque | La tabla isotónica deja de invertirse |
| 5 | Detección de degeneración por rango | Calibradores colapsados ya no pasan por `CALIBRABLE` |
| 6 | Garantía de trazabilidad en el simulador | Ninguna decisión puede registrarse sin reglas |
| 7 | Atenuación por cobertura de evidencia | La ausencia ya no supera al uso observado |
| 8 | Tope del bucle de fusión | La regularización no puede degradar el calibrador |

---

## 14. Limitaciones que persisten

**Ninguna de estas puede omitirse al citar R06:**

1. **Sin validación humana real** — `VALIDACION_HUMANA_REAL_PENDIENTE`.
2. **Sin validación institucional** — `VALIDACION_INSTITUCIONAL_PENDIENTE`.
3. **La referencia es simulada**, no observada.
4. **Muestra piloto**: 240 unidades, TEST de 46 y 45. Los intervalos son anchos.
5. **El algoritmo no supera la constante trivial** en calibración.
6. **El AUC es 0,5311**: calibra pero no discrimina.
7. **La comparación de flujos no es interpretable** (hallazgo crítico).
8. **La regularización de bloques nunca actuó** (`n_min_bloque = 0` en ambos).
9. **TEST se consumió** en la decisión de promoción de R06A.
10. **Nivel académico indeterminado** en 94,3 % de 2026-1S.

Detalle completo en `LIMITACIONES_R06.md`, con las **ocho conclusiones retiradas**.

---

## 15. Pruebas y auditoría

| Suite | Resultado |
|---|---|
| Pruebas de R06 (`tests/r06`) | **64 pasan, 0 fallan** |
| Pruebas del motor de skills (`tests/skills`) | **24 pasan, 0 fallan** |
| Pruebas de API de evolución | **14 pasan, 0 fallan** |
| Suites rápidas (estadística, discernimiento, unidad, privacidad, adversarial) | **539 pasan, 0 fallan** |
| Integración (incluye API) | **196 pasan, 0 fallan** |
| Línea base heredada | **909 pasan, 0 fallan** |
| **Total del repositorio** | **997 pasan, 0 fallan** |

| Verificación | Resultado |
|---|---|
| Trazabilidad de decisiones | **PASA** |
| No circularidad de la referencia | **PASA** |
| No fuga entre particiones | **PASA** |
| TEST reservado en el ajuste de PAV | **PASA** |
| Integridad de las fuentes | **PASA** (`no_modificado = True`) |

**Veredicto de auditoría adversarial:** `APROBADO_CON_OBSERVACIONES`
(19 hallazgos: 4 críticos, 3 altos, 8 medios, 3 bajos, 1 informativo).

---

## 16. Qué contiene la presentación PowerPoint

`PRESENTACION_R06_EXPERIMENTO_DISCERNIMIENTO_INSTITUCIONAL.pptx` — **26
diapositivas**, 810 KB, con **notas del expositor en todas** (9.052 caracteres).

Cubre los 25 puntos exigidos: portada, lecciones de R05, por qué una referencia
simulada, qué significa simular, los cuatro roles, cifras reales, unidad y muestreo,
los diez pasos, reconstrucción de decisiones, construcción de la etiqueta, los cinco
jueces, particiones, fórmula de PAV, desarrollo paso a paso, gráfica real de bloques,
Brier, ECE, CORP, bootstrap, comparación de flujos, ejemplo de unidad, etapas,
algoritmo de oferta, algoritmo general, conclusiones, más un anexo de métricas no
calculables.

Las diapositivas matemáticas usan **dos columnas**: fórmula y condiciones a la
izquierda; cifras reales, sustitución y resultado a la derecha.

---

## 17. Estado del sprint

| Estado | Valor |
|---|---|
| Simulación | `SIMULACION_EJECUTADA` |
| Evaluación estadística | `EVALUACION_ESTADISTICA_EJECUTADA` |
| Validación humana | `VALIDACION_HUMANA_REAL_PENDIENTE` |
| Validación institucional | `VALIDACION_INSTITUCIONAL_PENDIENTE` |

**R06 no se declara `VALIDADO`.** Solo existe una simulación, y así se declara.

**Declaraciones que NO se emiten:** `VALIDACION_HUMANA_REAL` ·
`VALIDACION_INSTITUCIONAL_REAL` · `INSTITUCIONALIZADO_VERIFICADO` ·
`GENERALIZACION_EMPIRICA_ENTRE_DOMINIOS` · `SUPERIORIDAD_DE_UN_FLUJO`.

---

## 18. Trazabilidad de las cifras de este informe

| Cifra | Archivo |
|---|---|
| Universo, muestra, particiones | `03_RESULTADOS/PASO_01_*.json`, `PASO_06_*.json` |
| Decisiones por rol y desacuerdos | `03_RESULTADOS/RESULTADOS_SIMULACION_HUMANA_R06.json` |
| Probabilidades por juez | `03_RESULTADOS/RESULTADOS_JUECES_R06.json` |
| Brier, ECE, Log Loss, bloques | `03_RESULTADOS/RESULTADOS_PAV_R06.json` |
| Línea base constante | `03_RESULTADOS/RESULTADOS_CORP_R06.json` |
| Intervalos bootstrap | `03_RESULTADOS/RESULTADOS_BOOTSTRAP_R06.json` |
| Decisión R06A | `03_RESULTADOS/PASO_10_MEJORA_R06A.json` |
| Verificaciones | `03_RESULTADOS/VERIFICACIONES_R06.json` |
| Etapas y ejemplo de unidad | `03_RESULTADOS/RESULTADOS_UNIDADES_R06.json` |
| Hallazgos críticos | `08_AUDITORIA/AUDITORIA_ADVERSARIAL_R06.md` |
| Contraste 2026-1E | `03_RESULTADOS_2026_1E/` |
