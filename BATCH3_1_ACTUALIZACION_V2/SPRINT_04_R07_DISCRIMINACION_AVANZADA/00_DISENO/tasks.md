# Tasks — sprint-04-r07-discriminacion-avanzada

> **ESTADO: NO IMPLEMENTADO.** Estas tareas se ejecutan **solo** tras recibir la
> instrucción explícita `AUTORIZO EJECUTAR R07`.
>
> **Orden.** El grupo 0 es habilitante y bloqueante. Los grupos 1–2 deben cerrarse
> antes de producir una sola métrica. Los grupos 3–5 pueden avanzar en paralelo una
> vez cerrado el grupo 2. El grupo 6 cierra con auditoría.
>
> **Regla de evidencia.** Una tarea solo se marca cumplida cuando existe el
> artefacto que la demuestra. Una prueba que termina sin ejecutar su aserción no
> cuenta como superada.
>
> **Línea base de no regresión:** 1.011 pruebas pasan, 0 fallan. Al cerrar cada
> grupo debe seguir pasando la batería completa, incrementada.

---

## 0. Preparación y línea base

- [ ] 0.1 Verificar el estado inicial con `git status` y registrar que el árbol está limpio; evidencia: salida sin entradas
- [ ] 0.2 Ejecutar `python -m pytest tests -q` y confirmar 1.011 pasan; evidencia: salida del comando
- [ ] 0.3 Verificar el hash SHA-256 de las dos fuentes de oferta; evidencia: `47d76e67…6e1b0` y `3902be76…01b43`
- [ ] 0.4 Crear la estructura de R07 sin tocar `SPRINT_04_EVOLUCION_METODOLOGICA`; evidencia: `Test-Path` de las 11 subcarpetas
- [ ] 0.5 Ejecutar los cuatro scripts de auditoría heredados y confirmar que reproducen el diagnóstico; evidencia: `auditoria_r07_{diagnostico_r06,senal_origen,aleatoriedad,consistencia}.py`
- [ ] 0.6 Ejecutar el estudio de viabilidad y la verificación de honestidad; evidencia: AUC de rúbrica 0,9638 y relación inversa con el uso medida
- [ ] 0.7 Registrar el commit base y la rama; evidencia: `git rev-parse HEAD`

## 1. Núcleo: oráculo y rúbrica

- [ ] 1.1 Implementar `engines/r07/rubrica.py` con la rúbrica v2 declarativa y versionada; evidencia: prueba que la carga y expone sus dimensiones
- [ ] 1.2 Implementar `engines/r07/oraculo.py` con firma **sin parámetros de predicción**; evidencia: prueba que inspecciona la firma
- [ ] 1.3 Congelar la rúbrica con hash **antes** de ejecutar cualquier juez; evidencia: hash publicado y prueba de que no cambia entre iteraciones
- [ ] 1.4 Verificar la independencia contra **todos** los flujos; evidencia: contraejemplo que fuerza los cinco jueces, H-SIM, H+A y la autoridad y comprueba que `Y_ref_R07` no cambia
- [ ] 1.5 Medir y publicar la tasa de discrepancia y la correlación con la decisión de autoridad; evidencia: discrepancia > 0 y correlación < 1,0
- [ ] 1.6 Medir la relación de la rúbrica con el uso observado; evidencia: AUC(rúbrica | ocupación) y prevalencias por banda, publicadas
- [ ] 1.7 Prueba de que `engines/r07/` no importa `app.*` ni `domain.*`; evidencia: `python scripts/verificar_dependencias.py`

## 2. Datos, benchmark y protocolo

- [ ] 2.1 Implementar `app/services/r07_adaptador.py` con filtro de varianza; evidencia: prueba que descarta las cuatro características constantes
- [ ] 2.2 Implementar `app/services/r07_dataset.py` con linaje, versión, hash y transformaciones; evidencia: manifiesto generado y verificable
- [ ] 2.3 Construir el dataset derivado del escenario A con N=100; evidencia: unidades únicas, distribución por estrato y por periodo
- [ ] 2.4 Implementar `engines/r07/benchmark.py` con regla generadora independiente y ruido configurable; evidencia: regla publicada y reproducibilidad por semilla
- [ ] 2.5 Prueba de no fuga por permutación (≥ 100 repeticiones) → AUC ≈ 0,5; evidencia: distribución de AUC permutado
- [ ] 2.6 Implementar `engines/r07/protocolo.py` con CV anidada 5×3 y ciego reservado; evidencia: prueba de que el ciego no participa en ninguna decisión
- [ ] 2.7 Estudio de estimabilidad con N=100; evidencia: intervalos bootstrap esperados para AUC, PR-AUC, PAV y CORP

## 3. Jueces y discriminador

- [ ] 3.1 Implementar `engines/r07/jueces_r07.py` con cinco jueces alineados con la rúbrica; evidencia: cada juez declara su dimensión
- [ ] 3.2 Medir varianza, correlación con la referencia y correlación entre jueces; evidencia: matriz publicada; se declara si algún par supera 0,85
- [ ] 3.3 Implementar `engines/r07/discriminador.py` con las cuatro estrategias; evidencia: las cuatro entrenan y producen probabilidades
- [ ] 3.4 Selección **solo** con datos de desarrollo; evidencia: registro de que el ciego no se consultó
- [ ] 3.5 Resolver empates por menor complejidad; evidencia: criterio declarado antes de ejecutar
- [ ] 3.6 Verificar que una regresión logística sobre los jueces de R06 sigue dando AUC < 0,5; evidencia: reproducción del hallazgo

