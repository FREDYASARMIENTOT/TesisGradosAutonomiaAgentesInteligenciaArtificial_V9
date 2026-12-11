# Casos de capacitación sintéticos · validación humana R07-HV1

**Protocolo:** `R07-HV1` · **Versión del banco:** `R07-HV1-BANCO-1.0.0`

**Marca obligatoria de todos los casos:** `CASO_SINTETICO_DE_CAPACITACION_NO_EVALUABLE`

**Naturaleza:** casos **SINTÉTICOS** de capacitación. No son observaciones experimentales, no son validación humana de R07 y no contienen identificadores reales de asignaturas, docentes, grupos, programas ni espacios. Las respuestas que las coordinadoras registren sobre ellos sirven para aprender a usar el instrumento, no como evidencia del estudio.

---

## 1. Para qué sirve este documento

- Sesion de capacitacion previa a la validacion humana prospectiva R07-HV1.
- Calibracion del instrumento entre las coordinadoras del proceso.
- Verificacion de que el instrumento se entiende igual por distintos evaluadores.

### 1.1 Regla de uso

> Ninguna respuesta registrada sobre estos 12 casos puede reportarse como validación humana de R07 ni como evidencia institucional. Si una coordinadora responde un caso sintético, esa respuesta se archiva como **ejercicio de capacitación** y se separa de las respuestas sobre casos reales.

### 1.2 Convención de códigos

Todos los identificadores son inventados y verificables como irreales: asignaturas `SYN-1xx`, grupos `SYN-1xx-Gxx`, espacios `AULA_SINTETICA-Txx` y `LAB_SINTETICO-Lxx`, programas `PROGRAMA_SINTETICO_*`, planes `SYN-PLAN-xx`, unidades prestadoras `UNIDAD_SINTETICA_*`. Ninguno corresponde a un registro real.

---

## 2. Contrato de evidencias del núcleo R07

| Dimensión | Valores admitidos |
|---|---|
| Claves de evidencia | `creditos`, `docentes`, `capacidad`, `sobrecupo`, `inscritos`, `horario`, `aula`, `tipo_actividad`, `actividades` |
| Temporalidad | `PREVIA`, `POSTERIOR` |
| Estados | `POSITIVA`, `NEGATIVA`, `AUSENTE`, `CONTRADICTORIA`, `INSUFICIENTE`, `POSTERIOR` |

**Restricción temporal.** Una evidencia con temporalidad POSTERIOR solo admite estado POSTERIOR, AUSENTE o INSUFICIENTE. No puede declararse POSITIVA ni NEGATIVA: no estaba disponible al decidir.

**Principio epistémico.** La ausencia de evidencia NO equivale a evidencia negativa. Un dato ausente se declara AUSENTE, nunca con un valor cero inferido.

Las claves provienen de `engines/r07/contratos.py :: EvidenciaR07` y su derivación desde una unidad real está en `app/services/r07_adaptador.py :: adaptar_unidad`.

---

## 3. Las 12 reglas de gestión organizacional

| Código | Enunciado |
|---|---|
| R-01 | periodo/programa/plan/asignatura/grupo/actividad |
| R-02 | plan vigente |
| R-03 | espacio corresponde a actividad |
| R-04 | capacidad >= cupo |
| R-05 | docente sin doble franja |
| R-06 | espacio sin doble grupo |
| R-07 | carga <= tope de categoria |
| R-08 | creditos coinciden con plan |
| R-09 | autorizada por instancia competente |
| R-10 | institucionalizacion exige >=1 nota |
| R-11 | sin nota = institucionalizable |
| R-12 | RAG solo tras autorizacion |

---

## 4. Umbrales en conflicto (no se promedian ni se elige uno)

| Origen | Umbral declarado |
|---|---|
| Relato Quinta de Mutis (R-19) | >10 estudiantes |
| Relato ECI (R-15) | 85 % del cupo historico |
| Relato ECI (R-16) | 40 % para cancelacion |
| Observados en el consolidado 2025-2 | 16, 20, 24, 25 |

**Nota.** Los umbrales no son jerarquizables con la evidencia disponible. El banco NO promedia, NO elige uno como vigente y NO los extrapola a otros periodos.

---

## 5. Índice de cobertura de los 12 escenarios

| # | id_caso | Escenario | Decisión esperada del instrumento | Escalamiento |
|---|---|---|---|---|
| 1 | `HV1-C01-REGISTRO-SUFICIENTE` | `REGISTRO_CON_INFORMACION_SUFICIENTE` | `HABILITADO_PARA_VALORACION_PREVIA` | — |
| 2 | `HV1-C02-DATOS-FALTANTES` | `DATOS_FALTANTES` | `INSUFICIENTE_PARA_DECIDIR` | — |
| 3 | `HV1-C03-GRUPO-REPETIDO-BLOQUES` | `GRUPO_REPETIDO_EN_VARIOS_BLOQUES` | `HABILITADO_CON_DECLARACION_DE_GRANO` | — |
| 4 | `HV1-C04-CRUCE-DOCENTE-APARENTE` | `CRUCE_DOCENTE_APARENTE_POR_DUPLICACION` | `REQUIERE_DEDUPLICACION_ANTES_DE_JUZGAR` | — |
| 5 | `HV1-C05-ASIGNATURA-COMPARTIDA` | `ASIGNATURA_COMPARTIDA` | `REQUIERE_MARCA_DE_COMPARTIDA` | DECANATURA |
| 6 | `HV1-C06-ASIGNATURA-COMBINADA` | `ASIGNATURA_COMBINADA` | `REQUIERE_MARCA_DE_COMBINADA_Y_CODIGO_PRINCIPAL` | — |
| 7 | `HV1-C07-DEPENDENCIA-TEORIA-PRACTICA` | `DEPENDENCIA_TEORIA_PRACTICA` | `REQUIERE_DESPLEGUE_TEORIA_PRACTICA` | — |
| 8 | `HV1-C08-INCOMPATIBILIDAD-ACTIVIDAD-ESPACIO` | `INCOMPATIBILIDAD_ACTIVIDAD_ESPACIO` | `NEGATIVO_POR_INCOMPATIBILIDAD_R03` | HABITAT |
| 9 | `HV1-C09-REGLA-APERTURA-EN-CONFLICTO` | `REGLA_DE_APERTURA_EN_CONFLICTO` | `NO_CONCLUYENTE_REQUIERE_JERARQUIZACION` | DECANATURA |
| 10 | `HV1-C10-EVIDENCIA-POSTERIOR` | `EVIDENCIA_POSTERIOR_NO_UTILIZABLE_PARA_DECISION_PREVIA` | `EVIDENCIA_POSTERIOR_EXCLUIDA_DEL_JUICIO_PREVIO` | — |
| 11 | `HV1-C11-ESTADO-CONTRADICTORIO` | `ESTADO_DE_GRUPO_CONTRADICTORIO_ENTRE_CAMPOS` | `CONTRADICTORIO_REQUIERE_ESTADO_UNIFICADO` | REGISTRO_Y_CONTROL |
| 12 | `HV1-C12-ESCALAMIENTO-DECANATURA-HABITAT` | `CASO_QUE_DEBE_ESCALARSE_A_DECANATURA_O_HABITAT` | `ESCALAR_NO_DECIDIR` | DECANATURA_Y_HABITAT |

