# Proposal — sprint-02-r05-discernimiento-configurable

## Why

La plataforma V9 sabe **leer** un experimento ya ejecutado (Sprint 1: R03 2026-1E consultable),
pero **no posee un algoritmo de discernimiento institucional**. Verificado en ETAPA 0: no existen
motor de evidencias, motor de contradicciones, motor de reglas configurable ni perfil de dominio;
las ocho subcarpetas de `configs/` están **completamente vacías**. Las rondas R01–R04 construyeron
discernimiento **dentro de scripts ad hoc** de cada ronda, no como capacidad reutilizable: cada una
reimplementó su calibración, su circuito y su oráculo, y arrastró defectos que su propia auditoría
dejó abiertos — **17 hallazgos, 4 críticos**, incluidos un ECE que premiaba la granularidad de la
escalera en lugar de su calibración, y un **AUC 0,5000 publicado como resultado científico cuando
era el colapso del calibrador PAV**.

El problema científico es que el discernimiento **no es hoy explicable, calibrado, trazable ni
configurable**, y está acoplado al caso de oferta académica. R05 construye el algoritmo como
capacidad de primera clase, en **dos versiones deliberadamente separadas** —una especializada en
el caso de estudio y otra independiente de él—, con la cadena `p_raw → p_modelo → p_calibrada →
p_decision` íntegra, y con los cuatro defectos críticos heredados convertidos en **puertas que
fallan** si reaparecen.

Además, el investigador necesita ver **dónde quedó cada registro** del proceso: hoy no existe
forma de exportar la oferta procesada con la etapa alcanzada por cada registro.

## What Changes

- **BREAKING (interno):** `configs/` deja de estar vacío y pasa a ser la fuente de verdad de
  roles, skills, agentes, modelos, fases, reglas y workflows. La configuración por código se
  deprecia; las reglas del caso académico se mueven al **perfil** del dominio.
- Se introduce el **motor general de discernimiento** (`R05_ALGORITMO_GENERAL`), independiente del
  esquema académico: núcleo + adaptador documental + modelo genérico de contenido + motor de
  evidencias + motor de contraste + motor de contradicciones + motor de razonamiento + estimador
  probabilístico. **El núcleo no contiene reglas de asignaturas, docentes, grupos, periodos ni
  facultades**: esas viven en el perfil.
- Se introduce el **perfil R05-OFERTA** (`R05_OFERTA_ACADEMICA`) como adaptador especializado
  sobre ese núcleo, con las reglas comunes y las específicas por nivel académico declaradas por
  separado.
- Se implementan las **23 fases** de la trayectoria cognitiva y operativa, cada una habilitable,
  deshabilitable y versionable; la omisión se registra como `NO_APLICA` / `NO_DISPONIBLE` con
  justificación.
- Se integra la cadena probabilística completa preservando **cada probabilidad y su procedencia**
  sin sobrescribir ninguna, con **PAV ajustado exclusivamente en TRAIN** y aplicado sin reajuste.
- Se añaden las **puertas anti-regresión heredadas**: línea base de la constante trivial junto a
  todo ECE; `calibrador_degenerado` con AUC de la señal cruda; coherencia tipada del oráculo;
  rechazo automático por AST de pruebas vacuamente verdaderas; AUC siempre sobre señal cruda.
- Se construye el **configurador** (roles, skills, agentes, subagentes, modelos, fases, workflows,
  reglas) con versionado por hash y **detección de contradicciones entre reglas**.
- Se construye la **captura de datos experimentales** como registro de eventos inmutable; las
  correcciones son eventos nuevos, nunca sobrescrituras.
- Se construye la **exportación Excel** que agrega **una única columna final `ETAPA_TRAYECTORIA`**
  sin reordenar, sin sustituir valores y **sin modificar el archivo fuente**.
- Se amplía el portal con el **selector R01–R05** y la vista de trayectoria, sin rediseño integral.
- Se implementa el **motor de automejoramiento recursivo** con criterio de aceptación congelado
  **antes** de examinar los resultados reservados.
- Se preserva `EVALUACION_HUMANA_NO_DISPONIBLE`: **no se simulan personas reales**.

## Capabilities

### New Capabilities

- `experimentacion/experiment-registry`: registro y diferenciación de rondas y ejecuciones R01–R05
  por identificador lógico, nombre físico, `run_id`, periodo, origen, alcance de muestra, tipo de
  referencia, estado de validación, versión del algoritmo y fecha, con consulta de prerrequisitos.
- `experimentacion/algorithm-discernment`: la trayectoria de discernimiento de 23 fases, sus
  estados de omisión justificada, y el registro por salida con evidencia, regla, rol, agente,
  modelo, argumentos a favor y en contra, suficiencia, probabilidad e incertidumbre.
- `experimentacion/case-study-offer`: el perfil R05-OFERTA sobre las fuentes reales 2026-1S y
  2026-1E, con derivación declarada del nivel académico, reglas comunes y específicas por nivel,
  y la distinción entre ausencia de información y incumplimiento.
- `experimentacion/general-discernment-engine`: el núcleo reutilizable independiente del dominio y
  el contrato de perfiles configurables, con la prueba de que el núcleo no depende de las
  columnas ni de los nombres de variables del caso académico.
