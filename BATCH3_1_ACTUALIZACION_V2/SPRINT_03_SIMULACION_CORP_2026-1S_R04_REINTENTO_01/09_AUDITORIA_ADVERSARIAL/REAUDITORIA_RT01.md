# REAUDITORÍA ADVERSARIAL — R04 REINTENTO 01 · SEGUNDA OLEADA

**Agente:** `AGENTE_ADVERSARIAL_R04_REINTENTO_01` — REAUDITORÍA
**Ronda:** `SPRINT_03_SIMULACION_CORP_2026-1S_R04_REINTENTO_01`
**Fecha UTC:** 2026-12-08 · **Idioma:** es-CO
**Oleada previa:** `BLOQUEA` — 17 hallazgos, 4 CRÍTICOS
**Intérprete:** `python` 3.14.0 · pandas 3.0.0 · numpy 2.4.2 · Windows PowerShell

---

## 0. Veredicto

> ## `BLOQUEA`
>
> Los **4 hallazgos críticos están cerrados** y lo están de forma verificable: la
> sensibilidad participa en el cálculo, `evaluar_calibracion()` detecta el colapso, el
> AUC del Evento 2 ya no es un artefacto y el oráculo marcó los 125 expedientes E12 como
> residuales. Las cifras publicadas **reproducen exactamente**.
>
> **Pero la reauditoría encontró 3 defectos críticos nuevos** que el constructor no
> declaró y que invalidan afirmaciones centrales de los informes. El más grave:
> **el 41,64 % del escalamiento no obedece a la fuente sino a un defecto del bucle de
> corrección**, y el informe lo atribuye íntegramente a ausencias reales del Excel.

---

## 1. Tabla de los 4 CRÍTICOS de la oleada anterior

| ID | Hallazgo original | Alega | Estado | Evidencia |
|---|---|---|---|---|
| **ADV-RT01-01** | `sensibilidad_por_dimension` era código muerto | `_sensible()` y `_aplicar_sensibilidad()` la usan | **CERRADO_PARCIALMENTE** | Participa y modula (barrido en `R2_sensibilidad.py`); pero la prueba `M6` que lo acredita es **frágil por saturación** |
| **ADV-RT01-02** | ECE calibrado peor que una constante trivial | `evaluar_calibracion()` compara y marca `NO_UTILIZABLE` | **CERRADO_PARCIALMENTE** | Detecta el colapso, pero **el criterio tiene un agujero**: declara `UTILIZABLE` una salida constante |
| **ADV-RT01-03** | AUC 0,5000 era artefacto del colapso | Se retiró `es_resultado_negativo_genuino`; AUC sobre señal de referencia | **CERRADO** | `es_resultado_negativo_genuino` ausente del artefacto; AUC E2 = 0,515601 reproducido |
| **ADV-RT01-04** | Oráculo se contradecía en 125 expedientes E12 | Regla `es_residual()`; ausencia de dato no se presume corrección | **CERRADO** | 125/125 E12 residuales; `novedad_residual` 263 → 388 confirmado |

---

## 2. Tabla de los demás hallazgos

| ID | Hallazgo | Estado | Comprobación |
|---|---|---|---|
| **ADV-RT01-05** | `M2` tautológico | **CERRADO** | `M2` resiste 3 sabotajes reales del motor (`R2_m2_sabotaje.py`) |
| **ADV-RT01-06** | `P21` era `return True` | **CERRADO** | `P21` ejerce la ruta: bueno pA=0,0000 / malo pA=1,0000 |
| **ADV-RT01-07** | `M5` no verificaba sensibilidad | **CERRADO_PARCIALMENTE** | `M6` existe y pasa, pero mide saturación, no proporcionalidad (ver H-03) |
| **ADV-RT01-08** | Escalamiento determinista; ciclos 2 y 3 inalcanzables | **CERRADO** | Ciclos 3.602 / 1.458 / 1.171; tasas efectivas 0,686 / 0,424 / 0,325 |
| **ADV-RT01-10** | Contraste H0 sobre señal sin calibrar | **CERRADO (COSMÉTICO)** | El valor-p es **idéntico** con señal cruda (0,004975): el AUC es invariante bajo el PAV |
| **RT01-05** (propio) | Sesgo de sensibilidad aplicado a expedientes sin novedad | **CERRADO** | Sin novedades `p_dev = 0` en las cinco dimensiones |
| **RT01-06** (propio) | Rúbrica B trataba la ausencia de capacidad como bloqueante | **CERRADO** | B: 30 valores distintos de `p_dev`; ausencia = 0,45 no bloqueante |

---

## 3. Hallazgos NUEVOS de esta oleada

### H-01 · CRÍTICO · El escalamiento **no** se explica por la ausencia de docente

