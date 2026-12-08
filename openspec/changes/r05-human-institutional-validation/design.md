# Design — r05-human-institutional-validation

> Decisiones arquitectónicas y de diseño experimental. Los requisitos de comportamiento
> viven en `specs/`. Este documento explica *cómo* y *por qué*.

## 1. Punto de partida: qué reutiliza R05 y qué debe construir

R05 **no construye un motor estadístico paralelo**. La plataforma V9 ya implementa la
mayor parte del aparato necesario; verificarlo fue un paso previo de este diseño.

### 1.1 Capacidades existentes que R05 reutiliza

| Necesidad de R05 | Ya existe en V9 | Ubicación |
|---|---|---|
| Comparación pareada de flujos sobre unidades comunes | `comparar_flujos` | `engines/corp/corp.py` |
| Incertidumbre por agrupamiento | `bootstrap_metrica(grupos=...)`, `bootstrap_diferencia_pareada` | `engines/statistics/uncertainty.py` |
| Intervalo de confianza de una proporción | `ic_wilson` | `engines/statistics/uncertainty.py` |
| Umbral derivado sólo en `VALIDATION` | `derivar_umbral` (rechaza otras particiones) | `engines/statistics/calibration.py` |
| Banda de indiferencia y abstención | `decidir_con_banda` → `INDETERMINADO_POR_BANDA` | `engines/statistics/calibration.py` |
| Calibración fuera de muestra | `evaluar_corp`, `comparar_antes_despues` | `engines/corp/corp.py`, `calibration.py` |
| Detección de calibrador degenerado | `estabilidad_pav` | `engines/statistics/calibration.py` |
| Tamaño nominal frente a efectivo | `tamano_efectivo` | `engines/statistics/metrics.py` |
| Costos por flujo | `coste_operacional` | `engines/statistics/metrics.py` |
| Separación referencia/predicción | `Observacion.categoria_referencia`, `CATEGORIA_SINTETICA` | `engines/statistics/contracts.py` |

### 1.2 Corrección importante sobre `tamano_efectivo`

Conviene ser preciso, porque de ello depende el alcance del trabajo nuevo.
`tamano_efectivo` **cuenta grupos distintos**; su propio docstring declara que es
*«deliberada y visiblemente conservador»* y que *«nunca se presenta como una estimación
fina de un modelo de efectos aleatorios»*.

Por tanto R05 **sí necesita construir** el cálculo fino:

- correlación intraclase (ICC) estimada desde un modelo de efectos aleatorios,
- efecto de diseño (deff) con conglomerados de tamaño variable,
- tamaño efectivo corregido por agrupamiento anidado o cruzado.

No es un defecto de V9: es una extensión declarada por el propio motor.

### 1.3 Capacidades que R05 debe construir

| Componente | Por qué falta |
|---|---|
| Modelo multinivel con efectos cruzados asignatura/docente | `tamano_efectivo` sólo cuenta grupos |
| Contraste de equivalencia (TOST) pareado | Sólo existe `decidir_con_banda`, que es una regla de decisión, no una prueba |
| Contraste de hipótesis nula por valor-p empírico con error de Monte Carlo | R04 usó un criterio in-falsable; hay que instalar el correcto |
| Corrección por comparaciones múltiples | Con 4 flujos hay 6 comparaciones |
| Clasificador de resultados de mutantes | Distinguir aserción / error inesperado / no detectado |
| Separación de las tres fases (generar / verificar / sellar) | R04 las mezcló |

## 2. Diseño experimental

### 2.1 Los cuatro flujos y su estatus epistémico

| Flujo | Referencia que lo evalúa | Puede sostener afirmación de validez |
|---|---|---|
| Humano | acuerdo entre evaluadores humanos | **sólo si hay autorización y evaluadores reales** |
| Agéntico | referencia humana o sintética | sintética → sólo consistencia interna |
| Híbrido HITL | referencia humana | **sólo si hay autorización** |
| Multiagente | referencia humana o sintética | sintética → sólo consistencia interna |

**Decisión de diseño:** el flujo humano **no se constituye** sin evaluadores humanos
reales. Sustituirlo por juicio sintético no es una aproximación aceptable: sería
etiquetar como "humano" un flujo que no lo es.

### 2.2 Referencia independiente y no circularidad

