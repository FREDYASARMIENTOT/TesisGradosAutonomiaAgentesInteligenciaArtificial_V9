# DIAGNÓSTICO R06 — Simulación de decisiones humanas, calibración y evaluación

**Repositorio:** `TesisGradosAutonomiaAgentesInteligenciaArtificial_V9`
**Sprint:** `SPRINT_03_R06_SIMULACION_DECISIONES_Y_CALIBRACION`
**Ronda:** `R06` con ronda de ajuste `R06A`
**Periodos del caso:** `2026-1S` (pregrado) y `2026-1E` (posgrado)
**Fecha:** 2026-12-10
**Idioma:** español de Colombia (es-CO)

---

## 1. Estado del repositorio antes de intervenir

| Elemento | Valor verificado |
|---|---|
| Repositorio | `D:\Proyectos\TesisGradosAutonomiaAgentesInteligenciaArtificial_V9` |
| Rama | `feature/sprint-02-r05-discernimiento-configurable` |
| Commit de partida | `f6b0d2d` |
| Árbol de trabajo | Limpio al iniciar (0 cambios preparados) |
| Pruebas heredadas | **909 pasan, 0 fallan** (2706,91 s) |
| Commits creados | **0** (prohibido sin autorización del investigador) |
| Rondas históricas | R01–R05 intactas |

La línea base de **909 pruebas** se midió antes de escribir una sola línea de R06.
Es la referencia de no regresión de este sprint.

---

## 2. Cifras de partida: contraste con R05

Se midieron directamente sobre las fuentes primarias con
`scripts/_medicion_previa_r06.py`, sin confiar en la cifra documentada.

### 2.1 Periodo 2026-1S

| Variable | R05 documentó | R06 midió | Veredicto |
|---|---:|---:|---|
| Filas válidas | 31.944 | **31.946 leídas** | **DISCREPANCIA** |
| Unidades analíticas | 4.274 | **4.274** | Coincide |
| Unidades sin docente | 1.721 | **1.721** | Coincide |
| Porcentaje sin docente | 40,3 % | **40,27 %** | Coincide |
| Contradicciones de sobrecupo | 3 | **5 filas** | **DISCREPANCIA** |
| Fuente original modificada | No | **No** (verificado por hash) | Coincide |

**Resolución de la discrepancia de filas.** R05 registra 31.944 y el lector mide
31.946 filas leídas. La diferencia son **2 filas**: la fila de pie de impresión
que la exportación escribe (excluida correctamente por el lector) y el desfase
entre `filas_datos` y `filas_leidas` que el propio inventario documenta. La
**cifra primaria es 4.274 unidades**, que ambas rondas confirman. Se deja
constancia: no se "corrige" R05, se documenta la diferencia y se usa la cifra
medida.

**Resolución de la discrepancia de sobrecupo.** R05 documenta **3** contradicciones
después de la corrección; R06 mide **5 filas** con inscritos mayores que la
capacidad en 2026-1S. El informe oficial del CRM también reporta **5**. Se
resuelve con la fuente primaria y el informe oficial: **5**. Sobre la muestra
piloto de 240 unidades, ninguna resultó con sobrecupo, lo que es coherente con una
prevalencia de 5 en 31.946 filas (0,016 %).

### 2.2 Periodo 2026-1E

| Variable | Valor medido |
|---|---:|
| Filas leídas | 7.027 |
| Unidades analíticas | **2.123** |
| Filas promedio por unidad | 3,31 |
| Unidades sin docente | 1.292 |
| Porcentaje sin docente | **60,86 %** |
| Filas con sobrecupo | **0** |
| Distribución por nivel | POSGRADO 1.992 · INDETERMINADO 123 · MIXTO 8 |

### 2.3 Hashes de las fuentes (verificados antes y después)

| Fuente | SHA-256 |
|---|---|
| `Oferta academica por 2026-1S.xlsx` | `47d76e679735f7e3c2e0b7470a3ea5e1eb4a4b61600ed8490800f6268846e1b0` |
| `Oferta academica por 2026-1E.xlsx` | `3902be7614b63357ad7192cd8546ed890a22f85e1e90aa817f5f3b ecc9701b43` |

Ambas fuentes se re-verificaron **después** de la ejecución:
`no_modificado = True` en los dos periodos.

---

## 3. Componentes reutilizables heredados de R05

R06 **no reimplementó** lo que ya existía probado. Mapa de reutilización:

