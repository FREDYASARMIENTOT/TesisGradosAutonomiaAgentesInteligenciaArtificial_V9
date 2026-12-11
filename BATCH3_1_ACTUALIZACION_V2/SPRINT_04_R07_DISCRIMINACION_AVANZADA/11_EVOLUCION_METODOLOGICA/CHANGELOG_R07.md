# CHANGELOG — Evolución metodológica de R07

**Repositorio:** `TesisGradosAutonomiaAgentesInteligenciaArtificial_V9`
**Motor:** `SKILL_RIE-1.0.0` · **Ronda:** `R07` (`SPRINT_04_R07_DISCRIMINACION_AVANZADA`)
**Fecha:** 2026-12-10 · **Idioma:** español de Colombia (es-CO)

No se borra ninguna entrada: la historia es parte del artefacto. El changelog
histórico de R01–R06 permanece en
`BATCH3_1_ACTUALIZACION_V2/SPRINT_04_EVOLUCION_METODOLOGICA/CHANGELOG_SKILLS.md`,
que **no se modificó**.

---

## [LECCIONES-R07] — 2026-12-10 — Incorporación aditiva al catálogo autorrecursivo

**Tipo:** memoria metodológica · **Estado:** VALIDADO
(`verificar_catalogo_completo()` → **PASA**) · **Aprobación humana:** pendiente

### Añadido

Diez lecciones verificadas de R07, con evidencia medida y trazabilidad declarada:

| ID | Familia | Clasificación | Prueba de regresión |
|---|---|---|---|
| `L-R07-01` | REFERENCIA | `LIMITACION_METODOLOGICA` | `test_l_r07_01_referencia_no_depende_de_la_autoridad` |
| `L-R07-02` | AGENTES | `REGLA_GENERALIZABLE` | `test_l_r07_02_juez_sin_correlacion_no_entra_en_la_combinacion` |
| `L-R07-03` | CALIBRACION | `REGLA_GENERALIZABLE` | `test_l_r07_03_calibrar_no_mueve_el_auc` |
| `L-R07-04` | METRICAS | `REGLA_GENERALIZABLE` | `test_l_r07_04_linea_base_constante_siempre_publicada` |
| `L-R07-05` | FUGA | `LIMITACION_METODOLOGICA` | `test_l_r07_05_auc_institucional_no_se_publica_como_validacion` |
| `L-R07-06` | TEMPORALIDAD | `REGLA_GENERALIZABLE` | `test_l_r07_06_evidencia_posterior_no_predice_decision_previa` |
| `L-R07-07` | ETICA | `LIMITACION_METODOLOGICA` | `test_l_r07_07_y_real_no_se_deriva_de_entrevistas` |
| `L-R07-08` | UMBRALES | `LIMITACION_METODOLOGICA` | `test_l_r07_08_no_se_promedia_entre_umbrales_sin_jerarquia` |
| `L-R07-09` | REFERENCIA_SEMANTICA | `LIMITACION_METODOLOGICA` | `test_l_r07_09_no_se_eleva_el_peso_para_forzar_la_metricas` |
| `L-R07-10` | AGENTES_CORE | `REGLA_GENERALIZABLE` | `test_l_r07_10_el_nucleo_existente_se_reutiliza` |

### Archivos

| Archivo | Cambio |
|---|---|
| `engines/skills_evolution/lecciones_r07.py` | **NUEVO** — las diez lecciones y sus familias |
| `engines/skills_evolution/guardas_r07.py` | **NUEVO** — siete guardas aditivas |
| `engines/skills_evolution/__init__.py` | **ADITIVO** — exporta los símbolos nuevos |
| `tests/skills/test_lecciones_r07.py` | **NUEVO** — 23 pruebas de regresión |
| `artifacts/evolucion/LECCIONES_ACUMULADAS.json` | **ADITIVO** — 34 → 44 lecciones |
| `.../11_EVOLUCION_METODOLOGICA/` | **NUEVO** — esta documentación |

### Lo que **no** se modificó

- `engines/skills_evolution/motor.py` — intacto.
- `engines/skills_evolution/lecciones.py` — intacto (las 34 lecciones históricas).
- `tests/skills/test_motor_evolucion.py` y `test_api_evolucion.py` — intactos.
- Ninguna lección de R01–R06 se reescribió.
- `SPRINT_04_EVOLUCION_METODOLOGICA/` — intacto.
- Rutas de R01–R06, `10_RefeConten`, `openspec/specs/**` — intactas.

### Guardas verificadas por prueba

