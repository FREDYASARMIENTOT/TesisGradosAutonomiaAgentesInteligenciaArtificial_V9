# INFORME DE AUDITORÍA ADVERSARIAL — R04 REINTENTO 01

**Agente:** `AGENTE_ADVERSARIAL_R04_REINTENTO`
**Ronda auditada:** `SPRINT_03_SIMULACION_CORP_2026-1S_R04_REINTENTO_01`
**Fecha UTC:** 2026-12-08
**Idioma:** es-CO · **Política:** DSH-ES-GLOBAL-001
**Función:** refutar, no confirmar. No se implementó ninguna corrección.

---

## VEREDICTO

# `BLOQUEA`

Fundamento: **cuatro defectos de severidad CRÍTICA** afectan directamente la
validez de las cifras centrales del reintento. Las cifras se **reproducen bit a
bit**, pero **no significan lo que el informe dice que significan**. No es un
problema de reproducibilidad: es un problema de **interpretación declarada
contra mecanismo real**.

| # | Hallazgo crítico | Por qué bloquea |
|---|---|---|
| ADV-RT01-01 | La divergencia A/B **no** proviene de `sensibilidad_por_dimension`: es **código muerto** | El informe declara una predicción falsable que el motor nunca evalúa |
| ADV-RT01-02 | El **ECE calibrado es peor que un calibrador constante trivial** | El titular «0,4097 → 0,0175» se invierte: la constante logra 0,0082 |
| ADV-RT01-03 | El **AUC del Evento 2 (0,5000) es un artefacto de calibración**, no un resultado negativo | El PAV colapsa a **un solo bloque**; la señal cruda da 0,3647 |
| ADV-RT01-04 | El **oráculo contradice su propia regla** en 125 expedientes E12 | El Evento 2 arrastra 125 etiquetas mal derivadas |

---

## 1. Alcance y método

Se auditaron **15 frentes** de ataque sobre 8 scripts, 25 artefactos de datos y
3 informes. Toda cifra citada fue **recalculada por el auditor** desde los
artefactos crudos; ninguna se tomó del informe del constructor.

**Regla de evidencia aplicada:** cada hallazgo lleva ruta, valor y reproducción.
Lo que no pudo verificarse se declara `NO_VERIFICABLE` en lugar de suponerse.

**Restricción respetada:** no se modificó nada fuera de `09_AUDITORIA_ADVERSARIAL/`.
La re-ejecución de `estadistica_rt01.py` se hizo con `RT01_RAIZ_OVERRIDE` sobre un
árbol temporal, de modo que los artefactos originales quedaron intactos
(verificado: el hash del parquet original no cambió).

---

## 2. Lo que SÍ está bien (verificado, no cortesía)

Enunciar solo defectos sería deshonesto. Estos controles **resistieron el ataque**:

### 2.1 PII — limpio (ADV-RT01-20, cerrado)

Extraje **por mi cuenta** 1.193 nombres y 1.193 documentos reales del Excel
oficial, y barrí **83 archivos** —incluidos **17 binarios** (`.parquet`, `.pyc`)
por bytes, sin las exclusiones que usa P01. Resultado: **0 fugas**.

La bóveda `_BOVEDA_R04_REINTENTO01` está correctamente cifrada:
`TABLA_CORRESPONDENCIA_RT01.json.enc` no tiene cabecera JSON plana y contiene
**0** de los 2.386 candidatos en claro.

### 2.2 Seudonimización — correcta (ADV-RT01-21, cerrado)

`control_ausencia_docente` declara `filas_ausente = nulos_en_fuente = 15832`,
`coincide = true`, y `tokens_hmac_que_parecen_ausencia = []`. Verifiqué que
`DOC_SIN_ASIGNAR` es una **constante explícita** y que ningún token HMAC colisiona
con el patrón de ausencia. 1.193 docentes reales distintos, 15.832 ausencias. Correcto.

### 2.3 Separación original/overlay — correcta (ADV-RT01-22, cerrado)

El overlay tiene 4.498 registros, **todos** con `is_synthetic` (0 sin marca), y
`BANCO_BASE` **no** está marcado sintético — que es la semántica correcta: la base
es real, el overlay es sintético. El Excel original **no fue modificado**:
SHA-256 recalculado = `47d76e67…46e1b0`, idéntico al declarado, con `mtime`
del 2026-10-14, **anterior** a la ronda.

### 2.4 Fuga entre versiones y particiones — 0, recalculado (ADV-RT01-23, cerrado)

