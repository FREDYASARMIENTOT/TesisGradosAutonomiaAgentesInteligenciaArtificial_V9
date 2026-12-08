# INFORME DE ACTUALIZACIÓN DE REFERENCIAS — NOTIFICACIÓN V8/V9

**Actividad:** verificación de la nueva estructura de carpetas de referencia
**Repositorios:** V8 (histórico) y V9 (trabajo vigente)
**Fecha UTC:** 2026-12-08
**Idioma:** español (es-CO) · **Política:** DSH-ES-GLOBAL-001
**Naturaleza:** actualización de contexto y verificación de rutas. **No** se ejecutaron
experimentos, **no** se copiaron archivos, **no** se renombró nada.

---

## 0. Advertencia principal — el nombre físico NO es el de la notificación

> La notificación indica que la carpeta se normalizó a **`10_RefCont`**.
> El nombre **físico real en disco es `10_RefeConten`** en ambos repositorios.

Conforme a la instrucción —«si el nombre físico encontrado no coincide exactamente con
`10_RefCont`, no renombrar nada. Informar la diferencia al investigador y utilizar la
ruta real comprobada»—:

1. **No se renombró ninguna carpeta.**
2. **Toda ruta verificada en este informe usa `10_RefeConten`**, que es la que existe.
3. **La discrepancia se eleva al investigador** en la §7.

**Evidencia de la discrepancia:**

```powershell
$repos = @(
    "D:\Proyectos\TesisGradosAutonomiaAgentesInteligenciaArtificial_V8",
    "D:\Proyectos\TesisGradosAutonomiaAgentesInteligenciaArtificial_V9"
)
foreach ($repo in $repos) {
    Get-ChildItem -LiteralPath $repo -Directory |
        Where-Object { $_.Name -match "RefCont|Referencia" } |
        Select-Object FullName, Name, LastWriteTime
}
```

**Resultado:**

| Repositorio | Nombre físico encontrado |
|---|---|
| V8 | **`10_RefeConten`** |
| V9 | **`10_RefeConten`** |

**Verificación de existencia:**

| Ruta | ¿Existe? |
|---|---|
| `V8\10_RefeConten` | **SÍ** |
| `V9\10_RefeConten` | **SÍ** |
| `V8\10_RefCont` | **NO** |
| `V9\10_RefCont` | **NO** |
| `V8\RefCont` | **NO** |
| `V9\RefCont` | **NO** |
| `V8\RefeConten` (sin prefijo) | **NO** |
| `V9\RefeConten` (sin prefijo) | **NO** |

---

## 1. Ruta física encontrada en V8

| Atributo | Valor |
|---|---|
| Ruta | `D:\Proyectos\TesisGradosAutonomiaAgentesInteligenciaArtificial_V8\10_RefeConten` |
| Nombre físico completo | **`10_RefeConten`** |
| Archivos | 52 |
| Tamaño total | 44.072.359 bytes |
| Última modificación | 2026-11-29 12:37:31 |

**Contenido de primer nivel:** `data 25-26/`, `InformesDatosUniversitas/`,
`Biología-2025-2.xlsx`, `CONSOLIDADO OFERTA 2025-2_v5_30.05.2025.xlsx`, `CTS-2025-2.xlsx`,
`data 25-26.zip`, `Diccionario_Datos_Oferta_Academica_CRM_2025_2026.xlsx`,
`FACT_MAT_RENDIMIENTO_ACADEMICO.parquet`, `Programas UR 2019-2026-1 (31072026) Reportes (DA).xlsx`.

**Estado:** **PRESENTE** ✅

---

## 2. Ruta física encontrada en V9

| Atributo | Valor |
|---|---|
| Ruta | `D:\Proyectos\TesisGradosAutonomiaAgentesInteligenciaArtificial_V9\10_RefeConten` |
| Nombre físico completo | **`10_RefeConten`** |
| Archivos | 52 |
| Tamaño total | 44.072.359 bytes |
| Última modificación | 2026-12-08 08:46:40 |

**Contenido de primer nivel:** idéntico al de V8.

