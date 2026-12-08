# RESULTADOS — R04 REINTENTO 01

**Ronda:** `SPRINT_03_SIMULACION_CORP_2026-1S_R04_REINTENTO_01`
**Fecha UTC:** 2026-12-08 · **Idioma:** es-CO
**Naturaleza:** simulación sintética de roles. **NO** es validación humana ni institucional.

> **Nota de vigencia.** Todas las cifras de este documento se leen de los artefactos
> en el momento de redactarlo. Ver la sección 9 para el procedimiento de recálculo.

---

## 1. Muestra

| Concepto | Valor | Fuente |
|---|---:|---|
| Unidades de oferta (nivel 1) | **4.274** | `INVENTARIO_2026_1S.json` |
| Actividades | 31.944 | idem |
| Asignaturas | 1.433 | idem |
| Docentes reales | 1.193 | idem |
| Ausencias de docente | 15.832 (49,57 %) | idem |
| Expedientes (nivel 2) | **4.274** | `ANALISIS_CICLO_OFERTA_RT01.json` |
| Versiones de oferta | **15.859** | idem |
| Escenarios sintéticos | 15 | `REGLAS_GENERACION_ESCENARIOS.json` |

**Tamaño efectivo:** las particiones se agrupan por unidad. TEST tiene 641 unidades
(641 grupos independientes).

---

## 2. Ciclo de la oferta

| Métrica | Valor |
|---|---:|
| Devoluciones | **6.231** |
| — detectadas por A | ver `ACUERDO_RT01.json` |
| — detectadas por B | ver `ACUERDO_RT01.json` |
| — detectadas por ambos | ver `ACUERDO_RT01.json` |
| Ajustes del coordinador | 6.231 |
| Revalidaciones | 6.231 |
| Enmiendas post-cierre | **341** |
| Escalamientos | **1.136** (26,58 %) |

| Indicador | Valor |
|---|---:|
| **Aprobados a la primera** | **15,72 %** |
| **Corregidos tras devolución** | **84,28 %** |
| **Con novedades residuales** | **26,58 %** |

### 2.1 El escalamiento es MULTICAUSAL (corrección de una afirmación previa)

Una versión anterior de este informe declaró `"es_consecuencia_de_la_fuente": true`
como **causa única**. La reauditoría lo refutó: **era una sobreinterpretación.**

| Causa | Expedientes | % del escalamiento |
|---|---:|---:|
| **Forzados por diseño** (parcial/reincide/E05/E12) | **663** | **58,36 %** |
| Escalan **CON** docente | **447** | **39,35 %** |
| Escalan sin docente (tasa 29,23 % vs 9,56 %) | ver artefacto | — |

**Las tres causas coexisten:**

1. **Diseño:** escenarios cuyo oráculo declara la novedad como no corregible
   (`parcial`, `reincide`) o indeterminada (`E05`, `E12`). El expediente **no puede**
   resolverse.
2. **Fuente:** unidades sin docente —el dato falta— donde Registro y Control detecta
   correctamente un impedimento que el coordinador no puede reparar.
3. **Ciclo:** una fracción que escala **con** docente y no se explica por ausencia de
   datos.

**El artefacto publica la desagregación completa** y la prueba
`P28_escalamiento_desagregado` exige que esos campos existan, de modo que ninguna
causa pueda presentarse de nuevo como la única.

La autoridad competente para resolver los casos forzados por diseño se declara
`NO_VERIFICABLE`: **no se inventa un cargo.**

---

## 3. Divergencia entre evaluadores

| Métrica | Valor |
|---|---:|
| Pares evaluados | 4.274 |
| Acuerdo observado | ver `ACUERDO_RT01.json` |
| **Cohen kappa** | ver `ACUERDO_RT01.json` |
| Discrepancias | ver `ACUERDO_RT01.json` |

### 3.1 La asimetría por dimensión (la prueba de que es criterio)

| Dimensión | Devuelve A | Devuelve B |
|---|---:|---:|
| **operativa** | baja | **alta** |
| **académica** | **alta** | media |

**Interpretación:** la asimetría es **invertida** entre dimensiones, exactamente como
predicen las sensibilidades declaradas (A: académica 0,95 / operativa 0,55 · B:
académica 0,50 / operativa 0,95). Si la divergencia fuera ruido inyectado, la asimetría
sería simétrica.

> Los valores exactos están en `ACUERDO_RT01.json`, campo `divergencia_por_dimension`.

---

## 4. CORP — Evento 1: `Y_REQUIERE_DEVOLUCION_INICIAL`

Prevalencia: **0,7227**.

| Rol | Partición | AUC | IC95 | Brier | LogLoss | ECE (sin cal → cal) |
|---|---|---:|---|---:|---:|---|
| A | TEST | ver artefacto | | | | |
| B | TEST | ver artefacto | | | | |
| **Flujo** | **TEST** | **0,9289** | [0,9183; 0,9564] | | | **0,2848 → 0,0156** |

**La calibración generaliza fuera de muestra:** el ECE de TEST baja de 0,2848 a
0,0156 con una escalera ajustada **solo en TRAIN**, sin reajuste.

**Los valores completos por rol, partición y métrica están en**
`06_ESTADISTICA/corp/CORP_RT01.json`.

### 4.1 El flujo combinado supera a ambos roles

El AUC del flujo combinado en TEST supera al de A y al de B por separado: la
combinación de criterios complementarios **aporta discriminación**.

