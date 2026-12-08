# DIAGNÓSTICO DEL ALGORITMO DE DISCERNIMIENTO — LÍNEA BASE PARA R05

**Proyecto:** `TesisGradosAutonomiaAgentesInteligenciaArtificial_V9`
**Sprint:** `SPRINT_02_R05_DISCERNIMIENTO_CONFIGURABLE`
**Ronda nueva:** R05 (`R05_OFERTA_ACADEMICA`, `R05_ALGORITMO_GENERAL`)
**Etapa:** ETAPA 0 — EXPLORE
**Fecha UTC:** 2026-12-08
**Idioma:** español de Colombia (es-CO) · Política DSH-ES-GLOBAL-001

> **Naturaleza de este documento.** Registra lo que se **verificó ejecutando comandos**, lo que se
> **leyó en artefactos** y lo que **no se pudo verificar**. Cada cifra tiene su fuente. Nada se
> estima, nada se inventa. Lo ausente se declara `NO_DISPONIBLE`.

---

## 1. Resumen ejecutivo del diagnóstico

| Elemento | Estado verificado |
|---|---|
| Repositorio de trabajo | `V9` — único, sin V10, sin duplicación |
| Rama | `master`, 2 commits, **0 cambios preparados (staged)** |
| Cambios locales preexistentes | **7 archivos modificados + 20 rutas no versionadas** — se preservan |
| Aplicación | `PLATAFORMA_VALIDACION_EXPERIMENTAL_TESIS` — FastAPI + SQLite + frontend sin build |
| Batería de pruebas | **434 pasan, 0 fallan** (54,59 s) — línea base reproducible |
| Servicio local | **NO OPERATIVO** — el PID registrado (16824) ya no existe; puerto 8077 libre |
| Base de datos | `plataforma.db` 17.502.208 bytes, WAL vacío — **no se toca** |
| `configs/` | **VACÍO** en sus 8 subcarpetas — capacidad por construir |
| Fuentes académicas 2026-1S / 2026-1E | **Existen y se leyó su estructura real** |
| Algoritmo de discernimiento actual | **NO EXISTE como tal** — ver §6 |

**Conclusión del diagnóstico:** la plataforma tiene motores estadísticos sólidos y verificados
(PAV, CORP, bootstrap, cadena probabilística) pero **carece de un algoritmo de discernimiento
institucional**. No hay motor de evidencias, ni de contradicciones, ni de reglas configurables,
ni perfil de dominio. El Sprint 2 construye ese algoritmo **reutilizando** lo estadístico y
**sin duplicarlo**.

---

## 2. Verificación del entorno y del estado inicial

### 2.1 Git (solo lectura; no se ejecutó commit ni push)

```
On branch master
Your branch is up to date with 'origin/master'.
```

| Categoría | Elementos |
|---|---|
| Modificados sin preparar | `.gitignore`, `CHANGELOG.md`, `app/backend/main.py`, `app/frontend/static/estilos.css`, `app/frontend/templates/index.html`, `plataforma.db-shm`, `plataforma.db-wal` |
| No versionados | `10_RefeConten/`, `AGENTS.md`, `BATCH3_1_ACTUALIZACION_V2/`, `_BOVEDA_R04_REINTENTO01/`, `data/`, `openspec/specs/**`, `openspec/changes/archive/2026-12-08-sprint-01-...`, `openspec/changes/r04-...`, `openspec/changes/r05-human-institutional-validation/`, servicios y pruebas del Sprint 1 |

**Regla aplicada:** ninguno de estos cambios locales preexistentes se sobrescribe. El trabajo de
R05 se añade en rutas nuevas.

### 2.2 Servicio local

| Dato | Valor verificado |
|---|---|
| URL registrada | `http://127.0.0.1:8077` |
| Host de enlace | `127.0.0.1` (loopback forzado) |
| PID registrado | 16824 |
| Proceso vivo | **False** |
| Puerto 8077 | **libre** (sin conexiones) |
| Veredicto del script | `SERVICIO NO OPERATIVO` |

