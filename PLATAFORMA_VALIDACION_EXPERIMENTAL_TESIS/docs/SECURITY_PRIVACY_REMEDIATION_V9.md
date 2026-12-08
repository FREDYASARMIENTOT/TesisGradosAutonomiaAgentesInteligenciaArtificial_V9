# SECURITY_PRIVACY_REMEDIATION_V9 — Informe redactado de privacidad

**Proyecto:** `TesisGradosAutonomiaAgentesInteligenciaArtificial_V9`
**Alcance:** árbol versionado e historial Git del repositorio V9
**Fecha UTC:** 2026-12-08
**Estado:** `PUBLICACIÓN BLOQUEADA`
**Política de idioma:** DSH-ES-GLOBAL-001 (español, es-CO)

---

## 0. Regla de redacción de este documento

**Este informe no reproduce ningún valor personal.** Los identificadores se citan
mediante etiquetas (`PII-NOMBRE-1`, `PII-DOC-1`, `PII-NOMBRE-2`) y, cuando hace falta
localizar una ocurrencia, mediante una **huella** no reversible. Un informe sobre una
fuga de datos personales que reprodujera los datos sería una segunda fuga.

---

## 1. Resumen ejecutivo

El repositorio V9 **expone datos personales de dos personas reales** y lo hace en un
repositorio **público** de GitHub. La exposición tiene dos capas:

| Capa | Alcance | Remediable sin reescribir historial |
|---|---|---|
| **Árbol de trabajo (HEAD)** | 1 archivo, 3 identificadores distintos | Sí |
| **Historial (2 commits)** | 8 archivos, ~36 ocurrencias | **No** — requiere reescritura |

El hallazgo central no es que hubiera datos personales en el código: es que **la
herramienta creada para eliminarlos se convirtió en su portador**, y que **dejó de
funcionar en cuanto se limpiara correctamente**. La guarda es un detector de su propia
carga, no del repositorio.

---

## 2. Inventario de exposición

### 2.1 Árbol de trabajo (HEAD = `c5773ed`)

| Archivo | Ubicación | Tipo | Etiqueta | Ocurrencias |
|---|---|---|---|---|
| `scripts/verificar_sin_datos_reales.py` | tupla `SUSTITUCIONES` | nombre de persona + apellido | `PII-NOMBRE-1` | 2 |
| `scripts/verificar_sin_datos_reales.py` | tupla `SUSTITUCIONES` y `PROHIBIDOS` | número de documento | `PII-DOC-1` | 2 |
| `scripts/verificar_sin_datos_reales.py` | tupla `SUSTITUCIONES` | nombre de docente | `PII-NOMBRE-2` | 1 |

**Total: 1 archivo, 5 ocurrencias, 3 identificadores, 2 personas distintas.**

### 2.2 Historial

| Commit | Archivos afectados | Ocurrencias aprox. |
|---|---|---|
| `29b583c` (commit raíz) | 7 | ~31 |
| `c5773ed` (HEAD) | 1 (la guarda) | 5 |

Archivos con PII en `29b583c`:

1. `app/frontend/static/app.js`
2. `docs/06_CONTRATOS_API.md`
3. `scripts/demostracion_integral.py`
4. `scripts/verificar_despliegue_http.py`
5. `tests/integration/test_api.py`
6. `tests/integration/test_modulos_completos.py`
7. `tests/privacy/test_compuerta_privacidad.py` (concentra la mayor parte)

### 2.3 Estado de publicación

```
origin/master = c5773ed   ← contiene PII
HEAD          = c5773ed   ← contiene PII
```

**La PII está publicada.** No es un riesgo potencial: es una exposición en curso. La
limpieza del árbol de trabajo **no** la retira del historial remoto.

### 2.4 Barrido de otros tipos de dato

| Tipo | Presente | Nota |
|---|---|---|
| Nombres de persona | **Sí** — 2 individuos | ver 2.1 y 2.2 |
| Documento de identidad | **Sí** — 1 (+1 derivado en historial) | ver 2.1 |
| Correos | No | sólo direcciones ficticias de ejemplo |
| Teléfonos | No | sin coincidencias |
| Claves, `.env`, `.pem`, `id_rsa` | No | sin coincidencias en el historial |
| Bóveda de seudonimización | No versionada | correcto |
| Objetos colgantes (`git fsck`) | No | sin restos recuperables |
| Ramas ocultas | No | sólo `master` |

---

## 3. Hallazgo nuevo: artefactos de base de datos versionados (N-1)

**Severidad: ALTA.** El `.gitignore` excluye `*.db` y `*.sqlite*`, pero **no** cubre los
archivos auxiliares de SQLite en modo WAL:

| Archivo | Tamaño | Versionado | ¿Cubierto por `.gitignore`? |
|---|---|---|---|
| `data/database/plataforma.db-shm` | 32.768 B | **Sí** | **No** |
| `data/database/plataforma.db-wal` | 4.890.472 B | **Sí** | **No** |

`git check-ignore` devuelve código 1 para ambos: la regla de exclusión **no los alcanza**.

**Verificación realizada:** el archivo `-wal` no es opaco. Contiene texto plano legible
—se contaron 98 sentencias `CREATE TABLE` y el esquema real de tablas como
`evento_auditoria`, `asignacion_particion`, `prediccion` y `resultado_estadistico`—.

**Por qué importa.** La guarda actual descarta los binarios con esta premisa, escrita en
su propio código: *«binario: no puede contener datos personales legibles»*. La premisa es
**falsa**: un WAL de SQLite es texto plano embebido. Existe por tanto una **superficie de
datos versionada que ninguna verificación cubre**.

**Comprobación tranquilizadora:** se verificó que esos dos archivos **no contienen** las
tres PII conocidas. El riesgo es de superficie y de diseño, no una fuga adicional
confirmada.

---

## 4. Causa raíz

### 4.1 El defecto de diseño

La guarda fusiona dos responsabilidades incompatibles:

| Responsabilidad | Qué necesita | Qué produce |
|---|---|---|
| **Detectar** un dato personal | patrones y reglas | saber *si* hay PII |
| **Sanear** el repositorio | los valores reales | saber *cuál* es la PII |

Al fusionarlas, la guarda **necesita los valores reales** para funcionar, y por tanto
**los escribe**. La consecuencia es que el archivo que existe para impedir la fuga es la
fuga.

### 4.2 Las tres fallas encadenadas

**a) Porta lo que vigila.** Las tuplas `SUSTITUCIONES` y `PROHIBIDOS` contienen los
valores personales literales.

**b) Se reescribe a sí misma.** La función principal aplica `write_text` sobre cualquier
archivo versionado que contenga un valor de `SUSTITUCIONES`, **incluida ella misma**.
Ejecutarla produce un archivo modificado en `git status`. Una verificación que modifica
lo verificado no es una verificación.

**c) Se autodestruye.** Al sustituir sus propios literales, la tupla queda como
`("PERSONA SINTETICA DE PRUEBA", "PERSONA SINTETICA DE PRUEBA")`: la sustitución se
vuelve una identidad y la verificación posterior pierde su referencia.

### 4.3 El defecto decisivo: aprueba en vacío

Éste es el hallazgo más importante del informe y **se verificó empíricamente**.

Si se retiran los literales personales del código —es decir, si se hace exactamente lo
que la limpieza exige—, `PROHIBIDOS` queda vacío, el bucle de verificación itera **cero
veces**, no encuentra restos, e imprime:

```
RESULTADO: PASA — no quedan datos personales reales en el repositorio
código de salida: 0
```

**Simulación reproducida:** vaciando ambas tuplas y ejecutando la lógica real de la
guarda, el resultado es `PASA` con código de salida `0`.

**Consecuencia:** la guarda **sólo funciona mientras la PII esté presente en su propio
código**. En el momento en que la limpieza tiene éxito, la guarda se convierte en un
no-op que aprueba cualquier repositorio, incluso uno con datos personales. Un control
que aprueba cuando debería proteger no es un control.

### 4.4 Defectos adicionales detectados

| # | Defecto | Severidad |
|---|---|---|
| 1 | Porta la PII que dice proteger | Crítica |
| 2 | Modifica el repositorio al verificar | Crítica |
| 3 | Aprueba en vacío si se vacían sus listas | Crítica |
| 4 | Sin control positivo ni negativo | Alta |
| 5 | Descarta binarios por lista de extensiones (omite `.db-wal`, `.db-shm`) | Alta |
| 6 | Sólo detecta valores ya conocidos | Alta |
| 7 | No audita secretos, `.env`, bóvedas ni bases de datos | Media |
| 8 | **Imprime el valor prohibido** en el mensaje de error | Media |
| 9 | Sensible a mayúsculas y acentos | Media |

El defecto 8 merece énfasis: cuando la guarda encuentra una violación, **imprime el dato
personal en la salida**. Un informe de fallo se convierte en una reproducción de la fuga.

---

## 5. Remediación propuesta

### 5.1 Principio rector

**Separar detectar de sanear.** La guarda deja de sustituir y pasa a **sólo detectar**.
La corrección de una violación es una acción humana deliberada, no automática.

### 5.2 Diseño

