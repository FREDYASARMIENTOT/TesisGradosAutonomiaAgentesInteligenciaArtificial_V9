# CIERRE DEL SPRINT 05 / R08 — CONDICIONES Y ESTADO

**Sprint:** `SPRINT_05_R08_DISCERNIMIENTO_SINTETICO`
**Versión del núcleo:** `R08-CORE-1.0.0` · **Pipeline:** `R08-PIPELINE-1.1.0`
**Fecha:** 2026-12-11 (revisado tras auditoría adversarial) · **Idioma:** español de Colombia (es-CO)

---

## 1. Estado final

```
R08_EJECUTADO_CON_LIMITACIONES
R08_OBJETIVO_75_NO_ALCANZADO
```

**No se declara `R08_CERRADO_TECNICAMENTE`.** Persisten una limitación de gobernanza no
resuelta, el rediseño pendiente de dos jueces y la ausencia de evaluación humana real.

**Tampoco se declara éxito.** El objetivo del 75 % **no se alcanza** con la cadena
probabilística declarada. Un veredicto favorable anterior se perdió al corregir un defecto
metodológico real, y **se conserva como pérdida**.

---

## 2. Historia de esta revisión: por qué cambió el veredicto

Este sprint se ejecutó dos veces sobre el mismo diseño. La segunda corrigió defectos que la
primera no había detectado.

| Momento | Veredicto | BA | Qué medía realmente |
|---|---|---:|---|
| Ejecución inicial | `R08_OBJETIVO_75_ALCANZADO_EN_TEST_SINTETICO` | 0,7919 | La señal **cruda** (`p_modelo`) |
| **Ejecución corregida** | **`R08_OBJETIVO_75_NO_ALCANZADO`** | **0,7030** | La cadena declarada (`p_calibrada`) |

### 2.1 Defectos detectados y corregidos

| # | Defecto | Severidad | Detección | Estado |
|---|---|---|---|---|
| 1 | `p_decision ≠ p_calibrada`: el pipeline declaraba la cadena completa pero decidía sobre la señal cruda | **CRÍTICO** | Verificación del investigador durante la preparación de la sustentación | **CORREGIDO** |
| 2 | El experimento **no era reproducible**: `hash()` de Python se aleatoriza por proceso | **CRÍTICO** | Auditoría adversarial independiente | **CORREGIDO** |
| 3 | La banda de gobernanza HITL quedó **inoperante** (0 % de remisión por discontinuidad de la señal) | **ALTO** | Auditoría adversarial + verificación del constructor | **DECLARADO**, no resuelto |
| 4 | La mitad de la arquitectura es **inerte**: el flujo de roles simulados tiene AUC 0,50 exacto | **ALTO** | Auditoría adversarial | **DECLARADO** |
| 5 | El resultado es un **pico, no una meseta**: 40,8 % del TEST a ±0,01 del umbral | **ALTO** | Auditoría adversarial | **DECLARADO** |
| 6 | Se afirmó que «PAV no puede cambiar el AUC» | **MEDIO** | Verificación del constructor | **CORREGIDO**: exige inyectividad |

**Ningún defecto se corrigió ajustando el resultado para recuperar el umbral.** El objetivo se
perdió y se publicó como pérdida.

### 2.2 El hallazgo científico central

**Calibrar y discriminar entran en conflicto en esta señal.**

| Efecto de PAV | Medición |
|---|---|
| Calibración | **Mejora 8,5×** (ECE 0,2382 → 0,0281) — la única meta que se alcanza |
| Discriminación | **Empeora** (AUC 0,7941 → 0,7174) |

**Mecanismo cuantificado:** un bloque isotónico de 1.685 casos colapsa 200 valores crudos en la
constante 0,27181 y arrastra 555 de las 764 unidades del TEST. Eso convierte 43.742 pares
concordantes en empatados:

```
ΔAUC = −43.742/2 / (335 × 429) = −11.014,5 / 143.715 = −0,076641269
```

El cálculo coincide con el ΔAUC medido **hasta el sexto decimal**.

> **Esto refuta la afirmación previa de que una transformación monótona no puede cambiar el
> AUC.** La afirmación correcta exige **inyectividad**, y la regresión isotónica es
> **escalonada**.

---

## 3. Verificación de las 28 condiciones de cierre