Mi recálculo independiente confirma **0 unidades, 0 expedientes y 0 versiones** en
dos particiones. Mapeé las 15.859 versiones a particiones vía `expediente_id`:
ninguna cruza. El agrupamiento por unidad **funciona**.

### 2.5 Reproducibilidad — bit a bit (ADV-RT01-24, cerrado)

Re-ejecuté `estadistica_rt01.py` completo en árbol temporal. **Todas** las métricas
coinciden y el hash del parquet es **idéntico**:

| Métrica | Publicado | Reproducido |
|---|---|---|
| AUC TEST flujo | 0,771422 | **0,771422** |
| AUC TEST A / B | 0,732467 / 0,625981 | **idénticos** |
| ECE TEST flujo | 0,017487 | **0,017487** |
| valor-p H0 | 0,004975 | **0,004975** |
| SHA-256 parquet | `f6760277…cd99d` | **`f6760277…cd99d`** |

### 2.6 Conteos declarados — todos exactos (ADV-RT01-25, cerrado)

4.274 / 15.859 / 5.025 / 5.025 / 5.025 / 341 / 679: **coinciden al dígito**.
14,2022 % y 85,7978 % también.

### 2.7 P12 — corrección legítima, **no** encubrimiento (ADV-RT01-26, cerrado)

Verifiqué específicamente esta sospecha. El criterio **antiguo** (comparar
conjuntos globales de orígenes y derivadas) marcaba **1.358** intersecciones —
falsos positivos, porque en la cadena `V0→V1_AJ→V2_AJ` la derivada del ciclo 1
**es necesariamente** el origen del ciclo 2. El criterio nuevo es el correcto.
Comprobé que **0 ajustes** sobrescriben su origen y que **0 versiones derivadas**
tienen dos orígenes. **La corrección es legítima.**

### 2.8 Contraste H0 — ADV-R04-07 **realmente corregido**

El valor-p empírico se **recalcula** desde el vector nulo crudo publicado
(200 réplicas) y da exactamente 0,004975. El vector es **reproducible** con la
semilla declarada. El artefacto publica el máximo nulo **solo como información
descriptiva** y declara `criterio_de_rechazo = "valor_p < 0.05"`. La corrección
es real, no cosmética.

---

## 3. Hallazgos

### ADV-RT01-01 — CRÍTICA · `sensibilidad_por_dimension` es código muerto

**Componente:** `scripts/actores_rt01.py`

**Descripción.** El informe presenta como **predicción falsable central** la tabla
de sensibilidades (A: académica 0,95 / operativa 0,55; B: académica 0,50 /
operativa 0,95) y afirma que la asimetría observada «coincide exactamente con lo
predicho». **Esa tabla nunca se evalúa.** `evaluar_A` y `evaluar_B` **no leen**
`sensibilidad_por_dimension`, ni el escenario, ni siquiera el umbral:

```
sensibilidad_usada_en_evaluar_A: false
sensibilidad_usada_en_evaluar_B: false
escenario_usado_en_evaluar_A:    false
umbral_usado_en_evaluar_A:       false
firmas: evaluar_A(ev: dict) -> dict      <- sin parámetro escenario
```

La divergencia surge de que cada rúbrica **consulta campos de evidencia distintos**
(A mira `creditos`/`hora_min`; B mira `n_docentes`/`capacidad_max`). Eso **sí** es
criterio, y es defendible. Lo indefendible es **atribuir** el resultado a una
sensibilidad numérica que no participa.

**Prueba de que es código muerto:** el barrido del umbral de A de 0,30 a 0,70
(9 valores) devuelve **kappa = 0,091002 idéntico** en los 9 casos, porque
`p_dev_A` solo toma 3 valores (0,0 / 0,2 / 0,75) y todos caen del mismo lado.

**Riesgo metodológico.** El capítulo de validez de constructo de la tesis se apoya
en una predicción que el motor no implementa. Un jurado que pida la traza
«sensibilidad declarada → decisión» no la encontrará.

**Corrección exigida.** O bien (a) implementar la sensibilidad como factor real en
el score, o bien (b) eliminar la tabla del informe y **reformular** la predicción
como «campos de evidencia disjuntos por rol», que es lo que el código hace.
Ambas son aceptables; mantener la tabla como está, no.

**Aceptación.** El informe no puede afirmar correspondencia con
`sensibilidad_por_dimension` mientras `grep sensibilidad_por_dimension scripts/*.py`
solo devuelva definiciones y volcados, nunca lecturas en una decisión.

