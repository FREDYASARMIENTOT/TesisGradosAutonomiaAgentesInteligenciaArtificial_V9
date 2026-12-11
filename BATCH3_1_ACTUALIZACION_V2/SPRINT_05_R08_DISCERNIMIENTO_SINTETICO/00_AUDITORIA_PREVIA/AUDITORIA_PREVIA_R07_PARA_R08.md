# AUDITORÍA PREVIA DE R07 PARA R08

**Repositorio:** `TesisGradosAutonomiaAgentesInteligenciaArtificial_V9`
**Ronda auditada:** `SPRINT_04_R07_DISCRIMINACION_AVANZADA`
**Ronda que consume esta auditoría:** `SPRINT_05_R08_DISCERNIMIENTO_SINTETICO`
**Agente:** `AGENTE_AUTORRECURSIVO_DE_DISCERNIMIENTO_R08`
**Fecha:** 2026-12-10 · **Idioma:** español de Colombia (es-CO)

> Este documento **no modifica R07**. Reconstruye su estado real contrastando cada cifra
> contra su JSON de origen. Donde un informe y un artefacto discrepan, prevalece el
> artefacto y la discrepancia se declara.

---

## 0. Punto de partida Git (verificado antes de cualquier escritura)

| Elemento | Valor |
|---|---|
| Rama | `feature/sprint-03-r06-simulacion-evolucion` |
| `git rev-parse HEAD` | `34c2256dcefb9ca5ab3e885a50be399697c8f15a` |
| Último commit | `docs(r06): puebla las carpetas del simulador y del algoritmo` |
| Commits realizados por R08 | **0** (prohibido sin autorización expresa) |

**Hallazgo de estado H-00 · ALTO · R07 no está versionado.**

`git status --short` reporta que **todo R07 está sin confirmar**:

```
 M PLATAFORMA_VALIDACION_EXPERIMENTAL_TESIS/artifacts/evolucion/LECCIONES_ACUMULADAS.json
 M PLATAFORMA_VALIDACION_EXPERIMENTAL_TESIS/engines/skills_evolution/__init__.py
?? BATCH3_1_ACTUALIZACION_V2/SPRINT_04_R07_DISCRIMINACION_AVANZADA/
?? PLATAFORMA_VALIDACION_EXPERIMENTAL_TESIS/engines/r07/
?? PLATAFORMA_VALIDACION_EXPERIMENTAL_TESIS/tests/r07/
?? PLATAFORMA_VALIDACION_EXPERIMENTAL_TESIS/app/services/r07_{adaptador,dataset,ejecutor}.py
?? PLATAFORMA_VALIDACION_EXPERIMENTAL_TESIS/scripts/  (≈40 scripts r07 sin confirmar)
?? openspec/changes/sprint-04-r07-discriminacion-avanzada/
```

**Consecuencia para R08:** la evidencia de R07 existe únicamente en el árbol de trabajo. No
existe punto de retorno de Git. R08 **no debe** ejecutar `git clean`, `git reset --hard`,
`git stash` ni cambio de rama: cualquiera de esas operaciones destruiría R07 de forma
irrecuperable. Se declara como riesgo de regresión **RR-01**.

**Hashes SHA-256 de los artefactos críticos de R07** (calculados en esta auditoría):

| Artefacto | SHA-256 |
|---|---|
| `07_EXPORTACIONES/R07_2026_1S/RESULTADO_R07_2026_1S.json` | `04a30979f03649498383781376e791951dca5c7cfe1d023c5d4a303feb4051a2` |
| `07_EXPORTACIONES/R07_2026_1E/RESULTADO_R07_2026_1E.json` | `b847e429195fad2bb6530835c565f59d8bf75de271ee15be659514310ee99a9a` |
| `07_EXPORTACIONES/_regen/bootstrap_agrupado.json` | `5fc18ba71cf8bf36a473116f1c89c70c849108bbc9f8d0c55560163879fc1b04` |
| `07_EXPORTACIONES/_regen/reconciliacion.json` | `768437d979325123c49297e9577ad472f85a15d1cfa5b6dbf40925f3cbdde5d3` |
| `06_GRAFICAS/datos_graficas.json` | `2bf1adbdcfb2eb2af0bf98ef490edab6eb6f34feb3e6af8d10b1b44e6fbec0b4` |
| `engines/r07/oraculo.py` | `e98fa28ae3a956a200e756d21fb344bb658e1b3dbb42319e06d465c9c3a2596d` |
| `engines/r07/jueces_r07.py` | `894c38874f3f3618ed31d1aab43a58a7335f89abd4f908566ae3eb6a186ffafd` |
| `engines/r07/discriminador.py` | `7f585d81f6c0ecfad3f4557a12ae2ab045d957258eb4aafd838a35e65a46eab5` |