| Guarda | Prueba |
|---|---|
| El acervo de R07 cumple todas las guardas | `test_el_acervo_de_r07_cumple_todas_las_guardas` |
| Las diez lecciones del encargo existen | `test_las_diez_lecciones_del_encargo_estan_presentes` |
| Los diez campos exigidos están cubiertos | `test_cada_leccion_de_r07_declara_los_campos_exigidos` |
| No se inventan hashes | `test_no_se_rellenan_los_hash_con_valores_inventados` |
| Sin generalización prematura | `test_ninguna_leccion_de_r07_se_generaliza_con_una_sola_observacion` |
| **La guarda del motor NO se debilitó** | `test_la_guarda_de_una_observacion_sigue_rechazando` |
| Sin colisión con el histórico | `test_no_hay_colision_entre_el_acervo_de_r07_y_el_historico` |
| La incorporación es aditiva | `test_el_acervo_de_r07_es_aditivo_sobre_el_historico` |
| Nada se declara aprobado sin el investigador | `test_ninguna_leccion_de_r07_esta_aprobada_todavia` |

---

## [MOTOR] — Historial del motor autorrecursivo

| Versión | Fecha | Cambio | Estado |
|---|---|---|---|
| `SKILL_RIE-1.0.0` | 2026-12-10 | Ciclo de ocho etapas, catálogo de 34 lecciones R01–R06, guardas de HITL | IMPLEMENTADO |
| `SKILL_RIE-1.0.0` + extensión R07 | 2026-12-10 | 10 lecciones y 7 guardas **aditivas** en módulos separados | VALIDADO |

**La versión del motor no se incrementó.** Los cambios son aditivos y viven en
módulos nuevos (`lecciones_r07.py`, `guardas_r07.py`); `motor.py` no cambió. Subir la
versión del motor habría declarado una incompatibilidad que no existe. La extensión se
identifica por sus módulos y por el campo `origin_round = "R07"` de cada lección.

---

## Registro de versiones de skills

| Fecha | Skill | Cambio | Estado |
|---|---|---|---|
| 2026-12-10 | `discernimiento-institucional-recursivo` | 10 lecciones nuevas que la afectan | **PENDIENTE_APROBACION_INVESTIGADOR** |
| 2026-12-10 | `diseno-experimental-ia` | 5 lecciones nuevas que la afectan | **PENDIENTE_APROBACION_INVESTIGADOR** |
| 2026-12-10 | `calibracion-pav-corp` | 2 lecciones nuevas que la afectan | **PENDIENTE_APROBACION_INVESTIGADOR** |
| 2026-12-10 | `arquitectura-multiagente` | 2 lecciones nuevas que la afectan | **PENDIENTE_APROBACION_INVESTIGADOR** |
| 2026-12-10 | `evaluacion-humana-agentes-hitl` | 1 lección nueva que la afecta | **PENDIENTE_APROBACION_INVESTIGADOR** |

**No se publicó ninguna ficha de versión nueva.** `publicar()` sólo actúa sobre
propuestas en estado `APROBADA`, y ninguna lo está. Las skills canónicas **no** se
modificaron: hacerlo exige autorización explícita del investigador.

---

## Corrección de una instrucción previa

| Instrucción previa | Estado | Lección que la corrige |
|---|---|---|
| «La rúbrica v2 incorpora el uso operativo con **peso elevado (1,5)**» (`design.md` §D4, `PROPUESTA_R07.md`, `AUTOPROMPT_R07.md`) | **CORREGIDA** | `L-R07-09` |

`L-R07-09` prohíbe elevar el peso de ocupación o uso operativo para forzar la
coincidencia con la rúbrica. La instrucción previa buscaba corregir una relación
inversa medida (AUC 0,2181; r = −0,049). La corrección no cambia el peso: cambia el
criterio. La relación con el uso observado **se mide y se publica tal como resulte**,
incluso si es adversa.

> Esta corrección queda registrada como lección `LIMITACION_METODOLOGICA` y **no**
> modifica ningún documento de `00_DISENO`: esa carpeta pertenece al agente
> constructor de R07. Se documenta aquí para que la decisión quede trazada.

---

## Cómo se agrega una entrada (procedimiento vigente)

1. Ejecutar el cierre de la ronda: `POST /api/evolucion/cierre-ronda?ronda=R07`.
2. Generar la propuesta con su lección de origen y su evidencia.
3. Ejecutar las pruebas de regresión.
4. Solicitar la auditoría adversarial a un agente distinto.
5. Si es crítica, obtener aprobación del investigador.
6. Publicar: el motor escribe la ficha de versión y el changelog.
7. **La skill canónica se modifica sólo con autorización explícita.**