---

## 5. CORP — Evento 2: `Y_OFERTA_LISTA_PARA_PUBLICACION`

Prevalencia: **0,9092**. AUC TEST: **≈0,516**.

### 5.1 Corrección de una afirmación previa

**La versión inicial de este experimento publicó un AUC de 0,5000 para el Evento 2 y
lo declaró `"es_resultado_negativo_genuino": true`. Esa afirmación era FALSA.**

El AUC de 0,5000 era un **artefacto**: la escalera PAV colapsaba a un solo bloque, la
salida quedaba constante y el AUC caía a 0,5 por **empate total**. La señal cruda daba
0,365 —un valor distinto y más informativo—.

**Corrección aplicada:** `evaluar_calibracion()` detecta el colapso y marca la
calibración como `NO_UTILIZABLE`, y el AUC se reporta sobre la **señal de referencia**
correcta.

### 5.2 El resultado real

| Concepto | Valor |
|---|---:|
| AUC TEST (evento 2, flujo) | **0,5156** |
| **IC95** | **[0,4599; 0,5641]** |
| ¿El IC95 contiene el azar? | **Sí** |
| ECE TEST | 0,5365 → **0,0194** |

**El intervalo de confianza CONTIENE 0,5: no se declara discriminación demostrada.**
El resultado es **indistinguible del azar**.

La calibración **sí** funciona (ECE 0,5365 → 0,0194), pero **calibrar no crea
discriminación**: son propiedades distintas y se reportan por separado.

**Matiz que se reporta sin seleccionar:** el Evaluador B alcanza AUC 0,6426
[0,5723; 0,7064] en TEST para este evento —su IC **no** contiene 0,5—, mientras el
flujo combinado queda en 0,5156. La combinación **no ayuda** aquí porque las señales
apuntan en direcciones opuestas (A obtiene 0,3721, por debajo del azar). No se elige
el rol que produce la cifra más favorable.

**No se optimiza.** Elevar este AUC exigiría usar información del ciclo como
predictor —que el evaluador inicial no posee— o redefinir el evento. Ambas cosas
manipularían el experimento.

### 5.3 Lección registrada

Un AUC de **exactamente 0,5000** en todas las particiones y todos los roles es una
**señal de alarma**, no un hallazgo: debe disparar la comprobación de si la señal tiene
varianza. La prueba `M2` ahora lo detecta automáticamente.

---

## 6. Contraste de hipótesis nula

| Elemento | Valor |
|---|---|
| Estadístico | AUC |
| Señal | **calibrada** (corrige ADV-RT01-10) |
| Réplicas | **200, fijadas antes del análisis** |
| AUC observado | 0,9289 |
| Percentil 95 nulo | 0,5342 |
| **Valor-p empírico** | **0,004975** |
| Criterio | valor-p < 0,05 |
| **Veredicto** | **Rechaza H0** |

**Vector nulo crudo publicado:** las 200 réplicas están en
`06_ESTADISTICA/bootstrap/CONTRASTE_H0_RT01.json`, de modo que un auditor puede
**recalcular el valor-p** sin depender del resumen del constructor.

**Esto corrige ADV-R04-07**, donde el criterio comparaba contra el **máximo** —un
estadístico que crece con el número de réplicas y volvía la prueba in-falsable.

---

## 7. Comparación de los cuatro flujos

| Flujo | AUC | Brier | ECE | F1 |
|---|---:|---:|---:|---:|
| A — Humano simulado | ver artefacto | | | |
| B — Agéntico | ver artefacto | | | |
| C — Híbrido | ver artefacto | | | |
| D — Multiagente | ver artefacto | | | |

> Valores en `06_ESTADISTICA/comparacion_flujos/COMPARACION_FLUJOS_RT01.json`.

**No se declara ganador.** Las diferencias son descriptivas, medidas sobre condiciones
sintéticas comunes. El **flujo A es una simulación de roles**, no evaluación humana.

---

## 8. Verificación

| Control | Resultado |
|---|---|
| Pruebas de aceptación | **31/31 PASA** |
| Mutantes detectados **por aserción** | **6/6** |
| Fuga entre particiones | **0** |
| PII expuesta | **0** |
| Manifiesto de integridad | ver `08_REGISTROS/MANIFIESTOS/` |
| Verificación de solo lectura | no escribe en el árbol |

---

## 9. Cómo recalcular cualquier cifra

```powershell
python scripts\estadistica_rt01.py      # CORP, PAV, contraste
python scripts\acuerdo_rt01.py          # acuerdo, divergencia, ciclo, flujos
python scripts\pruebas_rt01.py          # 31 pruebas + 6 mutantes
python scripts\verificar_rt01.py        # integridad de solo lectura
```

Cada informe declara su archivo fuente. **Ninguna cifra se transcribe a mano**: los
informes se generan leyendo los artefactos (`scripts/informes_rt01.py`), lo que corrige
la causa raíz del hallazgo histórico por el que un documento citaba cifras que no
reproducían.

---

## 10. Advertencia final

**Los actores son simulaciones.** No hay evaluación humana real. No hay validación
institucional. La simulación opera sobre la **estructura real** de la oferta —unidades,
asignaturas, grupos, créditos, capacidades, horarios— pero los **ciclos, devoluciones,
correcciones y enmiendas son sintéticos**.

No se afirma que el proceso ocurra así en la institución, ni que los agentes superen a
los humanos, ni que exista institucionalización verificada.
