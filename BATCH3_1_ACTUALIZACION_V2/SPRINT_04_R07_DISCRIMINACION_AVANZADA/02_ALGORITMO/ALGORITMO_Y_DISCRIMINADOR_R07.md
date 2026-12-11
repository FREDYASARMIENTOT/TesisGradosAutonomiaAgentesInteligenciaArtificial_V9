# ALGORITMO Y DISCRIMINADOR — R07

**Sprint:** `SPRINT_04_R07_DISCRIMINACION_AVANZADA`
**Núcleo:** `R07-CORE-1.0.0`
**Idioma:** español de Colombia (es-CO)

---

## 1. Componentes implementados

| Módulo | Líneas aprox. | Responsabilidad |
|---|---:|---|
| `engines/r07/contratos.py` | 320 | Evidencias (6 estados, 4 temporalidades), referencia, constructos |
| `engines/r07/rubrica.py` | 400 | Rúbrica declarativa v2, hash, dimensiones esenciales |
| `engines/r07/oraculo.py` | 560 | Referencia independiente + guardas |
| `engines/r07/jueces_r07.py` | 470 | Cinco jueces alineados a la rúbrica |
| `engines/r07/discriminador.py` | 520 | Cuatro estrategias + selección |
| `engines/r07/evaluacion.py` | 330 | Discriminación y calibración separadas |
| `engines/r07/protocolo.py` | 340 | Viabilidad, particiones, CV anidada, acta del ciego |
| `engines/r07/benchmark.py` | 400 | Escenario B sintético |
| `engines/r07/simulacion_r07.py` | 620 | Trayectorias deterministas de roles |
| `engines/r07/gobernanza.py` | 300 | Recomendación, abstención, HITL |
| `app/services/r07_adaptador.py` | 300 | Unidades reales → evidencias |
| `app/services/r07_dataset.py` | 290 | Dataset derivado con linaje |
| `app/services/r07_ejecutor.py` | 560 | Las diez etapas |

**Independencia del núcleo:** `engines/r07/` no importa `app.*` ni `domain.*`.
Verificado con `scripts/verificar_independencia_dominio.py` → **PASA** (11 archivos).

---

## 2. Los cinco jueces

| Juez | Dimensión | Constructo | Qué mide |
|---|---|---|---|
| J1 `ESTRUCTURA_ACADEMICA` | Estructura académica | C1 | Magnitud de créditos (sigmoide, no bandera) |
| J2 `COBERTURA_DOCENTE` | Cobertura docente | C1 | Razón docentes/actividades |
| J3 `COHERENCIA_INTERNA` | Coherencia interna | C2 | Sobrecupo y relación capacidad/inscritos |
| J4 `COMPLETITUD_EFECTIVA` | Completitud efectiva | C2 | Campos con varianza informados |
| J5 `INTEGRIDAD_REFERENCIAS` | Integridad referencias | C2 | Referencias de programación declaradas |

### Reglas que los jueces respetan

- **Ninguno usa evidencia de uso operativo (C3).** J5 mide referencias de programación,
  **no** ocupación. Es la corrección explícita del diseño previo.
- La probabilidad se acota a `[0,05, 0,95]`: nunca 0 ni 1 exactos.
- Una dimensión sin evidencia produce `INDETERMINADO` con incertidumbre 1,0, no un 0,5
  que afirmaría una creencia inexistente.
- **Conservan su probabilidad original sin modificar.**

### Señal medida

| Juez | Valores distintos 1S | r con referencia 1S | Valores distintos 1E | r con referencia 1E |
|---|---:|---:|---:|---:|
| J1 | 6 | +0,493 | 7 | −0,543 |
| J2 | 21 | +0,723 | 15 | +0,522 |
| J3 | 33 | +0,305 | 14 | −0,692 |
| J4 | **1** | −0,000 | **1** | −0,000 |
| J5 | **1** | −0,000 | **1** | −0,000 |

**Redundancia declarada:** J4–J5 correlacionan **1,00** (umbral 0,85) y son constantes.
Se declaran como «jueces sin información»; no se ocultan ni se eliminan en silencio.

---

## 3. Las cuatro estrategias del discriminador

| # | Estrategia | Fundamento |
|---|---|---|
| E1 | Mejor juez individual | Referencia mínima a superar |
| E2 | Regresión logística regularizada L2 | Maneja correlación entre jueces |
| E3 | Combinación ponderada (pesos ∝ \|correlación\|) | Comparable con R06 |
| E4 | Modelo simple (1–2 características) | Con N pequeño suele ganar |

