# CIERRE Y ENMIENDA R04 — Matriz de hallazgos y estado real

**Ronda auditada:** `SPRINT_03_SIMULACION_CORP_2026-1S_R04`
**Ubicación real de R04:** `D:\Proyectos\TesisGradosAutonomiaAgentesInteligenciaArtificial_V8\BATCH3_1_ACTUALIZACION_V2\SPRINT_03_SIMULACION_CORP_2026-1S_R04`
**Informe de auditoría:** `09_AUDITORIA_ADV_R04/AUDITORIA_FINAL_R04.md` (veredicto `APRUEBA_CON_CONDICIONES`)
**Fecha UTC:** 2026-12-08
**Estado del veredicto:** **`APRUEBA_CON_CONDICIONES` — SE CONSERVA**
**Política de idioma:** DSH-ES-GLOBAL-001 (español, es-CO)

> Este documento es una **enmienda**: no sobrescribe ni edita el informe de auditoría
> original ni ningún informe del constructor. Añade el estado verificado hoy.

---

## 0. Advertencia de vigencia — leer antes de usar la auditoría

**La auditoría final describe un estado del árbol que ya no existe.**

Se verificaron las marcas de tiempo de los archivos de R04:

| Archivo | Última modificación (UTC) |
|---|---|
| `09_AUDITORIA_ADV_R04/AUDITORIA_FINAL_R04.md` | 05:45:24 |
| `09_AUDITORIA_ADV_R04/HALLAZGOS_AUDITORIA_FINAL_R04.json` | 05:45:27 |
| `00_DIAGNOSTICO_R04/INFORME_DIAGNOSTICO_R04.md` | 05:46:17 |
| `tests/test_rol_f1_r04.py` | 05:47:22 |
| `INFORME_RESULTADOS_R04.md` | 05:48:38 |
| `03_CIRCUITO_R04/INDICE_CIRCUITO_R04.json` | 05:49:03 |
| `08_REGISTROS_R04/MANIFIESTOS_R04/MANIFIESTO_INTEGRIDAD_R04.json` | 05:51:15 |
| `08_REGISTROS_R04/HASHES_R04/SELLO_CIERRE_R04.json` | 05:51:15 |

Existe una **ronda de remediación posterior a la auditoría** (05:46–05:51) que **no fue
auditada por un tercero**. Consecuencia práctica: varios hallazgos que la auditoría
declara `ABIERTO` **ya no reproducen** en el estado actual, y a la vez **persisten
defectos estructurales** que la regeneración no corrigió (sólo re-selló).

Por eso este documento registra **dos columnas distintas**: lo que la auditoría observó
y lo que se verifica hoy. Ninguna sustituye a la otra.

**Recomendación:** no tratar `AUDITORIA_FINAL_R04.md` como descripción del estado
vigente sin re-auditar R04.

---

## 1. Matriz de hallazgos

### 1.1 Hallazgos críticos de la oleada 2 (cerrados)

| ID | Hallazgo | Estado según auditoría | Verificación propia hoy | Estado final |
|---|---|---|---|---|
| R2-R04-03 | La ausencia de docente se seudonimizó como docente real | `CERRADO` | Coincide: la ausencia se trata aparte | `CERRADO` |
| R2-R04-02 | `UMBRAL_NO_ALCANZABLE_CONTRATO_APLICADO` era falsa | `CERRADO` | Coincide | `CERRADO` |
| R2-R04-01 | `_validar_campos_firma` era ciega a su argumento | `CERRADO` | Coincide | `CERRADO` |

### 1.2 Hallazgos abiertos o parciales

