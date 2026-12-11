# INFORME DE AUDITORÍA ADVERSARIAL — R07

**Repositorio:** `TesisGradosAutonomiaAgentesInteligenciaArtificial_V9`
**Sprint auditado:** `SPRINT_04_R07_DISCRIMINACION_AVANZADA`
**Tarea compartida:** `task-2`
**Agente auditor:** `auditor` (independiente del constructor `lead`)
**Fecha:** 2026-12-10 · **Idioma:** español de Colombia (es-CO)
**Naturaleza:** auditoría adversarial de solo lectura. **No se modificó ningún artefacto del constructor.**

---

## 0. Declaración de alcance de la independencia

| Dimensión | Estado |
|---|---|
| Independencia de **método** | **SÍ.** El auditor no participó en el diseño, ni en la construcción, ni en la ejecución de R07. Todos los hallazgos se reprodujeron ejecutando código contra los artefactos reales. |
| Independencia de **modelo** | **NO.** El auditor y el constructor son instancias del mismo modelo subyacente (DeepSeek-V4.1-Flash). Comparten sesgos sistemáticos y puntos ciegos. |
| Independencia de **contexto** | **PARCIAL.** El auditor comparte directorio de trabajo y sistema de archivos. |

> **Consecuencia que debe declararse en la tesis:** esta auditoría no es una revisión
> humana por pares. Un sesgo compartido por el modelo puede pasar desapercibido en ambos
> roles. La validación humana externa sigue siendo `NO_DISPONIBLE` y ninguna conclusión
> de R07 puede presentarse como validada por humanos.

---

## 1. Resumen ejecutivo

R07 corrige **la causa raíz** de R06 con una honestidad poco común: el diagnóstico
`00_DISENO/DIAGNOSTICO_AUDITORIA_R06_R07.md` identifica correctamente que la referencia de
R06 era un sorteo y que el AUC ≈ 0,53 era su consecuencia matemática. Verifiqué esa
afirmación de forma independiente y **es correcta en todos sus puntos**.

Sin embargo, la implementación de R07 **reintroduce una fuga de información temporal de la
misma clase que invalidó R06**: la rúbrica consume `inscritos`, una evidencia que el propio
adaptador marca como `POSTERIOR` (posterior a la publicación de la oferta). El mecanismo de
defensa existe pero está **mal indexado**: filtra por `constructo == "C3"` y no por
`tipo == "POSTERIOR"`, de modo que `inscritos` —etiquetada `C2`— atraviesa el filtro.

**Impacto medido:** en un barrido exhaustivo de 144 unidades sintéticas, la etiqueta de
referencia **se voltea en 16 unidades (11,1 %)** solo por variar una observación posterior.
La puntuación se desplaza de 0,7222 a 0,6500 (un 10 % relativo) en el caso canónico.

**Veredicto:** **SÍ bloquea la promoción** de cualquier iteración de R07 que publique
métricas de discriminación calculadas contra esta rúbrica como si midieran una decisión
previa a la publicación.

---

## 2. Verificación independiente de los hallazgos de R06 (línea base)

Los cuatro hallazgos críticos de R06 **se reproducen exactamente**. Comandos y resultados:

```powershell
cd D:\Proyectos\TesisGradosAutonomiaAgentesInteligenciaArtificial_V9\PLATAFORMA_VALIDACION_EXPERIMENTAL_TESIS
$env:PYTHONIOENCODING = "utf-8"
python scripts\auditoria_r07_diagnostico_r06.py
python scripts\auditoria_r07_aleatoriedad.py
python scripts\auditoria_r07_senal_origen.py
python scripts\verificacion_honestidad_r07.py
```

| # | Hallazgo R06 | Resultado reproducido | Veredicto del auditor |
|---|---|---|---|
| 1 | Referencia circular con la autoridad | `Autoridad == Y_ref en 240/240 unidades`, `AUC(authority_decision) = 1.0000` | **CONFIRMADO** |
| 2 | TEST consumido para promover la mejora | `PASO_10_MEJORA_R06A.json`: criterio evaluado sobre `TEST` | **CONFIRMADO** |
| 3 | Cada rol cambia de decisión con la semilla | `30/30` unidades en los 4 roles | **CONFIRMADO** |
| 4 | Inconsistencias informe/JSON | 4 casos, ya documentados por el constructor | **CONFIRMADO** |

Evidencia adicional que refuerza el diagnóstico (no reportada por el constructor):

