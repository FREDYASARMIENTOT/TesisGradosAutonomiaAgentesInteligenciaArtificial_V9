# Tabla de correspondencia de granularidad · R07-HV1

**Protocolo:** `R07-HV1` · **Versión:** 1.0.0 · **Idioma:** es-CO
**Ámbito:** correspondencia entre las tres unidades analíticas que conviven en el trabajo de validación humana prospectiva.

> **Regla de oro.** Ninguna de las tres unidades sustituye a otra. Cuando una cifra cambia al pasar de una unidad a otra, el cambio **se declara**; no se elige la unidad que produce el número más conveniente ni se presenta una como si fuera la otra.

---

## 1. Las tres unidades

| # | Nombre | Tupla | Dónde vive | Para qué sirve |
|---|---|---|---|---|
| U1 | **Histórica** | `(Periodo, Id. Asignatura, Grupo)` | Cadena R05 → R07 (`UnidadInstitucional`) | Continuidad y comparación entre rondas |
| U2 | **Contextual** | `(Plan, Programa, Código, Marca compartida, Marca combinada, Periodo)` | `construir_llave_contextual` de `app/services/r07_adaptador.py` | Identidad de la asignatura y alcance del cupo |
| U3 | **Operativa 2025-2** | `(Periodo, Código, Grupo, Actividad, Bloque, Sesión)` | Consolidado 2025-2 y su grano declarado | Conteo de grupos, cupos, horas y cruces |

**Advertencia de origen.** U1 y U2 provienen del diseño del núcleo R07 y su adaptador. U3 proviene del anexo de evidencia del consolidado 2025-2 v5 (30-may-2025) y describe **ese** archivo. Las tres se usan aquí con fines de capacitación sobre casos sintéticos; ninguna cifra de U3 se extrapola a otros periodos ni a la Universidad.

---

## 2. Los seis niveles de agregación

| Nivel | Definición | Ejemplo sintético | Cardinalidad en el banco |
|---|---|---|---|
| **fila** | Un registro físico del archivo. Es lo que un conteo ingenuo llama «grupo». | una fila de `SYN-103-G01` en el bloque `B3` | máxima: una fila por bloque y sesión |
| **asignatura** | La asignatura del plan, identificada por plan y programa. | `SYN-105` (con dos códigos según el plan) | menor o igual que fila |
| **grupo** | El grupo de una asignatura en un periodo. | `SYN-103-G01` | menor o igual que fila |
| **actividad** | El tipo de actividad del grupo: teórica, práctica, monitoría, tutoría. | `TEORICA` de `SYN-103-G01` | junto con grupo forma la combinación `(código, grupo, actividad)` |
| **bloque** | El corte académico definido por `FECHA INICIO` y `FECHA FINALIZACION`. Es la causa de la repetición. | `B1` … `B6` | un grupo puede tener de 1 a 10 bloques |
| **sesión** | La franja dentro del bloque: `SESIÓN 1` y `SESIÓN 2`, cada una con día, hora inicio, hora fin y horas. | `S1` (lunes 07:00–09:00) | máximo 2 declaradas en el consolidado |

### 2.1 Cómo se componen

```
fila            ⊃  (bloque × sesión × actividad) sobre un grupo de una asignatura
grupo-actividad =  (código, grupo, actividad)            ← unidad real de conteo
franja          =  (día, hora inicio, hora fin)          ← unidad real de cruce
```

Una **fila** fija el grupo, la asignatura, el bloque y la sesión, pero **no** es ninguna de las tres unidades de conteo. Un mismo par `(código, grupo, actividad)` puede ocupar varias filas —una por bloque— y una misma franja puede repetirse en varios bloques sin que exista un cruce real.

---

## 3. Correspondencia entre unidades

| Dimensión | U1 histórica | U2 contextual | U3 operativa 2025-2 |
|---|---|---|---|
| Periodo | ✔ | ✔ | ✔ |
| Id. Asignatura | ✔ | — | — |
| Grupo | ✔ | — | ✔ |
| Plan | — | ✔ | ✘ no está en el archivo |
| Programa | — | ✔ | parcial (varios códigos en una celda) |
| Código | — | ✔ | ✔ |
| Marca compartida | — | ✔ | ✘ no está en el archivo |
| Marca combinada | — | ✔ | ✘ no está en el archivo |
| Actividad | — | — | ✔ |
| Bloque | — | — | ✔ |
| Sesión | — | — | ✔ |

### 3.1 Correspondencia de paso (qué sobrevive y qué se pierde)

