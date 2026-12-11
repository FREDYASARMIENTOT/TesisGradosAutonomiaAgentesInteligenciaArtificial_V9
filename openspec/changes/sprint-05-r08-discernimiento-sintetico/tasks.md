# Tasks — sprint-05-r08-discernimiento-sintetico

**Estado:** `PROPUESTA_R08_PENDIENTE_DE_VALIDACION_OPENSPEC`
**Convención:** `- [ ]` pendiente · `- [x]` completada

---

## 1. Auditoría previa de R07

- [ ] 1.1 Ejecutar `git status --short`, `git rev-parse HEAD` y registrar la rama
- [ ] 1.2 Calcular SHA-256 de los 8 artefactos críticos de R07
- [ ] 1.3 Contrastar cada cifra del informe de R07 contra su JSON de origen
- [ ] 1.4 Verificar `PASO_05.analisis.por_juez` y documentar los jueces sin información
- [ ] 1.5 Verificar el método de remuestreo del bootstrap en el JSON
- [ ] 1.6 Documentar componentes reutilizables y los que requieren mejora
- [ ] 1.7 Declarar limitaciones que R08 no puede resolver
- [ ] 1.8 Construir la correspondencia hallazgo → tarea R08
- [ ] 1.9 Escribir `AUDITORIA_PREVIA_R07_PARA_R08.md`

## 2. Propuesta OpenSpec

- [ ] 2.1 Verificar que no exista un change equivalente
- [ ] 2.2 Crear `proposal.md` con Why, What Changes, criterios y fuera de alcance
- [ ] 2.3 Crear `design.md` con decisiones, riesgos y trazabilidad
- [ ] 2.4 Crear los deltas de especificación necesarios
- [ ] 2.5 Crear `tasks.md`
- [ ] 2.6 Validar el change con las herramientas OpenSpec disponibles
- [ ] 2.7 No iniciar implementación de gran alcance si la validación no pasa

## 3. Mundo sintético `R08_SYNTHETIC_OFFERING_WORLD`

- [ ] 3.1 Definir la configuración de los tres escenarios (A ideal, B realista, C adversarial)
- [ ] 3.2 Definir las reglas diferenciadas de pregrado y posgrado
- [ ] 3.3 Generar estados latentes por unidad
- [ ] 3.4 Derivar los diez tipos de registro de origen desde los estados latentes con ruido
- [ ] 3.5 Marcar todo registro con `dataset_kind`, `experiment_id` e `is_real_institutional_record`
- [ ] 3.6 Generar 4.000 unidades analíticas (2.000 por periodo, equilibradas por nivel)
- [ ] 3.7 Incluir casos indeterminados, contradictorios, fuera de competencia, con evidencia
      incompleta, con información posterior y con decisiones divergentes
- [ ] 3.8 Verificar que no se duplican filas para simular tamaño de muestra
- [ ] 3.9 Verificar ambas clases con frecuencia suficiente para métricas binarias

## 4. Unidad analítica y agregación

- [ ] 4.1 Crear `unidad_analisis_id` con clave compuesta (periodo, asignatura, grupo)
- [ ] 4.2 Verificar unicidad e integridad de la clave
- [ ] 4.3 Implementar `R08_UNIT_AGGREGATOR`
- [ ] 4.4 Detectar duplicados exactos y semánticos
- [ ] 4.5 Separar atributos únicos de multivaluados
- [ ] 4.6 Detectar contradicciones entre fuentes
- [ ] 4.7 Conservar valores ausentes como ausentes; sin imputación
- [ ] 4.8 Conservar `n_registros_origen`, `n_fuentes`, `n_contradicciones`, `n_campos_ausentes`
- [ ] 4.9 Calcular `hash_unidad_consolidada`
- [ ] 4.10 Crear la tabla de relaciones unidad–docente
- [ ] 4.11 Generar `DOC_SIM_0001…DOC_SIM_N` con perfiles sintéticos
- [ ] 4.12 Verificar ausencia de datos personales en todos los perfiles
- [ ] 4.13 Publicar muestra de ≥ 30 unidades extraída de la salida real
- [ ] 4.14 Escribir `DICCIONARIO_UNIDADES_R08.md` y `REGLAS_AGRUPACION_R08.md`

