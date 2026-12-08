# Proposal — sprint-01-localhost-r03-2026-1e

## Why

V9 tiene una plataforma experimental funcional —44 rutas HTTP, 350 pruebas en verde y
verificación de despliegue por red—, pero **la plataforma sólo sabe hablar de lo que ella
misma produce**. Todo experimento que se consulte en ella nace dentro de su propia base
SQLite, creado por sus propios endpoints. Los resultados experimentales que ya existen en
disco —la ronda R02 del `SPRINT_03_SIMULACION_CORP_2026-1E`, con 29 entregables, hashes
SHA-256 publicados y auditoría adversarial propia— **son invisibles para la interfaz**.

Eso deja al investigador en una situación incómoda: para mirar el resultado de R03 2026-1E
tiene que abrir archivos JSON sueltos, y la plataforma que existe precisamente para
*validar experimentalmente* no puede mostrar el experimento que ya está validado.

**Estado verificado de los artefactos.** R03 2026-1E es la ronda
`SPRINT_03_SIMULACION_CORP_2026-1E_R02`, cuyo origen es `DEMO_SINTETICA_CONTROLADA` y cuyo
estado final declarado es `DEMO_R02_FIABILIDAD_DEMOSTRADA`. Vive en el proyecto de origen
V8 y **se accede exclusivamente en modo lectura**. No debe confundirse con
`SPRINT_03_SIMULACION_CORP_2026-1S_R04` —que está dentro de V9, pero es el periodo
**2026-1S**— ni con los bancos sintéticos de demostración de otros periodos.

**Por qué ahora.** El siguiente hito no es construir más motor: es **poder ver** lo que el
motor ya produjo. Antes de parametrizar agentes o diseñar flujos nuevos conviene comprobar
que la plataforma puede ingerir un experimento externo, verificar su integridad y
presentarlo con trazabilidad de cada cifra hacia su artefacto de origen.

**Advertencia rectora.** Este sprint **no** convierte R03 2026-1E en validación humana ni
institucional. Su origen es sintético y así debe declararse en pantalla. La plataforma
SHALL mostrar la leyenda de entorno sintético y SHALL NOT presentar ninguna cifra de R03
como evidencia empírica institucional.

## What Changes

Se especifica e implementa el primer sprint funcional de consulta de resultados
experimentales externos en V9. El cambio añade una **ruta de lectura de sólo lectura** que
no interfiere con el flujo de escritura existente.

### Alcance

- Arranque local reproducible con scripts de inicio, detención y estado, enlazado
  exclusivamente a `127.0.0.1`.
- Identificación inequívoca del experimento R03 2026-1E mediante su manifiesto de
  integridad, su periodo, su origen y su unidad de análisis.
- Adaptador de lectura de sólo lectura sobre los artefactos autorizados, con verificación
  de manifiesto, correspondencia de periodo y detección de archivos faltantes.
- Inventario técnico de artefactos con ruta, tipo, tamaño, fecha y hash.
- Proyección local reconstruible para acelerar consultas, sin alterar el origen y sin PII.
- API de consulta: estado del sistema, experimentos disponibles, panel del experimento,
  métricas, CORP, particiones, manifiesto y trazabilidad.
- Interfaz web: módulo Experimentos con R03 2026-1E y panel del experimento con resumen,
  particiones, métricas de discriminación y calibración, controles negativos, estado de
  auditoría y hashes.
- Panel CORP con curva de confiabilidad, probabilidades pronosticadas frente a frecuencias
  observadas, ECE, Brier, LogLoss y AUC antes y después de calibración.
- Declaración explícita `NO_DISPONIBLE_EN_R03` para toda métrica ausente, sin completar con
  datos inventados.
- Pruebas automatizadas de aceptación, incluida la no escritura sobre artefactos de origen
  y la separación de datos entre experimentos.

### Fuera de alcance

- No se construye V10, ni otro repositorio, ni una aplicación paralela.
- No se modifica ningún artefacto histórico de R01, R02, R03 ni R04, ni su manifiesto.
- No se reejecuta el motor estadístico de R03 ni se recalculan sus métricas: se leen.
- No se duplica la lógica CORP ya existente en `engines/corp/`.
- No se parametrizan agentes, roles, skills ni flujos: eso pertenece al Sprint 2.
- No se declara validación humana, institucional ni empírica.
- No se hace commit, push ni publicación.
- No se expone el servicio fuera de loopback.

## Capabilities

### New Capabilities

- `localhost-runtime`: el arranque, la salud y la detención controlada de la aplicación en
  loopback, con scripts verificables y sin exponer el servicio a la red.
- `r03-experiment-integration`: la identificación inequívoca del experimento R03 2026-1E y
  su ingesta de sólo lectura desde artefactos verificables, con manifiesto, hashes y
  correspondencia de periodo.
- `experimental-dashboard`: la consulta en interfaz web del resumen experimental, las
  particiones, las métricas y el estado de auditoría de un experimento externo, con
  trazabilidad de cada cifra hacia su artefacto de origen.
- `corp-visualization`: la presentación de la evaluación CORP de R03 2026-1E —curva de
  confiabilidad, ECE, Brier, LogLoss y AUC antes y después de calibración— con su fuente,
  partición, variable objetivo y estado de validez declarados.
- `local-verification`: las pruebas que demuestran que la ingesta es correcta, que los
  artefactos de origen no se escriben, que la privacidad se respeta y que la proyección
  local se reconstruye.

### Modified Capabilities

Ninguna. Las capacidades `seguridad/privacidad-repositorio` y
`metodologia/reproducibilidad-experimental` se introducen en el cambio
`r04-reproducibility-and-security-remediation`, y `experimentacion/validacion-humana-institucional`
en `r05-human-institutional-validation`. Este sprint **depende** de las restricciones de
privacidad y reproducibilidad que esos cambios declaran y las respeta, pero no cambia sus
requisitos. Si esos cambios no se han archivado todavía, este sprint se construye
igualmente sobre sus contratos, declarando la dependencia.

## Impact

- **Adaptador nuevo**: `app/services/r03_reader.py` (o equivalente), de sólo lectura,
  aislado del flujo de escritura de `app/services/platform_service.py`.
- **API**: rutas nuevas bajo `/api/r03/...` y `/api/sistema/...`. No se altera ninguna de
  las 44 rutas existentes.
- **Interfaz**: se añaden dos vistas al menú existente y se respeta el lenguaje visual de
  `app/frontend/static/estilos.css`. No hay rediseño integral ni paso de compilación.
- **Base de datos**: la proyección local es una tabla nueva y reconstruible. La base
  existente `data/database/plataforma.db` conserva su esquema; las migraciones son
  idempotentes y no destructivas.
- **Puerto**: se reutiliza el puerto documentado `8077`. Si estuviera ocupado, el script
  lo detecta y lo informa en lugar de fijarlo a la fuerza.
- **Artefactos de origen**: se leen desde V8 exclusivamente en modo lectura. El manifiesto
  de R03 no se toca.
- **Riesgo si no se aplica**: la plataforma seguiría sin poder mostrar ningún experimento
  externo, y la verificación de integridad de los resultados experimentales seguiría
  dependiendo de inspección manual de archivos.
