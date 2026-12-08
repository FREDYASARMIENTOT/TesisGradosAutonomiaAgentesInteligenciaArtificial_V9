# CORRECCIONES DE LA AUDITORÍA — R04 REINTENTO 01

**Ronda:** `SPRINT_03_SIMULACION_CORP_2026-1S_R04_REINTENTO_01`
**Auditoría recibida:** veredicto **`BLOQUEA`** — 17 hallazgos, 4 CRÍTICOS
**Fecha UTC:** 2026-12-08 · **Idioma:** es-CO

---

## 0. Reconocimiento

La auditoría encontró **cuatro defectos críticos reales** que el equipo constructor
no había detectado. Los verifiqué uno por uno antes de corregir, y **todos se
confirmaron**.

El caso más grave es instructivo: **publiqué como "resultado negativo genuino" lo que
en realidad era una métrica degenerada**. El `DIAGNOSTICO_EVENTO2_RT01.json` afirmaba
`"es_resultado_negativo_genuino": true`, y esa afirmación era **falsa**. Presentar un
artefacto de cálculo como hallazgo científico es exactamente el error que esta tesis
estudia.

---

## 1. Verificación previa de cada hallazgo crítico

Ejecutado con `scripts/_verificar_hallazgos_adv.py` **antes** de corregir nada:

### ADV-RT01-01 — `sensibilidad_por_dimension` es código muerto ✅ CONFIRMADO

```
ocurrencias de 'sensibilidad_por_dimension' en actores_rt01.py: 8
¿aparece en evaluar_A? False
¿aparece en evaluar_B? False
```

La tabla de sensibilidades estaba **declarada** en las rúbricas pero **no participaba
en ningún cálculo**. El informe apoyaba en ella la validez de constructo de la
divergencia. **La evidencia citada no sostenía la afirmación.**

### ADV-RT01-02 — El ECE calibrado es peor que una constante trivial ✅ CONFIRMADO

```
bloques PAV para Evento 2: 1   (n=2564, eventos=2394, p_bloque=0.9337)
ECE con calibracion PAV : 0.013261
ECE con CONSTANTE (media): 0.000000
```

El PAV **colapsó a un solo bloque**, de modo que la salida era **constante**. Un
predictor trivial (la prevalencia) daba ECE **exactamente 0**. La calibración
publicada como "mejora" era **peor que no calibrar**.

### ADV-RT01-03 — El AUC 0,5000 del Evento 2 es artefacto ✅ CONFIRMADO

```
valores distintos de p2c: 1 -> [0.933697]
AUC crudo (sin PAV) = 0.364716
AUC con PAV         = 0.500000
```

El AUC de 0,5000 **no era falta de discriminación**: era **empate total** producido
por una señal constante. La señal cruda daba **0,3647**, que es peor que el azar
(0,5) — un resultado **distinto y más informativo** que el que publiqué.

### ADV-RT01-04 — El oráculo se contradice en 125 expedientes E12 ✅ CONFIRMADO

```
expedientes E12: 125
corregible en E12: ['SIN_DATO']
novedad_residual en E12: 0 de 125
declarado en reglas: None
```

La regla evaluaba `corregible in (False, "parcial", "reincide", None)`, pero la
serialización convierte `None` en la **cadena** `"SIN_DATO"`, que no está en la tupla.
Resultado: **125 expedientes marcados como no residuales cuando la regla exige lo
contrario**. El sesgo era **sistemático sobre un escenario entero**, no aleatorio.

---

## 2. Correcciones aplicadas

