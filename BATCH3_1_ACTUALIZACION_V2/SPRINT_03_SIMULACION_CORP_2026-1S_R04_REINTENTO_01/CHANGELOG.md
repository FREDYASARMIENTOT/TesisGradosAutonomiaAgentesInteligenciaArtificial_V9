# CHANGELOG — R04 REINTENTO 01

Todas las fechas en UTC. Ronda: `SPRINT_03_SIMULACION_CORP_2026-1S_R04_REINTENTO_01`.

---

## [1.0.0] — 2026-12-08 — Construcción inicial

### Añadido
- Estructura completa del reintento en V9.
- Bóveda DPAPI con claves independientes por dominio (11 dominios).
- Ingesta de 2026-1S con verificación de SHA-256 y **tres universos de filas**
  declarados.
- Seudonimización HMAC-SHA256 con **control de ausencia** que aborta si la ausencia
  de docente recibe un token de identidad.
- 15 escenarios sintéticos declarados con pesos y reglas versionadas.
- **Modelo de dos niveles:** unidad de oferta + expediente de gestión con versiones.
- Cuatro actores simulados con rúbricas independientes y sensibilidades invertidas.
- Máquina de 12 estados del ciclo de oferta.
- Ejecución completa del ciclo: evaluación independiente, devolución, ajuste,
  revalidación, cierre, enmienda post-cierre, publicación.
- Motor CORP con dos eventos separados, por rol y por flujo.
- PAV con agrupamiento por valores únicos y rangos disjuntos.
- Bootstrap agrupado por unidad.
- Contraste de permutación con **valor-p empírico** y vector nulo crudo publicado.
- 31 pruebas de aceptación y 6 mutantes.
- 7 figuras con trazabilidad declarada y hash.

### Corregido (defectos propios detectados durante la construcción)
- **RT01-01** — El PAV degeneraba con señales discretas: los bins por cuantiles
  compartían valor, los rangos `[p_min, p_max]` se solapaban y el ECE no cambiaba tras
  calibrar. *Corrección:* agrupar por valor único, fronteras por punto medio.
- **RT01-02** — El PAV se ajustaba dentro del bucle de particiones y descartaba el
  resultado de TRAIN, de modo que TEST nunca se calibraba. *Corrección:* ajustar una
  vez en TRAIN y aplicar sin reajuste.
- **RT01-03** — `P12` usaba un criterio mal especificado: contaba como "sobrescritura"
  que la versión derivada del ciclo N fuera el origen del ciclo N+1, que es la cadena
  correcta. *Corrección:* exigir `derivada != origen` y unicidad de versión derivada.
- **RT01-04** — La ruta de la fuente dejó de resolverse al renombrarse la carpeta
  `RefeConten` → `10_RefeConten`. *Corrección:* resolución por candidatos con
  verificación de SHA-256 antes de usar.

---

## [1.1.0] — 2026-12-08 — Correcciones tras la PRIMERA auditoría adversarial

**Veredicto recibido:** `BLOQUEA` — 17 hallazgos, 4 CRÍTICOS.

### Corregido (los 4 críticos)

- **ADV-RT01-01** — `sensibilidad_por_dimension` era **código muerto**: se declaraba en
  las rúbricas pero no participaba en ningún cálculo, mientras el informe apoyaba en
  ella la validez de la divergencia. *Corrección:* `_sensible()` y
  `_aplicar_sensibilidad()` la usan; los evaluadores reciben la dimensión del
  escenario. Añadida la prueba `M6`, que verifica la **inversión** entre roles.

- **ADV-RT01-02** — El ECE calibrado del Evento 2 era **peor que una constante
  trivial**: el PAV colapsaba a un bloque. *Corrección:* `evaluar_calibracion()`
  compara contra la señal sin calibrar y exige conservar el AUC; si colapsa o pierde
  discriminación, marca `NO_UTILIZABLE`.

- **ADV-RT01-03** — El AUC 0,5000 del Evento 2 era **artefacto** por empate total, no
  falta de discriminación (la señal cruda daba 0,365). *Corrección:* el AUC se reporta
  sobre la señal de referencia; retirada la afirmación `"es_resultado_negativo_genuino"`.