## 5. Protocolo ético simulado

- [ ] 5.1 Escribir `PROTOCOLO_ETICO_SIMULADO_R08.md` con las cuatro declaraciones
- [ ] 5.2 Crear `CONSENTIMIENTOS_SIMULADOS_R08.json` con identidades sintéticas
- [ ] 5.3 Verificar que no hay firmas ni nombres reales
- [ ] 5.4 Verificar que el consentimiento sintético no se registra como aprobación institucional
- [ ] 5.5 Implementar prueba que falle si un artefacto afirma participación humana real

## 6. Oráculo sintético independiente

- [ ] 6.1 Implementar la construcción de `Y_REF_SYNTHETIC_R08` desde estados latentes
- [ ] 6.2 Verificar firma sin parámetros de probabilidad ni predicción
- [ ] 6.3 Congelar la referencia con hash antes de ejecutar los jueces
- [ ] 6.4 Conservar categorías originales y generar binario auxiliar justificado
- [ ] 6.5 Implementar prueba de independencia: forzar jueces y ensemble no altera la referencia
- [ ] 6.6 Implementar detección de referencia degenerada (una sola clase)
- [ ] 6.7 Publicar regla generadora, estado latente, versión, semilla y hash por unidad

## 7. Roles humanos simulados

- [ ] 7.1 Implementar los cuatro roles con competencia acotada
- [ ] 7.2 Definir reglas, tolerancia a incertidumbre y sesgo simulado por rol
- [ ] 7.3 Producir probabilidad, decisión, justificación y evidencias citadas
- [ ] 7.4 Registrar abstención y `FUERA_DE_COMPETENCIA`
- [ ] 7.5 Implementar regla de adjudicación versionada
- [ ] 7.6 Verificar reproducibilidad de las decisiones sintéticas

## 8. Cinco jueces artificiales

- [ ] 8.1 Definir las cinco especialidades y las evidencias de cada ámbito
- [ ] 8.2 Implementar cada juez con sensibilidad, cobertura y error simulado propios
- [ ] 8.3 Producir el contrato completo por unidad
- [ ] 8.4 Verificar `valores_distintos > 1` en los cinco jueces
- [ ] 8.5 Verificar que ningún juez usa uso operativo posterior
- [ ] 8.6 Medir correlaciones entre jueces y detectar redundancia
- [ ] 8.7 Medir contribución marginal y ablación dejando fuera un juez a la vez
- [ ] 8.8 Informar cualquier juez sin señal independiente

## 9. Ensemble y ponderación

- [ ] 9.1 Implementar `R08_JUDGE_ENSEMBLE` con columnas `p_j1`…`p_j5`
- [ ] 9.2 Implementar pesos uniformes como línea base
- [ ] 9.3 Implementar regresión logística regularizada
- [ ] 9.4 Implementar stacking
- [ ] 9.5 Implementar optimización restringida `Σw=1`, `w>=0`
- [ ] 9.6 Implementar ponderación por rendimiento out-of-fold
- [ ] 9.7 Seleccionar el método solo con TRAIN y VALIDATION
- [ ] 9.8 Verificar que los pesos suman 1 y son no negativos
- [ ] 9.9 Publicar la tabla por unidad como dataset

## 10. Particiones y acta del ciego

- [ ] 10.1 Construir TRAIN 60 / VALIDATION 20 / TEST 20 por grupos de dependencia
- [ ] 10.2 Verificar ausencia de fuga entre particiones
- [ ] 10.3 Comprobar docentes compartidos entre particiones
- [ ] 10.4 Ejecutar partición de sensibilidad sin docentes compartidos TRAIN/TEST
- [ ] 10.5 Publicar composición y hash de cada partición
- [ ] 10.6 Implementar el acta del ciego con fallo al segundo consumo
- [ ] 10.7 Consumir TEST una sola vez con el modelo congelado

