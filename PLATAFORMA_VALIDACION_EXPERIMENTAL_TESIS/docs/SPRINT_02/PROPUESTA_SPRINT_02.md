# Propuesta del Sprint 2

**Nombre:** `SPRINT_02_CONFIGURABLE_AGENT_WORKFLOWS`
**Cambio OpenSpec previsto:** `sprint-02-configurable-agent-workflows` (**no creado todavía**)
**Estado:** **propuesta documentada, no implementada**
**Fecha:** 2026-12-08

> **Este documento no implementa nada.** Ninguna de las funcionalidades descritas aquí se
> construyó durante el Sprint 1. El Sprint 2 tendrá su propia propuesta OpenSpec y su propia
> aprobación.

---

## 1. Objetivo

Evolucionar la plataforma desde una **herramienta de consulta de experimentos** hacia un
**entorno configurable de diseño y ejecución de experimentos**.

El Sprint 1 dejó la plataforma capaz de **leer** un experimento ya ejecutado. El Sprint 2 la
haría capaz de **componer** uno nuevo sin tocar código: definir quién evalúa, con qué
habilidades, bajo qué flujo, con qué modelo y con qué reglas.

### 1.1 La pregunta que responde

> ¿Puede el investigador diseñar y ejecutar un experimento nuevo —roles, agentes, flujos,
> fases, reglas y parámetros— desde la interfaz, sin editar código, y obtener un experimento
> tan trazable y verificable como R03 2026-1E?

---

## 2. Alcance previsto

Quince capacidades, en el orden en que dependen unas de otras:

| # | Capacidad | Qué resuelve |
|---|---|---|
| 1 | Gestor de roles | Definir los papeles del protocolo (evaluador, adjudicador, auditor) sin código |
| 2 | Gestor de skills | Declarar qué habilidades tiene cada rol y cómo se verifican |
| 3 | Diseñador de agentes y subagentes | Componer agentes a partir de rol, skill y modelo, y anidar subagentes |
| 4 | Configuración de modelos | Asociar un modelo y un esfuerzo de razonamiento a cada agente, con su justificación |
| 5 | Diseñador visual de workflows | Trazar el flujo de un experimento como grafo, no como lista de pasos |
| 6 | Gestor de fases | Declarar fases, sus puertas de entrada y sus condiciones de salida |
| 7 | Motor de reglas | Expresar reglas de decisión y umbrales como configuración verificable |
| 8 | Parametrización de experimentos | Definir un experimento completo como un documento de configuración con hash |
| 9 | Circuitos de evaluación humana | Modelar el protocolo A/B/C con cegamiento declarado |
| 10 | Circuitos de evaluación agéntica | Modelar el circuito equivalente con agentes, sin confundirlo con el humano |
| 11 | Integración HITL | Puntos de intervención humana dentro de un flujo automatizado |
| 12 | Comparador de flujos | Contrastar dos configuraciones y declarar si son comparables |
| 13 | Ejecución controlada de nuevos experimentos | Ejecutar una configuración con las mismas garantías que R03 |
| 14 | Trazabilidad de configuraciones | Versionar cada configuración con hash y hacerla reconstruible |
| 15 | Integración CORP como servicio configurable | Exponer la evaluación CORP como servicio parametrizable, sin duplicar el motor |

---

## 3. Lo que el Sprint 1 ya dejó listo para el Sprint 2

El Sprint 2 no parte de cero. El Sprint 1 dejó construidas las piezas que un entorno
configurable necesita:

| Pieza del Sprint 1 | Cómo la usa el Sprint 2 |
|---|---|
| Patrón de adaptador de sólo lectura | Toda configuración nueva se lee igual: verificar, validar, no escribir |
| Verificación de integridad por hash | Cada configuración versionada se sella y se verifica igual que R03 |
| Contrato de procedencia por cifra | Toda cifra de un experimento nuevo declara su origen |
| Rótulo `NO_DISPONIBLE_EN_R03` | Se generaliza: ninguna configuración incompleta se completa con valores inventados |
| Separación de 6 capas | Un diseñador de flujos se inserta como capa de configuración, sin tocar el motor |
| Motor estadístico de V9 | Se **reutiliza**; el Sprint 2 no construye uno paralelo |
| Puertas de coherencia (curva, periodo, integridad) | Se generalizan a validaciones de configuración |
| Patrón de prueba con control positivo | Toda validación nueva se prueba con un caso que debe fallar |

---

## 4. Lo que NO entra automáticamente en el Sprint 2

Estas cuatro materias **requieren autorizaciones que no existen** y **no se implementan** en
el Sprint 2 sin ellas:

| Materia | Autorización requerida |
|---|---|
| Validación institucional real | Evidencia institucional autorizada (decisión `DP-11`) |
| Nombramiento de evaluadores humanos | Designación formal (decisión `DP-12`) |
| Integración de datos confidenciales | Autorización de uso de datos (decisiones `DP-06`, `DP-07`) |
| Decisiones éticas o institucionales | Aprobación de comité, si aplica (decisión `DP-09`) |

El Sprint 2 construye el **instrumento** para configurar y ejecutar esos circuitos. **No**
declara validación humana ni institucional, y **no** sustituye evaluadores humanos por juicio
sintético.

### 4.1 Restricciones que el Sprint 2 hereda y debe respetar

