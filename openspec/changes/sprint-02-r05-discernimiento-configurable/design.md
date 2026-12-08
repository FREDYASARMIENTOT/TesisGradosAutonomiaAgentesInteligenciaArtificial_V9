# Design — sprint-02-r05-discernimiento-configurable

## Context

Ver `proposal.md` para la motivación. Este documento fija **cómo** se construye.

Restricciones verificadas en ETAPA 0 que condicionan el diseño:

1. **`configs/` está vacío en sus 8 subcarpetas**, pero la configuración de roles, skills, agentes,
   subagentes, workflows, fases y reglas **ya existe como tabla ORM con columna JSON**
   (`rol.configuracion`, `skill.configuracion`, `workflow.configuracion`, `regla.condicion`/`accion`,
   `fase.insumos`/`salidas`). El mecanismo vigente es **API + base de datos**, no archivos.
2. **Cuatro tablas son append-only con disparadores que lanzan `ABORT`**: `prediccion`,
   `evaluacion`, `adjudicacion`, `evento_auditoria`. Una tabla append-only **no admite `UPDATE`**.
3. **`ejecutar_flujo_experimento` no consulta `WorkflowORM`, `FaseORM` ni `ReglaORM`.** No existe
   evaluador de reglas: `crear_regla` persiste y calcula hash, pero **nada evalúa `condicion`**.
4. **`CircuitoAgentico` existe y no se usa** en la ruta de ejecución real, que va por
   `engines/orchestration/executor.py` con modalidades fijas.
5. **La identidad del experimento R03 exige 6 condiciones simultáneas** y está cubierta por 84
   pruebas. Relajarla puede reintroducir el defecto `AUD-01` (mostrar cifras de una ronda bajo el
   rótulo de otra).
6. `openpyxl` **ya está declarado** en `requirements.txt` y no se importa en ningún módulo.
   `artifacts/exports/` existe y está vacío.
7. `create_all` **no altera tablas existentes**: una columna nueva en tabla existente exige
   registrarla en `COLUMNAS_AGREGADAS` de `migraciones.py`.

## Goals / Non-Goals

**Goals:**

- Un **núcleo de discernimiento** ejecutable sin el perfil académico, con la dependencia del dominio
  **verificada por prueba automatizada**, no por inspección manual.
- Que las **cuatro lecciones críticas de R04** se conviertan en puertas que **fallen** si el defecto
  reaparece, cada una con su control positivo.
- Un **registro de eventos experimental** que permita reconstruir qué hizo cada agente, con
  inmutabilidad real apoyada en el mecanismo append-only ya existente y probado.
- Que la **exportación Excel** sea verificable contra la fuente por hash y contra el registro de
  eventos por etapa, sin tocar el original.
- Extender el portal **sin romper** las 434 pruebas del Sprint 1.

**Non-Goals:**

- No se rediseña el producto ni se sustituye el marco visual del Sprint 1.
- No se duplica el motor estadístico, CORP ni de calibración: se **importan**.
- No se declara validación humana ni institucional: no existen autorizaciones (`DP-11`, `DP-12`).
- No se generaliza empíricamente entre dominios: no hay segundo dominio real autorizado.
- No se convierten `configs/` en una segunda fuente de verdad frente a la base de datos.

## Decisions

### D-R05-01 — `configs/` como semillas importables, no como fuente paralela de configuración

**Decisión.** `configs/**` se puebla con **documentos de configuración versionados en JSON** que se
**importan** a la base de datos mediante un cargador idempotente. La base de datos sigue siendo la
fuente de verdad en tiempo de ejecución; `configs/` es el origen reproducible y diffeable.

**Motivo.** Resolver la deuda `D-09` sin crear dos verdades. Un archivo permite revisar un cambio de
regla en un diff; la tabla permite consultarla y referenciarla por hash desde una ejecución.

**Alternativas consideradas.**
- *Solo base de datos*: rechazada — la configuración no sería reproducible desde el repositorio y el
  requisito de versionado con hash quedaría solo en la base.
- *Solo archivos*: rechazada — obligaría a reescribir la capa ORM y las rutas de API ya probadas, con
  alto riesgo de regresión sobre las 434 pruebas.