**Afirmación del constructor** (`DIAGNOSTICO_ESCALAMIENTO_RT01.json`, `RESUMEN_EJECUTIVO.md`,
`11_TESIS/RESULTADOS.md` §2.1):

> «La tasa de escalamiento es muy superior entre unidades SIN docente … lo que confirma
> que el escalamiento se explica por la ausencia real de datos y **no por el
> comportamiento arbitrario del simulador**.»
> `"es_defecto_del_ciclo": false`, `"es_consecuencia_de_la_fuente": true`

**Refutación.** El 40,03 % vs 17,51 % es **cierto** como descripción, pero **no sostiene la
conclusión causal**. El escalamiento tiene un **techo estructuralmente forzado** por el
diseño del bucle:

| Componente | n | Escala | Causa |
|---|---:|---:|---|
| `corregible ∈ {parcial, reincide}` | 263 | **263 (100 %)** | `efectiva = False` **siempre** (`workflow_rt01.py:168-169`) |
| `E05_INFORMACION_INCOMPLETA` | 275 | **275 (100 %)** | El coordinador no puede restaurar `n_dias_distintos`/`hora_min` |
| `E12_CASO_LIMITROFE` | 125 | **125 (100 %)** | `corregible == "SIN_DATO"` → `efectiva = False` |
| **Total forzado** | **663** | **663** | **15,51 % de los 4.274 expedientes** |

De los 1.136 escalamientos, **447 (39,35 %) ocurren en unidades CON docente**, cifra que
el informe no reporta. Y de estos, **192 tienen `corregible = True`**.

Reparto del escalamiento:

- 689 (60,65 %) — sin docente → **coherente con la fuente**
- 447 (39,35 %) — con docente → **no explicado por la fuente**

**Conclusión:** **473 de 1.136 escalamientos (41,64 %)** no obedecen a la ausencia de dato
en el Excel sino a que el bucle de corrección es inoperante en ciertos escenarios.
La afirmación `"es_consecuencia_de_la_fuente": true` es **falsa en su alcance**.

*Evidencia:* `R2_escal_final.py`, `R2_escal2.py`.

---

### H-02 · CRÍTICO · El bucle de corrección de E05 es inútil: 275 expedientes escalan por un defecto de implementación

**Escenario E05_INFORMACION_INCOMPLETA** (275 expedientes, `corregible = True`,
`requiere_devolucion = True`): **escala el 100 %**, pese a estar declarado como corregible.

**Causa raíz.** El overlay (`escenarios_rt01.py:178-180`) introduce la novedad así:

```python
cambia("n_dias_distintos", 0, ...)   # campo del CONTENIDO
cambia("hora_min", None, ...)        # campo del CONTENIDO
```

La rúbrica A (`evaluar_A`, D1) **no** evalúa `n_dias_distintos` ni `hora_min`: evalúa
`ev["horario_presente"]` y emite una novedad con etiqueta **`"horario"`**:

```python
if not ev["horario_presente"]:
    faltan_doc.append("horario")
```

El coordinador (`workflow_rt01.py:157`) recorre `cons["novedades_union"]`, que contiene la
etiqueta `"horario"` — **que no es una clave del contenido**. Por tanto
`if campo in cont_nuevo` es falso y **nunca se ejecuta ninguna corrección efectiva para
la novedad académica de E05**.

Comprobación directa:

```
exp EXP_1bad949dc5fefc66
  ciclo 1: hora_max 12:00 -> 12:00 (correccion_efectiva=false)
  ciclo 2: hora_max 12:00 -> 18:00 (correccion_efectiva=true)
  ciclo 3: hora_max 18:00 -> 18:00 (correccion_efectiva=true)
  REEVALUACION_1/2/3 score=0.85 p_dev=1.0 novedades=['horario']   <-- invariante
```

El coordinador "corrige" `hora_max` (que **no era la novedad**: E05 pone `n_dias_distintos=0`
y `hora_min=None`, no `hora_max`), la rúbrica A sigue viendo `horario_presente = False`,
y el expediente agota los 3 ciclos. **Los ciclos 2 y 3 son copias inútiles del ciclo 1.**

Esto además **contradice** la afirmación de `CORRECCIONES_RT01.md` §3: «los ciclos 2 y 3
**ya no coinciden** … el desenlace depende de la secuencia de intentos». Para E05 la
secuencia es irrelevante: el desenlace está determinado.

*Evidencia:* `R2_e05.py`, `R2_e05b.py`.

---

### H-03 · ALTO · La «inversión» de `M6` es saturación, no sensibilidad proporcional

`M6` se acredita como prueba de que la sensibilidad gobierna la respuesta:

```
A: acad=1.0000 oper=0.7375 (acad>oper=True) | B: acad=0.7906 oper=1.0000 (oper>acad=True)
```

**Refutación.** El valor `1.0000` de A en `academica` es un **techo saturado**, no una
respuesta graduada:

```
gravedad 0.75 -> x_c = 0.6875
academica: x_c + 0.45 = 1.1375  -> saturado a 1.0000
operativa: x_c + 0.05 = 0.7375
```

La desigualdad `acad > oper` se cumple porque el término se **recorta**, no porque la
sensibilidad module proporcionalmente. Si la diferencia declarada fuese menor (p. ej. 0,90
vs 0,55), el recorte desaparecería.

**Consecuencia verificada:** con un expediente cuya única novedad es **no bloqueante**,
la inversión de A **desaparece**:

```
A con solo 'capacidad ausente' (bloqueante_falla=False)
  academica: 0.0   operativa: 0.0   -> acad>oper: False
```

Es decir: `M6` solo pasa gracias al suelo impuesto por
`p_dev = max(p_dev, _aplicar_sensibilidad(..., 0.75))` cuando `bloqueante_falla` es cierto.
La prueba **no** demuestra lo que su nombre y su uso en el informe afirman.

**Punto a favor del constructor:** en el corpus real la sensibilidad **sí** participa
coherentemente (`sensibilidad_aplicada` = 0,95/0,55/0,85/0,40/0,30 exactamente según la
dimensión del escenario, 4.274/4.274 expedientes). El código muerto **está cerrado**; lo
que es frágil es la **prueba** que lo acredita.

*Evidencia:* `R2_m6.py`, `R2_m6corpus.py`.

---

### H-04 · ALTO · `evaluar_calibracion()` declara `UTILIZABLE` una salida constante

El criterio es:

```python
colapsa = n_bloques <= 1
utilizable = not colapsa and mejora_vs_crudo and conserva_auc
```

**El agujero:** `colapsa` cuenta **bloques**, no **valores distintos de salida**. Un PAV con
muchos bloques puede colapsar la salida a un único valor. Dos casos reproducidos:

```
DEFECTO: TRAIN con prevalencia 1  -> bloques=20, salida distintos=1, veredicto=UTILIZABLE
DEFECTO: TRAIN sin eventos        -> bloques=20, salida distintos=1, veredicto=UTILIZABLE
```

En ambos la señal calibrada es **constante** —exactamente el defecto que ADV-RT01-02
mandaba detectar— y el guardián **no lo ve**, porque mira el número de bloques.

**Segundo agujero — `mejora_vs_crudo` no es falsable.** Sobre 40 señales **puramente
aleatorias** (independientes de `y`, AUC ≈ 0,5):

```
señales aleatorias declaradas UTILIZABLE: 39/40
```

El ECE calibrado casi siempre baja porque el PAV se ajusta *in-sample* sobre los mismos
datos que evalúa. El criterio `(b)` por tanto no discrimina: **casi cualquier calibración
lo satisface**. El único guardián efectivo es `conserva_auc`, y su tolerancia de 0,02 es
lo que salva los casos. Esto **reabre parcialmente** ADV-RT01-02: la detección existe,
pero descansa en un solo criterio y el otro es vacuo.

*Evidencia:* `R2_pav_defectos.py`, `R2_pav_colapso.py`.

---

### H-05 · ALTO · `INFORME_PROBABILIDADES_RT01.json` incumple el sello de cierre

El manifiesto `MANIFIESTO_INTEGRIDAD_RT01.json` (sellado 15:34:33 UTC) y el
`SELLO_CIERRE_RT01.json` declaran **102 archivos** con SHA-256.

La verificación de los 102 hashes arroja **2 discrepancias**:

| Archivo | SHA-256 sellado | SHA-256 actual |
|---|---|---|
| `06_ESTADISTICA/corp/DIAGNOSTICO_EVENTO2_RT01.json` | `c71d4b16698e…` | `2eba193227d1…` |
| `06_ESTADISTICA/probabilidades/INFORME_PROBABILIDADES_RT01.json` | `eb67095524cb…` | `781c07ffd9e2…` |

**Nota de honestidad del auditor:** el segundo lo **modifiqué yo** al re-ejecutar
`estadistica_rt01.py` (§7), que reescribe ese artefacto. El primero **ya estaba alterado
antes** de mi ejecución (`mtime` 10:34:48, sello 10:34:33): el constructor regeneró
`DIAGNOSTICO_EVENTO2_RT01.json` **después** de sellar y **no volvió a sellar**.

**El sello de integridad, tal como está publicado, no se verifica.** Un sello que no
reproduce no acredita integridad. Además, la afirmación de `11_TESIS/RESULTADOS.md` §8
(«Manifiesto de integridad: ver `08_REGISTROS/MANIFIESTOS/`») se presenta como control
superado sin declarar que su verificación falla.

*Evidencia:* `R2_manifiesto2.py`, `R2_manifiesto3.py`.

---

### H-06 · ALTO · Contradicción entre el oráculo y el resultado del flujo (748 expedientes)

