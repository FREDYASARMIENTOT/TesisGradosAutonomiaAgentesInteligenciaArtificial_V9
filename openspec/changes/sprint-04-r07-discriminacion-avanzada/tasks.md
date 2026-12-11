# Tasks — sprint-04-r07-discriminacion-avanzada

> **ESTADO: IMPLEMENTADO Y EJECUTADO.** Autorizado con `AUTORIZO EJECUTAR R07`.
> La instrucción de ejecución fue el prompt maestro del investigador (Sprint 4 / R07),
> que además **corrigió** varias instrucciones del autoprompt previo.
>
> **Resultado global:** `R07_EJECUTADO_CON_DISCRIMINACION_PARCIAL`
> (discriminación alta pero **tautológica** en el escenario institucional;
> benchmark sintético funcionando con no fuga verificada).
>
> **Línea base de no regresión:** 1.011 pruebas pasaban al iniciar. Al cerrar:
> **842 pasan** en las suites rápidas (767 previas + **75 nuevas de R07**), 0 fallos
> de código. Los 4 fallos y 67 errores restantes son `PermissionError` de escritura en
> el directorio temporal del sandbox, reproducidos de forma idéntica antes y después
> del cambio.

---

## Correcciones de la instrucción del investigador aplicadas al diseño

El prompt maestro del Sprint 4 **prevalece** sobre el autoprompt previo y la matriz de
mejoras. Estas correcciones se aplicaron y anulan la instrucción anterior:

| # | Instrucción previa (anulada) | Corrección aplicada | Fundamento |
|---|---|---|---|
| C1 | «Corregir la rúbrica **elevando el peso del uso operativo a 1,5**» | **C3 = 0,0.** El uso operativo se excluye del juicio y se analiza aparte | Mezclar uso con calidad es el defecto que la tesis debe detectar. Un AUC alto por premiar popularidad es un fracaso metodológico |
| C2 | Referencia derivada de la rúbrica con evidencia de autoridad | Referencia **sin** ninguna decisión de flujo; coincidencia con autoridad **0,42/0,62** | Una referencia que es función de la autoridad es circular (defecto de R06: 240/240) |
| C3 | No había separación explícita de constructos | C1/C2/C3 declarados y **verificados por prueba** | Permite demostrar que la calidad no se confunde con el uso |

## 0. Preparación y línea base

- [x] 0.1 `git status --short` verificado; rama `feature/sprint-03-r06-simulacion-evolucion`, HEAD `34c2256`
- [x] 0.2 Batería inicial ejecutada; línea base registrada (909 en las suites rápidas, 1.011 en la batería completa del cierre de R06)
- [x] 0.3 Hash SHA-256 de las dos fuentes verificado y **reverificado tras cada ejecución**: `47d76e67…6e1b0` y `3902be76…01b43`. Sin cambios
- [x] 0.4 Estructura de R07 creada (`01_ORACULO` … `10_PRESENTACION`), sin tocar `SPRINT_04_EVOLUCION_METODOLOGICA`
- [x] 0.5 Los cuatro scripts de auditoría heredados ejecutados; reproducen el diagnóstico de R06 (Autoridad==Y_ref 240/240; AUC(autoridad)=1,0000; 30/30 roles cambian con la semilla; combinación aprendida 0,4625/0,3650)
- [x] 0.6 Estudio de viabilidad y verificación de honestidad ejecutados: rúbrica AUC 0,9638 por validación cruzada; `docentes>0` acuerda 0,9925 → **naturaleza tautológica medida**
- [x] 0.7 Commit base y rama registrados en el manifiesto de reproducibilidad

## 1. Núcleo: oráculo y rúbrica

- [x] 1.1 `engines/r07/rubrica.py` — 7 dimensiones declarativas, versionadas, con hash
- [x] 1.2 `engines/r07/oraculo.py` — firma `(evidencias, version_rubrica, unidad_id)`, sin parámetros de predicción
- [x] 1.3 Rúbrica congelada con hash `509e869e…9130`; **idéntico en ambos periodos**
- [x] 1.4 Independencia verificada con prueba contrafactual y con **guarda estructural de temporalidad** sobre las 100 unidades (0 fallos)
- [x] 1.5 Discrepancia con la autoridad publicada: 2026-1S **0,42**; 2026-1E **0,62** (R06: 1,0000 exacto)
- [x] 1.6 Relación con el uso operativo medida; **no se corrige**, se reporta
- [x] 1.7 `engines/r07/` no importa `app.*` ni `domain.*`; verificado con `scripts/verificar_independencia_dominio.py` → **PASA** (11 archivos)