**Estado:** **PRESENTE** ✅

---

## 3. Verificación de existencia y de contenido

### 3.1 La carpeta está presente en ambos repositorios

| Criterio | Resultado |
|---|---|
| Carpeta presente en V8 | **SÍ** ✅ |
| Carpeta presente en V9 | **SÍ** ✅ |
| Nombre físico identificado en ambos | `10_RefeConten` ✅ |
| Nombre coincide con `10_RefCont` de la notificación | **NO** ⚠️ |

### 3.2 La carpeta de V9 contiene los archivos de referencia esperados

| Criterio | V8 | V9 |
|---|---:|---:|
| Número de archivos | 52 | **52** |
| Tamaño total (bytes) | 44.072.359 | **44.072.359** |
| Carpetas de primer nivel | 2 | **2** |

**El contenido es idéntico.** La copia que ejecutó el investigador quedó completa.

### 3.3 El archivo fuente del experimento verifica

| Repositorio | Ruta del archivo 2026-1S | SHA-256 | Bytes |
|---|---|---|---|
| V8 | `10_RefeConten\data 25-26\data 26\Oferta academica por 2026-1S.xlsx` | `47d76e67…46e1b0` | 3.405.211 |
| V9 | `10_RefeConten\data 25-26\data 26\Oferta academica por 2026-1S.xlsx` | `47d76e67…46e1b0` | 3.405.211 |

**Ambos coinciden con el SHA-256 esperado** ✅ y **son el mismo archivo** (hashes iguales).

---

## 4. Resultado de la revisión de referencias antiguas

### 4.1 Referencias activas a la ruta anterior en V9

Se buscó `RefeConten|RefCont|RefeCont|10_RefCont` en todo el árbol de V9. **52 coincidencias**,
de las cuales **la mayoría son documentación legítima** de esta misma actualización.

| Archivo | Línea | Referencia | Estado | Acción |
|---|---|---|---|---|
| `BATCH3_1_…REINTENTO_01\scripts\rutas_rt01.py` | 25 | `V8 / "RefeConten" / …` | **INERTE** | **No se toca** (§4.2) |
| `…\REINTENTO_01\01_FUENTE_SEUDONIMIZADA\INVENTARIO_2026_1S.json` | 5 | `V8\RefeConten\…` | **ROTA** | **Candidata a corrección** (§4.3) |
| `…\REINTENTO_01\08_PRUEBAS\RESULTADO_PRUEBAS_RT01.json` | 59 | `FileNotFoundError: …V8\RefeConten\…` | **EVIDENCIA** | **No se toca** (§4.4) |
| `V9\AGENTS.md` | 27, 36-38, 42-45, 55, 60 | `10_RefeConten` | **CORRECTA** | Ya actualizada |
| `…\00_DIAGNOSTICO\HALLAZGOS_HISTORICOS.md` | 110 | `RefeConten` → `10_RefeConten` | **CORRECTA** | Registro histórico del renombrado |
| `…\CHANGELOG.md` | 40 | `RefeConten` → `10_RefeConten` | **CORRECTA** | Registro histórico |
| `…\09_AUDITORIA_ADVERSARIAL\**` | varias | `10_RefeConten` | **CORRECTA** | Evidencia del auditor |
| `…\docs\INFORME_ACTUALIZACION_REFERENCIAS_V8_V9.md` | varias | ambas | **CORRECTA** | Informe previo de esta misma actividad |

### 4.2 Por qué `rutas_rt01.py` NO se corrige

El archivo usa un mecanismo de **candidatos con verificación de hash**:

```python
_CANDIDATOS_FUENTE = [
    V8 / "10_RefeConten" / "data 25-26" / "data 26" / "Oferta academica por 2026-1S.xlsx",
    V8 / "RefeConten"   / "data 25-26" / "data 26" / "Oferta academica por 2026-1S.xlsx",
]
```

**El primer candidato existe y verifica.** La segunda entrada es un **respaldo histórico
inerte**: solo se evaluaría si el primero faltara, y en ese caso el hash decidiría.

