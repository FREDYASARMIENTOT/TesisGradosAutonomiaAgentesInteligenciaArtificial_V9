# RESUMEN EJECUTIVO — R04 REINTENTO 01

**Ronda:** `SPRINT_03_SIMULACION_CORP_2026-1S_R04_REINTENTO_01`
**Proyecto:** TesisGradosAutonomiaAgentesInteligenciaArtificial_V9
**Fuente:** Oferta académica 2026-1S · SHA-256 verificado
**Fecha UTC:** 2026-12-08T15:52:22.081921+00:00 · **Idioma:** es-CO

---

## Qué se hizo

Se reconstruyó el experimento R04 incorporando el **ciclo institucional completo**
de la oferta académica: construcción por el coordinador, revisión independiente por
Secretaría Académica y Registro y Control, devolución, ajuste, revalidación, cierre,
enmienda posterior al cierre y publicación para inscripción.

La unidad de observación ya no es solo la oferta, sino **el expediente de gestión con
sus versiones**.

---

## Cifras principales

| Elemento | Valor |
|---|---:|
| Unidades originales | **4,274** |
| Actividades | 31,944 |
| Asignaturas | 1,433 |
| Docentes reales | 1,193 |
| Escenarios sintéticos | **15** |
| Expedientes | **4,274** |
| Versiones de oferta | **15,859** |
| Devoluciones | 5,578 |
| Ajustes del coordinador | 5,578 |
| Revalidaciones | 5,578 |
| Enmiendas post-cierre | 341 |
| Escalamientos | 747 |

### Ciclo

| Indicador | Valor |
|---|---:|
| Aprobados a la primera | 15.723 % |
| Corregidos tras devolución | 84.277 % |
| Con novedades residuales | 17.4778 % |

### Acuerdo entre evaluadores

| Métrica | Valor |
|---|---:|
| Pares | 4,274 |
| Cohen kappa | **-0.021882** |
| Acuerdo observado | 0.462564 |
| Discrepancias | 2,297 |

### CORP

| Evento | AUC TEST | IC95 | ECE antes → después |
|---|---:|---|---|
| 1 · Requiere devolución | **0.928872** | [0.908482, 0.947516] | 0.284817 → **0.015613** |
| 2 · Lista para publicar | 0.515601 | [0.459905, 0.564067] | 0.536529 → **0.019419** |

**Contraste de hipótesis nula:** valor-p empírico **0.004975** con
200 réplicas fijadas antes del
análisis → **rechaza H0**.

### Verificación

| Control | Resultado |
|---|---|
| Pruebas de aceptación | **34/34 PASA** |
| Mutantes detectados por aserción | **6/6** |
| Fuga entre particiones | **0** |
| PII expuesta | **0** |

---

## Comparación de flujos

| Flujo | AUC | Brier | ECE | F1 |
|---|---:|---:|---:|---:|
| A_HUMANO_SIMULADO | 0.736414 | 0.348816 | 0.368203 | 0.650932 |
| B_AGENTICO | 0.696288 | 0.238715 | 0.22802 | 0.688747 |
| C_HIBRIDO | 0.885644 | 0.176216 | 0.222529 | 0.698109 |
| D_MULTIAGENTE | 0.924866 | 0.103505 | 0.168638 | 0.902182 |

**No se declara ganador.** Las diferencias son descriptivas, medidas sobre
condiciones sintéticas comunes.

---

## Hallazgos principales

1. **La divergencia entre roles es de criterio, no de ruido.** Kappa
   -0.021882, con asimetría que coincide con las
   sensibilidades declaradas: Registro y Control domina en la dimensión operativa y
   Secretaría Académica en la académica.

2. **La combinación de criterios complementarios mejora la discriminación.**
   AUC del flujo combinado 0.928872 frente a
   0.725434 (A)
   y 0.841447 (B).

3. **La calibración generaliza fuera de muestra.** ECE en TEST
   0.284817 → 0.015613 sin reajuste.

4. **El evento de publicabilidad es mucho menos predecible** que el de devolución,
   por una razón estructural documentada.

5. **El escalamiento se explica por ausencias reales de la fuente.** La tasa es
   29.23 % entre unidades sin
   docente frente a 9.56 % entre
   unidades con docente.

---

## Advertencia de alcance

**Los actores son SIMULACIONES de rol.** No hay evaluación humana real ni validación
institucional. La simulación opera sobre la estructura real de la oferta, pero los
ciclos, devoluciones y enmiendas son **sintéticos**. No se afirma que el proceso
ocurra así en la institución.
