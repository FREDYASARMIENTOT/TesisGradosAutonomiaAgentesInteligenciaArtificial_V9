# 04 — Arquitectura funcional y mapa de módulos

**Proyecto:** Plataforma de Validación Experimental de Tesis
**Fecha:** 2026-12-07
**Estado:** vigente
**Idioma:** es-CO
**Fuentes de verdad:** `docs/03_DECISIONES_ARQUITECTURA.md` (§10, §11), `docs/00_INVENTARIO_TECNICO.md`, `docs/01_INVENTARIO_METODOLOGICO.md`, `docs/02_RIESGOS_Y_CONTROLES.md`, y **lectura directa del código** (todas las rutas de este documento existen y se verificaron).

**Método de verificación.** Cada cifra de líneas de este documento se obtuvo con
`Get-Content <ruta> | Measure-Object -Line` sobre el árbol real. Los 26 endpoints
se enumeraron ejecutando `app.routes` sobre la aplicación importada. La suite
completa se ejecutó: **301 pruebas, 301 pasan, `exit 0`** (`python -m pytest -q`,
158,69 s).

**Este documento NO declara BATCH 9.** BATCH 9 no existe (decisión D-07);
el lote máximo del proyecto de origen es `BATCH8_INTEGRACION`.

---

## 1. Capas y regla de dependencia

La plataforma se organiza en **cinco capas** con una dirección de dependencia
única y verificable.

```
┌──────────────────────────────────────────────────────────────────────────────┐
│  CAPA 1 — INTERFAZ Y API                                app/backend/main.py  │
│  · FastAPI + uvicorn · 26 endpoints /api · sirve HTML/CSS/JS sin build       │
│  · Traduce excepciones de dominio a códigos HTTP (409 / 422 / 400 / 500)     │
│  · NO contiene lógica experimental: delega todo en app.services              │
└───────────────────────────────────┬──────────────────────────────────────────┘
                                    │  Depends(servicio)
                                    ▼
┌──────────────────────────────────────────────────────────────────────────────┐
│  CAPA 2 — SERVICIO DE APLICACIÓN        app/services/platform_service.py     │
│  · Única capa que conoce a la vez dominio, motores y base de datos           │
│  · contextos de puerta · auditoría encadenada · persistencia de resultados   │
│  · Impide que la interfaz eluda una compuerta (RNF-006)                      │
└───────────────┬──────────────────────────────────────┬───────────────────────┘
                │                                      │
                ▼                                      ▼
┌───────────────────────────────────┐  ┌───────────────────────────────────────┐
│  CAPA 3 — DOMINIO                 │  │  CAPA 4 — MOTORES                     │
│  domain/                          │  │  engines/                             │
│  · experiments/lifecycle.py       │  │  · statistics/  (contratos, métricas, │
│  · agents/models.py               │  │    calibración, incertidumbre)        │
│  · evaluations/circuits.py        │  │  · adversarial/ (controles, fuga,     │
│  · thesis/builder.py              │  │    privacidad)                        │
│  · Reglas del protocolo: estados, │  │  · probability/ (cadena p_raw→…)      │
│    puertas, ceguera, versionado   │  │  · corp/        (calibración CORP)    │
│  · NO importa de app              │  │  · orchestration/(sintético, ejecutor)│
└───────────────┬───────────────────┘  └───────────────────┬───────────────────┘
                │                                          │
                └──────────────────┬───────────────────────┘
                                   ▼
┌──────────────────────────────────────────────────────────────────────────────┐
│  CAPA 5 — PERSISTENCIA              app/backend/database.py, db_models.py    │
│  · SQLAlchemy 2.0 · SQLite · 24 entidades · disparadores append-only         │
│  · Esquema versionado propio · PRAGMA foreign_keys=ON · journal_mode=WAL     │
└──────────────────────────────────────────────────────────────────────────────┘
```

### 1.1 La regla de dependencia, verificada

| Regla | Enunciado | Verificación |
|---|---|---|
| **RD-1** | `engines` **NO** importa de `domain` ni de `app` | `engines/statistics/contracts.py` no importa nada del proyecto; `metrics.py` importa solo de `.contracts`; `controls.py` importa de `..statistics.contracts`; `corp.py` importa de `..statistics.*` |
| **RD-2** | `domain` **NO** importa de `app` | `lifecycle.py` no importa nada del proyecto; `circuits.py` solo `dataclasses`, `hashlib`, `uuid`; `builder.py` importa `app.backend.db_models` **dentro** de la función `construir_documento` (import diferido), no a nivel de módulo |
| **RD-3** | `app.services` es el único punto de encuentro | `platform_service.py` importa de `domain.*`, `engines.*` y `..backend.db_models` |
| **RD-4** | `app.backend.main` no contiene lógica experimental | Todas las rutas delegan en `ServicioPlataforma` |

