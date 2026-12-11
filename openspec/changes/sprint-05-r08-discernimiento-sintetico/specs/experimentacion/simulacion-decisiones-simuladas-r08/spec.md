# Delta — simulacion-decisiones-simuladas-r08

**Capacidad nueva.** Añadida por el change `sprint-05-r08-discernimiento-sintetico`.

Esta capacidad corrige el hallazgo H-04 de la auditoría previa de R08: en R07 el instrumento de
validación humana (`R07-HV1`) quedó preparado pero no ejecutado.

---

## ADDED Requirements

### Requirement: La simulación humana se declara simulada en todo artefacto

Todo artefacto que contenga decisiones de roles humanos SHALL identificar de forma explícita y
legible que se trata de una simulación, e incluir las declaraciones
`SIMULACION_NO_OPERATIVA`, `NO_VALIDO_PARA_PARTICIPANTES_REALES`,
`NO_EQUIVALE_A_AUTORIZACION_ETICA_INSTITUCIONAL` y `NO_EQUIVALE_A_CONSENTIMIENTO_INFORMADO_REAL`.

#### Scenario: Ningún artefacto afirma participación humana real

- **DADO** el conjunto de artefactos de R08
- **CUANDO** se verifica si alguno afirma que una persona participó, aceptó, firmó o fue
  contactada
- **ENTONCES** no existe tal afirmación en ningún artefacto

#### Scenario: Todo registro de decisión se identifica como simulado

- **DADO** el dataset de decisiones humanas simuladas
- **CUANDO** se inspecciona cualquier fila
- **ENTONCES** declara su naturaleza simulada

### Requirement: El consentimiento sintético no se registra como aprobación institucional

El sistema SHALL registrar los consentimientos como eventos artificiales de prueba asociados
exclusivamente a identidades computacionales sintéticas.

El sistema NO SHALL crear firmas reales, usar nombres reales ni registrar el consentimiento
sintético como aprobación institucional.

#### Scenario: El consentimiento sintético no equivale a autorización

- **DADO** el archivo `CONSENTIMIENTOS_SIMULADOS_R08.json`
- **CUANDO** se inspecciona su contenido
- **ENTONCES** declara explícitamente que no equivale a autorización ética institucional ni a
  consentimiento informado real

### Requirement: Cuatro roles funcionales simulados con competencia acotada

El sistema SHALL construir cuatro roles: coordinación de programa, decanatura, secretaría
académica y registro y control.

Cada rol SHALL recibir únicamente las evidencias relacionadas con su competencia y SHALL
producir: identificador sintético, rol funcional, alcance, reglas aplicables, tolerancia a la
incertidumbre, sesgo simulado, evidencias disponibles, probabilidad estimada, decisión,
justificación, evidencias citadas y razón de abstención cuando aplique.

#### Scenario: Un rol no decide fuera de su competencia

- **DADO** una unidad cuya evidencia relevante pertenece a otro ámbito
- **CUANDO** un rol la evalúa
- **ENTONCES** el rol se abstiene o declara `FUERA_DE_COMPETENCIA`, y no emite un juicio de fondo

#### Scenario: Todo rol aporta decisiones medibles

- **DADO** los cuatro roles simulados
- **CUANDO** se ejecutan sobre el conjunto
- **ENTONCES** cada uno produce decisiones y probabilidades para las unidades de su competencia

### Requirement: Las decisiones se derivan de reglas reproducibles

Las respuestas de los roles SHALL resultar de reglas y parámetros reproducibles, y NO SHALL
asignarse manualmente para mejorar métricas.

#### Scenario: La decisión es reproducible

- **DADO** la misma configuración y la misma semilla
- **CUANDO** se repite la ejecución de los roles
- **ENTONCES** las decisiones resultantes son idénticas

### Requirement: Cinco clasificaciones y conservación de la abstención

El sistema SHALL usar las categorías `CONSISTENTE`, `NO_CONSISTENTE`, `INDETERMINADO`,
`CONTRADICTORIO` y `FUERA_DE_COMPETENCIA`.

`INDETERMINADO` y `FUERA_DE_COMPETENCIA` NO SHALL convertirse automáticamente en negativos.

#### Scenario: La abstención se conserva como abstención

- **DADO** una unidad sobre la que un rol se abstiene
- **CUANDO** se consolida el resultado
- **ENTONCES** la abstención se conserva, se cuenta y no se interpreta como rechazo

### Requirement: La adjudicación sigue una regla explícita y versionada

El sistema SHALL conservar las decisiones individuales y la decisión de adjudicación artificial
por separado, y SHALL versionar y registrar la regla de adjudicación aplicada.

#### Scenario: La adjudicación no borra las decisiones individuales

- **DADO** un conjunto con desacuerdo entre roles
- **CUANDO** se aplica la adjudicación
- **ENTONCES** las decisiones individuales permanecen publicadas junto a la adjudicada

### Requirement: Las cuatro entidades de decisión permanecen separadas

El sistema SHALL mantener separadas y NO SHALL presentar como una misma fuente de verdad:
la decisión humana simulada, la decisión de los cinco jueces, la decisión del algoritmo
combinado y la referencia sintética independiente.

#### Scenario: Ninguna entidad se presenta como la verdad única

- **DADO** los artefactos de resultados
- **CUANDO** se comparan las cuatro entidades
- **ENTONCES** cada una aparece identificada por separado y ninguna se etiqueta como verdad
  única
