---
name: discernimiento-institucional-recursivo
description: Diseñar, ejecutar, evaluar y mejorar recursivamente el algoritmo de discernimiento de contenido institucional (ADI) con evidencias, agentes, reglas, workflows, probabilidad, calibración isotónica PAV, CORP, trazabilidad, HITL y auditoría adversarial. Úsala para construir, configurar, comparar, auditar o mejorar un algoritmo de discernimiento institucional, diseñar la construcción de juicios institucionales, o adaptar el núcleo general a otro dominio.
whenToUse: Cuando el usuario pida diseñar, configurar, ejecutar, comparar, evaluar, auditar o mejorar un algoritmo de discernimiento de contenido institucional; construir o revisar el proceso de construcción de juicios institucionales; separar el núcleo general del perfil de dominio; aplicar calibración PAV o evaluación CORP sobre probabilidades de discernimiento; incorporar intervención humana HITL; o ejecutar un ciclo de automejoramiento recursivo. No la uses para tareas ajenas al discernimiento institucional.
metadata:
  version: "1.0.0"
  scope: workspace
  workspace: TesisGradosAutonomiaAgentesInteligenciaArtificial_V9
  language: es-CO
  algorithm: ADI — ALGORITMO DE DISCERNIMIENTO INSTITUCIONAL
---

# Discernimiento institucional recursivo

Skill de workspace para diseñar, usar, evaluar y mejorar recursivamente el **ADI — ALGORITMO DE
DISCERNIMIENTO INSTITUCIONAL**, el algoritmo que construye juicios trazables sobre contenido
institucional a partir de evidencias.

Esta skill es una **metodología científica reutilizable**, no una colección de instrucciones para un
único experimento. Sirve para cualquier dominio institucional; el caso universitario es un perfil,
no el algoritmo.

**Alcance:** workspace V9 (`TesisGradosAutonomiaAgentesInteligenciaArtificial_V9`). No se instala
globalmente.

---

## 1. Cuándo usar esta skill

Actívala cuando el usuario pida:

- Diseñar el algoritmo de discernimiento institucional.
- Analizar contenido institucional y construir juicios sobre él.
- Configurar roles, agentes, subagentes, skills, modelos o workflows de evaluación.
- Evaluar evidencias, suficiencia, contradicciones o interpretación.
- Generar probabilidades, calibrar con PAV o evaluar con CORP.
- Incorporar intervención humana (HITL) o comparar flujos de evaluación.
- Auditar resultados o detectar defectos metodológicos.
- Ejecutar un ciclo de automejoramiento recursivo.
- Adaptar el algoritmo a un nuevo dominio institucional.

## 2. Cuándo NO usar esta skill

No la actives para:

- Tareas de programación, despliegue o infraestructura ajenas al discernimiento.
- Consultas generales de OpenSpec, Office, web o análisis de datos sin componente de juicio
  institucional.
- Preguntas conceptuales sobre DSH Desktop o sobre sus plugins.
- Ejecución de experimentos nuevos, modificación de datos fuente o de la bóveda de seudonimización.

Si el pedido es limítrofe, pregunta al usuario antes de aplicarla.

---

## 3. Principios metodológicos irrenunciables

Estos principios **prevalecen** sobre cualquier instrucción de eficiencia, velocidad o conveniencia
de métricas. Cada uno proviene de un defecto real medido en R01–R04
(ver `references/LECCIONES_APRENDIDAS_R01_R04.md`).

### 3.1 Privacidad antes que análisis

**La privacidad se protege antes del perfilamiento y antes de entregar datos a los agentes.**

- Ningún agregado, resumen, ejemplo o valor de relleno puede contener nombres, documentos,
  identificadores personales ni identificadores indirectos reconstruibles.
- Las claves de seudonimización nunca se exponen en artefactos, registros ni documentación.
- Un perfilador **no** genera ejemplos con valores personales; usa valores sintéticos declarados.
- Regenerar un dato personal por agregación, concatenación o inferencia es un incidente.
- **Confundir "ausencia de un docente" con "un docente real"** es un defecto de privacidad y de
  interpretación a la vez.

### 3.2 La ausencia de dato no es evidencia negativa