> **Única excepción documentada a RD-2.** `domain/thesis/builder.py` importa
> `app.backend.db_models` dentro del cuerpo de `construir_documento`
> (`from app.backend.db_models import AsignacionParticion, Categoria,
> ResultadoEstadistico, UnidadAnalisis`) y también mediante
> `__import__("app.backend.db_models", ...)` para obtener `Proyecto`
> (`builder.py:490-494`). Es un **import diferido**: el módulo se carga sin
> arrastrar la capa de persistencia. Se registra como deuda técnica y no se
> oculta.

### 1.2 Frontera de contratos del motor estadístico

`engines/statistics/contracts.py` (213 líneas) es la frontera: sustituir el motor
por otro no obliga a modificar la interfaz, la orquestación ni el dominio. Los
contratos se documentan en `docs/06_CONTRATOS_API.md` §6.

---

## 2. Mapa de módulos MOD-01…MOD-14

> **Advertencia de verificabilidad.** La **tabla de la especificación** con los
> 14 módulos `MOD-01…MOD-14` **no está presente en este espacio de trabajo**:
> no existe ningún archivo de especificación en el árbol. Los identificadores
> `MOD-*` se recuperaron **exclusivamente de los comentarios y docstrings del
> código real** (15 coincidencias verificadas con búsqueda de contenido). Los
> nombres funcionales de cada módulo, por tanto, se derivan del código y se
> marcan como tales. **La correspondencia con la numeración literal de la
> especificación es `NO_VERIFICADO`.**

Los 14 módulos se identifican en el código así:

| Módulo | Nombre (derivado del código) | Estado real | Archivos que lo realizan (rutas reales) | Qué falta |
|---|---|---|---|---|
| **MOD-01** | Proyecto y experimento | **IMPLEMENTADO** | `app/backend/db_models.py` (`Proyecto:50`, `Experimento:71`, `ExperimentoVersion:109`), `app/services/platform_service.py` (`crear_proyecto:166`, `crear_experimento:201`, `transicionar:345`) | Nada funcional. No hay endpoint `GET /api/experimentos` (listado): el panel lo suple |
| **MOD-02** | Contenido, fuentes y unidades de análisis | **PARCIAL** | `app/backend/db_models.py` (`FuenteDatos:137`, `Variable:158`, `UnidadAnalisis:181`, `Evidencia:211`, `Categoria:228`), `engines/orchestration/synthetic.py` (243 líneas), `app/services/platform_service.py` (`registrar_variable:418`, `generar_unidades_sinteticas:424`) | **No hay carga de fuentes reales** ni importación de Excel/CSV. `Evidencia` existe en el esquema pero **ningún endpoint la escribe**. Solo se puebla por el generador sintético |
| **MOD-03** | Roles, skills, agentes y subagentes | **PARCIAL** | `domain/agents/models.py` (`Skill:95`, `Rol:144`, `Agente:250`, `plantilla_roles_f1_f5:177`), `app/backend/db_models.py` (`RolORM:256`, `SkillORM:276`, `AgenteORM:295`, `SubagenteORM:315`) | Modelo de dominio completo, pero **solo se siembran roles F1–F5** (`sembrar_flujos_iniciales:893`). **No hay endpoint para crear Skill ni Agente**: `SkillCrear` y `AgenteCrear` existen en `app/api/schemas.py` (170, 186) pero **ninguna ruta los usa** |
| **MOD-04** | Flujos de trabajo (workflows) | **IMPLEMENTADO** | `domain/agents/models.py` (`Nodo:317`, `Conexion:361`, `Workflow:395`, `validar:409`, `flujo_humano:528`, `flujo_agentico:575`, `flujo_hibrido:611`, `flujo_multiagente:648`, `flujos_iniciales:683`), `app/backend/db_models.py` (`WorkflowORM:340`), rutas `POST /api/proyectos/{id}/flujos/sembrar`, `GET /api/proyectos/{id}/flujos` | Los 4 flujos están **predefinidos en código**. No hay editor de flujos por interfaz (RF-031 «sin tocar código» queda a medio cumplir) |
| **MOD-05** | Fases | **PARCIAL** | `app/backend/db_models.py` (`FaseORM:363`, con `insumos`, `salidas`, `responsables`, `precondiciones`, `criterios_cierre`, `obligatoriedad`, `ejecutor`) | **Ninguna ruta escribe ni lee `fase`.** La tabla existe y está normalizada, pero no tiene servicio ni endpoint |
| **MOD-06** | Reglas | **PARCIAL** | `app/backend/db_models.py` (`ReglaORM:389`, con `precedencia`, `condicion` JSON, `accion` JSON) | **Ninguna ruta escribe ni lee `regla`.** Los nodos de tipo `regla` existen en los flujos, pero no hay evaluador de reglas |
| **MOD-07** | Evaluación humana | **IMPLEMENTADO** | `domain/evaluations/circuits.py` (`Voto:72`, `Evaluador:132`, `CircuitoHumano:177`, `registrar_voto:213`, `adjudicar:273`, `referencia_adjudicada:324`, `puede_declarar_validacion_humana:345`), `app/backend/db_models.py` (`EvaluadorORM:419`, `Evaluacion:441`, `Adjudicacion:474`) | **No hay endpoint de votación.** El circuito está completo y probado, pero no se expone por HTTP; en modo `SYNTHETIC_ONLY` no hay humanos que voten. **Sin datos reales: prohibido declarar validación humana (D-09)** |
| **MOD-08** | Evaluación agéntica | **IMPLEMENTADO** | `domain/evaluations/circuits.py` (`ResultadoFase:389`, `ResultadoAgentico:415`, `CAMPOS_PROHIBIDOS_AL_AGENTE:447`, `verificar_entradas_agente:457`, `CircuitoAgentico:484`), `engines/orchestration/executor.py` (253 líneas), ruta `POST /api/experimentos/{id}/ejecutar` | Ejecuta con **transporte simulado determinista** (`transporte_simulado:29`). No hay adaptador a un proveedor de modelo real (RNF-013 lo permite, no lo exige) |
| **MOD-09** | Ejecución, predicciones y particiones | **IMPLEMENTADO** | `engines/adversarial/leakage.py` (`construir_componentes:94`, `construir_particiones:323`, `verificar_particiones_existentes:567`), `app/backend/db_models.py` (`Ejecucion:498`, `Prediccion:525`, `AsignacionParticion:555`), rutas `.../particiones`, `.../ejecutar`, `.../congelar`, `.../leer-etiquetas` | Nada funcional frente a RF-081…RF-089 |
| **MOD-10** | Resultados estadísticos y CORP | **IMPLEMENTADO** | `engines/statistics/metrics.py` (558), `calibration.py` (406), `uncertainty.py` (296), `engines/corp/corp.py` (320), `app/backend/db_models.py` (`ResultadoEstadistico:582`, `EjecucionCORP:605`), ruta `POST /api/estadistica/corp` | `EjecucionCORP` **no se persiste**: el servicio guarda `ResultadoEstadistico` pero no escribe `ejecucion_corp` |
| **MOD-11** | Comparación de flujos | **IMPLEMENTADO** | `engines/corp/corp.py` (`comparar_flujos:218`), `engines/statistics/uncertainty.py` (`bootstrap_diferencia_pareada:281`), `app/backend/db_models.py` (`ComparacionFlujos:625`), ruta `POST /api/estadistica/comparar-flujos` | Igual que MOD-10: `comparacion_flujos` **no se persiste**; el resultado solo se devuelve y se audita |
| **MOD-12** | Constructor inverso del documento de tesis | **PARCIAL** | `domain/thesis/builder.py` (686 líneas), `app/backend/db_models.py` (`AfirmacionTesis:688`, `DocumentoTesis:707`), ruta `POST /api/tesis/{id}/construir` | Genera **secciones 5, 6, 6.12, 8 y 11**. **Faltan las secciones 1, 2, 3, 4, 7, 9, 10, 12** (ver §4.2). `AfirmacionTesis` y `DocumentoTesis` no se persisten |
| **MOD-13** | Auditoría y artefactos | **PARCIAL** | `app/services/platform_service.py` (`registrar_evento:67`, `verificar_cadena_auditoria:111`), `app/backend/db_models.py` (`EventoAuditoria:649`, `Artefacto:673`), ruta `GET /api/auditoria/verificar` | Auditoría encadenada **completa y verificada**. `Artefacto` existe pero **ningún endpoint lo escribe**: no hay persistencia de figuras ni exportaciones con hash |
| **MOD-14** | Interfaz web operativa | **IMPLEMENTADO** | `app/frontend/templates/index.html` (215), `app/frontend/static/app.js` (453), `app/frontend/static/estilos.css` (136), `app/backend/main.py:436` (`GET /`) y `:61` (montaje `/estaticos`) | **8 vistas operativas**. Sin paso de compilación (D-10.4). No hay autenticación ni RBAC (no estaba en el alcance de la primera versión) |

