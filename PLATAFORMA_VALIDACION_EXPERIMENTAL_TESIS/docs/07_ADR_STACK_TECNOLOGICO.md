# 07 — ADR: Registro de decisiones de arquitectura del stack tecnológico

**Proyecto:** Plataforma de Validación Experimental de Tesis
**Fecha:** 2026-12-07
**Estado:** vigente
**Idioma:** es-CO
**Formato:** Architecture Decision Record (ADR)
**Decisiones relacionadas:** D-10 y sus seis componentes
(`docs/03_DECISIONES_ARQUITECTURA.md` §10). Este documento las desarrolla en
formato ADR completo con las alternativas rechazadas.

**Este documento NO declara BATCH 9.** BATCH 9 no existe (D-07).

---

## 0. Contexto: entorno verificado

Medido por ejecución el **2026-12-07** sobre **Windows 11**. Cada versión de esta
tabla se obtuvo con `python --version` y con la lectura del atributo `__version__`
de cada paquete.

| Herramienta / paquete | Versión verificada | Comando de verificación |
|---|---|---|
| **Python** | **3.14.0** | `python --version` |
| **FastAPI** | **0.129.1** | `fastapi.__version__` |
| **SQLAlchemy** | **2.0.50** | `sqlalchemy.__version__` |
| **uvicorn** | **0.41.0** | `uvicorn.__version__` |
| **pydantic** | **2.12.5** | `pydantic.VERSION` |
| **numpy** | **2.4.2** | `numpy.__version__` |
| **scipy** | **1.17.0** | `scipy.__version__` |
| **pytest** | **9.0.3** | `pytest.__version__` |
| pandas | 3.0.0 | `pandas.__version__` |
| pydantic-settings | 2.14.1 | `requirements.txt:12` |
| Jinja2 | 3.1.6 | `requirements.txt:14` |
| scikit-learn | 1.8.0 | `requirements.txt:22` |
| matplotlib | 3.10.8 | `requirements.txt:26` |
| openpyxl | 3.1.5 | `requirements.txt:27` |
| **Node.js** | **v24.11.1** | `node --version` |
| **`pnpm`** | **NO INSTALADO** | `Get-Command pnpm` → **sin resultado** |
| Sistema operativo | **Windows 11** | — |

### 0.1 El hecho que condiciona la decisión de frontend

**`pnpm` no está instalado.** Se verificó con `Get-Command pnpm`: **no devuelve
ninguna ruta**. Node.js v24.11.1 **sí** está disponible, pero un gestor de
paquetes de Node **no**.

### 0.2 La restricción que condiciona todo el stack

**RNF-014** exige que la plataforma ejecute el recorrido completo **sin servicios
externos**, en local. Y el **§9 de la especificación** prohíbe introducir
infraestructura sin necesidad demostrada.

Estas dos restricciones, más el hallazgo **H-01** (el diseño rector de V8
justifica por escrito *no* construir una plataforma), fijan el criterio rector de
todas las decisiones siguientes: **el stack debe ser el mínimo que demuestre el
recorrido completo en una máquina Windows, sin red y sin infraestructura.**

### 0.3 El contraste con el proyecto de origen (V8)

