# Changelog

Todas las fechas en formato ISO 8601. El proyecto sigue versionado semántico.

## [0.2.0] — 2026-12-08 · Sprint 01 — `SPRINT_01_LOCALHOST_R03_2026_1E`

Primer sprint funcional de consulta de resultados experimentales externos. Cambio OpenSpec
`sprint-01-localhost-r03-2026-1e`, validado en modo estricto.

**Objetivo alcanzado:** la plataforma se ejecuta en `http://127.0.0.1:8077` y el experimento
R03 2026-1E es consultable y visualizable desde la interfaz web mediante sus artefactos
verificables. **Veredicto: `SPRINT_01_COMPLETADO`.**

### Añadido — integración del experimento externo

- `app/services/r03_reader.py` — adaptador de **sólo lectura** del experimento
  `SPRINT_03_SIMULACION_CORP_2026-1E_R02` (proyecto de origen V8). Identifica por evidencia
  convergente, verifica hashes SHA-256 contra el manifiesto, tolera artefactos ausentes,
  ilegibles o con formato inesperado, y construye el inventario.
- `app/services/r03_query.py` — modelo de consulta. **Transporta las cifras publicadas; no
  las recalcula**, para que la trazabilidad sea comprobable.
- `app/api/schemas_r03.py` — contratos Pydantic de salida, con procedencia por cifra.
- 11 rutas nuevas: `/api/sistema/estado`, `/api/experimentos/disponibles` y `/api/r03/{estado,
  panel,metricas,corp,particiones,manifiesto,integridad,trazabilidad,inventario}`. Las 44
  rutas previas quedan intactas.

### Añadido — interfaz

- Vistas **9. Experimentos** y **10. Panel R03 2026-1E**, con pestañas Resumen, Métricas, CORP
  y Trazabilidad. Se respeta el lenguaje visual existente; sin rediseño integral.
- `app/frontend/static/app_r03.js` — curva de confiabilidad dibujada con **SVG generado en
  JavaScript**, sin bibliotecas externas y sin paso de compilación (decisión D-10).
- Rótulo único `NO_DISPONIBLE_EN_R03` para todo dato que el experimento no publica.
- Leyenda de entorno sintético propagada desde el propio manifiesto del experimento.

### Añadido — ejecución local

- `scripts/start_local.ps1` — verifica dependencias, detecta puerto ocupado, arranca, comprueba
  la salud **con contenido** y comprueba el estado del experimento.
- `scripts/stop_local.ps1` — detiene **sólo** el proceso registrado, verificando su identidad
  antes de terminar nada.
- `scripts/status_local.ps1` — estado del servicio y del experimento.
- Enlace forzado a `127.0.0.1`; se rechaza cualquier otro host.

### Añadido — verificación

- `tests/integration/test_sprint01_r03_localhost.py` — **84 pruebas** de aceptación.
- `scripts/verificar_sprint01_http.py` — **20 verificaciones HTTP con contenido** (ninguna se
  supera por recibir un código de éxito).
- `scripts/generar_inventario_r03.py` y `scripts/generar_evidencia_sprint01.py` — los
  documentos de evidencia se **generan** desde la ejecución real.
- `docs/SPRINT_01/` — 8 documentos, incluidos alcance, inventario, guía, matriz, evidencia,
  cierre y manifiesto de artefactos de la aplicación.

### Corregido durante el sprint (auditoría adversarial y revisión independiente)

14 hallazgos detectados por **dos agentes independientes del constructor**, todos corregidos y
fijados con prueba de regresión:

