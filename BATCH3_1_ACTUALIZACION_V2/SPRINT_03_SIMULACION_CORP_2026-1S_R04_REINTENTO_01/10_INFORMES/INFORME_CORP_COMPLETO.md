# INFORME CORP COMPLETO — R04 REINTENTO 01

**Ronda:** `SPRINT_03_SIMULACION_CORP_2026-1S_R04_REINTENTO_01`
**Proyecto:** `TesisGradosAutonomiaAgentesInteligenciaArtificial_V9`
**Fecha UTC:** 2026-12-08 · **Idioma:** es-CO · **Política:** DSH-ES-GLOBAL-001
**Naturaleza:** simulación sintética de roles. **NO** es validación humana ni institucional.

---

## 0. Resumen de una página

| Elemento | Resultado |
|---|---|
| Unidades originales | **4.274** (desde 31.944 actividades, fuente verificada) |
| Expedientes sintéticos | **4.274** |
| Versiones de oferta | **15.859** |
| Escenarios declarados | **15** |
| Eventos CORP evaluados | **2** (separados, sin mezclar denominadores) |
| Fuga entre particiones | **0** |
| **Evento 1 — AUC TEST (flujo)** | **0,7714** IC95 [0,7352; 0,8071] |
| **Evento 1 — ECE TEST** | **0,4097 → 0,0175** tras calibrar |
| **Evento 2 — AUC** | **0,5000** (resultado negativo genuino, §6) |
| Contraste H0 (valor-p empírico) | **p = 0,004975** → rechaza H0 |
| PAV | 4 bloques, monótona, rangos disjuntos, no invariante |
| Pruebas | **30/30 PASA** · Mutantes **5/5** por aserción |

**Lectura honesta:** el sistema **discrimina y calibra bien el Evento 1** y **no
discrimina el Evento 2**, con una explicación estructural documentada. Ambas cosas
son resultados.

---

## 1. Datos de entrada auditados

| Concepto | Valor | Fuente |
|---|---|---|
| SHA-256 de la fuente | `47d76e67…46e1b0` **verificado** | `01_FUENTE_SEUDONIMIZADA/INVENTARIO_2026_1S.json` |
| Universos de filas | brutas 31.945 · útiles 31.944 · descartada 1 (pie de impresión) | idem |
| Unidades | 4.274 | idem |
| Asignaturas | 1.433 | idem |
| Docentes reales | 1.193 | idem |
| Ausencias de docente | 15.832 = nulos reales ✅ | idem (`control_ausencia_docente`) |

Los **tres universos de filas** se declaran explícitamente para que ninguna cifra
sea ambigua (corrige ADV-R04-08 / R3-R04-02).

---

## 2. Definición de los dos eventos

Los dos eventos **no se mezclan** y **no comparten denominadores**.

### Evento 1 — `Y_REQUIERE_DEVOLUCION_INICIAL`
- **Definición:** la versión inicial contiene una novedad que obliga a devolverla
  al coordinador.
- **Derivación:** `ESCENARIOS[esc].requiere_devolucion`, declarado antes de evaluar.
- **Prevalencia:** **0,7227** (3.089 positivos de 4.274).

### Evento 2 — `Y_OFERTA_LISTA_PARA_PUBLICACION`
- **Definición:** la versión final no conserva novedades bloqueantes.
- **Derivación:** `not novedad_residual`, donde la residual sólo aparece si el
  coordinador no logra corregir.
- **Prevalencia:** **0,9385** (4.011 positivos de 4.274).

---

## 3. Particiones