1. Todo vive en V9. No se crea V10 ni otro repositorio.
2. No se modifican los artefactos históricos de R01 a R04 ni sus manifiestos.
3. La fuente estructural y la bóveda se leen en memoria; nunca se escriben ni se versionan.
4. Sin commit, sin push y sin publicar sin autorización expresa.
5. El servicio se enlaza exclusivamente a loopback.
6. Ninguna configuración incompleta se completa con valores inferidos.
7. No se duplica el motor estadístico ni la lógica CORP.
8. Toda afirmación sobre un resultado debe poder rastrearse a un artefacto.
9. Un proceso que termina sin ejecutar su aserción no cuenta como prueba superada.
10. La privacidad es una compuerta de escritura, no una revisión posterior.

---

## 5. Riesgos previsibles del Sprint 2

| # | Riesgo | Por qué importa | Control previsto |
|---|---|---|---|
| 1 | Un diseñador visual que produzca configuraciones no verificables | La trazabilidad se perdería en la interfaz | Toda configuración se serializa con hash y se verifica como un artefacto |
| 2 | Confundir circuito agéntico con validación humana | Es el defecto que la tesis existe para prevenir | Los dos circuitos se declaran y se almacenan por separado, con rótulos distintos |
| 3 | Que un flujo «configurado» no sea comparable con otro | Se compararían cosas distintas | Comparador que declara si dos configuraciones son comparables antes de contrastarlas |
| 4 | Duplicar el motor CORP al hacerlo «configurable» | Divergirían las cifras | El servicio configura **parámetros**, no reimplementa el cálculo |
| 5 | Ejecución no reproducible por estado oculto | Un experimento nuevo no sería auditable | Configuración congelada con hash, semilla registrada, y prohibición de reajustar sobre la evaluación |
| 6 | Que la interfaz permita escribir sobre artefactos históricos | Rompería la inmutabilidad | Permisos de sólo lectura explícitos en toda vista de consulta |
| 7 | Complejidad que impida verificar el conjunto | Un sistema que no se puede auditar no sirve para una tesis | Cada capacidad con su prueba de aceptación y su control positivo |

---

## 6. Criterios de aceptación previstos

El Sprint 2 debería cerrarse sólo si:

| ID | Criterio |
|---|---|
| S2-01 | OpenSpec valida en modo estricto |
| S2-02 | La configuración de un experimento se expresa sin tocar código |
| S2-03 | Toda configuración se versiona con hash y es reconstruible |
| S2-04 | Los circuitos humano y agéntico están declarados y separados |
| S2-05 | El comparador declara si dos flujos son comparables antes de contrastarlos |
| S2-06 | La ejecución de un experimento nuevo deja artefactos verificables |
| S2-07 | Los artefactos históricos permanecen intactos |
| S2-08 | El motor CORP no se duplica: se reutiliza con parámetros |
| S2-09 | Ninguna configuración incompleta se completa con valores inferidos |
| S2-10 | La privacidad se verifica con control positivo |
| S2-11 | Batería de regresión aprobada, incluida la del Sprint 1 |
| S2-12 | Auditoría adversarial independiente |
| S2-13 | Guía de uso y cierre publicados |

---

## 7. Dependencias y decisiones pendientes

El Sprint 2 **puede** construirse sin que estas decisiones estén resueltas, siempre que
declare la dependencia y no invente la respuesta:

| Decisión | Efecto si no se resuelve |
|---|---|
| `DP-01` a `DP-05` (privacidad e historial) | Afecta a la publicación, no a la construcción |
| `DP-06` a `DP-08` (datos institucionales y bóveda) | Los circuitos con datos reales no se pueden ejecutar |
| `DP-12` (evaluadores humanos) | El flujo humano no se constituye; la comparación se reduce a tres flujos |
| `DP-13` (evaluador independiente) | La auditoría queda como independencia de contexto, no de modelo |
| `DP-16` (unidad de análisis) | Afecta a la comparabilidad entre experimentos |
| `DP-17`, `DP-18` (equivalencia y réplicas) | Los contrastes de equivalencia no se pueden predeclarar |

---

## 8. Relación con los cambios OpenSpec existentes

| Cambio | Relación con el Sprint 2 |
|---|---|
| `sprint-01-localhost-r03-2026-1e` | **Antecedente directo.** Deja el patrón de lectura verificable y la interfaz de consulta |
| `r04-reproducibility-and-security-remediation` | **Restricción.** Sus exigencias de reproducibilidad y privacidad aplican al Sprint 2 |
| `r05-human-institutional-validation` | **Frontera.** El Sprint 2 construye el instrumento configurable; R05 es la validación humana real |

Ninguno de los tres se modifica, se reemplaza ni se archiva por causa del Sprint 2.

---

## 9. Qué haría falta para aprobar el Sprint 2

1. **Decisión del investigador** de iniciar el Sprint 2 con este alcance.
2. **Creación de su propio cambio OpenSpec** `sprint-02-configurable-agent-workflows` con
   propuesta, diseño, especificaciones y tareas.
3. **Validación estricta** de ese cambio antes de implementar nada.
4. **Definición de qué se mide** para declarar el sprint completado, con sus umbrales
   declarados antes de ejecutar —igual que R03 declaró sus objetivos O1–O9 antes de correr—.

**Sin esos cuatro pasos, este documento sigue siendo una propuesta y nada se implementa.**