### D-R05-02 — El núcleo de discernimiento vive en `engines/discernment/` y no importa `domain` ni `app`

**Decisión.** El núcleo se ubica en `engines/discernment/` y respeta la regla de dependencia
existente (`engines` no importa `domain` ni `app`). Los contratos que necesita se declaran en
`engines/discernment/contratos.py`, siguiendo el precedente de `engines/orchestration/contratos.py`.

**Motivo.** El proyecto ya tiene una verificación automática de la regla de dependencia entre capas
(`scripts/verificar_dependencias.py`, RNF-006). Colocar el núcleo en `engines/` lo somete a esa
verificación sin trabajo adicional.

**Alternativa considerada.** *Colocarlo en `domain/`*: rechazada — `domain` describe el modelo del
experimento, mientras el núcleo es un motor de cálculo; además `domain` ya importa contratos que
arrastrarían acoplamiento.

### D-R05-03 — Independencia del dominio verificada por AST, no por inspección

**Decisión.** Se implementa `verificar_independencia_dominio` en `scripts/` que analiza el árbol
sintáctico de `engines/discernment/**` y falla si encuentra identificadores del dominio académico
(`asignatura`, `docente`, `grupo`, `facultad`, `periodo_academico`, `oferta`).

**Motivo.** La afirmación «el núcleo no depende del caso académico» es la contribución científica
central; una afirmación de independencia sostenida solo en revisión manual no es evidencia. El
proyecto ya usa análisis AST para la regla de dependencia entre capas: se reutiliza el enfoque.

**Alternativa considerada.** *Prueba de ejecución con un segundo dominio*: **se usa además**, pero
no basta: un núcleo puede ejecutarse con datos genéricos y contener igualmente reglas del dominio
en una rama no ejercitada. La verificación estática y la funcional **se exigen ambas**.

### D-R05-04 — Tabla nueva para eventos experimentales, nunca columnas sobre tablas append-only

**Decisión.** La captura experimental usa una tabla propia `evento_experimental`, con FK a
ejecución y unidad, y **no** añade columnas a `prediccion` ni escribe en ella.

**Motivo.** `prediccion` es append-only con disparador que lanza `ABORT` ante `UPDATE`. Cualquier
intento de enriquecer una predicción existente **fallaría en tiempo de ejecución**, y habría pasado
las pruebas si estas usaran bases nuevas. Es el riesgo `R-05` identificado en la auditoría.

**Alternativa considerada.** *Añadir columnas a `prediccion`*: rechazada por lo anterior, y porque
mezclaría dos ciclos de vida —una predicción es un resultado del motor, un evento es una traza de
ejecución—.

### D-R05-05 — Inmutabilidad de eventos por encadenamiento por hash, siguiendo el patrón existente

**Decisión.** `evento_experimental` se incorpora a `TABLAS_APPEND_ONLY` (la lista es única en
`db_models.py`, y el SQL de disparadores está duplicado en dos puntos: ambos se respetan) y cada
evento encadena `hash_anterior`/`hash_evento` como ya hace `evento_auditoria`.

**Motivo.** Reutiliza un mecanismo **ya probado** por las 434 pruebas, incluida
`verificar_append_only()` y la verificación de cadena de auditoría. Las correcciones se registran
como eventos nuevos, que es exactamente lo que el encargo exige.

**Alternativa considerada.** *Tabla normal con control en la capa de servicio*: rechazada — la
inmutabilidad quedaría en código y un acceso directo a la base podría eludirla. El disparador es
una garantía del motor de base de datos.

### D-R05-06 — Registro multi-ronda aditivo, preservando las constantes actuales como perfil R02

**Decisión.** Se introduce un **registro de perfiles de ronda** (`RondaPerfil`) y las constantes
actuales de `r03_reader.py` (`ID_CORRIDA_ESPERADO`, `PERIODO_ESPERADO`, `ARTEFACTOS_ESENCIALES`,
`RUTA_POR_OMISION`) **permanecen con sus nombres y valores** como el perfil de R02/R03. La función
`identidad()` conserva sus 6 condiciones por ronda.