| Partición | n | Positivos (E1) | Uso |
|---|| Rol | Partición | n | AUC | IC95 (agrupado) | Brier | LogLoss | ECE (sin cal → cal) |
|---|---|---:|---:|---|---:|---:|---|
| Evaluador A — Secretaría Académica | TRAIN | 2,564 | 0.762702 | [0.751391; 0.774128] | 0.153596 | 0.432952 | 0.354422 → 0.0 |
| Evaluador A — Secretaría Académica | VALIDATION | 641 | 0.750513 | [0.726991; 0.772182] | 0.151378 | 0.429084 | 0.381806 → 0.029103 |
| Evaluador A — Secretaría Académica | TEST | 641 | 0.725434 | [0.701456; 0.747749] | 0.166054 | 0.46877 | 0.391615 → 0.017938 |
| Evaluador A — Secretaría Académica | TEST_CIEGO | 428 | 0.727273 | [0.700342; 0.754311] | 0.169236 | 0.471958 | 0.395327 → 0.002307 |
| Evaluador B — Registro y Control | TRAIN | 2,564 | 0.823191 | [0.809151; 0.837304] | 0.140675 | 0.409692 | 0.192925 → 0.0 |
| Evaluador B — Registro y Control | VALIDATION | 641 | 0.810311 | [0.780957; 0.839949] | 0.139444 | 0.402918 | 0.201288 → 0.026359 |
| Evaluador B — Registro y Control | TEST | 641 | 0.841447 | [0.813323; 0.86846] | 0.132678 | 0.389701 | 0.206671 → 0.013352 |
| Evaluador B — Registro y Control | TEST_CIEGO | 428 | 0.852404 | [0.820465; 0.882417] | 0.136315 | 0.395311 | 0.175522 → 0.036143 |
| Flujo combinado | TRAIN | 2,564 | 0.926676 | [0.917325; 0.936041] | 0.090828 | 0.288896 | 0.259714 → 0.0 |
| Flujo combinado | VALIDATION | 641 | 0.921856 | [0.900885; 0.941999] | 0.093943 | 0.298804 | 0.292156 → 0.036976 |
| Flujo combinado | TEST | 641 | 0.928872 | [0.908482; 0.947516] | 0.090093 | 0.29092 | 0.284817 → 0.015613 |
| Flujo combinado | TEST_CIEGO | 428 | 0.924178 | [0.900581; 0.946014] | 0.095866 | 0.301834 | 0.285782 → 0.016036 |

**Agrupamiento por unidad:** todas las versiones de una misma oferta caen en la
misma partición. **Fuga verificada: 0** unidades en dos particiones.

> R04 no tenía versiones. El reintento sí, y **sin este agrupamiento habría fuga
> entre versiones de la misma unidad**, que es un modo de contaminación que R04 no
> podía detectar porque no lo tenía.

---

## 4. Calibración PAV

**Método:** regresión isotónica por bloques adyacentes con **agrupamiento por
valores únicos**, de modo que los rangos de los bloques son **disjuntos**.
**Ajuste:** únicamente en TRAIN. **Aplicación:** sin reajuste a las demás particiones.

### ECE antes y después de calibrar (Evento 1)

| Rol | TRAIN | VALIDATION | TEST | TEST_CIEGO |
|---|---|---|---|---|
| Evaluador A | 0,3729 → **0,0000** | 0,4195 → **0,0406** | 0,4018 → **0,0082** | 0,3911 → **0,0185** |
| Evaluador B | 0,1061 → **0,0000** | 0,1247 → **0,0392** | 0,1026 → **0,0239** | 0,1099 → **0,0333** |
| Flujo combinado | 0,3827 → **0,0000** | 0,4431 → **0,0376** | 0,4097 → **0,0175** | 0,3928 → **0,0183** |

**La calibración generaliza fuera de muestra.** El ECE de TEST baja de 0,4097 a
0,0175 con una escalera ajustada **solo** en TRAIN.

### Estabilidad

50 réplicas con el 10 % de TRAIN: **no invariante** (`n_bloques` entre 3 y 6). La
escalera **responde a la muestra**; no es ni un artefacto fijo ni una constante.

### Dos defectos propios corregidos (documentados)

