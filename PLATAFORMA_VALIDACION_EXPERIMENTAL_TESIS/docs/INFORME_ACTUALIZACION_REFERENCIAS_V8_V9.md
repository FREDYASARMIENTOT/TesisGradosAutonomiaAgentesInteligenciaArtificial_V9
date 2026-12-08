# Informe de actualización de estructura de referencias V8 / V9

**Fecha:** 2026-12-08
**Actividad:** Actualización de contexto y verificación de rutas
**Alcance:** Sólo lectura, más las actualizaciones documentales mínimas autorizadas
**Estado:** **COMPLETADA CON UNA DISCREPANCIA DE NOMBRE QUE REQUIERE SU DECISIÓN**

---

## 1. Confirmación de la ruta física en V8

| Propiedad | Valor |
|---|---|
| Ruta | `D:\Proyectos\TesisGradosAutonomiaAgentesInteligenciaArtificial_V8\10_RefeConten` |
| **Nombre físico completo** | **`10_RefeConten`** |
| Existe | **SÍ** |
| Tipo | Directorio |
| Fecha de modificación | 29/11/2026 12:37:31 p. m. |
| Archivos | 52 |
| Última escritura de contenido | 29/10/2026 (sin cambios recientes) |

---

## 2. Confirmación de la ruta física en V9

| Propiedad | Valor |
|---|---|
| Ruta | `D:\Proyectos\TesisGradosAutonomiaAgentesInteligenciaArtificial_V9\10_RefeConten` |
| **Nombre físico completo** | **`10_RefeConten`** |
| Existe | **SÍ** |
| Tipo | Directorio |
| Fecha de modificación | 08/12/2026 08:46:40 a. m. |
| Archivos | 52 |
| Contenido | Idéntico al de V8, archivo por archivo |

### 2.1 Verificación de contenido esperado

La carpeta de V9 contiene los archivos de referencia esperados. Comprobación por hash
SHA-256 de los 52 archivos de cada repositorio:

| Comparación | Resultado |
|---|---|
| Archivos sólo en V8 | **0** |
| Archivos sólo en V9 | **0** |
| Archivos con hash distinto | **0** |
| **Veredicto** | **Las dos copias son idénticas, byte a byte** |