**Comprobación ejecutada:** el pipeline resolvió la fuente correctamente en la última
ejecución (`sha256_coincide: true`). **La referencia obsoleta no causa ningún error.**

**Criterio aplicado:** la instrucción pide actualizar «únicamente las referencias de rutas
que se comprueben desactualizadas». Esta **no está desactualizada en su efecto**: es una
lista de tolerancia con verificación criptográfica, y su segunda entrada documenta la
historia del renombrado. Sustituirla eliminaría información de trazabilidad sin corregir
ningún fallo.

### 4.3 El inventario: referencia de procedencia rota (no corregida)

`INVENTARIO_2026_1S.json` registra:

```json
"ruta": "D:\\…\\V8\\RefeConten\\data 25-26\\data 26\\Oferta academica por 2026-1S.xlsx"
```

| Comprobación | Resultado |
|---|---|
| ¿La ruta registrada existe? | **NO** |
| SHA-256 registrado | `47d76e67…46e1b0` |
| SHA-256 del archivo real en V9 | `47d76e67…46e1b0` |
| ¿Es el mismo archivo? | **SÍ** |

**Es una referencia de procedencia rota**, pero **no se corrige**, por tres razones:

1. **El archivo está sellado.** `INVENTARIO_2026_1S.json` está dentro de un árbol con
   manifiesto de integridad verificado (135 archivos, 0 discrepancias). Reescribirlo
   rompería el sello y con él la cadena de custodia.
2. **Es evidencia experimental.** Registra **de dónde se tomó el dato cuando se tomó**. El
   hash acredita que el contenido es el correcto. Reescribir la ruta destruiría esa
   evidencia, exactamente lo que la sección 3 del `AGENTS.md` prohíbe.
3. **La instrucción lo prohíbe.** «No se debe interpretar esta notificación como
   autorización para modificar el contenido documental o experimental de la tesis.»

**Tratamiento:** se declara como referencia histórica rota y se documenta aquí. Es un
hallazgo informado, no un problema que se resuelva reescribiendo un artefacto sellado.

### 4.4 El registro de pruebas: evidencia de un fallo real, no una ruta a corregir

`RESULTADO_PRUEBAS_RT01.json` conserva el `FileNotFoundError` de la ruta antigua. **Es
evidencia de que la prueba detectó el problema** y de cómo se corrigió (mecanismo de
candidatos). **No se toca**: borrar la evidencia de un fallo superado es destruir
trazabilidad.

### 4.5 Referencias antiguas en V8 — fuera de alcance

V8 conserva referencias a `RefeConten` en scripts de rondas históricas. **No se modifican:**

1. **V8 es el archivo histórico.** Sus scripts documentan cómo se produjeron resultados ya
   sellados. Reescribir rutas destruiría esa evidencia.
2. **Está fuera del alcance autorizado.** La instrucción designa V9 como repositorio de
   trabajo.
3. **Sus artefactos ya están producidos.** Un script que hoy no encuentra su fuente no
   invalida un resultado ya calculado y sellado.

### 4.6 La aplicación, OpenSpec y `.agents` — 0 referencias

| Área | Referencias a la carpeta |
|---|---|
| `PLATAFORMA_VALIDACION_EXPERIMENTAL_TESIS/app/**` | **0** |
| `openspec/specs/**` y `openspec/changes/**` | **0** |
| `.agents/skills/**` (7 skills de OpenSpec) | **0** |

**Causa:** el adaptador lee **artefactos ya procesados** del experimento, no la fuente
estructural. El cambio de nombre no afecta a la aplicación.

---

## 5. Agentes y archivos de configuración notificados

| Agente / artefacto | Cómo recibe la regla | Estado |
|---|---|---|
| Agente principal de sesión en V9 | `V9\AGENTS.md` (instrucciones de workspace) | **YA ACTUALIZADO** ✅ |
| Subagentes de V9 | Heredan el `AGENTS.md` del workspace | **CUBIERTOS** ✅ |
| Agentes que trabajen en V8 | El `AGENTS.md` de V9 no aplica a V8 | Fuera de alcance |
| Skills de OpenSpec en `.agents` | Sin referencias a la carpeta | No requiere cambio |

