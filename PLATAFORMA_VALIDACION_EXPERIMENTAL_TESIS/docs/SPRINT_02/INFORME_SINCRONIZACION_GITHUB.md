# INFORME DE SINCRONIZACIÓN CON GITHUB — SPRINT 02 / R05

**Proyecto:** `TesisGradosAutonomiaAgentesInteligenciaArtificial_V9`
**Sprint:** `SPRINT_02_R05_DISCERNIMIENTO_CONFIGURABLE`
**Etapa:** ETAPA 7 — CONTROL DE CAMBIOS Y GITHUB
**Fecha UTC:** 2026-12-08
**Idioma:** español de Colombia (es-CO)

> **Regla de verificación aplicada.** La sincronización **no se declara por haber ejecutado
> `git push`**: se comprobó el estado real en el remoto con `git ls-remote`, comparando el hash
> remoto con el local y verificando que ningún archivo sensible llegó a la rama publicada.

---

## 1. Repositorio y remoto

| Elemento | Valor verificado |
|---|---|
| Repositorio local | `D:\Proyectos\TesisGradosAutonomiaAgentesInteligenciaArtificial_V9` |
| Remoto | `origin` |
| **URL verificada** | `https://github.com/FREDYASARMIENTOT/TesisGradosAutonomiaAgentesInteligenciaArtificial_V9.git` |
| Rama de trabajo | `feature/sprint-02-r05-discernimiento-configurable` |
| Rama predeterminada remota | `master` (sin modificar) |
| Autenticación | La ya configurada en el entorno. **No se generó ni solicitó ningún token** |
| Fecha y hora de sincronización | 2026-12-08, hora local de Bogotá |

---

## 2. Estrategia de ramas

El repositorio **no tenía** una rama específica para el Sprint 2: solo existían `master` y
`origin/master`. Se creó la rama indicada por el encargo:

```
feature/sprint-02-r05-discernimiento-configurable
```

**No se trabajó directamente sobre `master`.** La rama principal del remoto permanece intacta en
`c5773ed`, que es el commit con el que estaba sincronizada antes de este sprint.

---

## 3. Commits generados

**Nueve commits**, ordenados por dependencia y con mensajes que describen el cambio real:

| # | Hash | Mensaje |
|---|---|---|
| 1 | `d12a33d` | `chore(sprint-02): organiza control de cambios y excluye Excel locales` |
| 2 | `26b12ea` | `feat(r05): implementa el nucleo general de discernimiento institucional` |
| 3 | `088ffcd` | `feat(r05): anade el perfil de oferta academica, la ejecucion y la exportacion` |
| 4 | `6fcab70` | `test(r05): anade cobertura de aceptacion, regresion y adversarial` |
| 5 | `3bd247a` | `docs(openspec): anade el cambio del Sprint 02 y las especificaciones base` |
| 6 | `cbaae88` | `docs(r05): documenta diagnostico, arquitectura, contrato y auditoria` |
| 7 | `6741e85` | `docs(sprint-02): incorpora documentacion del sprint y del repositorio` |
| 8 | `5e972b5` | `feat(sprint-01): incorpora la consulta del experimento R03 2026-1E` |
| 9 | `03833f9` | `docs(r04): incorpora el reintento de R04 y su cierre documental` |

**Ningún commit vacío. Ningún mensaje afirma una tarea no realizada.** Los commits 8 y 9 declaran
de forma explícita que incorporan trabajo **preexistente** del árbol que no pertenecía a este sprint.

---

## 4. Archivos incluidos

**144 archivos** en el diff total respecto de `master`, agrupados por naturaleza:

| Bloque | Contenido |
|---|---|
| **Núcleo** | `engines/discernment/` (11 módulos) y `engines/trajectory/` (2 módulos) |
| **Perfil y ejecución** | `oferta_contratos.py`, `oferta_reader.py`, `r05_ejecutor.py` |
| **Exportación** | `excel_trayectoria.py`, `r05_exportacion.py` |
| **Migraciones** | `migraciones.py` (verificación de tablas y disparadores) |
| **Pruebas** | `tests/discernment/` y cinco archivos de `tests/experimental/` e `integration/` |
| **Verificación** | `verificar_independencia_dominio.py`, `verificar_nucleo_discernimiento.py` |
| **Especificación** | `openspec/changes/sprint-02-r05-...` (18 especificaciones) y las specs base |
| **Artefactos R05** | Diagnóstico, matriz, arquitectura, contrato y auditoría |
| **Documentación** | `docs/SPRINT_01/`, `docs/SPRINT_02/`, `AGENTS.md`, skills de workspace |
| **Control de versiones** | `.gitignore` y el inventario de control de cambios |
| **Preexistente** | Sprint 1 (adaptador R03, portal, evidencia HTTP) y R04 reintento |

