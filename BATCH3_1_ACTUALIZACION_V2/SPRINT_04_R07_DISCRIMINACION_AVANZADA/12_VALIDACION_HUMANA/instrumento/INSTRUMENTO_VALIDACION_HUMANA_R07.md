# INSTRUMENTO DE VALIDACIÓN HUMANA PROSPECTIVA — R07-HV1

**Sprint:** `SPRINT_04_R07_DISCRIMINACION_AVANZADA`
**Extensión:** `R07-HV1` · **Versión del instrumento:** `R07-HV1-INSTR-1.0.0`
**Rúbrica congelada:** `RUBRICA_R07_V2.0.0` · hash `509e869ef69f771b01e9ef675b70ba705cc7d6c3e2593ada2990d104da399130`
**Plataforma de aplicación:** **Microsoft Forms** (decisión registrada D-03)
**Estado:** `PROTOCOLO_VALIDACION_HUMANA_PREPARADO` · `EVALUACION_HUMANA_NO_EJECUTADA`
**Idioma:** español de Colombia (es-CO)

> **Este documento es un borrador para revisión del investigador.**
> No es un formato institucional aprobado. No se ha creado ningún formulario en
> Microsoft Forms y no se ha contactado a ninguna persona.

---

## 0. Advertencia que gobierna todo el instrumento

Este instrumento mide **validación experta prospectiva**, no aprobación
institucional. La distinción es estricta:

| | Qué es | Qué NO es |
|---|---|---|
| **V1** | Validación de contenido del proceso: la persona confirma, corrige o rechaza la representación de una actividad, secuencia, regla o rol | No es aprobación de la Universidad |
| **V2** | Validación humana experta de casos: la persona revisa un expediente anonimizado y emite un juicio funcional | No es decisión institucional |
| **V3** | Validación institucional formal: aprobación por autoridad competente | **No se deriva de V1 ni de V2** |

Una respuesta favorable de las coordinadoras **no** significa que la Universidad
aprobó el sistema, la rúbrica o la oferta. Ninguna pregunta de este instrumento
otorga autoridad institucional.

**Regla de competencia.** Cada persona evalúa **solo dentro de su ámbito**. Si un
caso excede sus atribuciones, la opción correcta es `FUERA_DE_COMPETENCIA`, y el
instrumento ofrece remisión explícita a otra instancia (`REQUIERE_VALIDACION_OTRA_INSTANCIA`).

---

## 1. Datos de la aplicación

| Campo | Contenido |
|---|---|
| Identificación del validador | Por **identificador funcional** (`VAL_COORD_CLAUSTRO`, `VAL_COORD_QUINTA_MUTIS`, …) |
| Ámbito | Claustro · Quinta de Mutis · Secretaría Académica · Hábitat · Decanatura |
| Tiempo estimado | Bloque A: 25–35 min · Bloque B: 60–90 min (10–15 casos) |
| Modalidad | Individual, sin acompañamiento, sin conocer la respuesta de la otra persona |
| Orden obligatorio | Primero el expediente, después la pregunta. **Nunca al revés.** |

### Lo que el instrumento NO muestra en ningún caso

- Predicción del algoritmo.
- Probabilidad del discriminador.
- Juicio de otro validador.
- Resultado del oráculo experimental.
- AUC ni métrica alguna de R07.
- Decisión simulada de un agente.

La persona revisa primero el expediente. No la opinión del sistema.

---

## 2. BLOQUE A — Validación del proceso (V1)

**Objetivo:** que la persona confirme, corrija o rechace la representación del
proceso de oferta académica.

### A.0 Precedencia documental declarada

El instrumento presenta la secuencia de **Quinta de Mutis** (acta v0.3, 10 pasos).
Se declara al validador:

> Esta representación proviene de una sesión de reconstrucción con la coordinación
> de Quinta de Mutis (26-oct-2026, versión 0.3) y del documento PR-I v0.8, que
> sigue siendo un **borrador de reconstrucción pendiente de validación**. No es
> una norma institucional certificada. La sesión de la ECI (21-oct) describe
> **cinco actividades, no criterios**, y registra un cargue en la semana 10
> atribuido a la Secretaría General, mientras Quinta de Mutis lo sitúa después del
> cierre de Registro y Control. **El instrumento no promedia esas versiones.**

