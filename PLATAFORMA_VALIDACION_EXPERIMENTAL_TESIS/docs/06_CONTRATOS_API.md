# 06 — Contratos de la API

**Proyecto:** Plataforma de Validación Experimental de Tesis
**Fecha:** 2026-12-07
**Estado:** vigente
**Idioma:** es-CO
**Fuentes de verdad:** `app/api/schemas.py` (287 líneas), `app/backend/main.py`
(354 líneas), `app/services/platform_service.py` (1089 líneas),
`app/backend/db_models.py` (616 líneas). Todos leídos íntegramente.
**Requisito que gobierna:** **RNF-006** — separación entre interfaz, lógica
experimental y motor estadístico.

**Este documento NO declara BATCH 9.** BATCH 9 no existe (D-07).

**Procedencia de los ejemplos.** Todos los cuerpos JSON de este documento se
obtuvieron **ejecutando la aplicación real** con `TestClient` sobre una base de
datos temporal limpia. No son ejemplos inventados.

---

## 1. Por qué los contratos son código y no documentos

`app/api/schemas.py:1-10` declara el motivo:

> «Estos esquemas son la frontera: la API no manipula modelos ORM directamente ni
> expone estructuras internas del motor. Motivo adicional: el proyecto de origen
> tenía sus contratos como JSON Schema sueltos (`ESQUEMAS_V2.json`) **sin
> validación ejecutable**. Aquí los contratos son código que se ejecuta en cada
> petición.»

Los esquemas son **Pydantic v2** (`BaseModel`, `Field`, `field_validator`). Un
contrato que no se ejecuta no protege nada: el del proyecto de origen podía
divergir del código sin que nada fallara.

| Capa | Responsabilidad contractual |
|---|---|
| `app/api/schemas.py` | Valida y tipa la **entrada**; documenta la **salida** |
| `app/backend/main.py` | Declara rutas, `response_model` y traduce excepciones |
| `app/services/platform_service.py` | Aplica las reglas del protocolo |
| `engines/statistics/contracts.py` | Frontera del motor estadístico (§6) |

---

## 2. Inventario verificado: 26 operaciones, 25 rutas

| Métrica | Valor verificado |
|---|---|
| Operaciones `/api` (método + ruta) | **26** |
| Plantillas de ruta distintas en `/openapi.json` | **25** |
| Motivo de la diferencia | `GET /api/proyectos` y `POST /api/proyectos` comparten la plantilla `/api/proyectos` |
| Rutas no-API en el esquema | **0** (`/` usa `include_in_schema=False`) |
| Título del esquema | `Plataforma de Validación Experimental de Tesis` |
| `info.version` | `0.1.0` |

> **Nota de conteo.** Los enunciados del proyecto mencionan «32 endpoints». Esa
> cifra **no corresponde al código**: el conteo real es 26 operaciones sobre 25
> plantillas. Se marca como `NO_VERIFICADO` y se documentan las 26 que existen.
> La prueba `test_el_esquema_openapi_esta_disponible`
> (`tests/integration/test_api.py:91`) verifica `len(paths) > 15`, no un número
> exacto.

---

## 3. Tabla completa de endpoints

Convención: «E» = esquema de entrada (cuerpo o parámetro); «S» = esquema de
salida. Los esquemas con nombre en negrita existen en `app/api/schemas.py`. Las
respuestas marcadas con `dict` se construyen **en línea** en la ruta, sin
`response_model`.

### 3.1 Sistema (2)

| Método | Ruta | Propósito | E | S |
|---|---|---|---|---|
| `GET` | `/api/salud` | Estado, versión, motor y conteos | — | **`SaludSalida`** |
| `GET` | `/api/panel` | Resumen consolidado y condiciones incumplidas | — | `dict` (inline) |

### 3.2 Auditoría (1)

| Método | Ruta | Propósito | E | S |
|---|---|---|---|---|
| `GET` | `/api/auditoria/verificar` | Recalcula la cadena de hash | — | `dict` (inline) |

### 3.3 Proyectos (2)

| Método | Ruta | Propósito | E | S |
|---|---|---|---|---|
| `POST` | `/api/proyectos` | Crear proyecto | **`ProyectoCrear`** | `dict` con `proyecto_id`, `nombre`, `modo_datos` |
| `GET` | `/api/proyectos` | Listar proyectos | — | `list[dict]` (**`ProyectoSalida`** como forma documental) |

### 3.4 Experimentos (4)

| Método | Ruta | Propósito | E | S |
|---|---|---|---|---|
| `POST` | `/api/experimentos` | Crear experimento en `BORRADOR` | **`ExperimentoCrear`** | `dict` con `experimento_id`, `estado`, `nombre`, `semilla` |
| `GET` | `/api/experimentos/{experimento_id}/contexto` | Contexto verificable de las puertas | — | `dict` (16 claves) |
| `POST` | `/api/experimentos/{experimento_id}/transicion` | Solicitar transición de estado | **`TransicionSolicitud`** | **`TransicionSalida`** (forma) |
| `POST` | `/api/experimentos/{experimento_id}/diseno` | Actualizar el diseño | `dict[str, Any]` (libre) | `dict` con `experimento_id`, `campos` |

