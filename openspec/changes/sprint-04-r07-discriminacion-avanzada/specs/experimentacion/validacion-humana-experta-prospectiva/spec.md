# Delta — validacion-humana-experta-prospectiva

**Capacidad nueva.** Añadida por el change `sprint-04-r07-discriminacion-avanzada`
en su segunda ejecución (cierre técnico del Sprint 04).

Extensión `R07-HV1`. **No se ha ejecutado ninguna evaluación humana.**

---

## ADDED Requirements

### Requirement: La validación humana no se calcula sin respuestas reales

El sistema DEBE devolver `NO_CALCULABLE` con su motivo para toda métrica humana
mientras no existan respuestas reales con consentimiento y autorización ética
registrados.

El sistema NO DEBE sustituir una métrica no calculable por cero ni por un valor
de relleno.

#### Scenario: Sin respuestas no hay métricas

- **DADO** el módulo de estadística humana
- **Y** una lista vacía de evaluaciones
- **CUANDO** se solicita el acuerdo porcentual o la kappa de Cohen
- **ENTONCES** el resultado es `NO_CALCULABLE` con valor `None` y motivo explícito

#### Scenario: El estado declara que no se ejecutó

- **DADO** el estado global de la validación humana
- **CUANDO** no existen respuestas reales
- **ENTONCES** el estado de ejecución es `EVALUACION_HUMANA_NO_EJECUTADA` y el
  número de respuestas reales es cero

### Requirement: Una respuesta solo es evidencia con consentimiento y ética

El sistema DEBE tratar una evaluación como evidencia utilizable únicamente cuando
su origen sea humano real **y** el consentimiento **y** la autorización ética
estén ambos otorgados.

#### Scenario: Una respuesta simulada no es evidencia

- **DADO** una evaluación con `origen_respuesta = SIMULADA`
- **CUANDO** se evalúa su utilizabilidad
- **ENTONCES** no es utilizable y se excluye del análisis

#### Scenario: Sin consentimiento la respuesta se excluye

- **DADO** una evaluación con consentimiento `PENDIENTE`
- **CUANDO** se evalúa su utilizabilidad
- **ENTONCES** no es utilizable y se contabiliza como excluida por consentimiento

#### Scenario: Ningún validador está habilitado al inicio

- **DADO** el panel de validadores
- **CUANDO** no hay participación confirmada, consentimiento ni autorización ética
- **ENTONCES** ningún validador está habilitado para evaluar

### Requirement: La validación experta no constituye validación institucional

El sistema DEBE distinguir tres validaciones independientes: contenido del proceso
(V1), evaluación experta de casos (V2) y aprobación institucional formal (V3).

V3 NO DEBE derivarse de V1 ni de V2.

#### Scenario: El estado no afirma validación institucional

- **DADO** el estado global de la validación humana
- **CUANDO** se consultan las declaraciones emitidas
- **ENTONCES** no se emite `VALIDACION_INSTITUCIONAL_REAL` ni
  `INSTITUCIONALIZADO_VERIFICADO`

#### Scenario: El sesgo de incorporación se declara

- **DADO** que los validadores participaron en la reconstrucción del proceso
- **CUANDO** se publica el estado de la validación
- **ENTONCES** se declara que sus juicios no son una referencia completamente
  independiente del conocimiento usado en el diseño

### Requirement: El uso operativo no se somete a juicio de calidad

El sistema DEBE rechazar toda evaluación humana cuyo constructo sea `C3`.

#### Scenario: Una evaluación sobre C3 se rechaza

- **DADO** una evaluación con `constructo = C3`
- **CUANDO** se construye
- **ENTONCES** se produce un error y no se registra la evaluación

### Requirement: El instrumento permite abstenerse y declarar fuera de competencia

El sistema DEBE aceptar `INDETERMINADO` y `FUERA_DE_COMPETENCIA` como respuestas
válidas, y NO DEBE obligar a elegir entre positivo y negativo cuando falta
información.

El sistema DEBE distinguir `AUSENCIA_DE_EVIDENCIA` de
`EVIDENCIA_DE_INCUMPLIMIENTO`.

#### Scenario: La abstención es una respuesta válida

- **DADO** el instrumento
- **CUANDO** el validador no dispone de información suficiente
- **ENTONCES** puede emitir `INDETERMINADO` y la respuesta se registra

#### Scenario: La ausencia no se convierte en incumplimiento

- **DADO** un caso con un campo no informado
- **CUANDO** el validador registra el estado de la evidencia
- **ENTONCES** el estado es `AUSENCIA_DE_EVIDENCIA`, no
  `EVIDENCIA_DE_INCUMPLIMIENTO`

### Requirement: El conjunto de casos no expone datos personales ni predicciones

El sistema DEBE anonimizar los expedientes con seudónimos y NO DEBE incluir
predicciones del sistema, probabilidades, métricas ni decisiones de agentes.

El conjunto NO DEBE reutilizar el conjunto ciego de R07, cuya acta ya fue
consumida.

#### Scenario: El expediente no contiene predicciones

- **DADO** un expediente de caso
- **CUANDO** se inspeccionan sus evidencias y datos
- **ENTONCES** no contienen los términos `probabilidad`, `prediccion`, `auc`,
  `oraculo` ni `brier`

#### Scenario: No se reutiliza el ciego

- **DADO** el manifiesto del conjunto de casos
- **CUANDO** se consulta su procedencia
- **ENTONCES** declara que no reutiliza el conjunto ciego de R07

### Requirement: Las métricas humanas prohibidas se declaran no aplicables

El sistema NO DEBE calcular sensibilidad ni especificidad humana contra el oráculo
R07, ni combinar métricas humanas con el benchmark sintético.

El sistema NO DEBE calcular kappa cuando los evaluadores no calificaron
exactamente los mismos casos.

#### Scenario: La comparación contra el oráculo no aplica

- **DADO** el verificador de métricas prohibidas
- **CUANDO** se consulta la sensibilidad humana frente al oráculo
- **ENTONCES** el estado es `NO_CALCULABLE` con el motivo declarado

#### Scenario: Kappa sin casos comunes no se calcula

- **DADO** dos validadores que no calificaron los mismos casos
- **CUANDO** se solicita la kappa
- **ENTONCES** el resultado es `NO_CALCULABLE`

### Requirement: El desacuerdo se conserva y el consenso no lo sustituye

El sistema DEBE conservar el juicio individual inicial y NO DEBE registrar la
reunión de consenso como una segunda evaluación independiente.

#### Scenario: El acuerdo se mide sobre el juicio individual

- **DADO** respuestas con juicio individual y consenso posterior
- **CUANDO** se calcula el acuerdo porcentual
- **ENTONCES** se usa el juicio individual, no el consenso

#### Scenario: El desacuerdo no desaparece

- **DADO** dos juicios distintos sobre el mismo caso
- **CUANDO** se reportan los desacuerdos por dimensión
- **ENTONCES** el caso aparece como desacuerdo y no se promedia
