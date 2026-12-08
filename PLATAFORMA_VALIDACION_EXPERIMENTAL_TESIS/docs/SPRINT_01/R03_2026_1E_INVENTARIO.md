# Inventario de artefactos — R03 2026-1E

> Documento **generado** por `scripts/generar_inventario_r03.py` a partir del
> adaptador de lectura. No se redacta a mano: así el inventario y la interfaz dicen
> necesariamente lo mismo.

**Generado:** 2026-12-08T14:17:51.984225+00:00

## 1. Identificación del experimento

| Propiedad | Valor verificado |
|---|---|
| Identificador de corrida | `SPRINT_03_SIMULACION_CORP_2026-1E_R02` |
| Periodo | `2026-1E` |
| Origen del escenario | `DEMO_SINTETICA_CONTROLADA` |
| Modo de acceso | `SOLO_LECTURA` |
| Ruta de origen | `D:\Proyectos\TesisGradosAutonomiaAgentesInteligenciaArtificial_V8\BATCH3_1_ACTUALIZACION_V2\SPRINT_03_SIMULACION_CORP_2026-1E_R02` |
| Documento del manifiesto | `MANIFIESTO_INTEGRIDAD_R02` v`1.0` |
| Fecha del manifiesto | `2026-12-08T03:41:38.875395+00:00` |
| Entorno declarado | `SIMULADO` |
| Nivel de verificación | `CON_DISCREPANCIAS` |

### Cómo se confirmó la identidad

La identificación **no** se apoya en el nombre de la carpeta. Se exige la conjunción
de estas condiciones, y basta con que una falle para rechazar el candidato:

| Condición | Esperado | Observado | ¿Cumple? |
|---|---|---|---|
| `id_corrida` | `SPRINT_03_SIMULACION_CORP_2026-1E_R02` | `SPRINT_03_SIMULACION_CORP_2026-1E_R02` | sí |
| `origen_escenario` | `DEMO_SINTETICA_CONTROLADA` | `DEMO_SINTETICA_CONTROLADA` | sí |
| `periodo_en_fuente_estructural` | `2026-1E` | `2026-1E` | sí |
| `periodo_en_ficha_tecnica` | `2026-1E` | `2026-1E` | sí |
| `periodo_declarado_en_la_ruta` | `2026-1E` | `2026-1E` | sí |
| `artefactos_esenciales` | `3` | `06_ESTADISTICA/RESULTADOS_METRICAS_R02.json=True, 06_ESTADISTICA/RESULTADOS_CORP_R02.json=True, MANIFIESTO_INTEGRIDAD_R02.json=True` | sí |

> **Por qué esta comprobación es una puerta y no una advertencia.** En disco existen
> rutas como `SPRINT_03_SIMULACION_CORP_2026-1S_R03`: contienen `R03` y **no** son este
> experimento, porque su periodo es 2026-1S. Identificar por coincidencia de nombre
> habría mostrado cifras de otra ronda bajo el rótulo de 2026-1E.

## 2. Resumen del inventario

| Métrica | Valor |
|---|---:|
| Artefactos declarados en el manifiesto | 77 |
| Verificados (hash coincide) | 74 |
| Alterados (hash no coincide) | 2 |
| No reproducibles por construcción | 1 |
| Ausentes | 0 |
| Peso total | 57.814.726 bytes (55.14 MB) |
| Artefactos esenciales presentes | 3 de 3 |

### Distribución por tipo

| Tipo | Archivos | Bytes |
|---|---:|---:|
| `base_de_datos` | 1 | 10.510.336 |
| `codigo` | 25 | 638.728 |
| `csv` | 3 | 366.505 |
| `dashboard` | 1 | 9.769 |
| `figura` | 8 | 797.574 |
| `json` | 30 | 27.695.130 |
| `jsonl` | 6 | 17.760.321 |
| `markdown` | 3 | 36.363 |

## 3. Artefactos esenciales

La ausencia de cualquiera de estos tres impide declarar el experimento disponible:

- `06_ESTADISTICA/RESULTADOS_METRICAS_R02.json` — `VERIFICADO`
- `06_ESTADISTICA/RESULTADOS_CORP_R02.json` — `VERIFICADO`
- `MANIFIESTO_INTEGRIDAD_R02.json` — `NO_REPRODUCIBLE`

## 4. Hallazgo de integridad: dos artefactos alterados

La verificación de hashes **detectó dos artefactos cuyo hash no coincide** con el
declarado en el manifiesto. Se declaran; no se ocultan y no se corrigen, porque
corregirlos exigiría escribir en el origen, que está prohibido.

| Artefacto | SHA-256 declarado | SHA-256 real |
|---|---|---|
| `RESULTADOS_PRUEBAS_R02.json` | `f0344cabe5b04f4a6479…` | `ce7c436a268e9ac5e9f0…` |
| `10_PRUEBAS/RESULTADOS_PRUEBAS_SUBAGENTE_3_R02.json` | `207e2be2c2564d370b8b…` | `1cd13e52a66d9cbb6445…` |

**Causa determinada por medición:** los archivos fueron escritos **después** de
que el manifiesto los sellara. Las marcas de tiempo lo demuestran:

| Artefacto | Fecha de modificación (UTC) |
|---|---|
| `RESULTADOS_PRUEBAS_R02.json` | `2026-12-08 03:41:45` |
| `10_PRUEBAS/RESULTADOS_PRUEBAS_SUBAGENTE_3_R02.json` | `2026-12-08 03:41:44` |
| `MANIFIESTO_INTEGRIDAD_R02.json` (sella) | `2026-12-08 03:41:38` |

Es un **defecto heredado del experimento de origen**, no del Sprint 01: la
plataforma no ha escrito en el árbol de origen y la prueba automática
`test_p12_la_ingesta_no_modifica_el_origen` lo demuestra recalculando los 77 hashes
antes y después de una ingesta completa.

### Paradoja de autorreferencia del manifiesto

El manifiesto `MANIFIESTO_INTEGRIDAD_R02.json` **declara su propio hash**. Es
imposible que coincida: para escribir su hash dentro de sí mismo, el archivo tendría
que cambiar de tamaño después de calcularlo. La medición lo confirma:

- Tamaño declarado por el manifiesto para sí mismo: **22.541 bytes**
- Tamaño real en disco: **23.145 bytes**

La plataforma lo clasifica como `NO_REPRODUCIBLE`, **no** como `ALTERADO`. La
distinción importa: llamarlo «alterado» sería reportar una alteración que no ocurrió.

## 5. Inventario completo