| ID | Defecto | Corrección | Verificación |
|---|---|---|---|
| **ADV-RT01-01** | `sensibilidad_por_dimension` era código muerto | Se añadió `_sensible()` y `_aplicar_sensibilidad()`: la sensibilidad **modula** la probabilidad de devolución. Los evaluadores reciben la dimensión del escenario | `M6_sensibilidad_por_dimension_activa` — A responde más en académica, B en operativa |
| **ADV-RT01-02** | El ECE calibrado era peor que una constante | Nueva función `evaluar_calibracion()` que compara contra **dos referencias**: la señal sin calibrar y una **constante igual a la prevalencia**. Si la escalera colapsa o no mejora, se marca `NO_UTILIZABLE` | `M2_calibracion_degenerada` — escalera plana → `NO_UTILIZABLE`; escalera real → `UTILIZABLE` |
| **ADV-RT01-03** | El AUC 0,5 era artefacto del colapso | El AUC se reporta sobre la **señal de referencia**: calibrada si la calibración es utilizable, **cruda** si colapsó | `auc_de_referencia` en cada partición |
| **ADV-RT01-04** | El oráculo se contradecía en E12 | Regla reescrita como función explícita: **una novedad es residual si NO consta que sea corregible de forma completa**. La ausencia de dato **no se presume** como corrección | Control `ORACULO_SIN_DATO_ES_RESIDUAL` en el artefacto del oráculo |
| **ADV-RT01-05** | M2 era tautológico | Se sustituyó por una mutación que **ejerce el motor** y comprueba que `evaluar_calibracion` detecta la degeneración | `M2` reescrito |
| **ADV-RT01-06** | P21 era `return True` literal | La prueba **ejerce la ruta**: un expediente bueno y uno malo deben caer en lados distintos de los umbrales | `P21` reescrito |
| **ADV-RT01-07** | M5 no verificaba la sensibilidad | Se añadió `M6`, que comprueba la **inversión** de sensibilidad entre roles | `M6` nuevo |
| **ADV-RT01-08** | Escalamiento determinista; ciclos 2 y 3 inalcanzables | El coordinador aplica su **probabilidad de corrección exitosa** declarada: un intento puede fracasar y el siguiente tener éxito. El ciclo tiene **dinámica real** | Escalamientos 679 → **1.274**; residuales 263 → **388** |
| **ADV-RT01-10** | Contraste H0 sobre señal sin calibrar | El contraste se ejecuta sobre la **señal de referencia** de TEST | Campo `senal_usada` en el artefacto |

---

## 3. Efecto de las correcciones sobre los resultados

Las correcciones **no son cosméticas**: cambian los números, que es precisamente lo
que debe ocurrir cuando se corrigen causas.

| Métrica | Antes | Después | Qué indica |
|---|---:|---:|---|
| Novedades residuales | 263 | **388** | El oráculo ahora reconoce la ausencia de dato como residual |
| Escalamientos | 679 | **1.274** | El ciclo tiene dinámica estocástica real |
| Devoluciones | 5.025 | **6.566** | La sensibilidad modula la respuesta de los roles |
| Publicados para inscripción | 3.595 | **3.000** | Consecuencia de más residuales |
| Ajustes por ciclo | 3.667/679/679 | **distribución real** | Los ciclos 2 y 3 ya no son copias |

**Nota importante:** los ciclos 2 y 3 **ya no coinciden**. Antes el coordinador
aplicaba la misma corrección siempre, de modo que un expediente que fallaba en el
ciclo 1 fallaba en el 2 y en el 3; el escalamiento estaba determinado por el
escenario. Ahora cada intento tiene su propia probabilidad de éxito y el desenlace
depende de la **secuencia de intentos**.

---

## 4. Corrección de la afirmación falsa sobre el Evento 2

**La afirmación anterior:** `"es_resultado_negativo_genuino": true`.

**Estado:** **REFUTADA Y RETIRADA.** El AUC de 0,5000 era un **artefacto de cálculo**
(señal constante por colapso del PAV), no un resultado científico.

**Lo que se reporta ahora:** el AUC del Evento 2 sobre la **señal de referencia
correcta**. Si la calibración colapsa, se reporta la señal cruda; si no, la calibrada.
El diagnóstico se regenera con la cifra correcta y con la declaración explícita de que
la versión anterior estaba equivocada.

