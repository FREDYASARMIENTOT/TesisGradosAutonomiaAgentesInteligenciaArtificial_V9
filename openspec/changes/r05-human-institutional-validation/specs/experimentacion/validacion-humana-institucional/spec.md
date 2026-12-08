# Spec Delta — experimentacion/validacion-humana-institucional

## Purpose

Establece las condiciones bajo las cuales una ronda experimental puede comparar flujos
humano, agéntico e híbrido con participación humana real y evidencia institucional
autorizada, preservando el cegamiento, la independencia de la referencia y la
trazabilidad de cada afirmación hacia la tesis.

## ADDED Requirements

### Requirement: Autorización previa de la evaluación humana

La ronda MUST NOT iniciar ninguna evaluación con personas hasta contar con autorización
expresa y con la designación formal de los evaluadores. Sin esa autorización, la
evaluación humana SHALL declararse no disponible y el flujo humano SHALL NOT
constituirse.

#### Scenario: Autorización disponible

- **WHEN** existe autorización expresa y evaluadores designados
- **THEN** la evaluación humana puede iniciarse con el protocolo predeclarado

#### Scenario: Autorización ausente

- **WHEN** no existe autorización o no hay evaluadores designados
- **THEN** la ronda se detiene antes de la fase que los requiere y declara la
  limitación, sin sustituir evaluadores humanos por juicio sintético

### Requirement: Protocolo A/B/C con cegamiento verificado

La ronda SHALL definir el protocolo A/B/C y SHALL verificar el cegamiento
empíricamente, no sólo declararlo. SHALL ocultar a cada evaluador la etiqueta de
referencia, el flujo de origen y la identidad del otro evaluador.

#### Scenario: Cegamiento verificado

- **WHEN** se comprueba el cegamiento mediante una prueba de adivinación del flujo
- **THEN** la tasa de acierto es compatible con el azar y el resultado se reporta

#### Scenario: Cegamiento comprometido

- **WHEN** la tasa de acierto del flujo supera el umbral predeclarado
- **THEN** el cegamiento se declara comprometido y se analiza y publica el sesgo que
  introduce, en lugar de continuar como si no hubiera ocurrido

#### Scenario: Fuga de etiqueta

- **WHEN** se verifica el archivo de predicciones frente a la referencia
- **THEN** se confirma que la etiqueta no está presente en las predicciones

### Requirement: Separación de referencia humana, sintética y predicción agéntica

La ronda SHALL mantener separadas la referencia humana, la referencia sintética y la
predicción agéntica, en archivos distintos y con su origen declarado. La referencia
sintética SHALL NOT sostener afirmaciones sustantivas de validez.

#### Scenario: Referencia sintética usada como validación

- **WHEN** una afirmación sustantiva de validez se apoya únicamente en la referencia
  sintética
- **THEN** la afirmación queda `PENDIENTE_DE_SOPORTE` y no se publica como hallazgo

#### Scenario: Predicción agéntica como referencia

- **WHEN** se pretende evaluar un flujo agéntico
- **THEN** su propia salida no se admite como referencia, y la no circularidad se
  verifica como condición de entrada

### Requirement: Evidencia institucional autorizada

La ronda SHALL incorporar evidencia institucional únicamente cuando exista
autorización para usarla. La categoría `INSTITUCIONALIZADO_VERIFICADO` MUST NOT
fabricarse ni inferirse en ausencia de esa evidencia.

#### Scenario: Evidencia institucional disponible

- **WHEN** existe evidencia institucional autorizada
- **THEN** se incorpora con su trazabilidad y su fuente declarada

#### Scenario: Evidencia institucional ausente

- **WHEN** no existe autorización o no hay evidencia institucional
- **THEN** la categoría no se emite, las unidades afectadas se reportan como no
  verificadas, y no se declara validación institucional

### Requirement: Generalización por asignatura y por docente

La ronda SHALL evaluar la generalización por asignatura y por docente mediante un
modelo que reconozca el agrupamiento de las unidades, y SHALL reportar la variabilidad
entre grupos además del efecto medio.

#### Scenario: Reporte de variabilidad entre grupos

- **WHEN** se estima el efecto de un flujo
- **THEN** se publica junto a la variabilidad atribuible a asignatura y a docente, y
  no sólo el efecto promedio

### Requirement: Tratamiento del docente ausente

La ausencia de docente SHALL tratarse como un nivel propio del factor docente y MUST
NOT codificarse como una identidad seudónima, porque hacerlo convierte la ausencia en
un conglomerado artificial. La ronda SHALL declarar la pérdida de poder asociada y
SHALL ejecutar una prueba de sensibilidad con y sin esas unidades.

#### Scenario: Ausencia codificada como identidad

- **WHEN** las unidades sin docente comparten un token que aparenta ser un docente real
- **THEN** el tratamiento se rechaza y se recodifica la ausencia como nivel propio

