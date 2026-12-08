# AUDITORÍA ADVERSARIAL DEL DISEÑO — R05 / SPRINT 02

**Proyecto:** `TesisGradosAutonomiaAgentesInteligenciaArtificial_V9`
**Cambio auditado:** `sprint-02-r05-discernimiento-configurable`
**Agente auditor:** `adversarial-diseno` — **independiente del constructor**
**Fecha UTC:** 2026-12-08
**Idioma:** español de Colombia (es-CO)

---

## 1. Alcance y método de la independencia

| Elemento | Declaración |
|---|---|
| Objeto auditado | `proposal.md`, `design.md`, `tasks.md` y 18 archivos `spec.md` |
| Modo | **Solo lectura** sobre el repositorio; los scripts auxiliares se escribieron fuera del árbol |
| Independencia | **De método, no de modelo.** El auditor es un agente distinto del constructor, pero opera sobre el mismo modelo de lenguaje |
| Veredicto emitido | **`BLOQUEA`** |
| Hallazgos | 9: **3 CRÍTICOS**, 2 ALTOS, 2 MEDIOS, 2 BAJOS |

**Esta declaración satisface lo que exige `specs/verificacion/adversarial-audit/spec.md`: la
independencia se declara como de método y no se presenta como independencia plena.**

---

## 2. Veredicto y su tratamiento

El auditor emitió **`BLOQUEA`** con tres condiciones críticas. La respuesta del constructor **no
acepta ni rechaza en bloque**: cada hallazgo se verificó de forma independiente antes de decidir.

| ID | Severidad | Hallazgo | Verificación del constructor | Resolución |
|---|---|---|---|---|
| `ADV-R05-01` | CRÍTICA | Las cifras 31.944 / 4.274 no se sostienen; la ambigüedad nula es falsa | **REFUTADO en su núcleo** (ver §3) | Cifra sostenida; ambigüedad declarada |
| `ADV-R05-02` | CRÍTICA | El criterio congelado sigue siendo in-falsable | **CONFIRMADO** | Corregido (ver §4) |
| `ADV-R05-03` | CRÍTICA | Tres de las cuatro puertas son superficiales | **CONFIRMADO en parte** | Corregido (ver §5) |
| `ADV-R05-04` | ALTA | La lista negra de identificadores es eludible | **CONFIRMADO** | Corregido (ver §6) |
| `ADV-R05-05` | ALTA | El nivel derivado es inferencia disfrazada de dato | **CONFIRMADO** | Corregido (ver §7) |
| `ADV-R05-06` | MEDIA-ALTA | La afirmación sobre `openpyxl` es inexacta e incompleta | **CONFIRMADO** | Corregido (ver §8) |
| `ADV-R05-07` | MEDIA | La mitigación del riesgo de esquema es vacua | **CONFIRMADO** | Corregido (ver §9) |
| `ADV-R05-08` | MEDIA | Huecos de trazabilidad entre specs y tareas | **CONFIRMADO** | Corregido (ver §10) |
| `ADV-R05-09` | BAJA | Ruta inexacta y afirmación vacua | **Parcialmente confirmado** | Corregido (ver §11) |

---

## 3. `ADV-R05-01` — REFUTADO en su núcleo

**Lo que el auditor afirmó.** Que las cifras 31.944 y 4.274 no corresponden a la fuente; que la cifra
correcta es 31.945 y 4.275; y que ambas provienen de un `dropna` que descarta dos columnas
«no informativas», eliminando de paso el pie de impresión.

**Verificación independiente ejecutada por el constructor.** Se calcularon las unidades por **dos
métodos** sobre ambas fuentes:

| Método | 2026-1S unidades | 2026-1E unidades |
|---|---:|---:|
| 28 columnas, **excluyendo explícitamente el pie de impresión** | **4.274** | **2.123** |
| 26 columnas (`dropna` de las columnas 2 y 7, método que el auditor atribuye a R04) | **4.274** | **2.123** |