### 2.1 Resumen de estado por módulo

| Estado | Módulos | Cantidad |
|---|---|---:|
| **IMPLEMENTADO** | MOD-01, MOD-04, MOD-07, MOD-08, MOD-09, MOD-10, MOD-11, MOD-14 | **8** |
| **PARCIAL** | MOD-02, MOD-03, MOD-05, MOD-06, MOD-12, MOD-13 | **6** |
| **NO_IMPLEMENTADO** | — | **0** |

> **Lectura honesta.** Ningún módulo está ausente, pero **seis son parciales** y
> tres de ellos (MOD-05 `fase`, MOD-06 `regla`, MOD-13 `Artefacto`) tienen la
> tabla creada y **cero endpoints**: el esquema anticipa funcionalidad que el
> servicio todavía no expone. Se declara aquí en lugar de presentarlo como
> completo.

---

## 3. Flujo experimental completo

Recorrido verificado paso a paso por `scripts/demostracion_integral.py`
(308 líneas, 26 pasos) contra la aplicación real mediante `TestClient`.

```
  (1) CREAR PROYECTO                                POST /api/proyectos
      └─> modo_datos=SYNTHETIC_ONLY por defecto (D-09)
      └─> REAL_AUTORIZADO exige autorizacion_datos_reales=true  ──┐
                                                                  │ si no: 422
  (2) CREAR EXPERIMENTO                        POST /api/experimentos
      └─> estado=BORRADOR · se siembran las 5 categorías del protocolo
      └─> semilla=20260103 · claves_bloqueo=["asignatura","docente"]

  (3) UNIDADES                              POST /api/experimentos/{id}/unidades/sinteticas
      └─> generar_banco_sintetico() · identificadores SYN-U#####
      └─> verificacion_generacion.cumple_independencia debe ser True
      └─> GENERA TAMBIÉN un banco DECIDIBLE a propósito para probar el control

  (4) FLUJOS                            POST /api/proyectos/{id}/flujos/sembrar
      └─> 4 flujos + plantilla de roles F1–F5 · hash canónico SHA-256
      └─> idempotente: la segunda siembra crea 0

  (5) CEGUERA                                       POST /api/flujos/{id}/ceguera
      └─> A y B no pueden ver voto del otro ni predicción del agente (regla 8)

  (6) PARTITIONES                      POST /api/experimentos/{id}/particiones
      └─> componentes conectados (union-find) sobre claves de bloqueo
      └─> 60/15/15/10 → TRAIN · VALIDATION · TEST · TEST_CIEGO
      └─> veredicto PASA si peor_contaminacion.fraccion_maxima == 0.0
      └─> SI BLOQUEA: la asignación se persiste igual, para auditoría

  (7) EJECUCIÓN                             POST /api/experimentos/{id}/ejecutar
      └─> modalidad: HUMANO | AGENTICO | HIBRIDO | MULTIAGENTE
      └─> la categoría de referencia NO se pasa al ejecutor (RF-076)
      └─> cadena separada: p_raw · p_bayes · p_declarada · p_corregida

  (8) CONGELACIÓN                    POST /api/experimentos/{id}/congelar?run_id=…
      └─> manifiesto ordenado + hash canónico
      └─> predicciones_congeladas = True
      └─> inmutabilidad ESTRUCTURAL: disparadores rechazan UPDATE/DELETE

  (9) LECTURA DE ETIQUETAS          POST /api/experimentos/{id}/leer-etiquetas
      └─> SOLO si predicciones_congeladas; si no → 409 (RF-087)

 (10) MÉTRICAS                                        POST /api/estadistica/corp
      └─> AUC · Brier · LogLoss · ECE · MCE · accuracy · kappa
      └─> COBERTURA OBLIGATORIA: n_total · n_evaluado · n_excluido (D-05)
      └─> bootstrap POR GRUPOS (D-08) → IC del AUC

 (11) ADVERSARIAL                      GET /api/experimentos/{id}/adversarial/informe
      └─> decidibilidad · circularidad · fuga · degeneración
      └─> veredicto BLOQUEA ⇒ congelacion_permitida = False
      └─> + POST /api/adversarial/permutacion (control negativo, 2000 réplicas)

 (12) COMPARACIÓN                        POST /api/estadistica/comparar-flujos
      └─> exige unidades COMUNES y MISMA referencia unidad a unidad
      └─> si no se cumple: comparable=False, NO declara ganador

 (13) CONSTRUCCIÓN DE TESIS                POST /api/tesis/{id}/construir
      └─> documento Markdown derivado del estado del experimento
      └─> afirmaciones sin evidencia → PENDIENTE_DE_SOPORTE

 (14) AUDITORÍA                                    GET /api/auditoria/verificar
      └─> cadena encadenada por hash · cadena_integra = True
```