Fuentes institucionales: intactas según la auditoría de R07
(`2026-1S` = `47d76e67…46e1b0`, `2026-1E` = `3902be76…701b43`).

---

## 1. Estado técnico real de R07

### 1.1 Qué se ejecutó

| Escenario | Etiqueta | N unidades | Estado global |
|---|---|---|---|
| A | `SIMULACION_SOBRE_DATOS_INSTITUCIONALES_DERIVADOS` | 100 (de un universo de 4.274) | `NO_VALIDADO_REFERENCIA_INDEPENDIENTE_PENDIENTE` |
| B | `SIMULACION_SINTETICA_CONTROLADA` | — | Separado del escenario A por prueba: `PASA` |

Muestreo estratificado reproducible sobre la oferta 2026-1S (28 columnas, 31.944 filas de
datos, 4.274 unidades analíticas), semilla `20260707`. La fuente no fue modificada
(`sha256_pre == sha256_post`, `no_modificada: true`).

### 1.2 Los diez pasos: sí se ejecutaron de forma integrada

Contra lo que podría suponerse por el nombre de los módulos, el JSON de origen demuestra que
los diez pasos **existen como resultado publicado y no como código aislado**:

| Paso | Evidencia en el JSON | Estado |
|---|---|---|
| 01 Unidad analítica | `auditoria_granularidad.veredicto = PASA`, 100 unidades distintas de 31.944 filas | Ejecutado |
| 02 Evidencias | 900 evidencias: 600 POSITIVA, 206 AUSENTE, 94 POSTERIOR | Ejecutado |
| 03 Trayectorias | 100 trayectorias, 442 desacuerdos, `determinista: true` | Ejecutado |
| 04 Referencia | 58 positivos / 42 negativos, `verificacion_temporalidad: PASA` | Ejecutado |
| 05 Jueces | 500 juicios (5 × 100) | Ejecutado **con defecto** (§1.4) |
| 06 Particiones | `sin_fuga_entre_particiones: true`, huella `ac1100ec…80ae19` | Ejecutado |
| 07 Discriminador | E1 seleccionada; CV anidada 5×3, AUC medio 0,971429 | Ejecutado |
| 08 Evaluación | `acta_ciego.consumido: true`, `n_evaluaciones: 1` | Ejecutado |
| 09 Incertidumbre | 1.000 réplicas, bootstrap **de filas**, IC [1,0 · 1,0] | Ejecutado **con defecto** (§1.5) |
| 10 Iteración y gobernanza | 44 apoyar / 47 devolver / 9 revisión humana; `autoridad_institucional_otorgada: false` | Ejecutado |

**El acta del ciego está publicada** (`acta_ciego.consumido = true`, `n_evaluaciones = 1`,
`hash_modelo_evaluado = f7fe0238…2b57a2`). Esto resuelve el hallazgo A-03 de la auditoría
adversarial de R07, que se emitió cuando la carpeta de artefactos aún estaba vacía.

### 1.3 Componentes correctamente construidos (verificados en el artefacto, no en el informe)

- **Filtro de constructos:** `condiciones_verificadas: "constructo != C3 tipo != POSTERIOR"`,
  veredicto `PASA`. La reindexación por `tipo` que exigía A-01 **está aplicada**.
- **Verificación de temporalidad:** `n_unidades_verificadas: 100`, `n_fallos: 0`, con la nota
  «Corrige el hallazgo A-01».
- **Separación de escenarios:** `verificacion_separacion.separados: true`, con la regla
  explícita de que se prohíbe agregar métricas de ambos escenarios.
