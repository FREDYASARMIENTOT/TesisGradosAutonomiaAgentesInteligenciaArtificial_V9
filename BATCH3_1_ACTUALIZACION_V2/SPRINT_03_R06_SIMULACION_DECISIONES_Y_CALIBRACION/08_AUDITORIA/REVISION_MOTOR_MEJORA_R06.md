# REVISIÓN DEL MOTOR DE MEJORA R06 — INFORME DE PRUEBAS Y AUDITORÍA

**Sprint:** SPRINT_03 R06 — Simulación de decisiones y calibración
**Repositorio:** `D:\Proyectos\TesisGradosAutonomiaAgentesInteligenciaArtificial_V9`
**Plataforma:** `PLATAFORMA_VALIDACION_EXPERIMENTAL_TESIS`
**Rol del agente:** PROBADOR (task-1 del tablero compartido)
**Intérprete:** Python 3.14.0 · numpy 2.4.2 · pytest 9.0.3
**Comando:** `python -m pytest tests/r06 -q` desde `PLATAFORMA_VALIDACION_EXPERIMENTAL_TESIS`

---

## 1. Archivos entregados

| Archivo | Contenido |
|---|---|
| `PLATAFORMA_VALIDACION_EXPERIMENTAL_TESIS/tests/r06/__init__.py` | Paquete de pruebas de R06 |
| `PLATAFORMA_VALIDACION_EXPERIMENTAL_TESIS/tests/r06/test_r06_simulacion.py` | 25 pruebas del simulador, adjudicación y referencia simulada |
| `PLATAFORMA_VALIDACION_EXPERIMENTAL_TESIS/tests/r06/test_r06_estadistica.py` | 36 pruebas (39 casos) de calibración PAV, regularización y bootstrap |
| `.../SPRINT_03_R06_.../08_AUDITORIA/REVISION_MOTOR_MEJORA_R06.md` | Este informe |

No se modificó ningún archivo de código bajo prueba. Todos los defectos se reportan
sin corregir, conforme al write scope de task-1.

---

## 2. Resultado de la ejecución

```
$ python -m pytest tests/r06 -q
................................................................         [100%]
64 passed in 14.39s
```

| Métrica | Valor |
|---|---|
| Pruebas que pasan | **64** |
| Pruebas que fallan | **0** |
| Pruebas omitidas (`skip`) | **0** |
| Pruebas marcadas `xfail` | **0** |
| Funciones de prueba | 61 (25 simulación + 36 estadística) |
| Casos recogidos por pytest | 64 (61 + 3 casos por `parametrize`) |
| Aserciones ejecutadas | **581** (241 simulación + 340 estadística) |

Reproducibilidad verificada: tres corridas consecutivas dan idéntico resultado.
Se verificó además con análisis AST que **no hay funciones de prueba duplicadas**
(un duplicado habría dejado una prueba muerta sin ejecutarse).

**Suite completa del repositorio** (ejecución definitiva, posterior a todos los cambios):

```
$ python -m pytest tests -q
997 passed in 2123.54s (0:35:23)
```

El paquete `tests/r06` se integra sin romper la colección (973 pruebas recogidas antes de
las últimas adiciones) y no introduce ningún fallo en el resto de la suite.

### Nota sobre el `xfail` retirado

`test_trazabilidad_completa_de_cada_decision` estuvo marcada `xfail(strict=True)`
mientras existía el defecto **R06-D01**. El agente principal corrigió el código y la
marca estricta produjo el `XPASS` esperado, lo que obligó a retirarla de forma
explícita. La aserción correcta nunca se relajó en ningún momento. La prueba conserva
la nota de regresión.

---

## 3. Cobertura de los requisitos de la tarea

### 3.1 `test_r06_simulacion.py` (25 pruebas)

