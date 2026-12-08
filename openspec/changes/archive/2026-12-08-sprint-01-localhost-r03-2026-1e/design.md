# Design — sprint-01-localhost-r03-2026-1e

> Este documento explica **cómo** se integra el experimento externo y por qué se eligió
> cada alternativa. Los requisitos de comportamiento viven en `specs/`.

## 1. Punto de partida y restricciones

### 1.1 Lo que V9 ya tiene y no se toca

La plataforma tiene 44 rutas HTTP, 350 pruebas en verde, seis suites, migraciones
idempotentes y un motor estadístico propio en `engines/`. La regla de dependencia del
proyecto es explícita: `engines` no importa de `domain` ni de `app`, y `domain` no importa
de `app`.

| Componente existente | Rol en este sprint |
|---|---|
| `app/backend/main.py` | Se **extiende** con rutas nuevas. No se altera ninguna existente. |
| `app/services/platform_service.py` | No se modifica: es el flujo de **escritura** |
| `app/frontend/templates/index.html` | Se **extiende** con dos vistas nuevas |
| `app/frontend/static/estilos.css` | Se reutiliza el lenguaje visual. Sin rediseño |
| `app/backend/db_models.py` | Se añade una tabla de proyección |
| `engines/corp/corp.py` | Se **reutiliza** para cálculos propios rotulados |
| `scripts/verificar_sin_datos_reales.py` | Se ejecuta como guarda, no se modifica |

**Decisión D-10 heredada, respetada:** no hay paso de compilación de frontend. `pnpm` no
está instalado en el entorno y el protocolo prohíbe introducir infraestructura sin
necesidad demostrada. La interfaz sigue siendo HTML, CSS y JavaScript sin dependencias
externas.

### 1.2 Restricciones duras

| Restricción | Consecuencia de diseño |
|---|---|
| El origen R03 2026-1E vive en V8 y es de sólo lectura | El adaptador abre en modo lectura y no escribe nunca |
| No se modifica ningún artefacto histórico ni su manifiesto | La verificación es por hash, no por regeneración |
| No se declara validación humana ni institucional | Leyenda sintética obligatoria en toda respuesta con cifras |
| No se duplica el motor CORP | Se leen las cifras publicadas; un cálculo propio se rotula como tal |
| No se crea V10 ni otra aplicación | Todo vive en `PLATAFORMA_VALIDACION_EXPERIMENTAL_TESIS/` |
| Sin commit, sin push, sin publicar | El trabajo queda en el árbol de trabajo |
| Enlace exclusivamente a `127.0.0.1` | El arranque rechaza cualquier otro host |

## 2. Identificación del experimento: el problema y su resolución

### 2.1 El riesgo real de confusión

En disco conviven, al menos, estas rutas con `R03` o `2026` en el nombre:

| Ruta | Periodo real | Qué es |
|---|---|---|
| `..._V8\...\SPRINT_03_SIMULACION_CORP_2026-1E_R02` | **2026-1E** | **El experimento buscado** |
| `..._V8\...\SPRINT_03_SIMULACION_CORP_2026-1S_R01` | 2026-1S | Ronda del otro periodo |
| `..._V8\...\SPRINT_03_SIMULACION_CORP_2026-1S_R03` | 2026-1S | Ronda del otro periodo |
| `..._V8\...\SPRINT_03_SIMULACION_CORP_2026-1S_R04` | 2026-1S | Ronda del otro periodo |
| `..._V9\BATCH3_1_...\SPRINT_03_SIMULACION_CORP_2026-1S_R04_REINTENTO_01` | 2026-1S | Ronda del otro periodo |

Coincidir en la palabra `R03` **no** identifica el experimento: `..._2026-1S_R03` es
2026-1S, no 2026-1E. Tampoco lo identifica el número de ronda: el experimento buscado es la
**ronda R02 del periodo 2026-1E**, no una ronda `R03`.

### 2.2 Criterio de identificación adoptado

Se identifica por **evidencia convergente**, no por nombre de carpeta. La conjunción que
debe cumplirse es:

1. `simulation_run_id` del manifiesto igual a `SPRINT_03_SIMULACION_CORP_2026-1E_R02`.
2. Periodo declarado `2026-1E` en la ficha técnica y en la fuente estructural.
3. Origen del escenario declarado `DEMO_SINTETICA_CONTROLADA`.
4. Huella SHA-256 de la fuente estructural coincidente con la declarada.
5. Existencia de los tres artefactos esenciales: métricas, CORP y manifiesto de integridad.