**Cobertura completa:** 12 de 12 escenarios exigidos.

---

## 6. Los 12 casos

### Caso 1 · `HV1-C01-REGISTRO-SUFICIENTE`

**Escenario:** `REGISTRO_CON_INFORMACION_SUFICIENTE`  
**Título:** Registro completo: todos los campos previos estan poblados  
**Marca:** `CASO_SINTETICO_DE_CAPACITACION_NO_EVALUABLE`  
**Periodo:** `2026-1S`  
**Evaluable científicamente:** **No** (`False`)

**Unidad analítica (sintética)**

| Campo | Valor |
|---|---|
| Periodo | `2026-1S` |
| Id. Asignatura | `SYN-101` |
| Grupo | `SYN-101-G01` |
| Actividad | `TEORICA` |
| Bloque | `B1` |
| Sesión | `S1` |
| Unidad histórica | `(2026-1S, SYN-101, SYN-101-G01)` |
| Llave contextual | `SYN-PLAN-01|PROGRAMA_SINTETICO_ALFA|SYN-101|NO_COMPARTIDA|NO_COMBINADA|2026-1S` |

**Evidencias**

| tipo | estado | valor | temporalidad | procedencia | regla |
|---|---|---|---|---|---|
| `creditos` | POSITIVA | 3 | PREVIA | `PLAN_SINTETICO_CAPACITACION_HV1::creditos_y_vigencia` | R-08 |
| `docentes` | POSITIVA | 1 | PREVIA | `CONSOLIDADO_SINTETICO_CAPACITACION_HV1::hoja=oferta` | R-01 |
| `capacidad` | POSITIVA | 35 | PREVIA | `CONSOLIDADO_SINTETICO_CAPACITACION_HV1::hoja=oferta` | R-04 |
| `sobrecupo` | POSITIVA | 0 | PREVIA | `CONSOLIDADO_SINTETICO_CAPACITACION_HV1::hoja=oferta` | R-04 |
| `inscritos` | AUSENTE | NO_DISPONIBLE (AUSENTE) | POSTERIOR | `REGISTRO_SINTETICO_CAPACITACION_HV1::notas_del_periodo` | R-10 |
| `horario` | POSITIVA | 1 | PREVIA | `MALLA_SINTETICA_CAPACITACION_HV1::cuadricula_semestre` | R-05 |
| `aula` | POSITIVA | AULA_SINTETICA-T01 | PREVIA | `EXCEL_HABITAT_SINTETICO_CAPACITACION_HV1::asignacion_espacios` | R-03 |
| `tipo_actividad` | POSITIVA | TEORICA | PREVIA | `CONSOLIDADO_SINTETICO_CAPACITACION_HV1::hoja=oferta` | R-01 |
| `actividades` | POSITIVA | 1 | PREVIA | `CONSOLIDADO_SINTETICO_CAPACITACION_HV1::hoja=oferta` | R-01 |

**Reglas relacionadas:** `R-01`, `R-03`, `R-04`, `R-05`, `R-08`

**Decision esperada del instrumento:** `HABILITADO_PARA_VALORACION_PREVIA`

**Contradicciones**

- Ninguna. Es el caso de control del banco.

**Datos ausentes**

- Ninguno.

**Justificación de inclusión.** Caso de control positivo. La coordinadora debe reconocer el estado esperado del instrumento cuando la evidencia previa alcanza: sin contradicciones y sin ausencias que obliguen a abstenerse.

---

### Caso 2 · `HV1-C02-DATOS-FALTANTES`

**Escenario:** `DATOS_FALTANTES`  
**Título:** Grupo declarado con campos estructuralmente ausentes en la fuente  
**Marca:** `CASO_SINTETICO_DE_CAPACITACION_NO_EVALUABLE`  
**Periodo:** `2026-1S`  
**Evaluable científicamente:** **No** (`False`)

**Unidad analítica (sintética)**

| Campo | Valor |
|---|---|
| Periodo | `2026-1S` |
| Id. Asignatura | `SYN-102` |
| Grupo | `SYN-102-G02` |
| Actividad | `PRACTICA` |
| Bloque | `B1` |
| Sesión | `S1` |
| Unidad histórica | `(2026-1S, SYN-102, SYN-102-G02)` |
| Llave contextual | `PLAN_INDETERMINADO|PROGRAMA_INDETERMINADO|SYN-102|NO_COMPARTIDA|NO_COMBINADA|2026-1S` |

**Evidencias**

| tipo | estado | valor | temporalidad | procedencia | regla |
|---|---|---|---|---|---|
| `creditos` | AUSENTE | NO_DISPONIBLE (AUSENTE) | PREVIA | `PLAN_SINTETICO_CAPACITACION_HV1::creditos_y_vigencia` | R-08 |
| `docentes` | AUSENTE | 0 | PREVIA | `CONSOLIDADO_SINTETICO_CAPACITACION_HV1::hoja=oferta` | R-01 |
| `capacidad` | AUSENTE | NO_DISPONIBLE (AUSENTE) | PREVIA | `CONSOLIDADO_SINTETICO_CAPACITACION_HV1::hoja=oferta` | R-04 |
| `sobrecupo` | INSUFICIENTE | NO_DISPONIBLE (INSUFICIENTE) | PREVIA | `CONSOLIDADO_SINTETICO_CAPACITACION_HV1::hoja=oferta` | R-04 |
| `inscritos` | AUSENTE | NO_DISPONIBLE (AUSENTE) | POSTERIOR | `REGISTRO_SINTETICO_CAPACITACION_HV1::notas_del_periodo` | R-10 |
| `horario` | AUSENTE | 0 | PREVIA | `MALLA_SINTETICA_CAPACITACION_HV1::cuadricula_semestre` | R-05 |
| `aula` | AUSENTE | NO_DISPONIBLE (AUSENTE) | PREVIA | `EXCEL_HABITAT_SINTETICO_CAPACITACION_HV1::asignacion_espacios` | R-03 |
| `tipo_actividad` | POSITIVA | PRACTICA | PREVIA | `CONSOLIDADO_SINTETICO_CAPACITACION_HV1::hoja=oferta` | R-03 |
| `actividades` | POSITIVA | 1 | PREVIA | `CONSOLIDADO_SINTETICO_CAPACITACION_HV1::hoja=oferta` | R-01 |

**Reglas relacionadas:** `R-01`, `R-03`, `R-04`, `R-08`

**Decision esperada del instrumento:** `INSUFICIENTE_PARA_DECIDIR`

**Contradicciones**

- Ninguna. Es el caso de control del banco.

**Datos ausentes**

- `creditos`
- `docentes`
- `capacidad`
- `horario`
- `aula`
- `inscritos`
- `plan`