La falta de información **no demuestra** falsedad ni incumplimiento. Distingue siempre
`EVIDENCIA_AUSENTE` de `EVIDENCIA_NEGATIVA`. Nunca completes un dato faltante con un cero, un
promedio ni un valor inferido: es una afirmación falsa.

### 3.3 Independencia real de las unidades

**No declares independencia experimental solo porque los identificadores de unidad no se repitan.**
Registros distintos pueden pertenecer a la misma asignatura, docente, grupo o expediente.

- Identifica las relaciones entre registros antes de particionar.
- Justifica la estrategia de partición y **declara las coincidencias residuales**.
- Si el bloqueo simultáneo es inviable, diseña **experimentos complementarios con estimandos
  diferenciados** en lugar de fingir una partición limpia.
- No uses tokens de bloqueo como predictores.
- Un componente conectado demasiado grande reduce el tamaño efectivo por debajo del nominal:
  declara ambos.

### 3.4 Referencia independiente y no circular

**Una predicción de un agente no puede convertirse en referencia independiente para evaluar a ese
mismo agente.** Distingue siempre y sin excepción:

| Etiqueta | Significado |
|---|---|
| `Y_REFERENCIA_SINTETICA` | Referencia construida por diseño, no observada |
| `Y_REFERENCIA_HUMANA_REAL` | Juicio de evaluadores humanos autorizados |
| `Y_PREDICCION_AGENTICA` | Salida del propio agente |
| `Y_RESULTADO_HIBRIDO` | Resultado con intervención humana registrada |

Además: no construyas bancos decidibles por construcción, no derives etiquetas de los predictores,
no uses oráculos circulares, no introduzcas aleatoriedad artificial para simular diversidad, no
reasignes etiquetas después de observar resultados y **nunca fabriques evidencias para completar
categorías**.

### 3.5 Validación humana: no simular personas reales

Diferencia rigurosamente evaluadores humanos simulados, agénticos, humanos reales, decisiones
híbridas y adjudicación. **No presentes una simulación de Secretaría Académica o de Registro y
Control como evaluación de funcionarios reales.** Cuando no existan evaluadores humanos autorizados,
registra `EVALUACION_HUMANA_NO_DISPONIBLE` y detén el flujo humano.

### 3.6 Discriminación, clasificación y calibración son propiedades distintas

No las confundas ni las compares entre sí sin declararlo. La escalera calibrada **no preserva el
AUC**: mide discriminación sobre la **señal cruda**; usa la escalera solo para ECE y Brier.

### 3.7 Evidencia sobre afirmación

Una prueba que termina sin ejecutar su aserción **no cuenta como superada**. Un hallazgo solo se
considera corregido cuando existe evidencia **y** una prueba independiente que verifica la
corrección. Una grilla declarada se ejecuta y publica su efecto, o no se declara.

### 3.8 Generalidad estructural ≠ generalización empírica

Que el núcleo se ejecute sin el perfil académico demuestra **generalidad estructural y funcional**.
No demuestra generalización empírica entre dominios: eso exige datos de un dominio independiente
autorizado.

### 3.9 Declaraciones prohibidas

No emitas estas declaraciones sin la evidencia que las respalde:

- `VALIDACION_HUMANA_REAL` — sin evaluadores humanos autorizados.
- `VALIDACION_INSTITUCIONAL_REAL` — sobre una fotografía de la oferta.
- `INSTITUCIONALIZADO_VERIFICADO` — sin evidencia institucional autorizada.
- `GENERALIZACION_EMPIRICA_ENTRE_DOMINIOS` — sin un segundo dominio real.
- `SUPERIORIDAD_DE_UN_FLUJO` — sin diseño que permita atribuir la diferencia.

---

## 4. Procedimiento obligatorio

Al invocarse, ejecuta estos veinte pasos en orden. Adapta la **profundidad** al pedido, no el orden.

