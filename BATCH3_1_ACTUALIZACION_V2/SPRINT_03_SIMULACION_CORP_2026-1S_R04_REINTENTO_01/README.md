# R04 REINTENTO 01 — Simulación del ciclo institucional de oferta académica

**Ronda:** `SPRINT_03_SIMULACION_CORP_2026-1S_R04_REINTENTO_01`
**Proyecto:** `TesisGradosAutonomiaAgentesInteligenciaArtificial_V9`
**Fuente:** Oferta académica 2026-1S · SHA-256 `47d76e67…46e1b0` **verificado**
**Idioma:** español (es-CO) · **Política:** DSH-ES-GLOBAL-001

---

## Qué es esta ronda

Un reintento experimental de R04 que incorpora el **ciclo institucional completo** de
la oferta académica como objeto de estudio: construcción por el coordinador, revisión
independiente por dos roles con criterios distintos, devolución, ajuste, revalidación,
cierre, **enmienda posterior al cierre** y publicación para inscripción.

**La diferencia esencial con R04:** la unidad de observación ya no es solo la oferta,
sino el **expediente de gestión con sus versiones vinculadas**.

> ⚠️ **Los actores son SIMULACIONES de rol.** No hay evaluación humana real ni
> validación institucional. Ver [Limitaciones](10_INFORMES/LIMITACIONES.md).

---

## Resultados principales

| Indicador | Valor |
|---|---:|
| Unidades de oferta | **4.274** |
| Expedientes de gestión | **4.274** |
| Versiones de oferta | **15.859** |
| Escenarios sintéticos | **15** |
| Devoluciones | **6.231** |
| Enmiendas post-cierre | **341** |
| Escalamientos | **1.136** |
| Fuga entre particiones | **0** |
| **AUC TEST · evento 1** | **0,9289** IC95 [0,9183; 0,9564] |
| **ECE TEST · evento 1** | **0,2848 → 0,0156** |
| AUC TEST · evento 2 | ≈0,516 (poco predecible, documentado) |
| Contraste H0 | **valor-p 0,004975** → rechaza H0 |
| Pruebas | **31/31 PASA** |
| Mutantes por aserción | **6/6** |

---

## Los tres hallazgos

**1. La divergencia entre roles es de criterio, no de ruido.** La asimetría por
dimensión es **invertida**: Registro y Control es severo en lo operativo, Secretaría
Académica en lo académico. Coincide con las sensibilidades declaradas en las rúbricas.
Si fuera ruido, la asimetría sería simétrica.

**2. La combinación de criterios complementarios mejora la discriminación.** El flujo
combinado supera a cada rol por separado.

**3. El evento de publicabilidad es mucho menos predecible que el de devolución.** La
razón es estructural: la publicabilidad depende del **desenlace del ciclo de
corrección**, no de la detección inicial. **No se optimiza.**

---

## Estructura

```text
SPRINT_03_SIMULACION_CORP_2026-1S_R04_REINTENTO_01/
├── 00_DIAGNOSTICO/          Línea base R04, hallazgos históricos, plan
├── 01_FUENTE_SEUDONIMIZADA/ Inventario, diccionario, unidades
├── 02_ESCENARIOS_SINTETICOS/Banco base, banco desafío, overlay, oráculo
├── 03_ACTORES_SIMULADOS/    Coordinadores, evaluadores A/B, oráculo, rúbricas
├── 04_WORKFLOWS/            Máquina de estados y los cuatro flujos
├── 05_EJECUCIONES/          Versiones, evaluaciones, devoluciones, ajustes, enmiendas
├── 06_ESTADISTICA/          Probabilidades, calibración, CORP, acuerdo, flujos
├── 07_FIGURAS/              7 figuras con trazabilidad declarada
├── 08_PRUEBAS/              Resultado de las 31 pruebas
├── 08_REGISTROS/            Manifiestos y hashes
├── 09_AUDITORIA_ADVERSARIAL/Informes del auditor y correcciones
├── 10_INFORMES/             CORP completo, comparación, ciclo, limitaciones
├── 11_TESIS/                Material de tesis
├── scripts/                 Pipeline reproducible
└── CHANGELOG.md
```

---

## Reproducir

