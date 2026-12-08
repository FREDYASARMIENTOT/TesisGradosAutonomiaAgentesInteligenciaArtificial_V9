# 00 — Inventario técnico: proyecto de origen (V8) y entorno actual

**Proyecto:** Plataforma de Validación Experimental de Tesis
**Fecha:** 2026-12-07
**Estado:** vigente
**Idioma:** es-CO
**Fuente de verdad:** `docs/03_DECISIONES_ARQUITECTURA.md` (§6, §10, §11)
**Método:** reconocimiento de **solo lectura**. Nada de V8 fue modificado.

---

## 0. Clasificaciones usadas

| Clasificación | Significado |
|---|---|
| `EXISTE_Y_VERIFICADO` | Comprobado por lectura directa o por ejecución. |
| `EXISTE_REQUIERE_ADAPTACION` | Existe, pero no sirve tal cual para esta plataforma. |
| `NO_EXISTE` | Verificado como ausente. |
| `NO_SE_PUDO_VERIFICAR` | Declarado explícitamente; no se asumió. |
| `SE_DEBE_CONSTRUIR` | No existe en V8 y es entregable de esta plataforma. |

Rutas base:

- Origen: `D:\Proyectos\TesisGradosAutonomiaAgentesInteligenciaArtificial_V8`
- Actual: `D:\Proyectos\TesisGradosAutonomiaAgentesInteligenciaArtificial_V9\PLATAFORMA_VALIDACION_EXPERIMENTAL_TESIS`

---

## 1. Entorno actual verificado

Medido por ejecución el **2026-12-07** sobre Windows 11.

### 1.1 Herramientas

| Herramienta | Versión / estado | Verificación |
|---|---|---|
| Python | **3.14.0** | `python --version` |
| Node.js | **v24.11.1** | `node --version` |
| `pnpm` | **NO INSTALADO** | `Get-Command pnpm` → sin resultado |
| git | **2.56.0.windows.4** | `git --version` |
| openspec | **2.2.0** | `openspec --version` |

### 1.2 Paquetes disponibles

| Paquete | Versión |
|---|---|
| fastapi | 0.129.1 |
| SQLAlchemy | 2.0.50 |
| uvicorn | 0.41.0 |
| pydantic | 2.12.5 |
| numpy | 2.4.2 |
| pandas | 3.0.0 |
| scikit-learn | 1.8.0 |
| scipy | 1.17.0 |
| pytest | 9.0.3 |
| matplotlib | 3.10.8 |
| openpyxl | 3.1.5 |
| Jinja2 | 3.1.6 |

Consecuencias ya registradas en `03_DECISIONES_ARQUITECTURA.md`:

- **D-10.4** — el frontend se sirve como HTML + CSS + JavaScript **sin paso de compilación**, porque `pnpm` no está instalado y §9 de la especificación prohíbe introducir infraestructura sin necesidad demostrada.
- **D-06 (nota)** — `scipy` **sí** existe aquí, a diferencia del entorno de V8; se usa como **segundo oráculo independiente** en las pruebas, no como dependencia del cálculo principal.

### 1.3 Estado de la plataforma en construcción

| Elemento | Ruta real | Estado |
|---|---|---|
| Contratos estadísticos | `engines\statistics\contracts.py` | `EXISTE_Y_VERIFICADO` (264 líneas) |
| Métricas | `engines\statistics\metrics.py` | `EXISTE_Y_VERIFICADO` (619 líneas) |
| Calibración / umbral | `engines\statistics\calibration.py` | `EXISTE_Y_VERIFICADO` (467 líneas) |
| Incertidumbre / bootstrap | `engines\statistics\uncertainty.py` | `EXISTE_Y_VERIFICADO` (335 líneas) |
| Controles adversariales | `engines\adversarial\controls.py` | `EXISTE_Y_VERIFICADO` (775 líneas) |
| Fuga entre particiones | `engines\adversarial\leakage.py` | `EXISTE_Y_VERIFICADO` (662 líneas) |
| Compuerta de privacidad | `engines\adversarial\privacy.py` | `EXISTE_Y_VERIFICADO` (468 líneas) |
| Ciclo de vida y puertas | `domain\experiments\lifecycle.py` | `EXISTE_Y_VERIFICADO` (446 líneas) |
| Verificación de fuga (script) | `scripts\verificar_fuga_particiones.py` | `EXISTE_Y_VERIFICADO` (84 líneas; `exit 0` al ejecutarse) |
| Dependencias declaradas | `requirements.txt` | `EXISTE_Y_VERIFICADO` (RNF-005) |
| Backend / API / servidor | — | `SE_DEBE_CONSTRUIR` |
| Persistencia SQLite + ORM | — | `SE_DEBE_CONSTRUIR` |
| Frontend operativo | — | `SE_DEBE_CONSTRUIR` |
| Pruebas `pytest` | — | `SE_DEBE_CONSTRUIR` |

