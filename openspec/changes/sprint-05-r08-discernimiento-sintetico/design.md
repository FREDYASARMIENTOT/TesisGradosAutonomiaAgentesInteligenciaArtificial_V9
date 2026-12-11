# Design — sprint-05-r08-discernimiento-sintetico

**Change:** `sprint-05-r08-discernimiento-sintetico`
**Mundo experimental:** `R08_SYNTHETIC_OFFERING_WORLD`
**Idioma:** es-CO · Encabezados estructurales y palabras clave SHALL/MUST en inglés

---

## 1. Contexto y restricciones

### 1.1 Punto de partida verificado

La auditoría previa (`AUDITORIA_PREVIA_R07_PARA_R08.md`) establece el estado real de R07.
Los dos hechos que gobiernan este diseño:

1. El AUC de 1,0 de R07 proviene de una referencia determinista construida sobre las mismas
   evidencias que el discriminador consume, y es 97,94 % reproducible por una sola regla.
2. Dos de los cinco jueces de R07 (`J4`, `J5`) tienen `valores_distintos = 1`, desviación 0,0 y
   correlación mutua 1,0: no son dos jueces, son la misma constante.

### 1.2 Restricciones

- **R-01** R07 no está versionado en Git. Ninguna operación destructiva es admisible.
- **R-02** Los datos institucionales son de solo lectura.
- **R-03** El TEST se consume una sola vez por versión experimental.
- **R-04** Ninguna evidencia POSTERIOR puede ser predictora.
- **R-05** El objetivo del 75 % se evalúa solo en el escenario A.
- **R-06** Los resultados se denominan `RESULTADOS_EXPERIMENTALES_SINTETICOS_R08`.

### 1.3 Decisión estructural: por qué un mundo sintético resuelve lo que R07 no podía

R07 no falló por un error de implementación. Falló porque su diseño pregunta algo que los datos
institucionales no pueden responder: *¿discrimina bien el algoritmo?* Para responderlo hacen
falta tres cosas que una fotografía de la oferta no contiene: una verdad conocida, un proceso
generador declarado y variación controlada entre los componentes.

Un mundo sintético no relaja el estándar: lo hace **verificable**. Permite construir la
referencia antes de construir los jueces, y demostrar por prueba que ninguno la toca.

**Advertencia que gobierna todo el diseño:** si en el mundo sintético la etiqueta se generara a
partir de las evidencias que los jueces leen, se reproduciría H-01 con apariencia de éxito. Por
eso la etiqueta nace de **estados latentes** que ningún juez observa directamente.

---

## 2. Decisiones de diseño

### D1 · El mundo sintético tiene estados latentes, no etiquetas directas

**Decisión.** Cada unidad posee estados latentes no observables (`calidad_academica_latente`,
`coherencia_normativa_latente`, `viabilidad_operativa_latente`) que se generan primero. Los
registros de origen se **derivan** de esos estados con ruido declarado. La etiqueta
`Y_REF_SYNTHETIC_R08` se calcula desde los estados latentes y las reglas de verdad del
escenario, **no** desde los registros.

**Razón.** Es lo que rompe la circularidad. Los jueces ven registros ruidosos; la referencia ve
el estado verdadero. La diferencia entre ambos **es** el error que se quiere medir.

**Alternativa descartada.** Generar registros y luego definir la etiqueta como una función de
esos registros. Produciría AUC alto por construcción — exactamente el defecto de R07.

**Consecuencia.** La referencia puede tener incertidumbre propia. Cuando el estado latente cae
en una zona ambigua, la etiqueta es `INDETERMINADO` y sale de las métricas binarias sin
convertirse en negativa.

### D2 · Tres escenarios como tres intensidades del mismo generador

**Decisión.** Un solo generador parametrizado por `nivel_dificultad`:

| Escenario | Ruido | Evidencia ausente | Contradicciones | Error de jueces |
|---|---|---|---|---|
| A · Ideal | bajo | baja | escasas | bajo |
| B · Realista | medio | media | presentes | medio |
| C · Adversarial | alto | alta | reglas incompatibles | alto |

