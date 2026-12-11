# INFORME DE CIERRE TÉCNICO — SPRINT 04 / R07

**Proyecto:** `TesisGradosAutonomiaAgentesInteligenciaArtificial_V9`
**Aplicación:** `PLATAFORMA_VALIDACION_EXPERIMENTAL_TESIS`
**Sprint:** `SPRINT_04_R07_DISCRIMINACION_AVANZADA`
**Fecha de cierre:** 2026-12-10 · **Idioma:** español de Colombia (es-CO)

**Estados finales:**

| Ámbito | Estado |
|---|---|
| Ejecución experimental | `R07_EJECUTADO_CON_DISCRIMINACION_PARCIAL` |
| Extensión humana | `PROTOCOLO_VALIDACION_HUMANA_PREPARADO` |
| Ejecución humana | `EVALUACION_HUMANA_NO_EJECUTADA` |

---

## 1. Estado inicial y final del repositorio

### 1.1 Estado inicial

| Aspecto | Valor |
|---|---|
| Rama | `feature/sprint-03-r06-simulacion-evolucion` |
| HEAD | `34c2256dcefb9ca5ab3e885a50be399697c8f15a` |
| Archivos modificados | 2 (`LECCIONES_ACUMULADAS.json`, `skills_evolution/__init__.py`) |
| Archivos nuevos | 37 |
| R01–R06 modificadas | **Ninguna** |

El registro previo mencionaba 67 archivos. La diferencia se explica: eran 39 entradas en `git status --short`, de las cuales varias son directorios nuevos que Git colapsa en una línea. Se verificó con `git status --porcelain` y no había cambios de terceros que conservar.

### 1.2 Estado final

| Aspecto | Valor |
|---|---|
| HEAD | `34c2256` — **sin cambios** |
| Commits | **0** |
| Push | **0** |
| R01–R06 modificadas | **Ninguna** |
| SHA-256 fuentes 2026-1S | `47d76e67…6e1b0` (idéntico) |
| SHA-256 fuentes 2026-1E | `3902be76…01b43` (idéntico) |

---

## 2. Anexos inspeccionados y versiones utilizadas

### 2.1 Hallazgo de disponibilidad

**Ninguno de los 8 anexos solicitados está en V9.** Existen en V8:

