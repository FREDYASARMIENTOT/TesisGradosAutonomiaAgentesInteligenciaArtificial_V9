# PROTOCOLO ÉTICO SIMULADO — R08

**Ronda:** `R08` · **Sprint:** `SPRINT_05_R08_DISCERNIMIENTO_SINTETICO`
**Mundo experimental:** `R08_SYNTHETIC_OFFERING_WORLD`
**Versión:** `R08-ETICA-SIM-1.0.0` · **Fecha:** 2026-12-11
**Idioma:** español de Colombia (es-CO)

---

## 1. Declaración obligatoria

Este protocolo se emite bajo las siguientes declaraciones, que son **condición de
validez** del experimento y aparecen en todo artefacto de R08:

| Etiqueta | Significado |
|---|---|
| `SIMULACION_NO_OPERATIVA` | El escenario ético es computacional y no operativo. No se ejecuta con personas ni sobre procesos institucionales. |
| `NO_VALIDO_PARA_PARTICIPANTES_REALES` | Nada de lo aquí previsto puede aplicarse a personas reales. |
| `NO_EQUIVALE_A_AUTORIZACION_ETICA_INSTITUCIONAL` | Este documento **no** es una aprobación de comité de ética ni la sustituye. |
| `NO_EQUIVALE_A_CONSENTIMIENTO_INFORMADO_REAL` | Los consentimientos registrados son eventos artificiales de prueba, no consentimientos de personas. |

---

## 2. Fundamento: por qué un protocolo ético en un experimento sin personas

La ausencia de consentimiento humano real **no bloquea** la ejecución de un experimento que
utiliza **exclusivamente datos sintéticos**. Pero tampoco puede presentarse como si ese
consentimiento existiera.

Este protocolo existe para cumplir dos funciones opuestas y ambas necesarias:

1. **Habilitar** la ejecución del componente de decisiones humanas simuladas, que el
   prompt maestro exige para el paso 3.
2. **Impedir** que esa simulación se confunda con participación humana real, con evaluación
   humana o con aprobación institucional.

La segunda función es la crítica. Un experimento que simula decisiones humanas y luego las
presenta como validación humana comete una falta científica grave, con independencia de la
calidad de sus métricas.

---

## 3. Naturaleza de los datos

| Atributo | Valor |
|---|---|
| `dataset_kind` | `SYNTHETIC` |
| `experiment_id` | `R08_SYNTHETIC_OFFERING_WORLD` |
| `is_real_institutional_record` | `false` |
| Origen | Generador sintético `GeneradorMundoR08` |
| Fuente institucional utilizada | **Ninguna** |
| Modificación de fuentes históricas | **Ninguna** |

**R08 no lee, no copia y no transforma la oferta académica institucional.** El mundo
sintético se inspira conceptualmente en los flujos documentados, pero **no es una
reproducción certificada** de la operación de ninguna universidad.

Los periodos `2026-1S` y `2026-1E` son **etiquetas de escenario**. No significan que los
datos sean reales.

---

## 4. Identidades computacionales sintéticas

Los roles y docentes son **identidades computacionales**:

- Docentes: `DOC_SIM_0001` … `DOC_SIM_0450`.
- Roles: `H-SIM-COORDINACION`, `H-SIM-DECANATURA`, `H-SIM-SECRETARIA`, `H-SIM-REGISTRO`.

**Garantías verificadas por prueba automatizada:**

| Garantía | Verificación |
|---|---|
| Sin nombres de personas | `test_identificadores_docentes_sinteticos` |
| Sin correos | Ídem |
| Sin documentos de identidad | Ídem |
| Sin identificadores personales | Ídem — todos los IDs empiezan por `DOC_SIM_` |
| `es_identidad_real = false` | Ídem |

**No se utilizaron nombres, correos, documentos ni identificadores de docentes reales de
2026-1 ni de ningún otro periodo.**

---

## 5. Consentimiento simulado