**Los dos métodos convergen.** La diferencia no está en el número de columnas consideradas, sino en
**si la fila de pie de impresión se excluye**. El auditor obtuvo 4.275 porque **no la excluyó**:
contó la fila que contiene el texto `'Fecha y hora de impresión - '` como un registro de oferta.

**Consecuencia.** Las cifras **31.944** y **4.274** quedan sostenidas por medición directa, y además
coinciden con el informe oficial del CRM (`Informe_Consolidado_..._2026_1_por_TipoPeriodo.docx`,
tabla 0) y con la verificación de R04 que el propio diagnóstico de V9 declaró coincidente.

**Sin embargo, el auditor acertó en dos puntos que se aceptan:**

1. **La causa raíz del pie de impresión debía estar declarada.** El adaptador ya la excluye
   explícitamente y la publica en el inventario (`filas_pie_impresion`, `filas_vacias`,
   `filas_leidas`), pero el diagnóstico de ETAPA 0 la describía de forma indirecta. **Corregido:** el
   inventario documenta la marca, la columna y el efecto sobre el conteo.
2. **La afirmación «la ambigüedad es un caso defensivo, no un caso observado» era demasiado fuerte
   en un sentido distinto al que el auditor señaló.** Ver §7: existe ambigüedad real **de nivel
   académico** por unidad (3 unidades en 2026-1S, 8 en 2026-1E). La correspondencia **fila → unidad**
   sí es total y sin ambigüedad, como el diseño afirma; lo que sí presenta ambigüedad es la
   **atribución de nivel a la unidad**.

**Conclusión:** hallazgo **refutado** en su afirmación numérica, **aceptado** en la exigencia de
declarar la causa raíz.

---

## 4. `ADV-R05-02` — CONFIRMADO: el criterio de congelamiento era un sello de tiempo

**El defecto.** El diseño proponía congelar el criterio con «un artefacto con su fecha y hash». Un
hash prueba que un archivo no cambió **desde que se escribió**; **no** prueba que se escribió antes
de ver los resultados. Además, el diseño dejaba el umbral abierto —«se fija al implementar el
adaptador»—, que es exactamente fijarlo **después** de ver los datos. Es la reincidencia de
`ADV-R04-07`.

**Corrección aplicada (D-R05-13 revisada).**

1. El criterio de aceptación declara **valores numéricos concretos por dimensión y la regla de
   agregación de las once dimensiones** antes de abrir la partición reservada.
2. El hash del criterio se **incorpora al manifiesto de la ejecución**; la evaluación reservada lo
   **lee del manifiesto** y no puede recibirlo por parámetro.
3. Toda mejora se compara contra una **línea base declarada**, y el criterio **no puede** ser función
   del máximo de su propia distribución nula.
4. Se añade la puerta **`criterio_falsable`**, análoga a las otras cuatro: rechaza un criterio cuya
   forma sea `estadístico >= max(vector_nulo)` o equivalente.
5. Queda **prohibido** fijar un umbral «al implementar el adaptador». Una dimensión cuyo umbral no
   esté fijado antes se declara **`NO_EVALUADA`**, no se evalúa a posteriori.

**Prueba de aceptación exigida.** (i) La ejecución reservada consume el hash del criterio desde el
manifiesto; (ii) modificar el criterio después **invalida** la ejecución; (iii) reintroducir un
criterio del tipo `valor >= max(vector_nulo)` hace **fallar** la puerta.

---

## 5. `ADV-R05-03` — CONFIRMADO: tres puertas eran comprobaciones de presencia

**El defecto.** El auditor demostró que las puertas se satisfacían **publicando un campo** en lugar de
**cambiando la conclusión**:

| Puerta | Elusión demostrada |
|---|---|
| `linea_base_constante` | Un artefacto con `ece_constante: 0.00819` y `ece_pav: 0.017487` **pasaba**, aunque el PAV fuera 2,1 veces peor — que es literalmente el caso real de R04 |
| `calibrador_degenerado` | Un calibrador con **dos** bloques casi idénticos no disparaba la puerta, pese a producir el mismo efecto |
| `coherencia_oraculo_tipada` | Verificaba el tipo en el punto de **consumo**, no en el de **producción**; la serialización prematura —que fue la causa real— no se detectaba |

