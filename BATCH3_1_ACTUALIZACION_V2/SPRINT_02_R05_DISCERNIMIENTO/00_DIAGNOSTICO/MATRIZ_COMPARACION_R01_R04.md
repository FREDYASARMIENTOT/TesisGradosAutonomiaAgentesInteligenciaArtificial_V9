# MATRIZ DE COMPARACIÓN R01 – R04 — LÍNEA BASE HISTÓRICA PARA R05

**Proyecto:** `TesisGradosAutonomiaAgentesInteligenciaArtificial_V9`
**Sprint:** `SPRINT_02_R05_DISCERNIMIENTO_CONFIGURABLE`
**Etapa:** ETAPA 0 — EXPLORE
**Fecha UTC:** 2026-12-08
**Idioma:** español de Colombia (es-CO) · Política DSH-ES-GLOBAL-001

> **Método.** Inventario de **solo lectura** sobre V8 (histórico) y V9. Cada fila se verificó con
> `Test-Path`, lectura directa de manifiestos y artefactos, y **recomputación SHA-256 real**.
> Nada se estima. Lo ausente se declara `NO_DOCUMENTADO` o `NO_DISPONIBLE`.
>
> **Regla de nomenclatura aplicada** (exigida por §3.1 del encargo): se distinguen siempre cinco
> identificadores que NO son intercambiables — identificador lógico de ronda · nombre físico de
> carpeta · identificador interno de ejecución · periodo · versión del algoritmo.

---

## 1. Diferenciación obligatoria de identificadores

| Ronda lógica | Nombre físico de carpeta | Identificador interno de ejecución | Periodo | Repositorio |
|---|---|---|---|---|
| **R01** | `SPRINT_03_SIMULACION_CORP_2026-1S_R01` | `SPRINT_03_SIMULACION_CORP_2026-1S_R01` | 2026-1S | **V8** |
| **R02** | `SPRINT_03_SIMULACION_CORP_2026-1E_R02` | **`SIM_R02_2026-1E_V1`** ⚠ | 2026-1E | **V8** |
| **R03** | `SPRINT_03_SIMULACION_CORP_2026-1S_R03` | `NO_DECLARADO` | 2026-1S | **V8** |
| **R04 original** | `SPRINT_03_SIMULACION_CORP_2026-1S_R04` | `NO_DECLARADO` | 2026-1S | **V8** |
| **R04 reintento** | `SPRINT_03_SIMULACION_CORP_2026-1S_R04_REINTENTO_01` | sufijo interno `_RT01` | 2026-1S | **V9** |

> ⚠ **Hallazgo de nomenclatura.** El `simulation_run_id` de R02 (`SIM_R02_2026-1E_V1`) **no
> coincide** con el nombre de su carpeta ni con el patrón de las demás rondas. Fuente:
> `..._R02\09_MANIFIESTOS\MANIFIESTO_BANCO_R02.json`.

> ⚠ **Corrección a `AGENTS.md`.** El `AGENTS.md` de V9 §5.1 afirma que
> `SPRINT_03_SIMULACION_CORP_2026-1S_R04` «está en V9 pero es del periodo 2026-1S».
> **Verificado como FALSO con `Test-Path`:** esa ruta **no existe en V9**; existe únicamente en
> V8. La única carpeta en `V9\BATCH3_1_ACTUALIZACION_V2` es `..._R04_REINTENTO_01`.
> **No se edita `AGENTS.md`** (es un documento del investigador); se reporta el hallazgo.

---

## 2. Matriz comparativa — 14 ejes