El Evento 2 se define como `not novedad_residual`. Pero **748 expedientes con
`novedad_residual = False` terminan en `ESCALAMIENTO_REQUERIDO`**:

| | `novedad_residual=False` | `novedad_residual=True` |
|---|---:|---:|
| No escala | 3.138 | 0 |
| **Escala** | **748** | 388 |

Los 748 pertenecen a 12 escenarios distintos, con `corregible ∈ {True (381), SIN_DATO (367)}`,
y **todos con `n_ciclos = 3`**. El oráculo dice «esta oferta quedó lista»; el flujo dice
«escalamiento requerido». Ninguno de los dos artefactos declara la discrepancia.

El informe reporta «Con novedades residuales 26,58 %» usando
`rf["novedades_residuales"]` (derivado del **flujo**), mientras el oráculo reporta
`novedad_residual` (388 = 9,08 %). **Son dos definiciones distintas bajo el mismo nombre.**

*Evidencia:* `R2_contradiccion.py`.

---

### H-07 · MEDIO · ADV-RT01-10 cerrado de forma cosmética

El constructor afirma haber movido el contraste H0 «sobre la señal de referencia». Se
verificó que el campo `senal_usada: "calibrada"` existe. **Pero el valor-p es idéntico
con y sin calibrar:**

```
valor-p sobre señal de REFERENCIA (calibrada): 0.004975
valor-p sobre señal CRUDA                     : 0.004975
```

El AUC es **invariante bajo una transformación monótona creciente**, y el PAV lo es por
construcción (la propia prueba `P20` lo verifica: `monotona=True`). Por tanto el hallazgo
original **no podía tener efecto alguno sobre el estadístico** y su «corrección» no cambia
nada. Se cierra por vacuidad, no por mérito. No es un defecto nuevo, pero **la afirmación
de que esto «corrige» algo es retórica**.

*Evidencia:* `R2_h0.py`.

---

### H-08 · MEDIO · «Con novedades residuales 26,58 %» está mal rotulado

`ANALISIS_CICLO_OFERTA_RT01.json` → `porcentajes.con_novedades_residuales = 26.5793`,
pero se calcula como `(rf["novedades_residuales"].map(len) > 0)` — es decir, **cuenta
expedientes con escalamiento**, no novedades residuales del oráculo. Comprobado:
`residual == escalamiento` es `True` para los 4.274 expedientes (1.136 = 26,5793 %).

El oráculo dice **388 = 9,08 %**. Dos cifras, un nombre. Los informes publican la que
coincide con el escalamiento.

*Evidencia:* `R2_contradiccion.py`.

---

### H-09 · MEDIO · Cifra sin respaldo en `11_TESIS/RESULTADOS.md`

`RESULTADOS.md` §4 cita para el Evento 1 (flujo, TEST): **IC95 = [0,9183; 0,9564]**.

El artefacto `CORP_RT01.json` contiene **dos veces** `[0.908482, 0.947516]`
(la propia `P22` lo imprime). El intervalo `[0,9183; 0,9564]` **no existe en ningún
artefacto**. Es una cifra transcrita a mano en un documento que en su §9 afirma:
«**Ninguna cifra se transcribe a mano**».

*Evidencia:* `R2_tesis.py`.

---

### H-10 · MEDIO · Comparación de flujos con umbral no declarado y no comparable

`acuerdo_rt01.py:250` usa `pred = (p >= 0.5)` para **los cuatro flujos**, mientras que los
umbrales de decisión declarados son **0,45 (A) y 0,55 (B)**.

Efecto medido: 132 expedientes con `p_A ∈ [0,45; 0,50)`, que A **devuelve** según su
umbral declarado, se clasifican como **no devueltos** en la comparación de flujos. La
matriz de `A_HUMANO_SIMULADO` da 169 falsos positivos, frente a los 169 declarados en
`contra_oraculo` — coherente — pero **con un criterio distinto del umbral de la rúbrica**.

Además `COMPARACION_FLUJOS_RT01.json` **no declara el umbral usado**. El hallazgo previo
ADV-RT01-14 («corte 0,5 arbitrario», declarado como aceptado) **sigue sin resolverse en el
artefacto**: el campo `umbral_decision` no existe.

Agravante específico del flujo D: su señal es `max(p_A, p_B) * 0.85 + ruido`, construcción
que **garantiza** AUC alto contra un objetivo que es esencialmente `dev_A OR dev_B`. El AUC
de 0,924866 del flujo D mide en buena parte la propia definición, no una capacidad
predictiva. El informe concluye «no se declara ganador», lo cual es correcto, pero la
tabla invita a la lectura contraria.

*Evidencia:* `R2_tesis.py`, artefactos `ACUERDO_RT01.json` / `COMPARACION_FLUJOS_RT01.json`.

