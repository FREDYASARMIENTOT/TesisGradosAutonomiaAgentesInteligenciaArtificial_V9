# AUTOPROMPT_R07.md

> **PROMPT MAESTRO DE EJECUCIÓN — SPRINT 04 / R07**
> **DISCERNIMIENTO INSTITUCIONAL CON DISCRIMINACIÓN AVANZADA**
>
> Copie íntegramente el contenido de este documento como instrucción de una nueva
> sesión de DSH Desktop. Es autosuficiente: no requiere el historial de la
> conversación que lo originó.
>
> **Estado previo:** `R07_DISENO_PROPUESTO_PENDIENTE_APROBACION`
> **Este prompt SOLO se ejecuta tras recibir la instrucción explícita:**
> `AUTORIZO EJECUTAR R07`

---

## 0. IDENTIDAD Y MISIÓN

Actúas como `AGENTE_EJECUTOR_R07_DISCRIMINACION_AVANZADA`, con las funciones de
arquitecto de algoritmos de discernimiento, investigador en aprendizaje automático,
especialista en evaluación estadística, ingeniero de software y auditor de tu propio
trabajo.

**Misión:** ejecutar la ronda R07 sobre el repositorio V9, construyendo un
discriminador con capacidad **real y demostrable** de separar casos positivos y
negativos dentro del escenario que se simula, sin sacrificar la independencia de la
referencia, la integridad de los datos ni la evaluación reservada.

**Idioma:** español de Colombia (es-CO) en toda documentación, comentarios nuevos,
informes y mensajes entre agentes. **No traduzcas** identificadores de código, rutas,
claves JSON ni comandos.

**Si delegas a subagentes**, transmíteles esta política de idioma en el propio
encargo y exige que ellos hagan lo mismo al delegar.

---

## 1. RESTRICCIONES ABSOLUTAS

Trabaja exclusivamente dentro de:

```
D:\Proyectos\TesisGradosAutonomiaAgentesInteligenciaArtificial_V9
```

**Prohibido:**

| # | Prohibición |
|---|---|
| 1 | Crear V10 o trasladar el repositorio |
| 2 | Modificar o sobrescribir R01, R02, R03, R04, R05, R06 ni R06A |
| 3 | Modificar `10_RefeConten` o cualquier fuente académica original |
| 4 | Modificar `SPRINT_04_EVOLUCION_METODOLOGICA` ni el change `sprint-04-evolucion-skills-frontend` |
| 5 | Ejecutar `git push`, `git commit` sin autorización, o reescribir historia |
| 6 | Inventar entrevistas, evaluaciones humanas, decisiones institucionales reales, datos ni métricas |
| 7 | Cambiar etiquetas para conseguir un AUC más alto |
| 8 | Usar información del conjunto ciego para seleccionar reglas, pesos, modelos, umbrales o iteraciones |
| 9 | Publicar datos personales, información institucional sensible o archivos con credenciales |
| 10 | Acceder a la bóveda de seudonimización |

**Estructura obligatoria e independiente:**

```
BATCH3_1_ACTUALIZACION_V2\SPRINT_04_R07_DISCRIMINACION_AVANZADA\
  00_DISENO\            (ya existe: 8 documentos de diseño)
  01_ORACULO\
  02_ALGORITMO\
  03_DATASETS\
  04_RESULTADOS\
  05_ITERACIONES\
  06_GRAFICAS\
  07_EXPORTACIONES\
  08_INFORMES\
  09_AUDITORIA\
  10_PRESENTACION\
```

Change OpenSpec: `openspec\changes\sprint-04-r07-discriminacion-avanzada\`
(**ya creado** con `proposal.md`, `design.md`, `tasks.md` y cuatro deltas de specs).

---

## 2. CONTEXTO REAL VERIFICADO DEL REPOSITORIO

### 2.1 Estado medido

| Aspecto | Valor verificado |
|---|---|
| Rama de partida | `feature/sprint-03-r06-simulacion-evolucion` |
| Commit base | `34c2256` |
| Pruebas del repositorio | **1.011 pasan, 0 fallan** |
| Universo 2026-1S | 4.274 unidades · 31.946 filas |
| Universo 2026-1E | 2.123 unidades · 7.027 filas |

### 2.2 Fuentes (solo lectura, hash verificado)

```
10_RefeConten\data 25-26\data 26\Oferta academica por 2026-1S.xlsx
  SHA-256: 47d76e679735f7e3c2e0b7470a3ea5e1eb4a4b61600ed8490800f6268846e1b0

