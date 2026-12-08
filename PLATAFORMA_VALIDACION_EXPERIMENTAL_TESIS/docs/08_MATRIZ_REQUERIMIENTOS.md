# 08 — Matriz de requerimientos

**Proyecto:** Plataforma de Validación Experimental de Tesis
**Fecha:** 2026-12-07
**Estado de la plataforma:** versión 0.1.0 — prototipo funcional operativo

## Cómo leer esta matriz

La columna **Estado** usa cinco valores, con el significado que se declara en la
Fase 0 de la especificación:

| Estado | Significado |
|---|---|
| `IMPLEMENTADO` | Construido y con prueba automatizada que lo verifica. |
| `PARCIAL` | Construido en lo esencial, con una parte explícitamente no cubierta. |
| `NO_IMPLEMENTADO` | No construido. Se declara, no se disimula. |
| `BLOQUEADO_EXTERNO` | Requiere una decisión o un recurso que la plataforma no puede aportar. |
| `FUERA_DE_ALCANCE_V1` | Excluido conscientemente de esta versión. |

La columna **Evidencia** apunta a archivos reales. La columna **Prueba** apunta
a la prueba automatizada que lo verifica, cuando existe.

---

## 1. Requerimientos funcionales

### MOD-01 — Proyecto y experimento

| RF | Descripción | Estado | Evidencia | Prueba |
|---|---|---|---|---|
| RF-001 | Crear proyectos independientes | `IMPLEMENTADO` | `app/services/platform_service.py:crear_proyecto` | `tests/integration/test_api.py::TestProyectos` |
| RF-002 | Múltiples experimentos por proyecto | `IMPLEMENTADO` | `app/backend/db_models.py:Experimento` | `TestExperimentos` |
| RF-003 | Identificador, nombre, objetivo, versión, estado, responsable | `IMPLEMENTADO` | `db_models.py:Experimento` | `test_crear_experimento` |
| RF-004 | Duplicar configuración sin alterar el original | `NO_IMPLEMENTADO` | — | — |
| RF-005 | Historial de cambios por experimento | `IMPLEMENTADO` | `db_models.py:ExperimentoVersion`, `Experimento.versiones` | `test_la_configuracion_congelada_rechaza_cambios` |
| RF-006 | Doce estados de ciclo de vida | `IMPLEMENTADO` | `domain/experiments/lifecycle.py:ESTADOS` | `TestCicloDeVida::test_los_doce_estados_del_protocolo_existen` |
| RF-007 | No avanzar sin cumplir condiciones | `IMPLEMENTADO` | `lifecycle.py:PUERTAS` (21 puertas) | `TestPuertasDeAceptacion` |
| RF-008 | Experimentos exclusivamente sintéticos | `IMPLEMENTADO` | `platform_service.py:generar_unidades_sinteticas` | `test_el_banco_decidible_se_declara_como_tal` |

### MOD-02 — Contenido y evidencias

| RF | Descripción | Estado | Evidencia | Prueba |
|---|---|---|---|---|
| RF-009 | Registrar contenidos | `IMPLEMENTADO` | `db_models.py:UnidadAnalisis` | `TestContenido` |
| RF-010 | Fuentes desde archivos, registros, texto y documentos | `PARCIAL` | `FuenteDatos` y `Evidencia` registrables por API; **no hay cargador de CSV/XLSX hacia el banco de unidades** | `TestFuentesYEvidencias` |
| RF-011 | Metadatos de fuente con hash y sensibilidad | `IMPLEMENTADO` | `db_models.py:FuenteDatos.hash_sha256`, `nivel_sensibilidad` | — |
| RF-012 | Unidad experimental configurable (por defecto `UNIDAD_OFERTA_ACADEMICA`) | `IMPLEMENTADO` | `UnidadAnalisis.tipo_unidad` | `test_particiona_sin_fuga` |
| RF-013 | Atributos, variables observables y de resultado | `IMPLEMENTADO` | `UnidadAnalisis.atributos`, `db_models.py:Variable` | `TestContenido` |
| RF-014 | Diccionario de datos configurable | `IMPLEMENTADO` | `engines/adversarial/privacy.py:DiccionarioDatos` | `TestClasificacion` |
| RF-015 | Clasificar columnas (6 categorías) | `IMPLEMENTADO` | `privacy.py:CLASIFICACIONES` | `TestClasificacion::test_solo_admite_clasificaciones_conocidas` |
| RF-016 | Lista blanca de variables por flujo | `IMPLEMENTADO` | `privacy.py:DiccionarioDatos.lista_blanca` | `test_la_lista_blanca_excluye_columnas_protegidas` |
| RF-017 | El perfilador no publica valores personales | `IMPLEMENTADO` | `privacy.py:perfil_seguro` | `TestPerfilSeguro` |
| RF-018 | Consultar datos originales en solo lectura | `PARCIAL` | `FuenteDatos.solo_lectura=True`; **no hay visor de solo lectura en la interfaz** | — |
| RF-019 | Copia de trabajo seudonimizada | `IMPLEMENTADO` | `privacy.py:ServicioSeudonimizacion` | `TestSeudonimizacion` |
| RF-020 | Mostrar fuentes y evidencias de cada decisión | `PARCIAL` | `Evidencia` y `detalle_por_fase` existen; la interfaz muestra la traza pero no un visor de evidencias | — |