| ID | Hallazgo | Estado según auditoría | Verificación propia hoy | Estado final |
|---|---|---|---|---|
| **ADV-R04-08** | El bloque citado no reproducía (`31945 0 31944`) | `ABIERTO` | El informe **ya fue corregido** y hoy cita la salida real. Persiste ambigüedad en la cifra de nulos | **`CERRADO_PARCIALMENTE`** |
| **ADV-R04-07** | El umbral 0,20 no sale de H0 | `ABIERTO` | **Confirmado y agravado**: el criterio es in-falsable y el 0,20 no lo produce ninguna simulación | **`ABIERTO`** |
| **ADV-R04-05** | 5 pruebas con prueba mutante vacua | `CERRADO_PARCIALMENTE` | La sección vacua **ya fue reemplazada** por una mutación real. Pero el alcance sigue sin cubrir los 5 roles y una detección es por `KeyError` | **`CERRADO_PARCIALMENTE`** |
| **R2-R04-12** | 9 directorios vacíos | `ABIERTO` | **8 de 9 ya poblados.** Queda **1** vacío, y es andamiaje de la auditoría, no del diseño | **`CERRADO_PARCIALMENTE`** |

### 1.3 Hallazgos nuevos de la oleada 3

| ID | Hallazgo | Estado según auditoría | Verificación propia hoy | Estado final |
|---|---|---|---|---|
| **R3-R04-01** | El manifiesto se rompe al ejercer la verificación | `ABIERTO` | El manifiesto fue regenerado y hoy verifica 259/259. **Pero el verificador sigue escribiendo en el árbol**, contradiciendo su propia nota | **`ABIERTO`** |
| **R3-R04-02** | El informe cita cifras que no corresponden | `ABIERTO` | **Agravado**: deriva a una **tercera generación** de cifras. Se detectó además una discrepancia no señalada | **`ABIERTO`** |
| **R3-R04-03** | El manifiesto sella artefactos que el runner sobrescribe | `ABIERTO` | **Confirmado**: la no determinación por marca de tiempo no se corrigió; se regeneró el sello | **`ABIERTO`** |

### 1.4 Hallazgos latentes detectados en esta revisión

| ID | Hallazgo | Severidad | Estado |
|---|---|---|---|
| `V9-ADV01` | `test_mutantes_r04.py` cuenta como ejecutables sólo `DETECTA`/`NO_DETECTA`: un mutante con `ERROR` **no falla el veredicto** | MEDIA | `ABIERTO` |
| `V9-ADV02` | La ronda de remediación posterior a la auditoría **no fue auditada** por un tercero independiente | MEDIA | `ABIERTO` |
| `V9-ADV03` | Conflicto entre artefacto e informe en las intersecciones residuales del experimento B | MEDIA | `ABIERTO` |
| `V9-ADV04` | Dos cifras en conflicto para el componente mayor del experimento C | MEDIA | `ABIERTO` |

---

## 2. Detalle por hallazgo

### ADV-R04-08 — Reproducibilidad del diagnóstico

**Estado: `CERRADO_PARCIALMENTE`.**

La auditoría verificó que el informe declaraba `31945 0 31944` cuando la salida real era
`31945 0 31945`. Hoy el informe **cita la salida correcta**: fue reescrito a las 05:46:17,
un minuto después de la auditoría.

**Causa raíz confirmada.** El comando ejecuta tres cosas distintas y el informe las
confundía:

| Universo | Filas | Qué es |
|---|---|---|
| Filas brutas de Excel | 31.945 | todo lo que la hoja contiene, incluido el pie de impresión |
| Registros útiles | 31.944 | tras descartar columnas no informativas |
| Filas de pie de impresión | 1 | metadatos que el archivo arrastra |

`dropna(how='all')` descarta **0** filas porque opera sobre las **28** columnas y la fila
de pie **sí tiene contenido** (una celda con la marca de impresión). El filtro real es el
descarte **previo** de las columnas no informativas **seguido** de `dropna`.

**Cifra de nulos.** Ambas cifras son correctas **para bases distintas**: la de las filas
brutas incluye el pie de impresión (que no tiene docente); la del pipeline es la útil.
El informe debe declarar a qué universo corresponde cada una.

**Pendiente:** unificar la cifra en la prosa y declarar explícitamente los tres universos.

### ADV-R04-07 — Criterio de hipótesis nula (el hallazgo más grave)

**Estado: `ABIERTO`.** Confirmado y agravado.

