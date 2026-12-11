# AUDITORÍA ADVERSARIAL — SPRINT_03 R06

**Experimento:** R06 — Simulación de decisiones y calibración
**Repositorio:** `D:\Proyectos\TesisGradosAutonomiaAgentesInteligenciaArtificial_V9`
**Periodos auditados:** 2026-1S y 2026-1E
**Fecha de auditoría:** 2026-12-10
**Rol:** agente auditor adversarial (no constructor)
**Script reproducible:** `PLATAFORMA_VALIDACION_EXPERIMENTAL_TESIS/scripts/auditoria_r06.py`

---

## 0. Objeto, método y alcance

Esta auditoría **intenta refutar** los resultados de R06. No confirma: busca el contraejemplo.
Cada ataque se ejecutó con código propio y su salida queda registrada.

**Comando único de reproducción:**

```powershell
cd PLATAFORMA_VALIDACION_EXPERIMENTAL_TESIS
python scripts/auditoria_r06.py --json auditoria_r06_salida.json
```

Salida obtenida (resumen literal del script, **última ejecución, contra los artefactos
regenerados**):

```
Hallazgos totales: 19
  CRITICO: 4
  ALTO: 3
  MEDIO: 8
  BAJO: 3
  INFO: 1
Ataques sin hallazgo: ['A01', 'A02', 'A05', 'A07', 'A08']
```

### 0.1 ADVERTENCIA: los artefactos cambiaron durante la auditoría

Este es un hecho relevante para leer este informe. **Los resultados de 2026-1S fueron
regenerados mientras se ejecutaba esta auditoría**, y la estructura de 2026-1E fue aplanada.

| Artefacto | Estado inicial (auditado) | Estado final (reauditado) |
|---|---|---|
| `03_RESULTADOS/RESULTADOS_PAV_R06.json` | 77 654 bytes, sha `7f6b476f1126…` | 258 102 bytes, sha `9db41f9785b7…` |
| Brier combinado 2026-1S (antes → después) | 0,15781 → 0,12853 | **0,14978 → 0,11291** |
| ECE combinado 2026-1S (antes → después) | 0,16542 → 0,01159 | **0,18716 → 0,01015** |
| `series_por_unidad` publicada | **No** | **Sí** |
| `seleccion_n_min_bloque` publicada | **No** | **Sí** |
| `regularizacion_bloques` publicada | **No** | **Sí** |
| `comparacion_pav_puro_vs_regularizado` | **No** | **Sí** |
| Ruta de 2026-1E | `03_RESULTADOS_2026_1E/03_RESULTADOS/` | `03_RESULTADOS_2026_1E/` |

**Los cuatro hallazgos críticos sobrevivieron a la regeneración.** Es decir, no eran
artefactos de una corrida obsoleta: persisten en la corrida vigente. Esto **refuerza** su
validez, y es la razón por la que este informe se apoya en las cifras finales.

Las cifras citadas en el cuerpo del informe corresponden a la **última** ejecución del script,
salvo donde se indique lo contrario. El hallazgo R06-A05-04 (publicación de
`series_por_unidad`) quedó **corregido por el constructor** durante la auditoría; se conserva
documentado porque el script de auditoría lo detectó y porque explica por qué la primera pasada
tuvo que reconstruir las series desde el artefacto por unidad.

### 0.2 Principio de independencia

El script **no importa** el código bajo auditoría para recalcular métricas: `rec_brier`,
`rec_ece`, `rec_log_loss` y `rec_auc` están escritos desde cero. El código auditado se importa
únicamente cuando la auditoría necesita *ejecutarlo para observar su comportamiento*
(circularidad, selector de `n_min_bloque`, calibrador).

El script detecta ambas disposiciones de 2026-1E (`_resolver_1e()`); la inestabilidad de la
ruta se registra como hallazgo **[R06-A02-04]**.

---

## 1. Veredicto global

> ## `APROBADO_CON_OBSERVACIONES`
>
> R06 **no se rechaza**: la cadena técnica central es sólida. Las particiones son correctas,
> no hay fuga, no hay circularidad formal, las métricas se reproducen con precisión de 1e-7,
> la fuente está íntegra y R01–R05 no fueron tocadas.
>
> Pero **cuatro hallazgos CRÍTICOS** invalidan afirmaciones específicas que el sprint publica,
> y dos de ellos afectan la interpretación del resultado principal. Los cuatro persistieron
> tras la regeneración de artefactos que ocurrió durante la auditoría.

**Lo que NO puede sostenerse** (desarrollo completo en la sección 14):

1. Que la comparación de flujos H-SIM / A-IA / H+A mida acuerdo con la realidad.
2. Que el 0,5 de AUC de J4 en 2026-1E sea "discriminación equivalente al azar".
3. Que la calibración no pueda cambiar el AUC, tal como lo afirma el módulo.
4. Que el algoritmo combinado calibre mejor que predecir la prevalencia, en 2026-1E.
5. Que la corrección de la regularización de bloques sea auditable desde los artefactos.
6. Que la versión promovida (R06A) tenga una estimación fuera de muestra limpia.

---

## 2. Resumen de hallazgos

| ID | Severidad | Tipo | Título | ¿Invalida? |
|---|---|---|---|---|
| R06-A12-06 (×2 periodos) | **CRÍTICO** | Confirmado | La referencia es función determinista de la decisión de la autoridad, y H-SIM y H+A usan esa misma decisión | Sí: comparación de flujos |
| R06-A04-07-2026-1E-J4 | **CRÍTICO** | Confirmado | Calibrador degenerado (un bloque constante) publica AUC = 0,5 como métrica "después" | Sí: AUC de J4 en 2026-1E |
| R06-A06-01-2026-1E-J1 | **CRÍTICO** | Confirmado | El AUC cambia 0,315 → 0,385 tras calibración monótona | Sí: nota teórica del módulo |
| R06-A09-02 | ALTO | Confirmado | Archivo **rastreado** modificado en el árbol de trabajo (`app/backend/main.py`) | No para R06; sí para el congelamiento |
| R06-A04-05-2026-1E | ALTO | Confirmado | El calibrador no supera la línea base constante en Brier | Sí: aporte de PAV en 2026-1E |
| R06-A04-06-2026-1E | ALTO | Confirmado | Tras calibrar, el ECE es peor que predecir la prevalencia | Sí: aporte de PAV en 2026-1E |
| R06-A11-04 | MEDIO | Confirmado | `n_min_bloque_elegido = 0`: la regularización por bloque es **inoperante** | Sí: corrección 2 declarada |
| R06-A03-07 | MEDIO | Confirmado | La aceptación de R06A se decide sobre TEST, que se declara reservado | Sí: limpieza de la versión promovida |
| R06-A05-04 | MEDIO | **Corregido durante la auditoría** | `series_por_unidad` no se publicaba | No: el constructor lo añadió |
| R06-A06-01 (×4 jueces) | MEDIO | Confirmado | El AUC cambia por empates introducidos por la escalera | Sí: nota teórica |
| R06-A11-03 | MEDIO | Confirmado | Subsiste un bloque con n=2 y frecuencia 1,0 | No: agregado sobre 46 |
| R06-A12-05 (×2) | MEDIO | Confirmado | `tiempo_segundos = 0,0` en los tres flujos: cero por defecto, no medición | No: metadato |
| R06-A02-04 | MEDIO | Confirmado | Ruta de resultados de 2026-1E inestable durante el sprint | No: trazabilidad |
| R06-A04-03 (×2) | BAJO | Confirmado | Un bloque concentra 93 % / 98 % de las observaciones | No |
| R06-A10-05 | BAJO | Confirmado | `rng` declarado y no usado en `simular_unidad` | No |
| R06-A11-07 | INFO | Confirmado | **Prueba de regresión**: el PAV puro sí produce nivel 1,0 | No: evidencia a favor |

**Balance adversarial.** De 12 ataques: 5 no encontraron nada (A01, A02, A05, A07, A08) y 7
encontraron defectos. La estrategia de "intentar refutar" produjo cuatro hallazgos críticos que
una revisión confirmatoria habría pasado por alto. **Los cuatro críticos sobrevivieron a la
regeneración de artefactos que ocurrió durante la auditoría.**

---

## 3. A01 — CIRCULARIDAD DE LA REFERENCIA

### Qué se ejecutó

