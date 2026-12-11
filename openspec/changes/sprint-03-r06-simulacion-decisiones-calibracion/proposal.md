# Proposal — sprint-03-r06-simulacion-decisiones-calibracion

**Repositorio:** `TesisGradosAutonomiaAgentesInteligenciaArtificial_V9`
**Sprint:** `SPRINT_03_R06_SIMULACION_DECISIONES_Y_CALIBRACION`
**Ronda nueva:** `R06` (con ronda de ajuste `R06A`)
**Periodos del caso:** `2026-1S` (pregrado) y `2026-1E` (posgrado)
**Estado:** propuesto

---

## Why

R05 construyó el algoritmo de discernimiento institucional como capacidad de primera
clase y lo ejecutó sobre las 4.274 unidades de 2026-1S y las 2.123 de 2026-1E. Dejó,
sin embargo, una limitación que su propio informe declara: **no existe una referencia
independiente contra la cual evaluar las probabilidades del algoritmo**.

Estado heredado verificado:

| Elemento | R05 | Consecuencia |
|---|---|---|
| `Y_REFERENCIA` | `Y_REFERENCIA_SINTETICA` | No hay patrón contra el que medir Brier/ECE |
| Evaluadores humanos | `EVALUACION_HUMANA_NO_DISPONIBLE` | Prohibido simular personas reales |
| Particiones TRAIN/VALIDATION/TEST | definidas en contrato, **no ejecutadas sobre la oferta** | PAV sin datos de ajuste |
| ECE | calculado sobre señal de suficiencia | sin línea base constante publicada junto a la oferta |
| Fases 15–24 (calibración, CORP, HITL, dictamen) | `NO_APLICA` / `NO_DISPONIBLE` | la cadena probabilística no se cierra |

Sin referencia no puede calcularse calibración. Sin calibración no puede cerrarse la
cadena `p_raw → p_modelo → p_calibrada → p_decision`. Sin cerrarla, el algoritmo no es
**evaluable**, y una capacidad no evaluable no es una capacidad científica.

La salida honesta **no** es declarar evaluadores humanos que no existen. Es construir
una **referencia de decisiones humanas simuladas**, explícitamente rotulada como
simulación, derivada de las **huellas observables** de la operación institucional, y
evaluar el algoritmo contra ella declarando en cada artefacto que la referencia **no es**
validación humana ni institucional real.

## What Changes

### 1. Simulador de decisiones humanas (capacidad nueva)

`R06_SIMULADOR_DECISIONES_HUMANAS`: reconstruye la trayectoria
`Coordinador → Secretaría Académica → Registro y Control → Autoridad competente` sobre
cada unidad `(Periodo, Id. Asignatura, Grupo)`.

- Cuatro roles decisores con responsabilidad, evidencias consultables, reglas aplicables,
  decisiones posibles, condiciones de devolución/escalamiento, probabilidad, justificación
  e incertidumbre **declaradas por separado**.
- Un quinto elemento **no decisor**: la respuesta observable de estudiantes, usada como
  evidencia de uso operativo, **nunca** como aprobación institucional.
- Desacuerdos moderados **derivados de reglas explícitas**, con semilla fija y tres
  ejecuciones de sensibilidad.
- Trazabilidad obligatoria por decisión, con `es_simulacion = true`.

### 2. Referencia experimental independiente y no circular

`Y_REF_SIMULADA` se construye **exclusivamente** desde la decisión final simulada y sus
evidencias. La regla de adjudicación se congela **antes** de ejecutar los jueces y se
verifica por prueba automatizada que:

- la referencia no consume ninguna salida de los cinco jueces;
- los jueces no reciben la referencia durante su evaluación;
- las categorías originales de decisión se conservan junto a la etiqueta binaria.

### 3. Ejecución efectiva de los diez pasos del experimento

Se ejecutan y registran los diez pasos: unidad analítica, reconstrucción de evidencias con
registro temporal, simulación, referencia, cinco jueces, particiones, PAV, CORP, bootstrap
y mejora recursiva. Cada paso deja un artefacto verificable y sus cifras medidas.

### 4. Cadena estadística completa sobre datos reales de oferta

- **PAV** ajustado exclusivamente con TRAIN, congelado y evaluado una sola vez en TEST.
- **Brier, ECE, Log Loss, AUC y PR-AUC** calculados con la sustitución de valores publicada.
- **CORP** con línea base de la constante trivial obligatoria junto a cada medida.
- **Bootstrap agrupado por unidad analítica** con intervalos percentiles del 95 %.

### 5. Ronda de ajuste R06A

Segunda ronda que ajusta reglas, ponderaciones y umbrales con criterio de aceptación
**congelado antes** de examinar TEST, conservando R06 íntegra para comparación. R06A no
sustituye a R06: se publican ambas.

### 6. Exportación con etapa alcanzada y probabilidades por agente

Excel de salida con una columna adicional de **etapa alcanzada** por registro y una tabla
de **probabilidades por agente con ponderación final**, para pregrado y posgrado, sin
modificar las fuentes originales.

### 7. Presentación para el director de tesis

`PRESENTACION_R06_EXPERIMENTO_DISCERNIMIENTO_INSTITUCIONAL.pptx`, con las gráficas reales
de la ejecución y notas del expositor.

## Capabilities

### New Capabilities