- **Sin autoridad institucional:** `n_con_autoridad_institucional: 0` sobre 100 recomendaciones.
- **Declaraciones prohibidas no emitidas:** seis, incluida `R07_VALIDADO`.
- **Evidencia ausente ≠ cero:** 206 evidencias `AUSENTE` conservadas como ausentes.

---

## 2. Hallazgos

### H-01 · CRÍTICO · Referencia circular: el AUC de 1,0 no es rendimiento del algoritmo

**Medición.** El JSON de origen declara simultáneamente:

- `PASO_07.comparacion_estrategias.auc_desarrollo_seleccionado = 1.0`, estrategia elegida
  `E1_MEJOR_JUEZ_INDIVIDUAL`.
- `PASO_09.bootstrap_auc_desarrollo.estimacion_puntual = 1.0`, error estándar `0.0`,
  intervalo `[1.0, 1.0]`.
- En el oráculo: `umbral_referencia: 0.75` y las mismas dimensiones que el discriminador recibe.

**Interpretación correcta.** Un AUC de 1,0 con error estándar exactamente 0,0 en 1.000
réplicas no es un modelo excelente: es la firma de una **referencia reconstruible por regla
determinista desde los mismos predictores**. El propio artefacto lo declara en
`advertencia_tautologia` y el informe de reconciliación lo cuantifica: la referencia es
**97,94 %** reproducible por la única regla `docentes > 0` sobre el universo completo.

**Estado: ABIERTO POR DISEÑO. No es corregible dentro de R07.**

No se trata de un error de implementación que pueda repararse reejecutando: es una propiedad
estructural de usar una rúbrica determinista sobre las mismas evidencias que el discriminador
consume. La única salida es **cambiar la naturaleza de la referencia**, y eso es exactamente
lo que R08 debe hacer.

→ **Correspondencia R08: tarea T-R08-04 (oráculo sintético con estados latentes).**

### H-02 · ALTO · Bootstrap de filas pese a existir agrupamiento

**Medición.** El JSON de origen publica `PASO_09.bootstrap_auc_desarrollo.metodo_remuestreo =
"filas"`, con la advertencia textual de que «si existen grupos relacionados (asignatura,
docente, institución), esta estimación es demasiado optimista y debe recalcularse por grupos».

La reconciliación posterior calculó un resultado agrupado y lo adjuntó:

| Periodo | IC filas | IC grupos | n grupos | Ancho filas | Ancho grupos |
|---|---:|---:|---:|---:|---:|
| 2026-1S | [1,0 · 1,0] | [1,0 · 1,0] | 73 | 0,0000 | 0,0000 |
| 2026-1E | [0,9385 · 1,0] | [0,9381 · 1,0] | 80 | 0,0615 | 0,0619 |

**Lo que esto significa.** En 2026-1S ambos métodos colapsan a un intervalo degenerado
`[1,0 · 1,0]` porque la estimación puntual es exactamente 1,0: el bootstrap por filas y el
agrupado **no son distinguibles** y la comparación no demuestra nada. En 2026-1E sí difieren,
pero en 0,0004 — irrelevante. Además, 2026-1S declara `n_grupos = 73` para 80 unidades, es
decir solo 6 grupos con más de una unidad: **el agrupamiento era casi nominal**.

**Estado: RESUELTO PARCIALMENTE.** La reconciliación es correcta y honesta, pero se ejecutó
*después* y sobre un universo donde el agrupamiento apenas existe. La lección «bootstrap
agrupado» queda **aplicada pero no demostrada**.

→ **Correspondencia R08: tarea T-R08-09 (bootstrap agrupado sobre asignatura y docente con
grupos realmente poblados).**

### H-03 · ALTO · Dos de los cinco jueces no aportan ninguna señal

**Medición (extraída del JSON de origen, `PASO_05_JUECES.analisis.por_juez`).**

| Juez | Valores distintos | Desviación | Correlación con referencia | `aporta_informacion` |
|---|---:|---:|---:|---|
| `J1_ESTRUCTURA_ACADEMICA` | 6 | 0,27216 | 0,493407 | `true` |
| `J2_COBERTURA_DOCENTE` | 21 | 0,20446 | 0,723055 | `true` |
| `J3_COHERENCIA_INTERNA` | 33 | 0,15500 | 0,304978 | `true` |
| `J4_COMPLETITUD_EFECTIVA` | **1** | **0,0** | **−0,0** | **`false`** |
| `J5_INTEGRIDAD_REFERENCIAS` | **1** | **0,0** | **−0,0** | **`false`** |