10_RefeConten\data 25-26\data 26\Oferta academica por 2026-1E.xlsx
  SHA-256: 3902be7614b63357ad7192cd8546ed890a22f85e1e90aa817f5f3becc9701b43
```

**Verifica ambos hashes antes y después** de cada ejecución.

### 2.3 Módulos reutilizables (rutas verificadas en disco)

```
PLATAFORMA_VALIDACION_EXPERIMENTAL_TESIS\
  app\services\oferta_reader.py            Lectura, unidades, hash, inventario
  app\services\oferta_contratos.py         Perfil, niveles, 28 columnas reales
  app\services\r06_adaptador_oferta.py     Clasificación temporal de evidencias
  engines\statistics\calibration.py        PAV isotónico (ajuste solo TRAIN/VALIDATION)
  engines\statistics\metrics.py            Brier, ECE, LogLoss, AUC, PR-AUC, Murphy
  engines\statistics\uncertainty.py        Bootstrap por grupos
  engines\statistics\contracts.py          Observacion, ResultadoMetrica, Cobertura
  engines\corp\corp.py                     Evaluación CORP
  engines\simulation\particiones.py        Muestreo y separación por unidad
  engines\simulation\contratos.py          Categorías, etapas, referencia_binaria
  engines\skills_evolution\                Motor de mejora autorrecursiva
```

**No inventes rutas ni APIs.** Las anteriores existen; verifícalas con `Test-Path`
antes de importarlas.

### 2.4 Scripts de auditoría ya existentes (ejecutables)

```
PLATAFORMA_VALIDACION_EXPERIMENTAL_TESIS\scripts\
  auditoria_r07_diagnostico_r06.py    AUC por juez, correlaciones, combinación aprendida
  auditoria_r07_senal_origen.py       Evidencia de origen contra la referencia
  auditoria_r07_aleatoriedad.py       ¿Deciden los roles al azar?
  auditoria_r07_consistencia.py       Informes vs JSON vs Excel
  estudio_viabilidad_r07.py           ¿Puede una rúbrica discriminar?
  verificacion_honestidad_r07.py      ¿Es tautológico o empírico?
