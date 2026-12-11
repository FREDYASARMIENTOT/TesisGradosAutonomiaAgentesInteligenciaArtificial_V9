# LIMITACIONES R06

**Sprint:** `SPRINT_03_R06_SIMULACION_DECISIONES_Y_CALIBRACION`
**Fecha:** 2026-12-10 · **Idioma:** español de Colombia (es-CO)

Este documento declara **todo** lo que R06 no permite afirmar. Se construye a
partir de la auditoría adversarial (`08_AUDITORIA/AUDITORIA_ADVERSARIAL_R06.md`),
que emitió **APROBADO_CON_OBSERVACIONES** con 19 hallazgos: 4 críticos, 3 altos,
8 medios, 3 bajos y 1 informativo.

---

## 1. Hallazgos críticos de la auditoría

### C1. La referencia está determinada por un solo rol

**Hallazgo `R06-A12-06`.** Verificado de forma independiente:

```
2026-1S: Y_ref_simulada == f(decisión de la autoridad)  en 240/240 unidades
2026-1E: Y_ref_simulada == f(decisión de la autoridad)  en 240/240 unidades
```

`Y_ref_simulada` es una **función determinista** de la decisión de la
`AUTORIDAD_COMPETENTE`. Como H-SIM pondera la probabilidad de la autoridad con
peso 0,35 y H+A la **sustituye** al remitir, la comparación de los tres flujos
queda **predeterminada por construcción**.

**Qué NO puede sostenerse:**

> La afirmación de que el flujo H+A reduce el Brier respecto de A-IA **no** puede
> atribuirse a una propiedad del flujo híbrido. H+A converge a la autoridad, y la
> referencia **es** la autoridad, de modo que la ventaja es estructural.

Además, el orden entre flujos **se invierte** entre periodos, lo que refuerza que
la diferencia no es una propiedad estable del diseño.

**Corrección propuesta (no ejecutada).** Derivar `Y_ref_simulada` de la trayectoria
completa —incluidos los desacuerdos técnicos y la suficiencia— en lugar de la
decisión de un único rol.

### C2. Un calibrador degenerado se publicó como azar

**Hallazgo `R06-A04-07-2026-1E-J4`.** El calibrador de J4 en 2026-1E colapsó a un
**único bloque constante** que asignó la misma probabilidad a 45/45 unidades. El
informe publicó `AUC = 0,5` junto a la interpretación «discriminación equivalente
al azar».

**Un AUC de 0,5 por colapso no es azar: es degeneración.** Debe declararse
`NO_CALIBRABLE` y publicar la discriminación sobre la señal cruda.

### C3. El AUC varió tras una transformación monótona

**Hallazgo `R06-A06-01-2026-1E-J1`.** El AUC de J1 pasó de **0,315 a 0,385**
(Δ = 0,07) después de calibrar.

Esto es **matemáticamente imposible** bajo una transformación estrictamente
monótona: PAV no puede alterar el orden de las predicciones. La variación delata
**empates introducidos por la escalera**.

**Qué NO puede sostenerse:** la afirmación de invariancia del AUC bajo PAV es
cierta en 2026-1S para el combinado (0,531136 en ambos casos) pero **falsa** para
J1 en 2026-1E.

### C4. La comparación de flujos no es interpretable

Consecuencia directa de C1. **Qué NO puede sostenerse:**

> Ninguna afirmación de superioridad, equivalencia o mejora **entre flujos**.

El experimento publica la comparación con la advertencia `no se declara
superioridad`, pero la auditoría demuestra que la comparación **ni siquiera es
informativa**, porque está predeterminada.

---

## 2. Hallazgos altos

### A1. El algoritmo no supera la línea base constante

**Hallazgos `R06-A04-05` y `R06-A04-06`.**

| Periodo | Métrica | Algoritmo | Constante trivial | Veredicto |
|---|---|---:|---:|---|
| 2026-1E | Brier | 0,1019 | **0,0989** | **No supera** |
| 2026-1S | ECE | 0,0102 | **0,0093** | **No supera** |
| 2026-1E | ECE | 0,0725 | — | Peor que la constante |

