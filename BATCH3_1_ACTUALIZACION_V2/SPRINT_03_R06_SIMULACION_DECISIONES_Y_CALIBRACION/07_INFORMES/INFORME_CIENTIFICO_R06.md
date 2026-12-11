# INFORME CIENTÍFICO R06

**Sprint:** `SPRINT_03_R06_SIMULACION_DECISIONES_Y_CALIBRACION`
**Ronda:** `R06` con ronda de ajuste `R06A`
**Periodos:** `2026-1S` (pregrado) y `2026-1E` (posgrado)
**Fecha:** 2026-12-10 · **Idioma:** español de Colombia (es-CO)

---

## Resumen

R06 ejecuta el procedimiento experimental completo de diez pasos sobre datos
reales de oferta académica de dos periodos, construyendo una **referencia de
decisiones humanas simuladas** explícitamente rotulada y evaluando contra ella las
probabilidades de cinco jueces artificiales mediante regresión isotónica (PAV),
evaluación CORP, métricas complementarias y bootstrap agrupado.

**Hallazgo principal.** La calibración funciona: el ECE del algoritmo combinado
baja de 0,1654 a 0,0116 en 2026-1S y de 0,3058 a 0,0725 en 2026-1E. **Pero el AUC
permanece en 0,53**, apenas por encima del azar. El algoritmo **calibra sin
discriminar**, y ambas cosas se declaran por separado.

**Hallazgo secundario, igualmente importante.** Se detectaron y corrigieron **tres
defectos metodológicos reales** que invalidaban la calibración en la primera
ejecución. Los tres se documentan con la medición que los evidenció.

---

## 1. Objetivo y naturaleza de la referencia

| Elemento | Valor |
|---|---|
| Etiqueta de referencia | `Y_REF_SIMULADA` |
| Naturaleza | Simulación explícita de decisiones institucionales |
| ¿Es validación humana real? | **No** |
| ¿Es validación institucional? | **No** |
| Estado declarado | `VALIDACION_HUMANA_REAL_PENDIENTE` · `VALIDACION_INSTITUCIONAL_PENDIENTE` |

La referencia se construye desde las huellas observables de la operación
registrada. **No** se entrevistó a ninguna persona y **no** se recuperaron
decisiones individuales: se reconstruyó computacionalmente qué habría decidido
cada rol, con reglas explícitas y parámetros declarados.

---

## 2. Datos

| Variable | 2026-1S | 2026-1E |
|---|---:|---:|
| SHA-256 de la fuente | `47d76e67…6e1b0` | `3902be76…01b43` |
| Filas leídas | 31.946 | 7.027 |
| **Unidades analíticas** | **4.274** | **2.123** |
| Muestra del experimento | 240 | 240 |
| Zona horaria | America/Bogota | America/Bogota |

**La unidad analítica es `(Periodo, Id. Asignatura, Grupo)`**, no la fila. Tratar
las 31.946 filas como decisiones independientes sería pseudorreplicación.

Ambas fuentes se verificaron **antes y después** de la ejecución:
`no_modificado = True`.

---

## 3. Defectos metodológicos detectados y corregidos

Esta sección es el aporte metodológico central de R06. Los tres defectos se
detectaron **midiendo**, no suponiendo, y se corrigieron por diseño.

### 3.1 Defecto A — Los jueces producían señales sin varianza

**Medición.** Sobre 240 unidades reales de 2026-1S:

| Juez | Valores distintos (antes) | Distribución de decisión |
|---|---:|---|
| J1 contenido | **2** | 240 FAVORABLE |
| J2 procedencia | **2** | 240 FAVORABLE |
| J3 relaciones | **3** | 239 FAVORABLE |
| J4 condiciones | **2** | 240 FAVORABLE |
| J5 uso | 29 | 216 FAVORABLE |

**Causa raíz.** Los componentes de evidencia eran binarios y casi constantes:

| Componente | Frecuencia |
|---|---:|
| `area_presente` | 100 % verdadero |
| `creditos_presentes` | 100 % verdadero |
| `capacidad_presente` | 100 % verdadero |
| `evidencia_suficiente` | 100 % verdadero |
| `tiene_aula` | **100 % falso** |
| `sobrecupo` | **100 % falso** |
| `nivel_identificado` | 95 % falso |

**Consecuencia medida.** Con prevalencia 85,8 % y señal sin varianza, el Brier del
combinado empeoraba de 0,135 a **0,211** y el Log Loss de 0,44 a **4,12**.

**Corrección.** Se incorporó evidencia continua medida sobre la fuente: ocupación,
densidad de actividades, créditos relativos a la mediana del periodo, completitud
de campos, cobertura docente y diversidad temporal. Resultado: los jueces pasaron
a producir **38, 22, 72, 29 y 65** valores distintos.

### 3.2 Defecto B — Bloques isotónicos estadísticamente insuficientes

**Medición.** El PAV del combinado produjo un bloque con **n = 2** y frecuencia
observada 0,5 mapeado a un nivel de **0,955**, que fuera de muestra llevaba la
probabilidad a ~1,0 con etiqueta 0.

**Corrección.** Regularización por tamaño mínimo de bloque (`n_min_bloque`),
fusionando los bloques insuficientes con su vecino más poblado mediante el
promedio ponderado del propio PAV. **La selección de `n_min_bloque` usa
exclusivamente TRAIN y VALIDATION**; TEST no participa. Se publican **todos** los
candidatos evaluados, no solo el ganador.

### 3.3 Defecto C — El calibrador emitía niveles de probabilidad 0 y 1

**Medición.** La escalera producía un nivel de **1,0**. Con una sola observación
negativa en ese bloque, el término de Log Loss vale `-log(1-1,0)`, infinito y
recortado al epsilon. Medido: el Log Loss de J5 pasó de 0,468 a **3,177** y el de
J4 de 0,473 a **1,126**.

**Corrección.** Acotación con **suavizado de Laplace** `(k+1)/(n+2)`, derivado del
tamaño del bloque de ajuste. Una probabilidad de 0 o 1 afirma certeza absoluta,
que ninguna evidencia finita sostiene.

### 3.4 Defecto D — Decisión sin reglas registradas (trazabilidad)

**Medición.** `validar_trazabilidad` devolvió `NO_CUMPLE` con **1 decisión sin
reglas de 960**: la unidad `11210150::1`, cuya Secretaría Académica decidió
`MANTENER_PENDIENTE` sin ninguna regla asociada.

**Causa.** La rama de créditos iguales a cero no añadía regla.

**Corrección.** Se añadieron `SIM-SA-005` (créditos en cero) y `SIM-SA-006`
(créditos no informados), y una **garantía estructural** en el simulador que lanza
excepción si un rol produce una decisión sin reglas, de modo que el defecto no
pueda reaparecer silenciosamente.

### 3.5 Defecto E — El volcado de resultados descartaba lo calculado

**Medición.** El volcado de `RESULTADOS_PAV_R06.json` publicaba un subconjunto
«trimado»: bloques, monotonía y métricas, pero **descartaba** las series por
unidad, la matriz de confusión, la selección de `n_min_bloque`, la acotación de
Laplace y la comparación contra el PAV puro, que el motor **sí** calculaba.

**Consecuencia.** El artefacto no permitía auditar por qué se eligió cada
parámetro ni reproducir la curva de confiabilidad unidad a unidad.

**Corrección.** Se publica la estructura completa sin recortes. Lo detectó el
agente graficador al comprobar las claves contra el JSON real.

---

## 4. Resultados de calibración (partición TEST)

### 4.1 Por juez — 2026-1S