| Aspecto | V8 | Esta plataforma | Decisión |
|---|---|---|---|
| Declaración de dependencias | **Ningún archivo** las declara; versiones solo en un comentario | `requirements.txt` con versiones exactas | RNF-005 |
| Pruebas | `unittest` con conteos hardcodeados (`verificar_todo.py:18-33`) | `pytest` sin conteos fijos | ADR-005 |
| Import de módulos | `sys.path.insert` (`integracion.py:23-39`) | Paquete instalable | D-06 |
| Persistencia | SQLite efímero por corrida | SQLite vía SQLAlchemy, esquema versionado | ADR-002 |
| Interfaz | `NO_EXISTE` | HTML + CSS + JS sin build | ADR-003 |
| Backend | `NO_EXISTE` (0 coincidencias de `fastapi`/`flask`/`uvicorn`) | FastAPI + uvicorn | ADR-001 |
| Contenedores / nube | `NO_EXISTE` | **Prohibidos en la primera versión** | §0.4 |
| CI/CD, linting | `08_QA\` **vacío** | No introducidos | §0.4 |
| `scipy` | **Ausente** en su entorno (`estadistica_exacta.py:9-13`) | **Presente 1.17.0**, usado como segundo oráculo | ADR-004 |

### 0.4 Qué NO se introdujo y por qué

Instrucción **explícita** del §9 de la especificación y de RNF-014. No es una
omisión: es una decisión con motivo.

| Elemento NO introducido | Por qué se excluyó | Qué se usa en su lugar |
|---|---|---|
| **Docker** | RNF-014 exige ejecución local sin infraestructura. Un contenedor añade una dependencia del sistema operativo y un paso de construcción que la plataforma no necesita para demostrar el recorrido. El §9 prohíbe introducir infraestructura sin necesidad demostrada | `pip install -r requirements.txt` + un comando de uvicorn |
| **Nube** (cualquier proveedor) | Contradice RNF-014 de forma directa: la demostración debe funcionar **sin red**. Además, los datos reales no están autorizados (`REQ-01`), y subir datos a un tercero agravaría el riesgo R-01 (fuga de PII) | Ejecución en `localhost` |
| **Colas de mensajes** (Celery, RabbitMQ, Redis) | El volumen verificado del proyecto de origen es de **90 trayectorias y 30 registros** (`ARQUITECTURA.md:439-440`). Una cola para ese volumen es infraestructura sin necesidad demostrada. La ejecución de las cuatro modalidades sobre 600 unidades ocurre **en proceso** y el paso 11 de `demostracion_integral.py` la completa en segundos | Ejecución síncrona dentro de la petición HTTP |
| **Base de datos distribuida** | Mismo motivo. La coherencia de la cadena de auditoría y la inmutabilidad estructural se demuestran igual en un motor local, y una base distribuida introduce problemas de consenso y de transacción que no aportan a la validación metodológica | SQLite local con WAL |
| **Autenticación / RBAC** | No estaba en el alcance declarado de la primera versión. La plataforma es una herramienta de un investigador en su máquina | Sin control de acceso (limitación declarada en `docs/04` §8) |
| **CI/CD y linting** | RNF-014 y §9. La verificación se hace con `pytest` (301 pruebas) y con `scripts/demostracion_integral.py` (26 pasos), ambos ejecutables localmente | Verificación local reproducible |

> **Consecuencia verificable de D-10** (§10 de `03_DECISIONES_ARQUITECTURA.md`):
> `pip install -r requirements.txt` más un comando deben bastar para levantar la
> plataforma en Windows 11. **Si eso no se cumple, la decisión falla.**

---

## ADR-001 — Backend: FastAPI frente a Flask y Django

| Campo | Valor |
|---|---|
| **ID** | ADR-001 |
| **Título** | FastAPI como framework del backend |
| **Estado** | **ACEPTADA** |
| **Fecha** | 2026-12-07 |
| **Requisitos** | RNF-006, RNF-012, RNF-014, §8, §19 |
| **Decisión relacionada** | D-10.1 |

### Contexto

La plataforma necesita exponer (a) los contratos estadísticos con validación
ejecutable, (b) el ciclo de vida del experimento con puertas de aceptación
bloqueantes, y (c) documentación automática de los contratos. El §8 y el §19 de
la especificación exigen **contratos tipados** —no JSON Schema suelto—, y el
proyecto de origen tenía exactamente el defecto contrario: `ESQUEMAS_V2.json` era
un documento que **podía divergir del código sin que nada fallara**.

### Decisión

**Python 3.14 + FastAPI 0.129.1 + uvicorn 0.41.0**, con **Pydantic 2.12.5** como
motor de validación de los contratos.

### Consecuencias positivas

| # | Consecuencia | Evidencia real |
|---:|---|---|
| 1 | **Tipado con Pydantic en los contratos**, que es lo que §8 y §19 exigen | `app/api/schemas.py`, 287 líneas, **todos** los esquemas son `BaseModel` |
| 2 | **OpenAPI automático** para documentar los contratos | `/docs` y `/openapi.json` en `HTTP 200`; 25 plantillas, 26 operaciones |
| 3 | **Validación que se ejecuta en cada petición** | `ProyectoCrear._coherente` (`schemas.py:34`) rechaza `REAL_AUTORIZADO` sin autorización con `422`, verificado en ejecución |
| 4 | **Traducción centralizada de excepciones a códigos HTTP** | `_manejar` (`main.py:83`) y `manejador_generico` (`main.py:451`) |
| 5 | **Ejecución local sin infraestructura** | `python -m uvicorn app.backend.main:app --reload`; RNF-014 |
| 6 | **`TestClient` permite probar exactamente lo que se sirve** | `tests/integration/test_api.py` prueba contra la app real, no contra dobles |
| 7 | **Sirve la interfaz y los estáticos del propio backend** | `HTMLResponse` en `/` y `StaticFiles` montado en `/estaticos` |
| 8 | **Verificación de dependencia inyectada** | `Depends`, con `dependency_overrides` que permite aislar la base de datos por prueba |

### Consecuencias negativas

| # | Consecuencia | Mitigación real |
|---:|---|---|
| 1 | **La mayoría de las rutas no declara `response_model`**: la salida está documentada en el código, no en OpenAPI | Solo `/api/salud` lo declara. **Deuda técnica declarada** en `docs/06` §7.5 |
| 2 | **Pydantic v2 tiene diferencias de API con v1** | El proyecto se escribió directamente en v2; no hay código heredado |
| 3 | **El `500` devuelve el mensaje real (RNF-012)**, lo que puede revelar detalles internos | Aceptable en local de un investigador; **a revisar si se despliega multiusuario** |
| 4 | **No devuelve `404`** para recursos inexistentes: `ValueError` → `400` | Comportamiento declarado en `docs/06` §8 |
| 5 | **El orden de los `isinstance` en `_manejar` es frágil** | `ErrorDeContrato` hereda de `ValueError`: si el orden se invierte, todo error de contrato degrada a `400`. Declarado en `docs/06` §5.4 |
| 6 | Atar el backend a FastAPI dificulta cambiar de framework | Los contratos están aislados en `schemas.py` y la lógica en el servicio |

### Alternativas consideradas y por qué se rechazaron

| Alternativa | Por qué se rechazó |
|---|---|
| **Flask** | **No trae validación de contratos ni OpenAPI de serie.** Habría exigido añadir Flask-RESTX o Marshmallow y escribir el esquema OpenAPI a mano. Eso reproduce el defecto de V8: un esquema que puede divergir del código. La validación **ejecutable** es precisamente lo que §8 exige, y en Flask es un añadido, no una propiedad del framework |
| **Django** | **Demasiado peso para el problema.** Trae ORM propio, panel de administración, sistema de plantillas, autenticación y migraciones. La plataforma necesita un ORM con control explícito del esquema (para los disparadores append-only) y **no** necesita panel de administración. Además, Django impondría su ORM, y la decisión de persistencia (ADR-002) exige control directo del DDL para instalar disparadores con nombre verificable. Django no aporta nada a RNF-014 y añade superficie |
| **FastAPI sin Pydantic** (dicts libres) | Rechazado por el mismo motivo que llevó a `ErrorDeContrato`: sin validación ejecutable, un contrato es un comentario. Y el proyecto de origen ya demostró ese fallo |
| **Un framework en otro lenguaje** (Node/Express) | El motor estadístico está en Python (`numpy`, `scipy`) y **`pnpm` no está instalado**. Separar backend y motor en dos lenguajes añadiría un límite de proceso que RNF-014 y §9 no justifican |

### Consecuencia verificable

`GET /docs` y `GET /openapi.json` responden `HTTP 200`, y una petición con
`modo_datos="REAL_AUTORIZADO"` sin autorización responde `422` **con el mensaje
que explica la regla**, no con un error genérico.

---

## ADR-002 — Persistencia: SQLite frente a PostgreSQL

| Campo | Valor |
|---|---|
| **ID** | ADR-002 |
| **Título** | SQLite como motor de persistencia de la primera versión |
| **Estado** | **ACEPTADA** |
| **Fecha** | 2026-12-07 |
| **Requisitos** | RNF-014, RF-067, RF-084, RF-111, §7 |
| **Decisión relacionada** | D-10.2 |

### Contexto

La plataforma necesita persistir 24 entidades, y sobre todo necesita **tres
propiedades que no son negociables**:

1. **Inmutabilidad estructural** de cuatro tablas (`evaluacion`,
   `adjudicacion`, `prediccion`, `evento_auditoria`). El motivo es un hallazgo
   verificado: **`ADV-R03-06`** encontró una copia de respaldo con **16
   adjudicaciones reales** frente a un registro oficial de **0 bytes**.
2. **Una unidad no puede estar en dos particiones** (RF-084), garantizado por
   clave primaria.
3. **Ejecución local sin servicios externos** (RNF-014).

### Decisión

**SQLite** vía **SQLAlchemy 2.0.50** con **DDL versionado propio**. La migración a
PostgreSQL queda como **ruta declarada**, no como requisito.

### Consecuencias positivas

| # | Consecuencia | Evidencia real |
|---:|---|---|
| 1 | **Cero infraestructura**: un archivo en disco | `data/database/plataforma.db`; RNF-014 |
| 2 | **Los disparadores append-only son posibles y verificables** | 8 disparadores (`trg_<tabla>_no_update/_no_delete`) auditables vía `sqlite_master` con `verificar_append_only()` |
| 3 | **La PK de `asignacion_particion` impide la doble pertenencia** | `unidad_id` como PK simple (`db_models.py:564`) |
| 4 | **Integridad referencial real, no decorativa** | `PRAGMA foreign_keys=ON` en cada conexión (`database.py:60`) |
| 5 | **Lectura mientras se escribe** | `PRAGMA journal_mode=WAL`, «útil cuando la interfaz consulta resultados durante una ejecución» |
| 6 | **Las pruebas se aíslan trivialmente** | `crear_motor(tmp_path / "api.db")`; ninguna prueba toca los datos de trabajo |
| 7 | **La base de datos es sustituible sin tocar el código** | `PLATAFORMA_BD` (entorno) y `_fabrica` como punto de sustitución |
| 8 | **Portabilidad del modelo**: menos trabajo de migración | 24 entidades, 9 índices y 10 restricciones se traducen 1:1 |

### Consecuencias negativas

| # | Consecuencia | Estado |
|---:|---|---|
| 1 | **Un solo escritor** (WAL permite lectores concurrentes, no escritores) | Aceptable para un investigador en local; limitante en multiusuario |
| 2 | **`JSON` se almacena como texto**, sin indexación GIN ni operadores de consulta | Los JSON se leen completos, no se consultan por dentro |
| 3 | **Sin herramienta de migración de esquema** (no hay Alembic) | El esquema se crea con `create_all`; un cambio de columna exigiría trabajo manual |
| 4 | **Los tipos no se validan estrictamente**: `VARCHAR(n)` no aplica | `String(512)` no limita de verdad en SQLite |
| 5 | **Sin tipos con zona horaria** | `DateTime` sin `timezone=True`; `_ahora()` devuelve UTC pero la columna no guarda la zona |
| 6 | **La migración a PostgreSQL no se ha ejecutado ni probado** | `NO_VERIFICADO`; los 8 pasos de trabajo están en `docs/05` §7.3 |
| 7 | **Si el motor no soporta disparadores, la protección degrada en silencio** | El `except Exception: pass` de `_al_crear_esquema` (`db_models.py:772`) no avisa |

### Alternativas consideradas y por qué se rechazaron

| Alternativa | Por qué se rechazó |
|---|---|
| **PostgreSQL desde el inicio** | **Contradice RNF-014.** Exigiría instalar y administrar un servidor de base de datos para que un investigador ejecute una demostración en su portátil. El §9 prohíbe introducir infraestructura sin necesidad demostrada, y aquí la necesidad no está demostrada: el volumen verificado es de **90 trayectorias y 30 registros**. Se adopta como **ruta de evolución**, no como requisito |
| **Archivos versionados con hash** (lo que el diseño rector de V8 proponía) | Es lo que `ARQUITECTURA.md:439-440` defiende: «Archivos versionados con hash bastan y son más auditables». **Se rechaza para esta plataforma, y la tensión se declara (D-01).** Motivo técnico: los archivos no dan **consulta relacional** (RF-093 exige unir por `unidad_id`), no dan **unicidad por clave primaria** (RF-084) y no dan **inmutabilidad a nivel de motor** (RF-111). Motivo metodológico: el propio V8 sufrió `ADV-R03-06`, donde un registro oficial quedó en 0 bytes junto a una copia con 16 adjudicaciones |
| **MongoDB u otra base documental** | Habría permitido guardar todo como documentos JSON, que es **exactamente lo que el §7 prohíbe**: «No debe implementarse todo como un único JSON». Y perdería la PK que garantiza RF-084 |
| **Un ORM distinto de SQLAlchemy** (Peewee, Tortoise) | SQLAlchemy 2.0.50 ya estaba disponible y verificado, su estilo `DeclarativeBase` + `Mapped[...]` da tipado estático, y permite `exec_driver_sql` para los disparadores. Cambiar de ORM añadiría trabajo sin resolver ningún problema |
| **SQLite sin ORM** (DDL a mano) | Se pierde la portabilidad del modelo hacia PostgreSQL, que es la ruta de evolución declarada. El ORM es lo que hace que **24 entidades, 9 índices y 10 restricciones** se traduzcan 1:1 |

### Consecuencia verificable

`verificar_append_only(motor, tabla)` devuelve `veredicto="PASA"` para las cuatro
tablas, y `scripts/demostracion_integral.py` paso 13 lo comprueba en las cuatro.

---

## ADR-003 — Frontend: sin compilación frente a React/Vite

| Campo | Valor |
|---|---|
| **ID** | ADR-003 |
| **Título** | Frontend HTML + CSS + JavaScript servido por el backend, sin paso de compilación |
| **Estado** | **ACEPTADA** |
| **Fecha** | 2026-12-07 |
| **Requisitos** | RNF-014, §9, D-01 |
| **Decisión relacionada** | D-10.4 |

### Contexto

La plataforma necesita una **interfaz operativa real** de 8 vistas. Y hay dos
hechos que **deciden** la elección:

1. **`pnpm` no está instalado.** Verificado con `Get-Command pnpm`: sin
   resultado. Node.js v24.11.1 sí está, pero el gestor de paquetes no.
2. **El §9 prohíbe introducir infraestructura sin necesidad demostrada**, y
   **RNF-014** exige ejecución local sin infraestructura.

### Decisión

**HTML + CSS + JavaScript servidos por el propio backend, sin paso de
compilación.** Jinja2 3.1.6 sirve la plantilla; `StaticFiles` sirve los estáticos.

### El motivo decisivo, enunciado sin ambigüedad

**Un build de React exigiría instalar un gestor de paquetes ausente.** Para
construir el frontend habría que:

1. Instalar `pnpm` (o `npm`) — un **gestor de paquetes que no está** en el
   entorno verificado.
2. Declarar un `package.json` con dependencias (`react`, `react-dom`, `vite`…).
3. Añadir un **paso de compilación** al arranque: ya no bastaría
   `pip install` + un comando.
4. Producir artefactos compilados que habría que **versionar o reconstruir**,
   rompiendo el criterio de éxito de D-10: «`pip install -r requirements.txt` +
   un comando deben bastar para levantar la plataforma».

**RNF-014 exige ejecución local sin infraestructura.** Un frontend compilado
introduce una cadena de herramientas de Node que la plataforma **no necesita**
para demostrar el recorrido experimental. El §9 lo prohíbe expresamente.

Además, la interfaz **no es el objeto de la validación metodológica**: es el
instrumento para operar el experimento. Construirla con una cadena de
herramientas que hay que instalar primero agravaría la tensión del hallazgo
**H-01** —el diseño rector de V8 sostiene que «un panel no produce ninguna medida
del rector §8»— en lugar de resolverla. Una interfaz que funciona sin instalar
nada **demuestra** que el recorrido es ejecutable en local; una que exige `pnpm`
lo **afirma sin demostrarlo**.

### Consecuencias positivas

| # | Consecuencia | Evidencia real |
|---:|---|---|
| 1 | **Cero instalación adicional**: funciona con lo que ya está | `index.html`, `app.js`, `estilos.css` se sirven directamente |
| 2 | **El criterio de éxito de D-10 se cumple** | `pip install -r requirements.txt` + `python -m uvicorn app.backend.main:app` |
| 3 | **Sin artefactos compilados que versionar** | 215 + 453 + 136 = **804 líneas** de interfaz en el repositorio |
| 4 | **La interfaz se prueba con el mismo `TestClient` que la API** | `test_la_interfaz_web_se_sirve` y `test_los_estaticos_se_sirven` verifican `/`, `/estaticos/app.js` y `/estaticos/estilos.css` |
| 5 | **8 vistas operativas reales** | Panel, Proyectos, Contenidos, Flujos, Particiones, Adversarial, Estadística, Tesis |
| 6 | **Si el directorio de plantillas no existe, hay respaldo** | `LEER_INDEX()` (`main.py:441`) devuelve HTML mínimo que remite a `/docs` |
| 7 | **El aviso de modo sintético es visible de extremo a extremo** | `div.aviso-sintetico` en `index.html:21-25` |
| 8 | **Los estáticos se montan solo si existen** | `if DIRECTORIO_ESTATICOS.exists()` (`main.py:61`) |

### Consecuencias negativas

| # | Consecuencia | Mitigación |
|---:|---|---|
| 1 | **Sin componentes reutilizables ni estado reactivo** | 453 líneas de JS imperativo; manejable para 8 vistas |
| 2 | **Sin verificación de tipos en el cliente** | La validación real está en el servidor (Pydantic); el cliente es una capa de presentación |
| 3 | **Sin empaquetado ni minificación** | El volumen lo hace innecesario; el backend es local |
| 4 | **La interfaz no se prueba con un navegador real** | Las pruebas verifican que se **sirve** (`HTTP 200` y contenido esperado), **no** que el JavaScript funcione. **Limitación declarada** |
| 5 | Sin recarga en caliente del cliente | `--reload` de uvicorn recarga el backend; el JS se recarga con F5 |
| 6 | **El `index.html` se sirve con `HTMLResponse` leyendo del disco**, sin caché | `LEER_INDEX()` lee el archivo en cada petición: irrelevante a esta escala |

### Alternativas consideradas y por qué se rechazaron

| Alternativa | Por qué se rechazó |
|---|---|
| **React + Vite** | **Exige `pnpm`, que no está instalado.** Motivo decisivo. Añadiría un gestor de paquetes ausente, un `package.json`, un paso de compilación y artefactos que versionar. Viola RNF-014 y §9. La interfaz **no** necesita estado reactivo complejo: son formularios que llaman a la API y muestran JSON |
| **Vue + Vite** | Mismo motivo: exige un gestor de paquetes de Node y un paso de compilación |
| **Svelte / SvelteKit** | Mismo motivo, agravado: SvelteKit añade enrutado del lado del servidor que duplicaría el del backend |
| **HTMX o Alpine.js desde CDN** | **Exige red en tiempo de ejecución**, lo que **viola RNF-014** de forma directa. La plataforma debe funcionar sin conexión |
| **Un `package.json` con `npm`** (en lugar de `pnpm`) | `npm` viene con Node.js, así que técnicamente sería posible. Se rechaza igualmente porque (a) el §9 prohíbe introducir infraestructura sin necesidad demostrada, y (b) introduce un paso de compilación que rompe el criterio de éxito de D-10. **La ausencia de `pnpm` es el síntoma; la causa es que el paso de compilación no está justificado** |
| **Jinja2 con renderizado del lado del servidor para todo** | Se usa Jinja2 **solo** para servir la plantilla; la interacción va por `fetch` a la API JSON. Renderizar todo en el servidor obligaría a recargar la página en cada operación y dificultaría mostrar el detalle de las condiciones de puerta |
| **Documentación sin interfaz** (solo Swagger) | La especificación exige una **interfaz operativa real**. El panel de condiciones incumplidas y el caso positivo de PII son operaciones que el investigador debe poder ejecutar |

### Consecuencia verificable

`python -m uvicorn app.backend.main:app` + abrir `http://127.0.0.1:8000` sirve la
interfaz **sin haber instalado ningún gestor de paquetes de Node**. Probado:
`test_la_interfaz_web_se_sirve` y `test_los_estaticos_se_sirven`.