| Eje | R01 | R02 | R03 | R04 original | R04 reintento |
|---|---|---|---|---|---|
| **Objetivo** | Ronda demostrativa del circuito CORP | Banco de casos **ambiguos** (no decidible) | Evaluación adversarial + calibración CORP | Reconstrucción con protección de datos desde el origen | Ciclo institucional **completo** como objeto de estudio |
| **Fuente** | Oferta 2026-1S | Oferta 2026-1E | Oferta 2026-1S | Oferta 2026-1S | Oferta 2026-1S |
| **SHA-256 fuente** | `47d76e67…6e1b0` | `3902be76…01b43` | `47d76e67…6e1b0` | `47d76e67…6e1b0` | `47d76e67…6e1b0` |
| **Unidad de análisis** | Periodo+Id.Asignatura+Grupo | Periodo+Id.Asignatura+Grupo | Periodo+Id.Asignatura+Grupo | Id.Asignatura+Grupo | **Expediente de gestión con versiones** |
| **Muestra en banco** | **600** (500 benchmark + 100 robustez) | **1.065** unidades | **1.544** unidades | **4.274** unidades | **4.274** expedientes / **15.859** versiones |
| **Particiones** | **NO_APLICA** (benchmark/robustez + LOO/k-fold 5) | train 665 · test 400 · test_ciego 120 | TRAIN 923 · VAL 235 · TEST 232 · CIEGO 154 | TRAIN 2.564 · VAL 641 · TEST 641 · CIEGO 428 | TRAIN 2.564 · VAL 641 · TEST 641 · CIEGO 428 |
| **AUC TEST** | **1,0000** ⚠ artefacto | **0,8205** | **0,6616** | **0,5914** | **0,928872** (Evento 1) |
| **Brier post TEST** | **0,000000** ⚠ | 0,1126 | `NO_DOCUMENTADO` | 0,206872 | 0,166054 |
| **LogLoss TEST** | **0,000000** ⚠ | **NO_DISPONIBLE** | 0,9711 | 0,603231 | 0,46877 |
| **ECE pre → post TEST** | 0,356188 → **0,000000** ⚠ | 0,3807 → 0,0329 | 0,0648 → **0,0883** ⚠ empeora | 0,270696 → 0,028803 | 0,391615 → 0,017938 |
| **PAV / isotónica** | Sí (LOO, k-fold 5) · **sin TRAIN/TEST** | Sí · **solo train** (665) · 32 bloques | Sí · **solo TRAIN** (566) · 47 bloques | Sí · **solo TRAIN** · 20 bloques | Sí · **solo TRAIN** · 8 bloques |
| **Bootstrap** | Mencionado; **semilla NO_DOCUMENTADA** | Sí · 2.000 réplicas · semilla 20261207 · **agrupamiento NO_DOCUMENTADO** | Sí · 2.000 réplicas · **semilla NO_DOCUMENTADA** | Sí · **agrupado por ASIGNATURA_TOKEN** · 2.000 réplicas · **semilla NO_DOCUMENTADA** | Sí · **agrupado por unidad** · 2.000 réplicas · **semilla NO_DOCUMENTADA** |
| **Roles / agentes** | 4 actores sintéticos + A/B + jueces F1–F5 | Subagentes 1/2/3 + A/B + adjudicador C + F1–F5 | A/B + adjudicador C + adversarial | **5 roles F1–F5** + coordinador + 4 subagentes | 4 actores simulados + 2 rúbricas invertidas |
| **Skills** | 7 `skill-rol-sim-*` (en `V8\.dsh\skills\`) | Reutiliza las de R01 | 8 `-r03` (en `V8\...\.dsh\skills\`) | 5 `SKILL_F1_R04…F5_R04` v1.0 | 2 rúbricas + 4 flujos |
| **Validación sintética** | **SÍ** | **SÍ** | **SÍ** | **COMPLETADA** | **SÍ** |
| **Validación agéntica** | **SÍ** | **SÍ** | **SÍ** | **COMPLETADA** | **SÍ** |
| **Validación humana** | **NO** | **NO EJECUTADO** | **NO** | **NO REALIZADA** | **NO** |
| **Validación institucional** | **NO** | **NO** | **NO** | **NO** | **NO** (`INSTITUCIONALIZADO_VERIFICADO` no se emite) |
| **Integridad verificada** | **72/76** ⚠ 4 fallan | **74/77** ⚠ 3 fallan | **90/90** ✅ | **258/259** ⚠ 1 falla | **135/135** ✅ |
| **Estado declarado** | `DEMO_CORP_SINTETICA_COMPLETA_CON_OBSERVACIONES` | `DEMO_R02_FIABILIDAD_DEMOSTRADA` | `DEMO_CORP_R03_COMPLETA_CON_OBSERVACIONES` | `R04_COMPLETADO_CON_LIMITACIONES` | `R04_REINTENTO_COMPLETADO_SIMULACION_ROLES` |

**Cifra de validación humana en las cinco rondas: 0 evaluadores reales.**
**Cifra de validación institucional en las cinco rondas: 0.**

---

## 3. Hallazgos de integridad — verificados por recomputación SHA-256

### H-1 — R01 y R02: siete hashes que NO verifican

| Ronda | Archivo | Patrón |
|---|---|---|
| R01 | `10_PRUEBAS/RESULTADOS_PRUEBAS_SUBAGENTE_3.json` | — |
| R01 | `AUDITORIA_ADVERSARIAL_SIM.json` | — |
| R01 | `MANIFIESTO_INTEGRIDAD_SIM.json` | **auto-referencia** |
| R01 | `RESULTADOS_PRUEBAS_SIM.json` | — |
| R02 | `10_PRUEBAS/RESULTADOS_PRUEBAS_SUBAGENTE_3_R02.json` | — |
| R02 | `MANIFIESTO_INTEGRIDAD_R02.json` | **auto-referencia** |
| R02 | `RESULTADOS_PRUEBAS_R02.json` | — |

**Causa Raíz:** son exactamente los artefactos **generados al final del cierre** (pruebas,
auditoría y el propio manifiesto). El manifiesto se selló **antes** de que esos archivos
recibieran su escritura final → **paradox de auto-referencia del sellado**.

R03 y R04 reintento corrigieron esto con hash canónico que ignora marcas de tiempo.

### H-2 — R04 original: el verificador de integridad se selló antes de escribirse

`05_PRUEBAS_R04/RESULTADO_VERIFICACION_INTEGRIDAD_R04.json` declara `34249296…` y su hash real es
`0bbb921c…`. Es el artefacto **que verifica la integridad**, reproduciendo la regresión
`R3-R04-01` que el propio informe declara "corregida".

### H-3 — R04 original: tres cifras para el mismo hecho (integridad)

| Fuente | Cifra declarada |
|---|---|
| `README.md` línea 29 | **203/203** |
| `INFORME_RESULTADOS_R04.md` línea 780 | **238** |
| `MANIFIESTO_INTEGRIDAD_R04.json` → `n_archivos` | **259** |

El diagnóstico de V9 (`LINEA_BASE_R04.md` §1) lo reconoce: «❌ tres generaciones» y concluye que
las cifras de **integridad** «NO se reutilizan».

### H-4 — R03: los tamaños de partición de los artefactos NO coinciden con el informe

| Partición | Informe | `MANIFIESTO_PARTICIONES_R03.json` | `RESULTADOS_METRICAS_R03.json` |
|---|---:|---:|---:|
| TRAIN | 566 | **923** | 566 |
| VALIDATION | **136** | **235** | **139** |
| TEST | **144** | **232** | **146** |
| TEST_CIEGO | **91** | **154** | **92** |
| **Total** | 937 | **1.544** | 943 |

**Los tres artefactos discrepan entre sí.** La diferencia es la exclusión de unidades **no
clasificables** del cálculo binario (601 de 1.544), pero el informe presenta las cifras de
métricas **como si fueran los tamaños de partición**, sin declarar el denominador.

### H-5 — R03: dos valores de cobertura binaria

| Fuente | Cobertura | No clasificables |
|---|---|---|
| `INFORME_FINAL_R03.md` §0.1 y §20 | **0,6023** | **973** |
| `RESULTADOS_CORP_R03.json` | **0,61075…** | **601** |
| `RESULTADOS_METRICAS_R03.json` | **0,61075…** | **601** |

El informe es la fuente discrepante.

### H-6 — R04 reintento: grilla de robustez declarada como NO ejecutada

`SENSIBILIDAD_PERFILES.json` contiene una `grilla` de 9 combinaciones **con `ts_utc` propio**
(se generó), mientras `LIMITACIONES.md` **L10** declara: «La grilla de sensibilidad de perfiles
**no se ejecutó**». Ambos coexisten en el mismo árbol.

### H-7 — Discrepancias de conteo entre rondas

| Hecho | Valor A | Valor B | Fuente |
|---|---|---|---|
| Unidades 2026-1E | **2.123** | 2.124 | `MANIFIESTO_BANCO_R02.json` `nota_unidades` |
| Filas 2026-1S | **31.945** | **31.944** | `MANIFIESTO_FUENTE_2026_1S.json` vs verificación R04 |
| Unidades 2026-1S | **4.275** (R03) | **4.274** (R04) | informes respectivos |
| Sin docente 2026-1E | **1.293** | **1.292** | `FICHA_TECNICA_R02` vs `MANIFIESTO_BANCO_R02` |
| Sin salón 2026-1E | **1.536** | **1.535** | ídem |
| Inscritos nulo 2026-1E | **144** | **143** | ídem |
| Componente mayor exp. C R04 | **1.603** (37,51 %) vigente | 555 (12,99 %) superado | `RESULTADO_PARTICIONES_R04.json` |
| Exp. B intersecciones por asignatura | `asignatura 0/6` (informe) | **6/6, suma 651** (artefacto) | `LINEA_BASE_R04.md` §4 — «Fuente de verdad: el ARTEFACTO» |
| Ruta de la fuente | `RefeConten\…` (manifiestos R01/R02/R03) | **`10_RefeConten\…`** (real en disco) | Manifiestos vs disco |

> **Verificación propia para R05:** medí **31.944** filas en 2026-1S y **2.123** unidades en
> 2026-1E, coincidiendo con **R04** y con el **informe oficial del CRM**, no con R03. La
> discrepancia de R03 (4.275 / 31.945) se atribuye a la inclusión de la fila de pie de impresión.

---

## 4. Ejes NO_DOCUMENTADOS o NO_DISPONIBLES

| Elemento | Ronda | Estado |
|---|---|---|
| `LogLoss` | **R02** | **NO_DISPONIBLE** — no existe el campo en el artefacto de métricas |
| n explícito de partición para métricas | **R03** | **NO_DOCUMENTADO** en el informe (los artefactos sí lo traen) |
| Semilla del bootstrap | **R01, R03, R04 original, R04 reintento** | **NO_DOCUMENTADO** |
| Unidad de remuestreo | **R01, R02** | **NO_DOCUMENTADO** |
| TRAIN/VALIDATION/TEST/TEST_CIEGO | **R01** | **NO_APLICA** — usa benchmark/robustez + LOO/k-fold |
| `simulation_run_id` explícito | **R03, R04, R04 reintento** | **NO_DECLARADO** con ese nombre de campo |
| **Evaluadores humanos reales** | **R01–R04, R04 reintento** | **NO_DISPONIBLE en las cinco** |
| **Validación institucional** | **R01–R04, R04 reintento** | **NO_DISPONIBLE en las cinco** |
| BATCH 9 | R03, R04, R04 reintento | **NO EXISTE** — documentado como impedimento, no simulado |
| Directorios `SPRINT_02` / `SPRINT_03` | **V9** | **NO EXISTEN en V9** — solo en V8 |

---

## 5. Advertencia sobre métricas de R01 — artefactos de diseño

R01 publica **AUC 1,0000**, **Brier 0,000000**, **LogLoss 0,000000** y **ECE 0,000000**. Su
propia documentación lo declara: el banco es **decidible por construcción** (225 firmas → 1
etiqueta) y `p_raw` toma solo **8 valores** con escalones puros. En R01 la **sensibilidad por
decisión es 0** (tp=0, tn=210, fn=230).

**Estas cifras NO son comparables** con las de R02–R04 y **no se usarán como línea base de
mejora**. Se registran como lo que la propia ronda declara: artefactos del diseño.

---

## 6. Lecciones heredadas → controles obligatorios de R05

| ID | Defecto medido | Control que R05 implementa |
|---|---|---|
| `ADV-RT01-02`, `-13` | El ECE calibrado no acreditaba calibración: una **constante trivial** obtenía ECE 2,1 veces menor que el PAV | Publicar el **ECE de la constante trivial** junto a cada ECE, y el **Brier Skill Score** |
| `ADV-RT01-03` | **AUC 0,5000** publicado como «resultado negativo genuino» era **colapso del PAV**; la señal cruda daba 0,364716 | Campo `calibrador_degenerado` + **AUC sobre la señal cruda**; `NO_CALIBRABLE` si degenera |
| `ADV-RT01-04` | La regla del oráculo fallaba en **125 de 4.274** expedientes por comparar un valor **serializado** contra `None` | Prueba **tipada** de coherencia del oráculo sobre el valor nativo |
| `ADV-RT01-06` | Una prueba era literalmente **`return True`**: no podía fallar | **Detección automática por AST** de pruebas vacuamente verdaderas |
| `ADV-RT01-05` | Mutante **tautológico** que se auto-verificaba | Todo mutante debe **fallar** al sabotear la función vigilada |
| `ADV-RT01-08` | «15,89 % de novedades residuales» era **tautología del diseño**; el ciclo 2 era **inalcanzable** | Distinguir **forzado por diseño** de **emergente**; probar alcanzabilidad de estados |
| `ADV-RT01-09` | Se llamó «probabilidad» a una señal de **3 valores discretos** | Declarar `n_valores_distintos`; no usar «probabilidad» sin esa salvedad |
| `ADV-RT01-11` | La escalera PAV **no preserva el AUC** | AUC **siempre** sobre señal cruda; escalera solo para ECE y Brier |
| `ADV-RT01-12` | Grilla de robustez declarada y **nunca ejecutada** | Una grilla declarada se ejecuta y publica su efecto, o no se declara |
| `ADV-RT01-15` | Cifras **sin artefacto de origen localizable** | Toda cifra es localizable con su comando de origen |
| `ADV-RT01-17` | Rutas **hardcodeadas** | Rutas desde variable de entorno + verificación SHA-256 |
| H-1, H-2 | **Auto-referencia del sellado** | Separar generación, verificación y sellado; hash canónico |
| H-3 | **Tres generaciones** de cifras de integridad | Una sola cifra vigente; superadas en bloque `historico` rotulado |
| H-4, H-5 | Tamaños y cobertura contradictorios | Declarar el **denominador** de cada métrica y la cobertura |
| H-6 | Grilla declarada como no ejecutada | Idem `ADV-RT01-12` |

---

## 7. Implicaciones directas para R05

1. **La línea base comparable es R04/R04-reintento**, no R01 (artefactos de diseño) ni R02
   (banco ambiguo deliberado con particiones traslapadas: `test_ciego ⊂ test`).
2. **R03 tiene la única integridad perfecta (90/90)** y una **lectura honesta** que R05 debe
   imitar: declaró que su ECE **empeoraba** en TEST (0,0648 → 0,0883) en lugar de ocultarlo.
3. **La unidad `(Id. Asignatura, Grupo)` es la continuidad correcta:** 4.274 en 2026-1S, cifra
   verificada por R04 y por mi propia medición.
4. **El único repositorio con artefactos completos y verificados es V9** (R04 reintento, 135/135).
   R01–R04 están en V8 y se leen en modo lectura.
5. **Ninguna ronda anterior tuvo evaluadores humanos ni validación institucional.** R05 no puede
   fabricarlos: declarará `EVALUACION_HUMANA_NO_DISPONIBLE` y no emitirá
   `INSTITUCIONALIZADO_VERIFICADO`.

---

**Fin de la matriz.** Las cifras de integridad de R04 original **no se reutilizan** (tres
generaciones). Las de R03 y R04 reintento **sí** (verificadas al 100 %). Las de R01 y R02 se
declaran con sus hashes fallidos.