| Aspecto | Actual | Propuesto |
|---|---|---|
| Valores personales en el código | 3 identificadores | **0** |
| Origen de los valores | escritos en el archivo | fuente autorizada, **en memoria** |
| Sin fuente disponible | falla por diseño | **modo degradado declarado** |
| Escribe en el repositorio | **sí** | **no** (solo lectura) |
| Control positivo | la PII real hace de tal | dato **sintético** plantado |
| Control negativo | ausente | presente |
| Cobertura de extensiones | lista negra (omite `.db-wal`) | todas; binario por intento de lectura |
| Texto embebido en binarios | no se revisa | extracción tolerante de cadenas |
| Auditoría de secretos | ausente | presente |
| Mensajes de error | imprimen el valor | sólo **huella** no reversible |

### 5.3 Fuentes autorizadas, en memoria

La guarda obtiene los identificadores desde la bóveda de seudonimización o la fuente
autorizada, **en memoria**, y los usa sólo para escanear. Nunca los imprime, nunca los
persiste, nunca los incorpora a un artefacto. Cuando la fuente no está disponible, opera
en modo degradado con patrones genéricos y **lo declara explícitamente**.

### 5.4 Catálogo de patrones genéricos

| Patrón | Justificación | Falsos positivos | Mitigación |
|---|---|---|---|
| Correo | identificador directo | direcciones de ejemplo | lista blanca de dominios reservados |
| Teléfono móvil colombiano | formato estable | cifras de 10 dígitos | exigir prefijo o separadores |
| Documento 6–10 dígitos | rango de cédula/NIT | **muy alto** | supresores de decimales, notación científica y hashes |
| Nombre propio de dos palabras | único modo de detectar un nombre sin conocerlo | **altísimo en prosa** | **sólo** sobre valores de columnas identificadoras |
| Exclusión por columna | causa raíz de `ADV-R03-01` | ninguno | lista de exclusión obligatoria |

**Hallazgo empírico que dimensiona el problema:** al revisar los números de 6 a 10
dígitos del commit raíz, la gran mayoría resultaron ser **falsos positivos** —
coeficientes numéricos del motor estadístico, hashes, métricas y semillas—. Esto
**refuta** la viabilidad de un detector de documentos basado únicamente en el patrón de
dígitos y **obliga** a los supresores propuestos.

**Nota metodológica:** el control por **exclusión de columnas** es más importante que
cualquier patrón. La fuga histórica `ADV-R03-01` no ocurrió por falta de una expresión
regular, sino porque el perfilador emitió valores de **todas** las columnas sin lista de
exclusión.

---

## 6. Procedimiento de limpieza histórica — NO EJECUTADO

> ### ADVERTENCIA
> **Nada de esta sección se ha ejecutado.** Son comandos preparados para decisión del
> investigador. Requieren **autorización expresa y por escrito**. Toda la operación se
> realiza sobre un **clon de trabajo aislado**, **jamás** sobre el repositorio original.

### 6.1 Preparación

```bash
git clone --no-local https://github.com/FREDYASARMIENTOT/TesisGradosAutonomiaAgentesInteligenciaArtificial_V9.git limpieza_v9
cd limpieza_v9
git log --oneline --all
```

### 6.2 Opción A — `git filter-repo` (recomendada)

```bash
pip install git-filter-repo

# Purgar la guarda que porta la PII
git filter-repo --path PLATAFORMA_VALIDACION_EXPERIMENTAL_TESIS/scripts/verificar_sin_datos_reales.py --invert-paths

# Purgar los artefactos SQLite versionados por error (hallazgo N-1)
git filter-repo --path PLATAFORMA_VALIDACION_EXPERIMENTAL_TESIS/data/database/plataforma.db-wal --invert-paths
git filter-repo --path PLATAFORMA_VALIDACION_EXPERIMENTAL_TESIS/data/database/plataforma.db-shm --invert-paths

# Sustituir los valores literales en todo el historial.
# El archivo de sustituciones se genera DESDE LA BÓVEDA, fuera del repositorio,
# y se destruye al terminar: es material sensible.
git filter-repo --replace-text sustituciones.txt
```

### 6.3 Opción B — `git filter-branch` (alternativa, más lenta)

```bash
git filter-branch --force --index-filter \
  "git rm --cached --ignore-unmatch \
     PLATAFORMA_VALIDACION_EXPERIMENTAL_TESIS/scripts/verificar_sin_datos_reales.py \
     PLATAFORMA_VALIDACION_EXPERIMENTAL_TESIS/data/database/plataforma.db-wal \
     PLATAFORMA_VALIDACION_EXPERIMENTAL_TESIS/data/database/plataforma.db-shm" \
  --prune-empty --tag-name-filter cat -- --all

rm -rf .git/refs/original/
git reflog expire --expire=now --all
git gc --prune=now --aggressive
```

