# INFORME CIENTÍFICO R08 — DISCERNIMIENTO SINTÉTICO

**Repositorio:** `TesisGradosAutonomiaAgentesInteligenciaArtificial_V9`
**Sprint:** `SPRINT_05_R08_DISCERNIMIENTO_SINTETICO` · **Ronda:** `R08`
**Mundo experimental:** `R08_SYNTHETIC_OFFERING_WORLD`
**Denominación de resultados:** `RESULTADOS_EXPERIMENTALES_SINTETICOS_R08`
**Versión del núcleo:** `R08-CORE-1.0.0` · **Pipeline:** `R08-PIPELINE-1.1.0`
**Semilla global:** `20261208`
**Fecha de ejecución:** 2026-12-11
**Estado:** `R08_EJECUTADO_CON_LIMITACIONES` · `R08_OBJETIVO_75_NO_ALCANZADO`
**Idioma:** español de Colombia (es-CO)

> **ADVERTENCIA QUE GOBIERNA TODO ESTE INFORME.** Los resultados aquí presentados son
> **SINTÉTICOS**. Provienen de un mundo experimental artificial cuyos supuestos
> generadores son conocidos, declarados y controlados. **No** son resultados
> institucionales reales, **no** son validación humana real, **no** demuestran calidad
> académica y **no** constituyen validación institucional. Ninguna persona participó,
> aceptó, firmó ni fue contactada.

> **CORRECCIÓN METODOLÓGICA VIGENTE (2026-12-11).** Este informe fue revisado para
> restaurar la cadena probabilística declarada por la especificación:
> `p_raw → p_modelo → p_calibrada → p_decision`, con **`p_decision = p_calibrada`**.
> Hasta la versión anterior el pipeline decidía sobre la señal **CRUDA** (`p_modelo`)
> mientras publicaba el calibrador PAV como si participara en la decisión: el umbral se
> seleccionaba en la escala comprimida de la combinación convexa y el calibrador producía
> otra escala (`[0,09 · 1,00]` frente a `[0,51 · 0,76]`).
>
> **Consecuencia: el objetivo del 75 % YA NO SE ALCANZA.** Todas las cifras de decisión de
> este informe están recalculadas sobre la señal de decisión corregida. El detalle del
> defecto, su detección, la corrección aplicada y las métricas antes/después están en
> `09_AUDITORIA/CORRECCION_CADENA_PROBABILISTICA_R08.md`.
>
> Las cifras de la versión anterior se conservan **etiquetadas como variante informativa**
> (decisión sobre señal cruda, no vigente) para que el lector pueda reconstruir el cambio.

---

## 1. Objetivo

Demostrar experimentalmente la **factibilidad técnica** de la arquitectura integrada de
discernimiento institucional en un escenario sintético controlado, y determinar **bajo
qué condiciones** esa arquitectura alcanza un rendimiento superior al 75 % en un conjunto
de prueba reservado e independiente.

El objetivo no es falsificar resultados ni modificar cifras. Si el umbral no se alcanza,
el resultado se conserva y se explica qué condiciones faltaron.

## 2. Justificación del escenario sintético

R07 cerró con un AUC de **1,0** y un error estándar de bootstrap de **0,0**. La auditoría
previa de R08 (`AUDITORIA_PREVIA_R07_PARA_R08.md`) reconstruyó ese número contra su JSON
de origen y estableció que **no medía rendimiento del algoritmo**: la referencia era una
rúbrica determinista construida sobre las **mismas evidencias** que el discriminador
recibía, y resultaba **97,94 % reproducible** por la única regla `docentes > 0`.

Un mundo sintético no relaja el estándar científico: lo hace **verificable**. Permite
construir la verdad **antes** que los jueces y demostrar por prueba que ninguno la toca.
Eso es imposible con una fotografía de la oferta académica.

## 3. Estado de partida R07

| Medición verificada en R07 | Valor | Fuente |
|---|---|---|
| AUC desarrollo de la estrategia seleccionada | `1.0` | `PASO_07` del JSON |
| Error estándar del bootstrap | `0.0` | `PASO_09` del JSON |
| Referencia reproducible por `docentes > 0` | `97,94 %` | Reconciliación R07 |
| Jueces con `valores_distintos = 1` | **2 de 5** (J4, J5) | `PASO_05.analisis.por_juez` |
| Correlación entre J4 y J5 | `1.0` exacto | `PASO_05.correlaciones_entre_jueces` |
| Método de remuestreo publicado | `"filas"` | `PASO_09` |
| Grupos con más de una unidad (2026-1S) | `6` de 73 | `bootstrap_agrupado.json` |

La conclusión de la auditoría fue doble: la referencia de R07 era **circular** y su
arquitectura de cinco jueces **nunca fue realmente ejercida**.

## 4. Limitaciones heredadas que R08 no puede resolver

1. **No hay evaluación humana real.** R08 usa evaluadores simulados. No sustituye a
   `R07-HV1` ni a ningún comité de ética.
2. **No hay validación institucional.** Ninguna cifra describe la Universidad.
3. **El AUC de R07 no se repara ni se reescribe.** Permanece publicado como lo que es.
4. **No hay revisión por pares humanos.** La auditoría adversarial es independiente de
   **método**, no de **modelo**.
5. **No se demuestra generalización empírica** al dominio institucional.

---

## 5. Diseño del mundo sintético

### 5.1 Estados latentes primero, registros después

El diseño que rompe la circularidad de R07 tiene tres pasos en este orden estricto:

```
1. Se generan ESTADOS LATENTES por unidad (no observables por los jueces):
   calidad_academica_latente, coherencia_normativa_latente, viabilidad_operativa_latente
2. Se DERIVAN los registros de origen desde esos estados, con ruido declarado.
3. El ORÁCULO calcula la etiqueta desde los estados latentes y reglas de verdad,
   NUNCA desde los registros ni desde las salidas de los jueces.
```

Los jueces ven registros ruidosos; la referencia ve el estado verdadero. **La diferencia
entre ambos es el error que el experimento mide.**

### 5.2 Verificación de la independencia (no declaración, prueba)

| Verificación | Resultado |
|---|---|
| Firma del oráculo sin parámetros de predicción | **PASA** |
| Forzar los 5 jueces + ensemble + algoritmo + roles a constante | **0 unidades alteradas · PASA** |
| Sustituir salidas reales por constantes y reconstruir | **0 unidades alteradas · PASA** |
| Estado latente contaminado con un campo de predicción | **RECHAZADO con `ValueError`** |
| AUC de cada juez contra la referencia | máx. **0,7645** (J4) — muy por debajo de 1,0 |
| Referencia degenerada | **No** (1.624 positivos / 2.207 negativos) |

El contraste con R07 es directo: allí una regla reproducía la referencia al 97,94 %; aquí
**ningún juez supera 0,7645**.

### 5.3 Tres escenarios como intensidades del mismo generador

| Escenario | Ruido | Evidencia ausente | Contradicciones | Error de jueces |
|---|---:|---:|---:|---:|
| **A · Ideal controlado** | 0,04 | 5 % | 1,5 % | 5 % |
| **B · Realista sintético** | 0,14 | 20 % | 12 % | 18 % |
| **C · Adversarial** | 0,26 | 35 % | 28 % | 32 % |

Un único generador garantiza que las diferencias se deban a la dificultad y no a un
cambio de implementación.

### 5.4 Tamaño y composición

| Elemento | Valor |
|---|---:|
| Unidades analíticas | **4.000** |
| Registros de origen | **62.297** |
| Por periodo | 2.000 en `2026-1S` y 2.000 en `2026-1E` |
| Por nivel | 2.000 `PREGRADO` y 2.000 `POSGRADO` |
| Tipos de fuente | **10** |
| Docentes sintéticos | **450** (`DOC_SIM_0001…DOC_SIM_0450`) |

**No se duplicaron filas para simular un tamaño de muestra mayor.** Las 4.000 unidades
tienen claves compuestas distintas y verificadas.

---

## 6. Construcción de unidades

Unidad analítica: `u_i = (periodo, id_asignatura_sintetico, grupo_sintetico)`.

| Verificación | Resultado |
|---|---|
| Claves duplicadas | **0** |
| Claves mal formadas | **0** |
| Veredicto de integridad | **PASA** |
| Registros conservados en origen | **62.297** (ninguno eliminado) |
| Filas por unidad (promedio) | 15,57 |