#### Scenario: Prueba de sensibilidad

- **WHEN** la conclusión sobre un flujo cambia al excluir las unidades sin docente
- **THEN** la conclusión se publica como frágil y se declara la inversión observada

### Requirement: Tamaño efectivo y potencia declarados antes del análisis

La ronda SHALL declarar el tamaño efectivo de la muestra, corrigiendo por
agrupamiento, y SHALL declarar la diferencia mínima detectable antes de ejecutar. Un
resultado no significativo con potencia insuficiente MUST NOT presentarse como
evidencia de equivalencia.

#### Scenario: Potencia insuficiente

- **WHEN** el tamaño efectivo no alcanza la diferencia mínima detectable declarada
- **THEN** el estudio se declara subpotenciado y la ausencia de diferencia no se
  interpreta como equivalencia

### Requirement: Umbrales congelados y banda de indiferencia

Los umbrales SHALL derivarse y congelarse en la fase `VALIDATION` antes de observar los
datos de evaluación, y MUST NOT reajustarse después. La ronda SHALL mantener una banda
de indiferencia que produzca abstención en lugar de forzar una decisión binaria.

#### Scenario: Umbral congelado

- **WHEN** se deriva un umbral operativo
- **THEN** se congela con su hash publicado y no se modifica al evaluar

#### Scenario: Zona de indiferencia

- **WHEN** la evidencia cae dentro de la banda de indiferencia
- **THEN** el sistema se abstiene y reporta el resultado como indeterminado, con su
  tasa de abstención

### Requirement: Comparación de flujos con pruebas compatibles con el diseño

La comparación entre flujos evaluados sobre las mismas unidades SHALL emplear pruebas
pareadas o modelos que reconozcan las medidas repetidas. MUST NOT emplearse pruebas de
muestras independientes sobre unidades agrupadas. Cuando las comparaciones sean
múltiples, SHALL corregirse por comparaciones múltiples.

#### Scenario: Unidades comunes

- **WHEN** los flujos comparten las mismas unidades y la misma referencia
- **THEN** la comparación se realiza de forma pareada con incertidumbre calculada por
  agrupamiento

#### Scenario: Diseño no comparable

- **WHEN** los flujos no comparten unidades o la referencia difiere unidad a unidad
- **THEN** el sistema no declara ganador y reporta que el diseño no permite inferirlo

### Requirement: Evaluación CORP en muestra independiente

La calibración SHALL evaluarse en una muestra distinta de aquella con la que se ajustó
el calibrador. MUST NOT ajustarse el calibrador con datos de evaluación.

#### Scenario: Ajuste y evaluación separados

- **WHEN** se reporta la calibración de un flujo
- **THEN** el calibrador se ajustó en la partición de ajuste y la métrica se calcula
  fuera de muestra

### Requirement: Registro de costos y tiempo por flujo

La ronda SHALL registrar el costo y el tiempo de ejecución por flujo y por unidad,
distinguiendo el tiempo humano del tiempo de máquina, para permitir comparaciones de
eficiencia además de exactitud.

#### Scenario: Comparación de eficiencia

- **WHEN** se comparan dos flujos
- **THEN** se publican sus costos por unidad y se distingue explícitamente el costo
  humano del costo de máquina, sin sumarlos sin declarar la conversión

### Requirement: Auditoría adversarial independiente

La ronda SHALL ser auditada por un agente que no haya participado en su construcción y
que MUST NOT aprobar sus propias correcciones. La auditoría SHALL recalcular desde los
artefactos crudos, incluidas las réplicas nulas y la semilla.

#### Scenario: Auditoría independiente

- **WHEN** el auditor revisa un resultado
- **THEN** lo recalcula desde los artefactos crudos y no desde los resúmenes del
  constructor, y declara explícitamente lo que no pudo verificar

#### Scenario: Independencia de modelo no disponible

- **WHEN** no existe un proveedor de modelo distinto al del constructor
- **THEN** la limitación se declara explícitamente y se compensa con separación de
  contexto, recálculo desde crudos y prohibición de autoauditoría

### Requirement: Trazabilidad de las afirmaciones hacia la tesis

Cada afirmación de la tesis derivada de la ronda SHALL estar vinculada a un artefacto y
a una prueba. Una afirmación sin artefacto que la soporte SHALL marcarse
`PENDIENTE_DE_SOPORTE`.

#### Scenario: Afirmación sin soporte

- **WHEN** una afirmación de la tesis no tiene artefacto que la sustente
- **THEN** se marca `PENDIENTE_DE_SOPORTE` y no se presenta como resultado

#### Scenario: Resultado que no favorece la hipótesis esperada

- **WHEN** el resultado no muestra superioridad del flujo híbrido, o muestra
  superioridad de otro flujo
- **THEN** el resultado se publica tal como se midió, sin ajustar el análisis para
  obtener el desenlace esperado