---

### ADV-RT01-02 — CRÍTICA · El ECE calibrado es peor que una constante trivial

**Componente:** `scripts/estadistica_rt01.py` (`corp_evento`, `pav_*`)

**Descripción.** El titular «ECE TEST 0,4097 → 0,0175» se presenta como evidencia
de que «la calibración generaliza fuera de muestra». **Falso como argumento.**
Un calibrador **constante** que predice la prevalencia de TRAIN (0,722699) para
todo TEST logra:

| Calibrador | ECE TEST | Brier TEST | AUC TEST |
|---|---:|---:|---:|
| Señal cruda | 0,409696 | 0,384318 | 0,752392 |
| **PAV (declarado)** | **0,017487** | 0,156588 | 0,771422 |
| **Constante trivial** | **0,008190** | 0,204053 | 0,500000 |

**El ECE del PAV (0,0175) es más del doble del trivial (0,0082).** El PAV mejora
sobre la señal cruda, sí, pero **no supera al calibrador más tonto posible**. Un
ECE bajo por sí solo no acredita calibración cuando el evento tiene prevalencia
0,72 y la escalera produce **4 valores discretos**.

**Riesgo metodológico.** El ECE está premiando la **granularidad**, no la
calibración. Con prevalencia alta, predecir cerca de la media acierta mucho sin
discriminar nada. El informe usa el ECE como «condición de éxito CORP» (§12.5)
sin este contraste.

**Corrección exigida.** Reportar el **ECE de la constante trivial** como línea base
obligatoria junto a cada ECE calibrado, y añadir el **Brier Skill Score** frente a
esa base. Bajo esa vara, el PAV sí gana en Brier (0,157 vs 0,204) — pero debe
decirse así, no por el ECE.

**Aceptación.** Todo ECE calibrado publicado viene acompañado del ECE de la
constante y de la afirmación explícita de si lo supera.

---

### ADV-RT01-03 — CRÍTICA · El AUC del Evento 2 es un artefacto del PAV

**Componente:** `06_ESTADISTICA/corp/CORP_RT01.json` · `10_INFORMES/INFORME_CORP_COMPLETO.md` §6

**Descripción.** El informe declara AUC **0,5000 exacto** en las 4 particiones y
3 roles, y lo interpreta como «discriminación nula… resultado negativo genuino».
**El 0,5000 no mide la señal: mide un colapso del calibrador.**

Al ajustar el PAV sobre el Evento 2 en TRAIN, los bloques salen casi todos en 0 y
la aplicación a TEST produce **un único valor**:

```
bloques evento2 (TRAIN): [0.933697]        <- UN SOLO BLOQUE
valores calibrados en TEST: [0.933697]     <- CONSTANTE
AUC calibrado = 0.5                        <- empate total, por construcción
AUC con la señal cruda = 0.364716
```

`auc()` devuelve 0,5 cuando todas las predicciones empatan. **El 0,5000 es la firma
matemática de una constante, no un hallazgo empírico.** La señal cruda da 0,3647
—**por debajo de 0,5**, es decir, invertida—, que es una afirmación distinta y más
informativa: mayor `p_dev` se asocia a **no** estar listo.

**El constructor declara lo contrario de forma explícita.** En
`06_ESTADISTICA/corp/DIAGNOSTICO_EVENTO2_RT01.json` figuran:

```json
"es_defecto_de_calculo": false,
"es_resultado_negativo_genuino": true,
"estado": "DECLARADO_COMO_RESULTADO"
```

Mi recálculo refuta ambos campos. El 0,5000 **es** un defecto de cálculo —de
calibración, no de la señal— y **no** es un resultado negativo genuino.

**Riesgo metodológico.** Es el defecto más grave del reintento: **una métrica
degenerada se presenta como resultado científico**, y además se usa para justificar
una sección entera («por qué NO se corrige») y la limitación L6. La honestidad
declarada en §6.3 se apoya en un número que no mide lo que se dice.

**Corrección exigida.** Publicar el AUC del Evento 2 **sobre la señal cruda**
(0,3647) y declarar explícitamente que el PAV colapsa a una constante. Si la
escalera de un evento degenera, debe reportarse `NO_CALIBRABLE` en lugar de
publicar 0,5.

**Aceptación.** `CORP_RT01.json` no puede contener un AUC de 0,5 exacto sin un
campo adyacente que declare `calibrador_degenerado: true` y el AUC crudo.