---

## ADR-004 — Motor estadístico propio frente a scipy como dependencia principal

| Campo | Valor |
|---|---|
| **ID** | ADR-004 |
| **Título** | Motor estadístico propio, con scipy como segundo oráculo en pruebas |
| **Estado** | **ACEPTADA** |
| **Fecha** | 2026-12-07 |
| **Requisitos** | RNF-006, D-05, D-08 |
| **Decisiones relacionadas** | D-06, D-10.3 |

### Contexto

El motor debe calcular AUC-ROC, Brier, LogLoss, ECE, MCE, descomposición de
Murphy, kappa, PAV isotónica, intervalos de confianza y bootstrap por grupos. Y
debe hacerlo cumpliendo **D-05**: toda métrica binaria viaja con su cobertura.

Hay un hecho del entorno que **abre** una posibilidad que el proyecto de origen no
tenía: **scipy 1.17.0 sí está disponible**. En V8 no lo estaba, y por eso
`estadistica_exacta.py` reimplementaba a mano lo que scipy haría (decisión
documentada en su cabecera `:9-13`).

### Decisión

**Motor estadístico propio** sobre `numpy`, expuesto como **paquete independiente
sin dependencias del dominio**. **`scipy` se usa como SEGUNDO ORÁCULO en las
pruebas**, no como dependencia del cálculo principal.