- **ADV-RT01-04** — El oráculo se contradecía en **125 expedientes E12**: `None`
  serializado como `"SIN_DATO"` no estaba en la tupla de la regla. *Corrección:* regla
  reescrita como función `es_residual()`: la ausencia de dato **no se presume**
  corrección.

### Corregido (otros hallazgos)
- **ADV-RT01-05** — `M2` era tautológico. *Corrección:* reescrito para ejercer el motor.
- **ADV-RT01-06** — `P21` era `return True` literal. *Corrección:* ejerce la ruta con un
  caso bueno y uno malo.
- **ADV-RT01-07** — `M5` no verificaba la sensibilidad. *Corrección:* añadido `M6`.
- **ADV-RT01-08** — Escalamiento determinista; ciclos 2 y 3 inalcanzables.
  *Corrección:* el coordinador aplica su probabilidad de corrección exitosa declarada.
- **ADV-RT01-10** — El contraste H0 usaba la señal **sin calibrar**. *Corrección:* usa
  la señal de referencia.
- **ADV-RT01-15** — Cuatro flujos sin artefacto propio. *Corrección:* se genera.

### Añadido
- `09_AUDITORIA_ADVERSARIAL/CORRECCIONES_RT01.md` con la verificación previa de cada
  hallazgo antes de corregirlo.

### Efecto de las correcciones sobre los resultados
Las correcciones **no son cosméticas**: cambian los números, que es lo que debe ocurrir
cuando se corrigen causas.

| Métrica | Antes | Después |
|---|---:|---:|
| Novedades residuales | 263 | 388 |
| Escalamientos | 679 | 1.136 |
| AUC TEST (evento 1) | 0,5914 | 0,9289 |
| AUC TEST (evento 2) | 0,5000 (artefacto) | ≈0,516 (real) |

---

## [1.2.0] — 2026-12-08 — Correcciones de coherencia del propio simulador

Detectadas al verificar la **coherencia del escalamiento** con la regla del oráculo.

### Corregido

- **RT01-05 (GRAVE)** — El sesgo de sensibilidad se aplicaba **incluso a expedientes
  sin ninguna novedad**. Una oferta perfecta (score 1,0, cero hallazgos) recibía
  `p_dev = 0,475`, que **supera el umbral de Secretaría Académica (0,45)**, de modo que
  el sistema **devolvía ofertas impecables**. Consecuencia: 367 expedientes de
  `E01_SIN_NOVEDAD` escalaban y la mayoría de los corregibles nunca se resolvía.
  *Corrección:* la sensibilidad **modula la gravedad de una novedad existente**; sin
  novedades, `p_dev = 0`.

- **RT01-06** — La rúbrica de Registro y Control trataba la **ausencia** de capacidad
  como fallo **bloqueante** (d3 = 0). Con los escenarios E03 y E04 eso llevaba a
  rechazar sistemáticamente y a un kappa negativo. *Corrección:* la ausencia es
  **corregible** (el coordinador puede declararla) y pasa a ser observación; el
  **exceso** sigue siendo operativo.

### Documentado
- `06_ESTADISTICA/comparacion_flujos/DIAGNOSTICO_ESCALAMIENTO_RT01.json` demuestra con
  evidencia que **348 de los 367** expedientes de `E01` que escalan **no tienen docente
  asignado**: el escalamiento se explica por **ausencias reales de la fuente**, no por
  un defecto del ciclo.

### Rendimiento
- **Bootstrap optimizado:** de >20 minutos a **2,4 segundos** (≈100×), precargando los
  índices de conglomerado y calculando el AUC con rangos vectorizados. Resultado
  idéntico.

---

## Estado actual

| Elemento | Valor |
|---|---|
| Pruebas | **31/31 PASA** |
| Mutantes detectados por aserción | **6/6** |
| Integridad | ver `08_REGISTROS/MANIFIESTOS/` |
| Veredicto de la última auditoría | ver `09_AUDITORIA_ADVERSARIAL/` |

---

## Reglas de versionado de esta ronda

1. **Ningún cambio silencioso.** Toda corrección se documenta aquí con su causa raíz.
2. **Ninguna corrección de un resultado estadístico desfavorable** cambiando
   retrospectivamente la hipótesis, los datos o el criterio.
3. **Los defectos propios se conservan en el registro** aunque ya estén corregidos.
4. **El conteo de mutantes se publica como resulte**, no se ajusta para que cuadre.