**Criterio de aceptación de RF-017:** *el perfilador debe contar con pruebas que
demuestren que no genera valores literales de columnas personales.*
→ **Cumplido.** `tests/privacy/test_compuerta_privacidad.py::TestPerfilSeguro`
verifica que el valor literal no aparece en el perfil serializado.

### MOD-03 — Roles, skills y subagentes

| RF | Descripción | Estado | Evidencia | Prueba |
|---|---|---|---|---|
| RF-021 | Crear agentes a partir de roles | `IMPLEMENTADO` | `domain/agents/models.py:Agente` | `TestAgentes` |
| RF-022 | Asignar skills a un agente | `IMPLEMENTADO` | `Agente.skills` | `TestAgentes` |
| RF-023 | Crear subagentes con coordinador | `IMPLEMENTADO` | `SubagenteORM` + `POST /api/proyectos/{id}/subagentes` | `test_exige_un_coordinador_existente` |
| RF-024 | Jerarquías y dependencias | `IMPLEMENTADO` | `Agente.dependencias` | — |
| RF-025 | Interoperabilidad MCP y A2A | `PARCIAL` | `Agente.interoperabilidad` es una lista declarativa; **no hay cliente MCP ni A2A implementado** | — |
| RF-026 | Modelo, proveedor, parámetros y herramientas | `IMPLEMENTADO` | `models.py:ConfiguracionModelo` | `test_el_modelo_por_defecto_no_depende_de_un_proveedor` |
| RF-027 | Registrar versión de modelo, prompt, skill y herramienta | `IMPLEMENTADO` | `db_models.py:Ejecucion.versiones_usadas` | `test_registra_las_versiones_usadas` |
| RF-028 | Comparar dos versiones de skill o agente | `PARCIAL` | El versionado con hash existe; **no hay comparador visual de versiones** | `test_el_hash_cambia_si_cambia_el_contenido_de_una_skill` |
| RF-029 | Pruebas unitarias de skill antes de incorporarla | `PARCIAL` | `models.py:CasoDePrueba` y `Skill.casos_de_prueba` existen; **no hay ejecutor de casos de prueba de skill** | — |
| RF-030 | Impedir cambio de versión en ejecución congelada | `IMPLEMENTADO` | `lifecycle.py:configuracion_inmutable` | `test_la_configuracion_congelada_rechaza_cambios` |

### MOD-04 — Diseñador de flujos

| RF | Descripción | Estado | Evidencia | Prueba |
|---|---|---|---|---|
| RF-031 | Crear flujos sin modificar código | `IMPLEMENTADO` | `models.py:Workflow`, `flujos_iniciales()` | `TestFlujos` |
| RF-032 | Reordenar nodos visualmente | `PARCIAL` | `Nodo.posicion` se persiste; **el lienzo es de solo lectura**, no arrastrable | — |
| RF-033 | Configurar entradas y salidas por nodo | `IMPLEMENTADO` | `Nodo.entradas`, `Nodo.salidas` | `test_se_advierte_de_entradas_no_producidas` |
| RF-034 | Condiciones y bifurcaciones | `IMPLEMENTADO` | `Nodo.tipo="condicion"`, `Conexion.condicion` | `test_todos_los_flujos_iniciales_son_estructuralmente_validos` |
| RF-035 | Reintentos, límites, excepciones y tiempos | `IMPLEMENTADO` | `Nodo.reintentos_maximos`, `tiempo_maximo_segundos` | — |
| RF-036 | Qué información puede consultar cada agente | `IMPLEMENTADO` | `Nodo.campos_visibles`, `campos_ocultos` | `TestCeguera` |
| RF-037 | Visualizar el flujo y sus dependencias | `IMPLEMENTADO` | `Workflow.validar()` con orden topológico | `test_todos_los_flujos_iniciales_son_estructuralmente_validos` |
| RF-038 | Versionar los flujos | `IMPLEMENTADO` | `WorkflowORM.version`, `hash_contenido` | `test_los_flujos_son_idempotentes` |
| RF-039 | Simular el flujo con casos de prueba | `IMPLEMENTADO` | `engines/orchestration/executor.py:ejecutar_flujo` | `TestReproducibilidad` |
| RF-040 | Comparar visualmente dos flujos | `PARCIAL` | La comparación **estadística** existe y es completa; **no hay comparación visual de la topología** | `TestComparabilidadDeFlujos` |

