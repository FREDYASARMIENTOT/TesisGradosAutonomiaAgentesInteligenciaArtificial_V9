# PREGUNTAS DE INVESTIGACIÓN

## Primarias

**PP1 — Divergencia.** ¿Difieren los dos roles revisores, y la diferencia se explica
por sus criterios declarados o es indistinguible de ruido?
*Respuesta:* Difieren (kappa 0,091) y la asimetría **coincide con las sensibilidades
declaradas**: B domina en la dimensión operativa (87,1 % vs 4,1 %) y A en la
académica (76,1 % vs 59,3 %). Es divergencia **de criterio**.

**PP2 — Resolución del ciclo.** ¿Qué proporción de las ofertas con novedad se corrige
y cuántas quedan con residuales?
*Respuesta:* El **85,80 %** se corrige tras devolución; el **15,89 %** conserva
novedades residuales y **679 expedientes escalan**.

**PP3 — Predictibilidad.** ¿Es predecible el resultado final del ciclo desde la
evaluación inicial?
*Respuesta:* **Parcialmente y de forma asimétrica.** El Evento 1 (requiere
devolución) sí es predecible (AUC 0,7714). El Evento 2 (lista para publicar)
**no lo es** (AUC 0,5000), por una razón estructural documentada.

## Secundarias

**PS1 — Complementariedad.** ¿La combinación de criterios supera a cada rol?
*Respuesta:* Sí. AUC combinado 0,7714 frente a 0,7325 (A) y 0,6260 (B); los
intervalos de confianza **no solapan** entre combinado y B.

**PS2 — Calibración.** ¿Generaliza la calibración fuera de muestra?
*Respuesta:* Sí. ECE de TEST baja de **0,4097 a 0,0175** con una escalera ajustada
solo en TRAIN.

**PS3 — Ceguera.** ¿Emiten los evaluadores su dictamen inicial sin conocer el del
otro?
*Respuesta:* Sí. 4.274 dictámenes con **0 hashes iguales** y campos aislados.

**PS4 — Trazabilidad.** ¿Puede reconstruirse qué versión estuvo vigente en cada etapa?
*Respuesta:* Sí. Cada versión registra origen, estado, hash y cambios; 5.025 ajustes
crean 5.025 versiones nuevas sin sobrescribir.

## De validez

**PV1 — ¿Se fuerzan cuotas de desacuerdo?**
No. El kappa emerge de aplicar rúbricas distintas a evidencia común.

**PV2 — ¿Se ajustó el evento para obtener un AUC agradable?**
No. El Evento 2 se reporta con AUC 0,5000 y su explicación estructural. Corregirlo
exigiría usar información que el evaluador inicial no posee.

**PV3 — ¿Se corrigió el criterio de hipótesis nula?**
Sí. Se sustituyó la comparación contra el máximo —in-falsable— por un contraste con
valor-p empírico, réplicas fijadas antes del análisis y **vector nulo crudo
publicado**.

**PV4 — ¿Se distingue la simulación de la evidencia institucional?**
Sí. Todo artefacto derivado está marcado `is_synthetic`; los actores se identifican
como `SIMULACION_SINTETICA`; ninguna cifra se presenta como medición de la
institución.

## Cómo se responde cada una

| Pregunta | Artefacto |
|---|---|
| PP1 | `06_ESTADISTICA/acuerdo/ACUERDO_RT01.json` |
| PP2 | `06_ESTADISTICA/comparacion_flujos/ANALISIS_CICLO_OFERTA_RT01.json` |
| PP3 | `06_ESTADISTICA/corp/CORP_RT01.json` + `DIAGNOSTICO_EVENTO2_RT01.json` |
| PS1 | `06_ESTADISTICA/corp/CORP_RT01.json` |
| PS2 | `06_ESTADISTICA/calibracion/CALIBRACION_RT01.json` |
| PS3 | `08_PRUEBAS/RESULTADO_PRUEBAS_RT01.json` (P08, P09) |
| PS4 | `05_EJECUCIONES/OFERTAS_VERSIONADAS.jsonl` |
| PV1–PV4 | `08_PRUEBAS/` + `09_AUDITORIA_ADVERSARIAL/` |