### Consecuencias positivas

| # | Consecuencia | Evidencia real |
|---:|---|---|
| 1 | **Auditabilidad línea por línea** | `auc_roc` (`metrics.py:105`) implementa el estadístico de Mann-Whitney con empates a 0,5 **explícitamente**, «sin depender de scikit-learn para que el motor sea auditable línea por línea» |
| 2 | **Contraste contra un segundo oráculo independiente** | `test_coincide_con_sklearn` compara con `roc_auc_score` (`abs=1e-9`) para 3 semillas; `test_kappa_coincide_con_sklearn` con `cohen_kappa_score` |
| 3 | **El motor hace cumplir contratos que scipy no conoce** | `ResultadoMetrica` exige `Cobertura`; verificado: `TypeError: missing 1 required positional argument: 'cobertura'` |
| 4 | **Disciplina de particiones imposible de expresar con scipy** | `ajustar_pav` **rechaza** `TEST`; `derivar_umbral` **rechaza** toda partición distinta de `VALIDATION` |
| 5 | **`engines` no depende de `domain` ni de `app`** | RD-1 de `docs/04` §1.1 |
| 6 | **Sustituir el motor no obliga a tocar la interfaz** | La frontera es `contracts.py` (213 líneas) |
| 7 | **El sesgo de muestra finita se corrige** | `informacion_mutua_condicional_corregida` (`controls.py:155`), con prueba que demuestra que el crudo **sí** está sesgado |
| 8 | **Sin dependencia obligatoria de un proveedor** | `numpy` es la única dependencia de cálculo |