---

### ADV-RT01-04 — CRÍTICA · El oráculo contradice su propia regla en 125 expedientes

**Componente:** `scripts/escenarios_rt01.py` líneas 400–402 · `Y_ORACULO_SINTETICO_R04.parquet`

**Descripción.** La regla declarada para `novedad_residual` es:

```python
por_exp["novedad_residual"] = por_exp["corregible"].apply(
    lambda x: True if x in (False, "parcial", "reincide", None) and x is not True else False)
```

Pero `corregible` se **serializó a texto** antes (línea 360-363), de modo que
`E12_CASO_LIMITROFE` —que declara `corregible = None`, **no corregible**— llega a
la regla como el string `"SIN_DATO"`, que **no está** en la tupla. Resultado:

- **125 expedientes E12** obtienen `novedad_residual = False`
- La regla declarada exige `residual = True` para ellos (no son corregibles)
- **125 falsos positivos** de «lista para publicar» contaminan el Evento 2

Confirmado: `corregible` en el parquet vale `{True: 3050, SIN_DATO: 961, parcial: 153, reincide: 110}`;
E12 tiene `residual = 0` de 125 cuando debería tener 125.

Además, el Evento 1 de E12 también se marca `requiere_devolucion = False`, mientras
E12 **sí genera 123 devoluciones** en la ejecución — porque el flujo decide por
umbral, no por el oráculo. El oráculo y el flujo **discrepan en 125 casos**.

**Riesgo metodológico.** El oráculo es la **referencia de verdad** de todo el CORP.
Una regla que no se cumple en 125 de 4.274 expedientes (2,9 %) significa que las
métricas del Evento 2 se miden contra etiquetas mal derivadas. Que el error sea
**sistemático** (un escenario completo) y no aleatorio lo hace peor: sesga en una
dirección conocida.

**Corrección exigida.** Comparar `corregible` con su valor **original** (no
serializado) o normalizar `"SIN_DATO"` de vuelta a `None` antes de la regla.
Re-emitir `Y_ORACULO_SINTETICO_R04.parquet` y recalcular el Evento 2.

**Aceptación.** Un test que verifique, para los 15 escenarios, que `novedad_residual`
del parquet coincide con `ESCENARIOS[esc].corregible is not True` sobre el valor
tipado. Debe cubrir E12 explícitamente.

---

### ADV-RT01-05 — ALTA · M2 es un mutante tautológico (no detecta nada)

**Componente:** `scripts/pruebas_rt01.py` líneas 352–359

**Descripción.** El mutante «escalera plana» construye bloques **todos en 0,5** y
luego afirma que la salida es constante. **Es cierto por construcción:**
`pav_aplicar` devuelve `ys[idx]`, así que si todos los `ys` valen 0,5 la salida es
constante **aunque el motor esté roto**.

Lo demostré: con un `pav_aplicar` **saboteado** que ignora los bloques y devuelve
siempre 0,5, la aserción **sigue pasando** (`sigue_pasando_con_motor_saboteado: true`).
El mutante mide una propiedad del propio mutante, no del motor.

**Corrección exigida.** El mutante debe **mutar el motor**: p. ej. reemplazar la
fusión PAVA por «no fusionar nunca» y exigir que la monotonía **se rompa**, sobre
datos donde la violación existe.

**Aceptación.** Todo mutante debe **fallar** cuando se sabotea la función vigilada.

---

### ADV-RT01-06 — ALTA · P21 es literalmente `return True`

**Componente:** `scripts/pruebas_rt01.py` líneas 288–290

```python
def p21_umbrales():
    c = json.loads(...)
    return True, "umbrales declarados por rúbrica: A=0.45 B=0.55 ..."
```

Detectado por análisis AST: es la **única** prueba con `return True` literal. No
puede fallar bajo ninguna circunstancia; el `json.loads` ni siquiera se usa.
Cuenta en el «30/30 PASA».

**Corrección exigida.** Verificar de verdad: que los umbrales usados en
`workflow_rt01.py` y `acuerdo_rt01.py` coincidan con los declarados en las rúbricas
y que **no** se hayan ajustado tras ver resultados (comparar con
`SENSIBILIDAD_PERFILES.json`).

**Aceptación.** Ninguna prueba puede tener `return True` literal; un test AST
automatizado debe rechazarlo.

---

### ADV-RT01-07 — ALTA · M5 no verifica sensibilidad real; el motor no discrimina diferencias sutiles