**No se partió de una tabla ya agregada.** En R07 la unidad llegaba agregada desde la
fuente y el agrupamiento era invisible; aquí se construye desde los diez circuitos de
información y se muestra cómo N registros se convierten en una unidad.

---

## 7. Agrupación de registros

Módulo `R08_UNIT_AGGREGATOR`, regla versionada `R08-AGG-V1`.

| Concepto | Escenario A |
|---|---:|
| Registros de origen conservados | 62.297 |
| Duplicados exactos detectados | **887** |
| Duplicados semánticos detectados | **895** |
| Contradicciones entre fuentes | **57** |
| Campos ausentes (total) | **15.341** |
| Unidades sin docente | 216 |
| Unidades con docente | 3.784 |
| Unidades con **múltiples** docentes | **458** |
| Asignaturas distintas | 1.502 |
| Docentes distintos | 450 |
| Asignaturas con múltiples grupos | **996** |

**Reglas respetadas y verificables:**

1. **No se eliminó ninguna fila original.** Los duplicados se **marcan y cuentan**
   (`n_duplicados_eliminados_del_conjunto_derivado = 0`), no se borran en silencio.
2. **La ausencia permanece ausente.** Ningún valor desconocido se sustituyó por cero,
   promedio ni valor inferido.
3. **Un conteo de docentes no es una identidad.** Los docentes múltiples (458 unidades)
   se conservan como **lista de relaciones** en tabla aparte, nunca como un número.
4. **Las contradicciones se conservan** con sus fuentes y la regla aplicada.

La **muestra de 30 unidades** publicada en `MUESTRA_30_UNIDADES_R08.csv` se extrae de la
salida real del simulador, no fue construida para el informe.

---

## 8. Pregrado y posgrado

Las reglas son **distintas por nivel** y se declaran en la configuración sintética:

| Regla | PREGRADO | POSGRADO |
|---|---|---|
| Créditos | 2–5 | 3–6 |
| Capacidad | 15–45 | 8–25 |
| Grupos por asignatura | 1–4 | 1–2 |
| Franjas | MAÑANA, TARDE, NOCHE | NOCHE, SABATINA |
| Espacios | AULA, LABORATORIO | AULA, SEMINARIO |
| Dependencias curriculares | Sí | No |
| Actividades | TEÓRICA, PRÁCTICA, TEÓRICO_PRÁCTICA | SEMINARIO, INVESTIGACIÓN, TESIS |
| Excepción habitual | GRUPO_COMPARTIDO | DOCENTE_EXTERNO |

No se supuso que pregrado y posgrado comparten proceso.

---

## 9. Simulación ética no operativa

Documentos: `PROTOCOLO_ETICO_SIMULADO_R08.md`, `CONSENTIMIENTOS_SIMULADOS_R08.json`.

Declaraciones obligatorias incorporadas en todo artefacto:

```
SIMULACION_NO_OPERATIVA
NO_VALIDO_PARA_PARTICIPANTES_REALES
NO_EQUIVALE_A_AUTORIZACION_ETICA_INSTITUCIONAL
NO_EQUIVALE_A_CONSENTIMIENTO_INFORMADO_REAL
```

Los registros de consentimiento son **eventos artificiales de prueba** asociados
exclusivamente a identidades computacionales sintéticas. **No hay firmas reales, no hay
nombres reales, no se registra ninguna aceptación, contacto ni participación de personas.**
El consentimiento sintético **no** se registra como aprobación institucional.

---

## 10. Simulación humana

Cuatro roles funcionales **SIMULADOS**, cada uno con competencia acotada:

| Rol | Ámbito | Evidencias de competencia | Tolerancia | Decisiones (A) |
|---|---|---|---:|---|
| `H-SIM-COORDINACION` | Contenido académico del plan | créditos, tipo, prerrequisito, plan | 0,60 | 3.793 / 207 |
| `H-SIM-DECANATURA` | Viabilidad académica agregada | capacidad, franja, espacio, horas | 0,55 | 3.778 / 222 |
| `H-SIM-SECRETARIA` | Registro y trazabilidad | grupo, tipo_grupo, evento, programa | 0,70 | 3.801 / 199 |
| `H-SIM-REGISTRO` | Autoridad de proceso | regla_aplicable, contradicción, grupo | 0,40 | 3.864 / 136 |

- **16.000 decisiones** simuladas (4 roles × 4.000 unidades).
- **Tasa de desacuerdo: 17,8 %** — los roles no coinciden mecánicamente.
- Regla de adjudicación `R08-ADJ-ASIM-V1`, explícita y versionada con hash.
- La adjudicación **no borra** las decisiones individuales.

Cada rol recibe **únicamente** las evidencias de su competencia. Cuando ninguna está
disponible, el rol declara `FUERA_DE_COMPETENCIA` y **no emite juicio de fondo**.

> **Estos roles no son personas.** Sus respuestas proceden de reglas y parámetros
> reproducibles, no de etiquetas asignadas manualmente para mejorar métricas.

---

## 11. Cinco jueces artificiales

Este componente corrige el hallazgo **H-03 de R07**, donde J4 y J5 eran la misma
constante (`valores_distintos = 1`, correlación mutua `1,0`).

| Juez | Especialidad | Valores distintos | Desviación | AUC vs. referencia |
|---|---|---:|---:|---:|
| `J1_IDENTIFICACION_CONTENIDO` | Contenido | 29 | 0,0922 | **0,6738** |
| `J2_PROCEDENCIA_EVIDENCIA` | Procedencia | 6 | 0,1071 | 0,5318 |
| `J3_RELACIONES_COHERENCIA` | Relaciones | 49 | 0,0882 | 0,4993 |
| `J4_CONDICIONES_NORMATIVAS` | Normatividad | 97 | 0,0867 | **0,7621** |
| `J5_TEMPORALIDAD_CONTRADICCION_HITL` | Temporalidad y HITL | 27 | 0,1131 | **0,7486** |

**Verificación central:** `TODOS_LOS_JUECES_VARIAN`. **Ningún juez es una constante.**

**Correlaciones entre jueces:** todos los pares por debajo del umbral de redundancia 0,85;
`SIN_REDUNDANCIA_CRITICA`. En R07 el par J4|J5 valía exactamente 1,0; aquí vale 0,23.

**Ningún juez usa el uso operativo posterior.** `inscritos` está marcada `POSTERIOR` y la
guarda temporal lo excluye.

### 11.1 Hallazgo honesto: dos jueces no aportan señal útil

La ablación deja fuera un juez a la vez y mide la caída del AUC:

| Juez excluido | Contribución marginal al AUC | Aporta |
|---|---:|---|
| `J1_IDENTIFICACION_CONTENIDO` | **+0,0503** | **Sí** |
| `J2_PROCEDENCIA_EVIDENCIA` | +0,0002 | Marginal |
| `J3_RELACIONES_COHERENCIA` | 0,0000 | **No** |
| `J4_CONDICIONES_NORMATIVAS` | **+0,0194** | **Sí** |
| `J5_TEMPORALIDAD_CONTRADICCION_HITL` | **−0,0116** | **No (perjudica)** |

**Se informa sin ocultarlo:** pese a que los cinco jueces **varían**, la ablación del motor
reconoce que solo **dos aportan** señal marginal (**J1 y J4**). **J2 aporta de forma
inconmensurable** (+0,0002) y queda fuera de la lista de aportantes; **J3 contribuye cero** y
**J5 reduce** el rendimiento del conjunto.

**Pesos efectivamente asignados:** `w = (0,1812 · 0,0000 · 0,0000 · 0,4318 · 0,3869)`.

> **Inconsistencia declarada:** J5 recibe el segundo peso más alto (0,3869) pese a tener
> contribución marginal **negativa**. La ponderación premia su AUC individual (0,7486) sin
> penalizar su redundancia con J4. Es una limitación real del método de ponderación y se
> publica como tal.

Esto significa que R08 corrige el defecto **formal** de R07 (jueces constantes) pero
**no** demuestra que cinco jueces sean mejores que tres. Se declara como limitación, no
se fuerza un peso alto para simular que todos aportan.

---

## 12. Referencia sintética independiente

