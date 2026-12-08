# Alcance del Sprint 01

**Sprint:** `SPRINT_01_LOCALHOST_R03_2026_1E`
**Cambio OpenSpec:** `sprint-01-localhost-r03-2026-1e`
**Aplicación:** `PLATAFORMA_VALIDACION_EXPERIMENTAL_TESIS`
**Repositorio:** `D:\Proyectos\TesisGradosAutonomiaAgentesInteligenciaArtificial_V9`
**Fecha:** 2026-12-08
**Idioma:** español (es-CO)

---

## 1. Objetivo funcional único

> **Que la plataforma V9 se pueda ejecutar localmente y que R03 2026-1E sea consultable y
> visualizable desde la interfaz web mediante sus artefactos experimentales verificables.**

La aplicación debe arrancar, mostrar el estado del sistema, localizar el experimento
correcto, cargar sus resultados y permitir consultar sus métricas y evidencias
principales.

---

## 2. Identificación del experimento

### 2.1 Qué es R03 2026-1E

| Propiedad | Valor verificado |
|---|---|
| Identificador de corrida | `SPRINT_03_SIMULACION_CORP_2026-1E_R02` |
| Periodo | `2026-1E` |
| Origen del escenario | `DEMO_SINTETICA_CONTROLADA` |
| Ronda | `R02` del periodo 2026-1E |
| Estado final declarado | `DEMO_R02_FIABILIDAD_DEMOSTRADA` |
| Ubicación | Proyecto de origen V8, **acceso exclusivamente en modo lectura** |
| Unidad de análisis | Unidad de oferta académica de posgrados (`Id. Asignatura + Grupo`) |
| Fuente estructural | `Oferta academica por 2026-1E.xlsx` · SHA-256 `3902be76…` |

### 2.2 Candidatos descartados y por qué

La búsqueda por nombre devuelve varias rutas que contienen `R03`. **Ninguna se descartó
por intuición: se descartaron porque su evidencia no confirma la identidad.**

| Ruta | Periodo real | Motivo del descarte |
|---|---|---|
| `SPRINT_03_SIMULACION_CORP_2026-1S_R01` | 2026-1S | Periodo distinto |
| `SPRINT_03_SIMULACION_CORP_2026-1S_R03` | 2026-1S | Contiene `R03`, pero es del periodo 2026-1S |
| `SPRINT_03_SIMULACION_CORP_2026-1S_R04` | 2026-1S | Periodo distinto |
| `SPRINT_03_SIMULACION_CORP_2026-1S_R04_REINTENTO_01` (en V9) | 2026-1S | Periodo distinto y origen distinto |

> **El error que este sprint evita.** Identificar por coincidencia de nombre habría cargado
> `..._2026-1S_R03` —que contiene `R03`— y habría mostrado cifras de **2026-1S** bajo el
> rótulo de **2026-1E**. Ninguna prueba lo habría detectado, porque las cifras serían
> internamente coherentes: serían de otro experimento.

### 2.3 Criterio de identificación adoptado

Evidencia **convergente**, no nombre de carpeta. Se exige la conjunción de:

1. `simulation_run_id` del manifiesto igual a `SPRINT_03_SIMULACION_CORP_2026-1E_R02`
2. Periodo `2026-1E` en la fuente estructural **y** en la ficha técnica
3. Origen del escenario `DEMO_SINTETICA_CONTROLADA`
4. Presencia de los tres artefactos esenciales

Basta con que **una** falle para rechazar el candidato. Si hay varios candidatos válidos, el
sistema declara la ambigüedad y no carga ninguno.

---

## 3. Dentro del alcance

| # | Elemento | Estado |
|---|---|---|
| 1 | Arranque local reproducible con scripts de inicio, detención y estado | Implementado |
| 2 | Enlace exclusivo a `127.0.0.1` | Implementado |
| 3 | Identificación de R03 2026-1E por evidencia | Implementado |
| 4 | Adaptador de lectura de sólo lectura | Implementado |
| 5 | Verificación de integridad por SHA-256 contra el manifiesto | Implementado |
| 6 | Inventario de artefactos con ruta, tipo, tamaño, fecha, hash, uso y limitaciones | Implementado |
| 7 | API de estado del sistema, experimentos, panel, métricas, CORP, particiones, manifiesto y trazabilidad | Implementado |
| 8 | Pantalla de inicio con estado del backend, base de datos y datos experimentales | Implementado |
| 9 | Módulo de experimentos con R03 2026-1E, origen, estado, periodo y verificación | Implementado |
| 10 | Panel del experimento con resumen, unidades, particiones, métricas e intervalos | Implementado |
| 11 | Panel CORP con curva de confiabilidad, ECE, Brier, LogLoss, AUC y comparación antes/después | Implementado |
| 12 | Panel de trazabilidad con manifiesto, hashes, pruebas, auditoría y limitaciones | Implementado |
| 13 | Rótulo `NO_DISPONIBLE_EN_R03` para toda métrica ausente | Implementado |
| 14 | Pruebas de aceptación automatizadas | Implementado (84 pruebas) |
| 15 | Documentos del sprint y propuesta del Sprint 2 | Implementado |

