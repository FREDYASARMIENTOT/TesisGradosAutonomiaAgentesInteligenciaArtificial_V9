# Spec Delta

## Purpose

Define la trayectoria de discernimiento de contenido institucional como una secuencia de fases
configurables que conserva, para cada unidad evaluada, una explicación reconstruible de cómo se
llegó a su resultado, separando hecho observado, inferencia, probabilidad, incertidumbre y
decisión humana.

## ADDED Requirements

### Requirement: Fases de preparación del contenido

El sistema SHALL ejecutar, como primeras fases del discernimiento, la recepción del contenido, su
identificación y delimitación, la validación de la fuente, la seudonimización y protección, el
perfilamiento y calidad de datos, y la determinación de la unidad de análisis.

#### Scenario: Preparación completa del contenido

- **GIVEN** un contenido recibido con su fuente declarada
- **WHEN** el sistema ejecuta las fases de preparación
- **THEN** registra el resultado de cada fase con su evidencia
- **AND** la unidad de análisis queda determinada antes de continuar

### Requirement: Fases de análisis del contenido

El sistema SHALL ejecutar, tras la preparación, la recuperación de contexto, la extracción de
evidencias, la identificación de fuentes y procedencia, el contraste de evidencias, la detección de
contradicciones y la interpretación del contenido.

#### Scenario: Extracción y contraste de evidencias

- **GIVEN** una unidad de análisis con su contexto recuperado
- **WHEN** el sistema ejecuta las fases de análisis
- **THEN** extrae las evidencias con su procedencia y las contrasta
- **AND** registra las contradicciones detectadas con sus referencias

### Requirement: Fases de decisión y cierre

El sistema SHALL ejecutar, tras el análisis, el discernimiento, la estimación de probabilidad y de
incertidumbre, la calibración, la evaluación CORP, la revisión humana cuando esté configurada, el
dictamen, la devolución y ajuste, la revalidación, el cierre y la publicación o disposición final.

#### Scenario: Dictamen y cierre

- **GIVEN** una unidad cuyo discernimiento y calibración se completaron
- **WHEN** el sistema alcanza las fases de decisión y cierre
- **THEN** registra el dictamen con su justificación y su estado de cierre
- **AND** la disposición final queda declarada explícitamente

#### Scenario: Fase habilitada en el workflow

- **GIVEN** un workflow que habilita una fase
- **WHEN** la unidad de análisis alcanza esa fase
- **THEN** el sistema la ejecuta y registra su resultado con su evidencia

#### Scenario: Fase deshabilitada en el workflow

- **GIVEN** un workflow que deshabilita una fase
- **WHEN** la unidad de análisis alcanza ese punto
- **THEN** el sistema registra la omisión como `NO_APLICA` con su justificación
- **AND** no presenta esa fase como ejecutada

### Requirement: Ejecución selectiva de fases

El sistema SHALL permitir que un workflow habilite o deshabilite cada fase, de modo que no todas
las fases se ejecuten en todos los casos, y SHALL registrar toda omisión con su justificación.

#### Scenario: Workflow que omite la revisión humana

- **GIVEN** un workflow sin intervención humana configurada
- **WHEN** una unidad completa su recorrido
- **THEN** el sistema registra la fase de revisión humana como `NO_APLICA`
- **AND** conserva la justificación de la omisión

#### Scenario: Fase no disponible por falta de datos

- **GIVEN** una unidad sin los datos que una fase requiere
- **WHEN** el recorrido alcanza esa fase
- **THEN** el sistema la registra como `NO_DISPONIBLE`
- **AND** conserva el motivo y continúa según lo configurado

### Requirement: Salida de discernimiento con identificación y procedencia

El sistema SHALL almacenar, por cada salida de discernimiento, el contenido evaluado, la unidad de
análisis, la fuente, las referencias de evidencia, el hash de los artefactos, la regla aplicada, la
skill utilizada, el rol ejecutor, el agente responsable, el modelo y la versión de configuración.