### Consecuencias negativas

| # | Consecuencia | Mitigación |
|---:|---|---|
| 1 | **Hay que mantener y probar el motor** | 301 pruebas, de las cuales 605 líneas son `test_motor_estadistico.py` |
| 2 | **Riesgo de error numérico propio** | Mitigado por el contraste con scipy y scikit-learn |
| 3 | **El motor no cubre la estadística que sí trae scipy** (R, McNemar, Fisher, Wilcoxon, Clopper-Pearson) | **`NO_IMPLEMENTADO`**: los valores de referencia publicados de V8 **no se han incorporado aún como pruebas** (D-06 lo prevé) |
| 4 | **`bcai` está marcado como aproximado** | `uncertainty.py:195`: `metodo_ic = "bcai_aprox"`, y la implementación no aplica la aceleración por jackknife completa |
| 5 | **Reimplementar tiene coste de oportunidad** | Aceptado: la auditabilidad es un requisito metodológico, no una preferencia |
| 6 | `scipy` está declarado en `requirements.txt` aunque el cálculo principal no lo use | Se declara explícitamente su papel: «se usa como SEGUNDO ORÁCULO independiente en las pruebas, no como dependencia del cálculo principal» (`requirements.txt:17-19`) |

### Alternativas consideradas y por qué se rechazaron