### 3.5 Contenido (2)

| Método | Ruta | Propósito | E | S |
|---|---|---|---|---|
| `POST` | `/api/experimentos/{experimento_id}/unidades/sinteticas` | Generar banco sintético | **`UnidadSinteticaSolicitud`** | `dict` con `n_unidades`, `semilla`, `decidible`, `distribucion_categorias`, `metricas_generacion`, `nota` |
| `POST` | `/api/proyectos/{proyecto_id}/variables` | Registrar variable | **`VariableCrear`** | `dict` con `nombre`, `clasificacion` |

### 3.6 Flujos (3)

| Método | Ruta | Propósito | E | S |
|---|---|---|---|---|
| `POST` | `/api/proyectos/{proyecto_id}/flujos/sembrar` | Sembrar 4 flujos y roles F1–F5 | — | `dict` con `n_creados`, `flujos[]` |
| `GET` | `/api/proyectos/{proyecto_id}/flujos` | Listar flujos con hash | — | `list[dict]` — **`WorkflowSalida`** es la forma documental |
| `POST` | `/api/flujos/{workflow_id}/ceguera` | Verificar ceguera | **`CegueraSolicitud`** | **`CegueraSalida`** (forma) |

### 3.7 Particiones y ejecución (4)

| Método | Ruta | Propósito | E | S |
|---|---|---|---|---|
| `POST` | `/api/experimentos/{experimento_id}/particiones` | Construir y verificar particiones | **`ParticionSolicitud`** | **`ParticionSalida`** (forma) |
| `POST` | `/api/experimentos/{experimento_id}/ejecutar` | Ejecutar una modalidad | `dict[str, Any]` (libre) | `dict` con `run_id`, `flujo`, `n_unidades`, `n_predicciones`, `resumen`, `errores` |
| `POST` | `/api/experimentos/{experimento_id}/congelar?run_id=…` | Congelar predicciones | **Query** `run_id: str` (obligatorio) | `dict` con `run_id`, `n_predicciones`, `congelada_en`, `hash_manifiesto`, `inmutabilidad` |
| `POST` | `/api/experimentos/{experimento_id}/leer-etiquetas` | Registrar lectura de etiquetas | — | `dict` con `etiquetas_leidas`, `experimento_id` |

### 3.8 Adversarial y privacidad (5)

| Método | Ruta | Propósito | E | S |
|---|---|---|---|---|
| `POST` | `/api/adversarial/decidibilidad` | Evaluar decidibilidad | **`DecidibilidadSolicitud`** | `dict` (`ResultadoControl.como_diccionario()`) |
| `POST` | `/api/adversarial/circularidad` | Evaluar circularidad | **`CircularidadSolicitud`** | `dict` (`ResultadoControl.como_diccionario()`) |
| `POST` | `/api/adversarial/permutacion` | Control negativo | **`PermutacionSolicitud`** | `dict` (`permutacion_etiquetas`) |
| `GET` | `/api/experimentos/{experimento_id}/adversarial/informe` | Informe consolidado | — | `dict` (`consolidar_informe`) |
| `POST` | `/api/privacidad/verificar` | Compuerta de privacidad | **`PrivacidadSolicitud`** | `dict` (`ResultadoPrivacidad.como_diccionario()`) |

### 3.9 Estadística (2)

| Método | Ruta | Propósito | E | S |
|---|---|---|---|---|
| `POST` | `/api/estadistica/corp` | Métricas CORP con cobertura | **`CORPSolicitud`** | `dict` (`InformeCORP.como_diccionario()`) |
| `POST` | `/api/estadistica/comparar-flujos` | Comparación pareada | **`ComparacionSolicitud`** | `dict` (`comparar_flujos`) |

### 3.10 Tesis (1)

| Método | Ruta | Propósito | E | S |
|---|---|---|---|---|
| `POST` | `/api/tesis/{experimento_id}/construir?incluir_titulos=…` | Construir documento | **Query** `incluir_titulos: bool = True` | `dict` (**`TesisSalida`** como forma, más `markdown` y `titulos_candidatos`) |

### 3.11 Esquemas declarados sin ruta

`app/api/schemas.py` declara esquemas que **ninguna ruta usa**. Se declaran aquí
para no presentarlos como contrato vigente:

| Esquema | Línea | Estado |
|---|---:|---|
| `SkillCrear` | 170 | **Sin ruta** |
| `AgenteCrear` | 186 | **Sin ruta** |
| `UnidadCrear` | 122 | **Sin ruta** (las unidades se generan sintéticamente) |
| `CategoriaCrear` | 146 | **Sin ruta** (las 5 categorías se siembran al crear el experimento) |
| `CategoriaSalida` | 157 | Sin ruta |
| `ExperimentoSalida` | 70 | Sin ruta |
| `ProyectoSalida` | 48 | Sin ruta (forma documental de `GET /api/proyectos`) |
| `MetricaSalida` | 274 | Sin ruta |
| `CongelacionSolicitud` / `CongelacionSalida` | 255 / 261 | **Sin ruta**: la congelación recibe `run_id` por *query* |
| `TituloCandidato` / `TesisSalida` | 342 / 348 | Forma documental; la ruta devuelve un `dict` más rico |
| `MensajeSalida` | 363 | Sin ruta |