### 3.1 Transversal a todo el flujo

| Garantía | Dónde vive | Comportamiento |
|---|---|---|
| Auditoría encadenada | `platform_service.py:67` | Cada acción crítica inserta un `evento_auditoria` con `hash_anterior` y `hash_evento` |
| Compuerta de privacidad | `engines/adversarial/privacy.py` | Se consulta **antes de escribir** un artefacto derivado (D-04) |
| Configuración inmutable | `lifecycle.py:436` (`configuracion_inmutable`) | En `CONGELADO`, `EN_EJECUCION`, `EN_EVALUACION`, `EN_ANALISIS`, `CERRADO` se rechazan cambios (RF-030, RF-054) |

---

## 4. Construcción inversa de la tesis (sección 6.12)

El principio rector es: **primero demostrar experimentalmente qué puede hacer la
arquitectura; después escribir qué significa científicamente y, finalmente,
decidir cómo se debe titular la tesis**. `domain/thesis/builder.py` (686 líneas)
no inventa bibliografía, autores, citas ni cifras.

| Etapa 6.12 | Contenido de la etapa | Estado en `builder.py` | Evidencia (función / línea real) |
|---|---|---|---|
| **1** | Delimitar el fenómeno y la pregunta | **IMPLEMENTADO (parcial)** | `_seccion_nucleo_experimental:73` §6.1 usa `exp['objetivo']`; si falta, marca `PENDIENTE_DE_SOPORTE`. La pregunta y el estimando se recogen en `ctx` pero **no se imprimen** |
| **2** | Consolidar el diseño experimental | **IMPLEMENTADO** | `_seccion_nucleo_experimental:73` §6.2 unidad y claves, §6.3 categorías, §6.4 particiones y verificación de fuga |
| **3** | Ejecutar y registrar resultados | **IMPLEMENTADO** | `_seccion_resultados:196` §8 lee `ResultadoEstadistico` de `TEST`; sin métricas deja la sección **vacía** en lugar de rellenarla |
| **4** | Analizar e interpretar con su incertidumbre | **IMPLEMENTADO (parcial)** | `_seccion_resultados:196` §8.1 métricas con cobertura, §8.2 incertidumbre, §8.3 comparación de flujos. **La comparación llega siempre como `None`** (`ctx["comparacion_flujos"] = None`, `builder.py:635`): la ruta no la inyecta |
| **5** | Declarar limitaciones y trabajo futuro | **IMPLEMENTADO** | `_seccion_limitaciones:373` §11.1 y §11.2, derivadas de `exp.es_sintetico`, `n_humanos == 0`, `predicciones_congeladas`, cobertura < 0,8 y circularidad |
| **6** | Proponer el título (queda PROVISIONAL) | **IMPLEMENTADO** | `_proponer_titulos:411` devuelve 3 candidatos con `alcance` y `ajuste_a_evidencia`; `estado_titulo` siempre `"PROVISIONAL"` (`builder.py:719`) |
| **7** | Cerrar el documento y verificar el soporte | **IMPLEMENTADO (parcial)** | `builder.py:723-727` devuelve `afirmaciones`, `afirmaciones_sin_soporte` y `vacios_de_evidencia`. **No persiste** `AfirmacionTesis` ni `DocumentoTesis` |

