# Proposal — r05-human-institutional-validation

## Why

R04 fue una **simulación**. Su referencia fue sintética (reglas R1–R6 sobre contenido
latente), no un juicio humano. Eso permitió verificar consistencia interna, pero **no
permite ninguna afirmación de validez sustantiva**: el sistema nunca fue comparado
contra un evaluador humano real, y su documento de tesis declara explícitamente
`0 evaluadores humanos reales` (paso 24 de la demostración integral de V9).

La auditoría final de R04 lo dejó por escrito como límite de lo no verificable
(§5.5): *«No verifiqué el contenido semántico de la referencia sintética… Audité su
consistencia interna y su no circularidad medida, no su validez normativa.»*

Además, R04 midió una ganancia sobre el azar (`T_obs = 0,080253`) que, contrastada con
el criterio correcto (valor-p empírico), **no permite rechazar la hipótesis nula**
(`p ≈ 0,61`). Con el criterio in-falsable que R04 aplicó, ese resultado permanecía
oculto. R05 debe nacer con un contraste falsable desde el diseño, no corregido después.

**Por qué ahora.** El cambio
`r04-reproducibility-and-security-remediation` cierra R04 y establece las condiciones de
reproducibilidad. R05 es la siguiente prueba científica y debe construirse **sobre** esas
condiciones, no repetir los defectos: referencia independiente declarada, tamaño
efectivo calculado, umbrales congelados antes de mirar los datos, y comparación de
flujos mediante pruebas compatibles con medidas repetidas.

**Advertencia rectora.** R05 **no** parte de la hipótesis de que el flujo híbrido sea
mejor. Eso es precisamente lo que se va a medir, y el resultado puede ser que no haya
diferencia detectable, que la haya en sentido contrario, o que el estudio no tenga
potencia para decidir. Los tres desenlaces son publicables; sólo la fabricación de un
ganador no lo es.

## What Changes

Se especifica la ronda experimental `SPRINT_03_SIMULACION_CORP_2026-1S_R05`, que parte
de R04 como **línea base histórica** y no lo modifica ni lo reescribe.

### Objetivo científico

Evaluar las diferencias entre **cuatro flujos** —humano, agéntico, híbrido HITL y
multiagente— utilizando una **referencia independiente** y **unidades comparables**.

### Alcance

- Conseguir autorización para evaluadores humanos reales y designarlos.
- Definir el protocolo A/B/C y el cegamiento, con su verificación empírica.
- Diferenciar con precisión referencia humana, referencia sintética y predicción
  agéntica, estableciendo la no circularidad como puerta de entrada.
- Incorporar evidencia institucional **autorizada** cuando exista, sin fabricar la
  categoría `INSTITUCIONALIZADO_VERIFICADO`.
- Evaluar la generalización por asignatura y por docente, con modelo multinivel.
- Corregir el tratamiento del docente ausente como nivel propio, nunca como identidad.
- Definir tamaño efectivo y potencia estadística antes del análisis.
- Congelar los umbrales en la fase `VALIDATION` y mantener una banda de indiferencia.
- Evaluar CORP en una muestra independiente de la de ajuste.
- Comparar flujos mediante pruebas compatibles con el diseño (medidas repetidas).
- Registrar costos y tiempo de ejecución por flujo.
- Realizar auditoría adversarial independiente.

### Fuera de alcance

- No se ejecuta ningún experimento que requiera autorizaciones humanas o
  institucionales inexistentes.
- No se modifica ni se reescribe R04.
- No se declara validación institucional sin evidencia.
- No se construye un motor estadístico paralelo: se extiende el de V9.

## Capabilities

### New Capabilities

- `experimentacion/validacion-humana-institucional`: las condiciones bajo las cuales un
  resultado puede comparar flujos con participación humana real y evidencia
  institucional autorizada, preservando el cegamiento, la no circularidad de la
  referencia y la trazabilidad hacia las afirmaciones de la tesis.

### Modified Capabilities

Ninguna. La capacidad `metodologia/reproducibilidad-experimental` se introduce en el
cambio `r04-reproducibility-and-security-remediation`; R05 **depende** de ella y la
respeta, pero no cambia sus requisitos. Si ese cambio no se ha archivado todavía, R05 se
construye igualmente sobre sus contratos, declarando la dependencia.

## Impact

- **Especificación nueva**: `SPRINT_03_SIMULACION_CORP_2026-1S_R05` dentro de V9, con
  R04 como línea base histórica.
- **Motor estadístico de V9** (`engines/statistics/`, `engines/corp/`): se **extiende**
  con modelo multinivel, contraste de equivalencia y corrección por comparaciones
  múltiples. Ya existen y se reutilizan: comparación pareada con bootstrap de grupos,
  banda de indiferencia, derivación de umbral restringida a `VALIDATION`, calibración
  fuera de muestra y registro de costos.
- **Gobierno de datos**: requiere decisiones del investigador sobre autorización
  institucional, bóveda de seudonimización y evaluación humana.
- **Tesis**: cada afirmación deberá mapearse a un artefacto; sin artefacto, la
  afirmación queda `PENDIENTE_DE_SOPORTE`.
- **Riesgo si no se aplica**: la tesis sostendría una comparación de flujos sin
  referencia independiente, y el flujo híbrido quedaría afirmado por diseño en lugar de
  medido.