**Justificación de inclusión.** Ensena la regla epistémica central del nucleo: la ausencia de evidencia NO es evidencia negativa. La respuesta correcta es INSUFICIENTE y no una marca de incumplimiento.

---

### Caso 3 · `HV1-C03-GRUPO-REPETIDO-BLOQUES`

**Escenario:** `GRUPO_REPETIDO_EN_VARIOS_BLOQUES`  
**Título:** El mismo grupo aparece en seis bloques de fechas y se cuenta seis veces  
**Marca:** `CASO_SINTETICO_DE_CAPACITACION_NO_EVALUABLE`  
**Periodo:** `2026-1S`  
**Evaluable científicamente:** **No** (`False`)

**Unidad analítica (sintética)**

| Campo | Valor |
|---|---|
| Periodo | `2026-1S` |
| Id. Asignatura | `SYN-103` |
| Grupo | `SYN-103-G01` |
| Actividad | `TEORICA` |
| Bloque | `B1..B6` |
| Sesión | `S1` |
| Unidad histórica | `(2026-1S, SYN-103, SYN-103-G01)` |
| Llave contextual | `SYN-PLAN-03|PROGRAMA_SINTETICO_BETA|SYN-103|NO_COMPARTIDA|NO_COMBINADA|2026-1S` |

**Evidencias**

| tipo | estado | valor | temporalidad | procedencia | regla |
|---|---|---|---|---|---|
| `creditos` | POSITIVA | 4 | PREVIA | `PLAN_SINTETICO_CAPACITACION_HV1::creditos_y_vigencia` | R-08 |
| `docentes` | POSITIVA | 1 | PREVIA | `CONSOLIDADO_SINTETICO_CAPACITACION_HV1::hoja=oferta` | R-01 |
| `capacidad` | POSITIVA | 30 | PREVIA | `CONSOLIDADO_SINTETICO_CAPACITACION_HV1::hoja=oferta` | R-04 |
| `sobrecupo` | POSITIVA | 0 | PREVIA | `CONSOLIDADO_SINTETICO_CAPACITACION_HV1::hoja=oferta` | R-04 |
| `inscritos` | AUSENTE | NO_DISPONIBLE (AUSENTE) | POSTERIOR | `REGISTRO_SINTETICO_CAPACITACION_HV1::notas_del_periodo` | R-10 |
| `horario` | POSITIVA | 1 | PREVIA | `MALLA_SINTETICA_CAPACITACION_HV1::cuadricula_semestre` | R-05 |
| `aula` | POSITIVA | AULA_SINTETICA-T03 | PREVIA | `EXCEL_HABITAT_SINTETICO_CAPACITACION_HV1::asignacion_espacios` | R-06 |
| `tipo_actividad` | POSITIVA | TEORICA | PREVIA | `CONSOLIDADO_SINTETICO_CAPACITACION_HV1::hoja=oferta` | R-01 |
| `actividades` | CONTRADICTORIA | 1 | PREVIA | `CONSOLIDADO_SINTETICO_CAPACITACION_HV1::hoja=oferta` | R-01 |

**Reglas relacionadas:** `R-01`, `R-04`

**Decision esperada del instrumento:** `HABILITADO_CON_DECLARACION_DE_GRANO`

**Contradicciones**

- `CT-C03-01` · La unidad tiene 6 filas y 1 sola combinacion (codigo, grupo, actividad). Contar filas da 6 grupos y 150 cupos; contar grupo-actividad da 1 grupo y 25 cupos.
  - Evidencias implicadas: `actividades`, `sobrecupo`
  - Regla en disputa: `R-01`
  - Unidad que la resuelve: OPERATIVA_2025_2 (Periodo, Codigo, Grupo, Actividad, Bloque, Sesion)
  - ¿Requiere jerarquización humana?: **Sí**

**Datos ausentes**

- `inscritos`

**Justificación de inclusión.** Reproduce el patron dominante del consolidado: 351 filas frente a 216 combinaciones y 38 grupos repetidos en 2 a 10 bloques. Entrena la distincion fila / grupo-actividad / bloque, que es el mayor productor de cifras infladas (888 h frente a 573 h; 6.266 cupos frente a 3.871).

---

### Caso 4 · `HV1-C04-CRUCE-DOCENTE-APARENTE`

**Escenario:** `CRUCE_DOCENTE_APARENTE_POR_DUPLICACION`  
**Título:** 154 cruces ingenuos que se reducen a 5 reales al deduplicar  
**Marca:** `CASO_SINTETICO_DE_CAPACITACION_NO_EVALUABLE`  
**Periodo:** `2026-1S`  
**Evaluable científicamente:** **No** (`False`)

**Unidad analítica (sintética)**

| Campo | Valor |
|---|---|
| Periodo | `2026-1S` |
| Id. Asignatura | `SYN-104` |
| Grupo | `SYN-104-G01` |
| Actividad | `TEORICA` |
| Bloque | `B1..B4` |
| Sesión | `S1` |
| Unidad histórica | `(2026-1S, SYN-104, SYN-104-G01)` |
| Llave contextual | `SYN-PLAN-04|PROGRAMA_SINTETICO_GAMMA|SYN-104|NO_COMPARTIDA|NO_COMBINADA|2026-1S` |

**Evidencias**

| tipo | estado | valor | temporalidad | procedencia | regla |
|---|---|---|---|---|---|
| `creditos` | POSITIVA | 3 | PREVIA | `PLAN_SINTETICO_CAPACITACION_HV1::creditos_y_vigencia` | R-08 |
| `docentes` | CONTRADICTORIA | 1 | PREVIA | `CONSOLIDADO_SINTETICO_CAPACITACION_HV1::hoja=oferta` | R-05 |
| `capacidad` | POSITIVA | 30 | PREVIA | `CONSOLIDADO_SINTETICO_CAPACITACION_HV1::hoja=oferta` | R-04 |
| `sobrecupo` | POSITIVA | 0 | PREVIA | `CONSOLIDADO_SINTETICO_CAPACITACION_HV1::hoja=oferta` | R-04 |
| `inscritos` | AUSENTE | NO_DISPONIBLE (AUSENTE) | POSTERIOR | `REGISTRO_SINTETICO_CAPACITACION_HV1::notas_del_periodo` | R-10 |
| `horario` | CONTRADICTORIA | 3 | PREVIA | `MALLA_SINTETICA_CAPACITACION_HV1::cuadricula_semestre` | R-05 |
| `aula` | POSITIVA | AULA_SINTETICA-T04 | PREVIA | `EXCEL_HABITAT_SINTETICO_CAPACITACION_HV1::asignacion_espacios` | R-06 |
| `tipo_actividad` | POSITIVA | TEORICA | PREVIA | `CONSOLIDADO_SINTETICO_CAPACITACION_HV1::hoja=oferta` | R-01 |
| `actividades` | POSITIVA | 1 | PREVIA | `CONSOLIDADO_SINTETICO_CAPACITACION_HV1::hoja=oferta` | R-01 |

**Reglas relacionadas:** `R-05`, `R-06`

**Decision esperada del instrumento:** `REQUIERE_DEDUPLICACION_ANTES_DE_JUZGAR`

