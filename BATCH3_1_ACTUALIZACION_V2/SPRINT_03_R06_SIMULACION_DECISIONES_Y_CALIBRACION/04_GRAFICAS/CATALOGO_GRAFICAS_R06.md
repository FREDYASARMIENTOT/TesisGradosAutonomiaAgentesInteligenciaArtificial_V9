# Catálogo de gráficas — SPRINT_03 R06

**Experimento:** R06 · Simulación de decisiones y calibración (PAV / CORP)  
**Periodo:** 2026-1S  
**Tamaño de muestra:** 240 unidades analíticas  
**Partición de evaluación:** TEST  
**Semilla:** 20260101  
**Unidad de medida:** UNIDAD_ANALITICA (Periodo, Id. Asignatura, Grupo)  
**Fecha de ejecución del generador:** 2026-12-10T19:59:01-05:00  
**Idioma:** español de Colombia (es-CO) · **Política:** DSH-ES-GLOBAL-001  
**Script generador:** `04_GRAFICAS/generar_graficas_r06.py`  

> Todas las figuras se construyen exclusivamente desde los JSON reales de `03_RESULTADOS/`. Un valor `null` del JSON se trata como **no calculable** (NaN) y su marca se omite: nunca se dibuja como cero. Los resultados negativos de PAV se muestran con su signo.

## 0. Procedencia de la ejecución graficada

Estas figuras corresponden a la **EJECUCIÓN CORREGIDA** de R06. Se verificó la presencia de las claves que sólo existen en esa corrida: `seleccion_n_min_bloque`, `acotacion_laplace`.

Correcciones metodológicas que motivaron la nueva ejecución:

1. **Jueces con evidencia continua.** Los cinco jueces usaban evidencia casi constante (tres de ellos con sólo 2 valores distintos). Se rediseñaron para usar ocupación de la unidad, densidad de actividades, créditos relativos a la mediana del periodo, completitud de campos y cobertura docente.
2. **PAV regularizado.** El calibrador emitía niveles de probabilidad 0 y 1 (lo que degradaba el Log Loss) y ajustaba bloques con n muy bajo. Se añadió regularización por tamaño mínimo de bloque —elegida con TRAIN+VALIDATION, nunca con TEST— y acotación de Laplace (k+1)/(n+2) para no emitir certeza absoluta.

Cifras del **ALGORITMO_COMBINADO** en la partición de evaluación:

| Métrica | Antes de PAV | Después de PAV | Cambio |
|---|---:|---:|---:|
| Puntaje de Brier | 0.1498 | 0.1129 | -0.0369 (mejora) |
| Error de calibración ECE | 0.1872 | 0.0102 | -0.1770 (mejora) |
| Pérdida logarítmica (Log Loss) | 0.4813 | 0.3852 | -0.0961 (mejora) |

Las gráficas **15** y **16** documentan específicamente estas dos correcciones: la selección del tamaño mínimo de bloque y la comparación entre PAV puro y PAV regularizado.

## 1. Insumos utilizados

| Archivo JSON | Estado |
|---|---|
| `RESULTADOS_SIMULACION_HUMANA_R06.json` | **presente** |
| `RESULTADOS_JUECES_R06.json` | **presente** |
| `RESULTADOS_PAV_R06.json` | **presente** |
| `RESULTADOS_CORP_R06.json` | **presente** |
| `RESULTADOS_BOOTSTRAP_R06.json` | **presente** |
| `COMPARACION_FLUJOS_R06.json` | **presente** |
| `RESULTADOS_UNIDADES_R06.json` | **presente** |

## 2. Gráficas producidas

| # | Archivo PNG | Tamaño (bytes) | Fuente JSON | Figura |
|---|---|---:|---|---|
| 1 | `grafica_01_distribucion_decisiones_por_rol.png` | 151,844 | `RESULTADOS_SIMULACION_HUMANA_R06.json` | Distribución de decisiones simuladas por rol |
| 2 | `grafica_02_acuerdos_desacuerdos_roles.png` | 222,083 | `RESULTADOS_SIMULACION_HUMANA_R06.json` | Acuerdos y desacuerdos entre roles |
| 3 | `grafica_03_distribucion_probabilidades_jueces.png` | 308,350 | `RESULTADOS_PAV_R06.json` | Distribución de probabilidades de los jueces |
| 4 | `grafica_04_matriz_confusion_por_juez.png` | 184,486 | `RESULTADOS_UNIDADES_R06.json` | Matriz de confusión por juez |
| 5 | `grafica_05_calibracion_antes_pav.png` | 327,375 | `RESULTADOS_PAV_R06.json` | Curva de calibración ANTES de calibración PAV |
| 6 | `grafica_06_calibracion_despues_pav.png` | 266,846 | `RESULTADOS_PAV_R06.json` | Curva de calibración DESPUÉS de calibración PAV |
| 7 | `grafica_07_bloques_pav.png` | 297,436 | `RESULTADOS_PAV_R06.json` | Escalera de bloques isotónicos PAV |
| 8 | `grafica_08_diagrama_corp.png` | 283,902 | `RESULTADOS_PAV_R06.json` | Diagrama CORP (confiabilidad y descomposición de Brier) |
| 9 | `grafica_09_brier_antes_despues.png` | 212,162 | `RESULTADOS_PAV_R06.json` | Puntaje de Brier antes/después por juez |
| 10 | `grafica_10_ece_antes_despues.png` | 215,227 | `RESULTADOS_PAV_R06.json` | Error de calibración ECE antes/después por juez |
| 11 | `grafica_11_bootstrap_brier.png` | 435,430 | `RESULTADOS_BOOTSTRAP_R06.json` | Distribución bootstrap del Brier con IC95% |
| 12 | `grafica_12_intervalos_confianza.png` | 238,451 | `RESULTADOS_BOOTSTRAP_R06.json` | Intervalos de confianza de las métricas |
| 13 | `grafica_13_comparacion_flujos.png` | 196,629 | `COMPARACION_FLUJOS_R06.json` | Comparación de flujos H-SIM, A-IA y H+A |
| 14 | `grafica_14_etapas_institucionalizacion.png` | 177,673 | `RESULTADOS_SIMULACION_HUMANA_R06.json` | Distribución de etapas de institucionalización simulada |
| 15 | `grafica_15_seleccion_n_min_bloque.png` | 339,344 | `RESULTADOS_PAV_R06.json` | Selección del tamaño mínimo de bloque (regularización de PAV) |
| 16 | `grafica_16_pav_puro_vs_regularizado.png` | 267,726 | `RESULTADOS_PAV_R06.json` | PAV puro frente a PAV regularizado |