## 11. PAV

- [ ] 11.1 Implementar PAV paso a paso según el algoritmo declarado
- [ ] 11.2 Ajustar solo con TRAIN, preferentemente con probabilidades out-of-fold
- [ ] 11.3 Congelar el calibrador y evaluarlo en TEST una sola vez
- [ ] 11.4 Verificar monotonía no decreciente
- [ ] 11.5 Registrar bloques, tamaños, cortes, frecuencias y hash
- [ ] 11.6 Detectar y declarar calibrador degenerado
- [ ] 11.7 Generar gráficas antes y después de PAV
- [ ] 11.8 Declarar que PAV no garantiza mejorar el AUC

## 12. CORP y métricas

- [ ] 12.1 Implementar CORP como procedimiento propio con versión y supuestos
- [ ] 12.2 Publicar CORP con línea base de la constante trivial
- [ ] 12.3 Calcular AUC-ROC, PR-AUC, prevalencia, Balanced Accuracy, Precision, Recall, F1,
      Macro-F1, MCC y matriz de confusión
- [ ] 12.4 Calcular Brier, ECE, Log Loss y descomposición de Brier cuando corresponda
- [ ] 12.5 Calcular métricas por juez, ensemble, algoritmo integrado, calibrado y flujo simulado
- [ ] 12.6 Definir explícitamente los casos evaluables
- [ ] 12.7 Mantener indeterminados y fuera de competencia en cobertura y gobernanza
- [ ] 12.8 Presentar resultados multiclase y binarios por separado

## 13. Bootstrap agrupado

- [ ] 13.1 Implementar bootstrap agrupado por `id_asignatura_sintetico`
- [ ] 13.2 Ejecutar 1.000 réplicas con semilla documentada
- [ ] 13.3 Calcular IC95 percentil
- [ ] 13.4 Calcular por réplica las métricas estimables
- [ ] 13.5 Ejecutar sensibilidad agrupada por `docente_sintetico_id`
- [ ] 13.6 Conservar el vector completo de réplicas
- [ ] 13.7 Publicar error estándar, IC95, réplicas válidas y descartadas con motivo
- [ ] 13.8 Declarar que el bootstrap no es validación externa

## 14. Los diez pasos integrados

- [ ] 14.1 Implementar el pipeline que ejecuta los diez pasos en una sola corrida
- [ ] 14.2 Registrar `etapa_alcanzada` de 1 a 10 por unidad
- [ ] 14.3 Registrar fechas de entrada y salida, estado y motivo de no avance por etapa
- [ ] 14.4 Crear la tabla de eventos con una fila por etapa alcanzada
- [ ] 14.5 Verificar que no se asigna la etapa 10 artificialmente
- [ ] 14.6 Verificar trayectorias completas y trayectorias con detención justificada
- [ ] 14.7 Analizar trayectoria por nivel de formación
- [ ] 14.8 Implementar la gobernanza HITL con las cinco decisiones

## 15. Evaluación del objetivo

- [ ] 15.1 Evaluar `balanced_accuracy >= 0.75` en TEST del escenario ideal
- [ ] 15.2 Evaluar `macro_f1 >= 0.75` en TEST del escenario ideal
- [ ] 15.3 Evaluar `auc_roc >= 0.75` contra la referencia independiente
- [ ] 15.4 Publicar precision, recall, MCC, PR-AUC y tasa base de PR-AUC
- [ ] 15.5 Publicar cobertura, abstenciones, indeterminados y revisión requerida
- [ ] 15.6 Informar IC95 agrupado y declarar si su límite inferior supera 0,75
- [ ] 15.7 Estudiar Brier <= 0,15, ECE <= 0,05 y Log Loss <= 0,50
- [ ] 15.8 Emitir veredicto explícito del objetivo con honestidad

## 16. Iteraciones