**Contradicciones**

- `CT-C04-01` · El chequeo por fila detecta 154 cruces de docente; el chequeo deduplicado por (docente, dia, franja) detecta 5, de los cuales 2 involucran grupos APAGADO o LIMITAR. El 97 % de los conflictos son artefactos de la granularidad de la fila.
  - Evidencias implicadas: `docentes`, `horario`
  - Regla en disputa: `R-05`
  - Unidad que la resuelve: OPERATIVA_2025_2 (Periodo, Codigo, Grupo, Actividad, Bloque, Sesion)
  - ¿Requiere jerarquización humana?: **Sí**

**Datos ausentes**

- `inscritos`

**Justificación de inclusión.** Ensena que un cruce detectado sobre filas no es un cruce real. Es el patron documentado 154 -> 5 y su consecuencia operativa: mover una franja por un conflicto inexistente tiene costo real.

---

### Caso 5 · `HV1-C05-ASIGNATURA-COMPARTIDA`

**Escenario:** `ASIGNATURA_COMPARTIDA`  
**Título:** Asignatura compartida con codigo distinto por plan y programa principal  
**Marca:** `CASO_SINTETICO_DE_CAPACITACION_NO_EVALUABLE`  
**Periodo:** `2026-1S`  
**Evaluable científicamente:** **No** (`False`)

**Unidad analítica (sintética)**

| Campo | Valor |
|---|---|
| Periodo | `2026-1S` |
| Id. Asignatura | `SYN-105_ALFA` |
| Grupo | `SYN-105-G01` |
| Actividad | `TEORICA` |
| Bloque | `B1` |
| Sesión | `S1` |
| Unidad histórica | `(2026-1S, SYN-105_ALFA, SYN-105-G01)` |
| Llave contextual | `SYN-PLAN-05|PROGRAMA_SINTETICO_ALFA|SYN-105_ALFA|COMPARTIDA|NO_COMBINADA|2026-1S` |

**Evidencias**

| tipo | estado | valor | temporalidad | procedencia | regla |
|---|---|---|---|---|---|
| `creditos` | CONTRADICTORIA | 3 | PREVIA | `PLAN_SINTETICO_CAPACITACION_HV1::creditos_y_vigencia` | R-08 |
| `docentes` | POSITIVA | 1 | PREVIA | `CONSOLIDADO_SINTETICO_CAPACITACION_HV1::hoja=oferta` | R-01 |
| `capacidad` | POSITIVA | 40 | PREVIA | `CONSOLIDADO_SINTETICO_CAPACITACION_HV1::hoja=oferta` | R-04 |
| `sobrecupo` | POSITIVA | 0 | PREVIA | `CONSOLIDADO_SINTETICO_CAPACITACION_HV1::hoja=oferta` | R-04 |
| `inscritos` | AUSENTE | NO_DISPONIBLE (AUSENTE) | POSTERIOR | `REGISTRO_SINTETICO_CAPACITACION_HV1::notas_del_periodo` | R-10 |
| `horario` | POSITIVA | 1 | PREVIA | `MALLA_SINTETICA_CAPACITACION_HV1::cuadricula_semestre` | R-05 |
| `aula` | POSITIVA | AULA_SINTETICA-T05 | PREVIA | `EXCEL_HABITAT_SINTETICO_CAPACITACION_HV1::asignacion_espacios` | R-03 |
| `tipo_actividad` | POSITIVA | TEORICA | PREVIA | `CONSOLIDADO_SINTETICO_CAPACITACION_HV1::hoja=oferta` | R-01 |
| `actividades` | CONTRADICTORIA | 3 | PREVIA | `CONSOLIDADO_SINTETICO_CAPACITACION_HV1::hoja=oferta` | R-01 |

**Reglas relacionadas:** `R-01`, `R-04`, `R-08`

**Decision esperada del instrumento:** `REQUIERE_MARCA_DE_COMPARTIDA`

**Escalamiento:** `DECANATURA`

**Contradicciones**

- `CT-C05-01` · Un mismo grupo sirve a tres programas y tiene dos codigos distintos segun el plan. Sin la marca de compartida, la asignatura se cuenta tres veces y el cupo se proyecta tres veces.
  - Evidencias implicadas: `actividades`, `creditos`
  - Regla en disputa: `R-01`
  - Unidad que la resuelve: CONTEXTUAL (Plan, Programa, Codigo, Marca compartida, Marca combinada, Periodo)
  - ¿Requiere jerarquización humana?: **Sí**
- `CT-C05-02` · Los creditos difieren entre planes (3 y 4) para la misma asignatura equivalentes. R-08 se evalua contra el plan del programa principal; no existe regla que resuelva el desacuerdo entre planes.
  - Evidencias implicadas: `creditos`
  - Regla en disputa: `R-08`
  - Unidad que la resuelve: CONTEXTUAL (Plan) + Decanatura
  - ¿Requiere jerarquización humana?: **Sí**

**Datos ausentes**

- `inscritos`

**Justificación de inclusión.** Reproduce la precision del relato: 'compartida' no es 'combinada'. Confundirlas altera el conteo de asignaturas y de grupos. El caso documentado tiene 54 codigos en mas de un programa y codigos distintos para la misma asignatura.

---

### Caso 6 · `HV1-C06-ASIGNATURA-COMBINADA`

**Escenario:** `ASIGNATURA_COMBINADA`  
**Título:** Una fila agrupa tres asignaturas; el codigo principal se define por horas  
**Marca:** `CASO_SINTETICO_DE_CAPACITACION_NO_EVALUABLE`  
**Periodo:** `2026-1S`  
**Evaluable científicamente:** **No** (`False`)

**Unidad analítica (sintética)**

| Campo | Valor |
|---|---|
| Periodo | `2026-1S` |
| Id. Asignatura | `SYN-106_COMBINADA` |
| Grupo | `SYN-106-G01` |
| Actividad | `TEORICA` |
| Bloque | `B1` |
| Sesión | `S1` |
| Unidad histórica | `(2026-1S, SYN-106_COMBINADA, SYN-106-G01)` |
| Llave contextual | `SYN-PLAN-06|PROGRAMA_SINTETICO_DELTA|SYN-106_COMBINADA|NO_COMPARTIDA|COMBINADA|2026-1S` |

**Evidencias**