```powershell
cd BATCH3_1_ACTUALIZACION_V2\SPRINT_03_SIMULACION_CORP_2026-1S_R04_REINTENTO_01

python scripts\boveda_rt01.py inicializar    # bóveda DPAPI
python scripts\fuente_rt01.py                # verifica SHA-256 y seudonimiza
python scripts\escenarios_rt01.py            # 15 escenarios + oráculo
python scripts\actores_rt01.py               # rúbricas independientes
python scripts\workflow_rt01.py              # ciclo completo
python scripts\estadistica_rt01.py           # CORP (~2 min)
python scripts\acuerdo_rt01.py               # acuerdo, divergencia, flujos
python scripts\diagnostico_evento2_rt01.py   # evento 2
python scripts\diagnostico_escalamiento_rt01.py
python scripts\figuras_rt01.py               # figuras
python scripts\pruebas_rt01.py               # 31 pruebas + 6 mutantes
python scripts\informes_rt01.py              # informes
python scripts\manifiestos_rt01.py           # sella
python scripts\verificar_rt01.py             # verifica (SOLO LECTURA)
```

**Requisitos:** Python 3.14 con `pandas`, `numpy`, `pyarrow`, `matplotlib`, `openpyxl`.
Windows (la custodia de claves usa DPAPI).

---

## Honestidad metodológica

### Lo que NO se declara

| Declaración | Motivo |
|---|---|
| `VALIDACION_HUMANA_REAL` | Los actores son simulaciones |
| `VALIDACION_INSTITUCIONAL_REAL` | La fuente es una oferta, no un registro de uso |
| `INSTITUCIONALIZADO_VERIFICADO` | Exige evidencia institucional real |
| Superioridad de un flujo | No se declara ganador sin evidencia |
| Integración de BATCH 9 | El lote no existe |

### Estados finales

```
R04_REINTENTO_COMPLETADO_SIMULACION_ROLES
R04_REINTENTO_COMPLETADO_FLUJO_OFERTA
R04_REINTENTO_COMPLETADO_CORP
R04_REINTENTO_COMPLETADO_AUDITORIA
```

### Errores propios documentados

El reintento **detectó y corrigió seis defectos propios**, dos de ellos graves:

- El sesgo de sensibilidad se aplicaba **incluso a expedientes sin novedad**, de modo
  que una oferta con score 1,0 y **cero hallazgos** era devuelta.
- El PAV **colapsaba a un bloque** con señales discretas, produciendo un AUC de 0,5000
  que se publicó como "resultado negativo genuino" cuando era un **artefacto**.

Ambos se documentan en
[Correcciones de la auditoría](09_AUDITORIA_ADVERSARIAL/CORRECCIONES_RT01.md).

> Un experimento que no puede exhibir sus errores no puede demostrar que los corrigió.

---

## Privacidad

La tabla de correspondencia token↔identidad vive **cifrada con DPAPI** en
`D:\…\_BOVEDA_R04_REINTENTO01\`, **fuera del árbol**. Las claves son independientes por
dominio, no se guardan en código ni logs, y no se entregan a los agentes.

**La ausencia de docente nunca recibe token de identidad:** se representa con la
constante `DOC_SIN_ASIGNAR`, y existe un control que **aborta** la ejecución si se
viola. Esto corrige el defecto R2-R04-03 de la ronda anterior.

**Verificado:** 0 coincidencias de los 1.193 nombres y 1.193 documentos reales de la
fuente en los artefactos del árbol. Control positivo de filtración funcionando.

---

## Informes

| Documento | Contenido |
|---|---|
| [INFORME_CORP_COMPLETO.md](10_INFORMES/INFORME_CORP_COMPLETO.md) | CORP completo, dos eventos, por rol y por flujo |
| [COMPARACION_EVALUADORES.md](10_INFORMES/COMPARACION_EVALUADORES.md) | Divergencia de criterio entre roles |
| [ANALISIS_CICLO_OFERTA.md](10_INFORMES/ANALISIS_CICLO_OFERTA.md) | Ciclo de versiones, devoluciones, enmiendas |
| [RESUMEN_EJECUTIVO.md](10_INFORMES/RESUMEN_EJECUTIVO.md) | Síntesis con cifras verificadas |
| [LIMITACIONES.md](10_INFORMES/LIMITACIONES.md) | Las 14 limitaciones declaradas |
| [CORRECCIONES_RT01.md](09_AUDITORIA_ADVERSARIAL/CORRECCIONES_RT01.md) | Qué encontró la auditoría y cómo se corrigió |
