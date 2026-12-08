# INVENTARIO DE CONTROL DE CAMBIOS — SPRINT 02 / R05

**Proyecto:** `TesisGradosAutonomiaAgentesInteligenciaArtificial_V9`
**Sprint:** `SPRINT_02_R05_DISCERNIMIENTO_CONFIGURABLE`
**Etapa:** ETAPA 7 — CONTROL DE CAMBIOS Y GITHUB
**Fecha UTC:** 2026-12-08
**Idioma:** español de Colombia (es-CO)

> **Método.** Cada entrada se obtuvo con `git status --short`, `git status --ignored --short`,
> `git ls-files` y lectura directa del árbol. **No se asume** que un cambio haya sido producido por
> el agente de este sprint: se clasifica por su origen verificable y se conserva todo lo
> preexistente.

---

## 1. Estado del repositorio

| Elemento | Valor verificado |
|---|---|
| Repositorio local | `D:\Proyectos\TesisGradosAutonomiaAgentesInteligenciaArtificial_V9` |
| Rama actual | `master` |
| Remoto | `origin` → `https://github.com/FREDYASARMIENTOT/TesisGradosAutonomiaAgentesInteligenciaArtificial_V9.git` |
| Rama remota | `origin/master` (predeterminada) |
| Sincronización | **0 adelante, 0 atrás** (`git rev-list --left-right --count`) |
| Último commit local | `c5773ed` — «Elimina datos personales reales de las pruebas y anade guarda de privacidad» |
| Archivos con cambios | **8 modificados** + **47 no versionados** |
| **Archivos Excel versionados** | **0** (`git ls-files "*.xlsx"` vacío) |
| Commits de este sprint | **0** (hasta esta etapa) |

---

## 2. Clasificación de los cambios

### 2.1 `CAMBIO_SPRINT_02` — producidos por este sprint

**Núcleo del algoritmo:**

| Ruta | Naturaleza |
|---|---|
| `PLATAFORMA_.../engines/discernment/` | Núcleo general de discernimiento (11 módulos) |
| `PLATAFORMA_.../engines/trajectory/` | Catálogo de etapas y derivación de trayectoria |
| `PLATAFORMA_.../app/services/oferta_contratos.py` | Perfil de dominio `R05_OFERTA_ACADEMICA` |
| `PLATAFORMA_.../app/services/oferta_reader.py` | Adaptador de solo lectura de las fuentes |
| `PLATAFORMA_.../app/services/r05_ejecutor.py` | Ejecutor del caso de estudio |
| `PLATAFORMA_.../app/services/excel_trayectoria.py` | Exportación con `ETAPA_TRAYECTORIA` |
| `PLATAFORMA_.../app/services/r05_exportacion.py` | Exportación del caso de estudio |

**Verificación y pruebas:**

| Ruta | Naturaleza |
|---|---|
| `PLATAFORMA_.../tests/discernment/` | 277 pruebas del núcleo |
| `PLATAFORMA_.../tests/experimental/test_oferta_adaptador.py` | 33 pruebas del adaptador |
| `PLATAFORMA_.../tests/experimental/test_trayectoria_etapas.py` | 19 pruebas de etapas |
| `PLATAFORMA_.../tests/experimental/test_excel_trayectoria.py` | 19 pruebas de exportación |
| `PLATAFORMA_.../tests/experimental/test_r05_ejecutor.py` | 19 pruebas del ejecutor |
| `PLATAFORMA_.../tests/experimental/test_r05_exportacion.py` | 22 pruebas de exportación R05 |
| `PLATAFORMA_.../tests/integration/test_esquema_verificacion.py` | 9 pruebas de esquema |
| `PLATAFORMA_.../scripts/verificar_independencia_dominio.py` | Verificación intensional del núcleo |
| `PLATAFORMA_.../scripts/verificar_nucleo_discernimiento.py` | Verificación de cierre del núcleo |

**Especificación y documentación:**