## 4. Las diez etapas

- [ ] 4.1 Paso 1 — unidad analítica; evidencia: `PASO_01_*.json`
- [ ] 4.2 Paso 2 — evidencias con los seis tipos; evidencia: `PASO_02_*.json`
- [ ] 4.3 Paso 3 — trayectorias institucionales con reglas dependientes de la evidencia; evidencia: prueba de que la decisión **no** cambia al cambiar la semilla para la misma evidencia
- [ ] 4.4 Paso 4 — referencia independiente; evidencia: `PASO_04_*.json` con las pruebas A1–A4
- [ ] 4.5 Paso 5 — cinco jueces; evidencia: `PASO_05_*.json`
- [ ] 4.6 Paso 6 — particiones y protocolo; evidencia: `PASO_06_*.json` sin fuga
- [ ] 4.7 Paso 7 — discriminador; evidencia: `PASO_07_*.json`
- [ ] 4.8 Paso 8 — calibración y evaluación con las seis referencias; evidencia: `PASO_08_*.json`
- [ ] 4.9 Paso 9 — incertidumbre y bootstrap con distribuciones publicadas; evidencia: `PASO_09_*.json`
- [ ] 4.10 Paso 10 — iteración y evaluación **única** del ciego; evidencia: `PASO_10_*.json`

## 5. Iteraciones 0 a 3

- [ ] 5.1 Iteración 0 — línea base; evidencia: métricas, correlaciones y errores
- [ ] 5.2 Declarar hipótesis y condición de rechazo de la iteración 1 **antes** de ejecutarla
- [ ] 5.3 Iteración 1 — mejora estructural; evidencia: comparación con la 0 y decisión explícita
- [ ] 5.4 Iteración 2 — mejora metodológica; evidencia: idem
- [ ] 5.5 Iteración 3 — refinamiento **solo si** las anteriores mejoran de forma reproducible; evidencia: criterio aplicado
- [ ] 5.6 Verificar que la referencia **no cambió** entre iteraciones; evidencia: hash idéntico
- [ ] 5.7 Conservar todas las versiones, incluidas las rechazadas; evidencia: carpetas en disco

## 6. Evaluación, gráficas y auditoría

- [ ] 6.1 Calcular todas las métricas de discriminación con sus seis referencias; evidencia: tabla comparativa
- [ ] 6.2 Calcular calibración antes y después de PAV, con descomposición CORP por modelo; evidencia: `paso_a_paso` para todos
- [ ] 6.3 Bootstrap agrupado con distribuciones publicadas e IC 95 %; evidencia: serie de réplicas
- [ ] 6.4 Gráficas: curvas ROC y PR, calibración, bloques PAV, bootstrap, comparación de iteraciones; evidencia: PNG con código generador
- [ ] 6.5 Verificar que el criterio de activación de la regularización se publica y actúa o se declara inoperante; evidencia: `n_fusiones` y su justificación
- [ ] 6.6 Auditoría adversarial por iteración, sobre **hash congelado**, por agente distinto; evidencia: informe con los 17 ataques
- [ ] 6.7 Verificar que R01–R06, `openspec/specs/` y el change de skills permanecen intactos; evidencia: `git diff` vacío
- [ ] 6.8 Excel de trazabilidad con probabilidades por juez, ponderación y etapa; evidencia: libro con hojas por escenario
- [ ] 6.9 Informes: ejecutivo, científico, limitaciones, matriz de aceptación y cierre; evidencia: los cinco documentos
- [ ] 6.10 Presentación PowerPoint con notas del expositor; evidencia: PPTX y verificación estructural
- [ ] 6.11 Informe de evolución de skills con las lecciones de R07; evidencia: lecciones incorporadas al catálogo

## 7. Cierre

- [ ] 7.1 Ejecutar `python -m pytest tests -q` y confirmar 0 fallos; evidencia: salida del comando
- [ ] 7.2 Confirmar que las fuentes conservan su hash; evidencia: `no_modificado = True`
- [ ] 7.3 Confirmar que no se ejecutó `git push`; evidencia: historial local
- [ ] 7.4 Declarar el estado final entre los previstos en `CRITERIOS_ACEPTACION_R07.md` §K
- [ ] 7.5 Declarar explícitamente que R07 **no** es validación humana ni institucional

---

## Condiciones para detener

- [ ] D1 Si falla cualquiera de A1–A4 (referencia circular) → detener y corregir el diseño
- [ ] D2 Si la permutación no cae a AUC ≈ 0,5 → fuga confirmada, detener
- [ ] D3 Si el ciego se consumió antes de la evaluación final → invalidar y reportar
- [ ] D4 Si la fuente cambió de hash → detener
- [ ] D5 Si la referencia cambió entre iteraciones → detener
- [ ] D6 Si hay menos de 30 unidades con ambas clases → no hay evaluación posible
- [ ] D7 Si una refutación crítica queda sin resolver → la iteración no se promueve
