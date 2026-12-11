# BANCO DE PREGUNTAS PARA MICROSOFT FORMS — R07-HV1

**Instrumento:** `R07-HV1-INSTR-1.0.0`
**Plataforma destino:** Microsoft Forms (decisión registrada **D-03**)
**Estado:** **BORRADOR PARA REVISIÓN — ningún formulario ha sido creado**
**Idioma:** español de Colombia (es-CO)

---

## 0. Cómo usar este banco

Este documento contiene las preguntas listas para transcribir a Microsoft Forms.
**No se ha creado ningún formulario.** El investigador lo construye, valida y
aplica cuando acredite el consentimiento y la autorización ética.

### Estructura sugerida en Forms

| Sección | Contenido | Preguntas |
|---|---|---|
| 0 | Consentimiento informado | 1 (obligatoria, de control) |
| 1 | Identificación funcional | 3 |
| 2 | Bloque A — Proceso | A-01 a A-13 |
| 3 | Bloque B — Casos | B-01 a B-13 (por caso) |
| 4 | Cierre | 2 |

### Configuración obligatoria del formulario

| Ajuste | Valor | Motivo |
|---|---|---|
| Recopilar nombre | **No** | Se usa identificador funcional |
| Una respuesta por persona | **Sí** | Evita duplicados |
| Barajar preguntas | **No** | El orden es parte del diseño |
| Barajar opciones | **No** | La escala tiene orden lógico |
| Mostrar predicciones del sistema | **Nunca** | Evita inducir la respuesta |
| Permitir abstención | **Sí, en todas** | `INDETERMINADO` y `FUERA_DE_COMPETENCIA` son válidas |

### Advertencia de uso

Si el consentimiento o la autorización ética no están acreditados, **no aplique el
formulario**. El protocolo queda entregado y listo, y su estado es
`PROTOCOLO_VALIDACION_HUMANA_PREPARADO`.

---

## SECCIÓN 0 — Consentimiento

**P0.1 · Tipo:** Elección única · **Obligatoria:** Sí

> He leído el documento de consentimiento informado de la actividad
> `R07-HV1`. Entiendo que mi participación es **voluntaria**, que **no** es una
> evaluación de mi desempeño laboral, que puedo retirarme sin consecuencia, y que
> mis respuestas se usarán con fines académicos de forma anonimizada.

- `Acepto participar` → **continúa**
- `No acepto participar` → **finaliza el formulario**
- `Deseo más información antes de decidir` → **finaliza el formulario**

---

## SECCIÓN 1 — Identificación funcional

**P1.1 · Tipo:** Elección única · **Obligatoria:** Sí

> ¿Cuál es su ámbito funcional en el proceso de oferta académica?

`Coordinación de programas — sede Claustro`
`Coordinación de programas — sede Quinta de Mutis`
`Secretaría Académica`
`Hábitat — espacios`
`Decanatura`
`Otro (especifique)`

**P1.2 · Tipo:** Texto corto · **Obligatoria:** Sí

> Indique su **código de participante** (se le entregó por separado).

*El código permite vincular respuestas sin almacenar nombres ni correos.*

**P1.3 · Tipo:** Texto corto · **Obligatoria:** No

> ¿Cuántos años de experiencia tiene en este proceso?

---

## SECCIÓN 2 — BLOQUE A · Validación del proceso (V1)

### Pregunta base para A-01 a A-12

**Plantilla de escala** (se repite en cada ítem):

`CORRECTO` · `PARCIALMENTE_CORRECTO` · `INCORRECTO` ·
`NO_CORRESPONDE_A_MI_FUNCION` · `NO_TENGO_EVIDENCIA_SUFICIENTE`

---

**A-01 · Secuencia de los 10 pasos (Quinta de Mutis)**

**A-01.1 · Elección única · Obligatoria**
> La secuencia de 10 pasos que se presenta, ¿corresponde al proceso que usted conoce?
> *(Se muestra la secuencia completa antes de la pregunta.)*
> [escala]

**A-01.2 · Texto largo · No obligatoria**
> ¿Qué paso **falta** en la representación?

**A-01.3 · Texto largo · No obligatoria**
> ¿Qué paso **no existe** en su sede o ámbito?

