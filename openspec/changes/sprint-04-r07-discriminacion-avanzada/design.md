# Design — sprint-04-r07-discriminacion-avanzada

**Sprint:** `SPRINT_04_R07_DISCRIMINACION_AVANZADA`
**Estado:** `R07_DISENO_PROPUESTO_PENDIENTE_APROBACION`
**Idioma:** español de Colombia (es-CO)

---

## 1. Contexto técnico

| Aspecto | Valor real verificado |
|---|---|
| Repositorio | `D:\Proyectos\TesisGradosAutonomiaAgentesInteligenciaArtificial_V9` |
| Rama actual | `feature/sprint-03-r06-simulacion-evolucion` |
| Commit base | `34c2256` |
| Pruebas del repositorio | **1.011 pasan, 0 fallan** |
| Universo 2026-1S | 4.274 unidades · 31.946 filas |
| Universo 2026-1E | 2.123 unidades · 7.027 filas |
| Fuentes | `10_RefeConten/data 25-26/data 26/Oferta academica por {2026-1S,2026-1E}.xlsx` |
| Hashes | `47d76e67…6e1b0` y `3902be76…01b43` |

### Estructura reutilizable verificada

| Componente | Ruta real |
|---|---|
| Lector de oferta | `PLATAFORMA_VALIDACION_EXPERIMENTAL_TESIS/app/services/oferta_reader.py` |
| Contratos de perfil | `.../app/services/oferta_contratos.py` |
| Adaptador R06 | `.../app/services/r06_adaptador_oferta.py` |
| Motor estadístico | `.../engines/statistics/{calibration,metrics,contracts,uncertainty}.py` |
| CORP | `.../engines/corp/corp.py` |
| Núcleo de simulación | `.../engines/simulation/{contratos,roles,adjudicacion,simulador,jueces,particiones}.py` |
| Motor de skills | `.../engines/skills_evolution/` |
| Ejecutor R06 | `.../app/services/r06_ejecutor.py` |

**Los identificadores, rutas y nombres de módulos anteriores fueron verificados en
disco. No se inventó ninguno.**

---

## 2. Decisiones de arquitectura

### D1. La referencia se construye antes que los jueces

**Contexto.** En R06 los jueces se ejecutaron antes de conocer la referencia, y eso
es correcto. Pero la referencia resultó ser un sorteo, de modo que el orden no
importaba.

**Decisión.** En R07 la rúbrica se **congela y se publica con hash** antes de
ejecutar cualquier juez. Se verifica su independencia contra todos los flujos
**antes** de producir una sola métrica comparativa.

**Alternativa rechazada:** construir la referencia después y verificarla luego. Se
rechaza porque permitiría ajustes implícitos que invalidarían la independencia.

### D2. Dos escenarios con etiquetas distintas, nunca agregados

**Decisión.** Los resultados de A (institucional derivado) y B (sintético
controlado) viven en carpetas separadas con etiquetas distintas
(`SIMULACION_SOBRE_DATOS_INSTITUCIONALES_DERIVADOS` y
`SIMULACION_SINTETICA_CONTROLADA`). Ninguna tabla los mezcla.

**Fundamento medido.** En el escenario A, `creditos` sola alcanza AUC 0,9229
contra la rúbrica. Un AUC alto allí mediría reconstruir una regla de umbral, no
predecir un resultado institucional.

### D3. El núcleo de R07 no conoce el dominio

**Decisión.** El oráculo, el benchmark y el discriminador viven en
`engines/r07/` sin importar `app.*` ni `domain.*`. El adaptador de oferta vive en
`app/services/`.

**Verificación.** Prueba automatizada de que `engines/r07/` no importa el dominio,
siguiendo el patrón ya existente en `tests/discernment/test_independencia_dominio.py`.

### D4. La rúbrica se corrige y su relación con el uso se mide

**Contexto.** La rúbrica candidata produjo una relación **inversa** con el uso
observado: prevalencia 0,533 en unidades con ocupación sobre la mediana, frente a
0,963 en las de ocupación baja (AUC 0,2181, r = −0,049).

**Decisión.** La rúbrica v2 incorpora el uso operativo con peso elevado (1,5) y una
dimensión de coherencia capacidad/inscritos. Se mide y se publica la relación
resultante.

**Alternativa rechazada:** mantener la rúbrica v1 sin corregir. Se rechaza porque un
criterio que aprueba menos lo que más se usa no puede presentarse como criterio de
calidad sin declararlo.

### D5. Selección de modelo en desarrollo, con ciego único

**Contexto.** R06 consumió TEST en la promoción de R06A.