| tipo | estado | valor | temporalidad | procedencia | regla |
|---|---|---|---|---|---|
| `creditos` | AUSENTE | NO_DISPONIBLE (AUSENTE) | PREVIA | `PLAN_SINTETICO_CAPACITACION_HV1::creditos_y_vigencia` | R-08 |
| `docentes` | POSITIVA | 1 | PREVIA | `CONSOLIDADO_SINTETICO_CAPACITACION_HV1::hoja=oferta` | R-01 |
| `capacidad` | POSITIVA | 30 | PREVIA | `CONSOLIDADO_SINTETICO_CAPACITACION_HV1::hoja=oferta` | R-04 |
| `sobrecupo` | POSITIVA | 0 | PREVIA | `CONSOLIDADO_SINTETICO_CAPACITACION_HV1::hoja=oferta` | R-04 |
| `inscritos` | AUSENTE | NO_DISPONIBLE (AUSENTE) | POSTERIOR | `REGISTRO_SINTETICO_CAPACITACION_HV1::notas_del_periodo` | R-10 |
| `horario` | POSITIVA | 1 | PREVIA | `MALLA_SINTETICA_CAPACITACION_HV1::cuadricula_semestre` | R-05 |
| `aula` | POSITIVA | AULA_SINTETICA-T06 | PREVIA | `EXCEL_HABITAT_SINTETICO_CAPACITACION_HV1::asignacion_espacios` | R-03 |
| `tipo_actividad` | POSITIVA | TEORICA | PREVIA | `CONSOLIDADO_SINTETICO_CAPACITACION_HV1::hoja=oferta` | R-01 |
| `actividades` | CONTRADICTORIA | 3 | PREVIA | `CONSOLIDADO_SINTETICO_CAPACITACION_HV1::hoja=oferta` | R-01 |

**Reglas relacionadas:** `R-01`, `R-04`, `R-08`

**Decision esperada del instrumento:** `REQUIERE_MARCA_DE_COMBINADA_Y_CODIGO_PRINCIPAL`

**Contradicciones**

- `CT-C06-01` · Una fila contiene tres asignaturas. El conteo de asignaturas y de creditos depende de si se cuenta la fila o el contenido. La regla 'el codigo principal es el de mayor numero de horas' no aparece en el consolidado y debe declararse.
  - Evidencias implicadas: `actividades`, `creditos`
  - Regla en disputa: `R-01`
  - Unidad que la resuelve: CONTEXTUAL (Marca combinada) + definicion de codigo principal
  - ¿Requiere jerarquización humana?: **Sí**

**Datos ausentes**

- `creditos`
- `inscritos`

**Justificación de inclusión.** Separa la oferta combinada de la compartida. Sin la marca de combinada, una fila se cuenta como asignatura y el cupo se dimensiona sobre una poblacion equivocada.

---

### Caso 7 · `HV1-C07-DEPENDENCIA-TEORIA-PRACTICA`

**Escenario:** `DEPENDENCIA_TEORIA_PRACTICA`  
**Título:** Cada teorico despliega dos practicos y el par arrastra el cupo  
**Marca:** `CASO_SINTETICO_DE_CAPACITACION_NO_EVALUABLE`  
**Periodo:** `2026-1S`  
**Evaluable científicamente:** **No** (`False`)

**Unidad analítica (sintética)**

| Campo | Valor |
|---|---|
| Periodo | `2026-1S` |
| Id. Asignatura | `SYN-107` |
| Grupo | `SYN-107-G01` |
| Actividad | `TEORICA` |
| Bloque | `B1` |
| Sesión | `S1` |
| Unidad histórica | `(2026-1S, SYN-107, SYN-107-G01)` |
| Llave contextual | `SYN-PLAN-07|PROGRAMA_SINTETICO_ALFA|SYN-107|NO_COMPARTIDA|NO_COMBINADA|2026-1S` |

**Evidencias**

| tipo | estado | valor | temporalidad | procedencia | regla |
|---|---|---|---|---|---|
| `creditos` | POSITIVA | 4 | PREVIA | `PLAN_SINTETICO_CAPACITACION_HV1::creditos_y_vigencia` | R-08 |
| `docentes` | POSITIVA | 1 | PREVIA | `CONSOLIDADO_SINTETICO_CAPACITACION_HV1::hoja=oferta` | R-01 |
| `capacidad` | NEGATIVA | 16 | PREVIA | `EXCEL_HABITAT_SINTETICO_CAPACITACION_HV1::asignacion_espacios` | R-04 |
| `sobrecupo` | NEGATIVA | 1 | PREVIA | `CONSOLIDADO_SINTETICO_CAPACITACION_HV1::hoja=oferta` | R-04 |
| `inscritos` | AUSENTE | NO_DISPONIBLE (AUSENTE) | POSTERIOR | `REGISTRO_SINTETICO_CAPACITACION_HV1::notas_del_periodo` | R-10 |
| `horario` | POSITIVA | 3 | PREVIA | `HOJA_DEPENDENCIAS_SINTETICA_HV1::par_teoria_practica` | R-05 |
| `aula` | CONTRADICTORIA | LAB_SINTETICO-L07 | PREVIA | `EXCEL_HABITAT_SINTETICO_CAPACITACION_HV1::asignacion_espacios` | R-03 |
| `tipo_actividad` | CONTRADICTORIA | MIXTA_TEORICA_PRACTICA | PREVIA | `HOJA_DEPENDENCIAS_SINTETICA_HV1::par_teoria_practica` | R-03 |
| `actividades` | POSITIVA | 3 | PREVIA | `HOJA_DEPENDENCIAS_SINTETICA_HV1::par_teoria_practica` | R-01 |

**Reglas relacionadas:** `R-03`, `R-04`

**Decision esperada del instrumento:** `REQUIERE_DESPLEGUE_TEORIA_PRACTICA`

**Contradicciones**

- `CT-C07-01` · El registro se declara TEORICA, pero el despliegue del par exige laboratorio con capacidad 16 para un cupo teorico de 30. El tipo de actividad del registro no representa la unidad real.
  - Evidencias implicadas: `tipo_actividad`, `aula`, `capacidad`
  - Regla en disputa: `R-03`
  - Unidad que la resuelve: OPERATIVA_2025_2 + hoja de dependencias teoria-practica
  - ¿Requiere jerarquización humana?: **Sí**

**Datos ausentes**

- `inscritos`

**Justificación de inclusión.** Reproduce la regla estructural del anexo: cada teorico despliega dos practicos (1->1 y 2; 2->3 y 4...) y el par puede estar apagado. Es la regla de dimensionamiento de cupo que no estaba en el relato.

---

### Caso 8 · `HV1-C08-INCOMPATIBILIDAD-ACTIVIDAD-ESPACIO`

**Escenario:** `INCOMPATIBILIDAD_ACTIVIDAD_ESPACIO`  
**Título:** Practica de laboratorio programada en salon teorico  
**Marca:** `CASO_SINTETICO_DE_CAPACITACION_NO_EVALUABLE`  
**Periodo:** `2026-1S`  
**Evaluable científicamente:** **No** (`False`)

**Unidad analítica (sintética)**

| Campo | Valor |
|---|---|
| Periodo | `2026-1S` |
| Id. Asignatura | `SYN-108` |
| Grupo | `SYN-108-G03` |
| Actividad | `PRACTICA` |
| Bloque | `B1` |
| Sesión | `S2` |
| Unidad histórica | `(2026-1S, SYN-108, SYN-108-G03)` |
| Llave contextual | `SYN-PLAN-08|PROGRAMA_SINTETICO_BETA|SYN-108|NO_COMPARTIDA|NO_COMBINADA|2026-1S` |

**Evidencias**