| ID | Severidad | Defecto | Corrección |
|---|---|---|---|
| `AUD-01` | **CRÍTICO** | La prueba de rechazo del periodo 2026-1S era **vacua**: afirmaba sobre un literal sin llamar al código. El auditor anuló la función de rechazo y la prueba seguía pasando. | Condición `periodo_declarado_en_la_ruta` con extracción y comparación de periodo; prueba reescrita que copia el experimento, lo renombra a 2026-1S y exige la excepción |
| `REV-01` | **CRÍTICO** | El artefacto CORP publica la **misma** lista de bloques para las tres particiones, y es la de `train`. El panel mostraba la curva de `train` bajo las etiquetas `test` y `test_ciego`. | Puerta de coherencia `_curva_es_coherente`: una curva que no cuadra con su partición **no se publica**; se declara con su motivo y sus cifras |
| `AUD-02` | **CRÍTICO** | Dos artefactos del origen con hash que no coincide. | **Heredado del origen.** Causa medida por marcas de tiempo (escritos 6 y 7 s después del sello). Documentado; no corregible sin escribir en el origen |
| `AUD-03` | ALTO | El endpoint de integridad somero devolvía `intacto: True` tras verificar 3 de 77 archivos. | Verifica el árbol completo por omisión; la parcial declara `es_completa: false`, `intacto_global: null` y lo no verificado |
| `REV-02` | ALTO | La interfaz atribuía `unidades_evaluadas` al manifiesto de predicciones, que no contiene ese dato. | Se declara `origen_unidades_evaluadas` y se marca el valor derivado |
| `AUD-04` | MEDIO | Valor derivado presentado como publicado; `or 0` silencioso. | Se declara la procedencia y se elimina el cero silencioso |
| `AUD-05` | MEDIO | Un árbol con 2 artefactos alterados se anunciaba como `VERIFICADO`. | El nivel se calcula sobre el árbol completo y pasa a `CON_DISCREPANCIAS` |
| `AUD-06` | MEDIO | `MetricasParticion` sin campos de procedencia pese a que el docstring lo afirmaba. | Añadidos `artefacto_origen`, `corte` y `fuente_declarada` |
| `REV-03` | MEDIO | `esenciales_presentes` nunca podía llegar a 3 por cómo se contaba. | Se cuentan los esenciales presentes, con desglose verificado/no reproducible/alterado |
| `REV-04` | MEDIO | La «fecha de la ronda» era la del sello del manifiesto, posterior a los resultados. | Fecha y versión tomadas del artefacto de resultados; el sello se conserva aparte |
| `REV-05` | MEDIO | Trazabilidad por bloque no expuesta en la interfaz. | Resuelto con `AUD-06` |
| `AUD-07` | BAJO | La nota prometía reportar la cobertura de no clasificables y no se reportaba. | Se publica `cobertura_no_clasificables=263` con su fuente |
| `AUD-08` | BAJO | La rama `no_declarados` era código muerto. | Se recorre el sistema de archivos en la verificación completa |
| `REV-06` | BAJO | `esquema_al_dia` se devolvía codificado como `None`. | Se consulta de verdad; al hacerlo se corrigió un segundo error propio (se leía `al_dia` cuando el informe usa `veredicto: PASA`) |

### Verificado

| Verificación | Resultado |
|---|---|
| Batería completa | **434 pasan, 0 fallan** (línea base: 350) |
| Pruebas del Sprint 01 | 84 pasan |
| Verificación HTTP con contenido | 20 de 20 |
| Integridad del experimento | 74 verificados, 2 alterados (heredados), 1 no reproducible, 0 ausentes |
| Origen sin modificar | 77 hashes idénticos antes y después de la ingesta completa |
| OpenSpec estricto | `sprint-01-localhost-r03-2026-1e` válido |
| Commits y push | **0** |

### Defectos heredados del experimento de origen (declarados, no corregidos)

- `RESULTADOS_PRUEBAS_R02.json` y `10_PRUEBAS/RESULTADOS_PRUEBAS_SUBAGENTE_3_R02.json`
  escritos **después** del sellado del manifiesto.
- `MANIFIESTO_INTEGRIDAD_R02.json` declara su propio hash: paradoja de autorreferencia
  (22.541 bytes declarados para sí mismo, 23.145 reales). Se clasifica `NO_REPRODUCIBLE`, no
  `ALTERADO`.