| Alternativa | Por qué se rechazó |
|---|---|
| **scipy como dependencia principal del cálculo** | **No permitiría hacer cumplir los contratos del protocolo.** scipy calcula `roc_auc_score`; **no** exige que la métrica venga con su cobertura, **no** impide ajustar con `TEST` y **no** distingue una categoría no clasificable de una negativa. D-05 y la disciplina de particiones son requisitos del protocolo, no de una librería. Además, el resultado sería menos auditable: el defecto `ADV-R03-08` —kappa binaria 1,0 con 204 discrepancias— no se corrige con una librería mejor, se corrige **exigiendo la cobertura** |
| **scikit-learn como motor** | Trae `roc_auc_score` y `cohen_kappa_score`, pero impone su propia estructura de datos y **no permite expresar `Cobertura` como campo obligatorio**. Se usa **como oráculo en las pruebas** (que es donde aporta: contraste independiente) y no como motor |
| **Copiar los módulos verificados de V8** | Es la alternativa que D-06 **explícitamente rechaza**. Copiarlos arrastraría **113 rutas absolutas incrustadas**, imports por `sys.path.insert` (`integracion.py:23-39`) y duplicación masiva. La ruta correcta es la tercera: **reimplementar con oráculo** |
| **Reimplementar sin oráculo** | Desperdiciaría el activo más valioso y verificable del proyecto. Sin contraste, un error numérico propio pasaría inadvertido. Por eso `scipy` está presente: **como oráculo, no como motor** |
| **`statsmodels`** | Añade otra dependencia y su API está orientada a modelos, no a métricas de calibración con contrato de cobertura |

### Consecuencia verificable

`auc_roc` propio coincide con `roc_auc_score` de scikit-learn con `abs=1e-9` en
tres semillas, **y** `ResultadoMetrica` **no se puede construir** sin el objeto
`Cobertura`.

---

## ADR-005 — Pruebas: pytest frente a unittest

| Campo | Valor |
|---|---|
| **ID** | ADR-005 |
| **Título** | pytest como marco de pruebas, sustituyendo el `unittest` con conteos hardcodeados de V8 |
| **Estado** | **ACEPTADA** |
| **Fecha** | 2026-12-07 |
| **Requisitos** | RNF-005, §11 |
| **Decisión relacionada** | D-10.5 |

### Contexto

El proyecto de origen usaba `unittest` y un verificador `verificar_todo.py` que
**hardcodeaba los conteos de pruebas** en las líneas `:18-33`. Ese patrón tiene
un defecto verificable: **el conteo se declara en el verificador, no se descubre
al ejecutar**. Si alguien añade una prueba, el número queda obsoleto; si alguien
elimina una, el verificador puede seguir diciendo que pasa.