### A.1 Escala de respuesta

| Código | Significado |
|---|---|
| `CORRECTO` | La representación coincide con el proceso que conozco |
| `PARCIALMENTE_CORRECTO` | Coincide en parte; requiere precisiones |
| `INCORRECTO` | No corresponde a la práctica |
| `NO_CORRESPONDE_A_MI_FUNCION` | El paso no es de mi competencia |
| `NO_TENGO_EVIDENCIA_SUFICIENTE` | No puedo pronunciarme |

### A.2 Preguntas del Bloque A

**A-01 · Secuencia de los 10 pasos de Quinta de Mutis.**
Se presenta la secuencia completa (descarga y depuración · estimación de demanda y
apertura · solicitud de servicios y cruce · asignación docente conjunta ·
construcción del horario · consolidación del Excel · aprobación académica y
colegiatura · radicación · programación y solicitud de espacios · asignación y
cargue por Hábitat).

- ¿El orden corresponde a la práctica de su sede? ___
- ¿Qué paso falta? ___
- ¿Qué paso no existe en su sede? ___
- ¿Hay actividades **paralelas** y no secuenciales? ¿Cuáles? ___
- Fuente o justificación: ___

**A-02 · Las dos cadenas de información.**
El instrumento declara que existen dos circuitos: **oferta académica** y
**espacios** (Excel de Hábitat).

- ¿Se gestionan por separado en su sede? ___
- ¿Existe una llave común entre ambos Excel? ___
- Si no existe, ¿cómo se cruzan hoy? ___

**A-03 · Asignación docente conjunta (R-20).**
Se declara que la asignación de profesor a asignatura es **manual y conjunta**
entre coordinación y Decanatura, **antes** del horario, y que **no queda registro
en ningún sistema**.

- ¿Coincide? ___
- ¿Quién participa exactamente? ___
- ¿Dónde queda el registro, si existe? ___

**A-04 · Construcción del horario (R-21, R-27).**
Se declara: primero obligatorias sin cruces, luego electivas; las **franjas se
definen antes** de asignar espacios; un cambio de salón **reabre la franja** y
produce nueva versión del horario.

- ¿Coincide? ___
- ¿Cuántas versiones del horario se producen por semestre? ___
- ¿Por qué motivos? ___

**A-05 · Conflicto de umbrales de apertura.**
El instrumento **presenta los cuatro valores en conflicto sin elegir uno**:

| Valor | Fuente | Estatus |
|---|---|---|
| Más de 10 estudiantes | Sesión Quinta de Mutis, R-19 | Relatado `[R]` |
| 85 % del cupo histórico | Sesión ECI, R-15 | Relatado `[R]` |
| 40 % para cancelación | Sesión ECI, R-16 | Relatado `[R]` |
| 16, 20, 24, 25 | Consolidado 2025-2 | Documentado `[D]` |

Preguntas:

- ¿Qué regla **reconoce** usted? ___
- ¿Cuál es su **fuente**? ___
- ¿En qué **periodo** aplica? ___
- ¿Aplica por **grupo, asignatura o programa**? ___
- ¿Conoce **excepciones**? ¿Cuáles? ___
- ¿Existe **evidencia documental**? ___
- ¿Cómo se combinan el umbral de 10 y la regla del 85 %? ___

> **El instrumento no exige elegir una versión oficial.** Si la persona no puede
> jerarquizar las reglas, esa es una respuesta válida y se registra como vacío
> documental.

**A-06 · Instancia «colegiatura».**
El corpus la menciona como instancia que valida la oferta, **sin identificarla**.

- ¿Qué instancia es? ___
- ¿Qué valida exactamente? ___
- ¿Qué deja registrado? ___

**A-07 · Cargue en UXXI.**
Se declaran dos relatos incompatibles: Claustro lo sitúa en la **semana 10** y lo
atribuye a **Secretaría General**; Quinta de Mutis, **después del cierre de
Registro y Control**, atribuido a **Secretaría Académica**.

- ¿Cuál corresponde a su sede? ___
- ¿Son dos hitos (cargue inicial y definitivo) o dos prácticas? ___