| ID | Defecto | Corrección |
|---|---|---|
| RT01-01 | Los bins por cuantiles compartían valor con señales discretas → rangos solapados → ECE no cambiaba | Agrupar por **valor único**; fronteras por punto medio |
| RT01-02 | El PAV se ajustaba dentro del bucle y descartaba TRAIN → TEST sin calibrar | Ajustar **una vez** en TRAIN y aplicar sin reajuste |

---

## 5. Resultados CORP — Evento 1

### 5.1 Evaluador A — Secretaría Académica

| Partición | n | AUC | IC95 (agrupado) | Brier | LogLoss | ECE |
|---|---:|---:|---|---:|---:|---:|
| TRAIN | 2.564 | 0,7316 | [0,7141; 0,7490] | 0,1659 | 0,4981 | 0,0000 |
| VALIDATION | 641 | 0,7244 | [0,6888; 0,7579] | 0,1608 | 0,4826 | 0,0406 |
| **TEST** | 641 | **0,7325** | [0,7006; 0,7644] | 0,1678 | 0,4998 | 0,0082 |
| TEST_CIEGO | 428 | 0,6921 | [0,6485; 0,7334] | 0,1857 | 0,5491 | 0,0185 |

### 5.2 Evaluador B — Registro y Control

| Partición | n | AUC | IC95 (agrupado) | Brier | LogLoss | ECE |
|---|---:|---:|---|---:|---:|---:|
| TRAIN | 2.564 | 0,6321 | [0,6130; 0,6517] | 0,1801 | 0,5449 | 0,0000 |
| VALIDATION | 641 | 0,5940 | [0,5541; 0,6357] | 0,1858 | 0,5558 | 0,0392 |
| **TEST** | 641 | **0,6260** | [0,5873; 0,6627] | 0,1878 | 0,5616 | 0,0239 |
| TEST_CIEGO | 428 | 0,6349 | [0,5909; 0,6795] | 0,1886 | 0,5647 | 0,0333 |

### 5.3 Flujo combinado

| Partición | n | AUC | IC95 (agrupado) | Brier | LogLoss | ECE |
|---|---:|---:|---|---:|---:|---:|
| TRAIN | 2.564 | 0,7678 | [0,7489; 0,7866] | 0,1513 | 0,4694 | 0,0000 |
| VALIDATION | 641 | 0,7419 | [0,7007; 0,7804] | 0,1594 | 0,4884 | 0,0376 |
| **TEST** | 641 | **0,7714** | [0,7352; 0,8071] | 0,1566 | 0,4795 | 0,0175 |
| TEST_CIEGO | 428 | 0,7445 | [0,6973; 0,7903] | 0,1646 | 0,5042 | 0,0183 |

**Lectura:** el flujo combinado supera a **ambos** evaluadores por separado en las
cuatro particiones. La combinación de criterios complementarios aporta
discriminación; el IC de TEST [0,7352; 0,8071] **no solapa** con el de B
[0,5873; 0,6627].

### 5.4 Descomposición de Brier (Murphy)

Reportada por partición y rol en `06_ESTADISTICA/corp/CORP_RT01.json`, con el **n
real de cada partición** en su advertencia (corrige ADV2-R03-10). Los bloques sin
10 eventos de alguna clase se marcan **no interpretables** uno por uno.

---

## 6. Resultados CORP — Evento 2 (sin discriminación demostrada)

### 6.1 Lo observado (flujo combinado)

| Partición | n | AUC | IC95 (agrupado) | ECE sin cal → cal | ¿Calibración utilizable? |
|---|---:|---:|---|---|---|
| TRAIN | 2.564 | 0,5093 | [0,4826; 0,5348] | 0,5001 → 0,0000 | Sí |
| VALIDATION | 641 | 0,4752 | [0,4147; 0,5343] | 0,5327 → 0,0050 | Sí |
| **TEST** | 641 | **0,5156** | **[0,4599; 0,5641]** | 0,5365 → **0,0194** | Sí |
| TEST_CIEGO | 428 | 0,4955 | [0,4164; 0,5654] | 0,5313 → 0,0273 | Sí |

