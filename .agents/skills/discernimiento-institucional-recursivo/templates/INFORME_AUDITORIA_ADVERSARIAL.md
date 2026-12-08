# Informe de auditoría adversarial — `<audit_id>`

> Plantilla de la skill `discernimiento-institucional-recursivo`. El auditor **busca refutar**; no
> corrige. Un hallazgo solo se considera corregido con evidencia **y** una prueba independiente que
> lo verifique.

## 1. Identificación

| Campo | Valor |
|---|---|
| `audit_id` | |
| Objeto auditado | |
| Versión del algoritmo | |
| `run_id` auditado | |
| Auditor | |
| Constructor del objeto | |
| **¿Auditor distinto del constructor?** | |
| Fecha (UTC) | |
| Alcance de la independencia | `DE_METODO` / `PLENA` |

> Un agente **no** puede aprobar sus propias modificaciones. Si la independencia es de método y no de
> modelo, **se declara** y no se presenta como independencia plena.

## 2. Objeto y método

- **Qué se audita:**
- **Qué se intenta refutar:**
- **Método empleado:**
- **Evidencia examinada:**
- **Comprobaciones ejecutadas** (no declaradas):

| # | Comprobación | Comando o procedimiento | Resultado |
|---|---|---|---|
| 1 | | | |

## 3. Búsqueda dirigida de defectos

### 3.1 Pruebas vacuas

| Prueba | ¿Puede fallar? | ¿Ejecuta su aserción? | Veredicto |
|---|---|---|---|
| | | | |

- **Detección por análisis sintáctico (AST) ejecutada:** SÍ / NO
- **Pruebas vacuamente verdaderas detectadas:**
- **Conteo de pruebas que ejecutaron su aserción:**

> Una prueba que no puede fallar **no cuenta** como superada.

### 3.2 Asociación de métricas

| Métrica | Señal sobre la que se midió | ¿Correcta? | Hallazgo |
|---|---|---|---|
| AUC | | Debe ser **señal cruda** | |
| ECE | | Escalera calibrada | |
| Brier | | Escalera calibrada | |

### 3.3 Curvas CORP

| Curva | Partición declarada | Total de la curva | Total de la partición | ¿Coincide? |
|---|---|---:|---:|---|
| | | | | |

- **Curvas repetidas bajo particiones distintas detectadas:**

### 3.4 Procedencia

| Afirmación | Artefacto de origen localizable | ¿Localizable? |
|---|---|---|
| | | |

- **Atribución falsa de procedencia detectada:**
- **Cifras sin artefacto de origen:**

### 3.5 Evidencias y variables

| Elemento | Hallazgo |
|---|---|
| Evidencias insuficientes que sostienen conclusiones | |
| Variables fantasma | |
| Tokens de bloqueo usados como predictores | |
| Categorías completadas sin evidencia | |

### 3.6 Integridad y sellado

| Artefacto | Hash declarado | Hash real | ¿Verifica? |
|---|---|---|---|
| | | | |

- **Datos modificados después del sellado:**
- **Auto-referencia del sellado** (manifiesto sellado antes de escribirse):
- **Generaciones múltiples de la misma cifra:**

### 3.7 Reproducibilidad

| Resultado | ¿Reproducible? | Elementos no reproducibles |
|---|---|---|
| | | |

- **Semillas no documentadas:**
- **Unidades de remuestreo no documentadas:**

### 3.8 Métricas aparentemente perfectas

| Métrica | Valor | ¿Degeneración comprobada? | Causa |
|---|---:|---|---|
| | | | |

Causas a descartar: banco decidible por construcción · predicción de una sola clase · colapso del
calibrador · fuga entre particiones.

### 3.9 Degeneración del calibrador

| Comprobación | Resultado |
|---|---|
| `n_bloques` | |
| ¿Colapsa a constante? | |
| ¿AUC exactamente igual al azar? | |
| ¿Se declaró `calibrador_degenerado`? | |
| ¿Se publicó la discriminación sobre señal cruda? | |

### 3.10 Línea base constante

| Medida publicada | ¿Trae su línea base constante? | ¿Declara si la supera? |
|---|---|---|
| | | |

### 3.11 Privacidad

| Comprobación | Resultado |
|---|---|
| Nombres o documentos en artefactos | |
| Identificadores indirectos reconstruibles | |
| Clave de seudonimización expuesta | |
| Perfiladores con valores personales | |
| Ausencia confundida con entidad real | |

### 3.12 Independencia y particiones

| Comprobación | Resultado |
|---|---|
| Intersección entre todas las parejas de particiones | |
| `test_ciego ⊂ test` u otro solapamiento | |
| Componente conectado mayor | |
| Tamaño efectivo vs. nominal | |

### 3.13 Actores y validación

| Comprobación | Resultado |
|---|---|
| ¿Se simulan personas reales? | |
| ¿Roles sintéticos declarados como tales? | |
| ¿`EVALUACION_HUMANA_NO_DISPONIBLE` declarada? | |
| ¿Se emitió alguna declaración prohibida? | |

## 4. Afirmaciones refutadas

| # | Afirmación del constructor | Evidencia de la refutación | Severidad |
|---|---|---|---|
| 1 | | | |

## 5. Afirmaciones que resistieron

| # | Afirmación | Método con el que se verificó |
|---|---|---|
| 1 | | |

## 6. Hallazgos por severidad

| Severidad | # | Hallazgo | Evidencia | Condición de levantamiento |
|---|---:|---|---|---|
| CRÍTICO | 1 | | | |
| MAYOR | 1 | | | |
| MENOR | 1 | | | |
| OBSERVACIÓN | 1 | | | |

> Todo defecto **crítico** exige una **prueba de regresión** que falle si el defecto reaparece.

## 7. Veredicto

| Campo | Valor |
|---|---|
| Veredicto | `APROBADO` / `APROBADO_CON_LIMITACIONES` / `NO_APROBADO` |
| ¿Hallazgos críticos abiertos? | |
| Condiciones exigidas para el levantamiento | |
| Limitaciones residuales que subsisten | |
| Registro de hallazgos originales conservado | |

> Con al menos un hallazgo crítico abierto, el veredicto **impide la aprobación**.

## 8. Integridad del árbol durante la auditoría

| Elemento | Hash al inicio | Hash al cierre | ¿Modificado? |
|---|---|---|---|
| Artefactos auditados | | | |
| Fuentes originales | | | |

> Si un artefacto cambió durante la auditoría, se declara modificado con su ruta y la auditoría **no
> se considera concluyente**.

## 9. Seguimiento de correcciones

| # | Hallazgo | ¿Corregido? | Evidencia de la corrección | Prueba independiente que la verifica | ¿Prueba de regresión? | Estado |
|---|---|---|---|---|---|---|
| 1 | | | | | | |

> Un hallazgo solo se considera **corregido** cuando existe evidencia **y** una prueba independiente
> que verifica la corrección. Una corrección sin prueba asociada se considera **incompleta**.