**Qué NO puede sostenerse:** que el algoritmo aporte valor práctico sobre
predecir la prevalencia. En calibración, **no lo aporta**.

### A2. La regularización de bloques nunca actuó

**Hallazgo `R06-A11-04`.** En ambos periodos `n_min_bloque` se seleccionó como
**0** y `fusiones = 0`. La regularización por tamaño mínimo de bloque **nunca se
aplicó**.

**Qué NO puede sostenerse:** que la corrección del «Defecto B» haya operado. La
corrección que **sí** operó fue la acotación de Laplace (4 niveles en 2026-1S, 8 en
2026-1E).

Declarar una regularización inoperante es peor que no declararla: crea la
impresión de un control que no existe.

### A3. TEST se consumió en la decisión de promoción

**Hallazgo `R06-A03-07`.** La aceptación de R06A se decide sobre el Brier y el ECE
de **TEST**. La comparación R06 contra R06A es legítima, pero **TEST deja de estar
reservado** en el momento en que se usa para decidir la promoción.

---

## 3. Limitaciones metodológicas estructurales

| # | Limitación | Estado |
|---|---|---|
| L1 | **No hay evaluadores humanos reales** | `VALIDACION_HUMANA_REAL_PENDIENTE` |
| L2 | **No hay validación institucional** | `VALIDACION_INSTITUCIONAL_PENDIENTE` |
| L3 | La referencia es **simulada**, no observada | Rotulado en todo artefacto |
| L4 | Los parámetros de los roles son **declarados**, no medidos | Etiquetados `PARAMETRICA` |
| L5 | **Muestra pequeña**: 240 unidades, TEST de 46 y 45 | Presentado como **piloto** |
| L6 | **Nivel académico indeterminado** en 94,3 % de 2026-1S | Se declara |
| L7 | **Un solo periodo de posgrado** y uno de pregrado | Sin réplica |
| L8 | El juez de uso depende de **un único campo** (`inscritos`) | Se declara |
| L9 | No hay **segundo dominio** para generalización empírica | Solo generalidad estructural |

---

## 4. Resultados desfavorables que se publican

1. **El AUC del algoritmo combinado es 0,5311**, apenas sobre el azar: **calibra
   pero no discrimina**.
2. **El PR-AUC de 0,85 es engañoso**: la tasa base es 0,848, de modo que apenas
   supera la clasificación aleatoria con esa prevalencia.
3. **El algoritmo no supera la constante trivial** en calibración.
4. **R06A fue RECHAZADA en 2026-1S**: la mejora puntual (Brier 0,1578 → 0,1360)
   tiene intervalo de confianza que contiene el cero.
5. **J5 empeora el Log Loss** en 2026-1S (0,4681 → 0,5809).
6. **La comparación de flujos se invierte entre periodos**, lo que indica que la
   diferencia no es estable.

---

## 5. Limitaciones de la simulación

- Los cuatro roles **no son personas**. No se entrevistó a nadie ni se recuperaron
  decisiones reales.
- Las probabilidades de decisión son **parámetros del experimento**. No son tasas
  históricas de la institución y no deben citarse como tales.
- El **desacuerdo modelado** (tasa 0,575 en 2026-1S) es un fenómeno simulado, no
  medido en la operación real.
- La **respuesta de los estudiantes** se usa como evidencia de uso operativo,
  **nunca** como aprobación institucional ni prueba de calidad.

---

## 6. Limitaciones de la calibración

- **PAV no garantiza mejorar fuera de muestra.** Medido: en la primera ejecución el
  Brier empeoró de 0,1346 a 0,2110 y el Log Loss de 0,4428 a 4,1156.
- La **escalera introduce empates** que alteran el AUC en algunos jueces (C3).
- La **acotación de Laplace** evita errores extremos pero introduce un sesgo hacia
  el centro que no se ha cuantificado en su efecto sobre el Brier.
- El calibrador se ajusta con **147 y 148 unidades**; el número de bloques está
  limitado por ese tamaño.

---

## 7. Limitaciones del bootstrap

- **El bootstrap no es validación externa.** Mide variabilidad bajo remuestreo de
  los datos observados.