| # | Requisito | Prueba | Estado |
|---|---|---|---|
| 1 | Reproducibilidad byte a byte | `test_misma_semilla_mismas_entradas_produce_resultado_identico` | PASA |
| 1b | Independencia del orden de recorrido | `test_el_orden_de_recorrido_no_altera_el_resultado` | PASA |
| 2 | Semillas distintas => resultados distintos | `test_semillas_distintas_producen_resultados_distintos` | PASA |
| 3 | Trazabilidad completa | `test_trazabilidad_completa_de_cada_decision` | PASA (R06-D01 corregido) |
| 3b | El validador detecta de verdad | `test_una_decision_sin_evidencias_es_detectada_como_defecto` | PASA |
| 4 | No circularidad | `test_verificar_no_circularidad_pasa` | PASA |
| 4b | `construir_referencia` sin parámetro de predicción | `test_construir_referencia_no_acepta_predicciones_de_jueces` | PASA |
| 4c | Los jueces no reciben la referencia | `test_los_jueces_no_reciben_la_referencia_en_su_firma` | PASA |
| 5 | Los cuatro roles no deciden lo mismo | `test_los_cuatro_roles_no_deciden_lo_mismo` | PASA |
| 5b | Cada rol aplica sus propias reglas | `test_los_roles_consultan_reglas_distintas` | PASA |
| 6 | Desacuerdos moderados | `test_desacuerdos_moderados_ni_cero_ni_uno` | PASA |
| 7 | Participación: 4 decisiones, una por rol | `test_participacion_exactamente_cuatro_decisiones_una_por_rol` | PASA |
| 8 | Ponderación válida y suma 1.0 | `test_ponderacion_de_roles_valida_y_normalizada` | PASA |
| 9 | Particiones 60/20/20 => 144/48/48 | `test_particiones_60_20_20_sobre_240_unidades` | PASA |
| 9b | Sin fuga entre particiones | `test_ninguna_unidad_esta_en_dos_particiones` | PASA |
| 10 | TEST reservado | `test_test_reservado_cuando_solo_se_ajusta_con_train` | PASA |
| 11 | Etapas: toda categoría mapea, inventada lanza | `test_cada_categoria_de_decision_mapea_a_una_etapa` | PASA |
| 11b | Etapa = derivada de la decisión final | `test_etapas_registradas_coinciden_con_la_decision_final` | PASA |
| 11c | Adjudicación deriva la decisión final | `test_adjudicacion_deriva_la_decision_final_de_la_trayectoria` | PASA |
| 11d | Desacuerdo: dirección vs categoría | `test_detectar_desacuerdos_distingue_direccion_de_categoria` | PASA |
| 12 | Disciplina temporal: técnicos no ven POSTERIOR | `test_disciplina_temporal_los_tecnicos_no_ven_la_evidencia_posterior` | PASA |
| 12b | El registro no declara lo no disponible | `test_los_tecnicos_no_declaran_evidencia_posterior_como_consultada` | PASA |
| 12c | Invariancia ante la evidencia POSTERIOR | `test_disciplina_temporal_los_tecnicos_no_declaran_inscritos` | PASA |
| 13 | Ausente != negativo | `test_inscritos_ausentes_se_clasifican_ausente_y_no_como_cero` | PASA (con nota R06-D08) |
| 13b | Naturaleza simulada en todo artefacto | `test_la_referencia_simulada_se_declara_como_tal_en_todo_artefacto` | PASA |

### 3.2 `test_r06_estadistica.py` (36 funciones, 39 casos)

Cubre los 11 requisitos originales más las **cuatro pruebas nuevas** solicitadas tras
las correcciones metodológicas:

| Requisito nuevo | Prueba | Estado |
|---|---|---|
| La escalera PAV nunca emite 0 ni 1 (Laplace) | `test_la_escalera_pav_nunca_emite_cero_ni_uno` | PASA |
| La regularización fusiona bloques con n < n_min sin perder datos | `test_la_regularizacion_fusiona_bloques_pequenos_sin_perder_datos` | PASA |
| `n_min_bloque` se selecciona sin usar TEST | `test_n_min_bloque_se_selecciona_sin_usar_test` | PASA |
| PAV no cambia el AUC (transformación monótona) | `test_pav_no_cambia_el_auc_es_una_transformacion_monotona` | PASA |
| La fuente no se modifica (hash antes/después) | `test_la_fuente_de_oferta_no_se_modifica` | PASA |
| Coherencia del esquema publicado (`series_por_unidad`, `matriz_confusion`) | `test_los_artefactos_publicados_son_coherentes_con_el_resultado` | PASA |
| Colapso del calibrador con `n_min_bloque` alto (R06-D09) | `test_un_n_min_bloque_alto_puede_colapsar_el_calibrador` | PASA |

Los 11 requisitos originales (monotonía, ajuste sólo con TRAIN, Brier/ECE/Log Loss paso
a paso, AUC no aplicable, bootstrap agrupado y pareado, línea base constante,
degeneración, métricas recalculadas) siguen cubiertos y pasando.

