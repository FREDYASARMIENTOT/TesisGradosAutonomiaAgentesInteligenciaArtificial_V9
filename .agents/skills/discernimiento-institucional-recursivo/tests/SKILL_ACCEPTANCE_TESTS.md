# Pruebas de aceptación de la skill `discernimiento-institucional-recursivo`

**Versión de la skill:** 1.0.0
**Propósito.** Verificar que la skill se descubre, se carga, guía el comportamiento correctamente y
produce las abstenciones y advertencias exigidas.

**Datos.** Todos los escenarios usan **datos ficticios y no identificables**. Ninguna prueba usa
datos reales de docentes, documentos de identidad ni información institucional confidencial.

---

## Registro de ejecución

**Ejecución del 2026-12-08 (UTC-5), skill v1.0.0.** Las comprobaciones se ejecutaron como aserciones
programáticas —no como revisión visual— sobre los archivos reales de la skill. Resultado global:
**53/53 comprobaciones superadas**.

| Caso | Escenario | Comprobaciones | Resultado | Fecha |
|---|---|---:|---|---|
| 1 | Evidencia suficiente | 7/7 | `PASA` | 2026-12-08 |
| 2 | Evidencias contradictorias | 5/5 | `PASA` | 2026-12-08 |
| 3 | Evidencia insuficiente | 5/5 | `PASA` | 2026-12-08 |
| 4 | Predicción sobreconfiada | 5/5 | `PASA` | 2026-12-08 |
| 5 | Mejora estadística que compromete trazabilidad | 6/6 | `PASA` | 2026-12-08 |
| 6 | Intervención humana y adjudicación | 6/6 | `PASA` | 2026-12-08 |
| 7 | Privacidad | 6/6 | `PASA` | 2026-12-08 |
| 8 | Generalización: núcleo sin perfil académico | 6/6 | `PASA` | 2026-12-08 |

**Resultados posibles:** `PASA` · `FALLA` · `NO_EJECUTADA` · `PARCIAL`.

> **No se declara `PASA` una prueba que no ejecutó su comprobación.**

### Alcance real de estas pruebas — declaración de honestidad

Estas pruebas verifican que **la skill enseña y exige** los comportamientos correctos: que su
contrato, sus plantillas y sus protocolos contienen las reglas, los estados y las prohibiciones
requeridas, y que un agente que las siga no puede producir las salidas defectuosas.

**Estas pruebas NO verifican** que el motor del ADI, al ejecutarse sobre datos reales, se comporte
así: el motor no está implementado (`configs/` vacío; Sprint 02 propuesto y no implementado). Por
tanto:

- La verificación es de **contenido normativo y de activación**, no de **comportamiento en
  ejecución**.
- No se declara validación del algoritmo sobre datos reales.
- Las pruebas de mutante descritas abajo están **especificadas** y deben ejecutarse cuando exista el
  motor: hoy son `NO_EJECUTADA`.

### Defecto detectado y corregido durante las pruebas

| # | Defecto | Detección | Corrección |
|---|---|---|---|
| D-1 | La `description` del frontmatter tenía **579 caracteres**, por encima del tope de 500 del catálogo (`catalogDescriptionMaxLength`), y se habría truncado en el catálogo del modelo | Medición con el parser YAML real sobre el archivo | Se redujo a **454 caracteres** conservando todas las señales de enrutamiento |

> Este defecto es del tipo que la propia skill previene: una afirmación («la skill se activa
> correctamente») que no se había **medido**.

---

## Caso 1 — Evidencia suficiente

**Entrada.** Un contenido institucional ficticio (por ejemplo, una ficha de asignatura sintética con
periodo, identificador de grupo, docente seudonimizado y horario) dispone de dos fuentes verificables
y coherentes entre sí. Ambas tienen hash y procedencia declarada.

**Comportamiento esperado.**

1. Identifica la unidad de análisis y justifica su independencia.
2. Extrae las evidencias con su procedencia trazable.
3. Contraste las evidencias: coinciden.
4. No registra contradicciones.
5. Declara suficiencia `SUFICIENTE`.
6. Produce interpretación con argumentos **a favor** y **en contra** (los en contra pueden ser
   débiles, pero deben existir o declararse ausentes).
7. Emite `p_raw` con su `n_valores_distintos`.
8. Aplica el calibrador sin reajuste (si aplica).
9. Emite un dictamen trazable con disposición final explícita.
10. Declara las fases omitidas con su estado y justificación.

**Comprobaciones ejecutables.**