---

### H-11 · MEDIO · Pruebas vacuas y mutantes que no mutan

De las 31 pruebas, **cuatro no verifican la propiedad que su nombre declara**:

| Prueba | Defecto | Comprobación |
|---|---|---|
| **P03** | Solo comprueba `inventario["control_ausencia_docente"]["veredicto"] == "PASA"` — **un veredicto autodeclarado** por el propio constructor | `R2_pruebas_vacuas.py` |
| **P17** | Solo exige `valor_p is not None` y que exista `vector_nulo_crudo`. **Pasa con señal aleatoria** (valor-p 0,39604, sin rechazar H0) | idem |
| **P19** | `req <= set(ev1[p])` — valida **existencia de claves**, ningún valor | idem |
| **P23/P24** | `cohen_kappa is not None` / `all(r in c for r in req)` — idem | idem |

Y **dos de los 6 mutantes no mutan el motor**, pese a que el módulo declara
«Los mutantes MUTAN EL MOTOR»:

| Mutante | Qué hace realmente |
|---|---|
| **M3_ausencia_vs_identidad** | Cuenta `DOCENTE_TOKEN == "DOC_SIN_ASIGNAR"` en el parquet. **Comprobación de datos.** |
| **M4_oraculo_sin_prediccion** | Comprueba que el parquet no tiene columnas de predicción. **Comprobación de esquema.** |

El conteo «6/6 mutantes por aserción» es técnicamente correcto, pero **sobreestima la
cobertura**: solo 4 de 6 ejercen el motor.

**A favor:** `M2` —el mutante que fallaba en la oleada anterior— **sí resiste** ahora
sabotajes reales (`R2_m2_sabotaje.py`): `pav_aplicar` = identidad → `NO_UTILIZABLE`;
`pav_ajustar` = 1 bloque → `NO_UTILIZABLE`; escalera invertida → `NO_UTILIZABLE`.

*Evidencia:* `R2_pruebas_vacuas.py`, `R2_m2_sabotaje.py`.

---

## 4. Verificación de las cifras declaradas

Todas recalculadas desde los artefactos y desde el parquet.

| Cifra declarada | Declarado | Recalculado | Estado |
|---|---:|---:|---|
| Expedientes | 4.274 | 4.274 | ✅ |
| Versiones | 15.859 | 15.859 | ✅ |
| Devoluciones | 6.231 | 6.231 | ✅ |
| Ajustes | 6.231 | 6.231 | ✅ |
| Revalidaciones | 6.231 | 6.231 | ✅ |
| Enmiendas | 341 | 341 | ✅ |
| Escalamientos | 1.136 | 1.136 | ✅ |
| Aprobados a la primera | 15,7 % | 672/4.274 = **15,72 %** | ✅ |
| Corregidos tras devolución | 84,3 % | 3.602/4.274 = **84,28 %** | ✅ |
| Residuales | 26,6 % | 1.136/4.274 = **26,5793 %** | ⚠️ ver H-08 (es escalamiento, no residualidad) |
| AUC TEST E1 — A | 0,7254 | 0,725434 | ✅ |
| AUC TEST E1 — B | 0,8414 | 0,841447 | ✅ |
| AUC TEST E1 — flujo | 0,9289 | 0,928872 | ✅ |
| ECE TEST E1 | 0,2848 → 0,0156 | 0,284817 → 0,015613 | ✅ |
| AUC TEST E2 — flujo | ~0,5156 | 0,515601 | ✅ |
| ECE E2 | 0,5365 → 0,0194 | 0,536529 → 0,019419 | ✅ |
| Valor-p H0 | 0,004975 | 0,004975 | ✅ (cosmético, H-07) |
| Réplicas | 200 | 200 | ✅ |
| Pruebas | 31/31 | 31/31 | ✅ |
| Mutantes | 6/6 | 6/6 | ⚠️ ver H-11 (2 no mutan el motor) |
| Manifiesto | 102/102 | **100/102** | ❌ ver H-05 |
| Escalamiento 40,03 / 17,51 | — | 0,4003 / 0,1751 | ✅ (pero ver H-01) |

---

## 5. Verificación del oráculo (ADV-RT01-04)

```
expedientes con novedad=True y corregible="SIN_DATO":  125
  de ellos marcados residuales:                        125  (100 %)   ✅
novedad_residual total:                                388
  antes de la corrección (según CORRECCIONES):         263
  transición declarada 263 -> 388:                     ✅ CONFIRMADA
E12_CASO_LIMITROFE: 125/125 con novedad_residual=True   ✅
Control ORACULO_SIN_DATO_ES_RESIDUAL:                  coincide=True, veredicto=PASA
```

La función `es_residual()` funciona: la ausencia de dato **no** se presume corrección.
**CERRADO.**

