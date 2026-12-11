# CIERRE SPRINT 03 — R06 · Simulación, calibración y evolución metodológica

**Repositorio:** `TesisGradosAutonomiaAgentesInteligenciaArtificial_V9`
**Sprints cubiertos:** `SPRINT_03_R06_SIMULACION_DECISIONES_Y_CALIBRACION` y
`SPRINT_04_EVOLUCION_METODOLOGICA_Y_FRONTEND`
**Rama:** `feature/sprint-03-r06-simulacion-evolucion` (creada desde `f6b0d2d`)
**Fecha:** 2026-12-10 · **Idioma:** español de Colombia (es-CO)

---

## 1. Resumen del cierre

El Sprint 03 construyó y ejecutó la ronda **R06** sobre datos reales de dos
periodos, produjo la cadena estadística completa, generó 16 gráficas y una
presentación de 26 diapositivas, y fue **auditado adversarialmente**. El Sprint 04
convirtió las lecciones de R01–R06 en un **motor de mejora autorrecursiva** con 34
lecciones verificadas, y añadió al frontend el panel de evolución metodológica.

**El resultado es metodológico.** R06 demuestra que el ciclo completo —simular,
referenciar, particionar, calibrar, evaluar y auditar— es ejecutable, reproducible
y auditable. **No** demuestra que el algoritmo sea institucionalmente válido.

---

## 2. Commits realizados

| # | Hash | Descripción | Archivos |
|---|---|---|---:|
| 1 | `d9ade50` | `feat(r06)`: motor de simulación, calibración y evaluación | 20 |
| 2 | `94376fd` | `feat(skills)`: motor de mejora autorrecursiva y lecciones | 7 |
| 3 | `18e10cf` | `feat(frontend)`: panel de evolución y rutas de API | 5 |
| 4 | `71aa500` | `docs(r06)`: sprint documental, resultados y auditoría | 62 |
| 5 | `706febb` | `docs(openspec)`: propuestas de R06 y de evolución | 2 |

**Total:** 96 archivos, 105.844 inserciones, 1 eliminación (edición aditiva).

**No se ejecutó `git push`.** La publicación es decisión del investigador.

---

## 3. Verificación de no regresión

| Verificación | Resultado |
|---|---|
| R01–R05 intactas | **SIN CAMBIOS** (`git diff` vacío sobre rutas históricas) |
| `openspec/specs/` intacto | **SIN CAMBIOS** |
| Fuentes de oferta | `no_modificado = True` en ambos periodos |
| Bóveda de seudonimización | **No accedida** |
| Datos personales en artefactos | **0** (verificado por auditoría) |
| Archivos Excel en Git | **Excluidos** por `.gitignore` |

---

## 4. Entregables producidos

### 4.1 Diseño (5)

`DIAGNOSTICO_R06.md` · `DISENO_EXPERIMENTAL_R06.md` · `PRECONDICIONES_R06.md` ·
`ARQUITECTURA_R06.md` · `CONTRATO_EXPERIMENTAL_R06.json`

### 4.2 Simulación y algoritmo

| Componente | Ubicación | Pruebas |
|---|---|---:|
| Núcleo de simulación | `engines/simulation/` (6 módulos) | Incluidas en `tests/r06` |
| Perfil de oferta | `app/services/r06_*.py` (6 módulos) | Incluidas |
| Motor de skills | `engines/skills_evolution/` (3 módulos) | 24 |
| Servicio de evolución | `app/services/evolucion_metodologica.py` | 14 |

### 4.3 Resultados

13 archivos JSON por periodo, en `03_RESULTADOS/` y `03_RESULTADOS_2026_1E/`:
metadatos, los dos primeros pasos, simulación, jueces, particiones, PAV, CORP,
bootstrap, flujos, unidades, mejora R06A y verificaciones.

### 4.4 Gráficas

**16 PNG** en `04_GRAFICAS/`, con su código generador y catálogo. Las 14
obligatorias más dos que documentan las correcciones.

### 4.5 Exportación Excel

Dos libros con **9 hojas** cada uno: registro con etapa alcanzada, probabilidades
por agente con ponderación, ponderación declarada, calibración PAV, bloques
isotónicos, pregrado, posgrado, etapas y flujos.

### 4.6 Presentación

`PRESENTACION_R06_EXPERIMENTO_DISCERNIMIENTO_INSTITUCIONAL.pptx` — **26
diapositivas**, 810 KB, con **notas del expositor en todas** (9.052 caracteres).

### 4.7 Informes

