# EVOLUCIÓN DE SKILLS — R08

**Ronda:** `R08` · **Sprint:** `SPRINT_05_R08_DISCERNIMIENTO_SINTETICO`
**Versión:** `R08-SKILLS-1.0.0` · **Fecha:** 2026-12-11
**Idioma:** español de Colombia (es-CO)

> **Regla de gobierno.** Ninguna skill se autopromueve a versión canónica. Los cambios
> críticos permanecen en estado `PROPUESTA` o `EN_PRUEBAS` hasta superar sus pruebas y
> contar con aprobación del investigador (HITL). Una mejora no se acepta por generar
> resultados favorables.

---

## 1. Skills revisadas

Se revisaron las skills del workspace relacionadas con el alcance de R08:

| Skill | Relevancia para R08 | Decisión |
|---|---|---|
| `discernimiento-institucional-recursivo` | Núcleo metodológico directo | **ACTUALIZAR** |
| `openspec` y sus derivadas | Flujo de propuesta y validación | Sin cambios |
| Otras skills del perfil global | Sin relación con el alcance | No se tocan |

**No se creó ninguna skill nueva.** La skill existente
`discernimiento-institucional-recursivo` cubre el alcance completo de R08 y se actualiza en
lugar de duplicarla.

---

## 2. Skill actualizada: `discernimiento-institucional-recursivo`

### 2.1 Ficha de versionamiento

| Campo | Valor |
|---|---|
| **Identificador** | `discernimiento-institucional-recursivo` |
| **Nombre** | Discernimiento institucional recursivo |
| **Ubicación** | `.agents/skills/discernimiento-institucional-recursivo/` |
| **Versión anterior** | `1.0.0` (implícita, sin versionado explícito) |
| **Versión propuesta** | `1.1.0` |
| **Propósito** | Metodología científica reutilizable para diseñar, evaluar y mejorar recursivamente el ADI |
| **Estado** | **`PROPUESTA`** |
| **Fecha** | 2026-12-11 |
| **Aprobación HITL** | **PENDIENTE** |

### 2.2 Alcance

Sin cambios: workspace V9, perfil académico como caso de estudio, núcleo general
independiente del dominio.

### 2.3 Dependencias

Sin dependencias nuevas. R08 no introduce bibliotecas externas obligatorias: la
implementación usa `numpy`, `pandas`, `scikit-learn` y `matplotlib`, ya presentes.

### 2.4 Entradas

| Entrada | Cambio |
|---|---|
| Fuentes institucionales autorizadas | Se añade: **mundo sintético declarado** como fuente válida |
| Estados latentes del mundo | **Nueva** entrada admitida para el oráculo |

### 2.5 Salidas

| Salida | Cambio |
|---|---|
| Referencia etiquetada `Y_*` | Se añade la variante `Y_REFERENCIA_SINTETICA` con estados latentes |
| Vector de réplicas bootstrap | **Nueva** salida obligatoria |
| Artefacto CORP versionado | **Nueva** salida obligatoria |
| Acta del conjunto ciego | Se mantiene obligatoria |

### 2.6 Restricciones (nuevas)

1. **La etiqueta sintética debe provenir de estados latentes**, no de los registros
   observables que los jueces leen.
2. **La firma del oráculo no admite predicciones**, y su limpieza se verifica por prueba.
3. **La variación de los jueces se construye por diseño**, no se espera a que emerja.
4. **El vector completo de réplicas bootstrap se conserva**, no solo los límites.
5. **CORP debe existir como procedimiento versionado** con línea base constante.
6. **Una categoría no binarizable lanza error si se le asigna valor binario.**
7. **El bootstrap agrupado debe declarar si el agrupamiento es efectivo o nominal.**
8. **Una métrica no calculable se declara; nunca se publica como cero.**

### 2.7 Instrucciones incorporadas

Se añaden al procedimiento obligatorio:

| # | Instrucción nueva |
|---|---|
| A | Si se usa un mundo sintético, **declarar los supuestos generadores** y versionarlos |
| B | Separar **estados latentes** de **registros observables**; la etiqueta se calcula desde los primeros |
| C | Verificar la independencia del oráculo **forzando los flujos a constante** y contando unidades alteradas |
| D | Medir la **contribución marginal** de cada juez por ablación, no solo su AUC individual |
| E | Informar los jueces que **no aportan señal** en lugar de asignarles peso artificial |
| F | Conservar el **vector de réplicas** del bootstrap |
| G | Publicar el **ancho del intervalo** de filas y de grupos para demostrar si el agrupamiento es efectivo |
| H | Seleccionar el **umbral de decisión solo en desarrollo** y declararlo como decisión de diseño |
| I | Verificar que la **ausencia permanece ausente** y que las abstenciones no se calibran |
| J | Reconciliar automáticamente **informe ↔ JSON** |

### 2.8 Casos de prueba

Se incorporan las 66 pruebas de `tests/r08/test_nucleo_r08.py` como casos de aceptación,
más las 18 pruebas de regresión de §4.

