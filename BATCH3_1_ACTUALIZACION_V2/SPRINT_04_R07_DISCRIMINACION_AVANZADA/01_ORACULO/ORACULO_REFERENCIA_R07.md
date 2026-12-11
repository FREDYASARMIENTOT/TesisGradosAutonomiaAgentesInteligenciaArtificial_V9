# ORÁCULO DE REFERENCIA INDEPENDIENTE — R07

**Identificador:** `ORACULO_REFERENCIA_R07`
**Módulo:** `PLATAFORMA_VALIDACION_EXPERIMENTAL_TESIS/engines/r07/oraculo.py`
**Rúbrica:** `RUBRICA_R07_V2.0.0`
**Hash de rúbrica congelado:** `509e869ef69f771b01e9ef675b70ba705cc7d6c3e2593ada2990d104da399130`
**Naturaleza de la referencia:** `Y_REF_RUBRICA_DETERMINISTA_R07`

---

## 1. Firma autorizada

```python
def construir_referencia_r07(
    evidencias: Sequence[EvidenciaR07],
    *,
    version_rubrica: str = VERSION_RUBRICA_R07,
    unidad_id: str = "",
) -> ReferenciaR07
```

**Parámetros reales verificados por inspección:** `['evidencias', 'version_rubrica', 'unidad_id']`

### Entradas prohibidas (verificadas por prueba)

`probabilidades` · `predicciones` · `probabilidad` · `prediccion` · `decision_final` ·
`decisiones` · `salidas` · `p_jueces` · `auc` · `y_pred` · `y_hat`

Cualquier intento de pasar uno de estos nombres produce `TypeError`. **La independencia es
estructural, no declarativa:** el oráculo no puede consumir lo que su firma no acepta.

---

## 2. Contrato de independencia

El oráculo **no recibe**:

- Probabilidades de los cinco jueces.
- Predicciones del discriminador.
- Salidas de H-SIM, A-IA o H+A.
- Resultados del modelo combinado.
- Decisiones finales de los flujos que se comparan.

El oráculo **sí recibe**: evidencias permitidas, versión de la rúbrica y el identificador
de la unidad.

---

## 3. Rúbrica v2 — dimensiones declaradas

| Clave | Dimensión | Constructo | Peso | Regla | Evidencias |
|---|---|---|---:|---|---|
| `estructura_academica` | Estructura académica | C1 | 1,0 | `RUB-C1-001` | `creditos` |
| `actividad_docente` | Actividad docente | C1 | 1,0 | `RUB-C1-002` | `docentes` |
| `capacidad_declarada` | Capacidad declarada | C1 | 0,5 | `RUB-C1-003` | `capacidad` |
| `sin_contradiccion` | Sin contradicción de sobrecupo | C2 | 1,0 | `RUB-C2-001` | `sobrecupo` |
| `coherencia_capacidad_inscritos` | Capacidad y hacinamiento | C2 | 0,5 | `RUB-C2-002` | `capacidad`, `sobrecupo` |
| `completitud_efectiva` | Completitud efectiva | C2 | 0,5 | `RUB-C2-003` | `creditos`, `docentes`, `capacidad` |
| `integridad_referencias` | Integridad de referencias | C2 | 0,5 | `RUB-C2-004` | `horario`, `aula` |

**Peso total:** 5,0 · **Pesos por constructo:** C1 = 2,5 · C2 = 2,5 · **C3 = 0,0**

**Dimensiones esenciales:** `estructura_academica`, `actividad_docente`.
Un incumplimiento **con evidencia presente** impide la coherencia con independencia del
promedio. La **ausencia** de evidencia no activa esta regla: activa la indeterminación.

**Umbral de referencia:** 0,75 · **Umbral de incertidumbre:** 0,75

### Dimensión excluida del juicio

| Clave | Constructo | Motivo |
|---|---|---|
| `uso_operativo` | **C3** | Es un resultado posterior a la publicación. No es sinónimo de calidad institucional. Se analiza como objetivo independiente. |

---

## 4. Procedimiento de decisión

```
1. Indexar las evidencias por nombre.
2. Evaluar cada dimensión. Sin evidencia → None (NO evaluable), nunca 0.
3. Ponderar solo las dimensiones evaluables, renormalizando por el peso disponible,
   de modo que una unidad no quede penalizada por lo que la fuente no informa.
4. Incertidumbre = fracción de peso NO evaluable.
5. Etiquetar:
     incertidumbre ≥ 0,75        → INDETERMINADO_POR_EVIDENCIA_INSUFICIENTE
     dimensión esencial fallida  → NO_COHERENTE_POR_DIMENSION_ESENCIAL
     puntuación ≥ 0,75           → COHERENTE_CON_LA_RUBRICA
     en otro caso                → NO_COHERENTE_CON_LA_RUBRICA
```

---

## 5. Pruebas de independencia (bloqueantes)

| # | Prueba | Criterio | Resultado |
|---|---|---|---|
| A1 | Firma sin parámetros de predicción | Inspección por `inspect.signature` | **`PASA`** |
| A2 | Argumentos prohibidos rechazados | `TypeError` en los 11 nombres | **`PASA`** |
| A3 | Discrepancia con la decisión de autoridad | > 0 | **`PASA`** (0,42 y 0,62) |
| A4 | Correlación con la autoridad | < 1,0 | **`PASA`** |
| A5 | Invariante contrafactual | Referencia idéntica al perturbar | **`PASA`** |
| A6 | Hash de rúbrica congelado | Idéntico entre iteraciones | **`PASA`** (`509e869e…9130`) |
| A7 | **Guarda estructural de temporalidad** | Intersección vacía con POSTERIOR | **`PASA`** (100 unidades, 0 fallos) |

### A7 — Corrección del hallazgo A-01

La verificación anterior era **ciega al defecto**: perturbaba el nombre fijo
`prediccion_de_flujo_simulada`, que la rúbrica nunca lee, por lo que pasaba por vacuidad
mientras `coherencia_capacidad_inscritos` consumía `inscritos` (POSTERIOR).

La verificación corregida:

1. Reúne las evidencias que la rúbrica declara **requeridas**.
2. Comprueba la **intersección** con las evidencias POSTERIOR presentes.
3. **Perturba cada evidencia requerida** —no un nombre fijo— y comprueba que la
   referencia permanece idéntica para las posteriores.

Se verificó que **detecta** el defecto al reintroducirlo (`NO_CUMPLE_FUGA_TEMPORAL`,
intersección `['inscritos']`) y que **pasa** con la rúbrica corregida.

---

## 6. Salida del oráculo

`ReferenciaR07` conserva: valor binario, categoría original, incertidumbre, puntuación,
reglas aplicadas, evidencias usadas, versión de la rúbrica, hash, justificación y
componentes por dimensión.

La reducción a binario es una comodidad de evaluación: **la categoría original nunca se
descarta**.

---

## 7. Declaración

> El oráculo **no recibe** probabilidades de jueces, predicciones del discriminador,
> salidas de los flujos evaluados ni decisiones finales. Su independencia es estructural y
> se verifica por prueba.

> La referencia es `Y_REF_RUBRICA_DETERMINISTA_R07`. **No** es una referencia humana real
> (`es_referencia_humana_real: false`).

> Esta rúbrica se construye sobre las mismas evidencias que el discriminador recibe. Un
> AUC alto contra ella mide la capacidad de **reproducir un criterio determinista**, NO de
> validar calidad institucional independiente.