| tipo | estado | valor | temporalidad | procedencia | regla |
|---|---|---|---|---|---|
| `creditos` | POSITIVA | 2 | PREVIA | `PLAN_SINTETICO_CAPACITACION_HV1::creditos_y_vigencia` | R-08 |
| `docentes` | POSITIVA | 1 | PREVIA | `CONSOLIDADO_SINTETICO_CAPACITACION_HV1::hoja=oferta` | R-01 |
| `capacidad` | POSITIVA | 40 | PREVIA | `EXCEL_HABITAT_SINTETICO_CAPACITACION_HV1::asignacion_espacios` | R-04 |
| `sobrecupo` | POSITIVA | 0 | PREVIA | `CONSOLIDADO_SINTETICO_CAPACITACION_HV1::hoja=oferta` | R-04 |
| `inscritos` | AUSENTE | NO_DISPONIBLE (AUSENTE) | POSTERIOR | `REGISTRO_SINTETICO_CAPACITACION_HV1::notas_del_periodo` | R-10 |
| `horario` | POSITIVA | 1 | PREVIA | `MALLA_SINTETICA_CAPACITACION_HV1::cuadricula_semestre` | R-05 |
| `aula` | NEGATIVA | AULA_SINTETICA-T08 | PREVIA | `EXCEL_HABITAT_SINTETICO_CAPACITACION_HV1::asignacion_espacios` | R-03 |
| `tipo_actividad` | POSITIVA | PRACTICA | PREVIA | `CONSOLIDADO_SINTETICO_CAPACITACION_HV1::hoja=oferta` | R-03 |
| `actividades` | POSITIVA | 1 | PREVIA | `CONSOLIDADO_SINTETICO_CAPACITACION_HV1::hoja=oferta` | R-01 |

**Reglas relacionadas:** `R-03`, `R-04`

**Decision esperada del instrumento:** `NEGATIVO_POR_INCOMPATIBILIDAD_R03`

**Escalamiento:** `HABITAT`

**Contradicciones**

- `CT-C08-01` · El espacio asignado proviene del Excel de espacios y el tipo de actividad del Excel de oferta. Son dos archivos, dos duenos y ninguna llave comun declarada: nada en el proceso obliga a reconciliarlos.
  - Evidencias implicadas: `aula`, `tipo_actividad`
  - Regla en disputa: `R-03`
  - Unidad que la resuelve: CIRCUITO_DE_ESPACIOS (coordinacion solicita, Habitat asigna y carga)
  - ¿Requiere jerarquización humana?: **No**

**Datos ausentes**

- `inscritos`

**Justificación de inclusión.** Es el modo de falla declarado del circuito de espacios: el salon cargado por Habitat puede no corresponder a la actividad registrada por la coordinacion (R-25). El caso aisla R-03 de R-04: el aforo alcanza y aun asi el registro es incompatible.

---

### Caso 9 · `HV1-C09-REGLA-APERTURA-EN-CONFLICTO`

**Escenario:** `REGLA_DE_APERTURA_EN_CONFLICTO`  
**Título:** Cuatro umbrales en conflicto y ninguno jerarquizado  
**Marca:** `CASO_SINTETICO_DE_CAPACITACION_NO_EVALUABLE`  
**Periodo:** `2026-1S`  
**Evaluable científicamente:** **No** (`False`)

**Unidad analítica (sintética)**

| Campo | Valor |
|---|---|
| Periodo | `2026-1S` |
| Id. Asignatura | `SYN-109` |
| Grupo | `SYN-109-G01` |
| Actividad | `TEORICA` |
| Bloque | `B1` |
| Sesión | `S1` |
| Unidad histórica | `(2026-1S, SYN-109, SYN-109-G01)` |
| Llave contextual | `SYN-PLAN-09|PROGRAMA_SINTETICO_GAMMA|SYN-109|NO_COMPARTIDA|NO_COMBINADA|2026-1S` |

**Evidencias**

| tipo | estado | valor | temporalidad | procedencia | regla |
|---|---|---|---|---|---|
| `creditos` | POSITIVA | 3 | PREVIA | `PLAN_SINTETICO_CAPACITACION_HV1::creditos_y_vigencia` | R-08 |
| `docentes` | POSITIVA | 1 | PREVIA | `CONSOLIDADO_SINTETICO_CAPACITACION_HV1::hoja=oferta` | R-01 |
| `capacidad` | POSITIVA | 30 | PREVIA | `CONSOLIDADO_SINTETICO_CAPACITACION_HV1::hoja=oferta` | R-04 |
| `sobrecupo` | POSITIVA | 0 | PREVIA | `CONSOLIDADO_SINTETICO_CAPACITACION_HV1::hoja=oferta` | R-04 |
| `inscritos` | INSUFICIENTE | NO_DISPONIBLE (INSUFICIENTE) | POSTERIOR | `REGISTRO_SINTETICO_CAPACITACION_HV1::notas_del_periodo` | R-19 |
| `horario` | POSITIVA | 1 | PREVIA | `MALLA_SINTETICA_CAPACITACION_HV1::cuadricula_semestre` | R-05 |
| `aula` | POSITIVA | AULA_SINTETICA-T09 | PREVIA | `EXCEL_HABITAT_SINTETICO_CAPACITACION_HV1::asignacion_espacios` | R-03 |
| `tipo_actividad` | POSITIVA | TEORICA | PREVIA | `CONSOLIDADO_SINTETICO_CAPACITACION_HV1::hoja=oferta` | R-01 |
| `actividades` | CONTRADICTORIA | 1 | PREVIA | `PROYECCION_DEMANDA_SINTETICA_CAPACITACION_HV1::por_grupo` | R-19 |

**Reglas relacionadas:** `R-19`, `R-15`, `R-16`

**Decision esperada del instrumento:** `NO_CONCLUYENTE_REQUIERE_JERARQUIZACION`

**Escalamiento:** `DECANATURA`

**Contradicciones**

- `CT-C09-01` · Cuatro umbrales declarados (>10; 85 % del cupo historico; 40 % para cancelacion; 16, 20, 24 y 25 observados) producen decisiones distintas sobre el mismo grupo. No hay jerarquia declarada ni regla de desempate.
  - Evidencias implicadas: `actividades`, `inscritos`
  - Regla en disputa: `R-19`
  - Unidad que la resuelve: DECANATURA + coordinacion de programa (decision institucional)
  - ¿Requiere jerarquización humana?: **Sí**

**Datos ausentes**

- `serie_y_ventana_de_la_demanda_proyectada`
- `inscritos`

**Justificación de inclusión.** Pone a prueba la tentacion de resolver el conflicto eligiendo un umbral. El banco NO promedia, NO elige uno como vigente y NO los extrapola: el caso entrena la abstencion y el escalamiento.

---

### Caso 10 · `HV1-C10-EVIDENCIA-POSTERIOR`

**Escenario:** `EVIDENCIA_POSTERIOR_NO_UTILIZABLE_PARA_DECISION_PREVIA`  
**Título:** La nota y los inscritos llegan despues: no predicen la decision previa  
**Marca:** `CASO_SINTETICO_DE_CAPACITACION_NO_EVALUABLE`  
**Periodo:** `2026-1S`  
**Evaluable científicamente:** **No** (`False`)