`Y_REF_SYNTHETIC_R08`, versión `R08-ORACULO-1.0.0`.

| Categoría | Unidades |
|---|---:|
| `CONSISTENTE` | 1.624 |
| `NO_CONSISTENTE` | 2.207 |
| `INDETERMINADO` | 81 |
| `CONTRADICTORIO` | 46 |
| `FUERA_DE_COMPETENCIA` | 42 |
| **Evaluables binarios** | **3.831** |
| **No evaluables** | **169** |
| Prevalencia (evaluables) | 0,42391 |

Cada unidad conserva: código de regla generadora, estado latente, etiqueta, evidencias
verificadoras, versión del generador, semilla, hash y nivel de dificultad.

**`INDETERMINADO`, `CONTRADICTORIO` y `FUERA_DE_COMPETENCIA` nunca se convierten en
negativas.** Salen del cálculo binario y se cuentan en cobertura y gobernanza. La clase
`ReferenciaSinteticaR08` **lanza `ValueError`** si se intenta asignarles un valor binario:
la prohibición es estructural, no una convención.

---

## 13. Los diez pasos

Los diez pasos se ejecutaron en **una misma corrida integrada**. La tabla de trayectoria
conserva **una fila por etapa alcanzada** y el motivo de no avance.

| Paso | Resultado en el escenario A |
|---|---|
| 1 · Unidad analítica | 4.000 unidades · integridad **PASA** |
| 2 · Evidencias | 68.000 evidencias · guarda temporal **PASA** |
| 3 · Decisiones simuladas | 16.000 decisiones · desacuerdo 17,8 % |
| 4 · Referencia sintética | 3.831 evaluables · firma **PASA** |
| 5 · Jueces | 20.000 juicios · todos varían |
| 6 · Particiones | sin fuga · TEST congelado |
| 7 · PAV | 19 bloques · monotono **PASA** |
| 8 · CORP | `R08-CORP-1.0.0` sobre TEST |
| 9 · Bootstrap agrupado | 1.000 réplicas · 584 grupos · sobre la señal de decisión |
| 10 · Gobernanza | banda **inoperante** (0 % HITL por construcción) · sin autoridad institucional |

**No se asignó artificialmente la etapa 10 a todos los registros.** Las 169 unidades con
referencia no binarizable conservan `etapa_alcanzada = 8` y su motivo de detención
declarado: es una **detención justificada**, no un fallo silencioso.

### 13.1 Análisis por nivel y por periodo

| Partición | Unidades | Evaluables | Positivos | Negativos | Requieren HITL † |
|---|---:|---:|---:|---:|---:|
| `PREGRADO` | 2.000 | 1.904 | 752 | 1.152 | 0 |
| `POSGRADO` | 2.000 | 1.927 | 872 | 1.055 | 0 |
| `2026-1S` | 2.000 | 1.908 | 809 | 1.099 | 0 |
| `2026-1E` | 2.000 | 1.923 | 815 | 1.108 | 0 |

† La gobernanza HITL quedó **inoperante**: la banda de indiferencia es continua y la señal
de decisión es discreta, de modo que ningún valor calibrado cae dentro de ella. La tasa es
0 % **por construcción**, no por seguridad del algoritmo (véase §25.4).

Las diferencias entre niveles y periodos son equilibradas. **No se extrapolan al proceso
real de ninguna universidad.**

---

## 14. Ponderación de probabilidades

Módulo `R08_JUDGE_ENSEMBLE`. Combinación convexa `P = Σ(w_j · p_j)` con `w_j ≥ 0` y
`Σw_j = 1`.

Cinco métodos comparados **solo con TRAIN + VALIDATION**:

| Método | AUC en desarrollo |
|---|---:|
| `E0_PESOS_UNIFORMES` (línea base) | 0,7231 |
| `E1_RENDIMIENTO_OUT_OF_FOLD` | **0,8320** ← seleccionado |
| `E2_OPTIMIZACION_RESTRINGIDA` | 0,7919 |
| `E3_REGRESION_LOGISTICA` | 0,8179 |
| `E4_STACKING` | 0,7695 |

Pesos seleccionados: `J1 = 0,1781 · J2 = 0,0052 · J3 = 0,0000 · J4 = 0,3980 · J5 = 0,4186`.
Verificación: `pesos_validos = True` (no negativos, suma exactamente 1).

**El conjunto de prueba no participó en la selección del método ni en la estimación de
los pesos.**

### 14.1 Cadena probabilística declarada

La cadena **ejecutada** es exactamente la declarada por la especificación:

```
p_raw → p_modelo → p_calibrada → p_decision
```

| Etapa | Definición | Origen | Ajuste |
|---|---|---|---|
| `p_raw` | Probabilidad original de cada juez; vector `(p_1..p_5)` | `jueces.py` | todas las particiones |
| `p_modelo` | `Σ(w_j · p_j)`, con `w_j ≥ 0`, `Σw_j = 1` | `ensemble.py` | TRAIN + VALIDATION |
| `p_calibrada` | `g(p_modelo)`, `g` = PAV isotónico | `pav.py` | **TRAIN** |
| `p_decision` | **`p_decision = p_calibrada`** (identidad) | `pipeline.py` | umbral: TRAIN + VALIDATION |

**El umbral no es una etapa de la cadena.** Un umbral convierte una probabilidad en una
**ACCIÓN**; no es una nueva probabilidad. Por eso se aplica *después* de `p_decision`.

Cada etapa se publica en el JSON canónico con su definición, su origen, el campo donde
aparece y la partición que la produce, de modo que la cadena ejecutada sea verificable
contra la declarada. La declaración completa está en `cadena_probabilistica`.

> **Corrección aplicada.** Hasta `R08-PIPELINE-1.0.0` la cadena ejecutada era
> `p_raw → p_modelo → umbral`: **el calibrador se calculaba y no participaba en la
> decisión**. El umbral se seleccionaba en la escala comprimida de la combinación convexa
> `[0,51 · 0,76]` mientras el calibrador producía `[0,09 · 1,00]`. La versión vigente
> (`R08-PIPELINE-1.1.0`) restaura la cadena. Detalle en
> `09_AUDITORIA/CORRECCION_CADENA_PROBABILISTICA_R08.md`.

---

## 15. PAV — calibración isotónica

`R08-PAV-1.0.0`, ajustado **exclusivamente con TRAIN** (`particion_ajuste = "TRAIN"`,
`n_ajuste = 2.301`) y evaluado **una sola vez** en TEST (`n_test = 764`).
Funciones de ajuste y evaluación **separadas por firma**: intentar ajustar con `TEST`
lanza `ValueError`.

| Métrica | Antes de PAV | Después de PAV | Cambio |
|---|---:|---:|---:|
| Brier Score | 0,2856 | **0,1881** | −0,0975 |
| ECE | 0,2382 | **0,0281** | −0,2102 |
| Log Loss | 0,7673 | **0,5840** | −0,1833 |
| AUC-ROC | 0,7941 | **0,7174** | **−0,0766** |

- Monotonía no decreciente: **PASA** · **19 bloques** · no degenerado.
- Se detecta y declara degeneración: con probabilidades empatadas el calibrador colapsa a
  un bloque y se marca `NO_CALIBRABLE`.
- **Las abstenciones se conservan como ausentes**: calibrar un valor inexistente
  inventaría una probabilidad.

### 15.1 PAV calibra muy bien, pero destruye resolución

**El AUC SÍ cambió: −0,0766.** La versión anterior de este informe declaraba que el AUC
«prácticamente no cambió (−0,0013)». Esa cifra correspondía a comparar la señal cruda con
una calibrada **que no se usaba para decidir**; la medición correcta sobre la señal de
decisión muestra una caída severa.

**La causa es un bloque isotónico gigante.** El mayor de los 19 bloques es
`[0,3500 · 0,7177]`, con n = 1685 (458 positivos, 1227 negativos) y frecuencia `0,2718`:
colapsa **200 valores crudos distintos** en una sola constante, y en TEST arrastra
**555 de 764 unidades**.

PAV lo fusiona porque **la frecuencia empírica no es monótona** respecto de la señal cruda:

| Tramo | n | Frecuencia |
|---|---:|---:|
| `[0,35 · 0,45)` | 10 | 0,4000 |
| `[0,45 · 0,55)` | 269 | 0,3643 |
| `[0,55 · 0,65)` | 1029 | **0,1069** ← inversión |
| `[0,65 · 0,72)` | 1012 | 0,4377 |
| `[0,72 · 0,80)` | 747 | 0,8487 |

El efecto sobre el AUC está **exactamente explicado** por conteo de pares (§17.3). Se
verificó además que el calibrador es monótono, que no hay violaciones de monotonía al
aplicarlo y que la reconstrucción independiente reproduce el mismo AUC: **la caída es real,
no un error de cálculo**.

**Conclusión corregida.** PAV **calibra** probabilidades y **no** mejora la discriminación;
además, cuando la señal de entrada no es monótona respecto de la frecuencia, **la
calibración puede degradar la capacidad de decisión**. Presentar PAV como mejora de AUC
sería un error conceptual, y presentarlo como inocuo para la decisión también.

---

## 16. CORP

`R08-CORP-1.0.0`. **No es una curva de confiabilidad renombrada.** Publica:

- identificador, versión, **partición explícita** (`TEST`), señal evaluada y método;
- ECE, Brier, Log Loss, AUC-ROC, PR-AUC y matriz de confusión;
- diagrama de confiabilidad con **conteo e intervalo de Wilson por bin**;
- descomposición de Brier (reliability − resolution + uncertainty);
- **línea base de la constante trivial** (prevalencia de TRAIN) junto a cada medida;
- supuestos y limitaciones declarados.

Advertencia de granularidad incorporada: todo bin con menos de 20 casos se marca
`bin_fragil` y su frecuencia no se interpreta aisladamente.

---

## 17. Métricas de discriminación y decisión (TEST reservado, escenario A)

**Cadena vigente:** `p_raw → p_modelo → p_calibrada → p_decision`, con
**`p_decision = p_calibrada`** (véase §14.1).

Umbral de decisión: **0,4476**, seleccionado por *balanced accuracy* **sobre la señal de
decisión (`p_calibrada`) y solo con TRAIN + VALIDATION** (TRAIN aporta 2.301 unidades).

### 17.1 Resultado principal: métricas de DECISIÓN

Calculadas sobre `p_decision = p_calibrada` con el umbral seleccionado en desarrollo:

| Métrica | Señal de decisión | Variante informativa (señal cruda) | Δ |
|---|---:|---:|---:|
| **Balanced Accuracy** | **0,7030** | 0,7896 | **−0,0866** |
| **Macro-F1** | **0,7031** | 0,7865 | **−0,0834** |
| **MCC** | **0,4518** | 0,5754 | **−0,1236** |
| Precisión | 0,8038 | — | — |
| Recall | 0,5015 | — | — |
| Matriz de confusión | TP=168 FP=41 TN=388 FN=167 | — | — |
| n | 764 | 764 | — |
| Prevalencia | 0,4385 | 0,4385 | — |

### 17.2 Métricas de DISCRIMINACIÓN

El **AUC-ROC** y el **PR-AUC** son medidas de *orden*. Se reportan sobre la **señal cruda**,
que es la forma convencional:

| Métrica | Señal cruda | Señal calibrada | Δ |
|---|---:|---:|---:|
| **AUC-ROC** | **0,7941** | 0,7174 | **−0,0766** |
| **PR-AUC** | **0,7948** | 0,7274 | −0,0673 |

### 17.3 Hallazgo: el AUC NO es invariante bajo esta calibración

La hipótesis heredada afirmaba que, al ser PAV monótono, `AUC(p_raw) == AUC(p_calibrada)`.
**La medición la refuta en el escenario A:**

| Escenario | AUC cruda | AUC calibrada | Δ | Veredicto |
|---|---:|---:|---:|---|
| **A · Ideal** | 0,7941 | **0,7174** | **−0,0766** | `AUC_REDUCIDO_POR_CALIBRACION` |
| B · Realista | 0,6437 | 0,6667 | +0,0230 | `INVARIANCIA_CON_EMPATES_INDUCIDOS` |
| C · Adversarial | 0,5649 | 0,5811 | +0,0162 | `INVARIANCIA_CON_EMPATES_INDUCIDOS` |

**Por qué.** Un bloque isotónico agrupa un **rango** de probabilidades, no un valor. En el
escenario A el calibrador ajustado en TRAIN tiene 19 bloques y el mayor es:

```
bloque [0.3500, 0.7177]  n=1685  pos=458  neg=1227  frec=0.2718
```

Colapsa **200 valores crudos distintos** en la constante `0,2718`; en TEST eso afecta a
**555 de 764 unidades**. PAV lo fusiona porque la frecuencia empírica **no es monótona**:

| Tramo de la señal cruda | n | Frecuencia observada |
|---|---:|---:|
| `[0,35 · 0,45)` | 10 | 0,4000 |
| `[0,45 · 0,55)` | 269 | 0,3643 |
| `[0,55 · 0,65)` | 1029 | **0,1069** ← inversión |
| `[0,65 · 0,72)` | 1012 | 0,4377 |
| `[0,72 · 0,80)` | 747 | 0,8487 |

**El efecto está exactamente explicado** por el cambio de relación de cada par
(positivo, negativo):

| Transición | Pares | Efecto |
|---|---:|---:|
| discordante → empatado | 21 713 | +10 856,5 |
| concordante → empatado | 43 742 | **−21 871,0** |
| otras (sin cambio) | 78 260 | 0 |
| **Ganancia neta** | | **−11 014,5** |

```
Δ AUC = −11 014,5 / (335 × 429) = −0,076641269
Δ AUC medido                    = −0,076641269   ✅ coinciden exactamente
```

Se verificó además que **no es un error de cálculo**: reconstruyendo el calibrador de forma
independiente se obtiene el mismo AUC calibrado (`0,717444247`), el calibrador es monótono no
decreciente y hay **cero violaciones de monotonía** al aplicarlo. La caída es consecuencia
real de la calibración.

> **Esto refuta la afirmación heredada.** La igualdad `AUC(p_raw) == AUC(p_calibrada)` solo
> se cumple si el calibrador es **inyectivo** sobre los valores observados, y PAV no lo es
> por construcción. El código ya no afirma la igualdad: **la mide, la explica y la publica**.

### 17.4 Interpretación: calibración y decisión están en conflicto

| Propiedad | Señal cruda | Señal calibrada | Mejor |
|---|---:|---:|---|
| ECE (calibración) | 0,2382 | **0,0281** | **Calibrada** |
| Brier | 0,2856 | **0,1881** | **Calibrada** |
| Log Loss | 0,7673 | **0,5840** | **Calibrada** |
| AUC-ROC | **0,7941** | 0,7174 | **Cruda** |
| Balanced Accuracy | **0,7896** | 0,7030 | **Cruda** |

**PAV mejora notablemente la calibración y degrada la decisión.** El motivo es que la
decisión necesita *resolución*: al colapsar 555 unidades al mismo valor `0,2718`, el umbral
las manda todas a la misma clase y el recall cae de 0,82 a 0,50. Éste es el hallazgo
metodológico central de la corrección, y solo es visible porque la cadena se restauró.

### 17.5 Sensibilidad al umbral (hallazgo ALTO-03, recalibrado)

La auditoría adversarial independiente encontró que el resultado es **muy sensible al
umbral**. Ese hallazgo se conserva, pero **sobre la señal de decisión corregida** y con el
umbral vigente (0,4476):

| Perturbación | Rango | Efecto observado |
|---|---|---|
| ±0,0001 | `[0,4475 · 0,4477]` | cambio en unidades fronterizas |
| ±0,01 | `[0,4376 · 0,4576]` | afecta a las unidades del bloque dominante |

**La sensibilidad ahora es de otra naturaleza.** Con la señal corregida solo hay **7 valores
distintos** en TEST, de modo que el umbral no corta una densidad continua: corta **entre
bloques**. Un desplazamiento pequeño no mueve unidades una a una, sino que puede conmutar
**bloques enteros** (el mayor agrupa 555 unidades). La concentración de la masa en pocos
valores es la misma causa que explica la caída del AUC y la inoperancia de la banda HITL
(§25.4).

**No se corrigió ajustando nada.** La mitigación correcta es metodológica: reportar la curva
de Balanced Accuracy en función del umbral y no un único punto, y reducir el colapso de
bloques del calibrador. Ambas quedan como trabajo futuro declarado.