---

## 4. Peticiones y respuestas reales

Todos los ejemplos siguientes se **ejecutaron** contra la aplicación.

### 4.1 `GET /api/salud`

**Petición:** sin cuerpo.

**Respuesta `HTTP 200`:**

```json
{
  "estado": "operativa",
  "version": "0.1.0",
  "base_datos": "sqlite",
  "n_proyectos": 0,
  "n_experimentos": 0
}
```

### 4.2 `POST /api/proyectos`

**Petición:**

```json
{
  "proyecto_id": "P1",
  "nombre": "Proyecto de ejemplo"
}
```

**Respuesta `HTTP 200`:**

```json
{
  "proyecto_id": "P1",
  "nombre": "Proyecto de ejemplo",
  "modo_datos": "SYNTHETIC_ONLY"
}
```

> **Observación verificada.** `modo_datos` no se envió y el valor por defecto
> aplicado fue `SYNTHETIC_ONLY` (D-09). Los campos omitidos del esquema —
> `descripcion`, `investigador_responsable`, `autorizacion_datos_reales`,
> `referencia_autorizacion`— toman su valor declarado y **no aparecen** en la
> respuesta, que es un `dict` construido en línea con solo tres claves.

**Petición con modo real sin autorización (rechazada):**

```json
{
  "proyecto_id": "PX",
  "nombre": "X",
  "modo_datos": "REAL_AUTORIZADO",
  "autorizacion_datos_reales": false
}
```

**Respuesta `HTTP 422`:**

```json
{
  "detail": [
    {
      "type": "value_error",
      "loc": ["body", "modo_datos"],
      "msg": "Value error, modo_datos=REAL_AUTORIZADO exige autorizacion_datos_reales=true y su referencia.",
      "input": "REAL_AUTORIZADO",
      "ctx": {"error": {}}
    }
  ]
}
```

El rechazo lo produce el `@field_validator("modo_datos")` de `ProyectoCrear`
(`schemas.py:34-45`), que es **coherencia entre campos validada en el contrato**,
no una comprobación en la ruta. El mismo caso también se rechaza en el servicio
(`platform_service.py:173`) con `HTTP 400` si llegara por otra vía: la defensa
está duplicada deliberadamente.

### 4.3 `POST /api/experimentos`

**Petición:**

```json
{
  "experimento_id": "E1",
  "proyecto_id": "P1",
  "nombre": "Exp",
  "objetivo": "Comparar flujos",
  "claves_bloqueo": ["asignatura", "docente"]
}
```

**Respuesta `HTTP 200`:**

```json
{
  "experimento_id": "E1",
  "estado": "BORRADOR",
  "nombre": "Exp",
  "semilla": 20260103
}
```

> **Efecto lateral documentado.** Crear el experimento **siembra las cinco
> categorías del protocolo** (`platform_service.py:224-240`):
> `INSTITUCIONALIZABLE_EN_ALCANCE_OFERTA`, `NO_INSTITUCIONALIZABLE_EN_ALCANCE_OFERTA`,
> `INDETERMINADO`, `EVIDENCIA_INSUFICIENTE`, `INSTITUCIONALIZADO_VERIFICADO`.
> La quinta recibe `requiere_evidencia_de_uso=True`. `semilla` tampoco se envió y
> tomó su valor por defecto.

### 4.4 `POST /api/experimentos/{id}/transicion`

**Petición (transición ilegal):**

```json
{"destino": "CERRADO"}
```

**Respuesta `HTTP 200`:**

```json
{
  "permitida": false,
  "origen": "BORRADOR",
  "destino": "CERRADO",
  "condiciones": [],
  "motivo": "Transición no permitida por la máquina de estados. Desde BORRADOR sólo se puede ir a ['EN_CONFIGURACION', 'BLOQUEADO']."
}
```

> **Contrato deliberado y contraintuitivo.** Una transición rechazada devuelve
> **`HTTP 200`**, no 4xx: el resultado es *inspeccionable* para que la interfaz
> pueda explicar exactamente qué falta. `condiciones` está vacío porque el
> rechazo es de la **máquina de estados**, no de una puerta. El rechazo se
> registra en auditoría como `experimento.transicion_rechazada`
> (`platform_service.py:352`).

**Respuesta cuando falla una puerta** (forma `TransicionSalida`, con
`condiciones` poblado):

```json
{
  "permitida": false,
  "origen": "EN_PILOTO",
  "destino": "APROBADO_PARA_EJECUCION",
  "condiciones": [
    {
      "codigo": "G-07",
      "descripcion": "Las cuatro particiones están definidas",
      "severidad": "critica",
      "cumple": false,
      "detalle": "Faltan particiones: ['TEST', 'TEST_CIEGO', 'TRAIN', 'VALIDATION']"
    }
  ],
  "motivo": "1 condiciones críticas incumplidas. No se avanza: la puerta de aceptación está incompleta."
}
```

