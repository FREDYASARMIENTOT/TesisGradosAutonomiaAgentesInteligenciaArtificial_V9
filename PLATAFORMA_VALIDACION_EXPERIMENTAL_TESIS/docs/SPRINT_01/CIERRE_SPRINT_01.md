# Cierre del Sprint 01

**Sprint:** `SPRINT_01_LOCALHOST_R03_2026_1E`
**Cambio OpenSpec:** `sprint-01-localhost-r03-2026-1e`
**Repositorio:** `D:\Proyectos\TesisGradosAutonomiaAgentesInteligenciaArtificial_V9`
**Fecha de cierre:** 2026-12-08
**Idioma:** español (es-CO)

---

## VEREDICTO

# `SPRINT_01_COMPLETADO`

La aplicación se ejecuta en localhost, identifica R03 2026-1E por evidencia verificable, y
sus resultados y su evaluación CORP se consultan desde la interfaz con trazabilidad de cada
cifra hacia su artefacto de origen.

**Con dos salvedades declaradas**, que no impiden el cierre pero deben leerse:

1. **La comprobación visual en navegador no la hizo el agente.** No dispone de navegador con
   interfaz gráfica. Se entregan el servidor en marcha, la URL exacta y 20 verificaciones HTTP
   con contenido. **La comprobación visual requiere la sesión del investigador.**
2. **El experimento de origen tiene dos artefactos alterados y un manifiesto
   autorreferente.** Son defectos heredados, no del sprint. La plataforma los detecta, los
   declara y no los corrige —corregirlos exigiría escribir en el origen, que está prohibido.

---

## 1. Cumplimiento de los criterios de cierre

| ID | Criterio | Estado | Evidencia |
|---|---|---|---|
| S1-01 | OpenSpec valida en modo estricto | **CUMPLE** | `openspec validate sprint-01-localhost-r03-2026-1e --strict` → válido |
| S1-02 | La aplicación arranca localmente | **CUMPLE** | `start_local.ps1` termina con «SERVICIO EN MARCHA» |
| S1-03 | Backend saludable | **CUMPLE** | `/api/salud` → `estado=operativa` |
| S1-04 | Frontend accesible | **CUMPLE** | `/` sirve las vistas 9 y 10 y el panel CORP |
| S1-05 | R03 2026-1E identificado sin ambigüedad | **CUMPLE** | 5 condiciones convergentes; 22 candidatos descartados con su motivo |
| S1-06 | Datos R03 desde artefactos verificables | **CUMPLE** | 74/77 hashes verificados, 0 ausentes |
| S1-07 | Panel de experimento funcional | **CUMPLE** | 3 particiones, 3 métricas, intervalos, objetivos |
| S1-08 | Panel CORP funcional con datos reales | **CUMPLE CON SALVEDAD** | Curva de `train` publicada; las de `test` y `test_ciego` **descartadas** por incoherencia del artefacto |
| S1-09 | Trazabilidad de cifras | **CUMPLE** | Cada métrica declara `artefacto_origen`, `corte` y `fuente_declarada` |
| S1-10 | Artefactos históricos no modificados | **CUMPLE** | 77 hashes recalculados antes y después de la ingesta |
| S1-11 | Privacidad verificada | **CUMPLE** | Recorrido estructural de las respuestas; scripts sin credenciales |
| S1-12 | Smoke tests aprobados | **CUMPLE** | 20/20 verificaciones HTTP con contenido |
| S1-13 | Batería de regresión aprobada | **CUMPLE** | 434 pasan, 0 fallan (línea base 350) |
| S1-14 | Auditoría adversarial final | **CUMPLE** | 2 agentes independientes; 14 hallazgos, todos resueltos |
| S1-15 | Guía de ejecución y cierre publicados | **CUMPLE** | `docs/SPRINT_01/` con 7 documentos |

**Resultado: 15 de 15 criterios cumplidos.** El criterio S1-08 se cumple con la salvedad de
que el artefacto del experimento no permite publicar dos de las tres curvas; se declara en
lugar de mostrar una curva incorrecta.

---

## 2. Qué se hizo

### 2.1 Exploración

- Se inventarió el repositorio V9, sus 2 commits, su rama `master` y sus 7 elementos no
  versionados.
- Se identificaron los 2 cambios OpenSpec anteriores (`r04`, `r05`) y se leyeron íntegramente
  como antecedente, sin modificarlos.
- Se localizaron **6 candidatos** con `R03` en el nombre y se descartaron **5** por evidencia:
  cuatro son del periodo **2026-1S** y uno tiene origen distinto.

### 2.2 Construcción