**A-01.4 · Texto largo · No obligatoria**
> ¿Hay actividades que ocurren **en paralelo** y no de forma secuencial? ¿Cuáles?

**A-01.5 · Texto largo · No obligatoria**
> ¿Qué **fuente o justificación** respalda su respuesta?

---

**A-02 · Las dos cadenas de información (oferta y espacios)**

**A-02.1 · Elección única · Obligatoria**
> ¿La oferta académica y los espacios se gestionan por circuitos separados?
> `Sí, totalmente separados` · `Parcialmente` · `No, es un solo circuito` ·
> `No corresponde a mi función` · `No tengo evidencia suficiente`

**A-02.2 · Elección única · Obligatoria**
> ¿Existe una **llave común** entre el Excel de oferta y el de espacios?
> `Sí, existe y está documentada` · `Existe pero no está documentada` ·
> `No existe` · `No sé`

**A-02.3 · Texto largo · No obligatoria**
> Si no existe llave común, ¿cómo se cruzan hoy ambos circuitos?

---

**A-03 · Asignación docente conjunta (R-20)**

**A-03.1 · Elección única · Obligatoria**
> La asignación de profesor a asignatura es **manual y conjunta** entre
> coordinación y Decanatura, **antes** del horario, y **no queda registro en
> ningún sistema**. ¿Coincide?
> [escala]

**A-03.2 · Texto largo · No obligatoria**
> ¿Quiénes participan exactamente en esa decisión?

**A-03.3 · Elección única · Obligatoria**
> ¿Dónde queda el registro de esa asignación?
> `En el Excel de coordinación` · `En correos` · `En UXXI` ·
> `En ningún sistema: solo en la memoria del equipo` · `Otro` · `No sé`

---

**A-04 · Construcción del horario (R-21, R-27)**

**A-04.1 · Elección única · Obligatoria**
> El horario se arma primero con **obligatorias** (sin cruces entre sí) y después
> con **electivas**. ¿Coincide?
> [escala]

**A-04.2 · Elección única · Obligatoria**
> Las **franjas** se definen **antes** de asignar espacios, y un cambio de salón
> **reabre** la franja y produce una nueva versión del horario. ¿Coincide?
> [escala]

**A-04.3 · Texto corto · No obligatoria**
> ¿Cuántas **versiones** del horario se producen, en promedio, por semestre?

**A-04.4 · Texto largo · No obligatoria**
> ¿Por qué motivos se producen esas versiones?

---

**A-05 · Conflicto de umbrales de apertura**

> **Nota que se muestra al validador:** el levantamiento registra **cuatro valores
> incompatibles** para la misma decisión, sin jerarquía declarada. No se le pide
> elegir uno como oficial.

**A-05.1 · Cuadro de texto / Elección múltiple · Obligatoria**
> ¿Qué regla de apertura **reconoce** usted? (puede marcar más de una)
> `Más de 10 estudiantes` · `85 % del cupo histórico` ·
> `40 % para evaluar cancelación` · `16 / 20 / 24 / 25 según el caso` ·
> `Otra (especifique)` · `No reconozco ninguna con certeza`

**A-05.2 · Texto corto · No obligatoria**
> ¿Cuál es la **fuente** de la regla que reconoce?

**A-05.3 · Texto corto · No obligatoria**
> ¿En qué **periodo** aplica?

**A-05.4 · Elección única · Obligatoria**
> ¿A qué nivel aplica?
> `Por grupo` · `Por asignatura` · `Por programa` · `Depende del tipo de actividad` ·
> `No lo tengo claro`

**A-05.5 · Texto largo · No obligatoria**
> ¿Conoce **excepciones**? ¿Cuáles?

**A-05.6 · Elección única · Obligatoria**
> ¿Existe **evidencia documental** de esa regla?
> `Sí, existe y puedo indicarla` · `Existe pero no la tengo a mano` ·
> `No existe: es práctica no escrita` · `No sé`

**A-05.7 · Texto largo · No obligatoria**
> ¿Cómo se **combinan** el umbral de 10 estudiantes y la regla del 85 % del cupo
> histórico?

**A-05.8 · Texto largo · No obligatoria**
> Si no puede jerarquizar las reglas, indíquelo aquí. **Es una respuesta válida.**

---

**A-06 · Instancia «colegiatura»**