> **Marca de ejemplo estructural.** La forma anterior se verificó contra
> `evaluar_transicion` y la prueba
> `test_exige_particiones_para_aprobar_ejecucion`
> (`tests/integration/test_api.py:183`), que comprueba que `G-07` está entre las
> incumplidas. El texto literal de `detalle` se reproduce tal como lo produce
> `_v_tiene_particiones` (`lifecycle.py:167`); el orden interno de la lista
> depende del `sorted()` del conjunto de faltantes.

### 4.5 `POST /api/estadistica/corp` sin datos

**Petición:**

```json
{"experimento_id": "E1", "particion": "TEST"}
```

**Respuesta `HTTP 400`:**

```json
{
  "detail": "No hay predicciones con partición asignada. Ejecute un flujo y construya particiones antes de calcular métricas."
}
```

### 4.6 `POST /api/experimentos/{id}/leer-etiquetas` antes de congelar

**Petición:** `{}`

**Respuesta `HTTP 409`:**

```json
{
  "detail": "No se pueden leer etiquetas de referencia antes de congelar las predicciones (RF-087)."
}
```

### 4.7 `POST /api/privacidad/verificar` — caso positivo

**Petición:**

```json
{
  "filas": [
    {
      "unidad_id": "U1",
      "nombre_estudiante": "MARIA ALEJANDRA GALVIS CASTRO",
      "numero_documento": "1013259111"
    }
  ],
  "clasificacion": {
    "unidad_id": "identificadora",
    "nombre_estudiante": "personal",
    "numero_documento": "personal"
  }
}
```

**Respuesta `HTTP 200`:**

```json
{
  "permitido": false,
  "n_hallazgos": 3,
  "hallazgos": [
    {
      "ubicacion": "<artefacto>[fila 0].unidad_id",
      "columna": "unidad_id",
      "clasificacion": "identificadora",
      "patron": null,
      "valor_muestra": "U1…",
      "severidad": "critico"
    },
    {
      "ubicacion": "<artefacto>[fila 0].nombre_estudiante",
      "columna": "nombre_estudiante",
      "clasificacion": "personal",
      "patron": null,
      "valor_muestra": "MARI…",
      "severidad": "critico"
    },
    {
      "ubicacion": "<artefacto>[fila 0].numero_documento",
      "columna": "numero_documento",
      "clasificacion": "personal",
      "patron": null,
      "valor_muestra": "1013…",
      "severidad": "critico"
    }
  ],
  "columnas_protegidas_excluidas": ["nombre_estudiante", "numero_documento", "unidad_id"],
  "motivo": "El artefacto publicaría 3 valores protegidos. La escritura se bloquea."
}
```

> **Tres propiedades verificables en esta respuesta.**
> 1. **`HTTP 200` con `permitido: false`.** La compuerta no es un error de
>    protocolo HTTP: es un veredicto. El llamador que quiera escribir debe leer
>    `permitido`, no el código de estado.
> 2. **El informe no reproduce el dato.** `valor_muestra` se trunca a 4
>    caracteres más `…` (`privacy.py:98`): el propio informe de privacidad no se
>    convierte en una fuga. Está probado en
>    `test_el_informe_no_reproduce_el_dato_completo`.
> 3. **`patron` es `null`** porque la detección fue **por clasificación de
>    columna**, no por patrón. Cuando la detección es por patrón, `patron` toma
>    `"correo"`, `"telefono"` o `"documento_6_10"`.

---

## 5. Códigos de error

### 5.1 Tabla de códigos

| Código | Cuándo se devuelve | Origen real | Ejemplo real de mensaje |
|---:|---|---|---|
| **`200`** | Éxito. **También** cuando una transición o una compuerta se rechaza con veredicto inspeccionable | Rutas y `transicionar` | `{"permitida": false, "motivo": "Transición no permitida por la máquina de estados. …"}` |
| **`400`** | `ValueError` en el servicio: regla de negocio violada | `_manejar` (`main.py:100`) | `"No hay predicciones con partición asignada. Ejecute un flujo y construya particiones antes de calcular métricas."` |
| | | | `"Ya existe un proyecto con id 'P1'"` |
| | | | `"El proyecto 'NO-EXISTE' no existe"` |
| | | | `"Modalidad desconocida 'INVENTADA'. Válidas: ['AGENTICO', 'HIBRIDO', 'HUMANO', 'MULTIAGENTE']"` |
| **`409`** | `PuertaIncumplida` o `TransicionInvalida` | `_manejar` (`main.py:94`) | `"No se pueden leer etiquetas de referencia antes de congelar las predicciones (RF-087)."` |
| | | | `"El experimento está en estado CONGELADO y su configuración es inmutable. Registre una corrección como un evento nuevo o cree una variante con RF-004."` |
| **`422`** | `ViolacionDeProtocolo`, `ViolacionDePrivacidad`, `ErrorDeContrato` | `_manejar` (`main.py:96-99`) | `"El artefacto publicaría 3 valores protegidos. La escritura se bloquea."` |
| | **Además:** fallo de validación de Pydantic en el cuerpo | FastAPI, antes de la ruta | `"Value error, modo_datos=REAL_AUTORIZADO exige autorizacion_datos_reales=true y su referencia."` |
| **`500`** | Cualquier excepción no clasificada | `_manejar` (`main.py:102`) y `manejador_generico` (`main.py:451`) | `"<TipoDeExcepcion>: <mensaje real>"` |