**Cobertura del esquema nuevo verificado contra el artefacto real**
`03_RESULTADOS/RESULTADOS_PAV_R06.json`:

- `por_juez.<juez>.series_por_unidad.{train,validation,test}.{unidades,p_inicial,p_calibrada,y_ref}`
  — longitudes coherentes, sin unidades duplicadas, `y_ref` binario, `p_calibrada`
  estrictamente en (0, 1). Se verificó que **`train` no publica `p_calibrada`**, lo cual
  es correcto: calibrar sobre el propio conjunto de ajuste no es una medida fuera de
  muestra.
- `por_juez.<juez>.matriz_confusion.{antes,despues}` — la matriz cubre exactamente los
  casos de TEST y sus métricas (`accuracy`, `precision`, `recall`) se recalculan a mano.
- `por_juez.<juez>.seleccion_n_min_bloque.{candidatos_evaluados,n_min_bloque_elegido}`
- `por_juez.<juez>.regularizacion_bloques.acotacion_laplace`
- `por_juez.<juez>.comparacion_pav_puro_vs_regularizado`

---

## 4. Defectos encontrados en código de otros (NO corregidos)

### R06-D01 · GRAVE · `engines/simulation/roles.py` — **CORREGIDO por el agente principal**

La rama `else` de `decidir_secretaria` (créditos ausentes o no positivos) no añadía
ninguna regla, de modo que 40 de 240 unidades producían una decisión con
`reglas_aplicadas = ()` y `validar_trazabilidad()` devolvía `NO_CUMPLE`.
Reverificado tras la corrección: `veredicto = PASA`, `decisiones_sin_reglas = 0`.

### R06-D02 · LEVE · `engines/simulation/roles.py` — PERSISTE

Las listas declaradas `consultadas` de `decidir_secretaria` y `decidir_registro`
mencionan `"inscritos"`, evidencia POSTERIOR que `ContextoUnidad.disponibles_para`
excluye de su contexto porque el rol no podía verla al construir la oferta.

Alcance verificado (una versión previa de este informe exageró el defecto):

- Las tres ramas de `decidir_registro` (`SIM-RC-002`, `SIM-RC-003`, `SIM-RC-004`) **sí son
  alcanzables** según el nivel; comprobado con un contexto POSGRADO explícito que emite
  `SIM-RC-003`. **No hay código muerto.**
- El campo `SalidaRol.evidencias` es **código muerto**: `simulador.py` registra
  `sorted(ev_*)` (el contexto real) y lo ignora. El registro efectivo es correcto.
- Impacto real: sólo legibilidad y riesgo de auditoría. No altera decisiones ni
  artefactos publicados.

### R06-D03 · MEDIA · `engines/simulation/simulador.py:396` — PERSISTE

**`tasa_desacuerdo` no es una tasa: supera 1,0.** El divisor es `unidades * 3` pero
`PARES_DESACUERDO` (`adjudicacion.py:141-146`) declara **cuatro** pares.

Evidencia (240 unidades, semilla 20260101):

```
n_desacuerdos_totales = 807   unidades_simuladas = 240   n_pares = 4
tasa publicada (divisor 3) = 1.1208     <- > 1,0
tasa correcta  (divisor 4) = 0.8406
```

Un valor publicado como "tasa" que excede 1,0 es una afirmación falsa.

### R06-D04 · MEDIA · `app/services/r06_calibracion.py:102-125` — PERSISTE

**`frecuencia_observada` de los bloques isotónicos mezcla TRAIN y TEST.**
`nivel_isotónico` proviene de la escalera ajustada con TRAIN, mientras que
`frecuencia_observada` se calcula sobre las etiquetas de la partición de evaluación
(llamada en `:940` con `p_ev, y_ev`). La fila publicada no corresponde a ningún
estimando válido.

Evidencia decisiva (400 observaciones, `beta(2,2)`, etiquetas de evaluación
**invertidas** a propósito). Si la tabla describiera bloques isotónicos reales, la
frecuencia observada sería no decreciente con el nivel: un bloque de nivel bajo no puede
tener frecuencia observada mayor que uno de nivel alto.

```
bloque   nivel      n      frec_obs
0        0.0000     17     0.8824     <- nivel 0 con frecuencia 0.88
1        0.0800     24     0.9167
...
9        0.5000     31     0.4516
...
14       0.7333     39     0.1282
17       1.0000      4     0.0000     <- nivel 1 con frecuencia 0.00

¿frecuencia monótona creciente con el nivel?  False
bloques con nivel bajo y frecuencia alta:     8 de 18
```