**A-06.1 · Texto largo · No obligatoria**
> El levantamiento menciona una instancia denominada «colegiatura» que valida la
> oferta, **sin identificarla**. ¿Qué instancia es?

**A-06.2 · Texto largo · No obligatoria**
> ¿Qué valida exactamente?

**A-06.3 · Texto largo · No obligatoria**
> ¿Qué deja registrado?

---

**A-07 · Cargue en UXXI (dos relatos incompatibles)**

> **Nota que se muestra:** Claustro sitúa el cargue en la **semana 10** y lo
> atribuye a **Secretaría General**; Quinta de Mutis, **después del cierre de
> Registro y Control**, atribuido a **Secretaría Académica**.

**A-07.1 · Elección única · Obligatoria**
> ¿Cuál corresponde a su sede o ámbito?
> `Semana 10, Secretaría General` · `Tras el cierre de Registro y Control, Secretaría Académica` ·
> `Ambos, son dos hitos distintos` · `Depende de la sede` · `No sé`

**A-07.2 · Texto largo · No obligatoria**
> Explique la diferencia, si la conoce.

---

**A-08 · Elegibilidad docente (R-13, R-14)**

**A-08.1 · Elección única · Obligatoria**
> ¿La **elegibilidad docente** (qué asignaturas puede dictar cada profesor) está
> documentada en algún sistema?
> `Sí, en un sistema consultable` · `Sí, pero en archivos locales` ·
> `No: vive en la práctica de la coordinación` · `No sé`

**A-08.2 · Texto largo · No obligatoria**
> ¿Cómo se registra una **excepción** de elegibilidad?

---

**A-09 · Estados del grupo (R-30)**

**A-09.1 · Elección única · Obligatoria**
> El estado del grupo vive en **tres lugares** con semánticas distintas: columna
> `ESTADO`, etiqueta de `GRUPO` y `OBSERVACIONES`. ¿Coincide?
> [escala]

**A-09.2 · Texto largo · No obligatoria**
> ¿Qué significan `SOLICITADO`, `SOLAPE`, `SI CERRADO`, `NO CERRADO`?

**A-09.3 · Texto corto · No obligatoria**
> ¿Cuál es la **fuente autorizada** del estado del grupo?

---

**A-10 · Reglas declaradas que usted no reconoce**

**A-10.1 · Texto largo · No obligatoria**
> ¿Alguna de las reglas presentadas **no aplica** en su ámbito? ¿Cuál y por qué?

**A-10.2 · Texto largo · No obligatoria**
> ¿Falta alguna regla relevante? ¿Cuál?

**A-10.3 · Texto largo · No obligatoria**
> ¿Alguna de las reglas presentadas es una **propuesta** y no una práctica vigente?
> ¿Cuál?

---

**A-11 · Vacíos declarados del levantamiento**

**A-11.1 · Texto largo · No obligatoria**
> El levantamiento declara 26 preguntas abiertas sin respuesta y cinco bloques de
> agenda sin sesión, entre ellos **Hábitat, que nunca fue entrevistado**. ¿Puede
> aportar información sobre alguno de esos vacíos?

**A-11.2 · Texto largo · No obligatoria**
> ¿Cuál de esos vacíos considera **crítico** para modelar el proceso?

---

**A-12 · Viabilidad de las recomendaciones de ajuste**

**A-12.1 · Elección única · Obligatoria**
> ¿Las recomendaciones de ajuste derivadas de este proceso son aplicables en su ámbito?
> `Sí, sin obstáculo` · `Sí, con ajustes` · `No, hay obstáculo` · `No sé`

**A-12.2 · Texto largo · No obligatoria**
> ¿Qué obstáculo real enfrentarían?

---

**A-13 · Necesidad de remisión**

**A-13.1 · Elección única · Obligatoria**
> ¿Alguna parte de esta representación requiere validación de otra instancia?
> `Sí` · `No` · `No sé`

**A-13.2 · Elección múltiple · No obligatoria**
> ¿A cuál o cuáles?
> `Decanatura` · `Secretaría Académica` · `Registro y Control` · `Hábitat` ·
> `Comité de Escuela` · `Dirección Académica` · `Otra`

**A-13.3 · Texto largo · No obligatoria**
> Motivo de la remisión.

