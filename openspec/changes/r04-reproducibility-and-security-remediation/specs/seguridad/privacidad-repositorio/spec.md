# Spec Delta — seguridad/privacidad-repositorio

## Purpose

Garantiza que el repositorio versionado y su historial no expongan datos personales ni
secretos, mediante una guarda verificable que no es ella misma portadora de los datos
que vigila, y mediante un procedimiento de limpieza histórica trazable.

## ADDED Requirements

### Requirement: La guarda no contiene datos personales

La guarda de privacidad MUST NOT contener, en ninguna forma —literal, codificada,
ofuscada, hasheada de forma reversible ni como fragmento parcial— valores que
correspondan a personas reales. Los valores de prueba que utilice SHALL ser
completamente sintéticos y no corresponder a ninguna persona.

#### Scenario: Auditoría estática de la guarda

- **WHEN** se inspecciona el código fuente de la guarda en busca de valores personales
- **THEN** no se encuentra ningún valor que corresponda a una persona real, ni como
  patrón a eliminar ni como dato de ejemplo

#### Scenario: Los fixtures son sintéticos

- **WHEN** una prueba de privacidad necesita un dato personal como caso positivo
- **THEN** utiliza un valor sintético con la forma del dato real, y el repositorio
  puede publicarse sin exponer a ninguna persona

### Requirement: La guarda consulta fuentes autorizadas en memoria

La guarda SHALL obtener los identificadores a buscar desde las fuentes autorizadas
(bóveda de seudonimización o archivo fuente) **en memoria**, y SHALL NOT imprimirlos,
persistirlos, escribirlos en registros ni incorporarlos a ningún artefacto. Si la
fuente autorizada no está disponible, la guarda SHALL seguir operando en modo
degradado y SHALL declarar explícitamente esa degradación.

#### Scenario: Fuente disponible

- **WHEN** la guarda se ejecuta con acceso a una fuente autorizada
- **THEN** lee los identificadores en memoria, los usa para escanear y no expone
  ninguno en su salida ni en archivos

#### Scenario: Fuente no disponible

- **WHEN** la guarda se ejecuta sin acceso a la fuente autorizada
- **THEN** informa que opera en modo degradado y continúa la verificación con los
  patrones genéricos, sin fallar silenciosamente

### Requirement: La guarda es de solo lectura

La guarda MUST NOT modificar, crear ni eliminar archivos dentro del repositorio que
audita. Su ejecución SHALL ser idempotente: ejecutarla repetidamente produce el mismo
resultado y deja el árbol de trabajo inalterado.

#### Scenario: Ejecución sin efectos sobre el árbol

- **WHEN** se ejecuta la guarda sobre un repositorio y luego se inspecciona el estado
  de Git
- **THEN** no aparece ningún archivo modificado, creado ni eliminado

#### Scenario: Ejecuciones sucesivas

- **WHEN** la guarda se ejecuta dos veces consecutivas
- **THEN** ambas ejecuciones producen el mismo veredicto y ninguna altera el
  repositorio

### Requirement: Control positivo y control negativo

La guarda SHALL implementar un control positivo que detecte un dato sintético
plantado deliberadamente, y SHALL fallar si no lo detecta. SHALL implementar además un
control negativo que confirme que el texto inocuo no se marca.

#### Scenario: El control positivo detecta

- **WHEN** se planta un valor sintético con forma de dato personal y se ejecuta la
  guarda
- **THEN** la guarda lo detecta y la verificación falla, señalando la ubicación

#### Scenario: El control negativo no produce falsos positivos

- **WHEN** la guarda se ejecuta sobre un repositorio sin datos personales
- **THEN** no marca texto inocuo y reporta el resultado como conforme

### Requirement: Cobertura de todas las extensiones versionadas

La guarda SHALL escanear todos los archivos versionados que puedan contener texto,
independientemente de su extensión, y SHALL determinar si un archivo es binario
intentando leerlo en lugar de mantener una lista de extensiones.

#### Scenario: Archivo de extensión no listada

- **WHEN** un archivo versionado con extensión inesperada contiene un dato personal
- **THEN** la guarda lo detecta igualmente

### Requirement: Verificación de ausencia de secretos

La guarda SHALL verificar que el árbol versionado no contenga claves, archivos `.env`,
bóvedas de seudonimización, bases de datos ni artefactos de credenciales, y SHALL
fallar si los encuentra.

#### Scenario: Artefacto sensible versionado

- **WHEN** existe en el control de versiones un archivo de credenciales o una bóveda
- **THEN** la guarda lo reporta como violación y la verificación falla

### Requirement: La guarda es condición para publicar

El resultado conforme de la guarda SHALL ser condición necesaria para publicar el
repositorio. La publicación SHALL quedar bloqueada mientras existan datos personales o
secretos en el árbol versionado.

#### Scenario: Publicación bloqueada

- **WHEN** la guarda reporta datos personales o secretos
- **THEN** la publicación no se autoriza y el bloqueo se declara explícitamente

### Requirement: Procedimiento de limpieza histórica documentado

Cuando existan datos personales en commits anteriores, el proyecto SHALL documentar el
procedimiento de limpieza histórica, las implicaciones para clones y ramas
existentes, y las instrucciones de coordinación con GitHub. Ninguna operación
destructiva de historial SHALL ejecutarse sin autorización expresa del investigador.

#### Scenario: PII identificada en el historial

- **WHEN** se identifican datos personales en commits anteriores
- **THEN** se documentan los commits y referencias afectadas, el procedimiento de
  limpieza, el impacto sobre clones y ramas, y la coordinación requerida con GitHub,
  sin ejecutar la limpieza

#### Scenario: Prohibición de operaciones destructivas

- **WHEN** el procedimiento de limpieza requiere reescribir el historial publicado
- **THEN** la operación queda preparada y documentada, y no se ejecuta hasta contar
  con autorización expresa
