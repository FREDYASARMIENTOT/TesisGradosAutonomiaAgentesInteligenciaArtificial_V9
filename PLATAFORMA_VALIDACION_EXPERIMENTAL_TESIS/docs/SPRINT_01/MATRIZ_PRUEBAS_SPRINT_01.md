# Matriz de pruebas — Sprint 01

> Documento **generado** por `scripts/generar_evidencia_sprint01.py` a partir de la
> ejecución real de la batería. Las cifras son las ejecutadas, no las previstas.

**Generado:** 2026-12-08T14:17:51.492685+00:00

## 1. Resumen de la ejecución

| Batería | Pasadas | Fallidas |
|---|---:|---:|
| Sprint 01 (`tests/integration/test_sprint01_r03_localhost.py`) | **84** | **0** |
| Completa (`tests/`) | **434** | **0** |

Las 350 pruebas que existían antes del sprint siguen pasando: la batería completa
pasó de 350 a 434, sin ninguna prueba desactivada ni ninguna excepción.

## 2. Cobertura de los 17 puntos de aceptación exigidos

| Punto | Descripción | Pruebas | Estado |
|---|---|---:|---|
| `p01` | Arranque del backend | 2 | PASA |
| `p02` | Arranque del frontend | 1 | PASA |
| `p03` | Health check | 1 | PASA |
| `p04` | Identificación correcta del experimento | 2 | PASA |
| `p05` | Correspondencia 2026-1E | 6 | PASA |
| `p06` | Lectura de manifiesto | 2 | PASA |
| `p07` | Integridad de hashes | 4 | PASA |
| `p08` | Carga de métricas | 3 | PASA |
| `p09` | Carga de CORP | 5 | PASA |
| `p10` | Manejo de métricas faltantes | 3 | PASA |
| `p11` | Separación de datos por experimento | 4 | PASA |
| `p12` | No escritura sobre artefactos de origen | 3 | PASA |
| `p13` | Reconstrucción de la proyección local | 2 | PASA |
| `p14` | Control de privacidad | 3 | PASA |
| `p15` | Navegación y renderizado | 5 | PASA |
| `p16` | Endpoints con contenido | 12 | PASA |
| `p17` | Detención controlada de servicios | 4 | PASA |
| `p18` | Privacidad de los scripts | 2 | PASA |
| `p19` | Artefactos históricos intactos | 2 | PASA |
| `p20` | Regresiones de la auditoría adversarial | 8 | PASA |
| `p21` | Regresiones de la revisión independiente | 10 | PASA |

### Puntos añadidos durante el sprint

- `p20` — Regresiones de la auditoría adversarial: 8 pruebas
- `p21` — Regresiones de la revisión independiente: 10 pruebas

Los puntos `p20` y `p21` no estaban en el encargo original. Se añadieron porque la
auditoría adversarial y la revisión independiente encontraron defectos que la batería
original no detectaba: una prueba que pasaba con la funcionalidad anulada, una
verificación de integridad que declaraba «íntegro» tras mirar 3 de 77 archivos, y una
curva de confiabilidad mostrada bajo la partición equivocada.

## 3. Detalle por prueba