---

## 18. Métricas de calibración

Con el calibrador PAV aplicado en TEST (señal de decisión `p_decision = p_calibrada`):

| Métrica | Valor | Meta de diseño | ¿Cumple? |
|---|---:|---:|---|
| Brier Score | **0,1881** | ≤ 0,15 | **No** |
| ECE | **0,0281** | ≤ 0,05 | **Sí** |
| Log Loss | **0,5840** | ≤ 0,50 | **No** |

**Sin calibración** los valores eran peores (Brier 0,2856 · ECE 0,2382 · Log Loss 0,7673).

**Con la cadena corregida, la meta de ECE SÍ se alcanza** (0,0281 ≤ 0,05) y las de Brier y
Log Loss quedan cerca pero **no se alcanzan**. La calibración es, por tanto, **el componente
que funciona** de la arquitectura: reduce el ECE en un factor de 8,5. El problema no está en
que el calibrador esté mal; está en que **su salida pierde la resolución que la decisión
necesita** (§15.1 y §17.4).

Las metas eran **objetivos de diseño, no resultados anticipados**. La línea base de la
constante trivial se publica junto a cada medida.

---

## 19. Bootstrap agrupado

`R08-BOOTSTRAP-1.0.0`. Remuestreo de **grupos completos** por
`id_asignatura_sintetico`. **1.000 réplicas**, semilla `20260808`, IC95 percentil.

**El bootstrap se ejecuta sobre la SEÑAL DE DECISIÓN** (`p_decision = p_calibrada`) con el
umbral vigente (0,4476), de modo que el intervalo corresponde a la métrica que efectivamente
se publica.

**El agrupamiento es efectivo, no nominal:** **584 grupos**, de los cuales **180** reúnen
más de una unidad. Contraste directo con R07, que tenía 73 grupos y solo 6 con más de una
unidad.

| Métrica | Media | Error estándar | IC95 | Réplicas válidas | Descartadas |
|---|---:|---:|---|---:|---:|
| AUC-ROC | 0,7172 | 0,0157 | [0,6888 · 0,7478] | 1.000 | 0 |
| PR-AUC | 0,7431 | 0,0220 | [0,6966 · 0,7828] | 1.000 | 0 |
| **Balanced Accuracy** | 0,7027 | 0,0156 | **[0,6736 · 0,7330]** | 1.000 | 0 |
| **Macro-F1** | 0,7025 | 0,0176 | **[0,6702 · 0,7372]** | 1.000 | 0 |
| Brier | 0,1882 | 0,0081 | [0,1724 · 0,2032] | 1.000 | 0 |
| ECE | 0,0335 | 0,0140 | [0,0095 · 0,0622] | 1.000 | 0 |
| Log Loss | 0,5836 | 0,0396 | [0,5202 · 0,6763] | 1.000 | 0 |
| MCC | 0,4509 | 0,0317 | [0,3915 · 0,5137] | 1.000 | 0 |

**Ninguna de las tres métricas del objetivo tiene su límite inferior por encima de 0,75.**
La conclusión es inequívoca: el objetivo **no se alcanza**.

- **El vector completo de 1.000 réplicas se conserva** — no se publican solo los límites.
  Eso permite generar histogramas y auditar la distribución (figura F21).
- **Sensibilidad por `docente_sintetico_id`:** se declara que **esa identidad existe
  exclusivamente porque fue generada artificialmente**.
- **Comparación filas vs. grupos:** el bootstrap por filas se conserva **solo** como
  comparación metodológica y se marca explícitamente como incorrecto con dependencia. Ambos
  remuestreos usan ahora **el mismo umbral** para que las métricas de clasificación sean
  comparables.

**El bootstrap no constituye validación externa ni evidencia de generalización.**

---

## 20. Comparación por periodo

| Periodo | Unidades | Evaluables | Positivos | Negativos | Requieren HITL † |
|---|---:|---:|---:|---:|---:|
| `2026-1S` | 2.000 | 1.908 | 809 | 1.099 | 0 |
| `2026-1E` | 2.000 | 1.923 | 815 | 1.108 | 0 |

† Gobernanza inoperante por señal discreta (véase §25.4).

`2026-1S` y `2026-1E` son **etiquetas de escenario sintético**, no periodos
institucionales reales. Las 1.502 asignaturas aparecen en **ambos** periodos: eso crea la
dependencia entre periodos que la partición por `periodo::asignatura` controla.

## 21. Comparación por nivel de formación

| Nivel | Unidades | Evaluables | Positivos | Negativos | AUC (TEST) |
|---|---:|---:|---:|---:|---:|
| `PREGRADO` | 2.000 | 1.904 | 752 | 1.152 | ver F23 |
| `POSGRADO` | 2.000 | 1.927 | 872 | 1.055 | ver F23 |

Las diferencias observadas son propias del mundo sintético y **no se extrapolan**.

---

## 22–24. Escenarios ideal, realista y adversarial

| Escenario | AUC (cruda) | AUC (calibrada) | Δ AUC | Bal. Acc. | Macro-F1 | MCC | Brier | ECE | Tasa HITL | Estado |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| **A · Ideal controlado** | 0,7941 | 0,7174 | **−0,0766** | **0,7030** | **0,7031** | 0,4518 | 0,1881 | 0,0281 | 0 % † | `R08_OBJETIVO_75_NO_ALCANZADO` |
| B · Realista sintético | 0,6437 | 0,6667 | +0,0230 | 0,6368 | 0,6371 | 0,2806 | 0,2137 | 0,0081 | 0 % † | `R08_OBJETIVO_75_NO_ALCANZADO` |
| C · Adversarial | 0,5649 | 0,5811 | +0,0162 | 0,5776 | 0,5643 | 0,1696 | 0,2497 | 0,0761 | 0 % † | `R08_OBJETIVO_75_NO_ALCANZADO` |

† **La tasa HITL es cero por construcción, no por seguridad del algoritmo.** La banda de
indiferencia es un intervalo continuo y la señal calibrada es discreta (7 valores en A, 8 en
B, 10 en C): **ningún valor calibrado cae dentro de la banda**. El pipeline publica
`gobernanza_operativa = false` y el diagnóstico correspondiente. Se detalla en §25.4.

**Los tres escenarios NO se promedian.** Los resultados adversos se publican completos.

**Lectura honesta.** El rendimiento sobre la señal de decisión cae con la dificultad:
`0,794 → 0,644 → 0,565` en AUC cruda y `0,717 → 0,667 → 0,581` en AUC calibrada. Esto es
informativo y no un fracaso: significa que la arquitectura **depende de la calidad de la
evidencia**, que es precisamente lo que un algoritmo de discernimiento debe reflejar.

**Ninguno de los tres escenarios alcanza el 75 %.** El escenario A lo alcanzaba en la versión
anterior **solo porque decidía con la señal cruda**; restaurada la cadena, no lo alcanza.

Obsérvese la relación entre calibración y decisión:

| Escenario | ECE (calibración) | AUC (decisión) |
|---|---:|---:|
| A · Ideal | 0,0281 (mejor) | 0,7174 (mejor) |
| B · Realista | 0,0081 (mejor aún) | 0,6667 |
| C · Adversarial | 0,0761 (peor) | 0,5811 (peor) |

En **B** el ECE es el mejor de los tres (0,0081) y la discriminación no lo es: el calibrador
produce frecuencias muy ajustadas sobre una señal que ordena peor. **Buena calibración no
compensa mala discriminación**, y ahora también se ve el fenómeno inverso: **buena
calibración puede acompañar a mala decisión**, porque la calibración destruye resolución.

---

## 25. Resultados del TEST y evaluación del objetivo

### 25.1 Veredicto

| Criterio | Umbral | Valor en TEST | ¿Cumple? |
|---|---:|---:|---|
| Balanced Accuracy | ≥ 0,75 | **0,7030** | **No** |
| Macro-F1 | ≥ 0,75 | **0,7031** | **No** |
| AUC-ROC (señal de decisión) | ≥ 0,75 | **0,7174** | **No** |

**Estado: `R08_OBJETIVO_75_NO_ALCANZADO`.**