| Ruta | Naturaleza |
|---|---|
| `openspec/changes/sprint-02-r05-discernimiento-configurable/` | Cambio OpenSpec completo (18 especificaciones) |
| `BATCH3_1_ACTUALIZACION_V2/SPRINT_02_R05_DISCERNIMIENTO/` | Artefactos de R05 (excepto los Excel) |
| `.gitignore` | Sección nueva de exclusión de Excel, bóveda y datos |
| `PLATAFORMA_.../app/backend/migraciones.py` | Verificación de tablas y disparadores |

### 2.2 `CAMBIO_PREEXISTENTE` — ya estaban en el árbol antes de este sprint

**Se conservan sin descartar ni sobrescribir.**

| Ruta | Origen declarado |
|---|---|
| `AGENTS.md` | Instrucciones de workspace del repositorio |
| `openspec/changes/archive/2026-12-08-sprint-01-localhost-r03-2026-1e/` | Sprint 1, archivado |
| `openspec/specs/{estadistica,experimentacion,infraestructura,interfaz,verificacion}/` | 43 requisitos promovidos del Sprint 1 |
| `openspec/changes/r04-reproducibility-and-security-remediation/` | Cambio R04, **no archivado** |
| `openspec/changes/r05-human-institutional-validation/` | Cambio de validación humana, **no archivado** |
| `PLATAFORMA_.../app/api/schemas_r03.py` | Sprint 1 |
| `PLATAFORMA_.../app/frontend/static/app_r03.js` | Sprint 1 |
| `PLATAFORMA_.../app/services/r03_query.py`, `r03_reader.py` | Sprint 1 |
| `PLATAFORMA_.../tests/integration/test_sprint01_r03_localhost.py` | 84 pruebas del Sprint 1 |
| `PLATAFORMA_.../scripts/{start,stop,status}_local.ps1` | Arranque local del Sprint 1 |
| `PLATAFORMA_.../scripts/generar_*.py`, `verificar_sprint01_http.py` | Evidencia del Sprint 1 |
| `PLATAFORMA_.../docs/SPRINT_01/` | 9 documentos del Sprint 1 |
| `PLATAFORMA_.../docs/{CIERRE_Y_ENMIENDA_R04,DECISIONES_PENDIENTES_V9,...}.md` | Documentación previa |
| `PLATAFORMA_.../artifacts/audit/verificacion_sprint01_http.json` | Evidencia HTTP del Sprint 1 |
| `.agents/skills/discernimiento-institucional-recursivo/` | Skill de workspace |
| `PLATAFORMA_.../docs/SKILLS/` | Documentación de skills |

**Archivos modificados preexistentes:**

| Ruta | Estado |
|---|---|
| `PLATAFORMA_.../CHANGELOG.md` | Modificado antes del sprint; se conserva |
| `PLATAFORMA_.../app/backend/main.py` | Modificado en el Sprint 1; se conserva |
| `PLATAFORMA_.../app/frontend/static/estilos.css` | Idem |
| `PLATAFORMA_.../app/frontend/templates/index.html` | Idem |
| `.gitignore` | Modificado antes (reglas de `-wal`/`-shm`); **se extendió**, no se reemplazó |

### 2.3 `ARCHIVO_HISTORICO` — evidencia histórica, no se modifica

| Ruta | Naturaleza |
|---|---|
| `BATCH3_1_ACTUALIZACION_V2/SPRINT_03_SIMULACION_CORP_2026-1S_R04_REINTENTO_01/` | R04 reintento (V9), 135/135 hashes verificados |
| `_BOVEDA_R04_REINTENTO01/` | **Bóveda criptográfica. EXCLUIDA de Git.** |
| Referencias de R01–R04 en V8 | Fuera de este repositorio; solo lectura |

### 2.4 `ARCHIVO_GENERADO` — reproducibles desde el código

