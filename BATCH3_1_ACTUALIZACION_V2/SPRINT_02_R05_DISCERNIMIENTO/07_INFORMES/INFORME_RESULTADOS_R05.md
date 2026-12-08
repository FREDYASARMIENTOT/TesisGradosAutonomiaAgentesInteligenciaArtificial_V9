# INFORME DE RESULTADOS — R05

**Proyecto:** `TesisGradosAutonomiaAgentesInteligenciaArtificial_V9`
**Ronda:** R05 — `R05_OFERTA_ACADEMICA` y `R05_ALGORITMO_GENERAL`
**Sprint:** `SPRINT_02_R05_DISCERNIMIENTO_CONFIGURABLE`
**Fecha UTC:** 2026-12-08
**Idioma:** español de Colombia (es-CO)

> **Regla de lectura.** Cada cifra declara su fuente. Se distingue **evidencia real** (medida sobre
> los datos), **resultado calculado** (derivado por el algoritmo) e **inferencia declarada**. Lo que
> no existe se declara `NO_DISPONIBLE`; no se estima.

---

## 1. Objeto del experimento

Construir y ejecutar un algoritmo de discernimiento de contenido institucional en **dos versiones
separadas**: un núcleo reutilizable independiente del dominio y un perfil especializado en oferta
académica.

**Pregunta de investigación:** ¿puede el discernimiento institucional expresarse como un núcleo
algorítmico configurable, explicable y trazable, sin depender del caso de estudio?

---

## 2. Version B — R05_ALGORITMO_GENERAL

### 2.1 Composición

Once módulos en `engines/discernment/`, más dos en `engines/trajectory/`:

| Módulo | Función |
|---|---|
| `contratos.py` | Modelo genérico de contenido, evidencia, perfil y salida |
| `evidencias.py` | Extracción con procedencia; ausencia vs. negativa |
| `contraste.py` | Contraste de evidencias y detección de contradicciones |
| `razonamiento.py` | Argumentos a favor y en contra; suficiencia ordinal |
| `trayectoria.py` | Las 23 fases con omisión justificada |
| `decision.py` | Decisión, rúbricas versionadas, naturalezas de conclusión |
| `perfil.py` | Contrato de perfil con validación de obligatorios |
| `reglas.py` | Motor de reglas y detección de contradicciones |
| `puertas.py` | Las cuatro puertas heredadas de R04 |
| `mejora_recursiva.py` | Los ocho ciclos de `RECURSIVE_DISCERNMENT_IMPROVEMENT` |

### 2.2 Resultado de la independencia del dominio

| Comprobación | Resultado |
|---|---|
| Identificadores del dominio en el núcleo | **Ninguno** (verificado por AST) |
| Acceso por ordinal a campos del contenido | **Ninguno** |
| Importación de otra capa (`app`, `domain`) | **Ninguna**, ni transitiva |
| Permutación de campos en `PerfilDominio` real | **Resultado idéntico** |
| Archivos analizados | **11** |
| Veredicto | **`PASA`** |

**Alcance declarado:** se demuestra **generalidad estructural y funcional**. **No** se demuestra
generalización empírica entre dominios, porque no existe un segundo dominio institucional real
autorizado.

---

## 3. Version A — R05_OFERTA_ACADEMICA

### 3.1 Fuentes

| Archivo | SHA-256 | Filas | Unidades |
|---|---|---:|---:|
| `Oferta academica por 2026-1S.xlsx` | `47d76e67…6e1b0` | **31.944** | **4.274** |
| `Oferta academica por 2026-1E.xlsx` | `3902be76…01b43` | **7.025** | **2.123** |

Ambos hashes son **idénticos al inicio y al final** de todo el procesamiento.

### 3.2 Ejecución del discernimiento

| Métrica | 2026-1S | 2026-1E | Total |
|---|---:|---:|---:|
| Unidades procesadas | 4.274 | 2.123 | **6.397** |
| Eventos capturados | 59.836 | 29.722 | **89.558** |
| Fases ejecutadas por unidad | 14 | 14 | — |
| Fases omitidas declaradas | 9 | 9 | — |
| Duración de la ejecución | ~60 s | ~8 s | — |

**Fuente de los eventos:** `r05_ejecutor.py`, captura por fase y unidad con los 28 campos del
contrato.