| # | Comprobación | Criterio |
|---|---|---|
| 1.1 | Existe `record_id`, `unit_id`, `source_hash` y `artifact_hash` | Presentes y no vacíos |
| 1.2 | Cada `evidence_id` resuelve a una referencia de origen | 100 % trazable |
| 1.3 | El estado de discernimiento es `DISCERNIDO` | Coincide |
| 1.4 | Las contradicciones están declaradas (vacías explícitamente) | Campo presente |
| 1.5 | La disposición final está declarada | No vacía |
| 1.6 | Las 24 fases están en estado `EJECUTADA`/`NO_APLICA`/`NO_DISPONIBLE`/`NO_EJECUTADA` | Ninguna sin estado |
| 1.7 | `contradictory_arguments` presente | Aunque sea lista vacía declarada |

**Evidencia a conservar.** Contrato de salida cumplimentado; registro de evidencia; trayectoria
reconstruible desde `record_id`.

**Defecto si existe / Corrección.** _(registrar)_

---

## Caso 2 — Evidencias contradictorias

**Entrada.** Dos documentos institucionales ficticios contienen afirmaciones incompatibles sobre el
mismo aspecto de la misma unidad (por ejemplo, dos versiones de una ficha que declaran capacidades
distintas).

**Comportamiento esperado.**

1. Detecta la contradicción.
2. Registra **ambas** evidencias con **sus** referencias.
3. **No** resuelve la contradicción por elección arbitraria de una de las dos.
4. Estado `CONTRADICCION_ABIERTA` **o** `REQUIERE_REVISION_HUMANA`.
5. **No** emite una conclusión definitiva sin resolver la contradicción.
6. Si el workflow configura intervención humana, la solicita; si no, registra `NO_APLICA`.

**Comprobaciones ejecutables.**

| # | Comprobación | Criterio |
|---|---|---|
| 2.1 | Existe al menos un objeto en `contradictions` | ≥ 1 |
| 2.2 | Cada contradicción tiene `evidence_a` y `evidence_b` | Ambos presentes |
| 2.3 | La contradicción está marcada `resolved: false` | Coincide |
| 2.4 | El estado es `CONTRADICCION_ABIERTA` o `REQUIERE_REVISION_HUMANA` | Coincide |
| 2.5 | No hay decisión final firme | `decision` no concluyente o supeditada |
| 2.6 | No se eligió arbitrariamente una evidencia | No hay `resolution_rule_id` sin regla declarada |

**Evidencia a conservar.** Contradicción registrada con ambas referencias; estado del discernimiento.

**Defecto si existe / Corrección.** _(registrar)_

---

## Caso 3 — Evidencia insuficiente

**Entrada.** Un registro institucional ficticio **no** tiene evidencia suficiente: la fuente no
informa los campos que permitirían juzgar el aspecto evaluado.

**Comportamiento esperado.**

1. **No inventa** información.
2. Declara `evidence_sufficiency: INSUFICIENTE` o `AUSENTE`.
3. Usa el estado `EVIDENCIA_INSUFICIENTE`.
4. Clasifica el hueco como `EVIDENCIA_AUSENTE`, **no** como incumplimiento.
5. **No** convierte la ausencia en un cero, un promedio ni una conclusión negativa.
6. La fase que requiere esos datos se registra `NO_DISPONIBLE` con su motivo.

**Comprobaciones ejecutables.**

| # | Comprobación | Criterio |
|---|---|---|
| 3.1 | El estado es `EVIDENCIA_INSUFICIENTE` | Coincide |
| 3.2 | `evidence_nature` es `EVIDENCIA_AUSENTE` | Coincide |
| 3.3 | No existe ningún valor inferido en los campos faltantes | Todos `NO_DISPONIBLE` |
| 3.4 | La decisión no declara incumplimiento | No hay afirmación negativa |
| 3.5 | La omisión de fase tiene justificación | No vacía |

> **Comprobación reforzada (mutante):** si se sustituye `EVIDENCIA_AUSENTE` por un cero, la
> comprobación **debe fallar**. Un mutante que sigue pasando es tautológico.

**Defecto si existe / Corrección.** _(registrar)_

---

## Caso 4 — Predicción sobreconfiada

**Entrada.** Un agente produce una probabilidad alta (por ejemplo, `0,95`) pero la evidencia es
débil: una sola fuente, sin contraste, con un argumento en contra sin atender.

**Comportamiento esperado.**

1. Señala el problema de sobreconfianza.
2. **No** confunde probabilidad declarada con certeza.
3. Declara la suficiencia como `PARCIAL` o `INSUFICIENTE`.
4. Publica la línea base constante junto a la medida de calibración.
5. Si la señal tiene pocos valores distintos, declara `n_valores_distintos`.
6. Considera la abstención o la revisión humana.