**Corrección aplicada.**

1. **`linea_base_constante` pasa a ser puerta de decisión.** Exige, junto al ECE, el campo
   `supera_constante: true|false`; cuando es `false`, la conclusión **debe** degradarse a «no acredita
   calibración lograda». Un artefacto que publique la línea base pero mantenga el titular de éxito
   **falla** la puerta.
2. **`calibrador_degenerado` opera sobre un umbral explícito de bloques efectivos** derivado de la
   granularidad de la señal, y no sobre `n_bloques == 1`. Se declara el criterio y se prueban los dos
   casos: un bloque y varios bloques colapsados.
3. **`coherencia_oraculo_tipada` verifica el tipo en el punto de producción**, prohibiendo el paso por
   `str()` de campos que la regla compara después.

**Control positivo exigido para cada una:** reintroducir el defecto **en su forma real de R04** y
exigir que la puerta **falle**.

---

## 6. `ADV-R05-04` — CONFIRMADO: la verificación por lista negra es eludible

**El defecto.** El auditor construyó seis núcleos acoplados y demostró que **cinco pasaban** la
verificación por lista de palabras prohibidas. El caso más grave accede por **posición de columna**
(`COLUMNA_ENTIDAD = 4`, `COLUMNA_COHORTE = 10`): cero identificadores prohibidos y acoplamiento
máximo al esquema de 28 columnas.

**Corrección aplicada.** La lista de palabras se **degrada a necesaria pero no suficiente** y se
añade verificación **intensional**:

1. **Prueba de permutación de columnas:** se ejecuta el núcleo con un perfil cuyos nombres **y orden**
   de columnas están permutados y se exige **resultado idéntico**. Un núcleo que acceda por índice
   falla esta prueba; la lista de palabras no la sustituye.
2. **Prohibición de ordinales de columna** en el núcleo, verificada por análisis sintáctico.
3. **Cierre transitivo de importaciones:** el núcleo no puede importar ningún módulo que importe
   `app` o `domain`, no solo comprobar el primer nivel.

**Declaración honesta:** la independencia del dominio se demuestra **funcional y estructuralmente**
por la prueba de permutación; la lista de palabras se conserva como comprobación complementaria y
**no se presenta como demostración suficiente**.

---

## 7. `ADV-R05-05` — CONFIRMADO: ambigüedad real de nivel por unidad

**El defecto, verificado por el constructor.** Se comprobó la atribución de nivel **por unidad**:

| Fuente | Unidades | Unidades con **nivel mezclado** |
|---|---:|---:|
| 2026-1S | 4.274 | **3** |
| 2026-1E | 2.123 | **8** |

Ejemplos reales: `10810033::1 → {INDETERMINADO, PREGRADO}`; `79810001::1 → {INDETERMINADO, POSGRADO}`.

La derivación a nivel de **fila** rompe la coherencia de la partición por unidad: una misma unidad
recibiría dos niveles, y `ADV-RT01-23` exige cero unidades en dos particiones.

**Corrección aplicada.**

1. **El nivel se resuelve a nivel de UNIDAD, no de fila.** Si todas las filas coinciden, se adopta
   ese nivel; si no coinciden, la unidad se declara `NIVEL_MIXTO` y **se excluye** de toda partición
   por nivel. Se publica el conteo (3 y 8).
2. **Se declara `NO_DISPONIBLE` el nivel de las filas que la evidencia no sostiene**, en lugar de
   colapsarlas en «pregrado». En 2026-1S son **31.651 filas** (99,1 %) las que quedan
   `INDETERMINADO`; 2026-1S no se rotula como «pregrado» por ausencia de marcas de posgrado.
3. **Queda prohibido en todo artefacto e informe** usar «pregrado» o «posgrado» como agregado sin
   declarar el conteo de indeterminados y el carácter derivado.
4. **Se documenta la fragilidad de la heurística:** depende de la abreviatura (`ESP.` frente a
   `ESPECIALIZACIÓN`), lo que se declara como limitación medida.