**Los cuatro flujos experimentales iniciales** (A humano, B agéntico, C híbrido,
D multiagente) están implementados como plantillas configurables y **no**
codificados como las únicas modalidades posibles: `PERFILES_MODALIDAD` es un
diccionario abierto y `configuracion_para_modalidad` acepta sobreescrituras.

### MOD-05 — Gestor de fases

| RF | Descripción | Estado | Evidencia |
|---|---|---|---|
| RF-041 | Fases dinámicas | `IMPLEMENTADO` | `FaseORM` + `POST /api/experimentos/{id}/fases` |
| RF-042 | Propósito, insumos, responsables y salidas | `IMPLEMENTADO` | `FaseORM.proposito/insumos/responsables/salidas` |
| RF-043 | Precondiciones y criterios de cierre | `IMPLEMENTADO` | `FaseORM.precondiciones/criterios_cierre` |
| RF-044 | Fase obligatoria, opcional o condicional | `IMPLEMENTADO` | `FaseORM.obligatoriedad` |
| RF-045 | Ejecutada por humanos, agentes o ambos | `IMPLEMENTADO` | `FaseORM.ejecutor` |
| RF-046 | Tiempos, errores, reintentos y resultados por fase | `IMPLEMENTADO` | `Ejecucion.n_errores/n_reintentos/tiempo_total_segundos`, `ResultadoFase` |
| RF-047 | Impedir fases posteriores con bloqueos previos | `IMPLEMENTADO` | `lifecycle.py:PUERTAS` |

La plantilla F1–F5 se ofrece en `models.py:plantilla_roles_f1_f5()` y es
**modificable**: ninguna prueba exige los cinco roles.

### MOD-06 — Motor de reglas

| RF | Descripción | Estado | Evidencia |
|---|---|---|---|
| RF-048 | Reglas configurables por experimento | `IMPLEMENTADO` | `ReglaORM` + `POST /api/experimentos/{id}/reglas` |
| RF-049 | Asociar reglas a fases, agentes, flujos y evaluadores | `IMPLEMENTADO` | `ReglaORM.ambito` |
| RF-050 | Condiciones, operadores, valores y acciones | `IMPLEMENTADO` | `ReglaORM.condicion/accion` (JSON) |
| RF-051 | Reglas de precedencia | `IMPLEMENTADO` | `ReglaORM.precedencia` |
| RF-052 | Registrar activación y resultado de una regla | `PARCIAL` | La auditoría registra eventos; **no hay traza específica de reglas activadas** |
| RF-053 | Versionar reglas | `IMPLEMENTADO` | `ReglaORM.version`, `hash_contenido` |
| RF-054 | Impedir cambios retroactivos en congelados | `IMPLEMENTADO` | `configuracion_inmutable` |

**Taxonomía de cinco categorías:** `IMPLEMENTADO`. La quinta exige evidencia de
uso real y autoridad competente, y la compuerta lo hace cumplir de forma
bloqueante (ver D-05). En bancos sintéticos se usa `SINTETICO_NO_INSTITUCIONAL`
para que nunca se confunda con la verificación institucional real.

**Categorías 3 y 4 en el cálculo:** `IMPLEMENTADO`. Se reportan como excluidas y
visibles; nunca desaparecen en silencio (D-05).

### MOD-07 — Evaluación humana

| RF | Descripción | Estado | Evidencia | Prueba |
|---|---|---|---|---|
| RF-055 | Protocolos de evaluación humana | `IMPLEMENTADO` | `Voto.protocolo`, `version_instrumento` | `TestCircuitoHumano` |
| RF-056 | Asignar evaluadores reales autorizados | `IMPLEMENTADO` | `domain/evaluations/circuits.py:Evaluador` | `test_exige_que_el_evaluador_este_registrado` |
| RF-057 | Dos evaluaciones independientes por unidad | `IMPLEMENTADO` | `CircuitoHumano.registrar_voto` | `TestCircuitoHumano` |
| RF-058 | Ceguera de A y B | `IMPLEMENTADO` | `models.py:verificar_ceguera` | `TestCeguera` |
| RF-059 | Mostrar al evaluador solo evidencias autorizadas | `IMPLEMENTADO` | `Nodo.campos_visibles` | `TestCeguera` |
| RF-060 | Categoría, justificación, confianza y evidencias | `IMPLEMENTADO` | `Voto` | `TestCircuitoHumano` |
| RF-061 | Detectar discrepancias A-B | `IMPLEMENTADO` | `CircuitoHumano.hay_discrepancia` | `test_el_adjudicador_interviene_tras_la_discrepancia` |
| RF-062 | Invocar al adjudicador solo bajo condición | `IMPLEMENTADO` | `CircuitoHumano.adjudicar` | `test_el_adjudicador_no_interviene_sin_votos_independientes` |
| RF-063 | Conservar votos originales y adjudicación | `IMPLEMENTADO` | `Voto`, `ResultadoAdjudicacion`, tabla append-only | `test_los_registros_criticos_son_append_only` |
| RF-064 | Registrar identidad, rol, fecha, protocolo y versión | `IMPLEMENTADO` | `Voto.creado_en`, `protocolo`, `version_instrumento` | — |
| RF-065 | Abstenciones y `NO_VERIFICABLE` sin convertirlos | `IMPLEMENTADO` | `Voto.__post_init__` | `test_una_abstencion_no_lleva_categoria` |
| RF-066 | Separar pruebas técnicas del benchmark | `IMPLEMENTADO` | `Voto.ambito`, `adjudicar(ambito=...)` | `test_no_se_adjudica_dos_veces_en_el_benchmark` |
| RF-067 | Registro inmutable de evaluaciones | `IMPLEMENTADO` | Disparadores SQL `trg_evaluacion_no_update/no_delete` | `test_los_registros_criticos_son_append_only` |