### 2.9 Lecciones incorporadas

Las 18 lecciones obligatorias del prompt maestro quedan **medidas**, no solo declaradas:

| # | Lección | Evidencia en R08 |
|---|---|---|
| 1 | Una métrica alta no compensa una referencia circular | AUC 0,8059 con independencia demostrada, frente al 1,0 tautológico de R07 |
| 2 | Debe existir un oráculo independiente | Forzar flujos altera **0** unidades |
| 3 | La unidad analítica no equivale a una fila | 62.297 filas → 4.000 unidades |
| 4 | Los datos repetidos deben agruparse correctamente | 887 exactos + 895 semánticos contados, 0 eliminados |
| 5 | Un conteo de docentes no identifica docentes | 458 unidades con multivaluados como relación |
| 6 | Debe conservarse la procedencia | `procedencia`, `fuente`, `hash_registro` por registro |
| 7 | Las evidencias posteriores no pueden ser features previas | Guarda temporal **PASA**; `inscritos` excluida |
| 8 | Ausencia de evidencia no significa incumplimiento | 15.341 campos ausentes conservados como `None` |
| 9 | PAV calibra probabilidades, no garantiza mejorar AUC | Brier −0,1051 · ECE −0,1552 · **AUC −0,0013** |
| 10 | CORP exige su procedimiento correspondiente | `R08-CORP-1.0.0` con versión, partición y línea base |
| 11 | Bootstrap debe respetar agrupamientos | 584 grupos / 180 poblados; comparación **concluyente** |
| 12 | TEST se utiliza una sola vez por versión | Acta del ciego con `RuntimeError` al segundo consumo |
| 13 | Los jueces deben aportar información diferenciada | `TODOS_LOS_JUECES_VARIAN`; **pero J3 y J5 no aportan señal útil** |
| 14 | La ponderación debe aprenderse fuera del TEST | Pesos y umbral estimados solo en desarrollo |
| 15 | La simulación humana no es validación humana real | `es_evaluacion_humana_real = false` estructural |
| 16 | El consentimiento simulado no es consentimiento real | `CONSENTIMIENTOS_SIMULADOS_R08.json` |
| 17 | Las skills no se autoaprueban por resultados favorables | Estado `PROPUESTA`, aprobación HITL pendiente |
| 18 | Los resultados sintéticos no se generalizan al dominio | Declarado en informe, JSON, Excel y manifiestos |

**Nota honesta sobre la lección 13:** R08 corrige el defecto **formal** (jueces constantes)
pero **no demuestra** que cinco jueces aporten más que tres. La lección se refuerza con un
matiz: *variar no es aportar.*

### 2.10 Cambios respecto a la versión anterior

| Área | Antes | Ahora |
|---|---|---|
| Referencia | Podía ser una rúbrica determinista sobre las evidencias | **Estados latentes** con independencia verificada |
| Bootstrap | Documentado como agrupado | Agrupado **con verificación de agrupamiento efectivo** |
| Jueces | Se pedía variación | Se pide variación **y contribución marginal medida** |
| CORP | Mencionado | **Procedimiento versionado obligatorio** |
| Umbral | No especificado | **Selección en desarrollo obligatoria y declarada** |
| Reconciliación | Manual | **Automática** |

### 2.11 Evidencia de mejora

| Indicador | R07 | R08 |
|---|---:|---:|
| Independencia del oráculo | Circular (97,94 % reproducible) | **0 unidades alteradas al forzar flujos** |
| Jueces con `valores_distintos = 1` | 2 de 5 | **0 de 5** |
| Correlación máxima entre jueces | 1,00 (J4·J5) | 0,23 |
| Grupos de bootstrap poblados | 6 de 73 | **180 de 584** |
| Vector de réplicas publicado | No | **Sí (1.000)** |
| Artefacto CORP | No | **Sí, versionado** |
| Reconciliación informe↔JSON | Manual, con discrepancias | **Automática, 100 %** |

### 2.12 Riesgos de regresión

| # | Riesgo | Mitigación |
|---|---|---|
| 1 | Usar un mundo sintético cuya etiqueta sí derive de los observables | Prueba de independencia obligatoria (`test_no_hay_referencia_circular`) |
| 2 | Declarar bootstrap agrupado sin agrupamiento real | Publicar grupos poblados y comparación de anchos |
| 3 | Asignar peso alto a un juez sin aporte | Publicar contribución marginal y ablación |
| 4 | Presentar PAV como mejora de AUC | Texto obligatorio en el artefacto + verificación |
| 5 | Confundir simulación con validación | `ValueError` estructural en los constructores |
| 6 | Aceptar un umbral elegido con TEST | El umbral se selecciona en desarrollo por firma |
| 7 | Dependencia entre periodos no declarada | La partición usa `periodo::asignatura` |

---

## 3. Lecciones nuevas propuestas para el catálogo

Se proponen **8 lecciones nuevas** derivadas de R08, para incorporar a
`LECCIONES_ACUMULADAS.json`:

