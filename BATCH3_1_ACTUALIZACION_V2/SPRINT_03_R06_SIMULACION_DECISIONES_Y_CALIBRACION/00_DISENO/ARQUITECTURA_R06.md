# ARQUITECTURA R06

**Sprint:** `SPRINT_03_R06_SIMULACION_DECISIONES_Y_CALIBRACION`
**Idioma:** español de Colombia (es-CO)

---

## 1. Principio estructural

R06 mantiene la separación de dos niveles que R05 estableció y que es la que
permite reutilizar el algoritmo en otro dominio institucional:

| Nivel | Ubicación | Contenido | Prohibición |
|---|---|---|---|
| **Núcleo general** | `engines/simulation/` | Contratos, roles, adjudicación, simulador, jueces, particiones | **No puede contener** nombres de asignaturas, docentes, grupos, periodos ni facultades |
| **Perfil de dominio** | `app/services/` | Adaptador de oferta, ejecutor, calibración, bootstrap, flujos, exportación | Aquí **sí** viven los nombres del esquema académico |

La prueba de separación se ejecuta como prueba automatizada, no como revisión
manual.

---

## 2. Componentes implementados

### 2.1 Núcleo general — `engines/simulation/`

| Módulo | Responsabilidad |
|---|---|
| `contratos.py` | Constantes, categorías de decisión, etapas, `EvidenciaSimulada`, `DecisionSimulada`, `TrayectoriaUnidad`, `referencia_binaria`, `validar_trazabilidad` |
| `roles.py` | Las reglas de los cuatro roles decisores. Cada uno con evidencias, reglas, decisiones posibles, probabilidad e incertidumbre |
| `adjudicacion.py` | `PESOS_ROLES`, `ponderar_probabilidades`, `detectar_desacuerdos`, `adjudicar`, `construir_referencia` |
| `simulador.py` | `SimuladorDecisionesHumanas`, `ContextoUnidad`, `sensibilidad_por_semilla`, `verificar_no_circularidad` |
| `jueces.py` | Los cinco jueces artificiales, `PESOS_JUECES`, `combinacion_ponderada`, `ejecutar_jueces` |
| `particiones.py` | Muestreo estratificado, `construir_particiones`, `verificar_no_fuga`, `verificar_test_reservado` |

**Dependencias permitidas del núcleo:** `numpy` y sus propios módulos.
**Dependencias prohibidas:** `app.*`, `domain.*`, `openpyxl`.

### 2.2 Perfil de dominio — `app/services/`

| Módulo | Responsabilidad |
|---|---|
| `r06_adaptador_oferta.py` | Convierte cada unidad real en un `ContextoUnidad` con evidencias clasificadas por temporalidad. Documenta la correspondencia de columnas |
| `r06_calibracion.py` | PAV regularizado, acotación de Laplace, selección de `n_min_bloque`, cálculo paso a paso, línea base constante |
| `r06_bootstrap.py` | Bootstrap agrupado por unidad y comparación pareada antes/después |
| `r06_ejecutor.py` | Los diez pasos del experimento |
| `r06_flujos.py` | Comparación H-SIM / A-IA / H+A y exportación por unidad |
| `r06_exportacion.py` | Excel con etapa alcanzada, probabilidades por agente y ponderación |

### 2.3 Scripts de ejecución

| Script | Función |
|---|---|
| `scripts/ejecutar_r06.py` | Ejecuta el experimento completo sobre un periodo |
| `scripts/_medicion_previa_r06.py` | Mide las cifras de partida sobre las fuentes |
| `scripts/_diag_varianza.py` | Diagnostica la varianza de la señal de los jueces |
| `scripts/_reemplazar_jueces.py` | Aplicó la corrección del diseño de los jueces |
| `06_PRESENTACION/generar_presentacion_r06.py` | Genera la presentación PowerPoint |

---

## 3. Flujo de datos

```
FUENTE REAL (xlsx, solo lectura, hash verificado)
    │
    ▼
LectorOferta ──► unidades (Periodo, Id. Asignatura, Grupo)
    │
    ▼
AdaptadorOfertaR06 ──► ContextoUnidad con evidencias por temporalidad
    │                     PREVIA · POSTERIOR · AUSENTE · INFERIDA
    │
    ├──► Muestreo estratificado ──► 240 unidades
    │         │
    │         ▼
    │    Particiones por UNIDAD (sello SHA-256)
    │         TRAIN 60 % · VALIDATION 20 % · TEST 20 %
    │
    ├──► SimuladorDecisionesHumanas
    │         Coordinador → Secretaría → Registro → Autoridad
    │         │
    │         ▼
    │    Y_ref_simulada   (SIN leer predicciones de jueces)
    │
    └──► Cinco jueces (SIN conocer la referencia)
              │
              ▼
         Combinación ponderada ──► p_modelo
              │
              ▼
         PAV ajustado SOLO con TRAIN ──► p_calibrada
              │
              ▼
         CORP + Bootstrap agrupado ──► métricas e intervalos
```

---

## 4. Garantías que la arquitectura hace cumplir

