# LIMITACIONES — R04 REINTENTO 01

**Fecha UTC:** 2026-12-08T15:52:22.081921+00:00

Una limitación declarada es un resultado. Una limitación oculta es un defecto.

---

## Limitaciones de diseño

| ID | Limitación | Consecuencia |
|---|---|---|
| **L1** | **No hay evaluación humana real.** Los actores son `SIMULACION_SINTETICA`. | No puede compararse humano contra máquina. El "flujo humano" es una simulación de rol. |
| **L2** | **No hay independencia de modelo.** El auditor es el mismo modelo que el constructor. | La independencia es **de método**, no de modelo. |
| **L3** | **La referencia es sintética.** El oráculo deriva de escenarios declarados. | Los falsos positivos y negativos se miden contra el oráculo, no contra verdad institucional. |
| **L4** | **Los escenarios no estiman prevalencias institucionales.** Los pesos son de diseño. | El banco de desafío **no** mide con qué frecuencia ocurren novedades reales. |
| **L5** | **Los umbrales de rúbrica son convenciones.** Marcados `REGLA_SIMULADA_NO_VERIFICADA`. | No son procedimientos oficiales. |
| **L6** | **El ciclo es simulado.** | No hay evidencia de que el proceso ocurra así en la institución. |

## Limitaciones estadísticas

| ID | Limitación | Tratamiento |
|---|---|---|
| **L7** | El **Evento 2** discrimina poco (AUC 0.515601). | Se reporta con su explicación estructural. **No se optimiza.** |
| **L8** | Las probabilidades de los evaluadores son **ordinales discretas**, no continuas. | Se declara. El PAV agrupa por valores únicos. |
| **L9** | La **extrapolación del PAV** fuera del soporte de TRAIN no está garantizada. | Se marca; no se interpreta fuera del rango observado. |
| **L10** | La **grilla de sensibilidad de perfiles no se ejecutó**. | Se declara como no ejecutada en lugar de presentarla como evidencia. |

## Limitaciones de la fuente

| ID | Limitación | Tratamiento |
|---|---|---|
| **L11** | **15.832 actividades (49,57 %) no declaran docente.** | Es una ausencia real de la fuente. Provoca devoluciones legítimas que el coordinador no puede corregir. |
| **L12** | La fuente es una **fotografía**, no un historial. | Todo ciclo, devolución y enmienda es sintético. |
| **L13** | **La autoridad de escalamiento no está definida.** | Se declara `NO_VERIFICABLE`. **No se inventa un cargo.** |
| **L14** | **BATCH 9 no existe.** | No se simula ni se inventa. |

## Lo que NO se declara

| Declaración | Motivo |
|---|---|
| `VALIDACION_HUMANA_REAL` | Los actores son simulados |
| `VALIDACION_INSTITUCIONAL_REAL` | La fuente es una oferta, no un registro de uso |
| `INSTITUCIONALIZADO_VERIFICADO` | Exige evidencia institucional real: **no se emite** |
| Superioridad de un flujo | No se declara ganador sin evidencia |

---

## Sobre las correcciones tras la auditoría

La auditoría adversarial emitió **`BLOQUEA`** con 4 hallazgos críticos. Todos se
verificaron y se corrigieron. Entre ellos:

- Un **AUC de 0,5000** que se había publicado como "resultado negativo genuino"
  cuando era un **artefacto** por colapso del PAV.
- Una tabla de **sensibilidad declarada que era código muerto**.
- Una **contradicción del oráculo** en 125 expedientes.
- Una **prueba que era `return True` literal**.

Se documentan en `09_AUDITORIA_ADVERSARIAL/CORRECCIONES_RT01.md`.
