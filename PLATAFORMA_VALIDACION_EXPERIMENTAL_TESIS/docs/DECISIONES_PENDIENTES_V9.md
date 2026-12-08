# DECISIONES PENDIENTES DEL INVESTIGADOR — Registro V9

**Proyecto:** `TesisGradosAutonomiaAgentesInteligenciaArtificial_V9`
**Fecha UTC:** 2026-12-08
**Política de idioma:** DSH-ES-GLOBAL-001 (español, es-CO)

> **Naturaleza de este registro.** Estas decisiones **no corresponden al agente**. No se
> inventan, no se resuelven por omisión y no se eligen "por defecto razonable". Cada una
> tiene consecuencias que cambian el alcance científico o legal del proyecto.
>
> **Regla de operación:** el desarrollo técnico seguro **continúa** en paralelo. Lo que
> se detiene son las ejecuciones que dependen de la decisión. Ninguna tarea bloqueada se
> sustituye por una aproximación que aparente cumplirla.

---

## 1. Bloque de privacidad y publicación

| ID | Decisión | Consecuencia de no resolverla | Bloquea |
|---|---|---|---|
| **DP-01** | ¿Se autoriza reescribir el historial de V9 para purgar los datos personales publicados? | La exposición continúa de forma indefinida en un repositorio público | Publicación |
| **DP-02** | ¿Reescribir el historial o revocar y recrear el repositorio? | Recrear es más limpio e invalida enlaces y clones existentes | Publicación |
| **DP-03** | ¿Se notifica a las dos personas cuyos datos están expuestos? | Obligación legal y ética aplicable al tratamiento de datos personales | Cumplimiento |
| **DP-04** | ¿Se solicita a GitHub la recolección de objetos y se cierran forks y pull requests? | Los commits con datos personales siguen descargables por identificador directo | Publicación |
| **DP-05** | ¿Se aprueba el rediseño de la guarda de privacidad? | Persiste un control que aprueba en vacío y modifica el repositorio | Aplicación |

**Nota sobre DP-01 y DP-02.** Ambas son operaciones destructivas sobre un repositorio ya
publicado. El procedimiento está documentado y verificado en
`docs/SECURITY_PRIVACY_REMEDIATION_V9.md`, pero **no se ejecuta** sin autorización
expresa. La instrucción recibida prohíbe alterar el historial sin ella.

---

## 2. Bloque de datos e institucional

| ID | Decisión | Consecuencia de no resolverla | Bloquea |
|---|---|---|---|
| **DP-06** | ¿Se autoriza el uso de datos institucionales y en qué alcance? | Sin ampliación de muestra, el estudio queda subpotenciado y no detecta diferencias pequeñas | R05 |
| **DP-07** | ¿Se otorga acceso a la bóveda de seudonimización y con qué custodia? | Sin custodia formal no hay seudonimización verificable; la guarda queda en modo degradado permanente | R05, guarda |
| **DP-08** | ¿Cuál es la ruta autorizada de la fuente y de la bóveda? | La guarda no puede cotejar contra los identificadores autorizados | Guarda |
| **DP-09** | ¿Se requiere aprobación de un comité de ética y se ha obtenido? | Bloquea en cadena DP-06 y DP-10 | R05 |
| **DP-10** | ¿Se aprueban los documentos institucionales requeridos? | Bloquea el acceso a datos y la evaluación humana | R05 |
| **DP-11** | ¿Existe evidencia institucional autorizada? ¿Se autoriza su uso? | La categoría `INSTITUCIONALIZADO_VERIFICADO` no puede emitirse y no se declara validación institucional | R05 |

**Advertencia sobre DP-11.** Si no hay evidencia institucional autorizada, la categoría
**no se emite**. No se infiere, no se aproxima y no se fabrica. Las unidades afectadas se
reportan como no verificadas. Esto es una restricción de diseño, no una limitación
temporal que se resuelva con el tiempo.

---

## 3. Bloque de evaluación humana

| ID | Decisión | Consecuencia de no resolverla | Bloquea |
|---|---|---|---|
| **DP-12** | ¿Se designan evaluadores humanos reales y cuántos? | **El flujo humano no se constituye.** La comparación de cuatro flujos se reduce a tres | R05 |
| **DP-13** | ¿Existe un evaluador independiente disponible? | Sin independencia de modelo, la auditoría es sólo de método y debe declararse como limitación | R04, R05 |
| **DP-14** | ¿Se autoriza el protocolo A/B/C y el cegamiento propuesto? | No puede iniciarse la evaluación humana | R05 |