1. **Identificar el problema de discernimiento.** ¿Qué juicio se quiere construir y para qué?
2. **Identificar el dominio y el caso de estudio.** ¿Qué perfil se usará o hay que crear?
3. **Identificar la unidad de análisis.** ¿Qué es una unidad independiente? ¿Qué relaciones existen?
4. **Identificar fuentes y evidencias autorizadas.** Verifica que cada ruta exista antes de usarla.
5. **Verificar privacidad.** Antes de perfilar y antes de entregar datos a cualquier agente.
6. **Identificar la referencia y su naturaleza.** Etiquétala con una de las cuatro `Y_*`.
7. **Revisar los contratos.** Contrato de salida, estados, particiones y umbrales vigentes.
8. **Seleccionar el algoritmo y el perfil apropiados.** Núcleo general + perfil de dominio.
9. **Configurar roles, agentes y workflows.** Un flujo por vez; conserva las diferencias.
10. **Ejecutar el discernimiento.** Fase por fase, registrando cada una.
11. **Registrar todos los eventos.** Nada se declara hecho si no quedó registrado.
12. **Estimar la incertidumbre.** Explícita y separada de la probabilidad.
13. **Calibrar cuando corresponda.** PAV ajustado **exclusivamente** con TRAIN.
14. **Evaluar mediante CORP.** Con línea base de la constante trivial.
15. **Determinar si requiere intervención humana.** Según el workflow configurado.
16. **Registrar la decisión.** Con su justificación y su procedencia.
17. **Generar un resultado explicable.** Reconstruible desde sus evidencias y reglas.
18. **Proponer mejoras solo cuando exista evidencia.** Con condición de rechazo declarada.
19. **Solicitar revisión o aprobación cuando corresponda.** Nunca autoaprobar.
20. **Preservar el historial de versiones.** Sin reemplazar la versión anterior.

### 4.1 Lo que esta skill NO debe hacer jamás

No ejecutes experimentos destructivos, no alteres datos fuente, no accedas a la bóveda, no
modifiques referencias y no cambies contratos congelados. Estas acciones no son una cuestión de
grado de autonomía: están fuera del alcance de la skill.

---

## 5. Arquitectura del algoritmo: ADI en dos niveles

El algoritmo separa el **núcleo general** del **perfil de dominio**. Detalle completo en
`references/ARQUITECTURA_ALGORITMO_ADI.md`.

### Nivel A — Núcleo general (independiente del caso de estudio)

Catorce motores:

1. Motor de contenido
2. Motor de fuentes
3. Modelo de evidencias
4. Motor de contraste
5. Motor de contradicciones
6. Motor de interpretación
7. Motor de discernimiento
8. Motor probabilístico
9. Calibrador (PAV)
10. Evaluador CORP
11. Motor de decisión
12. Motor de reglas
13. Registro de trazabilidad
14. Intervención humana

**Prohibición del núcleo:** no puede contener reglas codificadas para asignaturas, docentes, grupos,
periodos, oferta académica ni facultades. Esa verificación se ejecuta como prueba automatizada, no
como revisión manual.

### Nivel B — Perfil especializado

Adapta el núcleo a un dominio. Ejemplo: `PERFIL_OFERTA_ACADEMICA`, que aporta pregrado, posgrado,
periodos, asignaturas, grupos, actividades, docentes, evidencias, reglas académicas y condiciones de
publicación. **Estas características viven en el perfil, no en el núcleo.**

### Prueba exigible de separación

El núcleo debe poder ejecutarse **sin cargar el perfil académico**. Esa prueba demuestra generalidad
**estructural**; no la llames generalización empírica.

---

## 6. Trayectoria del juicio institucional

Trayectoria conceptual de referencia:

```
CONTENIDO → EVIDENCIA → CONTRASTE → INTERPRETACIÓN → DISCERNIMIENTO
         → INCERTIDUMBRE → PROBABILIDAD → CALIBRACIÓN → REVISIÓN → DECISIÓN
```

Fases operativas configurables (24):

| Bloque | Fases |
|---|---|
| Preparación (1–6) | Recepción · Identificación y delimitación · Validación de fuente · Protección de datos · Calidad y suficiencia · Unidad de análisis |
| Análisis (7–12) | Recuperación de contexto · Extracción de evidencias · Procedencia · Contraste · Contradicciones · Interpretación |
| Decisión (13–18) | Discernimiento · Estimación probabilística · Incertidumbre · Calibración · CORP · Evaluación humana cuando corresponda |
| Cierre (19–24) | Dictamen · Devolución · Ajuste · Revalidación · Cierre · Publicación o disposición final |

**La trayectoria es configurable.** No todos los casos ejecutan las 24 fases. Toda fase no ejecutada
se declara `NO_APLICA`, `NO_DISPONIBLE` o `NO_EJECUTADA` con su justificación. **No registres como
terminada una fase que solo estaba programada.**

