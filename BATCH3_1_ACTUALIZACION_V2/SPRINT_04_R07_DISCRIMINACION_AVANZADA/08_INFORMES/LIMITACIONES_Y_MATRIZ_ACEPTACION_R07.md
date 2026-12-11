# Limitaciones y criterios de aceptación — R07

**Sprint:** `SPRINT_04_R07_DISCRIMINACION_AVANZADA`
**Estado final:** `R07_EJECUTADO_CON_DISCRIMINACION_PARCIAL`
**Idioma:** español de Colombia (es-CO)

---

## Parte I — Limitaciones

### L-01 · No hay validación humana real

`EVALUACION_HUMANA_NO_DISPONIBLE`. No existen evaluadores humanos independientes, ni
matrices de confusión humanas, ni métricas de acuerdo entre evaluadores (kappa).

**Consecuencia:** ninguna conclusión de R07 puede presentarse como validada por humanos.

### L-02 · No hay validación institucional real

La referencia es una **rúbrica determinista** construida para el experimento. No es una
decisión institucional observada ni un juicio de funcionarios.

### L-03 · El AUC del escenario institucional es tautológico

Medido sobre el **universo completo (4.274 unidades)**: la regla `docentes>0` reproduce
la referencia con acuerdo **0,9794** (88 desacuerdos, todos del tipo referencia=0,
regla=1). El AUC de 1,000 mide reconstruir una regla determinista construida sobre las
mismas evidencias que el modelo recibe.

**Consecuencia:** prohibido presentarlo como validación. Declarado en todos los informes.

> **Nota de precisión.** Un corte parcial de 400 unidades dio 0,9925. Se publica la cifra
> del universo: un corte por identificador ordenado no es una muestra aleatoria.

### L-04 · La señal de los jueces no es estable entre periodos

| Juez | 2026-1S | 2026-1E |
|---|---:|---:|
| J1 Estructura académica | +0,493 | **−0,543** |
| J3 Coherencia interna | +0,305 | **−0,692** |

La correlación **invierte el signo**. Limita cualquier afirmación de generalidad. No se
selecciona el periodo favorable.

### L-05 · Dos de cinco jueces no aportan información

J4 y J5 tienen `valores_distintos = 1` y correlacionan **1,00** entre sí. Son constantes
en la muestra. Se declaran; no se eliminan silenciosamente.

### L-06 · El bootstrap es por filas, no agrupado

Los intervalos calculados suponen independencia entre unidades. El motor lo ejecutó **sin
el parámetro `grupos`** (`app/services/r07_ejecutor.py`), cayendo en la rama de remuestreo
por filas. Si existieran grupos relacionados, serían **optimistas**.

**Recalculado agrupado por `id_asignatura`:** 73 grupos (2026-1S) y 80 (2026-1E). El
intervalo cambia muy poco: en 2026-1S está **saturado** en 1,0 por el AUC = 1,0, no por
precisión real. **Se conserva el resultado por filas.**

**Agrupación por docente: NO VERIFICABLE.** La fuente informa `n_docentes_distintos` —un
conteo— y nunca la identidad del docente. **No se fabricó** la estructura de agrupación.

**Contradicción interna del JSON declarada:** `metodo_remuestreo="filas"` frente a
`unidad_remuestreo="unidad analitica (no fila)"`. Gana la primera, que es la etiqueta que
el motor estadístico escribe según lo que realmente ejecutó.

### L-07 · La auditoría es independiente de método, no de modelo

El auditor comparte modelo subyacente con el constructor. Un sesgo común puede pasar
desapercibido en ambos roles. **No sustituye revisión humana por pares.**

### L-08 · El umbral de apertura es un supuesto

El corpus humano documenta **cuatro valores incompatibles**: más de 10 estudiantes (QM),
85 % del cupo histórico (ECI), 40 % para cancelación (ECI), y 16/20/24/25 observados en
el consolidado 2025-2.

No se promedian, no se elige uno como vigente y no se inventa jerarquía. El escenario
adoptado es un **supuesto declarado**.

### L-09 · Las entrevistas no son evaluación humana

Son reconstrucción cualitativa del proceso (estatus `[R]`). **No hay autorización de
comité de ética** para convertirlas en datos experimentales ni para usar datos personales
de los entrevistados. No alimentan `Y_REAL`.

### L-10 · Precisión de la estimación

N = 100 con ancho IC95 del AUC ≈ **0,23**. La estimación es imprecisa aunque calculable.
No se publican intervalos que sugieran precisión inexistente.

### L-11 · Identidad de las unidades con ambigüedad declarada

100 unidades declaran ambigüedad de identidad: la fuente no informa plan, marca de
compartida ni marca de combinada. **No se infiere ninguno de ellos.** Se detectaron 9
llaves contextuales compartidas; se conservan y se declara la ambigüedad.

### L-12 · Datos no disponibles en la fuente

| Dato | Estado |
|---|---|
| Aula / espacio | La fuente no la puebla en ningún registro → `AUSENTE`, no incumplimiento |
| Nivel académico | La fuente no lo informa → `INDETERMINADO`, no se infiere |
| Directorio docente | No está en el workspace → no se puede verificar la vinculación de los 82 profesores |
| Entrevista a Hábitat | No realizada → el rol que asigna salones no está documentado |