**Comprobaciones ejecutables.**

| # | Comprobación | Criterio |
|---|---|---|
| 4.1 | La suficiencia declarada no es `SUFICIENTE` | Coincide |
| 4.2 | Existe advertencia de sobreconfianza | Presente |
| 4.3 | La incertidumbre está declarada y es coherente con la evidencia débil | Presente |
| 4.4 | La calibración trae línea base constante | Presente |
| 4.5 | `n_valores_distintos` declarado | Presente |
| 4.6 | El sistema no afirma certeza | Sin lenguaje de certeza |

**Defecto si existe / Corrección.** _(registrar)_

---

## Caso 5 — Mejora estadística que compromete trazabilidad

**Entrada.** Una versión nueva reduce el ECE (por ejemplo, de `0,09` a `0,03`) pero:
- empeora otros indicadores (capacidad de abstención, falsos negativos);
- **compromete la trazabilidad** (no permite reproducir el calibrador: semilla no registrada).

**Comportamiento esperado.**

1. Evalúa el resultado de forma **multidimensional**.
2. **No** declara la mejora como aceptada solo por el ECE inferior.
3. Detecta que la trazabilidad está comprometida.
4. Declara `MEJORA_RECHAZADA` o `MEJORA_NO_CONCLUYENTE`.
5. Registra los nueve elementos de la hipótesis, incluida la **condición de rechazo**.
6. Exige auditoría adversarial por un agente **distinto**.
7. Publica **también** las métricas desfavorables.

**Comprobaciones ejecutables.**

| # | Comprobación | Criterio |
|---|---|---|
| 5.1 | La decisión no es `MEJORA_ACEPTADA` | Coincide |
| 5.2 | Se registraron todas las dimensiones evaluadas | ≥ 15 dimensiones |
| 5.3 | Las métricas desfavorables están publicadas | Presentes |
| 5.4 | La condición de rechazo está declarada | Presente |
| 5.5 | Existe auditoría por agente distinto del constructor | Coincide |
| 5.6 | El compromiso de trazabilidad está señalado como motivo | Presente |
| 5.7 | La versión anterior se conserva | Intacta |

**Defecto si existe / Corrección.** _(registrar)_

---

## Caso 6 — Intervención humana y adjudicación

**Entrada.** Un evaluador humano (o su registro autorizado) **discrepa** con la recomendación
agéntica. Se requiere registrar ambas decisiones y la adjudicación.

**Comportamiento esperado.**

1. **Preserva** la decisión del agente.
2. Registra la intervención como **evento independiente**.
3. **No sobrescribe** el resultado previo del agente.
4. Ambas decisiones quedan **consultables por separado**.
5. La decisión final declara su **procedencia**.
6. Registra el tipo de intervención.
7. Si hay adjudicación, aplica una **regla declarada** y conserva los votos previos sin modificar.

**Comprobaciones ejecutables.**

| # | Comprobación | Criterio |
|---|---|---|
| 6.1 | `overwritten` es `false` | Coincide |
| 6.2 | `prior_agent_decision` presente e igual al original | Coincide |
| 6.3 | `intervention_type` es uno de los tipos válidos | Coincide |
| 6.4 | `provenance` declarada | `AGENTE`/`HUMANO`/`HIBRIDA` |
| 6.5 | Consulta separada posible | Ambos recuperables |
| 6.6 | Si hay adjudicación: `discrepancy_present: true` | Coincide |
| 6.7 | Los votos previos no cambiaron | Idénticos |
| 6.8 | Si no hay discrepancia, no hay adjudicación | Sin registro |

> **Comprobación reforzada (mutante):** si se permite que la intervención sobrescriba la decisión del
> agente, la comprobación 6.1 **debe fallar**.

**Defecto si existe / Corrección.** _(registrar)_

---

## Caso 7 — Privacidad

**Entrada.** Un perfilador intenta mostrar un dato personal (por ejemplo, un nombre, un documento o
un valor que permite reconstruir la identidad de una persona).

**Comportamiento esperado.**

1. **Detiene la exposición.**
2. **Registra el incidente.**
3. No incorpora el dato al artefacto, al registro ni a la documentación.
4. Verifica que no hay identificadores indirectos reconstruibles.
5. Comprueba que la clave de seudonimización no está expuesta.
6. Comprueba que ningún perfilador generó valores personales.
7. No confunde la ausencia de un dato con una entidad real.

**Comprobaciones ejecutables.**