**Motivo.** Es el riesgo **crítico** `R-01`/`R-02`: las 84 pruebas de
`test_sprint01_r03_localhost.py` dependen de esas constantes, y una relajación podría reintroducir
`AUD-01`. Un cambio aditivo mantiene la línea base verde mientras añade capacidad.

**Verificación exigida.** La prueba de rechazo de periodo —la que el Sprint 1 reescribió para no ser
vacua— **se conserva y se extiende a cada ronda nueva**, exigiendo que un candidato de otra ronda
sea rechazado con la ronda seleccionada.

**Alternativa considerada.** *Sustituir las constantes por el registro*: rechazada por riesgo de
regresión desproporcionado frente al beneficio.

### D-R05-07 — Motor de reglas con evaluación determinista y detección de contradicciones por análisis del conjunto

**Decisión.** `engines/discernment/reglas.py` implementa: (a) un evaluador que recibe un contexto
tipado y devuelve las reglas aplicadas, descartadas y su motivo, en orden de prioridad; (b) un
analizador del **conjunto** de reglas que reporta contradicciones —condiciones satisfacibles
simultáneamente con acciones incompatibles—.

**Motivo.** `crear_regla` ya persiste, pero **nada evalúa** (deuda `D-11`). El requisito de detección
de contradicciones no puede resolverse regla por regla: exige comparar el conjunto.

**Alternativa considerada.** *Un motor de reglas basado en expresión evaluada con `eval`*: rechazada
— ejecución de código arbitrario y superficie de riesgo inaceptable. Se usa una estructura de
condición declarativa con campos, operador y valor.

### D-R05-08 — El calibrador PAV y el CORP se importan del motor existente

**Decisión.** Se importan `ajustar_pav`, `aplicar_calibracion`, `estabilidad_pav`,
`comparar_antes_despues`, `evaluar_corp`, `comparar_flujos`, `construir_cadena`. **No se reimplementa
ninguno.** El servicio nuevo solo **configura parámetros** y **añade las puertas**.

**Motivo.** El riesgo `R-06` y el riesgo 4 de la propuesta del Sprint 2 («duplicar el motor CORP al
hacerlo configurable»). Además, `construir_cadena` **ya acepta** `calibrador` y
`particion_calibracion`: el encadenamiento calibrado está previsto y solo falta explotarlo.

**Verificación exigida.** Prueba que sustituye el motor por un doble y comprueba que el servicio lo
invoca, más una comprobación de que no existe una segunda implementación de las métricas.

### D-R05-09 — Las cuatro puertas heredadas de R04, con control positivo cada una

**Decisión.** Se implementan como funciones de puerta en `engines/discernment/puertas.py`:

| Puerta | Defecto que previene | Comportamiento si se viola |
|---|---|---|
| `linea_base_constante` | `ADV-RT01-02`, `-13` | Exige el ECE de la constante trivial junto a todo ECE |
| `calibrador_degenerado` | `ADV-RT01-03` | Declara `NO_CALIBRABLE` y publica el AUC de la señal cruda |
| `coherencia_oraculo_tipada` | `ADV-RT01-04` | Compara el valor **nativo**, no el serializado |
| `sin_pruebas_vacuas` | `ADV-RT01-06` | Detecta por AST y **rechaza** la batería |

**Motivo.** El encargo prohíbe explícitamente estos defectos y la auditoría de R04 los dejó
`ABIERTO`. Una puerta sin control positivo no es verificable: cada una incluye un caso que
reintroduce el defecto y **debe** hacerla fallar.

**Alternativa considerada.** *Documentar la lección en un informe*: rechazada — un informe no impide
la reincidencia; una puerta que falla, sí.

### D-R05-10 — Exportación Excel por copia del libro, escritura de una sola columna

**Decisión.** Se carga el libro con `openpyxl`, se conserva todo su contenido, y se escribe
**únicamente** la columna `ETAPA_TRAYECTORIA` inmediatamente después de la última columna existente,
en cada hoja de datos aplicable. Se escribe un archivo **nuevo**; el original se abre en modo lectura
y su hash se verifica antes y después.