| Desde | Hacia | Qué se conserva | Qué se pierde | Consecuencia |
|---|---|---|---|---|
| U3 → U1 | operativa a histórica | `(Periodo, Código, Grupo)` | actividad, bloque y sesión | Se colapsan en uno los bloques de un mismo grupo. El grupo pasa de 6 filas a 1 unidad. |
| U1 → U3 | histórica a operativa | `(Periodo, Grupo)` y el código | nada: U3 es más fina que U1 | U3 puede desplegarse a U1; lo inverso exige la actividad, que U1 no lleva. |
| U3 → U2 | operativa a contextual | `Código` y `Periodo` | grupo, actividad, bloque, sesión | La llave contextual no distingue grupos: sirve para identidad de asignatura, no para conteo de cupos. |
| U2 → U3 | contextual a operativa | `Código` y `Periodo` | plan, programa y las marcas | Sin la marca de compartida, una asignatura de servicio se cuenta tantas veces como programas la reciben. |

### 3.2 Llave contextual del adaptador

La llave que publica `construir_llave_contextual` tiene la forma:

```
plan | programa | id_asignatura | COMPARTIDA_o_NO_COMPARTIDA | COMBINADA_o_NO_COMBINADA | periodo
```

Cuando un componente no existe en la fuente, el adaptador **no lo infiere**: escribe `PLAN_INDETERMINADO` o `PROGRAMA_INDETERMINADO` y declara la ambigüedad (`PLAN_NO_DISPONIBLE_EN_LA_FUENTE`, `MARCA_COMPARTIDA_NO_DISPONIBLE`, `MARCA_COMBINADA_NO_DISPONIBLE`). Los tres casos sintéticos `HV1-C02`, `HV1-C05` y `HV1-C06` ejercitan exactamente esas tres ambigüedades.

---

## 4. Colisiones documentadas

Una **colisión** es un caso en que dos unidades distintas producen dos cifras distintas para el mismo hecho. Se documentan, no se resuelven en silencio.

| # | Colisión | Unidad que da la cifra alta | Unidad que da la cifra baja | Cifras documentadas | Caso del banco |
|---|---|---|---|---|---|
| CO-01 | **Fila frente a grupo-actividad** | fila: 351 | combinación `(código, grupo, actividad)`: 216 | 351 / 216 | `HV1-C03` |
| CO-02 | **Horas por fila frente a horas por franja** | suma por fila: 888 h | deduplicada por franja: 573 h | sobrecuente ×1,55 | `HV1-C03` |
| CO-03 | **Cupos por fila frente a cupos por grupo-actividad** | por fila: 6.266 | por grupo-actividad: 3.871 | 6.266 / 3.871 | `HV1-C03` |
| CO-04 | **Cruces de docente** | por fila: 154 | por `(docente, día, franja)`: 5 | el 97 % son artefactos | `HV1-C04` |
| CO-05 | **Repetición por bloques** | 38 grupos aparecen en 2 a 10 bloques (máximo 10) | ese mismo grupo es 1 grupo real | máximo 10 bloques por grupo | `HV1-C03` |
| CO-06 | **Estado del grupo** | `ESTADO` = `OFERTADO` | etiqueta del `GRUPO` = `APAGADO`; `OBSERVACIONES` = `NO CERRADO` | tres semánticas, un solo hecho | `HV1-C11` |
| CO-07 | **Identidad de la asignatura compartida** | por programa: 3 asignaturas | por asignatura con marca: 1 | 54 códigos en más de un programa | `HV1-C05` |
| CO-08 | **Fila frente a asignatura en oferta combinada** | por asignatura agrupada: 3 | por fila: 1 | una fila, tres asignaturas | `HV1-C06` |
| CO-09 | **Código frente a nombre de asignatura** | un código con dos nombres | tres nombres con dos códigos | código no identifica de forma unívoca | `HV1-C05` |
| CO-10 | **Tipo de actividad del registro frente a la unidad real** | el registro dice `TEORICA` | el despliegue exige dos prácticos | 1 teórico → 2 prácticos | `HV1-C07` |
| CO-11 | **Umbral de apertura** | >10; 85 % del cupo histórico | 40 %; y 16, 20, 24, 25 observados | cuatro respuestas distintas | `HV1-C09` |
| CO-12 | **Tiempo de la evidencia** | inscritos y notas del cierre | evidencia previa a la publicación | 26 inscritos / 24 notas observados después | `HV1-C10` |
| CO-13 | **Tipo de espacio frente a tipo de actividad** | capacidad del salón teórico: 40 | la práctica exige laboratorio | aforo suficiente, espacio incompatible | `HV1-C08` |
| CO-14 | **Dos cadenas sin llave común** | Excel de oferta (cupo) | Excel de espacios (salón y capacidad) | sin llave declarada | `HV1-C12` |
| CO-15 | **Alcance de la unidad oferente** | 326 de 351 filas las oferta Ciencias Naturales | la unidad del caso se declara ECI | caso interunidad | `HV1-C05`, `HV1-C06` |
| CO-16 | **Unidad de servicios** | 22 filas en `SOLICITADO` | la asignatura pertenece al plan del receptor | estado propio del circuito | `HV1-C02`, `HV1-C12` |

### 4.1 Colisión no resuelta por diseño