| Ruta | Motivo de exclusión |
|---|---|
| `PLATAFORMA_.../artifacts/exports/*.xlsx` | Exportaciones de R05, regenerables |
| `BATCH3_.../06_EXPORTACIONES/*.xlsx` | Idem |
| `PLATAFORMA_.../artifacts/figures/*.png` | Figuras generadas |
| `__pycache__/`, `.pytest_cache/` | Cachés de ejecución |

### 2.5 `DATO_LOCAL_NO_VERSIONABLE` — excluidos del control de versiones

| Ruta | Contenido | Motivo |
|---|---|---|
| `10_RefeConten/` | **42 Excel + ZIP + parquet (42 MB)** | Fuentes académicas con nombres de docentes |
| `data/` | `plataforma.db` (266 KB) | Base de datos local de trabajo |
| `PLATAFORMA_.../data/database/` | `plataforma.db`, `-wal`, `-shm` | Estado de la base; el `-wal` contiene texto legible |
| `BATCH3_.../06_EXPORTACIONES/*.xlsx` | Exportaciones de R05 | Entregable local del investigador |

### 2.6 `ARCHIVO_SENSIBLE` — nunca deben versionarse

| Ruta | Naturaleza | Estado |
|---|---|---|
| `_BOVEDA_R04_REINTENTO01/boveda_claves_rt01.bin` | Clave de seudonimización | **Ignorado** ✅ |
| `_BOVEDA_R04_REINTENTO01/TABLA_CORRESPONDENCIA_RT01.json.enc` | Tabla de correspondencia cifrada | **Ignorado** ✅ |
| `_BOVEDA_R04_REINTENTO01/boveda_claves_rt01_meta.json` | Metadatos de la bóveda | **Ignorado** ✅ |
| `10_RefeConten/**/*.xlsx` | Fuentes con datos personales de docentes | **Ignorado** ✅ |
| `.env` | No existe en el árbol | Comprobado |

**Verificación de ausencia de secretos:** `.env`, claves, tokens, certificados y credenciales
**no están presentes** en el árbol ni preparados para commit. La comprobación se ejecutó con
`git check-ignore` y `git status --cached`.

### 2.7 `ARCHIVO_TEMPORAL`

| Ruta | Estado |
|---|---|
| `scripts/logs/` | Ya excluido por regla previa del `.gitignore` |
| `*.db-shm`, `*.db-wal` | Ya excluidos por reglas previas |

### 2.8 `REQUIERE_REVISION` — pendientes de decisión del investigador

| Elemento | Situación |
|---|---|
| `openspec/changes/r04-reproducibility-and-security-remediation/` | **No archivado**, 65 tareas sin marcar |
| `openspec/changes/r05-human-institutional-validation/` | **No archivado**, tareas `[BLOQUEADA]` por `DP-12` |
| Colisión de la etiqueta «R05» | Existen dos «R05»: discernimiento (este sprint) y validación humana. **Decisión del investigador:** mantener ambos calificados |
| Excel en el historial de Git | **Riesgo declarado:** si algún Excel con datos personales se versionó en el pasado, eliminarlo de la versión actual **no** lo borra del historial. No se reescribe historia sin autorización adicional |

---

## 3. Modificación del `.gitignore`

**No se reemplazó el contenido.** Se **añadieron cuatro secciones** identificadas al final,
preservando íntegras las reglas previas (Python, datos generados, `-wal`/`-shm`, logs, entornos).

| Sección añadida | Patrones |
|---|---|
| Archivos Excel locales y fuentes de datos | `*.xlsx`, `*.xls`, `*.xlsm` |
| Material de referencia documental | `10_RefeConten/` |
| Material criptográfico y de seudonimización | `_BOVEDA_*/`, `*.enc`, `boveda_*.bin`, `boveda_*_meta.json` |
| Datos locales y exportaciones generadas | `data/`, `.../data/database/`, `artifacts/exports/*.xlsx`, `*_TRAZABILIDAD.xlsx` |

**Verificación de efectividad** (no basta con escribir la regla):

