# PROTOCOLO DE RECOLECCIÓN Y ADJUDICACIÓN — R07-HV1

**Actividad:** `R07-HV1` · Validación humana experta prospectiva
**Instrumento:** `R07-HV1-INSTR-1.0.0`
**Versión:** 1.0 (borrador para revisión)
**Estado:** `PROTOCOLO_VALIDACION_HUMANA_PREPARADO` · `EVALUACION_HUMANA_NO_EJECUTADA`
**Idioma:** español de Colombia (es-CO)

---

## 1. Congelamiento previo obligatorio

**Nada de esto puede modificarse después de recibir la primera respuesta.**

| # | Elemento | Valor congelado | Hash / referencia |
|---|---|---|---|
| 1 | Versión del instrumento | `R07-HV1-INSTR-1.0.0` | Por calcular al congelar |
| 2 | Rúbrica R07 | `RUBRICA_R07_V2.0.0` | `509e869ef69f771b01e9ef675b70ba705cc7d6c3e2593ada2990d104da399130` |
| 3 | Configuración de los jueces | Congelada en R07 | `02_ALGORITMO/` |
| 4 | Modelo y parámetros | Congelados en R07 | `hash_modelo` por periodo |
| 5 | Escala de valoración | 5 categorías | Este documento §4 |
| 6 | Constructos evaluables | **C1 y C2 únicamente** | Este documento §5 |
| 7 | Conjunto de casos | Por definir | Se sella al construir |
| 8 | Subconjunto común | Por definir | Se sella al construir |

### Regla de no retroactividad

> Las respuestas humanas **no** pueden usarse para modificar retroactivamente la
> rúbrica con la que se generaron las predicciones que serán comparadas.

Si se descubre un defecto en la rúbrica durante la validación humana:

1. Se registra el defecto.
2. Se declara una **nueva versión experimental**.
3. Las respuestas recogidas con la versión anterior se conservan y se reportan
   como correspondientes a esa versión.

---

## 2. Conjunto de casos

### 2.1 Regla de independencia del ciego

**No se reutiliza el conjunto ciego de R07.** Su acta ya fue consumida una sola
vez y no puede volver a usarse.

Se construye un **conjunto nuevo**, con:

| Campo | Contenido |
|---|---|
| Identificador | `CASO_HV-###` |
| Selección | Método declarado y reproducible |
| Semilla | Fija y registrada |
| Procedencia | Fuente y consulta de origen |
| Hash del expediente | SHA-256 del contenido mostrado al validador |
| Manifiesto | Registro de composición y estratos |

### 2.2 Composición buscada

El conjunto debe representar, cuando la información lo permita:

| # | Tipo de caso | Origen del patrón |
|---|---|---|
| 1 | Evidencia suficiente | Universo real |
| 2 | Evidencia ausente o incompleta | Universo real |
| 3 | Con contradicciones | Universo real |
| 4 | Con información posterior | Universo real |
| 5 | Con necesidad de revisión | Universo real |
| 6 | Particularidad de grupo, actividad o bloque | Patrón 2025-2 |
| 7 | Ambigüedad de identidad de asignatura | Perfil humano §4.4 |

**Prohibido:** seleccionar solo los casos que favorecen al algoritmo.

### 2.3 Tamaño y viabilidad

El tamaño **no se impone arbitrariamente**. Se calcula a partir de:

- Universo disponible de unidades.
- Carga de revisión por participante.
- Alcance estadístico que soporta.

| Escenario | Tamaño por validador | Alcance |
|---|---|---|
| Mínimo | 10 casos | Piloto exploratorio |
| Recomendado | 15 casos | Piloto con cobertura de estratos |
| Con subconjunto común | 8–10 comunes + 5 específicos | Permite acuerdo interevaluador |

**Con dos evaluadores, el estudio es un piloto experto exploratorio.** No sostiene
inferencia poblacional, y así debe declararse.

### 2.4 Registro obligatorio de la selección

| Campo | Contenido |
|---|---|
| Universo | N unidades disponibles |
| Muestra | N casos seleccionados |
| Método | Estratificado / aleatorio / propositivo |
| Estratos | Composición por tipo de caso |
| Exclusiones | Cuántos y por qué |
| Cobertura | Proporción del universo |
| Semilla | Valor fijo |
| Limitaciones | Qué no se pudo cubrir |

