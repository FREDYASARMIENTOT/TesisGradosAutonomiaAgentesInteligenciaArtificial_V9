# DIAGNÓSTICO Y AUDITORÍA R06 → R07

**Repositorio:** `TesisGradosAutonomiaAgentesInteligenciaArtificial_V9`
**Ronda auditada:** `R06` / `R06A` · **Ronda a diseñar:** `R07`
**Fecha:** 2026-12-10 · **Idioma:** español de Colombia (es-CO)
**Naturaleza:** auditoría de solo lectura sobre artefactos reales. **No se ejecutó R07.**

---

## 0. Resumen ejecutivo

La auditoría de R06 sobre sus artefactos originales —no sobre resúmenes— produce un
hallazgo que **reencuadra por completo el problema de R07**:

> **La referencia de R06 es esencialmente aleatoria. No depende de la evidencia.**

Consecuencias medidas:

| Hecho medido | Valor | Implicación |
|---|---|---|
| Correlación de cada juez con la referencia | entre **−0,058 y +0,083** | Los jueces no miden nada relacionado con la referencia |
| AUC de cada juez (n=240) | entre **0,449 y 0,570** | Ruido puro |
| AUC de una combinación logística ajustada en TRAIN+VALIDATION | **0,4625 / 0,3650** en TEST | **Peor que el azar**: no hay señal que extraer |
| Cambio de decisión de cada rol al cambiar solo la semilla | **30/30 unidades en los 4 roles** | Los roles **sortean**, no deciden por evidencia |
| Cambio de la etiqueta binaria de referencia entre semillas | **6 a 13 de 30 unidades** | La referencia es inestable por construcción |
| AUC de la decisión de autoridad contra la referencia | **1,0000 exacto** | La referencia **es** la autoridad |

**Por tanto, el AUC ≈ 0,53 de R06 no es un fallo de modelado ni de calibración: es
la consecuencia matemática de evaluar cualquier predictor contra una etiqueta que
no depende de las variables observadas.**

R07 no puede resolverse cambiando pesos, umbrales ni modelos. Exige **rediseñar la
referencia** para que dependa de la evidencia, y **rediseñar los jueces** para que
midan algo que la referencia mida.

---

## 1. Estado real de R06

### 1.1 Qué quedó terminado

| Componente | Estado | Evidencia |
|---|---|---|
| Simulador de cuatro roles | Completo y trazable | 960 decisiones por periodo |
| Referencia `Y_ref_simulada` | Construida, formalmente no circular | `VERIFICACIONES_R06.json` |
| Cinco jueces con evidencia continua | Completo | 22 a 72 valores distintos |
| Particiones por unidad | Completas, selladas | 147/47/46 y 148/47/45 |
| PAV con regularización y Laplace | Completo | Bloques publicados |
| CORP con línea base constante | Completo | `RESULTADOS_CORP_R06.json` |
| Bootstrap agrupado | Completo | 1.000 réplicas |
| Exportación Excel | Completa | 9 hojas por periodo |
| Presentación | Completa | 26 diapositivas con notas |
| Motor de mejora de skills | Completo | 34 lecciones |

### 1.2 Qué pruebas pasaron

| Suite | Resultado |
|---|---|
| `tests/r06` | **64 pasan** |
| `tests/skills` | **38 pasan** |
| Suites rápidas (statistical, discernment, unit, privacy, adversarial) | **539 pasan** |
| Integración | **196 pasan** |
| **Total del repositorio** | **1.011 pasan, 0 fallan** |

**Nota de auditoría:** las pruebas verifican **mecánica**, no **validez**. Pasan
porque el código hace lo que dice hacer. Ninguna prueba comprueba que la
referencia dependa de la evidencia, porque ese requisito nunca se formuló.

### 1.3 Resultados favorables (verificados)