| Medición | Valor | Lectura |
|---|---|---|
| Correlación juez–referencia | −0,058 a +0,083 | Ruido puro: los jueces no miden la referencia |
| Combinación logística aprendida en TEST | 0,4625 / 0,3650 | **Peor que el azar** |
| Redundancia J2–J4 | 0,890 (1S) / 0,911 (1E) | Supera el umbral de redundancia 0,85 |
| `creditos` sola contra la rúbrica R07 | AUC 0,9229 | Tautología confirmada |
| Relación rúbrica–ocupación | AUC 0,2181, r = −0,049 | Relación **inversa** con el uso real |

> **El diagnóstico de R06 elaborado por el constructor es correcto y honesto.** No
> encontré exageración, ocultamiento ni conclusión favorable indebida en él. Las
> conclusiones retiradas (§1.5 del diagnóstico) están bien retiradas.

---

## 3. Hallazgos de la auditoría de R07

### A-01 · FUGA DE INFORMACIÓN TEMPORAL — **CRÍTICO**

**Descripción.** La rúbrica `RUBRICA_R07_V2.0.0` declara la dimensión
`coherencia_capacidad_inscritos` (regla `RUB-C2-002`), que consume la evidencia
`inscritos`. El adaptador `app/services/r07_adaptador.py` marca esa misma evidencia como
`tipo="POSTERIOR"` con el argumento explícito de que «no puede predecir una decisión previa
a la oferta». La rúbrica, sin embargo, la consume sin filtrar por temporalidad.

**Qué conclusión invalida.** Invalida cualquier métrica de discriminación de R07 presentada
como capacidad de anticipar una decisión de calidad **previa a la publicación**. La
referencia incorpora un hecho que no existía al momento de decidir, de modo que el AUC
mide —en parte— la reconstrucción de una observación posterior. Es la **misma clase de
defecto** que la circularidad de R06, con otro mecanismo.

**Evidencia 1 — la puntuación depende de una observación posterior:**

```powershell
cd D:\Proyectos\TesisGradosAutonomiaAgentesInteligenciaArtificial_V9\PLATAFORMA_VALIDACION_EXPERIMENTAL_TESIS
python -c "import sys; sys.path.insert(0,'.'); from engines.r07 import oraculo; from engines.r07.contratos import EvidenciaR07; ev=lambda n,v,t='PREVIA',e='POSITIVA': EvidenciaR07(evidencia_id='a.'+n,nombre=n,valor=v,tipo=t,estado=e,procedencia='AUD',constructo='C1'); b=[ev('creditos',0),ev('docentes',1),ev('capacidad',30),ev('sobrecupo',0),ev('horario',1),ev('aula',0)]; s=oraculo.construir_referencia_r07(b,unidad_id='u'); c=oraculo.construir_referencia_r07(b+[ev('inscritos',9999,'POSTERIOR','POSTERIOR')],unidad_id='u'); print('SIN:',s.valor_binario,round(s.puntuacion,4)); print('CON:',c.valor_binario,round(c.puntuacion,4))"
```

Salida:

```
SIN: 1 0.7222
CON: 1 0.65
```

**Evidencia 2 — la etiqueta se voltea en 16/144 unidades (barrido exhaustivo):**

```
>>> VOLTEO DE ETIQUETA por evidencia POSTERIOR: 16/144
```

Ejemplos del volteo (`1 → 0`):

| creditos | docentes | capacidad | sobrecupo | horario | aula | punt. sin | punt. con |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | 1 | 0 | 0 | 0 | 1 | 0,6111 | 0,5500 |
| 1 | 0 | 0 | 0 | 1 | 0 | 0,6111 | 0,5500 |
| 0 | 2 | 0 | 0 | 0 | 1 | 0,6111 | 0,5500 |

**Evidencia 3 — la prueba contrafactual oficial es ciega al defecto.** La perturbación que
usa `oraculo.verificar_invariancia_contrafactual` se llama `prediccion_de_flujo_simulada`,
un nombre que la rúbrica **nunca lee**. La prueba pasa por vacuidad:

```
 veredicto            : PASA
 referencia_invariante: True
 nombre perturbado    : prediccion_de_flujo_simulada
```

**Evidencia 4 — la defensa del discriminador está mal indexada:**

```powershell
python -c "import sys; sys.path.insert(0,'.'); import inspect, engines.r07.discriminador as D; print(inspect.getsource(D.validar_constructos))"
```

El filtro rechaza `c.constructo == "C3"` y **nunca** consulta `c.tipo`. Como `inscritos`
está etiquetada `constructo="C2"`, el filtro la admite. La garantía temporal que el
docstring promete no cubre el caso real.