**A-08 · Elegibilidad docente (R-13, R-14).**
Se declara que un docente solo puede asignarse a asignaturas de su perfil de
elegibilidad vigente, y que toda excepción requiere autorización registrada.

- ¿La elegibilidad está documentada en algún sistema? ___
- ¿Dónde vive hoy ese criterio? ___
- ¿Cómo se registra una excepción? ___

**A-09 · Estados del grupo (R-30).**
Se declara que el estado vive en **tres lugares** con semánticas distintas:
columna `ESTADO`, etiqueta de `GRUPO` y `OBSERVACIONES`.

- ¿Coincide? ___
- ¿Qué significan `SOLICITADO`, `SOLAPE`, `SI CERRADO`, `NO CERRADO`? ___
- ¿Cuál es la fuente autorizada del estado? ___

**A-10 · Reglas declaradas que usted no reconoce.**
Se listan las reglas R-13 a R-28 y R-01 a R-12.

- ¿Alguna **no** aplica en su ámbito? ¿Cuál y por qué? ___
- ¿Alguna falta? ¿Cuál? ___
- ¿Alguna es una **propuesta** y no una práctica vigente? ¿Cuál? ___

**A-11 · Vacíos que el levantamiento declara.**
El corpus declara 26 preguntas abiertas y cinco bloques de agenda sin sesión
(Hábitat **nunca fue entrevistado**).

- ¿Puede aportar información sobre alguno de esos vacíos? ___
- ¿Cuál considera **crítico** para modelar el proceso? ___

**A-12 · Viabilidad de las recomendaciones de ajuste.**
- ¿Las recomendaciones de ajuste que se derivan de este proceso son aplicables? ___
- ¿Qué obstáculo real enfrentarían? ___
- ¿Requieren otra instancia? ¿Cuál? ___

**A-13 · Necesidad de remisión.**
- ¿Alguna parte de esta representación requiere validación de otra instancia? ___
- ¿Cuál? ___
- Motivo: ___

---

## 3. BLOQUE B — Evaluación de casos (V2)

**Objetivo:** que la persona revise expedientes anonimizados y emita un juicio
funcional.

### B.0 Lo que contiene cada expediente

Se entrega **antes** de las preguntas, como documento aparte:

| Campo | Contenido |
|---|---|
| Identificador seudónimo | `CASO_HV-###` |
| Periodo | 2026-1S / 2026-1E / 2025-2 |
| Ámbito funcional | Sede o unidad, cuando es necesario |
| Programa y plan | **Anonimizados** |
| Asignatura y código | **Seudonimizados** |
| Grupo · Actividad · Bloque | Cuando existen |
| Evidencias disponibles | Con tipo, fuente y **fecha de disponibilidad** |
| Estado de cada evidencia | Positiva · negativa · ausente · contradictoria · insuficiente · posterior |
| Regla relacionada | Con su **estatus epistémico** (`[R]`, `[D]`, `[P]`, `[?]`) |
| Contradicciones | Declaradas explícitamente |
| Datos ausentes | Declarados, **no** convertidos en cero |
| Justificación de inclusión | Por qué el caso está en la muestra |

### B.1 Preguntas del Bloque B — por cada caso

**B-01 · Suficiencia.**
¿La información presentada es suficiente para juzgar el caso?
`suficiente` · `insuficiente` · `no puedo determinarlo`

**B-02 · Naturaleza de la evidencia.** (marcar todo lo que aplique)
`previa` · `posterior` · `ausente` · `contradictoria` · `suficiente`

> **Distinción obligatoria:** el instrumento separa
> `AUSENCIA_DE_EVIDENCIA` de `EVIDENCIA_DE_INCUMPLIMIENTO`.
> Un dato que no está **no** prueba incumplimiento.

**B-03 · ¿Existe incumplimiento demostrable?**
`sí` · `no` · `no hay evidencia suficiente para afirmarlo`

**B-04 · Dimensión evaluable.**
¿Qué constructo es evaluable con lo que tiene a la vista?
`C1 cumplimiento normativo` · `C2 coherencia del contenido` · `ninguno`