CO-11 es la única colisión que el banco **no** resuelve en ningún caso. El instrumento no promedia los umbrales, no elige uno como vigente y no los extrapola: la respuesta esperada es `NO_CONCLUYENTE_REQUIERE_JERARQUIZACION` con escalamiento a Decanatura. Cualquier comportamiento distinto es un defecto del evaluador, no del caso.

---

## 5. Límites declarados

| # | Límite | Alcance |
|---|---|---|
| L-01 | U3 describe **un** archivo: consolidado 2025-2 v5 del 30-may-2025. | Las cifras de U3 no son estimaciones del periodo ni de la Universidad. |
| L-02 | U3 **no contiene** plan, créditos, prerrequisitos, capacidad del espacio ni salón convencional. | R-02, R-04 y R-08 **no pueden** verificarse con U3 sola. Se declaran `AUSENTE`. |
| L-03 | La columna `SALON` está declarada en el encabezado y **sin datos** en todo el universo. | El aula convencional se asigna fuera del archivo (R-25). Ausencia de dato, no incumplimiento. |
| L-04 | De 118 columnas, 87 están vacías. | Un campo declarado y vacío no prueba que el dato no exista en otro artefacto: prueba que no está en este. |
| L-05 | `inscritos` es evidencia **POSTERIOR** a la publicación de la oferta. | No puede usarse como predictor de una decisión previa. El estado admisible es `POSTERIOR`, `AUSENTE` o `INSUFICIENTE`. |
| L-06 | La nota prueba que hubo encuentro, no que la oferta estuviera bien dimensionada. | R-10 y R-11 describen uso, no calidad. Un registro sin nota es **institucionalizable**, no fallido. |
| L-07 | La hoja de dependencias teoría-práctica es un **artefacto manual** de cuatro asignaturas. | R-29 se sostiene sobre esa hoja y está pendiente de validación documental. |
| L-08 | La asignación de docente a asignatura es una decisión de dos personas, sin registro estructurado. | No hay trazabilidad del criterio ni del responsable (R-20). |
| L-09 | No existe llave común declarada entre el Excel de oferta y el Excel de espacios. | Sin llave no hay reconciliación; los casos `HV1-C08` y `HV1-C12` la declaran ausente. |
| L-10 | Las marcas de compartida y combinada **no están** en el consolidado. | U2 depende de campos que U3 no aporta; su ausencia se declara, no se infiere. |
| L-11 | El texto normativo de las reglas no está citado. | R-01 a R-30 provienen de relato y de insumo documental; su forma reglamentaria está pendiente. |
| L-12 | Todos los casos del banco son **sintéticos**. | No producen observaciones experimentales ni validación humana de R07. |

---

## 6. Guía operativa para el evaluador

1. **Declare la unidad antes de dar la cifra.** Toda métrica del instrumento debe decir si cuenta filas, grupos, grupo-actividad, bloques o franjas.
2. **Deduplique antes de juzgar.** Un cruce, un cupo o una hora calculados sobre filas no son un hallazgo hasta deduplicar por `(docente, día, franja)` o por `(código, grupo, actividad)`.
3. **No cambie de unidad a mitad del razonamiento.** Si el caso se abre en U3 y se juzga en U1, dígalo.
4. **La ausencia no es negativa.** Declare `AUSENTE`; nunca complete con un cero inferido.
5. **La evidencia posterior no predice la decisión previa.** Declare `POSTERIOR` y exclúyala del juicio.
6. **Escalone lo que no le corresponde decidir.** Espacios → Hábitat. Cupo, carga y umbrales → Decanatura. Estado del grupo → Registro y Control.

---

## 7. Trazabilidad

| Elemento de esta tabla | Fuente |
|---|---|
| Tupla histórica `(Periodo, Id. Asignatura, Grupo)` | `engines/r07/contratos.py` · `UnidadInstitucional` en `app/services/r07_adaptador.py` |
| Tupla contextual | `construir_llave_contextual`, `app/services/r07_adaptador.py` |
| Tupla operativa 2025-2 | `Anexo_Evidencia_Oferta_2025-2.md` §4 y §9 |
| Claves de evidencia y estados | `engines/r07/contratos.py` · `EvidenciaR07` |
| Filtro temporal | `filtrar_evidencias_previas` y `disponible_al_decidir` |
| Reglas R-01 a R-12 | `Gestion_Organizacional_de_la_Oferta_Academica.md` §6 |
| Reglas R-01 a R-30 del PR-I | `PR-I_Oferta_Academica_UR.md` §8 |
| Secuencia de 10 pasos | `Acta_Levantamiento_QM_Oferta_Academica.md` §4 |
| Casos que ejercitan cada colisión | `BANCO_CASOS_VALIDACION_HUMANA_R07_HV1.json` |

**Rutas de la fuente (V8, solo lectura):**
`D:\Proyectos\TesisGradosAutonomiaAgentesInteligenciaArtificial_V8\Contenido de la version 7\`