- El artefacto CORP publica para `test` y `test_ciego` la lista de bloques de `train`
  (665 unidades, 170 eventos), incoherente con sus propios totales declarados.
- **No se corrige ninguno:** hacerlo exigiría escribir en el árbol del experimento histórico,
  que la instrucción del investigador prohíbe. El manifiesto original de R03 **no se tocó**.

### Añadido — propuesta del Sprint 2 (no implementada)

- `docs/SPRINT_02/PROPUESTA_SPRINT_02.md` — `SPRINT_02_CONFIGURABLE_AGENT_WORKFLOWS`.
  **Documento de propuesta: nada de lo que describe se implementó en el Sprint 1.**

## [0.1.0] — 2026-12-07

Primera versión funcional. Construida desde cero en
`PLATAFORMA_VALIDACION_EXPERIMENTAL_TESIS`, a partir del reconocimiento de solo
lectura del proyecto `..._V8`.

### Añadido — Fase 0: reconocimiento

- `docs/00_INVENTARIO_TECNICO.md` — inventario del proyecto de origen y del
  entorno, con cinco clasificaciones y una sección explícita de lo no verificado.
- `docs/01_INVENTARIO_METODOLOGICO.md` — rondas R01–R03, informe adversarial y
  los siete controles vinculantes con sus valores medidos.
- `docs/02_RIESGOS_Y_CONTROLES.md` — matriz de riesgos con control, ubicación y
  prueba de aceptación.
- `docs/03_DECISIONES_ARQUITECTURA.md` — decisiones `D-01`..`D-10` y los
  hallazgos `H-01`..`H-09` que las obligan.

### Añadido — Fase 1: arquitectura

- `openspec/` inicializado con esquema *spec-driven* y contexto en es-CO.
- `docs/04`..`docs/07` — arquitectura funcional, modelo de datos, contratos de
  API y ADR del stack.
- `docs/08_MATRIZ_REQUERIMIENTOS.md` — los 124 RF y 15 RNF con estado real.

### Añadido — motores

- `engines/statistics/` — contratos con cobertura obligatoria; métricas de
  discriminación, clasificación, calibración y acuerdo; descomposición de Brier
  con término de agrupamiento; PAV isotónica con partición de ajuste restringida;
  umbrales derivados solo en `VALIDATION`; banda de indiferencia; intervalo de
  Wilson, Hanley-McNeil y **bootstrap por grupos**.
- `engines/adversarial/controls.py` — decidibilidad, circularidad con
  **corrección de sesgo de muestra finita**, degeneración, permutación de
  etiquetas e informe consolidado con veredicto bloqueante.
- `engines/adversarial/leakage.py` — particiones por **componentes conectados**,
  transitivas, con detección de contaminación efectiva.
- `engines/adversarial/privacy.py` — compuerta de escritura, perfil seguro,
  seudonimización HMAC-SHA256 y verificación de zonas de datos.
- `engines/probability/chain.py` — cadena `p_raw` → `p_bayes` → `p_declarada` →
  `p_corregida` con trazabilidad por transformación.
- `engines/corp/corp.py` — informe CORP y comparación de flujos que **no declara
  ganador** cuando el diseño no lo permite.
- `engines/orchestration/` — generador sintético con verificación de
  independencia, contratos del motor y ejecutor determinista sin red.

### Añadido — dominio

- `domain/experiments/lifecycle.py` — 12 estados, 21 puertas de aceptación
  (`G-01`..`G-21`), verificadores *fail-closed*.
- `domain/agents/models.py` — roles, skills, agentes, subagentes, flujos con
  validación topológica y verificación de ceguera.
- `domain/evaluations/circuits.py` — circuitos humano y agéntico con las
  invariantes del protocolo y seis naturalezas de evaluación separadas.
- `domain/thesis/builder.py` — constructor inverso, función pura sobre datos,
  que marca `PENDIENTE_DE_SOPORTE` y nunca declara el título definitivo.