---

## 5. Archivos excluidos de la sincronización

| Categoría | Elementos | Motivo |
|---|---|---|
| **Fuentes académicas** | `10_RefeConten/` — 42 Excel, ZIP y parquet, 42 MB | Contienen nombres y documentos de docentes (datos personales) |
| **Material criptográfico** | `_BOVEDA_R04_REINTENTO01/` — clave `.bin`, tabla `.enc`, metadatos | Bóveda de seudonimización: no se versiona nunca |
| **Exportaciones R05** | `OFERTA_2026_1S_R05_TRAZABILIDAD.xlsx`, `OFERTA_2026_1E_R05_TRAZABILIDAD.xlsx` y sus manifiestos | Entregable local del investigador, regenerable |
| **Base de datos** | `plataforma.db`, `plataforma.db-shm`, `plataforma.db-wal`, `data/` | Estado local de trabajo; el `-wal` contiene texto legible |
| **Cachés y temporales** | `__pycache__/`, `.pytest_cache/`, `scripts/logs/` | Artefactos de ejecución |
| **Figuras generadas** | `artifacts/exports/*.png`, `artifacts/figures/*.png` | Regenerables |

---

## 6. Archivos Excel: cantidad y tratamiento

| Verificación | Comando | Resultado |
|---|---|---|
| Excel versionados **antes** del sprint | `git ls-files "*.xlsx"` | **0** |
| Excel retirados del índice | `git rm --cached` | **0** |
| Excel ignorados ahora | `git check-ignore -v` | **42** (todo `10_RefeConten/`) + **2** exportaciones de R05 |
| Excel en la rama publicada | `git ls-tree -r origin/feature/...` | **0** |

**Cero archivos Excel retirados del índice, porque cero estaban versionados.** Los 44 Excel que
existen en disco (42 fuentes + 2 exportaciones) quedan **ignorados** y **físicamente disponibles**.

**Archivos auxiliares de SQLite sí retirados del índice:** `plataforma.db-shm` (32 KB) y
`plataforma.db-wal`. El `-wal` llegó a tener **4.890.472 bytes** de contenido legible antes de
quedar en 0. Estaban versionados pese a que el Sprint 1 los excluyó en `.gitignore` —porque
`.gitignore` **no excluye archivos ya registrados**—. Se retiraron del índice **conservando las
copias locales**, verificado con `Test-Path` antes y después.

---

## 7. Estado de privacidad

| Comprobación | Método | Resultado |
|---|---|---|
| Excel en la rama publicada | `git ls-tree -r origin/feature/...` | **Ninguno** ✅ |
| **Bóveda real** (`.bin`, `.enc`) en la rama | `git ls-tree` con patrón `\.bin$\|\.enc$` | **Ninguna** ✅ |
| Material cifrado `.enc` en la rama | Idem | **Ninguno** ✅ |
| Archivos `.env` | Búsqueda en el árbol | **No existe** ✅ |
| Claves, tokens o certificados | Búsqueda en el árbol | **Ninguno** ✅ |
| Base de datos en la rama | `git ls-tree -r` | **Ninguna** ✅ |
| Nombres de docentes en artefactos de texto | Barrido de artefactos derivados | **Ninguno** ✅ |
| Nombres de docentes en los Excel | Medición sobre el archivo completo | **21.304 filas** — declarado, no publicado |

### 7.1 Verificación de una coincidencia de patrón

La comprobación automática de patrones de bóveda devolvió **una coincidencia**:
`BATCH3_1_ACTUALIZACION_V2/SPRINT_03_..._R04_REINTENTO_01/scripts/boveda_rt01.py`.

**Se investigó y se descartó como falso positivo.** Es un archivo de **código Python** (5.662 bytes)
que *gestiona* la bóveda, no la bóveda misma. Verificado:

| Comprobación | Resultado |
|---|---|
| Extensión | `.py` — código, no material criptográfico |
| Contiene `import secrets` | Sí: módulo estándar de Python |
| Contiene `secrets.token_bytes(32)` | Sí: **genera** claves en ejecución, no las almacena |
| Cadenas largas entre comillas | **Nombres de campo** (`DPAPI_WINDOW…`), no valores |
| `BEGIN RSA` / `BEGIN PRIVATE` / `PASSWORD` / `API_KEY` | **Ninguno** |
| La bóveda real (`.bin`, `.enc`) en el remoto | **No** |

El patrón `boveda_*` del `.gitignore` capturó el archivo por su prefijo. Es un caso de **guarda más
amplia que el riesgo**, no una fuga: el material criptográfico real permanece en disco, ignorado y
verificado.

**Riesgo declarado y no resuelto:** si algún Excel con datos personales se hubiera versionado en el
**historial anterior**, eliminarlo de la versión actual **no** lo borra del historial. Se verificó
que en el estado actual no hay ninguno, pero **no se reescribió historia** ni se eliminó el
repositorio: esas operaciones exigen una autorización adicional expresa del investigador.

---

## 8. Resultado del push y verificación remota

```
git push -u origin feature/sprint-02-r05-discernimiento-configurable
→ * [new branch]  ... -> feature/sprint-02-r05-discernimiento-configurable
→ EXIT 0
```

**Verificación remota ejecutada después del push** (no se declara por el código de salida):

| Verificación | Comando | Resultado |
|---|---|---|
| La rama existe en remoto | `git ls-remote --heads origin` | `refs/heads/feature/sprint-02-r05-discernimiento-configurable` ✅ |
| Hash remoto = hash local | Comparación directa | `03833f9fd8707566ba98106e8951e2abf5b4e1b8` **idénticos** ✅ |
| Estado de sincronización | `git rev-list --left-right --count` | `0  0` — sincronizado ✅ |
| Archivos sensibles en remoto | `git ls-tree -r origin/feature/...` | **Ninguno** ✅ |
| Archivos publicados | `git ls-tree -r` | **381** archivos |

**URL del pull request sugerida por GitHub** (no se abrió: es decisión del investigador):
`https://github.com/FREDYASARMIENTOT/TesisGradosAutonomiaAgentesInteligenciaArtificial_V9/pull/new/feature/sprint-02-r05-discernimiento-configurable`

---

## 9. Estado final de sincronización

| Elemento | Estado |
|---|---|
| Rama de trabajo | `feature/sprint-02-r05-discernimiento-configurable` |
| Commits publicados | **9** |
| Sincronización local/remoto | **0 adelante, 0 atrás** |
| Rama `master` remota | **Intacta** en `c5773ed` |
| Archivos Excel publicados | **0** |
| Archivos sensibles publicados | **0** |
| Excel disponibles en disco | **44** (42 fuentes + 2 exportaciones) |
| Operaciones destructivas ejecutadas | **Ninguna** |
| Historia reescrita | **No** |

---

## 10. Pendientes y decisiones del investigador

| Pendiente | Naturaleza |
|---|---|
| Abrir o no el pull request hacia `master` | **Decisión del investigador.** No se fusionó nada |
| Historico de Git con posibles Excel | Si existiera, exige autorización adicional para reescribir historia |
| Cambios OpenSpec `r04-...` y `r05-human-institutional-validation` | **No archivados**; se conservaron sin modificar |
| Colisión de la etiqueta «R05» | Dos rondas comparten etiqueta; se mantienen calificadas por decisión previa |

---

## 11. Reproducción

```powershell
cd D:\Proyectos\TesisGradosAutonomiaAgentesInteligenciaArtificial_V9

# Estado y sincronización
git status --short
git branch -vv
git rev-list --left-right --count origin/feature/sprint-02-r05-discernimiento-configurable...HEAD

# Verificación remota
git ls-remote --heads origin
git ls-tree -r --name-only origin/feature/sprint-02-r05-discernimiento-configurable | Select-String '\.xlsx'

# Los Excel siguen en disco
Get-ChildItem '10_RefeConten' -Recurse -Filter *.xlsx | Measure-Object
Get-ChildItem 'BATCH3_1_ACTUALIZACION_V2\SPRINT_02_R05_DISCERNIMIENTO\06_EXPORTACIONES'
```

---

**Fin del informe.** La sincronización está verificada en el remoto: los commits autorizados están
publicados en la rama de trabajo, y ningún archivo Excel, bóveda ni dato personal llegó a GitHub.