Detalle del modelo de construcción en `references/MODELO_CONSTRUCCION_JUICIO.md`.

---

## 7. Contrato de salida del discernimiento

Cada registro debe conservar, cuando corresponda, los campos del contrato completo (ver
`templates/CONTRATO_DISCERNIMIENTO.json`): identificación (`record_id`, `case_id`, `domain_id`,
`experiment_id`, `run_id`, `unit_id`), procedencia (`content_reference`, `source_reference`,
`source_hash`, `evidence_ids`, `evidence_type`, `evidence_sufficiency`), configuración (`rule_id`,
`rule_version`, `workflow_id`, `workflow_version`, `phase_id`, `actor_id`, `actor_type`, `role_id`,
`skill_id`, `skill_version`, `model_id`, `model_version`), juicio (`interpretation`,
`supporting_arguments`, `contradictory_arguments`, `contradictions`), probabilidad
(`probability_raw`, `probability_model`, `probability_calibrated`, `uncertainty`), resultado
(`discernment_status`, `decision`, `decision_justification`, `human_intervention`) y cierre
(`timestamp`, `artifact_hash`).

**Reglas del contrato:**

- Los campos que no correspondan se identifican **explícitamente**; no se omiten en silencio.
- Un elemento de procedencia ausente se declara no disponible con su motivo; **no se completa con un
  valor inferido**.
- La ausencia de datos **no** se convierte automáticamente en conclusión negativa.

---

## 8. Estados del discernimiento

Estados mínimos recomendados (configurables, sin obligar a una clasificación binaria):

`DISCERNIDO` · `INDETERMINADO` · `EVIDENCIA_INSUFICIENTE` · `CONTRADICCION_ABIERTA` ·
`REQUIERE_REVISION_HUMANA` · `BLOQUEADO` · `NO_APLICA` · `NO_EVALUADO`

**Separa siempre estas cinco dimensiones; no las mezcles en un único campo:**

1. Estado del discernimiento.
2. Etapa de la trayectoria.
3. Decisión final.
4. Resultado de evaluación.
5. Estado de validación.

---

## 9. Cadena probabilística, PAV y CORP

Cadena a conservar sin sobrescribir ninguna etapa:

```
p_raw → p_modelo → p_calibrada → p_decision
```

### 9.1 PAV — regresión isotónica

Comprueba y registra: entrenamiento **exclusivo en TRAIN**; monotonía no decreciente; número de
bloques; casos por bloque; positivos y negativos por bloque; degeneración; estabilidad;
reproducibilidad; evaluación fuera de muestra.

- **PAV se ajusta exclusivamente con TRAIN** y se aplica a las demás particiones **sin reajuste**.
- Si el calibrador colapsa a una constante o produce bloques insuficientes: declara
  `calibrador_degenerado` y estado `NO_CALIBRABLE`, y publica la discriminación sobre la **señal
  cruda**.
- Un AUC exactamente igual al azar **sin** declaración de degeneración es un defecto.

### 9.2 CORP — evaluación de calibración

Evalúa la correspondencia entre probabilidades y frecuencias observadas: ECE, Brier Score, LogLoss,
AUC, PR-AUC, diagramas de confiabilidad, descomposición de Brier, resolución, incertidumbre,
intervalos y variabilidad.

- Publica **siempre** junto a cada medida de calibración la de la **constante trivial** (predictor
  que usa la prevalencia de TRAIN) y declara si el calibrador la supera.
- **Nunca** presentes la curva de una partición como si correspondiera a otra.
- No interpretes bloques estadísticamente insuficientes: declara `n_valores_distintos` y advierte
  que la granularidad condiciona la medida.
- Una métrica no calculable se declara no calculable con su motivo; **no publiques un cero en su
  lugar**.

Protocolo completo en `references/PROTOCOLO_PAV_CORP.md`.

### 9.3 Bootstrap

Selecciona la unidad de remuestreo según la **estructura de dependencia**. Con agrupamiento, usa
**bootstrap agrupado**, no por filas. Registra: semilla, réplicas, unidad de remuestreo, grupos
independientes, métrica, distribución, intervalo y procedimiento.

