# RESULTADO_R07_2026_1E — R07 · Escenario A y B (2026-1E)

> **Estado:** `NO_VALIDADO_REFERENCIA_INDEPENDIENTE_PENDIENTE`
> **Etiqueta escenario A:** `SIMULACION_SOBRE_DATOS_INSTITUCIONALES_DERIVADOS`
> **Etiqueta escenario B:** `SIMULACION_SINTETICA_CONTROLADA`
> **Núcleo:** `R07-CORE-1.0.0` · **Semilla:** `20260707` · **Hash rúbrica:** `509e869e…9130`
> **JSON completo:** regenerable; hash canónico del resultado
> `161d83f85bdfc0d6f90f837570d2d257a6a625608ab37046253c0cb9e3c9f06e`.

---

## 1. Escenario A — datos institucionales derivados

**Etiqueta obligatoria:** `SIMULACION_SOBRE_DATOS_INSTITUCIONALES_DERIVADOS`

### 1.1 Fuente y selección

| Aspecto | Valor |
|---|---|
| Fuente | `10_RefeConten\data 25-26\data 26\Oferta academica por 2026-1E.xlsx` |
| SHA-256 antes | `3902be7614b63357ad7192cd8546ed890a22f85e1e90aa817f5f3becc9701b43` |
| SHA-256 después | `3902be7614b63357ad7192cd8546ed890a22f85e1e90aa817f5f3becc9701b43` |
| Fuente modificada | **No** |
| Universo | 2.123 unidades |
| Seleccionadas | **100** (muestreo estratificado, semilla 20260707) |
| Hash dataset derivado | `189f8477a01cff5fd64c0bd7b35788f99738abf5ec240b903b2be473a95f9117` |

### 1.2 Paso 1 — Unidad analítica

- **100 unidades**, sin duplicación → `PASA`.
- 22 campos con varianza, **7 constantes excluidos**.

### 1.3 Paso 2 — Evidencias

- 900 evidencias: `AUSENTE` 205 · `POSITIVA` 600 · `POSTERIOR` 95.
- Por tipo: `PREVIA` 800 · `POSTERIOR` 100.

### 1.4 Paso 3 — Trayectorias institucionales

| Aspecto | Valor |
|---|---|
| Decisión de autoridad | `DEVUELVE_PARA_AJUSTE` **92** · `ESCALA_A_REVISION_HUMANA` 8 |
| Desacuerdos | **590** |
| Determinismo | **PASA** |

### 1.5 Paso 4 — Referencia independiente

| Aspecto | Valor |
|---|---|
| Versión rúbrica | `RUBRICA_R07_V2.0.0` |
| Hash rúbrica | `509e869ef69f771b01e9ef675b70ba705cc7d6c3e2593ada2990d104da399130` |
| Positivos / negativos | **38 / 62** |
| Indeterminados | 0 |
| Firma del oráculo | **PASA** |
| Prueba contrafactual | **PASA** |
| Coincidencia con autoridad | **0,62** (62/100) |
| Pesos por constructo | C1 2,5 · C2 2,5 · **C3 0,0** |

**El hash de la rúbrica es idéntico al de 2026-1S**, lo que demuestra que la
referencia se **congeló** y no se reajustó por periodo.

### 1.6 Paso 5 — Cinco jueces

| Juez | Constructo | Valores distintos | Rango | r con referencia |
|---|---|---:|---|---:|
| J1 Estructura académica | C1 | 7 | 0,142–0,950 | **−0,543** |
| J2 Cobertura docente | C1 | 15 | 0,147–0,608 | **0,522** |
| J3 Coherencia interna | C2 | 14 | 0,500–0,852 | **−0,692** |
| J4 Completitud efectiva | C2 | **1** | 0,818–0,818 | −0,000 |
| J5 Integridad referencias | C2 | **1** | 0,818–0,818 | −0,000 |

- **Redundancia detectada:** J4–J5 correlacionan **1,00**.
- **Jueces sin información:** J4 y J5.

**Hallazgo relevante:** J1 y J3 tienen correlación **negativa** con la referencia en
este periodo (−0,543 y −0,692), mientras que en 2026-1S eran positivas (0,493 y
0,305). La señal de los jueces **no es estable entre periodos**. Esto se declara y no
se corrige.

### 1.7 Paso 6 — Viabilidad y particiones

| Aspecto | Valor |
|---|---|
| Estimable | **Sí** (38 positivos / 62 negativos) |
| Ancho IC95 aproximado del AUC | 0,234 |
| TRAIN / VALIDATION / TEST | 60 / 20 / 20 |
| Fuga entre particiones | **Ninguna** (`PASA`) |

### 1.8 Paso 7 — Discriminador (selección solo en desarrollo)

| Estrategia | AUC medio (CV desarrollo) | Desv. | Complejidad |
|---|---:|---:|---:|
| **E1 Mejor juez individual** | **0,981** | 0,040 | 1 |
| E4 Modelo simple | 0,981 | 0,040 | 2 |
| E2 Logística regularizada L2 | 0,963 | 0,041 | 4 |
| E3 Combinación ponderada | 0,817 | 0,124 | 3 |

