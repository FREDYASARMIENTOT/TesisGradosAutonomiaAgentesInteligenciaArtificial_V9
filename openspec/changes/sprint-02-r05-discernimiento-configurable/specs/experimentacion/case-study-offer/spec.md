# Spec Delta

## Purpose

Define el perfil especializado `R05_OFERTA_ACADEMICA` que adapta el motor general de
discernimiento al contenido de oferta académica de pregrado y posgrado, declarando el nivel
académico derivado con evidencia y sin fabricar conjuntos que la fuente no provee.

## ADDED Requirements

### Requirement: Adaptador de entrada de oferta académica

El sistema SHALL leer las fuentes de oferta académica en modo de solo lectura y en memoria,
identificando la estructura real de cada archivo —archivo, hoja, fila de encabezado, columnas,
periodo, registros y unidades académicas— sin presuponer nombres, hojas ni ubicaciones.

#### Scenario: Localización de una fuente por evidencia

- **GIVEN** una fuente autorizada de oferta académica
- **WHEN** el adaptador la carga
- **THEN** el sistema identifica la hoja y la fila de encabezado por su contenido
- **AND** registra el hash SHA-256 del archivo antes y después de la lectura

#### Scenario: Fuente declarada que no existe

- **GIVEN** una fuente requerida por el caso de estudio que no existe en disco
- **WHEN** el adaptador intenta cargarla
- **THEN** el sistema informa exactamente cuál falta
- **AND** no la sustituye por otro periodo ni la fabrica

### Requirement: Protección del archivo fuente

El sistema SHALL tratar los archivos fuente de oferta académica como material de solo lectura y
MUST NOT modificar, reordenar ni sobrescribir su contenido.

#### Scenario: Exportación de resultados

- **GIVEN** una fuente autorizada procesada
- **WHEN** el sistema genera la salida
- **THEN** escribe un archivo nuevo y conserva el original sin cambios
- **AND** verifica que el hash del original permanece idéntico

#### Scenario: Intento de escritura sobre la fuente

- **WHEN** cualquier operación intenta escribir en el archivo fuente
- **THEN** el sistema la rechaza
- **AND** registra el intento

### Requirement: Derivación declarada del nivel académico

El sistema SHALL determinar el nivel académico de cada registro mediante evidencia observable de
la fuente, y SHALL declarar de forma explícita y visible que el nivel es derivado cuando la fuente
no lo provea como campo propio.

#### Scenario: Fuente sin columna de nivel académico

- **GIVEN** una fuente que no contiene una columna de nivel académico
- **WHEN** el sistema clasifica los registros
- **THEN** deriva el nivel a partir de la evidencia observable disponible
- **AND** declara en todo artefacto que el nivel es derivado, con la regla aplicada

#### Scenario: Conjunto que la fuente no provee

- **GIVEN** que la fuente no provee un conjunto declarado en el diseño del caso de estudio
- **WHEN** el sistema construye las particiones
- **THEN** declara ese conjunto como `NO_DISPONIBLE` con su motivo
- **AND** no genera un archivo que aparente contenerlo

### Requirement: Reglas comunes y específicas por nivel académico

El sistema SHALL distinguir las reglas de discernimiento comunes a todo el contenido de las reglas
específicas de cada nivel académico, y MUST NOT suponer que niveles distintos comparten estructura
o reglas.

#### Scenario: Regla aplicable a un solo nivel

- **GIVEN** una regla declarada como específica de un nivel académico
- **WHEN** el motor evalúa un registro de otro nivel
- **THEN** el sistema no le aplica esa regla
- **AND** registra qué reglas se aplicaron

#### Scenario: Regla común a todos los niveles

- **GIVEN** una regla declarada como común
- **WHEN** el motor evalúa registros de cualquier nivel
- **THEN** la aplica de forma uniforme
- **AND** conserva la misma referencia de regla

### Requirement: Determinación de la unidad de análisis

El sistema SHALL determinar la unidad de análisis del caso de estudio por evidencia y SHALL
declarar la correspondencia entre cada fila de la fuente y su unidad procesada.

#### Scenario: Correspondencia entre fila y unidad

- **GIVEN** un registro de la fuente que pertenece a una unidad de análisis
- **WHEN** el sistema lo procesa
- **THEN** la fila queda asociada a exactamente una unidad
- **AND** es posible reconstruir esa correspondencia desde el portal

#### Scenario: Correspondencia ambigua

- **GIVEN** un registro cuya relación con una unidad no puede establecerse con evidencia
- **WHEN** el sistema intenta asociarlo
- **THEN** lo declara ambiguo y no le propaga un estado de trayectoria
- **AND** no inventa su recorrido

### Requirement: Protección de datos personales en el perfil de oferta

El sistema SHALL aplicar seudonimización con HMAC-SHA256 antes de que cualquier identificador
personal abandone la memoria, y MUST NOT incorporar nombres ni documentos a artefactos, registros
o archivos de salida.

#### Scenario: Procesamiento de un registro con docente

- **GIVEN** un registro que contiene el nombre y el documento de un docente
- **WHEN** el sistema lo procesa
- **THEN** sustituye la identidad por su seudónimo antes de persistir cualquier artefacto
- **AND** ningún nombre ni documento aparece en la salida

#### Scenario: Ausencia de docente

- **GIVEN** un registro cuya fuente no informa docente
- **WHEN** el sistema lo procesa
- **THEN** lo representa con un token de ausencia explícito y distinto de cualquier seudónimo
- **AND** no lo trata como una identidad