| Garantía | Cómo se implementa | Cómo se verifica |
|---|---|---|
| Referencia no circular | `construir_referencia(decisiones)` no acepta predicciones | Prueba que inspecciona la firma |
| Jueces cegados | `ejecutar_jueces(ctx)` recibe solo evidencias | Prueba de la firma |
| Sin fuga de particiones | Separación por unidad + sello | `verificar_no_fuga` |
| TEST reservado | `ajustar_pav` rechaza particiones distintas de TRAIN/VALIDATION | `ErrorDeContrato` + `verificar_test_reservado` |
| Bootstrap por unidad | Remuestreo de grupos completos | Prueba que compara con bootstrap por filas |
| Métricas desde resultados | Los JSON contienen las series por unidad | Recálculo independiente |
| Fuente intacta | Hash antes y después | `verificar_no_modificado` |
| Trazabilidad completa | Todo campo obligatorio en `DecisionSimulada` | `validar_trazabilidad` |
| Sin datos personales | El docente se cuenta, no se identifica | Revisión de artefactos |
| Núcleo sin dominio | Sin importaciones de `app`/`domain` | Prueba de independencia |

---

## 5. Estados del discernimiento y su separación

R06 mantiene **cinco dimensiones separadas**, sin mezclarlas en un solo campo:

| Dimensión | Valores posibles |
|---|---|
| Estado del discernimiento | `DISCERNIDO` · `INDETERMINADO` · `EVIDENCIA_INSUFICIENTE` · `CONTRADICCION_ABIERTA` |
| Etapa de la trayectoria | Las 10 etapas de institucionalización simulada |
| Decisión final | Las 6 categorías de decisión |
| Resultado de evaluación | `Y_ref_simulada` ∈ {0, 1} |
| Estado de validación | `SIMULACION_EJECUTADA` · `EVALUACION_ESTADISTICA_EJECUTADA` · `VALIDACION_HUMANA_REAL_PENDIENTE` · `VALIDACION_INSTITUCIONAL_PENDIENTE` |

---

## 6. Defectos corregidos y su rastro arquitectónico

Los tres defectos se corrigieron **en la arquitectura**, no con parches:

| Defecto | Corrección arquitectónica | Artefacto que lo evidencia |
|---|---|---|
| Jueces con señal sin varianza | Evidencia continua en el adaptador (`ocupacion`, `densidad_actividades`, `creditos_relativos`, `completitud_campos`, `cobertura_docente`, `diversidad_temporal`) y `_mapear_senal` en los jueces | `PASO_02_EVIDENCIAS_R06.json` → `conteo_por_evidencia` |
| Bloques PAV insuficientes | `ajustar_pav_regularizado` con `n_min_bloque` seleccionado en VALIDATION | `RESULTADOS_PAV_R06.json` → `regularizacion_bloques`, `seleccion_n_min_bloque` |
| Niveles 0 y 1 | `_aplicar_laplace` en la escalera | `RESULTADOS_PAV_R06.json` → `acotacion_laplace` |

Los tres se publican junto con la **comparación contra la versión sin corregir**
(`comparacion_pav_puro_vs_regularizado`), de modo que el efecto de cada corrección
es auditable.

---

## 7. Reutilización y deuda técnica

### Reutilizado de R05 sin modificar

- `engines/statistics/calibration.py` — PAV base
- `engines/statistics/metrics.py` — Brier, ECE, LogLoss, AUC, PR-AUC, Murphy
- `engines/statistics/uncertainty.py` — bootstrap por grupos
- `engines/statistics/contracts.py` — `Observacion`, `ResultadoMetrica`, `Cobertura`
- `engines/corp/corp.py` — evaluación CORP
- `engines/discernment/reglas.py` — motor de reglas
- `engines/trajectory/etapas.py` — eventos y etapas
- `app/services/oferta_reader.py` y `oferta_contratos.py` — lectura y perfil

### Deuda técnica declarada

| # | Deuda | Impacto | Estado |
|---|---|---|---|
| D1 | El nivel académico es `INDETERMINADO` en ~95 % de las unidades | Limita la estratificación por nivel | Declarado; no resoluble sin otra fuente |
| D2 | `inscritos` es la única evidencia posterior disponible | El juez de uso depende de un solo campo | Declarado |
| D3 | La muestra de 240 unidades es un piloto | Intervalos anchos | Declarado |
| D4 | Los parámetros de los roles son declarados, no medidos | No son tasas históricas | Rotulado como `PARAMETRICA` |
| D5 | El AUC del algoritmo combinado es ~0,53 | El algoritmo calibra pero apenas discrimina | Publicado como resultado |

---

## 8. Restricciones de alcance respetadas

- No se modificó ninguna fuente de `10_RefeConten`.
- No se creó V10 ni se trasladó el proyecto.
- No se sobrescribió R01, R02, R03, R04 ni R05.
- No se accedió a la bóveda de seudonimización.
- No se ejecutó `git commit` ni `git push`.
- No se incorporaron datos personales a ningún artefacto.