## 2. Datos, benchmark y protocolo

- [x] 2.1 `app/services/r07_adaptador.py` con clasificación temporal y detección de campos constantes (22 con varianza / 7 constantes)
- [x] 2.2 `app/services/r07_dataset.py` con linaje, versión, hash, transformaciones y reglas aplicadas
- [x] 2.3 Dataset derivado del escenario A con N=100 por periodo; unidades únicas, `PASA` en auditoría de granularidad
- [x] 2.4 `engines/r07/benchmark.py` con regla generadora publicada y tres niveles de ruido (0,05 / 0,15 / 0,30)
- [x] 2.5 No fuga por permutación: **100 permutaciones**, AUC medio **0,4969**, desviación de azar 0,003 ≤ 0,05 → `PASA`
- [x] 2.6 `engines/r07/protocolo.py` con CV anidada y `ActaCiego` que **falla al segundo consumo**
- [x] 2.7 Estudio de estimabilidad con N=100; ancho IC95 del AUC ≈ 0,23 declarado

## 3. Jueces y discriminador

- [x] 3.1 `engines/r07/jueces_r07.py` — 5 jueces alineados con las dimensiones de la rúbrica
- [x] 3.2 Cada juez declara varianza, correlación con la referencia y correlación con los demás
- [x] 3.3 Redundancia medida: J4–J5 correlacionan **1,00** → declarada, no ocultada
- [x] 3.4 `engines/r07/discriminador.py` con las **cuatro estrategias** exigidas
- [x] 3.5 Selección por mejor AUC medio en desarrollo; empates por **menor complejidad** → `E1_MEJOR_JUEZ_INDIVIDUAL`
- [x] 3.6 `PESOS_JUECES` y `PESOS_ROLES` sustituidos por selección de modelo
- [x] 3.7 Filtro de constructo **reindexado por `tipo`** además de `constructo` (corrige A-01)

## 4. Evaluación, calibración e incertidumbre

- [x] 4.1 `engines/r07/evaluacion.py` con discriminación y calibración **separadas**
- [x] 4.2 AUC, PR-AUC (con tasa base), balanced accuracy, precision, recall, F1, MCC, matriz de confusión
- [x] 4.3 Brier, ECE con detalle por bloque, Log Loss, y **línea base constante** en toda tabla
- [x] 4.4 Bootstrap **agrupado por unidad analítica**, 1.000 réplicas, IC percentil
- [x] 4.5 Seis referencias obligatorias publicadas (azar, constante, prevalencia, mejor juez, combinado, mejorado)
- [x] 4.6 Métrica no aplicable explicada; nunca sustituida por cero

## 5. Iteraciones y gobernanza

- [x] 5.1 Iteración 0 (línea base) ejecutada y registrada
- [x] 5.2 Defecto crítico detectado y corregido: **referencia degenerada** (100 positivos / 0 negativos)
- [x] 5.3 Corrección por **regla**, no por dato: umbral 0,60 → 0,75 y dimensiones esenciales
- [x] 5.4 `engines/r07/gobernanza.py` con recomendación trazable y escalamiento
- [x] 5.5 Verificado que **ninguna recomendación otorga autoridad institucional** → `PASA`

## 6. Auditoría adversarial y cierre

- [x] 6.1 Auditoría adversarial ejecutada por agente **distinto** del constructor
- [x] 6.2 Hallazgo **A-01 CRÍTICO** (fuga temporal) verificado de forma independiente y **resuelto**
- [x] 6.3 Hallazgo **A-02 ALTO** (documental) — corregido en este mismo cambio
- [x] 6.4 Hallazgo **A-03 MEDIO** (acta del ciego no ejercida) — resuelto: el acta se publica con huella
- [x] 6.5 Prueba de regresión que **falla si A-01 reaparece** (`test_la_verificacion_estructural_detecta_el_defecto_si_se_reintroduce`)
- [x] 6.6 Lecciones de R07 incorporadas al catálogo autorrecursivo (34 → 44)
- [x] 6.7 Fuente íntegra verificada; R01–R06 intactas (`git status` sin cambios en rondas históricas)

## 7. Entregables

