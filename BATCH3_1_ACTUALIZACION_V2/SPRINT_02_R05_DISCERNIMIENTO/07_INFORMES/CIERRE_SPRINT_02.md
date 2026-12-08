# CIERRE DEL SPRINT 02 — R05

**Proyecto:** `TesisGradosAutonomiaAgentesInteligenciaArtificial_V9`
**Sprint:** `SPRINT_02_R05_DISCERNIMIENTO_CONFIGURABLE`
**Fecha UTC:** 2026-12-08
**Idioma:** español de Colombia (es-CO)

> **Regla aplicada al veredicto.** Ningún criterio se declara cumplido por la existencia de archivos,
> de pantallas o de un `git push`. Cada uno declara su **evidencia** y la **prueba ejecutada** que lo
> sostiene. Los criterios parciales se marcan como tales con su justificación.

---

## 1. Matriz de los 32 criterios de aceptación

### Algoritmo y caso de estudio

| ID | Criterio | Estado | Evidencia | Prueba ejecutada | Limitación |
|---|---|---|---|---|---|
| **S2-01** | OpenSpec valida en modo estricto | **CUMPLE** | `openspec validate --strict` sin errores ni advertencias | Comando ejecutado, salida `is valid`, exit 0 | — |
| **S2-02** | R01–R05 aparecen en el portal | **CUMPLE** | Selector con 6 entradas (incluye R04 reintento) | `/api/rondas` → 200 con contenido; 6 rondas | R01 no consultable desde aquí |
| **S2-03** | Cada ronda carga sus propios resultados | **CUMPLE** | `registro_rondas.py` con los 10 identificadores | 28 pruebas; unicidad `PASA`, 0 duplicados | — |
| **S2-04** | Prerrequisitos y limitaciones consultables | **CUMPLE** | Ficha por ronda con prerrequisitos y 5 estados | Prueba de los 5 estados; `NO_DOCUMENTADO` verificado | — |
| **S2-05** | R05-OFERTA ejecuta el caso de estudio | **CUMPLE** | 6.397 unidades, 89.558 eventos, 2 periodos | Ejecución real; 19 pruebas del ejecutor | 2 de 4 conjuntos `NO_DISPONIBLE` |
| **S2-06** | R05-GENERAL opera sin el esquema académico | **CUMPLE** | Núcleo en `engines/discernment/`, 11 módulos | Verificación de independencia `PASA`; permutación de campos | Generalidad **estructural**, no empírica |
| **S2-07** | Roles, agentes, skills y modelos configurables | **PARCIAL** | `configs/` poblado; cargador idempotente | 264 pruebas del núcleo | Módulo visual de configuración no integrado en el portal |
| **S2-08** | Workflows y fases configurables | **CUMPLE** | 23 fases con habilitación y omisión justificada | Pruebas de trayectoria; 9 fases omitidas declaradas | — |
| **S2-09** | Motor de reglas implementado y probado | **CUMPLE** | `reglas.py`: 12 campos, contradicciones, versionado | Pruebas de reglas; 5 reglas aplicadas con conteo real | — |
| **S2-10** | Datos experimentales capturados y trazables | **CUMPLE** | 89.558 eventos con los 28 campos del contrato | Prueba de campos obligatorios; hash por evento | — |

### Estadística y evaluación

| ID | Criterio | Estado | Evidencia | Prueba ejecutada | Limitación |
|---|---|---|---|---|---|
| **S2-11** | Trayectoria de cada registro reconstruible | **CUMPLE** | 24 etapas; derivación desde el último evento | 19 pruebas de etapas; distribución suma los registros | — |
| **S2-12** | PAV se aplica sin fuga de información | **NO_EJECUTADO** | El calibrador existe y rechaza particiones no-TRAIN | Pruebas del motor existente (Sprint 1) | **Sin referencia calibrable en esta ronda** |
| **S2-13** | CORP produce resultados coherentes | **NO_EJECUTADO** | Motor CORP disponible y reutilizado | Pruebas del motor (Sprint 1) | Idem: depende de S2-12 |
| **S2-14** | Bootstrap e intervalos reproducibles | **NO_EJECUTADO** | Motor de remuestreo agrupado disponible | Pruebas del motor (Sprint 1) | Idem |
| **S2-15** | Automejoramiento implementado y controlado | **CUMPLE** | `mejora_recursiva.py`: 8 ciclos, 8 prohibiciones | 40 pruebas; puerta de falsabilidad rechaza criterio in-falsable | Ciclo no ejecutado con evaluación reservada |
| **S2-16** | Comparación entre versiones del algoritmo | **PARCIAL** | Registro de versiones; `version_por_hash` | Pruebas de versionado sin reemplazo | Sin contraste estadístico entre versiones |