### 3.3 Estados del discernimiento

| Estado | 2026-1S | 2026-1E |
|---|---:|---:|
| `DISCERNIDO` | 241 | 1.992 |
| `INDETERMINADO` | 4.030 | 128 |
| `EVIDENCIA_INSUFICIENTE` | 0 | 3 |
| `CONTRADICCION_ABIERTA` | 3 | 0 |
| **Total** | **4.274** | **2.123** |

**El estado no es binario.** Un `INDETERMINADO` significa que el nivel académico no quedó sostenido
por la evidencia, **no** que la unidad incumpla algo.

### 3.4 Nivel académico derivado

| Nivel | Unidades 2026-1S | Unidades 2026-1E |
|---|---:|---:|
| `PREGRADO` | 241 | **0** |
| `POSGRADO` | **0** | 1.992 |
| `INDETERMINADO` | **4.030 (94,3 %)** | 123 (5,8 %) |
| `NIVEL_MIXTO` | 3 | 8 |
| **Total** | **4.274** | **2.123** |

**Conjuntos que la fuente no provee:**

| Conjunto | Estado | Motivo |
|---|---|---|
| Posgrado 2026-1S | **`NO_DISPONIBLE`** | 0 unidades con marca de posgrado |
| Pregrado 2026-1E | **`NO_DISPONIBLE`** | 0 unidades con marca de pregrado |

**No se generó ningún archivo que aparente contenerlos.**

### 3.5 Evidencias y contradicciones

| Medición | 2026-1S | 2026-1E | Fuente de contraste |
|---|---:|---:|---|
| Evidencias **ausentes** | 2.090 | 1.438 | Medición propia |
| Evidencias **negativas** | 3 | 0 | Medición propia |
| Contradicciones detectadas | **3** | **0** | Informe oficial CRM: **5** y **0** |
| Unidades sin ningún docente | 1.721 (40,3 %) | 1.292 (60,9 %) | Medición propia |

**La distinción ausencia/negativa es el resultado central del algoritmo:** 40,3 % y 60,9 % de las
unidades no declaran docente, y eso produce evidencia **ausente**, nunca incumplimiento.

### 3.6 Reglas aplicadas

| Regla | Alcance | 2026-1S | 2026-1E |
|---|---|---:|---:|
| `R05-OF-001` ausencia de docente no es incumplimiento | `GENERAL` | 2.245 | 1.329 |
| `R05-OF-002` créditos cero exige revisión | `GENERAL` | 1.207 | 19 |
| `R05-OF-003` inscritos sobre capacidad | `GENERAL` | **3** | **0** |
| `R05-OF-010` ausencia de inscritos en posgrado | `POSGRADO` | **0** | 1.992 |
| `R05-OF-011` multiplicidad docente en pregrado | `PREGRADO` | 241 | **0** |

**Verificación del alcance:** las reglas específicas **no cruzan de nivel**. `R05-OF-010` no se aplica
a ninguna unidad de 2026-1S y `R05-OF-011` no se aplica a ninguna de 2026-1E.

---

## 4. Defectos reales encontrados y corregidos

Aparecieron **al ejecutar**, no al revisar. Cada uno quedó fijado con prueba de regresión.

| # | Defecto | Síntoma medido | Corrección | Verificación |
|---|---|---|---|---|
| 1 | Comparar **suma** de inscritos contra **máximo** de capacidad | **2.436** contradicciones espurias en 2026-1S (informe oficial: 5) | Comparación **fila a fila** | Bajó a **3** y **0** |
| 2 | Alcance comodín `comun` en vez de `GENERAL` | **Ninguna** regla se aplicaba | Alcance corregido | 5 reglas con conteo medible |
| 3 | Contador de evidencias negativas sin condición | Siempre **0**: código muerto | Mide negativa real | 3 en 2026-1S |
| 4 | Evento de conclusión sin fase declarada | Contrato de captura incompleto | Fase `conclusion` | 19 pruebas del ejecutor |
| 5 | Distribución contaba **unidades** y no **filas** | Suma 2.123 frente a 7.025 registros | Conteo por fila | Suma coincide exactamente |
| 6 | `verificar_esquema` no verificaba tablas | Tabla ausente devolvía `PASA` | Verifica tablas y disparadores | 9 pruebas con control positivo |
| 7 | **Datos personales** en el Excel con afirmación falsa en el código | 21.304 filas con nombre y documento | Afirmación retirada; puerta de no publicación | Medición sobre el archivo completo |
| 8 | Prueba de conservación sobre 200 de 7.029 filas | Cobertura del 2,85 % | Huella de todas las filas | Control positivo en la fila 5.000 |

