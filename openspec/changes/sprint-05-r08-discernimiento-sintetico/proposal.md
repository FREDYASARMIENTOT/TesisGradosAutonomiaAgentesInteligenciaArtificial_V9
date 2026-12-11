# Proposal — sprint-05-r08-discernimiento-sintetico

**Repositorio:** `TesisGradosAutonomiaAgentesInteligenciaArtificial_V9`
**Sprint:** `SPRINT_05_R08_DISCERNIMIENTO_SINTETICO`
**Ronda:** `R08` · **Ronda anterior:** `R07` / `SPRINT_04_R07_DISCRIMINACION_AVANZADA`
**Aplicación:** `PLATAFORMA_VALIDACION_EXPERIMENTAL_TESIS`
**Estado inicial:** `PROPUESTA_R08_PENDIENTE_DE_VALIDACION_OPENSPEC`
**Mundo experimental:** `R08_SYNTHETIC_OFFERING_WORLD`
**Denominación obligatoria de resultados:** `RESULTADOS_EXPERIMENTALES_SINTETICOS_R08`

---

## Why

### El problema que R07 deja abierto

R07 cerró con un AUC de **1,0** y un error estándar de bootstrap de **0,0** sobre la referencia
institucional. La auditoría previa de R08 (`AUDITORIA_PREVIA_R07_PARA_R08.md`) reconstruye ese
número contra su JSON de origen y establece que **no mide rendimiento del algoritmo**:

| Medición verificada en R07 | Valor | Fuente |
|---|---|---|
| AUC desarrollo de la estrategia seleccionada | `1.0` | `PASO_07` del JSON |
| Error estándar del bootstrap | `0.0` | `PASO_09` del JSON |
| Referencia reproducible por la única regla `docentes > 0` | `97,94 %` | Reconciliación R07 |
| Jueces con `valores_distintos = 1` y `aporta_informacion = false` | **2 de 5** (J4, J5) | `PASO_05.analisis.por_juez` |
| Correlación entre J4 y J5 | `1.0` exacto | `PASO_05.correlaciones_entre_jueces` |
| Método de remuestreo publicado | `"filas"` | `PASO_09` |

Dos conclusiones independientes:

1. **La referencia es circular.** Una rúbrica determinista evaluada contra predictores
   construidos con las mismas evidencias produce un AUC de 1,0 por construcción, no por
   capacidad de discernimiento. El propio artefacto lo advierte en `advertencia_tautologia`.
2. **La arquitectura de cinco jueces nunca fue ejercida.** Con J4 y J5 constantes y
   mutuamente idénticos, R07 midió una arquitectura de **tres** jueces con cinco nombres.

### Por qué un mundo sintético, y por qué ahora

No es una forma de obtener un número favorable. Es la única vía de responder la pregunta que
R07 dejó planteada: **¿bajo qué condiciones puede esta arquitectura discernir?**

En datos institucionales, tres cosas son simultáneamente ciertas y no separables: la
referencia es desconocida, los jueces no pueden validarse contra ella, y el proceso generador
no está documentado. En un mundo sintético explícito, en cambio:

- el proceso generador **se declara** y se versiona;
- la referencia se construye desde **estados latentes independientes** de las salidas de los
  jueces, lo que rompe la circularidad de R07 por diseño y no por promesa;
- la variación de cada juez **se construye**, lo que permite medir su contribución individual;
- el agrupamiento por asignatura y docente **se puebla**, lo que permite demostrar bootstrap
  agrupado donde R07 solo tenía 6 grupos con más de una unidad.

El resultado que se persigue es: **factibilidad técnica demostrada en un mundo cuyos supuestos
son conocidos**. No es validación institucional, no es validación humana, no es calidad
académica demostrada.

### Principio científico que gobierna la propuesta

El objetivo no es falsificar resultados ni modificar cifras. Si el umbral del 75 % no se
alcanza, **se conserva el resultado y se explica qué condiciones faltaron**. La propuesta
incorpora esa posibilidad como un estado final válido (`R08_OBJETIVO_75_NO_ALCANZADO`), no
como un fracaso a ocultar.

---

## What Changes

### 1. Mundo experimental sintético `R08_SYNTHETIC_OFFERING_WORLD`

