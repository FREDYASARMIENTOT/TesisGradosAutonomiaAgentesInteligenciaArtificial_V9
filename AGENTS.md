# AGENTS.md — Instrucciones de workspace del repositorio V9

**Repositorio:** `D:\Proyectos\TesisGradosAutonomiaAgentesInteligenciaArtificial_V9`
**Aplicación:** `PLATAFORMA_VALIDACION_EXPERIMENTAL_TESIS`
**Idioma operativo:** español (es-CO)

> Estas instrucciones aplican a **todos** los agentes que trabajen en este repositorio:
> agente principal, subagentes y procesos automatizados. Un agente que delegue una tarea
> debe transmitir estas reglas en el propio encargo: no se heredan por el hecho de ser hijo.

---

## 1. Organización de repositorios

| Repositorio | Rol | Uso |
|---|---|---|
| **V9** (`..._V9`) | **Repositorio de trabajo vigente** | Todo el trabajo nuevo ocurre aquí |
| **V8** (`..._V8`) | **Fuente histórica de consulta** | Antecedentes, artefactos históricos, comparación de resultados |

**V9 es el repositorio principal. V8 se consulta, no se modifica.**

---

## 2. Material documental de referencia

> El material documental de referencia de la tesis se encuentra organizado en la carpeta
> **`10_RefeConten`** del repositorio que corresponda. V9 es el repositorio de trabajo
> vigente. V8 es una fuente histórica de consulta. **Antes de utilizar cualquier ruta,
> verifica que exista físicamente.** No utilices nombres anteriores ni presupongas
> ubicaciones antiguas.

### 2.1 Rutas verificadas

| Recurso | Ruta verificada |
|---|---|
| Referencias en V9 | `D:\Proyectos\TesisGradosAutonomiaAgentesInteligenciaArtificial_V9\10_RefeConten` |
| Referencias en V8 | `D:\Proyectos\TesisGradosAutonomiaAgentesInteligenciaArtificial_V8\10_RefeConten` |
| Fuente del experimento R03 2026-1E | `V8\10_RefeConten\data 25-26\data 26\Oferta academica por 2026-1E.xlsx` |

### 2.2 Advertencia sobre el nombre de la carpeta

El nombre físico comprobado es **`10_RefeConten`** (de «Referencias y Contenido»), **no**
`10_RefCont`. Una notificación previa del investigador mencionó `10_RefCont`.

**Regla:** usa `10_RefeConten`, que es el nombre que existe en disco. **No renombres la
carpeta.** Si encuentras una discrepancia de nombre, infórmala al investigador y usa la
ruta real comprobada.

### 2.3 Reglas de rutas

1. **Verifica antes de usar.** Toda ruta debe comprobarse con `Test-Path -LiteralPath` antes
   de leerla. No presupongas que una ruta existe porque existía antes.
2. **Comprueba el nombre físico real** con PowerShell cuando haya duda. El Explorador de
   Windows puede mostrar nombres truncados.
3. **No uses rutas antiguas** sin verificar. La ruta `V8\RefeConten` (sin el prefijo `10_`)
   **ya no existe**.
4. **No crees carpetas duplicadas** para resolver una referencia desactualizada. Si una ruta
   no existe, es un hallazgo que se informa, no un problema que se resuelva duplicando
   datos.
5. **No copies ni sincronices** `10_RefeConten` entre repositorios. La copia ya existe y
   está verificada como idéntica.
6. **No confundas** la carpeta de referencias documentales con las carpetas de experimentos,
   auditorías, bóvedas o entregables.

---

## 3. Protección del material histórico

1. **No modifiques artefactos sellados.** Los resultados experimentales están sellados con
   hash SHA-256 y su verificación es una garantía. Cambiar un byte rompe el sello y con él
   la trazabilidad.
2. **No reescribas rutas en scripts de rondas ya ejecutadas.** Un script histórico registra
   cómo se produjo un resultado. Reescribir su ruta destruye esa evidencia.
