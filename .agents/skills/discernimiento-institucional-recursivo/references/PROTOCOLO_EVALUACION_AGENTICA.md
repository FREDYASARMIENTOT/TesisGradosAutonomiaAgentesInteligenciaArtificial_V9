# Protocolo de evaluación agéntica y multiagente

**Propósito.** Definir cómo los agentes especializados producen, conservan y consolidan
discernimiento institucional, preservando sus diferencias de interpretación y su trazabilidad.

**Advertencia de naturaleza.** La evaluación agéntica es `Y_PREDICCION_AGENTICA`. **Nunca** es
referencia independiente de sí misma ni validación humana.

---

## 1. Flujo agéntico — roles F1 a F5 y coordinador

### 1.1 Estructura

| Rol | Responsabilidad |
|---|---|
| **F1** | Primera fase de verificación de condiciones / evidencia base |
| **F2** | Segunda fase de verificación |
| **F3** | Tercera fase de verificación |
| **F4** | Cuarta fase de verificación |
| **F5** | Quinta fase de verificación |
| **Coordinador** | Consolida y resuelve entre fases, sin borrar los aportes |

Cada rol examina la unidad desde su ángulo y emite su propio juicio. El coordinador **consolida**;
no sustituye.

### 1.2 Regla de conservación individual

**Cada rol conserva por separado**: su identificador de ejecución, agente, rol, skill, modelo,
versión, evidencias, interpretación, probabilidad, justificación, incertidumbre, tiempo y resultado.

**Varios agentes sobre la misma unidad:** se conserva cada decisión por separado y **no se promedian
en un único resultado sin declararlo**. Si se consolida, la consolidación es un **paso propio y
registrado**.

---

## 2. Flujo multiagente

Agentes especializados **colaboran**:

1. Cada agente aporta desde su especialidad.
2. Cada agente **conserva su interpretación** y sus evidencias.
3. Las **diferencias de interpretación se preservan** y se registran como tales.
4. La **consolidación** se registra como paso explícito con su criterio.
5. Una diferencia no resuelta permanece como **contradicción abierta**, no como promedio.

### 2.1 Criterios de consolidación admitidos

| Criterio | Cuándo es válido |
|---|---|
| Mayoría declarada | Con regla fijada antes de ver los resultados |
| Regla determinista por fase | Con la regla versionada y explícita |
| Prioridad por especialidad | Con la prioridad declarada |
| Abstención ante discrepancia | Cuando la discrepancia no es resoluble con la evidencia |

**Nunca** consolidar por conveniencia del resultado deseado.

---

## 3. Controles de calidad de la evaluación agéntica

### 3.1 Independencia de fase

Los agentes de fase **no** deben ver las etiquetas ni la referencia antes de emitir su juicio. La
probabilidad declarada y la probabilidad inicial se emiten **sin ver la verdad**.

### 3.2 Prohibición de circularidad

- La salida de un agente **no** puede convertirse en referencia para evaluar a ese mismo agente.
- La salida de un agente **no** puede convertirse en insumo del juicio del mismo agente en la misma
  fase.
- Un oráculo que consulta la predicción del agente **no es independiente**.

### 3.3 Ausencia de evidencia

Un agente sin evidencia suficiente **se abstiene**. No completa con conocimiento general, no infiere
el valor faltante y no convierte la ausencia en incumplimiento.

---

## 4. Modelo de actores sintéticos

Cuando se usan actores sintéticos que representan dependencias institucionales:

1. Se identifican con el prefijo `SIM_` y se declaran **simulados** en todo artefacto.
2. Su producción es `Y_REFERENCIA_SINTETICA`, nunca `Y_REFERENCIA_HUMANA_REAL`.
3. **No se simulan personas reales** ni se usan nombres, cargos ocupados por personas identificables
   ni documentos.
4. La simulación **no se presenta** como evaluación institucional.
5. Los actores sintéticos no acceden a probabilidades ni predicciones cuando su rol debe estar ciego.

---

## 5. Contrato de salida por agente

Cada decisión agéntica registra:

| Grupo | Campos |
|---|---|
| Ejecución | `run_id`, `agent_id`, `role_id`, `phase_id` |
| Configuración | `skill_id`, `skill_version`, `model_id`, `model_version`, `rule_id`, `rule_version` |
| Evidencia | `evidence_ids`, `evidence_type`, `evidence_sufficiency` |
| Juicio | `interpretation`, `supporting_arguments`, `contradictory_arguments`, `contradictions` |
| Probabilidad | `probability_raw`, `probability_model`, `uncertainty` |
| Resultado | `discernment_status`, `decision`, `decision_justification` |
| Cierre | `timestamp`, `duration`, `artifact_hash` |

---

## 6. Comparación de flujos

Al comparar flujo humano, agéntico, híbrido y multiagente:

1. Los flujos se comparan sobre **particiones comparables**.
2. Se declara si el **diseño permite atribuir** una diferencia.
3. **No se declara un ganador** sin evidencia que el diseño permita atribuir
   (`SUPERIORIDAD_DE_UN_FLUJO` es una declaración restringida).
4. Se declaran las **diferencias de información** entre flujos (qué ve cada uno), porque una
   diferencia de información explica una diferencia de resultado.

---

## 7. Checklist

- [ ] Cada rol conserva evidencia, interpretación, probabilidad y decisión por separado.
- [ ] Ninguna salida agéntica se usa como referencia de sí misma.
- [ ] Los agentes de fase emitieron su juicio **sin ver** etiquetas ni referencia.
- [ ] Un agente sin evidencia **se abstuvo** en lugar de inferir.
- [ ] Las diferencias de interpretación están preservadas.
- [ ] La consolidación es un paso registrado con criterio declarado.
- [ ] Los actores sintéticos están identificados como simulados.
- [ ] No se simulan personas reales.
- [ ] La comparación de flujos declara si el diseño permite atribuir diferencias.
- [ ] No se declara `SUPERIORIDAD_DE_UN_FLUJO` sin evidencia atribuible.

**Fin del documento.**