Además, `PASO_05.jueces_sin_informacion = "J4_COMPLETITUD_EFECTIVA J5_INTEGRIDAD_REFERENCIAS"`
y `veredicto_redundancia = "REDUNDANCIA_DETECTADA"`.

**Causa raíz identificada en el código.** `juzgar_completitud` (J4) mide la proporción de los
campos `("creditos","docentes","capacidad","horario")` presentes. Sobre esta fuente los cuatro
campos están poblados en todas las unidades → proporción 1,0 → `p = sigmoide(1,5) = 0,817574`
constante. `juzgar_referencias` (J5) recibe `aula` **nunca poblado** en la fuente, y colapsa al
mismo valor `0,817574`. De ahí que su correlación mutua sea exactamente `1,0`: **son la misma
constante**, no dos jueces.

**Estado: ABIERTO.**

No basta con declararlo: R07 conserva cinco nombres de juez pero solo tres emiten señal. R08
debe **construir la variación por diseño**, no esperar a que emerja de una fuente que no la
contiene.

→ **Correspondencia R08: tarea T-R08-05 (cinco jueces con señal diferenciada y verificación de
aportación no redundante).**

### H-04 · ALTO · Validación humana: instrumento preparado, no ejecutado

**Medición.** `12_VALIDACION_HUMANA/` contiene instrumento, banco de casos, protocolo ético,
consentimiento y guía. **No contiene respuestas de coordinadoras.**

El JSON de origen declara en `advertencias`: «Las entrevistas del perfil humano son
reconstrucción cualitativa del proceso, **no evaluación de estas unidades**».

**Estado: ABIERTO POR DISPONIBILIDAD, no por defecto técnico.** `R07-HV1` es un instrumento
listo. No hay evaluación humana real, y R08 no puede producirla.

→ **Correspondencia R08: tarea T-R08-06 (roles humanos explícitamente simulados, con
prohibición de presentarlos como validación humana).**

### H-05 · MEDIO · Discrepancia documental persistente

La auditoría adversarial de R07 (A-02) documentó que `design.md` declaraba «uso operativo, peso
1,5» mientras `rubrica.py` asigna `C3 = 0,0`. La resolución declara haber actualizado los
documentos del change. **Es la cuarta vez** que un artefacto documental y el código divergen
(defecto ya registrado en R06).

**Estado: RESUELTO, con reincidencia registrada.** R08 mitiga con una comprobación automática
de coherencia entre cifras del JSON y cifras del informe.

→ **Correspondencia R08: tarea T-R08-12 (reconciliación automática informe ↔ JSON).**

### H-06 · MEDIO · `id_asignatura` disponible, pero sin identidad de docente

`id_asignatura` **sí existe** en la fuente de R07 (está en `unidades_duplicadas` y en la clave
`unidad_id` como `20220018::13`). Lo que no existe es identidad individual de docente:
`n_docentes_distintos` es un **conteo**, y R07 lo trató como tal —correctamente— sin convertirlo
en identidad.

**Estado: ABIERTO POR DISPONIBILIDAD DE LA FUENTE.** Es exactamente la razón por la que R08
crea `docente_sintetico_id`: para poder demostrar agrupamiento y dependencia donde R07 solo
tenía un conteo.

→ **Correspondencia R08: tarea T-R08-02 (perfiles docentes sintéticos).**

---

## 3. Discrepancias documentales detectadas en esta auditoría