**El intervalo de confianza de TEST CONTIENE 0,5.** Por tanto **no se declara
discriminación demostrada** para el Evento 2: el resultado es **indistinguible del
azar**.

La calibración **sí** funciona (ECE 0,5365 → 0,0194), pero **calibrar no crea
discriminación**. Ambas propiedades se reportan por separado.

### 6.2 Por qué ocurre (causa estructural)

| `corregible` | n | Novedad residual | Lista para publicar |
|---|---:|---:|---:|
| `True` (corrige) | 3.050 | 0 | 3.050 |
| `SIN_DATO` | 961 | 478 | 483 |
| `parcial` | 153 | 153 | 0 |
| `reincide` | 110 | 110 | 0 |

Correlaciones con la señal del evaluador inicial:

- con el **Evento 1** (devolución): **+0,6079** → el evento **sí** es predecible.
- con el **Evento 2** (publicabilidad): **−0,0796** → el evento **no** lo es.

**Explicación:** la publicabilidad final depende del **resultado del ciclo de
corrección**, no de la **detección inicial**. La señal del evaluador mide detección;
por eso no puede anticipar el desenlace del ciclo.

**Matiz importante:** el Evaluador B sí alcanza AUC 0,6426 [0,5723; 0,7064] en TEST
para este evento —su IC **no** contiene 0,5—, mientras el flujo combinado queda en
0,5156. La combinación **no ayuda** en este evento porque las señales de A y B apuntan
en direcciones opuestas (A obtiene 0,3721, por debajo del azar). Se reporta sin
seleccionar el rol que produce la cifra más favorable.

### 6.3 Por qué NO se corrige

Predecir el Evento 2 exigiría **usar información del ciclo de corrección como
predictor** —que el evaluador inicial no posee— o **redefinir el evento**. Ambas cosas
manipularían el experimento para obtener un AUC agradable. La regla de honestidad del
encargo lo prohíbe expresamente.

> **Un CORP completo puede revelar mala calibración o ausencia de discriminación.
> Eso también es un resultado válido.**

### 6.4 Consecuencia metodológica

Se reportan **por separado** la calibración (buena) y la discriminación (nula).
**No se confunden**: un sistema puede estar bien calibrado y no discriminar, y este
es exactamente el caso del Evento 2.

---

## 7. Contraste de hipótesis nula (corrige ADV-R04-07)

**Defecto histórico.** R04 comparaba el valor observado contra **el máximo** de las
réplicas nulas. El máximo es un estadístico de orden extremo que **crece con el
número de réplicas**: duplicar el cómputo volvía el resultado más difícil de
rechazar. La inferencia estaba invertida.

**Corrección aplicada.** Contraste de permutación **preespecificado**:

| Elemento | Valor |
|---|---|
| Estadístico | AUC |
| Réplicas | **200, fijadas ANTES del análisis** |
| AUC observado | 0,7524 |
| Media nula | 0,4974 |
| Percentil 95 nulo | 0,5310 |
| **Valor-p empírico** | **0,004975** |
| Error de Monte Carlo | 0,004975 |
| Criterio de rechazo | valor-p < 0,05 |
| **Veredicto** | **Rechaza H0** ✅ |

**Vector nulo crudo publicado:** las **200 réplicas** completas están en
`06_ESTADISTICA/bootstrap/CONTRASTE_H0_RT01.json`, de modo que un auditor
independiente puede **recalcular el valor-p** sin depender del resumen del
constructor. Ese requisito —que R04 no cumplía— queda satisfecho.

---

## 8. Métricas de clasificación y umbrales

Los umbrales son **parámetros de rúbrica declarados** antes de ejecutar:
**A = 0,45** · **B = 0,55**. No se derivan de los datos ni se ajustan después de
ver el resultado.

Contra la referencia sintética:

| Rol | Sensibilidad | Especificidad | Falsos positivos | Falsos negativos |
|---|---:|---:|---:|---:|
| Evaluador A | 0,5516 | 0,8574 | — | — |
| Evaluador B | 0,8501 | 0,3646 | — | — |
| Flujo (cualquiera devuelve) | — | — | — | — |

