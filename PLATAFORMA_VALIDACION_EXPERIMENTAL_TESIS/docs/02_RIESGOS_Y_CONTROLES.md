# 02 — Matriz de riesgos y controles

**Proyecto:** Plataforma de Validación Experimental de Tesis
**Fecha:** 2026-12-07
**Estado:** vigente
**Idioma:** es-CO
**Fuentes:** auditoría adversarial R03 (`INFORME_AGENTE_ADVERSARIAL_R03.md`,
`AUDITORIA_ADVERSARIAL_FINAL_R03.json`), reconocimiento técnico de V8 y
`docs/03_DECISIONES_ARQUITECTURA.md`.

Cada riesgo de esta matriz está anclado a **evidencia verificada** y a un **control con archivo
real**. Ningún control se declara sin prueba de aceptación.

---

## 1. Matriz de riesgos

| ID | Riesgo | Severidad | Evidencia verificada | Control implementado en la plataforma | Ubicación del control (archivo real) | Prueba de aceptación |
|---|---|---|---|---|---|---|
| **R-01** | Fuga de datos personales en artefactos derivados | **crítico** | `ADV-R03-01`: 17 nombres + 17 documentos reales de docentes UR publicados sin seudonimizar. Causa raíz `ADV-R03-13` en `perfilar_fuente_2026_1S.py`, el camino más transitado | Compuerta de **escritura** (no revisión posterior): `verificar_artefacto`, `verificar_perfil`, `perfil_seguro`, `ServicioSeudonimizacion` (HMAC-SHA256) y `verificar_zona_de_datos`. Doble nivel: por clasificación de columna y por patrón. `perfil_seguro` pasa por su propia compuerta antes de devolverse | `engines\adversarial\privacy.py` | Caso **positivo**: un artefacto con `nombre_estudiante`, `numero_documento`, `profesor` y `documento_profesor` deliberados debe devolver `permitido=False` y `ViolacionDePrivacidad` al intentar escribir. Una prueba que sólo verifica ausencia **no** demuestra que el control funcione |
| **R-02** | Fuga entre particiones por entidades relacionadas | **crítico** | `ADV-R03-02`: TRAIN∩TEST comparte una mediana de **291 asignaturas**; **49,6 % de TRAIN (1.272 unidades)** contaminado por asignaturas presentes en TEST, **con disjunción de `unidad_id` igual a cero**. `ADV-R03-07`: fuga por docente compartido (1.193 docentes) y reconstrucción de `Id. Asignatura` desde `Id Actividad`, `Nombre Asignatura`, `Descripción Grupo` | Partición por **componentes conectados** (union-find) sobre las claves de bloqueo; el grupo completo cae en una sola partición. `_medir_intersecciones` reporta `valores_compartidos` **y** `unidades_contaminadas` por clave y por par; `_peor_contaminacion` decide el veredicto sobre la **contaminación efectiva**. Sin claves de bloqueo → `ErrorDeContrato` | `engines\adversarial\leakage.py` (`construir_componentes`, `construir_particiones`, `verificar_particiones_existentes`) | `scripts\verificar_fuga_particiones.py` debe: **(A)** partición correcta → contaminación 0 y proporciones 224/64/64/48; **(B)** partición por fila → `BLOQUEA` con `ADV-FUGA-01` **pese a intersecciones por `unidad_id` = 0**; **(C)** `claves_bloqueo=[]` → `ErrorDeContrato`. Ejecutado: `exit 0` |
| **R-03** | Banco decidible por construcción | **crítico** | `ADV-R03-03`: sobre la fuente real, **cualquier firma razonable da `I(clase;firma)/H = 1,000` y `discordancia = 0,0000`**; 25 combinaciones etiqueta × firma medidas; `pureza_maxima_firma = 1,0000` en 6 de ellas | `evaluar_decidibilidad` como **puerta bloqueante** integrada en el motor, no como informe. Umbrales versionados en `UMBRALES_PROTOCOLO`: `I/H ≤ 0,60`, pureza media por masa ≤ 0,80, pares discordantes ≥ 0,30, exceso sobre azar ≤ 0,20, pureza máxima de firma en alerta desde 0,99. Veredicto `BLOQUEA` si algún hallazgo es `critico`; `consolidar_informe` impide congelar | `engines\adversarial\controls.py` (`evaluar_decidibilidad`, `consolidar_informe`) | Un banco con firma determinista debe producir `veredicto="BLOQUEA"`, `congelacion_permitida=False` y al menos un `ADV-DEC-*` de severidad `critico`. Un banco con `H_clase = 0` debe producir `ADV-DEC-entropia-nula` |
| **R-04** | Circularidad de la referencia (el «oráculo» es un dado) | **crítico** | `ADV-R03-04`: el oráculo de R02 es una tabla fija de probabilidades indexada sólo por `fenotipo_documental`; no lee la evidencia. `ADV2-R03-01` (**CRÍTICA, ABIERTA**): `I(clase;disponibles) = 0,511494`, **11 veces** `I(clase;fenotipo) = 0,045228`, frente a un umbral declarado de 0,05 bits; el artefacto publicaba `I(clase;evidencia ∣ fenotipo) = 0,983639` con `cumple: true` | `evaluar_circularidad` mide `I(clase;fenotipo ∣ evidencia)` contra 0,05 bits y emite `ADV-CIR-01` (`critico`). Un segundo hallazgo `ADV-CIR-02` (`alto`) detecta cuando condicionar por la evidencia **apenas reduce** la dependencia: si la evidencia no media la relación, no es evidencia | `engines\adversarial\controls.py` (`evaluar_circularidad`, `informacion_mutua_condicional`) | Un banco con `I(clase;fenotipo ∣ evidencia) > 0,05` bits debe producir `veredicto="BLOQUEA"`. Sobre el banco R03 real (0,5227 bits) el control **debe** bloquear. **El control debe publicar el valor recalculado y no otro criterio** — el defecto `ADV2-R03-01` fue exactamente publicar una cantidad distinta de la declarada |
| **R-05** | Métricas perfectas no distinguibles de un artefacto | **crítico** | `ADV-R03-05`: «no existe control negativo ni prueba de degeneración». `ADV2-R03-02` (ALTA): permutar etiquetas destruye `p_corregida ← etiqueta` pero **conserva intacta** la relación `etiqueta ← hechos` que comparten oráculo y predictor: un banco circular pasa el control sin dificultad | `evaluar_degeneracion` con 8 alertas `ADV-DEG-01..08` (AUC ≥ 0,98; ECE ≤ 0,005; Brier ≤ 0,02; pureza máxima ≥ 0,99; umbral degenerado; < 50 valores distintos de `p_raw`; PAV invariante; AUC real ≤ p95 del nulo). `permutacion_etiquetas` con 2.000 réplicas y semilla 20260103. Una alerta **no** modifica datos: marca, explica y exige evaluación adversarial | `engines\adversarial\controls.py` (`evaluar_degeneracion`, `permutacion_etiquetas`, `evaluar_estabilidad_y_umbral`) | Con `auc=1,0` debe emitirse `ADV-DEG-01`. Con probabilidades constantes debe emitirse `ADV-DEG-06`. El informe consolidado **no** permite congelar con `veredicto != "PASA"`. La permutación se reporta **junto** a la circularidad condicional, nunca en su lugar |
| **R-06** | Métrica binaria sin cobertura | **alto** | `ADV-R03-08`: `kappa_cohen_binaria = 1,0` (`Po = 1,0`, n = 802) **conviviendo con 204 discrepancias**, todas en la celda `[INDETERMINADO, NO_INSTITUCIONALIZABLE]`, con **263 no clasificables excluidos**; las celdas de `INSTITUCIONALIZADO_VERIFICADO` y `EVIDENCIA_INSUFICIENTE` son 0. Cobertura binaria R03: 60,23 % (tres cifras discrepantes) | Contrato `Cobertura` **obligatorio** en `ResultadoMetrica`: `n_total`, `n_evaluado`, `n_excluido`, `cobertura`, `excluidas_por_categoria` y `excluidas_por_falta_de_dato`. `_extraer_pares` reporta `INDETERMINADO` y `EVIDENCIA_INSUFICIENTE` como **excluidas**, nunca como negativas. La binarización **exige** declarar `positivas` y `negativas`; una categoría no puede ser ambas | `engines\statistics\contracts.py` (`Cobertura`, `ResultadoMetrica`, `CATEGORIAS_NO_BINARIAS`), `engines\statistics\metrics.py` (`_extraer_pares`, `calcular_metricas_binarias`) | `ResultadoMetrica` no se puede construir sin `cobertura` (campo obligatorio, sin valor por defecto). Un cálculo sobre un banco con 5 categorías debe devolver `cobertura.n_excluido = 601` con desglose por categoría, y `positivas ∩ negativas ≠ ∅` debe lanzar `ErrorDeContrato` |
| **R-07** | Pseudorreplicación / intervalos de confianza demasiado estrechos | **alto** | `ADV2-R03-08` (MEDIA): 1.544 unidades / 644 asignaturas = **2,398**; en TEST **3,22 unidades por asignatura** (máximo 24). `ADV2-R03-07`: `TEST_CIEGO` n=91 con amplitud de IC95 = **0,2465**. La ronda bloqueó por asignatura pero **no ajustó los intervalos**: los IC siguen suponiendo independencia | `bootstrap_metrica` remuestrea **grupos completos** cuando se entrega `grupos`; `bootstrap_auc_por_grupos` activa el modo por grupos automáticamente si hay menos grupos que observaciones; el modo de filas emite `advertencia_pseudorreplicacion` explícita. `tamano_efectivo()` reporta nominal frente a efectivo e `inflacion_por_pseudorreplicacion`. Mínimo de 100 réplicas exigido | `engines\statistics\uncertainty.py`, `engines\statistics\metrics.py` (`tamano_efectivo`) | Sobre un banco donde varias unidades comparten grupo: el IC por grupos debe ser **más ancho** que el IC por filas, y `n_efectivo < n_nominal_filas` con `inflacion_por_pseudorreplicacion > 1`. Con menos de 2 grupos debe devolverse motivo explícito, no un intervalo. `n_replicas < 100` debe lanzar `ErrorDeContrato` |
| **R-08** | Ajuste con `TEST` (invalida la evaluación fuera de muestra) | **crítico** | El diseño de R03 deriva correctamente `t*=0,640625` en `VALIDATION` (derivarlo en TRAIN daría 0,5625; en TEST, 0,5). El riesgo es que la plataforma permita lo contrario | `ajustar_pav` rechaza particiones distintas de `TRAIN`/`VALIDATION`; `derivar_umbral` **rechaza toda partición distinta de `VALIDATION`**; `TrazabilidadTransformacion` prohíbe `TEST` en transformaciones que afectan decisiones y exige declarar la partición de ajuste. `lifecycle.py` exige `predicciones_congeladas` antes de leer etiquetas (puerta `G-14`) | `engines\statistics\calibration.py` (`ajustar_pav`, `derivar_umbral`), `engines\statistics\contracts.py` (`TrazabilidadTransformacion`), `domain\experiments\lifecycle.py` (`_v_congelacion_previa`, `_v_tiene_particiones`) | `ajustar_pav(particion_ajuste="TEST")` y `derivar_umbral(particion="TEST")` deben lanzar `ErrorDeContrato`. `TrazabilidadTransformacion(afecta_decisiones=True, datos_consumidos=("TEST",))` debe lanzar `ErrorDeContrato`. Lectura de etiquetas antes de congelar predicciones → `PuertaIncumplida` |
| **R-09** | Declarar validación humana sin humanos | **crítico** | `H-09` y `R-02` (CRÍTICA): **0 resultados empíricos**, **0 evaluadores humanos reales**, sin `VERDAD_V1.csv`, sin fiabilidades ni tasas base. El Excel de diagnóstico declara `probabilidad_fiabilidad = "NO CALCULABLE — no existe juez ni p_declarada: el experimento no se ejecutó"`. El acta de R03 lista `Y_REAL_DISPONIBLE`, `EVALUADORES_REALES_REGISTRADOS`, `CORP_REAL_EVALUADA` y `CALIBRACION_INSTITUCIONAL_CONFIRMADA` en `no_se_declara` | Modo `SYNTHETIC_ONLY` por defecto y **seis estados de evaluación separados**. `_v_evaluadores_humanos` bloquea la transición si se declara validación humana con 0 evaluadores reales (puertas `G-10`, `G-16`, `G-21`). `_v_sin_datos_reales_sin_autorizacion` bloquea datos reales sin autorización registrada (puerta `G-05`). `CATEGORIA_SINTETICA = "SINTETICO_NO_INSTITUCIONAL"` reservada; `validar_categorias_conocidas` impide mezclarla con la taxonomía real | `domain\experiments\lifecycle.py`, `engines\statistics\contracts.py` | Con `declara_validacion_humana=True` y `n_evaluadores_humanos_reales=0` la transición debe **rechazarse** en `EN_PILOTO → APROBADO_PARA_EJECUCION`, `EN_EJECUCION → EN_EVALUACION` y `EN_ANALISIS → CERRADO`. Con `modo_datos="REAL"` y sin `autorizacion_datos_reales=True` debe rechazarse en `EN_CONFIGURACION → EN_REVISION_METODOLOGICA` |
| **R-10** | Declarar integraciones inexistentes | **alto** | `H-07` / `ADV-R03-14`: **BATCH 9 NO EXISTE** (tampoco BATCH4). El lote máximo es `BATCH8_INTEGRACION`; 11 directorios `BATCH*` sin `BATCH9` ni variante. `MANIFIESTO_INTEGRIDAD_R03.json` declara `batch9.disponible=false`; `PLAN_R03.md` lo registra como «Impedimento documentado»; sólo existen una skill `skill-rol-integracion-batch9-r03` y un inventario con 3 filas y 0 coincidencias en la tabla `batch9_components` | **Prohibición documentada** (D-07): prohibido referirse a «BATCH 9» como componente existente. Toda afirmación de integración debe apuntar a un archivo real y verificable. Los componentes reutilizables se citan con su ruta real y su estado en `docs/00_INVENTARIO_TECNICO.md` §2 | `docs\03_DECISIONES_ARQUITECTURA.md` §7 (D-07), `docs\00_INVENTARIO_TECNICO.md` §2.1, `docs\01_INVENTARIO_METODOLOGICO.md` §0 y §9 | Ninguna ruta citada en la documentación de la plataforma puede apuntar a un archivo inexistente. Verificación: todo componente declarado debe resolverse con `Test-Path` sobre su ruta real. **Ningún documento de esta plataforma declara BATCH 9** |
| **R-11** | Tensión de alcance con el diseño rector | **medio** | `H-01`: el diseño rector de V8 justifica por escrito **no** construir la plataforma —«Un panel no produce ninguna medida del rector §8»; «El volumen es de 90 trayectorias y 30 registros. Archivos versionados con hash bastan»— y el documento de revisión adversarial del director señala que «el trabajo experimental debe poder ejecutarse sin construir una plataforma nueva» | **Decisión D-01**: la plataforma se construye como producto separado y aislado, sin tocar V8, y la tensión se declara de forma visible. Principio no funcional **RNF-014**: el recorrido completo debe poder ejecutarse **sin servicios externos**. La plataforma debe **demostrar** que reduce el trabajo experimental, no sólo afirmarlo | `docs\03_DECISIONES_ARQUITECTURA.md` §1 (D-01), `docs\11_LIMITACIONES_CONOCIDAS.md` (destino declarado de la tensión) | La plataforma debe levantar y ejecutar el recorrido completo en local, sin red y sin servicios externos, con `pip install -r requirements.txt` y un único comando en Windows 11 (consecuencia verificable de D-10). La tensión debe estar declarada en `docs\11_LIMITACIONES_CONOCIDAS.md` |

