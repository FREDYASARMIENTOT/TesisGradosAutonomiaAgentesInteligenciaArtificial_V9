# INFORME CIENTÍFICO DE SIMULACIÓN — R07

**Proyecto:** `TesisGradosAutonomiaAgentesInteligenciaArtificial_V9`
**Sprint:** `SPRINT_04_R07_DISCRIMINACION_AVANZADA` · **Ronda:** R07
**Núcleo:** `R07-CORE-1.0.0` · **Semilla global:** `20260707`
**Fecha de ejecución:** 2026-12-10 / 11 (America/Bogota)
**Idioma:** español de Colombia (es-CO)

> **Naturaleza de este documento.** R07 es una **simulación experimental**. Nada de lo
> que aquí se reporta constituye validación humana ni institucional real. Se declaran
> explícitamente las declaraciones prohibidas que **no** se emitieron.

---

## 1. Problema abordado

R06 ejecutó correctamente un procedimiento cuyo **diseño** impedía obtener
discriminación. La auditoría sobre sus artefactos originales midió la causa:

| Medición sobre R06 | Valor |
|---|---|
| Correlación de cada juez con `Y_ref_simulada` | −0,058 a +0,083 |
| AUC de la combinación ajustada en desarrollo, medida en TEST | **0,4625 / 0,3650** |
| Unidades cuya decisión cambia al cambiar solo la semilla | **30/30 en los 4 roles** |
| AUC de la decisión de autoridad contra la referencia | **1,0000 exacto** |

**La referencia de R06 era un sorteo.** Cada rol aplicaba `rng.choice` sobre tablas de
probabilidad constantes. El AUC ≈ 0,53 no era un fallo de modelado: era la consecuencia
matemática de evaluar predictores contra una etiqueta aleatoria sin base en la evidencia.

**R07 se propuso corregir la referencia antes que el modelo.**

---

## 2. Corrección científica central: separación de constructos

El diseño previo de R07 proponía «corregir» la rúbrica **elevando el peso del uso
operativo a 1,5**. La instrucción del investigador **prohíbe** esa corrección, y R07 la
acata: elevar el peso de la ocupación haría coincidir la rúbrica con la popularidad, que
es precisamente el defecto que la investigación debe detectar.

R07 separa tres constructos y lo verifica por prueba:

| Constructo | Qué mide | Peso en el juicio |
|---|---|---:|
| **C1** Cumplimiento normativo | Créditos, docencia, capacidad | **2,5** |
| **C2** Coherencia del contenido | Contradicciones, integridad, completitud | **2,5** |
| **C3** Uso operativo posterior | Ocupación, inscripción | **0,0** |

**C3 = 0,0 es una decisión declarada y auditable, no un olvido.** El uso operativo no es
sinónimo de calidad: una asignatura con alta ocupación no es más coherente, y una de baja
ocupación no es defectuosa. Se analiza como problema independiente, con su propia
etiqueta y temporalidad.

---

## 3. Arquitectura implementada

```
E_i = φ(C_i, P_i, T_i, R_i)   evidencias (contenido, procedencia, temporalidad, reglas)
D_i = g(E_i, R_v)             discernimiento institucional
X_i = ψ(E_i, D_i)             características derivadas
S_i = f_θ(X_i)                probabilidad del discriminador
A_i = π(D_i, S_i, U_i, H_i)   recomendación gobernada por incertidumbre y HITL
```

| Capa | Módulo | Función |
|---|---|---|
| Evidencia | `engines/r07/contratos.py` | 6 estados epistémicos, 4 temporalidades |
| Discernimiento | `engines/r07/oraculo.py`, `rubrica.py` | Rúbrica de 7 dimensiones |
| Jueces | `engines/r07/jueces_r07.py` | 5 jueces alineados a la rúbrica |
| Discriminación | `engines/r07/discriminador.py` | 4 estrategias, selección en desarrollo |
| Evaluación | `engines/r07/evaluacion.py` | Discriminación y calibración separadas |
| Protocolo | `engines/r07/protocolo.py` | CV anidada, ciego de un solo uso |
| Benchmark | `engines/r07/benchmark.py` | Escenario B sintético |
| Gobernanza | `engines/r07/gobernanza.py` | Recomendación, abstención, HITL |