**Componente:** `scripts/pruebas_rt01.py` líneas 378–391

**Descripción.** M5 compara el caso perfecto (`score 1.0000`) contra el caso
totalmente vacío (`score 0.3750`). Es el par **más fácil posible**. Probé un par
sutil sobre el mismo motor:

```
B con hora_max = "21:30"  -> score 1.0
B con hora_max = "18:00"  -> score 1.0
discrimina_sutil: false
```

El motor **no distingue** un horario operable de uno fuera de rango — pese a que
`D2_consistencia_operativa` existe justamente para eso y `hora_max < "22:00"` se
evalúa. La comparación de strings `"21:30" < "22:00"` es lexicográfica, no
temporal, y con `hora_max=""` (vacío) el resultado es `"" < "22:00" = True`.
El hallazgo E07 depende de una comparación de cadenas frágil.

**Corrección exigida.** M5 debe usar pares que difieran en **un solo campo** y
verificar discriminación. `hora_max` debe compararse como hora parseada, no como
string.

**Aceptación.** Existe un mutante que altera solo `hora_max` de 18:00 a 21:30 y la
aserción detecta el cambio de score.

---

### ADV-RT01-08 — ALTA · E05 y E14 se fuerzan al techo de ciclos: el escalamiento es determinista

**Componente:** `scripts/workflow_rt01.py` · `RESULTADOS_FINALES.jsonl`

**Descripción.** Los 679 escalamientos **no** son un resultado conductual: son
**exactamente** la suma de tres escenarios que nunca se corrigen.

| Escenario | n | ciclos | escalamiento |
|---|---:|---|---:|
| E05_INFORMACION_INCOMPLETA | 275 | **[3] siempre** | 275 |
| E14_CORRECCION_PARCIAL | 153 | **[3] siempre** | 153 |
| E15_REINCIDENCIA | 110 | **[3] siempre** | 110 |
| **Total** | **538** | | **538** |

Más 141 de otros escenarios = 679. La `n_ciclos` media de E05, E14 y E15 es
**3,000 exacto**: el 100 % de sus casos agota el ciclo.

**Causa.** El ajuste no modifica la evidencia que dispara la devolución. Para E05
`n_dias_distintos=0` y `hora_min=None`; el coordinador restaura `n_dias_distintos=1`
y `hora_min="07:00"`… pero `novedades_union` incluye campos que el bucle no
re-evalúa correctamente, y E14/E15 están **diseñados** para no corregir. El
resultado es que «15,89 % con novedades residuales» es una **tautología del diseño**,
no un hallazgo.

Además, `n_ciclos ∈ {0, 1, 3}`: **nunca vale 2**. Un ciclo intermedio es
**inalcanzable**, lo que revela que la máquina de estados no modela el ciclo 2.

**Corrección exigida.** Declarar que el escalamiento de E05/E14/E15 es
**determinista por construcción** y no estimar con él ninguna tasa institucional.
Investigar por qué el ciclo 2 es inalcanzable.

**Aceptación.** El informe separa «escalamiento forzado por diseño» (538) de
«escalamiento emergente» (141) y explica el ciclo 2 ausente.

---

### ADV-RT01-09 — ALTA · `p_dev` no es una probabilidad: 3 y 4 valores discretos

**Componente:** `scripts/actores_rt01.py`

`p_dev_A` toma **3 valores** (0,0: 2.229 · 0,75: 1.873 · 0,2: 172) y `p_dev_B`
**4**. La variable se presenta como «probabilidad» en todo el CORP, la calibración
y las figuras de confiabilidad. Con 3 valores, un diagrama de confiabilidad de 10
bins es **ininterpretable** — y de hecho `pav_ajustar` colapsa por eso.

**Corrección exigida.** Renombrar como «señal ordinal de rúbrica» o producir una
probabilidad continua. Si se mantiene el nombre, el informe debe advertir que solo
hay 3–4 niveles.

**Aceptación.** `INFORME_PROBABILIDADES_RT01.json` declara `n_valores_distintos` por
variable y el informe no usa la palabra «probabilidad» sin esa salvedad.

---

### ADV-RT01-10 — ALTA · El contraste H0 se hace sobre la señal SIN calibrar

**Componente:** `scripts/estadistica_rt01.py` líneas 474–477

```python
contraste = contraste_permutacion(
    df.loc[m_te, "y_dev"]..., df.loc[m_te, "p_dev_FLUJO"].values)   # sin calibrar
```