### Añadido — aplicación

- `app/backend/db_models.py` — 24 entidades, cuatro de ellas **append-only con
  disparadores SQL** que rechazan `UPDATE` y `DELETE`.
- `app/backend/database.py` — motor con `foreign_keys=ON`, WAL y verificación de
  disparadores.
- `app/backend/main.py` — **43 operaciones** de API sobre 28 entidades
  y servicio de la interfaz web.
- `app/api/schemas.py` — contratos Pydantic de entrada y salida.
- `app/services/platform_service.py` — orquestación con auditoría encadenada por
  hash y contexto de puertas.
- `app/frontend/` — interfaz operativa de ocho secciones, **sin paso de
  compilación** (decisión `D-10`: `pnpm` no está instalado).

### Añadido — verificación

- `tests/` — 350 pruebas en seis suites: unit, integration, experimental,
  statistical, privacy y adversarial. Cada control adversarial incluye un **caso
  positivo de fallo**.
- `scripts/demostracion_integral.py` — recorrido de extremo a extremo, 27 pasos,
  con evidencia en `artifacts/audit/`.
- `scripts/verificar_fuga_particiones.py` — reproduce y detecta el modo de fallo
  verificado en el proyecto de origen.
- `scripts/verificar_despliegue_http.py` — 19 verificaciones contra un servidor
  real por red.
- `scripts/verificar_dependencias.py` — comprueba la regla de dependencia entre
  capas mediante análisis sintáctico.

### Corregido durante la construcción

Defectos reales detectados y resueltos antes de la entrega. Se registran porque
su detección temprana es parte del valor del proyecto:

| Defecto | Síntoma | Corrección |
|---|---|---|
| Doble conteo en la contaminación de particiones | Fracciones del 200 % | Conteo por unidad, una vez por partición |
| Carácter `∩` en etiquetas de intersección | `UnicodeEncodeError` en consola cp1252 | Etiqueta ASCII con `&` |
| Sesgo de muestra finita en la información mutua condicional | **Acusaba de circularidad a todo banco válido** (0,30–1,03 bits donde el límite es 0,05) | Estimador corregido por permutación, con valor crudo conservado |
| `ece` y otras métricas no aceptaban listas | `TypeError` en la indexación booleana | Conversión con `np.asarray` en la frontera |
| Término de agrupamiento negativo tratado como defecto | Alerta falsa en la descomposición de Brier | Se reporta como término esperado y se compara con el Brier total |
| Colisión de `unidad_id` entre experimentos | Un banco sobrescribía a otro | Prefijo por experimento |
| Siembra de flujos no idempotente | Roles duplicados al resembrar | Verificación de existencia previa |
| Motor no configurable por entorno | Imposible aislar pruebas y demostración | `PLATAFORMA_BD` y fábrica de sesiones sustituible |
| `domain` importaba de `app` | Violación de RNF-006 | Recolección movida al servicio; constructor puro |
| `engines` importaba de `domain` | Violación de RNF-006 | Contratos del motor en `engines/orchestration/contratos.py` |
| Fuga de estado entre pruebas de integración | Pruebas que fallaban solo en suite | Sustitución de la fábrica de sesiones por prueba |
| **Deriva de esquema sin migración** | La creación de experimentos fallaba con HTTP 400 en la base persistente mientras las 350 pruebas pasaban, porque `create_all` no altera tablas existentes y faltaba `evaluacion.rol` | `app/backend/migraciones.py` con `ALTER TABLE ADD COLUMN`, idempotente, aplicado al arrancar y visible en `/api/salud/esquema` |
| **Regla de la categoría 5 eludible** | `Voto` construido por la vía del servicio no exigía evidencia de uso real: la comprobación vivía en el circuito, no en la entidad | Regla movida a `Voto.__post_init__` con prueba de regresión |
| 10 entidades ORM inalcanzables desde la API | Tablas definidas sin endpoint que las escribiera | Conectadas fases, reglas, subagentes, evaluadores, votos, adjudicaciones, fuentes, evidencias, artefactos y persistencia de tesis: **28/28 entidades alcanzables** |
| Migración fallaba en tablas ausentes | `ALTER TABLE` sobre una tabla inexistente en una base nueva | Las tablas ausentes se omiten: `create_all` las crea completas |
| **Datos personales REALES en las pruebas** | Los casos positivos de privacidad usaban un nombre y un documento reales tomados del diagnóstico de V8; publicar el repositorio los habría expuesto | Sustituidos por valores ficticios y añadida la guarda `scripts/verificar_sin_datos_reales.py`, que es condición para publicar |
| Verificación HTTP no repetible | Identificadores fijos chocaban en la segunda corrida; dos ejecuciones simultáneas compartían sufijo | Sufijo con instante y componente aleatorio |