> El uso operativo (**C3**) **no** se ofrece como opción: no es un juicio de
> calidad institucional.

**B-05 · Clasificación.**

| Código | Significado |
|---|---|
| `CONSISTENTE` | La evidencia respalda la coherencia del caso en el ámbito evaluado |
| `NO_CONSISTENTE` | Hay evidencia suficiente de contradicción o incumplimiento |
| `INDETERMINADO` | La evidencia no permite emitir juicio |
| `CONTRADICTORIO` | Las fuentes sostienen afirmaciones incompatibles |
| `FUERA_DE_COMPETENCIA` | El caso requiere otra instancia o especialidad |

**B-06 · Regla o documento que respalda el juicio.**
Código de regla (si existe) + fuente + estatus (`[R]` / `[D]` / `[P]` / `[?]`).
Si **no existe** regla documentada, marque `SIN_REGLA_DOCUMENTADA`.

**B-07 · Acción que debería ocurrir.**
`AVANZAR` · `DEVOLVER` · `DEJAR_INDETERMINADO` · `ESCALAR_OTRA_INSTANCIA`

**B-08 · Si escala: ¿a qué instancia y por qué?**
`Decanatura` · `Secretaría Académica` · `Registro y Control` · `Hábitat` ·
`Comité de Escuela` · `Otra`

**B-09 · Información adicional que necesitaría.**
Texto libre.

**B-10 · Confianza del evaluador.**
`BAJA` · `MEDIA` · `ALTA`

**B-11 · Justificación del juicio.** (obligatoria)
Texto libre.

**B-12 · Evidencia concreta citada.** (obligatoria)
Qué evidencia del expediente sostiene la respuesta.

**B-13 · Comentario libre.**

---

## 4. Reglas de aplicación

1. **Sin acuerdo previo.** Cada persona responde sin conocer la respuesta de la
   otra. La reunión de consenso es **posterior** y no sustituye el juicio individual.
2. **Subconjunto común.** Cuando ambos tengan competencia para un caso, se asigna
   a los dos para poder estudiar acuerdo interevaluador.
3. **Asignación por competencia.** Un caso específico de sede o de responsabilidad
   funcional se asigna **solo** a quien es competente. No se fuerzan evaluaciones
   fuera de ámbito.
4. **Abstención permitida.** No se obliga a elegir positivo o negativo cuando no
   hay información suficiente. `INDETERMINADO` y `FUERA_DE_COMPETENCIA` son
   respuestas válidas, no fallos.
5. **Casos de capacitación.** Antes del bloque real, la persona resuelve 12 casos
   sintéticos marcados `CASO_SINTETICO_DE_CAPACITACION_NO_EVALUABLE`. **Sus
   respuestas a esos casos no son observaciones experimentales.**
6. **Sin predicciones.** No se muestra ninguna salida del sistema en ningún momento.

---

## 5. Preguntas que este instrumento NO hace

Se declaran para que su ausencia sea deliberada y auditable:

- No pregunta si está de acuerdo con el algoritmo.
- No revela ni pide comparar con una predicción del sistema.
- No pide confirmar una respuesta de la IA.
- No pide aprobar la rúbrica ni el sistema.
- No pide evaluar el desempeño de personas.
- No pide datos personales de docentes ni estudiantes.
- No pide jerarquizar los umbrales en conflicto como si hubiera uno vigente.

---

## 6. Estado y trazabilidad

| Aspecto | Estado |
|---|---|
| Protocolo | **Preparado** |
| Formulario en Microsoft Forms | **NO creado** |
| Personas contactadas | **Ninguna** |
| Consentimientos | **Ninguno registrado** |
| Autorización ética | **No acreditada** |
| Respuestas humanas reales | **Ninguna** |
| Estado de ejecución | `EVALUACION_HUMANA_NO_EJECUTADA` |

**Lo que R07-HV1 permite afirmar hoy:** existe un protocolo, un instrumento, unos
casos y unos criterios de análisis, congelados y versionados, listos para que el
investigador gestione la participación.

**Lo que R07-HV1 no permite afirmar:** que alguna persona evaluó algún caso, que
existe validación humana real, ni que la Universidad aprobó algo.