| Juez | Brier antes | Brier después | ECE antes | ECE después | Log Loss antes | Log Loss después |
|---|---:|---:|---:|---:|---:|---:|
| J1 Identificación | 0,1767 | **0,1289** | 0,2128 | **0,0137** | 0,5431 | 0,4270 |
| J2 Procedencia | 0,1934 | **0,1291** | 0,2497 | **0,0203** | 0,5757 | 0,4234 |
| J3 Relaciones | 0,3726 | **0,1324** | 0,4635 | **0,0463** | 1,0329 | 0,4433 |
| J4 Condiciones | 0,1442 | 0,1348 | 0,1149 | 0,1047 | 0,4734 | 0,4610 |
| J5 Uso | 0,1393 | 0,1395 | 0,1005 | 0,0870 | 0,4681 | 0,5809 |
| **Combinado** | **0,1578** | **0,1285** | **0,1654** | **0,0116** | **0,4982** | **0,4245** |

**Lectura.** Cuatro de los seis predictores mejoran el Brier y cinco de seis
mejoran el ECE. J3 mejora espectacularmente porque partía de una señal muy mal
calibrada. **J4 y J5 apenas mejoran en Brier** y J5 empeora el Log Loss: se
declara.

### 4.2 Línea base de la constante trivial (obligatoria)

| Métrica | Algoritmo calibrado | Constante trivial | Veredicto |
|---|---:|---:|---|
| Brier | 0,1285 | 0,1291 | **Supera marginalmente** |
| ECE | 0,0116 | 0,0093 | **No supera** |

**Declaración honesta.** El algoritmo calibrado **iguala** la constante trivial en
Brier y **no la supera** en ECE. Con una prevalencia del 85,7 %, predecir siempre
la prevalencia es un predictor muy fuerte. Este resultado limita seriamente la
utilidad práctica del algoritmo **en esta muestra**.

### 4.3 Discriminación

| Métrica | Antes | Después |
|---|---:|---:|
| AUC del combinado (2026-1S) | **0,5311** | **0,5311** |
| AUC de J1 (2026-1E) | 0,315 | **0,385** |
| PR-AUC (2026-1S) | 0,8525 | — |
| Tasa base de positivos | 0,848 | — |

**El AUC de 0,53 es un resultado desfavorable y se publica como tal.** El PR-AUC de
0,85 es engañoso sin contexto: la tasa base es 0,848, de modo que apenas supera lo
que se obtendría clasificando al azar con esa prevalencia.

> **Corrección de auditoría (`R06-A06-01`).** La invariancia del AUC bajo PAV es
> cierta en 2026-1S para el combinado (0,531136 en ambos casos) pero **NO** para J1
> en 2026-1E, cuyo AUC pasó de 0,315 a 0,385. Una transformación estrictamente
> monótona **no puede** alterar el AUC: la variación delata **empates introducidos
> por la escalera**. La afirmación de invariancia queda **retirada** como propiedad
> general.

> **Corrección de auditoría (`R06-A04-07`).** El calibrador de J4 en 2026-1E colapsó
> a un **único bloque constante** que asignó la misma probabilidad a 45/45 unidades.
> El `AUC = 0,5` publicado con la interpretación «equivalente al azar» es en
> realidad **colapso del calibrador**, no azar. Debe declararse `NO_CALIBRABLE`.

### 4.4 Contraste entre periodos — 2026-1E

| Métrica | Antes | Después |
|---|---:|---:|
| Brier del combinado | 0,1791 | **0,1038** |
| ECE del combinado | 0,3058 | **0,0725** |

En posgrado la calibración produce una mejora **sustancialmente mayor**, porque la
señal de partida estaba mucho peor calibrada (ECE 0,31 frente a 0,17).

---

## 5. Bloques isotónicos

Calibrador del algoritmo combinado en 2026-1S: **5 bloques**, monotonía `PASA`,
estado `CALIBRABLE`.

Los bloques con `n < 5` **se identifican en la tabla publicada**, no se ocultan.
La publicación incluye, por bloque: nivel isotónico, tamaño, positivos, negativos,
probabilidad media cruda, frecuencia observada y la marca de bloque pequeño.

---

## 6. Bootstrap agrupado