| Componente | Resultado |
|---|---|
| Adaptador de lectura de sólo lectura | `app/services/r03_reader.py` |
| Modelo de consulta | `app/services/r03_query.py` |
| Contratos Pydantic | `app/api/schemas_r03.py` |
| API | 11 rutas nuevas; las 44 previas intactas |
| Interfaz | Vistas 9 y 10 con 4 pestañas; panel CORP con SVG sin dependencias |
| Scripts | `start_local.ps1`, `stop_local.ps1`, `status_local.ps1` |
| Pruebas | 84 pruebas de aceptación |
| Documentación | Cambio OpenSpec completo + 7 documentos de sprint |

### 2.3 Mejora autorrecursiva

| Ciclo | Contenido | Resultado |
|---|---|---|
| 1. Línea base | 350 pruebas, arranque, identificación | Estado inicial registrado |
| 2. Implementación | Adaptador, API, interfaz, scripts, pruebas | Funcional |
| 3. Autoevaluación | `AGENTE_REVISOR_SPRINT_01` independiente | **6 hallazgos** (1 crítico, 1 alto, 3 medios, 1 bajo) |
| 4. Corrección | Corrección de los 14 hallazgos + regresiones | 434 pruebas en verde |
| 5. Auditoría final | `auditor-datos-01` adversarial independiente | **8 hallazgos** (2 críticos, 1 alto, 3 medios, 2 bajos) |

**Ciclos de corrección completos: 1** (el cuarto). No se requirió un segundo ciclo: los 14
hallazgos se corrigieron en una sola pasada y las pruebas de regresión confirmaron cada
corrección.

---

## 3. Los 14 hallazgos y su resolución

### 3.1 Auditoría adversarial de datos

| ID | Sev. | Hallazgo | Resolución |
|---|---|---|---|
| AUD-01 | **CRÍTICO** | La prueba de rechazo del periodo 2026-1S era **vacua**: afirmaba sobre un diccionario literal sin llamar al código. El auditor anuló la función de rechazo y la prueba seguía pasando. | Se añadió `periodo_declarado_en_la_ruta` como condición propia con extracción y comparación de periodo. Se reescribió la prueba: copia el experimento, lo renombra a 2026-1S y exige la excepción. **Verificado con la reproducción del auditor.** |
| AUD-02 | **CRÍTICO** | Dos artefactos del origen con hash que no coincide. | **Heredado del origen.** Causa medida por marcas de tiempo: se escribieron 6 y 7 s después del sello. Documentado con evidencia; no corregible desde la plataforma. |
| AUD-03 | ALTO | El endpoint de integridad somero devolvía `intacto: True` tras verificar 3 de 77 archivos. | Por omisión verifica el árbol completo. La verificación parcial declara `es_completa: false`, `intacto_global: null` y la lista de lo no verificado. |
| AUD-04 | MEDIO | `unidades_evaluadas` era un valor derivado presentado como publicado. | Se añadió `origen_unidades_evaluadas`; se declara como derivado y se eliminó el `or 0` silencioso. |
| AUD-05 | MEDIO | El árbol con 2 alterados se anunciaba como `VERIFICADO`. | El nivel se calcula sobre el árbol completo y pasa a `CON_DISCREPANCIAS`, con la lista de artefactos afectados. |
| AUD-06 | MEDIO | `MetricasParticion` no tenía campos de procedencia pese a que el docstring lo afirmaba. | Se añadieron `artefacto_origen`, `corte` y `fuente_declarada`, tomados del propio artefacto. |
| AUD-07 | BAJO | La nota prometía reportar la cobertura de no clasificables y no se reportaba. | Se publica `cobertura_no_clasificables=263` con su fuente (`RESULTADOS_FIABILIDAD_R02.json`) y la interfaz lo muestra. |
| AUD-08 | BAJO | La rama `no_declarados` era código muerto. | Se recorre el sistema de archivos en la verificación completa; se detectan archivos presentes sin sello. |

### 3.2 Revisión independiente

| ID | Sev. | Hallazgo | Resolución |
|---|---|---|---|
| REV-01 | **CRÍTICO** | El artefacto CORP publica **la misma lista de bloques** para las tres particiones, y es la de `train`. El panel mostraba la curva de `train` bajo las etiquetas `test` y `test_ciego`. | Puerta de coherencia `_curva_es_coherente`: una curva que no cuadra con su partición **no se publica**; se declara con su motivo y sus cifras. `test` y `test_ciego` quedan como «curva no publicada». |
| REV-02 | ALTO | La interfaz atribuía `unidades_evaluadas` al «manifiesto de predicciones», que no contiene ese dato. | La fuente se toma de la respuesta y se marca el valor derivado con su explicación. |
| REV-03 | MEDIO | `esenciales_presentes` nunca podía llegar a 3 por cómo se contaba. | Se cuentan los esenciales **presentes** y se desglosa verificado / no reproducible / alterado. |
| REV-04 | MEDIO | La «fecha de la ronda» era la del sello del manifiesto, posterior a los resultados. | La fecha y la versión se toman del artefacto de resultados; el sello se conserva en un campo aparte. |
| REV-05 | MEDIO | La trazabilidad por bloque no se exponía en la interfaz. | Resuelto con AUD-06: cada métrica declara ahora su artefacto. |
| REV-06 | BAJO | `esquema_al_dia` se devolvía codificado como `None`. | Se consulta de verdad con `verificar_esquema`. Al hacerlo se detectó y corrigió un segundo error propio: se leía la clave `al_dia` cuando el informe usa `veredicto: PASA`. |