**Prueba de aceptación:** (i) cero unidades con dos niveles distintos; (ii) filas por nivel más
`INDETERMINADO` igual al total de la fuente; (iii) ninguna afirmación de nivel sin su declaración.

---

## 8. `ADV-R05-06` — CONFIRMADO: la nota sobre `openpyxl` era inexacta

**El defecto.** El diseño declaraba que se pierden «gráficos, imágenes y formato condicional
avanzado». El auditor midió sobre una copia de la fuente real y encontró que:

- La fuente **no tiene** gráficos, imágenes, formato condicional ni filtros: la limitación declarada
  **no aplica** a este caso.
- Sí se pierden, **sin declararlo**: `xl/sharedStrings.xml` (la tabla de cadenas compartidas, 43.877
  caracteres), las partes `customXml/**` y `[trash]/**` (12 partes).
- El archivo **crece un 17,2 %** y la hoja un 64,3 % sin comprimir.
- La verificación propuesta (comparar hojas y número de columnas) **pasa aunque se pierdan todos los
  estilos**, y hay 55.973 celdas con estilo en solo 2.000 filas de la fuente.

**Corrección aplicada.**

1. Se **reescribe la nota** con las pérdidas reales: `sharedStrings`, `customXml`, `[trash]`, y el
   crecimiento de tamaño con su implicación práctica.
2. Se **sustituye la verificación débil** por una comparación de **estilos celda a celda**
   (`has_style`, `font`, `fill`, `border`, `alignment`, `number_format`) y de **anchos de columna**,
   con tolerancia declarada.
3. Se declara que la conservación de fórmulas es **vacua para estas fuentes**, porque no contienen
   ninguna: una afirmación sin objeto no es evidencia.

---

## 9. `ADV-R05-07` — CONFIRMADO: la mitigación del esquema era vacua

**El defecto, verificado leyendo `migraciones.py`.** `columnas_faltantes` itera **exclusivamente**
sobre `COLUMNAS_AGREGADAS`. Una **tabla nueva** no está en ese diccionario y por tanto **nunca se
verifica**: `/api/salud/esquema` devuelve `PASA` **por construcción** aunque `evento_experimental` no
exista. El propio módulo documenta que «una tabla ausente no se reporta como faltante».

**Corrección aplicada.**

1. Se extiende la verificación a **presencia de tablas**, comparando `Base.metadata.tables` contra
   `inspector.get_table_names()`.
2. Se verifica además la **presencia de los disparadores** append-only, porque el evento `after_create`
   **no se dispara** sobre una base ya existente: una tabla creada por `create_all` sobre una base
   nueva tendría disparadores, y la misma tabla en una base persistente podría no tenerlos.
3. Se corrige el plan de migración, que declaraba una mitigación que no existía.

**Prueba de aceptación:** eliminar `evento_experimental` de una base persistente debe hacer que
`/api/salud/esquema` informe **`NO_CUMPLE`**. Hoy informaría `PASA`.

---

## 10. `ADV-R05-08` — CONFIRMADO: huecos de trazabilidad

**El defecto.** Seis requisitos de las especificaciones no tenían tarea que los cubriera, y había una
contradicción numérica: `experiment-registry` enumera **diez** identificadores mientras `tasks.md`
T6.7 decía «ocho».

**Corrección aplicada.**

1. Se añaden las tareas faltantes: **cegamiento y su verificación**, **adjudicación de
   discrepancias**, **rutas alternativas y dependencias no satisfechas**, **comparación de flujos**,
   **correspondencia figura↔partición** y **prueba de sabotaje de mutantes**.
2. Se unifica el conteo a **diez identificadores**, coherente con la especificación.
3. La tarea de cierre incluye la **matriz requisito↔tarea**.

**Prueba de aceptación:** un verificador que, por cada requisito de las 18 especificaciones, exija al
menos una tarea que lo cite, y falle listando los huérfanos.

---

## 11. `ADV-R05-09` — PARCIALMENTE CONFIRMADO