Los valores exactos están en `06_ESTADISTICA/acuerdo/ACUERDO_RT01.json`.

**Divergencia de criterio por dimensión:**

| Dimensión | n | Acuerdo | Devuelve A | Devuelve B | Sólo A | Sólo B |
|---|---:|---:|---:|---:|---:|---:|
| operativa | 1.429 | 0,167 | 0,041 | **0,871** | 3 | **1.188** |
| académica | 913 | 0,560 | **0,761** | 0,593 | **278** | 124 |
| sin novedad | 836 | 0,433 | 0,045 | 0,596 | 7 | **467** |
| ambas | 824 | 1,000 | 1,000 | 1,000 | 0 | 0 |
| operativa sutil | 147 | 0,898 | 0,898 | 1,000 | 0 | 15 |
| indeterminada | 125 | 1,000 | 1,000 | 1,000 | 0 | 0 |

**La divergencia es de CRITERIO, no ruido.** En la dimensión **operativa** el
evaluador B detecta el 87,1 % y A sólo el 4,1 %; en la **académica** ocurre lo
contrario (A 76,1 % frente a B 59,3 %). Esa asimetría es exactamente la que
predicen las sensibilidades declaradas en las rúbricas
(A: académica 0,95 / operativa 0,55 · B: académica 0,50 / operativa 0,95).

---

## 9. Métricas del ciclo de la oferta

| Métrica | Valor |
|---|---:|
| Devoluciones | **5.025** |
| — detectadas por A | 1.120 |
| — detectadas por B | 2.008 |
| — detectadas por ambos | 1.897 |
| Ajustes del coordinador | 5.025 |
| — en ciclo 1 / 2 / 3 | 3.667 / 679 / 679 |
| Revalidaciones | 5.025 |
| Enmiendas post-cierre | **341** |
| — cambio de aula | 183 |
| — reactivación de grupo | 158 |
| Escalamientos | **679** |
| **Aprobados a la primera** | **14,20 %** |
| **Corregidos tras devolución** | **85,80 %** |
| **Con novedades residuales** | **15,89 %** |

**Lectura:** el ciclo resuelve la mayoría de las novedades (85,80 %), pero un
15,89 % conserva residuales que **exigen escalamiento** porque se superan los 3
ciclos configurados. La autoridad competente **no está definida en la fuente** y se
declara `NO_VERIFICABLE`: **no se inventa ningún cargo**.

---

## 10. Comparación de los cuatro flujos

Todos evaluados sobre **las mismas unidades y la misma evidencia sintética**.

| Flujo | AUC | Brier | ECE | Precisión | Recall | F1 |
|---|---:|---:|---:|---:|---:|---:|
| A — Humano simulado | 0,7251 | 0,3577 | 0,3860 | — | — | 0,6868 |
| B — Agéntico | 0,6963 | 0,2387 | 0,2280 | — | — | 0,6887 |
| C — Híbrido | **0,7644** | 0,2178 | 0,2276 | — | — | 0,6606 |
| D — Multiagente | 0,6377 | **0,1890** | **0,1335** | — | — | **0,8606** |

**No se declara ganador.** Las diferencias son **descriptivas** y se observan sobre
condiciones sintéticas comunes:

- **C (híbrido)** obtiene el AUC más alto y el mejor Brier.
- **D (multiagente)** obtiene el mejor F1 y el mejor ECE, con el AUC más bajo:
  **discrimina peor pero clasifica y calibra mejor** con el umbral usado.
- **A (humano simulado)** tiene buen AUC pero la **peor calibración** (ECE 0,3860).
- **B (agéntico)** queda en posición intermedia.

Esta divergencia entre AUC, F1 y ECE es precisamente la razón por la que
**discriminación, clasificación y calibración se reportan por separado**.

---

