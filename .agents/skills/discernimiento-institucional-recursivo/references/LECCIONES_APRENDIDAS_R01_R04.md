# Lecciones aprendidas en R01–R04 y controles que las previenen

**Propósito.** Consolidar los defectos **realmente medidos** en las rondas R01 a R04 del proyecto de
tesis, de modo que el algoritmo ADI no los reproduzca. Cada lección termina en un **control
verificable**, no en una recomendación.

**Alcance.** Documento de referencia de la skill `discernimiento-institucional-recursivo`. Describe
defectos heredados; no autoriza a modificar R01–R04, sus artefactos ni sus manifiestos.

**Fuente de las cifras.** Matriz de comparación R01–R04 y diagnóstico del Sprint R05, verificados
por recomputación SHA-256 y lectura directa de artefactos. Las cifras se citan tal como fueron
medidas; las no disponibles se declaran `NO_DOCUMENTADO` o `NO_DISPONIBLE`.

---

## 1. Las cinco rondas en una tabla

| Ronda lógica | Carpeta física | Repositorio | Particiones | AUC TEST | ECE pre → post |
|---|---|---|---|---|---|
| R01 | `SPRINT_03_SIMULACION_CORP_2026-1S_R01` | V8 | NO_APLICA (benchmark/robustez) | 1,0000 ⚠ | 0,356188 → 0,000000 ⚠ |
| R02 | `SPRINT_03_SIMULACION_CORP_2026-1E_R02` | V8 | train 665 · test 400 · ciego 120 | 0,8205 | 0,3807 → 0,0329 |
| R03 | `SPRINT_03_SIMULACION_CORP_2026-1S_R03` | V8 | TRAIN 923 · VAL 235 · TEST 232 · CIEGO 154 | 0,6616 | 0,0648 → 0,0883 ⚠ |
| R04 | `SPRINT_03_SIMULACION_CORP_2026-1S_R04` | V8 | TRAIN 2.564 · VAL 641 · TEST 641 · CIEGO 428 | 0,5914 | 0,270696 → 0,028803 |
| R04 reintento | `SPRINT_03_SIMULACION_CORP_2026-1S_R04_REINTENTO_01` | **V9** | TRAIN 2.564 · VAL 641 · TEST 641 · CIEGO 428 | 0,928872 | 0,391615 → 0,017938 |

**Cifra de validación humana real en las cinco rondas: 0 evaluadores.**
**Cifra de validación institucional en las cinco rondas: 0.**

---

## 2. Lecciones de privacidad

### L-P1 — Nombres y documentos personales expuestos en artefactos

Se detectaron artefactos de rondas anteriores con nombres de docentes y documentos personales. La
seudonimización se aplicaba a la salida, no a la entrada del perfilamiento.

**Control:** la privacidad se aplica **antes** de perfilar y **antes** de entregar datos a cualquier
agente. La seudonimización es una fase previa, no un filtro de salida.

### L-P2 — Perfiladores que generan valores personales

Un perfilador que produce ejemplos, valores de relleno o resúmenes puede **regenerar** un dato
personal por agregación o concatenación, aunque no lo copie literalmente.

**Control:** los perfiladores usan valores sintéticos **declarados como sintéticos**. La salida de un
perfilador se somete a una comprobación de no reidentificación antes de circular.

### L-P3 — Claves de seudonimización expuestas

Las claves que permiten revertir la seudonimización aparecieron en artefactos versionados.

**Control:** la clave vive fuera de los artefactos, no se registra en documentación ni en eventos, y
su exposición se trata como incidente con registro propio.

### L-P4 — Identificadores indirectos y reconstrucción de identidad

Combinaciones de variables aparentemente inocuas permitían reconstruir la identidad de una persona.

**Control:** toda publicación de agregados declara el nivel de agregación y verifica que ninguna
combinación publicada sea una clave cuasi-identificadora.

### L-P5 — Ausencia de docente confundida con docente real

Entre el **40,3 %** (2026-1S) y el **60,9 %** (2026-1E) de las unidades **no declaran docente**. Ese
hueco se interpretó en algún momento como una entidad real.

**Control:** `AUSENTE` y `PRESENTE_CON_VALOR` son estados distintos. Un campo vacío nunca se
convierte en una entidad, ni en un cero, ni en un incumplimiento.