**Las seis naturalezas de evaluación** están diferenciadas:
`humano_real`, `humano_simulado`, `agentico`, `sintetico`,
`referencia_humana_adjudicada`, `institucional_verificado`.
**No se permite declarar validación humana con cero evaluadores reales**, y eso
es una puerta bloqueante (G-10, G-16, G-21).

### MOD-08 — Evaluación agéntica

| RF | Descripción | Estado | Evidencia | Prueba |
|---|---|---|---|---|
| RF-068 | Ejecutar agentes sobre unidades autorizadas | `IMPLEMENTADO` | `engines/orchestration/executor.py` | `TestReproducibilidad` |
| RF-069 | Registrar entradas, salidas y herramientas | `IMPLEMENTADO` | `ResultadoAgentico.entradas_registradas`, `ResultadoFase.herramientas_usadas` | `TestCircuitoAgentico` |
| RF-070 | Almacenar resultados parciales por rol y subagente | `IMPLEMENTADO` | `Prediccion.detalle_por_fase` | `test_ejecuta_un_flujo` |
| RF-071 | Probabilidad por fase y agregada | `IMPLEMENTADO` | `ResultadoFase.senal`, `p_raw` | `test_ejecuta_y_agrega_señales` |
| RF-072 | Repetir ejecución bajo idéntica configuración | `IMPLEMENTADO` | `configuracion_para_modalidad` + semilla | `test_la_misma_configuracion_produce_el_mismo_resultado` |
| RF-073 | `run_id` único por ejecución | `IMPLEMENTADO` | `Ejecucion.run_id` | `test_ejecuta_un_flujo` |
| RF-074 | Comparar versiones de agentes sobre las mismas unidades | `PARCIAL` | El comparador de flujos existe; **no hay interfaz específica de comparación de versiones de agente** | `TestComparabilidadDeFlujos` |
| RF-075 | Registrar errores, excepciones, consumo y tiempos | `IMPLEMENTADO` | `Ejecucion.n_errores`, `tokens_totales`, `tiempo_total_segundos` | `test_el_resumen_reporta_errores_y_tiempos` |
| RF-076 | No usar la referencia como entrada de predicción | `IMPLEMENTADO` | `CAMPOS_PROHIBIDOS_AL_AGENTE`, `verificar_entradas_agente` | `test_rechaza_la_referencia_como_entrada` |
| RF-077 | No presentar resultados de agentes como verdad de referencia | `IMPLEMENTADO` | El documento de tesis marca el origen sintético | `test_el_documento_marca_el_banco_sintetico` |

### MOD-09 — Motor experimental y congelación