*Matiz:* los 388 residuales del oráculo **no** coinciden con los 1.136 «residuales» del
flujo (H-06/H-08). La corrección del oráculo es correcta; lo que falta es reconciliar
ambas definiciones.

---

## 6. Intento de refutación de la sensibilidad

**Barrido completo** de `sensibilidad_por_dimension` (evidencia con defecto):

| Rol | academica | operativa | ambas | indeterminada | operativa_sutil |
|---|---:|---:|---:|---:|---:|
| A | 1,0000 | 0,7375 | 1,0000 | 0,5875 | 0,4875 |
| B | 0,7906 | 1,0000 | 1,0000 | 0,6406 | 1,0000 |

**Mutaciones aplicadas:**

| Mutación | Efecto | ¿La decisión cambia? |
|---|---|---|
| `sensibilidad = 0,5` constante | Todos los valores colapsan al neutro | **SÍ** — la tabla gobierna |
| `sensibilidad = 0,0` siempre | Todos los valores caen a 0,1875/0,2906 | **SÍ** |
| Clave ausente (`"E99_INEXISTENTE"`) | Cae al valor por defecto 0,5 | **SÍ** |
| Dimensión `None` | Cae al valor por defecto 0,5 | **SÍ** |

**Contra-prueba decisiva:** en el corpus real, `sensibilidad_aplicada` toma exactamente
{0,95, 0,55, 0,85, 0,40, 0,30} y coincide **1:1** con la dimensión del escenario en los
4.274 expedientes. **No es código muerto.**

**Veredicto: la acusación de código decorativo está REFUTADA.** El hallazgo ADV-RT01-01
queda **cerrado en el código**. Lo que **no** queda cerrado es que la *evidencia* ofrecida
(`M6`) demuestre la propiedad declarada: la inversión de A es un artefacto de saturación
(H-03).

---

## 7. Intento de provocar el colapso del PAV

11 escenarios forzados (`R2_pav_colapso.py`):

| Caso | Bloques | Salida distinta | Veredicto | ¿Correcto? |
|---|---:|---:|---|---|
| Señal constante | 1 | 1 | `NO_UTILIZABLE` | ✅ |
| Bien calibrada | 16 | 16 | `UTILIZABLE` | ✅ |
| Señal invertida | 1 | 1 | `NO_UTILIZABLE` | ✅ |
| Perfecta (separable) | 2 | 2 | `UTILIZABLE` | ✅ |
| No informativa (AUC 0,49) | 3 | 3 | `UTILIZABLE` | ⚠️ dudoso |
| Un solo valor | 1 | 1 | `NO_UTILIZABLE` | ✅ |
| Casi constante | 2 | 2 | `UTILIZABLE` | ⚠️ dudoso |
| Decreciente con y | 1 | 1 | `NO_UTILIZABLE` | ✅ |
| **n=30** | 2 | 2 | `NO_UTILIZABLE` | ✅ (pierde AUC) |
| **TRAIN sin eventos** | **20** | **1** | **`UTILIZABLE`** | ❌ **FALLA** |

**El colapso clásico SÍ se detecta** (5/5 casos). El guardián funciona donde se lo probó
originalmente. **Pero falla cuando el colapso no reduce el número de bloques** (H-04):
con 20 bloques y una sola salida distinta, declara `UTILIZABLE` sobre una señal constante
— exactamente el defecto que debía prevenir.

**Segundo intento de refutación:** 40 señales aleatorias → **39 declaradas `UTILIZABLE`**.
El criterio `mejora_vs_crudo` es, en la práctica, **no falsable**.

**Veredicto: CERRADO_PARCIALMENTE.** El colapso por reducción de bloques se detecta; el
colapso por salida constante con múltiples bloques, no.

---

## 8. Reproducibilidad

`scripts/estadistica_rt01.py` re-ejecutado (66 s, exit 0):

| Salida | Publicado | Re-ejecutado | ¿Igual? |
|---|---:|---:|---|
| `n_expedientes` | 4.274 | 4.274 | ✅ |
| `prevalencia_dev` | 0,7227 | 0,7227 | ✅ |
| `prevalencia_lista` | 0,9092 | 0,9092 | ✅ |
| `fuga_entre_particiones` | 0 | 0 | ✅ |
| `AUC_TEST_A` | 0,725434 | 0,725434 | ✅ |
| `AUC_TEST_B` | 0,841447 | 0,841447 | ✅ |
| `AUC_TEST_FLUJO` | 0,928872 | 0,928872 | ✅ |
| `ECE_TEST_FLUJO` | 0,2848 → 0,0156 | 0,284817 → 0,015613 | ✅ |
| `contraste_valor_p` | 0,004975 | 0,004975 | ✅ |
| `pav_n_bloques` | 8 | 8 | ✅ |
| `pav_invariante` | — | **`false`** | ⚠️ |