### Decisiones de alcance declaradas

- **Desviación consciente:** se adoptan **2.000** réplicas de permutación, el
  valor realmente ejecutado y verificado en la ronda vigente del proyecto de
  origen, en lugar de las 200 del texto inicial de la especificación.
- **Tensión de alcance (`D-01`):** el diseño rector del proyecto de origen
  desaconseja construir una plataforma. La tensión se declara en
  `docs/11_LIMITACIONES_CONOCIDAS.md` en lugar de omitirse.
- **Sin autenticación (`RF-116`, `RF-117`):** decisión consciente para una
  ejecución local mono-usuario. **Es requisito bloqueante antes de exponer la
  plataforma en red.**

### No implementado en esta versión

Se declara explícitamente; el detalle está en
`docs/08_MATRIZ_REQUERIMIENTOS.md`:

- Autenticación y autorización por roles (`RF-116`, `RF-117`).
- Cargador de archivos CSV/XLSX hacia el banco de unidades (`RF-010`).
- Lienzo de flujo arrastrable (`RF-032`).
- Exportación a DOCX y PDF (`RF-101`).
- Generación de figuras PNG (`MOD-10.C`).
- MCP y A2A operativos (`RF-025`).
- Comparación simultánea de más de dos flujos (`RF-091`).
- Detección de fortalezas por tipo de caso (`RF-100`).
- Secciones 1–4, 7, 9, 10, 12 y 13 del documento de tesis.

**Cerrado durante la construcción** (estaba en la lista inicial de ausencias):

- Fases, reglas y subagentes ahora tienen endpoint y persistencia.
- Evaluadores, votos y adjudicaciones humanas son alcanzables por la API, con
  todas las invariantes del protocolo verificadas por HTTP.
- Fuentes y evidencias se registran; las fuentes son de solo lectura.
- Artefactos con hash verificado y compuerta de privacidad **antes** del
  registro.
- El documento de tesis se persiste con sus afirmaciones y su estado de soporte.
- Migración ligera de esquema, expuesta en `/api/salud/esquema`.

### Requiere decisión del investigador

Ninguna de estas puede tomarla la plataforma:

| ID | Decisión |
|---|---|
| `REQ-01` | Autorizar el uso de datos reales |
| `REQ-02` | Nombrar evaluadores humanos reales |
| `REQ-03` | Resolver la tensión de alcance `D-01` |
| `REQ-04` | Rediseñar el generador de la referencia (riesgo `R-11`) |
| `REQ-05` | Firmar las decisiones D1–D8 pendientes |
| `REQ-06` | Reconciliar la unidad de análisis |

---

## Procedencia

El proyecto de origen `..._V8` se inspeccionó **únicamente en modo lectura**.
Nada de V8 fue modificado, movido ni eliminado. Los componentes reutilizables se
**reimplementaron con contraste numérico**, no se copiaron (decisión `D-06`).

No existe ningún componente llamado «BATCH 9»: ese lote no fue construido en el
proyecto de origen y la plataforma tiene prohibido referirse a él como existente
(decisión `D-07`).