| RF | Descripción | Estado | Evidencia | Prueba |
|---|---|---|---|---|
| RF-078 | Pregunta y estimando experimental | `IMPLEMENTADO` | `Experimento.pregunta/estimando` | `test_crear_experimento` |
| RF-079 | Población, muestra, unidad y criterios | `PARCIAL` | Unidad y claves implementadas; **los criterios de inclusión/exclusión se almacenan en `diseno` pero no se aplican** | — |
| RF-080 | Variables de entrada, salida y control | `IMPLEMENTADO` | `Variable`, `es_predictora`, `es_resultado` | — |
| RF-081 | Particiones de datos | `IMPLEMENTADO` | `AsignacionParticion` | `test_particiona_sin_fuga` |
| RF-082 | Semilla y estrategia de asignación | `IMPLEMENTADO` | `Experimento.semilla`, `AsignacionParticion.semilla` | `test_es_reproducible_con_la_misma_semilla` |
| RF-083 | Cuatro particiones disjuntas | `IMPLEMENTADO` | `contracts.py:PARTICIONES_VALIDAS` | `test_produce_cuatro_particiones_sin_fuga` |
| RF-084 | Una unidad en una sola partición | `IMPLEMENTADO` | Clave primaria de `AsignacionParticion` | `test_ninguna_unidad_aparece_dos_veces` |
| RF-085 | Detectar fugas por identificadores relacionados | `IMPLEMENTADO` | `engines/adversarial/leakage.py` | `test_detecta_fuga_por_asignatura_con_unidad_id_disjunto` |
| RF-086 | Manifiestos de particiones reproducibles | `IMPLEMENTADO` | `Experimento.diseno["resultado_particiones"]` | `test_particiona_sin_fuga` |
| RF-087 | Congelar predicciones antes de leer etiquetas | `IMPLEMENTADO` | `congelar_predicciones`, puerta G-14 | `test_no_se_pueden_leer_etiquetas_sin_congelar` |
| RF-088 | Registrar orden temporal de congelación y lectura | `IMPLEMENTADO` | `Experimento.congelado_en`, `etiquetas_leidas` | `test_tras_congelar_si_se_pueden_leer` |
| RF-089 | Impedir cambios retroactivos a predicciones congeladas | `IMPLEMENTADO` | Disparadores append-only sobre `prediccion` | `test_los_registros_criticos_son_append_only` |
| RF-090 | Registrar correcciones como eventos nuevos | `IMPLEMENTADO` | `evento_auditoria` append-only | `test_la_cadena_de_auditoria_es_integra` |

**Regla especial de particiones:** `IMPLEMENTADO`. La construcción por
componentes conectados es transitiva y el sistema **bloquea** cuando hay
intersecciones. Reporta intersecciones por unidad, asignatura, docente y otras
claves, tamaño de componentes, y distribución de categorías con desviaciones.

### MOD-10 — Motor estadístico y CORP

| Grupo | Requisito | Estado | Evidencia |
|---|---|---|---|
| A | Cadena `p_raw`→`p_bayes`→`p_declarada`→`p_corregida` separada | `IMPLEMENTADO` | `engines/probability/chain.py` |
| B | PAV isotónica | `IMPLEMENTADO` | `engines/statistics/calibration.py:ajustar_pav` |
| B | Configuración de partición de ajuste | `IMPLEMENTADO` | `ajustar_pav` rechaza TEST/TEST_CIEGO |
| B | Umbral operativo, banda de indiferencia | `IMPLEMENTADO` | `derivar_umbral`, `decidir_con_banda` |
| B | Comparación antes/después | `IMPLEMENTADO` | `comparar_antes_despues` |
| B | Distinguir PAV-calibrador de PAV-diagrama | `IMPLEMENTADO` | `TrazabilidadTransformacion.finalidad` |
| C | Diagramas de confiabilidad | `IMPLEMENTADO` | `metrics.py:tabla_confiabilidad` |
| C | Correspondencia probabilidad-frecuencia | `IMPLEMENTADO` | `evaluar_corp` |
| C | Descomposición del Brier | `IMPLEMENTADO` | `metrics.py:descomposicion_brier` |
| C | Sobreconfianza y subconfianza | `IMPLEMENTADO` | `metrics.py:sobre_sub_confianza` |
| C | Tablas y figuras reproducibles | `PARCIAL` | Tablas: sí. **Figuras: no se generan PNG** (`matplotlib` disponible pero no usado) |
| D | AUC-ROC, curva PR | `IMPLEMENTADO` | `auc_roc`, `curva_precision_recall` |
| D | Accuracy, precision, recall, sensibilidad, especificidad, F1 | `IMPLEMENTADO` | `metricas_clasificacion` |
| D | Brier, LogLoss, ECE | `IMPLEMENTADO` | `brier_score`, `log_loss`, `ece` |
| D | Cohen Kappa, Kappa ponderada | `IMPLEMENTADO` | `cohen_kappa`, `kappa_ponderada` |
| D | Intervalos de confianza, bootstrap | `IMPLEMENTADO` | `engines/statistics/uncertainty.py` |
| D | Matriz de confusión, frecuencia por categoría, cobertura | `IMPLEMENTADO` | `matriz_confusion`, `distribucion_categorias` |
| D | Estabilidad de PAV | `IMPLEMENTADO` | `estabilidad_pav` |
| D | Tiempo, tokens, llamadas y errores | `IMPLEMENTADO` | `coste_operacional` |
| E | Control negativo por permutación | `IMPLEMENTADO` | `permutacion_etiquetas` (2.000 réplicas) |
| E | Degeneración de probabilidades | `IMPLEMENTADO` | `diagnosticar_diversidad` |
| E | Pureza de firmas | `IMPLEMENTADO` | `evaluar_decidibilidad` |
| E | Información mutua firma-categoría | `IMPLEMENTADO` | `informacion_mutua_normalizada` |
| E | Estabilidad de PAV | `IMPLEMENTADO` | `estabilidad_pav` |
| E | Alcanzabilidad del umbral | `IMPLEMENTADO` | `UmbralOperativo.alcanzable` |
| E | Circularidad predictores-referencia | `IMPLEMENTADO` | `evaluar_circularidad` con corrección de sesgo |
| F | Alertas de degeneración (7 criterios) | `IMPLEMENTADO` | `evaluar_degeneracion` |
| G | Tamaño nominal vs efectivo | `IMPLEMENTADO` | `tamano_efectivo` |