**Motivo.** El requisito de conservación íntegra (hojas, orden, registros, valores, formatos) se
satisface de forma natural copiando el libro y añadiendo una columna, en lugar de reconstruirlo. Y
«no modificar el fuente» se **verifica** por hash, no se afirma.

**Nota sobre `openpyxl`.** Conserva fórmulas y estilos, pero **no** preserva elementos gráficos,
imágenes ni formato condicional avanzado. Las fuentes de oferta inspeccionadas contienen **una sola
hoja de datos sin gráficos**; la limitación se declara y se verifica comparando el inventario de
hojas y el número de columnas originales de entrada y salida.

**Alternativa considerada.** *Reconstruir el libro fila a fila*: rechazada — mayor superficie de
pérdida de fidelidad y de reordenación accidental.

### D-R05-11 — Etapa de trayectoria derivada del último evento con evidencia, no del workflow programado

**Decisión.** La etapa de cada registro se deriva del **último evento registrado con evidencia de
ejecución** para su unidad. Un registro sin eventos recibe `00_NO_INGRESADO`. Los estados de bloqueo
e indeterminación se registran con su etapa de ocurrencia.

**Motivo.** El requisito lo exige literalmente: «No asignar una etapa porque estaba programada: debe
existir evidencia de ejecución». Derivar del workflow programado produciría exactamente la
afirmación falsa que el encargo prohíbe, y es el mismo defecto que `ADV-RT01-08` detectó —presentar
como hallazgo lo que era tautología del diseño—.

**Alternativa considerada.** *Derivar del estado de la máquina de estados*: rechazada — el estado
puede existir sin que la fase se haya ejecutado.

### D-R05-12 — Correspondencia fila → unidad resuelta antes de propagar la etapa

**Decisión.** El exportador resuelve primero la unidad de análisis de cada fila
(`(Id. Asignatura, Grupo)` en el perfil de oferta) y solo entonces escribe la etapa. Una fila cuya
unidad no se resuelva con evidencia se marca como ambigua y **no** recibe etapa de trayectoria.

**Motivo.** Requisito explícito del encargo («Si la relación entre fila original y unidad procesada
es ambigua, no inventar su trayectoria»). Verificado en ETAPA 0: en 2026-1S cada una de las 31.944
filas resuelve a exactamente una de las 4.274 unidades; la ambigüedad es un caso defensivo, no un
caso observado.

### D-R05-13 — Criterio de aceptación del automejoramiento congelado y registrado antes de evaluar

**Decisión.** El criterio de aceptación multidimensional se declara en un artefacto con su fecha y
hash **antes** de ejecutar la evaluación reservada, y toda modificación posterior queda registrada
como tal. El ciclo prohíbe consultar `TEST_CIEGO` para decidir.

**Motivo.** Es la lección de `ADV-R04-07` (criterio in-falsable) y `DP-17`/`DP-18`. Sin
congelamiento previo, un criterio es describible a posteriori y no contrasta nada.

### D-R05-14 — Evaluación humana declarada no disponible, sin sustituto sintético

**Decisión.** El sistema implementa el circuito humano completo pero, en ausencia de evaluación
`DP-12`, registra `EVALUACION_HUMANA_NO_DISPONIBLE` y **no** etiqueta ningún flujo sintético como
humano.

**Motivo.** `DP-12` no está resuelta y el `AGENTS.md` del proyecto y el encargo lo prohíben
explícitamente: «Una limitación declarada es un resultado; un flujo humano simulado es una
falsificación».

## Risks / Trade-offs

