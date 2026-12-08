# Ficha de versión del algoritmo — `<algorithm_version>`

> Plantilla de la skill `discernimiento-institucional-recursivo`. Versionado **sin reemplazo**: la
> versión anterior permanece disponible y sin modificar.

## 1. Identificación de la versión

| Campo | Valor |
|---|---|
| `algorithm_id` | |
| `algorithm_version` | |
| Fecha (UTC) | |
| Autor de la versión | |
| Versión anterior (o `NO_APLICA` si es la primera) | |
| Estado | `PROPUESTA` / `EN_EVALUACION` / `ACEPTADA` / `RECHAZADA` / `NO_CONCLUYENTE` |

## 2. Naturaleza de la versión

| Elemento | Valor |
|---|---|
| Nivel | `NUCLEO_GENERAL` / `PERFIL_DE_DOMINIO` |
| `domain_profile_id` | |
| `domain_profile_version` | |
| `domain_profile_hash` | |
| Ubicación del código | |
| Commit o referencia (sin publicar) | |

## 3. Componentes de la versión

| # | Motor | ¿Modificado en esta versión? | Detalle del cambio |
|---|---|---|---|
| 1 | Motor de contenido | | |
| 2 | Motor de fuentes | | |
| 3 | Modelo de evidencias | | |
| 4 | Motor de contraste | | |
| 5 | Motor de contradicciones | | |
| 6 | Motor de interpretación | | |
| 7 | Motor de discernimiento | | |
| 8 | Motor probabilístico | | |
| 9 | Calibrador (PAV) | | |
| 10 | Evaluador CORP | | |
| 11 | Motor de decisión | | |
| 12 | Motor de reglas | | |
| 13 | Registro de trazabilidad | | |
| 14 | Intervención humana | | |

## 4. Configuración versionada

| Elemento | Identificador | Versión | Hash |
|---|---|---|---|
| Workflow | | | |
| Reglas | | | |
| Rúbricas | | | |
| Skills | | | |
| Agentes y roles | | | |
| Modelos | | | |
| Umbrales | | | |
| Contrato de evaluación | | | |

> Toda ejecución declara **qué versión aplicó realmente**. Una regla modificada después de una
> ejecución no se muestra como si fuera la aplicada.

## 5. Prueba de separación núcleo ↔ perfil

| Comprobación | Resultado |
|---|---|
| El núcleo se ejecuta **sin** el perfil académico | |
| El núcleo no contiene entidades del dominio académico | |
| Verificación por análisis sintáctico (no manual) | |
| Control positivo: un símbolo infractor hace fallar la comprobación | |
| Alcance declarado | `GENERALIDAD_ESTRUCTURAL_Y_FUNCIONAL` |

> **No** se declara `GENERALIZACION_EMPIRICA_ENTRE_DOMINIOS` sin datos de un dominio independiente.

## 6. Motivo del cambio

- **Problema detectado:**
- **Evidencia del problema:**
- **Causa probable:**
- **Cambio propuesto:**
- **Componente afectado:**
- **Efecto esperado:**
- **Posibles efectos adversos:**
- **Métrica de comprobación:**
- **Condición de rechazo:**

> Una propuesta **sin condición de rechazo** se rechaza por incompleta.

## 7. Evaluación

| Dimensión | Versión anterior | Versión nueva | ¿Mejora? |
|---|---|---|---|
| Calidad del discernimiento | | | |
| Acuerdo con referencia independiente | | | |
| Identificación de evidencia relevante | | | |
| Detección de contradicciones | | | |
| Capacidad de abstención | | | |
| Falsos positivos | | | |
| Falsos negativos | | | |
| Calibración (ECE) | | | |
| Línea base constante | | | |
| Incertidumbre | | | |
| Robustez | | | |
| Trazabilidad | | | |
| Consistencia | | | |
| Tiempo | | | |
| Costos | | | |
| Intervención humana necesaria | | | |

**Particiones usadas:** TRAIN y VALIDATION. **TEST y TEST_CIEGO:** protegidos según contrato.

## 8. Criterio de aceptación congelado

| Campo | Valor |
|---|---|
| Fecha de congelamiento | |
| Congelado **antes** de examinar resultados reservados | SÍ |
| Modificaciones posteriores del criterio | |
| Umbrales fijados | |
| Condición de rechazo | |

## 9. Auditoría adversarial

| Elemento | Valor |
|---|---|
| Auditor | |
| ¿Distinto del constructor? | |
| Alcance de la independencia | `DE_METODO` / `PLENA` |
| Afirmaciones refutadas | |
| Afirmaciones que resistieron | |
| Método de verificación | |

> El mismo agente que produce la mejora **no** puede ser el único que la evalúe o la apruebe.

## 10. Decisión

| Campo | Valor |
|---|---|
| Estado | `MEJORA_ACEPTADA` / `MEJORA_RECHAZADA` / `MEJORA_NO_CONCLUYENTE` / `REQUIERE_MAS_EVIDENCIA` |
| Justificación | |
| ¿Mejora una sola métrica? | |
| ¿Compromete privacidad, independencia, trazabilidad o seguridad? | |
| Requiere aprobación del investigador | |
| Aprobación obtenida | |

## 11. Prohibiciones verificadas

- [ ] No se cambiaron etiquetas para mejorar métricas.
- [ ] No se cambiaron umbrales tras observar TEST.
- [ ] No se ajustó el calibrador con TEST.
- [ ] No se consultó TEST_CIEGO para decidir.
- [ ] No se eliminaron casos difíciles.
- [ ] No se modificaron retrospectivamente las referencias.
- [ ] No se ocultaron métricas desfavorables.
- [ ] No se presenta una mejora sintética como mejora institucional real.

## 12. Conservación

| Elemento | Valor |
|---|---|
| Versión anterior conservada sin modificar | |
| Artefactos de la versión | |
| Hashes | |
| Código y configuración archivados | |