### 6.4 Implicaciones para clones y ramas

| Implicación | Detalle | Acción requerida |
|---|---|---|
| Reescritura de identificadores | ambos commits cambian de hash | todos los clones quedan divergentes |
| Push forzado obligatorio | preferir `--force-with-lease` | coordinar ventana de congelación |
| Clones existentes | **conservan la PII localmente** | deben destruirse y reclonarse |
| Reintroducción | un clon antiguo que haga push **restaura la PII** | revocar accesos; exigir reclonado verificable |
| Ramas remotas | sólo existe `master` | sin riesgo de ramas paralelas |
| Reflog local | conserva los commits anteriores | expirar y recolectar |

### 6.5 Coordinación con GitHub

| Paso | Acción | Motivo |
|---|---|---|
| 1 | Congelar el repositorio y avisar a colaboradores | evitar pushes durante la reescritura |
| 2 | Identificar **forks** | un fork conserva la PII indefinidamente |
| 3 | Cerrar las pull requests abiertas | fijan referencias a commits con PII |
| 4 | Push forzado de la historia reescrita | publicar la versión limpia |
| 5 | **Solicitar a GitHub el recolector de basura** | hasta que GitHub recolecte, los commits siguen accesibles por SHA directo |
| 6 | Invalidar cachés (web, API, contenido crudo) | pueden servir la versión con PII |
| 7 | Rotar secretos | **no aplica**: no se detectaron claves ni `.env` |
| 8 | Verificar en ventana de incógnito | confirmar que la PII ya no es alcanzable |

**El paso 5 es el más frecuentemente omitido y el más decisivo.** Un push forzado no
borra los objetos del servidor: los deja inalcanzables pero **descargables por SHA
directo** hasta que GitHub ejecuta su recolección. Sin esa solicitud, la exposición
continúa.

### 6.6 Verificación posterior

```bash
git log --all --oneline
git grep -i "<token>" $(git rev-list --all)   # debe estar vacío
python PLATAFORMA_VALIDACION_EXPERIMENTAL_TESIS/scripts/verificar_sin_datos_reales.py
git fsck --lost-found                          # sin objetos colgantes
```

---

## 7. Estado del bloqueo de publicación

**La publicación queda BLOQUEADA.** Condiciones para levantarla:

| # | Condición | Estado |
|---|---|---|
| 1 | Retirar la PII del árbol de trabajo | Pendiente de aplicar |
| 2 | Reemplazar la guarda por el diseño de solo lectura con control positivo | Pendiente de aplicar |
| 3 | Retirar los artefactos SQLite del control de versiones y corregir `.gitignore` | Pendiente de aplicar |
| 4 | Verificar que la guarda nueva detecta el control positivo y no aprueba en vacío | Pendiente de aplicar |
| 5 | Decidir y ejecutar la limpieza del historial, con coordinación de GitHub | **Requiere autorización del investigador** |
| 6 | Verificar en incógnito que la PII ya no es alcanzable | Pendiente |

Ninguna condición de este informe autoriza por sí misma una operación destructiva de
historial.

---

## 8. Decisiones del investigador

| ID | Decisión | Consecuencia de no resolverla |
|---|---|---|
| DF-1 | ¿Se autoriza la reescritura del historial? | La PII permanece pública indefinidamente |
| DF-2 | ¿Reescribir el historial o revocar y recrear el repositorio? | La segunda opción es más limpia e invalida enlaces y clones |
| DF-3 | ¿Se notifica a las personas afectadas? | Obligación legal y ética aplicable a datos personales |
| DF-4 | ¿Se solicita la recolección a GitHub y se cierran forks y PR? | Los commits con PII siguen descargables |
| DF-5 | ¿Se aprueba el rediseño de la guarda? | Persiste un control ineficaz |
| DF-6 | ¿Cuál es la ruta autorizada de la fuente y de la bóveda? | La guarda queda permanentemente en modo degradado |
| DF-7 | ¿Se auditan los 17 nombres y 17 documentos de `ADV-R03-01` en el proyecto de origen? | Fuga no contenida fuera de V9 |

---

## 9. Lo que este informe no puede afirmar

- **No** se ha ejecutado ninguna limpieza del historial.
- **No** se ha verificado el contenido de la bóveda de seudonimización: no fue abierta.
- **No** se ha comprobado si existen copias de la PII en servicios de terceros,
  cachés de motores de búsqueda o repositorios derivados.
- **No** se ha auditado el proyecto de origen (V8) más allá de la referencia
  documental a `ADV-R03-01`.
- Los recuentos de ocurrencias en el historial son aproximados: un conteo exacto exige
  reconstruir cada blob, y se optó por no reproducir los valores ni en las herramientas
  de conteo.