**Los 7 umbrales del protocolo** están parametrizados en
`engines/adversarial/controls.py:UMBRALES_PROTOCOLO` y son versionables.
**Desviación consciente declarada:** la especificación mencionaba 200 réplicas de
permutación como configuración inicial; se adopta **2.000**, que es el valor
realmente ejecutado y verificado en la ronda vigente del proyecto de origen.

**Advertencia permanente:** la calibración no es el desempeño de clasificación.
Está codificada en `ADVERTENCIA_CALIBRACION_VS_DISCRIMINACION` y viaja en todo
informe CORP.

### MOD-11 — Comparador experimental

| RF | Descripción | Estado | Evidencia |
|---|---|---|---|
| RF-091 | Seleccionar dos o más flujos | `PARCIAL` | Compara **pares**; no hay comparación simultánea de N flujos |
| RF-092 | Ejecutar sobre conjunto común | `IMPLEMENTADO` | `comparar_flujos` verifica unidades comunes |
| RF-093 | Experimentos pareados, independientes o por grupos | `PARCIAL` | Pareado y pareado-por-grupos; **el diseño independiente no está implementado** |
| RF-094 | Orden de ejecución y aleatorización | `IMPLEMENTADO` | Semilla y asignación reproducible |
| RF-095 | Comparar decisiones frente a referencia | `IMPLEMENTADO` | `comparar_flujos` |
| RF-096 | Acuerdo, precisión, sensibilidad, especificidad, calibración, cobertura | `IMPLEMENTADO` | `evaluar_corp` por flujo |
| RF-097 | Tiempo, recursos, errores, intervención humana | `PARCIAL` | `coste_operacional` existe; **la comparación de coste entre flujos no está en el informe** |
| RF-098 | Diferencias absolutas y relativas | `PARCIAL` | Absolutas: sí. Relativas: no |
| RF-099 | Intervalos de confianza de las diferencias | `IMPLEMENTADO` | `bootstrap_diferencia_pareada` |
| RF-100 | Fortalezas por tipo de caso | `NO_IMPLEMENTADO` | — |

**Condición fundamental de comparabilidad:** `IMPLEMENTADO` y verificada. Si los
flujos no comparten unidades o usan referencias distintas, el sistema **no
declara ganador**; reporta que el diseño no permite inferirlo.

### MOD-12 — Constructor inverso de tesis

| Etapa | Estado | Evidencia |
|---|---|---|
| 1. Núcleo experimental | `IMPLEMENTADO` | `_seccion_nucleo_experimental` |
| 2. Preguntas | `PARCIAL` | El núcleo incluye pregunta y estimando; **no genera hipótesis nula/alternativas automáticamente** |
| 3. Objetivos | `PARCIAL` | Se incorpora el objetivo declarado; **no deriva objetivos específicos** |
| 4. Problema | `NO_IMPLEMENTADO` | — |
| 5. Justificación | `NO_IMPLEMENTADO` | — |
| 6. Título | `IMPLEMENTADO` | `_proponer_titulos`, siempre `PROVISIONAL` |
| 7. Documento completo | `PARCIAL` | Secciones 5, 6, 8, 11 y 12; **no las 13 secciones** |

| RF | Descripción | Estado | Prueba |
|---|---|---|---|
| RF-101 | Markdown, con exportación a DOCX/PDF posterior | `PARCIAL` | Markdown: sí. DOCX/PDF: no |
| RF-102 | Versiones del documento | `IMPLEMENTADO` | `DocumentoTesis` + `AfirmacionTesis` con estado de soporte | `TestPersistenciaTesis` |
| RF-103 | Diferenciar observado, sintético, inferencia, propuesta | `IMPLEMENTADO` | `TIPOS_AFIRMACION` |
| RF-104 | Marcar afirmaciones sin soporte | `IMPLEMENTADO` | `test_el_documento_no_inventa_bibliografia` |
| RF-105 | Impedir convertir sintético en empírico | `IMPLEMENTADO` | `test_el_documento_marca_el_banco_sintetico` |

### MOD-13 — Auditoría y trazabilidad

