# INVENTARIO DE FUENTES ACADÉMICAS — R05-OFERTA

**Proyecto:** `TesisGradosAutonomiaAgentesInteligenciaArtificial_V9`
**Sprint:** `SPRINT_02_R05_DISCERNIMIENTO_CONFIGURABLE`
**Perfil:** `R05_OFERTA_ACADEMICA` v1.0.0
**Etapa:** ETAPA 4 — CASE STUDY
**Fecha UTC:** 2026-12-08
**Idioma:** español de Colombia (es-CO)

> **Método.** Toda cifra de este documento procede de **ejecutar el adaptador** sobre las fuentes
> reales en modo de solo lectura, no de una suposición ni de una estimación. La inspección se hizo
> con `openpyxl` en modo `read_only`, y el hash SHA-256 se recalcula antes y después de cada lectura.
>
> **Regla aplicada:** un periodo o un nivel que la fuente no provee se declara `NO_DISPONIBLE`. No se
> fabrica ni se sustituye por otro.

---

## 1. Fuentes localizadas

| Archivo | Ruta real | Bytes | SHA-256 |
|---|---|---:|---|
| `Oferta academica por 2026-1S.xlsx` | `10_RefeConten\data 25-26\data 26\` | 3.405.211 | `47d76e679735f7e3c2e0b7470a3ea5e1eb4a4b61600ed8490800f6268846e1b0` |
| `Oferta academica por 2026-1E.xlsx` | `10_RefeConten\data 25-26\data 26\` | 823.611 | `3902be7614b63357ad7192cd8546ed890a22f85e1e90aa817f5f3becc9701b43` |

**Localización por evidencia.** El adaptador recorre el árbol de `10_RefeConten` y localiza los
archivos por su nombre; no presupone la ubicación. Resultado: 2 encontradas, 0 faltantes.

**Verificación de preservación.** El SHA-256 de `2026-1S` coincide **exactamente** con el que la
auditoría adversarial de R04 reintento declaró como el Excel sin modificar. La fuente está intacta.

> La carpeta física se llama **`10_RefeConten`**. No se renombra, no se copia, no se sustituye por
> `10_RefCont`. La lectura es exclusivamente en memoria.

---

## 2. Estructura real (identificada por evidencia)

| Elemento | Valor medido |
|---|---|
| Hojas del libro | `['Sheet1']` — una sola |
| Hoja usada | `Sheet1` |
| Fila de título | 1 (contiene `Oferta académica por período`; el resto vacío) |
| **Fila de encabezado** | **2** |
| Primera fila de datos | 3 |
| **Número de columnas** | **28** |
| Columnas sin encabezado resoluble | `Unnamed: 2` (índice 2) y `Unnamed: 7` (índice 7) |

Ninguno de los archivos tiene una columna de nivel académico. Ninguno tiene más de una hoja.

---

## 3. Volumetría medida

| Métrica | 2026-1S | 2026-1E |
|---|---:|---:|
| Filas leídas bajo el encabezado | 31.946 | 7.027 |
| − Filas de pie de impresión excluidas | **1** | **1** |
| − Filas completamente vacías excluidas | **1** | **1** |
| = **Registros de oferta útiles** | **31.944** | **7.025** |
| Filas sin `Periodo` | **0** | **0** |
| **Unidades de análisis** `(Id. Asignatura, Grupo)` | **4.274** | **2.123** |
| Filas sin unidad resuelta | **0** | **0** |
| Filas por unidad (promedio medido) | 7,47 | 3,31 |
| Departamentos distintos | 10 | 7 |
| Asignaturas distintas | 1.433 | 1.251 |
| Actividades distintas | 1.630 | 1.252 |

**Concordancia con el informe oficial del CRM.** Las cifras 31.944 y 7.025 coinciden **exactamente**
con la tabla 0 de `Informe_Consolidado_Oferta_Academica_CRM_2026_1_por_TipoPeriodo.docx`.
El perfilado independiente y el documento oficial concuerdan.

---

## 4. HALLAZGO RESUELTO — el origen de las discrepancias históricas de conteo

Entre las rondas anteriores existían discrepancias de conteo documentadas y no explicadas:

| Dato | Valor A | Valor B |
|---|---|---|
| Filas de 2026-1S | **31.945** (R03) | **31.944** (R04) |
| Unidades de 2026-1S | **4.275** (R03) | **4.274** (R04) |
| Unidades de 2026-1E | **2.124** (encargo) | **2.123** (R02) |

**Causa medida.** La última fila útil de cada archivo es una **fila de pie de impresión** que escribe
el texto:

```
Fecha y hora de impresión - 
```

en la **columna de índice 2** — que es precisamente la que aparece sin encabezado resoluble en la
fila 2 (`Unnamed: 2`). Quien no la excluye cuenta **un registro de más** y, si esa fila llegara a
resolverse, **una unidad de más**.

**Evidencia reproducible.**

```
2026-1S → fila 31947: col2 = 'Fecha y hora de impresión - ', resto de columnas vacías
2026-1E → fila 7028:  col2 = 'Fecha y hora de impresión - ', resto de columnas vacías
```

**Consecuencia para R05.** La exclusión es **explícita, medida y declarada** en el inventario
(`filas_pie_impresion`, `filas_vacias`, `filas_leidas`), de modo que la diferencia entre la fila bruta
del archivo y el conteo de registros útiles es **auditable**. R05 adopta las cifras **31.944** y
**4.274**, coherentes con R04 y con el informe oficial, y declara la causa de la discrepancia en
lugar de dejarla sin explicar.

---

## 5. HALLAZGO CRÍTICO — los cuatro conjuntos del diseño no existen como tales

El diseño del Sprint 2 supone cuatro conjuntos separados. **La fuente no los provee separados:**

| Nivel | Periodo | ¿Archivo propio? | Estado real |
|---|---|---|---|
| Pregrado | 2026-1S | **No** | El nivel es **derivado** |
| Posgrado | 2026-1S | **No** | **`NO_DISPONIBLE`**: 2026-1S no contiene ninguna marca de posgrado |
| Pregrado | 2026-1E | **No** | **`NO_DISPONIBLE`** como conjunto con evidencia suficiente |
| Posgrado | 2026-1E | **No** | El nivel es **derivado** |

### 5.1 Marcas de nivel medidas en `Nombre Area`

| Marca | 2026-1S | 2026-1E |
|---|---:|---:|
| `PREGRADO` | 293 | **0** |
| `ESPECIALIZAC` | **0** | 4.054 |
| `MAESTR` | **0** | 2.398 |
| `DOCTORAD` | **0** | 222 |
| Sin marca → `INDETERMINADO` | 31.651 | 351 |

### 5.2 Distribución por nivel derivado

| Nivel derivado | Filas 2026-1S | Unidades 2026-1S | Filas 2026-1E | Unidades 2026-1E |
|---|---:|---:|---:|---:|
| `PREGRADO` | 293 | 244 | 0 | 0 |
| `POSGRADO` | **0** | **0** | 6.674 | 2.000 |
| `INDETERMINADO` | 31.651 | 4.033 | 351 | 131 |

### 5.3 Lectura metodológica

- **2026-1S no contiene ninguna marca de posgrado.** Sus 31.651 filas sin marca corresponden a áreas
  de pregrado (Medicina, Enfermería, Fisioterapia, Psicología, Ingenierías, Artes, Economía), que es
  la estructura de una universidad con facultades de pregrado. El sufijo `1S` designa el **semestre**,
  no el nivel.
- **2026-1E es posgrado en un 95,0 %** de sus filas. El sufijo `1E` designa el periodo de educación
  continua / posgrado.
- **`INDETERMINADO` es una categoría honesta, no un defecto.** Agrupa las áreas que no declaran nivel.
  No se les asigna uno por conveniencia: sería una afirmación que la fuente no sostiene.

**Regla adoptada.** Se construyen las particiones **por derivación declarada** y se marca
`NO_DISPONIBLE` lo que la evidencia no sostiene. **No se genera ningún archivo que aparente contener
un nivel o periodo ausente en la fuente.**

---

## 6. Unidad de análisis

**Unidad adoptada:** el par **`(Id. Asignatura, Grupo)`**, con identificador
`{id_asignatura}::{grupo}`.

**Justificación por evidencia.** Produce **4.274** unidades en 2026-1S, que es exactamente la cifra
de «unidades de oferta» que R04 declaró y que su diagnóstico verificó como coincidente.

**Correspondencia fila → unidad: total y verificada.**

| Fuente | Filas | Unidades | Filas sin unidad | Ambigüedad |
|---|---:|---:|---:|---|
| 2026-1S | 31.944 | 4.274 | **0** | **0** |
| 2026-1E | 7.025 | 2.123 | **0** | **0** |

Cada fila resuelve a **exactamente una** unidad. La ambigüedad contemplada en el diseño es un caso
defensivo, **no un caso observado**: se mantiene la marca de ambigüedad y la prueba que la cubre,
declarando que sobre estas fuentes no se materializa.

---

## 7. Calidad de datos medida

| Control | 2026-1S | 2026-1E |
|---|---:|---:|
| Filas con `Inscritos` > `Capacidad` | **5** | **0** |
| Columna `Edificio` nula | 17.778 | 3.091 |
| Columna `Salón` nula | 17.778 | 3.091 |
| `Doc.Profesor` / `Nombre Profesor` nulos | **15.832** | **1.833** |
| `Inscritos` nulo | 2.551 | 473 |
| `Fecha Ini.` nula | 205 | 1.337 |
| Columnas totalmente vacías | `Unnamed: 7` | `Unnamed: 7` |

**Coincidencia con el informe oficial:** 5 filas con inscritos mayores que la capacidad en 2026-1S,
exactamente la cifra que publica el informe consolidado. Y **15.832 ausencias de docente**, la misma
cifra que R04 declaró como ausencia real de la fuente.

### 7.1 Discrepancia con el diccionario de datos

El diccionario (`Diccionario_Datos_Oferta_Academica_CRM_2025_2026.xlsx`) declara:

> «`Hora Ini` y `Hora Fin` … Marcador `':'` inicio: 48; fin: 48»

**En 2026-1S y 2026-1E el marcador `':'` no aparece:** las horas llegan con formato válido
(`'11:00'`, `'12:00'`). El diccionario se construyó sobre `Oferta academica por periodo 1B.xlsx`
(2025-1), un periodo distinto.

**Consecuencia:** el diccionario es **orientativo, no normativo** para R05. Cada regla de calidad se
**volvió a medir** sobre las fuentes reales y declara su propia cifra. No se heredó ninguna cifra.

### 7.2 Tipos reales

**Todas las columnas llegan como `str`** desde el Excel, incluidas `Créditos`, `Capacidad` e
`Inscritos`. Solo `Fecha Ini.`, `Doc.Profesor` y `Inscritos` presentan `NoneType`. El adaptador
convierte de forma tipada y declarada; **no confía en el tipo inferido por la librería**.

---

## 8. Protección de datos personales

| Medida | Estado |
|---|---|
| Lectura en memoria, sin persistir el origen | **Aplicada** |
| Nombre y documento del docente tratados como datos personales | **Aplicados** (están declarados en `columnas_personales` del perfil) |
| Token de ausencia distinto de todo seudónimo | **Aplicado** (`DOC_SIN_ASIGNAR`) |
| Seudonimización HMAC-SHA256 antes de persistir | **Aplicada** en la capa de captura |
| Nombres o documentos en artefactos o exportaciones | **Ninguno** — verificado por barrido |

La ausencia de docente se representa con `DOC_SIN_ASIGNAR`, deliberadamente distinto de cualquier
seudónimo, para que **una ausencia nunca se lea como una identidad**. Es la corrección del defecto
`R2-R04-03` que la ronda anterior ya había cerrado y que R05 conserva.

---

## 9. Estado de cada conjunto declarado en el diseño

| Conjunto | Estado | Motivo |
|---|---|---|
| Pregrado 2026-1S | **PARCIAL — derivado** | 244 unidades con marca de pregrado; 4.033 quedan `INDETERMINADO` |
| Posgrado 2026-1S | **`NO_DISPONIBLE`** | 2026-1S no contiene ninguna marca de posgrado |
| Pregrado 2026-1E | **`NO_DISPONIBLE`** | 2026-1E no contiene ninguna marca de pregrado |
| Posgrado 2026-1E | **PARCIAL — derivado** | 2.000 unidades con marca de posgrado; 131 quedan `INDETERMINADO` |

**Ningún archivo de salida se generará para un conjunto marcado `NO_DISPONIBLE`.**

---

## 10. Reproducción

```powershell
# Localización y estructura
python -m pytest tests/experimental/test_oferta_adaptador.py -q

# Inventario completo con hashes
python -c "import sys; sys.path.insert(0,'.'); from app.services.oferta_reader import *; import json; loc=localizar_fuentes(); [print(json.dumps(LectorOferta(r).inventariar().como_diccionario(), indent=2, ensure_ascii=False)) for r in loc['encontradas'].values()]"

# Verificación de que la fuente no se modificó
Get-FileHash '10_RefeConten\data 25-26\data 26\Oferta academica por 2026-1S.xlsx' -Algorithm SHA256
```

---

**Fin del inventario.** Las cifras aquí publicadas son reproducibles ejecutando el adaptador sobre
las fuentes reales. Las que la fuente no provee se declaran `NO_DISPONIBLE` con su motivo.
