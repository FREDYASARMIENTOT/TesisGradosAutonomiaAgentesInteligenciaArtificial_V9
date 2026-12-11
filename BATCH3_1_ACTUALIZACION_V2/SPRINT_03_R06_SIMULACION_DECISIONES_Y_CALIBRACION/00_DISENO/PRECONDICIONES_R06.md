# PRECONDICIONES R06

**Sprint:** `SPRINT_03_R06_SIMULACION_DECISIONES_Y_CALIBRACION`
**Fecha de verificación:** 2026-12-10
**Idioma:** español de Colombia (es-CO)

Cada precondición se declara con su **estado verificado**, el **comando o
evidencia** que la comprueba y la **consecuencia si falla**.

---

## 1. Precondiciones de repositorio

| # | Precondición | Estado | Evidencia | Consecuencia si falla |
|---|---|---|---|---|
| P1.1 | El repositorio V9 existe en la ruta obligatoria | **CUMPLE** | `Test-Path` sobre `D:\Proyectos\..._V9` | No puede ejecutarse el sprint |
| P1.2 | El árbol de trabajo está limpio al iniciar | **CUMPLE** | `git status --short` sin entradas | Riesgo de mezclar cambios ajenos |
| P1.3 | La rama de trabajo es `feature/sprint-02-r05-discernimiento-configurable` | **CUMPLE** | Commit de partida `f6b0d2d` | — |
| P1.4 | No se crea V10 ni se traslada el proyecto | **CUMPLE** | Solo se escribe dentro de V9 | Violación de alcance |
| P1.5 | R01–R05 permanecen intactas | **CUMPLE** | `git status` no reporta cambios en rutas históricas | Se destruiría la trazabilidad |
| P1.6 | No se ejecutan `git commit` ni `git push` | **CUMPLE** | 0 commits creados | Requiere autorización expresa |

---

## 2. Precondiciones de fuentes de datos

| # | Precondición | Estado | Evidencia | Consecuencia si falla |
|---|---|---|---|---|
| P2.1 | La fuente de 2026-1S existe físicamente | **CUMPLE** | `Test-Path` sobre `10_RefeConten\data 25-26\data 26\Oferta academica por 2026-1S.xlsx` | Sin caso de estudio no hay R06 |
| P2.2 | La fuente de 2026-1E existe físicamente | **CUMPLE** | `Oferta academica por 2026-1E.xlsx` | Se ejecutaría solo pregrado |
| P2.3 | Hash SHA-256 registrado **antes** de leer | **CUMPLE** | 2026-1S: `47d76e67…6e1b0` · 2026-1E: `3902be76…01b43` | No podría demostrarse que la fuente no cambió |
| P2.4 | Fuentes accedidas **solo en lectura** | **CUMPLE** | `LectorOferta` usa `openpyxl` con `read_only=True` | Se alteraría el dato primario |
| P2.5 | Hash re-verificado **después** de ejecutar | **CUMPLE** | `no_modificado = True` en ambos periodos | "No se modificó" sería una afirmación sin prueba |
| P2.6 | Los nombres de columna reales están identificados | **CUMPLE** | 28 columnas mapeadas en `oferta_contratos.COL` | Se inventarían campos |
| P2.7 | No existe columna de nivel académico fiable | **CONFIRMADO** | El nivel se deriva de `Nombre Area`; 95 % queda `INDETERMINADO` | Debe declararse como limitación |

### Discrepancias detectadas y resueltas

| Cifra | R05 | R06 mide | Resolución |
|---|---:|---:|---|
| Filas 2026-1S | 31.944 | 31.946 leídas | Diferencia de 2 filas (pie de impresión y desfase de conteo). Cifra primaria: **4.274 unidades**, que ambas rondas confirman |
| Contradicciones de sobrecupo | 3 | **5 filas** | Resuelto con la **fuente primaria** y el informe oficial del CRM, que también reporta **5** |

**No se corrigió R05.** Se documenta la diferencia y se usa la cifra medida.

---

## 3. Precondiciones de reutilización

| # | Precondición | Estado | Evidencia |
|---|---|---|---|
| P3.1 | Existe un motor estadístico reutilizable probado | **CUMPLE** | `engines/statistics/{calibration,metrics,contracts,uncertainty}.py` |
| P3.2 | Existe un lector de oferta probado | **CUMPLE** | `app/services/oferta_reader.py` |
| P3.3 | Existe un servicio CORP | **CUMPLE** | `engines/corp/corp.py` |
| P3.4 | Existe un motor de reglas | **CUMPLE** | `engines/discernment/reglas.py` |
| P3.5 | La línea base de pruebas pasa | **CUMPLE** | **909 pasan, 0 fallan** (2706,91 s) |
| P3.6 | No se duplica lógica existente | **CUMPLE** | R06 reutiliza PAV, métricas y bootstrap del núcleo |

---

## 4. Precondiciones estadísticas