> **CAMBIO DE VEREDICTO.** La versión anterior de este informe declaraba
> `R08_OBJETIVO_75_ALCANZADO_EN_TEST_SINTETICO` con BA 0,7919 · Macro-F1 0,7870 · AUC 0,8059.
> Esas cifras **no medían la cadena calibrada**: medían la señal **cruda** con un umbral
> seleccionado sobre esa misma señal. Restaurada la cadena
> `p_raw → p_modelo → p_calibrada → p_decision`, **el objetivo no se alcanza**.
>
> **No se ajustó nada para recuperarlo**: no se movió el umbral a mano, no se reentrenó el
> calibrador, no se cambiaron pesos ni particiones y no se retiraron casos.

### 25.2 El mecanismo del deterioro: por qué PAV SÍ puede cambiar el AUC

| Señal | AUC-ROC | Balanced Accuracy | Macro-F1 | ECE |
|---|---:|---:|---:|---:|
| `p_modelo` (cruda) | **0,7941** | 0,7919 † | 0,7870 † | 0,2382 |
| `p_calibrada` (decisión correcta) | **0,7174** | **0,7030** | **0,7031** | **0,0281** |

† Cifras obtenidas con el umbral aplicado a la señal **cruda**; no corresponden a la cadena declarada.

**Corrección de una afirmación previa de este informe.** Se había escrito que «PAV no puede
cambiar el AUC porque es una transformación monótona». **Eso es falso tal como estaba
enunciado.** La afirmación correcta exige **inyectividad**: *una transformación monótona
estrictamente creciente e inyectiva no cambia el AUC*. La regresión isotónica **no es
inyectiva**: es una función **escalonada** que asigna el mismo valor a todos los puntos de un
bloque.

**Mecanismo exacto medido:**

```
Bloque isotónico [0,3500 · 0,7177], 1.685 casos de TRAIN
  → colapsa 200 valores crudos distintos en la constante 0,2718
  → arrastra 555 de las 764 unidades del TEST

43.742 pares concordantes → empatados
ΔAUC = −43.742/2 / (335 × 429) = −11.014,5 / 143.715 = −0,076641269
```

El valor calculado coincide con el ΔAUC medido **hasta el sexto decimal**. Se verificó que no
es un error de cálculo: la reconstrucción independiente del calibrador produce **0 violaciones
de monotonía**.

**El conflicto es real y se declara:** PAV **mejora mucho la calibración** (ECE 0,2382 →
0,0281, la única meta que se alcanza) y **degrada la discriminación** (AUC −0,0766). La
elección de qué señal decide es un **compromiso explícito**, no un detalle de implementación.

### 25.3 Intervalos de confianza

| Métrica | IC95 agrupado | ¿Límite inferior > 0,75? |
|---|---|---|
| Balanced Accuracy | `[0,6736 · 0,7330]` | **No** |
| AUC-ROC | `[0,6888 · 0,7478]` | **No** |
| Macro-F1 | `[0,6702 · 0,7372]` | **No** |

**Ningún límite inferior del IC95 agrupado supera el umbral.** La conclusión es inequívoca y
en la misma dirección que las estimaciones puntuales: el rendimiento **no** supera el 75 % en
este mundo sintético. Las estimaciones puntuales y los intervalos **coinciden** aquí, lo que
refuerza la conclusión.

### 25.3 Cobertura y abstención

| Indicador | Valor |
|---|---:|
| Unidades en TEST | 800 |
| Casos evaluables | **764** (95,50 %) |
| Casos no evaluables | **36** (4,50 %) |
| Motivo de exclusión | `INDETERMINADO`, `CONTRADICTORIO` o `FUERA_DE_COMPETENCIA` — **no se convierten en negativas** |
| PR-AUC (señal cruda) | 0,7948 |
| Tasa base de PR-AUC | 0,4385 |

**Cobertura del 95,50 %** con exclusión justificada y declarada del 4,50 %.

### 25.4 Gobernanza: la banda HITL quedó INOPERANTE

| Indicador | Valor |
|---|---:|
| Umbral de decisión | 0,4476 |
| Banda de indiferencia | `[0,3831 · 0,5122]` |
| Amplitud | 0,0646 |
| Valores distintos de la señal de decisión en TEST | **7** |
| Valores de la señal dentro de la banda | **0** |
| `gobernanza_operativa` | **`false`** |
| Apoyar publicación | 215 |
| Devolver para ajuste | 585 |
| Requieren revisión HITL | **0 (0 %)** |

**La tasa HITL es cero POR CONSTRUCCIÓN, no porque el algoritmo esté seguro.** La señal
calibrada es discreta: PAV asigna a cada bloque una frecuencia observada, de modo que solo
existen 7 valores posibles en TEST. El valor dominante (`0,2718`) agrupa **585 unidades** y
queda por debajo de la banda; el siguiente (`0,6235`) queda por encima. Una regla de banda
continua **no es aplicable a una salida discreta**.

Esto **no se presenta como un control de incertidumbre eficaz**: el pipeline lo declara
explícitamente en `diagnostico_banda` y en `gobernanza_operativa = false`. Se registra como
**limitación de gobernanza**, y su corrección queda como trabajo futuro (§34).

`autoridad_institucional_otorgada = false` y **0 de 800 recomendaciones** adquieren autoridad
institucional.

---

## 26. Ablación

Ver §11.1. Resumen: **J1 (+0,0503)** y **J4 (+0,0194)** aportan; **J2** aporta de forma
marginal (+0,0002); **J3** contribuye **cero** y **J5 reduce** el AUC (−0,0116).

El ensemble les asignó peso 0,000 y 0,419. El peso alto de J5 con contribución marginal
negativa es una **inconsistencia real** que se declara: la ponderación por rendimiento
individual premia el AUC aislado de J5 (0,7595), que no se traduce en aporte al conjunto
por su correlación con J4.

---

## 27. Auditoría

Auditoría adversarial independiente en `09_AUDITORIA/AUDITORIA_ADVERSARIAL_R08.md`,
realizada por un agente **distinto** del constructor. Los hallazgos y su resolución se
documentan en `09_AUDITORIA/RESOLUCION_HALLAZGOS_R08.md`.

**Alcance de la independencia:** de **método**, no de **modelo**. No hubo revisión humana
por pares.

---

## 28. Evolución de skills

Actualizaciones propuestas en `11_EVOLUCION_METODOLOGICA/`, en estado `PROPUESTA` o
`EN_PRUEBAS`. **Ninguna skill se autopromueve a versión canónica.** Las 18 lecciones
obligatorias se convierten en pruebas de regresión que fallan si el defecto reaparece.

---

## 29. Resultados positivos

1. **La circularidad de R07 está rota y demostrada por prueba, no por declaración.**
   Forzar todos los flujos a constante altera **0** unidades; ningún juez supera AUC 0,7645
   contra la referencia (en R07 una regla la reproducía al 97,94 %).
2. **La cadena probabilística declarada y la ejecutada COINCIDEN.** El defecto
   `p_decision ≠ p_calibrada` está corregido y **protegido por pruebas de regresión** que
   fallan si reaparece (se verificó reintroduciéndolo a propósito: 3 pruebas fallan).
3. **Los cinco jueces varían.** Se corrige el defecto formal de R07 (`TODOS_LOS_JUECES_VARIAN`,
   `SIN_REDUNDANCIA_CRITICA`; J4|J5 pasó de 1,0 a 0,23).
4. **El bootstrap agrupado está demostrado, no solo aplicado:** 584 grupos con 180
   poblados, frente a 73/6 en R07.
5. **CORP existe como procedimiento** con versión, partición, supuestos, intervalos por
   bin y línea base constante.
6. **La calibración SÍ funciona como calibración:** el ECE pasa de 0,2382 a **0,0281**,
   dentro de la meta de diseño (≤ 0,05). PAV reduce el error de calibración en un factor 8,5.
7. **El efecto de la calibración sobre el AUC está EXPLICADO, no supuesto.** El ΔAUC se
   reproduce exactamente por conteo de pares
   (`−11 014,5 / (335 × 429) = −0,076641269`) y se identifica el bloque responsable.
8. **La guarda temporal está integrada** y detecta el defecto si se reintroduce.
9. **La unidad analítica se construye** desde 62.297 registros de origen con trazabilidad
   completa; 887 duplicados exactos y 895 semánticos contados, ninguno eliminado.