#### Scenario: Consulta del detalle de una salida

- **WHEN** el usuario abre el detalle de una salida de discernimiento
- **THEN** el sistema muestra todos los campos de trazabilidad de esa salida
- **AND** permite seguir la referencia hasta el artefacto que la respalda

#### Scenario: Elemento de procedencia ausente

- **GIVEN** una salida cuyo registro no declara la regla aplicada
- **WHEN** el usuario consulta ese elemento
- **THEN** el sistema lo declara no disponible con su motivo
- **AND** no lo completa con un valor inferido

### Requirement: Salida de discernimiento con interpretación y resultado

El sistema SHALL almacenar, por cada salida de discernimiento, la interpretación, los argumentos a
favor, los argumentos en contra, las contradicciones, el nivel de suficiencia, la probabilidad, la
incertidumbre, el estado de discernimiento, la decisión y la justificación.

#### Scenario: Argumentos en contra presentes

- **GIVEN** una salida cuyas evidencias admiten objeción
- **WHEN** se consulta esa salida
- **THEN** el sistema muestra los argumentos en contra registrados
- **AND** no los omite por no favorecer la decisión

#### Scenario: Nivel de suficiencia declarado

- **GIVEN** una salida cuya evidencia resulta insuficiente
- **WHEN** se consulta esa salida
- **THEN** el sistema declara el nivel de suficiencia y su estado
- **AND** no la presenta como una decisión sustentada


### Requirement: Distinción entre evidencia ausente y evidencia negativa

El sistema SHALL diferenciar la ausencia de información de la evidencia negativa, y MUST NOT
considerar que la falta de información demuestra falsedad o incumplimiento.

#### Scenario: Registro sin el campo requerido

- **GIVEN** un registro cuya fuente no informa un campo requerido
- **WHEN** el motor evalúa ese campo
- **THEN** el sistema lo clasifica como evidencia ausente
- **AND** no lo convierte en un incumplimiento institucional

#### Scenario: Evidencia que contradice el enunciado

- **GIVEN** una evidencia que contradice explícitamente lo afirmado
- **WHEN** el motor evalúa esa evidencia
- **THEN** el sistema la clasifica como evidencia negativa
- **AND** la distingue de la simple ausencia

### Requirement: Separación de las naturalezas de conclusión

El sistema SHALL distinguir en toda conclusión entre hecho observado, evidencia documentada,
inferencia del algoritmo, probabilidad estimada, incertidumbre, contradicción, información
insuficiente, decisión humana y decisión institucional verificada.

#### Scenario: Conclusión derivada por el algoritmo

- **GIVEN** un resultado producido por inferencia del motor
- **WHEN** se consulta ese resultado
- **THEN** el sistema lo etiqueta como inferencia del algoritmo
- **AND** no lo presenta como hecho observado ni como decisión institucional

#### Scenario: Contradicción detectada entre evidencias

- **GIVEN** dos evidencias que se contradicen
- **WHEN** el motor de contradicciones las procesa
- **THEN** el sistema registra la contradicción con ambas evidencias y sus referencias
- **AND** no resuelve la contradicción por elección arbitraria de una de las dos

### Requirement: Registro de la regla y la versión aplicadas

El sistema SHALL registrar, por cada decisión de discernimiento, la regla aplicada y la versión de
configuración vigente en el momento de la ejecución.

#### Scenario: Regla modificada después de una ejecución

- **GIVEN** una regla que se modificó después de haberse usado en una ejecución
- **WHEN** se consulta la decisión de esa ejecución
- **THEN** el sistema muestra la versión de la regla que se aplicó realmente
- **AND** no muestra la versión modificada como si hubiera sido la aplicada

#### Scenario: Ejecución reproducible desde su configuración

- **GIVEN** una ejecución registrada con su versión de configuración
- **WHEN** el usuario solicita reproducirla
- **THEN** el sistema dispone de la configuración exacta que se aplicó
- **AND** declara cualquier dependencia que no pueda reproducirse