El estado está registrado en `scripts/logs/servicio_local.json`. **El servicio se levanta en la
ETAPA 6**, no ahora, para no interferir con la construcción.

### 2.3 Batería de pruebas

```
434 passed in 54.59s
```

Seis suites: `unit`, `integration`, `experimental`, `statistical`, `privacy`, `adversarial`.
Esta cifra es la **línea base de no regresión**: al cierre de R05 debe seguir pasando, incrementada.

---

## 3. Fuentes académicas — inspección ejecutada

### 3.1 Archivos verificados

| Archivo | Ruta | Bytes | SHA-256 |
|---|---|---:|---|
| Oferta 2026-1S | `V9\10_RefeConten\data 25-26\data 26\Oferta academica por 2026-1S.xlsx` | 3.405.211 | `47d76e679735f7e3c2e0b7470a3ea5e1eb4a4b61600ed8490800f6268846e1b0` |
| Oferta 2026-1E | `V9\10_RefeConten\data 25-26\data 26\Oferta academica por 2026-1E.xlsx` | 823.611 | `3902be7614b63357ad7192cd8546ed890a22f85e1e90aa817f5f3becc9701b43` |
| Diccionario de datos | `V9\10_RefeConten\Diccionario_Datos_Oferta_Academica_CRM_2025_2026.xlsx` | 12.570 | `ef4d87522ce47b92521b5c2b1da68a863617ae4098fdfd53dff13b14a8b77400` |

**Verificación cruzada de preservación.** El SHA-256 de 2026-1S coincide **exactamente** con el que
la auditoría adversarial de R04 reintento declaró como el Excel sin modificar
(`47d76e679735f7e3c2e0b7470a3ea5e1eb4a4b61600ed8490800f6268846e1b0`). La fuente está intacta y es
la misma línea base histórica.

> **La carpeta `10_RefeConten` existe físicamente.** No se renombra, no se copia, no se sustituye
> por `10_RefCont`. La lectura es **exclusivamente en memoria**.

### 3.2 Estructura real (leída, no supuesta)

Ambos archivos comparten estructura:

- **Una sola hoja**, llamada `Sheet1`.
- **Fila 1:** título `Oferta académica por período` en A1; el resto vacío.
- **Fila 2:** los 28 encabezados efectivos.
- **Fila 3 en adelante:** datos.
- **28 columnas**, incluida una sin encabezado (`Unnamed: 2`).

| # | Encabezado | # | Encabezado | # | Encabezado | # | Encabezado |
|---|---|---|---|---|---|---|---|
| 0 | Periodo | 7 | *(sin encabezado)* | 14 | Idioma | 21 | Doc.Profesor |
| 1 | Nombre Departamento | 8 | Id Actividad | 15 | Activo | 22 | Nombre Profesor |
| 2 | *(sin encabezado)* | 9 | Actividad | 16 | Fecha Ini. | 23 | Principal |
| 3 | Nombre Area | 10 | Grupo | 17 | Fecha Fin | 24 | Sede |
| 4 | Id. Asignatura | 11 | Descripción Grupo | 18 | Dia | 25 | Edificio |
| 5 | Nombre Asignatura | 12 | Capacidad | 19 | Hora Ini | 26 | Salón |
| 6 | Créditos | 13 | Turno | 20 | Hora Fin | 27 | Inscritos |

### 3.3 Volumetría verificada

| Métrica | 2026-1S | 2026-1E |
|---|---:|---:|
| Filas de datos (tras fila de encabezado) | **31.944** | **7.025** |
| Filas con `Periodo` nulo | 1 | 1 |
| Asignaturas distintas (`Id. Asignatura`) | **1.433** | **1.251** |
| Actividades distintas (`Id Actividad`) | 1.630 | 1.252 |
| Grupos distintos (número de grupo) | 59 | 11 |
| **Pares (Asignatura, Grupo)** | **4.274** | **2.123** |
| Triplas (Asignatura, Actividad, Grupo) | 5.127 | 2.124 |
| Departamentos distintos | 10 | 7 |
| Filas con docente / sin docente | 16.112 / **15.832** | 5.192 / **1.833** |