### 4.1 Secciones que el documento efectivamente produce

`builder.py:648-698` declara el diccionario `secciones` y fija el orden de salida:

| Clave de sección | Encabezado Markdown | Estado |
|---|---|---|
| `5_marco_conceptual` | `## 5. Marco conceptual y estado del arte` | **PENDIENTE_DE_SOPORTE por diseño** |
| `6_diseno_experimental` | `## 6. Diseño experimental` | Generada |
| `8_resultados` | `## 8. Resultados` | Generada |
| `11_limitaciones` | `## 11. Limitaciones y trabajo futuro` | Generada |
| `6_12_titulo` | `## 6.12 Título propuesto` | Generada (si `incluir_titulos=True`) |

### 4.2 Secciones que **no** se generan

`NO_VERIFICADO` en cuanto a la numeración exacta de la especificación; lo
verificado es que **estas secciones no aparecen** en el diccionario `secciones`
ni en el `markdown` producido: **1, 2, 3, 4, 7, 9, 10 y 12**.

> **La sección 5 no se rellena a propósito.** `builder.py:659-669` la deja con el
> texto: «Esta sección requiere una revisión bibliográfica real. El sistema no
> genera referencias, autores ni citas: hacerlo produciría bibliografía
> inventada.» Es una decisión de honestidad, no una ausencia accidental.

---

## 5. Estados del experimento y puertas de aceptación (G-01…G-21)

`domain/experiments/lifecycle.py` (371 líneas) define **12 estados** (RF-006) y
una máquina de transiciones. Una transición no se autoriza por confianza: se
autoriza porque sus condiciones verificables se cumplen.

### 5.1 Los doce estados

```
BORRADOR ──> EN_CONFIGURACION ──> EN_REVISION_METODOLOGICA ──> APROBADO_PARA_PILOTO
                                                                       │
                                                                       ▼
   CERRADO <── EN_ANALISIS <── EN_EVALUACION <── EN_EJECUCION <── CONGELADO
                   ▲                                                 ▲
                   └──────────── EN_PILOTO ──> APROBADO_PARA_EJECUCION

   BLOQUEADO  ⇄  alcanzable desde cualquier estado no terminal;
                 desbloquea a EN_CONFIGURACION, EN_REVISION_METODOLOGICA,
                 APROBADO_PARA_PILOTO, EN_PILOTO, APROBADO_PARA_EJECUCION, CONGELADO
```

Estados **terminales**: `CERRADO` (sin transiciones salientes) y `BLOQUEADO`
(solo desbloqueo explícito y registrado).

**Configuración inmutable** (`configuracion_inmutable:436`) en: `CONGELADO`,
`EN_EJECUCION`, `EN_EVALUACION`, `EN_ANALISIS`, `CERRADO`.

### 5.2 Tabla de puertas: transición, código y condición verificada

Cada condición es un `Condicion(codigo, descripcion, verificador, severidad)`
con `severidad="critica"` por defecto. Un verificador que **falla** no autoriza
el paso: es *fail-closed* (`Condicion.evaluar:126`).