El criterio aplicado es, literalmente, comparar el valor observado contra **el máximo de
las réplicas nulas**. El máximo es un estadístico de orden extremo: **crece con el número
de réplicas**. La probabilidad de rechazar la hipótesis nula tiende a cero al aumentar el
cómputo. Es decir: **duplicar el esfuerzo hace el resultado más difícil de rechazar**.
La lógica de la inferencia está invertida.

**Segundo defecto, independiente y más grave:** el umbral `0,20` **no proviene de la
simulación**. El propio artefacto de sustento publica como umbrales resultantes
`0,753127`, `0,310248` y `0,398309` — **ninguno es 0,20**. El `0,20` es una **convención
de dominio heredada** de un umbral de exactitud (`exceso_sobre_azar`), reutilizada por
analogía numérica. El documento que debía sustentarlo lo desmiente en su propia
conclusión.

**Consecuencia que debe publicarse.** Aplicando el criterio correcto (valor-p empírico),
el resultado observado es **estadísticamente indistinguible de la hipótesis nula**. El
criterio defectuoso **ocultaba** ese resultado. Corregir el criterio no empeora la ronda:
revela lo que la ronda realmente midió.

**Pendiente:** sustituir el criterio por un contraste preespecificado con estadístico a
priori, réplicas fijadas antes del análisis, valor-p empírico, semilla registrada, error
de Monte Carlo y criterio de rechazo declarado; y reetiquetar el `0,20` como convención
de dominio.

**Requisito adicional no cumplido por R04:** el artefacto publica sólo cinco cuantiles
resumen, **no las réplicas crudas**. Sin ellas, un auditor independiente no puede
recalcular el valor-p: sólo puede leer el resumen del constructor. Eso rompe la
independencia y fue declarado como límite no verificable por la propia auditoría.

### ADV-R04-05 — Pruebas mutantes de roles

**Estado: `CERRADO_PARCIALMENTE`.**

La sección vacua **ya fue reemplazada** (los cinco archivos tienen marca de tiempo
05:47:22, posterior a la auditoría). La prueba mutante nueva es **real**: muta el motor en
memoria y detecta genuinamente.

**Persisten tres defectos:**

1. El alcance de la batería de mutantes **no cubre ninguna de las cinco pruebas de rol**,
   que eran precisamente las que contenían la sección vacua.
2. Los mutantes alteran **contratos y datos**, no el **comportamiento del motor**.
3. Una de las detecciones es por **excepción de clave**, no por aserción.

**Por qué un `KeyError` no cuenta como detección de comportamiento:** significa que el
programa **no llegó a evaluar la propiedad que dice vigilar**. Demuestra fragilidad
estructural, no capacidad de detección. Cualquier mutación que rompa el acceso a una
clave produciría el mismo resultado sin relación con el comportamiento vigilado; y si la
prueba aborta pronto, jamás evalúa su aserción real.

**Pendiente:** extender los mutantes a los cinco roles, mutar el motor y exigir
detección por aserción.

### R3-R04-01 y R3-R04-03 — Manifiesto y estabilidad

**Estado: `ABIERTO` (ambos).**

El manifiesto fue regenerado a las 05:51:15 y hoy declara **259** archivos. Verificación
propia: **259 hashes recalculados, 0 discrepancias, 0 ausentes**.

Pero el defecto estructural **no se corrigió**:

- **El verificador escribe en el árbol.** En las líneas finales de
  `scripts/verificar_integridad_r04.py` escribe su propio resultado dentro de R04,
  mientras su propia nota afirma: *«Este verificador NO escribe en el árbol»*. La
  afirmación es **falsa respecto de sí mismo**.
- **La no determinación persiste.** Cinco artefactos contienen marca de tiempo y su hash
  cambia entre ejecuciones consecutivas sin tocar el código. No se eliminó la marca: se
  regeneró el sello.
- **El orden documentado es contradictorio.** El procedimiento manda ejecutar el runner y
  **después** sellar; un verificador externo que repita el runner invalida el sello.

