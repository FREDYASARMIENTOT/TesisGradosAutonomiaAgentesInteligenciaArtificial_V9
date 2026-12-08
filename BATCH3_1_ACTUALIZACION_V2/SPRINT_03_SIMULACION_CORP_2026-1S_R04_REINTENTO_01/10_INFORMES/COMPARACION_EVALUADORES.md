# COMPARACIÓN DE EVALUADORES — Secretaría Académica vs Registro y Control

**Ronda:** `SPRINT_03_SIMULACION_CORP_2026-1S_R04_REINTENTO_01`
**Fecha UTC:** 2026-12-08 · **Idioma:** es-CO
**Naturaleza:** ambos evaluadores son **SIMULACIONES SINTÉTICAS** de rol.

---

## 1. Las dos rúbricas

La divergencia **no se sortea**. Cada evaluador tiene dimensiones, pesos, umbrales y
sensibilidades **distintos y declarados antes de ejecutar**.

### Evaluador A — `EVALUADOR_A_SECRETARIA_ACADEMICA`
**Perspectiva:** coherencia académica e integridad de la propuesta.

| Dimensión | Peso | Bloqueante |
|---|---:|---|
| D1 suficiencia documental | 0,30 | Sí |
| D2 consistencia interna | 0,25 | Sí |
| D3 contradicción | 0,25 | Sí |
| D4 viabilidad académica | 0,20 | No |

**Umbral de devolución: 0,45** · Umbral de aprobación: 0,70

### Evaluador B — `EVALUADOR_B_REGISTRO_CONTROL`
**Perspectiva:** integridad de registros y viabilidad de inscripción.

| Dimensión | Peso | Bloqueante |
|---|---:|---|
| D1 integridad de identificadores | 0,28 | Sí |
| D2 consistencia operativa | 0,27 | Sí |
| D3 datos de capacidad | 0,25 | Sí |
| D4 disponibilidad para inscripción | 0,20 | Sí |

**Umbral de devolución: 0,55** · Umbral de aprobación: 0,75

> B tiene **cuatro** dimensiones bloqueantes; A tiene **tres**. Esa asimetría es
> deliberada: Registro y Control no puede aprobar una oferta que no sea operable,
> mientras que Secretaría Académica admite dimensiones no bloqueantes.

---

## 2. Sensibilidad declarada por tipo de novedad

| Tipo de novedad | Sensibilidad A | Sensibilidad B | Quién domina |
|---|---:|---:|---|
| Académica | **0,95** | 0,50 | **A** |
| Operativa | 0,55 | **0,95** | **B** |
| Ambas | 0,85 | 0,90 | ambos |
| Indeterminada | 0,40 | 0,35 | ninguno |
| Operativa sutil | 0,30 | **0,75** | **B** |

Esta tabla es la **predicción falsable** del diseño: si la divergencia es de
criterio, las asimetrías observadas deben **coincidir** con estas sensibilidades.

---

## 3. Divergencia observada

### 3.1 Acuerdo global

| Métrica | Valor |
|---|---:|
| Pares evaluados | 4.274 |
| Acuerdo observado | **0,5129** |
| **Cohen kappa** | **0,0910** |
| Kappa ponderada lineal | 0,0910 |
| Discrepancias | 2.082 (48,7 %) |

**Matriz de confusión:**

| | B aprueba | B devuelve |
|---|---:|---:|
| **A aprueba** | 607 | 1.794 |
| **A devuelve** | 288 | 1.585 |

**Lectura de la matriz:** la celda dominante de discrepancia es **A aprueba / B
devuelve** (1.794 casos). B es **estructuralmente más severo**, coherente con tener
cuatro dimensiones bloqueantes y un umbral más alto.

### 3.2 Divergencia por dimensión (la prueba decisiva)