### 1.1 Riesgos técnicos adicionales del reconocimiento

Derivados del reconocimiento técnico (`docs\00_INVENTARIO_TECNICO.md` §4). Severidad según impacto.

| ID | Riesgo | Severidad | Evidencia verificada | Control / tratamiento | Ubicación | Prueba de aceptación |
|---|---|---|---|---|---|---|
| **R-12** | Sin declaración de dependencias: reproducción imposible | medio | V8 no declara dependencias en ningún archivo; versiones de `numpy`/`pandas` sólo en un comentario | `requirements.txt` con versiones exactas | `requirements.txt` | `pip install -r requirements.txt` en un entorno limpio debe resolver sin conflictos |
| **R-13** | Rutas absolutas incrustadas y duplicación | medio | **113** coincidencias de ruta absoluta en `.py`; 315 `.py` / 72.365 líneas con duplicación masiva entre rondas | Reimplementación limpia como paquete instalable, con contraste numérico contra los módulos verificados de V8 (D-06) | `engines\` (paquete), `docs\03_DECISIONES_ARQUITECTURA.md` §6 (D-06) | 0 rutas absolutas incrustadas en `engines\` y `domain\`; los módulos se importan como paquete, sin `sys.path.insert` |
| **R-14** | Ausencia total de control de calidad | medio | `08_QA\` está **vacío**: sin CI/CD, sin linting, sin Docker, sin Git | `pytest` sustituye al `unittest` con conteos hardcodeados de `verificar_todo.py:18-33` (D-10.5) | `requirements.txt`, decisión D-10.5 | La suite debe fallar si un control se degrada; ningún conteo de pruebas hardcodeado |
| **R-15** | `pnpm` no instalado bloquea cualquier build de frontend | bajo | Verificado: `Get-Command pnpm` sin resultado. Node v24.11.1 sí está disponible | Frontend HTML + CSS + JavaScript servido por el backend, **sin paso de compilación** (D-10.4) | Decisión D-10.4 | La interfaz operativa debe funcionar sin instalar ningún gestor de paquetes |
| **R-16** | Copiar módulos de V8 arrastra sus defectos | medio | `BATCH8_INTEGRACION\integracion.py:23-39` importa por `sys.path.insert`; el entorno de V8 carecía de `scipy` (`estadistica_exacta.py:9-13`), restricción que aquí **no aplica** | Reimplementar **con oráculo**: motor limpio con `numpy`+`scipy` y contraste contra los módulos verificados de V8 (D-06) | `engines\statistics\`, decisión D-06 | Los valores de referencia publicados (R, McNemar, Fisher, Wilcoxon, Clopper-Pearson) deben reproducirse como pruebas contra el oráculo |

---

## 2. Correspondencia riesgo → decisión → control

| Riesgo | Decisión | Control | Archivo real |
|---|---|---|---|
| R-01 | D-04 | Compuerta de escritura de privacidad | `engines\adversarial\privacy.py` |
| R-02 | D-03 | Componentes conectados + contaminación efectiva | `engines\adversarial\leakage.py` |
| R-03 | D-02 | Puerta de decidibilidad | `engines\adversarial\controls.py` |
| R-04 | D-02, REQ-04 | Información mutua condicional | `engines\adversarial\controls.py` |
| R-05 | D-02 | Degeneración + permutación de etiquetas | `engines\adversarial\controls.py` |
| R-06 | D-05 | Contrato `Cobertura` obligatorio | `engines\statistics\contracts.py` |
| R-07 | D-08 | Bootstrap por grupos + tamaño efectivo | `engines\statistics\uncertainty.py` |
| R-08 | D-02 | Rechazo de `TEST` en ajuste y umbral | `engines\statistics\calibration.py`, `contracts.py` |
| R-09 | D-09 | Modo sintético + estados separados | `domain\experiments\lifecycle.py` |
| R-10 | D-07 | Prohibición documentada | `docs\03_DECISIONES_ARQUITECTURA.md` §7 |
| R-11 | D-01 | Declaración de tensión + RNF-014 | `docs\11_LIMITACIONES_CONOCIDAS.md` |
| R-12..R-16 | D-06, D-10 | Reimplementación limpia + `pytest` + frontend sin build | `requirements.txt`, `engines\`, `domain\` |

---

## 3. Riesgos residuales que la plataforma NO puede mitigar por sí sola

Estos riesgos **no** se resuelven con código. Requieren una decisión humana registrada. La
plataforma construye el **instrumento** para resolverlos; no los resuelve por el investigador.

| # | Riesgo residual | Por qué la plataforma no puede mitigarlo | Decisión requerida | Estado |
|---|---|---|---|---|
| 1 | **Autorización de datos reales** | La plataforma arranca en `SYNTHETIC_ONLY`. Habilitar datos reales exige una base de autorización que sólo el investigador puede aportar y registrar | **`REQ-01`** | ABIERTA |
| 2 | **Nombramiento de evaluadores humanos reales** (A, B, adjudicador C) | No existe ningún evaluador humano real (`R-02`, CRÍTICA). La plataforma **bloquea** la declaración de validación humana con 0 evaluadores, pero no puede nombrarlos | **`REQ-02`** | ABIERTA |
| 3 | **Resolución de la tensión de alcance** frente al director | El diseño rector de V8 justifica por escrito **no** construir esta plataforma; es una decisión de alcance académico, no técnica | **`REQ-03`** (D-01) | ABIERTA |
| 4 | **Rediseño del generador para resolver `R-11`** | La circularidad residual (`I(clase;fenotipo ∣ evidencia) = 0,5227 > 0,05`) es un defecto del **generador de la referencia**, no del control que lo mide. El control lo detecta y bloquea; corregirlo exige rediseñar la derivación de la clase | **`REQ-04`** | ABIERTA / crítica |
| 5 | **Firma de las 8 decisiones D1–D8** pendientes en V8 | La tabla de firma de `DECISIONES_V1.md` está vacía. Sin esas firmas no se puede declarar el estado del experimento de origen | **`REQ-05`** | ABIERTA |
| 6 | **Reconciliación de la unidad de análisis** | Coexisten **cuatro formulaciones** distintas (`C-17`) y el rector fija el concepto sin resolver el grano (`C-18`: 351 filas ↔ 216 grupos-actividad, sobrecuente × 1,55). La plataforma puede exigir que la unidad esté declarada —lo hace en `G-02`— pero no puede decidir cuál es la correcta | **`REQ-06`** | ABIERTA / crítica |
| 7 | **Datos de la fuente real** | La fuente contiene PII en claro (`RES_ECI_2026-1S_V1_diagnostico.xlsx`, 9.176 filas × 65 columnas con `nombre_estudiante`, `numero_documento`, `profesor`, `documento_profesor`). La compuerta **bloquea** la escritura, no autoriza el acceso | **`REQ-01`** | ABIERTA |
| 8 | **Inspección visual humana de las figuras** | La verificación de leyendas de R03 es **instrumental** (tinta por franjas); la inspección visual humana sigue pendiente y ningún script la sustituye | Decisión del investigador | PENDIENTE |
| 9 | **Reproducibilidad `end-to-end` de R03** | El auditor no re-ejecutó `ejecutar_r03_completo.py` para no sobrescribir artefactos sellados: la afirmación «13/13 reproducibles» está verificada **sólo como consistencia del registro** | `NO_SE_PUDO_VERIFICAR` | ABIERTA |
| 10 | **Clasificabilidad y subpoblación** | La cobertura binaria (60,23 %–61,08 %, tres cifras discrepantes) implica que el AUC describe a los **clasificables**, no a la oferta. La plataforma reporta la cobertura; no puede volver aleatoria la subpoblación | Decisión metodológica del investigador | ABIERTA |

### 3.1 Nota sobre límites del propio control

Un control implementado no equivale a un riesgo cerrado. Dos casos verificados:

1. **`ADV2-R03-02` (ALTA, ABIERTA)** — el control negativo por permutación de etiquetas **existe,
   pasa y no controla el mecanismo realmente presente**: conserva intacta la relación
   `etiqueta ← hechos`. Pasar el control **no** demuestra ausencia de circularidad. Por eso en esta
   plataforma la permutación se reporta **junto** a `evaluar_circularidad`, nunca en su lugar.
2. **`ADV2-R03-03` (ALTA, ABIERTA)** — la ronda declaró 30 pruebas PASA, pero una prueba se
   titulaba «adjudicación forzada» y su única aserción era que **no** había adjudicaciones
   forzadas: **pasaba trivialmente sin ejercer la ruta que afirmaba cubrir**. Consecuencia
   normativa para esta plataforma: toda prueba debe **ejercer** la ruta que afirma verificar, y
   toda integración debe apuntar a un archivo real y verificable.

---

## 4. Resumen ejecutivo de severidad

| Severidad | Riesgos | Cantidad |
|---|---|---:|
| **crítico** | R-01, R-02, R-03, R-04, R-05, R-08, R-09 | 7 |
| **alto** | R-06, R-07, R-10 | 3 |
| **medio** | R-11, R-12, R-13, R-14, R-16 | 5 |
| **bajo** | R-15 | 1 |

**Riesgo abierto de mayor prioridad:** `R-11` del inventario metodológico — circularidad residual
`I(clase;fenotipo ∣ evidencia) = 0,5227 > 0,05`, identificada como `ADV2-R03-01` (CRÍTICA) y sin
resolver. Corresponde a `REQ-04`: rediseño del generador de la referencia.