---

## 5. Exportación

| Verificación | 2026-1S | 2026-1E |
|---|---|---|
| Registros exportados | **31.944** | **7.025** |
| Filas sin unidad resuelta | **0** | **0** |
| Pendientes | **0** | **0** |
| Columnas | 28 → **29** | 28 → **29** |
| Última columna | `ETAPA_TRAYECTORIA` | `ETAPA_TRAYECTORIA` |
| Columnas adicionales | **0** | **0** |
| Fuente modificada | **No** | **No** |
| Formato conservado | **Sí** | **Sí** |
| Valores alterados (todas las filas) | **0** de 4,3 M de celdas | **0** |

### Distribución por etapa

| Etapa | 2026-1S | 2026-1E |
|---|---:|---:|
| `12_ESTIMACION_PROBABILIDAD` | 289 | 6.581 |
| `22_INDETERMINADO` | 31.655 | 428 |
| `23_EVIDENCIA_INSUFICIENTE` | 0 | 16 |
| **Total** | **31.944** ✅ | **7.025** ✅ |

### Datos personales en el entregable

| Concepto | Valor medido |
|---|---:|
| Filas con nombre y documento de docente | **21.304** de 38.969 (54,7 %) |
| Celdas en las dos columnas personales | **42.608** |
| Artefactos derivados con datos personales | **0** |
| Estado de publicación | **No publicado** (verificado con Git) |

---

## 6. Comparación con R01–R04

| Ronda | Periodo | Unidad | AUC TEST | Hallazgo principal |
|---|---|---|---|---|
| R01 | 2026-1S | 600 | 1,0000 ⚠ | **Artefacto del diseño**: banco decidible por construcción |
| R02 | 2026-1E | 1.065 | 0,8205 | `test_ciego ⊂ test`: no es validación externa |
| R03 | 2026-1S | 1.544 | 0,6616 | **Única integridad perfecta** (90/90) |
| R04 | 2026-1S | 4.274 | 0,5914 | Tres generaciones de cifras de integridad |
| R04-RT01 | 2026-1S | 4.274 | 0,9289 | **17 hallazgos, 4 críticos**, incluido un AUC 0,5 por colapso del PAV |
| **R05** | Ambos | **6.397** | **NO_EJECUTADO** | Núcleo independiente verificado; sin referencia calibrable |

**R05 no publica AUC porque no tiene referencia.** Las rondas anteriores construyeron su referencia
de forma sintética; R05 usa la oferta real, que no contiene una verdad de referencia. Presentar un
AUC contra una etiqueta que el propio algoritmo produjo sería circular.

**Cifra de evaluadores humanos reales en las seis rondas: 0.**

---

## 7. Reproducibilidad

```powershell
cd PLATAFORMA_VALIDACION_EXPERIMENTAL_TESIS
python -m pytest -q                                    # 909 pasan, 0 fallan
python scripts\verificar_independencia_dominio.py      # PASA
python scripts\verificar_dependencias.py               # PASA

# Ejecución del caso de estudio y exportación: ver GUIA_EJECUCION_LOCAL_R05.md
```

---

## 8. Limitaciones que condicionan la lectura

1. **El nivel académico es derivado**, no un campo de la fuente.
2. **El 94,3 % de 2026-1S queda indeterminado**: la evidencia no sostiene su nivel.
3. **Dos de los cuatro conjuntos del diseño son `NO_DISPONIBLE`**.
4. **La probabilidad es una señal de suficiencia**, no una probabilidad calibrada.
5. **PAV, CORP y bootstrap no se ejecutaron** por falta de referencia.
6. **Sin evaluación humana ni institucional.**
7. **La generalidad es estructural**, no empírica entre dominios.
8. **Los Excel contienen datos personales** y no se publican; se declara y se verifica.

---

**Fin del informe de resultados.**