- **4.000 unidades analíticas sintéticas**, 2.000 por escenario (`2026-1S`, `2026-1E`).
- Distribución equilibrada `PREGRADO` / `POSGRADO`, con reglas, capacidades, franjas y
  excepciones **declaradas por separado** para cada nivel.
- Todo registro lleva `dataset_kind = SYNTHETIC`, `experiment_id = R08_SYNTHETIC_OFFERING_WORLD`
  e `is_real_institutional_record = false`.
- Identificadores sintéticos (`DOC_SIM_0001…`), sin correspondencia con personas ni registros
  reales. Sin nombres, correos ni documentos.

### 2. Construcción de la unidad desde registros de origen

Módulo `R08_UNIT_AGGREGATOR` que consolida **diez tipos de registro de origen** (catálogo,
grupos, oferta, capacidad, programación, asignación docente, espacios, requisitos, reglas,
eventos) en la unidad `(periodo, id_asignatura_sintetico, grupo_sintetico)`.

- Conserva `n_registros_origen`, fuentes, contradicciones y campos ausentes.
- Los valores ausentes **permanecen ausentes**; nunca se sustituyen por cero.
- Los docentes múltiples se conservan en **tabla de relaciones aparte**; un conteo no se trata
  como identidad (corrige H-06 de R07).
- Muestra de ≥ 30 unidades **extraída de la salida real del simulador**, no inventada.

### 3. Los diez pasos como una sola ejecución integrada

Los diez pasos se ejecutan en secuencia dentro de un mismo pipeline y publican su resultado.
Una unidad que se detiene conserva su etapa real y el motivo de bloqueo. No se asigna
artificialmente la etapa 10 a todos los registros.

### 4. Referencia sintética independiente (rompe H-01)

`Y_REF_SYNTHETIC_R08` se genera desde **estados latentes** y reglas de verdad del escenario,
con independencia estructural de los cinco jueces, del ensemble y del algoritmo. Se verifica
por prueba que alterar cualquiera de esas salidas **no altera** la referencia.

Conserva categorías originales y un binario auxiliar solo para los casos evaluables; los
`INDETERMINADO` y `FUERA_DE_COMPETENCIA` **nunca** se convierten en negativos.

### 5. Cuatro roles humanos simulados y cinco jueces diferenciados

- **Cuatro roles** (coordinación, decanatura, secretaría académica, registro y control), cada
  uno con su ámbito de competencia, reglas, tolerancia a incertidumbre y sesgo declarado.
  Todos rotulados `SIMULADO` y declarados **no equivalentes** a evaluación humana real.
- **Cinco jueces** con especialidad, sensibilidad, cobertura de evidencias y error simulado
  diferenciados. Se exige `valores_distintos > 1` por juez y se mide la contribución marginal
  y la ablación de cada uno (corrige H-03).

### 6. Ensemble ponderado, PAV, CORP y bootstrap agrupado

- `R08_JUDGE_ENSEMBLE`: combinación convexa `Σ(w_j · p_j)` con `w_j ≥ 0` y `Σw_j = 1`.
  Pesos estimados **solo** en TRAIN y VALIDATION; nunca con TEST.
- **PAV** implementado paso a paso (ordenar, bloques, inversiones de monotonía, fusión,
  promedios ponderados, monotonía, calibrador congelado). Se reporta que PAV **calibra** y no
  promete mejorar el AUC.
- **CORP** implementado y publicado como procedimiento propio, con versión, partición,
  supuestos y limitaciones. No es una curva de confiabilidad renombrada.
- **Bootstrap agrupado** por `id_asignatura_sintetico`, con sensibilidad por
  `docente_sintetico_id`. Se conserva el **vector completo de réplicas**.

### 7. Escenarios de dificultad

| Escenario | Contenido | Objetivo del 75 % |
|---|---|---|
| **A · Ideal controlado** | Evidencias claras, reglas consistentes, poco ruido | **Se evalúa aquí** |
| **B · Realista sintético** | Evidencias incompletas, duplicados, contradicciones | Robustez |
| **C · Adversarial** | Evidencia temporalmente incorrecta, reglas incompatibles, señales engañosas | Abstención e incertidumbre |

Los tres **no se promedian**. Los resultados adversos se publican completos.