La inversión sólo es posible si `nivel_isotónico` proviene de la escalera ajustada con
TRAIN y `frecuencia_observada` de las etiquetas de la partición de evaluación. En el flujo
real de R06 se confirmó además que la media ponderada de las frecuencias publicadas
reproduce exactamente la prevalencia de TEST (no la de TRAIN). La prueba
`test_los_bloques_isotonicos_declaran_su_origen_de_datos` fija esta evidencia.

### R06-D05 · LEVE · `app/services/r06_calibracion.py:50-56` — PERSISTE

**La advertencia `ADVERTENCIA_CALIBRACION_VS_DISCRIMINACION` es inexacta.** Afirma que
PAV puede reducir Brier y ECE "sin poder mejorar —y sin poder mejorar— el AUC". PAV es
monótona y no invierte el orden, pero **crea empates**, y el AUC de Mann-Whitney los
puntúa a 0,5, de modo que el valor puede subir o bajar.

Evidencia (semilla 7, n = 300):

```
auc antes   : 0.7513664967158146
auc despues : 0.7519176886684121     <- AUMENTÓ
valores distintos: 300 -> 256 (44 empates creados)
transformación no decreciente: True   <- sigue siendo monótona
```

La formulación correcta es que PAV **preserva el orden**, no que no pueda mover el AUC.
La prueba `test_pav_no_cambia_el_auc_es_una_transformacion_monotona` fija la propiedad
que sí se cumple.

### R06-D06 · LEVE · parámetros y expresiones sin efecto — PERSISTE

| Ubicación | Defecto |
|---|---|
| `app/services/r06_calibracion.py` (`ajustar_y_evaluar_pav`) | `particion_eval` se recibe y **nunca se usa**: `"TEST"` y `"VALIDATION"` devuelven diccionarios idénticos |
| `engines/simulation/particiones.py:397` | `contextos_por_unidad` se recibe y nunca se usa; pasarle `{"ignorado": 1}` sigue dando `PASA` |
| `app/services/r06_bootstrap.py:156` | `tamano_minimo_clase` sólo actúa en el camino no pareado; en `bootstrap_comparacion_antes_despues` no hay guarda de aplicabilidad (probado: `tmc=1`, `5` y `20` dan resultados idénticos) |
| `engines/simulation/particiones.py:210` | `c < universo_por_estrato[k] + 1` es redundante |
| `app/services/r06_calibracion.py:168` | `bloques_insuficientes` es idéntico a `constante`; el motivo se duplica |
| `engines/simulation/jueces.py:144` | El docstring dice "umbral 0,5 con banda de indiferencia"; el código usa 0,35 / 0,65 |

### R06-D08 · MEDIA · `engines/simulation/jueces.py:604-624` — REGRESIÓN del rediseño

**La ausencia declarada de evidencia SUBE la probabilidad de J5 por encima del uso
observado.** `_media_disponible` excluye los componentes ausentes y **renormaliza**.
Sin `ocupacion` ni `volumen` (ambos derivados de `inscritos`), sólo quedan
`sin_contradiccion_abierta` (1,0) y `capacidad_declarada` (1,0): la señal vale 1,0 y se
acota al techo 0,93.

Evidencia con el conjunto completo de evidencias del adaptador:

```
AUSENTE   reglas=('J5-R02',)  p=0.93
CERO      reglas=('J5-R03','J5-R05')  p=0.2695
POSITIVO  reglas=('J5-R01','J5-R05')  p=0.837
```