`D:\Proyectos\TesisGradosAutonomiaAgentesInteligenciaArtificial_V8\Contenido de la version 7\`

| # | Documento | Versión usada | Estado |
|---|---|---|---|
| 1 | `Set_Preguntas_Consolidacion.md` | v0.1 · 21-oct-2026 | Inspeccionado |
| 2 | `Acta_Levantamiento_QM_Oferta_Academica.md` | **v0.3** · 27-oct-2026 | Inspeccionado (vigente) |
| 3 | `Acta_Levantamiento_QM_Oferta_Academica.docx` | v0.3 | Presente (misma acta) |
| 4 | `Acta_Levantamiento_QM_Oferta_Academica2510.docx` | v0.2 · 25-oct-2026 | **Previa**, conservada |
| 5 | `Anexo_Evidencia_Oferta_2025-2.md` | v0.1 · 27-oct-2026 | Inspeccionado |
| 6 | `Gestion_Organizacional_de_la_Oferta_Academica.md` | v1.0 · 25-oct-2026 | Inspeccionado |
| 7 | `PR-I_Oferta_Academica_UR.md` | v0.8 | Inspeccionado (**borrador**) |
| 8 | `Registro_Gestion_Decanos_y_Director.md` | v0.1 · 21-oct-2026 | Inspeccionado |

**Precedencia aplicada:** el acta v0.3 actualiza la v0.2; se conserva la anterior para trazabilidad. El **PR-I v0.8 se trató como borrador de reconstrucción pendiente de validación**, no como norma certificada. El documento de gestión organizacional se trató como **propuesta de proceso**, no como política aprobada.

### 2.2 Verificación de las cifras del Anexo 2025-2 contra el Excel fuente

El Excel **sí está en V9** (`10_RefeConten\CONSOLIDADO OFERTA 2025-2_v5_30.05.2025.xlsx`), lo que permitió verificar el anexo contra la fuente primaria.

| Cifra | Anexo | Fuente real | Veredicto |
|---|---|---|---|
| Filas con código | 351 | **351** | **CONFIRMADA** |
| Combinaciones (código, grupo, actividad) | 216 | **216** | **CONFIRMADA** |
| Cupos sumados por fila | 6.266 | **6.266** | **CONFIRMADA** |
| Cupos por grupo-actividad | 3.871 | **3.871** | **CONFIRMADA** |
| Filas de Ciencias Naturales | 326 | **326** | **CONFIRMADA** |
| Filas `SOLICITADO` | 22 | **22** | **CONFIRMADA** |
| Columnas totales | 118 | **118** | **CONFIRMADA** |
| Hoja `dependencias` | 23 filas | **23** | **CONFIRMADA** |
| Máximo de bloques por grupo | 10 | **10** | **CONFIRMADA** |
| Grupos con 2 a 10 bloques | 38 | **43** | **DISCREPANCIA** |
| Columnas vacías | 87 | **88** | **DISCREPANCIA** (definición de borde) |

**Las dos discrepancias se declaran.** La de 43 frente a 38 es real: probablemente el anexo excluyó grupos en estado `APAGADO` o `LIMITE`. La de 87/88 depende de dónde se sitúe el borde del bloque vacío (AF–DN).

> **Alcance declarado.** Estas cifras describen **ese** archivo (2025-2 v5, 30-may-2025). No se extrapolan a la Universidad ni a otros periodos.

---

## 3. Mapa funcional de validadores

### 3.1 Panel primario

| Identificador funcional | Rol documentado | Ámbito | Fuente |
|---|---|---|---|
| `VAL_COORD_CLAUSTRO` | Coordinación de programas, sede Claustro | Claustro | Registro §1 · PR-I §3 |
| `VAL_COORD_QUINTA_MUTIS` | Coordinación de programas, sede Quinta de Mutis | Quinta de Mutis | Acta QM · Registro §1 |

### 3.2 Roles adicionales (condicionados)

| Identificador | Rol | Competencia | Condición |
|---|---|---|---|
| `VAL_SECRETARIA_ECI` | Secretaría Académica ECI | Cargue, registro, radicación | Consentimiento + verificación |
| `VAL_HABITAT` | Hábitat | Espacios, asignación de salón | **Hábitat nunca fue entrevistado** |
| `VAL_DECANATURA_ECI` | Decanatura ECI | Aprobación, presupuesto | Consentimiento + verificación |

**Ninguno está habilitado.** `habilitado_para_evaluar` exige participación confirmada **y** consentimiento **y** autorización ética. Los tres están en falso para las cinco personas.

**Corrección de atribución respetada:** la responsable de proyección en la ECI es Jeimy Sáenz (Claustro). **Yeimy Molina es otra persona**, de la Escuela de Administración, y no se incluyó.

---

## 4. Diseño del protocolo humano

### 4.1 Distinción de tres validaciones

| | Naturaleza | Otorga autoridad institucional |
|---|---|---|
| **V1** | Validación de contenido del proceso | **No** |
| **V2** | Validación humana experta de casos | **No** |
| **V3** | Validación institucional formal | Sí, y **no se deriva de V1 ni V2** |

Esta distinción se declara **en el propio consentimiento**, para proteger tanto a la persona como a la validez del estudio.

### 4.2 Congelamiento previo

| Elemento | Valor congelado |
|---|---|
| Instrumento | `R07-HV1-INSTR-1.0.0` |
| Rúbrica | `RUBRICA_R07_V2.0.0` |
| Hash rúbrica | `509e869ef69f771b01e9ef675b70ba705cc7d6c3e2593ada2990d104da399130` |
| Constructos evaluables | **C1 y C2 únicamente** (C3 prohibido) |
| Escala | 5 categorías con abstención |
| Conjunto de casos | 15 casos, hash por expediente |
| Semilla | `20260707` |

**No se reutiliza el ciego de R07**: su acta ya fue consumida una sola vez.

### 4.3 Barrera ética implementada en código

```python
es_evidencia_utilizable = (
    origen_respuesta == "HUMANA_REAL"
    and estado_consentimiento == "OTORGADO"
    and estado_autorizacion_etica == "OTORGADO"
)
```

Consecuencias verificadas por prueba: una respuesta simulada nunca es evidencia; sin consentimiento **o** sin autorización ética, la respuesta se excluye y se contabiliza.

---

## 5. Consideraciones éticas

### 5.1 Situación acreditada

| Hecho | Estado |
|---|---|
| Consentimiento para esta actividad | **NO EXISTE** |
| Autorización ética | **NO ACREDITADA** |
| Autorización de tratamiento de datos | **NO EXISTE** |

**Evidencia documental:** la pregunta **5.1 [E]** del set de consolidación —«¿Cómo se registra el consentimiento de las coordinadoras que actúan como humanas del ciclo?»— está listada como **abierta**. Eso confirma que el consentimiento no existe.

### 5.2 Regla aplicada

> **Una participación anterior no implica consentimiento para una finalidad nueva.**
> El levantamiento de octubre de 2026 buscaba reconstruir el proceso. `R07-HV1` busca
> obtener juicios expertos como datos de investigación. Son finalidades distintas.

### 5.3 Riesgo de identificación indirecta — declarado, no eliminado

El panel es de **2 a 5 personas**, y las coordinaciones de la ECI son pocas y públicamente conocidas. Un identificador como `VAL_COORD_CLAUSTRO` es **reidentificable** por quien conozca la estructura.

**Mitigación:** resultados agregados, sin respuestas individuales atribuibles, declaración del tamaño del panel en toda publicación.

**No es posible anonimizar por completo un panel de dos coordinadoras identificables.** Se declara.

### 5.4 Documentos generados

- `CONSENTIMIENTO_INFORMADO_VALIDACION_HUMANA_R07.md`
- `PROTOCOLO_ETICO_VALIDACION_HUMANA_R07.md` (incluye matriz de tratamiento)

Ambos son **borradores para revisión**, no formatos institucionales aprobados.

---

## 6. Muestra propuesta y justificación

### 6.1 Conjunto de casos reales

| Aspecto | Valor |
|---|---|
| Universo combinado | 6.397 unidades (2026-1S + 2026-1E) |
| Casos seleccionados | **15** |
| Método | Cobertura garantizada por estratos, acumulativa |
| Semilla | `20260707` |
| Sal de seudonimización | `326f7a42dbc2` |
| Cobertura del universo | 0,23 % |
| Ciego de R07 reutilizado | **No** |

### 6.2 Cobertura de estratos: **7/7**

| Estrato | Disponibles | En la muestra |
|---|---:|---:|
| E1 Evidencia suficiente | 3.291 | 4 |
| E2 Evidencia ausente | 3.103 | 10 |
| E3 Contradicción | 3 | 1 |
| E4 Evidencia posterior | 5.885 | 15 |
| E5 Necesita revisión | 3.106 | 11 |
| E6 Bloque/actividad | 3.599 | 6 |
| E7 Ambigüedad de identidad | 6.397 | 15 |

### 6.3 Defecto corregido en la selección

**Primera versión:** clasificación por estrato **excluyente** con cadena de `return`. Resultado: E1, E4 y E5 quedaron **vacíos**. Causa medida:

- **E5 inalcanzable:** requiere que falten `creditos` o `docentes`, pero E2 los capturaba antes.
- **E4 nunca evaluado:** no había rama que lo asignara.
- **E1 absorbido:** E6 (2.811 casos) y E7 (4.274, el universo entero sin plan) lo eclipsaban.

**Corrección:** clasificación **acumulativa** —un caso cubre varios estratos— y selección por cobertura garantizada. Resultado: **7/7**.

### 6.4 Alcance estadístico

| Aspecto | Valor |
|---|---|
| Validadores previstos | 2 (panel primario) |
| Casos por validador | 10–15 |
| Subconjunto común | Por definir |
| Alcance | **Piloto experto exploratorio** |

**Con dos evaluadores no hay inferencia poblacional.** Kappa será calculable solo sobre el subconjunto común y con intervalo amplio.

---

## 7. Casos sintéticos de capacitación

**12 casos**, uno por escenario exigido, todos marcados `CASO_SINTETICO_DE_CAPACITACION_NO_EVALUABLE` y con `evaluable_cientificamente = false`.

| # | Escenario | id_caso |
|---|---|---|
| 1 | Registro con información suficiente | `HV1-C01-REGISTRO-SUFICIENTE` |
| 2 | Datos faltantes | `HV1-C02-DATOS-FALTANTES` |
| 3 | Grupo repetido en varios bloques | `HV1-C03-GRUPO-REPETIDO-BLOQUES` |
| 4 | Cruce docente aparente por duplicación | `HV1-C04-CRUCE-DOCENTE-APARENTE` |
| 5 | Asignatura compartida | `HV1-C05-ASIGNATURA-COMPARTIDA` |
| 6 | Asignatura combinada | `HV1-C06-ASIGNATURA-COMBINADA` |
| 7 | Dependencia teoría-práctica | `HV1-C07-DEPENDENCIA-TEORIA-PRACTICA` |
| 8 | Incompatibilidad actividad-espacio | `HV1-C08-INCOMPATIBILIDAD-ACTIVIDAD-ESPACIO` |
| 9 | Regla de apertura en conflicto | `HV1-C09-REGLA-APERTURA-EN-CONFLICTO` |
| 10 | Evidencia posterior | `HV1-C10-EVIDENCIA-POSTERIOR` |
| 11 | Estado contradictorio entre campos | `HV1-C11-ESTADO-CONTRADICTORIO` |
| 12 | Escalar a Decanatura o Hábitat | `HV1-C12-ESCALAMIENTO-DECANATURA-HABITAT` |

**Verificado:** cero datos personales, con control negativo que confirma que los detectores funcionan. Identificadores sintéticos (`SYN-1xx`), ningún código real.

---

## 8. Instrumento para Forms

| Documento | Función |
|---|---|
| `INSTRUMENTO_VALIDACION_HUMANA_R07.md` | Instrumento completo: Bloque A (proceso) y Bloque B (casos) |
| `BANCO_PREGUNTAS_FORMS_R07.md` | Preguntas listas para transcribir, con configuración del formulario |
| `GUIA_DEL_VALIDADOR_R07.md` | Guía de acompañamiento |
| `DICCIONARIO_RESPUESTAS_VALIDACION_HUMANA_R07.md` | Significado exacto de cada campo y valor |
| `PROTOCOLO_RECOLECCION_Y_ADJUDICACION_R07.md` | Congelamiento, asignación, adjudicación, análisis |

**Plataforma: Microsoft Forms** — decisión registrada **D-03**: «El instrumento se aplica en Forms, no en aplicación web propia» (correo del director).

**El formulario NO ha sido creado.** No se contactó a ninguna persona.

### Preguntas que el instrumento NO hace

- No revela predicciones del sistema.
- No pide confirmar una respuesta de la IA.
- No pide aprobar la rúbrica ni el sistema.
- No pide evaluar el desempeño de personas.
- No pide jerarquizar los umbrales en conflicto como si hubiera uno vigente.

---

## 9. Modelo de datos humano

Identificador de la extensión: **`R07_HV1`**. Etiqueta: **`Y_HUMAN_EXPERT`** (nunca `Y_REAL`).

Campos por evaluación: `id_evaluacion`, `id_caso`, `id_validador_funcional`, `version_instrumento`, `version_rubrica`, `fecha_evaluacion`, `constructo`, `clasificacion`, `confianza`, `justificacion`, `fuentes_consultadas`, `temporalidad_verificada`, `evidencia_suficiente`, `regla_aplicada`, `remision_requerida`, `accion_sugerida`, `observaciones`, `estado_consentimiento`, `estado_autorizacion_etica`, `hash_expediente`, `hash_respuesta`, `origen_respuesta`.

**Ningún nombre ni correo entra en las tablas de evaluación.** El mapa `id_funcional ↔ nombre` vive fuera de los artefactos públicos y fuera de Git.

**Sesgo de incorporación declarado:** los validadores participaron en la reconstrucción del proceso y pudieron aportar criterios al diseño. Sus juicios **no son una referencia completamente independiente**. Esto limita la conclusión a validez de contenido y consistencia interpretativa, no a independencia absoluta del oráculo.

---

## 10. Estadística prevista

| Métrica | Requisito | Estado actual |
|---|---|---|
| Descriptivos | ≥ 1 respuesta utilizable | **`NO_CALCULABLE`** |
| Acuerdo porcentual | Subconjunto común | **`NO_CALCULABLE`** |
| Cohen's Kappa | Mismos casos, ≥ 2 | **`NO_CALCULABLE`** |
| Desacuerdos por dimensión | ≥ 1 caso con 2 juicios | **`NO_CALCULABLE`** |
| Sensibilidad humana vs oráculo | — | **`NO_CALCULABLE` por diseño** |
| Combinación con benchmark | — | **`NO_CALCULABLE` por diseño** |

### Métricas que NO se calculan, con motivo

| Métrica | Motivo |
|---|---|
| Sensibilidad/especificidad humana vs oráculo R07 | El oráculo es una rúbrica determinista, **no** una verdad institucional |
| Combinación con el benchmark sintético | Escenarios distintos no se agregan |
| Kappa sin casos comunes | Cifra sin significado |
| Consenso como sustituto del acuerdo inicial | Son eventos distintos |

---

## 11. Reconciliación de resultados

La reconciliación contrastó **31 cifras por periodo** contra el JSON de ejecución.

### 11.1 Discrepancias encontradas y corregidas

| Cifra | Informe | JSON | Veredicto |
|---|---|---|---|
| Permutaciones ejecutadas | 30 (en RESULTADO) vs 100 (en científico) | **100** | Corregido a 100 |
| Permutación AUC medio | 0,480 / 0,4969 | **0,496857** | Corregido |
| Benchmark ruido 0,15 | 0,990 | **0,9860** | **Corregido a la baja** |
| Benchmark ruido 0,30 | 0,971 | **0,9659** | **Corregido a la baja** |
| Benchmark ruido 0,05 | 0,998 | **0,9986** | Corregido |
| Réplicas de bootstrap | 300 | **1.000** | Corregido |

> **Las dos correcciones del benchmark empeoran las cifras publicadas y aun así se
> aplicaron.** No se resolvió ninguna discrepancia escogiendo el valor favorable.

### 11.2 Bootstrap: qué se ejecutó realmente

**Se ejecutó por filas.** `r07_ejecutor.py` llama `bootstrap_metrica` **sin** el parámetro `grupos`.

**Contradicción interna del JSON declarada:** `metodo_remuestreo="filas"` frente a `unidad_remuestreo="unidad analitica (no fila)"`. Gana la primera, que es la etiqueta que el motor estadístico escribe según lo que ejecutó.

**Bootstrap agrupado recalculado:**

| Periodo | Por filas (publicado) | Por grupos `id_asignatura` |
|---|---|---|
| 2026-1S | IC [1,0000, 1,0000] | **73 grupos** → IC [1,0000, 1,0000] |
| 2026-1E | IC [0,9385, 1,0000] | **80 grupos** → IC [0,9381, 1,0000] |

**Se conserva el resultado por filas.** El efecto es pequeño y en 2026-1S el intervalo está **saturado** por el AUC = 1,0, no por precisión real.

**Agrupación por docente: NO VERIFICABLE.** La fuente informa `n_docentes_distintos` (un conteo), nunca la identidad. **No se fabricó la estructura.**

### 11.3 Cifras NO VERIFICABLES

| Cifra | Motivo |
|---|---|
| Agrupación por docente | La fuente no informa identidad docente |
| Puntos de las curvas ROC y PR | El JSON publica escalares, no los puntos |
| Vector de réplicas bootstrap | El JSON publica solo el resumen |
| «16/144 volteos» del auditor | La propia resolución admite 0/144 en el barrido del constructor |
| Cifras de la §3 de los informes (0,9794; 2.465/2.553) | No están en el JSON; provienen del universo completo |

---

## 12. Pruebas ejecutadas y resultados reales

```
python -m pytest tests/unit tests/statistical tests/discernment tests/adversarial \
    tests/experimental tests/privacy tests/skills tests/r06 tests/r07 -q