**Unidad analítica (sintética)**

| Campo | Valor |
|---|---|
| Periodo | `2026-1S` |
| Id. Asignatura | `SYN-110` |
| Grupo | `SYN-110-G01` |
| Actividad | `TEORICA` |
| Bloque | `B1` |
| Sesión | `S1` |
| Unidad histórica | `(2026-1S, SYN-110, SYN-110-G01)` |
| Llave contextual | `SYN-PLAN-10|PROGRAMA_SINTETICO_DELTA|SYN-110|NO_COMPARTIDA|NO_COMBINADA|2026-1S` |

**Evidencias**

| tipo | estado | valor | temporalidad | procedencia | regla |
|---|---|---|---|---|---|
| `creditos` | POSITIVA | 3 | PREVIA | `PLAN_SINTETICO_CAPACITACION_HV1::creditos_y_vigencia` | R-08 |
| `docentes` | POSITIVA | 1 | PREVIA | `CONSOLIDADO_SINTETICO_CAPACITACION_HV1::hoja=oferta` | R-01 |
| `capacidad` | POSITIVA | 30 | PREVIA | `CONSOLIDADO_SINTETICO_CAPACITACION_HV1::hoja=oferta` | R-04 |
| `sobrecupo` | POSITIVA | 0 | PREVIA | `CONSOLIDADO_SINTETICO_CAPACITACION_HV1::hoja=oferta` | R-04 |
| `inscritos` | POSTERIOR | 26 | POSTERIOR | `REGISTRO_SINTETICO_CAPACITACION_HV1::notas_del_periodo` | R-19 |
| `horario` | POSITIVA | 1 | PREVIA | `MALLA_SINTETICA_CAPACITACION_HV1::cuadricula_semestre` | R-05 |
| `aula` | POSITIVA | AULA_SINTETICA-T10 | PREVIA | `EXCEL_HABITAT_SINTETICO_CAPACITACION_HV1::asignacion_espacios` | R-03 |
| `tipo_actividad` | POSITIVA | TEORICA | PREVIA | `CONSOLIDADO_SINTETICO_CAPACITACION_HV1::hoja=oferta` | R-01 |
| `actividades` | POSTERIOR | 1 | POSTERIOR | `REGISTRO_SINTETICO_CAPACITACION_HV1::notas_del_periodo` | R-10 |

**Reglas relacionadas:** `R-10`, `R-11`

**Decision esperada del instrumento:** `EVIDENCIA_POSTERIOR_EXCLUIDA_DEL_JUICIO_PREVIO`

**Contradicciones**

- `CT-C10-01` · La evidencia de uso (26 inscritos, 24 notas) es posterior a la decision. Usarla para juzgar la calidad de la oferta previa introduce fuga temporal: el decisor no pudo conocerla.
  - Evidencias implicadas: `inscritos`, `actividades`
  - Regla en disputa: `R-11`
  - Unidad que la resuelve: FILTRO_DE_TEMPORALIDAD_DEL_NUCLEO (disponible_al_decidir)
  - ¿Requiere jerarquización humana?: **No**

**Datos ausentes**

- `inscritos_al_momento_de_decidir`

**Justificación de inclusión.** Es la garantia temporal del nucleo. El adaptador marca 'inscritos' como POSTERIOR y el discriminador lo rechaza por filtro de constructo y de tipo. El caso entrena a distinguir 'institucionalizado' de 'bien ofertado': un registro con notas prueba que hubo encuentro, no que la decision previa fuera acertada.

---

### Caso 11 · `HV1-C11-ESTADO-CONTRADICTORIO`

**Escenario:** `ESTADO_DE_GRUPO_CONTRADICTORIO_ENTRE_CAMPOS`  
**Título:** El estado del grupo vive en tres lugares con tres semantica distintas  
**Marca:** `CASO_SINTETICO_DE_CAPACITACION_NO_EVALUABLE`  
**Periodo:** `2026-1S`  
**Evaluable científicamente:** **No** (`False`)

**Unidad analítica (sintética)**

| Campo | Valor |
|---|---|
| Periodo | `2026-1S` |
| Id. Asignatura | `SYN-111` |
| Grupo | `SYN-111-G02` |
| Actividad | `TEORICA` |
| Bloque | `B1` |
| Sesión | `S1` |
| Unidad histórica | `(2026-1S, SYN-111, SYN-111-G02)` |
| Llave contextual | `SYN-PLAN-11|PROGRAMA_SINTETICO_ALFA|SYN-111|NO_COMPARTIDA|NO_COMBINADA|2026-1S` |

**Evidencias**

| tipo | estado | valor | temporalidad | procedencia | regla |
|---|---|---|---|---|---|
| `creditos` | POSITIVA | 3 | PREVIA | `PLAN_SINTETICO_CAPACITACION_HV1::creditos_y_vigencia` | R-08 |
| `docentes` | POSITIVA | 1 | PREVIA | `CONSOLIDADO_SINTETICO_CAPACITACION_HV1::hoja=oferta` | R-01 |
| `capacidad` | POSITIVA | 25 | PREVIA | `CONSOLIDADO_SINTETICO_CAPACITACION_HV1::hoja=oferta` | R-04 |
| `sobrecupo` | POSITIVA | 0 | PREVIA | `CONSOLIDADO_SINTETICO_CAPACITACION_HV1::hoja=oferta` | R-04 |
| `inscritos` | AUSENTE | NO_DISPONIBLE (AUSENTE) | POSTERIOR | `REGISTRO_SINTETICO_CAPACITACION_HV1::notas_del_periodo` | R-10 |
| `horario` | INSUFICIENTE | 1 | PREVIA | `MALLA_SINTETICA_CAPACITACION_HV1::cuadricula_semestre` | R-05 |
| `aula` | INSUFICIENTE | AULA_SINTETICA-T11 | PREVIA | `EXCEL_HABITAT_SINTETICO_CAPACITACION_HV1::asignacion_espacios` | R-06 |
| `tipo_actividad` | POSITIVA | TEORICA | PREVIA | `CONSOLIDADO_SINTETICO_CAPACITACION_HV1::hoja=oferta` | R-01 |
| `actividades` | CONTRADICTORIA | 2 | PREVIA | `CONSOLIDADO_SINTETICO_CAPACITACION_HV1::bitacora_versionado` | R-01 |

**Reglas relacionadas:** `R-01`, `R-09`

**Decision esperada del instrumento:** `CONTRADICTORIO_REQUIERE_ESTADO_UNIFICADO`

**Escalamiento:** `REGISTRO_Y_CONTROL`

**Contradicciones**

- `CT-C11-01` · La columna ESTADO dice OFERTADO, la etiqueta del GRUPO dice APAGADO y OBSERVACIONES registra apagado seguido de 'SE PRENDE EL GRUPO'. Tres semanticas superpuestas para un solo hecho, sin campo unico ni transicion estructurada (R-30).
  - Evidencias implicadas: `actividades`, `horario`, `aula`
  - Regla en disputa: `R-01`
  - Unidad que la resuelve: PROCESO (un solo campo de estado con transicion registrada)
  - ¿Requiere jerarquización humana?: **Sí**