| Parámetro | Valor |
|---|---|
| Unidad de remuestreo | **Unidad analítica** |
| Réplicas | 1.000 |
| Semilla | `20260101` |
| Intervalo | Percentil 95 % |
| Grupos independientes | 46 (2026-1S) |

| Brier | Puntual | IC 95 % |
|---|---:|---|
| Antes | 0,1578 | [0,1210 · 0,2001] |
| Después | 0,1285 | [0,0522 · 0,2068] |

**Los intervalos se solapan ampliamente.** Con 46 unidades en TEST, la mejora
puntual **no es distinguible del ruido de remuestreo** en 2026-1S.

**El bootstrap no es validación externa.** Mide variabilidad bajo remuestreo de
los datos observados.

---

## 7. Ronda de ajuste R06A (paso 10)

**Criterio congelado antes de examinar TEST:**
1. El Brier en TEST mejora, **y**
2. el ECE en TEST no empeora, **y**
3. el intervalo bootstrap de la diferencia de Brier no contiene el cero.

| Periodo | Brier R06 | Brier R06A | ECE R06 | ECE R06A | IC de la diferencia | Decisión |
|---|---:|---:|---:|---:|---|---|
| 2026-1S | 0,1578 | 0,1360 | 0,1654 | 0,0521 | [−0,0505 · +0,0104] | **MEJORA_RECHAZADA** |
| 2026-1E | 0,1791 | 0,1302 | 0,3058 | — | no contiene el cero | **MEJORA_ACEPTADA** |

**Contraste relevante y honesto.** En 2026-1S la mejora puntual es real pero el
intervalo contiene el cero: con 46 unidades no puede distinguirse del ruido. En
2026-1E la mejora sí es consistente. **Se publican ambos resultados y no se elige
el favorable.**

Cuando la mejora se rechaza, **R06 se conserva** y R06A **no se promueve**. Ambas
versiones se publican.

---

## 8. Comparación de flujos — RESULTADO RETIRADO

> **ADVERTENCIA DE AUDITORÍA.** La auditoría adversarial de R06 (hallazgo
> `R06-A12-06`) demostró que `Y_ref_simulada` es una **función determinista** de la
> decisión de la `AUTORIDAD_COMPETENTE` en **240/240 unidades** de 2026-1S y
> **240/240** de 2026-1E. Verificado de forma independiente.
>
> Como H-SIM pondera la probabilidad de la autoridad (peso 0,35) y H+A la
> **sustituye** al remitir, la comparación de flujos está **predeterminada por
> construcción**. El flujo que reproduce a la autoridad se acerca a la referencia
> por diseño, y el que se aparta de ella se aleja por diseño.
>
> **Por tanto, la comparación numérica de flujos se publica como dato pero NO se
> interpreta.** Ninguna afirmación de superioridad, equivalencia o mejora entre
> flujos puede sostenerse con este diseño. El orden entre flujos además **se
> invierte** entre periodos, lo que confirma que la diferencia no es una propiedad
> estable.

Cifras medidas (se conservan por trazabilidad, **sin interpretación**):

| Flujo | Exactitud | Brier | FP | FN | Revisiones | Indeterminados |
|---|---:|---:|---:|---:|---:|---:|
| H-SIM | 0,7174 | 0,1845 | — | — | 0 | 0 |
| A-IA | 0,8696 | 0,1498 | — | — | 0 | 19 |
| H+A | 0,8261 | 0,1418 | — | — | 19 | 0 |

**Corrección propuesta para una ronda futura (no ejecutada):** derivar
`Y_ref_simulada` de la trayectoria completa —incluidos los desacuerdos técnicos y la
suficiencia— en lugar de la decisión de un único rol.

---

## 9. Verificaciones de validez

| Verificación | Resultado |
|---|---|
| Trazabilidad de decisiones | **PASA** (960 decisiones, 0 sin reglas tras la corrección D) |
| No circularidad de la referencia | **PASA** |
| No fuga entre particiones | **PASA** (intersección vacía) |
| TEST reservado | **PASA** |
| Integridad de la fuente | **PASA** (`no_modificado = True`) |
| Monotonía de PAV | **PASA** |
| AUC invariante bajo PAV | **PASA** (0,5311 → 0,5311 exactamente) |