**Pendiente:** separar generación, verificación (solo lectura) y sellado final; y
sustituir la marca de tiempo por un hash canónico que la ignore.

### R3-R04-02 — Cifras del informe

**Estado: `ABIERTO` y agravado.** Deriva a una **tercera generación** de cifras.

| Cifra | Auditoría oleada 3 | Verificado hoy | Veredicto |
|---|---|---|---|
| Hashes de integridad | 203 citado / 208 manifiesto | **259** manifiesto; el informe cita 238 | ❌ tres valores distintos |
| Archivos barridos | 44 citado / 207 real | **259–263** según criterio | ❌ cuatro valores distintos |
| Documentos de docente | 1.192 / real 1.193 | **1.193** | ✅ corregido en el informe, **no** en el README |
| Unidades | 4.274 | **4.274** | ✅ |
| Actividades | 31.944 | **31.944** | ✅ |
| AUC en TEST | 0,59 | **0,5914** | ✅ |
| ECE en TEST | 0,0288 | **0,0288** | ✅ |
| Pruebas | 14/14 | **14/14** | ✅ |
| Mutantes | 5/5 | 5/5 **pero 4 por aserción y 1 por excepción** | ⚠️ mal calificado |
| Enmiendas | 6 | **6** | ✅ |

**La causa raíz de ADV-R04-08 y de R3-R04-02 es la misma:** el documento se editó sin
reejecutar el comando. Que las cifras hayan derivado a una tercera generación demuestra
que la causa sigue activa y que hace falta un **recálculo verificable**, no correcciones
puntuales.

#### `18/18` — calificación obligatoria

**Verificado:** `18/18` es **exclusivo del experimento C**.

| Experimento | Bloqueo | Intersecciones no nulas | ¿Simultáneamente nulas? |
|---|---|---|---|
| A | asignatura | 6 de 18 (todas por docente) | **No** |
| B | docente | 12 de 18 (6 por asignatura, 6 por docente) | **No** |
| C | simultáneo | 0 de 18 | **Sí — 18/18** |

El informe lo publica en su tabla de indicadores clave **sin calificar**, lo que permite
leerlo como si la independencia simultánea aplicara a todo el diseño. Debe publicarse
junto a las coincidencias residuales de A y B.

#### Discrepancia detectada que la auditoría no señaló (`V9-ADV03`)

El artefacto de particiones registra para el experimento B intersecciones **no nulas por
asignatura** (152, 162, 116, 93, 67, 61 — total 651), mientras el informe publica
`asignatura 0/6`. **El artefacto y el informe se contradicen.** Debe resolverse cuál es la
fuente de verdad antes de dar por buenas las cifras de A o B.

#### Conflicto de cifras del componente mayor (`V9-ADV04`)

El README y el informe publican **cifras distintas** para el componente mayor del
experimento C tras eliminar el token de ausencia. Requiere decisión del investigador.

### R2-R04-12 — Directorios vacíos

**Estado: `CERRADO_PARCIALMENTE`.**

Recuento recursivo verificado hoy: **1** directorio sin archivos.
Los nueve señalados por la auditoría **ya fueron poblados** (marca de tiempo 05:49:03),
incluidos los seis del circuito, y existe un índice del circuito que declara sus
artefactos y hashes.

El único vacío restante es un directorio de **respaldo creado por la propia auditoría**,
que **no forma parte del diseño aprobado** de R04. Su directorio gemelo sí tiene
contenido: el respaldo simplemente no lo copió.

**Decisión:** **eliminar** el directorio vacío, o completar el respaldo copiando su
gemelo. **No** poblarlo con contenido inventado: un archivo vacío que aparenta un
componente inexistente es una afirmación falsa sobre el estado del proyecto.

---

## 3. Estado del veredicto

```
┌─────────────────────────────────────────────────────────────┐
│                                                             │
│   VEREDICTO R04:  APRUEBA_CON_CONDICIONES                   │
│                   (SE CONSERVA)                             │
│                                                             │
└─────────────────────────────────────────────────────────────┘
```

**No se declara `APRUEBA`.** Condiciones sin verificar por un tercero independiente:

1. ADV-R04-08 — unificar la cifra de nulos y declarar los tres universos de filas.
2. ADV-R04-07 — sustituir el criterio in-falsable y publicar el vector de réplicas.
3. ADV-R04-05 — extender los mutantes a los cinco roles y clasificar cada detección.
4. R3-R04-01 / R3-R04-03 — hacer la verificación de solo lectura y eliminar la no
   determinación.
5. R3-R04-02 — recalcular las cifras e instalar el recálculo verificable.
6. R2-R04-12 — resolver el directorio vacío restante.
7. `V9-ADV01` — tratar `ERROR` como no-detección en el veredicto de mutantes.
8. `V9-ADV03` — resolver la contradicción entre artefacto e informe en el experimento B.
9. `V9-ADV04` — resolver el conflicto de cifras del componente mayor.
10. `V9-ADV02` — someter la ronda de remediación post-auditoría a auditoría independiente.

**Estado por hallazgo:**

| Estado | Cantidad | IDs |
|---|---|---|
| `CERRADO` | 3 | R2-R04-03, R2-R04-02, R2-R04-01 |
| `CERRADO_PARCIALMENTE` | 3 | ADV-R04-08, ADV-R04-05, R2-R04-12 |
| `ABIERTO` | 3 | ADV-R04-07, R3-R04-01, R3-R04-03, R3-R04-02 |
| `ABIERTO` (nuevos) | 4 | V9-ADV01 a V9-ADV04 |

---

## 4. Lo que R04 sí estableció y debe conservarse

En honor a la exactitud, estos resultados son **genuinos** y no deben diluirse entre los
defectos:

1. **El experimento C es un resultado real y el más fuerte de la ronda.** La
   independencia simultánea de unidad, asignatura y docente existe de verdad en ese
   diseño.
2. **La corrección del token de ausencia habilitó ese diseño.** Antes de corregirlo, el
   experimento C era imposible. Es un caso donde corregir un defecto **produjo** un
   resultado nuevo, en lugar de sólo reparar.
3. **La batería de aceptación pasa 14/14** y cada prueba corre en subproceso con su
   salida y su hash archivados.
4. **La privacidad de R04 se sostiene**: 0 coincidencias de datos personales, la bóveda
   fuera del árbol y el control positivo funcionando.
5. **La mayoría de las cifras de resultados son correctas**: unidades, actividades,
   AUC, ECE, número de pruebas y enmiendas.

---

## 5. Límites de esta revisión

1. **No se ejecutó ningún runner de R04.** Se verificó por lectura de código y por
   recálculo sobre los artefactos existentes.
2. **No se abrió la bóveda `_BOVEDA_R04`** ni se modificó la fuente Excel.
3. **No se re-ejecutó la simulación nula desde cero** (no están publicadas las réplicas
   crudas, que es justamente el defecto señalado).
4. **No se arbitró con un modelo independiente**: la independencia es de contexto y de
   método, no de modelo. Se declara como limitación real.
5. **No se auditó el proyecto de origen (V8)** más allá de R04.
6. **Nada fuera de este documento fue modificado** en V8.

---

## 6. Procedimiento de cierre

```
  FASE 1 — GENERACIÓN        (escribe)
    el constructor aplica las correcciones
    produce el documento de enmienda
              │
              ▼
  FASE 2 — VERIFICACIÓN      (SOLO LECTURA)
    el AGENTE ADVERSARIAL reejecuta cada control
    NO participó en la construcción
    NO aprueba sus propias correcciones
              │
              ▼
  FASE 3 — CIERRE
    ┌──────────────────────┴──────────────────────┐
    ▼                                             ▼
  todas las condiciones verificadas      alguna sin verificar
    │                                             │
    ▼                                             ▼
  R04 = APRUEBA                      R04 = APRUEBA_CON_CONDICIONES
                                     (pendientes registrados)
```

**Regla:** el veredicto no se promueve por optimismo ni por acumulación de cambios. Se
promueve cuando un tercero independiente reproduce cada control.