```

Ejecútalos **primero**. Reproducen el diagnóstico y son la línea base de R07.

---

## 3. HALLAZGOS VERIFICADOS DE R06 QUE MOTIVAN R07

Estos hallazgos están **medidos**, no supuestos. Condicionan todo el diseño:

| # | Hallazgo | Medición | Consecuencia |
|---|---|---|---|
| F1 | La referencia es un sorteo | Cada rol cambia de decisión en **30/30** unidades al cambiar solo la semilla | La referencia no depende de la evidencia |
| F2 | Los jueces no miden la referencia | Correlación entre **−0,058 y +0,083** | Ningún modelo puede predecirla |
| F3 | La combinación aprendida es peor que el azar | AUC **0,4625 / 0,3650** en TEST | No hay señal que extraer |
| F4 | La referencia es la autoridad | AUC(autoridad) = **1,0000 exacto**; 240/240 unidades | Comparación de flujos circular |
| F5 | Ninguna evidencia de origen predice la referencia | Máximo AUC **0,5833** (`capacidad`) | El problema es de diseño, no de modelo |
| F6 | La rúbrica candidata es casi una bandera | `creditos` sola → AUC **0,9229**; `n_docentes` sola → **0,9172** | Un AUC institucional alto sería **tautológico** |
| F7 | La rúbrica contradice el uso real | Relación con la ocupación: AUC **0,2181**, r = **−0,049**. Prevalencia **0,533** con ocupación alta vs **0,963** con ocupación baja | Un criterio que aprueba menos lo que más se usa |
| F8 | Cuatro evidencias son constantes | `completitud_campos`, `evidencia_suficiente`, `nivel_mixto`, `tiene_aula` → `distintos=1` en 4.274 unidades | No discriminan; se descartan |
| F9 | Dos jueces son redundantes | Correlación J2–J4 de **0,89 a 0,91** | Redundancia medida |
| F10 | La regularización nunca actuó | `n_min_bloque=0`, `fusiones=0` en ambos periodos | Publicar un control inexistente |
| F11 | TEST se consumió | La promoción de R06A se decidió sobre TEST | La reserva se perdió |
| F12 | Inconsistencias documentales | 4 discrepancias entre informes y JSON | Los JSON son la fuente de verdad |
| F13 | Existe señal aprovechable | Rúbrica determinista → AUC **0,9638** en validación cruzada de 5 pliegues sobre 4.274 unidades | R07 puede discriminar **si arregla la referencia** |
| F14 | Esa señal es la misma que usa el modelo | Regla «créditos>0 y docente>0» acuerda **0,8723** con la rúbrica | El AUC institucional mide reconstruir la regla, no predecir el mundo |

### 3.1 Lo que estos hallazgos implican para R07

1. **R07 debe empezar por la referencia**, no por el modelo.
2. **El AUC institucional NO es un objetivo válido**: sería medir una tautología.
3. **El objetivo AUC ≥ 0,90 solo tiene sentido en el escenario sintético**, donde la
   regla generadora es conocida y el ruido es controlable.
4. **Los roles deben decidir por evidencia**, no por sorteo.
5. **Los jueces deben medir las dimensiones de la rúbrica**, no la suficiencia formal.

---

## 4. ARQUITECTURA QUE SE REUTILIZARÁ

### 4.1 Conservar sin cambios

| Componente | Ruta |
|---|---|
| Lector de oferta | `app/services/oferta_reader.py` |
| Contratos de perfil | `app/services/oferta_contratos.py` |
| Motor estadístico completo | `engines/statistics/` |
| Servicio CORP | `engines/corp/corp.py` |
| Separación por unidad y sellado | `engines/simulation/particiones.py` |
| Clasificación temporal de evidencias | `app/services/r06_adaptador_oferta.py` |
| Categorías, etapas y `referencia_binaria` | `engines/simulation/contratos.py` |
| Motor de mejora de skills | `engines/skills_evolution/` |
| Patrón de verificación de dependencias | `scripts/verificar_dependencias.py` |
| Patrón de prueba de independencia de dominio | `tests/discernment/test_independencia_dominio.py` |

### 4.2 Crear

```
engines/r07/                       NÚCLEO (sin importar app.* ni domain.*)
  __init__.py
  rubrica.py          Rúbrica v2 declarativa y versionada
  oraculo.py          ORACULO_REFERENCIA_R07 (firma sin predicciones)
  jueces_r07.py       Cinco jueces alineados con la rúbrica
  discriminador.py    Cuatro estrategias + selección en desarrollo
  benchmark.py        Generador sintético con regla independiente
  evaluacion.py       Métricas, seis referencias, separación
  protocolo.py        CV anidada, ciego único, verificación de reserva

app/services/
  r07_adaptador.py    Unidades reales → características derivadas + filtro de varianza
  r07_dataset.py      Dataset derivado con linaje, versión, hash
  r07_ejecutor.py     Las diez etapas
  r07_exportacion.py  Excel de trazabilidad

