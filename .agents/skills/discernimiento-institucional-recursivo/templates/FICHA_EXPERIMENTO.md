# Ficha de experimento — `<experiment_id>`

> Plantilla de la skill `discernimiento-institucional-recursivo`. Copiar y completar.
> **Lo ausente se declara; no se completa con un valor inferido.**

## 1. Identificación

| Campo | Valor |
|---|---|
| `experiment_id` | |
| `run_id` | |
| Nombre físico de la carpeta | |
| Ronda lógica | |
| Periodo | |
| Fecha (UTC) | |
| Idioma | es-CO |

## 2. Problema de discernimiento

- **Pregunta de discernimiento:**
- **Dominio institucional:**
- **Perfil de dominio aplicado** (`domain_id` y versión):
- **Versión del algoritmo** (`algorithm_id` y versión):

## 3. Unidad de análisis

| Elemento | Valor |
|---|---|
| Definición de unidad | |
| Claves de la unidad | |
| Número de filas de la fuente | |
| Número de unidades | |
| Relaciones entre unidades (asignatura, docente, expediente) | |
| Mayor componente conectado | |
| **Tamaño efectivo** | |
| Justificación de la independencia | |
| Coincidencias residuales declaradas | |

> **Regla:** no se declara independencia experimental solo porque los identificadores de unidad no se
> repitan. El tamaño efectivo se declara junto al nominal.

## 4. Fuentes y evidencias autorizadas

| Fuente | Ruta | SHA-256 | Estado de verificación | ¿Modificada? |
|---|---|---|---|---|
| | | | | NO |

- **Evidencias autorizadas:**
- **Evidencias excluidas y por qué:**

## 5. Privacidad

| Comprobación | Resultado |
|---|---|
| Protección aplicada **antes** del perfilamiento | |
| Sin nombres ni documentos en artefactos | |
| Sin identificadores indirectos reconstruibles | |
| Clave de seudonimización fuera de los artefactos | |
| Perfiladores sin valores personales | |
| Guarda de privacidad superada | |

## 6. Referencia y su naturaleza

| Elemento | Valor |
|---|---|
| Naturaleza de la referencia | `Y_REFERENCIA_SINTETICA` / `Y_REFERENCIA_HUMANA_REAL` / `Y_PREDICCION_AGENTICA` / `Y_RESULTADO_HIBRIDO` |
| ¿Congelada antes de observar resultados? | |
| ¿Derivada de los predictores? | |
| ¿Banco decidible por construcción? | |
| Momento del congelamiento | |

## 7. Particiones

| Partición | Tamaño | Uso permitido |
|---|---:|---|
| TRAIN | | Ajuste del calibrador y del modelo |
| VALIDATION | | Derivación del umbral |
| TEST | | Evaluación |
| TEST_CIEGO | | Reservado |

- **Intersecciones verificadas entre todas las parejas:** 
- **Solapamientos detectados:** 
- **Tokens de bloqueo usados como predictores:** NO

## 8. Flujos y actores

| Flujo | Ejecutado | Actores | Naturaleza |
|---|---|---|---|
| Humano real | | A / B / C | |
| Agéntico | | F1–F5 + coordinador | |
| Híbrido | | Agente + persona | |
| Multiagente | | Especialistas | |

- **Estado de la evaluación humana:** `EVALUACION_HUMANA_NO_DISPONIBLE` / real / simulada
- **Roles simulados, declarados como tales:**

## 9. Fases ejecutadas y omitidas

| # | Fase | Estado | Evidencia de ejecución | Justificación si no se ejecutó |
|---|---|---|---|---|
| 1 | Recepción | | | |
| … | | | | |
| 24 | Publicación o disposición final | | | |

> Una fase programada **no** se registra como terminada sin evidencia de ejecución.

## 10. Cadena probabilística

| Etapa | Valor | Procedencia |
|---|---|---|
| `p_raw` | | |
| `p_modelo` | | |
| `p_calibrada` | | |
| `p_decision` | | |

- **Partición de ajuste del calibrador:** TRAIN
- **Aplicado sin reajuste:** SÍ
- **Bloques isotónicos:**
- **Monotonía verificada:**
- **`calibrador_degenerado`:**
- **`n_valores_distintos` de la señal:**

## 11. Métricas de calibración

| Métrica | Partición | Valor | Línea base constante | ¿La supera? |
|---|---|---:|---:|---|
| ECE | | | | |
| Brier | | | | |
| LogLoss | | | | |
| AUC (señal cruda) | | | | |
| PR-AUC | | | | |
| Brier Skill Score | | | — | — |

> **Regla:** publicar un ECE sin la línea base constante es un defecto. El AUC se mide **siempre**
> sobre la señal cruda.

## 12. Intervalos

| Métrica | Método | Unidad de remuestreo | Réplicas | Semilla | Grupos independientes | Intervalo |
|---|---|---|---:|---|---:|---|
| | | | | | | |

> El remuestreo **no** constituye validación externa.

## 13. Declaraciones prohibidas verificadas

| Declaración | Estado | Motivo |
|---|---|---|
| `VALIDACION_HUMANA_REAL` | NO EMITIDA | |
| `VALIDACION_INSTITUCIONAL_REAL` | NO EMITIDA | |
| `INSTITUCIONALIZADO_VERIFICADO` | NO EMITIDA | |
| `GENERALIZACION_EMPIRICA_ENTRE_DOMINIOS` | NO EMITIDA | |
| `SUPERIORIDAD_DE_UN_FLUJO` | NO EMITIDA | |

## 14. Limitaciones y estado

- **Limitaciones:**
- **Elementos `NO_DISPONIBLE`:**
- **Estado declarado del experimento:**
- **Integridad verificada:** `<n>/<total>`

## 15. Artefactos producidos

| Artefacto | Ruta relativa | SHA-256 |
|---|---|---|
| | | |