| # | Precondición | Estado | Evidencia / Comentario |
|---|---|---|---|
| P4.1 | Existe una referencia contra la que evaluar | **CONSTRUIDA EN R06** | Era la carencia de R05 |
| P4.2 | La referencia es independiente de las predicciones | **CUMPLE** | `construir_referencia` no acepta predicciones; prueba de no circularidad |
| P4.3 | Ambas clases presentes en TRAIN | **CUMPLE** | 126 positivos de 147 (85,7 %) |
| P4.4 | Ambas clases presentes en TEST | **CUMPLE** | 39 positivos de 46 — el AUC es aplicable |
| P4.5 | La muestra permite estimación estable | **NO CUMPLE — PILOTO** | 240 unidades con TEST de 46. **Se declara como limitación**, no se amplía la muestra |
| P4.6 | La señal de los jueces tiene varianza | **CORREGIDO** | El diseño inicial daba 2 valores distintos; el corregido da entre 22 y 72 |
| P4.7 | El calibrador no degenera | **CUMPLE** | Estado `CALIBRABLE`, monotonía verificada |
| P4.8 | El calibrador no emite 0 ni 1 | **CORREGIDO** | Acotación de Laplace (defecto medido: Log Loss 0,468 → 3,177) |

---

## 5. Precondiciones de privacidad

| # | Precondición | Estado | Evidencia |
|---|---|---|---|
| P5.1 | No se incorporan datos personales a artefactos | **CUMPLE** | El docente se **cuenta**, no se identifica |
| P5.2 | No se accede a la bóveda de seudonimización | **CUMPLE** | No se abrió ninguna ruta de bóveda |
| P5.3 | El ejemplo de unidad está anonimizado | **CUMPLE** | Se identifica por clave académica `id_asignatura::grupo` |
| P5.4 | Los Excel de salida no exponen personas | **CUMPLE** | Columnas verificadas; sin nombres ni documentos |

---

## 6. Precondiciones que NO se cumplen (declaradas)

Estas precondiciones **no se cumplen** y por eso R06 declara estados de pendiente
en lugar de validación:

| # | Precondición | Estado | Consecuencia |
|---|---|---|---|
| N1 | Existen evaluadores humanos autorizados | **NO DISPONIBLE** | `VALIDACION_HUMANA_REAL_PENDIENTE` |
| N2 | Existe autoridad institucional que valide | **NO DISPONIBLE** | `VALIDACION_INSTITUCIONAL_PENDIENTE` |
| N3 | Existe evidencia académica posterior (notas) | **NO DISPONIBLE** | No puede usarse como evidencia posterior |
| N4 | Existe un segundo dominio real autorizado | **NO DISPONIBLE** | Solo se demuestra generalidad **estructural**, no empírica |
| N5 | El tamaño muestral permite estimación estable | **NO** | Resultados presentados como **piloto** |

---

## 7. Alternativas metodológicas adoptadas

El enunciado del sprint exige que, ante una precondición incumplida, se documente
el problema y se busque una alternativa **que no altere las fuentes ni comprometa
la validez**. Las adoptadas:

| Precondición incumplida | Alternativa adoptada | Por qué no compromete la validez |
|---|---|---|
| No hay evaluadores humanos reales | **Simulación explícita rotulada** de los cuatro roles, con reglas y parámetros publicados | No se afirma que sean personas reales; cada decisión lleva `es_simulacion = true` |
| No hay autoridad institucional | La autoridad competente se **modela** con reglas propias, incluida la capacidad de apartarse | Se declara `VALIDACION_INSTITUCIONAL_PENDIENTE` |
| No hay evidencia posterior de notas | Solo se usa `inscritos` como evidencia posterior, declarada como respuesta observable | No se interpreta como aprobación ni calidad |
| Muestra pequeña | Bootstrap agrupado + declaración de **piloto** + intervalos publicados | Se publica la incertidumbre en lugar de ocultarla |
| Sin segundo dominio | Prueba de separación núcleo/perfil | Se declara generalidad estructural, no empírica |

---

## 8. Riesgos residuales que permanecen abiertos

| # | Riesgo | Control existente | Estado |
|---|---|---|---|
| R1 | Confundir simulación con validación humana | Rotulación en todo artefacto | **Controlado** |
| R2 | Los parámetros de los roles no son tasas históricas | Se etiquetan como `PARAMETRICA` | **Controlado** |
| R3 | Prevalencia del 85,7 % limita las conclusiones | Línea base constante publicada | **Controlado, pero limita** |
| R4 | AUC cercano al azar (0,53) | Se publica; no se declara éxito | **Abierto: el algoritmo calibra pero apenas discrimina** |
| R5 | TEST de 46 unidades | Intervalos bootstrap publicados | **Abierto: piloto, no estimación estable** |
| R6 | El nivel académico es indeterminado en la mayoría | Se declara como limitación | **Abierto** |

---

## 9. Veredicto de precondiciones

| Categoría | Resultado |
|---|---|
| Repositorio | **CUMPLE** (6/6) |
| Fuentes | **CUMPLE** (7/7) |
| Reutilización | **CUMPLE** (6/6) |
| Estadísticas | **6 cumplen · 1 corregido · 2 declaradas no cumplidas** |
| Privacidad | **CUMPLE** (4/4) |
| No disponibles | **5 declaradas explícitamente** |

**Conclusión:** las precondiciones necesarias para **ejecutar** el experimento se
cumplen. Las precondiciones necesarias para **validar institucionalmente** el
algoritmo **no se cumplen** y se declaran. R06 es ejecutable y auditable; no es
una validación.
