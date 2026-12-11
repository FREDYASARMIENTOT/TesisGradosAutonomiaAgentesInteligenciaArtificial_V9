# INFORME EJECUTIVO — Sprint 04 / R07

**Proyecto:** `TesisGradosAutonomiaAgentesInteligenciaArtificial_V9`
**Sprint:** `SPRINT_04_R07_DISCRIMINACION_AVANZADA`
**Estado final:** `R07_EJECUTADO_CON_DISCRIMINACION_PARCIAL`
**Fecha:** 2026-12-10 · **Idioma:** español de Colombia (es-CO)

---

## 1. Qué se hizo

Se ejecutó R07 sobre el repositorio V9: se corrigió la causa raíz que impedía
discriminar en R06, se construyó una referencia independiente, se ejecutaron los dos
escenarios en ambos periodos, se auditó de forma adversarial y se incorporaron las
lecciones al motor autorrecursivo.

**No se reinició el proyecto.** Se continuó desde el estado real del workspace
(rama `feature/sprint-03-r06-simulacion-evolucion`, HEAD `34c2256`).

---

## 2. El hallazgo que originó R07

La auditoría de R06 midió su causa raíz:

| Medición | R06 |
|---|---|
| Correlación juez–referencia | −0,058 a +0,083 |
| Combinación aprendida en TEST | **0,4625 / 0,3650** (peor que el azar) |
| Decisión de cada rol al cambiar solo la semilla | **30/30 unidades** |
| AUC(decisión de autoridad) contra la referencia | **1,0000 exacto** |
| Universo de unidades | 4.274 (2026-1S) · 2.123 (2026-1E) |

**La referencia de R06 era un sorteo.** El AUC ≈ 0,53 no era un fallo de modelado: era
la consecuencia matemática de evaluar predictores contra una etiqueta aleatoria.

---

## 3. Corrección científica central

El diseño previo proponía elevar el peso del uso operativo a **1,5** para hacer coincidir
la rúbrica con la ocupación observada. **La instrucción del investigador lo prohíbe y R07
lo acata.**

| Constructo | Significado | Peso |
|---|---|---:|
| C1 | Cumplimiento normativo | 2,5 |
| C2 | Coherencia del contenido | 2,5 |
| **C3** | **Uso operativo posterior** | **0,0** |

El uso operativo **no es sinónimo de calidad**. Una asignatura con alta ocupación no es
más coherente. Un criterio que premia la popularidad es un fracaso metodológico aunque su
AUC sea 1,00.

---

## 4. Resultados

### Escenario A — `SIMULACION_SOBRE_DATOS_INSTITUCIONALES_DERIVADOS`

| Aspecto | 2026-1S | 2026-1E |
|---|---|---|
| Universo / muestra | 4.274 / 100 | 2.123 / 100 |
| Referencia (pos/neg) | 58 / 42 | 38 / 62 |
| **Coincidencia con la autoridad** | **0,42** | **0,62** |
| Determinismo de trayectoria | `PASA` | `PASA` |
| CV anidada | 0,971 | 0,960 |
| AUC en TEST (una vez) | 1,000 | 1,000 |
| Fuente modificada | No | No |

En R06 la coincidencia con la autoridad era **240/240 = 1,0000 exacto**. Ahora es 0,42 y
0,62: la referencia **ya no es la autoridad**.

### Escenario B — `SIMULACION_SINTETICA_CONTROLADA`

| Ruido | AUC | Prevalencia |
|---|---:|---:|
| 0,05 | **0,9986** | 0,4925 |
| 0,15 | **0,9860** | 0,4975 |
| 0,30 | **0,9659** | 0,5025 |

Permutación (100 repeticiones): AUC medio **0,496857**, desviación de azar **0,003143**
→ **sin fuga**.

*Cifras corregidas por la reconciliación científica: se citaban 0,998 / 0,990 / 0,971 y
0,4969, de una corrida con 30 permutaciones. Las cifras vigentes son **peores** y aun así
se adoptan.*

---

## 5. ADVERTENCIA PRINCIPAL

**El AUC = 1,000 del escenario A no es un logro y no se presenta como validación.**

Se midió por qué, sobre el **universo completo (4.274 unidades)**:

| Comprobación | Resultado |
|---|---|
| Acuerdo de `docentes>0` con la referencia | **0,9794** |
| Desacuerdos | 88, todos (referencia=0, regla=1) |

**La referencia es 97,94 % reproducible por una sola bandera.** El AUC alto mide
reconstruir una regla determinista sobre las mismas evidencias que el modelo recibe. No
mide calidad institucional independiente.

> Si se presentara como validación, R07 sería un fracaso metodológico disfrazado de éxito.

---

## 6. Defectos detectados y corregidos

| # | Sev. | Defecto | Corrección |
|---|---|---|---|
| D-01 | CRÍTICO | Referencia degenerada: 100 pos / 0 neg | Umbral 0,60→0,75 + dimensiones esenciales |
| D-02 | CRÍTICO | La rúbrica consumía `inscritos` (POSTERIOR) | Evidencia eliminada; filtro por `tipo` |
| D-03 | ALTO | Documentación declaraba peso 1,5 para el uso | Corregida |
| D-04 | MEDIO | Acta del ciego no ejercida | Se publica con huella |
| D-05 | MEDIO | `completitud_efectiva` daba 0,0 sin campos | Devuelve `None` |
| D-06 | MEDIO | Permutación medida en muestra → falso positivo | Fuera de muestra |

