# Protocolo HITL — Intervención humana como evento independiente

**Propósito.** Definir cómo una persona interviene en el discernimiento sin destruir el resultado del
agente ni la trazabilidad.

**Regla central.** La intervención humana es un **evento independiente**. **Nunca sobrescribe** el
resultado previo del agente. Ambas cosas quedan consultables por separado.

---

## 1. Flujo híbrido

```
Discernimiento del agente  ──►  Punto de intervención humana  ──►  Decisión final
        (se conserva)                  (evento nuevo)              (con procedencia)
```

1. La IA produce un **discernimiento inicial**, con su probabilidad y su justificación.
2. Una **persona autorizada** revisa la evidencia.
3. La persona puede: **aceptar**, **rechazar**, **modificar** o **escalar** la decisión.
4. La intervención se registra como **evento independiente**.
5. La decisión final declara **su procedencia**: agente, humano o híbrida.

---

## 2. Tipos de intervención

| Tipo | Significado |
|---|---|
| `APROBACION` | La persona acepta la decisión del agente |
| `RECHAZO` | La persona rechaza la decisión del agente |
| `SOLICITUD_EVIDENCIA` | La persona pide más evidencia antes de decidir |
| `SOLICITUD_CORRECCION` | La persona pide corregir el contenido o el proceso |
| `REVISION_CONTRADICCIONES` | La persona atiende una contradicción abierta |
| `ADJUDICACION` | La persona resuelve una discrepancia entre evaluadores |
| `EXCEPCION` | La persona aplica una excepción declarada |
| `CIERRE` | La persona cierra el expediente |

Cada intervención se **asocia a la unidad y a la ejecución** correspondientes.

---

## 3. Qué conserva cada intervención

| Campo | Contenido |
|---|---|
| `intervention_id` | Identificador del evento |
| `record_id` / `unit_id` | Unidad intervenida |
| `run_id` / `phase_id` | Ejecución y fase del punto de intervención |
| `intervention_type` | Uno de los tipos de §2 |
| `human_actor_id` | Identificador **seudonimizado** de la persona |
| `human_actor_type` | `HUMANO_REAL` o `SIMULADO` (**explicitado**) |
| `prior_agent_decision` | Decisión del agente, **conservada sin modificar** |
| `prior_probability` | Probabilidad previa, conservada |
| `intervention_content` | Qué hizo la persona |
| `justification` | Por qué |
| `evidence_considered` | Evidencia que la persona revisó |
| `resulting_decision` | Decisión resultante |
| `provenance` | `AGENTE` · `HUMANO` · `HIBRIDA` |
| `timestamp` | Marca temporal |

---

## 4. Reglas de oro del HITL

1. **No sobrescribir.** La decisión del agente permanece; la humana se añade.
2. **Consultables por separado.** Se puede ver qué dijo el agente y qué dijo la persona.
3. **Procedencia explícita.** La decisión final declara de dónde viene.
4. **Naturaleza del actor explícita.** `HUMANO_REAL` o `SIMULADO`; nunca ambiguo.
5. **Registro completo.** Una intervención sin justificación no es una intervención trazable.
6. **Sin simulación de personas reales.** Un actor sintético no se presenta como funcionario.

---

## 5. Puntos de intervención configurables

La intervención puede configurarse, entre otros, en:

- Antes del dictamen (revisión de la interpretación).
- Ante `CONTRADICCION_ABIERTA`.
- Ante `EVIDENCIA_INSUFICIENTE` (decidir si se busca más evidencia).
- Ante `REQUIERE_REVISION_HUMANA`.
- Sobre probabilidades en la **banda de indiferencia**.
- Antes del cierre o de la publicación.

Si el workflow **no** configura intervención humana, la fase correspondiente se registra
`NO_APLICA` **conservando la justificación**, y no se presenta como ejecutada.

---

## 6. Estado de la evaluación humana

| Estado | Significado |
|---|---|
| `EVALUACION_HUMANA_NO_DISPONIBLE` | No hay evaluadores humanos autorizados |
| `INTERVENCION_REAL_REGISTRADA` | Una persona real intervino |
| `INTERVENCION_SIMULADA_REGISTRADA` | Un actor sintético intervino, declarado como tal |
| `NO_APLICA` | El workflow no configura intervención |

**Prohibición:** no se etiqueta como humana una intervención simulada, ni se declara
`VALIDACION_HUMANA_REAL` sin evaluadores humanos reales.

---

## 7. Banda de indiferencia y abstención

Cuando la probabilidad calibrada cae en la banda de indiferencia, el sistema **puede abstenerse** y
solicitar revisión humana. Reglas:

- La banda se define **antes** de observar los resultados reservados.
- La banda **no se elimina** para forzar una decisión binaria.
- Un umbral no se modifica después de conocer TEST.
- La abstención es un resultado **legítimo**, no un fracaso.

---

## 8. Checklist

- [ ] La decisión del agente se conservó sin modificar.
- [ ] La intervención tiene justificación y evidencia considerada.
- [ ] La procedencia de la decisión final está declarada.
- [ ] La naturaleza del actor es explícita (`HUMANO_REAL` / `SIMULADO`).
- [ ] No se simuló ninguna persona real.
- [ ] Los datos del actor humano están seudonimizados.
- [ ] Si no hay intervención configurada, la fase se registró `NO_APLICA` con justificación.
- [ ] La banda de indiferencia está definida y no se eliminó.
- [ ] Ningún umbral se cambió tras observar TEST.

**Fin del documento.**