`INFORME_EJECUTIVO_R06.md` · `INFORME_CIENTIFICO_R06.md` · `LIMITACIONES_R06.md` ·
`GUIA_EJECUCION_R06.md` · `MATRIZ_ACEPTACION_R06.md` · `CIERRE_SPRINT_03.md`

### 4.8 Auditoría

`AUDITORIA_ADVERSARIAL_R06.md` (1.095 líneas) · `REVISION_MOTOR_MEJORA_R06.md`

### 4.9 Evolución metodológica

`SKILLS_VERSIONAMIENTO.md` · `CHANGELOG_SKILLS.md`

---

## 5. Resultados de la ejecución

| Indicador | 2026-1S | 2026-1E |
|---|---:|---:|
| Universo de unidades | 4.274 | 2.123 |
| Muestra | 240 | 240 |
| Particiones | 147 / 47 / 46 | 148 / 47 / 45 |
| Decisiones simuladas | 960 | 960 |
| Desacuerdos | 414 (tasa 0,413) | 312 (tasa 0,319) |
| Brier del combinado | 0,1498 → **0,1129** | 0,1791 → **0,1023** |
| ECE del combinado | 0,1872 → **0,0102** | 0,3058 → **0,0687** |
| Log Loss del combinado | 0,4814 → **0,3852** | 0,5496 → **0,3677** |
| Jueces que empeoran | **0 de 6** | **0 de 6** |
| Decisión R06A | `MEJORA_RECHAZADA` | `MEJORA_ACEPTADA` |

**Verificaciones, todas PASA en ambos periodos:** trazabilidad, no circularidad,
no fuga de particiones, TEST reservado e integridad de la fuente.

---

## 6. Correcciones realizadas durante el sprint

Ocho defectos reales, detectados midiendo y corregidos por diseño:

| # | Defecto | Corrección | Efecto medido |
|---|---|---|---|
| 1 | Jueces con señal sin varianza | Evidencia continua | De 2 a entre 22 y 72 valores distintos |
| 2 | Bloques PAV con n=2 | Regularización por tamaño mínimo | `n_min_bloque` seleccionado sin TEST |
| 3 | Niveles de probabilidad 0 y 1 | Acotación de Laplace | Log Loss de J5: 3,177 → 0,581 |
| 4 | `tasa_desacuerdo` = 1,1208 | Denominador con 4 pares, acotado | 0,413 (dentro de [0,1]) |
| 5 | Frecuencia de bloque mezclaba TRAIN y TEST | Dos campos separados | Tabla isotónica coherente |
| 6 | Reconstrucción de bloques perdía 391 de 400 | Agrupar por nivel | Cobertura 46/46 y 147/147 |
| 7 | Ausencia superaba al uso observado | Atenuación por cobertura | 0,928 vs 0,930 |
| 8 | Bucle de fusión sin tope | Tope y mínimo de bloques | No puede degradar el calibrador |

Noveno defecto: una decisión de Secretaría se registraba **sin reglas**; se
añadieron `SIM-SA-005`/`006` y una guarda estructural.

---

## 7. Hallazgos críticos de la auditoría (no corregidos, declarados)

| ID | Hallazgo | Consecuencia |
|---|---|---|
| `R06-A12-06` | `Y_ref_simulada` es función determinista de la autoridad en 240/240 unidades | **La comparación de flujos no es interpretable** |
| `R06-A04-07` | Un calibrador degenerado se publicó como azar | El AUC de 0,5 de J4 es colapso, no azar |
| `R06-A06-01` | El AUC varió 0,315 → 0,385 tras calibrar | Imposible bajo transformación monótona |
| `R06-A11-04` | `n_min_bloque = 0` y `fusiones = 0` | La regularización de bloques nunca actuó |

**Ocho conclusiones fueron retiradas** del informe científico y quedan declaradas
en `LIMITACIONES_R06.md` §9.

---

## 8. Estados finales

| Estado | Valor |
|---|---|
| Simulación | `SIMULACION_EJECUTADA` |
| Evaluación estadística | `EVALUACION_ESTADISTICA_EJECUTADA` |
| Validación humana | `VALIDACION_HUMANA_REAL_PENDIENTE` |
| Validación institucional | `VALIDACION_INSTITUCIONAL_PENDIENTE` |
| **`R06_VALIDADO`** | **NO SE DECLARA** |
| Auditoría | `APROBADO_CON_OBSERVACIONES` |

---

## 9. Pruebas