- Con **46 grupos independientes**, los intervalos son anchos y la estimación es
  inestable.
- La **lista de réplicas no se publica** en `RESULTADOS_BOOTSTRAP_R06.json`; solo
  el valor puntual y el intervalo. La distribución no puede auditarse
  directamente.
- La descomposición de Brier **solo se publica para dos jueces** (J4 y el
  combinado), no para los cinco.

---

## 8. Limitaciones del propio proceso de auditoría

- **El árbol de trabajo no estuvo congelado durante la auditoría.** Los resultados
  de 2026-1S se regeneraron (77 KB → 258 KB; Brier 0,1578 → 0,1498) mientras se
  auditaba. Los cuatro hallazgos críticos sobrevivieron a la regeneración, lo que
  confirma que no eran artefactos de una corrida obsoleta, pero el paralelismo
  **debe evitarse** en futuras rondas.
- La auditoría la realizó un agente distinto del constructor, pero **no es
  independiente de modelo**.

---

## 9. Conclusiones que NO pueden sostenerse

Tras la auditoría, se **retiran** del informe científico las siguientes
afirmaciones:

| # | Afirmación retirada | Motivo |
|---|---|---|
| 1 | «H+A reduce el Brier y los falsos positivos respecto de A-IA» | C1: predeterminado por construcción |
| 2 | «Los flujos H-SIM y A-IA discrepan en el 39 % de las unidades, y eso es un resultado» | C4: la comparación no es interpretable |
| 3 | «El AUC invariante bajo PAV verifica la correctitud» | C3: falso para J1 en 2026-1E |
| 4 | «El calibrador de J4 se comporta como azar» | C2: es degeneración, no azar |
| 5 | «La regularización por tamaño de bloque corrigió el Defecto B» | A2: nunca actuó |
| 6 | «El algoritmo combinado supera la constante trivial» | A1: no la supera en ECE |
| 7 | «TEST permaneció reservado» | A3: se consumió en la decisión de R06A |
| 8 | «El procedimiento produce un resultado interpretable por flujo» | C4: el diseño no lo permite |

---

## 10. Lo que R06 sí permite sostener

Con la evidencia verificada y sin sobrepasar el alcance:

1. **El procedimiento de diez pasos es ejecutable y reproducible** sobre datos
   reales de dos periodos, con semillas fijas y artefactos verificables.
2. **La calibración isotónica reduce el ECE de forma sustancial** en los jueces
   cuya señal tenía varianza: J1 0,2346 → 0,0296; J2 0,2714 → 0,0420; J3 0,4852 →
   0,0655 (2026-1S).
3. **La corrección de la señal de los jueces fue necesaria y verificable**: pasó de
   2 valores distintos a entre 22 y 72.
4. **La acotación de Laplace eliminó la explosión del Log Loss**: J5 pasó de
   3,1769 a 0,5809 en 2026-1S, y en 2026-1E la comparación directa da 1,7818
   (PAV puro) frente a 0,3649 (regularizado).
5. **La no circularidad formal de la referencia se verifica**: forzar los cinco
   jueces a constantes no altera `Y_ref_simulada`.
6. **No hay fuga de particiones**, la fuente está íntegra y R01–R05 permanecen
   intactas.
7. **Se detectaron y corrigieron cinco defectos reales** con su medición.
8. **Estas limitaciones no invalidan el procedimiento**: lo acotan. El aporte de
   R06 es metodológico —demostrar que el ciclo completo puede ejecutarse y
   auditarse—, no empírico.

---

## 11. Trazabilidad

| Limitación | Fuente |
|---|---|
| C1, C2, C3, C4, A1, A2, A3 | `08_AUDITORIA/AUDITORIA_ADVERSARIAL_R06.md` |
| Verificación de C1 | `03_RESULTADOS/RESULTADOS_UNIDADES_R06.json` (240/240) |
| Métricas y línea base | `03_RESULTADOS/RESULTADOS_PAV_R06.json` |
| Decisión R06A | `03_RESULTADOS/PASO_10_MEJORA_R06A.json` |
| Lecciones derivadas | `PLATAFORMA.../engines/skills_evolution/lecciones.py` |
