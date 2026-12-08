# Changelog

Todas las fechas en formato ISO 8601. El proyecto sigue versionado semántico.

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