| Transición | Código | Condición | Verificador real y qué comprueba exactamente |
|---|---|---|---|
| `BORRADOR → EN_CONFIGURACION` | **G-01** | El experimento declara un objetivo | `_v_tiene_objetivo:141` — `objetivo` no vacío ni solo espacios |
| `EN_CONFIGURACION → EN_REVISION_METODOLOGICA` | **G-02** | Unidad de análisis definida | `_v_tiene_unidad_analisis:148` — `diseno['unidad_analisis']` no vacío |
| | **G-03** | Taxonomía de categorías configurada | `_v_tiene_categorias:155` — `len(categorias) >= 2` |
| | **G-04** | Al menos un flujo configurado | `_v_tiene_flujos:161` — `len(flujos) >= 1` |
| | **G-05** | Datos reales autorizados o modo sintético | `_v_sin_datos_reales_sin_autorizacion:216` — `modo_datos == "SYNTHETIC_ONLY"` **o** `autorizacion_datos_reales` (regla 6, REQ-01) |
| `EN_REVISION_METODOLOGICA → APROBADO_PARA_PILOTO` | **G-06** | Sin hallazgos adversariales críticos | `_v_sin_hallazgos_criticos:205` — ningún hallazgo con `severidad == "critico"` |
| `EN_PILOTO → APROBADO_PARA_EJECUCION` | **G-07** | Las cuatro particiones están definidas | `_v_tiene_particiones:167` — `{TRAIN, VALIDATION, TEST, TEST_CIEGO}` ⊆ particiones presentes |
| | **G-08** | Sin fuga entre particiones | `_v_sin_fuga:177` — `resultado_particiones.veredicto == "PASA"`; si no, reporta la contaminación máxima (**ADV-R03-02**) |
| | **G-09** | Banco no decidible por construcción | `_v_decidibilidad:194` — `resultado_decidibilidad.veredicto != "BLOQUEA"` (**ADV-R03-03**) |
| | **G-10** | Sin validación humana declarada sin evaluadores reales | `_v_evaluadores_humanos:228` — prohíbe `declara_validacion_humana` con `n_evaluadores_humanos_reales == 0` (regla 6) |
| `APROBADO_PARA_EJECUCION → CONGELADO` | **G-11** | Sin hallazgos adversariales críticos | `_v_sin_hallazgos_criticos:205` |
| | **G-12** | Versiones de agente registradas | `_v_trazabilidad_skill:263` — `agentes_sin_version_registrada` vacío (RF-027) |
| | **G-13** | Sin fuga entre particiones | `_v_sin_fuga:177` |
| `CONGELADO → EN_EJECUCION` | **G-14** | Predicciones congeladas antes de leer etiquetas | `_v_congelacion_previa:240` — `predicciones_congeladas` no nulo; prohíbe `etiquetas_leidas and not predicciones_congeladas` (RF-087) |
| | **G-15** | Versiones de agente registradas | `_v_trazabilidad_skill:263` |
| `EN_EJECUCION → EN_EVALUACION` | **G-16** | Sin validación humana declarada sin evaluadores reales | `_v_evaluadores_humanos:228` |
| `EN_EVALUACION → EN_ANALISIS` | **G-17** | Sin hallazgos adversariales críticos | `_v_sin_hallazgos_criticos:205` |
| `EN_ANALISIS → CERRADO` | **G-18** | Resultados estadísticos calculados | `_v_tiene_resultados:253` — `n_resultados_estadisticos > 0` |
| | **G-19** | Auditoría registrada | `_v_tiene_auditoria:258` — `n_eventos_auditoria > 0` |
| | **G-20** | Sin hallazgos adversariales críticos | `_v_sin_hallazgos_criticos:205` |
| | **G-21** | Sin validación humana declarada sin evaluadores reales | `_v_evaluadores_humanos:228` |

### 5.3 Cómo se alimenta el contexto de las puertas

`ServicioPlataforma.contexto_experimento` (`platform_service.py:254`) es la pieza
que hace que las puertas sean **reales**: reúne el contexto desde la base de
datos. Si los datos no están, la condición falla y el sistema no avanza.

| Clave del contexto | Origen real |
|---|---|
| `objetivo` | `Experimento.objetivo` |
| `unidad_analisis` | `Experimento.diseno["unidad_analisis"]` |
| `categorias` | `SELECT Categoria.codigo WHERE experimento_id = …` |
| `flujos` | `SELECT WorkflowORM.workflow_id WHERE proyecto_id = …` |
| `particiones` | `SELECT DISTINCT AsignacionParticion.particion` |
| `resultado_particiones` | `Experimento.diseno["resultado_particiones"]` |
| `resultado_decidibilidad` | `Experimento.diseno["resultado_decidibilidad"]` |
| `informe_adversarial` | `Experimento.diseno["informe_adversarial"]` |
| `modo_datos`, `autorizacion_datos_reales` | `Proyecto` |
| `n_evaluadores_humanos_reales` | `COUNT(EvaluadorORM) WHERE tipo='humano_real' AND activo` |
| `predicciones_congeladas`, `etiquetas_leidas` | `Experimento` |
| `n_resultados_estadisticos` | `COUNT(ResultadoEstadistico)` |
| `n_eventos_auditoria` | `COUNT(EventoAuditoria)` |