```
  REFERENCIA (archivo A)          PREDICCIÓN (archivo B)
  ├─ humana (si autorizada)       ├─ salida del flujo evaluado
  ├─ institucional (si autorizada)└─ NUNCA contiene la etiqueta
  └─ sintética (línea base)
          │                                  │
          └──────── comparación ─────────────┘
                          │
              Puerta de entrada obligatoria:
              1. La referencia no comparte reglas con el predictor.
              2. I(clase; contenido) ≈ H(clase) — no reconstruibilidad.
              3. Contraste con valor-p y B predeclarado (no umbral fijo).
              4. La predicción no contiene la etiqueta (verificado por hash).
```

La referencia sintética se conserva **sólo como línea base histórica** comparable con
R04. No puede sostener una afirmación sustantiva de validez.

### 2.3 Cegamiento

Diseño A/B/C con ocultamiento de la etiqueta, del flujo de origen y de la identidad del
otro evaluador. El cegamiento **se verifica**, no se declara:

- Prueba de adivinación: el evaluador intenta identificar el flujo; acierto ≈ azar.
- Índice de desenmascaramiento: `J = |acierto − 1/k|`, con `k = 3`. Si `J` supera el
  umbral predeclarado, el cegamiento se declara comprometido y el sesgo se publica.
- Prueba de fuga de etiqueta sobre el archivo de predicciones.

### 2.4 Tamaño efectivo y potencia

```
deff_Kish = n · Σ m_i² / (Σ m_i)²      (conglomerados de tamaño variable)
deff      = 1 + (m̄ − 1)·ρ               (conglomerados de tamaño constante)
n_efectivo = n_nominal / deff
ρ̂         = (MSB − MSW) / (MSB + (m̄ − 1)·MSW)
```

Con dos niveles (asignatura y docente):

```
n_efectivo = n_nominal / (1 + (m̄_asig − 1)·ρ_asig + (m̄_doc − 1)·ρ_doc)
```

**Decisión crítica:** la diferencia mínima detectable (DMD) se declara **antes** del
análisis. Si el `n_efectivo` real no la alcanza, el estudio se declara
**subpotenciado** y la ausencia de diferencia **no** se interpreta como equivalencia.
Ausencia de evidencia no es evidencia de ausencia; para eso está el TOST.

### 2.5 Docente ausente

En R04, aproximadamente la mitad de las actividades no tenían docente y ese hueco llegó
a tratarse como una identidad seudónima, convirtiendo la ausencia en un conglomerado
artificial.

**Decisión:** la ausencia es un **nivel propio** del factor docente, nunca un token de
identidad. Se modela como categoría explícita, se declara la pérdida de poder, y se
ejecuta una **prueba de sensibilidad** con y sin esas unidades. Si la conclusión se
invierte, se publica la fragilidad.

### 2.6 Umbrales, banda de indiferencia y abstención

```
TRAIN       → ajuste del calibrador
VALIDATION  → derivación del umbral + CONGELACIÓN (hash publicado)
TEST        → evaluación fuera de muestra; prohibido reajustar
TEST_CIEGO  → intacto hasta la fase autorizada
```

Equivalencia (TOST) para declarar que dos flujos son equivalentes dentro de un margen
`Δ` predeclarado: se rechaza `H0: |μ_A − μ_B| ≥ Δ` sólo si **ambas** pruebas
unilaterales superan el nivel. El intervalo de confianza de la diferencia —calculado por
bootstrap de grupos— debe caer **íntegramente** dentro de `[−Δ, +Δ]`.

El margen `Δ` es una **decisión del investigador**: se fija por relevancia sustantiva,
no a partir de los datos. Fijarlo después de ver el resultado lo invalidaría.

### 2.7 Comparación de flujos

Los cuatro flujos se miden **sobre las mismas unidades**: es un diseño de medidas
repetidas. Por tanto:

- **Prohibido** usar pruebas de muestras independientes.
- Se usa comparación pareada con incertidumbre por bootstrap de grupos, o modelo mixto.
- Con 6 comparaciones por pares se corrige por comparaciones múltiples (Holm u
  equivalente).

`comparar_flujos` ya **se niega a declarar un ganador** cuando las unidades no son
comunes o la referencia difiere unidad a unidad. Esa negativa es una garantía
epistemológica y debe respetarse en la redacción: si el diseño no permite inferir, se
reporta que no permite inferir.

### 2.8 Costos

Se registran tiempo humano y tiempo de máquina **por separado**. No se suman en un
escalar sin declarar la función de conversión: un flujo con pocos tokens y mucho tiempo
humano no es más barato que uno con muchos tokens.

## 3. Contraste falsable (corrige ADV-R04-07)

