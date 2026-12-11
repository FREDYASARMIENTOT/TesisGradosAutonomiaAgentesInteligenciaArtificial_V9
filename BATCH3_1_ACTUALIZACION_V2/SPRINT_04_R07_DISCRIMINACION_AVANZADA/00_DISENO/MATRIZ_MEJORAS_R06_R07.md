# MATRIZ DE MEJORAS R06 → R07

**Sprint:** `SPRINT_04_R07_DISCRIMINACION_AVANZADA`
**Fecha:** 2026-12-10 · **Idioma:** español de Colombia (es-CO)

Mapa de decisión componente a componente, con el hallazgo que la motiva y la
evidencia que la respalda. **No se ejecutó R07.**

---

## Leyenda

| Símbolo | Significado |
|---|---|
| **CONSERVAR** | Correcto y probado; se reutiliza sin cambios |
| **MODIFICAR** | Correcto pero insuficiente; requiere cambio justificado |
| **REEMPLAZAR** | Defectuoso en su diseño; se sustituye |
| **DESACTIVAR** | No aporta o induce error; se retira con evidencia |
| **PROTEGER** | Congelado: no puede modificarse |

---

## 1. Componentes de datos y lectura

| Componente | Decisión | Fundamento medido |
|---|---|---|
| `app/services/oferta_reader.py` | **CONSERVAR** | Lectura verificada; hash estable; 4.274 y 2.123 unidades |
| `app/services/oferta_contratos.py` | **CONSERVAR** | 28 columnas mapeadas al esquema real |
| `engines/simulation/particiones.py` | **CONSERVAR** | Separación por unidad con sello; intersección vacía verificada |
| Estrategia de partición 60/20/20 | **MODIFICAR** | Con N=100 deja 20 en TEST: intervalos inservibles. Se adopta **validación cruzada anidada** + ciego si el tamaño lo permite |
| Muestreo estratificado | **CONSERVAR** | Sin cuotas forzadas; semilla fija |
| Tamaño de muestra 240 | **MODIFICAR** | Se reduce a **N=100** por instrucción, con declaración de limitación |

---

## 2. Evidencias

| Componente | Decisión | Fundamento medido |
|---|---|---|
| Clasificación temporal PREVIA/POSTERIOR/AUSENTE/INFERIDA | **CONSERVAR** | Correcta y verificada |
| Evidencias `completitud_campos`, `evidencia_suficiente`, `nivel_mixto` | **DESACTIVAR** | **Constantes** en 4.274 unidades: `distintos=1`. Una característica constante no discrimina y solo añade ruido |
| Evidencia `tiene_aula` | **DESACTIVAR** | **Constante** (`distintos=1`): la fuente nunca la informa |
| Evidencia `sobrecupo` | **CONSERVAR CON RESERVA** | 2 valores, prevalencia 2,65 %. Se conserva porque es una contradicción verificable, no como predictor |
| `creditos`, `n_docentes`, `capacidad`, `inscritos`, `ocupacion`, `n_filas` | **CONSERVAR** | Varianza real (`distintos` entre 13 y 715) |
| `cobertura_docente`, `diversidad_temporal` | **CONSERVAR** | `distintos` 146 y 7 |

**Medición de respaldo:** `scripts/estudio_viabilidad_r07.py` sobre 4.274 unidades.

---

## 3. Simulación de roles

| Componente | Decisión | Fundamento medido |
|---|---|---|
| Cuatro roles con reglas declaradas | **CONSERVAR** | Arquitectura correcta |
| **Tablas de probabilidad constantes por regla** | **REEMPLAZAR** | **30/30 unidades cambian de decisión al cambiar solo la semilla.** La decisión no depende de la evidencia |
| Adjudicación con ADJ-01 a ADJ-06 | **MODIFICAR** | Se conserva la estructura, pero la referencia deja de depender de la decisión de un rol |
| Ponderación `PESOS_ROLES` | **DESACTIVAR** | Pondera salidas aleatorias; el resultado es ruido ponderado |
| Tasa de desacuerdo | **CONSERVAR** | Corregida a [0,1]; útil como diagnóstico |
| Trazabilidad por decisión | **CONSERVAR** | Contrato correcto y verificado |