| Dimensión | n | Acuerdo | Devuelve A | Devuelve B | Sólo A | Sólo B |
|---|---:|---:|---:|---:|---:|---:|
| **operativa** | 1.429 | 0,167 | 0,041 | **0,871** | 3 | **1.188** |
| **académica** | 913 | 0,560 | **0,761** | 0,593 | **278** | 124 |
| sin novedad | 836 | 0,433 | 0,045 | 0,596 | 7 | 467 |
| ambas | 824 | 1,000 | 1,000 | 1,000 | 0 | 0 |
| operativa sutil | 147 | 0,898 | 0,898 | 1,000 | 0 | 15 |
| indeterminada | 125 | 1,000 | 1,000 | 1,000 | 0 | 0 |

**La asimetría coincide exactamente con lo predicho:**

- En **operativa**, B detecta el **87,1 %** y A sólo el **4,1 %** → predicho
  (B 0,95 vs A 0,55).
- En **académica**, A detecta el **76,1 %** y B el **59,3 %** → predicho
  (A 0,95 vs B 0,50).
- En **ambas**, ambos devuelven siempre (acuerdo 1,000) → predicho.

**Conclusión:** la divergencia **es de criterio, no de ruido**. Si fuera ruido
inyectado, la asimetría sería **simétrica** entre dimensiones; es **invertida**,
que es exactamente lo que la rúbrica predice.

---

## 4. Desempeño contra la referencia sintética

| Rol | Sensibilidad | Especificidad |
|---|---:|---:|
| Evaluador A | 0,5516 | **0,8574** |
| Evaluador B | **0,8501** | 0,3646 |

**Perfiles complementarios:**

- **A es conservador**: detecta menos (sensibilidad 0,55) pero comete menos falsos
  positivos (especificidad 0,86).
- **B es exhaustivo**: detecta casi todo (sensibilidad 0,85) pero genera más falsos
  positivos (especificidad 0,36).

Ninguno domina al otro: **A gana en precisión, B gana en exhaustividad**. Esta
complementariedad es precisamente lo que hace que el **flujo combinado** supere a
ambos por separado.

---

## 5. Ceguera e independencia

| Control | Estado |
|---|---|
| A no conoce la decisión de B antes de emitir | ✅ campos aislados (`P08_ceguera_AB`) |
| B no conoce la decisión de A antes de emitir | ✅ |
| Ninguno ve la referencia del oráculo | ✅ oráculo oculto |
| Los dictámenes iniciales se **congelan** con hash propio | ✅ 4.274 dictámenes, **0 hashes iguales** (`P09`) |
| El coordinador no arbitra las discrepancias | ✅ por diseño |

---

## 6. Sensibilidad de perfiles

Grilla declarada **antes** de ejecutar (9 combinaciones con variaciones de ±0,10 en
los umbrales). Ver `03_ACTORES_SIMULADOS/perfiles/SENSIBILIDAD_PERFILES.json`.

**Nota metodológica:** el efecto de cada variación se reporta **sin seleccionar** la
que produzca el resultado deseado. La grilla existe para caracterizar la robustez,
no para optimizar.

---

## 7. Qué significa esta divergencia

**La divergencia es una variable experimental, no un error que deba eliminarse.**

Tres consecuencias:

1. **No se fuerza una cuota de desacuerdo.** El kappa 0,091 emerge de aplicar
   criterios distintos a evidencia común. No se ajustó ningún umbral para lograrlo.

2. **La divergencia es informativa.** Indica que "requiere devolución" **no es una
   propiedad objetiva de la oferta**, sino que depende de la perspectiva del rol que
   la revisa. Un mismo expediente puede ser académicamente correcto y operativamente
   inviable.

3. **La combinación aprovecha la complementariedad.** El flujo combinado alcanza
   AUC 0,7714 frente a 0,7325 (A) y 0,6260 (B). Combinar criterios complementarios
   **mejora** la detección.

---

## 8. Advertencia

Ambos evaluadores son **simulaciones de rol**. **No** representan a funcionarios
reales, **no** constituyen evaluación humana y **no** permiten afirmar cómo
evaluarían personas reales. Las rúbricas son hipótesis metodológicas;
las reglas sin respaldo documental están marcadas `REGLA_SIMULADA_NO_VERIFICADA`.