| Ruta | Tipo | Bytes | Fecha (UTC) | SHA-256 (recortado) | Estado | Esencial | Uso en la interfaz | Limitaciones |
|---|---|---:|---|---|---|---|---|---|
| `01_DATOS/BANCO_CASOS_AMBIGUOS.csv` | csv | 359.076 | 2026-12-08 03:27:33 | `e51062d687082343…` | `VERIFICADO` | no | Evidencia complementaria del experimento | La plataforma no recalcula su contenido; se muestra como referencia |
| `01_DATOS/SPLIT_TRAIN_TEST.json` | json | 26.413 | 2026-12-08 03:27:33 | `3edda65bfab6b484…` | `VERIFICADO` | no | Evidencia complementaria del experimento | La plataforma no recalcula su contenido; se muestra como referencia |
| `01_DATOS/_perfilar_fuente_2026_1E.py` | codigo | 4.764 | 2026-12-08 03:22:17 | `312cdfdd6e0de214…` | `VERIFICADO` | no | Evidencia complementaria del experimento | La plataforma no recalcula su contenido; se muestra como referencia |
| `01_DATOS/_sonda_filas.py` | codigo | 1.221 | 2026-12-08 03:22:26 | `b6cbe86e77729c39…` | `VERIFICADO` | no | Evidencia complementaria del experimento | La plataforma no recalcula su contenido; se muestra como referencia |
| `01_DATOS/_sonda_semantica.py` | codigo | 3.468 | 2026-12-08 03:22:34 | `bbcd14f792c818f8…` | `VERIFICADO` | no | Evidencia complementaria del experimento | La plataforma no recalcula su contenido; se muestra como referencia |
| `01_DATOS/generar_banco_r02.py` | codigo | 55.722 | 2026-12-08 03:27:27 | `f47c6215bdc2b1d9…` | `VERIFICADO` | no | Evidencia complementaria del experimento | La plataforma no recalcula su contenido; se muestra como referencia |
| `02_ADMINISTRATIVO/DECISIONES_ADMINISTRATIVAS_R02.jsonl` | jsonl | 2.703.921 | 2026-12-08 03:27:33 | `5aa688667e1c9eee…` | `VERIFICADO` | no | Evidencia complementaria del experimento | La plataforma no recalcula su contenido; se muestra como referencia |
| `03_EVIDENCIAS/EVIDENCIAS_R02.jsonl` | jsonl | 6.680.525 | 2026-12-08 03:27:33 | `780cb6e30ec46c3c…` | `VERIFICADO` | no | Evidencia complementaria del experimento | La plataforma no recalcula su contenido; se muestra como referencia |
| `04_CIRCUITO_SIM/FORMATO_EVALUACION_R02.json` | json | 7.879 | 2026-12-08 03:22:38 | `9ac5ba3f1e6d092e…` | `VERIFICADO` | no | Evidencia complementaria del experimento | La plataforma no recalcula su contenido; se muestra como referencia |
| `04_CIRCUITO_SIM/RUBRICA_R02.json` | json | 9.030 | 2026-12-08 03:22:32 | `f5049931ee00c067…` | `VERIFICADO` | no | Evidencia complementaria del experimento | La plataforma no recalcula su contenido; se muestra como referencia |
| `04_CIRCUITO_SIM/adaptador_banco_subagente1.py` | codigo | 23.256 | 2026-12-08 03:27:25 | `56ba8c842fbe569c…` | `VERIFICADO` | no | Evidencia complementaria del experimento | La plataforma no recalcula su contenido; se muestra como referencia |
| `04_CIRCUITO_SIM/fixture_provisional/AVISO_FIXTURE_PROVISIONAL.json` | json | 1.282 | 2026-12-08 03:23:56 | `51e85795fda93d8e…` | `VERIFICADO` | no | Evidencia complementaria del experimento | La plataforma no recalcula su contenido; se muestra como referencia |
| `04_CIRCUITO_SIM/fixture_provisional/DECISIONES_ADMINISTRATIVAS_FIXTURE.jsonl` | jsonl | 26.370 | 2026-12-08 03:23:56 | `e41c01d140cd8e29…` | `VERIFICADO` | no | Evidencia complementaria del experimento | La plataforma no recalcula su contenido; se muestra como referencia |
| `04_CIRCUITO_SIM/fixture_provisional/EVIDENCIAS_FIXTURE.jsonl` | jsonl | 145.727 | 2026-12-08 03:23:56 | `a16016757638f86b…` | `VERIFICADO` | no | Evidencia complementaria del experimento | La plataforma no recalcula su contenido; se muestra como referencia |
| `04_CIRCUITO_SIM/fixture_provisional/TENSIONES_FIXTURE.json` | json | 2.321 | 2026-12-08 03:23:56 | `c6d870dc7102e44f…` | `VERIFICADO` | no | Evidencia complementaria del experimento | La plataforma no recalcula su contenido; se muestra como referencia |
| `04_CIRCUITO_SIM/fixture_provisional/UNIDADES_FIXTURE_BENCHMARK.csv` | csv | 6.644 | 2026-12-08 03:23:56 | `77fec9c4fe7fc51e…` | `VERIFICADO` | no | Evidencia complementaria del experimento | La plataforma no recalcula su contenido; se muestra como referencia |
| `04_CIRCUITO_SIM/fixture_provisional/UNIDADES_FIXTURE_ROBUSTEZ.csv` | csv | 785 | 2026-12-08 03:23:56 | `ab5997a162098dc2…` | `VERIFICADO` | no | Evidencia complementaria del experimento | La plataforma no recalcula su contenido; se muestra como referencia |
| `04_CIRCUITO_SIM/fixture_provisional/generar_fixture.py` | codigo | 24.030 | 2026-12-08 03:25:33 | `a8c06c6db2db4b52…` | `VERIFICADO` | no | Evidencia complementaria del experimento | La plataforma no recalcula su contenido; se muestra como referencia |
| `04_CIRCUITO_SIM/motor_circuito_r02.py` | codigo | 131.623 | 2026-12-08 03:29:47 | `8764164b43313005…` | `VERIFICADO` | no | Evidencia complementaria del experimento | La plataforma no recalcula su contenido; se muestra como referencia |
| `05_PREDICCION/PREDICCIONES_R02.json` | json | 24.826.437 | 2026-12-08 03:39:42 | `eb75d150c3bf1fc1…` | `VERIFICADO` | no | Evidencia complementaria del experimento | La plataforma no recalcula su contenido; se muestra como referencia |
| `05_PREDICCION/jueces_r02.py` | codigo | 66.863 | 2026-12-08 03:32:01 | `0cb638839aa06e72…` | `VERIFICADO` | no | Evidencia complementaria del experimento | La plataforma no recalcula su contenido; se muestra como referencia |
| `06_ESTADISTICA/PROBABILIDADES_CORREGIDAS_R02.json` | json | 308.449 | 2026-12-08 03:39:42 | `00e225a38bf169e7…` | `VERIFICADO` | no | Evidencia complementaria del experimento | La plataforma no recalcula su contenido; se muestra como referencia |
| `06_ESTADISTICA/RESULTADOS_CALIBRACION_R02.json` | json | 216.970 | 2026-12-08 03:39:42 | `317ff7cef7f00c84…` | `VERIFICADO` | no | Detalle del calibrador y umbral derivado en train | El ajuste se hizo sólo con `train`; su lectura aislada no evalúa desempeño |
| `06_ESTADISTICA/RESULTADOS_CONCORDANCIA_R02.json` | json | 56.256 | 2026-12-08 03:39:42 | `d0c2bb2dc65abdaf…` | `VERIFICADO` | no | Concordancia frente a las referencias de la ronda, por partición | Mantiene separadas las métricas de evaluadores y de jueces algorítmicos |
| `06_ESTADISTICA/RESULTADOS_CORP_R02.json` | json | 42.527 | 2026-12-08 03:39:42 | `df064ec95090359d…` | `VERIFICADO` | **sí** | Panel CORP: curva de confiabilidad, ECE, Brier, LogLoss y AUC por partición | Descomposición de Murphy declarada no interpretable por escasez de eventos |
| `06_ESTADISTICA/RESULTADOS_FIABILIDAD_R02.json` | json | 2.725 | 2026-12-08 03:39:42 | `af1a6d37933feccc…` | `VERIFICADO` | no | Acuerdo entre evaluadores A y B, discrepancias y adjudicaciones | Describe a los evaluadores simulados; no es prueba de verdad absoluta |
| `06_ESTADISTICA/RESULTADOS_METRICAS_R02.json` | json | 32.523 | 2026-12-08 03:39:42 | `f91cd20c389d1a0f…` | `VERIFICADO` | **sí** | Métricas de discriminación, mezcla de clases e intervalos de confianza | Cifras de `train` son referencia para medir sobreajuste, no resultado principal |
| `06_ESTADISTICA/corp_r02.py` | codigo | 105.114 | 2026-12-08 03:35:32 | `5d2d672fabca919f…` | `VERIFICADO` | no | Evidencia complementaria del experimento | La plataforma no recalcula su contenido; se muestra como referencia |
| `07_FIGURAS/TRAZABILIDAD_FIGURAS_R02.json` | json | 10.951 | 2026-12-08 03:39:50 | `fcf15c9ac1d5f603…` | `VERIFICADO` | no | Trazabilidad y huellas de las figuras del experimento | Acredita las huellas de las figuras, no su composición visual |
| `07_FIGURAS/acuerdo_evaluadores_r02.png` | figura | 69.221 | 2026-12-08 03:39:48 | `a4ebcc7984d4d92f…` | `VERIFICADO` | no | Figura del experimento con su huella declarada | No se generó en esta plataforma; su contenido no se recalcula |
| `07_FIGURAS/curva_calibracion_r02.png` | figura | 94.307 | 2026-12-08 03:39:48 | `cf0666d20d0394d6…` | `VERIFICADO` | no | Figura del experimento con su huella declarada | No se generó en esta plataforma; su contenido no se recalcula |
| `07_FIGURAS/curva_corp_r02.png` | figura | 77.722 | 2026-12-08 03:39:49 | `9aa526f7d5af8d1e…` | `VERIFICADO` | no | Figura del experimento con su huella declarada | No se generó en esta plataforma; su contenido no se recalcula |
| `07_FIGURAS/curva_roc_r02.png` | figura | 57.204 | 2026-12-08 03:39:48 | `cd538cda7485fa1b…` | `VERIFICADO` | no | Figura del experimento con su huella declarada | No se generó en esta plataforma; su contenido no se recalcula |
| `07_FIGURAS/dashboard_corp_sintetico_r02.html` | dashboard | 9.769 | 2026-12-08 03:39:50 | `74608c6ec977c2f9…` | `VERIFICADO` | no | Figura del experimento con su huella declarada | No se generó en esta plataforma; su contenido no se recalcula |
| `07_FIGURAS/dashboard_corp_sintetico_r02.png` | figura | 332.574 | 2026-12-08 03:39:50 | `b4b8b511fc2b0b09…` | `VERIFICADO` | no | Figura del experimento con su huella declarada | No se generó en esta plataforma; su contenido no se recalcula |
| `07_FIGURAS/distribucion_categorias_r02.png` | figura | 67.246 | 2026-12-08 03:39:48 | `628b2b3e5542c4cd…` | `VERIFICADO` | no | Figura del experimento con su huella declarada | No se generó en esta plataforma; su contenido no se recalcula |
| `07_FIGURAS/generar_figuras_r02.py` | codigo | 49.478 | 2026-12-08 03:37:27 | `fd6431b0de770c49…` | `VERIFICADO` | no | Figura del experimento con su huella declarada | No se generó en esta plataforma; su contenido no se recalcula |
| `07_FIGURAS/matriz_confusion_r02.png` | figura | 38.892 | 2026-12-08 03:39:48 | `334b6af691ffdc68…` | `VERIFICADO` | no | Figura del experimento con su huella declarada | No se generó en esta plataforma; su contenido no se recalcula |
| `07_FIGURAS/mezcla_clases_por_banda_r02.png` | figura | 60.408 | 2026-12-08 03:39:49 | `088ee36bfedf090d…` | `VERIFICADO` | no | Figura del experimento con su huella declarada | No se generó en esta plataforma; su contenido no se recalcula |
| `08_SQLITE/simulacion_r02.sqlite` | base_de_datos | 10.510.336 | 2026-12-08 03:39:42 | `24317bd879fa003a…` | `VERIFICADO` | no | Evidencia complementaria del experimento | La plataforma no recalcula su contenido; se muestra como referencia |
| `09_MANIFIESTOS/LOG_SECUENCIA_CONGELACION_R02.json` | json | 1.452 | 2026-12-08 03:39:42 | `a280d7f7d3e10e06…` | `VERIFICADO` | no | Evidencia complementaria del experimento | La plataforma no recalcula su contenido; se muestra como referencia |
| `09_MANIFIESTOS/MANIFIESTO_BANCO_R02.json` | json | 15.576 | 2026-12-08 03:27:33 | `cdbace0a18740c27…` | `VERIFICADO` | no | Evidencia complementaria del experimento | La plataforma no recalcula su contenido; se muestra como referencia |
| `09_MANIFIESTOS/MANIFIESTO_CONGELAMIENTO_Y_SYNTHETIC_R02.json` | json | 1.076 | 2026-12-08 03:31:07 | `91117a74d6cc552d…` | `VERIFICADO` | no | Evidencia complementaria del experimento | La plataforma no recalcula su contenido; se muestra como referencia |
| `09_MANIFIESTOS/MANIFIESTO_PREDICCIONES_R02.json` | json | 4.551 | 2026-12-08 03:38:25 | `af9e6dd665eaa6b2…` | `VERIFICADO` | no | Evidencia complementaria del experimento | La plataforma no recalcula su contenido; se muestra como referencia |
| `09_MANIFIESTOS/PROTOCOLO_DERIVACION_P_R02.json` | json | 4.354 | 2026-12-08 03:38:14 | `f2c96008e668f05c…` | `VERIFICADO` | no | Evidencia complementaria del experimento | La plataforma no recalcula su contenido; se muestra como referencia |
| `09_MANIFIESTOS/Y_SUPERVISOR_R02.json` | json | 60.327 | 2026-12-08 03:27:33 | `e2c52e774a469fdd…` | `VERIFICADO` | no | Evidencia complementaria del experimento | La plataforma no recalcula su contenido; se muestra como referencia |
| `09_MANIFIESTOS/Y_SYNTHETIC_R02.json` | json | 1.991.136 | 2026-12-08 03:31:07 | `b796e4c126c3131f…` | `VERIFICADO` | no | Evidencia complementaria del experimento | La plataforma no recalcula su contenido; se muestra como referencia |
| `09_MANIFIESTOS/manifiesto_predicciones_r02.py` | codigo | 11.597 | 2026-12-08 03:24:18 | `c4204959437a3b38…` | `VERIFICADO` | no | Evidencia complementaria del experimento | La plataforma no recalcula su contenido; se muestra como referencia |
| `10_PRUEBAS/LIMITES_AMBIGUEDAD_R02.json` | json | 472 | 2026-12-08 03:27:20 | `c2866659b502403e…` | `VERIFICADO` | no | Evidencia complementaria del experimento | La plataforma no recalcula su contenido; se muestra como referencia |
| `10_PRUEBAS/RESULTADOS_PRUEBAS_BANCO_R02.json` | json | 7.868 | 2026-12-08 03:41:41 | `c0c29e0a40d94873…` | `VERIFICADO` | no | Evidencia complementaria del experimento | La plataforma no recalcula su contenido; se muestra como referencia |
| `10_PRUEBAS/RESULTADOS_PRUEBAS_SUBAGENTE_3_R02.json` | json | 6.225 | 2026-12-08 03:41:44 | `1cd13e52a66d9cbb…` | `ALTERADO` | no | Evidencia complementaria del experimento | La plataforma no recalcula su contenido; se muestra como referencia |
| `10_PRUEBAS/RESULTADO_PRUEBAS_CIRCUITO_R02.json` | json | 3.049 | 2026-12-08 03:41:43 | `a40e1de58dadffa6…` | `VERIFICADO` | no | Evidencia complementaria del experimento | La plataforma no recalcula su contenido; se muestra como referencia |
| `10_PRUEBAS/RESULTADO_RESTRICCIONES_SQLITE_R02.json` | json | 10.182 | 2026-12-08 03:31:11 | `e50dcf20f36d0610…` | `VERIFICADO` | no | Evidencia complementaria del experimento | La plataforma no recalcula su contenido; se muestra como referencia |
| `10_PRUEBAS/_auditar_banco_lead.py` | codigo | 5.291 | 2026-12-08 03:28:17 | `1d113b22db89dc90…` | `VERIFICADO` | no | Evidencia complementaria del experimento | La plataforma no recalcula su contenido; se muestra como referencia |
| `10_PRUEBAS/_diagnosticar_defectos.py` | codigo | 1.571 | 2026-12-08 03:23:40 | `69fb59a129d4d44d…` | `VERIFICADO` | no | Evidencia complementaria del experimento | La plataforma no recalcula su contenido; se muestra como referencia |
| `10_PRUEBAS/_diagnosticar_inscritos.py` | codigo | 1.525 | 2026-12-08 03:24:25 | `4749d7e7aa4a32e3…` | `VERIFICADO` | no | Evidencia complementaria del experimento | La plataforma no recalcula su contenido; se muestra como referencia |
| `10_PRUEBAS/_inspeccionar_metricas.py` | codigo | 3.266 | 2026-12-08 03:23:36 | `3e80bd76001038fa…` | `VERIFICADO` | no | Evidencia complementaria del experimento | La plataforma no recalcula su contenido; se muestra como referencia |
| `10_PRUEBAS/_medir_limites_ambiguedad.py` | codigo | 5.675 | 2026-12-08 03:27:17 | `99683e6793f5e28b…` | `VERIFICADO` | no | Evidencia complementaria del experimento | La plataforma no recalcula su contenido; se muestra como referencia |
| `10_PRUEBAS/_verificaciones_finales.py` | codigo | 3.489 | 2026-12-08 03:26:57 | `b4db8d2355d1552c…` | `VERIFICADO` | no | Evidencia complementaria del experimento | La plataforma no recalcula su contenido; se muestra como referencia |
| `10_PRUEBAS/_verificar_alcanzabilidad.py` | codigo | 2.894 | 2026-12-08 03:24:44 | `d530d6df1759e582…` | `VERIFICADO` | no | Evidencia complementaria del experimento | La plataforma no recalcula su contenido; se muestra como referencia |
| `10_PRUEBAS/generar_entregables_r02.py` | codigo | 16.505 | 2026-12-08 03:41:16 | `20367030bf3ea6b1…` | `VERIFICADO` | no | Evidencia complementaria del experimento | La plataforma no recalcula su contenido; se muestra como referencia |
| `10_PRUEBAS/test_banco_r02.py` | codigo | 19.438 | 2026-12-08 03:26:49 | `b3f4becac37cdfbd…` | `VERIFICADO` | no | Evidencia complementaria del experimento | La plataforma no recalcula su contenido; se muestra como referencia |
| `10_PRUEBAS/test_circuito_r02.py` | codigo | 29.677 | 2026-12-08 03:28:28 | `3c2ae5f6acaa2ab6…` | `VERIFICADO` | no | Evidencia complementaria del experimento | La plataforma no recalcula su contenido; se muestra como referencia |
| `10_PRUEBAS/test_corp_r02.py` | codigo | 20.513 | 2026-12-08 03:38:00 | `fff461b4f3ea9a5f…` | `VERIFICADO` | no | Evidencia complementaria del experimento | La plataforma no recalcula su contenido; se muestra como referencia |
| `10_PRUEBAS/verificar_final_r02.py` | codigo | 9.894 | 2026-12-08 03:30:11 | `76d384ffb9ec0160…` | `VERIFICADO` | no | Evidencia complementaria del experimento | La plataforma no recalcula su contenido; se muestra como referencia |
| `10_PRUEBAS/verificar_no_degeneracion.py` | codigo | 17.645 | 2026-12-08 03:32:26 | `3a7d3e3a69efa599…` | `VERIFICADO` | no | Evidencia complementaria del experimento | La plataforma no recalcula su contenido; se muestra como referencia |
| `10_PRUEBAS/verificar_restricciones_sqlite_r02.py` | codigo | 24.209 | 2026-12-08 03:29:34 | `3d6246e54bc1d5e5…` | `VERIFICADO` | no | Evidencia complementaria del experimento | La plataforma no recalcula su contenido; se muestra como referencia |
| `AUDITORIA_ADVERSARIAL_R02.json` | json | 7.567 | 2026-12-08 03:41:38 | `b47991fe167edf3a…` | `VERIFICADO` | no | Estado de auditoría adversarial del experimento | Auditoría interna del experimento; no es auditoría independiente de este sprint |
| `EVIDENCIAS/SALIDAS/HALLAZGO_DIVERGENCIA_A_B_Y_ADJUDICACION_R02.md` | markdown | 12.238 | 2026-12-08 03:31:03 | `49281c7d413f3f52…` | `VERIFICADO` | no | Evidencia complementaria del experimento | La plataforma no recalcula su contenido; se muestra como referencia |
| `EVIDENCIAS/SALIDAS/RESUMEN_CORRIDA_CIRCUITO_R02.json` | json | 9.763 | 2026-12-08 03:31:08 | `3591446a63d70b90…` | `VERIFICADO` | no | Evidencia complementaria del experimento | La plataforma no recalcula su contenido; se muestra como referencia |
| `EVIDENCIAS/SALIDAS/VERIFICACION_NO_DEGENERACION.json` | json | 2.517 | 2026-12-08 03:41:49 | `cf6e6cece59d2895…` | `VERIFICADO` | no | Controles negativos y verificación de no degeneración | Un control figura como NO_VERIFICABLE y se declara como tal |
| `FICHA_TECNICA_EXPERIMENTO_R02.md` | markdown | 11.975 | 2026-12-08 03:22:11 | `ac32edc285c09355…` | `VERIFICADO` | no | Identidad del experimento: código, origen, fuente, periodo y objetivos | Documento descriptivo; sus cifras se leen de los artefactos JSON |
| `INFORME_RESULTADOS_R02.md` | markdown | 12.150 | 2026-12-08 03:41:01 | `83f712adb2e898f4…` | `VERIFICADO` | no | Informe narrativo de resultados con observaciones declaradas | Incluye observaciones que acotan el alcance de los resultados |
| `MANIFIESTO_INTEGRIDAD_R02.json` | json | 23.145 | 2026-12-08 03:41:38 | `f2369c55f8537860…` | `NO_REPRODUCIBLE` | **sí** | Verificación de integridad y trazabilidad del experimento | Describe el experimento; no contiene las métricas |
| `REGISTROS/REGISTRO_ADJUDICACIONES_R02.jsonl` | jsonl | 558.144 | 2026-12-08 03:31:07 | `18e694feeb561c1b…` | `VERIFICADO` | no | Evidencia complementaria del experimento | La plataforma no recalcula su contenido; se muestra como referencia |
| `REGISTROS/REGISTRO_EVALUACIONES_R02.jsonl` | jsonl | 7.645.634 | 2026-12-08 03:31:07 | `c44b0a937f8907a1…` | `VERIFICADO` | no | Evidencia complementaria del experimento | La plataforma no recalcula su contenido; se muestra como referencia |
| `RESULTADOS_PRUEBAS_R02.json` | json | 2.107 | 2026-12-08 03:41:45 | `ce7c436a268e9ac5…` | `ALTERADO` | no | Estado de las suites de prueba del experimento | Registra el resultado declarado por la ronda, no reejecutado por esta plataforma |

## 6. Limitaciones del inventario

- El inventario describe **los artefactos que el manifiesto declara**, no todo lo que
  haya en la carpeta. Un archivo presente que el manifiesto no declare no forma parte
  del experimento publicado y no se presenta como si lo fuera.
- El hash acredita integridad, no corrección: demuestra que el archivo no cambió, no
  que su contenido sea válido.
- La fecha es la de modificación del archivo en disco; no es necesariamente la fecha
  en que el experimento produjo el dato.
- No se ha inspeccionado el contenido visual de las figuras: se acredita su huella y
  su trazabilidad declarada, no su composición.
- Leyenda obligatoria propagada: *DEMOSTRACIÓN SINTÉTICA — NO REPRESENTA VALIDACIÓN HUMANA REAL NI CALIBRACIÓN EMPÍRICA INSTITUCIONAL*