```
git check-ignore -v "10_RefeConten/data 25-26/data 26/Oferta academica por 2026-1S.xlsx"
  → .gitignore:53:10_RefeConten/

git check-ignore -v "_BOVEDA_R04_REINTENTO01/boveda_claves_rt01.bin"
  → .gitignore:60:_BOVEDA_*/

git check-ignore -v "data/database/plataforma.db"
  → .gitignore:70:data/

git status --ignored --short
  → !! 10_RefeConten/
  → !! BATCH3_.../06_EXPORTACIONES/OFERTA_2026_1E_R05_TRAZABILIDAD.xlsx
  → !! BATCH3_.../06_EXPORTACIONES/OFERTA_2026_1S_R05_TRAZABILIDAD.xlsx
  → !! PLATAFORMA_.../data/database/plataforma.db
```

**Efecto medido:** el estado pasó de **55** a **52** líneas; `10_RefeConten/`, `_BOVEDA_*` y `data/`
desaparecieron del listado de no versionados.

**Los archivos Excel permanecen físicamente en disco.** No se eliminó, movió ni copió ninguno. La
aplicación los sigue leyendo desde su ruta local: la ejecución completa del algoritmo sobre ambas
fuentes se realizó **después** de aplicar la regla, y su hash final es idéntico al inicial.

---

## 4. Archivos Excel que ya estaban versionados

```
git ls-files "*.xlsx"   →  (sin resultados)
```

**Cero archivos Excel estaban registrados en Git.** Por tanto:

- No se ejecutó ningún `git rm --cached`.
- No hay ningún Excel que retirar del índice.
- **No hay riesgo de eliminar un Excel de la versión sincronizada**, porque ninguno estaba
  versionado.

**Advertencia declarada:** esto se verificó sobre el **estado actual del índice**, no sobre el
historial completo. Si un Excel con datos personales hubiera existido en un commit anterior, seguiría
en el historial. **No se reescribe historia**: se informa el riesgo y se deja a decisión del
investigador.

---

## 5. Estado final del control de cambios

| Verificación | Resultado |
|---|---|
| `git status --short` clasificado | ✅ 55 entradas clasificadas en 8 categorías |
| Ningún Excel preparado para commit | ✅ `git diff --cached --name-only` sin `.xlsx` |
| Ningún secreto en el árbol | ✅ Sin `.env`, claves ni credenciales |
| Bóveda excluida | ✅ Verificado con `git check-ignore` |
| Cambios preexistentes conservados | ✅ No se descartó ni sobrescribió ninguno |
| Limpieza destructiva ejecutada | **Ninguna**: sin `git clean -fd`, `reset --hard`, `checkout -- .` ni `restore .` |
| Fuentes Excel en disco | ✅ Intactas, hash idéntico |
| Exportaciones de R05 en disco | ✅ Disponibles localmente, ignoradas por Git |

---

## 6. Reproducción

```powershell
cd D:\Proyectos\TesisGradosAutonomiaAgentesInteligenciaArtificial_V9

# Estado y clasificación
git status --short
git status --ignored --short
git ls-files "*.xlsx"                 # debe estar vacío
git rev-list --left-right --count origin/master...master

# Verificación de las reglas de exclusión
git check-ignore -v "10_RefeConten/data 25-26/data 26/Oferta academica por 2026-1S.xlsx"
git check-ignore -v "_BOVEDA_R04_REINTENTO01/boveda_claves_rt01.bin"
git check-ignore -v "data/database/plataforma.db"

# Confirmación de que la fuente sigue intacta tras todo el trabajo
Get-FileHash '10_RefeConten\data 25-26\data 26\Oferta academica por 2026-1S.xlsx' -Algorithm SHA256
# Esperado: 47d76e679735f7e3c2e0b7470a3ea5e1eb4a4b61600ed8490800f6268846e1b0
```

---

**Fin del inventario.** Todo cambio queda clasificado, los archivos sensibles quedan excluidos y
verificados, y ningún archivo Excel se incorpora al control de versiones.