Además, V8 tiene un defecto documentado y grave sobre la calidad de sus pruebas:
**`ADV2-R03-03` (ALTA)** — «P4.5 se titula "prueba unitaria de adjudicación
forzada" pero su única aserción es que **no** hay adjudicaciones forzadas; la
matriz cita **6 archivos de prueba que no existen**».

### Decisión

**pytest 9.0.3**, sin ningún conteo de pruebas hardcodeado. La suite descubre las
pruebas por convención y su resultado es el número real.

### Consecuencias positivas

| # | Consecuencia | Evidencia real |
|---:|---|---|
| 1 | **Conteos reales, no declarados** | **301 pruebas, 301 pasan, `exit 0`** (`python -m pytest -q`, 158,69 s) |
| 2 | **`fixtures` para el aislamiento, que es crítico aquí** | `bd_temporal` crea una base temporal por prueba; `sesion_bd` y `servicio` la envuelven; **ninguna prueba toca los datos de trabajo** |
| 3 | **`monkeypatch` para el entorno** | `conftest.py` fija `PLATAFORMA_BD` |
| 4 | **`pytest.raises` con inspección del mensaje** | `test_no_permite_dos_votos_del_mismo_evaluador` comprueba que el mensaje contiene «inmutables»; no basta que lance |
| 5 | **`@pytest.mark.parametrize`** | `test_coincide_con_sklearn` con 3 semillas; `test_todos_los_flujos_iniciales_son_estructuralmente_validos` con 4 constructores |
| 6 | **`approx` para comparación numérica** | `pytest.approx(..., abs=1e-9)` frente a scikit-learn |
| 7 | **La suite organizada por naturaleza del riesgo** | `unit/`, `integration/`, `statistical/`, `adversarial/`, `privacy/`, `experimental/` |
| 8 | **La suite falla si un control se degrada** | Cada control tiene un **caso positivo de fallo**, no solo un caso que pasa |

### Consecuencias negativas

| # | Consecuencia | Mitigación |
|---:|---|---|
| 1 | **La suite tarda 158,69 s** | Aceptable; el costo lo dominan los bootstrap con 2.000 réplicas |
| 2 | **Dependencia adicional** (`pytest`) | Está declarada en `requirements.txt:30` con versión exacta (RNF-005) |
| 3 | **Las pruebas de integración comparten la aplicación importada una vez por sesión** | `_app_importada` con `scope="session"` y sustitución de `_fabrica` por prueba. Documentado con el motivo: recargar FastAPI, SQLAlchemy y los motores por prueba era insostenible |
| 4 | **La interfaz no se prueba con navegador real** | Limitación declarada en ADR-003 |
| 5 | **La suite no mide cobertura de código** | No se ha introducido `coverage` (mismo criterio de §9) |

### Alternativas consideradas y por qué se rechazaron

| Alternativa | Por qué se rechazó |
|---|---|
| **`unittest` con `verificar_todo.py`** | **Es exactamente lo que D-10.5 sustituye.** Los conteos hardcodeados (`:18-33`) declaran el número en lugar de descubrirlo, y **no detectan** que una prueba haya dejado de ejercer la ruta que afirma cubrir. El caso `ADV2-R03-03` demuestra que ese fallo ocurrió de verdad: una prueba que pasaba trivialmente sin tocar la ruta |
| **`unittest` sin conteos hardcodeados** | Posible, pero perdería las `fixtures`, el `parametrize`, el `approx` y el descubrimiento por convención. `pytest` ejecuta las pruebas de `unittest` sin modificarlas, de modo que no hay coste de compatibilidad |
| **`nose` / `nose2`** | `nose` está sin mantenimiento desde 2015 y no soporta Python 3.14. `pytest` es el estándar de facto y ya estaba disponible |
| **Doctest como suite principal** | Útil como complemento, insuficiente para probar contratos, puertas de aceptación y controles adversariales con casos positivos de fallo |
| **Pruebas manuales documentadas** | Contradice el §11 y RNF-005: la verificación debe ser reproducible y automática |

### Regla normativa que se deriva

La consecuencia normativa de `ADV2-R03-03` para esta plataforma, declarada en
`docs/02_RIESGOS_Y_CONTROLES.md` §3.1: **toda prueba debe ejercer la ruta que
afirma verificar**, y toda integración debe apuntar a un archivo real y
verificable. El principio está escrito en la cabecera de
`tests/adversarial/test_controles.py:1-7`:

> «Para cada control se incluye un caso positivo de fallo que demuestra que el
> control efectivamente lo detecta. **Un control que nunca falla no es un
> control: es un adorno.**»

### Consecuencia verificable

`python -m pytest -q` termina con **301 pruebas aprobadas y `exit 0`**, y ningún
archivo del repositorio declara un número esperado de pruebas.

---

## 1. Resumen de las decisiones

| ID | Decisión | Estado | Alternativa principal rechazada | Motivo decisivo |
|---|---|---|---|---|
| **ADR-001** | FastAPI + Pydantic + uvicorn | ACEPTADA | Flask, Django | Validación ejecutable y OpenAPI de serie (§8, §19) |
| **ADR-002** | SQLite + SQLAlchemy con DDL versionado | ACEPTADA | PostgreSQL; archivos con hash | RNF-014; RF-084 y RF-111 exigen PK y disparadores |
| **ADR-003** | Frontend sin paso de compilación | ACEPTADA | React/Vite | **`pnpm` no está instalado** y RNF-014 exige ejecución local sin infraestructura |
| **ADR-004** | Motor propio; scipy como segundo oráculo | ACEPTADA | scipy/scikit-learn como motor | D-05 y la disciplina de particiones no se expresan con una librería |
| **ADR-005** | pytest sin conteos hardcodeados | ACEPTADA | `unittest` + `verificar_todo.py` | Los conteos declarados no detectan una prueba vacua (`ADV2-R03-03`) |