- **Seleccionada:** `E1_MEJOR_JUEZ_INDIVIDUAL` por menor complejidad ante empate.
- Validación cruzada anidada: **0,960**.

### 1.9 Paso 8 — Evaluación

**Desarrollo:**

| Flujo | AUC | Brier | ECE | Brier constante |
|---|---:|---:|---:|---:|
| E1 Mejor juez | 0,981 | 0,1196 | 0,2669 | 0,2344 |
| Azar | 0,500 | 0,2500 | 0,1250 | 0,2344 |
| Predictor constante | 0,500 | 0,2344 | 0,0000 | 0,2344 |

**Conjunto reservado (TEST, una sola vez):**

| Flujo | AUC | Brier | n |
|---|---:|---:|---:|
| E1 Mejor juez | **1,000** | 0,1456 | 20 |
| Azar | 0,500 | 0,2500 | 20 |
| Predictor constante | 0,500 | 0,2400 | 20 |

**Acta del ciego:** consumido **una sola vez**, huella `3e758ef58d24422a`,
hash del modelo `4dff37c9e01e6c84…`.

`recall@10 %`: 8 revisadas, 7 positivos capturados de 30 → recall 0,233,
**precision 0,875**.

### 1.10 Paso 9 — Incertidumbre

- Bootstrap **por filas**, IC percentil, **1.000 réplicas**.
- AUC puntual **0,983** · IC95 **[0,940, 1,000]** · error estándar 0,018.
- **Advertencia:** intervalos optimistas si existen grupos relacionados.
- **Recalculado agrupado por `id_asignatura`** (**80 grupos**): IC95 **[0,938, 1,000]**,
  error estándar 0,0188. La diferencia es mínima.
- **Agrupación por docente: NO VERIFICABLE** (la fuente no informa identidad docente).

### 1.11 Paso 10 — Gobernanza HITL

| Estado | n |
|---|---:|
| `APOYAR_PUBLICACION` | 16 |
| `DEVOLVER_PARA_AJUSTE` | 70 |
| `REQUIERE_REVISION_HUMANA` | 14 |

- Tasa de escalamiento: **0,14**.
- **Sin autoridad institucional otorgada:** `PASA`.

---

## 2. Escenario B — benchmark sintético controlado

**Etiqueta obligatoria:** `SIMULACION_SINTETICA_CONTROLADA`

| Ruido | AUC (CV 5 pliegues) | Prevalencia | Objetivo ≥ 0,90 |
|---|---:|---:|---|
| 0,05 | **0,9986** | 0,4925 | Sí |
| 0,15 | **0,9860** | 0,4975 | Sí |
| 0,30 | **0,9659** | 0,5025 | Sí |

**Prueba de permutación:** 100 permutaciones, AUC medio **0,496857**, desviación de azar
**0,003143** → **`PASA`**. **Veredicto: `PASA`.**

*Cifras corregidas por la reconciliación científica. El informe citaba 0,998 / 0,990 /
0,971 y 30 permutaciones con AUC 0,480, de una corrida anterior.*

El benchmark es **idéntico entre periodos** porque no depende de los datos
institucionales: es un generador sintético con semilla fija. Eso es lo esperado y se
declara.

---

## 3. ADVERTENCIA VINCULANTE — naturaleza tautológica

**Ninguna cifra de discriminación de esta sección puede presentarse como validación
del algoritmo.**

La misma comprobación aplicada a 2026-1S mostró que la referencia es **99,25 %
reproducible** por la regla `docentes>0`. El AUC alto del escenario A mide
**reconstruir una regla determinista** sobre las mismas evidencias que el modelo
recibe, no calidad institucional independiente.

---

## 4. Contraste entre periodos

| Aspecto | 2026-1S | 2026-1E |
|---|---|---|
| Universo | 4.274 | 2.123 |
| Referencia (pos/neg) | 58 / 42 | 38 / 62 |
| Coincidencia con autoridad | 0,42 | 0,62 |
| J1 r con referencia | **+0,493** | **−0,543** |
| J3 r con referencia | **+0,305** | **−0,692** |
| E1 AUC desarrollo | 1,000 | 0,981 |
| CV anidada | 0,971 | 0,960 |
| TEST AUC | 1,000 | 1,000 |
| Tasa de escalamiento | 0,09 | 0,14 |
| Hash rúbrica | `509e869e…9130` | `509e869e…9130` (idéntico) |

**El signo de la correlación de J1 y J3 se invierte entre periodos.** La señal de los
jueces no es estable, y eso limita cualquier afirmación de generalidad. Se reporta
como hallazgo; no se corrige ni se selecciona el periodo favorable.

---

## 5. Declaraciones prohibidas NO emitidas

`VALIDACION_HUMANA_REAL` · `VALIDACION_INSTITUCIONAL_REAL` ·
`INSTITUCIONALIZADO_VERIFICADO` · `GENERALIZACION_EMPIRICA_ENTRE_DOMINIOS` ·
`SUPERIORIDAD_DE_UN_FLUJO` · `R07_VALIDADO`

**Estado global:** `NO_VALIDADO_REFERENCIA_INDEPENDIENTE_PENDIENTE`