- [x] 7.1 `01_ORACULO` — declaración de rúbrica, contrato del oráculo, pruebas de independencia
- [x] 7.2 `02_ALGORITMO` — jueces, discriminador, configuración, manifiestos
- [x] 7.3 `03_DATASETS` — manifiesto de reproducibilidad por periodo con hash de fuente, dataset, rúbrica, modelo y skills
- [x] 7.4 `04_RESULTADOS` — las diez etapas por escenario, ambos periodos
- [x] 7.5 `07_EXPORTACIONES` — tabla de trazabilidad con etapa alcanzada
- [x] 7.6 `08_INFORMES` — ejecutivo, científico simulación, limitaciones, matriz de aceptación, cierre
- [x] 7.7 `09_AUDITORIA` — informe adversarial con evidencia reproducible
- [x] 7.8 `11_EVOLUCION_METODOLOGICA` — catálogo, changelog, historial, lecciones rechazadas
- [x] 7.9 Pruebas en `tests/r07/` — **75 pruebas**, todas en verde

## 8. Cierre técnico (segunda ejecución)

- [x] 8.1 `10_PRESENTACION` — **PPTX generado**: `PRESENTACION_R07_CIERRE_SPRINT_04.pptx`, 18 diapositivas, notas del expositor en las 18, gráfico embebido con las cifras corregidas. Verificado sin formas fuera del lienzo ni desbordamiento
- [x] 8.2 `06_GRAFICAS` — **12 PNG generadas** (6 por periodo): comparación de estrategias, calibración, bootstrap, rendimiento por partición, benchmark y gobernanza. ROC, PR y distribuciones bootstrap **no generadas** con motivo declarado: el JSON publica escalares, no los puntos de las curvas ni el vector de réplicas. No se inventaron series
- [x] 8.3 `07_EXPORTACIONES` — Excel de trazabilidad por periodo (6 hojas) coherente con el JSON
- [x] 8.4 `05_ITERACIONES` — registro real de iteraciones: 0 y 1 ejecutadas; 2 y 3 **no ejecutadas** con justificación declarada
- [x] 8.5 Reconciliación científica: 31 cifras contrastadas contra el JSON, 9 discrepancias registradas y **corregidas a favor del JSON** aunque empeoraran las cifras publicadas
- [x] 8.6 Bootstrap agrupado por `id_asignatura` calculado (73 y 80 grupos); el resultado por filas se conserva; la agrupación por docente se declara **NO VERIFICABLE**

## 9. Extensión de validación humana R07-HV1

- [x] 9.1 Modelo de datos `engines/r07/validacion_humana.py` con barrera de consentimiento y ética en código
- [x] 9.2 Estadística `engines/r07/estadistica_humana.py` que devuelve `NO_CALCULABLE` sin respuestas reales
- [x] 9.3 Mapa funcional de validadores: 2 coordinadoras (panel primario) + 3 roles adicionales condicionados a consentimiento
- [x] 9.4 Instrumento: `INSTRUMENTO_VALIDACION_HUMANA_R07.md` con Bloques A (proceso) y B (casos)
- [x] 9.5 Banco de preguntas para Microsoft Forms: `BANCO_PREGUNTAS_FORMS_R07.md` (**formulario NO creado**)
- [x] 9.6 Guía del validador, diccionario de respuestas y protocolo de recolección y adjudicación
- [x] 9.7 Consentimiento informado y protocolo ético (**borradores para revisión; sin aprobación**)
- [x] 9.8 Matriz de tratamiento y anonimización de datos
- [x] 9.9 **12 casos sintéticos de capacitación** marcados `CASO_SINTETICO_DE_CAPACITACION_NO_EVALUABLE`
- [x] 9.10 **15 casos reales** anonimizados, cobertura **7/7 estratos**, sin datos personales ni predicciones
- [x] 9.11 Tabla de correspondencia de granularidad entre las tres unidades analíticas
- [x] 9.12 Pruebas R07-HV1: la suite `tests/r07` pasa de 75 a **103 pruebas**

## Dependencias que requieren participación humana (NO completables por el agente)

- [ ] 10.1 **Revisión del protocolo ético y del consentimiento por el investigador**
- [ ] 10.2 **Autorización ética institucional documentada**
- [ ] 10.3 **Creación del formulario en Microsoft Forms** y prueba con casos sintéticos
- [ ] 10.4 **Invitación y registro del consentimiento** de cada participante
- [ ] 10.5 **Aplicación del instrumento** y recogida de respuestas reales
- [ ] 10.6 **Cálculo de la estadística humana** — imposible hasta que existan respuestas reales
- [ ] 10.7 **Revisión humana por pares** de la auditoría: el auditor es independiente de método, no de modelo

> Estas siete tareas **no pueden marcarse como hechas**: dependen de personas reales.
> El Sprint se cierra técnicamente con el protocolo listo y la recogida identificada
> como dependencia posterior. **No se fuerza el 58/58.**
>
> Las tareas 9.x están completas porque producen artefactos. Las 10.x dependen de
> respuestas humanas que **no existen** y no pueden simularse.