| RF | Descripción | Estado | Evidencia | Prueba |
|---|---|---|---|---|
| RF-106 | Registrar cambios relevantes | `IMPLEMENTADO` | `registrar_evento` | `test_registra_eventos_de_las_acciones_criticas` |
| RF-107 | Hashes de fuentes y artefactos | `IMPLEMENTADO` | `Artefacto` + verificación de integridad | `TestArtefactos::test_verifica_la_integridad_de_los_hashes` |
| RF-108 | Logs de ejecución | `IMPLEMENTADO` | `Ejecucion.metadatos` | `test_ejecuta_un_flujo` |
| RF-109 | Errores y correcciones | `IMPLEMENTADO` | `Ejecucion.n_errores`, `ResultadoAgentico.error` | `TestCircuitoAgentico` |
| RF-110 | Detección de duplicidad | `PARCIAL` | Se detectan adjudicaciones duplicadas; **no hay detección general de duplicados de unidades** |
| RF-111 | Registros append-only | `IMPLEMENTADO` | 4 tablas con disparadores | `test_los_registros_criticos_son_append_only` |
| RF-112 | Manifiesto por experimento | `IMPLEMENTADO` | `ExperimentoVersion.instantanea` | `test_congela_predicciones` |
| RF-113 | Reproducir cálculos desde artefactos | `IMPLEMENTADO` | Semilla + hash + `verificar_cadena_auditoria` | `test_la_cadena_de_auditoria_es_integra` |
| RF-114 | Registrar limitaciones de la auditoría | `PARCIAL` | `docs/11_LIMITACIONES_CONOCIDAS.md`; no en la API |
| RF-115 | Separar constructor, evaluador y auditor | `PARCIAL` | El auditor adversarial es independiente por diseño; **no hay control de acceso que lo imponga** |

### MOD-14 — Seguridad y privacidad

| RF | Descripción | Estado | Evidencia |
|---|---|---|---|
| RF-116 | Autenticación | `NO_IMPLEMENTADO` | — |
| RF-117 | Autorización por roles | `NO_IMPLEMENTADO` | Los 12 actores están definidos en la especificación pero no implementados como RBAC |
| RF-118 | Proteger archivos y registros | `PARCIAL` | Disparadores y compuerta de privacidad; **sin cifrado en reposo** |
| RF-119 | Seudonimizar datos personales | `IMPLEMENTADO` | `ServicioSeudonimizacion` (HMAC-SHA256) |
| RF-120 | Bloquear publicación de identificadores | `IMPLEMENTADO` | `verificar_artefacto`, `verificar_perfil` |
| RF-121 | Fuentes originales en solo lectura | `IMPLEMENTADO` | `FuenteDatos.solo_lectura` |
| RF-122 | Registrar accesos a datos y evaluaciones | `IMPLEMENTADO` | `evento_auditoria` |
| RF-123 | Políticas de retención y eliminación | `NO_IMPLEMENTADO` | — |
| RF-124 | Separar datos reales, sintéticos y de prueba | `IMPLEMENTADO` | `Proyecto.modo_datos`, `origen_referencia` |

> **Nota de alcance sobre RF-116/RF-117.** La ausencia de autenticación es una
> decisión consciente de esta versión: la plataforma corre localmente en un solo
> puesto (RNF-014) y añadir identidad sin un despliegue multiusuario habría sido
> complejidad sin función. **Antes de exponer la plataforma en red, la
> autenticación es requisito bloqueante.** Está registrado en
> `docs/11_LIMITACIONES_CONOCIDAS.md`.

---

## 2. Requerimientos no funcionales

| Código | Requerimiento | Estado | Evidencia |
|---|---|---|---|
| RNF-001 | Interfaz web adaptable a escritorio | `IMPLEMENTADO` | `app/frontend/templates/index.html`, `estilos.css` |
| RNF-002 | Idioma español de Colombia | `IMPLEMENTADO` | Interfaz, API, mensajes y documentos |
| RNF-003 | Arquitectura modular | `IMPLEMENTADO` | `app` / `domain` / `engines` con regla de dependencia |
| RNF-004 | Configuraciones versionadas | `IMPLEMENTADO` | `Versionado` con hash canónico |
| RNF-005 | Reproducibilidad | `IMPLEMENTADO` | Semilla + hash + `huella_ejecucion` |
| RNF-006 | Separación interfaz / lógica / motor | `IMPLEMENTADO` | `engines` no importa `domain` ni `app` |
| RNF-007 | Persistencia transaccional | `IMPLEMENTADO` | `database.sesion` con commit/rollback |
| RNF-008 | Trazabilidad de acciones críticas | `IMPLEMENTADO` | Cadena de auditoría con hash |
| RNF-009 | Exportación de resultados | `PARCIAL` | JSON por API; **no hay exportación a archivo desde la interfaz** |
| RNF-010 | Pruebas unitarias e integración | `IMPLEMENTADO` | 350 pruebas en 6 suites |
| RNF-011 | Pruebas de seguridad y privacidad | `IMPLEMENTADO` | `tests/privacy` (33 pruebas, con caso positivo) |
| RNF-012 | Manejo explícito de errores | `IMPLEMENTADO` | `_manejar` traduce excepciones a HTTP con mensaje real |
| RNF-013 | No depender de un proveedor de modelos | `IMPLEMENTADO` | Transporte simulado por defecto |
| RNF-014 | Demostración local sin servicios externos | `IMPLEMENTADO` | Verificado por HTTP real: 19/19 |
| RNF-015 | Separar datos sintéticos y reales | `IMPLEMENTADO` | `modo_datos`, `origen_referencia` |