**D-01 en una línea:** una unidad con `creditos=0` y `docentes=0` puntuaba 0,6000 y
aprobaba; una con **menos** evidencia puntuaba 0,8889. La ausencia se premiaba sobre el
incumplimiento.

**D-02 en una línea:** el auditor adversarial detectó que la rúbrica usaba una evidencia
posterior a la publicación, y que la prueba que debía detectarlo era **ciega** porque
perturbaba un nombre fijo. Ambos corregidos y verificados.

---

## 7. Auditoría adversarial

Ejecutada por un agente **distinto** del constructor, sobre artefactos congelados.
Emitió **1 CRÍTICO, 1 ALTO, 1 MEDIO** y confirmó como correctos la firma del oráculo, la
rúbrica declarativa, el bootstrap agrupado y la CV anidada.

**Todos los hallazgos están resueltos y verificados** (véase
`09_AUDITORIA/RESOLUCION_HALLAZGOS_R07.md`).

**Limitación declarada por el propio auditor:** es independiente de **método**, no de
**modelo**. No sustituye revisión humana por pares.

---

## 8. Pruebas

| Suite | Resultado |
|---|---|
| `tests/r07` (nuevas) | **75 pasan**, 0 fallan |
| Suites rápidas completas | **842 pasan** (767 previas + 75 nuevas) |
| Fallos de entorno | 4 + 67 `PermissionError` de escritura en temporal del sandbox |

Los fallos de entorno son **idénticos antes y después** de los cambios: son una
restricción del sandbox, no un defecto del código. Se declaran.

---

## 9. Evolución autorrecursiva

- Catálogo de lecciones: **34 → 44** (10 nuevas de R07, 0 inválidas).
- 4 lecciones se marcaron **no concluyentes** (`generalizable=False`, una sola
  observación) en lugar de generalizarlas indebidamente.
- El validador rechaza una lección que declare generalidad con una sola observación: se
  corrigió la lección, **no la regla**.
- Guardas del motor intactas: no se promueve una mejora sin pruebas, sin auditoría ni sin
  aprobación del investigador cuando es crítica.

**Hallazgo metodológico del colaborador de evolución:** al probar la invariancia contra el
calibrador PAV real, el AUC **sí** cambia (0,9231 → 0,9176) porque la escalera introduce
empates y el AUC los pondera con 0,5. La afirmación «una transformación monótona no
cambia el AUC» solo es cierta si es **estrictamente** monótona.

---

## 10. Git

- Rama: `feature/sprint-03-r06-simulacion-evolucion`
- HEAD: **`34c2256`** (sin cambios)
- **0 commits** y **0 push** realizados
- R01–R06 **intactas**: `git status` no muestra modificaciones en rondas históricas
- Fuentes con hash idéntico antes y después

---

## 11. Entregables

```
BATCH3_1_ACTUALIZACION_V2/SPRINT_04_R07_DISCRIMINACION_AVANZADA/
  00_DISENO/                    8 documentos (fase previa)
  01_ORACULO/                   pendiente de volcado formal
  02_ALGORITMO/                 pendiente de volcado formal
  03_DATASETS/R07_<periodo>/    manifiesto de reproducibilidad
  04_RESULTADOS/R07_<periodo>/  resultado completo + resumen
  06_GRAFICAS/R07_<periodo>/    datos_graficas.json
  07_EXPORTACIONES/             tabla de trazabilidad
  08_INFORMES/                  ejecutivo, científico, limitaciones, matriz, cierre
  09_AUDITORIA/                 informe adversarial + resolución de hallazgos
  11_EVOLUCION_METODOLOGICA/    catálogo, changelog, historial, rechazadas

PLATAFORMA_VALIDACION_EXPERIMENTAL_TESIS/
  engines/r07/                  11 módulos del núcleo
  app/services/r07_*.py         4 servicios de aplicación
  tests/r07/                    75 pruebas
  engines/skills_evolution/     lecciones y guardas de R07
```

**Pendiente declarado:** `10_PRESENTACION` (PPTX) y figuras PNG en `06_GRAFICAS`.

---

## 12. Conclusión

R07 corrigió la causa raíz de R06 y lo demuestra con evidencia medida: la referencia dejó
de ser un sorteo, dejó de ser la autoridad, y las correlaciones juez–referencia pasaron de
≈ 0 a 0,31–0,72.

Pero **el resultado no se presenta como éxito**. El AUC institucional es tautológico y así
se declara. La contribución real de R07 no es una cifra: es haber construido un
procedimiento que **detecta y declara** sus propios defectos, incluidos tres que
invalidaban conclusiones y que se corrigieron antes de publicar.

> Una mejora moderada y reproducible es preferible a una métrica excelente obtenida
> mediante circularidad, fuga o ajuste artificial.