**Evidencia 5 — el propio adaptador declara la prohibición que la rúbrica incumple.**
`app/services/r07_adaptador.py`, líneas 20-23:

> ``inscritos`` es evidencia **POSTERIOR** a la publicación de la oferta. No puede usarse
> como predictor de una decisión previa.

**Prueba de regresión que falla si reaparece:**
`09_AUDITORIA/evidencias/test_regresion_auditoria_r07.py`

```
2 failed, 2 passed
FAILED test_evidencia_posterior_no_altera_la_referencia[inscritos]
FAILED test_ninguna_dimension_consumida_es_posterior
```

**Resolución sugerida** (no aplicada: el auditor no corrige artefactos del constructor):
una de dos, declarada explícitamente y con justificación metodológica publicada:

1. **Retirar** `inscritos` de `coherencia_capacidad_inscritos`, o
2. **Reetiquetar** `inscritos` como `PREVIA` **con justificación verificable** de que el
   campo estaba disponible antes de la publicación. La opción 2 exige evidencia
   documental; si no existe, la 1 es la única defendible.

En ambos casos el filtro debe indexarse por `tipo == "POSTERIOR"`, no por `constructo`.

---

### A-02 · DOCUMENTACIÓN OBSOLETA CONTRADICE EL CÓDIGO — **ALTO**

**Descripción.** `00_DISENO/design.md` D4 y su tabla §5 declaran que la rúbrica v2
«incorpora el uso operativo con peso elevado (1,5)» para «corregir la relación inversa»
con la ocupación. La rúbrica implementada **hace exactamente lo contrario y es la decisión
correcta**: excluye `uso_operativo` del juicio, con `pesos_por_constructo = {'C1': 2.5,
'C2': 2.5, 'C3': 0.0}`.

**Qué conclusión invalida.** Ninguna conclusión estadística. Invalida la **trazabilidad
documental**: un lector de la tesis que lea `design.md` concluirá que la rúbrica premia la
popularidad, cuando el código la excluye deliberadamente. Es una contradicción entre
informe y artefacto — el cuarto hallazgo de R06 reapareciendo en R07.

**Evidencia:**

```
 design.md declara 'Uso operativo' con peso 1,5: True
   design.md:81: Decisión. La rúbrica v2 incorpora el uso operativo con peso elevado (1,5) y una
   design.md:218: | Uso operativo | 1,5 | `ocupacion` en banda | Peso elevado; corrige la relación inversa |
 rubrica.py incluye uso_operativo en DIMENSIONES: False
 rubrica.py asigna peso 1.5 a uso_operativo: False
```

**Observación favorable.** El módulo `rubrica.py` documenta en su encabezado que elevar el
peso del uso operativo «**está prohibido**» y explica por qué. La corrección científica es
correcta; lo que falta es **actualizar `design.md`** para que no la contradiga.

---

### A-03 · CONJUNTO CIEGO: DISEÑO CORRECTO, SIN ARTEFACTO PUBLICADO — **MEDIO (por ausencia)**

**Descripción.** El protocolo `engines/r07/protocolo.py` implementa `ActaCiego`, que lanza
`RuntimeError` si se intenta consumir la reserva dos veces. El diseño es correcto y corrige
directamente el defecto R06 de consumo de TEST.

**Lo que NO se puede verificar.** No existe todavía ningún artefacto que demuestre que el
ciego se reservó, se consumió una sola vez y con el modelo congelado. La propiedad está
**codificada pero no ejercida**: no hay acta publicada.

**Qué conclusión invalida.** Impide afirmar que R07 corrigió el defecto de consumo de TEST.
La corrección está en el código, no en la evidencia.

---

### A-04 · RÚBRICA Y ORÁCULO: CORRECTAMENTE CONSTRUIDOS — **SIN HALLAZGO**

Se declara explícitamente lo que está bien, para no fabricar hallazgos:

| Verificación | Resultado |
|---|---|
| Firma del oráculo | `['evidencias', 'version_rubrica', 'unidad_id']` — sin parámetros prohibidos. **PASA** |
| Parametrización de la rúbrica | Declarativa, con `hash_rubrica()` = `e2df5824…d60146`. **PASA** |
| Evidencia ausente | Devuelve `None` / centinela `-1.0`, nunca cero. **PASA** |
| Incertidumbre por peso no evaluable | Implementada y publicada. **PASA** |
| Exclusión de C3 del juicio | `C3 = 0.0`, con justificación metodológica escrita. **PASA** |
| Advertencia de tautología | Publicada en `declaracion_rubrica()`. **PASA** |
| Particionado | Por unidad analítica, sin duplicación. **PASA** |
| CV anidada | `validacion_cruzada_anidada` 5×3. **PASA** |
| Bootstrap | Agrupado por unidad analítica, no por fila. **PASA** |
| Permutación de etiquetas | AUC medido **fuera de muestra**; el módulo advierte explícitamente del error de medirlo en muestra. **PASA** |