| Suite | Resultado |
|---|---|
| `tests/r06` | **64 pasan** |
| `tests/skills` | **38 pasan** (24 motor + 14 API) |
| `tests/statistical` + `discernment` | **393 pasan** |
| `tests/unit` + `privacy` + `adversarial` + `experimental` | **320 pasan** |
| `tests/integration` | **196 pasan** |
| **Línea base heredada** | **909 pasaban, 0 fallaban** |

Sin regresiones. La batería creció de 909 a más de 1.000 pruebas.

---

## 10. Evolución metodológica habilitada

### Motor implementado

`SKILL_RECURSIVE_IMPROVEMENT_ENGINE` con ocho etapas y **ocho guardas
verificadas por prueba**.

### Catálogo

**34 lecciones** con evidencia medida, cubriendo las diez familias exigidas.
Catálogo verificado: `PASA` (34 válidas, 0 inválidas, 0 familias faltantes).

### Skills

| Nivel | Estado |
|---|---|
| A — rectora de investigación | **PROPUESTA** (no promovida: exige autorización) |
| B — metodológicas | 8 existentes conservadas; 9 propuestas |
| C — dominio y ronda | Implementado |
| D — aprendizaje | **IMPLEMENTADO** |

**Ninguna skill canónica fue modificada.** El motor escribe fichas de versión y
changelog; la modificación de `.agents/skills/` requiere autorización explícita.

### Frontend

Vista 13 con cinco paneles operativos, consumiendo datos reales de la API.

---

## 11. Cómo activar la evolución al cerrar R07 y las siguientes rondas

El procedimiento queda implementado y es reutilizable:

```powershell
# 1. Cerrar la ronda: siembra lecciones, inventaría skills y verifica el catálogo
Invoke-RestMethod -Method Post -Uri "http://127.0.0.1:8077/api/evolucion/cierre-ronda?ronda=R07"

# 2. Ver el estado de la evolución
Invoke-RestMethod -Uri "http://127.0.0.1:8077/api/evolucion/panel"
```

**Pasos obligatorios al cerrar cada ronda:**

1. Recolectar los artefactos de la ronda.
2. Extraer hallazgos y clasificarlos por alcance.
3. Detectar las skills afectadas.
4. Generar propuestas con evidencia y criterio de aceptación.
5. Ejecutar las pruebas de regresión.
6. Solicitar la auditoría adversarial a un **agente distinto**.
7. Obtener aprobación del investigador si la instrucción es crítica.
8. Versionar la skill aprobada y actualizar el changelog.
9. Actualizar el frontend y OpenSpec.
10. Preparar los cambios de Git.

**Regla que el motor impone y que no puede saltarse:** una propuesta sin pruebas
en verde, sin auditoría o sin aprobación humana —cuando es crítica— **no puede
promoverse**. Está verificado por prueba, no por convención.

---

## 12. Limitaciones que persisten

1. **Sin validación humana real.**
2. **Sin validación institucional.**
3. **Muestra piloto** de 240 unidades; TEST de 46 y 45.
4. **El algoritmo no supera la constante trivial** en calibración.
5. **AUC de 0,53 a 0,55**: calibra pero apenas discrimina.
6. **La comparación de flujos no es interpretable** por construcción.
7. **La regularización de bloques nunca actuó** en esta muestra.
8. **TEST se consumió** en la decisión de promoción de R06A.
9. **Sin segundo dominio**: solo generalidad estructural.
10. **El auditor no es independiente de modelo**, solo de método.

---

## 13. Declaraciones que NO se emiten

`VALIDACION_HUMANA_REAL` · `VALIDACION_INSTITUCIONAL_REAL` ·
`INSTITUCIONALIZADO_VERIFICADO` · `GENERALIZACION_EMPIRICA_ENTRE_DOMINIOS` ·
`SUPERIORIDAD_DE_UN_FLUJO` · `R06_VALIDADO`

---

## 14. Siguiente paso propuesto

1. **Obtener decisiones humanas reales** de un panel autorizado: es la única vía
   para pasar de `VALIDACION_HUMANA_REAL_PENDIENTE` a validación efectiva.
2. **Corregir la circularidad de la referencia** derivándola de la trayectoria
   completa en lugar de la decisión de un solo rol.
3. **Resolver la regularización inoperante**: revisar por qué `n_min_bloque` se
   selecciona como 0 y si el criterio de selección es el adecuado.
4. **Ampliar la muestra** para estabilizar los intervalos.
5. **Incorporar evidencia académica posterior** (notas) si se autoriza.

Ninguno de estos pasos se ejecuta sin autorización del investigador.