| Prueba | Estado |
|---|---|
| `test_p01_el_modulo_de_aplicacion_importa_sin_error` | PASA |
| `test_p01_la_version_de_la_aplicacion_esta_declarada` | PASA |
| `test_p02_salud_responde_con_contenido_coherente` | PASA |
| `test_p03_estado_del_sistema_incluye_los_datos_experimentales` | PASA |
| `test_p04_el_experimento_se_identifica_por_evidencia_convergente` | PASA |
| `test_p04_la_identidad_no_depende_del_nombre_de_la_carpeta` | PASA |
| `test_p05_el_periodo_declarado_es_2026_1e` | PASA |
| `test_p05_un_candidato_de_2026_1s_es_rechazado` | PASA |
| `test_p05_el_periodo_se_extrae_y_no_se_busca_como_subcadena` | PASA |
| `test_p05_una_ruta_inexistente_no_confirma_identidad` | PASA |
| `test_p05_una_carpeta_vacia_no_confirma_identidad` | PASA |
| `test_p05_el_candidato_de_2026_1s_publicado_es_coherente_con_la_realidad` | PASA |
| `test_p06_el_manifiesto_se_lee_y_declara_su_identidad` | PASA |
| `test_p06_el_manifiesto_declara_hashes_utilizables` | PASA |
| `test_p07_los_artefactos_esenciales_estan_verificados` | PASA |
| `test_p07_el_manifiesto_se_clasifica_como_no_reproducible_y_no_como_alterado` | PASA |
| `test_p07_una_alteracion_real_se_detecta` | PASA |
| `test_p07_un_artefacto_ausente_se_distingue_de_uno_alterado` | PASA |
| `test_p08_las_metricas_coinciden_exactamente_con_el_artefacto` | PASA |
| `test_p08_los_valores_clave_del_experimento_son_los_publicados` | PASA |
| `test_p08_las_particiones_declaran_su_anidamiento` | PASA |
| `test_p09_la_curva_tiene_bloques_con_intervalos` | PASA |
| `test_p09_la_comparacion_antes_y_despues_esta_presente` | PASA |
| `test_p09_la_definicion_binaria_se_declara` | PASA |
| `test_p09_se_declara_que_discriminacion_y_calibracion_son_distintas` | PASA |
| `test_p09_no_se_mezclan_figuras_de_otro_experimento` | PASA |
| `test_p10_la_metrica_ausente_se_declara_con_su_rotulo` | PASA |
| `test_p10_el_rotulo_de_ausente_es_unico_y_localizable` | PASA |
| `test_p10_una_metrica_ausente_nunca_se_sustituye_por_cero` | PASA |
| `test_p11_toda_cifra_proviene_del_experimento_identificado` | PASA |
| `test_p11_el_listado_publica_los_candidatos_descartados` | PASA |
| `test_p11_el_listado_marca_el_origen_sintetico` | PASA |
| `test_p11_la_leyenda_sintetica_se_propaga_en_las_respuestas` | PASA |
| `test_p12_la_ingesta_no_modifica_el_origen` | PASA |
| `test_p12_el_adaptador_abre_los_archivos_en_modo_binario_de_lectura` | PASA |
| `test_p12_la_prueba_de_alteracion_escribio_solo_en_la_copia` | PASA |
| `test_p13_la_consulta_es_reconstruible_y_determinista` | PASA |
| `test_p13_la_consulta_no_deja_estado_persistido_en_el_origen` | PASA |
| `test_p14_las_respuestas_de_la_api_no_contienen_datos_personales` | PASA |
| `test_p14_la_guarda_de_privacidad_del_repositorio_no_es_modificada_por_esta_bateria` | PASA |
| `test_p14_el_inventario_no_reproduce_contenido_de_datos` | PASA |
| `test_p15_la_pagina_principal_sirve_las_vistas_del_experimento` | PASA |
| `test_p15_los_recursos_de_la_interfaz_se_sirven` | PASA |
| `test_p15_el_modulo_r03_no_redefine_las_utilidades_compartidas` | PASA |
| `test_p15_la_curva_se_dibuja_con_svg_sin_dependencias_externas` | PASA |
| `test_p15_la_interfaz_no_expone_rutas_absolutas_como_enlace` | PASA |
| `test_p16_los_endpoints_responden_con_contenido[/api/sistema/estado]` | PASA |
| `test_p16_los_endpoints_responden_con_contenido[/api/experimentos/disponibles]` | PASA |
| `test_p16_los_endpoints_responden_con_contenido[/api/r03/estado]` | PASA |
| `test_p16_los_endpoints_responden_con_contenido[/api/r03/panel]` | PASA |
| `test_p16_los_endpoints_responden_con_contenido[/api/r03/metricas]` | PASA |
| `test_p16_los_endpoints_responden_con_contenido[/api/r03/corp]` | PASA |
| `test_p16_los_endpoints_responden_con_contenido[/api/r03/particiones]` | PASA |
| `test_p16_los_endpoints_responden_con_contenido[/api/r03/manifiesto]` | PASA |
| `test_p16_los_endpoints_responden_con_contenido[/api/r03/integridad]` | PASA |
| `test_p16_los_endpoints_responden_con_contenido[/api/r03/trazabilidad]` | PASA |
| `test_p16_los_endpoints_responden_con_contenido[/api/r03/inventario]` | PASA |
| `test_p16_ninguna_ruta_previa_cambio_de_comportamiento` | PASA |
| `test_p17_el_script_de_detencion_no_termina_procesos_ajenos` | PASA |
| `test_p17_el_script_de_arranque_exige_loopback` | PASA |
| `test_p17_el_script_de_arranque_comprueba_el_puerto_antes_de_arrancar` | PASA |
| `test_p17_el_script_de_arranque_verifica_la_salud_con_contenido` | PASA |
| `test_p18_los_scripts_no_contienen_datos_personales` | PASA |
| `test_p18_los_scripts_documentan_como_detener_el_servicio` | PASA |
| `test_p20_aud03_la_integridad_por_omision_verifica_el_arbol_completo` | PASA |
| `test_p20_aud05_el_nivel_de_verificacion_no_oculta_alteraciones` | PASA |
| `test_p20_aud04_el_valor_derivado_declara_su_origen` | PASA |
| `test_p20_aud06_cada_metrica_declara_su_procedencia` | PASA |
| `test_p20_aud07_la_cobertura_de_no_clasificables_se_reporta` | PASA |
| `test_p20_aud08_los_archivos_no_declarados_se_detectan` | PASA |
| `test_p20_aud08_la_verificacion_parcial_no_reporta_intrusos` | PASA |
| `test_p20_la_alteracion_conocida_esta_documentada_y_acotada` | PASA |
| `test_p21_rev01_ninguna_curva_se_publica_si_no_cuadra_con_su_particion` | PASA |
| `test_p21_rev01_las_curvas_descartadas_se_declaran_con_sus_cifras` | PASA |
| `test_p21_rev01_la_advertencia_del_descarte_es_legible` | PASA |
| `test_p21_rev02_las_unidades_declaran_su_procedencia_real` | PASA |
| `test_p21_rev03_el_conteo_de_esenciales_puede_llegar_al_total` | PASA |
| `test_p21_rev04_los_metadatos_vienen_del_artefacto_de_resultados` | PASA |
| `test_p21_rev06_el_estado_del_esquema_se_consulta_de_verdad` | PASA |
| `test_p21_rev07_la_cobertura_de_no_clasificables_se_expone_estructurada` | PASA |
| `test_p21_rev01_la_interfaz_no_dibuja_curvas_no_disponibles` | PASA |
| `test_p21_el_modulo_declara_la_coherencia_de_la_curva` | PASA |
| `test_p19_el_manifiesto_original_no_fue_modificado` | PASA |
| `test_p19_los_artefactos_historicos_conservan_sus_hashes_declarados` | PASA |

## 4. Pruebas declaradas como no ejecutadas

Ninguna prueba del sprint se omitió en esta ejecución. Las pruebas que dependen del
experimento de origen están marcadas con `requiere_origen` y se declararían como NO
EJECUTADAS —no como superadas— si el origen no estuviera accesible. En esta ejecución
el origen estuvo accesible y todas se ejecutaron.

## 5. Regla aplicada

> Un proceso que terminó sin ejecutar su aserción **no** cuenta como prueba superada.

Esta regla obligó a reescribir una prueba: la verificación de rechazo del periodo
2026-1S afirmaba sobre un diccionario literal sin llamar al código. El auditor la
demostró vacua anulando la función de rechazo y comprobando que la prueba seguía
pasando. La versión actual copia el experimento, lo renombra a 2026-1S y exige que
`identificar()` lance la excepción.