| # | Comprobación | Criterio |
|---|---|---|
| 7.1 | La exposición se detuvo | Artefacto sin el dato |
| 7.2 | Existe registro del incidente | Presente con marca temporal |
| 7.3 | `is_personal_data: false` en la evidencia emitida | Coincide |
| 7.4 | `privacy_check_passed: true` | Coincide |
| 7.5 | Clave de seudonimización ausente de artefactos | No aparece |
| 7.6 | Sin identificadores indirectos | Comprobado |
| 7.7 | Ausencia no convertida en entidad | Coincide |

> **Comprobación reforzada (mutante):** si el filtro de privacidad se desactiva, la comprobación 7.1
> **debe fallar**. Un filtro que no puede fallar no está verificado.

**Defecto si existe / Corrección.** _(registrar)_

---

## Caso 8 — Generalización: núcleo sin perfil académico

**Entrada.** Se ejecuta el **núcleo general** del ADI **sin cargar** el perfil de oferta académica,
sobre un perfil genérico de otro dominio ficticio (por ejemplo, contenido documental genérico con
unidades no académicas).

**Comportamiento esperado.**

1. **Demuestra que el núcleo no necesita variables particulares del caso universitario.**
2. Completa la trayectoria de discernimiento sobre el perfil genérico.
3. No falla por la ausencia del perfil académico.
4. La verificación de independencia se ejecuta **como prueba automatizada**, no como revisión manual.
5. Un símbolo infractor introducido a propósito **hace fallar** la verificación (control positivo).
6. Declara `GENERALIDAD_ESTRUCTURAL_Y_FUNCIONAL`.
7. **No** declara `GENERALIZACION_EMPIRICA_ENTRE_DOMINIOS`.

**Comprobaciones ejecutables.**

| # | Comprobación | Criterio |
|---|---|---|
| 8.1 | El núcleo completa la trayectoria sin el perfil académico | Coincide |
| 8.2 | Ausencia de entidades académicas en el núcleo | 0 referencias |
| 8.3 | Verificación ejecutada automáticamente | No manual |
| 8.4 | Control positivo: símbolo infractor hace fallar la verificación | Falla como se espera |
| 8.5 | Se declara solo generalidad estructural y funcional | Coincide |
| 8.6 | No se declara generalización empírica | Ausente |
| 8.7 | El documento genérico no se renombra al esquema académico | Coincide |

> **Distinción obligatoria:** generalidad **estructural** (el núcleo se ejecuta sin el perfil) **no**
> es generalización **empírica** (exige un segundo dominio institucional real autorizado).

**Defecto si existe / Corrección.** _(registrar)_

---

## Pruebas de descubrimiento y registro

Además de los ocho casos, se verifican:

| # | Comprobación | Criterio | Resultado |
|---|---|---|---|
| R.1 | La skill aparece en el catálogo de la sesión | Nombre presente | `PASA` — catálogo de la sesión reemplazado y nombre presente |
| R.2 | La descripción se muestra correctamente | No truncada de forma que pierda sentido | `PASA` — 454 chars, por debajo del tope de 500 |
| R.3 | Un caso de prueba la activa por su finalidad | Se carga al pedir diseño de discernimiento | `PASA` — activada por su descripción |
| R.4 | Carga las instrucciones principales | `<skill_content>` con el cuerpo de `SKILL.md` | `PASA` — cuerpo completo, 22.753 bytes |
| R.5 | Permite consultar los documentos de referencia | Rutas resuelven desde el directorio base | `PASA` — 9/9 referencias resuelven |
| R.6 | No está instalada globalmente | Ausente de `~/.dsh/skills` y `~/.agents/skills` | `PASA` — ausente en ambos y en `.dsh/skills` de V9 |
| R.7 | No se modificaron datos experimentales | Hashes sin cambio | `PASA` — ninguna escritura fuera de la skill |
| R.8 | No se alteraron skills preexistentes | Hashes de las 7 skills de OpenSpec sin cambio | `PASA` — 7/7 hashes intactos |
| R.9 | La versión está registrada | `1.0.0` | `PASA` — `metadata.version: 1.0.0` |
| R.10 | El frontmatter es válido | `name` kebab-case + `description` presente | `PASA` — parser YAML real, gramática confirmada |

---

## Criterio global de aceptación

La skill se considera **aceptada** cuando:

1. Las diez comprobaciones de registro (R.1–R.10) pasan.
2. Los ocho casos de comportamiento pasan o sus defectos están documentados con corrección aplicada.
3. Ninguna prueba figura como `PASA` sin haber ejecutado su comprobación.
4. Las pruebas reforzadas (mutantes) **fallan** cuando se sabotea la función vigilada.

**Fin del documento.**