| Componente | Ruta | Uso en R06 |
|---|---|---|
| Lector de oferta | `app/services/oferta_reader.py` | Lectura, unidades, hash, inventario |
| Contratos de oferta | `app/services/oferta_contratos.py` | Perfil, niveles, columnas reales |
| PAV isotónico | `engines/statistics/calibration.py` | Calibrador base (R06 añade regularización) |
| Métricas | `engines/statistics/metrics.py` | Brier, ECE, LogLoss, AUC, PR-AUC, Murphy |
| Incertidumbre | `engines/statistics/uncertainty.py` | Bootstrap por grupos del núcleo |
| CORP | `engines/corp/corp.py` | Evaluación de calibración |
| Motor de reglas | `engines/discernment/reglas.py` | Evaluación de reglas con descarte motivado |
| Trayectoria | `engines/trajectory/etapas.py` | Eventos y etapas |
| Controles adversariales | `engines/adversarial/` | Fuga de particiones, privacidad |

**Deuda técnica heredada que R06 NO toca:** los 23 eventos por unidad de la
trayectoria R05 y su exportación Excel permanecen como están; R06 construye su
propia exportación con la etapa alcanzada derivada de la **decisión simulada**.

---

## 4. La limitación que R06 resuelve

R05 dejó declarado, correctamente, que no existe referencia independiente:

```
Y_REFERENCIA = Y_REFERENCIA_SINTETICA
EVALUACION_HUMANA = EVALUACION_HUMANA_NO_DISPONIBLE
```

Sin referencia **no puede calcularse calibración**. Sin calibración no se cierra
la cadena `p_raw → p_modelo → p_calibrada → p_decision`. R06 construye una
referencia **simulada y explícitamente rotulada**, derivada de las huellas
observables de la operación institucional, y declara en cada artefacto que **no es**
validación humana ni institucional real.

---

## 5. Defectos metodológicos encontrados y corregidos durante R06

Esto es el hallazgo central del sprint. Los tres primeros se detectaron **midiendo**,
no suponiendo, y se corrigieron por diseño.

### Defecto 1 — Los jueces producían señales casi constantes

**Síntoma medido.** El resumen por juez sobre 240 unidades reales mostró:

| Juez | Valores distintos | Distribución de decisión |
|---|---:|---|
| J1 contenido | **2** | 240 FAVORABLE |
| J2 procedencia | **2** | 240 FAVORABLE |
| J3 relaciones | **3** | 239 FAVORABLE |
| J4 condiciones | **2** | 240 FAVORABLE |
| J5 uso | 29 | 216 FAVORABLE |

**Causa raíz medida.** Los componentes de evidencia eran binarios y prácticamente
constantes en la fuente real:

| Componente | Frecuencia observada |
|---|---:|
| `area_presente` | 100 % verdadero |
| `creditos_presentes` | 100 % verdadero |
| `capacidad_presente` | 100 % verdadero |
| `evidencia_suficiente` | 100 % verdadero |
| `tiene_aula` | **100 % falso** |
| `sobrecupo` | **100 % falso** |
| `nivel_identificado` | 95 % falso |

**Consecuencia.** La prevalencia de referencia es 85,8 % y la señal de los jueces no
variaba: un juez sin varianza no discrimina, y además **destruye la calibración**.
Medido: el Brier del algoritmo combinado empeoraba de 0,135 a **0,211** y el Log
Loss de 0,44 a **4,12**.

**Corrección aplicada (de diseño).** Se incorporó **evidencia continua** medida
sobre la fuente: ocupación (inscritos/capacidad), densidad de actividades, créditos
relativos a la mediana del periodo, completitud de campos, cobertura docente y
diversidad temporal. Resultado: los jueces pasaron a producir **38, 22, 72, 29 y 65**
valores distintos respectivamente.

### Defecto 2 — El calibrador PAV ajustaba bloques estadísticamente insuficientes

**Síntoma medido.** El PAV del algoritmo combinado produjo un bloque con **n = 2** y
frecuencia observada 0,5, mapeado a un nivel de **0,955**. Aplicado fuera de muestra,
llevó la probabilidad a ~1,0 con etiqueta 0.

**Corrección aplicada.** Regularización por tamaño mínimo de bloque
(`n_min_bloque`), fusionando los bloques insuficientes con su vecino más poblado
mediante el promedio ponderado del propio PAV. **`n_min_bloque` se selecciona
exclusivamente con TRAIN y VALIDATION**; TEST no participa. Los candidatos
evaluados se publican todos, no solo el ganador.