**Total:** 16 figuras · 4,124,964 bytes.

- `grafica_01_distribucion_decisiones_por_rol.png`: Las decisiones son SIMULADAS: no son decisiones de funcionarios reales. Una categoría que un rol no emite no se dibuja (no es un cero observado); un valor null se omite por no ser calculable.
- `grafica_02_acuerdos_desacuerdos_roles.png`: Comparaciones por par = 240 unidades analíticas.
- `grafica_03_distribucion_probabilidades_jueces.png`: Series: ALGORITMO_COMBINADO (n=46), J1_IDENTIFICACION_CONTENIDO (n=46), J2_PROCEDENCIA (n=46), J3_RELACIONES (n=46), J4_CONDICIONES_INSTITUCIONALES (n=46), J5_USO_REAL_Y_AUTORIDAD (n=46)
- `grafica_04_matriz_confusion_por_juez.png`: Jueces con conteos completos: 6 de 6. Umbral = 0.50.
- `grafica_05_calibracion_antes_pav.png`: Jueces dibujados: ALGORITMO_COMBINADO, J1_IDENTIFICACION_CONTENIDO, J2_PROCEDENCIA, J3_RELACIONES, J4_CONDICIONES_INSTITUCIONALES, J5_USO_REAL_Y_AUTORIDAD
- `grafica_06_calibracion_despues_pav.png`: Jueces dibujados: ALGORITMO_COMBINADO, J1_IDENTIFICACION_CONTENIDO, J2_PROCEDENCIA, J3_RELACIONES, J4_CONDICIONES_INSTITUCIONALES, J5_USO_REAL_Y_AUTORIDAD
- `grafica_07_bloques_pav.png`: 24 bloques, 7 con n < 5.
- `grafica_08_diagrama_corp.png`: Jueces en la confiabilidad: 6; en la descomposición: 6.
- `grafica_09_brier_antes_despues.png`: 0 de 6 jueces empeoran.
- `grafica_10_ece_antes_despues.png`: 0 de 6 jueces empeoran.
- `grafica_11_bootstrap_brier.png`: 1000 réplicas por distribución · distribución de réplicas NO publicada para: ALGORITMO_COMBINADO, J1_IDENTIFICACION_CONTENIDO, J2_PROCEDENCIA, J3_RELACIONES, J4_CONDICIONES_INSTITUCIONALES, J5_USO_REAL_Y_AUTORIDAD (se dibuja solo el IC95% y el valor puntual)
- `grafica_12_intervalos_confianza.png`: 48 intervalos en 4 métricas.
- `grafica_13_comparacion_flujos.png`: Flujos: A-IA, H+A, H-SIM · unidades comunes: 46.
- `grafica_14_etapas_institucionalizacion.png`: 5 etapas · 240 unidades.
- `grafica_15_seleccion_n_min_bloque.png`: 6 jueces con candidatos; elegidos: ALGORITMO_COMBINADO=0, J1_IDENTIFICACION_CONTENIDO=0, J2_PROCEDENCIA=0, J3_RELACIONES=0, J4_CONDICIONES_INSTITUCIONALES=0, J5_USO_REAL_Y_AUTORIDAD=0
- `grafica_16_pav_puro_vs_regularizado.png`: 6 jueces comparados; 5 métricas empeoran con el regularizado y se muestran.

## 3. Gráficas pendientes y su causa

Ninguna. Las 16 gráficas obligatorias quedaron producidas.

## 4. Datos faltantes y trazabilidad de la fuente

La fuente **preferente** de las series por unidad es `RESULTADOS_UNIDADES_R06.json` (registros con `probabilidades_jueces`, `probabilidad_calibrada`, `Y_ref_simulada` y `particion`). Cuando un campo no existe en la fuente preferente pero la figura sí se produjo, se indica que se construyó desde otra fuente real equivalente.

## 5. Reglas de lectura de las figuras

1. **No calculable ≠ cero.** Cuando el JSON publica `null`, la marca se omite del dibujo y se declara en el pie de la figura.
2. **Los resultados negativos se muestran.** En las figuras 09 y 10, un cambio positivo (después − antes) significa que PAV **empeoró** la métrica; se rotula como `empeora` y se informa cuántos jueces se deterioraron.
3. **Calibración no es discriminación.** Un ECE bajo no demuestra capacidad de discernimiento; AUC y Brier se interpretan por separado.
4. **La referencia es simulada.** `Y_ref_simulada` proviene de decisiones simuladas, no de funcionarios reales.
5. **El bootstrap no es validación externa.** Mide variabilidad bajo remuestreo de las unidades analíticas observadas.