### 5.2 La traducción, en código

`app/backend/main.py:83-102` implementa el mapeo. Se reproduce porque **es el
contrato**:

```python
def _manejar(exc: Exception) -> HTTPException:
    from domain.evaluations.circuits import ViolacionDeProtocolo
    from domain.experiments.lifecycle import PuertaIncumplida, TransicionInvalida
    from engines.statistics.contracts import ErrorDeContrato
    from engines.adversarial.privacy import ViolacionDePrivacidad

    if isinstance(exc, (PuertaIncumplida, TransicionInvalida)):
        return HTTPException(status_code=409, detail=str(exc))
    if isinstance(exc, (ViolacionDeProtocolo, ViolacionDePrivacidad)):
        return HTTPException(status_code=422, detail=str(exc))
    if isinstance(exc, ErrorDeContrato):
        return HTTPException(status_code=422, detail=str(exc))
    if isinstance(exc, ValueError):
        return HTTPException(status_code=400, detail=str(exc))
    return HTTPException(status_code=500, detail=f"{type(exc).__name__}: {exc}")
```

### 5.3 Por qué `PuertaIncumplida` y `TransicionInvalida` → `409`

Ambas excepciones viven en `domain/experiments/lifecycle.py`. Comparten una
naturaleza: describen un **conflicto con el estado actual del recurso**, no un
cuerpo mal formado.

| Excepción | Qué representa | Por qué **409 Conflict** |
|---|---|---|
| `TransicionInvalida` (`lifecycle.py:87`) | «La transición solicitada no está permitida por la máquina de estados» | El experimento **está** en un estado que no admite ese destino. El recurso, en su estado actual, no acepta la operación |
| `PuertaIncumplida` (`lifecycle.py:91`) | Una o más condiciones de aceptación no se cumplen | El experimento **todavía no cumple** lo que la transición exige. Es un conflicto de estado, no de sintaxis |

**Matiz semántico que se documenta explícitamente.** `409 Conflict` describe el
estado del recurso; `422` describe la incomprensión semántica de la petición.
Aquí la petición es sintácticamente correcta y semánticamente comprensible
(«quiero ir a `CERRADO`»), pero **el estado del experimento no lo permite**. Ese
es exactamente el dominio de `409`.

**Nota importante sobre la ruta de transición.** En el camino normal
`POST /api/experimentos/{id}/transicion` **no lanza** estas excepciones:
`ServicioPlataforma.transicionar` (`platform_service.py:345`) captura el
resultado y devuelve `HTTP 200` con `permitida: false`. El `409` aparece cuando
la excepción se lanza desde **otro** servicio:

| Caso real | Excepción | Código |
|---|---|---|
| Leer etiquetas sin congelar | `TransicionInvalida` (`platform_service.py:821, 877`) | **`409`** |
| Modificar el diseño de un experimento congelado | `TransicionInvalida` (`platform_service.py:400`) | **`409`** |
| Añadir unidades a un experimento congelado | `TransicionInvalida` (`platform_service.py:429`) | **`409`** |
| Congelar con etiquetas ya leídas | `TransicionInvalida` (`platform_service.py:821`) | **`409`** |
| Llamar a `aplicar_transicion` con una puerta incumplida | `PuertaIncumplida` (`lifecycle.py:431`) | **`409`** |

Está probado: `test_no_se_pueden_leer_etiquetas_sin_congelar` exige `409` y que el
mensaje contenga «congelar»; `test_la_configuracion_congelada_rechaza_cambios`
exige `409` y que contenga «inmutable».

### 5.4 Por qué `ViolacionDeProtocolo`, `ViolacionDePrivacidad` y `ErrorDeContrato` → `422`

Las tres comparten naturaleza distinta: **la petición es comprensible pero viola
una regla del protocolo o del contrato**. Es el dominio de
`422 Unprocessable Entity`.

| Excepción | Archivo real | Qué viola | Ejemplo de mensaje real |
|---|---|---|---|
| `ViolacionDeProtocolo` | `domain/evaluations/circuits.py:50` | Regla del protocolo experimental | `"La categoría INSTITUCIONALIZADO_VERIFICADO exige evidencia verificable de uso real y autoridad competente. No puede asignarse sólo porque el contenido parezca institucionalizable."` |
| | | | `"Una abstención no puede llevar categoría asignada. Registre la abstención sin categoría en lugar de forzar un juicio."` |
| | | | `"El adjudicador no puede intervenir antes de que existan los votos independientes A y B."` |
| `ViolacionDePrivacidad` | `engines/adversarial/privacy.py:45` | Publicación de datos protegidos | `"El artefacto publicaría 3 valores protegidos. La escritura se bloquea."` |
| | | | `"Zona de datos 'ZONA1_IDENTIDAD' no autorizada. Zonas permitidas: ['ZONA2_SEUDONIMIZADA']"` |
| `ErrorDeContrato` | `engines/statistics/contracts.py:51` | Contrato del motor estadístico | `"partición inválida 'ENTRENAMIENTO'; válidas: ('TRAIN', 'VALIDATION', 'TEST', 'TEST_CIEGO')"` |
| | | | `"probabilidad fuera de [0, 1]: 1.5 (unidad 'u1')"` |
| | | | `"PAV sólo puede ajustarse con TRAIN o VALIDATION; se recibió 'TEST'. Ajustar con TEST o TEST_CIEGO invalida la evaluación fuera de muestra."` |
| | | | `"El protocolo prohíbe ajustar una transformación que afecta decisiones usando TEST. Use TRAIN o VALIDATION."` |