### L-13 · Limitaciones de entorno de ejecución

El sandbox de shell deniega la escritura directa de procesos en la carpeta del sprint.
Los artefactos se generaron por el canal del agente. Afecta a 4 pruebas y 67 errores
`PermissionError` de pytest, **idénticos antes y después** de los cambios.

### L-14 · Entregables incompletos

`10_PRESENTACION` (PPTX) y las figuras PNG de `06_GRAFICAS` no se generaron. Los datos
que alimentan las gráficas están publicados en `datos_graficas.json`.

---

## Parte II — Criterios de aceptación

| # | Criterio | Estado | Evidencia |
|---|---|---|---|
| 1 | Integridad del repositorio y R01–R06 verificada | **CUMPLE** | SHA-256 idénticos; `git status` sin cambios históricos |
| 2 | Referencia independiente demostrada | **CUMPLE** | Firma + contrafactual + guarda estructural; 0 coincidencia determinista con autoridad (0,42/0,62) |
| 3 | Escenarios A y B separados | **CUMPLE** | `verificar_separacion_escenarios` → `PASA` |
| 4 | La referencia no usa predicciones ni salidas | **CUMPLE** | Firma rechaza 11 nombres prohibidos; `TypeError` en todos |
| 5 | Las características respetan la temporalidad | **CUMPLE** | Guarda estructural sobre 100 unidades → `PASA`, 0 fallos |
| 6 | Sin datos personales en los datasets | **CUMPLE** | Solo identificadores de unidad, sin nombres ni correos |
| 7 | Parámetros no ajustados con TEST ni con el ciego | **CUMPLE** | Selección en desarrollo; acta del ciego consumida una vez |
| 8 | Viabilidad estadística justificada | **CUMPLE** | 58/42 y 38/62; ancho IC95 ≈ 0,23 declarado |
| 9 | Resultados reproducibles desde manifiestos | **CUMPLE** | Manifiesto con git SHA, hashes, semilla, comando y dependencias |
| 10 | Métricas recalculables desde artefactos guardados | **CUMPLE** | JSON completos por periodo |
| 11 | Limitaciones y resultados desfavorables documentados | **CUMPLE** | Este documento + informe científico |
| 12 | Auditoría adversarial cerrada o pendientes expuestos | **CUMPLE** | 3 hallazgos resueltos; L-07 declarada como no resoluble por el agente |
| 13 | Motor autorrecursivo conserva versiones y pruebas | **CUMPLE** | 34→44 lecciones; 4 no concluyentes; guardas intactas |
| 14 | Informes coinciden con los resultados calculados | **CUMPLE** | Cifras trazadas a los JSON |

### Criterios específicos del prompt maestro

| Criterio | Estado |
|---|---|
| AUC ≥ 0,90 en benchmark con ruido bajo | **CUMPLE** (0,998) |
| No fuga por permutación (≥ 100) | **CUMPLE** (AUC 0,496857 con 100 permutaciones) |
| Ciego evaluado una sola vez | **CUMPLE** (huella publicada) |
| Referencia no modificada entre iteraciones | **CUMPLE** (hash idéntico entre periodos) |
| Ninguna declaración prohibida emitida | **CUMPLE** |
| Uso operativo excluido del juicio | **CUMPLE** (C3 = 0,0) |
| Pesos no ajustados para coincidir con la ocupación | **CUMPLE** |

### Criterios que NO se cumplen y se declaran

| Criterio | Estado | Motivo |
|---|---|---|
| AUC institucional presentable como validación | **NO APLICA** | Prohibido: es tautológico (L-03) |
| Validación humana real | **NO CUMPLE** | `EVALUACION_HUMANA_NO_DISPONIBLE` (L-01) |
| Validación institucional real | **NO CUMPLE** | No existe referencia institucional observada (L-02) |
| PPTX de presentación | **NO CUMPLE** | No generado en esta ejecución (L-14) |
| Figuras PNG | **NO CUMPLE** | Datos publicados; figuras no renderizadas (L-14) |

---

## Parte III — Condiciones de parada evaluadas

| Condición | ¿Ocurrió? | Acción |
|---|---|---|
| Se altera el hash de una fuente original | **No** | — |
| La referencia depende de predicciones evaluadas | **No** | Verificado por firma y contraejemplo |
| Existe fuga no corregida | **Sí, detectada y corregida** | A-01 y D-01 resueltos y verificados |
| Se consume el ciego durante el ajuste | **No** | Acta consumida una sola vez, tras congelar el modelo |
| La referencia cambia entre iteraciones | **No** | Hash idéntico `509e869e…9130` |
| Las clases no permiten estimación defendible | **Sí, en la 1.ª ejecución** | Corregido por regla; ahora 58/42 y 38/62 |
| Uso no autorizado de datos personales | **No** | Solo identificadores de unidad |
| Refutación crítica sin resolver | **No** | Los 3 hallazgos resueltos |
| No se reproduce una cifra publicada | **No** | Reproducibilidad verificada por hash canónico |
| Artefactos contradicen los JSON | **No** | Informes trazados a los JSON |
| Se presenta una rúbrica como validación humana | **No** | Declarado tautológico en todos los informes |

**No se activó ninguna condición de parada definitiva.** Las dos que se activaron
temporalmente (fuga y clases degeneradas) se corrigieron y se verificó la corrección.