**Advertencia sobre DP-12.** Sustituir evaluadores humanos por juicio sintético **no es
una aproximación aceptable**: sería etiquetar como "humano" un flujo que no lo es. Si no
hay evaluadores, la ronda se detiene antes de la fase que los requiere y **declara la
limitación**. Una limitación declarada es un resultado; un flujo humano simulado es una
falsificación.

---

## 4. Bloque de alcance y método

| ID | Decisión | Consecuencia de no resolverla | Bloquea |
|---|---|---|---|
| **DP-15** | ¿La plataforma es un instrumento o una contribución de la tesis? (resolución de D-01) | Cambia qué se declara como aporte y cómo se defiende | Tesis |
| **DP-16** | ¿Cuál es la unidad de análisis definitiva y los supuestos institucionales? | Sin base estable, R05 no es comparable con R04 y la línea base histórica se pierde | R05 |
| **DP-17** | ¿Cuál es el margen de equivalencia Δ y la banda de indiferencia? | Sin Δ predeclarado el contraste de equivalencia es imposible; no se distingue "no hay diferencia" de "no hubo potencia" | R05 |
| **DP-18** | ¿Cuántas réplicas y qué nivel de significación se adoptan? | Con pocas réplicas, el contraste no resuelve la zona crítica de valores-p | R05 |
| **DP-19** | ¿Cómo se tratan las unidades sin docente? | Cada opción da conclusiones distintas; exige prueba de sensibilidad obligatoria | R05 |
| **DP-20** | ¿Se autoriza publicar el vector de réplicas crudas y la semilla? | Sin ellas, el auditor independiente no puede recalcular el valor-p | R04, R05 |

**Nota sobre DP-18.** El número de réplicas debe fijarse **antes** del análisis y
justificarse por el error de Monte Carlo admisible, no por costumbre. Fijarlo después de
ver el resultado invalidaría el contraste.

**Nota sobre DP-17.** El margen de equivalencia se fija por **relevancia sustantiva**,
no a partir de los datos. Es la decisión estadística más importante del diseño y no
puede tomarla quien analiza los resultados.

---

## 5. Bloque de adjudicación de contradicciones

Estas decisiones no son de diseño nuevo: son **contradicciones detectadas** entre
artefactos e informes de R04 que requieren que el investigador determine cuál es la
fuente de verdad.

| ID | Contradicción | Consecuencia de no resolverla | Bloquea |
|---|---|---|---|
| **DP-21** | El artefacto registra intersecciones **no nulas por asignatura** en el experimento B, mientras el informe publica `asignatura 0/6`. Además, la cifra 651 citada por la auditoría no corresponde al campo de asignaturas | Cualquier afirmación sobre A o B queda sin sustento | Cierre R04 |
| **DP-22** | El README y el informe publican **cifras distintas** para el componente mayor del experimento C | No puede citarse el resultado sin elegir una cifra | Cierre R04 |
| **DP-23** | Tres generaciones de cifras para hashes y archivos (203 / 238 / 259 real) | El informe no es trazable a sus artefactos | Cierre R04 |

**Nota.** DP-21 es la más delicada: existe un **conflicto real** entre lo que el
artefacto mide y lo que el informe publica. Ninguna corrección automática es admisible
hasta saber cuál es la fuente de verdad, porque corregir el número equivocado
propagaría el error.

---

## 6. Resumen de bloqueos

| Área | Decisiones | Qué queda detenido |
|---|---|---|
| Privacidad y publicación | DP-01 a DP-05 | Publicación; limpieza de historial |
| Datos e institucional | DP-06 a DP-11 | Fase de datos de R05; validación institucional |
| Evaluación humana | DP-12 a DP-14 | Flujo humano; evaluación A/B/C |
| Alcance y método | DP-15 a DP-20 | Pre-registro estadístico; cierre de ADV-R04-07 |
| Adjudicación | DP-21 a DP-23 | Cierre definitivo de R04 |

---

## 7. Qué continúa sin estas decisiones

El desarrollo técnico seguro **no se detiene**. Puede avanzar en paralelo:

- El rediseño de la guarda de privacidad y su verificación con control positivo.
- La corrección del criterio de hipótesis nula y su implementación.
- La extensión de las pruebas mutantes a los cinco roles.
- La separación de las fases de generación, verificación y sellado.
- La instalación del recálculo verificable de cifras.
- La especificación completa de R05 y sus contratos estadísticos.
- Toda la documentación de cierre y enmienda.

Lo que **no** puede avanzar: la ejecución de experimentos con personas, el uso de datos
institucionales, la publicación y cualquier operación destructiva de historial.