| # | Documento dice | Artefacto dice | Resolución |
|---|---|---|---|
| D-01 | Informe de auditoría R07: «todas las carpetas de artefactos están vacías (0 archivos)» | Las 13 carpetas están pobladas; hay 83 archivos | El informe se emitió **antes** de la ejecución. Se conserva íntegro (refleja el estado real de su momento). **No se reescribe.** |
| D-02 | Auditoría R07 §3.2: `tests/r07/` «NO EXISTE» | `tests/r07/` existe con 3 módulos de prueba | Ídem: estado posterior a la emisión del informe |
| D-03 | `RESOLUCION_HALLAZGOS_R07.md` afirma bootstrap «agrupado por unidad analítica» | `PASO_09` del JSON dice `metodo_remuestreo: "filas"` | Ambos son ciertos: el JSON publica **filas**; `bootstrap_agrupado.json` publica **grupos** como cálculo adicional posterior. El documento describe el adicional sin declarar que el principal fue por filas. **Discreancia de énfasis, no de dato.** Se declara. |
| D-04 | Auditoría R07 §3.3 reporta «16/144 volteos» | Resolución del constructor midió «0/144» con su propio barrido | La resolución lo explica: distinta forma de perturbar. No afecta al hallazgo. **Se acepta la explicación.** |

Ninguna de estas discrepancias invalida una conclusión estadística. Todas afectan a la
**trazabilidad**, que es precisamente lo que R08 debe reforzar.

---

## 4. Componentes reutilizables de R07

Se reutiliza **metodología y disciplina**, no código acoplado a datos institucionales.

| Componente | Ruta | Reutilización en R08 |
|---|---|---|
| Contratos de evidencia y juicio | `engines/r07/contratos.py` | Patrón de campos; R08 define contrato propio `R08-*` |
| Disciplina de firma del oráculo | `engines/r07/oraculo.py` | Se reutiliza el **principio**: firma sin parámetros de predicción, verificada por prueba |
| Filtro de temporalidad | `engines/r07/discriminador.py` (`validar_constructos`) | Se reutiliza el principio; R08 lo indexa por `tipo` **y** `constructo` desde el inicio |
| Acta del conjunto ciego | `engines/r07/protocolo.py` (`ActaCiego`) | Se reutiliza el patrón con `RuntimeError` al segundo consumo |
| Verificación de separación de escenarios | JSON `verificacion_separacion` | Se reutiliza la regla de no agregar escenarios |
| Verificación de no-autoridad | JSON `PASO_10.verificacion_sin_autoridad` | Se reutiliza íntegra |
| Registro de declaraciones prohibidas no emitidas | JSON `declaraciones_prohibidas_no_emitidas` | Se reutiliza íntegra |
| Estructura de carpetas `00_DISENO … 12_*` | `BATCH3_1_ACTUALIZACION_V2/SPRINT_04_R07_*` | R08 replica la convención |

## 5. Componentes que necesitan mejora

| Componente R07 | Defecto | Mejora R08 |
|---|---|---|
| Oráculo determinista sobre las mismas evidencias | Circular (H-01) | Estados latentes + reglas de verdad independientes, con ruido y casos indeterminados |
| Bootstrap | Filas pese a agrupamiento (H-02) | Agrupado por `id_asignatura_sintetico` y por `docente_sintetico_id`, con grupos poblados |
| Jueces | J4/J5 constantes, correlación 1,0 (H-03) | Cinco especialidades con sensibilidad y cobertura diferenciadas, verificadas por prueba |
| Unidad de análisis | Viene pre-agregada de la fuente | Construida desde 10 tipos de registro de origen con agregador explícito |
| Validación humana | Instrumento sin ejecutar (H-04) | Roles simulados declarados como tales, nunca como validación real |
| CORP | No hay artefacto CORP propio en R07 | Implementación CORP nombrada, versionada y publicada como tal |
| Reconciliación informe↔JSON | Discrepancias repetidas (H-05) | Verificación automática |

---

## 6. Limitaciones que R08 NO puede resolver

Se declaran antes de empezar, para que no se confundan con resultados:

1. **Ausencia de evaluación humana real.** R08 usa evaluadores simulados. No sustituye a
   `R07-HV1` ni a ningún comité de ética.
2. **Ausencia de validación institucional.** Ninguna cifra de R08 describe la Universidad.
3. **Fotografía de la oferta, no proceso observado.** Ni R07 ni R08 observaron el proceso de
   decisión real: R07 lo reconstruyó documentalmente; R08 lo **simula**.
4. **AUC de R07 no reparable.** El 1,0 de R07 permanece publicado como lo que es:
   reproducibilidad de una regla determinista. R08 no lo corrige ni lo reescribe.