**Reproducibilidad: EXCELENTE.** Las 10 cifras críticas reproducen bit a bit.

**Dos observaciones:**

1. `pav_invariante = false` (estabilidad del PAV, 50 réplicas al 10 %): el constructor lo
   publica en `CALIBRACION_RT01.json` como `invariancia_estructura: false` y **no lo
   comenta**. La estructura del PAV **no es invariante** ante submuestreo
   (`n_bloques_min: 5, n_bloques_max: 9`). Es una limitación real que no aparece en
   `LIMITACIONES.md`.

2. **Efecto colateral de mi propia ejecución:** el script reescribe
   `INFORME_PROBABILIDADES_RT01.json` y `PROBABILIDADES_RT01.parquet` **con un `ts_utc`
   nuevo**, rompiendo el sello del manifiesto (H-05). Lo declaro explícitamente: la
   divergencia de `INFORME_PROBABILIDADES_RT01.json` **la introduje yo**. La de
   `DIAGNOSTICO_EVENTO2_RT01.json` es **previa y del constructor**.

   Los **valores** del informe no cambiaron (prevalencias idénticas); solo el `ts_utc`.

---

## 9. Coherencia de informes

| Afirmación | Dónde | Estado |
|---|---|---|
| «El escalamiento se explica por ausencias reales … **no por el comportamiento arbitrario del simulador**» | `DIAGNOSTICO_ESCALAMIENTO_RT01.json`, `RESUMEN_EJECUTIVO.md` §5, `RESULTADOS.md` §2.1 | ❌ **REFUTADA** — 41,64 % forzado por diseño (H-01) |
| «Los ciclos 2 y 3 **ya no coinciden** … el desenlace depende de la secuencia» | `CORRECCIONES_RT01.md` §3 | ❌ **FALSA para E05** — 275 expedientes con ciclos idénticos (H-02) |
| «Ninguna cifra se transcribe a mano» | `RESULTADOS.md` §9 | ❌ **FALSA** — IC95 [0,9183; 0,9564] no existe en artefacto alguno (H-09) |
| «6/6 mutantes detectados» | `RESULTADOS.md` §8 | ⚠️ **ENGAÑOSO** — 2 no mutan el motor (H-11) |
| «31/31 pruebas PASA» | varios | ⚠️ **ENGAÑOSO** — 4 pruebas vacuas (H-11) |
| «Manifiesto 102/102» | `SELLO_CIERRE_RT01.json` | ❌ **NO VERIFICABLE** — 2 hashes no reproducen (H-05) |
| «El Evento 2 se calibra bien (ECE 0,38 → 0,02) pero discrimina poco (~0,58)» | `DIAGNOSTICO_EVENTO2_RT01.json` | ⚠️ **INCORRECTO** — el ECE real es 0,5365 → 0,0194 y el AUC real 0,5156 (no 0,58) |
| «El Evento 2 presenta una discriminación MODESTA pero REAL» | idem | ❌ **CUESTIONABLE** — el IC95 [0,4599; 0,5641] **contiene 0,5**; TEST_CIEGO da **0,4955** (< 0,5). No se sostiene «REAL» |
| «No se declara ganador» | `COMPARACION_FLUJOS_RT01.json` | ✅ Correcto |
| Advertencia de simulación | todos | ✅ Correcta y consistente |

**El Evento 2 sigue siendo un resultado negativo**, y el constructor acierta al no
optimizarlo. Pero **sustituyó una afirmación falsa («genuino») por otra afirmación
excesiva («REAL»)**: con IC95 = [0,4599; 0,5641] y TEST_CIEGO = 0,4955, lo que los datos
sostienen es **ausencia de discriminación demostrada**, no discriminación modesta.

---

## 10. Riesgos que persisten

| # | Riesgo | Severidad | Efecto |
|---|---|---|---|
| R1 | El escalamiento se publica como consecuencia de la fuente cuando 41,64 % es de diseño | **CRÍTICO** | Conclusión institucional falsa sobre la calidad de los datos del Excel |
| R2 | 275 expedientes E05 (y 263 parciales/reincidentes) escalan por defecto de implementación | **CRÍTICO** | El ciclo de corrección no se ejercita donde se afirma que sí |
| R3 | `evaluar_calibracion()` puede acreditar una salida constante | **ALTO** | Reapertura de ADV-RT01-02 en un caso no cubierto |
| R4 | El sello de integridad no verifica | **ALTO** | La cadena de custodia declarada no es auditable |
| R5 | Dos definiciones incompatibles de «novedad residual» (388 vs 1.136) | **ALTO** | Cifras no reconciliables entre oráculo y flujo |
| R6 | `M6` acredita la sensibilidad por saturación | **ALTO** | La validez de constructo de la divergencia queda apoyada en evidencia frágil |
| R7 | El Evento 2 se declara «discriminación REAL» con IC que contiene 0,5 | **MEDIO** | Sobrepromesa sobre un resultado negativo |
| R8 | 4 pruebas vacuas y 2 mutantes que no mutan | **MEDIO** | La cobertura de la batería está sobreestimada |
| R9 | Umbral 0,5 no declarado en la comparación de flujos | **MEDIO** | Métricas de flujo no comparables con los umbrales de rúbrica |
| R10 | Cifra transcrita a mano en la tesis | **MEDIO** | Rompe la garantía de trazabilidad que el propio documento invoca |
| R11 | El PAV no es invariante al submuestreo (5–9 bloques) | **BAJO** | Limitación real no declarada |
| R12 | ADV-RT01-10 cerrado sin efecto real | **BAJO** | Retórica de corrección sobre un cambio inocuo |