---

## 4. Fuera del alcance

### 4.1 Prohibiciones explícitas respetadas

| Prohibición | Cumplimiento |
|---|---|
| No crear V10 ni otro repositorio | Se trabajó sólo sobre V9 |
| No duplicar la aplicación | No se creó ninguna aplicación paralela |
| No trasladar archivos a V8 | Nada se escribió en V8; sólo se leyó |
| No modificar R01, R02, R03 ni R04 | Los 77 artefactos de R03 conservan sus hashes |
| No modificar el manifiesto de R03 | El manifiesto original está intacto |
| No hacer commit ni push | No se ejecutó ninguno |
| No publicar la aplicación | No se publicó |
| No exponer a la red | Enlace forzado a `127.0.0.1` |
| No colocar claves ni secretos en el frontend | Verificado por prueba |
| No declarar validación humana ni institucional | Leyenda sintética propagada en toda respuesta |

### 4.2 Lo que queda fuera por diseño

- **Parametrizar agentes, roles, skills y flujos.** Es el objeto del Sprint 2.
- **Construir experimentos nuevos.** Este sprint sólo consulta uno ya ejecutado.
- **Reejecutar el motor estadístico de R03.** Se leen sus cifras publicadas, no se recalculan.
- **Duplicar la lógica CORP.** Se reutiliza `engines/corp/` cuando hace falta un cálculo propio, y se rotula como tal.
- **Validación humana real.** Requiere designación institucional (decisiones pendientes).
- **Validación institucional.** Requiere evidencia autorizada que no existe.

---

## 5. Criterios de aceptación (Definition of Done)

| ID | Criterio | Cómo se verifica |
|---|---|---|
| S1-01 | OpenSpec valida en modo estricto | `openspec validate sprint-01-localhost-r03-2026-1e --strict` |
| S1-02 | La aplicación arranca localmente | `start_local.ps1` termina con «SERVICIO EN MARCHA» |
| S1-03 | Backend saludable | `/api/salud` devuelve `estado=operativa` |
| S1-04 | Frontend accesible | `/` sirve las vistas 9 y 10 |
| S1-05 | R03 2026-1E identificado sin ambigüedad | Evidencia convergente de 5 condiciones |
| S1-06 | Datos R03 cargados desde artefactos verificables | Hashes recalculados y comparados |
| S1-07 | Panel de experimento funcional | `/api/r03/panel` con particiones y métricas |
| S1-08 | Panel CORP funcional con datos reales | `/api/r03/corp` con curvas e intervalos |
| S1-09 | Trazabilidad de cifras | Cada cifra declara su artefacto de origen |
| S1-10 | Artefactos históricos no modificados | 77 hashes recalculados antes y después |
| S1-11 | Privacidad verificada | Prueba estructural sobre las respuestas |
| S1-12 | Smoke tests aprobados | 12 endpoints verificados con contenido |
| S1-13 | Batería de regresión aprobada | 434 pruebas en verde |
| S1-14 | Auditoría adversarial final | Informe de auditoría independiente |
| S1-15 | Guía de ejecución y cierre publicados | `docs/SPRINT_01/` |

---

## 6. Riesgos identificados y su control

| # | Riesgo | Control implementado | Verificado por |
|---|---|---|---|
| 1 | Mostrar cifras de 2026-1S como 2026-1E | Identificación por evidencia convergente; candidatos descartados publicados | `test_p05`, `test_p11` |
| 2 | Modificar el origen al leer | Apertura en modo binario de lectura; hashes antes/después | `test_p12`, `test_p19` |
| 3 | Presentar un resultado sintético como validación real | Leyenda propagada desde el artefacto del propio experimento | `test_p11` |
| 4 | Inventar un valor para una métrica ausente | Rótulo único `NO_DISPONIBLE_EN_R03` con su motivo | `test_p10` |
| 5 | Duplicar el motor CORP y divergir | Se transportan las cifras publicadas, sin aritmética intermedia | `test_p08`, `test_p09` |
| 6 | Exponer el servicio a la red | Enlace forzado a loopback con rechazo explícito | `test_p17` |
| 7 | Terminar un proceso ajeno al detener | Verificación de identidad del proceso antes de terminar | `test_p17` |
| 8 | Bloquear el terminal al arrancar | Lanzamiento desacoplado de la tubería del padre | Verificado en ejecución real |

---

## 7. Trazabilidad hacia los cambios anteriores

Este sprint es **independiente y complementario** respecto de los dos cambios OpenSpec
existentes, que se conservan sin modificar:

| Cambio | Relación |
|---|---|
| `r04-reproducibility-and-security-remediation` | Este sprint **respeta** sus restricciones de privacidad y reproducibilidad. No cambia sus requisitos. |
| `r05-human-institutional-validation` | Este sprint **no** anticipa nada de R05. R03 2026-1E es sintético y así se declara. |

Ni el uno ni el otro se archivaron, se reemplazaron ni se mezclaron con este sprint.