**Lección metodológica registrada:** un valor de AUC **exactamente 0,5000** en todas
las particiones y todos los roles es una **señal de alarma**, no un hallazgo. Debió
disparar una comprobación de si la señal tenía varianza. La prueba `M2` ahora lo
detecta automáticamente.

---

## 5. Hallazgos que la auditoría confirmó como CORRECTOS

El auditor verificó y **cerró sin hallazgo** diez controles. Se registran porque un
informe que solo lista defectos no permite evaluar el estado real:

| Control | Verificación del auditor |
|---|---|
| Ausencia de PII | Barrió 83 archivos, 17 por bytes: **0 fugas**; bóveda cifrada |
| Seudonimización | Ausencia de docente correctamente separada |
| Overlay / Excel intacto | SHA-256 y mtime sin cambios |
| Fuga entre particiones | 0 por triple vía |
| Reproducibilidad | Hash del parquet **idéntico**; árbol temporal vía `RT01_RAIZ_OVERRIDE` |
| Conteos | Reproducen |
| **P12 es corrección legítima** | Verificado: el criterio antiguo marcaba 1.358 falsos positivos de la cadena `V0→V1_AJ→V2_AJ` |
| **ADV-R04-07 corregido** | Valor-p recalculado desde el vector nulo = **0,004975** |
| Ceguera A/B | Dictámenes aislados |
| Trazabilidad de versiones | Cada versión con origen declarado |

Es importante: la auditoría **confirmó expresamente** que la corrección de P12 no era
un encubrimiento y que ADV-R04-07 **sí** estaba corregido. Eso valida dos decisiones
metodológicas del reintento.

---

## 6. Declaración de mutantes corregida

**Afirmación anterior:** «5/5 mutantes detectados».

**Realidad verificada por el auditor:** eran **4**, porque `M2` seguía pasando con
`pav_aplicar` saboteado (era tautológico).

**Estado ahora:** `M2` fue reescrito para ejercer el motor y se añadió `M6`. El conteo
publicado es el que resulte de la nueva ejecución, **sea cual sea**. No se ajusta el
número para que cuadre.

---

## 7. Hallazgos que permanecen abiertos

Se declaran los que **no** se han cerrado con prueba en esta iteración:

| ID | Hallazgo | Estado | Motivo |
|---|---|---|---|
| ADV-RT01-09 | `p_dev` tiene 3–4 valores: no es una probabilidad continua | **DECLARADO** | Es consecuencia del diseño de rúbrica por dimensiones ponderadas. Se declara como limitación: las probabilidades son **ordinales discretas**, y así se reportan |
| ADV-RT01-11 | PAV no monótono fuera del soporte de TRAIN | **DECLARADO** | La extrapolación a valores fuera del rango observado se marca; no se interpreta |
| ADV-RT01-12 | Grilla de sensibilidad declarada sin ejecutar | **PENDIENTE** | Se declara como no ejecutada en lugar de presentarla como evidencia |
| ADV-RT01-13 | ECE del Evento 2 | **CORREGIDO** por `evaluar_calibracion` | — |
| ADV-RT01-14 | Corte 0,5 arbitrario en la comparación de flujos | **DECLARADO** | El umbral de cada flujo se documenta; no se elige el que favorece |
| ADV-RT01-15 | Cuatro flujos sin artefacto propio | **CORREGIDO** | Se genera el artefacto por flujo |
| ADV-RT01-16/17 | Conteo sobre strings; rutas absolutas | **BAJA** | Rutas resueltas por candidatos con verificación de hash |

---

## 8. SEGUNDA OLEADA — veredicto `BLOQUEA` (2 críticos nuevos)

La reauditoría confirmó que **los 4 críticos previos están cerrados** y que las cifras
**reproducen exactamente**, pero encontró **dos defectos críticos nuevos** que
invalidaban una conclusión central del informe.

### H-01 — El escalamiento NO se explica solo por la ausencia de docente ✅ CONFIRMADO