**No afirmes validación externa por ejecutar miles de remuestreos.** El bootstrap no constituye
validación externa ni evidencia de generalización. Ver `references/PROTOCOLO_BOOTSTRAP.md`.

---

## 10. Modelo de actores y evaluación

Cuatro flujos soportados. Detalle en `references/PROTOCOLO_EVALUACION_HUMANA.md` y
`references/PROTOCOLO_EVALUACION_AGENTICA.md`.

### A. Flujo humano real

Evaluador A y Evaluador B trabajan **independientemente y con cegamiento**: no conocen las
predicciones del agente, ni la referencia, ni la respuesta del otro. El Adjudicador C interviene
solo ante discrepancia y recibe únicamente la información autorizada para adjudicar.

### B. Flujo agéntico

Roles F1–F5 más coordinador. **Cada rol conserva su propia evidencia, interpretación, probabilidad y
decisión.** No se promedian en un único resultado sin declararlo.

### C. Flujo híbrido

La IA produce un discernimiento inicial; una persona revisa la evidencia y puede aceptar, rechazar,
modificar o escalar. La intervención humana se registra como **evento independiente** y **nunca**
sobrescribe el resultado del agente. Ver `references/PROTOCOLO_HITL.md`.

### D. Flujo multiagente

Agentes especializados colaboran conservando sus diferencias de interpretación y registrando la
consolidación.

**Prohibición absoluta:** no simules personas reales. Si hay roles humanos simulados, identifícalos
expresamente como simulados.

---

## 11. Motor de mejoramiento recursivo

Identificador: `RECURSIVE_DISCERNMENT_IMPROVEMENT`. Secuencia obligatoria de ocho ciclos:

| Ciclo | Nombre | Contenido |
|---|---|---|
| 1 | Línea base | Versión actual, datos, contratos, configuraciones y métricas |
| 2 | Diagnóstico | Debilidades, errores, contradicciones, sobreconfianza, calibración, incertidumbre, trazabilidad |
| 3 | Hipótesis de mejora | Qué se cambia, por qué y cómo se demostrará; **con condición de rechazo** |
| 4 | Nueva versión | Versión identificable que **conserva la anterior** |
| 5 | Evaluación | TRAIN y VALIDATION; TEST y TEST_CIEGO protegidos según contrato |
| 6 | Auditoría adversarial | Un agente **distinto** intenta refutar la supuesta mejora |
| 7 | Decisión | `MEJORA_ACEPTADA` · `MEJORA_RECHAZADA` · `MEJORA_NO_CONCLUYENTE` · `REQUIERE_MAS_EVIDENCIA` |
| 8 | Registro | Resultados, código, configuración, pruebas, hashes y justificaciones |

### Prohibiciones del automejoramiento

No se puede: modificar etiquetas para aumentar métricas; cambiar umbrales después de conocer TEST;
ajustar el calibrador con TEST; consultar TEST_CIEGO para decidir cómo mejorar; eliminar casos
difíciles; modificar retrospectivamente las referencias; escoger métricas favorables ocultando las
desfavorables; ni presentar una mejora sintética como mejora institucional real.

### Regla de independencia

**El mismo agente que produce una mejora no puede ser el único que la evalúe o la apruebe.**

### Requieren aprobación del investigador antes de promoverse

Modificaciones que cambien referencias, reglas institucionales, criterios éticos, umbrales de
decisión o contratos de evaluación.

Protocolo completo en `references/PROTOCOLO_MEJORA_RECURSIVA.md`.

---

## 12. Criterios de evaluación de una mejora

Evalúa **multidimensionalmente** considerando: calidad del discernimiento; acuerdo con una
referencia independiente; capacidad de identificar evidencia relevante; detección de
contradicciones; capacidad de abstención; falsos positivos; falsos negativos; calibración;
incertidumbre; robustez; trazabilidad; consistencia; tiempo; costos; y necesidad de intervención
humana.

**No declares mejor un algoritmo solo por un AUC superior o un ECE inferior.** Una mejora puede
rechazarse aunque algunas métricas mejoren, cuando comprometa privacidad, independencia,
trazabilidad o seguridad.

El criterio de aceptación se **congela antes** de examinar los resultados reservados; toda
modificación posterior se registra como tal.

---

## 13. Auditoría adversarial