---

## 2. Ruta de evolución a PostgreSQL

La migración es una **ruta declarada**, no un requisito (D-10.2). Se resume aquí;
el detalle está en `docs/05_MODELO_DATOS.md` §7.

### 2.1 Cuándo tendría sentido migrar

| Disparador | Por qué SQLite deja de bastar |
|---|---|
| **Escritores concurrentes** (varios evaluadores votando a la vez) | SQLite admite un solo escritor; con WAL permite lectores, no escritores concurrentes |
| **Datos reales autorizados** (`REQ-01`) con volumen alto | La fuente real tiene **9.176 filas × 65 columnas**; SQLite lo soporta, pero la concurrencia y el respaldo se vuelven críticos |
| **Despliegue multiusuario** | Exigiría además autenticación y RBAC (hoy ausentes) |
| **Consultas sobre el contenido de los JSON** | `JSONB` permite índices GIN y operadores `@>`, `?`, `->>`; el `JSON` de SQLite se almacena como texto |
| **Necesidad de migraciones versionadas** | Hoy no hay Alembic; con PostgreSQL se vuelve indispensable |

### 2.2 Qué cambia y qué no

**Cambia:** el motor y la URL; la creación del motor; los `PRAGMA` (desaparecen);
el tipo `JSON` → **`JSONB`**; la **sintaxis de los disparadores** (de
`RAISE(ABORT)` a `RAISE EXCEPTION` en PL/pgSQL); la consulta de
`verificar_append_only()` (`sqlite_master` → `pg_trigger`); las longitudes
`String(n)` que allí sí se aplican; y conviene añadir `timezone=True`.

**No cambia:** las **24 entidades** y sus nombres; las **claves primarias**
—incluida la de `asignacion_particion`, que sigue garantizando RF-084—; las FK;
las **10 restricciones** de unicidad; los **9 índices**; la **semántica
append-only** de las 4 tablas; el contenido de las columnas JSON; `hash_canonico()`
y el versionado; toda la capa `domain/`; todo el motor `engines/`; las **301
pruebas** (salvo las que leen `sqlite_master`); y el contrato de las **26 rutas**.

### 2.3 Estado real de la migración

**`NO_IMPLEMENTADO` / `NO_VERIFICADO`.** Los 8 pasos de trabajo están
identificados en `docs/05` §7.3, pero **ninguna prueba se ha ejecutado contra
PostgreSQL** y no existe configuración de PostgreSQL en el repositorio. No se
presenta como trabajo hecho.

---

## 3. Riesgos aceptados del stack

| # | Riesgo | Severidad | Por qué se acepta | Cuándo revisar |
|---:|---|---|---|---|
| 1 | Un solo escritor en SQLite | medio | El uso previsto es un investigador en local | Al pasar a multiusuario |
| 2 | Sin autenticación ni RBAC | medio | La plataforma no se expone en red | Antes de cualquier despliegue |
| 3 | Sin `response_model` en la mayoría de rutas | bajo | La salida está documentada en `docs/06` | Al consumir la API desde otro sistema |
| 4 | El `500` revela el mensaje real | medio | RNF-012 lo exige; uso local | En despliegue multiusuario |
| 5 | Frontend JS sin pruebas de navegador | bajo | El objeto de la validación es el motor, no la interfaz | Si la interfaz crece |
| 6 | Sin Alembic | medio | El esquema es estable en la primera versión | Al primer cambio de columna |
| 7 | `scipy` declarado pero usado solo en pruebas | bajo | Su papel está documentado en `requirements.txt` y ADR-004 | Si el motor incorpora los contrastes de D-06 |
| 8 | Los disparadores degradan en silencio si el motor no los soporta | medio | El `except` evita romper la creación del esquema | Al migrar a PostgreSQL |

---

## 4. Cómo verificar este documento

```powershell
# 1. Versiones del entorno
python --version
python -c "import fastapi,sqlalchemy,uvicorn,pydantic,numpy,scipy,pytest; print(fastapi.__version__,sqlalchemy.__version__,uvicorn.__version__,pydantic.VERSION,numpy.__version__,scipy.__version__,pytest.__version__)"

# 2. pnpm no está instalado (sin resultado = no instalado)
Get-Command pnpm -ErrorAction SilentlyContinue

# 3. La suite: 301 pruebas, sin conteos hardcodeados
python -m pytest -q

# 4. La cobertura es obligatoria en el contrato del motor (debe dar TypeError)
python -c "import sys; sys.path.insert(0,'.'); from engines.statistics.contracts import ResultadoMetrica; ResultadoMetrica(nombre='x', valor=1.0, particion='TEST', n=1)"

# 5. Sin Docker, sin nube, sin colas
Get-ChildItem -Recurse -Include Dockerfile,docker-compose.yml,*.tf -ErrorAction SilentlyContinue

# 6. El arranque local completo
python -m uvicorn app.backend.main:app --reload
```