El AUC observado del contraste es **0,752392** (crudo), mientras el titular del
informe es **0,771422** (calibrado). El informe §7 declara «AUC observado 0,7524»
en su propia tabla, pero el resumen ejecutivo y la conclusión citan 0,7714 como el
resultado del contraste. **Son dos números distintos presentados como uno.**

**Corrección exigida.** Unificar: o el contraste usa la señal calibrada, o el
informe declara explícitamente que el contraste se hizo sobre la señal cruda.

**Aceptación.** La cifra del contraste en el resumen coincide con la de la tabla §7.

---

### ADV-RT01-11 — MEDIA · `pav_aplicar` no conserva el orden entre ajuste y aplicación

**Componente:** `scripts/estadistica_rt01.py` líneas 229–254

`pav_ajustar` ordena bloques por `(hi, lo)` y `pav_aplicar` por `p_min`, y las
fronteras se calculan como **punto medio** entre `xe[i]` y `xs[i+1]`. Con los
bloques del Evento 1:

```
rangos: [1e-06] [4.6e-04] [1.7e-03–2.0e-03] [0.444–0.776]
fronteras: 0.000231 · 0.001095 · 0.223082
```

Un valor crudo de 0,2231 cae en el bloque 4 (p=0,9037) y uno de 0,4442 también.
**Todos los valores del rango (0,2231 ; 0,4440) —que no existen en TRAIN pero sí
pueden existir en TEST— se mapean a 0,9037**, aunque estén muy por debajo del
`p_min` real del bloque. Es una extrapolación silenciosa por el punto medio.

En TEST no se materializa (0 inversiones de 143.087 pares), pero **la función no
garantiza monotonía fuera del soporte de TRAIN**. El AUC calibrado (0,7714) difiere
del crudo (0,7524) precisamente porque la escalera **no es una función monótona
estricta del score**: reagrupa empates y reordena dentro de los bloques.

**Corrección exigida.** Documentar que la escalera **no preserva el AUC** y que el
AUC calibrado **no es comparable** con el crudo. Reportar el AUC siempre sobre la
señal cruda; usar la escalera **solo** para ECE/Brier.

**Aceptación.** El informe declara que AUC y calibración se miden sobre magnitudes
distintas y no los presenta en la misma tabla como si fueran comparables.

---

### ADV-RT01-12 — MEDIA · `SENSIBILIDAD_PERFILES.json` es una grilla declarada que nunca se ejecuta

**Componente:** `03_ACTORES_SIMULADOS/perfiles/SENSIBILIDAD_PERFILES.json`

Se genera una grilla de 9 combinaciones (±0,10 en umbrales) y se declara que «se
reporta el efecto de cada variación». **Ningún artefacto reporta efecto alguno**:
el archivo contiene las combinaciones pero ninguna métrica resultante. El informe
§6 remite a ese archivo como si contuviera resultados.

Mi barrido de umbrales confirma que **las 9 combinaciones darían kappa idéntico**
(la señal es discreta y los umbrales no cruzan ningún nivel). Es decir: la grilla
es **inútil por diseño** y su declaración sugiere una robustez que no se probó.

**Corrección exigida.** Ejecutar la grilla y publicar el efecto, o eliminar la
afirmación de robustez.

**Aceptación.** `SENSIBILIDAD_PERFILES.json` contiene, por combinación, las
métricas resultantes; o el informe deja de invocarla.

---

### ADV-RT01-13 — MEDIA · El Evento 2 tiene prevalencia 0,9385 y se mide con ECE

**Componente:** `INFORME_CORP_COMPLETO.md` §6

Con prevalencia 0,9385 y `n_positivos = 607` de 641 en TEST, un clasificador
constante que diga «lista» siempre acierta el **94,7 %**. El ECE publicado
(0,6421 → 0,0133) vuelve a ser un artefacto de granularidad, igual que ADV-RT01-02.
El informe §6.4 afirma que «un sistema puede estar bien calibrado y no discriminar»,
pero el ECE de 0,0133 **no acredita calibración** en un evento con esa prevalencia.

**Corrección exigida.** Añadir la línea base constante también en el Evento 2.

**Aceptación.** Igual que ADV-RT01-02.

---

### ADV-RT01-14 — MEDIA · `d4` usa `pct_activo` como si fuera calidad, y B lo vuelve bloqueante

**Componente:** `scripts/actores_rt01.py` líneas 198 y 255

