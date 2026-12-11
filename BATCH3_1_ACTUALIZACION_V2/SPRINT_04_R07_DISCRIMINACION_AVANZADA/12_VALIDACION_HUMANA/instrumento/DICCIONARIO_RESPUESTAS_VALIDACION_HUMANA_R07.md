# DICCIONARIO DE RESPUESTAS — VALIDACIÓN HUMANA R07-HV1

**Actividad:** `R07-HV1` · **Instrumento:** `R07-HV1-INSTR-1.0.0`
**Versión:** 1.0 (borrador)
**Idioma:** español de Colombia (es-CO)

---

## 1. Propósito

Define el significado exacto de cada campo y cada valor que produce el
instrumento, para que dos personas distintas interpreten igual una respuesta y
para que el análisis estadístico sea reproducible.

---

## 2. Campos de identificación

| Campo | Tipo | Valores | Obligatorio | Descripción |
|---|---|---|---|---|
| `id_evaluacion` | texto | `EV-<caso>-<validador>` | Sí | Identificador único de la respuesta |
| `id_caso` | texto | `CASO_HV-###` o `SYN-##` | Sí | Caso evaluado. `SYN-##` = sintético de capacitación |
| `id_validador_funcional` | texto | `VAL_...` | Sí | **Nunca** nombre ni correo |
| `version_instrumento` | texto | `R07-HV1-INSTR-1.0.0` | Sí | Versión congelada |
| `version_rubrica` | texto | `RUBRICA_R07_V2.0.0` | Sí | Rúbrica con la que se comparan las predicciones |
| `fecha_evaluacion` | fecha ISO | — | Sí | Marca temporal de la respuesta |

---

## 3. Campos de juicio

| Campo | Tipo | Valores | Obligatorio | Descripción |
|---|---|---|---|---|
| `constructo` | enumerado | `C1` · `C2` · `PROCESO` | Sí | **`C3` está prohibido**: el uso operativo no es juicio de calidad |
| `clasificacion` | enumerado | 5 valores | Sí | Ver §4 |
| `confianza` | enumerado | `BAJA` · `MEDIA` · `ALTA` | Sí | Confianza declarada por la persona |
| `justificacion` | texto | — | Sí | Fundamento del juicio |
| `fuentes_consultadas` | lista | Códigos de evidencia | No | Evidencia citada del expediente |
| `temporalidad_verificada` | booleano | `true`/`false` | Sí | ¿Verificó si la evidencia era previa o posterior? |
| `evidencia_suficiente` | booleano | `true`/`false` | Sí | ¿La evidencia alcanza para juzgar? |
| `estado_evidencia` | enumerado | 5 valores | Sí | Ver §5 |
| `regla_aplicada` | texto | `R-##` o `SIN_REGLA_DOCUMENTADA` | No | Regla invocada |
| `remision_requerida` | texto | Instancia | No | Solo si escala |
| `accion_sugerida` | enumerado | 4 valores | Sí | Ver §6 |
| `observaciones` | texto | — | No | Comentario libre |

---

## 4. Clasificación (`clasificacion`)

| Valor | Significado | Cuándo usarlo | Cuándo NO usarlo |
|---|---|---|---|
| `CONSISTENTE` | La evidencia **respalda** la coherencia del caso en el ámbito evaluado | Hay evidencia previa suficiente y no hay contradicción | Si no hay evidencia suficiente |
| `NO_CONSISTENTE` | Existe evidencia **suficiente** de contradicción o incumplimiento aplicable | Hay un hecho documentado que incumple una regla aplicable | Si el incumplimiento es solo sospecha |
| `INDETERMINADO` | La evidencia **no permite** emitir juicio | Falta información | Si hay contradicción entre fuentes presentes |
| `CONTRADICTORIO` | Las fuentes **sostienen afirmaciones incompatibles** | Dos evidencias presentes se oponen | Si simplemente falta un dato |
| `FUERA_DE_COMPETENCIA` | El caso requiere **otra instancia o especialidad** | No corresponde a su función | Si simplemente no sabe |

### Diferencia crítica

| Situación | Clasificación correcta |
|---|---|
| El campo está vacío y no hay más información | `INDETERMINADO` |
| El campo dice A y otro campo dice no-A | `CONTRADICTORIO` |
| El campo está vacío pero eso **no** prueba nada malo | `INDETERMINADO` (**nunca** `NO_CONSISTENTE`) |
| Un hecho documentado incumple una regla vigente | `NO_CONSISTENTE` |
| El caso es de Hábitat y usted es coordinación académica | `FUERA_DE_COMPETENCIA` |

---

## 5. Estado de la evidencia (`estado_evidencia`)

| Valor | Significado | Distinción clave |
|---|---|---|
| `EVIDENCIA_SUFICIENTE` | Hay evidencia y alcanza para juzgar | — |
| `AUSENCIA_DE_EVIDENCIA` | El dato **no está**. No prueba incumplimiento | **No** equivale al siguiente |
| `EVIDENCIA_DE_INCUMPLIMIENTO` | Hay un hecho documentado que incumple | Requiere hecho, no ausencia |
| `EVIDENCIA_CONTRADICTORIA` | Dos fuentes presentes se oponen | Ambas existen |
| `EVIDENCIA_POSTERIOR` | El dato se produjo **después** de publicar la oferta | No pudo usarse al decidir |

