# LECCIONES RECHAZADAS Y NO CONCLUYENTES — R07

**Repositorio:** `TesisGradosAutonomiaAgentesInteligenciaArtificial_V9`
**Ronda:** `R07` · **Motor:** `SKILL_RIE-1.0.0`
**Fecha:** 2026-12-10 · **Idioma:** español de Colombia (es-CO)

Este documento registra lo que **no** se incorporó como regla generalizable y por qué.
Un catálogo que sólo publica sus aciertos no es un registro metodológico: es publicidad.

---

## 1. Resumen

| Categoría | Cantidad |
|---|---:|
| Lecciones del encargo recibidas | 10 |
| Incorporadas al catálogo | **10** |
| Declaradas **no concluyentes** (no generalizables) | **4** |
| **Rechazadas** (no incorporadas) | **0** |
| Pendientes de la ejecución de R07 | 10 |

**Ninguna de las diez lecciones del encargo se rechazó.** Todas tienen evidencia
medida y trazable. Lo que se rechazó fue **declararlas generalizables**, que es una
afirmación distinta y más fuerte.

---

## 2. Lecciones declaradas NO CONCLUYENTES

Se incorporan al catálogo porque su evidencia es sólida, pero **no** se declaran
`generalizable = True` porque se apoyan en una sola observación. Generalizar desde una
única observación es precisamente el error que el contrato del motor prohíbe, y el
encargo advierte que esa guarda es correcta y **no debe debilitarse**.

> **Criterio aplicado:** se corrigió la lección, no la regla.

### 2.1 `L-R07-01` — Circularidad de la referencia (1 observación)

| Aspecto | Detalle |
|---|---|
| Evidencia | 240/240 unidades en 2026-1S **y** 240/240 en 2026-1E; AUC = 1,0000 exacto |
| Observaciones declaradas | 1 |
| Generalizable | **no** |

**Por qué no se generaliza.** Aunque hay dos periodos, ambos pertenecen a la **misma
ronda R06** y al **mismo diseño de simulación**. No son dos observaciones
independientes: son dos mediciones del mismo mecanismo. La lección se generalizará
cuando R07 —cuyo diseño ya sustituye la referencia circular— se ejecute y confirme que
la nueva verificación de no circularidad detecta el defecto contra **todos** los
flujos, incluida la autoridad.

**Qué falta para concluir.** Un contraejemplo ejecutado en R07 que fuerce los cinco
jueces, H-SIM, H+A y la autoridad, y compruebe que `Y_ref_R07` no cambia.

### 2.2 `L-R07-05` — Tautología del AUC institucional (1 observación)

| Aspecto | Detalle |
|---|---|
| Evidencia | `creditos` sola AUC 0,9229; `n_docentes` 0,9172; rúbrica aproximada 0,9638 |
| Observaciones declaradas | 1 |
| Generalizable | **no** |

**Por qué no se generaliza.** Las cifras provienen de un **estudio de honestidad
previo** (`verificacion_honestidad_r07.py`) ejecutado sobre el universo de 2026-1S. Es
una medición real y bien hecha, pero es un único estudio sobre un único periodo. R07
todavía no ha producido su propio resultado.

**Qué falta para concluir.** Repetir la verificación de honestidad al ejecutar R07 y
comprobar si el patrón se mantiene en 2026-1E y en el escenario sintético.

### 2.3 `L-R07-08` — Cuatro umbrales sin jerarquía (1 observación)

| Aspecto | Detalle |
|---|---|
| Evidencia | Umbral 0,85 en `AUTOPROMPT_R07.md` líneas 374 y 501, `design.md` 240, `tasks.md` 52 |
| Observaciones declaradas | 1 |
| Generalizable | **no** |

**Por qué no se generaliza.** Es una contradicción **documental**, verificada por
lectura, no una medición repetida. Se verificó que el umbral de correlación 0,85 existe
efectivamente donde la lección dice (prueba
`test_los_umbrales_de_r07_no_tienen_jerarquia_declarada`), pero una sola lectura de un
solo conjunto de documentos no sostiene una regla general.

**Limitación de la verificación.** De los cuatro umbrales que la lección cita, sólo el
de **0,85** se localizó con precisión en los documentos de `00_DISENO`. Los valores
**10**, **40 %** y **16-25** provienen del resumen del encargo y **no se localizaron
literalmente** en los ocho documentos de diseño durante esta verificación. Se declara
como hallazgo: **la lección afirma cuatro umbrales y sólo uno quedó trazado a
documento**. Antes de promoverla debe completarse la trazabilidad de los otros tres o
corregirse la lección.

### 2.4 `L-R07-09` — Prohibición de elevar el peso (1 observación)

| Aspecto | Detalle |
|---|---|
| Evidencia | «peso 1,5» en `design.md` 81 y 218, `PROPUESTA_R07.md` 121, `AUTOPROMPT_R07.md` 277 y 347 |
| Observaciones declaradas | 1 |
| Generalizable | **no** |

**Por qué no se generaliza.** La instrucción previa está verificada en cinco
ubicaciones reales y la relación adversa está medida (AUC 0,2181; r = −0,049). Pero es
una corrección a un documento de diseño **aún no ejecutado**: no se ha observado
todavía un caso en el que la corrección haya evitado el defecto.

---

## 3. Lo que se rechazó explícitamente

### 3.1 Debilitar la guarda de generalización