> **`ErrorDeContrato` hereda de `ValueError`** (`contracts.py:51`:
> `class ErrorDeContrato(ValueError)`). El orden de los `isinstance` en
> `_manejar` **importa**: `ErrorDeContrato` se comprueba **antes** que
> `ValueError`, de modo que devuelve `422` y no `400`. Si el orden se invirtiera,
> todo error de contrato del motor estadístico degradaría a `400` y se perdería
> la distinción entre «petición inválida» y «contrato del motor violado». Es una
> dependencia frágil y se declara como tal.

### 5.5 Por qué `500` devuelve el mensaje real

`manejador_generico` (`main.py:451-457`) documenta el motivo: **RNF-012**.

```python
@app.exception_handler(Exception)
async def manejador_generico(_peticion: Any, exc: Exception) -> JSONResponse:
    """Devuelve el error real en lugar de un 500 opaco (RNF-012)."""
    return JSONResponse(
        status_code=500,
        content={"detail": f"{type(exc).__name__}: {exc}"},
    )
```

Un `500` opaco impediría diagnosticar. El precio es que el mensaje puede revelar
detalles internos: **en una instancia local de un solo investigador es aceptable;
en un despliegue multiusuario habría que revisarlo.** Es una limitación
declarada.

### 5.6 Cuándo NO se devuelve el código que se esperaría

| Situación | Código esperado | Código real | Motivo |
|---|---:|---:|---|
| Transición no permitida por la máquina de estados | 409 | **200** | Resultado inspeccionable con `permitida: false` |
| Puerta de aceptación incumplida vía `/transicion` | 409 | **200** | Igual que el anterior |
| Compuerta de privacidad bloquea un artefacto | 422 | **200** (`permitido: false`) | La compuerta devuelve un veredicto, no lanza, en su uso consultivo |
| Proyecto en modo real sin autorización | 422 | **422** (Pydantic) o **400** (servicio) | Doble defensa: depende de la vía |

---

## 6. Contrato del motor estadístico

El motor se comunica con el resto de la plataforma **exclusivamente** por
`engines/statistics/contracts.py` (213 líneas). Sustituirlo no debe obligar a
modificar la interfaz, la orquestación ni el dominio.

### 6.1 Entrada: `Observacion`

`contracts.py:125-156`, `@dataclass(frozen=True, slots=True)`:

| Campo | Tipo | Obligatorio | Validación en `__post_init__` |
|---|---|---|---|
| `unidad_id` | `str` | Sí | — |
| `categoria_referencia` | `str \| None` | Sí (puede ser `None`) | — |
| `probabilidad` | `float \| None` | Sí (puede ser `None`) | Si no es `None`: `0.0 <= p <= 1.0` o `ErrorDeContrato` |
| `particion` | `Particion` | Sí | Debe estar en `PARTICIONES_VALIDAS` |
| `flujo` | `str` | No (`"desconocido"`) | — |
| `grupo` | `str \| None` | No | Clave para el bootstrap por grupos |
| `tiempo_segundos` | `float \| None` | No | Coste operacional |
| `tokens` | `int \| None` | No | Coste operacional |
| `llamadas` | `int \| None` | No | Coste operacional |
| `intervencion_humana` | `bool \| None` | No | Coste operacional |

La validación es **dura y temprana**: una probabilidad de `1.5` o una partición
`"ENTRENAMIENTO"` **no entran** al motor. Probado en
`test_probabilidad_fuera_de_rango_es_rechazada` y
`test_particion_invalida_es_rechazada`.

`contracts.py:1-17` declara las tres reglas de diseño de este contrato:

1. La cadena conserva **separados** `p_raw`, `p_bayes`, `p_declarada` y
   `p_corregida`; el motor nunca sustituye un valor por otro automáticamente.
2. Toda métrica binaria declara cuántas unidades evaluó, cuántas excluyó y su
   cobertura. `INDETERMINADO` y `EVIDENCIA_INSUFICIENTE` **no desaparecen en
   silencio**.
3. Ninguna estructura transporta particiones mezcladas: cada resultado declara a
   qué partición pertenece.

### 6.2 Salida: `ResultadoMetrica` con cobertura obligatoria

`contracts.py:191-226`:

| Campo | Tipo | Obligatorio | Nota |
|---|---|---|---|
| `nombre` | `str` | **Sí** | — |
| `valor` | `float \| None` | **Sí** | `None` si no es calculable |
| `particion` | `Particion` | **Sí** | Regla 3 |
| `n` | `int` | **Sí** | n evaluado |
| **`cobertura`** | **`Cobertura`** | **SÍ — sin valor por defecto** | **Es la decisión D-05 hecha contrato** |
| `intervalo_confianza` | `tuple[float, float] \| None` | No | — |
| `metodo_ic` | `str \| None` | No | Declarado explícitamente |
| `motivo_no_calculable` | `str \| None` | No | Obligatorio de facto si `valor is None` |
| `metadatos` | `dict[str, Any]` | No | — |