| Resultado | Valor | Verificación |
|---|---|---|
| La calibración reduce el ECE | 0,1872 → **0,0102** (2026-1S) | `RESULTADOS_PAV_R06.json` |
| Ningún juez empeora tras calibrar | **0 de 6** | Idem |
| No hay fuga entre particiones | Intersección vacía | `VERIFICACIONES_R06.json` |
| La referencia no depende de predicciones de jueces | Contraejemplo superado | Auditoría R06 `A01` |
| Fuentes íntegras | Hash idéntico antes y después | Verificado |
| Sin datos personales | 0 PII en 26 JSON y 2 Excel | Auditoría R06 `A07` |

### 1.4 Resultados desfavorables (verificados)

| Resultado | Valor | Gravedad |
|---|---|---|
| AUC del algoritmo combinado | **0,5311 / 0,5120** | Crítica |
| AUC en TEST | **0,5458 / 0,3750** | Crítica |
| Correlación juez–referencia | **≈ 0** | Crítica |
| No supera la constante trivial en ECE | 0,0102 vs 0,0093 | Alta |
| Combinación ajustada resulta peor que el azar | 0,4625 / 0,3650 | Crítica |
| Prevalencia positiva | 86,7 % / 89,2 % | Alta |
| TEST de tamaño reducido | 46 y 45 unidades | Alta |

### 1.5 Conclusiones retiradas en R06 (vigentes)

1. «H+A reduce el Brier respecto de A-IA» — predeterminado por construcción.
2. «Los flujos H-SIM y A-IA discrepan y eso es un resultado» — no interpretable.
3. «El AUC invariante bajo PAV verifica la correctitud» — falso para J1 en 2026-1E.
4. «El calibrador de J4 se comporta como azar» — era colapso.
5. «La regularización por tamaño de bloque corrigió el efecto» — nunca actuó.
6. «El algoritmo combinado supera la constante trivial» — no la supera en ECE.
7. «TEST permaneció reservado» — se consumió en la decisión de R06A.
8. «El procedimiento produce un resultado interpretable por flujo» — no lo permite.

---

## 2. Los 18 problemas, auditados y clasificados

| # | Problema | Estado | Medición propia | Evidencia |
|---|---|---|---|---|
| 1 | AUC combinado ≈ 0,5311 | **PENDIENTE — CAUSA RAÍZ IDENTIFICADA** | AUC 0,5005 (todo), 0,5458 (TEST) | `auditoria_r07_diagnostico_r06.py` |
| 2 | PR-AUC 0,8525 vs prevalencia 0,848 | **LIMITACIÓN ESTRUCTURAL** | El PR-AUC apenas supera la tasa base | `RESULTADOS_PAV_R06.json` |
| 3 | Discriminación baja pese a calibrar | **PENDIENTE — CAUSA RAÍZ IDENTIFICADA** | r(juez, Y_ref) ≈ 0 | `auditoria_r07_diagnostico_r06.py` |
| 4 | Comparación de flujos afectada por la autoridad | **PENDIENTE** | H-SIM AUC 0,8699 por usar a la autoridad | Idem |
| 5 | `Y_ref` determinista respecto de la autoridad | **CONFIRMADO: 240/240** | AUC(authority) = 1,0000 exacto | Idem |
| 6 | No depender de jueces ≠ ser independiente de los flujos | **PENDIENTE — REQUISITO MAL FORMULADO** | La circularidad es con H-SIM y H+A, no con los jueces | Auditoría R06 |
| 7 | TEST usado en la promoción de R06A | **PENDIENTE** | El criterio se evalúa sobre TEST | `PASO_10_MEJORA_R06A.json` |
| 8 | Regularización de bloques inoperante | **CONFIRMADO** | `n_min_bloque = 0`, `fusiones = 0` en ambos periodos | `RESULTADOS_PAV_R06.json` |
| 9 | Calibradores degenerados y empates | **PARCIALMENTE CORREGIDO** | Se distingue COLAPSO de RANGO_ESTRECHO; el AUC sigue variando en J1 2026-1E | Idem |
| 10 | Rango comprimido de probabilidades | **LIMITACIÓN ESTRUCTURAL** | Rango del combinado: 0,076 | Idem |
| 11 | Dependencia de un solo campo | **PENDIENTE** | J5 depende de `inscritos` y `ocupacion` | `engines/simulation/jueces.py` |
| 12 | Alta prevalencia positiva | **LIMITACIÓN ESTRUCTURAL** | 86,7 % / 89,2 % | Medido |
| 13 | TEST reducido | **LIMITACIÓN ESTRUCTURAL** | 46 y 45 unidades con 6 y 5 negativos | Medido |
| 14 | Inestabilidad de métricas e intervalos | **CONFIRMADO** | La etiqueta cambia en 6–13 de 30 unidades al cambiar la semilla | `auditoria_r07_aleatoriedad.py` |
| 15 | Descomposición CORP incompleta | **CONFIRMADO** | Solo J4 y el combinado publican `paso_a_paso` | `RESULTADOS_PAV_R06.json` |
| 16 | Distribuciones Bootstrap no publicadas | **CONFIRMADO** | Se publica puntual e IC, no la lista de réplicas | `RESULTADOS_BOOTSTRAP_R06.json` |
| 17 | Sin validación humana ni institucional | **LIMITACIÓN ESTRUCTURAL** | `EVALUACION_HUMANA_NO_DISPONIBLE` | `VERIFICACIONES_R06.json` |
| 18 | Inconsistencias entre artefactos | **CONFIRMADO — 4 casos** | Ver §3 | `auditoria_r07_consistencia.py` |