> La nota metodológica de `benchmark.py` sobre por qué medir el AUC con etiquetas permutadas
> *en muestra* produce un falso positivo de fuga (~0,56) es técnicamente correcta y
> demuestra rigor poco frecuente. **Este componente está bien construido.**

---

### A-05 · INESTABILIDAD DE LA REFERENCIA BAJO LA SEMILLA (R06, contexto) — **ALTO (heredado)**

La referencia de R06 cambia su etiqueta binaria en **6 a 13 de 30 unidades** al cambiar solo
la semilla. R07 sustituye la referencia por una rúbrica determinista, lo que **elimina esta
fuente de inestabilidad por diseño**. No puede verificarse hasta que exista el artefacto
que lo demuestre.

---

## 4. Veredicto

### ¿Bloquea la promoción de alguna iteración de R07?

**SÍ, con alcance acotado.**

| Pregunta | Respuesta |
|---|---|
| ¿Bloquea la promoción de **toda** R07? | **NO.** El diagnóstico es correcto, la arquitectura es sólida y la rúbrica corrige la causa raíz de R06. |
| ¿Bloquea la promoción de una iteración que publique AUC contra esta rúbrica como validación de calidad previa? | **SÍ.** El hallazgo A-01 lo impide. |

**Razón.** Mientras `coherencia_capacidad_inscritos` consuma `inscritos` marcada como
`POSTERIOR`, la referencia de R07 **no es una etiqueta previa a la publicación**. Cualquier
AUC calculado contra ella mezcla dos cosas: la capacidad de reproducir un criterio
determinista (ya reconocida como tautológica) **y** la capacidad de reconstruir una
observación posterior (fuga). Presentar esa cifra como rendimiento del algoritmo repetiría
el error metodológico de R06 con una apariencia nueva y más sofisticada.

### Condición mínima para levantar el bloqueo

1. Resolver A-01 quitando `inscritos` de la rúbrica **o** justificando documentalmente su
   temporalidad como `PREVIA`.
2. Reindexar el filtro de `discriminador.validar_constructos` por `tipo`, no por
   `constructo`.
3. Hacer que `verificar_invariancia_contrafactual` perturbe **todas** las evidencias que la
   rúbrica declara en `evidencias_requeridas`, no un nombre fijo.
4. Publicar el acta de consumo del conjunto ciego (A-03).
5. Actualizar `design.md` D4 para que no contradiga `rubrica.py` (A-02).

Ninguna de estas correcciones exige rehacer el experimento.

---

## 5. Artefactos de R07 PENDIENTES de auditar

Estado verificado en disco: **todas las carpetas de artefactos están vacías (0 archivos).**

| Carpeta | Estado | Qué falta |
|---|---|---|
| `01_ORACULO` | **PENDIENTE** | Rúbrica congelada con hash, declaración del oráculo |
| `02_ALGORITMO` | **PENDIENTE** | Discriminador, jueces, estrategias E1–E4 |
| `03_DATASETS` | **PENDIENTE** | Dataset derivado con linaje y hash, particiones |
| `04_RESULTADOS` | **PENDIENTE** | Métricas, PAV, CORP, bootstrap, curva de referencia |
| `05_ITERACIONES` | **PENDIENTE** | Iteraciones con hipótesis y condición de rechazo |
| `06_GRAFICAS` | **PENDIENTE** | Figuras |
| `07_EXPORTACIONES` | **PENDIENTE** | Excel de trazabilidad |
| `08_INFORMES` | **PENDIENTE** | Informes ejecutivo y científico |
| `10_PRESENTACION` | **PENDIENTE** | Diapositivas |

**Lo que SÍ se auditó** (código ya presente en disco, no artefactos publicados):

| Ruta | Estado |
|---|---|
| `engines/r07/{oraculo,rubrica,discriminador,protocolo,benchmark,jueces_r07,evaluacion,contratos,gobernanza,simulacion_r07}.py` | Auditado (A-01, A-02, A-04) |
| `app/services/r07_{adaptador,dataset}.py` | Auditado (A-01) |
| `00_DISENO/*` (7 documentos) | Auditado (A-02) |
| `scripts/auditoria_r07_*.py`, `verificacion_honestidad_r07.py` | Ejecutados y verificados |
| `tests/r07/` | **NO EXISTE** — la suite de pruebas de R07 aún no se creó |