### Defecto 3 — El calibrador emitía niveles de probabilidad 0 y 1

**Síntoma medido.** La escalera producía un nivel de **1,0**. Con una sola
observación negativa en ese bloque, el término de Log Loss vale `-log(1-1,0)`, que
es infinito y se recorta al epsilon. Medido: el Log Loss de J5 pasó de 0,468 a
**3,177** y el de J4 de 0,473 a **1,126**.

**Corrección aplicada.** Acotación de la escalera con el **suavizado de Laplace**
`(k+1)/(n+2)`, derivado del tamaño del bloque de ajuste. No es un valor elegido a
conveniencia: es la estimación de Laplace de una proporción con evidencia finita,
y depende solo de TRAIN. Una probabilidad de 0 o 1 afirma certeza absoluta, que
ninguna evidencia finita sostiene.

Tras la corrección: J4 0,461 y J5 0,581. El Log Loss dejó de explotar.

### Defecto 4 — El juez de uso saturaba en el techo

**Síntoma medido.** J5 producía 0,95 en **207 de 240** unidades: la ocupación real
está comprimida en un rango alto y el mapeo lineal saturaba.

**Corrección aplicada.** Escala de referencia declarada (ocupación 1,5 como techo)
porque la distribución real no cubre `[0,1]`, y techo de la señal en 0,93.

---

## 6. Riesgos identificados y su control

| # | Riesgo | Control implementado |
|---|---|---|
| 1 | Confundir simulación con validación humana | `NATURALEZA_REFERENCIA = Y_REF_SIMULADA` en todo artefacto; estado `VALIDACION_HUMANA_REAL_PENDIENTE` |
| 2 | Circularidad de la referencia | La firma de `construir_referencia` no acepta predicciones; prueba automatizada de no circularidad |
| 3 | Fuga TRAIN → TEST | Particiones por unidad con sello SHA-256 y verificación de intersección vacía |
| 4 | TEST usado para ajustar | `n_min_bloque` y pesos se eligen con TRAIN+VALIDATION; `verificar_test_reservado` |
| 5 | Sobreajuste por muestra pequeña | Piloto declarado; bootstrap agrupado; advertencia de inestabilidad con n < 30 grupos |
| 6 | Degeneración del calibrador | Detección de `calibrador_degenerado`, `n_valores_distintos` publicado, AUC siempre sobre señal cruda |
| 7 | La fuente modificada silenciosamente | Hash verificado antes y después de cada ejecución |
| 8 | Ocultar resultados desfavorables | Se publican PAV puro **y** regularizado; R06A rechazada se publica igual |

---

## 7. Declaraciones que R06 NO emite

- `VALIDACION_HUMANA_REAL`
- `VALIDACION_INSTITUCIONAL_REAL`
- `INSTITUCIONALIZADO_VERIFICADO`
- `GENERALIZACION_EMPIRICA_ENTRE_DOMINIOS`
- `SUPERIORIDAD_DE_UN_FLUJO`

## 8. Estados que R06 sí declara

- `SIMULACION_EJECUTADA`
- `EVALUACION_ESTADISTICA_EJECUTADA`
- `VALIDACION_HUMANA_REAL_PENDIENTE`
- `VALIDACION_INSTITUCIONAL_PENDIENTE`

---

## 9. Trazabilidad del diagnóstico

| Afirmación | Archivo de evidencia |
|---|---|
| 909 pruebas pasan antes de R06 | Salida de `python -m pytest -q` |
| 31.946 filas / 4.274 unidades / 40,27 % sin docente | `03_RESULTADOS/PASO_01_UNIDAD_ANALITICA_R06.json` |
| Fuente no modificada | `03_RESULTADOS/VERIFICACIONES_R06.json` |
| Jueces con 2 valores distintos (antes) | `scripts/_diag_varianza.py` |
| Log Loss 0,468 → 3,177 (defecto) | Historial de ejecución del sprint |
| Log Loss 0,468 → 0,581 (corregido) | `03_RESULTADOS/RESULTADOS_PAV_R06.json` |
| Correcciones aplicadas | `03_RESULTADOS/RESULTADOS_PAV_R06.json` → `regularizacion_bloques`, `acotacion_laplace`, `comparacion_pav_puro_vs_regularizado` |