| # | Condición | Estado | Evidencia |
|---|---|---|---|
| 1 | Auditoría R07 documentada | **CUMPLIDA** | `00_AUDITORIA_PREVIA/AUDITORIA_PREVIA_R07_PARA_R08.md` |
| 2 | OpenSpec con propuesta válida | **CUMPLIDA** | `openspec validate` → *is valid* (exit 0) |
| 3 | Arquitectura especificada | **CUMPLIDA** | `design.md` + 6 deltas de especificación |
| 4 | Datos completamente sintéticos | **CUMPLIDA** | `dataset_kind = SYNTHETIC` en todo registro |
| 5 | Unidades analíticas consolidadas | **CUMPLIDA** | 4.000 unidades · integridad **PASA** |
| 6 | Agrupación de registros reproducible | **CUMPLIDA** | `R08-AGG-V1` · 62.297 registros conservados |
| 7 | Pregrado y posgrado representados | **CUMPLIDA** | 2.000 + 2.000 · reglas diferenciadas |
| 8 | Los diez pasos integrados | **CUMPLIDA** | `TRAYECTORIA_10_PASOS_R08` |
| 9 | Cuatro roles humanos simulados producen decisiones | **CUMPLIDA** | 16.000 decisiones · desacuerdo 17,8 % |
| 10 | Cinco jueces producen resultados diferenciados | **CUMPLIDA** | `TODOS_LOS_JUECES_VARIAN` · 20.000 juicios |
| 11 | La referencia es independiente | **CUMPLIDA** | Forzar flujos altera **0** unidades |
| 12 | Probabilidades por juez publicadas | **CUMPLIDA** | `PROBABILIDADES_JUECES_R08` |
| 13 | Ponderación reproducible | **CUMPLIDA** | Pesos suman 1 · `hash_pesos` publicado |
| 14 | Rendimiento medido en TEST reservado | **CUMPLIDA** | Acta del ciego: 1 evaluación |
| 15 | Objetivo del 75 % evaluado | **CUMPLIDA** | BA 0,7030 · Macro-F1 0,7031 · AUC 0,7174 → **no alcanzado** |
| 16 | PAV implementado y documentado | **CUMPLIDA** | `R08-PAV-1.0.0` · monotono **PASA** |
| 17 | CORP implementado y documentado | **CUMPLIDA** | `R08-CORP-1.0.0` con versión y línea base |
| 18 | Bootstrap agrupado ejecutado | **CUMPLIDA** | 584 grupos · 180 poblados · 1.000 réplicas |
| 19 | Vectores de réplicas conservados | **CUMPLIDA** | 1.000 réplicas en JSON y Parquet |
| 20 | Excel y JSON coinciden | **CUMPLIDA** | Ambas fuentes del mismo objeto de ejecución |
| 21 | Gráficas generadas desde resultados | **CUMPLIDA** | 25 figuras desde el JSON |
| 22 | Manifiestos y hashes completos | **CUMPLIDA** | Artefactos con SHA-256 |
| 23 | Skills con propuestas y pruebas de regresión | **CUMPLIDA** | `EVOLUCION_SKILLS_R08.md` |
| 24 | Changelog actualizado | **CUMPLIDA** | `CHANGELOG_R08.md` |
| 25 | Auditoría adversarial resuelta | **PENDIENTE** | 8 hallazgos; 2 críticos corregidos, 1 alto declarado sin resolver |
| 26 | Informe científico completo | **CUMPLIDA** | 34 secciones con veredicto corregido |
| 27 | Límites de la simulación declarados | **CUMPLIDA** | Informe §31 · JSON `limitaciones` |
| 28 | Cambios preparados para revisión GitHub | **CUMPLIDA** | Sin confirmar, conforme a restricción |

**Cumplidas: 27 de 28.** La pendiente es la gobernanza HITL, no resuelta.

---

## 4. Resultado del objetivo (corregido)

| Criterio | Umbral | TEST (escenario A) | IC95 agrupado | ¿Cumple? |
|---|---:|---:|---|---|
| Balanced Accuracy | ≥ 0,75 | **0,7030** | [0,6736 · 0,7330] | **No** |
| Macro-F1 | ≥ 0,75 | **0,7031** | [0,6702 · 0,7372] | **No** |
| AUC-ROC | ≥ 0,75 | **0,7174** | [0,6888 · 0,7478] | **No** |

**Ningún límite inferior del IC95 supera el umbral.** Valor puntual e intervalo coinciden en la
dirección: el rendimiento **no** supera el 75 % en este mundo sintético.

### 4.1 Los tres escenarios

| Escenario | AUC (cruda) | Balanced Accuracy | Macro-F1 | Estado |
|---|---:|---:|---:|---|
| A · Ideal | 0,7941 | **0,7030** | 0,7031 | `R08_OBJETIVO_75_NO_ALCANZADO` |
| B · Realista | 0,6437 | 0,6368 | 0,6371 | `R08_OBJETIVO_75_NO_ALCANZADO` |
| C · Adversarial | 0,5649 | 0,5776 | 0,5643 | `R08_OBJETIVO_75_NO_ALCANZADO` |

**Ninguno alcanza el umbral.** No se promedian.

---

## 5. Metas de calibración

| Meta | Objetivo | Resultado | ¿Cumple? |
|---|---:|---:|---|
| **ECE** | ≤ 0,05 | **0,0281** | **Sí** |
| Brier Score | ≤ 0,15 | 0,1881 | No |
| Log Loss | ≤ 0,50 | 0,5840 | No |