---

## 3. Lecciones de unidad de análisis y particiones

### L-U1 — Filas de actividad tratadas como unidades independientes

Las filas de actividad no son unidades independientes: varias filas pertenecen a la misma unidad
`(Id. Asignatura, Grupo)`. Confundirlas infla el tamaño muestral nominal.

**Control:** la unidad de análisis se determina **antes** de particionar; el número de filas y el
número de unidades se declaran por separado.

### L-U2 — Unidades relacionadas por asignatura o docente

Las unidades comparten asignatura, docente y periodo. La independencia no se sigue de que el
identificador de unidad no se repita.

**Control:** identifica las relaciones, justifica la partición y **declara las coincidencias
residuales**. Si el bloqueo simultáneo es inviable, diseña experimentos complementarios con
estimandos diferenciados.

### L-U3 — Componentes conectados demasiado grandes

En R04 un componente conectado alcanzó **1.603 unidades (37,51 %)** del total, degradando el tamaño
efectivo muy por debajo del nominal.

**Control:** mide el tamaño del mayor componente conectado y **declara el tamaño efectivo junto al
nominal**. No los presentes como equivalentes.

### L-U4 — Fugas entre particiones

Se detectaron solapamientos entre particiones, incluido `test_ciego ⊂ test` en R02, que invalida la
condición de ciego.

**Control:** verifica la intersección entre **todas** las parejas de particiones y declara el
resultado. Un solapamiento no declarado invalida la partición.

### L-U5 — Tokens de bloqueo usados como predictores

Los tokens creados para agrupar aparecieron como variables de entrada del modelo.

**Control:** los tokens de bloqueo y agrupamiento **no** son predictores. Se verifica por inspección
de la lista de variables.

---

## 4. Lecciones de referencia y circularidad

### L-R1 — Bancos decidibles por construcción

En R01 el banco tenía **225 firmas → 1 etiqueta** y `p_raw` tomaba solo **8 valores** con escalones
puros. El resultado fue AUC 1,0000, Brier 0,000000 y LogLoss 0,000000: **artefactos del diseño**,
no desempeño.

**Control:** un banco decidible por construcción se declara como tal y **no** se usa como línea base
de mejora.

### L-R2 — Etiquetas derivadas de los predictores

Cuando la etiqueta se calcula con las mismas variables que el modelo usa como entrada, la métrica
mide la definición, no la capacidad de discernir.

**Control:** verifica que ningún predictor participe en la definición de la referencia. Si participa,
la referencia se declara circular.

### L-R3 — Oráculos circulares y reasignación de etiquetas

Un oráculo que consulta la predicción del agente para decidir no es independiente. Reasignar
etiquetas tras observar resultados destruye la validez.

**Control:** la referencia se congela antes de observar resultados. `Y_PREDICCION_AGENTICA` nunca se
usa como referencia de ese mismo agente.

### L-R4 — "Novedades residuales" como tautología del diseño

El «15,89 % de novedades residuales» era una tautología del diseño y el ciclo 2 resultaba
**inalcanzable**.

**Control:** distingue **forzado por diseño** de **emergente** y prueba la **alcanzabilidad** de los
estados antes de reportarlos como hallazgo.

### L-R5 — Categorías sin evidencia suficiente

Se completaron categorías sin evidencia para que el experimento cerrara.

**Control:** nunca fabriques evidencias para completar categorías. Una categoría sin evidencia se
declara sin evidencia.

---

## 5. Lecciones de calibración y evaluación estadística

### L-C1 — El ECE premiaba la granularidad, no la calibración

En R04 reintento el ECE calibrado de **0,0175** no acreditaba calibración: una **constante trivial**
que predice la prevalencia de TRAIN obtenía **0,0082**, menos de la mitad.

**Control (`linea_base_constante`):** toda medida de calibración se publica junto a la de la
constante trivial y a la declaración explícita de si la supera. Se publica el Brier Skill Score
frente a esa base. **Publicar un ECE sin la línea base constante hace fallar la puerta.**

### L-C2 — AUC 0,5000 publicado como "resultado negativo genuino" cuando era colapso del PAV