Si la conjunción no se cumple, el experimento se declara **no disponible** y se explica qué
condición falló. El sistema SHALL NOT degradar el criterio para que el experimento
aparezca.

### 2.3 Resolución de ambigüedad

Cuando más de una ruta satisface la búsqueda por nombre, el sistema enumera los candidatos
con su evidencia —periodo, identificador de corrida, fecha— y **no carga ninguno** hasta
que la evidencia determine el correcto. Esto evita el peor desenlace posible: mostrar cifras
de 2026-1S bajo el rótulo de 2026-1E.

## 3. Arquitectura de la integración

### 3.1 Las seis capas separadas

```text
1. FUENTE EXPERIMENTAL     V8\...\SPRINT_03_SIMULACION_CORP_2026-1E_R02  (sólo lectura)
            |
            v
2. ADAPTADOR DE LECTURA    app/services/r03_reader.py
            |              identifica · verifica hashes · tolera ausencias
            v
3. PROYECCIÓN LOCAL        tabla reconstruible en SQLite (opcional, derivada)
            |
            v
4. MODELO DE CONSULTA      app/api/schemas_r03.py  (contratos Pydantic)
            |
            v
5. API                     rutas /api/r03/...  en app/backend/main.py
            |
            v
6. INTERFAZ                vistas nuevas en index.html + app.js + estilos.css
```

La capa 6 **no** lee archivos: consume la capa 5. La capa 5 **no** conoce rutas del sistema
de archivos: consume la capa 3 o 2. Esto es lo que hace verificable la separación y lo que
permite probar cada capa por separado.

### 3.2 Alternativas descartadas

| Alternativa | Por qué se descarta |
|---|---|
| Cargar R03 en las tablas de escritura existentes | Mezclaría un experimento externo con el flujo de escritura y perdería la procedencia |
| Recalcular las métricas con el motor de V9 | Produciría cifras distintas de las publicadas y rompería la trazabilidad |
| Copiar los artefactos al árbol de V9 | Duplicaría 40 MB de datos y crearía dos fuentes de verdad que pueden divergir |
| Leer JSON directamente desde el frontend | Expondría rutas absolutas del equipo y rompería la separación de capas |
| Añadir un paso de compilación de frontend | `pnpm` no está instalado; decisión D-10 lo prohíbe sin necesidad demostrada |

## 4. Política de lectura y verificación

### 4.1 Modo de sólo lectura

El adaptador abre los archivos con modo `"rb"` y nunca con modo de escritura. La verificación
de la no-escritura no se hace por inspección del código, sino por **evidencia**: se
recalculan los hashes del árbol de origen antes y después de la ingesta completa y se
compara el árbol.

### 4.2 Verificación por manifiesto

El manifiesto `MANIFIESTO_INTEGRIDAD_R02.json` publica, para 29 entregables y 77 archivos del
árbol, su ruta relativa, su tamaño y su `sha256`. La verificación recalcula y compara.

| Caso | Tratamiento |
|---|---|
| Hash coincide | Artefacto verificado, alimenta la interfaz |
| Hash difiere | Artefacto alterado, sus cifras quedan excluidas y se declara |
| Archivo ausente | Se registra como ausente con su ruta, la carga continúa |
| Archivo ilegible | Se distingue de ausente y se declara el error de lectura |
| Campos faltantes en el JSON | Se declara `NO_DISPONIBLE_EN_R03`, nunca se infiere |

### 4.3 Tolerancia a ausencias

El sistema distingue **artefacto esencial** de **artefacto opcional**:

- Esenciales: métricas, CORP y manifiesto. Si falta uno, el experimento **no está
  disponible**.
- Opcionales: figuras, informes, resultados de pruebas. Si falta uno, el experimento sigue
  disponible y el campo se declara `NO_DISPONIBLE_EN_R03`.

## 5. Proyección local

### 5.1 Por qué existe

Leer y verificar 77 hashes y parsear un JSON de 24 MB en cada consulta es innecesario. La
proyección guarda sólo lo que la interfaz necesita —métricas por partición, bloques de la
curva, cifras CORP, inventario— con su procedencia.

### 5.2 Reglas que la gobiernan

| Regla | Implementación |
|---|---|
| Es una proyección, no una fuente | Se declara como tal en la respuesta de la API |
| Reconstruible | Eliminarla y regenerarla produce cifras idénticas |
| No altera el origen | Sólo lee; nunca escribe en V8 |
| Sin PII | Se somete a la guarda de privacidad |
| Registra sincronización | Guarda la marca de tiempo de la última construcción |
| Mantiene procedencia | Cada cifra guarda su artefacto de origen |