### 8. Entregables, auditoría y evolución de skills

Dataset sintético, Excel de 16 hojas, JSON canónico con curvas y réplicas, 25 gráficas
generadas desde el JSON, manifiestos y hashes, informe científico, auditoría adversarial
independiente y propuestas de skills con pruebas de regresión.

---

## Criterios de aceptación

La propuesta se considera cumplida cuando **todos** los criterios siguientes tienen evidencia
verificable publicada:

| # | Criterio | Verificación |
|---|---|---|
| CA-01 | Unidades analíticas sintéticas construidas desde registros de origen | `UNIDADES_ANALISIS_R08.parquet` + `REGISTROS_ORIGEN_R08.parquet` |
| CA-02 | Duplicados y registros múltiples tratados de forma verificable | `n_duplicados_exactos`, `n_duplicados_semanticos`, `n_contradicciones` publicados |
| CA-03 | Cobertura de pregrado y posgrado con reglas diferenciadas | Conteos por nivel en unidades y en TEST |
| CA-04 | Los diez pasos ejecutados de forma integrada | `TRAYECTORIA_10_PASOS_R08.parquet` con etapas 1–10 pobladas |
| CA-05 | Cinco jueces con participación no constante | `valores_distintos > 1` en los cinco |
| CA-06 | Cada juez evaluado por separado | Métricas individuales por juez y matriz de correlaciones |
| CA-07 | Conjunto ponderado evaluado | Métricas del ensemble crudo y calibrado |
| CA-08 | Oráculo sintético independiente | Prueba de que alterar jueces/ensemble no altera la referencia |
| CA-09 | Evaluación en TEST reservado | Acta del ciego: `consumido: true`, `n_evaluaciones: 1` |
| CA-10 | PAV funcional | Bloques, cortes, monotonía, hash del calibrador |
| CA-11 | CORP real, no una gráfica genérica | Artefacto CORP con método, versión y línea base constante |
| CA-12 | Bootstrap agrupado y reproducible | Vector de réplicas + semilla + unidad de agrupación |
| CA-13 | Métricas de discriminación y calibración | AUC, PR-AUC, BA, Macro-F1, MCC, Brier, ECE, Log Loss |
| CA-14 | Exportación Excel | `TRAZABILIDAD_R08_SINTETICO.xlsx` con las 16 hojas |
| CA-15 | JSON canónico | Parámetros, hashes, curvas, réplicas, limitaciones |
| CA-16 | Gráficas calculadas desde resultados reales | Cada figura trae su procedencia del JSON |
| CA-17 | Manifiestos y hashes | `MANIFIESTO_*.json` + SHA-256 verificables |
| CA-18 | Pruebas unitarias, estadísticas y adversariales | Suite ejecutada con resultado publicado |
| CA-19 | Informe de limitaciones | Sección explícita y no genérica |
| CA-20 | Skills y changelog actualizados | Estado `PROPUESTA` / `EN_PRUEBAS`, sin autopromoción |
| CA-21 | Auditoría independiente de la construcción de datos | Agente distinto del constructor |
| CA-22 | Objetivo del 75 % evaluado y declarado | Con IC95 agrupado y veredicto honesto |

---

## Fuera de alcance

Se declara explícitamente lo que R08 **no** hace:

- No es validación humana real ni evaluación institucional.
- No usa consentimiento informado real; el consentimiento simulado no es consentimiento.
- No modifica ni reinterpreta R01–R07.
- No ejecuta `git commit`, `git push` ni operación destructiva alguna.
- No generaliza sus resultados al dominio institucional.
- No declara que el algoritmo haya sido aprobado, validado o institucionalizado.
- No reutiliza el TEST para seleccionar jueces, pesos, características o calibradores.

---

## Impacto

| Área | Impacto |
|---|---|
| Especificaciones | Capacidades nuevas en `experimentacion` y `estadistica` |
| Código | Módulos nuevos `engines/r08/*`; **no** se modifica `engines/r07/*` |
| Datos | Solo datos sintéticos nuevos; las fuentes institucionales no se tocan |
| Rondas históricas | Sin cambios; hashes de R07 registrados antes de empezar |
| Git | Cambios locales preparados para revisión, sin confirmar |
