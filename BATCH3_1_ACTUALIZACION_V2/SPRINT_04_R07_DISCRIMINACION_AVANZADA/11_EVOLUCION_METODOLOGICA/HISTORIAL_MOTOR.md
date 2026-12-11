# HISTORIAL DEL MOTOR AUTORRECURSIVO DE SKILLS

**Motor:** `SKILL_RECURSIVE_IMPROVEMENT_ENGINE` (`SKILL_RIE`)
**Versión vigente:** `SKILL_RIE-1.0.0` + extensión aditiva `R07`
**Repositorio:** `TesisGradosAutonomiaAgentesInteligenciaArtificial_V9`
**Fecha:** 2026-12-10 · **Idioma:** español de Colombia (es-CO)

---

## 1. Qué hace el motor

Convierte las lecciones de cada ronda experimental en mejoras **trazables, probadas y
versionadas** de las skills metodológicas. Su regla fundamental:

> Ninguna mejora se incorpora a la skill canónica sólo porque un agente la proponga.
> Debe superar las pruebas de regresión, la auditoría adversarial y, cuando la
> instrucción sea metodológicamente crítica, la aprobación explícita del investigador.

**La generación de propuestas es automática; la promoción de reglas críticas es una
decisión humana.**

---

## 2. Las ocho etapas del ciclo

| # | Etapa | Qué produce |
|---|---|---|
| 1 | `CAPTURAR` | Recolección de artefactos de la ronda cerrada |
| 2 | `INTERPRETAR` | Qué funcionó, qué falló y qué se repite |
| 3 | `CLASIFICAR` | Etiquetado de cada lección por su alcance |
| 4 | `PROPONER` | Cambios concretos con evidencia y criterio |
| 5 | `PROBAR` | Pruebas de regresión de la skill |
| 6 | `AUDITAR` | Refutación adversarial por un agente **distinto** |
| 7 | `PROMOVER` | Aprobar, rechazar o dejar no concluyente |
| 8 | `PUBLICAR` | Versionar, registrar changelog y preparar publicación |

---

## 3. Arquitectura de módulos

```
engines/skills_evolution/
  __init__.py          Exportaciones del paquete
  motor.py             Núcleo: ciclo, guardas, persistencia          [INTACTO en R07]
  lecciones.py         Catálogo histórico R01–R06 (34 lecciones)     [INTACTO en R07]
  lecciones_r07.py     Lecciones de R07 (10 lecciones)               [NUEVO en R07]
  guardas_r07.py       Guardas aditivas de R07 (7 guardas)           [NUEVO en R07]
```

**Principio de diseño respetado.** Los cambios de R07 viven en **módulos nuevos**. El
núcleo y el catálogo histórico no se tocaron. Esto garantiza que:

- Ninguna guarda existente cambió de firma ni de semántica.
- El catálogo persistido conserva las 34 lecciones de R01–R06 sin reescritura.
- Revertir la extensión de R07 consiste en dejar de importar dos módulos, sin cirugía
  sobre el núcleo.

---

## 4. Guardas del núcleo (sin cambios)

| Guarda | Función que la impone | Prueba |
|---|---|---|
| Lección con campo obligatorio vacío | `validar_leccion` | — |
| Lección sin evidencia (o < 10 caracteres) | `validar_leccion` | `test_leccion_sin_evidencia_no_supera_validacion` |
| Clasificación desconocida | `validar_leccion` | `test_clasificacion_desconocida_se_rechaza` |
| **Una observación no permite generalizar** | `validar_leccion` | `test_leccion_con_una_observacion_no_puede_ser_generalizable` |
| Transiciones de estado declaradas | `transicionar` | `test_transicion_no_permitida_se_rechaza` |
| No se aprueba sin pruebas | `transicionar` | `test_no_puede_aprobarse_sin_pruebas_de_regresion` |
| No se aprueba con pruebas fallidas | `transicionar` | `test_no_puede_aprobarse_con_pruebas_fallidas` |
| No se aprueba sin auditoría | `transicionar` | `test_no_puede_aprobarse_sin_auditoria_adversarial` |
| Una propuesta refutada no se promueve | `transicionar` | `test_una_propuesta_refutada_no_puede_promoverse` |
| **Lo crítico exige HITL** | `transicionar` / `promover` | `test_una_instruccion_critica_exige_aprobacion_humana` |
| La historia de lecciones se conserva | `persistir_lecciones` | `test_persistir_no_sobrescribe_lecciones_anteriores` |
| La skill canónica no se modifica sola | `publicar` | `test_publicar_no_modifica_la_skill_canonica` |
| Sin casos ⇒ `SIN_CASOS`, no "mejor" | `ejecutar_pruebas_regresion` | `test_sin_casos_la_skill_no_se_declara_mejor` |
| Las pruebas fallidas se publican | `ejecutar_pruebas_regresion` | `test_pruebas_fallidas_se_publican_no_se_ocultan` |