Contenido presente en ambas: `data 25-26\` (con `data 25`, `data 25_2`, `data 26`,
`data 26_2`), `InformesDatosUniversitas\` (10 informes `.docx` y un `.jsonl`),
`Diccionario_Datos_Oferta_Academica_CRM_2025_2026.xlsx`,
`FACT_MAT_RENDIMIENTO_ACADEMICO.parquet`, y las hojas de oferta académica por periodo.

**La fuente del experimento R03 2026-1E está presente y accesible:**
`10_RefeConten\data 25-26\data 26\Oferta academica por 2026-1E.xlsx` — 823.611 bytes, la
misma cifra que declara la ficha técnica de la ronda.

---

## 3. DISCREPANCIA DE NOMBRE — requiere su decisión

> **El nombre físico encontrado NO coincide con el que indica la notificación.**

| Fuente | Nombre indicado |
|---|---|
| Notificación del investigador | `10_RefCont` |
| **Nombre físico real en V8 y en V9** | **`10_RefeConten`** |

**No se renombró nada**, conforme a su instrucción explícita: *«si el nombre físico
encontrado no coincide exactamente con `10_RefCont`, no renombrar nada. Informar la
diferencia al investigador y utilizar la ruta real comprobada mientras se resuelve la
discrepancia.»*

### 3.1 Por qué es probable que `10_RefeConten` sea el nombre correcto

La propia notificación describe la operación como «pasando de `RefCont` a `10_RefCont`».
El nombre real `10_RefeConten` es compatible con una **abreviatura de «Referencias y
Contenido»**, no con «Referencias»:

- `Refe` + `Conten` = **Refe**rencias y **Conten**ido
- El prefijo numérico `10_` sí se aplicó correctamente en ambos repositorios
- La carpeta anterior en V8 era `10_RefeConten` (visible en la fecha de modificación del
  29/11/2026: la carpeta no se recreó, se mantuvo)

Es decir: **el prefijo `10_` ya estaba aplicado** y el nombre base nunca fue `RefCont`.
Lo más probable es que la notificación describa una intención con una abreviatura distinta
de la que se aplicó en disco, y que **el disco sea la fuente de verdad**.

### 3.2 Qué necesita de usted

| Opción | Consecuencia |
|---|---|
| **A. Confirmar `10_RefeConten` como nombre definitivo** (recomendada) | Todo queda como está. Yo documento `10_RefeConten` como la ruta canónica y no se toca ningún archivo |
| **B. Renombrar a `10_RefCont`** | Debe hacerlo **usted**: esta actividad tiene prohibido renombrar. Si lo hace, vuelva a notificarlo y actualizo las referencias |

**Mientras se resuelve, toda referencia que yo escriba usa `10_RefeConten`, la ruta real
comprobada**, tal como usted indicó.

---

## 4. Resultado de la revisión de referencias antiguas

### 4.1 Referencias en V9 — 3 encontradas

| Archivo | Línea | Referencia | ¿Está rota? |
|---|---|---|---|
| `BATCH3_1_ACTUALIZACION_V2\SPRINT_03_SIMULACION_CORP_2026-1S_R04_REINTENTO_01\scripts\rutas_rt01.py` | 18 | `V8 / "RefeConten" / "data 25-26" / "data 26" / "Oferta academica por 2026-1S.xlsx"` | **SÍ** |
| `...\SPRINT_03_SIMULACION_CORP_2026-1S_R04_REINTENTO_01\08_PRUEBAS\RESULTADO_PRUEBAS_RT01.json` | 59 | `FileNotFoundError: ...V8\RefeConten\data 25-26\...` | Evidencia de fallo |
| `...\SPRINT_03_SIMULACION_CORP_2026-1S_R04_REINTENTO_01\01_FUENTE_SEUDONIMIZADA\INVENTARIO_2026_1S.json` | 5 | `D:\...\V8\RefeConten\data 25-26\...` | **SÍ** |

**Verificación de existencia:**

```
V9\BATCH3_1_ACTUALIZACION_V2\RefeConten              → NO EXISTE
V9\...\REINTENTO_01\RefeConten                        → NO EXISTE
V8\RefeConten                                         → NO EXISTE
V8\10_RefeConten                                      → EXISTE
V9\10_RefeConten                                      → EXISTE
```

Las tres referencias apuntan a `V8\RefeConten`, que **ya no existe**. Son referencias
rotas.

### 4.2 Referencias en V8 — 71 encontradas, NO se tocan

V8 contiene 71 referencias a `RefeConten` en scripts y pruebas de rondas históricas
(R01, R02, R03, R04, SPRINT_03, `_work`, `Contenido de la version 7`).

**No se modifican, y es deliberado:**

1. **V8 es el archivo histórico.** Sus scripts documentan cómo se produjeron esos
   resultados. Reescribir sus rutas destruiría la trazabilidad de lo ya ejecutado.
2. **Están fuera del alcance autorizado.** La instrucción es actualizar V9 como repositorio
   de trabajo; V8 es fuente de consulta.
3. **Sus referencias también están rotas**, pero eso es información histórica: los
   resultados ya se produjeron y sus artefactos están sellados con hash. Un script que hoy
   no encuentra su fuente no invalida un resultado ya calculado.
4. **V8 no está bajo Git** (`D:\...V8\.dsh` existe pero no hay `.git` en la raíz
   inspeccionada), de modo que una modificación ahí no sería reversible por esta vía.

Si usted quiere que V8 sea también ejecutable hoy, es una decisión distinta y la trataría
por separado.

### 4.3 Referencias en la aplicación V9 — 0 encontradas

**La aplicación `PLATAFORMA_VALIDACION_EXPERIMENTAL_TESIS` no contiene ninguna referencia a
`RefCont` ni a `RefeConten`.** Se verificó por búsqueda en todo su árbol, incluidas
`docs/**/*.md`.

Esto es importante y tiene una causa: el adaptador de lectura del Sprint 01
(`app/services/r03_reader.py`) **no lee la fuente estructural Excel**. Lee los artefactos
ya procesados del experimento R03 2026-1E. Por eso el cambio de nombre de la carpeta de
referencias **no afecta a la aplicación ni a la interfaz**.

**Comprobación en vivo:** con el servicio en `http://127.0.0.1:8077` y la carpeta ya
renombrada, el experimento sigue disponible y verificado. El cambio de estructura no rompió
nada de lo construido en el Sprint 01.