**Razón.** Un generador único garantiza que las diferencias entre escenarios se deban a la
dificultad y no a un cambio de implementación.

**Alternativa descartada.** Tres generadores independientes. Introduciría diferencias no
controladas entre escenarios.

### D3 · La unidad analítica se construye, no se hereda

**Decisión.** El mundo produce **registros de origen** de diez tipos. El módulo
`R08_UNIT_AGGREGATOR` los consolida en `u_i = (periodo, id_asignatura_sintetico, grupo_sintetico)`.

**Razón.** En R07 la unidad llegaba ya agregada desde la fuente: el agrupamiento era invisible y
no verificable. Construirla desde registros permite **mostrar** cómo N registros se convierten
en una unidad y conservar la trazabilidad de cada atributo.

**Consecuencia.** Se conservan `n_registros_origen`, `n_fuentes`, `n_contradicciones`,
`n_campos_ausentes` y `hash_unidad_consolidada`. Los duplicados exactos y semánticos se
**detectan y cuentan**, no se eliminan silenciosamente.

### D4 · Los docentes sintéticos existen para poder agrupar

**Decisión.** Se crean `DOC_SIM_0001…DOC_SIM_N` con áreas, elegibilidad, disponibilidad y carga.
Las relaciones unidad–docente viven en **tabla aparte**.

**Razón.** R07 identificó que `n_docentes_distintos` era un conteo, no una identidad, y por eso
el bootstrap por docente era imposible. R08 crea la identidad de forma explícita y artificial,
lo que permite **demostrar** el bootstrap agrupado y medir dependencia entre unidades.

**Declaración obligatoria.** La identidad existe **exclusivamente** porque fue generada. No
corresponde a ninguna persona. No se infiere ni se revela identidad real alguna.

### D5 · La referencia se calcula antes que los jueces y se congela

**Decisión.** Orden de construcción: mundo → referencia → congelar referencia (hash) → jueces →
ensemble → calibración. La firma del oráculo no admite parámetros de probabilidad, predicción ni
decisión.

**Razón.** Congelar antes impide el ajuste retroactivo y permite demostrar la independencia por
prueba: se fuerzan los jueces a constantes y la referencia debe permanecer idéntica.

### D6 · Cinco jueces con especialidad disjunta y sensibilidad declarada

**Decisión.**

| Juez | Especialidad | Evidencias que lee | No lee |
|---|---|---|---|
| J1 | Identificación del contenido | catálogo, créditos, tipo | uso operativo |
| J2 | Procedencia de la evidencia | fuentes, fechas, versiones | capacidad |
| J3 | Relaciones y coherencia | requisitos, grupos, planes | uso operativo |
| J4 | Condiciones normativas previas | reglas, capacidad, franjas | hechos posteriores |
| J5 | Temporalidad, contradicción, HITL | fechas, conflictos, gobernanza | uso operativo |

**Razón.** En R07 la variación no se construyó: se esperó a que emergiera de una fuente que no
la contenía, y dos jueces colapsaron. R08 la **construye por diseño** y la verifica por prueba
(`valores_distintos > 1`, contribución marginal > 0).

**Prohibición.** El uso operativo posterior no es criterio de calidad normativa o semántica en
ningún juez.

### D7 · El ensemble se estima solo con datos de desarrollo

**Decisión.** Pesos por combinación convexa `Σ(w_j·p_j)` con `w_j ≥ 0`, `Σw_j = 1`. Métodos
comparados: uniforme (baseline), regresión logística regularizada, stacking, optimización
restringida y ponderación por rendimiento out-of-fold. Selección **solo** en TRAIN y VALIDATION.

**Razón.** Evita que el TEST participe en el diseño. Cada método se evalúa con ablación
dejando fuera un juez a la vez.

### D8 · PAV calibra; no se presenta como mejora de discriminación

**Decisión.** PAV se ajusta sobre probabilidades **out-of-fold de TRAIN**, se congela, y se
aplica una sola vez al TEST. Se publican bloques, cortes, frecuencias observadas, monotonía y
hash.