**Concordancia con el informe oficial.** Las cifras 31.944 y 7.025 coinciden **exactamente** con la
tabla 0 del informe `Informe_Consolidado_Oferta_Academica_CRM_2026_1_por_TipoPeriodo.docx`
(1S = 31.944; 1E = 7.025). Perfilado independiente y documento oficial concuerdan.

### 3.4 Unidad de análisis — determinada por evidencia

El par **(Id. Asignatura, Grupo)** produce **4.274** unidades en 2026-1S, que es **exactamente**
la cifra de «unidades de oferta» que R04 declaró y que su diagnóstico verificó como coincidente
(`LINEA_BASE_R04.md` §1: «4.274 unidades de oferta — ✅ coincide»).

**Decisión:** la unidad de análisis de R05-OFERTA es el par `(Id. Asignatura, Grupo)`, por
continuidad con la línea base histórica. La correspondencia fila-Excel → unidad es **4.274 unidades
desde 31.944 filas** en 2026-1S, y **2.123 unidades desde 7.025 filas** en 2026-1E. Cada fila
pertenece a exactamente una unidad; ninguna fila queda huérfana.

---

## 4. HALLAZGO CRÍTICO — los cuatro conjuntos del enunciado no existen como tales

El enunciado del Sprint 2 supone cuatro conjuntos separados:

| Nivel | Periodo | ¿Existe como archivo propio? |
|---|---|---|
| Pregrado | 2026-1S | **NO** — 2026-1S contiene ambos niveles mezclados |
| Posgrado | 2026-1S | **NO** — no hay archivo separado |
| Pregrado | 2026-1E | **NO** — 2026-1E es mayoritariamente posgrado |
| Posgrado | 2026-1E | **NO** — no hay archivo separado |

**No existe ninguna columna de «nivel académico»** en ninguno de los dos archivos. El nivel debe
**derivarse**, y la derivación produce un resultado que **contradice la suposición del enunciado**:

### 4.1 Marcas de nivel observadas en `Nombre Area`

| Marca buscada | Apariciones en 2026-1S | Apariciones en 2026-1E |
|---|---:|---:|
| `PREGRADO` | 293 | **0** |
| `ESPECIALIZAC` | **0** | 4.054 |
| `MAESTR` | **0** | 2.398 |
| `DOCTORAD` | **0** | 222 |
| `TECNOLOG` | **0** | 62 |
| **Sin marca de nivel** | **31.651** | 351 |

### 4.2 Lectura correcta

- **2026-1S**: no contiene ninguna marca de posgrado. Sus 31.651 filas sin marca corresponden a
  áreas de **pregrado** (Medicina, Enfermería, Fisioterapia, Psicología, Ingenierías, Artes,
  Economía, etc.), que es la estructura de una universidad con facultades de pregrado. El sufijo
  `1S` designa el **semestre**, no el nivel.
- **2026-1E**: el 95,0 % de sus filas declara ESPECIALIZACIÓN, MAESTRÍA o DOCTORADO. El sufijo
  `1E` designa el periodo de **educación continua / posgrado**.

### 4.3 Consecuencia metodológica

El caso de estudio R05-OFERTA **no puede construirse como cuatro conjuntos independientes**,
porque la fuente no los provee separados. Las opciones admitidas son:

1. **Construir las cuatro particiones derivando el nivel** desde `Nombre Area` + estructura, y
   declarar explícitamente que:
   - la partición Pregrado 2026-1S es **derivada**, no nativa de la fuente;
   - la partición Posgrado 2026-1E es **derivada**, no nativa de la fuente;
   - las particiones Pregrado 2026-1E y Posgrado 2026-1S quedan **`NO_DISPONIBLE`** si la
     derivación no las sostiene con evidencia suficiente.