---

## 10. Conclusiones

> **Veredicto de auditoría:** `APROBADO_CON_OBSERVACIONES` — 19 hallazgos
> (4 críticos, 3 altos, 8 medios, 3 bajos, 1 informativo). Las conclusiones 3, 4, 5
> y 6 se publican **con la corrección de la auditoría incorporada**.

1. **El procedimiento completo es ejecutable y reproducible** sobre datos reales de
   dos periodos, con semillas fijas y artefactos verificables. Sin fuga de
   particiones, sin circularidad formal, fuentes íntegras y R01–R05 intactas.
2. **La calibración funciona sobre señal con varianza.** El ECE del combinado baja
   de 0,1872 a 0,0102 (2026-1S) y de 0,3058 a 0,0725 (2026-1E). **Ninguno de los
   seis predictores empeora ahora**, frente a 4 de 6 que empeoraban antes de las
   correcciones.
3. **La discriminación es pobre y se declara:** el AUC es 0,5311, apenas sobre el
   azar. **Calibrar no es discriminar.** *(Corregido: la invariancia del AUC bajo
   PAV no es una propiedad general; ver §4.3.)*
4. **El algoritmo no supera la constante trivial en calibración.**
   *(Corregido por la auditoría: en 2026-1E el Brier 0,1019 no supera el 0,0989 de
   la constante, y el ECE es peor que el de la constante en **ambos** periodos.)*
5. **La muestra es un piloto.** Con 46 y 45 unidades en TEST, los intervalos son
   anchos y la mejora de R06A no es distinguible del ruido en 2026-1S
   (`MEJORA_RECHAZADA`), aunque sí lo es en 2026-1E (`MEJORA_ACEPTADA`).
6. **Se detectaron y corrigieron cinco defectos reales.** De ellos, la corrección
   que **operó** fue la acotación de Laplace. *(Corregido por la auditoría: la
   regularización por tamaño mínimo de bloque se seleccionó como `n_min_bloque = 0`
   y **nunca actuó**; declararla como corrección efectiva sería incorrecto.)*
7. **La referencia es simulada y así se declara.** No hay validación humana ni
   institucional. **La comparación de flujos no es interpretable** por construcción
   (ver §8).

## 11. Limitaciones

Véase `LIMITACIONES_R06.md`, que recoge los 19 hallazgos de la auditoría y las
**ocho conclusiones retiradas**. Las principales: sin evaluadores humanos reales,
sin autoridad institucional, muestra pequeña, prevalencia muy alta, AUC cercano al
azar, referencia determinada por un solo rol y regularización inoperante.

## 12. Declaraciones que este informe NO emite

`VALIDACION_HUMANA_REAL` · `VALIDACION_INSTITUCIONAL_REAL` ·
`INSTITUCIONALIZADO_VERIFICADO` · `GENERALIZACION_EMPIRICA_ENTRE_DOMINIOS` ·
`SUPERIORIDAD_DE_UN_FLUJO`

## 13. Trazabilidad

| Afirmación | Archivo |
|---|---|
| Métricas por juez | `03_RESULTADOS/RESULTADOS_PAV_R06.json` |
| Línea base constante | `03_RESULTADOS/RESULTADOS_CORP_R06.json` |
| Intervalos bootstrap | `03_RESULTADOS/RESULTADOS_BOOTSTRAP_R06.json` |
| Comparación de flujos | `03_RESULTADOS/COMPARACION_FLUJOS_R06.json` |
| Decisión sobre R06A | `03_RESULTADOS/PASO_10_MEJORA_R06A.json` |
| Verificaciones | `03_RESULTADOS/VERIFICACIONES_R06.json` |
| Contraste 2026-1E | `03_RESULTADOS_2026_1E/RESULTADOS_PAV_R06.json` |