| ID propuesto | Título | Evidencia |
|---|---|---|
| `L-R08-01` | Variar no es aportar: un juez puede variar y no aportar señal | J3: 46 valores distintos, contribución marginal **0,0000** |
| `L-R08-02` | Un juez puede perjudicar al conjunto | J5: AUC individual 0,7595, contribución marginal **−0,0116**, peso 0,419 |
| `L-R08-03` | Una combinación convexa comprime las probabilidades y rompe el umbral 0,5 | BA 0,5035 con umbral 0,5 frente a 0,7919 con umbral seleccionado |
| `L-R08-04` | Un umbral de decisión es una decisión de diseño y debe declararse | Umbral 0,7142 elegido en TRAIN, no en TEST |
| `L-R08-05` | Un bootstrap agrupado sin grupos poblados no demuestra nada | R07: 73 grupos / 6 poblados → comparación no concluyente |
| `L-R08-06` | Buena calibración no compensa mala discriminación | Escenario C: ECE 0,1056 (el mejor) con AUC 0,5614 (el peor) |
| `L-R08-07` | La calibración no debe inventar probabilidades para abstenciones | PAV conserva `None`; no calibra valores ausentes |
| `L-R08-08` | Un calibrador con predicciones empatadas debe fusionar por igualdad | PAV detectaba 20 bloques en vez de 1; corregido y cubierto por prueba |

---

## 4. Pruebas de regresión de skills

Se implementan **18 pruebas de regresión** que reproducen un defecto conocido y **fallan si
el defecto reaparece**. Ubicación: `tests/r08/test_nucleo_r08.py`, clase `TestAdversarial` y
afines.

| # | Defecto reproducido | Prueba | Estado |
|---|---|---|---|
| 1 | Referencia circular | `test_no_hay_referencia_circular` | **PASA** |
| 2 | Etiqueta derivada de un juez | `test_etiqueta_no_depende_de_los_flujos` | **PASA** |
| 3 | Estado latente contaminado con predicción | `test_estado_latente_contaminado_es_rechazado` | **PASA** |
| 4 | Fuga temporal | `test_guarda_detecta_el_defecto_si_se_reintroduce` | **PASA** |
| 5 | `inscritos` entrando como predictor | `test_inscritos_esta_marcada_posterior` | **PASA** |
| 6 | Indeterminado convertido en negativo | `test_indeterminado_nunca_es_negativo` | **PASA** |
| 7 | Juez constante | `test_jueces_no_comparten_especialidad` | **PASA** |
| 8 | PAV mal ajustado (con TEST) | `test_pav_rechaza_ajuste_con_test` | **PASA** |
| 9 | PAV presentado como mejora de AUC | `test_pav_no_se_presenta_como_mejora_de_auc` | **PASA** |
| 10 | CORP mal etiquetado | `test_corp_no_es_curva_generica` | **PASA** |
| 11 | Bootstrap por filas cuando corresponde agrupar | `test_bootstrap_de_filas_se_declara_incorrecto` | **PASA** |
| 12 | Agrupación incorrecta | `test_remuestrea_grupos_completos` | **PASA** |
| 13 | Etiquetas alteradas | `test_auc_no_calculable_con_una_clase` | **PASA** |
| 14 | TEST reutilizado para selección | `test_acta_falla_al_segundo_consumo` | **PASA** |
| 15 | Ausencia de evidencia tratada como negativa | `test_ausencia_no_se_convierte_en_cero` | **PASA** |
| 16 | Datos posteriores usados como previos | `test_ningun_consumidor_lee_posterior` | **PASA** |
| 17 | Consentimiento simulado presentado como real | `test_ningun_rol_es_humano_real` | **PASA** |
| 18 | Métrica no calculable publicada como cero | `test_evaluar_completo_no_publica_cero_si_no_calculable` | **PASA** |
| 19 | Calibrador degenerado no declarado | `test_pav_detecta_degeneracion` | **PASA** |
| 20 | Pseudónimos inestables / datos personales | `test_identificadores_docentes_sinteticos` | **PASA** |

**La mejora demuestra que evita errores anteriores:** cada prueba reproduce un defecto real
medido en R01–R07 y verifica que R08 no lo comete.

---

## 5. Estado de aprobación

| Elemento | Estado |
|---|---|
| Versión `1.1.0` de la skill | **`PROPUESTA`** |
| Pruebas funcionales | **66 en verde** |
| Pruebas de regresión | **20 implementadas, todas PASA** |
| Aprobación del investigador (HITL) | **PENDIENTE** |
| Promoción a versión canónica | **NO REALIZADA** |
| Lecciones nuevas incorporadas al catálogo | **PROPUESTAS**, no aplicadas automáticamente |

**Ninguna skill fue autopromovida.** El archivo `LECCIONES_ACUMULADAS.json` no fue
modificado por R08: las 8 lecciones nuevas quedan **propuestas** a la espera de aprobación.