---

## SECCIÓN 3 — BLOQUE B · Evaluación de casos (V2)

> **Repetir la subsección completa por cada caso asignado.**
> El expediente se entrega como documento aparte, **antes** de las preguntas.

**Encabezado por caso (informativo, no pregunta):**
`CASO_HV-###` · Periodo · Ámbito · Programa (anonimizado) · Asignatura
(seudonimizada) · Grupo · Actividad · Bloque

---

**B-01 · Elección única · Obligatoria**
> ¿La información presentada es **suficiente** para juzgar el caso?
> `Suficiente` · `Insuficiente` · `No puedo determinarlo`

**B-02 · Elección múltiple · Obligatoria**
> ¿Qué tipo de evidencia encuentra? (marque todo lo que aplique)
> `Previa a la publicación` · `Posterior a la publicación` · `Ausente` ·
> `Contradictoria` · `Suficiente`

**B-03 · Elección única · Obligatoria**
> ¿Existe **incumplimiento demostrable**?
> `Sí` · `No` · `No hay evidencia suficiente para afirmarlo`

**B-04 · Elección única · Obligatoria**
> ¿Qué dimensión es evaluable con lo que tiene a la vista?
> `C1 — Cumplimiento y consistencia normativa` ·
> `C2 — Coherencia del contenido institucional` ·
> `Ninguna de las dos`

**B-05 · Elección única · Obligatoria**
> Clasificación del caso:
> `CONSISTENTE` · `NO_CONSISTENTE` · `INDETERMINADO` · `CONTRADICTORIO` ·
> `FUERA_DE_COMPETENCIA`

**B-06 · Texto corto · No obligatoria**
> Código de la **regla** que respalda su juicio. Si no existe regla documentada,
> escriba `SIN_REGLA_DOCUMENTADA`.

**B-06b · Elección única · No obligatoria**
> Estatus de esa regla:
> `[R] Relatada en sesión` · `[D] Documentada en archivo verificable` ·
> `[P] Propuesta` · `[?] Por confirmar` · `No aplica`

**B-07 · Elección única · Obligatoria**
> ¿Qué debería ocurrir con este caso?
> `AVANZAR` · `DEVOLVER` · `DEJAR_INDETERMINADO` · `ESCALAR_OTRA_INSTANCIA`

**B-08 · Elección múltiple · No obligatoria**
> Si escala, ¿a qué instancia?
> `Decanatura` · `Secretaría Académica` · `Registro y Control` · `Hábitat` ·
> `Comité de Escuela` · `Otra`

**B-09 · Texto largo · No obligatoria**
> ¿Qué información adicional necesitaría para juzgar este caso con seguridad?

**B-10 · Elección única · Obligatoria**
> Confianza en su juicio: `BAJA` · `MEDIA` · `ALTA`

**B-11 · Texto largo · Obligatoria**
> **Justificación** de su juicio.

**B-12 · Texto largo · Obligatoria**
> **Evidencia concreta** del expediente que respalda su respuesta.

**B-13 · Texto largo · No obligatoria**
> Comentario libre.

---

## SECCIÓN 4 — Cierre

**P4.1 · Texto largo · No obligatoria**
> ¿Hubo algún caso que le resultara **imposible** de evaluar por su ámbito?
> ¿Cuál y por qué?

**P4.2 · Texto largo · No obligatoria**
> ¿Qué cambiaría del instrumento o de los expedientes para una próxima aplicación?

---

## 5. Verificación antes de publicar el formulario

| # | Verificación | Estado |
|---|---|---|
| 1 | El consentimiento informado está aprobado | **PENDIENTE** |
| 2 | La autorización ética está acreditada | **PENDIENTE** |
| 3 | Los expedientes están anonimizados | **PENDIENTE** |
| 4 | Ningún ítem revela predicciones del sistema | **CUMPLE** (por diseño) |
| 5 | La abstención está disponible en todas las preguntas | **CUMPLE** (por diseño) |
| 6 | El subconjunto común está definido | **PENDIENTE** |
| 7 | Los 12 casos de capacitación están cargados | Ver `comun/` |
| 8 | El formulario fue probado con casos sintéticos | **PENDIENTE** |

**Ningún formulario ha sido creado en Microsoft Forms.**
