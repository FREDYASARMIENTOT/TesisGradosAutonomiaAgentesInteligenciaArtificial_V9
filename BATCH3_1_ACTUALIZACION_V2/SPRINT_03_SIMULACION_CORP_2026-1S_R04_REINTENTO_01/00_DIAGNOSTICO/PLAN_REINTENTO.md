# PLAN DEL REINTENTO — R04 REINTENTO 01

**Ronda:** `SPRINT_03_SIMULACION_CORP_2026-1S_R04_REINTENTO_01`
**Fecha UTC:** 2026-12-08 · **Idioma:** es-CO

---

## 1. Objetivo del reintento

Ampliar R04 incorporando el **ciclo institucional de gestión de la oferta
académica** como unidad de observación, con actores simulados de criterio
diferenciado, y producir un análisis CORP completo auditado de forma independiente.

**Diferencia esencial con R04:** la unidad de observación ya no es solo la oferta,
sino el **expediente con sus versiones**.

---

## 2. Fases ejecutadas

| Fase | Contenido | Artefacto |
|---|---|---|
| 0 | Diagnóstico de R04 y línea base | `00_DIAGNOSTICO/` |
| 1 | Fuente verificada y seudonimizada | `01_FUENTE_SEUDONIMIZADA/` |
| 2 | Escenarios sintéticos y overlay | `02_ESCENARIOS_SINTETICOS/` |
| 3 | Actores y rúbricas independientes | `03_ACTORES_SIMULADOS/` |
| 4 | Máquina de estados y flujos | `04_WORKFLOWS/` |
| 5 | Ejecución del ciclo completo | `05_EJECUCIONES/` |
| 6 | Probabilidades, PAV, CORP | `06_ESTADISTICA/` |
| 7 | Figuras con trazabilidad | `07_FIGURAS/` |
| 8 | Pruebas y mutantes | `08_PRUEBAS/` |
| 9 | Auditoría adversarial | `09_AUDITORIA_ADVERSARIAL/` |
| 10 | Informes | `10_INFORMES/` |
| 11 | Documentación de tesis | `11_TESIS/` |

---

## 3. Decisiones de diseño

### 3.1 Dos niveles de análisis

Se conservan **unidad de oferta** (nivel 1) y **expediente de gestión** (nivel 2),
manteniendo el vínculo entre versiones. Esto obliga a **agrupar las particiones por
unidad**: todas las versiones de una oferta caen en la misma partición.

**Por qué importa:** sin ese agrupamiento habría **fuga entre versiones** —el mismo
expediente en TRAIN y en TEST—, un modo de contaminación que R04 no podía detectar
porque no tenía versiones.

### 3.2 Divergencia por criterio, no por sorteo

Las rúbricas de los dos evaluadores tienen **dimensiones, pesos, umbrales y
sensibilidades distintos y declarados antes de ejecutar**. La divergencia emerge de
aplicar criterios diferentes a evidencia común.

**Predicción falsable:** si es criterio, la asimetría debe ser **invertida** entre
dimensiones (B domina en operativa, A en académica). Si fuera ruido, sería simétrica.

### 3.3 Escenarios declarados, no aleatorios

15 escenarios versionados con pesos explícitos. **No se introducen errores aleatorios
sin justificación experimental.** Cada transformación registra campo, valor anterior,
valor nuevo, tipo de novedad y regla aplicada.

### 3.4 Separación de referencias

Cinco etiquetas que **nunca se fusionan**: oráculo, evaluador A, evaluador B,
coordinador y resultado del flujo. El oráculo es **oculto** y no recibe las
decisiones de los evaluadores.

---

## 4. Correcciones heredadas que se aplican desde el diseño

| Hallazgo histórico | Cómo se evita |
|---|---|
| ADV-R04-07 — criterio de H0 in-falsable | Contraste preespecificado con **valor-p empírico** y **vector nulo crudo publicado** |
| R2-R04-03 — ausencia como identidad | `DOC_SIN_ASIGNAR` con control que **aborta** si se viola |
| ADV-R04-05 — mutantes vacuos | Mutantes que **mutan el motor** y exigen detección **por aserción** |
| R3-R04-01 — verificador que escribe | Fases separadas: generación (escribe) y verificación (**solo lectura**) |
| R3-R04-03 — sello volátil | **Hash canónico** que neutraliza campos de tiempo |
| V9-ADV01 — `ERROR` como detección | `ERROR` se registra como **no detección** y falla el veredicto |
| ADV-R04-08 — cifras ambiguas | Se declaran los **tres universos de filas** |

---

## 5. Defectos propios detectados y corregidos durante la ejecución

| ID | Defecto | Detección |
|---|---|---|
| RT01-01 | PAV degeneraba con señales discretas (rangos solapados) | Verificación del ECE |
| RT01-02 | El PAV se ajustaba dentro del bucle y descartaba TRAIN | Verificación del ECE |
| RT01-03 | `P12` con criterio mal especificado | Auditoría adversarial |
| RT01-04 | Ruta de la fuente dejó de resolverse (carpeta renombrada) | Ejecución de pruebas |
| RT01-05 | **El sesgo de sensibilidad se aplicaba a expedientes sin novedad**, provocando que se devolvieran ofertas impecables | Diagnóstico de escalamiento |
| RT01-06 | La rúbrica de B trataba la ausencia de capacidad como fallo bloqueante, causando rechazo sistemático | Diagnóstico de escalamiento |

**RT01-05 es el más grave y el más instructivo:** una oferta con score 1.0 y cero
hallazgos recibía `p_dev = 0.475`, que supera el umbral de 0.45, y era devuelta. El
diagnóstico del escalamiento lo reveló: 367 expedientes del escenario
`E01_SIN_NOVEDAD` escalaban.

---

## 6. Puertas de verificación

| Puerta | Condición | Verificación |
|---|---|---|
| G1 Privacidad | 0 PII, bóveda aislada, ausencia ≠ identidad | `P01`, `P02`, `P03` |
| G2 Fuente | SHA-256 verificado, 3 universos declarados | `P04` |
| G3 Versiones | Toda versión con origen; ajustes crean versión nueva | `P05`, `P12` |
| G4 Referencia | Oráculo oculto sin predicciones | `P15` |
| G5 Divergencia | Ceguera e independencia verificadas | `P08`, `P09`, `M6` |
| G6 Ciclo | Devolución, ajuste, revalidación, enmienda | `P11`–`P14` |
| G7 Particiones | 0 fuga entre unidades | `P18` |
| G8 Estadística | CORP, PAV, bootstrap, contraste | `P19`–`P22` |
| G9 Integridad | Manifiesto y verificación de solo lectura | `manifiestos_rt01.py` |
| G10 Auditoría | Auditor independiente con veredicto | `09_AUDITORIA_ADVERSARIAL/` |

---

## 7. Regla de honestidad aplicada

1. **No se persigue un AUC, kappa o ECE específico.**
2. **No se ajustan** la referencia, las etiquetas, las probabilidades ni el contenido
   para alcanzar una métrica deseada.
3. **Se corrigen** defectos de programación y definiciones mal especificadas mediante
   enmiendas versionadas y documentadas.
4. **No se corrige** un resultado estadístico desfavorable cambiando retrospectivamente
   la hipótesis, los datos o el criterio.
5. **Un CORP completo puede revelar mala calibración o ausencia de discriminación:
   eso también es un resultado.**

**Consecuencia observable:** el Evento 2 se reporta con discriminación modesta, y el
cambio de sus cifras se documenta como **corrección de un artefacto**, no como mejora
de un resultado.