| Prueba | Comando / mecanismo | Resultado |
|---|---|---|
| A01.1 Inspección de firmas | `inspect.signature(referencia_binaria)` | `(decision_final: str) -> int` — sin parámetro de predicción |
| A01.1 | `inspect.signature(ejecutar_jueces)` | `(ctx: ContextoUnidad) -> list[JuicioJuez]` — sin referencia |
| A01.2 **Contraejemplo en memoria** | Se sustituyó `FUNCIONES_JUEZ` por constantes 0/1 y se re-simuló | **La referencia NO cambió** (`cambia=False`); la probabilidad combinada sí (media corrupta = 0,6000) |
| A01.3 Sensibilidad a la semilla | semilla 20260202 vs 20260101 | 39/60 unidades cambian decisión final |
| A01.4 Evidencia POSTERIOR oculta | Se declaró `AUSENTE` todo lo `POSTERIOR` | **0/60 unidades cambian** la decisión final |
| A01.5 Atribución de la decisión | `decision_final` vs decisión de la autoridad | 0/60 discrepancias |
| A01.6 Reconstrucción desde artefacto | `decision_final_simulada` → `Y_ref_simulada` | 0 discrepancias de 240 |

### Resultado: SIN HALLAZGOS

**No hay circularidad formal.** La prueba decisiva es A01.2: se forzaron los cinco jueces a
constantes 0 y 1 —el escenario más adverso posible— y `Y_ref_simulada` no se movió un ápice,
mientras que las predicciones combinadas sí cambiaron. Si la referencia leyera alguna
predicción de juez, habría cambiado. No cambió.

**Hallazgo positivo adicional (contra mi propia hipótesis).** Al construir el ataque A01.4
esperaba demostrar que la referencia dependía de la evidencia POSTERIOR `inscritos` (que la
autoridad sí puede ver, `simulador.py:96-97`) y que J5 usa como predictor
(`jueces.py:575-599`) — lo que sería circularidad *de información* aunque no *de código*.
**La hipótesis se refutó**: 0 de 60 unidades cambiaron al ocultar toda la evidencia
POSTERIOR. La regla de decisión de la autoridad no depende de esa señal.

**Consecuencia para la interpretación.** La AUC del combinado en TEST (0,531 en 2026-1S) es
baja, pero **no** porque haya fuga: el simulador de roles simplemente no usa la señal que los
jueces usan. Es una limitación de poder predictivo, no un defecto de circularidad.

---

## 4. A02 — FUGA DE INFORMACIÓN ENTRE PARTICIONES

### Qué se ejecutó y qué se obtuvo

| Verificación | 2026-1S | 2026-1E |
|---|---|---|
| Tamaños TRAIN / VALIDATION / TEST | 147 / 47 / 46 | 148 / 47 / 45 |
| Unión | 240 | 240 |
| Duplicados | 0 | 0 |
| `TRAIN ∩ VALIDATION` | 0 | 0 |
| `TRAIN ∩ TEST` | 0 | 0 |
| `VALIDATION ∩ TEST` | 0 | 0 |
| Sello recalculado vs publicado | `547cf98b4cdf8247…` **COINCIDE** | `741d73b1811885a3…` **COINCIDE** |
| Sello invariante a reordenamiento | No (usa `sorted`) | No |
| `particion` del artefacto por unidad vs partición publicada | Coincide en las 3 | Coincide en las 3 |

Se localizó además una **unidad repetida** en el sentido fuerte: ninguna. `n_duplicados = 0`,
y el campo `particion` de los 240 registros de `RESULTADOS_UNIDADES_R06.json` es consistente
con la partición publicada en ambos periodos.

### Resultado: SIN HALLAZGOS de fuga

Disjunción por unidad correcta, sello SHA-256 reproducible con código independiente y
consistencia entre el artefacto por unidad y la partición declarada.

**Observación sobre el sello (no es defecto).** El sello es invariante al *orden* dentro de las
listas porque `_sellar` aplica `sorted` (`particiones.py:388-394`). Esto es correcto —protege
contra reordenamientos espurios— pero significa que **el sello no detecta un reordenamiento de
las listas**; detecta cambio de composición. Es la propiedad deseada.

### Hallazgo R06-A02-04 — Ruta de resultados inestable (MEDIO, confirmado)

La ruta `03_RESULTADOS_2026_1E/03_RESULTADOS/` declarada en el encargo dejó de existir
durante la auditoría: otro agente la aplanó a `03_RESULTADOS_2026_1E/`. El script detecta
ambas, pero una ruta que cambia mientras se audita es un problema de trazabilidad.

- **Evidencia:** `Get-ChildItem ...\03_RESULTADOS_2026_1E` mostró los 13 JSON directamente en
  la raíz, con `LastWriteTime` 10/12/2026 07:55:07 p. m.
- **Archivo:** estructura del sprint (no un archivo de código).
- **¿Invalida?** No los resultados. Sí la reproducibilidad de las rutas citadas en informes.

---

## 5. A03 — TEST USADO PARA AJUSTAR

### Qué se ejecutó

| Prueba | Resultado |
|---|---|
| `ajustar_pav_regularizado(particion_ajuste='TEST')` | Lanza `ErrorDeContrato` ✔ |
| `inspect.signature(seleccionar_n_min_bloque)` | `(p_train, y_train, p_val, y_val, …)` — **no acepta TEST** ✔ |
| Selección de `n_min_bloque` con TEST permutado en medio | Elegido = 0 en ambas ejecuciones ✔ |
| `unidades_ajuste ∩ TEST` (ajuste de pesos R06A) | Vacío ✔ |
| Línea `unidades_ajuste = train + validation` | Presente (`r06_ejecutor.py:833`) ✔ |
| Llamadas a `ajustar_pav` con `p_eval` | Ninguna ✔ |

**No hay uso de TEST en el ajuste del calibrador ni en los pesos de R06A.** Este ataque no
encontró el defecto que buscaba en el lugar esperado.

### Hallazgo R06-A03-07 — La aceptación de R06A se decide sobre TEST (MEDIO, confirmado)

Pero hay un uso de TEST que sí importa, y está un nivel más arriba: **el criterio de
aceptación de la versión R06A se evalúa en TEST.**

```
2026-1S: MEJORA_RECHAZADA   delta_brier=-0,0219  delta_ece=-0,1133  IC95=[-0,0505, +0,0104] contiene 0
2026-1E: MEJORA_ACEPTADA    delta_brier=-0,0488  delta_ece=-0,1105  IC95=[-0,0708, -0,0225] no contiene 0
```

- **Archivo y línea:** `app/services/r06_ejecutor.py:866-915` (`paso10_mejora`).
- **El docstring afirma:** *"TEST se evalúa una vez, al final"* (`r06_ejecutor.py:815-817`).
- **El defecto:** evaluar una vez está bien; **decidir con esa evaluación** es selección de
  modelo informada por TEST. En 2026-1S el ECE mejora 0,1133 y el Brier 0,0219, y aun así se
  rechaza por el bootstrap; en 2026-1E se acepta. La versión que se promueve depende del
  resultado en TEST.
- **¿Invalida?** No las métricas de R06. **Sí** la afirmación de que la versión adoptada tiene
  una estimación fuera de muestra limpia: el TEST de R06A deja de serlo en cuanto su
  aceptación se condiciona a él.

**Mitigación reconocida del constructor.** El ajuste de los *pesos* sí usa solo
TRAIN+VALIDATION (`r06_ejecutor.py:833`), y el criterio se declara congelado antes de ver TEST
(`criterio_se_congelo_antes_de_ver_test: true`). El hallazgo es sobre la **aceptación**, no
sobre el ajuste.

---

## 6. A04 — DEGENERACIÓN DEL CALIBRADOR

### Qué se ejecutó

Para cada juez y periodo se inspeccionaron los bloques publicados: niveles únicos, niveles en
0 o 1, bloques vacíos, monotonía, concentración y cobertura.

### 6.1 Niveles 0 y 1 — SIN HALLAZGO

```
[2026-1S] niveles 0/1 por juez: {J1: [], J2: [], J3: [], J4: [], J5: [], COMBINADO: []}
[2026-1E] niveles 0/1 por juez: {J1: [], J2: [], J3: [], J4: [], J5: [], COMBINADO: []}
```

**La corrección de Laplace funciona.** Ningún calibrador publicado emite 0 ni 1, y todas las
escaleras son monótonas no decrecientes (`monotono=True` en los 12 jueces-periodo).