> **Regla irrenunciable.** `AUSENCIA_DE_EVIDENCIA` **nunca** se traduce a
> `NO_CONSISTENTE`. Una unidad sin docente declarado no es una unidad que
> incumple: es una unidad sobre la que la fuente no informa.

---

## 6. Acción sugerida (`accion_sugerida`)

| Valor | Significado |
|---|---|
| `AVANZAR` | El caso puede continuar su curso |
| `DEVOLVER` | Requiere ajuste antes de continuar |
| `DEJAR_INDETERMINADO` | No hay base para decidir; se deja abierto |
| `ESCALAR_OTRA_INSTANCIA` | Corresponde a otra instancia decidir |

---

## 7. Valores del Bloque A (`PROCESO`)

| Valor | Significado |
|---|---|
| `CORRECTO` | La representación coincide con el proceso conocido |
| `PARCIALMENTE_CORRECTO` | Coincide en parte; requiere precisiones |
| `INCORRECTO` | No corresponde a la práctica |
| `NO_CORRESPONDE_A_MI_FUNCION` | El paso no es de su competencia |
| `NO_TENGO_EVIDENCIA_SUFICIENTE` | No puede pronunciarse |

---

## 8. Estatus epistémico de las reglas

| Marca | Significado | Uso en el análisis |
|---|---|---|
| `[R]` | Relatada en sesión — testimonio | Evidencia débil; no es norma |
| `[D]` | Documentada en archivo verificable | Evidencia fuerte |
| `[P]` | Propuesta por un documento | **No** es práctica vigente |
| `[?]` | Por confirmar | **No** se trata como regla |

Un validador que declare `[R]` o `[?]` **no está equivocado**: está reportando
correctamente el estatus del conocimiento disponible.

---

## 9. Campos de control ético

| Campo | Valores | Regla |
|---|---|---|
| `estado_consentimiento` | `PENDIENTE` · `OTORGADO` · `RECHAZADO` · `NO_APLICA` | Sin `OTORGADO` la respuesta **no** se usa |
| `estado_autorizacion_etica` | Ídem | Sin `OTORGADO` la respuesta **no** se usa |
| `origen_respuesta` | `HUMANA_REAL` · `SIMULADA` | Solo `HUMANA_REAL` es evidencia |
| `hash_expediente` | SHA-256 | Vincula la respuesta al expediente mostrado |
| `hash_respuesta` | SHA-256 | Sella el contenido de la respuesta |

### Condición de evidencia utilizable

```
es_evidencia_utilizable:
    origen_respuesta          == HUMANA_REAL
AND estado_consentimiento     == OTORGADO
AND estado_autorizacion_etica == OTORGADO
```

Una respuesta que no cumpla las tres **se excluye del análisis** y se contabiliza
en `n_respuestas_simuladas_excluidas` o
`n_respuestas_sin_consentimiento_excluidas`. Nunca se descarta en silencio.

---

## 10. Valores de estado del protocolo

| Valor | Significado |
|---|---|
| `PROTOCOLO_VALIDACION_HUMANA_PREPARADO` | Instrumento, casos y consentimiento listos |
| `EVALUACION_HUMANA_NO_EJECUTADA` | No hay respuestas reales |
| `VALIDACION_HUMANA_EXPERTA_PROSPECTIVA` | Hay respuestas reales verificadas |

---

## 11. Métricas y su calculabilidad

| Métrica | Se calcula cuando | Si no | Resultado |
|---|---|---|---|
| Descriptivos | Hay ≥ 1 respuesta utilizable | — | `NO_CALCULABLE` |
| Acuerdo porcentual | ≥ 1 caso con 2 juicios | — | `NO_CALCULABLE` |
| Kappa de Cohen | Ambos evaluaron **los mismos** ≥ 2 casos | Conjuntos distintos | `NO_CALCULABLE` |
| Sensibilidad humana vs oráculo | **Nunca** | Siempre | `NO_CALCULABLE` por diseño |
| Combinación con benchmark | **Nunca** | Siempre | `NO_CALCULABLE` por diseño |

**Una métrica no calculable se explica con su motivo. Nunca se sustituye por cero.**

---

## 12. Glosario mínimo

| Término | Definición en este estudio |
|---|---|
| **V1** | Validación de contenido del proceso |
| **V2** | Validación humana experta de casos |
| **V3** | Validación institucional formal — **no se deriva de V1 ni V2** |
| **C1** | Cumplimiento y consistencia normativa |
| **C2** | Coherencia del contenido institucional |
| **C3** | Uso operativo posterior — **excluido del juicio de calidad** |
| **Y_HUMAN_EXPERT** | Etiqueta de la respuesta humana. **No** se convierte en `Y_REAL` |
| **Sesgo de incorporación** | Los validadores aportaron criterios al diseño; su juicio no es independiente del todo |
| **Expediente** | Documento anonimizado con las evidencias de un caso |
| **Subconjunto común** | Casos evaluados por más de una persona competente |
| **Adjudicación** | Evento posterior al juicio individual; **no** lo sustituye |