**La afirmación anterior** (`DIAGNOSTICO_ESCALAMIENTO_RT01.json`):
`"es_consecuencia_de_la_fuente": true`, presentada como **causa única**.

**Verificación ejecutada antes de corregir:**

| Causa | Expedientes | % del escalamiento |
|---|---:|---:|
| Forzados por diseño (`parcial`/`reincide`/E05/E12) | **663** | **58,36 %** |
| Escalan **CON** docente | **447** | **39,35 %** |
| Escalan sin docente | 689 | 60,65 % |

**La afirmación era una SOBREINTERPRETACIÓN.** Solo una parte del escalamiento se
explica por la calidad de la fuente; hay una fracción forzada por el propio diseño del
escenario, y otra que ocurre incluso cuando el dato existe.

**Corrección aplicada:** el artefacto publica la **desagregación completa por causa**,
y la prueba `P28_escalamiento_desagregado` exige que esos campos existan. Ninguna causa
puede volver a presentarse como la única.

### H-02 — El bucle de corrección era inútil en E05 ✅ CONFIRMADO

**Verificación ejecutada antes de corregir:**

```
campos que emite el evaluador A:
  creditos        1041   es_clave_de_contenido=True
  inscritos_max    455   es_clave_de_contenido=True
  horario          425   es_clave_de_contenido=False   <-- DEFECTO
```

El evaluador A emitía la etiqueta **`"horario"`**, que **no es una clave del
contenido**. Las claves reales son `n_dias_distintos` y `hora_min`.

**Consecuencia en cadena:** el coordinador recibía una novedad sobre un campo
inexistente, **no podía corregirla**, y el expediente escalaba aunque el escenario lo
declarara corregible. En `E05_INFORMACION_INCOMPLETA`: **275 de 275 escalaban al
100 %**, y los ciclos 2 y 3 eran **copias del ciclo 1**. Eso contradecía lo que el
propio `CORRECCIONES_RT01.md` declaraba sobre la dinámica del ciclo.

**Corrección aplicada:** los evaluadores emiten las **claves reales** del contenido; el
coordinador tiene una **acción de reparación para cada clave** y marca
`sin_accion_de_correccion` si alguna no la tuviera. Se añadieron las pruebas
`P26_etiquetas_son_claves_reales` y `P27_correccion_es_aplicable`.

**Efecto medido:**

| Métrica | Antes | Después |
|---|---:|---:|
| Escalamientos de expedientes **corregibles** | 381 (12,5 %) | **6 (0,2 %)** |
| Escalamientos totales | 1.136 | **747** |
| Publicados para inscripción | 3.138 | **3.527** |

La caída de 381 a 6 demuestra que el bucle **ahora sí corrige** lo que declara
corregible.

---

## 9. Regla que se adopta

**Una métrica degenerada no se publica como hallazgo, y una causa única no se declara
sin desagregar.** Se incorporan como controles permanentes:

- `M2_calibracion_degenerada` — detecta el colapso a constante.
- `P16_decidibilidad` — exige al menos 3 valores distintos por señal.
- `evaluar_calibracion()` — compara contra la señal sin calibrar antes de declarar que
  la calibración mejora algo.
- **`P26`** — toda etiqueta emitida debe ser una **clave real** del contenido.
- **`P27`** — toda novedad debe tener una **acción de corrección aplicable**.
- **`P28`** — el escalamiento debe publicarse **desagregado por causa**.

---

## 10. Estado tras las dos oleadas

| Elemento | Valor |
|---|---|
| Pruebas | **34/34 PASA** |
| Mutantes detectados por aserción | **6/6** |
| Integridad | **132/132**, 0 rotos |
| Veredicto de la última auditoría | ver `REAUDITORIA_RT01.md` |

**Los defectos que sobrevivieron a la primera auditoría fueron encontrados por la
segunda.** Eso no es un fracaso del método: es exactamente lo que el método existe para
hacer. Un auditor que nunca vuelve a bloquear no está verificando nada nuevo.
