# HIPÓTESIS

Todas las hipótesis se declaran **antes** de observar resultados. Ninguna se
reformula después de conocer las métricas.

---

## H1 — La divergencia es de criterio, no de ruido

**Enunciado.** Los dos roles revisores difieren de forma **sistemática y explicable**
por sus perspectivas declaradas, no por azar.

**Forma nula.** Los dictámenes son intercambiables: la diferencia entre A y B es
indistinguible de ruido simétrico.

**Predicción falsable.** Si la divergencia es de criterio, la asimetría debe ser
**invertida** entre dimensiones: B domina en la operativa y A en la académica. Si
fuera ruido, la asimetría sería **simétrica**.

**Resultado.** Se rechaza la nula. En operativa B detecta 87,1 % y A 4,1 %; en
académica A detecta 76,1 % y B 59,3 %. La asimetría **coincide** con las
sensibilidades declaradas (A: acad 0,95/oper 0,55 · B: acad 0,50/oper 0,95).

**Estado: CONFIRMADA.**

---

## H2 — La combinación de criterios complementarios mejora la discriminación

**Enunciado.** Combinar los dictámenes de A y B produce mejor discriminación que
cualquiera de los dos por separado.

**Forma nula.** La combinación no mejora: el AUC del flujo combinado es
estadísticamente indistinguible del mejor rol.

**Resultado.** Se rechaza la nula. AUC TEST combinado **0,7714** IC95 [0,7352;
0,8071] frente a A **0,7325** [0,7006; 0,7644] y B **0,6260** [0,5873; 0,6627].
El intervalo del combinado **no solapa** con el de B.

**Estado: CONFIRMADA.**

---

## H3 — La calibración generaliza fuera de muestra

**Enunciado.** Una escalera isotónica ajustada solo en TRAIN reduce el error de
calibración en las particiones no vistas.

**Forma nula.** La calibración no transporta: el ECE fuera de muestra no mejora.

**Resultado.** Se rechaza la nula. ECE de TEST: **0,4097 → 0,0175**. TEST_CIEGO:
**0,3928 → 0,0183**. Sin reajuste.

**Estado: CONFIRMADA.**

---

## H4 — El sistema supera el control negativo

**Enunciado.** El AUC observado supera lo que produce la permutación aleatoria.

**Forma nula.** El AUC observado es compatible con la distribución nula.

**Criterio preespecificado.** 200 réplicas fijadas antes del análisis; valor-p
empírico unilateral; rechazo si valor-p < 0,05.

**Resultado.** Se rechaza la nula. AUC observado 0,7524; media nula 0,4974; p95 nulo
0,5310; **valor-p empírico 0,004975**.

**Estado: CONFIRMADA.**

---

## H5 — El ciclo resuelve la mayoría de las novedades

**Enunciado.** El mecanismo de devolución y corrección resuelve la mayor parte de las
novedades detectadas.

**Forma nula.** El ciclo no resuelve: la proporción de residuales es alta.

**Resultado.** Se rechaza la nula. **85,80 %** corregido tras devolución; **14,20 %**
aprobado a la primera; **15,89 %** con residuales.

**Estado: CONFIRMADA.**

---

## H6 — La publicabilidad final NO es predecible desde la detección inicial

**Enunciado (contraria a la intuición).** El resultado final del ciclo **no** se
predice desde la evaluación inicial.

**Fundamento.** La publicabilidad depende del **desenlace de la corrección**, no de la
detección inicial. La señal del evaluador mide detección.

**Resultado.** **Confirmada como resultado negativo.** AUC del Evento 2 = **0,5000**
en las cuatro particiones y los tres roles. Correlación de la señal con el Evento 1:
**+0,3556**; con el Evento 2: **−0,0953**.

**Por qué no se corrige.** Predecirlo exigiría usar información del ciclo como
predictor —que el evaluador inicial no tiene— o redefinir el evento. Ambas cosas
manipularían el experimento.

**Estado: CONFIRMADA (como resultado negativo declarado).**

---

## Hipótesis explícitamente NO evaluadas

| ID | Hipótesis | Motivo |
|---|---|---|
| H7 | El flujo humano real supera al agéntico | **No hay evaluadores humanos reales.** El "flujo humano" es simulado. |
| H8 | El flujo híbrido supera a ambos | No evaluable sin intervención humana real. |
| H9 | La simulación reproduce el proceso institucional efectivo | No hay evidencia institucional del proceso real. **No se afirma.** |
| H10 | Los escenarios estiman la prevalencia real de novedades | Los pesos son de diseño, no observados. **No se afirma.** |

**No se asume** que el sistema agéntico sea mejor que un humano, ni que la
simulación represente a la institución.