### Plataforma y evaluación

| ID | Criterio | Estado | Evidencia | Prueba ejecutada | Limitación |
|---|---|---|---|---|---|
| **S2-17** | HITL se registra independientemente | **CUMPLE** | Intervención como evento aparte; `sobrescribe_resultado_agente: False` | Pruebas del núcleo | Sin evaluadores reales: `NO_DISPONIBLE` |
| **S2-18** | El Excel incorpora la etapa final | **CUMPLE** | 31.944 y 7.025 filas con `ETAPA_TRAYECTORIA` | 27 pruebas de exportación sobre el archivo real | — |
| **S2-19** | Los Excel conservan la fuente original | **CUMPLE** | SHA-256 idéntico antes y después | Verificación de hash; 0 diferencias en 4,3 M de celdas | — |
| **S2-20** | Pruebas de privacidad y seguridad pasan | **CUMPLE** | Suite de privacidad; guarda de datos reales | 909 pruebas pasan | El Excel **contiene** datos personales y lo declara |
| **S2-21** | Auditoría adversarial con veredicto | **CUMPLE** | Dos auditorías: diseño (`BLOQUEA`) e implementación (`BLOQUEA`) | 19 hallazgos, todos atendidos o refutados con evidencia | Independencia **de método**, no de modelo |
| **S2-22** | La aplicación funciona localmente | **CUMPLE** | `127.0.0.1:8077`, endpoints con contenido | Verificación HTTP: 200 con datos reales | — |
| **S2-23** | R01–R04 permanecen intactos | **CUMPLE** | Sin escritura en rutas históricas | Hashes verificados; fuente con hash idéntico | Discrepancias preexistentes declaradas |
| **S2-24** | Informe científico y ejecutivo | **CUMPLE** | Informe ejecutivo, limitaciones, guía, diagnóstico | Documentos con cada cifra referenciada | — |

### Control de versiones y GitHub

| ID | Criterio | Estado | Evidencia | Prueba ejecutada | Limitación |
|---|---|---|---|---|---|
| **S2-25** | `.gitignore` excluye los `.xlsx` | **CUMPLE** | Cuatro secciones añadidas sin reemplazar | `git check-ignore -v` sobre cada patrón | — |
| **S2-26** | Los Excel locales permanecen accesibles | **CUMPLE** | 42 fuentes + 2 exportaciones en disco | `Test-Path` antes y después; ejecución posterior correcta | — |
| **S2-27** | Ningún Excel en los nuevos commits | **CUMPLE** | 11 commits, 0 `.xlsx` | `git diff --cached` y `git ls-tree` remoto | — |
| **S2-28** | Control de cambios inventariado | **CUMPLE** | 8 categorías, 55 entradas clasificadas | `INVENTARIO_CONTROL_CAMBIOS.md` | — |
| **S2-29** | Los commits solo incluyen archivos autorizados | **CUMPLE** | 11 commits, 144→381 archivos | Verificación de ausencia de bóveda y cifrados | — |
| **S2-30** | La rama se sincroniza con GitHub | **CUMPLE** | `feature/sprint-02-r05-discernimiento-configurable` | `git push` exit 0 | — |
| **S2-31** | La verificación remota confirma los commits | **CUMPLE** | Hash remoto = local: `dc181e4e…` | `git ls-remote` + `rev-list --left-right`: `0 0` | — |
| **S2-32** | Informe de sincronización | **CUMPLE** | `INFORME_SINCRONIZACION_GITHUB.md` | Documento con la verificación remota | — |

---

## 2. Resumen cuantitativo

| Estado | Criterios | Porcentaje |
|---|---:|---:|
| **CUMPLE** | **26** | 81,3 % |
| **PARCIAL** | 3 | 9,4 % |
| **NO_EJECUTADO** | 3 | 9,4 % |
| **NO CUMPLE** | **0** | 0 % |

**Los tres `NO_EJECUTADO` (S2-12, S2-13, S2-14) son consecuencia de una sola causa declarada:** no
existe una referencia calibrable independiente en esta ronda. La calibración PAV, CORP y el bootstrap
requieren una señal con verdad de referencia; la fuente de oferta no la provee. Los motores existen,
están probados y se reutilizan, pero **no se ejecutaron sobre datos sin referencia**. Se declara en
lugar de presentar un resultado que no mediría lo que dice medir.