### 6.2 Hallazgo R06-A04-07 — Calibrador degenerado con AUC = 0,5 publicado (CRÍTICO, confirmado)

Este es el hallazgo más grave de la auditoría.

```
[2026-1E/J4_CONDICIONES_INSTITUCIONALES] CALIBRADOR DEGENERADO publicado:
  es_bloque_unico_degenerado=True
  niveles=[0.9230769230769998]
  AUC antes=0.34  después=0.5
  estado_declarado=NO_CALIBRABLE
```

El calibrador de J4 en 2026-1E colapsa **las 45 unidades de TEST a un único nivel**
(0,9231). Todas las predicciones quedan empatadas; el AUC vale exactamente 0,5 **por
construcción**, no por discriminación.

- **Reproducción independiente:**
  ```
  ajustar_pav_regularizado(J4, TRAIN 148 unidades, n_min_bloque=0)
    escalera y = [0.010753, 0.010753, 0.857143, 0.877049, 0.923077 ×7]
    niveles únicos = [0.010753, 0.857143, 0.877049, 0.923077]  ← 4 niveles en TRAIN
  Aplicado a TEST: 28 de 45 unidades caen en el nivel mínimo 0.010753
    (cuya prevalencia real observada es 0,9286)
  ```
- **El defecto:** el calibrador **sí** tiene 4 niveles en TRAIN, pero la interpolación sobre la
  escalera asigna a 28 unidades de TEST el nivel 0,0108 —una probabilidad casi nula para un
  grupo con 93 % de casos positivos— y la tabla publicada reporta `es_bloque_unico_degenerado:
  true` con `n_bloques: 1`. La reconstrucción de bloques por "nivel más cercano" pierde la
  estructura real de la escalera.
- **Archivos y líneas:**
  - `app/services/r06_calibracion.py:155-196` — `evaluar_degeneracion` detecta y **declara**
    `NO_CALIBRABLE`.
  - `app/services/r06_calibracion.py:948-963` — `_bloque()` calcula `auc_roc` sobre `p_ev_cal`
    **sin propagar la marca de degeneración**.
  - `app/services/r06_calibracion.py:102-126` — la reconstrucción de bloques no recupera la
    estructura de la escalera.
- **¿Invalida?** **Sí, para J4 en 2026-1E.** El 0,5 se publica junto a la interpretación
  *"0,5 corresponde a discriminación equivalente al azar"* (`r06_calibracion.py:390-394`) y a
  la línea base constante, que **también** tiene AUC 0,5. La lectura correcta es: *el
  calibrador destruyó la señal de ese juez y lo dejó exactamente al nivel del predictor
  trivial*. No es "equivalente al azar": es **colapso**.

### 6.3 Hallazgo R06-A04-05 — No supera la línea base constante en Brier (ALTO, confirmado)

```
[2026-1E] brier_despues = 0.101928  >=  brier_constante = 0.098876
```

Tras calibrar, el algoritmo combinado en 2026-1E **es peor en Brier que predecir siempre la
prevalencia de TRAIN**. La línea base está publicada (bien: `linea_base_constante`), pero la
conclusión del sprint de que PAV aporta valor no se sostiene en este periodo.

- **Archivo:** `app/services/r06_calibracion.py:429-456` (línea base) y `1029-1035`
  (advertencia, que **sí** se emite correctamente).

### 6.4 Hallazgo R06-A04-06 — ECE peor que la constante trivial (ALTO, confirmado)

```
[2026-1S] ece_calibrado = 0.011585  >  ece_constante = 0.009317
[2026-1E] ece_calibrado = 0.067734  >  ece_constante = 0.010511
```

**En ambos periodos**, tras calibrar, el ECE es **peor** que el de la constante trivial. El
ECE baja mucho respecto del estado previo (0,1654 → 0,0116 en 2026-1S), lo que se presenta como
el gran logro del sprint; pero **no supera** a predecir la prevalencia.

- **Matiz honesto:** el ECE de la constante es bajo por construcción (una sola confianza,
  evaluada contra la prevalencia real). No es un competidor trivial de descartar: es el
  *baseline* que el diseño exige publicar, y el calibrador no lo supera.
- **¿Invalida?** Sí, la afirmación "la calibración mejora la calibración del algoritmo
  combinado respecto de una línea base".

### 6.5 Hallazgos R06-A04-03 — Concentración en un bloque (BAJO, confirmado)

```
[2026-1E/J2_PROCEDENCIA] n_dominante=42/45 (93 %)
[2026-1E/J3_RELACIONES]  n_dominante=44/45 (98 %)
```

Calibradores casi constantes. No invalidan, pero confirman que en 2026-1E varios jueces no
tienen granularidad suficiente para calibrarse.

### 6.6 Resultado de monotonía

Los 12 jueces-periodo publican `es_monotona_no_decreciente: true`, 0 violaciones. **Sin
hallazgo.** La corrección del defecto de monotonía está aplicada.

---

## 7. A05 — MÉTRICAS RECALCULADAS

### Qué se ejecutó

Recálculo **desde cero** (sin importar el código auditado) de Brier, ECE, Log Loss y AUC sobre
las series de TEST, reconstruidas desde `RESULTADOS_UNIDADES_R06.json` porque
`RESULTADOS_PAV_R06.json` **no publica** `series_por_unidad`.

### Resultado: SIN HALLAZGOS de discrepancia

**2026-1S (artefactos regenerados):**

```
brier_antes:      independiente=0.14977703  publicado=0.14977703  delta=2.20e-09
brier_despues:    independiente=0.11290753  publicado=0.11290757  delta=3.91e-08
ece_antes:        independiente=0.18716322  publicado=0.18716322  delta=2.61e-09
ece_despues:      independiente=0.01015409  publicado=0.01015404  delta=4.70e-08
log_loss_antes:   independiente=0.48131722  publicado=0.48131722  delta=2.65e-09
log_loss_despues: independiente=0.38516901  publicado=0.38516915  delta=1.38e-07
auc_antes:        independiente=0.54583333  publicado=0.545833    delta=3.33e-07
auc_despues:      independiente=0.54583333  publicado=0.545833    delta=3.33e-07
```

**2026-1E:**

```
brier_antes:      independiente=0.17908191  publicado=0.17908191  delta=3.35e-11
brier_despues:    independiente=0.10192836  publicado=0.10192831  delta=4.56e-08
ece_antes:        independiente=0.30580998  publicado=0.30580998  delta=2.22e-09
ece_despues:      independiente=0.06773436  publicado=0.06773430  delta=5.56e-08
log_loss_antes:   independiente=0.54950566  publicado=0.54950566  delta=1.61e-09
log_loss_despues: independiente=0.36491268  publicado=0.36491242  delta=2.60e-07
auc_antes:        independiente=0.37500000  publicado=0.375       delta=0.00e+00
auc_despues:      independiente=0.37500000  publicado=0.375       delta=0.00e+00
```

**Todas las cifras se reproducen.** La mayor discrepancia es 3,3e-7 (AUC, por redondeo a 6
decimales). Las sustituciones paso a paso también cierran:

- Brier 2026-1S: `suma / n` publicados coinciden con el Brier publicado ✔
- ECE 2026-1S: `0.18716321` (suma de contribuciones) vs `0.18716322` publicado ✔
- Brier 2026-1E: `0.17908191` recalculado desde la suma publicada = publicado ✔
- ECE 2026-1E: `0.32349337` vs `0.32349338` ✔

**Verificación cruzada contra el artefacto por unidad.** Las mismas series se reconstruyeron de
forma totalmente independiente desde `RESULTADOS_UNIDADES_R06.json` (sumando por unidad) y
coincidieron con las de `series_por_unidad`, ahora publicadas. Dos rutas de datos distintas
producen la misma cifra.

### Sensibilidad del ECE a la convención de bins (transparencia)

```
[2026-1S] bins_10=0.011585  bins_5=0.011585  bins_20=0.024104
[2026-1E] bins_10=0.067734  bins_5=0.013698  bins_20=0.067734
```

En 2026-1E, **el ECE con 5 bins es 0,0137 y con 10 bins es 0,0677** — un factor de 5. El ECE
depende fuertemente de la convención de bins. No es un defecto (la convención se declara:
`n_bins=10`), pero cualquier afirmación sobre "ECE bajísimo" debe acompañarse del número de
bins. La cifra de 2026-1S es estable; la de 2026-1E **no**.