**Decisión.** Validación cruzada anidada 5×3 sobre datos de desarrollo. El ciego se
reserva y se evalúa **una sola vez**, con el modelo congelado.

**Alternativa rechazada:** mantener 60/20/20. Se rechaza porque con N=100 deja 20
unidades en TEST, con ~6 negativos: los intervalos serían inutilizables.

### D6. Se retira la comparación de flujos

**Fundamento.** `AUC(decisión de autoridad contra la referencia) = 1,0000`. H-SIM
pondera la autoridad (AUC 0,8699) y H+A la sustituye. La comparación mide
identidad, no información.

**Decisión.** Se sustituye por comparación entre **iteraciones del discriminador**,
que es lo que el objetivo requiere.

### D7. La calibración deja de ser el centro

**Contexto.** R06 mejoró el ECE de 0,1872 a 0,0102 mientras el AUC se quedaba en
0,53. La calibración era correcta sobre una señal sin información.

**Decisión.** El orden de R07 es: señal → discriminación → calibración. La
calibración se ejecuta y se reporta, pero **no** se presenta como logro si la
discriminación no supera las referencias.

### D8. Sin modelos complejos por sofisticación

**Decisión.** Se comparan cuatro estrategias, todas simples y apropiadas para
N=100: mejor juez individual, regresión logística regularizada, combinación
ponderada ajustada y modelo de una o dos características.

**Fundamento.** Con 100 unidades y ~30 negativos, un modelo complejo sobreajustaría.
Se prefiere el modelo más simple que supere las referencias.

---

## 3. Arquitectura de módulos

```
engines/r07/                        NÚCLEO (sin dominio)
  __init__.py
  oraculo.py          ORACULO_REFERENCIA_R07: rúbrica, versión, hash
  rubrica.py          Definición declarativa de dimensiones y pesos
  jueces_r07.py       Cinco jueces alineados con la rúbrica
  discriminador.py    Cuatro estrategias + selección en desarrollo
  benchmark.py        Generador sintético con regla independiente
  evaluacion.py       Métricas, referencias obligatorias, separación
  protocolo.py        CV anidada, ciego único, verificación de reserva

app/services/                       PERFIL (con dominio)
  r07_adaptador.py    Unidades reales → características derivadas
  r07_dataset.py      Dataset derivado con linaje, versión y hash
  r07_ejecutor.py     Las diez etapas
  r07_exportacion.py  Excel de trazabilidad

scripts/
  ejecutar_r07.py     Orquestador por escenario e iteración
```

---

## 4. Flujo de datos

```
FUENTE REAL (solo lectura, hash verificado)
    │
    ▼
LectorOferta ──► unidades (Periodo, Id. Asignatura, Grupo)
    │
    ▼
r07_adaptador ──► características derivadas
    │              Filtro de varianza ──► se descartan las constantes
    ▼
Muestreo estratificado ──► N = 100
    │
    ▼
Protocolo de evaluación ──► CV anidada (5×3) + ciego reservado
    │
    ├──────────────► ESCENARIO A ──► rúbrica sobre evidencia real
    │
    └──────────────► ESCENARIO B ──► regla generadora independiente
                          │
                          ▼
              ORACULO_REFERENCIA_R07  (hash congelado ANTES de los jueces)
                          │
                          ▼
              Prueba de independencia (A1–A4) ──► si falla, DETENER
                          │
                          ▼
              Cinco jueces ──► varianza, correlación, aporte individual
                          │
                          ▼
              Cuatro estrategias ──► selección SOLO en desarrollo
                          │
                          ▼
              Calibración PAV + CORP + Bootstrap
                          │
                          ▼
              Congelar ──► evaluar UNA vez el ciego
```

---

## 5. El oráculo

### Firma (sin predicciones)

```python
def construir_referencia_r07(
    evidencias: Sequence[EvidenciaR07],
    *,
    version_rubrica: str,
) -> ReferenciaR07
```

**No acepta** probabilidades, predicciones, ni decisiones de autoridad. La firma se
verifica por prueba, siguiendo el patrón de `verificar_no_circularidad` de R06.

### Rúbrica v2 (corregida)

| Dimensión | Peso | Evidencia | Corrección |
|---|---:|---|---|
| Estructura académica | 1,0 | `creditos > 0` | — |
| Actividad docente | 1,0 | `n_docentes > 0` | — |
| Capacidad declarada | 0,5 | `capacidad > 0` | Peso reducido |
| Sin contradicción | 1,0 | `sobrecupo = falso` | — |
| **Uso operativo** | **1,5** | `ocupacion` en banda | **Peso elevado; corrige la relación inversa** |
| Completitud (solo campos con varianza) | 0,5 | Campos no constantes | Excluye los constantes |
| **Coherencia capacidad/inscritos** | **0,5** | `inscritos ≤ capacidad` | **Nueva** |