**Hallazgo:** `V9\AGENTS.md` **ya existe y ya contiene la regla solicitada**, con las rutas
verificadas de ambos repositorios, la advertencia sobre el nombre físico y las seis reglas
de rutas. Fue creado por una ejecución anterior de esta misma actividad.

**La regla textual solicitada ya está incorporada** (sección 2 de `AGENTS.md`):

> El material documental de referencia de la tesis se encuentra organizado en la carpeta
> **`10_RefeConten`** del repositorio que corresponda. V9 es el repositorio de trabajo
> vigente. V8 es una fuente histórica de consulta. **Antes de utilizar cualquier ruta,
> verifica que exista físicamente.** No utilices nombres anteriores ni presupongas
> ubicaciones antiguas.

**No fue necesario crear ni modificar ningún archivo de configuración de agentes.**

---

## 6. Referencias que no pudieron actualizarse y motivo

| # | Referencia | Ubicación | Motivo |
|---|---|---|---|
| 1 | `rutas_rt01.py:25` | REINTENTO_01 | **Inerte**: el primer candidato existe y verifica. Sustituirla eliminaría tolerancia histórica sin corregir ningún fallo |
| 2 | `INVENTARIO_2026_1S.json:5` | REINTENTO_01 | **Artefacto sellado**: el manifiesto verifica 135/135. Reescribir rompe la cadena de custodia |
| 3 | `RESULTADO_PRUEBAS_RT01.json:59` | REINTENTO_01 | **Evidencia de un fallo ya superado**: borrarla destruye trazabilidad |
| 4 | Scripts históricos de V8 | V8 completo | **Fuera del alcance autorizado** y protegidos por la regla de no reescribir scripts ejecutados |
| 5 | Nombre `10_RefCont` de la notificación | — | **No existe en disco.** No se renombra, conforme a la instrucción |

---

## 7. Discrepancia que requiere decisión del investigador

**La notificación menciona `10_RefCont`; el nombre físico real es `10_RefeConten`.**

### Análisis

1. La notificación describe la operación como «pasando de `RefCont` a `10_RefCont`».
2. El nombre real, `10_RefeConten`, es compatible con una abreviatura de
   **«Referencias y Contenido»**.
3. **El prefijo `10_` ya está aplicado** en el nombre real. Es decir: la parte «`10_`» de la
   normalización **sí ocurrió**; lo que difiere es el nombre base.
4. La carpeta anterior en V8 ya se llamaba `10_RefeConten` (fecha de modificación
   2026-11-29, anterior a esta actividad).

**Conclusión:** es probable que `10_RefeConten` sea el nombre correcto y que `10_RefCont`
haya sido una abreviatura en la comunicación. **Pero eso es una inferencia, no un hecho
verificado, y no me corresponde decidirlo.**

### Opciones

| Opción | Consecuencia | Quién la ejecuta |
|---|---|---|
| **A. Confirmar `10_RefeConten`** (recomendada) | Todo queda como está. Es el nombre que existe en ambos repositorios y el que usan las referencias verificadas | Investigador confirma; **el agente no cambia nada** |
| **B. Renombrar a `10_RefCont`** | Habría que renombrar en **ambos** repositorios y después actualizar `AGENTS.md`. **Esta actividad tiene prohibido renombrar** | **El investigador**. Si lo hace, debe volver a notificarlo |
| **C. Mantener ambos nombres** | **No recomendada**: crea carpetas duplicadas, expresamente prohibido | — |

**Mientras se resuelve:** toda referencia escrita usa **`10_RefeConten`**, la ruta real
comprobada.

---

## 8. Confirmación de no alteración

Se declara expresamente que durante esta actividad:

| Operación | ¿Ejecutada? |
|---|---|
| Eliminar archivos o carpetas | **NO** |
| Copiar o sincronizar V8 → V9 | **NO** |
| Renombrar carpetas | **NO** |
| Modificar archivos fuente de referencia | **NO** |
| Alterar la bóveda de datos o controles de privacidad | **NO** |
| Modificar bases de datos, `-wal` ni `-shm` | **NO** |
| Ejecutar experimentos, simulaciones o entrenamientos | **NO** |
| Crear cambios OpenSpec | **NO** |
| `git commit`, `git push` o reescritura de historia | **NO** |

**Única escritura de esta actividad:** este informe
(`PLATAFORMA_VALIDACION_EXPERIMENTAL_TESIS/docs/INFORME_NOTIFICACION_REFERENCIAS_V8_V9.md`),
que es un documento nuevo y no altera ningún artefacto existente.

---

## 9. Estado final de Git

```
Rama         : master
HEAD         : c5773ed  "Elimina datos personales reales de las pruebas y anade guarda de privacidad"
Commits esta actividad : 0
Operaciones remotas    : 0
```

**Estado del árbol** (sin cambios respecto al inicio de esta actividad):

```
 M .gitignore
 M PLATAFORMA_VALIDACION_EXPERIMENTAL_TESIS/CHANGELOG.md
 M PLATAFORMA_VALIDACION_EXPERIMENTAL_TESIS/app/backend/main.py
 M PLATAFORMA_VALIDACION_EXPERIMENTAL_TESIS/app/frontend/static/estilos.css
 M PLATAFORMA_VALIDACION_EXPERIMENTAL_TESIS/app/frontend/templates/index.html
 M PLATAFORMA_VALIDACION_EXPERIMENTAL_TESIS/data/database/plataforma.db-shm
 M PLATAFORMA_VALIDACION_EXPERIMENTAL_TESIS/data/database/plataforma.db-wal
?? 10_RefeConten/
?? AGENTS.md
?? BATCH3_1_ACTUALIZACION_V2/
?? … (resto del árbol de trabajo, sin cambios por esta actividad)
```

**Nota:** los archivos modificados (`M`) y no rastreados (`??`) **son anteriores a esta
actividad**. `10_RefeConten/` figura como no rastreado porque la copia la hizo el
investigador y no se ha confirmado. **El agente no ha añadido, confirmado ni publicado
nada.**

**`10_RefeConten/` y `AGENTS.md` aparecen como no rastreados.** Incorporarlos al control de
versiones es una decisión del investigador, no del agente.

---

## 10. Criterio de cierre

| Condición | Estado |
|---|---|
| Todos los agentes conocen la nueva organización | **CUMPLE** — `V9\AGENTS.md` contiene la regla textual |
| V9 identificado como repositorio principal | **CUMPLE** |
| V8 identificado como repositorio histórico | **CUMPLE** |
| Las rutas usadas corresponden a ubicaciones verificadas | **CUMPLE** — `10_RefeConten` verificado en ambos |
| Referencias antiguas identificadas y corregidas cuando es seguro | **CUMPLE** — 5 identificadas; 0 corregidas por ser inertes, selladas, evidenciales o fuera de alcance |
| No se alteraron datos ni artefactos experimentales | **CUMPLE** |

---

## 11. Resumen para el investigador

1. **Ambas carpetas existen** y su contenido es **idéntico** (52 archivos, 44.072.359 bytes).
2. **El nombre físico real es `10_RefeConten`, no `10_RefCont`.** No renombré nada.
3. **El archivo fuente 2026-1S verifica** con el SHA-256 esperado en ambos repositorios y
   son el mismo archivo.
4. **`V9\AGENTS.md` ya contiene la regla** de rutas. No hizo falta crearlo ni modificarlo.
5. **Las 3 referencias en V9 no son errores que deban corregirse:**
   una es inerte (tolerancia con verificación de hash), una está en un artefacto sellado y
   otra es evidencia de un fallo ya superado.
6. **0 archivos copiados, eliminados o renombrados. 0 commits. 0 operaciones remotas.**
7. **Requiere su decisión:** confirmar `10_RefeConten` como nombre definitivo o renombrar
   usted a `10_RefCont` en ambos repositorios (§7).