**`cobertura` es un campo obligatorio del `dataclass`, sin valor por defecto.**
Python obliga a pasarlo: **no existe forma de construir un `ResultadoMetrica`
sin cobertura**. El motor no puede devolver un número sin la información que lo
hace interpretable.

### 6.3 `Cobertura`

`contracts.py:159-188`:

| Campo | Tipo | Cálculo |
|---|---|---|
| `n_total` | `int` | Observaciones en la partición |
| `n_evaluado` | `int` | Con categoría positiva/negativa **y** probabilidad |
| `n_excluido` | `int` | `n_total - n_evaluado` |
| `excluidas_por_categoria` | `dict[str, int]` | Desglose real por categoría |
| `excluidas_por_falta_de_dato` | `int` | Sin categoría o sin probabilidad |
| `cobertura` | **property** | `n_evaluado / n_total`, o `0.0` si `n_total == 0` |

La propiedad `cobertura` trata el caso `n_total == 0` devolviendo `0.0` en lugar
de dividir por cero. Probado en `test_cobertura_sobre_cero_no_divide_por_cero`.

**Cómo se calcula realmente.** `_extraer_pares` (`metrics.py:34-81`) excluye una
observación si: pertenece a otra partición, no tiene categoría de referencia, no
tiene probabilidad, o su categoría no está ni en `positivas` ni en `negativas`.
Cada exclusión se contabiliza. Verificado en
`test_las_categorias_no_clasificables_se_reportan_como_excluidas`: 30 positivos +
30 negativos + 40 `INDETERMINADO` producen `n_total=100`, `n_evaluado=60`,
`n_excluido=40`, `cobertura=0.6`.

### 6.4 La binarización es explícita y nunca silenciosa

`calcular_metricas_binarias` (`metrics.py:444`) **exige** `positivas` y
`negativas`:

```python
if set(positivas) & set(negativas):
    raise ErrorDeContrato(
        "Una categoría no puede ser positiva y negativa a la vez: "
        f"{sorted(set(positivas) & set(negativas))}"
    )
```

El comentario de cabecera de `metrics.py:9-10` lo declara: «El problema de cinco
categorías **NO** se transforma en binario en silencio: la binarización exige una
decisión explícita del llamador.»

En la API, `POST /api/estadistica/corp` obtiene `positivas` y `negativas` de la
**polaridad declarada** en `Categoria` (`platform_service.py:996-1001`) y si no
las hay **falla** en lugar de inventarlas:

```python
if not positivas or not negativas:
    raise ValueError(
        "El experimento no declara categorías positivas y negativas. "
        "Una métrica binaria exige una binarización explícita; el motor "
        "no la inventa."
    )
```

### 6.5 Otras estructuras del contrato

| Estructura | Línea | Papel |
|---|---:|---|
| `CadenaProbabilistica` | 60 | Cuatro probabilidades separadas; valida `[0,1]` |
| `TrazabilidadTransformacion` | 91 | Finalidad, partición de ajuste y datos consumidos; **prohíbe `TEST`** en transformaciones que afectan decisiones |
| `AlertaDegeneracion` | 229 | Alerta que **no modifica datos**: marca, explica y exige evaluación |
| `validar_categorias_conocidas` | 249 | Impide mezclar `SINTETICO_NO_INSTITUCIONAL` con la taxonomía real |
| `ErrorDeContrato` | 51 | Excepción de frontera; **hereda de `ValueError`** |

**`TrazabilidadTransformacion.__post_init__`** (`contracts.py:107-117`) hace
cumplir la disciplina de particiones en dos reglas duras:

```python
if self.afecta_decisiones and self.particion_ajuste is None:
    raise ErrorDeContrato(
        "Una transformación que afecta decisiones debe declarar su "
        "partición de ajuste."
    )
if "TEST" in self.datos_consumidos and self.afecta_decisiones:
    raise ErrorDeContrato(
        "El protocolo prohíbe ajustar una transformación que afecta "
        "decisiones usando TEST. Use TRAIN o VALIDATION."
    )
```

---

## 7. OpenAPI

### 7.1 Disponibilidad verificada

| Recurso | Ruta | Estado verificado |
|---|---|---|
| Swagger UI | **`/docs`** | `HTTP 200`, sirve HTML con la referencia a Swagger |
| Esquema OpenAPI | **`/openapi.json`** | `HTTP 200`, **25 plantillas de ruta**, 26 operaciones |
| ReDoc | `/redoc` | Provisto por FastAPI por defecto (**no verificado en ejecución**) |

Ambos se generan automáticamente: `FastAPI(...)` en `main.py:51-59` declara
`title`, `description` y `version`, y de ahí se derivan.

### 7.2 Metadatos del esquema

```json
{
  "info": {
    "title": "Plataforma de Validación Experimental de Tesis",
    "description": "Plataforma web configurable para diseñar, ejecutar y validar experimentalmente arquitecturas de discernimiento con agentes de IA y evaluación CORP. Todos los datos de demostración son sintéticos.",
    "version": "0.1.0"
  }
}
```