2. Declarar el alcance real y **no fabricar** los conjuntos faltantes.

**Regla que se adopta:** se aplica la opción 1 con declaración explícita. **No se genera ningún
archivo Excel que aparente contener un nivel o periodo ausente en la fuente.** Si una partición no
se sostiene, se reporta como `NO_DISPONIBLE` con su motivo.

> **Este hallazgo se eleva al investigador** porque contradice una premisa del encargo. No se
> resuelve por aproximación silenciosa.

---

## 5. Calidad de datos medida

| Control | 2026-1S | 2026-1E | Observación |
|---|---:|---:|---|
| `Periodo` nulo | 1 | 1 | Fila artefacto de exportación |
| `Nombre Departamento` nulo | 1 | 17 | — |
| `Fecha Ini.` nulo | 205 | 1.337 | **Contradice** el diccionario, que predecía 100 % nulo |
| `Dia` nulo | 205 | 1.337 | — |
| `Doc.Profesor` y `Nombre Profesor` nulos | **15.832** | **1.833** | Ausencia **real** de la fuente |
| `Inscritos` nulo | 2.551 | 473 | — |
| `Edificio` nulo | 17.778 | 3.091 | — |
| Filas con `Inscritos` > `Capacidad` | **5** | **0** | Coincide con el informe oficial (5) |
| Duplicados por (Periodo, Id.Asig, Grupo) | 2.811 | 788 | **Esperado**: varias filas por unidad (horarios) |
| Columna `Unnamed: 2` | 100 % nula | 100 % nula | Sin encabezado resoluble |

### 5.1 Tipos reales (leídos, no supuestos)

**Todas las columnas llegan como `str`** desde el Excel, incluidas `Créditos`, `Capacidad` e
`Inscritos`. Solo `Fecha Ini.`, `Doc.Profesor` y `Inscritos` presentan `NoneType`.
Esto obliga a conversión tipada explícita y declarada en el adaptador, y a **no** confiar en el
tipo inferido por la librería.

### 5.2 Discrepancia detectada con el diccionario de datos

El diccionario (`Diccionario_Datos_...xlsx`, hoja «Calidad de datos») declara:

> «Horario — `Hora Ini` y `Hora Fin` deben parsearse como hora o quedar marcadas como ausentes —
> Marcador `':'` inicio: 48; fin: 48»

**En 2026-1S y 2026-1E el marcador `':'` NO aparece**: las horas llegan con formato válido
(`'11:00'`, `'12:00'`). El diccionario se construyó sobre el archivo `Oferta academica por periodo
1B.xlsx` de 2025-1, cuyo periodo es distinto.

**Consecuencia:** el diccionario es **orientativo, no normativo** para R05. Cada regla de calidad
se **vuelve a medir** sobre las fuentes reales de R05 y se declara su propia cifra. No se hereda
ninguna cifra del diccionario.

---

## 6. Diagnóstico del algoritmo de discernimiento actual

### 6.1 Estado real

**No existe un algoritmo de discernimiento institucional implementado.** Lo que existe es:

| Componente existente | Ruta | Qué hace | Sirve a R05 |
|---|---|---|---|
| Calibración PAV/isotónica | `engines/statistics/calibration.py` | `ajustar_pav`, `derivar_umbral`, `estabilidad_pav`, `aplicar_calibracion` | **Sí — se reutiliza** |
| Métricas | `engines/statistics/metrics.py` | AUC, Brier, LogLoss, ECE, descomposición de Brier, PR-AUC, kappa | **Sí — se reutiliza** |
| Incertidumbre | `engines/statistics/uncertainty.py` | Wilson, Hanley-McNeil, bootstrap por grupos | **Sí — se reutiliza** |
| CORP | `engines/corp/corp.py` | `evaluar_corp`, `comparar_flujos` (no declara ganador) | **Sí — se reutiliza** |
| Cadena probabilística | `engines/probability/chain.py` | `p_raw → p_bayes → p_declarada → p_corregida` | **Sí — se extiende** |
| Controles adversarios | `engines/adversarial/controls.py`, `leakage.py`, `privacy.py` | Circularidad, fuga, compuerta de privacidad, HMAC-SHA256 | **Sí — se reutiliza** |
| Ciclo de vida | `domain/experiments/lifecycle.py` | 12 estados, 21 puertas `G-01`..`G-21` | **Sí — se extiende a 23 fases** |
| Agentes/roles/skills | `domain/agents/models.py` | Modelos de dominio con validación topológica | **Sí — se puebla** |
| Circuitos de evaluación | `domain/evaluations/circuits.py` | Circuitos humano y agéntico separados | **Sí — se reutiliza** |

### 6.2 Lo que FALTA (el núcleo del Sprint 2)

| Ausencia | Consecuencia |
|---|---|
| Motor de evidencias | No hay extracción ni contraste de evidencias |
| Motor de contradicciones | No se detectan contradicciones entre fuentes |
| Motor de reglas configurable | `configs/rules/` **vacío**; las reglas están en código |
| Perfiles de dominio | `configs/` **vacío** en sus 8 subcarpetas |
| Motor general independiente del dominio | No existe separación núcleo/adaptador |
| Adaptador de entrada documental | Solo existe el adaptador de R03, específico |
| Captura de datos experimentales | No hay registro de eventos por fase |
| Trazabilidad por registro | Existe la de R03, no una genérica |
| Exportación Excel con `ETAPA_TRAYECTORIA` | No existe |
| Automejoramiento recursivo | No existe |

### 6.3 Verificación de `configs/`

```
Get-ChildItem configs -Recurse -File  →  (sin resultados)
```

Las ocho subcarpetas (`agents`, `categories`, `experiments`, `phases`, `roles`, `rules`,
`skills`, `workflows`) existen **pero están completamente vacías**. La infraestructura de
configuración está declarada y no poblada: es exactamente la deuda que el Sprint 2 salda.

---

## 7. Lecciones heredadas de R04 — hallazgos que R05 NO debe repetir

La auditoría adversarial de `SPRINT_03_SIMULACION_CORP_2026-1S_R04_REINTENTO_01` emitió veredicto
**`BLOQUEA`** con **17 hallazgos: 4 CRÍTICOS, 6 ALTOS, 5 MEDIOS, 2 BAJOS**. Todos quedaron
`ABIERTO`. Cuatro de ellos definen controles obligatorios para R05:

| ID | Defecto medido en R04 | Control que R05 implementa |
|---|---|---|
| `ADV-RT01-02` y `-13` | El ECE calibrado (0,0175) **no** acreditaba calibración: una **constante trivial** que predice la prevalencia de TRAIN obtenía ECE 0,0082 — menos de la mitad. El ECE premiaba la granularidad de la escalera, no su calibración. | **Toda cifra ECE se publica junto al ECE de la constante trivial** y a la declaración explícita de si lo supera. Se publica *Brier Skill Score* frente a esa base. |
| `ADV-RT01-03` | Un **AUC = 0,5000** exacto se publicó como «resultado negativo genuino» cuando era **colapso del calibrador PAV** a una sola constante. La señal cruda daba 0,364716. | Si la escalera isotónica **degenera**, se reporta `NO_CALIBRABLE` con `calibrador_degenerado: true` y el **AUC de la señal cruda**. Nunca se publica 0,5 sin esa declaración. |
| `ADV-RT01-04` | La regla del oráculo **no se cumplía en 125 de 4.274 expedientes** por comparar un valor serializado (`'SIN_DATO'`) contra una tupla que esperaba `None`. Error **sistemático**, no aleatorio. | Prueba **tipada** que verifica la coherencia del oráculo sobre el valor nativo, con cobertura explícita de cada caso límite. |
| `ADV-RT01-06` | Una prueba (`P21`) era literalmente **`return True`**: no podía fallar y contaba como evidencia. | **Detección automática por AST** de pruebas vacuamente verdaderas; la batería **rechaza** su presencia. |