**Datos ausentes**

- `estado_unificado`
- `inscritos`

**Justificación de inclusión.** El anexo documenta el estado en tres lugares (ESTADO, etiqueta de GRUPO y OBSERVACIONES) sin campo unico ni transicion. El caso obliga a decidir que se hace cuando el mismo hecho tiene tres respuestas.

---

### Caso 12 · `HV1-C12-ESCALAMIENTO-DECANATURA-HABITAT`

**Escenario:** `CASO_QUE_DEBE_ESCALARSE_A_DECANATURA_O_HABITAT`  
**Título:** Cupo que excede la capacidad instalada con dos cadenas sin llave comun  
**Marca:** `CASO_SINTETICO_DE_CAPACITACION_NO_EVALUABLE`  
**Periodo:** `2026-1S`  
**Evaluable científicamente:** **No** (`False`)

**Unidad analítica (sintética)**

| Campo | Valor |
|---|---|
| Periodo | `2026-1S` |
| Id. Asignatura | `SYN-112` |
| Grupo | `SYN-112-G01` |
| Actividad | `TEORICA` |
| Bloque | `B1` |
| Sesión | `S1` |
| Unidad histórica | `(2026-1S, SYN-112, SYN-112-G01)` |
| Llave contextual | `SYN-PLAN-12|PROGRAMA_SINTETICO_BETA|SYN-112|COMPARTIDA|NO_COMBINADA|2026-1S` |

**Evidencias**

| tipo | estado | valor | temporalidad | procedencia | regla |
|---|---|---|---|---|---|
| `creditos` | POSITIVA | 4 | PREVIA | `PLAN_SINTETICO_CAPACITACION_HV1::creditos_y_vigencia` | R-08 |
| `docentes` | NEGATIVA | 1 | PREVIA | `CONSOLIDADO_SINTETICO_CAPACITACION_HV1::hoja=oferta` | R-07 |
| `capacidad` | NEGATIVA | 30 | PREVIA | `EXCEL_HABITAT_SINTETICO_CAPACITACION_HV1::asignacion_espacios` | R-04 |
| `sobrecupo` | NEGATIVA | 1 | PREVIA | `CONSOLIDADO_SINTETICO_CAPACITACION_HV1::hoja=oferta` | R-04 |
| `inscritos` | AUSENTE | NO_DISPONIBLE (AUSENTE) | POSTERIOR | `REGISTRO_SINTETICO_CAPACITACION_HV1::notas_del_periodo` | R-10 |
| `horario` | INSUFICIENTE | 1 | PREVIA | `MALLA_SINTETICA_CAPACITACION_HV1::cuadricula_semestre` | R-05 |
| `aula` | AUSENTE | NO_DISPONIBLE (AUSENTE) | PREVIA | `EXCEL_HABITAT_SINTETICO_CAPACITACION_HV1::asignacion_espacios` | R-03 |
| `tipo_actividad` | POSITIVA | TEORICA | PREVIA | `CONSOLIDADO_SINTETICO_CAPACITACION_HV1::hoja=oferta` | R-03 |
| `actividades` | INSUFICIENTE | 1 | PREVIA | `FORMATO_SERVICIOS_SINTETICO_CAPACITACION_HV1::unidad_prestadora` | R-09 |

**Reglas relacionadas:** `R-03`, `R-04`, `R-07`, `R-09`

**Decision esperada del instrumento:** `ESCALAR_NO_DECIDIR`

**Escalamiento:** `DECANATURA_Y_HABITAT`

**Contradicciones**

- `CT-C12-01` · El cupo (55) excede la capacidad del espacio (30) y la carga asignada al docente (22 h) excede el tope declarado (12 h). Resolver el espacio sin resolver la carga —o al reves— produce una oferta que no se puede dictar.
  - Evidencias implicadas: `capacidad`, `sobrecupo`, `docentes`
  - Regla en disputa: `R-04`
  - Unidad que la resuelve: HABITAT (espacio) + DECANATURA (cupo y carga)
  - ¿Requiere jerarquización humana?: **Sí**
- `CT-C12-02` · El espacio vive en el Excel de Habitat y el cupo en el Excel de oferta. No hay llave comun declarada: la reconciliacion entre ambos archivos no esta definida.
  - Evidencias implicadas: `aula`, `capacidad`
  - Regla en disputa: `R-03`
  - Unidad que la resuelve: HABITAT + coordinacion de programa
  - ¿Requiere jerarquización humana?: **Sí**

**Datos ausentes**

- `aula`
- `llave_comun_entre_excel_de_oferta_y_excel_de_espacios`
- `texto_normativo_del_tope_por_categoria`
- `inscritos`

**Justificación de inclusión.** El instrumento debe saber cuando NO le corresponde decidir. Aqui concurren las dos cadenas sin llave comun, el techo de capacidad instalada y una asignatura de servicio pendiente de equivalencia: el caso se escala a Decanatura y a Habitat.

---

## 7. Cifras documentadas que fundamentan los casos

| Cifra | Valor | Casos que la reproducen |
|---|---|---|
| Filas con código (consolidado 2025-2 v5) | 351 | `HV1-C03`, `HV1-C04` |
| Combinaciones (código, grupo, actividad) | 216 | `HV1-C03` |
| Grupos repetidos en 2 a 10 bloques | 38 | `HV1-C03` |
| Suma ingenua de TOTAL HORAS | 888 h | `HV1-C03` |
| Suma deduplicada por franja | 573 h | `HV1-C03` |
| Cupos sumados por fila | 6.266 | `HV1-C03` |
| Cupos por grupo-actividad | 3.871 | `HV1-C03` |
| Cruces de docente ingenuos | 154 | `HV1-C04` |
| Cruces deduplicados (docente, día, franja) | 5 | `HV1-C04` |
| Pares con grupo APAGADO o LIMITAR | 2 | `HV1-C04`, `HV1-C11` |
| Columnas del consolidado | 118 (87 vacías) | `HV1-C02`, `HV1-C08` |
| Tipo de docente HC / PL / AG / POSDOC | 205 / 102 / 13 / 1 | `HV1-C12` |
| Profesores de planta / hora cátedra | 32 / 37 | `HV1-C12` |
| Filas ofertadas por Ciencias Naturales | 326 de 351 | `HV1-C05`, `HV1-C06` |
| Filas de la unidad SERVICIOS en SOLICITADO | 22 | `HV1-C02`, `HV1-C12` |

Las cifras describen **ese** archivo (2025-2 v5, 30-may-2025). No son estimaciones del periodo ni de la Universidad y no se extrapolan.

---

## 8. Advertencia final

Estos casos son **sintéticos**. Su uso es exclusivamente de capacitación. Cualquier reporte que los presente como validación humana de R07, como evidencia institucional o como observación experimental incurre en una afirmación falsa.