---

## 3. Asignación de casos a validadores

### 3.1 Regla de competencia

Un caso se asigna **solo** a quien es competente para evaluarlo.

| Tipo de caso | Validador competente |
|---|---|
| Planificación, demanda, horario, créditos, servicios | Ambas coordinaciones |
| Espacios y salones | Coordinación Quinta de Mutis · Hábitat |
| Cargue, registro, radicación | Secretaría Académica |
| Aprobación, presupuesto, asignación docente | Decanatura |

### 3.2 Subconjunto común

Cuando **ambas coordinaciones** tengan competencia para un caso, se asigna a las
dos. Ese subconjunto común es lo que permite estudiar acuerdo interevaluador.

**Sin subconjunto común no se calcula kappa.** Calcular acuerdo sobre conjuntos
distintos produce una cifra sin significado.

### 3.3 Casos fuera de las coordinaciones

Los casos que requieran Secretaría Académica, Hábitat o Decanatura se asignan a
esos roles **solo si su participación está documentada, consentida y su
competencia verificada**. Si no, el caso se marca como pendiente de validación
funcional y **no** se fuerza una evaluación.

---

## 4. Escala y registro de cada respuesta

Cada evaluación registra:

| Campo | Descripción |
|---|---|
| `id_evaluacion` | Identificador único |
| `id_caso` | Caso evaluado |
| `id_validador_funcional` | `VAL_...` — **nunca** nombre ni correo |
| `version_instrumento` | Versión congelada |
| `version_rubrica` | Versión de la rúbrica R07 |
| `fecha_evaluacion` | Marca temporal |
| `constructo` | `C1`, `C2` o `PROCESO` — **nunca** `C3` |
| `clasificacion` | Una de las 5 categorías |
| `confianza` | `BAJA` / `MEDIA` / `ALTA` |
| `justificacion` | Texto — obligatorio |
| `fuentes_consultadas` | Evidencias citadas |
| `temporalidad_verificada` | Booleano |
| `evidencia_suficiente` | Booleano |
| `estado_evidencia` | Uno de los 5 estados |
| `regla_aplicada` | Código de regla o `SIN_REGLA_DOCUMENTADA` |
| `remision_requerida` | Instancia, si escala |
| `accion_sugerida` | Una de las 4 acciones |
| `observaciones` | Texto libre |
| `estado_consentimiento` | `PENDIENTE` / `OTORGADO` / `RECHAZADO` |
| `estado_autorizacion_etica` | `PENDIENTE` / `OTORGADO` / `RECHAZADO` |
| `hash_expediente` | SHA-256 del expediente mostrado |
| `hash_respuesta` | SHA-256 del contenido de la respuesta |
| `origen_respuesta` | `HUMANA_REAL` o `SIMULADA` |

### Control automático

El sistema **rechaza** como evidencia toda respuesta que no cumpla:

```
origen_respuesta == HUMANA_REAL
AND estado_consentimiento == OTORGADO
AND estado_autorizacion_etica == OTORGADO
```

---

## 5. Adjudicación y desacuerdos

### 5.1 Principio

> **El desacuerdo es un resultado, no un problema a resolver.**

Los juicios individuales se conservan **siempre**. La adjudicación es un evento
posterior y **no sustituye** el juicio inicial.

### 5.2 Secuencia

| # | Paso | Qué se conserva |
|---|---|---|
| 1 | Juicio individual A | Clasificación, confianza, justificación, evidencia citada |
| 2 | Juicio individual B (si aplica) | Ídem, sin conocer el de A |
| 3 | Identificación de desacuerdos | Por caso y por constructo |
| 4 | Reunión de consenso (opcional) | Se registra **como evento aparte** |
| 5 | Adjudicación (si aplica) | Decisión, quién adjudicó y con qué fundamento |

### 5.3 Prohibición

> La reunión de consenso **no** puede registrarse como si fuera una segunda
> evaluación independiente.

Se registran tres cosas distintas y separadas:

1. Juicio individual inicial (evidencia principal).
2. Desacuerdo observado (resultado).
3. Consenso posterior (evento de gobernanza, **no** evidencia de acuerdo).

### 5.4 Cómo se reporta un desacuerdo

| Campo | Contenido |
|---|---|
| `id_caso` | Caso |
| `juicios` | Lista de clasificaciones por validador |
| `constructo` | Dimensión del desacuerdo |
| `coinciden` | Verdadero / falso |
| `resolucion` | `CONSENSO` / `ADJUDICADO` / `NO_RESUELTO` / `REMITIDO` |

Un desacuerdo **no resuelto** se publica como tal. No se promedia ni se descarta.

---

## 6. Estadística prevista

### 6.1 Solo con respuestas reales

**Sin respuestas humanas reales no se calcula ninguna métrica humana.** El módulo
`engines/r07/estadistica_humana.py` devuelve `NO_CALCULABLE` con su motivo, nunca
un cero.

### 6.2 Análisis descriptivo (siempre disponible cuando hay respuestas)

| Métrica | Requisito |
|---|---|
| Nº de validadores participantes | ≥ 1 |
| Nº de casos asignados | — |
| Casos completados, omitidos, retirados | — |
| Distribución de categorías | — |
| Distribución de indeterminados | — |
| Motivos de remisión | — |
| Desacuerdos por dimensión | ≥ 1 caso con 2 juicios |

### 6.3 Acuerdo interevaluador

| Métrica | Requisito | Limitación |
|---|---|---|
| Acuerdo porcentual | Subconjunto común | No corrige por azar |
| Cohen's Kappa | **Exactamente los mismos casos** | Se deprime con categorías desbalanceadas |
| IC de kappa | n suficiente | Con n < 10 el IC es muy ancho |

**Con dos evaluadores y 8–10 casos comunes**, kappa es calculable pero su
intervalo de confianza será amplio. Debe reportarse con esa limitación.

### 6.4 Métricas que NO se calculan

| Métrica prohibida | Motivo |
|---|---|
| Sensibilidad/especificidad humana vs oráculo R07 | El oráculo no es verdad institucional independiente |
| Combinación con el benchmark sintético | Escenarios distintos no se agregan |
| Kappa sin casos comunes | Cifra sin significado |
| Consenso como sustituto del acuerdo inicial | Son eventos distintos |

---

## 7. Estados del protocolo

| Estado | Cuándo |
|---|---|
| `PROTOCOLO_VALIDACION_HUMANA_PREPARADO` | Instrumento, casos y consentimiento listos. **Estado actual.** |
| `EVALUACION_HUMANA_NO_EJECUTADA` | No hay respuestas reales. **Estado actual.** |
| `VALIDACION_HUMANA_EXPERTA_PROSPECTIVA` | Solo tras recibir respuestas reales **y** verificar consentimiento, autorización y trazabilidad |

---

## 8. Checklist de ejecución

| # | Paso | Estado |
|---|---|---|
| 1 | Congelar instrumento y rúbrica con hash | **PENDIENTE** |
| 2 | Construir el conjunto de casos y sellarlo | **PENDIENTE** |
| 3 | Definir el subconjunto común | **PENDIENTE** |
| 4 | Anonimizar los expedientes | **PENDIENTE** |
| 5 | Aprobar consentimiento y autorización ética | **PENDIENTE** |
| 6 | Probar el formulario con casos sintéticos | **PENDIENTE** |
| 7 | Invitar y registrar consentimiento por participante | **PENDIENTE** |
| 8 | Verificar habilitación de cada participante | Automático |
| 9 | Aplicar el instrumento | **PENDIENTE** |
| 10 | Registrar respuestas con hashes | Automático |
| 11 | Calcular estadística descriptiva | **PENDIENTE** (requiere paso 9) |
| 12 | Calcular acuerdo interevaluador | **PENDIENTE** (requiere paso 9) |
| 13 | Reportar con limitaciones declaradas | **PENDIENTE** |

**Los pasos 1–3 y 5 están dentro de esta autorización. Los pasos 7 y 9 requieren
la participación real de las personas y quedan como dependencia posterior.**