- [ ] 16.1 Registrar la iteración 0 como línea base
- [ ] 16.2 Ejecutar hasta tres iteraciones con hipótesis y condición de rechazo
- [ ] 16.3 Aplicar ajustes exclusivamente en TRAIN y VALIDATION
- [ ] 16.4 Conservar la versión inicial y cada versión intermedia
- [ ] 16.5 Consumir un TEST independiente por versión experimental

## 17. Exportaciones

- [ ] 17.1 Generar los datasets sintéticos en formato de datos
- [ ] 17.2 Generar `TRAZABILIDAD_R08_SINTETICO.xlsx` con las 16 hojas
- [ ] 17.3 Verificar que `UNIDADES_ANALISIS` contiene `etapa_alcanzada`
- [ ] 17.4 Verificar que `PROBABILIDADES_JUECES` contiene probabilidades por agente y referencia
- [ ] 17.5 Verificar que `PONDERACION_ENSEMBLE` contiene pesos, probabilidad final y justificación
- [ ] 17.6 Generar el JSON canónico con parámetros, hashes, curvas, réplicas y limitaciones
- [ ] 17.7 Conservar puntos de ROC, PR y vector de réplicas para las figuras
- [ ] 17.8 Generar las 25 gráficas obligatorias desde el JSON
- [ ] 17.9 Verificar que toda figura declara periodo, nivel, N, partición, semilla y naturaleza
- [ ] 17.10 Generar manifiestos y hashes
- [ ] 17.11 Verificar coherencia entre Excel y JSON

## 18. Pruebas

- [ ] 18.1 Pruebas unitarias de cada módulo
- [ ] 18.2 Pruebas estadísticas de las métricas implementadas
- [ ] 18.3 Pruebas adversariales de los supuestos críticos
- [ ] 18.4 Prueba de independencia del oráculo
- [ ] 18.5 Prueba de la guarda temporal
- [ ] 18.6 Prueba del acta del ciego
- [ ] 18.7 Prueba de no conversión de indeterminados en negativos
- [ ] 18.8 Prueba de ausencia de datos personales

## 19. Auditoría adversarial

- [ ] 19.1 Asignar la auditoría a un agente distinto del constructor
- [ ] 19.2 Buscar oráculo circular, etiquetas derivadas y fuga temporal
- [ ] 19.3 Buscar fuga entre entrenamiento y prueba y agrupación incorrecta
- [ ] 19.4 Buscar ponderaciones elegidas con TEST y calibración mal ubicada
- [ ] 19.5 Verificar que CORP está implementado y que PAV no se usa como mejora de AUC
- [ ] 19.6 Verificar que las gráficas proceden del JSON
- [ ] 19.7 Clasificar hallazgos en CRITICO, ALTO, MEDIO, BAJO o SIN_HALLAZGO
- [ ] 19.8 Escribir `AUDITORIA_ADVERSARIAL_R08.md`
- [ ] 19.9 No declarar cierre técnico con un crítico abierto

## 20. Skills y changelog

- [ ] 20.1 Revisar las skills existentes relacionadas
- [ ] 20.2 Actualizar la skill existente en lugar de crear una nueva cuando corresponda
- [ ] 20.3 Registrar versionamiento completo por skill modificada
- [ ] 20.4 Mantener los cambios críticos en `PROPUESTA` o `EN_PRUEBAS`
- [ ] 20.5 Implementar las pruebas de regresión de las 15 lecciones obligatorias
- [ ] 20.6 Verificar que una mejora evita errores anteriores
- [ ] 20.7 Actualizar el changelog con la sección `[R08] Discernimiento sintético`

## 21. Cierre

- [ ] 21.1 Escribir `INFORME_CIENTIFICO_R08_SINTETICO.md` con las 34 secciones
- [ ] 21.2 Verificar la reconciliación automática informe ↔ JSON
- [ ] 21.3 Verificar los 28 criterios de cierre
- [ ] 21.4 Emitir el estado final explícito
- [ ] 21.5 Preparar los archivos para revisión sin ejecutar commit ni push
- [ ] 21.6 Verificar que R01–R07 permanecen intactas