El núcleo **no importa** `app.*` ni `domain.*`: verificado con
`scripts/verificar_independencia_dominio.py` → **PASA** (11 archivos analizados).

---

## 4. Escenario A — datos institucionales derivados

**Etiqueta obligatoria:** `SIMULACION_SOBRE_DATOS_INSTITUCIONALES_DERIVADOS`

### 4.1 Integridad de la fuente

| Fuente | SHA-256 antes | Después | Modificada |
|---|---|---|---|
| Oferta 2026-1S | `47d76e67…6e1b0` | `47d76e67…6e1b0` | **No** |
| Oferta 2026-1E | `3902be76…01b43` | `3902be76…01b43` | **No** |

### 4.2 Resultados por periodo

| Aspecto | 2026-1S | 2026-1E |
|---|---|---|
| Universo | 4.274 | 2.123 |
| Muestra (estratificada) | 100 | 100 |
| Evidencias | 900 (206 AUSENTE / 600 POSITIVA / 94 POSTERIOR) | 900 (205 / 600 / 95) |
| Referencia positivos/negativos | **58 / 42** | **38 / 62** |
| Indeterminados | 0 | 0 |
| Coincidencia con autoridad | **0,42** | **0,62** |
| Determinismo de trayectoria | `PASA` | `PASA` |
| Desacuerdos entre roles | 442 | 590 |
| Estrategia seleccionada | E1 mejor juez | E1 mejor juez |
| CV anidada | 0,971 | 0,960 |
| AUC en TEST (una sola vez) | 1,000 | 1,000 |
| Tasa de escalamiento | 0,09 | 0,14 |

### 4.3 Jueces: señal medida

| Juez | r con referencia 2026-1S | r con referencia 2026-1E |
|---|---:|---:|
| J1 Estructura académica | **+0,493** | **−0,543** |
| J2 Cobertura docente | **+0,723** | **+0,522** |
| J3 Coherencia interna | **+0,305** | **−0,692** |
| J4 Completitud efectiva | −0,000 | −0,000 |
| J5 Integridad referencias | −0,000 | −0,000 |

**Hallazgo de inestabilidad.** La correlación de J1 y J3 **se invierte de signo** entre
periodos. La señal de los jueces no es estable, lo que limita cualquier afirmación de
generalidad. Se reporta; **no se selecciona el periodo favorable.**

**Redundancia declarada.** J4 y J5 correlacionan **1,00** entre sí y tienen
`valores_distintos = 1`: son constantes y **no aportan información**. Se declaran, no se
ocultan.

### 4.4 El resultado central, y por qué no es un logro

El AUC del escenario A es **1,000**. **Ese número no demuestra nada sobre la
Universidad.** Se midió la causa sobre el **universo completo (4.274 unidades)**:

| Comprobación | Resultado |
|---|---|
| Acuerdo de la regla `docentes>0` con la referencia | **0,9794** |
| Positivos por referencia / por la regla simple | 2.465 (57,7 %) / 2.553 (59,7 %) |
| Desacuerdos | 88, **todos** del tipo (referencia=0, regla=1) |
| AUC de `docentes>0` contra la referencia | 0,9674 (corte de 400 unidades) |

**La referencia es 97,94 % reproducible por una sola bandera.** El juez seleccionado
(J2) mide exactamente `docentes`. El AUC alto mide la capacidad de **reconstruir una
regla determinista construida sobre las mismas evidencias que el modelo recibe**.

> **Nota de precisión.** Mediciones sobre cortes parciales (400 unidades) dieron 0,9925.
> Se publica la cifra del universo completo: un corte por identificador ordenado **no es
> una muestra aleatoria**, porque agrupa por código de asignatura y plan.

> **Declaración vinculante.** Ninguna cifra de AUC del escenario A se presenta como
> validación del algoritmo, y no se agrega con el escenario B.

---

## 5. Escenario B — benchmark sintético controlado

**Etiqueta obligatoria:** `SIMULACION_SINTETICA_CONTROLADA`