---

## 3. Inconsistencias documentales confirmadas

Medidas con `scripts/auditoria_r07_consistencia.py`:

| # | Inconsistencia | Reportado | Real (JSON) | Gravedad |
|---|---|---|---|---|
| 1 | Brier del combinado 2026-1E | 0,1019 | **0,1023** | Media |
| 2 | ECE del combinado 2026-1E | 0,0725 | **0,0687** | Media |
| 3 | Brier de R06A en 2026-1S | 0,1360 | **0,1188** | Alta |
| 4 | Lecciones declaradas | 32 (`SKILLS_VERSIONAMIENTO.md`) | **34** (código y changelog) | Media |

**Causa raíz común:** los informes ejecutivo y científico se redactaron **antes** de
la última reejecución (tras las correcciones D04/D08/D09) y no se regeneraron. Los
JSON son la fuente de verdad y son internamente consistentes.

**No se corrigieron los informes** en esta fase: la instrucción prohíbe modificar
artefactos de R06. Se registran como hallazgo y R07 publicará sus cifras desde el
JSON generado.

---

## 4. Diagnóstico del discriminador: causa raíz demostrada

### 4.1 La evidencia no predice la referencia

Medido con `scripts/auditoria_r07_senal_origen.py` sobre las 240 unidades reales de
2026-1S, usando las **evidencias de origen** (no las probabilidades de los jueces):

| Evidencia | AUC | r con Y_ref | Valores distintos |
|---|---:|---:|---:|
| `capacidad` | 0,5833 | +0,070 | 45 |
| `creditos` | 0,5557 | −0,007 | 12 |
| `inscritos` | 0,5438 | +0,028 | 79 |
| `cobertura_docente` | 0,5293 | +0,029 | 29 |
| `n_docentes` | 0,5231 | +0,027 | 13 |
| `completitud_campos` | 0,5000 | +0,000 | **1** (constante) |
| `evidencia_suficiente` | 0,5000 | — | **1** (constante) |
| `nivel_mixto` | 0,5000 | — | **1** (constante) |
| `ocupacion` | 0,4556 | −0,004 | 113 |
| `densidad_actividades` | 0,4501 | −0,001 | 28 |

**Ninguna evidencia de origen alcanza AUC 0,59.** Con 240 unidades, un AUC de 0,58
está dentro del ruido. **La referencia no es función de la evidencia disponible.**