- `simulacion-decisiones-humanas`: simulación explícita y trazable de las decisiones de
  los cuatro roles institucionales, con desacuerdos derivados de reglas y sensibilidad por
  semilla.
- `referencia-experimental-simulada`: construcción de `Y_REF_SIMULADA` no circular, con
  regla de construcción, evidencias y versión de simulador declaradas.
- `particiones-experimentales`: TRAIN/VALIDATION/TEST separadas por unidad analítica con
  prohibición verificada de fuga de información.
- `evaluacion-calibracion-oferta`: PAV, CORP, Brier, ECE, Log Loss, AUC/PR-AUC y bootstrap
  agrupado ejecutados sobre la referencia simulada, con línea base constante.
- `comparacion-flujos-hsim-aia-ha`: comparación pareada de los flujos H-SIM, A-IA y H+A
  sobre exactamente las mismas unidades y la misma referencia.
- `exportacion-etapa-y-probabilidades`: columna de etapa alcanzada y tabla de
  probabilidades por agente con ponderación final, para pregrado y posgrado.

### Modified Capabilities

- `probability-calibration`: PAV deja de ser capacidad declarada y pasa a ser capacidad
  **ejecutada sobre datos reales**, con bloques, monotonía y estabilidad publicados.
- `corp-service`: CORP pasa a ejecutarse sobre las particiones reales de oferta y no solo
  sobre el motor genérico.
- `excel-trajectory-export`: la exportación incorpora la etapa alcanzada derivada de la
  trayectoria simulada y la ponderación de probabilidades por agente.
- `algorithm-discernment`: se añade la versión R06 y la versión mejorada R06A, conservando
  R05 intacta.

## Impact

### Archivos nuevos

```
BATCH3_1_ACTUALIZACION_V2/SPRINT_03_R06_SIMULACION_DECISIONES_Y_CALIBRACION/
  00_DISENO/             DIAGNOSTICO_R06.md, DISENO_EXPERIMENTAL_R06.md,
                         PRECONDICIONES_R06.md, ARQUITECTURA_R06.md,
                         CONTRATO_EXPERIMENTAL_R06.json
  01_SIMULADOR/          SIMULADOR_DECISIONES_HUMANAS_R06 (config + motor + referencia)
  02_ALGORITMO/          R06_OFERTA_ACADEMICA, R06_ALGORITMO_GENERAL
  03_RESULTADOS/         RESULTADOS_SIMULACION_HUMANA_R06, RESULTADOS_JUECES_R06,
                         RESULTADOS_PAV_R06, RESULTADOS_CORP_R06,
                         RESULTADOS_BOOTSTRAP_R06, COMPARACION_FLUJOS_R06,
                         RESULTADOS_UNIDADES_R06
  04_GRAFICAS/           PNG por gráfica + código generador
  05_EXPORTACIONES/      Excel con etapa alcanzada y probabilidades por agente
  06_PRESENTACION/       PPTX + fuente generadora + notas del expositor
  07_INFORMES/           ejecutivo, científico, limitaciones, guía, matriz, cierre
  08_AUDITORIA/          auditoría adversarial R06
```

```
PLATAFORMA_VALIDACION_EXPERIMENTAL_TESIS/
  engines/simulation/    simulador de roles institucionales (núcleo, sin dominio)
  engines/calibration/   servicio PAV ejecutable sobre particiones reales
  app/services/          r06_simulador.py, r06_ejecutor.py, r06_exportacion.py
  tests/r06/             pruebas unitarias, integración, reproducibilidad, no fuga
```

### Archivos modificados

Ninguno de R01–R05 se modifica. R05 permanece reproducible con sus hashes intactos.

### Riesgos declarados

1. **Confundir simulación con validación humana.** Mitigación: todo artefacto declara
   `NATURALEZA_REFERENCIA = Y_REF_SIMULADA` y el estado `VALIDACION_HUMANA_REAL_PENDIENTE`.
2. **Circularidad de la referencia.** Mitigación: prueba automatizada de independencia.
3. **Fuga TRAIN → TEST.** Mitigación: prueba de no fuga por unidad y por hash de partición.
4. **Sobreajuste por muestras pequeñas.** Mitigación: piloto declarado, intervalos bootstrap
   y advertencia explícita de inestabilidad.
5. **Degeneración del calibrador.** Mitigación: detección de `calibrador_degenerado`,
   `n_valores_distintos` publicado y AUC siempre sobre señal cruda.

## Estados de aceptación (declaración explícita)

R06 **no** se declara `R06_VALIDADO`. Se declaran los estados:

- `SIMULACION_EJECUTADA`
- `EVALUACION_ESTADISTICA_EJECUTADA`
- `VALIDACION_HUMANA_REAL_PENDIENTE`
- `VALIDACION_INSTITUCIONAL_PENDIENTE`

## Declaraciones prohibidas (no se emitirán)

`VALIDACION_HUMANA_REAL` · `VALIDACION_INSTITUCIONAL_REAL` ·
`INSTITUCIONALIZADO_VERIFICADO` · `GENERALIZACION_EMPIRICA_ENTRE_DOMINIOS` ·
`SUPERIORIDAD_DE_UN_FLUJO`

## What is NOT changing

- No se modifica ninguna fuente de `10_RefeConten`.
- No se crea V10; no se traslada el proyecto.
- No se sobrescribe R01, R02, R03, R04 ni R05.
- No se accede a la bóveda de seudonimización.
- No se ejecutan `git commit` ni `git push`.