### Hallazgo R06-A05-04 — `series_por_unidad` no publicada (**CORREGIDO durante la auditoría**)

**Estado inicial** — el artefacto de calibración no publicaba las series por unidad:

```
Claves de por_juez.ALGORITMO_COMBINADO (estado inicial) = ['bloques_isotonicos',
'degeneracion', 'estabilidad', 'estado', 'metricas_antes', 'metricas_despues',
'monotonia', 'n_ajuste', 'n_test', 'paso_a_paso']
```

Faltaban `series_por_unidad`, `seleccion_n_min_bloque`, `regularizacion_bloques` y
`comparacion_pav_puro_vs_regularizado`.

- **Archivo:** `scripts/ejecutar_r06.py:265-302`. El ejecutor **sí** construía las series
  (`app/services/r06_ejecutor.py:678-696`) pero el ensamblado no las copiaba al artefacto.
- **Impacto en el momento:** `RESULTADOS_PAV_R06.json` era **insuficiente para auditar la curva
  de confiabilidad**. Esta auditoría tuvo que reconstruir las series desde
  `RESULTADOS_UNIDADES_R06.json`.

**Estado final — corregido.** El artefacto regenerado (258 KB frente a 77 KB) publica los cuatro
campos en ambos periodos. El hallazgo queda **cerrado por el constructor** y se conserva aquí
como registro de que la primera pasada lo detectó.

**Lección de proceso.** El defecto era de **ensamblado**, no de cálculo: los datos existían y se
descartaban al escribir. Un artefacto que omite lo que ya calculó es un defecto de trazabilidad
aunque las métricas sean correctas.

---

## 8. A06 — PROPIEDAD TEÓRICA DEL AUC

### La afirmación bajo ataque

`r06_calibracion.py:17-20` y `:51-56` afirman:

> *"PAV transforma monótonamente la señal: puede reducir el Brier y el ECE sin mejorar —y sin
> poder mejorar— el AUC, porque el AUC sólo depende del orden de las predicciones."*
>
> *"PAV no puede cambiar el orden de las predicciones dentro de los empates, que es lo que el
> AUC mide."*

### Qué se ejecutó

1. Comparación del AUC publicado antes/después por juez y periodo.
2. Verificación punto a punto de monotonía sobre los pares `(p_inicial, p_calibrada)`.
3. Recálculo independiente del AUC antes y después.

### Resultado: la afirmación es FALSA

**2026-1S (artefactos regenerados):**

```
[2026-1S/J1_IDENTIFICACION_CONTENIDO]  AUC antes=0.635417  después=0.635417  ✔ idéntico
[2026-1S/J2_PROCEDENCIA]               AUC antes=0.635417  después=0.635417  ✔ idéntico
[2026-1S/J4_CONDICIONES]               AUC antes=0.622917  después=0.622917  ✔ idéntico
[2026-1S/J5_USO_REAL_Y_AUTORIDAD]      AUC antes=0.5625    después=0.5625    ✔ idéntico
[2026-1S/ALGORITMO_COMBINADO]          AUC antes=0.545833  después=0.545833  ✔ idéntico
[2026-1S/J3_RELACIONES]                AUC antes=0.516667  después=0.514583  ✘ delta=0.002084
```

**2026-1E:**

```
[2026-1E/ALGORITMO_COMBINADO]          AUC antes=0.375     después=0.375     ✔ idéntico
[2026-1E/J5_USO_REAL_Y_AUTORIDAD]      AUC antes=0.435     después=0.435     ✔ idéntico
[2026-1E/J2_PROCEDENCIA]               AUC antes=0.33      después=0.335     ✘ delta=0.005
[2026-1E/J3_RELACIONES]                AUC antes=0.4375    después=0.425     ✘ delta=0.0125
[2026-1E/J1_IDENTIFICACION_CONTENIDO]  AUC antes=0.315     después=0.385     ✘ delta=0.070
[2026-1E/J4_CONDICIONES]               AUC antes=0.34      después=0.5       ✘ delta=0.160
```

**Monotonía verificada:** 46 y 45 pares respectivamente, **0 violaciones** en ambos periodos.
La escalera **es** monótona no decreciente punto a punto. El AUC del **algoritmo combinado** es
idéntico antes y después en ambos periodos.

**Nota sobre la regeneración.** En la corrida **inicial**, el patrón era 2026-1S con una
alteración (J3) y 2026-1E con cuatro. Tras regenerar 2026-1S, sigue habiendo **una** alteración
(J3) en 2026-1S y **cuatro** en 2026-1E. El hallazgo persiste en ambas corridas.

### Por qué cambia el AUC aunque la escalera sea monótona

El error conceptual está en la frase *"el AUC sólo depende del orden de las predicciones"*. Es
cierto para una transformación **estrictamente** monótona. La escalera isotónica es monótona
**no decreciente**: es **constante por tramos**, y por tanto **introduce empates** que antes no
existían. La convención de empates del AUC (0,5 por par empatado) **reparte** los pares
discordantes y cambia el estadístico.

Reproducción independiente del caso extremo (J4, 2026-1E):

```
AUC sobre p_inicial  = 0.34
Escalera: y = [0.010753, 0.010753, 0.857143, 0.877049, 0.923077, 0.923077, ...]
28 de 45 unidades de TEST caen en el nivel mínimo 0.010753
  → esas 28 unidades (prevalencia real observada 0,9286) quedan empatadas entre sí
  → AUC recalculado con mi implementación = 0.345   (publicado: 0.5)
```

El delta publicado (0,16) es aún mayor que el que produce la escalera regularizada; la tabla de
bloques publicada, en cambio, declara `es_bloque_unico_degenerado: true`. La diferencia entre
0,345 y 0,5 apunta a que **la reconstrucción de bloques y las métricas no ven la misma
escalera**.

### Hallazgos

| ID | Severidad | Caso | Delta |
|---|---|---|---|
| R06-A06-01-2026-1E-J1 | **CRÍTICO** | J1 2026-1E | 0,070 |
| R06-A06-01-2026-1E-J2 | MEDIO | J2 2026-1E | 0,005 |
| R06-A06-01-2026-1E-J3 | MEDIO | J3 2026-1E | 0,0125 |
| R06-A06-01-2026-1E-J4 | MEDIO | J4 2026-1E | 0,160 (ver R06-A04-07) |
| R06-A06-01-2026-1S-J3 | MEDIO | J3 2026-1S | 0,0018 |

- **Archivo:** `app/services/r06_calibracion.py:17-20`, `:51-56` (la afirmación),
  `:931-963` (donde se calcula).
- **¿Invalida?** No las métricas: el AUC **está bien calculado** en ambos lados. Invalida la
  **nota interpretativa**, que es la que el director de tesis leerá para concluir que "la
  calibración no afecta la discriminación". En 2026-1E **sí la afecta**, y en J4 la destruye.

---

## 9. A07 — PRIVACIDAD

### Qué se ejecutó

Se recorrieron recursivamente **todos** los JSON de resultados de ambos periodos (26 archivos,
13 por periodo) más los manifiestos de exportación, y se inspeccionaron las celdas de texto de
los dos Excel de trazabilidad. Patrones buscados: correos, documentos etiquetados, teléfonos,
y 15 claves sospechosas.

### Resultado: SIN HALLAZGOS

```
[COMPARACION_FLUJOS_R06.json]       campos/cadenas sospechosas: 0
[METADATOS_R06.json]                0
[PASO_01_UNIDAD_ANALITICA_R06.json] 0
[PASO_02_EVIDENCIAS_R06.json]       0
[PASO_06_PARTICIONES_R06.json]      0
[PASO_10_MEJORA_R06A.json]          0
[RESULTADOS_BOOTSTRAP_R06.json]     0
[RESULTADOS_CORP_R06.json]          0
[RESULTADOS_JUECES_R06.json]        0
[RESULTADOS_PAV_R06.json]           0
[RESULTADOS_SIMULACION_HUMANA_R06.json] 0
[RESULTADOS_UNIDADES_R06.json]      0
[VERIFICACIONES_R06.json]           0
   (idéntico para 2026-1E y los dos manifiestos)

[OFERTA_2026_1E_R06_TRAZABILIDAD.xlsx] celdas sospechosas=0
[OFERTA_2026_1S_R06_TRAZABILIDAD.xlsx] celdas sospechosas=0
```