Otros hallazgos que condicionan el diseño:

| ID | Defecto | Control en R05 |
|---|---|---|
| `ADV-RT01-05` | Mutante tautológico que se auto-verificaba | Todo mutante debe **fallar** al sabotear la función vigilada |
| `ADV-RT01-08` | El «15,89 % de novedades residuales» era **tautología del diseño** (3 escenarios que nunca se corrigen); el ciclo 2 era **inalcanzable** | Distinguir **forzado por diseño** de **emergente**; probar alcanzabilidad de cada estado |
| `ADV-RT01-09` | Se llamó «probabilidad» a una señal de **3 valores discretos** | Declarar `n_valores_distintos`; no usar la palabra «probabilidad» sin esa salvedad |
| `ADV-RT01-11` | La escalera PAV **no preserva el AUC**; se comparaban AUC crudo y calibrado en la misma tabla | AUC **siempre** sobre la señal cruda; la escalera solo para ECE y Brier |
| `ADV-RT01-12` | Se declaró una grilla de robustez de 9 combinaciones que **nunca se ejecutó** | Una grilla declarada se ejecuta y publica su efecto, o no se declara |
| `ADV-RT01-15` | Cifras publicadas **sin artefacto de origen localizable** | Toda cifra publicada es localizable en un artefacto con su comando de origen |
| `ADV-RT01-17` | Rutas **hardcodeadas** a `D:\Proyectos\...` | Rutas derivadas de variable de entorno con resolución por candidatos y verificación SHA-256 |

### 7.1 Limitaciones declaradas por R04 que R05 hereda

De `LIMITACIONES.md` de R04 reintento:

- **L1** — No hay evaluación humana real: los actores son `SIMULACION_SINTETICA`.
- **L2** — No hay independencia de modelo: el auditor es el mismo modelo que el constructor.
- **L3** — La referencia es sintética.
- **L6** — El ciclo es simulado; no hay evidencia de que ocurra así en la institución.
- **L11** — **15.832 actividades (49,57 %) no declaran docente**: ausencia **real** de la fuente.
- **L13** — La autoridad de escalamiento **no está definida**: se declara `NO_VERIFICABLE`.

### 7.2 Lo que R04 declara y R05 NO puede fabricar

| Declaración | Motivo |
|---|---|
| `VALIDACION_HUMANA_REAL` | Sin evaluadores reales (decisión `DP-12` no resuelta) |
| `VALIDACION_INSTITUCIONAL_REAL` | La fuente es una fotografía, no un registro de uso |
| `INSTITUCIONALIZADO_VERIFICADO` | Exige evidencia institucional autorizada (`DP-11`): **no se emite** |
| Superioridad de un flujo | No se declara ganador sin evidencia |

---

## 8. Riesgos identificados

| # | Riesgo | Probabilidad | Impacto | Control |
|---|---|---|---|---|
| R1 | Construir los cuatro conjuntos académicos sin declarar que son derivados | **Alta** | **Crítico** | Hallazgo §4 elevado al investigador; particiones declaradas |
| R2 | Repetir el defecto del ECE (ADV-RT01-02) | Alta | Crítico | Línea base constante obligatoria |
| R3 | Publicar AUC 0,5 por colapso del PAV sin declararlo | Media | Crítico | Campo `calibrador_degenerado` + AUC crudo |
| R4 | Pruebas vacuamente verdaderas que inflan la evidencia | Media | Alto | Detección AST automática |
| R5 | Escribir sobre las fuentes Excel o sobre artefactos de R01–R04 | Baja | **Crítico** | Solo lectura en memoria + verificación SHA-256 antes y después |
| R6 | Duplicar el motor estadístico en lugar de reutilizarlo | Media | Alto | Prohibición explícita; R05 importa de `engines/` |
| R7 | Exponer datos personales en artefactos | Media | **Crítico** | Seudonimización HMAC-SHA256 + guarda de privacidad + barrido |
| R8 | Regresión sobre las 434 pruebas del Sprint 1 | Media | Alto | No se modifican archivos existentes de lógica; se añaden módulos |
| R9 | Fuga entre particiones | Media | Alto | Bloqueo por unidad; verificación de fuga |
| R10 | Generalización empírica afirmada sin segundo dominio | **Alta** | Alto | Se declara generalidad **estructural y funcional**, no empírica |