```
T   = estadístico definido a priori
B   = número de réplicas FIJADO antes del análisis
p   = (1 + #{b : T_b ≥ T_obs}) / (B + 1)
ee  = sqrt(p(1−p)/B)                      ← error de Monte Carlo
rechazo ⟺ p ≤ α,  con α predeclarado
```

Se publica el **vector de réplicas crudas y la semilla**, no sólo los cuantiles resumen.
Sin las réplicas, un auditor independiente sólo puede leer el resumen del constructor:
eso rompe la independencia y fue un límite declarado de la auditoría de R04.

**Prohibido:** usar `observado ≤ max(H0)` como criterio. El máximo crece con `B`.

## 4. Auditoría adversarial

```
CONSTRUCTOR                        AUDITOR (independiente)
  construye y corrige       ──►      recalcula desde artefactos crudos
  NO cierra sus hallazgos            NO participa en la construcción
                                     NO aprueba sus propias correcciones
                    │
        ┌───────────┴────────────┐
        ▼                        ▼
  independencia de modelo   sin modelo distinto disponible
        │                        │
        ▼                        ▼
   auditoría plena          declarar la limitación + compensar con método
                            (separación de contexto, recálculo desde crudos,
                             prohibición de autoauditoría)
```

**Qué debe reejecutar el auditor de R05:** el valor-p desde las réplicas crudas, la ICC
y el deff desde los datos crudos, el TOST con su propio bootstrap, la estabilidad del
calibrador, la prueba de cegamiento, los hashes del manifiesto tras la última ejecución,
y la reproducción de cada cifra del informe contra su artefacto.

## 5. Decisiones pendientes del investigador

Estas decisiones **no se resuelven silenciosamente**. El desarrollo técnico seguro
continúa en paralelo; lo que se detiene es la ejecución que depende de ellas.

| ID | Decisión | Consecuencia de no resolverla |
|---|---|---|
| D-01 | Alcance de la plataforma como instrumento o contribución de tesis | Afecta qué se declara en la tesis |
| D-02 | Unidad de análisis y supuestos institucionales definitivos | Sin base estable, R05 no es comparable con R04 |
| D-03 | Autorización para usar datos institucionales | Sin ampliación de muestra, el estudio queda subpotenciado |
| D-04 | Acceso a la bóveda de seudonimización | Sin custodia formal no hay seudonimización verificable |
| D-05 | Designación de evaluadores humanos | Sin ellos **no se constituye el flujo humano**; la comparación se reduce a tres flujos |
| D-06 | Disponibilidad de un evaluador independiente | Sin independencia de modelo, la auditoría es sólo de método y debe declararse |
| D-07 | Aprobación de documentos institucionales | Bloquea en cadena D-03 y D-05 |
| D-08 | Margen de equivalencia Δ y banda de indiferencia | Sin Δ predeclarado el TOST es imposible |
| D-09 | Número de réplicas `B` y nivel `α` | Con `B` insuficiente, el contraste no resuelve la zona crítica |
| D-10 | Tratamiento de las unidades sin docente | Cada opción da conclusiones distintas; exige prueba de sensibilidad |
| D-11 | Autorización para publicar las réplicas crudas y la semilla | Sin ellas el auditor no puede recalcular |
| D-12 | Autorización para la limpieza del historial de V9 | La PII permanece publicada |

## 6. Riesgos

| # | Riesgo | Mitigación |
|---|---|---|
| 1 | Sin evaluadores humanos, el "flujo humano" sería sintético disfrazado | El flujo no se constituye; la limitación se declara |
| 2 | La referencia sintética podría circularizar la evaluación | Puerta de no circularidad obligatoria antes de cualquier análisis |
| 3 | Un `n_efectivo` bajo con IC estrechos produce falsos positivos | Bootstrap de grupos obligatorio, nunca opcional |
| 4 | Congelar el umbral tarde invalida la validación | `derivar_umbral` ya rechaza particiones distintas de `VALIDATION` |
| 5 | La ausencia de docente podría invertir la conclusión | Prueba de sensibilidad obligatoria y publicación de la fragilidad |
| 6 | El auditor podría auditar sus propias correcciones | Separación de agentes y prohibición de autoauditoría |
| 7 | Riesgo de fabricar `INSTITUCIONALIZADO_VERIFICADO` | Sólo se emite con evidencia autorizada; si no, no se emite |
| 8 | Presión por declarar superior el flujo híbrido | El resultado se publica como se mide, incluido el desenlace nulo o contrario |