### 4.2 Los roles deciden al azar

Medido con `scripts/auditoria_r07_aleatoriedad.py`: se simularon 30 unidades con
**40 semillas distintas**, manteniendo la evidencia idéntica.

| Rol | Unidades cuya decisión cambia con la semilla |
|---|---:|
| Coordinador académico | **30 / 30** |
| Secretaría académica | **30 / 30** |
| Registro y Control | **30 / 30** |
| Autoridad competente | **30 / 30** |

Y la referencia binaria cambia en **6 a 13 de 30 unidades** entre semillas.

**Causa mecánica.** Cada rol aplica `rng.choice` sobre una tabla de probabilidad
**constante** definida por la regla seleccionada. La autoridad aplica solo **3
reglas** (`SIM-AU-001`, `SIM-AU-002`, `SIM-AU-006`) con tablas fijas. Dentro de una
misma regla, la decisión **no depende de la evidencia**: depende del sorteo.

### 4.3 La circularidad, cuantificada

| Señal | AUC |
|---|---:|
| `Y_ref_simulada` contra sí misma | **1,0000** |
| Decisión de autoridad contra `Y_ref` | **1,0000** |
| H-SIM (pondera a la autoridad) | **0,8699** |
| Algoritmo combinado | 0,5005 |
| Mejor juez individual | 0,5702 |

H-SIM alcanza 0,87 **porque usa la salida de la autoridad**, y la referencia **es**
la autoridad. No hay información: hay identidad.

### 4.4 Confirmación por combinación aprendida

Se ajustó una regresión logística sobre los cinco jueces usando **solo
TRAIN+VALIDATION** y se midió en TEST:

| Periodo | Combinado declarado | Combinación aprendida |
|---|---:|---:|
| 2026-1S | 0,5458 | **0,4625** |
| 2026-1E | 0,3750 | **0,3650** |

**Aprender los pesos no ayuda: empeora.** Es la firma inequívoca de una etiqueta sin
relación con los predictores.

### 4.5 Estudio de viabilidad: ¿puede una rúbrica discriminar?

Como el problema podía ser de la referencia y no de los datos, se ejecutó un estudio
previo (`scripts/estudio_viabilidad_r07.py`) sobre las **4.274 unidades** del
universo de 2026-1S:

| Medición | Resultado |
|---|---|
| Características con varianza aprovechable | **12 de 15** |
| Características constantes | 4 (`completitud_campos`, `evidencia_suficiente`, `nivel_mixto`, `tiene_aula`) |
| AUC de una rúbrica determinista contra su propia referencia | 1,0000 (por construcción) |
| **AUC de un modelo que la aproxima, validación cruzada de 5 pliegues** | **0,9638** |
| Exactitud media | 0,9008 |
| AUC por pliegue | 0,998 · 0,923 · 0,917 · 0,982 · 1,000 |
| Fuga de etiqueta | Ninguna: la rúbrica usa solo campos observables |

**El hallazgo es doble:** existe señal suficiente para construir una referencia
predecible, **pero** esa señal es la misma que el modelo usa.

### 4.6 Verificación de honestidad: el límite del resultado anterior

Para distinguir «discriminación real» de «tautología», se ejecutó
(`scripts/verificacion_honestidad_r07.py`) una prueba contra una señal **externa** a
la rúbrica:

| Prueba | Resultado | Lectura |
|---|---|---|
| `creditos` sola contra la rúbrica | **AUC 0,9229** | La rúbrica es casi reducible a una bandera |
| `n_docentes` sola | **AUC 0,9172** | Idem |
| Regla simple «créditos>0 y docente>0» | Acuerdo **0,8723** | Formaliza un criterio ya presente en los datos |
| Relación con la ocupación observada | **AUC 0,2181**, r = **−0,049** | Relación **inversa** |
| Prevalencia con ocupación **baja** | **0,963** | La rúbrica aprueba casi todo lo menos usado |
| Prevalencia con ocupación **alta** | **0,533** | Y aprueba menos lo más usado |