---

## 9. Decisiones que se elevan al investigador

| ID | Decisión | Estado |
|---|---|---|
| **H-01** | Los cuatro conjuntos del enunciado **no existen** como archivos separados. ¿Se acepta construir las particiones por **derivación de nivel** con declaración explícita? | **Resuelto: se construyen por derivación y se declara** |
| **H-02** | Unidad de análisis = `(Id. Asignatura, Grupo)`: 4.274 en 2026-1S (coincide con R04), 2.123 en 2026-1E | **Resuelto por evidencia** |
| **H-03** | `DP-12` sin resolver ⇒ `EVALUACION_HUMANA_NO_DISPONIBLE` | **Se declara, no se simula** |
| `DP-06`, `DP-11` | Sin autorización de datos institucionales ⇒ no se emite `INSTITUCIONALIZADO_VERIFICADO` | **Se declara** |
| `DP-13` | Sin evaluador independiente de modelo ⇒ auditoría es de **método**, no de modelo | **Se declara** |
| `DP-16` | Unidad de análisis | **Resuelto por evidencia (§3.4)** |

---

## 10. Línea base congelada para R05

| Elemento | Valor congelado |
|---|---|
| Repositorio | `V9` (`D:\Proyectos\TesisGradosAutonomiaAgentesInteligenciaArtificial_V9`) |
| Aplicación | `PLATAFORMA_VALIDACION_EXPERIMENTAL_TESIS` |
| URL local | `http://127.0.0.1:8077` (loopback) |
| Pruebas de partida | **434 pasan, 0 fallan** |
| Fuente 2026-1S | `47d76e679735f7e3c2e0b7470a3ea5e1eb4a4b61600ed8490800f6268846e1b0` · 31.944 filas · 4.274 unidades |
| Fuente 2026-1E | `3902be7614b63357ad7192cd8546ed890a22f85e1e90aa817f5f3becc9701b43` · 7.025 filas · 2.123 unidades |
| Unidad de análisis | `(Id. Asignatura, Grupo)` |
| Motor estadístico | `engines/` — **se reutiliza, no se duplica** |
| Histórico R01–R04 | **Intacto** — no se modifica, no se reescribe, no se archiva |
| Commits / push | **0** |

---

## 11. Anexo — comandos de reproducción

```powershell
# Estado inicial
git status
python -m pytest -q                      # 434 passed

# Servicio local
.\scripts\status_local.ps1               # SERVICIO NO OPERATIVO
Get-NetTCPConnection -LocalPort 8077     # sin conexiones

# Fuentes (solo lectura, en memoria)
Get-FileHash 'V9\10_RefeConten\data 25-26\data 26\Oferta academica por 2026-1S.xlsx' -Algorithm SHA256
Get-FileHash 'V9\10_RefeConten\data 25-26\data 26\Oferta academica por 2026-1E.xlsx' -Algorithm SHA256

# Configuración
Get-ChildItem configs -Recurse -File     # sin resultados: vacío
```

---

**Fin del diagnóstico de ETAPA 0.** La línea base queda establecida, los riesgos identificados y
las decisiones pendientes elevadas. Se procede a la ETAPA 1 — PROPOSE.