`TIPOS_CRITICOS = (REGLA_GENERALIZABLE, LIMITACION_METODOLOGICA, HIPOTESIS_DE_MEJORA)`
— las tres exigen aprobación humana. **Las diez lecciones de R07 caen en estas
categorías críticas**, por lo que ninguna puede promoverse sin el investigador.

---

## 5. Guardas añadidas en R07 (aditivas)

Módulo `guardas_r07.py`. **Ninguna relaja una guarda del núcleo.**

| # | Guarda | Función | Prueba |
|---|---|---|---|
| 1 | Procedencia obligatoria | `validar_procedencia_r07` | `test_no_se_rellenan_los_hash_con_valores_inventados` |
| 2 | Sin generalización prematura | `validar_lecciones_r07` | `test_ninguna_leccion_de_r07_se_generaliza_con_una_sola_observacion` |
| 3 | Unicidad y no colisión | `validar_lecciones_r07` | `test_no_hay_colision_entre_el_acervo_de_r07_y_el_historico` |
| 4 | Cobertura de familias | `validar_lecciones_r07` | `test_las_familias_adicionales_de_r07_estan_declaradas` |
| 5 | Las diez lecciones del encargo | `validar_lecciones_r07` | `test_las_diez_lecciones_del_encargo_estan_presentes` |
| 6 | Prueba de regresión declarada | `validar_lecciones_r07` | `test_cada_leccion_de_r07_declara_su_prueba_de_regresion` |
| 7 | Aprobación declarada | `validar_lecciones_r07` | `test_ninguna_leccion_de_r07_esta_aprobada_todavia` |

### 5.1 La prueba que protege la guarda del núcleo

`test_la_guarda_de_una_observacion_sigue_rechazando` construye una lección con
`generalizable=True` y `observaciones=1` y comprueba que **el núcleo la sigue
rechazando**. Existe porque la vía más fácil de hacer pasar R07 habría sido debilitar
esa regla, y el encargo lo prohíbe expresamente.

---

## 6. API pública añadida

Exportada en `__init__.py`, sin retirar ninguno de los símbolos previos:

| Símbolo | Tipo | Para qué |
|---|---|---|
| `lecciones_r07` | función | Las diez lecciones de R07 |
| `catalogo_completo` | función | R01–R06 seguido de R07 (44 lecciones) |
| `validar_lecciones_r07` | función | Validación del acervo de R07 |
| `validar_procedencia_r07` | función | Guarda de procedencia de una lección |
| `verificar_catalogo_completo` | función | Veredicto unificado R01–R07 |
| `ficha_leccion_r07` | función | Ficha con los diez campos del encargo |
| `familias_r07_cubiertas` | función | Familias adicionales cubiertas |
| `FAMILIAS_R07` | constante | Las seis familias nuevas de R07 |
| `FAMILIA_POR_LECCION` | constante | Familia de cada lección de R07 |
| `PRUEBA_POR_LECCION` | constante | Prueba de regresión de cada lección |
| `APROBACION_POR_LECCION` | constante | Estado de aprobación de cada lección |
| `CAMPOS_EXIGIDOS_R07` | constante | Los diez campos que exige el encargo |
| `PENDIENTE_EJECUCION_R07` | constante | Marcador de artefacto aún inexistente |

---

## 7. Historial de versiones

| Versión | Fecha | Alcance | Estado |
|---|---|---|---|
| `SKILL_RIE-1.0.0` | 2026-12-10 | Ciclo de 8 etapas; 34 lecciones R01–R06; guardas de HITL; servicio y API | IMPLEMENTADO |
| `SKILL_RIE-1.0.0` + extensión `R07` | 2026-12-10 | +10 lecciones; +7 guardas; +13 símbolos públicos | **VALIDADO** |

### Por qué no se incrementó la versión del motor

Los cambios son **aditivos** y viven en módulos nuevos. `motor.py` no cambió. Incrementar
la versión habría declarado una incompatibilidad inexistente, y el campo
`version_motor` del catálogo persistido —leído por pruebas y por el servicio— habría
dejado de coincidir con el código. La extensión se identifica por sus módulos y por
`origin_round = "R07"` en cada lección.

**Recomendación para el cierre de R07:** si al ejecutar la ronda se modifica
`motor.py` —por ejemplo para admitir el hash real de los artefactos de resultado—
entonces sí procede declarar `SKILL_RIE-1.1.0` y actualizar el campo `version_motor`.

---

## 8. Estado de la incorporación de R07

| Elemento | Estado |
|---|---|
| Lecciones R07 en el catálogo | 10 de 10 |
| Catálogo persistido | 44 lecciones (34 → 44) |
| Lecciones inválidas | 0 |
| Veredicto `verificar_catalogo_completo()` | **PASA** |
| Pruebas de regresión de R07 | 23 pasan, 0 fallan |
| `artifact_hash` de resultado | **PENDIENTE_EJECUCION_R07** — R07 no se ha ejecutado |
| Aprobación del investigador | **PENDIENTE** para las 10 |
| Skills canónicas modificadas | **ninguna** |
| Fichas de versión publicadas | **ninguna** (`publicar` exige estado `APROBADA`) |