Regla generadora publicada **antes** de ejecutar: `y = 1[Σ w_k z_k + ε > 0]`, con pesos
declarados `(1,20, 0,95, 0,80, 0,65, 0,50, 0,40, 0,30, 0,25)` y ruido logístico de
escala configurable. La etiqueta **no** depende de ninguna predicción.

| Ruido | AUC (CV 5 pliegues) | Prevalencia | Objetivo ≥ 0,90 |
|---|---:|---:|---|
| 0,05 | **0,9986** | 0,4925 | Sí |
| 0,15 | **0,9860** | 0,4975 | Sí |
| 0,30 | **0,9659** | 0,5025 | Sí |

*Cifras corregidas tras la reconciliación científica: el informe citaba 0,998 / 0,990 /
0,971, que eran valores redondeados de una corrida anterior. Las cifras del JSON de
ejecución son **peores** y aun así se adoptan.*

**Ruido monótono** y **prevalencia equilibrada**, como exige el diseño.

### Prueba de no fuga por permutación

100 permutaciones de la etiqueta → AUC medio **0,496857**, desviación del azar **0,003143**
≤ tolerancia 0,05 → **`PASA`**. Sin fuga.

*El informe citaba 0,480 y 0,020, de una corrida con 30 permutaciones. La cifra vigente es
la de 100 permutaciones.*

> **Nota metodológica.** La primera versión de esta prueba medía el AUC **en muestra** y
> arrojaba `FUGA_CONFIRMADA` (AUC 0,562) sin que existiera fuga: con 8 características y
> n=600 una regresión logística ajusta parte del ruido. Se corrigió a medición **fuera
> de muestra**. El falso positivo habría detenido el experimento sin motivo.

---

## 6. Verificaciones de independencia

| Verificación | Resultado |
|---|---|
| Firma del oráculo sin parámetros de predicción | `PASA` |
| Rechazo de argumentos prohibidos (11 nombres) | `TypeError` en todos |
| Prueba contrafactual | `PASA` |
| **Guarda estructural de temporalidad** (100 unidades) | `PASA`, 0 fallos |
| Detección del defecto al reintroducirlo | `NO_CUMPLE_FUGA_TEMPORAL` |
| Hash de rúbrica idéntico entre periodos | `509e869e…9130` |
| Sin fuga entre particiones | `PASA` |
| Segunda evaluación del ciego | **imposible por construcción** |
| Autoridad institucional otorgada | **ninguna** |

---

## 7. Defectos detectados y corregidos

| # | Severidad | Defecto | Corrección | Estado |
|---|---|---|---|---|
| D-01 | CRÍTICO | Referencia degenerada: 100 pos / 0 neg; rúbrica aprobaba 4.272/4.274 | Umbral 0,60→0,75 + dimensiones esenciales | Resuelto |
| D-02 | CRÍTICO | **A-01**: la rúbrica consumía `inscritos` (POSTERIOR) | `inscritos` eliminada; filtro por `tipo` | Resuelto |
| D-03 | ALTO | **A-02**: `design.md` declaraba peso 1,5 para el uso | Documentación corregida | Resuelto |
| D-04 | MEDIO | **A-03**: acta del ciego no ejercida | Se publica con huella | Resuelto |
| D-05 | MEDIO | `completitud_efectiva` devolvía 0,0 sin campos | Devuelve `None` | Resuelto |
| D-06 | MEDIO | Permutación medida en muestra → falso positivo | Medición fuera de muestra | Resuelto |

### Detalle del defecto D-01

La puntuación se calculaba como `Σ(peso·valor) / peso_evaluable`. Una dimensión no
evaluable salía del **denominador**, de modo que:

- `creditos=0` y `docentes=0` (dos incumplimientos) → **0,6000**, superaba el umbral 0,60.
- Sin créditos ni docentes declarados (**menos** evidencia) → **0,8889**, puntuaba **más**.

La ausencia se premiaba sobre el incumplimiento documentado. Corrección por **regla**, no
por dato. Efecto: 2.465 coherentes (57,7 %) · 1.806 no coherentes por dimensión esencial
(42,3 %) · 3 no coherentes.

---

## 8. Pruebas

| Suite | Resultado |
|---|---|
| `tests/r07` (nuevas) | **75 pasan**, 0 fallan |
| Suites rápidas completas | **842 pasan**, 0 fallos de código |
| Fallos de entorno | 4 + 67 errores `PermissionError` de escritura en el directorio temporal del sandbox |