El AUC exacto de azar era la **degeneración del calibrador**: la señal cruda daba **0,364716**.

**Control (`calibrador_degenerado`):** si la escalera degenera se declara
`calibrador_degenerado = true` y estado `NO_CALIBRABLE`, y se publica la discriminación sobre la
**señal cruda**. **Un AUC exactamente igual al azar sin declaración de degeneración hace fallar la
puerta.**

### L-C3 — La escalera PAV no preserva el AUC

La transformación isotónica es monótona pero no preserva el orden estricto: el AUC medido sobre la
escalera no es comparable con el medido sobre la señal cruda.

**Control:** el AUC se mide **siempre** sobre la señal cruda; la escalera se usa solo para ECE y
Brier.

### L-C4 — Señal de tres valores llamada "probabilidad"

Se llamó «probabilidad» a una señal de **3 valores discretos**.

**Control:** declara `n_valores_distintos` y advierte que las medidas de calibración quedan
condicionadas por esa granularidad. No uses la palabra «probabilidad» sin esa salvedad.

### L-C5 — El ECE que empeoraba, declarado honestamente

R03 publicó que su ECE **empeoraba** en TEST (0,0648 → 0,0883) en lugar de ocultarlo. Es la lectura
honesta que se debe imitar.

**Control:** publica **todas** las métricas evaluadas, incluidas las desfavorables.

### L-C6 — Semillas y unidades de remuestreo no documentadas

La semilla del bootstrap figura como `NO_DOCUMENTADO` en R01, R03, R04 y R04 reintento; la unidad de
remuestreo, en R01 y R02.

**Control:** todo remuestreo registra semilla, unidad de remuestreo, número de réplicas, grupos
independientes, métrica, distribución, intervalo y procedimiento.

### L-C7 — Intervalos sobre unidades dependientes

Se calcularon intervalos de confianza sobre unidades que no eran independientes.

**Control:** con estructura de grupos, remuestrea **por grupos**, no por filas, y declara el número
de grupos independientes.

### L-C8 — Tamaños de partición y cobertura contradictorios

En R03, los tamaños de partición no coincidían entre el informe y dos artefactos (TRAIN 566 vs 923;
total 937 vs 1.544); y la cobertura binaria tenía dos valores (0,6023 vs 0,61075).

**Control:** declara el **denominador** de cada métrica y la cobertura. Una sola cifra vigente por
hecho.

### L-C9 — Controles negativos insuficientes

Faltaban controles negativos que permitieran atribuir el resultado al algoritmo.

**Control:** incluye siempre un control trivial y un control aleatorio con la misma partición.

---

## 6. Lecciones de evaluación y actores

### L-A1 — Simulaciones presentadas como evaluación institucional real

Se simularon Secretaría Académica y Registro y Control. El riesgo es presentar esa simulación como
evaluación de funcionarios reales.

**Control:** los actores sintéticos se identifican expresamente como **simulados**. No se simulan
personas reales.

### L-A2 — Evaluadores humanos no disponibles

`EVALUACION_HUMANA_NO_DISPONIBLE` en las cinco rondas.

**Control:** se declara el estado y se detiene el flujo humano; **no se sustituye** por juicio
sintético ni se etiqueta como humano un flujo que no lo es.

### L-A3 — Decisiones de varios agentes promediadas sin declararlo

**Control:** cada agente conserva su evidencia, interpretación, probabilidad y decisión. La
consolidación se registra como paso propio.

### L-A4 — Adjudicación sin discrepancia o por el constructor

**Control:** se adjudica solo ante discrepancia, con regla declarada, conservando los votos previos
sin modificarlos. El constructor no resuelve sus propias discrepancias.

---

## 7. Lecciones de auditoría adversarial