### 7.3 Etiquetas (`tags`) declaradas

`auditoría`, `sistema`, `proyectos`, `experimentos`, `contenido`, `flujos`,
`particiones`, `ejecución`, `adversarial`, `privacidad`, `estadística`, `tesis`.
**Diez de ellas llevan tilde** —`auditoría`, `ejecución`, `estadística`— y son
identificadores usados tal cual: no se traducen ni se normalizan.

### 7.4 Qué NO aparece en OpenAPI

| Elemento | Motivo |
|---|---|
| `GET /` | `include_in_schema=False` (`main.py:436`) |
| `/estaticos/*` | Es un `StaticFiles` montado, no una ruta documentada |
| Los esquemas de §3.11 | Declarados pero no referenciados por ninguna ruta: **no aparecen** en `components.schemas` |

### 7.5 Limitación declarada de la documentación automática

OpenAPI documenta con precisión los contratos **Pydantic**. Para las rutas cuyo
cuerpo es un `dict[str, Any]` libre —`/diseno` y `/ejecutar`— o cuyo retorno es un
`dict` construido en línea **sin `response_model`**, el esquema es **pobre o
vacío**: no describe las claves reales. Se listan para que el consumidor lo sepa:

| Ruta | Entrada en OpenAPI | Salida en OpenAPI |
|---|---|---|
| `POST /api/experimentos/{id}/diseno` | `object` libre | Sin `response_model` |
| `POST /api/experimentos/{id}/ejecutar` | `object` libre | Sin `response_model` |
| `GET /api/panel` | — | Sin `response_model` |
| `GET /api/auditoria/verificar` | — | Sin `response_model` |
| `POST /api/adversarial/*` | **Sí, tipada** | Sin `response_model` |
| `POST /api/estadistica/*` | **Sí, tipada** | Sin `response_model` |
| `POST /api/tesis/{id}/construir` | — | Sin `response_model` |

> **Contraste honesto.** Solo **`/api/salud`** declara `response_model`
> (`S.SaludSalida`, `main.py:110`). Las demás rutas devuelven diccionarios
> construidos a mano. La **entrada** está fuertemente tipada; la **salida** está
> documentada en este documento, no en el esquema. Es una deuda técnica real y se
> declara en `docs/04_ARQUITECTURA_FUNCIONAL.md` §8.

---

## 8. Reglas transversales de los contratos

| # | Regla | Dónde se aplica | Verificación |
|---:|---|---|---|
| 1 | Los límites se declaran con `Field(...)` | `ProyectoCrear`, `UnidadSinteticaSolicitud`, `CORPSolicitud`, etc. | `n_unidades` ∈ `[10, 50000]`; `n_categorias` ∈ `[2, 5]`; `n_replicas_bootstrap >= 100`; `n_replicas >= 100`; `temperatura` ∈ `[0, 2]` |
| 2 | Los enums se declaran con `Literal` | `modo_datos`, `clasificacion`, `polaridad`, `particion` | Un valor fuera del `Literal` produce `422` de Pydantic |
| 3 | La coherencia entre campos se valida en el contrato | `ProyectoCrear._coherente` | `REAL_AUTORIZADO` exige `autorizacion_datos_reales` |
| 4 | Las excepciones de dominio se traducen en un solo lugar | `_manejar` | §5.2 |
| 5 | El error real se devuelve, nunca uno genérico | `_manejar` y `manejador_generico` | RNF-012 |
| 6 | Las reglas del protocolo se defienden **dos veces** | Pydantic y servicio | Ej.: datos reales sin autorización → `422` y `400` |
| 7 | Los identificadores de ruta son `str` sin patrón | 6 rutas | Un `experimento_id` inexistente produce `400`, no `404` |

> **Nota sobre el `404`.** La API **no devuelve `404`** para recursos
> inexistentes: `_obtener_exp` (`platform_service.py:248`) lanza `ValueError`,
> que se traduce a `400`. Es coherente con la ausencia de RBAC y de recursos
> públicos, pero difiere del uso habitual de REST. Se declara.

---

## 9. Cómo verificar este documento

```powershell
# 1. Las 26 operaciones y las 25 plantillas
python -c "import sys; sys.path.insert(0,'.'); from app.backend.main import app; e=app.openapi(); print('paths', len(e['paths']), 'ops', sum(len(v) for v in e['paths'].values()))"

# 2. /docs y /openapi.json disponibles
python -c "import sys,os,tempfile; sys.path.insert(0,'.'); os.environ['PLATAFORMA_BD']=tempfile.mktemp(suffix='.db'); from fastapi.testclient import TestClient; from app.backend.main import app; c=TestClient(app); print(c.get('/docs').status_code, c.get('/openapi.json').status_code)"

# 3. Que ResultadoMetrica no se puede construir sin cobertura
python -c "import sys; sys.path.insert(0,'.'); from engines.statistics.contracts import ResultadoMetrica; ResultadoMetrica(nombre='x', valor=1.0, particion='TEST', n=1)"

# 4. La suite completa (301 pruebas)
python -m pytest -q
```

El comando 3 **debe fallar** con `TypeError` por el argumento `cobertura`
faltante: es la demostración de que la cobertura es obligatoria, no opcional.