### Salida

`ReferenciaR07` conserva: valor binario, categoría original, incertidumbre, reglas
aplicadas, evidencias usadas, versión de la rúbrica y hash.

---

## 6. Los cinco jueces rediseñados

| Juez | Dimensión que mide | Esperado |
|---|---|---|
| J1 Estructura académica | Créditos y carga | Correlación alta con la rúbrica |
| J2 Cobertura docente | Docentes sobre actividades | Distinto de J4 |
| J3 Coherencia interna | Capacidad, inscritos, contradicciones | Distinto de J1 y J2 |
| J4 Completitud efectiva | Solo campos con varianza | **Sin correlacionar 0,89 con J2** |
| J5 Uso operativo | Ocupación observada | El de mayor correlación esperada |

**Verificación obligatoria por juez:** varianza (`distintos > 1`), correlación con
la referencia, correlación con los demás jueces (se declara si supera 0,85),
aporte individual y saturación.

---

## 7. El discriminador

| Estrategia | Descripción | Por qué |
|---|---|---|
| E1 | Mejor juez individual | Referencia mínima |
| E2 | Regresión logística regularizada (L2) | Maneja correlación entre jueces |
| E3 | Combinación ponderada con pesos ajustados en desarrollo | Comparable con R06 |
| E4 | Modelo simple (1–2 características) | Con N=100, suele ganar |

**Selección:** la estrategia con mejor AUC medio en validación cruzada de
desarrollo. Empates se resuelven por **menor complejidad**, declarado antes.

---

## 8. El benchmark sintético

| Parámetro | Valor declarado |
|---|---|
| N | 100 (comparable con el escenario A) |
| Características | 8, con señal controlada |
| Regla generadora | Función logística de 4 características con pesos fijos |
| Ruido | Configurable: 0,05 / 0,15 / 0,30 |
| Prevalencia objetivo | 50 % (equilibrada, para medir discriminación sin confundirla con prevalencia) |
| Semilla | Fija y publicada |

**Verificación de no fuga (obligatoria):** permutar las etiquetas 100 veces y
comprobar que el AUC medio cae a 0,5 ± 0,05. Si no cae, hay fuga y se detiene.

**La regla generadora se publica antes de ejecutar los jueces.**

---

## 9. Alternativas consideradas y rechazadas

| Alternativa | Motivo de rechazo |
|---|---|
| Ajustar pesos de los jueces de R06 | La combinación aprendida resultó **peor que el azar** (0,4625) |
| Aumentar la muestra a 240 | La instrucción fija N=100; y el problema no era el tamaño |
| Mantener la referencia de autoridad y añadir jueces | La circularidad persiste: AUC(autoridad) = 1,0000 |
| Usar un modelo complejo (gradient boosting) | Con ~30 negativos sobreajustaría; se prefiere lo simple |
| Presentar el AUC institucional como resultado | Es tautológico: `creditos` sola da 0,9229 |
| Mantener la comparación de flujos | Mide identidad con la autoridad, no información |
| Optimizar directamente el AUC en TEST | Consumiría la reserva, como en R06 |

---

## 10. Riesgos técnicos y su mitigación

| Riesgo | Mitigación |
|---|---|
| La rúbrica sigue siendo separable por una bandera | Se mide el AUC de cada característica aislada y se publica |
| N=100 con 30 negativos da intervalos anchos | CV anidada; se declara como piloto |
| Los jueces siguen correlacionados | Se mide y se declara; se retiran los redundantes |
| El benchmark es demasiado fácil | Tres niveles de ruido; se publica el AUC en cada uno |
| La permutación no cae a 0,5 | Se detiene: fuga confirmada |
| Las iteraciones sobreajustan el desarrollo | Tres máximo; condición de rechazo por iteración |

---

## 11. Trazabilidad

| Decisión | Evidencia que la respalda |
|---|---|
| D1, D6 | `scripts/auditoria_r07_diagnostico_r06.py` |
| D2, D4 | `scripts/verificacion_honestidad_r07.py` |
| D3 | Patrón existente en `tests/discernment/test_independencia_dominio.py` |
| D5 | `03_RESULTADOS/PASO_10_MEJORA_R06A.json` |
| D7 | `03_RESULTADOS/RESULTADOS_PAV_R06.json` |
| D8 | `scripts/auditoria_r07_diagnostico_r06.py` (combinación aprendida) |
| Varianza de características | `scripts/estudio_viabilidad_r07.py` |