### 5.3 Esquema

Una tabla única de proyección con clave por experimento y bloque temático, más el detalle
de artefactos y sus hashes. Se integra mediante la migración idempotente y no destructiva ya
existente (`app/backend/migraciones.py`), de modo que una base preexistente no se rompe.

## 6. Interfaz: qué se añade y qué no

### 6.1 Se añade

Dos vistas al menú existente, continuando su numeración:

```text
9. Experimentos            -> lista de experimentos disponibles; R03 2026-1E
10. Panel R03 2026-1E      -> resumen · particiones · métricas · CORP · trazabilidad
```

El panel se organiza en pestañas internas para no convertir la vista en una página
interminable: **Resumen**, **Métricas**, **CORP** y **Trazabilidad**.

### 6.2 No se cambia

- No se altera el orden ni el texto de las vistas 1 a 8.
- No se modifica la paleta, la tipografía ni la estructura de las tarjetas.
- No se introduce ninguna biblioteca de gráficos: la curva de confiabilidad se dibuja con
  SVG generado en JavaScript, como ya se hace sin dependencias.
- No hay botones decorativos: cada control ejecuta una consulta real.

### 6.3 Cómo se declara lo ausente

Un único rótulo literal, `NO_DISPONIBLE_EN_R03`, en todos los campos sin dato. Se acompaña
siempre de la razón: artefacto ausente, campo no publicado o artefacto alterado. La interfaz
nunca muestra un cero donde no hay dato, porque un cero es una afirmación.

## 7. Seguridad local

| Control | Implementación |
|---|---|
| Enlace | `127.0.0.1` obligatorio; se rechaza `0.0.0.0` y cualquier otra interfaz |
| Puertos | `8077` por omisión, el ya documentado; se detecta ocupación antes de arrancar |
| Secretos | Ninguno en el frontend; ninguna clave, `.env` ni bóveda se sirve |
| Registros | Sin PII; se escriben en el área local del proyecto |
| Procesos | Identificados por archivo de estado; la detención no toca procesos ajenos |
| Datos | No se sirve ninguna base histórica sin verificar su contenido |

## 8. Riesgos y su control

| # | Riesgo | Control |
|---|---|---|
| 1 | Mostrar cifras de 2026-1S bajo el rótulo 2026-1E | Identificación por evidencia convergente; prueba de rechazo de otro periodo |
| 2 | Modificar sin querer el origen al leer | Apertura en modo lectura; prueba de comparación de hashes antes y después |
| 3 | Presentar como validación real un resultado sintético | Leyenda obligatoria propagada desde el artefacto; prueba de privacidad y de origen |
| 4 | Inventar un valor para una métrica ausente | Rótulo `NO_DISPONIBLE_EN_R03`; prueba de métrica ausente |
| 5 | Duplicar el motor CORP y divergir de las cifras publicadas | Se leen las cifras publicadas; todo cálculo propio se rotula |
| 6 | Que la proyección se convierta en fuente de verdad | Se declara proyección y se prueba su reconstrucción |
| 7 | Exponer el servicio a la red | Enlace forzado a loopback; prueba de host rechazado |
| 8 | Que la migración rompa una base preexistente | Migración idempotente y no destructiva; prueba con base previa |

## 9. Verificación y mejora autorrecursiva

### 9.1 Ciclos previstos

| Ciclo | Contenido |
|---|---|
| 1. Línea base | Ejecutar las 350 pruebas existentes, arrancar, registrar el estado inicial |
| 2. Implementación | Adaptador, API, interfaz, scripts y pruebas nuevas |
| 3. Autoevaluación | Agente revisor independiente que busca pantallas que no cargan, datos falsos, métricas mal asociadas y fugas |
| 4. Corrección | Corregir lo detectado, reejecutar lo afectado y después la batería completa |
| 5. Auditoría final | Agente adversarial independiente sobre integración, datos, trazabilidad, privacidad y coherencia estadística |

### 9.2 Regla de honestidad

El ciclo de mejora autorrecursiva **no** autoriza a cambiar datos, etiquetas ni métricas
para que las pruebas pasen. Si un defecto persiste, se documenta el bloqueo y su causa. El
veredicto del sprint no se promueve por optimismo: se promueve cuando las condiciones se
cumplen y hay evidencia ejecutada.

### 9.3 Límite de ciclos

Máximo tres ciclos de corrección completos y máximo tres subagentes concurrentes. Si se
requiere un cuarto ciclo, se registra la razón.