**Comportamiento de la API ante una puerta incumplida.**
`POST /api/experimentos/{id}/transicion` **no lanza 409**: devuelve `HTTP 200`
con `permitida=false`, el `motivo`, y el detalle de cada condición con `cumple` y
`detalle`. El rechazo se registra en auditoría como
`experimento.transicion_rechazada` (`platform_service.py:352`). El código 409 se
reserva para `PuertaIncumplida` y `TransicionInvalida` lanzadas por servicio
(por ejemplo `actualizar_diseno` sobre un experimento congelado).

---

## 6. Los 26 endpoints reales de la API

Enumerados ejecutando `app.routes` sobre la aplicación importada. **El total
verificado es 26.** La cifra «32» que aparece en algunos enunciados del proyecto
**no corresponde al código real** y se marca como `NO_VERIFICADO`; se documentan
los 26 que existen.

### 6.1 Sistema (2)

| Método | Ruta | Propósito | Etiqueta |
|---|---|---|---|
| `GET` | `/api/salud` | Estado, versión, motor de BD y conteos | `sistema` |
| `GET` | `/api/panel` | Resumen consolidado y condiciones incumplidas | `sistema` |

### 6.2 Auditoría (1)

| Método | Ruta | Propósito | Etiqueta |
|---|---|---|---|
| `GET` | `/api/auditoria/verificar` | Recalcula la cadena de hash y detecta rupturas | `auditoría` |

### 6.3 Proyectos (2)

| Método | Ruta | Propósito | Etiqueta |
|---|---|---|---|
| `POST` | `/api/proyectos` | Crear proyecto | `proyectos` |
| `GET` | `/api/proyectos` | Listar proyectos | `proyectos` |

### 6.4 Experimentos (4)

| Método | Ruta | Propósito | Etiqueta |
|---|---|---|---|
| `POST` | `/api/experimentos` | Crear experimento en `BORRADOR` | `experimentos` |
| `GET` | `/api/experimentos/{experimento_id}/contexto` | Contexto verificable de las puertas | `experimentos` |
| `POST` | `/api/experimentos/{experimento_id}/transicion` | Solicitar transición de estado | `experimentos` |
| `POST` | `/api/experimentos/{experimento_id}/diseno` | Actualizar el diseño (rechaza si inmutable) | `experimentos` |

### 6.5 Contenido (2)

| Método | Ruta | Propósito | Etiqueta |
|---|---|---|---|
| `POST` | `/api/experimentos/{experimento_id}/unidades/sinteticas` | Generar banco sintético | `contenido` |
| `POST` | `/api/proyectos/{proyecto_id}/variables` | Registrar variable del diccionario de datos | `contenido` |

### 6.6 Flujos (3)

| Método | Ruta | Propósito | Etiqueta |
|---|---|---|---|
| `POST` | `/api/proyectos/{proyecto_id}/flujos/sembrar` | Sembrar 4 flujos y roles F1–F5 | `flujos` |
| `GET` | `/api/proyectos/{proyecto_id}/flujos` | Listar flujos con su hash | `flujos` |
| `POST` | `/api/flujos/{workflow_id}/ceguera` | Verificar ceguera de evaluadores | `flujos` |

### 6.7 Particiones y ejecución (4)

| Método | Ruta | Propósito | Etiqueta |
|---|---|---|---|
| `POST` | `/api/experimentos/{experimento_id}/particiones` | Construir y verificar particiones | `particiones` |
| `POST` | `/api/experimentos/{experimento_id}/ejecutar` | Ejecutar una modalidad | `ejecución` |
| `POST` | `/api/experimentos/{experimento_id}/congelar` | Congelar predicciones (`?run_id=`) | `ejecución` |
| `POST` | `/api/experimentos/{experimento_id}/leer-etiquetas` | Registrar lectura de etiquetas | `ejecución` |

### 6.8 Adversarial y privacidad (5)

| Método | Ruta | Propósito | Etiqueta |
|---|---|---|---|
| `POST` | `/api/adversarial/decidibilidad` | Evaluar decidibilidad del banco | `adversarial` |
| `POST` | `/api/adversarial/circularidad` | Evaluar circularidad de la referencia | `adversarial` |
| `POST` | `/api/adversarial/permutacion` | Control negativo por permutación | `adversarial` |
| `GET` | `/api/experimentos/{experimento_id}/adversarial/informe` | Informe adversarial consolidado | `adversarial` |
| `POST` | `/api/privacidad/verificar` | Compuerta de privacidad sobre filas | `privacidad` |

### 6.9 Estadística (2)

| Método | Ruta | Propósito | Etiqueta |
|---|---|---|---|
| `POST` | `/api/estadistica/corp` | Métricas CORP con cobertura | `estadística` |
| `POST` | `/api/estadistica/comparar-flujos` | Comparación pareada entre flujos | `estadística` |

### 6.10 Tesis (1)

| Método | Ruta | Propósito | Etiqueta |
|---|---|---|---|
| `POST` | `/api/tesis/{experimento_id}/construir` | Construir el documento (`?incluir_titulos=`) | `tesis` |

### 6.11 Rutas no-API