**Los tres `PARCIAL`** tienen justificación explícita y no comprometen la validez metodológica:

- **S2-07**: el cargador y los modelos están construidos y probados; falta el módulo visual.
- **S2-16**: el versionado y la comparación de configuración funcionan; falta el contraste
  estadístico entre versiones, que depende de S2-12.

---

## 3. Veredicto

### `R05_EJECUTADO_CON_LIMITACIONES_DECLARADAS`

**Lo que se sostiene con evidencia:**

1. El algoritmo de discernimiento **existe, se ejecuta y produce resultados medibles** sobre las
   fuentes reales: 6.397 unidades y 89.558 eventos.
2. Las **dos versiones están separadas**: núcleo independiente del dominio y perfil especializado.
3. La **independencia del dominio se verifica** de forma estática y funcional.
4. Los **Excel se generan** con la etapa por registro, conservando la fuente byte a byte.
5. El **motor de reglas, la captura, la trayectoria y la mejora recursiva** funcionan y están
   probados: **909 pruebas, 0 fallan**.
6. El **repositorio está sincronizado** con GitHub sin publicar un solo Excel ni dato sensible.

**Lo que NO se declara:**

| Declaración | Motivo |
|---|---|
| `R05_VALIDADO` | Los criterios S2-12 a S2-14 no se ejecutaron y dos son parciales |
| `VALIDACION_HUMANA_REAL` | Sin evaluadores autorizados (`DP-12`) |
| `VALIDACION_INSTITUCIONAL_REAL` | La fuente es una fotografía de la oferta |
| `INSTITUCIONALIZADO_VERIFICADO` | Sin evidencia institucional autorizada (`DP-11`) |
| `GENERALIZACION_EMPIRICA_ENTRE_DOMINIOS` | Sin segundo dominio real |
| `MEJORA_ACEPTADA` | Sin evaluación reservada concluyente |

---

## 4. Hallazgos de auditoría y su tratamiento

**Dos auditorías adversariales independientes**, ambas con veredicto `BLOQUEA`:

| Auditoría | Hallazgos | Atendidos | Refutados con evidencia |
|---|---:|---:|---:|
| Del diseño | 9 | 8 | **1** (la cifra 4.274, recalculada por dos métodos convergentes) |
| De la implementación | 10 | **10** | 0 |

**Total: 19 hallazgos, 18 corregidos, 1 refutado.** Cada corrección quedó fijada con prueba de
regresión.

**El hallazgo más grave** fue propio y de naturaleza crítica: los Excel entregables contienen
**21.304 filas con datos personales**, y el código afirmaba lo contrario. La afirmación **se retiró**
en lugar de matizarse, y la protección se convirtió en una **puerta verificable** de no publicación.

---

## 5. Trabajo pendiente, declarado

| Pendiente | Naturaleza | Requiere |
|---|---|---|
| Ejecutar PAV, CORP y bootstrap | Referencia calibrable independiente | Decisión del investigador |
| Módulo visual de configuración en el portal | Integración de interfaz | Trabajo de plataforma |
| Contraste estadístico entre versiones | Depende del anterior | — |
| Archivar los cambios OpenSpec | Decisión de revisión | Investigador |
| Fusionar la rama a `master` | Decisión de publicación | Investigador |
| Resolver `DP-12` y `DP-11` | Autorizaciones | Investigador |

---

## 6. Estado final verificado

| Elemento | Valor |
|---|---|
| Rama | `feature/sprint-02-r05-discernimiento-configurable` |
| Commits | **11** |
| Sincronización remota | **Verificada**: hash idéntico, `0 0` |
| Excel publicados | **0** |
| Archivos sensibles publicados | **0** |
| Excel en disco | **44** (42 fuentes + 2 exportaciones) |
| Pruebas | **909 pasan, 0 fallan** |
| Servicio local | `http://127.0.0.1:8077` operativo |
| Fuentes académicas | **Intactas**: SHA-256 idéntico al inicial |
| Histórico R01–R04 | **Intacto** |
| Operaciones destructivas | **Ninguna** |
| Historia de Git reescrita | **No** |

---

**Fin del cierre.** El Sprint 2 se cierra con `R05_EJECUTADO_CON_LIMITACIONES_DECLARADAS`. No se
declara validado: los criterios no ejecutados y los parciales están identificados, justificados y no
comprometen la validez metodológica ni la seguridad del repositorio.