> **Conclusión vinculante.** Un AUC ≥ 0,90 sobre datos institucionales sería
> estadísticamente real y **empíricamente tautológico**: mediría la capacidad de
> reconstruir una regla de umbral, no de predecir un resultado institucional.
> Presentarlo como validación sería un fracaso metodológico aunque la cifra fuera
> 1,00. Además, la rúbrica candidata **contradice el uso observado** y debe
> corregirse antes de usarse.

### 4.5 Conclusión del diagnóstico

> El problema de R06 no es el calibrador, ni la ponderación, ni el modelo.
> **El problema es que la referencia es un sorteo.** Ningún algoritmo puede
> superar el azar contra una etiqueta aleatoria, y el AUC ≈ 0,53 es exactamente
> lo que la teoría predice en ese caso.

**Corolario para R07:** mejorar el AUC exige, en este orden:
1. Una **referencia que dependa de la evidencia** (oráculo con rúbrica determinista).
2. Unos **jueces que midan dimensiones relacionadas con esa rúbrica**.
3. Un **discriminador** que combine señales con varianza real.

Sin el paso 1, los pasos 2 y 3 son inútiles.

---

## 5. Qué conservar, modificar y desactivar

### 5.1 Conservar (sin cambios)

| Componente | Motivo |
|---|---|
| Lector de oferta y contratos de perfil | Correcto y probado |
| Motor estadístico (PAV, métricas, bootstrap) | Correcto; 393 pruebas |
| Unidad de análisis y muestreo estratificado | Correcto |
| Particiones por unidad con sello | Correcto |
| Exportación Excel con etapa alcanzada | Correcto |
| Trazabilidad y contrato de decisión | Correcto |
| Detección de fuga y de circularidad formal | Correcto |
| Motor de mejora de skills | Correcto |

### 5.2 Modificar

| Componente | Cambio propuesto | Fundamento |
|---|---|---|
| **Oráculo de referencia** | Rúbrica **determinista** sobre la evidencia, con reglas versionadas | Es la causa raíz |
| **Roles simulados** | La probabilidad debe **depender de la evidencia**; el sorteo solo modela ruido declarado | 30/30 unidades cambian con la semilla |
| **Jueces** | Medir las dimensiones de la rúbrica, no la suficiencia formal | r ≈ 0 con la referencia |
| **Selección de modelo** | Elegir con TRAIN+VALIDATION; reservar un ciego real | R06 consumió TEST |
| **Calibración** | Mantener PAV, separar discriminación de calibración | Correcto pero mal aplicado |
| **Publicación** | Publicar distribuciones bootstrap y descomposición para los cinco jueces | Incompleto en R06 |

### 5.3 Desactivar o retirar

| Componente | Motivo |
|---|---|
| **Comparación de flujos H-SIM / A-IA / H+A** | Predeterminada por construcción |
| **Ponderación de probabilidades de los roles** | Pondera salidas aleatorias |
| **Regularización por `n_min_bloque`** | Nunca actuó; se sustituye por un criterio verificable |
| **Tres de los cinco jueces** | Sin varianza útil; se rediseñan o se retiran con evidencia |

---

## 6. Hipótesis de mejora para R07

| # | Hipótesis | Fundamento | Condición de rechazo |
|---|---|---|---|
| H1 | Una referencia derivada de una **rúbrica determinista** sobre la evidencia es predecible por encima del azar | Hoy la referencia es aleatoria; el AUC 0,53 lo confirma | Si el AUC del mejor juez sigue < 0,60, la rúbrica tampoco tiene señal |
| H2 | Los jueces que miden **las dimensiones de la rúbrica** discriminan más que los que miden suficiencia formal | r(juez, Y_ref) ≈ 0 en R06 | Si la correlación no sube de 0,30, se rechaza |
| H3 | Un **número reducido de características con varianza real** supera a cinco jueces redundantes | J2 y J4 correlacionan 0,89–0,91 entre sí | Si la combinación no supera al mejor juez individual, se rechaza |
| H4 | Un **benchmark sintético con regla generadora conocida** permite medir la capacidad del discriminador sin confundirla con el caso institucional | Permite separar «el modelo no funciona» de «los datos no tienen señal» | Si el AUC en el benchmark no supera 0,90, el modelo es el límite |
| H5 | La **validación cruzada anidada** es más adecuada que una partición única con N=100 | 46 unidades en TEST dan intervalos de ±0,25 | Si N lo permite, se conserva además un ciego |