En A, `d4 = ev["activo"]` (fracción de actividades activas) entra con peso 0,20; en
B, `d4 = 1.0 if ev["activo"] > 0.5 else 0.0` es **bloqueante**. Un grupo con 51 %
de actividades activas recibe 1,0 en B —tratado como perfectamente disponible— y
0,51 en A. El umbral 0,5 es un corte duro arbitrario sin justificación en la fuente.
E11 (`pct_activo = 0.0`) siempre dispara, pero cualquier valor intermedio se trata
de forma discontinua.

**Corrección exigida.** Justificar el corte 0,5 o sustituirlo por una función
continua; declararlo como `REGLA_SIMULADA_NO_VERIFICADA`.

**Aceptación.** La regla del 0,5 aparece marcada como no verificada en la rúbrica B.

---

### ADV-RT01-15 — BAJA · `novedades_atendidas` cuenta cambios textuales, no correcciones efectivas

**Componente:** `scripts/workflow_rt01.py` líneas 186–187

`novedades_atendidas` cuenta `c["valor_nuevo"] != c["valor_anterior"]` sobre
**strings**. Para E14/E15 se reasigna `valor_nuevo = valor_anterior` y se cuenta
como no atendida (correcto), pero para correcciones donde el valor pasa de `"None"`
a `"3.0"` se cuenta como atendida aunque el campo siguiera ausente. La métrica es
frágil por comparar representaciones.

**Corrección exigida.** Comparar valores tipados antes de serializar.

**Aceptación.** La métrica se recalcula sobre valores nativos.

---

### ADV-RT01-16 — BAJA · Los scripts contienen rutas absolutas de máquina

**Componente:** `scripts/rutas_rt01.py` líneas 16–17

`V9` y `V8` están **hardcodeadas** a `D:\Proyectos\...`. El pipeline no es portable.
La resolución **por candidatos con verificación SHA-256** (líneas 23–46) está bien
diseñada y mitiga el renombrado de carpeta, pero el anclaje absoluto persiste.

**Corrección exigida.** Derivar de variable de entorno o de la raíz del repo.

**Aceptación.** El pipeline corre en otra ruta sin editar código.

---

## 4. Clasificación de lo NO VERIFICABLE

| Elemento | Motivo |
|---|---|
| Validez institucional de los escenarios | La fuente es una fotografía, no un historial. El propio constructor lo declara. Correcto. |
| Comparación humano vs agéntico | Ambos son simulación. El informe lo declara (L1, L2). No es defecto. |
| «Flujo multiagente» (D) | Declarado en `FLUJO_MULTIAGENTE.json` como contrato; **no hay artefacto de ejecución** que lo respalde. Reportado en §10 del informe con métricas (AUC 0,6377) **sin fuente localizable**. Ver ADV-RT01-17. |
| Autoridad de escalamiento | `NO_VERIFICABLE` declarado. Correcto, no se inventa cargo. |

### ADV-RT01-17 — ALTA · Las métricas de los 4 flujos no tienen artefacto de origen

**Componente:** `10_INFORMES/INFORME_CORP_COMPLETO.md` §10

El informe publica AUC/Brier/ECE/F1 de cuatro flujos (A humano, B agéntico, C
híbrido, D multiagente) en una tabla. **No encontré el artefacto que las produce.**
`04_WORKFLOWS/` contiene solo declaraciones (`FLOJO_*.json` sin métricas), y
`06_ESTADISTICA/comparacion_flujos/COMPARACION_FLUJOS_RT01.json` existe pero la
tabla del informe cita valores que deben contrastarse contra él.

**Corrección exigida.** Publicar el artefacto que genera cada celda de esa tabla,
o retirar la tabla. El defecto es de **trazabilidad**, no necesariamente de cálculo.

**Aceptación.** Cada cifra de §10 es localizable en un JSON con su comando de origen.

---

## 5. Contraste con la declaración del constructor

| Declaración | Veredicto del auditor |
|---|---|
| «30/30 pruebas PASA» | **Cierto pero engañoso.** P21 no puede fallar; M2 es tautológico |
| «5/5 mutantes detectados por aserción» | **Falso.** M2 se detecta a sí mismo. Son **4** genuinos |
| «La divergencia es de criterio, no de ruido» | **Parcialmente cierto.** Es criterio (campos distintos), **no** por `sensibilidad_por_dimension` |
| «La calibración generaliza fuera de muestra» | **No acreditado.** El ECE no supera a una constante |
| «Evento 2: resultado negativo genuino» | **Falso.** Es un artefacto de calibración degenerada |
| «ADV-R04-07 corregido» | **Cierto.** Verificado recalculando desde el vector nulo |
| «Fuga entre particiones: 0» | **Cierto.** Verificado por triple vía |
| «P12 corregida» | **Cierto y legítimo.** No es encubrimiento |
| «No se modificó el Excel» | **Cierto.** Hash y mtime lo confirman |