5. **Sin revisión por pares humanos.** La auditoría adversarial de R08 es independiente de
   **método**, no de **modelo**.
6. **Generalización empírica no demostrable.** Demostrar factibilidad en un mundo sintético
   prueba **factibilidad técnica**, no transferencia al dominio real.

---

## 7. Requisitos heredados que R08 debe cumplir

| # | Requisito heredado | Origen |
|---|---|---|
| RH-01 | La referencia no puede derivarse de ningún juez ni del algoritmo | H-01, skill §3.4 |
| RH-02 | La ausencia de evidencia no es evidencia negativa | R01–R07 |
| RH-03 | Ninguna evidencia POSTERIOR puede ser predictora | A-01 de R07 |
| RH-04 | El TEST se consume una sola vez por versión, con acta publicada | A-03 de R07 |
| RH-05 | El bootstrap debe respetar la estructura de dependencia | H-02 |
| RH-06 | Cada juez debe aportar información no redundante | H-03 |
| RH-07 | La calibración se ajusta solo en TRAIN y no promete mejorar el AUC | skill §3.6 |
| RH-08 | Toda medida de calibración se publica con su línea base constante | skill §9.2 |
| RH-09 | Los roles humanos simulados se declaran simulados | H-04 |
| RH-10 | Los escenarios no se promedian ni se agregan | JSON `verificacion_separacion` |
| RH-11 | Una métrica no calculable se declara no calculable; no se publica cero | skill §9.2 |
| RH-12 | Los datos institucionales no se modifican | R01–R07 |

---

## 8. Cambios metodológicos que R08 propone

| # | Cambio | Sustituye a | Motivo |
|---|---|---|---|
| CM-01 | Referencia por **estados latentes independientes** con reglas de verdad propias | Rúbrica determinista sobre las mismas evidencias | Rompe la circularidad de H-01 |
| CM-02 | Mundo sintético con **registros de origen** y agregador explícito | Tabla ya agregada | Hace visible la unidad de análisis y el agrupamiento |
| CM-03 | **Cinco jueces con especialidad, sensibilidad y cobertura diferenciadas** | Cinco nombres sobre señales colapsadas | Corrige H-03 |
| CM-04 | **Bootstrap agrupado** por asignatura y por docente | Bootstrap de filas | Corrige H-02 |
| CM-05 | **CORP implementado y nombrado** como procedimiento propio | Ausencia de artefacto CORP | Cierra la brecha de R07 |
| CM-06 | **Escenarios A/B/C** con objetivo declarado solo en A | Un único escenario | Permite medir robustez sin promediar |
| CM-07 | **Reconciliación automática** informe ↔ JSON | Verificación manual | Corrige H-05 |
| CM-08 | **Guardas de regresión** que fallan si reaparece un defecto de R01–R07 | — | Convierte lecciones en pruebas |

---

## 9. Riesgos de regresión

| # | Riesgo | Severidad | Mitigación |
|---|---|---|---|
| RR-01 | Perder R07 por una operación Git destructiva (todo R07 está sin confirmar) | **CRÍTICO** | Prohibido `clean`/`reset`/`stash`/cambio de rama; R08 escribe solo en rutas nuevas |
| RR-02 | Reproducir la circularidad con otro mecanismo (etiqueta derivada de predictores) | **CRÍTICO** | Prueba de independencia del oráculo + prueba de que ningún juez es función de la etiqueta |
| RR-03 | Degenerar la referencia a una sola clase (100/0 como en la primera ejecución de R07) | ALTO | Verificación de presencia de ambas clases antes de evaluar |
| RR-04 | Confundir la simulación humana con validación humana | **CRÍTICO** | Etiquetas `*_SIMULADO` obligatorias y declaración de no validez |
| RR-05 | Presentar el 75 % sintético como rendimiento institucional | **CRÍTICO** | Denominación obligatoria `RESULTADOS_EXPERIMENTALES_SINTETICOS_R08` |
| RR-06 | Sobrescribir un artefacto de R01–R07 | ALTO | Rutas R08 exclusivas; hashes de R07 registrados en §0 |
| RR-07 | Jueces que colapsan a constante en el mundo sintético | ALTO | Prueba de `valores_distintos > 1` y de aportación marginal por juez |
| RR-08 | Fuga temporal por usar variables posteriores | ALTO | Guarda temporal automatizada en el pipeline |