10. **Ninguna declaración prohibida se emitió** y el algoritmo no adquiere autoridad.
11. **74 pruebas automatizadas** cubren métricas, PAV, bootstrap, oráculo, jueces,
    agregación, guarda temporal, ética y **la cadena probabilística**.
12. **El resultado se conserva sin ajustar.** El objetivo se pierde tras la corrección y se
    publica como pérdida, sin mover el umbral ni retirar casos.
13. **La reproducibilidad está CORREGIDA y probada entre procesos.** El defecto CRÍTICO-01
    (uso de `hash()` aleatorizado por proceso) está resuelto; tres subprocesos producen el
    mismo `hash_resultado`, y esa verificación es ahora una prueba automatizada.

## 30. Resultados negativos

Se publican sin atenuación:

1. **El objetivo del 75 % NO se alcanza** (BA 0,7030 · Macro-F1 0,7031 · AUC 0,7174). Era el
   resultado principal de la versión anterior y se pierde al restaurar la cadena declarada.
2. **La calibración DEGRADA la decisión.** El AUC cae 0,0766 y la Balanced Accuracy 0,0866
   al pasar de la señal cruda a la calibrada. Un bloque isotónico colapsa 200 valores crudos
   en una constante y arrastra 555 de 764 unidades de TEST.
3. **La señal cruda no es monótona respecto de la frecuencia observada.** La frecuencia cae
   de 0,3643 a 0,1069 entre los tramos `[0,45 · 0,55)` y `[0,55 · 0,65)` y luego sube a
   0,4377. Esa inversión es la causa última del bloque gigante.
4. **La banda de gobernanza HITL quedó inoperante** (0 % de escalamiento por construcción).
   Una regla de banda continua no es aplicable a una salida discreta de 7 valores.
5. **Solo tres de cinco jueces aportan señal.** J3 contribuye cero y J5 reduce el AUC.
   **R08 no demuestra que cinco jueces sean mejores que tres.**
6. **El peso asignado a J5 (0,419) es inconsistente con su contribución marginal negativa.**
7. **Las metas de Brier y Log Loss no se alcanzan:** Brier 0,1881 (meta 0,15), Log Loss
   0,5840 (meta 0,50). Solo el ECE alcanza su meta.
8. **Ninguno de los tres escenarios alcanza el 75 %** (BA 0,7030 · 0,6368 · 0,5776).
9. **El umbral de decisión debe seleccionarse explícitamente** y el resultado es muy sensible
   a él (§17.5).
10. **J3 tiene AUC por debajo del azar.** Su construcción como juez de "relaciones" no logró
    extraer señal del mundo sintético.

### 30.1 Hallazgos de la auditoría adversarial que el constructor NO había detectado

La auditoría adversarial independiente encontró tres defectos reales. Se publican aquí
porque son más importantes que los aciertos:

- **CRÍTICO-01 · El experimento NO era reproducible entre procesos.** Los módulos
   `jueces.py` y `roles_humanos.py` derivaban la semilla base con `hash()` sobre cadenas.
   Python **aleatoriza `hash()` de cadenas por proceso** (`PYTHONHASHSEED`), de modo que la
   misma semilla declarada producía **resultados distintos en cada ejecución**:

   ```
   ejecución 1: umbral=0.552673  ba=0.537131  hash=79cd8be21e4a82ac
   ejecución 2: umbral=0.512461  ba=0.505618  hash=7fd99f835b45c628
   ejecución 3: umbral=0.339952  ba=0.500000  hash=0af02a2bf5cb41ec
   ```

   **El JSON publicado no podía regenerarse desde el código.** La prueba de
   reproducibilidad existente no lo detectaba porque comparaba dos llamadas **dentro del
   mismo proceso**, donde `hash()` sí es estable.

   **CORREGIDO Y VERIFICADO.** Se sustituyó por un hash estable y determinista. Tres
   procesos independientes producen ahora:

   ```
   ejecución 1: umbral=0.552673  ba=0.537131  hash=79cd8be21e4a82ac
   ejecución 2: umbral=0.552673  ba=0.537131  hash=79cd8be21e4a82ac
   ejecución 3: umbral=0.552673  ba=0.537131  hash=79cd8be21e4a82ac
   ```

   Se añadieron **dos pruebas de regresión**: una que verifica el valor concreto de la
   semilla base, y otra que **ejecuta el pipeline en tres subprocesos** y exige hashes
   idénticos. Esa segunda prueba es la que faltaba: la reproducibilidad solo puede
   comprobarse **entre** procesos. Tras la corrección de la cadena probabilística, la
   reproducibilidad se verificó de nuevo: **18 de 18 campos idénticos en tres corridas**.

- **ALTO-02 · La mitad de la arquitectura es inerte.** El flujo de los cuatro roles
   simulados tiene **AUC exactamente 0,5000**: no discrimina. J3 tiene AUC por debajo del
   azar y peso exactamente 0. El rendimiento lo sostienen **dos jueces** (J1, J4), no nueve
   componentes. Se declara: la arquitectura *opera*, pero la mayoría de sus componentes no
   *aporta*.

- **ALTO-03 · El resultado es un pico, no una meseta.** Ver §17.5. El IC95 agrupado mantiene
   el umbral fijo, sin incorporar la varianza de su selección. Con la señal corregida el
   riesgo cambia de forma: al haber solo 7 valores distintos, un desplazamiento pequeño del
   umbral puede conmutar **bloques enteros** de unidades.

- **CRÍTICO-02 (nuevo, detectado al corregir la cadena) · La cadena declarada no era la
   ejecutada.** El pipeline decidía sobre la señal **cruda** mientras publicaba el calibrador
   PAV como si participara en la decisión. Detalle completo en
   `09_AUDITORIA/CORRECCION_CADENA_PROBABILISTICA_R08.md`. **Corregido y protegido por 6
   pruebas de regresión** que fallan si el defecto reaparece.

## 31. Limitaciones

1. **Los datos son sintéticos.** Los supuestos generadores son conocidos y declarados, lo
   que permite verificar la factibilidad técnica, pero **no** reproducir la complejidad del
   proceso real.
2. **La referencia es de diseño, no observada.** Mide coherencia con reglas declaradas.
3. **Los roles humanos son simulados.** No sustituyen validación humana.
4. **El escenario A es favorable por construcción.** Su facilidad es una condición
   declarada, no un logro del algoritmo.
5. **Sin revisión humana por pares.** Auditoría independiente de método, no de modelo.
6. **El resultado depende del umbral y de los pesos**, ambos aprendidos en desarrollo.
7. **Dependencia entre periodos:** las 1.502 asignaturas aparecen en ambos periodos; la
   partición por `periodo::asignatura` la controla, pero existe.
8. **379 docentes se comparten entre TRAIN y TEST** en la partición principal. La partición
   de sensibilidad por docente lo reduce a 85 pero **no lo elimina** y además comparte 245
   asignaturas. **Ninguna de las dos particiones es perfectamente limpia**; ambas se
   publican con sus propiedades declaradas.
9. **El calibrador no es inyectivo.** Un bloque isotónico agrupa un **rango** de
   probabilidades, de modo que induce empates. En el escenario A esto reduce la señal de
   decisión a **7 valores distintos** y colapsa 555 de 764 unidades al mismo valor. No es un
   defecto de implementación, pero limita severamente la resolución de la decisión.
10. **La gobernanza HITL quedó inoperante.** La banda de indiferencia no interseca la señal
   discreta y la tasa de escalamiento es 0 % por construcción. Se declara como limitación de
   gobernanza, **no** como control de incertidumbre eficaz.
11. **La señal cruda del ensemble NO es monótona** respecto de la frecuencia observada. Su
   AUC sobreestima la utilidad de la señal para decidir, porque el AUC solo mide orden y la
   señal ordena de forma inconsistente con la probabilidad real.
12. **No se exploraron calibradores alternativos.** No se probó calibración por segmentos ni
   suavizado isotónico, que podrían reducir el colapso de bloques. Queda como trabajo futuro.

## 32. Interpretación

Lo demostrado es **factibilidad técnica de la arquitectura integrada**. Los diez pasos
operan juntos: la unidad se construye desde registros heterogéneos, la referencia se genera
con independencia verificable, cinco jueces emiten señales diferenciadas, el ensemble
pondera, PAV calibra, CORP evalúa, el bootstrap agrupado cuantifica la incertidumbre y la
gobernanza decide.