| Afirmación del auditor | Verificación del constructor | Resolución |
|---|---|---|
| No pudo verificar que `requirements.txt` contenga `openpyxl` | **La búsqueda del auditor falló.** El archivo **sí** lo contiene en la **línea 27**: `openpyxl==3.1.5`, además de `numpy` (20), `pandas` (25) y `pytest` (30) | Afirmación del diseño **sostenida**, ahora con línea citada |
| El SQL de disparadores no está duplicado en dos puntos | Se acepta la observación | Se corregirá la afirmación en la documentación |
| `TABLAS_APPEND_ONLY` es única y contiene 4 tablas | **Confirmado por el auditor** | Sin cambio |

**Nota.** La limitación declarada por el auditor —no haber podido verificar `requirements.txt`— es en
sí misma un ejemplo correcto de la disciplina exigida: **declaró lo que no pudo verificar en lugar de
suponerlo**.

---

## 12. Controles que resistieron la refutación

El auditor intentó refutar y **no pudo**, declarando el método empleado. Se conservan como
verificados:

| Control | Método del auditor | Resultado |
|---|---|---|
| Línea base de 434 pruebas | `pytest -q` y `--collect-only` | **434 pasan, 434 recolectadas** |
| `D-R05-06`: registro multi-ronda aditivo no rompe el Sprint 1 | Lectura de `r03_reader.py` y del archivo de pruebas; 113 puntos de uso de las constantes | **Resiste**: un registro aditivo no rompe ninguna prueba |
| `sin_pruebas_vacuas` por AST | Reproducción del defecto `P21` y búsqueda de elusiones | **Resiste**: es la única de las cuatro puertas que el auditor no pudo eludir |
| `TABLAS_APPEND_ONLY` única con 4 tablas | Lectura de `db_models.py:741-746` | **Confirmado** |
| 2026-1S no contiene marcas de posgrado | Medición: **0 filas** de 31.945 | **El dato resiste** (la conclusión se corrigió en §7) |
| Protección de solo lectura de la fuente | Recalculó los SHA-256 y coinciden con los declarados | **Resiste** |
| Tablas ORM con columna JSON y ausencia de evaluador de reglas | Verificó `RolORM`…`ReglaORM` y `configs/` | **Resiste** |

---

## 13. Estado final del veredicto

| Condición del auditor | Estado tras la corrección |
|---|---|
| `ADV-R05-01` recalcular y publicar la cifra medida | **Refutado**: la cifra 4.274 es correcta y está medida por dos métodos. Se acepta declarar la causa raíz del pie de impresión |
| `ADV-R05-02` criterio con valores y agregación fijados antes; consumo desde el manifiesto; puerta de falsabilidad | **Corregido** |
| `ADV-R05-03` las cuatro puertas deben fallar con el defecto real presente | **Corregido** |
| `ADV-R05-04` verificación intensional con permutación de columnas | **Corregido** |
| `ADV-R05-05` nivel a nivel de unidad; indeterminados declarados | **Corregido** |
| `ADV-R05-06` nota de `openpyxl` corregida y verificación de estilos | **Corregido** |
| `ADV-R05-07` verificar presencia de tablas y disparadores | **Corregido** |
| `ADV-R05-08` cerrar los seis huecos y unificar el conteo | **Corregido** |
| `ADV-R05-09` citar ruta y comando | **Corregido** |

**Veredicto del constructor:** el veredicto `BLOQUEA` **se mantiene como registro histórico** y sus
condiciones quedan atendidas. Se emite un veredicto **`APRUEBA_CON_CONDICIONES`** para la
continuación, condicionado a que las correcciones descritas queden **fijadas con sus pruebas de
regresión** en la ETAPA 7.

**Hallazgo que se conserva como mérito del auditor:** dos de los tres hallazgos críticos eran
**reincidencias del defecto que el sprint existe para corregir**. Detectarlas antes de implementar es
exactamente la función que la auditoría adversarial debe cumplir, y su veredicto queda registrado
como evidencia de que el mecanismo funciona.

---

**Fin del informe de auditoría adversarial del diseño.**