---

## 6. Los tres riesgos más graves

### 1. El Evento 2 publica una métrica degenerada como hallazgo científico

`AUC = 0,5000` en las cuatro particiones no es un resultado: es la firma de un
calibrador que colapsa a **una sola constante**. La señal cruda da **0,3647**.
El informe construye sobre ese 0,5000 una sección completa de interpretación
estructural (§6) y una limitación formal (L6). Es el patrón exacto de «falso
avance» que esta auditoría debe detener.

### 2. La predicción falsable central no está implementada

El informe §8 y §14.1 apoyan la validez de constructo en que la asimetría observada
«coincide exactamente» con `sensibilidad_por_dimension`. Esa sensibilidad es
**código muerto**: barrer el umbral de A de 0,30 a 0,70 deja el kappa **idéntico**.
La conclusión puede ser correcta por otras razones (campos de evidencia disjuntos),
pero **la evidencia citada no la sostiene**.

### 3. El oráculo se contradice en 125 expedientes, con sesgo direccional

`E12_CASO_LIMITROFE` declara `corregible = None` (no corregible) y el oráculo le
asigna `novedad_residual = False`, que la regla declarada prohíbe. Un error
**sistemático** sobre un escenario entero sesga el Evento 2 en una dirección
conocida. Como el oráculo es la referencia de verdad de todo el CORP, esto
contamina las etiquetas, no solo un reporte.

---

## 7. Condiciones de levantamiento

El veredicto pasa a `APRUEBA_CON_CONDICIONES` cuando se cumplan **las cuatro**
condiciones críticas, cada una con su prueba:

1. **ADV-RT01-01** — `sensibilidad_por_dimension` se implementa **o** la tabla se
   retira del informe y la predicción se reformula.
2. **ADV-RT01-02 / 13** — Todo ECE publicado incluye la línea base constante.
3. **ADV-RT01-03** — El Evento 2 publica el AUC de la señal cruda y declara el
   colapso del calibrador.
4. **ADV-RT01-04** — El oráculo se re-emite con la regla corregida y el Evento 2
   se recalcula.

Adicionalmente, para `APRUEBA`: ADV-RT01-05, 06, 07 y 08 (mutante real, P21
sustantiva, sensibilidad sutil, escalamiento declarado como determinista).

---

## 8. Trazabilidad de esta auditoría

| Evidencia | Contenido |
|---|---|
| `EVIDENCIAS/A_01_conteos.py` + `.salida.json` | Conteos, versiones, ceguera A/B |
| `EVIDENCIAS/A_02_pii.py` + `.salida.json` | Barrido PII independiente (83 archivos, 17 binarios) |
| `EVIDENCIAS/A_04_divergencia.py` + `.salida.json` | Divergencia: criterio vs ruido, código muerto |
| `EVIDENCIAS/A_08_fuga.py` + `.salida.json` | Fuga, coherencia del oráculo |
| `EVIDENCIAS/A_10_pav_h0.py` + `.salida.json` | PAV, ECE, constante trivial, H0 |
| `EVIDENCIAS/A_12_mutantes_pruebas.py` + `.salida.json` | Mutantes, pruebas vacuas, P12 |
| `EVIDENCIAS/A_15_repro_estadistica.py` + `.salida.json` | Re-ejecución completa |
| `HALLAZGOS.json` | 17 hallazgos estructurados + 10 controles cerrados sin hallazgo |

**Nota de integridad:** todos los scripts de auditoría escriben **solo** en
`09_AUDITORIA_ADVERSARIAL/`. La re-ejecución del pipeline usó `RT01_RAIZ_OVERRIDE`
sobre un árbol temporal, y se verificó que el hash del parquet original no cambió
(`f6760277…cd99d` antes y después).

**Nota sobre el alcance temporal.** Durante la auditoría el equipo constructor
siguió produciendo artefactos (figuras, `DIAGNOSTICO_EVENTO2_RT01.json`, informes
y los cuatro documentos de `11_TESIS/`). Todos fueron incorporados a la revisión.
El veredicto se emite sobre el estado del árbol al cierre de esta auditoría.