**El objetivo del 75 % NO se alcanza** con la cadena declarada. Esto **no** es un fallo de
ejecución: es un hallazgo sobre la arquitectura.

### 32.1 El hallazgo central: calibración y decisión están en conflicto

En este mundo sintético, **la calibración isotónica mejora la calibración y degrada la
decisión**. El mecanismo es preciso y medible:

1. La señal cruda del ensemble **no es monótona** respecto de la frecuencia observada.
2. PAV, que exige monotonía, responde fusionando la región invertida en **un bloque enorme**
   (`[0,3500 · 0,7177]`, 1685 casos en TRAIN).
3. Ese bloque **colapsa 200 valores crudos distintos** en la constante `0,2718`.
4. Al colapsar, **destruye el orden interno** de la región: 43 742 pares que estaban
   correctamente ordenados pasan a estar empatados.
5. Resultado: el AUC cae 0,0766 y la Balanced Accuracy 0,0866, mientras el ECE mejora de
   0,2382 a 0,0281.

**Calibrar bien no es decidir bien.** Son propiedades distintas, y en este caso están en
tensión directa. La versión anterior de R08 no podía verlo porque decidía con la señal cruda.

### 32.2 Qué condiciones harían falta para alcanzar el 75 %

Con la cadena corregida, el 75 % **no se alcanza en ninguna configuración probada**. Para
acercarse haría falta, como mínimo:

- **Reducir el colapso de bloques** (calibración por segmentos, suavizado isotónico), para
  que la señal de decisión conserve resolución.
- **Mejorar la monotonía de la señal cruda**, rediseñando los jueces para que su orden
  coincida con la frecuencia observada.
- Mantener: referencia independiente, partición por grupos, pesos estimados fuera del TEST.

Ninguna de estas condiciones se ha implementado. Se declaran como **trabajo futuro**, no como
resultados.

## 33. Conclusión

| Dimensión | Conclusión |
|---|---|
| **Cadena probabilística declarada vs. ejecutada** | **COINCIDEN.** El defecto `p_decision ≠ p_calibrada` está corregido y protegido por 6 pruebas de regresión. |
| **Factibilidad técnica en condiciones sintéticas** | **PARCIAL.** La arquitectura integrada opera de extremo a extremo, pero **no alcanza el 75 %** en ningún escenario con la cadena declarada. |
| **Rendimiento experimental sobre datos generados** | BA 0,7030 · Macro-F1 0,7031 · AUC 0,7174 en TEST (escenario A). Cae a 0,6368 y 0,5776 en los escenarios realista y adversarial. |
| **Calibración** | **FUNCIONA.** El ECE alcanza su meta (0,0281 ≤ 0,05). Brier y Log Loss no la alcanzan. |
| **Relación calibración ↔ decisión** | **EN CONFLICTO.** La calibración mejora el ECE y degrada el AUC (−0,0766) y la BA (−0,0866). |
| **Gobernanza** | **INOPERANTE.** La banda continua no interseca la señal discreta: 0 % de escalamiento por construcción, declarado. |
| **Calidad de la simulación** | Supuestos declarados, verificables y reproducibles (18/18 campos idénticos en 3 corridas). La independencia del oráculo está demostrada por prueba ejecutable. |
| **Limitación de transferencia al mundo real** | **ALTA.** No se demuestra generalización al dominio institucional. |
| **Necesidad futura de evaluación humana real** | **IMPRESCINDIBLE.** Los roles simulados no sustituyen a evaluadores humanos. `R07-HV1` sigue sin ejecutarse. |
| **Necesidad de validación institucional formal** | **PENDIENTE.** Requiere autorización, datos autorizados y revisión por pares. |

**El algoritmo NO ha sido aprobado, validado ni institucionalizado.** R08 demuestra que la
arquitectura **puede** operar de extremo a extremo en un mundo cuyas reglas se conocen, y
que **la calibración isotónica, tal como está configurada, no mejora la decisión**. Esa es
una afirmación sobre el diseño, no sobre la Universidad.

## 34. Próximos experimentos

1. **Ejecutar `R07-HV1`** con evaluadores humanos autorizados: es la única vía de obtener
   `Y_REFERENCIA_HUMANA_REAL`.
2. **Reducir el colapso de bloques del calibrador.** Evaluar calibración por segmentos
   (nivel, periodo) o suavizado isotónico, y medir el efecto sobre la resolución de la señal
   de decisión. **Es el paso de mayor impacto**: ataca directamente la causa de la caída.
3. **Rediseñar la gobernanza para salidas discretas.** La banda de indiferencia debería
   expresarse como «las N clases calibradas más próximas al umbral», no como un intervalo
   continuo que puede no intersecar la señal.
4. **Rediseñar los jueces para mejorar la monotonía de la señal.** La inversión de frecuencia
   entre los tramos `[0,55 · 0,65)` y `[0,65 · 0,72)` es la causa última de todo el problema.
5. **Publicar una medida de monotonía** junto al AUC de la señal cruda, para que su
   sobreestimación de la utilidad de decisión sea visible.
6. **Rediseñar J3 y J5.** J3 no aporta y J5 perjudica; sus especialidades deben revisarse
   antes de mantener cinco jueces.
7. **Corregir la ponderación** para penalizar la contribución marginal negativa, no solo
   premiar el AUC individual.
8. **Cerrar la fuga por docente** con una partición que bloquee simultáneamente asignatura
   y docente.
9. **Probar la arquitectura con datos institucionales autorizados** para medir la brecha
   entre factibilidad sintética y utilidad real.

---

## Anexo A — Declaraciones prohibidas NO emitidas

```
VALIDACION_HUMANA_REAL
VALIDACION_INSTITUCIONAL_REAL
INSTITUCIONALIZADO_VERIFICADO
GENERALIZACION_EMPIRICA_ENTRE_DOMINIOS
SUPERIORIDAD_DE_UN_FLUJO
R08_VALIDADO
```

## Anexo B — Entregables

| Artefacto | Ubicación |
|---|---|
| JSON canónico | `07_EXPORTACIONES/RESULTADOS_EXPERIMENTALES_SINTETICOS_R08.json` |
| Excel de trazabilidad (**17 hojas**) | `07_EXPORTACIONES/TRAZABILIDAD_R08_SINTETICO.xlsx` |
| Manifiesto con hashes | `07_EXPORTACIONES/MANIFIESTO_UNIDADES_R08.json` |
| 25 figuras | `06_GRAFICAS/` |
| 9 datasets (Parquet + CSV) | `03_DATASETS/` |
| Muestra de 30 unidades | `03_DATASETS/MUESTRA_30_UNIDADES_R08.csv` |
| Auditoría previa de R07 | `00_AUDITORIA_PREVIA/AUDITORIA_PREVIA_R07_PARA_R08.md` |
| Auditoría adversarial | `09_AUDITORIA/AUDITORIA_ADVERSARIAL_R08.md` |
| **Corrección de la cadena probabilística** | `09_AUDITORIA/CORRECCION_CADENA_PROBABILISTICA_R08.md` |
| Propuesta OpenSpec | `openspec/changes/sprint-05-r08-discernimiento-sintetico/` |

## Anexo C — Trazabilidad de verificación

| Verificación | Comando | Resultado |
|---|---|---|
| Pruebas del núcleo | `python -m pytest tests/r08 -q` | **74 passed** |
| Pruebas de la cadena (regresión) | `python -m pytest tests/r08 -q -k CadenaProbabilistica` | **6 passed** |
| Detección del defecto (reintroducido a propósito) | — | **3 failed, 2 passed** |
| Reproducción completa | `python scripts/generar_entregables_r08.py --unidades 2000 --replicas 1000` | 3 escenarios, **92,9 s**, 25 figuras, **17 hojas**, 44 artefactos |
| Determinismo entre procesos | 3 corridas con parámetros idénticos | **18/18 campos idénticos** |
| Validación OpenSpec | `openspec validate sprint-05-r08-discernimiento-sintetico` | **is valid** (exit 0) |
| Integridad de R07 | `Get-FileHash -Algorithm SHA256` sobre 8 artefactos | Sin cambios |