> **Nota de cobertura.** La ausencia de `tests/r07/` significa que ninguna de las garantías
> que R07 declara (firma limpia, invariancia contrafactual, filtro de constructo) está
> cubierta por pruebas del constructor. La prueba de regresión de este informe es, por
> ahora, la única cobertura de la disciplina temporal en R07.

---

## 6. Verificaciones de integridad

**Fuentes sin alterar** — hashes idénticos a los declarados:

```powershell
Get-FileHash -LiteralPath "10_RefeConten\data 25-26\data 26\Oferta academica por 2026-1S.xlsx" -Algorithm SHA256
Get-FileHash -LiteralPath "10_RefeConten\data 25-26\data 26\Oferta academica por 2026-1E.xlsx" -Algorithm SHA256
```

```
2026-1S.xlsx -> 47d76e679735f7e3c2e0b7470a3ea5e1eb4a4b61600ed8490800f6268846e1b0  ✔ coincide
2026-1E.xlsx -> 3902be7614b63357ad7192cd8546ed890a22f85e1e90aa817f5f3becc9701b43  ✔ coincide
```

**R01–R06 intactas** — `git status --short` no muestra modificaciones en rondas históricas:

```
 M PLATAFORMA_VALIDACION_EXPERIMENTAL_TESIS/artifacts/evolucion/LECCIONES_ACUMULADAS.json
?? BATCH3_1_ACTUALIZACION_V2/SPRINT_04_R07_DISCRIMINACION_AVANZADA/
?? PLATAFORMA_VALIDACION_EXPERIMENTAL_TESIS/scripts/auditoria_r07_*.py
?? PLATAFORMA_VALIDACION_EXPERIMENTAL_TESIS/scripts/verificacion_honestidad_r07.py
?? openspec/changes/sprint-04-r07-discriminacion-avanzada/
```

El único archivo modificado es `LECCIONES_ACUMULADAS.json`, artefacto del motor de skills
**no** perteneciente a una ronda experimental cerrada. **Ninguna ronda R01–R06 fue
alterada.** ✔

---

## 7. Trazabilidad de esta auditoría

| Hallazgo | Script o comando |
|---|---|
| Línea base R06 | `scripts/auditoria_r07_{diagnostico_r06,aleatoriedad,senaL_origen}.py`, `scripts/verificacion_honestidad_r07.py` |
| A-01 fuga temporal | `09_AUDITORIA/evidencias/AUDITORIA_R07_EVIDENCIA.py` (§A-03) |
| A-01 prueba de regresión | `09_AUDITORIA/evidencias/test_regresion_auditoria_r07.py` |
| A-02 discrepancia documental | `AUDITORIA_R07_EVIDENCIA.py` (§A-05) |
| A-04 componentes correctos | `AUDITORIA_R07_EVIDENCIA.py` (§A-01, §A-04, §A-06) |
| Integridad de fuentes | `Get-FileHash -Algorithm SHA256` |
| R01–R06 intactas | `git status --short` |

**Archivos de esta auditoría (zona exclusiva `09_AUDITORIA/`):**

- `INFORME_AUDITORIA_ADVERSARIAL_R07.md` — este informe
- `evidencias/AUDITORIA_R07_EVIDENCIA.py` — evidencia reproducible
- `evidencias/test_regresion_auditoria_r07.py` — prueba de regresión

---

## 8. Conclusión

R07 es un **salto metodológico real** respecto de R06. El diagnóstico de la causa raíz es
correcto, verificado de forma independiente, y la decisión de excluir el uso operativo del
juicio de calidad es científicamente sólida y contracorriente: habría sido más fácil subir
el peso de la ocupación para obtener un AUC presentable, y el constructor se negó
explícitamente a hacerlo documentando por qué.

Sobre esa base correcta, la implementación contiene **una fuga temporal crítica** que
reproduce la lógica del defecto de R06 por otra vía, y **una contradicción documental** que
haría que la tesis describa mal su propia rúbrica.

Ninguno de los dos defectos invalida el diseño. Ambos son corregibles sin reejecutar el
experimento. Pero mientras A-01 esté abierto, **ninguna cifra de discriminación de R07
puede publicarse como validación de una decisión previa a la publicación.**

Estado: `R07_AUDITADO_CON_HALLAZGOS_BLOQUEANTES`