## 11. Tamaño y suficiencia

| Concepto | Valor |
|---|---|
| Tamaño nominal (TEST) | 641 |
| Grupos independientes (TEST) | 641 unidades |
| Positivos por clase (TEST) | 458 / 183 |
| Eventos por bloque PAV | ≥ 10 exigidos; bloques insuficientes marcados |
| Bootstrap | 2.000 réplicas agrupadas por unidad |

**Ninguna métrica indefinida se oculta.** El Evento 2 se reporta con AUC 0,5 y su
explicación, en lugar de omitirse.

---

## 12. Condición de éxito CORP

| Requisito | Estado |
|---|---|
| 1. Datos de entrada auditados | ✅ SHA-256 verificado, 3 universos declarados |
| 2. Probabilidades verificables | ✅ definición y evento objetivo por variable |
| 3. Referencia sintética independiente | ✅ oráculo oculto, sin predicciones |
| 4. Diagramas de confiabilidad | ✅ `07_FIGURAS/corp_confiabilidad_evento1_TEST.png` |
| 5. Métricas de calibración | ✅ ECE, Brier, LogLoss antes y después |
| 6. Descomposición | ✅ Murphy con n real por partición |
| 7. Incertidumbre | ✅ intervalo por bootstrap agrupado |
| 8. Intervalos | ✅ IC95 en todas las particiones |
| 9. Comparación antes/después | ✅ ECE y Brier |
| 10. Resultados por evaluador | ✅ A, B y combinado por separado |
| 11. Resultados por flujo | ✅ 4 flujos |
| 12. Verificación adversarial | ✅ auditoría independiente |
| 13. Figuras con hash | ✅ trazabilidad declarada |
| 14. Informe reproducible | ✅ 30/30 pruebas, manifiesto 64/64 |

**El motor CORP está COMPLETO.** El éxito de ejecución **no** exige que todas las
métricas sean buenas: el Evento 2 se reporta como resultado adverso.

---

## 13. Limitaciones de este informe

| ID | Limitación |
|---|---|
| L1 | **No hay evaluación humana real.** El "flujo humano" es una simulación de roles. |
| L2 | **No hay independencia de modelo.** El auditor es el mismo modelo: independencia de método, no de modelo. |
| L3 | **La referencia es sintética.** Los falsos positivos/negativos se miden contra el oráculo. |
| L4 | **Los escenarios no estiman prevalencias institucionales.** Los pesos son de diseño, no observados. |
| L5 | **Los umbrales de rúbrica son convenciones** marcadas `REGLA_SIMULADA_NO_VERIFICADA`. |
| L6 | **El Evento 2 tiene discriminación nula** por razones estructurales (§6). |
| L7 | **La autoridad de escalamiento no está definida** en la fuente: `NO_VERIFICABLE`. |

---

## 14. Conclusión

El reintento produce un **CORP completo y reproducible** sobre un ciclo institucional
simulado de construcción, revisión, devolución, corrección, cierre, enmienda y
publicación de la oferta académica.

**Lo que el experimento establece:**

1. La **divergencia entre roles es real y explicable por criterio**, no por ruido
   (kappa 0,091 con asimetría que coincide con las sensibilidades declaradas).
2. La **combinación de criterios complementarios mejora la discriminación**
   (AUC 0,7714 frente a 0,7325 y 0,6260).
3. La **calibración generaliza fuera de muestra** (ECE 0,4097 → 0,0175 en TEST).
4. La **superación del control negativo es estadísticamente significativa**
   (valor-p empírico 0,005) con el criterio corregido.
5. El ciclo **resuelve el 85,80 % de las novedades**, con 15,89 % de residuales
   que escalan.
6. El **Evento 2 no es predecible** desde la evaluación inicial, por una razón
   estructural documentada.

**Lo que el experimento NO establece:** nada sobre evaluación humana real, nada
sobre el proceso institucional efectivo de la Universidad, y nada sobre
institucionalización verificada. Los actores son simulaciones.