**Razón.** La escalera isotónica no preserva el AUC. Publicar "mejora de AUC por PAV" sería un
error conceptual. Las métricas de discriminación se reportan sobre la señal cruda; las de
calibración, sobre la calibrada y la cruda, por separado.

### D9 · CORP es un procedimiento, no un nombre de gráfica

**Decisión.** CORP se implementa con método, versión, partición, supuestos y limitaciones
declaradas, y se publica con su **línea base de la constante trivial** (predictor que usa la
prevalencia de TRAIN) junto a cada medida.

**Razón.** La auditoría de R07 encontró que CORP no tenía artefacto propio. Un gráfico de
confiabilidad renombrado no es CORP.

### D10 · Bootstrap agrupado con el vector de réplicas conservado

**Decisión.** Remuestreo de **grupos completos** por `id_asignatura_sintetico`, con sensibilidad
por `docente_sintetico_id`. 1.000 réplicas, semilla documentada, IC95 percentil. Se conserva el
**vector completo**, no solo los límites.

**Razón.** R07 publicó solos los límites y su bootstrap fue por filas. Sin el vector no se pueden
generar histogramas ni auditar la distribución.

### D11 · Los diez pasos son un pipeline, no diez módulos

**Decisión.** Una ejecución recorre los diez pasos y produce una fila de trayectoria por unidad y
etapa alcanzada, con `motivo_no_avance`.

**Razón.** R07 ya integraba los pasos; R08 lo conserva y **publica la etapa real** de cada
unidad. Una unidad que se detiene por evidencia insuficiente conserva su etapa y su razón.

### D12 · Separación estricta de las cuatro entidades

**Decisión.** Se mantienen distintas y nunca se presentan como una sola fuente de verdad:

1. Decisión humana **simulada**.
2. Decisión de los cinco **jueces**.
3. Decisión del **algoritmo** combinado.
4. **Referencia** sintética independiente.

**Razón.** Es la confusión que la skill prohíbe de forma expresa. El flujo humano simulado no
valida el algoritmo: se compara con él.

### D13 · Ética: simulación declarada, no consentimiento real

**Decisión.** `PROTOCOLO_ETICO_SIMULADO_R08.md` y `CONSENTIMIENTOS_SIMULADOS_R08.json` declaran
`SIMULACION_NO_OPERATIVA`, `NO_VALIDO_PARA_PARTICIPANTES_REALES`,
`NO_EQUIVALE_A_AUTORIZACION_ETICA_INSTITUCIONAL` y `NO_EQUIVALE_A_CONSENTIMIENTO_INFORMADO_REAL`.

**Razón.** La ausencia de consentimiento humano real no bloquea un experimento íntegramente
sintético, pero **tampoco** puede presentarse como si lo hubiera.

### D14 · Guarda temporal automatizada en el pipeline

**Decisión.** Antes de que cualquier característica entre al modelo, se verifica que
`tipo != POSTERIOR`. La guarda está integrada y su veredicto se publica.

**Razón.** El hallazgo A-01 de R07 demostró que una garantía codificada pero no integrada pasa
por vacuidad.

---

## 3. Arquitectura de módulos

```
engines/r08/
  __init__.py
  contratos.py          Contratos R08: evidencia, unidad, juicio, trayectoria
  mundo_sintetico.py    R08_SYNTHETIC_OFFERING_WORLD: 10 tipos de registro de origen
  agregador.py          R08_UNIT_AGGREGATOR: consolidación y trazabilidad
  docentes.py           Perfiles DOC_SIM_* y relaciones unidad-docente
  oraculo.py            Y_REF_SYNTHETIC_R08 desde estados latentes
  roles_humanos.py      4 roles simulados con competencia acotada
  jueces.py             R08_JUDGE_ENSEMBLE: 5 jueces especializados
  ensemble.py           Pesos, combinación convexa, ablación
  pav.py                Regresión isotónica paso a paso
  corp.py               Evaluación CORP con línea base constante
  metricas.py           Discriminación y calibración
  bootstrap_r08.py      Bootstrap agrupado con vector de réplicas
  particiones.py        TRAIN/VALIDATION/TEST por grupos + acta del ciego
  pipeline.py           Los diez pasos integrados
  gobernanza.py         Capa HITL y estados de incertidumbre
```