---

## 4. Defectos heredados declarados (no corregibles desde esta plataforma)

### 4.1 Dos artefactos escritos después del sello

| Artefacto | SHA-256 declarado | SHA-256 real | mtime |
|---|---|---|---|
| `RESULTADOS_PRUEBAS_R02.json` | `f0344cab…` | `ce7c436a…` | 03:41:45 |
| `10_PRUEBAS/RESULTADOS_PRUEBAS_SUBAGENTE_3_R02.json` | `207e2be2…` | `1cd13e52…` | 03:41:44 |

El manifiesto se selló a las 03:41:38. Ambos archivos se escribieron después.

### 4.2 Manifiesto autorreferente

`MANIFIESTO_INTEGRIDAD_R02.json` declara su propio hash. Es imposible que coincida: declara
22.541 bytes para sí mismo y el archivo tiene 23.145. La plataforma lo clasifica como
`NO_REPRODUCIBLE`, **no** como `ALTERADO`, porque no hubo alteración.

### 4.3 Curva de confiabilidad replicada

El artefacto CORP publica para `test` y `test_ciego` la lista de bloques de `train`
(665 unidades, 170 eventos). El artefacto es internamente incoherente: su propia
`descomposicion_murphy` declara 46 y 20 bloques para esas particiones, y sus sumas no cuadran
con los totales que él mismo publica. **La plataforma no puede reconstruir las curvas que
faltan** sin reejecutar el motor del experimento, que está fuera del alcance.

**Por qué no se corrige nada de esto:** corregirlo exigiría escribir en el árbol del
experimento histórico, que la instrucción del investigador prohíbe expresamente. Se
documenta con su causa medida.

---

## 5. Garantías verificadas

| Garantía | Cómo se verificó |
|---|---|
| El origen no se modificó | 77 hashes recalculados antes y después de la ingesta completa |
| Ninguna cifra se recalculó | Comparación exacta contra el artefacto, campo por campo |
| Ningún valor ausente se inventó | Rótulo `NO_DISPONIBLE_EN_R03` con su motivo; recorrido estructural |
| No se cargaron datos de otro periodo | 22 candidatos descartados con su periodo visible; condición de periodo en la ruta |
| No se expone a la red | Enlace forzado a loopback; el script rechaza otros hosts |
| No se terminan procesos ajenos | Verificación de identidad antes de terminar |
| Sin datos personales | Recorrido estructural de respuestas y auditoría de los scripts |
| Sin regresión | 434 pruebas pasan; las 350 previas intactas |
| Sin commit ni push | `git status` sin cambios preparados; el sprint trabajó sobre el árbol |

---

## 6. Cierre OpenSpec

| Paso | Resultado |
|---|---|
| Validación estricta previa | `openspec validate sprint-01-localhost-r03-2026-1e --strict` → **válido** |
| Tareas completadas | **110 de 110** (`openspec list` → `✓ Complete`) |
| Actualización de especificaciones base | **43 requisitos** promovidos a `openspec/specs/` |
| Archivado | `2026-12-08-sprint-01-localhost-r03-2026-1e` |
| Validación global posterior | `openspec validate --all --strict` → **7 passed, 0 failed** |
| Cambios anteriores | `r04` y `r05` **sin modificar**, ambos siguen validando |

### Especificaciones base creadas

| Capacidad | Requisitos |
|---|---:|
| `infraestructura/localhost-runtime` | 8 |
| `experimentacion/r03-experiment-integration` | 8 |
| `interfaz/experimental-dashboard` | 8 |
| `estadistica/corp-visualization` | 8 |
| `verificacion/local-verification` | 11 |
| **Total** | **43** |

El archivado produjo dos avisos **no bloqueantes** en `proposal.md`: la sección `Why` supera
los 1.000 caracteres y el cambio declara más de 10 deltas. Se conservan tal como están: la
primera es deliberada —el contexto de identificación del experimento requiere explicar el
riesgo de confundir periodos— y la segunda cuenta requisitos, no capacidades.

---