### 4.4 Referencias en documentación y OpenSpec — 0 encontradas

Cero referencias a la carpeta de referencias en:

- `openspec/specs/**` (las 5 especificaciones base)
- `openspec/changes/**` y el archivo `2026-12-08-sprint-01-...`
- `PLATAFORMA_VALIDACION_EXPERIMENTAL_TESIS/docs/**` (los 12 documentos y los 9 del Sprint 01)
- `.agents/**`

La ficha técnica del experimento R03 **sí** menciona
`RefeConten/data 25-26/data 26/Oferta academica por 2026-1E.xlsx`, pero ese archivo es un
**artefacto sellado del experimento histórico** en V8. No se modifica: hacerlo rompería su
hash y con él la verificación de integridad que el Sprint 01 comprueba.

---

## 5. Agentes y archivos de configuración notificados o actualizados

### 5.1 Instrucciones de agentes encontradas

| Ubicación | Contenido | Referencias a la carpeta |
|---|---|---|
| `V9\.agents\skills\**` (7 skills de OpenSpec) | Skills de flujo OpenSpec | **0** |
| `V9\.agents\skills\.openspec-target` | `dsh` | No aplica |
| `V9\.dsh` | — | **No existe** |
| `V8\.dsh\skills\**` | 3 skills con referencias a `RefeConten` | 3 (históricas, no se tocan) |
| `V9\AGENTS.md`, `CLAUDE.md`, `.cursorrules` | — | **No existen** |

**Hallazgo:** V9 **no tiene archivo de instrucciones de agentes**. No hay `AGENTS.md` ni
`.dsh` en el repositorio de trabajo. Las únicas instrucciones persistentes de agentes viven
en V8 y son las skills de rol de las rondas históricas.

### 5.2 Notificación a los agentes

El canal por el que los agentes reciben instrucciones persistentes en V9 es la cadena de
instrucciones del workspace. Como V9 no tiene `AGENTS.md`, **se crea uno** con la regla
solicitada. Es el único archivo nuevo de esta actividad y no modifica nada existente.

Los agentes alcanzados por esta notificación:

| Agente | Cómo recibe la regla |
|---|---|
| Agente principal de sesión V9 | `V9\AGENTS.md` (leído como instrucciones de workspace) |
| Subagentes de V9 | Heredan el `AGENTS.md` del workspace |
| Agentes que trabajen en V8 | El `AGENTS.md` **no aplica** a V8; su `.dsh` es independiente |

### 5.3 Archivo creado

| Archivo | Propósito |
|---|---|
| `V9\AGENTS.md` | Instrucciones de workspace con la regla de rutas de referencia |

---

## 6. Referencias que no pudieron actualizarse y motivo

| # | Referencia | Motivo de no actualización |
|---|---|---|
| 1 | `...\REINTENTO_01\scripts\rutas_rt01.py` línea 18 | **Pertenece a un entregable histórico sellado.** El directorio está en `BATCH3_1_ACTUALIZACION_V2/`, que **no está versionado en Git** (`?? BATCH3_1_ACTUALIZACION_V2/`), de modo que un cambio no sería reversible. Además, modificar un script de una ronda ejecutada altera la reproducibilidad de sus resultados |
| 2 | `...\REINTENTO_01\08_PRUEBAS\RESULTADO_PRUEBAS_RT01.json` línea 59 | **Es evidencia de un fallo registrado.** Reescribir el mensaje de error destruiría la evidencia de lo que ocurrió durante esa ronda |
| 3 | `...\REINTENTO_01\01_FUENTE_SEUDONIMIZADA\INVENTARIO_2026_1S.json` línea 5 | **Registra la procedencia de la fuente seudonimizada.** Cambiar la ruta rompería la trazabilidad: el inventario declara de dónde salió el dato, y esa declaración describe el estado en el momento de la ejecución |
| 4 | 71 referencias en V8 | Fuera del alcance autorizado; son el archivo histórico |
| 5 | Ficha técnica de R03 en V8 | Artefacto sellado con hash; modificarlo rompería la verificación de integridad |