**Solo el ECE alcanza su meta**, y es precisamente lo que PAV optimiza.

> **Advertencia:** la constante trivial tiene **mejor ECE** que el modelo (0,0126 frente a
> 0,0281). Publicar la comparación era obligatorio precisamente para detectar esto: el ECE
> aislado no es criterio suficiente. Brier, Log Loss y AUC del modelo son claramente mejores.

---

## 6. Verificaciones de integridad

| Verificación | Resultado |
|---|---|
| R01–R07 intactas (8 hashes SHA-256) | **INTACTO** |
| Commits realizados por R08 | **0** |
| Operaciones destructivas ejecutadas | **0** |
| Fuentes institucionales leídas | **Ninguna** |
| Datos personales incorporados | **Ninguno** |
| Pruebas del núcleo | **74 passed** |
| Reproducibilidad entre procesos | **3/3 hashes idénticos** |
| Validación OpenSpec | **is valid** (exit 0) |
| Reconciliación informe ↔ JSON | **Automática, ejecutada** |

---

## 7. Declaraciones prohibidas NO emitidas

```
VALIDACION_HUMANA_REAL
VALIDACION_INSTITUCIONAL_REAL
INSTITUCIONALIZADO_VERIFICADO
GENERALIZACION_EMPIRICA_ENTRE_DOMINIOS
SUPERIORIDAD_DE_UN_FLUJO
R08_VALIDADO
```

---

## 8. Limitaciones que impiden el cierre

| # | Limitación | Consecuencia |
|---|---|---|
| 1 | **El objetivo del 75 % no se alcanza** | Resultado negativo conservado |
| 2 | **Calibrar degrada la discriminación** | Conflicto no resuelto entre ECE y AUC |
| 3 | **La banda HITL quedó inoperante** | 0 % de remisión; no hay control de incertidumbre efectivo |
| 4 | **Solo 3 de 5 jueces aportan señal** | J3 aporta 0; J5 perjudica (−0,0116) |
| 5 | **La mitad de la arquitectura es inerte** | El flujo de roles simulados tiene AUC 0,50 exacto |
| 6 | **Resultado de máxima fragilidad** | 40,8 % del TEST a ±0,01 del umbral |
| 7 | **El IC95 no incorpora la varianza del umbral** | El intervalo real sería más ancho |
| 8 | Resultados **sintéticos** | No son evidencia institucional |
| 9 | **Sin evaluación humana real** | `R07-HV1` sigue sin ejecutarse |
| 10 | **Sin revisión por pares humanos** | Auditoría de método, no de modelo |

---

## 9. Preparación para GitHub

Los cambios están **en el árbol de trabajo, sin confirmar**. Se requiere autorización expresa
del investigador. **No se ejecutó `git commit`, `git push` ni operación sobre el remoto.**

**Contenido preparado:**

- `openspec/changes/sprint-05-r08-discernimiento-sintetico/` (propuesta validada)
- `PLATAFORMA_VALIDACION_EXPERIMENTAL_TESIS/engines/r08/` (módulos del motor)
- `PLATAFORMA_VALIDACION_EXPERIMENTAL_TESIS/tests/r08/` (**74 pruebas**)
- `PLATAFORMA_VALIDACION_EXPERIMENTAL_TESIS/scripts/*_r08.py` y de presentación
- `BATCH3_1_ACTUALIZACION_V2/SPRINT_05_R08_DISCERNIMIENTO_SINTETICO/` (artefactos completos)

**Exclusiones verificadas:** sin `.env`, sin secretos, sin tokens, sin credenciales, sin
archivos temporales, sin datasets sensibles, sin información personal.

**Pendiente de limpieza:** los scripts `_audit_*.py` y el directorio `_audit_snapshot_r08/`
dejados por el auditor como evidencia. Pueden eliminarse una vez revisados.

---

## 10. Próximo paso

1. **Rediseñar la gobernanza HITL** para una señal discreta (reglas por bloque, no por banda
   continua). Es la limitación ALTA no resuelta.
2. **Rediseñar o retirar J3 y J5.** J3 no aporta y J5 perjudica.
3. **Rediseñar el flujo de roles simulados**, cuyo AUC es 0,50 exacto.
4. **Publicar la curva de BA en función del umbral** en lugar de un único punto.
5. **Ejecutar `R07-HV1`** con evaluadores humanos autorizados.
6. Decidir sobre la publicación en GitHub.

> **Recordatorio final.** R08 **no alcanza** el objetivo del 75 % con la cadena declarada. Lo
> que sí demuestra es algo distinto y quizá más útil: que la arquitectura **opera de extremo a
> extremo**, que su referencia **es independiente por prueba**, y que **calibrar y discriminar
> entran en conflicto** en esta señal. Ese conflicto es el problema real que queda abierto.