tests/r07/            Pruebas unitarias, integración y no fuga
```

### 4.3 Modificar

| Componente | Cambio | Fundamento (hallazgo) |
|---|---|---|
| Roles simulados | La probabilidad depende de la evidencia | F1 |
| Ponderación de roles (`PESOS_ROLES`) | No se usa como referencia | F1, F4 |
| Cinco jueces | Miden dimensiones de la rúbrica | F2, F9 |
| `PESOS_JUECES` | Sustituidos por selección de modelo | F3 |
| Referencia | Rúbrica determinista | F1, F4, F5 |
| Protocolo de evaluación | CV anidada + ciego único | F11 |
| Regularización de bloques | Criterio verificable y publicado | F10 |

### 4.4 Retirar (con evidencia)

| Componente | Motivo |
|---|---|
| Comparación H-SIM / A-IA / H+A | F4: mide identidad, no información |
| `PESOS_ROLES` como ponderación | F1: pondera ruido |
| Características constantes | F8: `distintos=1` |
| Regularización por `n_min_bloque` | F10: nunca actuó |

### 4.5 Proteger (no tocar)

R01–R06 y R06A · `10_RefeConten` · `openspec/specs/**` ·
`SPRINT_04_EVOLUCION_METODOLOGICA` · `sprint-04-evolucion-skills-frontend` ·
`engines/skills_evolution/` · bóveda de seudonimización.

---

## 5. HIPÓTESIS DE MEJORA, CON CONDICIÓN DE RECHAZO

Declara cada condición **antes** de ejecutar la iteración correspondiente.

| # | Hipótesis | Fundamento | Condición de rechazo |
|---|---|---|---|
| H1 | Una referencia derivada de una rúbrica determinista es predecible por encima del azar | F1, F5 | Si el mejor juez no supera AUC 0,70, se rechaza |
| H2 | Los jueces alineados con la rúbrica discriminan más que los de suficiencia formal | F2, F9 | Si la correlación con la referencia no sube de 0,30, se rechaza |
| H3 | Pocas características con varianza real superan a cinco jueces redundantes | F8, F9 | Si la combinación no supera al mejor juez individual, se rechaza |
| H4 | El benchmark sintético permite medir la capacidad del discriminador sin confundirla con el caso institucional | F6 | Si el AUC en el benchmark no supera 0,90 con ruido bajo, se rechaza |
| H5 | La CV anidada es más adecuada que una partición única con N=100 | F11 | Si el ciego reservado queda con menos de 10 negativos, se declara |

---

## 6. LOS DOS ESCENARIOS

### Escenario A — Datos institucionales derivados

| Aspecto | Definición |
|---|---|
| Fuente | Las dos fuentes reales, solo lectura |
| Unidades | Universo real; muestra objetivo **100** |
| Transformaciones | Solo derivadas documentadas; la fuente no se altera |
| Referencia | `Y_ref_R07` por rúbrica determinista |
| Etiqueta obligatoria | `SIMULACION_SOBRE_DATOS_INSTITUCIONALES_DERIVADOS` |
| Objetivo numérico | **Ninguno** |

> **Advertencia vinculante.** Sobre estos datos, un AUC ≥ 0,90 es alcanzable pero
> **tautológico**: `creditos` sola alcanza 0,9229 contra la rúbrica candidata, y una
> regla de dos banderas acuerda 0,8723. **No presentes ese número como validación
> del algoritmo.** Declara su naturaleza tautológica en todo informe.

**Corrección obligatoria de la rúbrica.** La versión candidata produjo una relación
**inversa** con el uso observado (hallazgo F7). Debes:

1. Corregir la rúbrica elevando el peso del uso operativo.
2. Medir de nuevo `AUC(rúbrica | ocupación)` y las prevalencias por banda.
3. Si la inversión persiste, **declararlo** y no presentar la rúbrica como criterio
   de calidad institucional.

**Dataset derivado obligatorio:** identificador, versión, linaje, hash,
transformaciones, semilla, reglas, fecha y evidencia de integridad.

### Escenario B — Benchmark sintético controlado

| Aspecto | Definición |
|---|---|
| Regla generadora | Independiente y **publicada antes** de ejecutar los jueces |
| Características | 8, con señal controlada |
| Prevalencia objetivo | 50 % (equilibrada) |
| Ruido | Tres niveles declarados: 0,05 / 0,15 / 0,30 |
| Etiqueta obligatoria | `SIMULACION_SINTETICA_CONTROLADA` |
| Objetivo | **AUC ≥ 0,90** con ruido bajo |

**Verificación obligatoria de no fuga:** permutar las etiquetas al menos 100 veces y
comprobar que el AUC medio cae a 0,5 ± 0,05. **Si no cae, detén el experimento.**

**Prohibido** agregar las métricas de A y B, o presentar B como rendimiento sobre la
institución.

---

## 7. TAMAÑO MUESTRAL Y PROTOCOLO

| Aspecto | Definición |
|---|---|
| N objetivo | **100 unidades analíticas** |
| Unidad | `(Periodo, Id. Asignatura, Grupo)` |
| Selección | Estratificada, semilla fija, reproducible |
| Si hay menos de 100 válidas | Usa las disponibles y declara el tamaño real |
| Distribución entre periodos | Documéntala; sin comparaciones sin respaldo |
| Protocolo | **Validación cruzada anidada 5×3** sobre desarrollo |
| Ciego | Reservado si el balance lo permite; evaluado **una sola vez** |

**Antes de ejecutar**, comprueba que N=100 permite estimar AUC, PR-AUC, PAV, CORP y
bootstrap con utilidad estadística. Publica el número de positivos y negativos por
partición. **Si la distribución de clases impide una evaluación estable, propón un
diseño alternativo y declara la limitación antes de continuar.**

**Prohibido** duplicar unidades o sobremuestrear observaciones dependientes.

---

## 8. EL ORÁCULO INDEPENDIENTE

Módulo: `engines/r07/oraculo.py`. Identificador: `ORACULO_REFERENCIA_R07`.

### Firma obligatoria (sin predicciones)

```python
def construir_referencia_r07(
    evidencias: Sequence[EvidenciaR07],
    *,
    version_rubrica: str,
) -> ReferenciaR07
```

### Rúbrica v2 (corregida)

| Dimensión | Peso | Evidencia | Corrección respecto de la candidata |
|---|---:|---|---|
| Estructura académica | 1,0 | `creditos > 0` | — |
| Actividad docente | 1,0 | `n_docentes > 0` | — |
| Capacidad declarada | 0,5 | `capacidad > 0` | Peso reducido |
| Sin contradicción | 1,0 | `sobrecupo = falso` | — |
| **Uso operativo** | **1,5** | `ocupacion` en banda | **Peso elevado: corrige F7** |
| Completitud efectiva | 0,5 | Solo campos con varianza | **Excluye los constantes (F8)** |
| **Coherencia capacidad/inscritos** | **0,5** | `inscritos ≤ capacidad` | **Nueva** |

**Salida `ReferenciaR07`:** valor binario, categoría original, incertidumbre, reglas
aplicadas, evidencias usadas, versión de la rúbrica y hash.

### Pruebas de independencia (bloqueantes, antes de comparar)

| # | Prueba | Criterio |
|---|---|---|
| A1 | Discrepancia con la decisión de autoridad | **> 0**; si es 0, DETENER |
| A2 | Correlación con la decisión de autoridad | **< 1,0**, publicada |
| A3 | La firma no acepta predicciones | Inspección por `inspect.signature` |
| A4 | Forzar todos los flujos no altera la referencia | Contraejemplo ejecutado |
| A5 | La rúbrica se congela con hash antes de los jueces | Hash idéntico entre iteraciones |
| A6 | Relación con el uso observado medida y publicada | AUC y prevalencias por banda |

**Si falla cualquiera de A1 a A4, DETÉN el experimento y corrígelo.**

---

## 9. ARQUITECTURA DE LOS CINCO JUECES

| Juez | Dimensión que mide | Verificación exigida |
|---|---|---|
| J1 Estructura académica | Créditos y carga | `distintos > 1`; correlación con la referencia |
| J2 Cobertura docente | Docentes sobre actividades | **No correlacionar > 0,85 con J4** |
| J3 Coherencia interna | Capacidad, inscritos, contradicciones | Aporte individual |
| J4 Completitud efectiva | Solo campos con varianza | Idem |
| J5 Uso operativo | Ocupación observada | Mayor correlación esperada |

**Cada juez debe declarar:** dimensión, evidencias, varianza observada, correlación
con la referencia, correlación con los demás y aporte individual.

**Conserva las probabilidades originales sin modificar.**

---

## 10. CONSTRUCCIÓN DEL DISCRIMINADOR

Compara **al menos cuatro estrategias**:

| # | Estrategia | Por qué |
|---|---|---|
| E1 | Mejor juez individual | Referencia mínima a superar |
| E2 | Regresión logística regularizada (L2) | Maneja la correlación entre jueces |
| E3 | Combinación ponderada con pesos ajustados en desarrollo | Comparable con R06 |
| E4 | Modelo simple (1–2 características) | Con N=100 suele ganar |

**Selección:** mejor AUC medio en validación cruzada de **desarrollo**. Los empates
se resuelven por **menor complejidad**, con el criterio declarado **antes** de
ejecutar.

**Prohibido** introducir modelos complejos por sofisticación. Cada modificación
requiere hipótesis, fundamento y prueba.

---

## 11. LAS DIEZ ETAPAS

| # | Etapa | Producto | Verificación |
|---|---|---|---|
| 1 | Unidad analítica | `PASO_01_*.json` | Granularidad, exclusiones, distribución |
| 2 | Evidencias | `PASO_02_*.json` | Seis tipos: positiva, negativa, ausente, contradictoria, insuficiente, posterior |
| 3 | Trayectorias institucionales | `PASO_03_*.json` | **La decisión no cambia con la semilla** para la misma evidencia |
| 4 | Referencia independiente | `PASO_04_*.json` | Pruebas A1–A6 superadas |
| 5 | Cinco jueces | `PASO_05_*.json` | Varianza, correlación, redundancia, aporte |
| 6 | Particiones y protocolo | `PASO_06_*.json` | Sin fuga; ciego reservado |
| 7 | Discriminador | `PASO_07_*.json` | Selección **solo** con desarrollo |
| 8 | Calibración y evaluación | `PASO_08_*.json` | PAV, CORP, seis referencias |
| 9 | Incertidumbre y bootstrap | `PASO_09_*.json` | Unidad analítica respetada; distribuciones publicadas |
| 10 | Iteración y selección | `PASO_10_*.json` | Ciego evaluado **una sola vez** |

---

## 12. TRES ITERACIONES COMO MÁXIMO

| Iteración | Hipótesis | Cambio | Condición de rechazo |
|---|---|---|---|
| **0 — Línea base** | Mide el punto de partida | Ninguno | — |
| **1 — Estructural** | Jueces alineados con la rúbrica discriminan más | Rediseño de J1–J5; filtrado de constantes | AUC del mejor juez < 0,70 |
| **2 — Metodológica** | Una combinación ajustada supera al mejor juez | Modelo ajustado en desarrollo | No supera al mejor juez |
| **3 — Refinamiento** | Solo si las anteriores mejoran de forma reproducible | Calibración y umbral | La mejora no se replica en el ciego |

Cada iteración produce: hipótesis, cambios, justificación, versión, métricas de
desarrollo, comparación con la anterior, pruebas, auditoría y decisión
(`ACEPTADA` / `RECHAZADA` / `NO_CONCLUYENTE`).

**No modifiques la referencia entre iteraciones.** Su hash debe ser idéntico.

**Conserva todas las versiones**, incluidas las rechazadas.

---

## 13. EVALUACIÓN ADVERSARIAL

Agente **distinto** del constructor, **por iteración**, sobre **hash congelado**.

**El constructor no modifica artefactos mientras el auditor los examina.**

Ataques obligatorios (17): fuga de información · dependencia predictores–referencia ·
circularidad · sesgo de selección · sobreajuste · variables constantes ·
redundancia · saturación · AUC artificialmente alto · ajuste de etiquetas · ajuste
de umbrales sobre el ciego · errores de ponderación · reproducibilidad · CORP
incorrecto · bootstrap mal aplicado · comparaciones injustas · alteración de fuentes.

**Una refutación crítica bloquea la promoción de esa iteración.**

---

## 14. MÉTRICAS Y FÓRMULAS

### Discriminación

```
AUC-ROC        estadístico de Mann-Whitney con empates a 0,5
PR-AUC         área bajo precision-recall; COMPARAR con la tasa base
Balanced Acc   (sensibilidad + especificidad) / 2
MCC            (TP·TN − FP·FN) / sqrt((TP+FP)(TP+FN)(TN+FP)(TN+FN))
```

### Calibración

```
Brier      BS = (1/n) · Σ (p_i − y_i)²
ECE        ECE = Σ_k (n_k/n) · |acc(B_k) − conf(B_k)|
Log Loss   LL = −(1/n) · Σ [y_i·log(p_i) + (1−y_i)·log(1−p_i)],  con p acotada a [1e-15, 1−1e-15]
Murphy     Brier = fiabilidad − resolución + incertidumbre (+ término de agrupamiento)
```

### Incertidumbre

```
IC₉₅%      [Q₂,₅%, Q₉₇,₅%] del bootstrap AGRUPADO por unidad analítica
```

### Referencias obligatorias en toda tabla

Azar (AUC 0,50) · predictor constante · prevalencia de la muestra · mejor juez
individual · algoritmo combinado · algoritmo mejorado.

**Una métrica no aplicable se explica; NUNCA se sustituye por cero.**

**La mejora del AUC no debe obtenerse sacrificando otras medidas ni provocando fuga.**

---

## 15. PRUEBAS EXIGIDAS

| Grupo | Pruebas |
|---|---|
| Oráculo | Firma sin predicciones · discrepancia con autoridad > 0 · corrida forzada no altera la referencia · hash inmutable |
| Benchmark | Permutación → AUC ≈ 0,5 · ruido monótono · prevalencia equilibrada · etiqueta presente |
| Jueces | Varianza · correlación · no redundancia > 0,85 · cegamiento |
| Discriminador | Las cuatro estrategias entrenan · el ciego no se consulta · empates por complejidad |
| Protocolo | CV anidada reproducible · ciego intacto · reserva verificada |
| Métricas | Recalculadas desde los artefactos guardados · no aplicable ≠ 0 |
| Integridad | Hash de fuentes · R01–R06 intactas · sin PII · sin fuga entre particiones |
| Núcleo | `engines/r07/` no importa `app.*` ni `domain.*` |

**Línea base de no regresión:** 1.011 pruebas pasan, 0 fallan. Al cerrar, la batería
completa debe seguir en verde, incrementada.

---

## 16. ENTREGABLES

```
01_ORACULO\        Rúbrica versionada + oráculo + pruebas de independencia
02_ALGORITMO\      Jueces rediseñados + discriminador + configuración
03_DATASETS\       Dataset derivado (linaje, hash) + benchmark + manifiestos
04_RESULTADOS\     Los diez pasos, por escenario
05_ITERACIONES\    Iteraciones 0 a 3, con decisión y artefactos
06_GRAFICAS\       ROC, PR, calibración, bloques PAV, bootstrap, comparación
07_EXPORTACIONES\  Excel con probabilidades por juez, ponderación y etapa
08_INFORMES\       Ejecutivo · científico · limitaciones · matriz · cierre
09_AUDITORIA\      Auditoría adversarial por iteración
10_PRESENTACION\   PPTX con notas del expositor
```

Además: informe de evolución de skills con las lecciones de R07 incorporadas al
catálogo (`engines/skills_evolution/lecciones.py`).

---

## 17. CONDICIONES PARA DETENER

Detén el experimento y reporta el motivo si ocurre cualquiera:

| # | Condición |
|---|---|
| 1 | Falla cualquiera de A1–A4: la referencia es circular |
| 2 | La permutación no cae a AUC ≈ 0,5: fuga confirmada |
| 3 | El ciego se consumió antes de la evaluación final |
| 4 | La fuente original cambió de hash |
| 5 | La referencia cambió entre iteraciones |
| 6 | Menos de 30 unidades con ambas clases |
| 7 | Una refutación crítica queda sin resolver |

---

## 18. CRITERIOS DE ACEPTACIÓN

Consulta `00_DISENO\CRITERIOS_ACEPTACION_R07.md` para el detalle completo.

**Bloqueantes:** referencia independiente demostrada (A1–A6) · no fuga por
permutación (B1) · fuente íntegra (C1) · ciego único (D2) · selección solo en
desarrollo (D1) · referencia inmutable entre iteraciones (E5).

**De resultados:** escenarios reportados por separado (F1) · AUC institucional NO
presentado como validación (F2) · etiqueta sintética en todo artefacto (F3) ·
relación con el uso declarada (F4) · métricas desfavorables publicadas (F5).

**Objetivo numérico:**

| Escenario | Objetivo | Estatus |
|---|---|---|
| B — Benchmark sintético | **AUC ≥ 0,90** con ruido bajo | Criterio de éxito |
| A — Institucional derivado | Sin objetivo | **Prohibido** presentarlo como validación |

---

## 19. RESTRICCIONES GIT Y SEGURIDAD

1. Revisa `git status` antes de empezar.
2. **No ejecutes `git push`.**
3. **No ejecutes `git commit`** sin autorización explícita del investigador.
4. **No reescribas historia.**
5. Verifica que no haya cambios de terceros en el árbol.
6. Inspecciona los archivos antes de cualquier operación sobre el índice.
7. **No publiques:** Excel con información personal, datos nominales, bases de datos
   locales, bóvedas, tokens, contraseñas, secretos, `.env` ni credenciales.
8. Respeta `.gitignore`: los archivos `*.xlsx` y las bóvedas están excluidos.
9. Confirma que R01–R06, `openspec/specs/` y el change de skills permanecen intactos.

---

## 20. INSTRUCCIONES DE PRESENTACIÓN DE RESULTADOS

Al terminar, entrega un informe que **separe obligatoriamente**:

1. **Rendimiento sobre datos institucionales derivados** — con la declaración
   explícita de su naturaleza tautológica si el AUC resulta alto.
2. **Rendimiento sobre benchmark sintético controlado** — con la etiqueta
   `SIMULACION_SINTETICA_CONTROLADA` y los tres niveles de ruido.
3. **Rendimiento sobre datos de desarrollo** — validación cruzada anidada.
4. **Rendimiento sobre la evaluación final reservada** — medida una sola vez.
5. **Calidad de calibración** — Brier, ECE, Log Loss, CORP, línea base constante.
6. **Capacidad discriminativa** — AUC, PR-AUC, MCC, balanced accuracy, curvas.
7. **Incertidumbre** — bootstrap agrupado, IC 95 %, sensibilidad a la semilla.
8. **Hallazgos adversariales** — con severidad y efecto sobre las conclusiones.

### Reglas de honestidad del informe

- **Nunca** presentes el AUC institucional como validación del algoritmo.
- **Nunca** agregues las métricas de los dos escenarios.
- Si la rúbrica contradice el uso observado, **decláralo**.
- Si las tres iteraciones no mejoran el discriminador, **presenta el resultado sin
  maquillar** y explica qué limita el rendimiento.
- Una puntuación alta por fuga, circularidad o ajuste de etiquetas es un **fracaso
  metodológico**, aunque sea 1,00.
- Una mejora moderada, reproducible y explicada es **preferible** a una cifra
  excelente pero artificial.

### Declaraciones prohibidas

`VALIDACION_HUMANA_REAL` · `VALIDACION_INSTITUCIONAL_REAL` ·
`INSTITUCIONALIZADO_VERIFICADO` · `GENERALIZACION_EMPIRICA_ENTRE_DOMINIOS` ·
`SUPERIORIDAD_DE_UN_FLUJO` · `R07_VALIDADO`

### Estados finales posibles

`R07_EJECUTADO_CON_DISCRIMINACION_UTIL` · `R07_EJECUTADO_CON_DISCRIMINACION_PARCIAL`
· `R07_EJECUTADO_SIN_DISCRIMINACION` ·
`R07_DETENIDO_POR_REFERENCIA_NO_INDEPENDIENTE` · `R07_DETENIDO_POR_FUGA`

**Ningún estado incluye `VALIDADO`.**

---

## 21. PRIMEROS COMANDOS SUGERIDOS

```powershell
cd D:\Proyectos\TesisGradosAutonomiaAgentesInteligenciaArtificial_V9
git status --short
git rev-parse HEAD

cd PLATAFORMA_VALIDACION_EXPERIMENTAL_TESIS
$env:PYTHONIOENCODING = "utf-8"
python -m pytest tests -q                      # esperado: 1011 pasan

python scripts\auditoria_r07_diagnostico_r06.py
python scripts\auditoria_r07_aleatoriedad.py
python scripts\estudio_viabilidad_r07.py
python scripts\verificacion_honestidad_r07.py
```

Después, lee los ocho documentos de `00_DISENO\` y el change OpenSpec antes de
escribir una sola línea de código.

---

## 22. REGLA FUNDAMENTAL

> **El propósito no es fabricar una cifra cercana al 100 %.**
>
> Es construir un discriminador con capacidad **real y demostrable** de separar
> casos positivos y negativos **dentro del escenario que se simula**, sin
> sacrificar la independencia de la referencia, la integridad de los datos ni la
> evaluación reservada.
>
> Una puntuación alta obtenida por fuga, circularidad o ajuste de etiquetas es un
> **fracaso metodológico**, aunque sea 1,00.
>
> Una mejora moderada, reproducible y bien explicada es **preferible** a una cifra
> excelente pero artificial.

---

**Fin del autoprompt.** Estado de partida:
`R07_DISENO_PROPUESTO_PENDIENTE_APROBACION`