---

## 10. Correspondencia hallazgo → tarea R08

| Hallazgo | Severidad | Tarea R08 | Criterio de cierre |
|---|---|---|---|
| H-01 circularidad | CRÍTICO | T-R08-04 | Oráculo con estados latentes; prueba de que alterar jueces/ensemble no altera la referencia |
| H-02 bootstrap | ALTO | T-R08-09 | Bootstrap agrupado con ≥ 2 grupos poblados; vector de réplicas conservado |
| H-03 jueces constantes | ALTO | T-R08-05 | Los 5 jueces con `valores_distintos > 1` y contribución marginal medida |
| H-04 validación humana | ALTO | T-R08-06 | 4 roles simulados con etiqueta `SIMULADO` y declaración de no validez |
| H-05 discrepancia documental | MEDIO | T-R08-12 | Reconciliación automática sin discrepancias |
| H-06 identidad docente | MEDIO | T-R08-02 | `docente_sintetico_id` con relaciones conservadas en tabla aparte |
| H-00 R07 sin versionar | ALTO | T-R08-13 | R08 no ejecuta operaciones Git destructivas; se documenta |

---

## 11. Veredicto de esta auditoría

**R07 es un avance metodológico real y su núcleo está bien construido.** Sus aportes
verificables: el acta del conjunto ciego existe y se consumió una sola vez; el filtro temporal
quedó indexado por `tipo`; los escenarios se separan por prueba; el algoritmo no adquiere
autoridad institucional; las declaraciones prohibidas no se emitieron. La corrección de A-01
es real y está verificada en el artefacto.

**R07 no puede demostrar lo que R08 debe demostrar**, por dos razones independientes:

1. Su AUC de 1,0 mide la reproducibilidad de una regla determinista, no discernimiento (H-01).
2. Con dos de cinco jueces constantes (H-03), la arquitectura de cinco jueces **nunca fue
   realmente ejercida** en R07.

**Consecuencia para R08.** No basta con repetir el experimento sobre datos sintéticos: hay que
**cambiar la naturaleza de la referencia** y **construir la variación de los jueces por
diseño**. Un mundo sintético donde la etiqueta vuelva a ser función de las evidencias de los
jueces reproduciría H-01 con apariencia de éxito. Ese es el riesgo central de R08 y la razón
del escenario independiente con estados latentes.

**Estado:** `AUDITORIA_PREVIA_R07_COMPLETADA` · habilita la propuesta OpenSpec de R08.

---

## 12. Trazabilidad de esta auditoría

| Verificación | Comando o fuente |
|---|---|
| Estado Git | `git status --short`, `git rev-parse HEAD`, `git rev-parse --abbrev-ref HEAD` |
| Hashes de artefactos R07 | `Get-FileHash -Algorithm SHA256` (8 artefactos) |
| Cifras de R07 | Lectura directa de `RESULTADO_R07_2026_1S.json` y `RESULTADO_R07_2026_1E.json` |
| Jueces sin información | `PASO_05_JUECES.analisis.por_juez` del JSON de origen |
| Bootstrap filas vs grupos | `_regen/bootstrap_agrupado.json` |
| Causa raíz de J4/J5 | Lectura de `engines/r07/jueces_r07.py` líneas 272–309 |
| Hallazgos de la auditoría de R07 | `09_AUDITORIA/INFORME_AUDITORIA_ADVERSARIAL_R07.md` |
| Resolución de hallazgos | `09_AUDITORIA/RESOLUCION_HALLAZGOS_R07.md` |
| Estado OpenSpec | `openspec list --json` (6 changes activos, ninguno R08) |
| Entorno de ejecución | Python 3.14.0 · numpy 2.4.2 · pandas 3.0.0 · scikit-learn 1.8.0 · matplotlib 3.10.8 · openpyxl 3.1.5 |

**Ninguna cifra de este documento proviene de un informe sin contrastar.** Todas se
verificaron contra el JSON o el código de origen.