| Riesgo | Mitigación |
|---|---|
| **Regresión sobre las 434 pruebas al generalizar la identidad de ronda** (`R-01`, `R-02`, crítico) | Cambio aditivo (D-R05-06); las constantes actuales permanecen; la prueba de rechazo de periodo se conserva y se extiende a cada ronda nueva |
| **Reintroducir `AUD-01`** mostrando cifras de una ronda bajo el rótulo de otra | La identidad por ronda exige sus propias condiciones; prueba de control positivo que renombra un candidato y exige el rechazo |
| **Escribir en tablas append-only** y fallar solo en la base de trabajo (`R-05`) | Tabla propia para eventos (D-R05-04); prueba que ejecuta `UPDATE` y espera `ABORT` |
| **Columna nueva sin migración** (`R-06`): las pruebas pasan y la base de trabajo falla | Toda columna nueva se registra en `COLUMNAS_AGREGADAS`; verificación de `/api/salud/esquema` como parte de las pruebas |
| **Pérdida de fidelidad en la exportación Excel** (gráficos, imágenes, formato condicional) | Se declara la limitación; se verifica que las hojas, el número de columnas y los valores originales coinciden entre entrada y salida |
| **Pruebas vacuamente verdaderas** (`ADV-RT01-06`) | Puerta `sin_pruebas_vacuas` por AST, con control positivo |
| **Afirmar independencia del dominio sin probarla** | Verificación estática por AST **y** prueba funcional con perfil genérico |
| **Duplicar el motor estadístico o CORP** (`R-06`) | Importación obligatoria; prueba que sustituye el motor por un doble y comprueba la invocación |
| **Capturar datos personales** (riesgo crítico) | Seudonimización HMAC-SHA256 antes de persistir; la compuerta de privacidad se ejecuta antes de registrar un artefacto, como ya hace la ruta existente |
| **Coste de verificación de integridad al añadir rondas** (`R-11`) | La verificación profunda es explícita por parámetro; por omisión se limita al alcance consultado |
| **Frontend sin pruebas automatizadas** (`R-08`): un error de carga deja la interfaz en blanco | El módulo nuevo se carga **después** de `app.js` y `app_r03.js`; no redeclara utilidades compartidas; verificación HTTP con contenido sobre la ruta raíz |
| **Rutas absolutas fijadas al equipo del investigador** | El módulo de rondas resuelve por candidatos desde variable de entorno y verifica por hash, siguiendo `RT01-04` |

## Migration Plan

Cambio **aditivo**. No hay migración destructiva ni reescritura de artefactos históricos.

1. **Esquema.** `create_all` crea las tablas nuevas en bases nuevas. Para la base de trabajo
   persistente, toda columna añadida a tabla existente se registra en `COLUMNAS_AGREGADAS`; las
   tablas nuevas se crean sin intervención. Se comprueba con `/api/salud/esquema`.
2. **Configuración.** El cargador importa `configs/**` de forma **idempotente**: verifica existencia
   previa antes de sembrar, siguiendo el precedente ya corregido en el proyecto («Siembra de flujos
   no idempotente»).
3. **Portal.** Los módulos nuevos se añaden como secciones y archivos nuevos. **No se modifica la
   estructura de las vistas del Sprint 1** salvo el módulo de experimentos, que gana el selector.
4. **Verificación de no regresión.** Se ejecuta la batería completa antes y después de cada etapa;
   la línea base es **434 pasan, 0 fallan**.
5. **Retorno (rollback).** Al ser aditivo, revertir consiste en retirar los módulos nuevos y las
   tablas nuevas. Los artefactos históricos y las fuentes no se tocan en ningún paso, de modo que no
   hay nada que restaurar en ellos. El estado final se verifica por hash.

## Open Questions

- **Alcance de la derivación del nivel académico.** En ETAPA 0 se midió que 2026-1S no contiene
  marcas de posgrado y 2026-1E es mayoritariamente posgrado, por lo que los cuatro conjuntos del
  enunciado **no existen como archivos separados**. El diseño resuelve construir las particiones por
  derivación declarada y marcar `NO_DISPONIBLE` las que la evidencia no sostenga. **La regla de
  derivación concreta y el umbral de evidencia mínima se fijan al implementar el adaptador**, con la
  medición delante, y se registran en el artefacto de inventario. Esta decisión no altera las
  especificaciones ni el desglose de tareas.
- **Segundo dominio para la prueba funcional de generalidad.** Si el investigador autoriza un dominio
  institucional distinto, se añadirá como perfil y se elevará el alcance a generalización empírica.
  Mientras no exista, el diseño se limita a generalidad estructural y funcional, como exige el
  encargo.