**Criterio de selección, declarado antes de ejecutar:** mejor AUC medio en validación
cruzada repetida **sobre datos de desarrollo**; empates resueltos por **menor
complejidad**. El conjunto ciego no participa.

### Resultados de la comparación

| Estrategia | Complejidad | AUC 1S | AUC 1E |
|---|---:|---:|---:|
| **E1 Mejor juez** | 1 | **1,000** | **0,981** |
| E4 Modelo simple | 2 | 1,000 | 0,981 |
| E2 Logística L2 | 4 | 0,976 | 0,963 |
| E3 Ponderada | 3 | 0,938 | 0,817 |

**Seleccionada: `E1_MEJOR_JUEZ_INDIVIDUAL`** en ambos periodos, por menor complejidad ante
empate con E4.

> Que gane el modelo **más simple** es un resultado, no un defecto: con cinco jueces de
> los cuales dos son constantes, la combinación no aporta. Se reporta tal cual.

---

## 4. Filtro de constructo (corrección de A-01)

El filtro comprueba **dos** condiciones, no una:

```python
if c.constructo == "C3":              motivo = "CONSTRUCTO_C3_USO_OPERATIVO_POSTERIOR"
elif getattr(c, "tipo", None) == "POSTERIOR": motivo = "EVIDENCIA_POSTERIOR"
```

La versión anterior comprobaba solo `constructo`, de modo que una evidencia **POSTERIOR**
mal etiquetada como `C2` atravesaba el filtro. Esa era la vía del hallazgo A-01.

---

## 5. Métricas y referencias obligatorias

Toda tabla publica: **azar** (AUC 0,50) · **predictor constante** (prevalencia) ·
**prevalencia de la muestra** · **mejor juez individual** · **algoritmo combinado** ·
**algoritmo mejorado**.

**Discriminación:** AUC-ROC · PR-AUC **con su tasa base** · balanced accuracy · precision ·
recall · F1 · MCC · matriz de confusión.

**Calibración:** Brier · ECE **con detalle por bloque** · Log Loss · línea base constante.

**Incertidumbre:** bootstrap agrupado, IC 95 % percentil, sensibilidad a la semilla.

> Una métrica no aplicable se **explica**; nunca se sustituye por cero.
> Calibrar no es discriminar: un modelo puede mejorar Brier o ECE sin mover el AUC.

---

## 6. Gobernanza HITL

```
A_i = π(D_i, S_i, U_i, H_i)
```

| Condición | Estado resultante |
|---|---|
| Sin evidencia evaluable | `ABSTENERSE_POR_EVIDENCIA_INSUFICIENTE` |
| Contradicción abierta | `REQUIERE_REVISION_HUMANA` |
| Incertidumbre ≥ 0,60 | `REQUIERE_REVISION_HUMANA` |
| Probabilidad en `[0,40, 0,60]` | `REQUIERE_REVISION_HUMANA` |
| Probabilidad < 0,40 con evidencia | `DEVOLVER_PARA_AJUSTE` |
| Probabilidad ≥ 0,70 con evidencia | `APOYAR_PUBLICACION` (**sin autoridad**) |

| Periodo | Apoyar | Revisar | Devolver | Escalamiento |
|---|---:|---:|---:|---:|
| 2026-1S | 44 | 9 | 47 | 0,09 |
| 2026-1E | 16 | 14 | 70 | 0,14 |

**Verificado:** ninguna recomendación otorga autoridad institucional → `PASA`.

---

## 7. Configuración congelada

| Parámetro | Valor |
|---|---|
| Semilla global | `20260707` |
| N por periodo | 100 |
| Particiones | 60 / 20 / 20 |
| Niveles de ruido del benchmark | 0,05 / 0,15 / 0,30 |
| Réplicas de bootstrap | 1.000 |
| Permutaciones de no fuga | 100 |
| Umbral de referencia | 0,75 |
| Umbral de incertidumbre | 0,75 |
| Umbral de redundancia | 0,85 |
| Cotas de señal por juez | [0,05, 0,95] |

Los manifiestos por periodo registran git SHA, rama, versión de Python, dependencias,
hash de fuente, de dataset, de rúbrica, de modelo y de skills, semilla, comando, fecha y
verificaciones.