**Medición de respaldo:** `scripts/auditoria_r07_aleatoriedad.py` (40 semillas × 30 unidades).

---

## 4. Referencia

| Componente | Decisión | Fundamento medido |
|---|---|---|
| `Y_ref_simulada` (decisión de autoridad) | **REEMPLAZAR** | Es **función determinista de la autoridad en 240/240 unidades**; AUC(authority)=**1,0000**. Hace circular toda comparación |
| `construir_referencia` | **MODIFICAR** | Se conserva la firma sin predicciones, se cambia la fuente |
| Verificación de no circularidad | **AMPLIAR** | En R06 solo se probaba contra los cinco jueces. Debe probarse contra **todos** los flujos, incluidos H-SIM y H+A |
| Nuevo `ORACULO_REFERENCIA_R07` | **CREAR** | Rúbrica determinista, versionada y publicable |

### El oráculo propuesto, con su límite declarado

Estudio de viabilidad (`scripts/estudio_viabilidad_r07.py`):

| Medición | Resultado |
|---|---|
| AUC de la rúbrica contra su propia referencia | 1,0000 (por construcción) |
| AUC de un modelo que la aproxima, en validación cruzada de 5 pliegues | **0,9638** |
| Exactitud media | 0,9008 |
| Fuga de etiqueta | Ninguna: la rúbrica usa solo campos observables |

**Pero** la verificación de honestidad
(`scripts/verificacion_honestidad_r07.py`) establece el límite:

| Prueba | Resultado | Lectura |
|---|---|---|
| `creditos` sola contra la rúbrica | **AUC 0,9229** | La rúbrica es casi reducible a una bandera binaria |
| `n_docentes` sola | **AUC 0,9172** | Idem |
| Regla simple «créditos>0 y docente>0» | Acuerdo **0,8723** | Formaliza un criterio ya contenido en los datos |
| Relación con la ocupación observada | **AUC 0,2181**, r = −0,049 | Relación **inversa**: la rúbrica aprueba menos las unidades más usadas |

> **Conclusión vinculante para R07.** Un AUC ≥ 0,90 sobre datos institucionales
> sería **estadísticamente real pero empíricamente tautológico**: mide la
> capacidad de reconstruir una regla de umbral, no de predecir un resultado
> institucional. Presentarlo como validación sería un **fracaso metodológico**
> aunque la cifra fuera 1,00.

---

## 5. Jueces

| Juez | Decisión | Fundamento medido |
|---|---|---|
| J1 Identificación del contenido | **MODIFICAR** | r(Y_ref)=−0,010; AUC 0,505. Debe medir una dimensión de la rúbrica |
| J2 Procedencia | **REEMPLAZAR** | r=−0,055; correlación **0,89–0,91 con J4**: redundante |
| J3 Relaciones | **MODIFICAR** | El único con AUC > 0,54 (0,570); conserva potencial |
| J4 Condiciones institucionales | **MODIFICAR** | r=−0,058; redundante con J2 |
| J5 Uso real y autoridad | **MODIFICAR** | r=−0,027; depende de un solo campo (`inscritos`/`ocupacion`) |
| `PESOS_JUECES` (0,20/0,15/0,20/0,25/0,20) | **REEMPLAZAR** | Pesos declarados sin criterio; la combinación aprendida resultó **peor que el azar** (0,4625 / 0,3650) |
| Combinación ponderada fija | **REEMPLAZAR** | Por un modelo ajustado solo con TRAIN+VALIDATION |
| Cegamiento de los jueces | **CONSERVAR** | Correcto: la firma no acepta la referencia |

**Medición de respaldo:** `scripts/auditoria_r07_diagnostico_r06.py`.

---

## 6. Discriminador y evaluación