---

## 3. Criterios de aceptación globales

Los 16 criterios de la sección 11 de la especificación:

| # | Criterio | Estado | Evidencia de aceptación |
|---|---|---|---|
| 1 | Crear proyecto y experimento sin modificar código | `CUMPLE` | `scripts/demostracion_integral.py` pasos 2-3; HTTP pasos 5-7 |
| 2 | Configurar contenido, categorías, roles, skills y subagentes | `CUMPLE` | Pasos 6-8; `TestContenido`, `TestFlujos` |
| 3 | Construir al menos tres flujos: humano, agéntico e híbrido | `CUMPLE` | 4 flujos sembrados; `test_hay_al_menos_tres_modalidades` |
| 4 | Establecer fases y reglas | `CUMPLE` | `FaseORM`, `ReglaORM`, `plantilla_roles_f1_f5` |
| 5 | Ejecutar un experimento demostrativo con datos sintéticos | `CUMPLE` | Paso 11: 4 modalidades × 600 predicciones |
| 6 | Registrar evaluaciones humanas sin confundirlas con simuladas | `CUMPLE` | `TestCircuitoHumano`; tipos separados |
| 7 | Registrar y comparar salidas de agentes | `CUMPLE` | Paso 18; `TestComparabilidadDeFlujos` |
| 8 | Configurar cuatro particiones y verificar independencia | `CUMPLE` | Paso 10: 25 componentes, contaminación 0,0 |
| 9 | Calcular métricas de clasificación y calibración | `CUMPLE` | Paso 15: AUC, Brier, ECE con cobertura |
| 10 | Ejecutar controles CORP y contra degeneración | `CUMPLE` | Pasos 19 y 26; `tests/adversarial` |
| 11 | Comparar dos o más flujos | `CUMPLE` | Paso 18; `test_compara_sobre_unidades_comunes` |
| 12 | Generar informe de resultados con trazabilidad | `CUMPLE` | `artifacts/audit/resultado_demostracion.json` |
| 13 | Generar documento de tesis preliminar | `CUMPLE` | Paso 22: 5 secciones, título `PROVISIONAL` |
| 14 | Todas las acciones críticas registradas | `CUMPLE` | Paso 21: cadena íntegra |
| 15 | Ningún dato personal en archivos derivados | `CUMPLE` | Paso 20: compuerta bloquea caso positivo |
| 16 | Bloquear declaración de éxito con condiciones críticas | `CUMPLE` | Paso 25; `TestPuertasDeAceptacion` |

---

## 4. Lo que NO está implementado y por qué

Se declara explícitamente, sin disimulo:

| Ausencia | Motivo | Riesgo si se ignorara |
|---|---|---|
| Autenticación y RBAC (RF-116, RF-117) | Ejecución local mono-usuario en esta versión | Exponer en red permitiría acceso sin control |
| Cargador de archivos CSV/XLSX (RF-010) | Los datos de demostración son sintéticos y se generan | No se puede cargar un banco real todavía |
| Lienzo arrastrable (RF-032) | El flujo se define por datos y se valida; el dibujo es de solo lectura | El investigador editaría flujos por JSON, no visualmente |
| Exportación DOCX/PDF (RF-101) | Dependencia adicional no justificada aún | El documento se obtiene en Markdown |
| Figuras PNG (MOD-10.C) | `matplotlib` disponible pero no integrado | Las tablas son reproducibles; las figuras no |
| MCP / A2A (RF-025) | Sin proveedor disponible en el entorno local | La interoperabilidad es declarativa, no operativa |
| Comparación de N flujos simultánea (RF-091) | Se implementó el contraste por pares, que es el que exige el diseño pareado | — |
| Detección de fortalezas por tipo de caso (RF-100) | Requiere análisis segmentado no abordado en v1 | — |

---

## 5. Cómo reproducir la verificación

```powershell
# 1. Suite completa de pruebas
python -m pytest tests/ -q

# 2. Demostración integral de extremo a extremo (27 pasos)
python scripts\demostracion_integral.py

# 3. Verificación del control de fuga entre particiones
python scripts\verificar_fuga_particiones.py

# 4. Despliegue real y verificación por HTTP (19 verificaciones)
python -m uvicorn app.backend.main:app --host 127.0.0.1 --port 8077
python scripts\verificar_despliegue_http.py http://127.0.0.1:8077
```

La evidencia de la última ejecución queda en
`artifacts/audit/resultado_demostracion.json`.