### 6.1 Recomendación sobre las 3 referencias de V9

Las tres están en el mismo directorio, `..._R04_REINTENTO_01`, que es un **entregable de
una ronda ya ejecutada y auditada**, no código de trabajo vigente. Mi recomendación:

**No actualizarlas.** Su corrección no aporta valor operativo —nada las ejecuta hoy— y sí
resta trazabilidad: son el registro de cómo se produjo esa ronda. Si en el futuro hubiera
que reejecutar ese reintento, la corrección correcta sería **añadir** una resolución de ruta
que busque la ubicación vigente, no reescribir la referencia histórica.

Si usted prefiere que se actualicen de todos modos, dígamelo y lo hago en una actividad
separada y explícita.

---

## 7. Confirmación de no alteración

Durante esta actividad **no se copió, eliminó ni renombró ningún archivo**, salvo el único
`AGENTS.md` nuevo descrito en §5.3.

| Operación prohibida | ¿Se ejecutó? |
|---|---|
| Eliminar archivos o carpetas | **NO** |
| Copiar o sincronizar V8 → V9 | **NO** |
| Renombrar carpetas | **NO** |
| Modificar archivos fuente de referencia | **NO** |
| Alterar la bóveda o sus controles de privacidad | **NO** |
| Modificar bases de datos, WAL o SHM | **NO** |
| Ejecutar experimentos, simulaciones o entrenamiento | **NO** |
| Crear cambios OpenSpec nuevos | **NO** |
| `git commit`, `git push`, reescritura de historia | **NO** |

### 7.1 Verificación de que la carpeta de referencias no cambió

```
V8\10_RefeConten  →  52 archivos, hashes sin cambios
V9\10_RefeConten  →  52 archivos, hashes sin cambios
Comparación       →  0 diferencias
```

---

## 8. Estado final de Git

```
Rama: master
Último commit: c5773ed "Elimina datos personales reales de las pruebas y anade guarda de privacidad"
Commits de esta actividad: 0
Push: NO ejecutado
Operaciones remotas: NINGUNA
Reescritura de historia: NINGUNA
```

Ningún archivo quedó preparado para commit (`git add`).

---

## 9. Resumen de la actividad

| Criterio de cierre | Estado |
|---|---|
| Todos los agentes conocen la nueva organización documental | **CUMPLE** — `V9\AGENTS.md` creado |
| V9 identificado como repositorio principal | **CUMPLE** |
| V8 identificado como repositorio histórico | **CUMPLE** |
| Las rutas utilizadas corresponden a ubicaciones verificadas | **CUMPLE** — `10_RefeConten` verificado en ambos |
| Referencias antiguas identificadas | **CUMPLE** — 74 identificadas (3 en V9, 71 en V8) |
| Referencias corregidas cuando es seguro | **CUMPLE** — ninguna era segura de corregir; se documenta el motivo |
| No se alteraron datos ni artefactos experimentales | **CUMPLE** — verificado por hash |

### 9.1 Lo que necesita su decisión

1. **El nombre de la carpeta.** El físico es `10_RefeConten`; su notificación dice
   `10_RefCont`. Confirme cuál es el definitivo (§3.2).
2. **Las 3 referencias rotas de V9.** Mi recomendación es dejarlas como registro histórico
   (§6.1). Confirme si prefiere lo contrario.

### 9.2 Lo que NO cambió y por qué importa

**La aplicación V9 y el Sprint 01 no se vieron afectados.** El adaptador lee artefactos ya
procesados, no la fuente Excel, de modo que el cambio de estructura de referencias no toca
ninguna ruta de la plataforma. El servicio en `127.0.0.1:8077` sigue operativo y el
experimento R03 2026-1E sigue disponible y verificado.