La distinción conceptual se conserva en las **reglas** y en la **justificación**, que es
lo que verifica `test_inscritos_ausentes_se_clasifican_ausente_y_no_como_cero`. Pero en la
**probabilidad** la ausencia queda por encima del uso observado, lo que invierte la
intención declarada ("la ausencia de uso no equivale a falta de calidad; se acota el
suelo"). La causa es que la renormalización premia tener menos evidencia: un juez con
menos componentes disponibles obtiene una señal más alta.

### R06-D09 · MEDIA · `app/services/r06_calibracion.py:598-638` — NUEVO

**Un `n_min_bloque` alto colapsa el calibrador y el motor no lo detecta.**
El bucle de fusión no tiene límite superior: fusiona hasta que todos los bloques superan
`n_min_bloque`, sin comprobar que la escalera resultante siga discriminando.

Evidencia (180 observaciones de ajuste, `beta(2,3)`, semilla 13):

```
n_min_bloque=30 -> bloques=2, rango de la escalera=0.2708
                   Brier     0.2188 -> 0.2503   (empeora)
                   Log Loss  0.6551 -> 0.6987   (empeora)
                   evaluar_degeneracion -> calibrador_degenerado=False, CALIBRABLE
```

`evaluar_degeneracion` sólo detecta el colapso a **un único** nivel, de modo que este
caso pasa como `CALIBRABLE`. El efecto se publica en
`comparacion_pav_puro_vs_regularizado`, así que un lector atento puede detectarlo, pero
el motor no lo marca. `seleccionar_n_min_bloque` mitiga el riesgo eligiendo el candidato
con menor Brier en VALIDATION, siempre que la rejilla de candidatos sea razonable.

### R06-D07 · OBSERVACIÓN · parámetros del simulador

En el universo de prueba, `decidir_coordinador` produce **siempre** `APROBAR`, de modo
que todo par de desacuerdo que lo incluya discrepa siempre que el otro rol no apruebe en
limpio. **No es un defecto de código**, pero conviene declararlo: parte del desacuerdo
observado es estructural. La prueba `test_desacuerdos_moderados_ni_cero_ni_uno` fija la
garantía que sí se cumple (ninguna unidad discrepa en todos los pares, existe acuerdo
total en algún par y el desacuerdo disminuye en el subconjunto homogéneo).

---

## 5. Verificaciones que resultaron correctas (falsos positivos descartados)

- **Particiones 60/20/20:** 240 unidades dan exactamente 144/48/48, con sello SHA-256
  reproducible e intersecciones vacías.
- **No fuga y TEST reservado:** `verificar_no_fuga` y `verificar_test_reservado` PASA;
  `ajustar_pav` y `ajustar_pav_regularizado` rechazan `particion_ajuste="TEST"`.
- **No circularidad:** `construir_referencia(decisiones)` tiene un único parámetro;
  `ejecutar_jueces(ctx)` sólo recibe el contexto; cada juez recibe sólo `ctx_ev`.
- **Disciplina temporal efectiva:** variar `inscritos` entre `None`, `0`, `1`, `17` y
  `250` no altera ninguna decisión de los roles técnicos.
- **Ausente != negativo en las reglas:** `J5-R02` (ausencia declarada), `J5-R03` (cero
  observado) y `J5-R01` (uso observado) son mutuamente excluyentes y verificados.
- **AUC no aplicable:** con una sola clase devuelve `aplicable=False` y `None`, nunca 0;
  igual para PR-AUC.
- **Log Loss:** el recorte evita el infinito; verificado con probabilidades exactamente
  0 y 1 y con las cuatro combinaciones de etiqueta contraria.
- **Acotación de Laplace:** la escalera regularizada no emite 0 ni 1, tampoco ante las
  entradas extremas 0.0 y 1.0; la monotonía se reimpone tras acotar.
- **`n_min_bloque` sin TEST:** la firma de `seleccionar_n_min_bloque` no admite ningún
  parámetro de TEST; el resultado declara `"VALIDATION (TEST no participa)"` y publica
  los 6 candidatos evaluados, no sólo el ganador.
- **PAV preserva el orden:** ninguna pareja de predicciones se invierte; el AUC se mueve
  ≤ 0,02 y sólo por los empates que la escalera introduce.
- **Fuente no modificada:** SHA-256, tamaño y fecha de modificación de
  `Oferta academica por 2026-1S.xlsx` idénticos antes y después de ejercitar el lector y
  el adaptador; el hash que declara el lector coincide con el del archivo.
- **Bootstrap agrupado:** el intervalo contiene el valor puntual en las 12 combinaciones
  probadas; `n_grupos` coincide con los grupos únicos en tamaños 1, 5, 20 y 60; con
  grupos de tamaño 1 coincide con el bootstrap por filas recalculado a mano (oráculo
  independiente) y con grupos grandes difiere.
- **Bootstrap pareado:** `p` contra `p` da diferencia 0 con intervalo exactamente
  `[0, 0]`; una mejora real construida a propósito excluye el cero.
- **Esquema publicado:** `series_por_unidad` coherente en longitudes, sin duplicados,
  `y_ref` binario y `p_calibrada` estrictamente interior a (0, 1); la matriz de confusión
  cubre exactamente los casos de TEST.

---

## 6. Limitaciones de estas pruebas

1. **Datos sintéticos en la mayoría de las pruebas.** Salvo la verificación de
   integridad de la fuente, las pruebas ejercitan el motor con contextos construidos
   determinísticamente. No cubren los pasos 1, 2, 5, 7, 8 y 9 completos de
   `r06_ejecutor.py` sobre los `.xlsx`, ni la exportación a Excel.
2. **El umbral de "desacuerdo moderado" es convencional.** No existe en el diseño un
   valor objetivo de tasa de desacuerdo verificable como correcto o incorrecto.
3. **La invariancia POSTERIOR se probó con valores, no con la fuente.** Se comprueba que
   variar `inscritos` no cambia las decisiones técnicas; no que el adaptador real marque
   `disponible_en_construccion=False` para todos los campos posteriores.
4. **`bloques_isotonicos` no se validó contra oráculo externo.** Se comprueba cobertura y
   coherencia interna de cada fila, y se documenta la mezcla TRAIN/TEST (R06-D04), pero no
   se contrasta contra una implementación independiente.
5. **El bootstrap se contrastó contra un oráculo propio.** Se implementó un bootstrap por
   filas independiente para comprobar la diferencia agrupado/filas; no se contrastó contra
   `scipy` ni otro paquete.
6. **Tolerancias por aleatoriedad.** Las comparaciones de intervalos usan `abs=2e-3`; con
   más réplicas o distinta semilla los extremos cambian en ese orden.
7. **El defecto R06-D04 no se corrigió ni se rodeó.** La prueba
   `test_los_bloques_isotonicos_declaran_su_origen_de_datos` fija el comportamiento
   efectivo y deja constancia de la mezcla; si el motor se corrige, esa prueba fallará y
   deberá actualizarse.
8. **R06-D08 se verifica afirmando el comportamiento actual.** La aserción
   `p_ausente >= p_pos` documenta el defecto; no expresa el comportamiento deseado. Se
   eligió así para que la suite no oculte el problema, y la prueba fallará si el motor se
   corrige, forzando a revisar el informe.
9. **La suite completa se ejecutó una sola vez** (997 pruebas, 35 min). Es lenta por las
   pruebas de integración que levantan FastAPI y SQLAlchemy; las verificaciones de este
   informe se apoyan en `tests/r06`, que tarda ~1 min y se ejecutó repetidamente.
   `tests/r06` es un paquete nuevo y aislado que sólo añade `sys.path`; no modifica
   archivos ni estado compartido, salvo la lectura de la fuente (cuyo hash se verifica
   que no cambie).

---

## 7. Conclusión

La suite `tests/r06` cubre íntegramente los requisitos del enunciado de task-1, los
cuatro requisitos nuevos solicitados tras las correcciones metodológicas y el esquema
publicado del artefacto de resultados. Cierra con **64 pruebas que pasan y 0 que fallan**,
sin omisiones ni marcas `xfail`, con 581 aserciones efectivamente ejecutadas.

Las correcciones metodológicas del agente principal quedan **verificadas por prueba**:
la acotación de Laplace impide que la escalera emita 0 o 1, la regularización fusiona
bloques insuficientes sin perder observaciones ni alterar etiquetas, `n_min_bloque` se
selecciona sin tocar TEST, PAV preserva el orden de las predicciones y la fuente de
oferta permanece intacta.

Se identificaron **nueve defectos**, de los cuales **R06-D01 fue corregido** durante el
trabajo. Los defectos que afectan a cifras publicadas son **R06-D03** (tasa de desacuerdo
> 1), **R06-D04** (frecuencia observada de bloques mezclando particiones) y **R06-D09**
(colapso no detectado del calibrador con `n_min_bloque` alto); los tres deberían
resolverse antes de la entrega al director de tesis. **R06-D08** es una regresión
introducida por el rediseño de los jueces: la ausencia declarada de evidencia produce una
probabilidad mayor que el uso observado, contra la intención declarada del juez.

---

*Informe elaborado por el agente PROBADOR (task-1). Ningún archivo de código bajo prueba
fue modificado. Las verificaciones son reproducibles con `python -m pytest tests/r06 -q`
desde `PLATAFORMA_VALIDACION_EXPERIMENTAL_TESIS`.*
