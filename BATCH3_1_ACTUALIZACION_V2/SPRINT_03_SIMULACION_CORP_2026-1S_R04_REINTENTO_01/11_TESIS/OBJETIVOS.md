# OBJETIVOS

## Objetivo general

Construir y ejecutar un experimento reproducible que permita **observar y evaluar el
ciclo institucional de construcción, revisión, devolución, corrección, cierre,
enmienda y publicación de la oferta académica**, mediante simulación de roles con
criterios diferenciados, y medir su comportamiento con un análisis CORP completo,
auditado de forma independiente.

## Objetivos específicos

**OE1 — Recuperar y corregir R04.** Verificar la línea base histórica contra sus
artefactos y corregir los defectos que la auditoría dejó abiertos.
*Verificación:* `00_DIAGNOSTICO/LINEA_BASE_R04.md`, `HALLAZGOS_HISTORICOS.md`.

**OE2 — Proteger la fuente.** Seudonimización HMAC-SHA256 con claves DPAPI fuera del
árbol, y ausencia de docente representada como constante, nunca como identidad.
*Verificación:* `P01`, `P02`, `P03`.

**OE3 — Modelar dos niveles.** Unidad de oferta (nivel 1) y expediente de gestión con
versiones (nivel 2), manteniendo el vínculo entre versiones.
*Verificación:* `P04`, `P05`.

**OE4 — Construir escenarios declarados.** 15 escenarios versionados que cubren
novedad académica, operativa, simultánea, incompleta, contradictoria, horario,
docente, diferencia de versión, cambio post-cierre, afectación de inscripción, caso
limítrofe, asimetría, corrección parcial y reincidencia.
*Verificación:* `REGLAS_GENERACION_ESCENARIOS.json`, `P07`.

**OE5 — Simular actores con rúbricas independientes.** Coordinador constructor,
Secretaría Académica, Registro y Control y oráculo oculto, con dimensiones, pesos,
umbrales y sensibilidades **distintos y declarados**.
*Verificación:* `03_ACTORES_SIMULADOS/`, `P08`, `P09`.

**OE6 — Ejecutar el ciclo completo.** Estados de borrador a publicación, con ciclos de
devolución, ajuste, revalidación, enmienda post-cierre y escalamiento.
*Verificación:* `P10` a `P14`.

**OE7 — Ejecutar CORP completo.** Dos eventos separados, por rol y por flujo,
multiclase donde proceda, con calibración antes y después.
*Verificación:* `P19`, `CORP_RT01.json`.

**OE8 — Calibrar correctamente.** PAV solo en TRAIN, aplicado sin reajuste, con
bloques de rangos disjuntos; bootstrap agrupado.
*Verificación:* `P20`, `P22`.

**OE9 — Corregir el contraste de hipótesis nula.** Sustituir el criterio in-falsable
por un contraste preespecificado con valor-p empírico y vector nulo crudo publicado.
*Verificación:* `P17`, `CONTRASTE_H0_RT01.json`.

**OE10 — Medir divergencia y ciclo.** Acuerdo A/B, divergencia por escenario y
dimensión, métricas del ciclo y comparación de cuatro flujos.
*Verificación:* `P23`, `P24`.

**OE11 — Someter a auditoría independiente.** Un auditor separado con autoridad de
bloqueo.
*Verificación:* `09_AUDITORIA_ADVERSARIAL/`.

**OE12 — Sellar y declarar.** Manifiesto con hash canónico, verificación de solo
lectura y limitaciones explícitas.
*Verificación:* `manifiestos_rt01.py`, `verificar_rt01.py`.

## Objetivos de honestidad metodológica

**OH1.** Declarar los actores como simulaciones. **No** usar `VALIDACION_HUMANA_REAL`.
**OH2.** Reportar el resultado negativo del Evento 2 en lugar de ocultarlo.
**OH3.** No emitir `INSTITUCIONALIZADO_VERIFICADO` sin evidencia institucional real.
**OH4.** Declarar los escalamientos sin inventar la autoridad competente.
**OH5.** Distinguir calibración de discriminación y no confundirlas.
**OH6.** No perseguir un AUC, kappa o ECE específico.