| Componente | Decisión | Fundamento medido |
|---|---|---|
| PAV isotónico | **CONSERVAR** | Correcto; mejora el ECE de 0,1872 a 0,0102 |
| Acotación de Laplace | **CONSERVAR** | Eliminó la explosión del Log Loss (3,177 → 0,581) |
| Regularización por `n_min_bloque` | **REEMPLAZAR** | `n_min_bloque=0` y `fusiones=0` en ambos periodos: **nunca actuó**. Se sustituye por un criterio verificable y publicado |
| Clasificación COLAPSO / RANGO_ESTRECTO | **CONSERVAR** | Distinción correcta y útil |
| CORP con línea base constante | **CONSERVAR** | Correcto |
| Descomposición CORP | **AMPLIAR** | Solo J4 y el combinado publicaban `paso_a_paso`; debe publicarse para los cinco |
| Bootstrap agrupado | **CONSERVAR** | Correcto; unidad de remuestreo adecuada |
| Publicación de distribuciones bootstrap | **AMPLIAR** | R06 publicaba puntual e IC, no la lista de réplicas |
| Métricas | **AMPLIAR** | Se añaden MCC, balanced accuracy y curvas ROC/PR completas |
| Selección de modelo sobre TEST | **REEMPLAZAR** | R06 consumió TEST en la promoción de R06A. Se selecciona con TRAIN+VALIDATION y se reserva un ciego |

---

## 7. Flujos

| Componente | Decisión | Fundamento medido |
|---|---|---|
| H-SIM (roles ponderados) | **DESACTIVAR** | Pondera la autoridad, que **es** la referencia: AUC 0,8699 por identidad, no por información |
| A-IA (jueces) | **CONSERVAR Y REDISEÑAR** | Es el objeto de estudio real |
| H+A (híbrido) | **DESACTIVAR** | Sustituye la probabilidad por la de la autoridad: circular por construcción |
| Comparación de flujos | **REEMPLAZAR** | Por una comparación entre **iteraciones del discriminador**, no entre flujos circulares |

---

## 8. Componentes protegidos (congelados)

| Componente | Motivo |
|---|---|
| R01 a R06 y R06A completos | Resultados históricos con hash |
| `10_RefeConten` completo | Fuentes académicas originales |
| `openspec/specs/**` | Especificaciones base vigentes |
| `SPRINT_04_EVOLUCION_METODOLOGICA` | Estructura ya existente; R07 no la reutiliza |
| `change sprint-04-evolucion-skills-frontend` | Change OpenSpec ya existente |
| Bóveda de seudonimización | Prohibido su acceso |
| `engines/skills_evolution/` | Correcto y probado (38 pruebas) |

---

## 9. Resumen cuantitativo

| Decisión | Componentes |
|---|---:|
| CONSERVAR | 21 |
| MODIFICAR | 11 |
| REEMPLAZAR | 10 |
| DESACTIVAR | 6 |
| CREAR | 1 (oráculo) |
| PROTEGER | 7 |

---

## 10. Lo que R07 NO debe hacer

| Prohibición | Motivo medido |
|---|---|
| Presentar el AUC del escenario institucional como validación | Es tautológico: `creditos` sola da 0,92 |
| Mantener la comparación de flujos | Circular: AUC(authority)=1,0000 |
| Conservar las tablas de probabilidad constantes | La decisión no depende de la evidencia: 30/30 |
| Seleccionar sobre TEST | R06 consumió la reserva |
| Prometer AUC ≥ 0,90 como logro empírico | El estudio de viabilidad muestra que sería reconstruir la rúbrica |
| Ponderar con `PESOS_ROLES` | Pondera ruido |
| Usar características constantes | 4 evidencias tienen `distintos=1` en 4.274 unidades |

---

## 11. Trazabilidad

| Afirmación | Fuente |
|---|---|
| AUC por juez, correlaciones, combinación aprendida | `scripts/auditoria_r07_diagnostico_r06.py` |
| Aleatoriedad de los roles | `scripts/auditoria_r07_aleatoriedad.py` |
| Varianza de características y viabilidad | `scripts/estudio_viabilidad_r07.py` |
| Relación con señal externa y limites | `scripts/verificacion_honestidad_r07.py` |
| Inconsistencias documentales | `scripts/auditoria_r07_consistencia.py` |
| Métricas de R06 | `03_RESULTADOS/RESULTADOS_PAV_R06.json` |