```

**Resultado: 941 pasan, 0 fallan, 10 omitidas** (319 s).

| Suite | Antes | Ahora |
|---|---:|---:|
| Total | 842 | **941** |
| `tests/r07` | 75 | **103** |
| Fallos | 4 | **0** |
| Errores | 67 | **0** |

**Los 4 fallos y 67 errores anteriores eran de entorno** (`PermissionError` del sandbox de escritura temporal). Al levantarse la restricción, desaparecieron sin cambios de código. Esto confirma el diagnóstico que se declaró.

Las 10 omitidas requieren el artefacto del conjunto de casos, que se registró después.

---

## 13. Entregables completados

| Carpeta | Contenido | Estado |
|---|---|---|
| `01_ORACULO` | Contrato del oráculo, rúbrica, pruebas de independencia | Completo |
| `02_ALGORITMO` | Jueces, discriminador, estrategias, configuración | Completo |
| `03_DATASETS` | Manifiestos de reproducibilidad por periodo | Completo |
| `04_RESULTADOS` | Resultado completo por periodo, cifras corregidas | Completo |
| `05_ITERACIONES` | **Nuevo**: registro real de iteraciones | Completo |
| `06_GRAFICAS` | **12 PNG** + series; ROC/PR no generadas con motivo | Completo |
| `07_EXPORTACIONES` | Excel de trazabilidad + JSON canónico | Completo |
| `08_INFORMES` | Ejecutivo, científico, limitaciones, cierre | Completo |
| `09_AUDITORIA` | Auditoría adversarial + resolución + reconciliación | Completo |
| `10_PRESENTACION` | **PPTX de 18 diapositivas con notas** | Completo |
| `11_EVOLUCION_METODOLOGICA` | Catálogo, changelog, historial, rechazadas | Completo |
| `12_VALIDACION_HUMANA` | **Nuevo**: instrumento, ética, común | Completo |

### Presentación

`PRESENTACION_R07_CIERRE_SPRINT_04.pptx` — 18 diapositivas, **notas del expositor en las 18**, gráfico embebido con las cifras corregidas.

**Verificado:** ninguna forma fuera del lienzo, ninguna advertencia de desbordamiento, los 13 temas obligatorios presentes, ninguna declaración prohibida emitida. **El AUC institucional no se presenta como logro.**

> **Estado visual:** las comprobaciones de contenido y estructura pasaron;
> **la inspección visual no se completó** porque el modelo no admite entrada de
> imágenes.

### Gráficas — 3 no generadas, con motivo

| Figura | Motivo |
|---|---|
| Curva ROC | El JSON publica solo escalares y la matriz de confusión, **no los puntos** |
| Curva Precision-Recall | Ídem |
| Histograma de réplicas bootstrap | El JSON publica solo el resumen, **no el vector** |

**No se inventaron series para completar una figura.**

---

## 14. Estado OpenSpec

```
Change 'sprint-04-r07-discriminacion-avanzada' is valid
```

| Aspecto | Valor |
|---|---|
| Tareas completas | **73/80** |
| Deltas de spec | **6** |
| Pendientes | **7** — todas dependen de participación humana |

**Las tres tareas pendientes identificadas** (8.1 presentación, 8.2 figuras, 8.3 revisión por pares) se resolvieron así: 8.1 y 8.2 **completadas**; 8.3 **reformulada** como dependencia de revisión humana por pares, que el agente no puede satisfacer.

**No se forzó el 80/80.** Las siete tareas pendientes requieren personas reales:

1. Revisión del protocolo ético por el investigador
2. Autorización ética institucional
3. Creación del formulario en Forms
4. Invitación y consentimiento
5. Aplicación del instrumento
6. Cálculo de estadística humana
7. Revisión humana por pares

---

## 15. Hallazgos pendientes

| # | Hallazgo | Severidad | Estado |
|---|---|---|---|
| 1 | Instabilidad de jueces entre periodos (J1, J3 invierten el signo) | ALTO | **Declarado**, no resoluble con los datos actuales |
| 2 | J4 y J5 constantes, correlación 1,00 | MEDIO | **Declarado** |
| 3 | Bootstrap agrupado por docente no verificable | MEDIO | **Declarado** como limitación |
| 4 | Contradicción interna del JSON en `unidad_remuestreo` | BAJO | **Declarada**; gana `metodo_remuestreo` |
| 5 | Grupos multi-bloque: 43 (fuente) vs 38 (anexo) | BAJO | **Declarado** como discrepancia documental |
| 6 | Sesgo de incorporación de los validadores | ALTO | **Declarado**; limita las conclusiones de R07-HV1 |
| 7 | Auditoría independiente de método, no de modelo | ALTO | **Declarado**; requiere revisión humana por pares |

**Ningún hallazgo crítico queda abierto.** Los tres hallazgos críticos de la auditoría adversarial (A-01, D-01, D-02) están resueltos y verificados.

---

## 16. Limitaciones científicas

1. **Sin validación humana real.** `EVALUACION_HUMANA_NO_DISPONIBLE`.
2. **Sin validación institucional real.** La referencia es una rúbrica determinista.
3. **El AUC institucional es tautológico.** 97,94 % reproducible por `docentes>0`.
4. **Los jueces no son estables entre periodos.**
5. **Dos de cinco jueces no aportan información.**
6. **Bootstrap por filas**; el agrupado por docente es no verificable.
7. **N = 100 con ancho IC95 ≈ 0,23.**
8. **La auditoría es independiente de método, no de modelo.**
9. **El umbral de apertura es un supuesto.** Cuatro valores incompatibles sin jerarquía; no se promedian.
10. **Las entrevistas no son evaluación humana.** Son reconstrucción cualitativa; no hay autorización ética.
11. **Ambigüedad de identidad en 100 unidades.** No se infiere plan ni marcas.
12. **Riesgo de reidentificación del panel de validadores**, declarado y mitigado, no eliminado.

---

## 17. Próxima acción concreta para el investigador

**Acción inmediata:** revisar y aprobar el protocolo ético y el consentimiento informado, y someterlos a la instancia ética competente.

| # | Paso | Responsable | Bloquea a |
|---|---|---|---|
| 1 | Revisar protocolo ético y consentimiento | Investigador | Todo lo demás |
| 2 | Someter a la instancia ética | Investigador | Paso 3 |
| 3 | Obtener autorización documentada | Instancia ética | Pasos 4–8 |
| 4 | Definir el subconjunto común | Investigador | Kappa |
| 5 | Construir el formulario en Forms | Investigador | Paso 6 |
| 6 | Probar con los 12 casos sintéticos | Investigador | Paso 7 |
| 7 | Invitar y registrar consentimiento | Investigador | Paso 8 |
| 8 | Aplicar el instrumento | Validadoras | Estadística |

**Mientras los pasos 1 a 3 no estén cerrados, no se recogen ni se usan evaluaciones humanas.**

---

## 18. Distinción de tipos de evidencia

| Tipo | Ejemplos en este informe |
|---|---|
| **Evidencia documental** | Cifras del consolidado 2025-2 verificadas contra el Excel; SHA-256 de fuentes; hashes de rúbrica y dataset |
| **Testimonio de los participantes** | Secuencia de 10 pasos del acta QM v0.3, con estatus `[R]`; reglas R-19 a R-28 relatadas |
| **Juicio humano nuevo** | **NO EXISTE.** Ninguna persona ha evaluado ningún caso |
| **Supuesto experimental** | Umbral de apertura adoptado; niveles de ruido; parámetros de simulación de roles |
| **Resultado derivado** | AUC, Brier, ECE, CV anidada, del JSON de ejecución |
| **Respuesta sintética de prueba** | 12 casos de capacitación, marcados `NO_EVALUABLE` |
| **Inferencia** | Interpretación de la tautología; explicación de los estratos vacíos |
| **Limitación** | Las 12 declaradas en la sección 16 |

---

## 19. Matriz de cierre

| REQUISITO | EVIDENCIA | RUTA | ESTADO | LIMITACIÓN |
|---|---|---|---|---|
| R01–R06 intactas | `git status` sin cambios históricos | — | **CUMPLE** | — |
| Fuentes originales inmutables | SHA-256 idénticos antes/después | `03_DATASETS/` | **CUMPLE** | — |
| R07 reproducible | Manifiestos con git SHA, hashes, semilla | `03_DATASETS/R07_*/MANIFIESTO_DATASET_R07.json` | **CUMPLE** | JSON regenerado, no recuperado |
| A-01 resuelto | Guarda estructural + prueba de regresión | `engines/r07/oraculo.py` · `tests/r07/` | **CUMPLE** | — |
| A-02 resuelto | Documentación corregida | `08_INFORMES/` · este informe | **CUMPLE** | — |
| A-03 resuelto | Acta del ciego publicada con huella | `04_RESULTADOS/R07_*/` | **CUMPLE** | — |
| D-R07-01 resuelto | Umbral 0,75 + dimensiones esenciales | `engines/r07/rubrica.py` | **CUMPLE** | — |
| D-R07-02 resuelto | Devuelve `None` sin campos | `engines/r07/oraculo.py` | **CUMPLE** | — |
| Discrepancias reconciliadas | 31 cifras contrastadas, 9 corregidas | `09_AUDITORIA/RECONCILIACION_CIENTIFICA_R07.md` | **CUMPLE** | 5 cifras NO VERIFICABLES |
| Pruebas R07 | 103 pasan | `tests/r07/` | **CUMPLE** | — |
| Suites generales | **941 pasan, 0 fallan** | — | **CUMPLE** | — |
| Figuras PNG | 12 verificadas | `06_GRAFICAS/R07_*/` | **CUMPLE** | ROC/PR no generables |
| Presentación | 18 diapositivas con notas | `10_PRESENTACION/` | **CUMPLE** | Inspección visual no completada |
| Excel coherente con resultados | 6 hojas por periodo | `07_EXPORTACIONES/R07_*/` | **CUMPLE** | — |
| OpenSpec actualizado | `is valid`, 73/80 | `openspec/changes/...` | **CUMPLE** | 7 dependen de personas |
| Instrumento preparado | 6 documentos | `12_VALIDACION_HUMANA/instrumento/` | **CUMPLE** | Forms no creado |
| Consentimiento y ética | 2 borradores | `12_VALIDACION_HUMANA/etica/` | **CUMPLE** | **No aprobados** |
| Casos de capacitación | 12 marcados | `12_VALIDACION_HUMANA/comun/` | **CUMPLE** | — |
| Ninguna respuesta inventada | 0 respuestas humanas | `engines/r07/validacion_humana.py` | **CUMPLE** | — |
| Ninguna autoridad atribuida | Verificado por prueba | `verificar_sin_autoridad_institucional` | **CUMPLE** | — |
| Sin métricas humanas | Todas `NO_CALCULABLE` | `engines/r07/estadistica_humana.py` | **CUMPLE** | — |
| **Consentimiento acreditado** | **Ausente** | `Set_Preguntas_Consolidacion.md` §5.1 | **NO CUMPLE** | Requiere acción del investigador |
| **Autorización ética** | **Ausente** | — | **NO CUMPLE** | Requiere instancia ética |
| **Respuestas humanas** | **Ninguna** | — | **NO CUMPLE** | Requiere participantes |
| **Revisión por pares** | **Ausente** | — | **NO CUMPLE** | Auditor independiente de método, no de modelo |

---

## 20. Declaraciones prohibidas no emitidas

`R07_VALIDADO` · `VALIDACION_INSTITUCIONAL_REAL` · `VALIDACION_HUMANA_REAL` ·
`INSTITUCIONALIZADO_VERIFICADO` · `GENERALIZACION_EMPIRICA_ENTRE_DOMINIOS` ·
`SUPERIORIDAD_DE_UN_FLUJO`

**Estados finales:**

```
R07_EJECUTADO_CON_DISCRIMINACION_PARCIAL
PROTOCOLO_VALIDACION_HUMANA_PREPARADO
EVALUACION_HUMANA_NO_EJECUTADA
```

---

## 21. Conclusión

El Sprint 04 / R07 queda **cerrado técnicamente**. La contribución de esta segunda
ejecución no es una cifra nueva: es

1. haber **corregido las cifras publicadas** cuando el JSON de ejecución las
   contradijo, incluso cuando la corrección empeoraba el resultado;
2. haber **detectado y resuelto** un defecto de fuga temporal que invalidaba una
   conclusión, con una guarda que ahora lo detecta si reaparece;
3. haber construido un **protocolo de validación humana riguroso**, ético y
   gobernado, con la barrera implementada **en el código** y no solo en la
   documentación;
4. haber **declarado** que la validación humana no se ha ejecutado, en lugar de
   simularla.

El paquete está listo para que el investigador gestione la aprobación ética y la
participación de las coordinadoras. **Hasta entonces, ninguna afirmación de
validación humana es sostenible, y este informe no la hace.**