- `experimentacion/agent-role-skill-manager`: el configurador de roles, skills, agentes,
  subagentes y modelos, con versionado, condiciones de uso y restricciones.
- `experimentacion/workflow-designer`: el diseñador de workflows y fases como grafo, con versionado,
  clonado, rutas alternativas, manejo de errores y puntos de intervención humana.
- `experimentacion/rules-engine`: el motor de reglas explícitas y versionadas con detección de
  contradicciones y congelamiento tras el uso en una ejecución.
- `experimentacion/experimental-data-capture`: el registro de eventos experimental con los campos
  de identificación y trazabilidad, inmutable, con correcciones como eventos nuevos.
- `estadistica/probability-calibration`: la cadena `p_raw → p_modelo → p_calibrada → p_decision`
  con PAV ajustado solo en TRAIN, bloques isotónicos registrados, monotonía verificada, detección
  de degeneración y estabilidad medida.
- `estadistica/corp-service`: el servicio CORP configurable que expone parámetros **sin duplicar el
  motor**, con Brier, LogLoss, ECE, AUC, PR-AUC, descomposición, resolución, incertidumbre,
  intervalos y estabilidad por partición.
- `experimentacion/human-in-the-loop`: la evaluación humana, agéntica e híbrida separadas, con
  cegamiento, y la intervención humana registrada como evento independiente que **nunca**
  sobrescribe el resultado del agente.
- `experimentacion/traceability`: la trayectoria `FUENTE → UNIDAD → CONTENIDO → EVIDENCIA →
  AGENTE → DISCERNIMIENTO → PROBABILIDAD → CALIBRACIÓN → CORP → REVISIÓN → DECISIÓN → CIERRE`
  consultable por ronda, ejecución y registro individual.
- `experimentacion/excel-trajectory-export`: la exportación `.xlsx` que conserva hojas, orden de
  columnas, registros, valores y formatos, y añade `ETAPA_TRAYECTORIA` como **última** columna,
  con manifiesto de exportación verificable.
- `experimentacion/recursive-improvement`: el ciclo controlado de ocho pasos que versiona sin
  reemplazar, audita adversarialmente por un agente distinto y solo promueve mejoras demostradas,
  con las prohibiciones científicas explícitas.
- `verificacion/adversarial-audit`: la auditoría adversarial independiente, el rechazo de pruebas
  vacuamente verdaderas, los mutantes que deben fallar al sabotear la función vigilada, y el
  veredicto documentado con sus condiciones de levantamiento.

### Modified Capabilities

- `interfaz/experimental-dashboard`: se añade el selector de rondas R01–R05 y los módulos de
  configuración, ejecución, discernimiento, calibración/CORP, comparador, trayectoria,
  exportaciones y auditoría, preservando la identidad visual y los componentes del Sprint 1.
- `estadistica/corp-visualization`: cada métrica y figura debe declarar experimento, versión,
  evento, partición y fuente; se prohíbe publicar una curva de una partición bajo la etiqueta de
  otra, y se añade la línea base de la constante trivial.
- `verificacion/local-verification`: la verificación local se extiende al recorrido completo de
  R05 y a la comprobación de que el histórico R01–R04 permanece intacto.

## Impact

- **Código nuevo:** `engines/discernment/` (núcleo general, evidencias, contradicciones,
  razonamiento, decisión, rúbricas, reglas), `engines/trajectory/` (captura de eventos, etapas),
  `app/services/` (registro de experimentos, adaptador de oferta, exportación Excel, configurador),
  `app/api/` (contratos Pydantic), y `configs/**` poblado por primera vez.
- **Código reutilizado sin duplicar:** `engines/statistics/` (PAV, métricas, bootstrap),
  `engines/corp/`, `engines/probability/`, `engines/adversarial/`, `domain/`.
- **Datos:** lectura **en memoria y solo lectura** de
  `10_RefeConten\data 25-26\data 26\Oferta academica por 2026-1S.xlsx`
  (SHA-256 `47d76e67…6e1b0`) y `…2026-1E.xlsx` (SHA-256 `3902be76…01b43`). **Los archivos fuente
  no se modifican.** Seudonimización HMAC-SHA256 en memoria; ningún nombre en artefactos ni en el
  Excel de salida.
- **Artefactos nuevos:** `BATCH3_1_ACTUALIZACION_V2\SPRINT_02_R05_DISCERNIMIENTO\` con diagnóstico,
  arquitectura, contrato, resultados y auditorías. Los artefactos de R01–R04 **no se tocan**.
- **Portal:** `http://127.0.0.1:8077` (loopback), ampliado sin reconstrucción.
- **Riesgo si no se aplica:** el discernimiento seguiría siendo un conjunto de scripts por ronda,
  no reproducible ni comparable, y la tesis sostendría afirmaciones sobre contenido institucional
  sin una cadena probabilística calibrada y auditable.
- **Restricciones respetadas:** sin commits, sin push, sin V10, sin duplicar la aplicación, sin
  modificar R01–R04 ni sus manifiestos, sin exponer secretos, sin fabricar validación humana ni
  institucional.