| ID | Defecto medido | Control |
|---|---|---|
| `ADV-RT01-02`, `-13` | El ECE calibrado no acreditaba calibración (constante trivial 2,1× menor) | Línea base constante + Brier Skill Score |
| `ADV-RT01-03` | AUC 0,5000 era colapso del PAV (cruda 0,364716) | `calibrador_degenerado` + AUC sobre señal cruda |
| `ADV-RT01-04` | La regla del oráculo fallaba en **125 de 4.274** expedientes por comparar un valor **serializado** contra `None` | Prueba **tipada** de coherencia sobre el valor **nativo** |
| `ADV-RT01-05` | Mutante **tautológico** que se auto-verificaba | Todo mutante debe **fallar** al sabotear la función vigilada |
| `ADV-RT01-06` | Una prueba era literalmente `return True` | Detección automática por **AST** de pruebas vacuamente verdaderas |
| `ADV-RT01-08` | «15,89 % de novedades» era tautología; ciclo 2 inalcanzable | Distinguir forzado por diseño de emergente; probar alcanzabilidad |
| `ADV-RT01-09` | «Probabilidad» de 3 valores discretos | Declarar `n_valores_distintos` |
| `ADV-RT01-11` | La escalera PAV no preserva el AUC | AUC siempre sobre señal cruda |
| `ADV-RT01-12` | Grilla de robustez declarada y nunca ejecutada | Se ejecuta y publica su efecto, o no se declara |
| `ADV-RT01-15` | Cifras sin artefacto de origen localizable | Toda cifra es localizable con su comando de origen |
| `ADV-RT01-17` | Rutas **hardcodeadas** | Rutas desde variable de entorno + verificación SHA-256 |

### Hallazgos de integridad del sellado

| ID | Defecto | Control |
|---|---|---|
| H-1 | R01 y R02: **siete hashes** que no verifican, incluidos los manifiestos de integridad con **auto-referencia** | Separar generación, verificación y sellado; hash canónico que ignora marcas de tiempo |
| H-2 | R04 original: el **verificador de integridad se selló antes de escribirse** | Idem; el artefacto que verifica no puede sellarse antes de existir |
| H-3 | R04 original: **tres cifras** para el mismo hecho (203 / 238 / 259) | Una sola cifra vigente; superadas en bloque rotulado |
| H-4 | R03: tamaños de partición que no coinciden entre artefactos | Declarar el denominador |
| H-5 | R03: dos valores de cobertura binaria | Una sola cifra vigente |
| H-6 | R04 reintento: grilla declarada como NO ejecutada coexistiendo con su salida | Idem `ADV-RT01-12` |

### Métricas aparentemente perfectas

R01 publica AUC 1,0000, Brier 0,000000, LogLoss 0,000000 y **sensibilidad por decisión 0** (tp=0,
tn=210, fn=230). Un clasificador que nunca predice positivo tiene sensibilidad nula y aun así puede
mostrar métricas perfectas si la métrica se calcula mal.

**Control:** toda métrica aparentemente perfecta se somete a comprobación de degeneración antes de
publicarse.

---

## 8. Reglas de oro heredadas

1. **La privacidad va primero.** Antes del perfilamiento y antes de entregar datos a los agentes.
2. **Lo ausente se declara.** `NO_DISPONIBLE`, `NO_DOCUMENTADO` o `NO_APLICA`; nunca un valor inferido.
3. **La ausencia de dato no es evidencia negativa.**
4. **La referencia se congela antes de mirar resultados.**
5. **PAV se ajusta solo con TRAIN y se aplica sin reajuste.**
6. **El AUC se mide sobre la señal cruda.**
7. **Toda calibración se publica con su línea base constante.**
8. **Un calibrador degenerado se declara; no se publica como resultado negativo genuino.**
9. **Toda cifra tiene artefacto de origen localizable.**
10. **Una prueba que no puede fallar no cuenta como prueba superada.**
11. **El mismo agente no evalúa ni aprueba su propia mejora.**
12. **No se simulan personas reales.**
13. **Una grilla declarada se ejecuta o no se declara.**
14. **El bootstrap no es validación externa.**
15. **Generalidad estructural no es generalización empírica.**

---

## 9. Línea base histórica utilizable

- La línea base comparable es **R04 / R04 reintento**, no R01 (artefactos de diseño) ni R02 (banco
  ambiguo deliberado con particiones traslapadas).
- R03 tiene la única integridad perfecta (**90/90**) y una lectura honesta que conviene imitar.
- R04 reintento tiene **135/135** de integridad verificada y reside en **V9**.
- Las cifras de integridad de R04 original **no se reutilizan** (tres generaciones).

**Fin del documento.**