---

## 2. Inventario del proyecto de origen (V8)

### 2.1 Lo que V8 NO tiene

Hallazgo **H-06** (`EXISTE_Y_VERIFICADO`, técnico). Todas las filas son `NO_EXISTE` en V8.

| Elemento | Estado en V8 | Evidencia |
|---|---|---|
| Backend / API / servidor | `NO_EXISTE` | 0 coincidencias de `fastapi` / `flask` / `uvicorn` |
| Frontend / build tooling | `NO_EXISTE` | — |
| Base de datos de aplicación | `NO_EXISTE` | solo SQLite efímero por corrida |
| Autenticación / RBAC | `NO_EXISTE` | — |
| ORM / migraciones | `NO_EXISTE` | DDL embebido en scripts |
| CI/CD, Docker, linting | `NO_EXISTE` | `08_QA\` está **vacío** |
| Git | `NO_EXISTE` | verificado: no hay `.git` |
| Declaración de dependencias | `NO_EXISTE` | ningún archivo declara versiones |

Magnitudes verificadas del árbol de V8:

| Métrica | Valor verificado |
|---|---|
| Archivos `.py` | **315** |
| Líneas `.py` | **72.365** |
| Rutas absolutas incrustadas | **113** coincidencias en `.py` |
| Duplicación | masiva entre rondas |
| `08_QA\` | **0 archivos** (vacío) |
| Import por `sys.path` | `BATCH8_INTEGRACION\integracion.py:23-39` |

**Nota obligatoria.** El lote máximo existente es `BATCH8_INTEGRACION`. **BATCH 9 NO EXISTE** (tampoco `BATCH4`). Sólo existen una skill `skill-rol-integracion-batch9-r03` y un inventario que declara su ausencia, con 3 filas y 0 coincidencias en la tabla `batch9_components`. Decisión **D-07**: prohibido referirse a «BATCH 9» como componente existente. Este documento **no declara BATCH 9**.

### 2.2 Componentes reutilizables de V8 — lógica algorítmica verificada

Todos son `EXISTE_Y_VERIFICADO` por lectura o ejecución de sus propias pruebas, según `03_DECISIONES_ARQUITECTURA.md` §6.

| Componente (ruta real en V8) | Estado | Evidencia | Uso previsto aquí |
|---|---|---|---|
| `06_Estadistica\scripts\estadistica_exacta.py` | `EXISTE_Y_VERIFICADO` | 958 líneas declaradas; 20 funciones públicas; sin `scipy`; verificador propio **27 verificaciones OK, exit 0** | Oráculo de contraste para el motor estadístico (D-06) |
| `BATCH5\MODULO_PAV\pav.py` | `EXISTE_Y_VERIFICADO` | 30 pruebas propias | Contraste de PAV isotónica |
| `BATCH5\MODULO_CORP\corp.py` | `EXISTE_Y_VERIFICADO` | 30 pruebas propias | Contraste de diagramas de confiabilidad |
| `BATCH7\AUDITOR\auditor.py` | `EXISTE_Y_VERIFICADO` | 19 pruebas, reglas A1–A8 | Patrón de auditoría del ciclo de vida |
| `BATCH3\PRIVACIDAD\servicio_cruce_identidad.py` | `EXISTE_Y_VERIFICADO` | HMAC-SHA256, 18 pruebas | Base de `ServicioSeudonimizacion` |
| `BATCH3\PRIVACIDAD\verificador_pii.py` | `EXISTE_Y_VERIFICADO` | 8 pruebas | Contraste de la compuerta de privacidad |
| `BATCH2\HITL\hitl.py` | `EXISTE_Y_VERIFICADO` | 1.162 líneas declaradas; log encadenado SHA-256 | Patrón de registro encadenado |
| `BATCH6\PRODUCTO\productor.py` | `EXISTE_Y_VERIFICADO` | 11 pruebas; compuerta de autoridad | Compuerta de `INSTITUCIONALIZADO_VERIFICADO` (D-05) |
| `BATCH0\HASH\hash_canonico.py` | `EXISTE_Y_VERIFICADO` | 9 pruebas | Hash canónico de artefactos |

### 2.3 Componentes que existen pero requieren adaptación

| Componente | Estado | Motivo de la adaptación | Decisión |
|---|---|---|---|
| `06_Estadistica\scripts\estadistica_exacta.py` | `EXISTE_REQUIERE_ADAPTACION` | Reimplementa a mano lo que `scipy` haría, por una restricción del entorno de V8 (`:9-13`) que aquí **no aplica** | D-06: reimplementar limpio con `scipy` como segundo oráculo |
| `BATCH8_INTEGRACION\integracion.py` | `EXISTE_REQUIERE_ADAPTACION` | Importa módulos por `sys.path.insert` (`:23-39`); copiarlo arrastraría esa práctica | D-06: no copiar; reimplementación limpia |
| Módulos de ronda de V8 (`.py` de `BATCH3_1_ACTUALIZACION_V2`) | `EXISTE_REQUIERE_ADAPTACION` | 113 rutas absolutas incrustadas y duplicación entre rondas | D-06 |
| `verificar_todo.py` | `EXISTE_REQUIERE_ADAPTACION` | Conteos de pruebas hardcodeados (`:18-33`) | D-10.5: `pytest` en su lugar |
| `BATCH3\PRIVACIDAD\servicio_cruce_identidad.py` | `EXISTE_REQUIERE_ADAPTACION` | La llave HMAC podía residir dentro del proyecto | `privacy.py` exige llave fuera del proyecto y `key_id` de versión explícito |

### 2.4 Lo que se debe construir (no existe en V8)

| Elemento | Clasificación | Decisión que lo ordena |
|---|---|---|
| Backend FastAPI + uvicorn | `SE_DEBE_CONSTRUIR` | D-10.1 |
| Persistencia SQLite vía SQLAlchemy 2.0 con DDL versionado | `SE_DEBE_CONSTRUIR` | D-10.2 |
| Motor estadístico como paquete independiente | `SE_DEBE_CONSTRUIR` | D-10.3 |
| Frontend sin compilación | `SE_DEBE_CONSTRUIR` | D-10.4 |
| Pruebas `pytest` | `SE_DEBE_CONSTRUIR` | D-10.5 |
| Partición por componentes conectados | `SE_DEBE_CONSTRUIR` | D-03 |
| Compuerta de escritura de privacidad | `SE_DEBE_CONSTRUIR` | D-04 |
| Puerta de decidibilidad bloqueante | `SE_DEBE_CONSTRUIR` | D-02 |
| Bootstrap por grupos | `SE_DEBE_CONSTRUIR` | D-08 |
| Modo `SYNTHETIC_ONLY` por defecto | `SE_DEBE_CONSTRUIR` | D-09 |

---

## 3. Correspondencia hallazgo → decisión → mitigación

| Hallazgo | Materia | Decisión |
|---|---|---|
| H-01 | El diseño rector justifica **no** construir la plataforma | D-01 |
| H-02 | El banco de R03 era decidible por construcción | D-02 |
| H-03 | La disjunción por `unidad_id` es falsa | D-03 |
| H-04 | Datos personales en claro en la fuente | D-04 |
| H-05 | La quinta categoría es trivializable | D-05 |
| H-06 | V8 no tiene plataforma; sí tiene algoritmos verificados | D-06 |
| H-07 | **BATCH 9 no existe** | D-07 |
| H-08 | El grafo de R03 tenía 644 bloques, con pseudorreplicación | D-08 |
| H-09 | Cero resultados empíricos | D-09 |
| entorno | Python 3.14, sin `pnpm` | D-10 |

---

## 4. Riesgos técnicos del reconocimiento

| ID | Riesgo | Estado |
|---|---|---|
| R1 | V8 no declara dependencias en ningún archivo | Mitigado por `requirements.txt` (RNF-005) |
| R2 | 113 rutas absolutas incrustadas | Mitigado por D-06 (reimplementación limpia) |
| R3 | Duplicación masiva entre rondas | Mitigado por D-06 |
| R4 | `08_QA\` vacío: sin CI/CD, sin linting | `SE_DEBE_CONSTRUIR` |
| R5 | Sin Git en V8 | `SE_DEBE_CONSTRUIR` |
| R6 | `pnpm` ausente bloquea cualquier build de React | Resuelto por D-10.4 |
| R7 | Conteos de pruebas hardcodeados | Resuelto por D-10.5 (`pytest`) |

---

## 5. Lo que NO se pudo verificar

Honestidad explícita. Ninguna de estas filas se asumió.

| # | Elemento no verificado | Clasificación | Nota |
|---|---|---|---|
| 1 | Recuento de líneas de `06_Estadistica\scripts\estadistica_exacta.py` | `NO_SE_PUDO_VERIFICAR` | `03_DECISIONES_ARQUITECTURA.md` declara 958 líneas; no se reprodujo ese conteo en este reconocimiento |
| 2 | Recuento de líneas de `BATCH2\HITL\hitl.py` | `NO_SE_PUDO_VERIFICAR` | Se declaran 1.162 líneas; no se reprodujo |
| 3 | Conteos de pruebas de los componentes de V8 (30, 19, 18, 8, 11, 9) | `NO_SE_PUDO_VERIFICAR` | Provienen del reconocimiento citado; no se re-ejecutaron aquí |
| 4 | Rutas absolutas incrustadas = 113 | `NO_SE_PUDO_VERIFICAR` | Cifra del reconocimiento; no se reprodujo el conteo |
| 5 | Autoría, fecha y vigencia de los scripts internos de R03 (`_aud*_r03_*.py`) | `NO_SE_PUDO_VERIFICAR` | No se auditó su procedencia |
| 6 | Contenido de la skill `skill-rol-integracion-batch9-r03` | `NO_SE_PUDO_VERIFICAR` | Se verificó **su nombre y la ausencia del lote**, no su cuerpo |
| 7 | Estado de V8 fuera del alcance del reconocimiento (p. ej. `_work\`, `_cuarentena_hitl\`) | `NO_SE_PUDO_VERIFICAR` | No se recorrió exhaustivamente |
| 8 | Reproducibilidad `end-to-end` de la cadena de R03 | `NO_SE_PUDO_VERIFICAR` | La auditoría de R03 declara expresamente no haber re-ejecutado la cadena completa |
| 9 | Existencia de `BATCH9` en cualquier variante | **Verificado como AUSENTE** | No es un `NO_SE_PUDO_VERIFICAR`: se buscó por nombre de directorio y por ruta, sin coincidencias |

---

## 6. Contraste de decisiones tecnológicas: V8 frente a la plataforma

| Aspecto | V8 | Plataforma | Decisión |
|---|---|---|---|
| Versiones de `numpy` / `pandas` | fijadas en un comentario; sin archivo de dependencias | `requirements.txt` con versiones | RNF-005, D-10 |
| Pruebas | `unittest` con conteos hardcodeados | `pytest` | D-10.5 |
| Import de módulos | `sys.path.insert` | paquete instalable | D-06 |
| Persistencia | SQLite efímero por corrida | SQLite vía SQLAlchemy con DDL versionado | D-10.2 |
| Interfaz | inexistente | HTML+CSS+JS sin build | D-10.4 |
| Contenedores / nube | inexistentes | **prohibidos en la primera versión** | D-10.6 |
| Criterio de éxito | no declarado | `pip install -r requirements.txt` + un comando levantan la plataforma en Windows 11 | D-10, consecuencia verificable |