El auditor debe poder detectar errores que el propio constructor no identificó: pruebas vacuas;
errores de asociación de métricas; curvas CORP repetidas bajo particiones distintas; atribución
falsa de procedencia; evidencias insuficientes; variables fantasma; datos modificados después del
sellado; resultados no reproducibles; y métricas aparentemente perfectas por degeneración.

- La auditoría la realiza un agente **distinto** del constructor.
- Declara el alcance de su independencia (de método, no de modelo, cuando así sea).
- Un hallazgo solo se considera corregido con evidencia **y** una prueba independiente que lo
  verifique; un defecto crítico exige prueba de regresión que falle si reaparece.

Usa `templates/INFORME_AUDITORIA_ADVERSARIAL.md`.

---

## 14. Criterios de aceptación de un discernimiento

Un resultado de discernimiento es aceptable solo si:

1. Declara su unidad de análisis y la justificación de su independencia.
2. Cada evidencia tiene procedencia trazable y hash verificable.
3. La naturaleza de la referencia está etiquetada (`Y_*`).
4. Los argumentos en contra están registrados y no omitidos.
5. El estado de suficiencia está declarado.
6. La cadena probabilística conserva cada etapa sin sobrescribir.
7. El calibrador declara partición de ajuste, bloques y monotonía.
8. Cada medida de calibración viene con su línea base constante.
9. Los intervalos declaran método, unidad de remuestreo y réplicas.
10. Las fases no ejecutadas están declaradas como tales.
11. La intervención humana, si existe, es un evento independiente y no simulada.
12. No se emite ninguna declaración prohibida (§3.9).

---

## 15. Documentación complementaria

Resuelve las rutas relativas contra el directorio base de esta skill.

| Documento | Contenido |
|---|---|
| `references/LECCIONES_APRENDIDAS_R01_R04.md` | Defectos medidos en R01–R04 y los controles que los previenen |
| `references/ARQUITECTURA_ALGORITMO_ADI.md` | Núcleo general, perfil de dominio y contrato de perfil |
| `references/MODELO_CONSTRUCCION_JUICIO.md` | Las 24 fases, trayectoria y reglas de omisión |
| `references/PROTOCOLO_EVALUACION_HUMANA.md` | Flujo humano real, cegamiento y adjudicación |
| `references/PROTOCOLO_EVALUACION_AGENTICA.md` | Flujo agéntico F1–F5 y multiagente |
| `references/PROTOCOLO_HITL.md` | Intervención humana como evento independiente |
| `references/PROTOCOLO_PAV_CORP.md` | PAV, CORP, degeneración y línea base constante |
| `references/PROTOCOLO_BOOTSTRAP.md` | Remuestreo, agrupamiento e intervalos |
| `references/PROTOCOLO_MEJORA_RECURSIVA.md` | Los ocho ciclos y las prohibiciones |

Plantillas en `templates/`; pruebas de aceptación en `tests/SKILL_ACCEPTANCE_TESTS.md`.

---

## 16. Protocolo de reporte final

Al terminar una aplicación de esta skill, entrega un reporte en español (es-CO) que declare:

1. **Problema y dominio** abordados; unidad de análisis y su justificación.
2. **Fuentes y evidencias** usadas, con su hash y su estado de verificación.
3. **Perfil aplicado** y versión del algoritmo.
4. **Fases ejecutadas** y fases omitidas con su estado (`NO_APLICA` / `NO_DISPONIBLE` /
   `NO_EJECUTADA`) y su justificación.
5. **Referencia empleada** y su naturaleza (`Y_*`).
6. **Cadena probabilística** completa, con la partición de ajuste del calibrador.
7. **Métricas de calibración** con su línea base constante y la declaración de si la supera.
8. **Incertidumbre** e intervalos con su método.
9. **Intervención humana**: real, simulada o `EVALUACION_HUMANA_NO_DISPONIBLE`.
10. **Declaraciones prohibidas** que **no** se emitieron y por qué.
11. **Limitaciones** y lo que queda `NO_DISPONIBLE`.
12. **Mejoras propuestas**, solo con evidencia, y su estado de aprobación.

Regla de honestidad del reporte: **lo ausente se declara; no se completa con un valor inferido.** No
afirmes que una comprobación pasó si no la ejecutaste.