**Regla de no regresión.** Ningún módulo de `engines/r07/` se modifica. R08 es aditivo.

---

## 4. Flujo de ejecución

```
1. Generar mundo sintético (3 escenarios × 2 periodos × 2 niveles)
2. Agregar registros → unidades analíticas
3. Calcular estados latentes → CONGELAR REFERENCIA (hash)
4. Ejecutar 4 roles humanos simulados
5. Ejecutar 5 jueces
6. Particionar por grupos (TRAIN 60 / VALIDATION 20 / TEST 20)
7. Estimar pesos del ensemble (solo desarrollo)
8. Ajustar PAV (solo TRAIN, out-of-fold)
9. Congelar modelo → consumir TEST UNA VEZ
10. CORP + métricas + bootstrap agrupado
11. Reconciliar informe ↔ JSON
12. Auditar y conservar evidencia
```

---

## 5. Riesgos y mitigaciones

| Riesgo | Severidad | Mitigación | Verificación |
|---|---|---|---|
| Reproducir la circularidad de R07 | CRÍTICO | Etiqueta desde estados latentes | Prueba: forzar jueces/ensemble a constante no altera la referencia |
| Referencia degenerada a una clase | ALTO | Verificar ambas clases antes de evaluar | Detener y declarar si falta una clase |
| Jueces que colapsan a constante | ALTO | Variación por diseño + umbrales separados | `valores_distintos > 1` en los cinco |
| Simulación presentada como validación humana | CRÍTICO | Rótulo `SIMULADO` obligatorio | Prueba de que ningún artefacto afirma validación real |
| El 75 % presentado como rendimiento institucional | CRÍTICO | Denominación obligatoria | Prueba sobre nombres de artefactos y textos |
| Uso del TEST en decisiones de diseño | CRÍTICO | Acta del ciego con `RuntimeError` | Prueba de segundo consumo fallido |
| Fuga temporal | ALTO | Guarda integrada en el pipeline | Veredicto publicado por ejecución |
| Pérdida de R07 por operación Git | CRÍTICO | Solo rutas nuevas; sin `clean`/`reset` | `git status` estable al cierre |

---

## 6. Trazabilidad criterio → módulo

| Criterio | Módulo | Artefacto |
|---|---|---|
| CA-01, CA-02, CA-03 | `mundo_sintetico`, `agregador`, `docentes` | Parquet + manifiesto |
| CA-04, CA-11 | `pipeline` | Trayectoria 10 pasos |
| CA-05, CA-06, CA-07 | `jueces`, `ensemble` | Probabilidades + pesos |
| CA-08 | `oraculo` | Referencia + pruebas de independencia |
| CA-09 | `particiones` | Acta del ciego |
| CA-10 | `pav` | Bloques y calibrador |
| CA-12 | `bootstrap_r08` | Vector de réplicas |
| CA-13 | `metricas`, `corp` | Tablas de métricas |
| CA-14, CA-15, CA-16, CA-17 | exportadores | Excel, JSON, figuras, manifiestos |
| CA-22 | `pipeline` + informe | Veredicto del objetivo |

---

## 7. Preguntas abiertas declaradas

1. **¿4.000 unidades son suficientes para el IC95 del objetivo?** El cálculo se hará en la
   ejecución. Si el intervalo inferior no supera 0,75 se declarará, sin ampliar la muestra
   después de ver el TEST.
2. **¿El escenario A es demasiado fácil para ser informativo?** Se publicarán A, B y C completos
   para que el lector juzgue. La facilidad de A es una condición declarada, no un logro.
3. **¿Cinco jueces aportan más que tres?** La ablación lo responderá con datos. Si algún juez no
   aporta señal, se informará como hallazgo en lugar de forzar su peso.