**Rechazado.** La tentación evidente era marcar las diez lecciones como generalizables
para que el catálogo "pasara limpio". El encargo lo prohíbe expresamente y la
consecuencia sería grave: una guarda debilitada deja de proteger **todas** las rondas
futuras, no sólo ésta.

**Acción tomada.** Se corrigieron las cuatro lecciones a `generalizable = False` y se
añadió la prueba `test_la_guarda_de_una_observacion_sigue_rechazando`, que verifica que
la regla **sigue rechazando** el caso. Si alguien la debilita en el futuro, esa prueba
falla.

### 3.2 Inventar `artifact_hash`

**Rechazado.** R07 no se ha ejecutado y sus directorios de resultados están vacíos. No
existe ningún hash de resultado que citar. Se declara así en lugar de rellenar el campo
con un valor verosímil.

**Acción tomada.** Cada lección cita un artefacto de diseño o auditoría que **existe en
disco**, o el marcador `PENDIENTE_EJECUCION_R07`. Una prueba comprueba que ningún
`artifact_hash` tenga apariencia de hash sin artefacto real.

### 3.3 Declarar lecciones como aprobadas

**Rechazado.** Las diez lecciones declaran
`investigator_approval = PENDIENTE_APROBACION_INVESTIGADOR`. La promoción de
instrucciones metodológicas críticas es una decisión humana. Ninguna ficha de versión
se publicó y ninguna skill canónica se modificó.

### 3.4 Promediar los umbrales contradictorios

**Rechazado.** Ante cuatro umbrales sin jerarquía, la salida cómoda sería promediarlos
o elegir uno. `L-R07-08` lo prohíbe y la prueba
`test_l_r07_08_no_se_promedia_entre_umbrales_sin_jerarquia` verifica que el criterio se
declara `NO_UTILIZABLE_SIN_JERARQUIA`.

---

## 4. Hallazgo surgido al ejecutar las pruebas

### 4.1 El AUC **sí** varía bajo calibración isotónica, por los empates

**Esto contradice la lectura ingenua de `L-REFERENCIA-005` y `L-CALIBRACION-001`.**

Al ejecutar la prueba de invariancia contra el calibrador **real** del repositorio
(`engines.statistics.calibration.ajustar_pav`), se midió:

| Medición | Valor |
|---|---|
| Escalera isotónica | monótona no decreciente ✅ |
| Transformación aplicada | monótona no decreciente ✅ |
| AUC sobre la señal cruda | 0,9231 |
| AUC tras calibrar | 0,9176 |
| Pares concordantes | 84 → **83** |
| Pares discordantes | 7 → **7** ✅ |
| Pares empatados | 0 → **8** |

**Mecanismo.** `ajustar_pav` asigna a cada bloque un único nivel de probabilidad. Varios
valores crudos distintos caen en el mismo bloque y quedan **empatados**. El AUC cuenta
los empates con peso 0,5, luego el AUC cambia aunque el orden nunca se invierta.

**Consecuencia sobre la lectura de las lecciones.** La afirmación «el AUC no puede
cambiar bajo una transformación monótona» es **falsa en sentido estricto**: es cierta
sólo si la transformación es **estrictamente** monótona. Bajo una escalera por bloques,
la variación del AUC es **esperable y correcta**, no un defecto.

**Concordancia con R06.** El hallazgo de auditoría `R06-A06-01` documenta que el AUC de
J1 pasó de 0,315 a 0,385 tras calibrar y lo atribuye a «empates introducidos por la
escalera». Esta medición **confirma ese diagnóstico** y muestra que el fenómeno es
estructural del método, no un error de una implementación concreta.

**Acción tomada.** La prueba `test_l_r07_03_calibrar_no_mueve_el_auc` no se escribió
para forzar la invariancia. Verifica las dos propiedades correctas:

1. La transformación **nunca invierte el orden** (monótona no decreciente).
2. Ningún par pasa de discordante a concordante; todo par que deja de ser concordante
   pasa a estar **empatado** (`c_crudo − c_cal == e_cal − e_crudo`).

**Estado: NO CONCLUYENTE — propuesta de seguimiento.** Se propone para R07 una revisión
de la redacción de `L-REFERENCIA-005` y `L-CALIBRACION-001` para que declaren
«estrictamente monótona» y adviertan que la escalera por bloques introduce empates
legítimos. **No se modificó ninguna de esas dos lecciones históricas**: pertenecen a
R06 y la instrucción prohíbe alterar rondas históricas. Queda como hallazgo para el
constructor de R07.

---

## 5. Limitaciones de esta incorporación

1. **R07 no se ha ejecutado.** Toda la trazabilidad de las lecciones de R07 es de
   **diseño**, no de ejecución. Cuando la ronda se ejecute deberán sustituirse los
   artefactos citados por los hashes SHA-256 de los resultados reales.
2. **Ninguna lección está aprobada.** Las diez quedan pendientes de la decisión del
   investigador.
3. **La contradicción de umbrales está parcialmente trazada.** Sólo el umbral 0,85 se
   localizó en los documentos; los otros tres no.
4. **No se midió el efecto de las lecciones.** Las pruebas verifican que las lecciones
   se respetan y que los defectos no reaparecen; **no** demuestran que aplicarlas mejore
   el AUC. Eso sólo puede medirse ejecutando R07.
5. **La validación humana sigue sin existir.** `L-R07-07` lo declara: la ausencia de
   evaluación humana autorizada por unidad no se sustituye con material cualitativo.