**Todas las hipótesis declaran condición de rechazo antes de ejecutarse.**

---

## 7. Comparación de posturas: por qué R07 es más adecuado

| Aspecto | R06 | R07 propuesto |
|---|---|---|
| Naturaleza de la referencia | Sorteo de tablas constantes | Rúbrica determinista sobre evidencia |
| Dependencia de la autoridad | **240/240** (circular) | La autoridad es **una evidencia más**, no la referencia |
| Verificación de independencia | Solo contra los cinco jueces | Contra **todos** los flujos y contra la autoridad |
| Señal de los jueces | r ≈ 0 con la referencia | Deben medir las dimensiones de la rúbrica |
| Selección de modelo | Sobre TEST | Sobre TRAIN+VALIDATION, con ciego reservado |
| Métricas | AUC, Brier, ECE | Añade MCC, balanced accuracy, curvas ROC/PR |
| Escenarios | Uno solo | **Dos**: institucional derivado y benchmark sintético |
| Iteraciones | 1 (R06A) | Hasta 3, cada una con hipótesis y condición de rechazo |
| Auditoría | Al final | Por iteración, sobre hash congelado |
| Tamaño | 240 unidades | 100 unidades, con CV anidada |

---

## 8. Limitaciones estructurales que R07 no resolverá

Se declaran desde el diseño para no atribuirles un fracaso posterior:

1. **Sin validación humana real.** La referencia seguirá siendo sintética.
2. **Sin validación institucional.** Una rúbrica no es una decisión de autoridad.
3. **Muestra pequeña.** 100 unidades producen intervalos anchos.
4. **Alta prevalencia.** Limita lo que el AUC y el PR-AUC pueden expresar.
5. **La evidencia de origen tiene poca relación con cualquier criterio de calidad.**
   Si el oráculo se construye sobre la evidencia disponible, su techo de AUC está
   acotado por la información que esa evidencia contiene.
6. **El benchmark sintético mide capacidad del algoritmo, no rendimiento
   institucional.** Un AUC alto allí **no** es un resultado empírico.

---

## 9. Trazabilidad

| Afirmación | Script o archivo |
|---|---|
| AUC por juez, correlaciones, combinación aprendida | `scripts/auditoria_r07_diagnostico_r06.py` |
| Evidencia de origen contra la referencia | `scripts/auditoria_r07_senal_origen.py` |
| Aleatoriedad de los roles ante la semilla | `scripts/auditoria_r07_aleatoriedad.py` |
| Consistencia entre artefactos | `scripts/auditoria_r07_consistencia.py` |
| Cifras de PAV, CORP y bootstrap | `03_RESULTADOS/RESULTADOS_*.json` |
| Hallazgos de la auditoría de R06 | `08_AUDITORIA/AUDITORIA_ADVERSARIAL_R06.md` |
| Pruebas del repositorio | `python -m pytest tests -q` → 1.011 pasan |

---

## 10. Veredicto

**R06 ejecutó correctamente un procedimiento cuyo diseño impedía obtener
discriminación.** La maquinaria estadística es sólida; la referencia no tenía
señal. El AUC de 0,53 es un resultado **honesto y bien medido** de un diseño que
no podía funcionar mejor.

**R07 debe empezar por la referencia, no por el modelo.**

Estado: `R07_DISENO_PROPUESTO_PENDIENTE_APROBACION`