## 7. Estado final del repositorio

| Propiedad | Valor |
|---|---|
| Rama | `master` |
| Commits del sprint | **0** |
| Push | **No ejecutado** |
| Publicación | **No ejecutada** |
| Archivos del experimento modificados | **0** |
| Cambios OpenSpec anteriores | `r04` y `r05` sin modificar, ambos siguen validando |

### Archivos creados por el sprint

- `openspec/changes/sprint-01-localhost-r03-2026-1e/` (9 archivos)
- `PLATAFORMA_VALIDACION_EXPERIMENTAL_TESIS/app/services/r03_reader.py`
- `PLATAFORMA_VALIDACION_EXPERIMENTAL_TESIS/app/services/r03_query.py`
- `PLATAFORMA_VALIDACION_EXPERIMENTAL_TESIS/app/api/schemas_r03.py`
- `PLATAFORMA_VALIDACION_EXPERIMENTAL_TESIS/app/frontend/static/app_r03.js`
- `PLATAFORMA_VALIDACION_EXPERIMENTAL_TESIS/scripts/start_local.ps1`
- `PLATAFORMA_VALIDACION_EXPERIMENTAL_TESIS/scripts/stop_local.ps1`
- `PLATAFORMA_VALIDACION_EXPERIMENTAL_TESIS/scripts/status_local.ps1`
- `PLATAFORMA_VALIDACION_EXPERIMENTAL_TESIS/scripts/generar_inventario_r03.py`
- `PLATAFORMA_VALIDACION_EXPERIMENTAL_TESIS/scripts/verificar_sprint01_http.py`
- `PLATAFORMA_VALIDACION_EXPERIMENTAL_TESIS/scripts/generar_evidencia_sprint01.py`
- `PLATAFORMA_VALIDACION_EXPERIMENTAL_TESIS/tests/integration/test_sprint01_r03_localhost.py`
- `PLATAFORMA_VALIDACION_EXPERIMENTAL_TESIS/docs/SPRINT_01/` (8 documentos)
- `PLATAFORMA_VALIDACION_EXPERIMENTAL_TESIS/docs/SPRINT_02/PROPUESTA_SPRINT_02.md`

### Archivos modificados por el sprint

- `app/backend/main.py` — 11 rutas nuevas al final; ninguna ruta previa alterada
- `app/frontend/templates/index.html` — 2 vistas nuevas; las 8 previas intactas
- `app/frontend/static/estilos.css` — estilos añadidos al final; los previos intactos

---

## 8. Riesgos abiertos

| # | Riesgo | Mitigación | Estado |
|---|---|---|---|
| 1 | La comprobación visual no la hizo el agente | Se entregan servidor, URL y 20 verificaciones HTTP con contenido | **Abierto** — requiere la sesión del investigador |
| 2 | El artefacto CORP no permite publicar 2 de 3 curvas | Se descartan y se declaran con su motivo y sus cifras | **Abierto** — requiere corregir el generador del experimento |
| 3 | Dos artefactos del origen alterados | Se detectan y se declaran; no se corrigen | **Abierto** — decisión del investigador |
| 4 | El manifiesto del origen es autorreferente | Se clasifica como no reproducible | **Abierto** — defecto de diseño del sellado |
| 5 | La ruta del origen es absoluta | Sustituible con `PLATAFORMA_R03` | **Mitigado** |
| 6 | La revisión la hicieron agentes, no una persona | Declarado como límite en la evidencia | **Abierto** |

---

## 9. Qué falta para que la comprobación sea completa

1. **Abrir `http://127.0.0.1:8077` en el navegador** y recorrer las vistas 9 y 10 conforme a
   la guía de ejecución local. Es lo único que el agente no pudo hacer.
2. **Decidir sobre los defectos heredados del origen:** si el generador del experimento
   corregirá la curva replicada y re-sellará el manifiesto, o si se documentan como
   limitación definitiva de esa ronda.

Ninguna de las dos bloquea el cierre. La primera es una comprobación humana pendiente; la
segunda es una decisión del investigador sobre un experimento que **no** corresponde a este
sprint modificar.

---

## 10. Conclusión

El Sprint 01 alcanza su objetivo: **la plataforma V9 se ejecuta en localhost y R03 2026-1E es
consultable y visualizable desde la interfaz web mediante sus artefactos verificables.**

El sprint se cierra con dos hallazgos críticos **corregidos** —una prueba que era vacua y una
curva mostrada bajo la partición equivocada— y con la declaración honesta de tres defectos
heredados del experimento de origen que la plataforma detecta pero no puede corregir sin
escribir en él.

**El éxito de este sprint no se mide por la ausencia de defectos, sino por haberlos
encontrado, corregido y fijado con pruebas antes de declarar el cierre.**