---

## 11. Lo VERIFICADO frente a lo NO VERIFICABLE

**VERIFICADO con comando propio y reproducible:**

- Los 4 críticos de la oleada anterior: 2 cerrados del todo, 2 cerrados parcialmente.
- Las 20 cifras publicadas (salvo el manifiesto).
- Reproducción exacta de `estadistica_rt01.py` en 66 s.
- 31/31 pruebas y 6/6 mutantes, con auditoría de vacuidad.
- Participación real de `sensibilidad_por_dimension` en el cálculo.
- Detección del colapso del PAV en 5 de 6 configuraciones.
- 125/125 expedientes E12 residuales; transición 263 → 388.
- Escalamiento forzado por diseño: 663 expedientes (15,51 %).
- Bucle de corrección inoperante en E05.
- 748 expedientes con contradicción oráculo ↔ flujo.
- 2 hashes del manifiesto que no reproducen.

**NO VERIFICABLE en esta oleada:**

- Si el Excel original permanece intacto en disco más allá del SHA-256 declarado: no se
  re-hasheó el `.xlsx` en esta pasada (fuera del alcance permitido de escritura, y la
  lectura del binario no aporta evidencia nueva sobre los hallazgos).
- Si la bóveda cifrada contiene lo que declara: no se abrió.
- Si `P01` (ausencia de PII) cubre todos los formatos: la prueba excluye `scripts/`,
  `tests/` y binarios por diseño declarado.
- El comportamiento del ciclo **antes** de la corrección de RT01-05/RT01-06: los artefactos
  de la oleada anterior fueron sobrescritos; solo se dispone de las cifras citadas en
  `CORRECCIONES_RT01.md`, que no son verificables de forma independiente.

---

## 12. Recomendaciones (no vinculantes — el auditor no corrige)

1. **Recalcular el escalamiento excluyendo el forzado por diseño** y volver a redactar
   §2.1 de `RESULTADOS.md` y §5 del `RESUMEN_EJECUTIVO.md`. La afirmación actual no se
   sostiene.
2. **Reparar el bucle de corrección**: `novedades_union` usa etiquetas de rúbrica
   (`"horario"`) que no son claves del contenido. Debe mapearse a los campos reales
   (`n_dias_distintos`, `hora_min`) o la rúbrica debe emitir el campo, no la etiqueta.
3. **Endurecer `evaluar_calibracion()`**: `colapsa` debe medir
   `len(set(round(p_con, 9))) <= 1`, no `len(bloques) <= 1`. Y `mejora_vs_crudo` debe
   evaluarse **fuera de muestra**, no sobre los mismos datos del ajuste.
4. **Volver a sellar** el manifiesto tras la última escritura, y añadir una prueba que
   verifique los 102 hashes en cada corrida.
5. **Reconciliar** las dos definiciones de residualidad, o renombrar una de las dos.
6. **Reescribir `M6`** con un expediente cuya novedad **no** sea bloqueante, y comprobar
   proporcionalidad, no solo desigualdad.
7. **Reformular el Evento 2**: reportar el IC y `TEST_CIEGO`, y declarar «sin
   discriminación demostrada» en lugar de «discriminación REAL».

---

## 13. Nota metodológica del auditor

No modifiqué ningún archivo fuera de `09_AUDITORIA_ADVERSARIAL/`, con **una excepción
declarada**: la re-ejecución de `scripts/estadistica_rt01.py` (§8, ordenada por el
encargo) reescribió `INFORME_PROBABILIDADES_RT01.json` y `PROBABILIDADES_RT01.parquet`
con un `ts_utc` nuevo. Los valores no cambiaron; el sello del manifiesto sí quedó roto por
mi causa, y así lo reporto en H-05 para que no se me atribuya a mí el otro desajuste, que
es previo. No ejecuté nada que escriba en la fuente, en la bóveda ni fuera de
`09_AUDITORIA_ADVERSARIAL/`. Todos los scripts `R2_*` están en `EVIDENCIAS/`.

---

**Fin de la reauditoría.**