Los fallos de entorno se reprodujeron **de forma idéntica antes y después** de los
cambios, y están causados por una restricción de escritura del sandbox, no por el código.
Se declaran en lugar de ocultarse.

---

## 9. Limitaciones

1. **No hay validación humana real.** `EVALUACION_HUMANA_NO_DISPONIBLE`. No existen
   evaluadores humanos independientes, ni matrices de confusión humanas, ni métricas de
   acuerdo entre evaluadores.
2. **No hay validación institucional real.** La referencia es una rúbrica determinista
   construida para el experimento.
3. **El AUC institucional es tautológico.** No puede presentarse como validación.
4. **Los jueces no son estables entre periodos.** J1 y J3 invierten el signo de su
   correlación.
5. **Dos de cinco jueces no aportan información** (J4, J5 constantes).
6. **El bootstrap es por filas.** El motor lo ejecutó sin el parámetro `grupos`. Se
   **recalculó** el bootstrap agrupado por `id_asignatura` (73 grupos en 2026-1S; 80 en
   2026-1E): el intervalo cambia muy poco porque en 2026-1S está saturado en 1,0. **Se
   conserva el resultado por filas** y se declara la limitación. La agrupación por
   **docente** es **NO VERIFICABLE**: la fuente solo informa un conteo, nunca la
   identidad. No se fabricó la estructura de agrupación.
   *Nota:* el JSON contiene una contradicción interna —`metodo_remuestreo="filas"` frente
   a `unidad_remuestreo="unidad analitica (no fila)"`. Gana la primera, que es la etiqueta
   que el motor escribe según lo que realmente hizo.
7. **La auditoría es independiente de método, no de modelo.** Comparte modelo subyacente
   con el constructor; no sustituye revisión humana por pares.
8. **El umbral de apertura es un supuesto.** El corpus humano documenta cuatro valores
   incompatibles (10 / 85 % / 40 % / 16-25) sin jerarquía. No se promedian ni se elige uno
   como vigente.
9. **Las entrevistas no son evaluación humana.** Son reconstrucción cualitativa del
   proceso. No hay autorización de comité de ética para convertirlas en datos
   experimentales.
10. **N = 100 con ancho IC95 del AUC ≈ 0,23.** La estimación es imprecisa aunque
    calculable.

---

## 10. Conclusiones respaldadas

1. **La causa raíz de R06 está identificada y medida**: la referencia era un sorteo. No
   era un problema de pesos ni de modelo.
2. **Corregir la referencia restituye la posibilidad de discriminar**: las correlaciones
   juez–referencia pasan de ≈ 0 a 0,31–0,72.
3. **La trayectoria institucional es determinista dada la evidencia**: R06 cambiaba
   30/30 con la semilla; R07 es reproducible.
4. **La separación de constructos es verificable**: C3 tiene peso 0,0 y el filtro
   predictivo comprueba constructo **y** temporalidad.
5. **El benchmark sintético funciona**: AUC ≥ 0,97 en los tres niveles de ruido con no
   fuga verificada por 100 permutaciones.
6. **El algoritmo se abstiene y escala**: 9–14 % de unidades requieren revisión humana, y
   ninguna recomendación otorga autoridad institucional.

## 11. Conclusiones que NO pueden afirmarse

- Que el algoritmo haya aprendido calidad institucional independiente.
- Que exista validación humana o institucional real.
- Que los resultados generalicen a otros dominios.
- Que un flujo sea superior a otro.
- Que R07 esté validado.
- Que el AUC = 1,000 institucional sea un logro.

---

## 12. Declaraciones prohibidas no emitidas

`VALIDACION_HUMANA_REAL` · `VALIDACION_INSTITUCIONAL_REAL` ·
`INSTITUCIONALIZADO_VERIFICADO` · `GENERALIZACION_EMPIRICA_ENTRE_DOMINIOS` ·
`SUPERIORIDAD_DE_UN_FLUJO` · `R07_VALIDADO`

**Estado final:** `R07_EJECUTADO_CON_DISCRIMINACION_PARCIAL`