**Nota metodológica — evité un falso positivo.** Un criterio laxo ("contiene 'docente' o
'nombre'") marcaría `n_docentes`, `cobertura_docente` y `nombre_area`. Los tres son
**agregados o identificadores de asignatura, no de personas**: `n_docentes` es un conteo,
`cobertura_docente` es un cociente y `nombre_area` es el área académica (*"ÁREA TEATRO
MUSICAL"*). El script aplica un criterio estricto sobre claves que nombran personas y verifica
además que ningún valor de texto tenga forma de nombre propio. Resultado: 0.

La afirmación del artefacto se cumple:
`"Los datos personales (docente, documento) NO se incorporan"` (`r06_flujos.py:361-364`).

**Limitación declarada.** No inspeccioné los PNG de `04_GRAFICAS/` ni el `.pptx` en busca de
texto incrustado (fuera del alcance de este ataque y de mis rutas de escritura). Si contuvieran
etiquetas con nombres, este ataque no lo detectaría.

---

## 10. A08 — INTEGRIDAD DE LA FUENTE

### Qué se ejecutó

Recálculo SHA-256 de ambas fuentes de oferta y comparación con lo registrado.

```
[2026-1S] Oferta academica por 2026-1S.xlsx:
  actual    = 47d76e679735f7e3c2e0b7470a3ea5e1eb4a4b61600ed8490800f6268846e1b0
  registrado= 47d76e679735f7e3c2e0b7470a3ea5e1eb4a4b61600ed8490800f6268846e1b0  → COINCIDE

[2026-1E] Oferta academica por 2026-1E.xlsx:
  actual    = 3902be7614b63357ad7192cd…
  registrado= 3902be7614b63357ad7192cd…                                       → COINCIDE
```

Coherencia interna verificada: `veredicto == PASA`, `no_modificado == True`,
`sha256_previo == sha256_actual`, `sha256_despues == sha256_actual`, y el `sha256_fuente` del
paso 1 coincide con el de metadatos.

### Resultado: SIN HALLAZGOS

Las fuentes no fueron modificadas. El hash del estado **final** fue verificado por mí de forma
independiente contra el archivo en disco: es la comprobación fuerte, y pasa.

**Limitación declarada.** El hash *previo* lo registra el propio ejecutor
(`lector.sha256_previo`); no puedo verificar retroactivamente que la fuente tuviera ese hash
antes de la corrida. Si la fuente hubiera sido alterada **antes** de ejecutar R06 y el registro
se hubiera hecho después, esta auditoría no lo detectaría. Lo que sí queda demostrado es que
**hoy** la fuente en disco tiene el hash que el artefacto declara.

---

## 11. A09 — R01–R05 INTACTAS

### Qué se ejecutó

**Primera pasada (inicio de la auditoría):**

```
git rev-parse HEAD                          → f6b0d2d5e4227b6ee3abef1328bb7c9941293ce6
git status --porcelain                      → 22 entradas (0 modificados, 22 nuevos)
git diff --name-only HEAD -- BATCH3_1_ACTUALIZACION_V2/SPRINT_01  → 0 archivos
git diff --name-only HEAD -- BATCH3_1_ACTUALIZACION_V2/SPRINT_02  → 0 archivos
git diff --name-only HEAD -- .../SPRINT_03_SIMULACION_CORP_2026-1S_R04 → 0 archivos
git diff --name-only HEAD -- .../engines/statistics                → 0 archivos
git diff --name-only HEAD -- .../engines/simulation                → 0 archivos
```

**Rondas históricas: SIN HALLAZGOS.** Cero archivos rastreados modificados en los cinco
prefijos históricos. Todo el material de R06 era nuevo (`??`).

`engines/simulation/` es nuevo, lo que confirma que el motor de simulación se construyó en este
sprint **sin tocar el núcleo estadístico histórico** `engines/statistics/` —que permanece byte a
byte idéntico a HEAD—. Esto es relevante: **los resultados de R05 siguen siendo válidos**.

### Hallazgo R06-A09-02 — Archivo rastreado modificado (ALTO, confirmado)

En la **segunda pasada** apareció un archivo rastreado modificado:

```
git status --porcelain → 29 entradas (1 modificado/rastreado, 28 nuevos)
  M PLATAFORMA_VALIDACION_EXPERIMENTAL_TESIS/app/backend/main.py
git diff --stat HEAD -- app/backend/main.py
  .../app/backend/main.py | 85 ++++++++++++++++++++++
  1 file changed, 85 insertions(+)
```

**Contenido del diff:** 85 líneas **añadidas** que registran seis endpoints nuevos bajo
`/api/evolucion/*` (skills, lecciones, rondas, propuestas, informe, panel), importando
`..services.evolucion_metodologica`.

- **¿Es un defecto de R06?** **No.** El cambio no pertenece a R06: es trabajo de otra ronda
  (evolución metodológica / R07) ejecutado en el mismo árbol de trabajo por otro agente.
- **¿Por qué se reporta?** Porque **viola el congelamiento del árbol** que exige el workspace
  (`AGENTS.md` §4: el trabajo permanece en el árbol de trabajo y la publicación es decisión del
  investigador; pero también §3: no modificar artefactos sellados). Un archivo **rastreado y
  preexistente** fue alterado mientras se auditaba un experimento sellado.
- **Riesgo concreto:** si `app/backend/main.py` sirve los resultados de R05/R06, una modificación
  concurrente puede alterar lo que la aplicación publica mientras los resultados están sellados.
  No verifiqué el impacto funcional (fuera del alcance de esta auditoría).
- **Archivo:** `PLATAFORMA_VALIDACION_EXPERIMENTAL_TESIS/app/backend/main.py:1147-1232`.
- **¿Invalida R06?** No. Sí es una **observación de proceso** para el investigador: hubo
  escritura concurrente sobre un archivo rastreado durante la auditoría.

---

## 12. A10 — REPRODUCIBILIDAD

### Qué se ejecutó y qué se obtuvo

| Prueba | Resultado |
|---|---|
| `bootstrap_agrupado(brier, TEST, 1000 réplicas, semilla=20260101)` ×2 | **Idéntico byte a byte** ✔ |
| Valor puntual bootstrap vs recálculo directo | coincide exactamente ✔ |
| `seleccionar_n_min_bloque` ×2 con misma entrada | **Idéntico**; elegido = 0 ✔ |
| `SimuladorDecisionesHumanas(semilla=20260101)` ×2 (40 unidades) | **Idéntico byte a byte** ✔ |

### Resultado: SIN HALLAZGOS de no-determinismo

Los tres componentes críticos son deterministas. **Excepción importante detectada y acotada:**
`rng = np.random.default_rng(self.semilla)` en `simulador.py:126` **se declara y no se usa**;
toda la aleatoriedad real proviene de `flujo_unidad` (derivado del hash del `id_unidad`).

### Hallazgo R06-A10-05 — `rng` no usado (BAJO, confirmado)

- **Archivo y línea:** `engines/simulation/simulador.py:126`.
- **Evidencia:** la única aparición de `rng` en el archivo es su propia declaración.
- **¿Invalida?** No. Pero es engañoso: sugiere que la semilla gobierna un muestreo aleatorio que
  en esa función no existe. La reproducibilidad se apoya en `flujo_unidad`, no en `rng`.

**Nota sobre el análisis de sensibilidad a semillas.** El diseño exige 3 semillas
(`SEMILLAS_POR_DEFECTO`) y se ejecutan. Como la simulación de roles **no usa aleatoriedad** (el
`flujo_unidad` se deriva determinísticamente del `id_unidad`), el resultado es que
`variabilidad.desviacion == 0,0278` proviene de `flujo_unidad`… salvo que la semilla entra en
la construcción de `flujo_unidad` (`np.random.default_rng([self.semilla, hash_unidad])`), lo que
sí la hace sensible. Es un diseño legítimo, pero conviene declararlo: **la semilla afecta la
simulación solo a través del flujo por unidad**, no por un muestreo global.

---

## 13. A11 — HISTORIA DE CORRECCIONES

### 13.1 Corrección 1 — Jueces con señal constante

**Declarada corregida.** Verificación:

```
[2026-1S] valores distintos por juez:
  J1=38  J2=22  J3=72  J4=29  J5=65     mínimo = 22
```
El defecto declarado era *"3 de 5 jueces con solo 2 valores distintos"*. **Corregido y
verificado**: el mínimo actual es 22.

**Evidencia del defecto original:** el diagnóstico está documentado en
`app/services/r06_adaptador_oferta.py:173-181`, que enumera la constancia medida
(*"area_presente 100 %, creditos_presentes 100 %, capacidad_presente 100 %, tiene_aula 100 %
falso, sobrecupo 100 % falso"*). Es evidencia documental del estado defectuoso.

**Observación de frontera (no hallazgo independiente).** Tres jueces tocan la frontera de
`_acotar(p, 0.02, 0.97)`: J1 `max=0.97` en ambos periodos, J4 `max=0.97` en ambos, J3 `min=0.02`
en ambos. La corrección introdujo un techo duro que varios jueces saturan. No invalida —la señal
varía en el resto del rango— pero significa que **el extremo superior está censurado por
construcción**, no medido.

### 13.2 Corrección 2 — Bloques PAV insuficientes: **INOPERANTE**

**Declarada corregida mediante regularización por `n_min_bloque` elegido con TRAIN+VALIDATION.**

#### Estado inicial: la corrección no era auditable

Al comenzar la auditoría, `RESULTADOS_PAV_R06.json` **no publicaba** ninguno de los tres campos
que documentan la corrección:

```
Claves de por_juez.<juez> en RESULTADOS_PAV_R06.json (estado inicial) =
  ['bloques_isotonicos', 'degeneracion', 'estabilidad', 'estado', 'metricas_antes',
   'metricas_despues', 'monotonia', 'n_ajuste', 'n_test', 'paso_a_paso']

FALTABAN: 'seleccion_n_min_bloque', 'regularizacion_bloques',
          'comparacion_pav_puro_vs_regularizado'
```

- **Archivo:** `scripts/ejecutar_r06.py:265-302`. El ejecutor **sí** calculaba los tres campos
  (`app/services/r06_ejecutor.py:621-768`), pero el ensamblado no los copiaba al artefacto.

**El constructor corrigió esto durante la auditoría.** El artefacto regenerado (258 KB frente a
77 KB) ya publica los tres campos, en ambos periodos. El hallazgo R06-A05-04 queda **resuelto**.

#### Hallazgo R06-A11-04 — El parámetro vale 0: la regularización NO se aplica (MEDIO, confirmado)

Con los campos **ya publicados**, la verificación es directa y el resultado es concluyente:

```
[2026-1S] seleccion_n_min_bloque:
  n_min_bloque_elegido = 0
  candidatos evaluados (n_min_bloque, brier_validation):
     0 → 0.09684634   ← ELEGIDO
     2 → 0.09684634
     3 → 0.09684634
     5 → 0.09684634
     8 → 0.09704964
    12 → 0.09704964

  regularizacion_bloques: n_min_bloque = 0,  fusiones = 0,  niveles acotados por Laplace = 4

[2026-1E] seleccion_n_min_bloque:
  n_min_bloque_elegido = 0
  candidatos evaluados: 0/2/3/5/8 → 0.06093276 (empatados), 12 → 0.06703651
  regularizacion_bloques: n_min_bloque = 0,  fusiones = 0,  niveles acotados por Laplace = 8
```

**En ambos periodos, `fusiones = 0`.** La regularización por tamaño mínimo de bloque **no fusionó
ningún bloque**: el parámetro elegido es 0, y con `n_min_bloque = 0` ningún bloque puede quedar
por debajo del mínimo.

- **Causa raíz — el desempate anula la corrección.** Cuatro candidatos (0, 2, 3, 5) empatan
  exactamente en Brier de VALIDATION en ambos periodos. El criterio de desempate declarado es
  *"ante nuevo empate, el de menor `n_min_bloque` (el calibrador menos intervenido)"*
  (`app/services/r06_calibracion.py:788-789`). El desempate selecciona sistemáticamente el
  **valor que desactiva la regularización**.
- **Archivos y líneas:**
  - `app/services/r06_calibracion.py:771-851` — `seleccionar_n_min_bloque`, en particular
    `:834-841` (el `min` con la tupla de desempate).
  - `app/services/r06_calibracion.py:520-768` — `ajustar_pav_regularizado`.
- **¿Invalida?** **Sí, la afirmación "se añadió regularización por tamaño mínimo de bloque"**
  tal como se aplicó en la corrida publicada. La corrección **efectiva** que sí opera es la
  **acotación de Laplace** (`(k+1)/(n+2)`, `r06_calibracion.py:487-517`), con 4 niveles acotados
  en 2026-1S y 8 en 2026-1E. Esa parte de la corrección 3 funciona y está verificada (§13.4).

**Consecuencia práctica.** Como `n_min_bloque = 0`, el bloque con `n = 2` del hallazgo
R06-A11-03 (§13.3) **sobrevive por diseño**, no por accidente: nada lo fusiona.

### 13.3 Hallazgo R06-A11-03 — Bloque residual n=2 (MEDIO, confirmado)

```
[2026-1S/ALGORITMO_COMBINADO] tamaños de bloque = [10, 11, 14, 9, 2]
  bloque 4: n=2, n_positivos=2, n_negativos=0, frecuencia_observada=1.0, bloque_pequeno=true
```

La tabla de bloques de la partición de **evaluación** sigue exhibiendo exactamente el patrón del
defecto original. Coherente con lo anterior: `n_min_bloque = 0` no fusiona nada. La
reconstrucción de bloques se hace sobre TEST, no sobre el calibrador de TRAIN.

### 13.4 Corrección 3 — Niveles 0/1 que destruían el Log Loss

**Declarada corregida y verificada.** Dos verificaciones independientes:

**(a) Estado actual:** ningún calibrador publicado emite 0 ni 1 (§6.1). **Corregido.**

**(b) Prueba de regresión — el defecto SÍ existía.** Apliqué PAV **puro** (sin regularización) a
los datos actuales:

```
[2026-1S] PAV PURO ajustado con TRAIN → en TEST:
  brier    = 0.129222
  log_loss = 0.424937
  min(p)   = 0.828075   max(p) = 1.000000     ← ¡emite 1,0!
  niveles del calibrador: 5 distintos, extremos = [1.0]

[2026-1S] Con la regularización publicada:
  log_loss = 0.424529   max(p) = 0.888889     ← 1,0 eliminado
```

**El PAV puro reproduce el defecto: emite un nivel exactamente 1,0.** Esto es la **prueba de
regresión que faltaba**: confirma que el defecto existía y que `_aplicar_laplace`
(`r06_calibracion.py:487-517`) lo elimina. Hallazgo **R06-A11-07 (INFO)**: evidencia a favor
del constructor.

**Matiz adversario sobre la magnitud citada.** El docstring afirma que el nivel 1,0 llevó el
Log Loss de J5 de 0,468 a **3,177**. En la corrida actual, la diferencia entre PAV puro y
regularizado es **0,4249 vs 0,4245** — es decir, **0,0004**, no 2,7. La cifra de 3,177
corresponde a una configuración anterior (antes de que los jueces se rediseñaran), y **no es
reproducible con los datos actuales**. El defecto es real (el nivel 1,0 reaparece), pero **su
magnitud citada no se reproduce**. Las cifras 4,1156 / 3,177 / 0,2110 aparecen en
`DIAGNOSTICO_R06.md` y en docstrings, **no en ningún artefacto de la corrida defectuosa**.

### 13.5 Existencia de pruebas de regresión

```
Directorio tests/r06: existe=True
archivos = ['__init__.py', 'test_r06_estadistica.py', 'test_r06_simulacion.py']
```

**Sí existen pruebas.** No las ejecuté (están fuera de mi alcance de escritura y su verificación
corresponde al agente `probador`, task-1). **Limitación declarada:** no verifico que pasen.

---

## 14. A12 — COMPARABILIDAD DE FLUJOS

### Lo que se verificó correctamente

| Verificación | 2026-1S | 2026-1E |
|---|---|---|
| `comparable` | True | True |
| `n_unidades_comunes` vs `n_test` | 46 vs 46 ✔ | 45 vs 45 ✔ |
| Positivos por flujo | 39/39/39 ✔ | 40/40/40 ✔ |
| Negativos por flujo | 7/7/7 ✔ | 5/5/5 ✔ |
| Brier A-IA recalculado independientemente | 0.14977703 = publicado ✔ | 0.17908191 = publicado ✔ |
| Brier H-SIM recalculado | coincide con lo publicado ✔ | 0.10298076 = publicado ✔ |
| `declara_superioridad_de_flujo` | False ✔ | False ✔ |

**Los tres flujos usan exactamente las mismas unidades y la misma referencia.** La condición de
comparabilidad formal se cumple.

### Hallazgo R06-A12-06 — CIRCULARIDAD ESTRUCTURAL DE LA COMPARACIÓN DE FLUJOS (CRÍTICO)

**Este es el hallazgo que más compromete las conclusiones del sprint.**

```
[2026-1S] decision_autoridad coincide con Y_ref_simulada en 46/46 unidades de TEST
[2026-1E] decision_autoridad coincide con Y_ref_simulada en 45/45 unidades de TEST
```

**La referencia `Y_ref_simulada` es una función determinista de la decisión de la autoridad**
(`APROBAR`/`APROBAR_CON_OBSERVACIONES` → 1). Y **dos de los tres flujos usan esa misma decisión
como entrada**:

| Flujo | Entrada | Relación con la referencia |
|---|---|---|
| **H-SIM** | `probabilidad_ponderada_hsim` = ponderación de los 4 roles, **incluida la autoridad** (peso 0,35) | **Contiene la señal de la referencia** |
| **A-IA** | `probabilidad_combinada` de los 5 jueces (evidencias) | **Independiente de la referencia** |
| **H+A** | Si remite: **sustituye** por la probabilidad de la autoridad (`r06_flujos.py:169-177`) | **Es la referencia en 19–29 unidades** |

**Evidencia cuantitativa de la dependencia:**

```
[2026-1S] correlación entre p(AUTORIDAD) y probabilidad_ponderada_hsim = 0,881795
[2026-1E] correlación entre p(AUTORIDAD) y probabilidad_ponderada_hsim = 0,872776
```

Correlación ≈ 0,88 en ambos periodos. H-SIM no es un flujo independiente que se compara con la
referencia: es **una transformación suave de la referencia**.

**Resultado publicado y su lectura correcta:**

| Periodo | H-SIM | A-IA | H+A | Lectura del sprint | Lectura correcta |
|---|---|---|---|---|---|
| 2026-1S | 0,1845 | 0,1498 | 0,1418 | A-IA mejor que H-SIM | **A-IA es el único flujo honesto** |
| 2026-1E | 0,1030 | 0,1791 | 0,1411 | H-SIM mucho mejor | **H-SIM ≈ la referencia; no mide nada** |

En 2026-1E, H-SIM obtiene Brier 0,103 frente a 0,179 de A-IA. **Esto no demuestra que el flujo
humano simulado sea mejor predictor**: demuestra que H-SIM contiene la respuesta. El ranking
está predeterminado por construcción, no medido.

Y el ranking **se invierte entre periodos**: H-SIM es peor que A-IA en 2026-1S (0,1845 vs
0,1498) y mucho mejor en 2026-1E (0,1030 vs 0,1791). Un flujo que se compara contra una
referencia que él mismo contiene debería ser establemente mejor, no alternar. Esa alternancia es
la firma de que la comparación no mide lo que declara medir.

- **Archivos y líneas:**
  - `engines/simulation/adjudicacion.py` — `construir_referencia`: la decisión final **es** la de
    la autoridad.
  - `app/services/r06_flujos.py:139-145` — H-SIM usa `t.probabilidad_final`, que pondera la
    autoridad con peso 0,35 (`adjudicacion.py`, `PESOS_ROLES`).
  - `app/services/r06_flujos.py:169-177` — H+A sustituye la probabilidad del agente por la de
    la autoridad en las unidades remitidas.
- **¿Invalida?** **Sí, la comparación de flujos completa.** El módulo declara
  `misma_referencia: True` y `declara_superioridad_de_flujo: False`, lo cual es honesto como
  *declaración*, pero la comparación sigue publicándose con Brier, exactitud y tasas de
  revisión por flujo, y **esas cifras no admiten la interpretación de "qué flujo acierta más"**.
  No hay ningún flujo independiente de la referencia con el que comparar. La comparación
  triple es, en rigor, una comparación de **cuánta información de la autoridad contiene cada
  flujo**.

### Hallazgo R06-A12-05 — `tiempo_segundos = 0,0` (MEDIO, confirmado)

```
[2026-1S] tiempos declarados por flujo: {'H-SIM': 0.0, 'A-IA': 0.0, 'H+A': 0.0}
[2026-1E] tiempos declarados por flujo: {'H-SIM': 0.0, 'A-IA': 0.0, 'H+A': 0.0}
```

- **Archivo:** `app/services/r06_flujos.py:56-83` — `FlujoEvaluado.tiempo_segundos` nunca se
  asigna.
- **Por qué importa:** viola la regla del workspace *"un cero donde no hay dato es una
  afirmación falsa"*. El campo se publica como `tiempo_medio_ms: 0.0`, que se lee como
  "inmediato", no como "no medido". Debería ser `null` con `NO_DISPONIBLE`.

---

## 15. Qué conclusiones del experimento NO pueden sostenerse

| # | Conclusión del sprint | Estado | Razón |
|---|---|---|---|
| 1 | *"H-SIM / A-IA / H+A se comparan válidamente"* | **NO SOSTENIBLE** | La referencia es la decisión de la autoridad; H-SIM la pondera (r≈0,88) y H+A la sustituye. 46/46 y 45/45 de coincidencia. |
| 2 | *"El AUC de J4 en 2026-1E es 0,5 = discriminación equivalente al azar"* | **NO SOSTENIBLE** | Es un calibrador degenerado de un solo bloque; el 0,5 es artefacto de empates totales. |
| 3 | *"La calibración isotónica no puede cambiar el AUC"* | **FALSO** | Cambia en 5 de 12 casos; Δ=0,16 en J4 2026-1E y Δ=0,07 en J1 2026-1E. La escalera es constante por tramos e introduce empates. |
| 4 | *"El calibrador supera la línea base trivial en 2026-1E"* | **NO SOSTENIBLE** | Brier 0,1019 vs constante 0,0989; ECE 0,0677 vs 0,0105. |
| 5 | *"La calibración mejora el ECE"* | **MATIZADA** | Mejora respecto del estado previo, pero **no supera** la constante trivial en **ningún** periodo. El ECE de 2026-1E varía ×5 según los bins (0,0137 con 5 bins vs 0,0677 con 10). |
| 6 | *"Se añadió regularización por tamaño mínimo de bloque"* | **INOPERANTE** | `n_min_bloque_elegido = 0` y `fusiones = 0` en **ambos** periodos. El desempate elige el valor que desactiva la corrección. La corrección efectiva es la acotación de Laplace. |
| 7 | *"TEST se evalúa una vez, al final"* | **MATIZADA** | Cierto para el ajuste de R06; **falso para la aceptación de R06A**, que se decide sobre TEST. |
| 8 | *"Las correcciones están probadas con regresión"* | **PARCIAL** | Correcciones 1 y 3: verificadas, y esta auditoría aportó la prueba de regresión que faltaba para la 3. Corrección 2: inoperante. |

### Lo que SÍ se sostiene

- **No hay circularidad de la referencia respecto de los jueces** (refutado el contraejemplo).
- **No hay fuga entre particiones**; sello SHA-256 reproducible.
- **TEST no se usa para ajustar** el calibrador ni los pesos.
- **Las métricas publicadas se reproducen** con precisión de 1e-7 con código independiente.
- **Las fuentes están íntegras** (hash verificado contra el archivo en disco).
- **R01–R05 y el núcleo estadístico de R05 permanecen intactos.**
- **El pipeline es determinista** con semilla fija.
- **No hay datos personales en los artefactos.**
- **La acotación de Laplace elimina los niveles 0/1** y tiene prueba de regresión.

---

## 16. Recomendaciones (el auditor no corrige)

1. **Reetiquetar la comparación de flujos.** Añadir a `COMPARACION_FLUJOS_R06.json` un flujo
   **A-IA puro** como único comparador honesto, o declarar explícitamente en cada cifra que
   H-SIM y H+A contienen la señal de la referencia.
2. **Marcar las métricas de calibradores degenerados.** Propagar `calibrador_degenerado` a
   `metricas_despues` y **no publicar** `auc_roc: 0.5` sin la marca; usar `null` como ya se hace
   con `aplicable: False`.
3. **Corregir la nota del AUC** en `r06_calibracion.py:17-20` y `:51-56`: la invariancia exige
   monotonía **estricta**; una escalera constante por tramos introduce empates y cambia el AUC.
4. **Publicar `series_por_unidad`, `seleccion_n_min_bloque` y `regularizacion_bloques`** en
   `RESULTADOS_PAV_R06.json` (el ejecutor ya los calcula; solo hay que copiarlos).
5. **Revisar el desempate de `n_min_bloque`.** Elegir el menor valor ante empate **anula la
   regularización**. Si la regularización es una decisión de diseño, el desempate debería
   favorecer el mayor valor, o el empate debería declararse como "no concluyente".
6. **Reconsiderar el uso de TEST en la aceptación de R06A.** Si TEST debe permanecer reservado,
   la decisión de promover R06A debería tomarse con VALIDATION, o declararse explícitamente que
   TEST deja de estar reservado.
7. **`tiempo_segundos` → `null`** cuando no se mide.
8. **Eliminar `rng` no usado** en `simulador.py:126`.
9. **Declarar el rango censurado** `[0.02, 0.97]` de `_mapear_senal` al publicar la distribución
   de los jueces, para que las saturaciones no se lean como mediciones.
10. **Adjuntar un artefacto de la corrida defectuosa** (o un test que reproduzca el nivel 1,0)
    para que las cifras citadas en los docstrings (4,1156 / 3,177) sean reproducibles.

---

## 17. Ataques que NO encontraron nada

Se declaran explícitamente, con lo que se ejecutó:

| Ataque | Qué se ejecutó | Por qué no hay hallazgo |
|---|---|---|
| **A01** Circularidad | Sustitución en memoria de los 5 jueces por constantes 0/1; ocultamiento de evidencia POSTERIOR; inspección de firmas; reconstrucción desde artefacto | La referencia **no cambió** al corromper los jueces (prueba decisiva). 0/60 unidades afectadas al ocultar POSTERIOR. 0 discrepancias en 240 reconstrucciones. |
| **A02** Fuga | Intersecciones de los 3 pares, duplicados, sello SHA-256 recalculado, consistencia con el artefacto por unidad, ambas rutas | 0 intersecciones, 0 duplicados, sello **reproducido exactamente** en ambos periodos. |
| **A05** Métricas | Recálculo desde cero de Brier, ECE, Log Loss y AUC; verificación de las sustituciones paso a paso; sensibilidad a bins | Todas las cifras coinciden con delta ≤ 3,3e-7 en ambos periodos. Las sustituciones cierran. |
| **A07** Privacidad | 26 JSON + 2 Excel, 4 patrones PII + 15 claves sospechosas, criterio estricto sobre nombres | 0 coincidencias en todos los artefactos. `n_docentes`/`nombre_area` son agregados, no personas. |
| **A08** Integridad | SHA-256 recalculado contra el archivo en disco, coherencia interna del registro | Ambos hashes **coinciden** exactamente. Registro coherente. |

**Nota sobre A03, A04, A06, A09, A11, A12.** Estos ataques **sí** encontraron defectos, pero
también dejaron constancia de lo que verificaron sin hallazgo:

- **A03** confirmó que TEST no ajusta el calibrador ni los pesos (contrato duro, firma del
  selector, conjuntos disjuntos).
- **A04** confirmó monotonía no decreciente en los 12 jueces-periodo y **ausencia total de
  niveles 0/1**.
- **A06** confirmó la monotonía punto a punto (0 violaciones de 91 pares) y que el AUC del
  **algoritmo combinado** es idéntico antes y después en ambos periodos.
- **A09** confirmó que **ninguna** ronda histórica R01–R05 fue alterada (5 prefijos, 0 archivos).
- **A11** confirmó las correcciones 1 y 3, y aportó la prueba de regresión faltante.
- **A12** confirmó que las unidades y la referencia son idénticas en los tres flujos.

---

## 18. Limitaciones de esta auditoría

1. **No ejecuté las pruebas del sprint** (`tests/r06/`). Verifico que existen, no que pasan.
2. **No inspeccioné PNG ni PPTX** en busca de PII incrustada (fuera de mis rutas de escritura).
3. **No verifiqué el hash previo de la fuente**: solo el estado actual en disco.
4. **La estructura de 2026-1E cambió durante la auditoría**; los hashes de sus artefactos
   podrían haber variado entre lecturas. Las cifras citadas provienen de la lectura final.
5. **No re-ejecuté el pipeline completo** (`ejecutar_r06.py`): habría sobrescrito artefactos de
   otros agentes. La reproducibilidad se verificó por componentes.
6. **La correlación 0,88 de A12** es una medida descriptiva; no es una prueba formal de
   circularidad. La prueba formal es la coincidencia 46/46 y 45/45 entre `decision_autoridad` y
   `Y_ref_simulada`.

---

## 19. Trazabilidad de la evidencia

| Artefacto | Ruta |
|---|---|
| Script de auditoría | `PLATAFORMA_VALIDACION_EXPERIMENTAL_TESIS/scripts/auditoria_r06.py` |
| Salida JSON | `PLATAFORMA_VALIDACION_EXPERIMENTAL_TESIS/auditoria_r06_salida.json` |
| Resultados 2026-1S | `BATCH3_1_ACTUALIZACION_V2/SPRINT_03_R06_.../03_RESULTADOS/` |
| Resultados 2026-1E | `BATCH3_1_ACTUALIZACION_V2/SPRINT_03_R06_.../03_RESULTADOS_2026_1E/` |
| Código auditado | `PLATAFORMA_VALIDACION_EXPERIMENTAL_TESIS/engines/simulation/`, `app/services/r06_*.py`, `scripts/ejecutar_r06.py` |

**Reproducción:**

```powershell
cd PLATAFORMA_VALIDACION_EXPERIMENTAL_TESIS
$env:PYTHONIOENCODING='utf-8'
python scripts/auditoria_r06.py --json auditoria_r06_salida.json
# Ataque individual:
python scripts/auditoria_r06.py --solo A12
```

---

## 20. Conclusión

R06 es un experimento **metodológicamente serio**: particiones correctas, sin fuga, sin
circularidad de la referencia, métricas que se reproducen con precisión de 1e-7, determinismo
verificado, fuentes íntegras y material histórico intacto. La disciplina de declarar lo ausente
(`AUSENTE`, `null`, `NO_CALIBRABLE`) se aplica de forma consistente y es un mérito real.

Pero la auditoría adversarial encontró **cuatro defectos críticos** que una revisión
confirmatoria no habría visto, y que **el constructor no reportó**:

1. La **comparación de flujos está estructuralmente contaminada** por la referencia.
2. Un **calibrador degenerado publica AUC = 0,5** sin marca de invalidez.
3. La **nota teórica del AUC es incorrecta** y el AUC **sí cambia** al calibrar.
4. La corrección de **regularización de bloques es inoperante**: `n_min_bloque = 0` y
   `fusiones = 0` en ambos periodos, ahora **confirmado por los propios artefactos** que el
   constructor publicó durante la auditoría.

Los cuatro **sobrevivieron a la regeneración de artefactos** que ocurrió mientras se auditaba,
lo que descarta que fueran artefactos de una corrida obsoleta.

Ninguno de estos defectos invalida la **maquinaria estadística**; todos invalidan
**afirmaciones concretas** que el sprint publica. Por eso el veredicto es
**APROBADO_CON_OBSERVACIONES** y no APROBADO: los resultados pueden publicarse **si y solo si**
se corrigen o se retiran las ocho conclusiones de la sección 15.

**Nota de proceso para el investigador.** Durante esta auditoría ocurrieron dos escrituras
concurrentes sobre el material auditado: la regeneración de los resultados de 2026-1S y la
modificación de un archivo **rastreado** (`app/backend/main.py`, +85 líneas de otra ronda).
Ambas son ajenas a R06, pero significan que **el árbol de trabajo no estuvo congelado** mientras
se auditaba un experimento sellado. La auditoría pudo completarse porque verificó hashes y
recalculó desde los artefactos finales; conviene que el investigador decida si el paralelismo
entre rondas es aceptable para las siguientes auditorías.

---

*Informe de auditoría adversarial — R06 / SPRINT_03. El auditor no modificó ningún archivo bajo
auditoría; los defectos se reportan, no se corrigen.*