Los registros de `CONSENTIMIENTOS_SIMULADOS_R08.json` son **eventos artificiales de
prueba** asociados exclusivamente a identidades computacionales sintéticas.

**Prohibiciones absolutas, respetadas:**

1. **No se crearon firmas reales.**
2. **No se usaron nombres reales.**
3. **No se inventó que una persona aceptó, firmó, fue contactada o participó.**
4. **No se registró el consentimiento sintético como aprobación institucional.**

Cada registro incluye `es_consentimiento_real: false` y su declaración de no validez.

---

## 6. Roles humanos simulados

Los cuatro perfiles funcionales son **simulaciones**. Se declaran así en todo artefacto
que los contenga:

```json
{
  "naturaleza": "DECISION_HUMANA_SIMULADA",
  "es_evaluacion_humana_real": false
}
```

El código **rechaza** construir un rol que se declare evaluación humana real: el
constructor `DecisionRolSimuladoR08` lanza `ValueError` si `es_evaluacion_humana_real` es
verdadero. La prohibición es estructural.

**Sus respuestas proceden de reglas y parámetros reproducibles**, no de etiquetas
asignadas manualmente para mejorar métricas.

---

## 7. Estados éticos del experimento

| Estado | Significado |
|---|---|
| `SIMULACION_NO_OPERATIVA` | Condición permanente de R08 |
| `EVALUACION_HUMANA_NO_DISPONIBLE` | No hay evaluadores humanos autorizados |
| `NO_VALIDO_PARA_PARTICIPANTES_REALES` | Condición permanente |
| `NO_EQUIVALE_A_AUTORIZACION_ETICA_INSTITUCIONAL` | Este documento no es una aprobación |
| `NO_EQUIVALE_A_CONSENTIMIENTO_INFORMADO_REAL` | Los consentimientos son artificiales |

---

## 8. Relación con R07-HV1

El instrumento `R07-HV1` de validación humana **existe pero no se ejecutó**. R08 **no lo
sustituye**, no lo simula y no lo declara cumplido.

Los roles de R08 son un componente del experimento sintético, no una ejecución de `R07-HV1`.
La evaluación humana real sigue en estado `EVALUACION_HUMANA_NO_DISPONIBLE` y requiere:

1. Autorización institucional.
2. Consentimiento informado real.
3. Revisión por un comité de ética.

---

## 9. Uso permitido de los resultados

**Permitido:**

- Demostrar factibilidad técnica de la arquitectura en condiciones declaradas.
- Comparar estrategias y ablaciones dentro del mundo sintético.
- Derivar lecciones metodológicas y pruebas de regresión.
- Publicar como `RESULTADOS_EXPERIMENTALES_SINTETICOS_R08`.

**Prohibido:**

- Presentarlos como rendimiento institucional real.
- Presentarlos como validación humana real.
- Afirmar calidad académica demostrada.
- Afirmar que el algoritmo está aprobado, validado o institucionalizado.
- Generalizar al dominio institucional sin nueva evidencia.

---

## 10. Declaraciones prohibidas no emitidas

```
VALIDACION_HUMANA_REAL
VALIDACION_INSTITUCIONAL_REAL
INSTITUCIONALIZADO_VERIFICADO
GENERALIZACION_EMPIRICA_ENTRE_DOMINIOS
SUPERIORIDAD_DE_UN_FLUJO
R08_VALIDADO
```

---

## 11. Aprobación

| Concepto | Estado |
|---|---|
| Ejecución del experimento sintético | **Autorizada** por el prompt maestro del investigador |
| Evaluación humana real | **NO DISPONIBLE** — requiere autorización, consentimiento real y comité |
| Aprobación de comité de ética | **NO SOLICITADA** — no aplica a datos sintéticos sin personas |
| Estado del protocolo | `SIMULACION_NO_OPERATIVA` |

**Este protocolo no constituye una aprobación ética institucional y no debe citarse como
tal.**