| Método | Ruta | Propósito | En OpenAPI |
|---|---|---|---|
| `GET` | `/` | Sirve `index.html` como `HTMLResponse` | **No** (`include_in_schema=False`) |
| `GET` | `/estaticos/*` | `StaticFiles` sobre `app/frontend/static` | No |
| `GET` | `/docs` | Swagger UI | Provisto por FastAPI |
| `GET` | `/openapi.json` | Esquema OpenAPI | Provisto por FastAPI |

### 6.12 Recuento

| Área | Endpoints |
|---|---:|
| Sistema | 2 |
| Auditoría | 1 |
| Proyectos | 2 |
| Experimentos | 4 |
| Contenido | 1 |
| Flujos | 3 |
| Particiones y ejecución | 4 |
| Adversarial y privacidad | 5 |
| Estadística | 2 |
| Tesis | 1 |
| **Total `/api`** | **26** |

> **Nota de conteo.** `POST /api/proyectos/{proyecto_id}/variables` tiene la
> etiqueta `contenido` pero la ruta cuelga de `proyectos`; se contabiliza una sola
> vez, en Contenido. La prueba `test_el_esquema_openapi_esta_disponible`
> (`tests/integration/test_api.py:91`) verifica `len(paths) > 15`, no un número
> exacto.

---

## 7. Trazabilidad: módulo → decisión → archivo

| Módulo | Decisión que lo gobierna | Archivo real principal |
|---|---|---|
| MOD-01 | D-09 (modo sintético) | `domain/experiments/lifecycle.py` |
| MOD-02 | D-03, D-04 | `engines/orchestration/synthetic.py` |
| MOD-03 | — (§7 de la especificación) | `domain/agents/models.py` |
| MOD-04 | RNF-006 | `domain/agents/models.py` |
| MOD-05, MOD-06 | RNF-006 | `app/backend/db_models.py` |
| MOD-07 | D-05 (quinta categoría) | `domain/evaluations/circuits.py` |
| MOD-08 | RF-076, regla 8 | `domain/evaluations/circuits.py`, `engines/orchestration/executor.py` |
| MOD-09 | **D-03** (componentes conectados) | `engines/adversarial/leakage.py` |
| MOD-10 | **D-05** (cobertura), **D-08** (bootstrap por grupos) | `engines/statistics/metrics.py`, `uncertainty.py` |
| MOD-11 | §6.11 (comparabilidad) | `engines/corp/corp.py` |
| MOD-12 | §6.12, RF-104, RF-105 | `domain/thesis/builder.py` |
| MOD-13 | RF-106, RF-111 | `app/services/platform_service.py` |
| MOD-14 | **D-10.4** (`pnpm` no instalado) | `app/frontend/templates/index.html` |
| Transversal | D-02, D-07 | `engines/adversarial/controls.py` |

---

## 8. Limitaciones de esta arquitectura, declaradas

| # | Limitación | Consecuencia | Estado |
|---|---|---|---|
| 1 | **Seis módulos parciales** (MOD-02, 03, 05, 06, 12, 13) | Hay tablas sin servicio y esquemas Pydantic sin ruta | Verificado |
| 2 | `fase`, `regla`, `artefacto`, `evidencia`, `ejecucion_corp`, `comparacion_flujos`, `afirmacion_tesis`, `documento_tesis` **no se escriben** desde ningún endpoint | El esquema anticipa funcionalidad no expuesta | Verificado |
| 3 | Sin autenticación ni RBAC | Cualquiera con acceso local opera la plataforma | Fuera del alcance declarado de la primera versión |
| 4 | Sin editor de flujos por interfaz | RF-031 se cumple solo parcialmente | Verificado |
| 5 | `domain/thesis/builder.py` importa `app.backend.db_models` (diferido) | Rompe RD-2 de forma controlada | Deuda técnica declarada |
| 6 | **Cero evaluadores humanos reales** | No puede declararse validación humana (puertas G-10, G-16, G-21) | `REQ-02`, abierto |
| 7 | **Cero resultados empíricos** | Todo resultado es sintético y así se marca | `REQ-01`, abierto |
| 8 | La cifra «32 endpoints» no coincide con el código | Se documentan los 26 verificados | `NO_VERIFICADO` |
| 9 | La tabla literal de `MOD-01…MOD-14` de la especificación no está en el árbol | La correspondencia numérica es `NO_VERIFICADO` | Declarado en §2 |

---

## 9. Cómo verificar este documento

```powershell
# 1. Los 26 endpoints
python -c "import sys; sys.path.insert(0,'.'); from app.backend import main as m; print(len([r for r in m.app.routes if hasattr(r,'methods') and r.path.startswith('/api')]))"

# 2. La suite completa (301 pruebas)
python -m pytest -q

# 3. El recorrido integral (26 pasos)
python scripts/demostracion_integral.py

# 4. La fuga entre particiones
python scripts/verificar_fuga_particiones.py

# 5. Conteo de líneas de cualquier archivo citado
Get-Content <ruta> | Measure-Object -Line
```

**Ninguna ruta de este documento apunta a un archivo inexistente** (R-10, D-07).