3. **No alteres la bóveda** de seudonimización ni sus controles de privacidad.
4. **No modifiques** bases de datos, archivos `-wal` ni `-shm`.
5. **No ejecutes** experimentos, simulaciones ni procesos de entrenamiento sin instrucción
   explícita.

---

## 4. Restricciones de Git

Sin autorización expresa del investigador, **no ejecutes**:

- `git commit`
- `git push`
- Reescritura de historia (`filter-branch`, `filter-repo`, `rebase` sobre lo publicado)
- Cualquier operación destructiva o remota

El trabajo permanece en el árbol de trabajo. La publicación es una decisión del
investigador, no del agente.

---

## 5. Rutas de la aplicación

| Recurso | Ruta |
|---|---|
| Aplicación | `V9\PLATAFORMA_VALIDACION_EXPERIMENTAL_TESIS` |
| URL local | `http://127.0.0.1:8077` |
| Iniciar | `.\scripts\start_local.ps1` |
| Detener | `.\scripts\stop_local.ps1` |
| Estado | `.\scripts\status_local.ps1` |
| Cambio OpenSpec del Sprint 01 | `openspec\changes\archive\2026-12-08-sprint-01-localhost-r03-2026-1e` |
| Especificaciones base | `openspec\specs\**` |
| Documentos del Sprint 01 | `PLATAFORMA_VALIDACION_EXPERIMENTAL_TESIS\docs\SPRINT_01\` |
| Propuesta del Sprint 02 | `PLATAFORMA_VALIDACION_EXPERIMENTAL_TESIS\docs\SPRINT_02\` |

### 5.1 Sobre el experimento R03 2026-1E

El experimento reside en V8 y se accede **exclusivamente en modo lectura**:

```
V8\BATCH3_1_ACTUALIZACION_V2\SPRINT_03_SIMULACION_CORP_2026-1E_R02
```

La aplicación lo localiza por evidencia convergente —identificador de corrida, periodo,
origen del escenario, artefactos esenciales—, **no** por el nombre de la carpeta. La ruta
puede sustituirse con la variable de entorno `PLATAFORMA_R03`.

**No confundir** con `SPRINT_03_SIMULACION_CORP_2026-1S_R04`, que está en V9 pero es del
periodo **2026-1S**.

---

## 6. Reglas de trabajo

1. **Idioma:** documentación, comentarios nuevos, informes y mensajes en español (es-CO).
   No traduzcas identificadores de código, rutas, claves JSON ni comandos.
2. **Privacidad:** no incorpores datos personales a artefactos, registros ni documentación.
   La guarda de privacidad es condición para publicar.
3. **Lo ausente se declara:** usa `NO_DISPONIBLE_EN_R03` para un dato que no existe. Nunca
   completes con un valor inferido: un cero donde no hay dato es una afirmación falsa.
4. **Evidencia sobre afirmación:** una prueba que termina sin ejecutar su aserción no cuenta
   como superada. Un endpoint que responde 200 sin contenido no está verificado.
5. **No dupliques lógica:** reutiliza el motor estadístico y las utilidades existentes.
6. **Consulta antes de crear:** inspecciona si la funcionalidad ya existe antes de
   construirla.

---

## 7. Estado del trabajo

| Elemento | Estado |
|---|---|
| Sprint 01 — `SPRINT_01_LOCALHOST_R03_2026_1E` | **CERRADO** · `SPRINT_01_COMPLETADO` |
| Cambio OpenSpec del Sprint 01 | Validado y archivado · 43 requisitos promovidos a specs base |
| Pruebas | 434 pasan, 0 fallan |
| Sprint 02 — `SPRINT_02_CONFIGURABLE_AGENT_WORKFLOWS` | **PROPUESTO, NO IMPLEMENTADO** |
| Commits | 0 |
