# AUDITORÍA ADVERSARIAL INDEPENDIENTE — RONDA R08

**Proyecto:** Tesis de grados — Autonomía de agentes de inteligencia artificial
**Repositorio:** `D:\Proyectos\TesisGradosAutonomiaAgentesInteligenciaArtificial_V9`
**Aplicación:** `PLATAFORMA_VALIDACION_EXPERIMENTAL_TESIS`
**Ronda auditada:** R08 — experimento `R08_SYNTHETIC_OFFERING_WORLD`
**Sprint:** `BATCH3_1_ACTUALIZACION_V2/SPRINT_05_R08_DISCERNIMIENTO_SINTETICO`
**Auditor:** agente `auditor-r08` (agente independiente del constructor)
**Fecha de auditoría:** 2026-12-11 (America/Bogota)
**Idioma:** español de Colombia (es-CO)

---

## 0. Alcance de mi independencia

**Declaro de forma explícita y sin ambigüedad:**

- **Independencia de MÉTODO, no de MODELO.** Soy un agente artificial distinto del
  constructor, con mandato adversarial y sin acceso a su razonamiento interno. Mis
  mediciones se hicieron ejecutando el código del repositorio y recalculando las cifras
  desde los artefactos, no aceptando lo que los informes afirman.
- **NO hubo revisión humana por pares.** Ninguna persona revisó este informe, ni el
  experimento R08, ni sus resultados. El propio JSON canónico de R08 declara esta
  limitación (verificado en `limitaciones[5]`).
- **NO hubo validación institucional real ni validación humana real.** No hubo
  participantes, ni consentimiento informado, ni comité de ética.
- **No soy un auditor externo a la organización.** Comparto infraestructura, modelo base
  y sesgos potenciales con el constructor. Una coincidencia de juicio entre ambos no
  equivale a confirmación independiente.
- **No modifiqué el código ni los artefactos.** Mi papel fue auditar. Los scripts que
  escribí son de auditoría y llevan el prefijo `_audit_`; no forman parte del motor.
- Todos los resultados de R08 son **SINTÉTICOS**. Nada de lo aquí verificado constituye
  evidencia sobre oferta académica real, docentes reales ni calidad institucional real.

### 0.1 Advertencia de proceso: el código cambió durante la auditoría

**El constructor modificó el motor R08 mientras yo lo auditaba.** Verificado por marca de
tiempo:

```
Name               Length LastWriteTime
----               ------ -------------
exportadores.py     22901 11/12/2026 12:05:37 a. m.
pipeline.py         58707 11/12/2026 12:05:15 a. m.
bootstrap_r08.py    13058 11/12/2026 12:04:03 a. m.
pav.py              16398 11/12/2026 12:03:47 a. m.
metricas.py         18409 11/12/2026 12:03:44 a. m.
ensemble.py         26478 11/12/2026 12:03:42 a. m.
```

Consecuencias que el lector debe conocer:

1. Los **artefactos publicados** (`07_EXPORTACIONES/*.json`, `.xlsx`, `06_GRAFICAS/`)
   corresponden a una **revisión anterior** del motor.
2. El **código fuente actual** es una revisión posterior y **no reproduce esos artefactos**.
3. Para poder emitir un veredicto estable, **congelé una copia** del motor en
   `_audit_snapshot_r08/` (SHA-256 truncado a 12 hex por archivo):
   `__init__.py F18ACC21F89B`, `agregador.py D9266FF9EC95`,
   `bootstrap_r08.py 7616A1291C10`, `contratos.py AFD44BF7E87C`, `corp.py D8CE186E4DA9`,
   `ensemble.py FB1AA20FEF7C`, `evidencias.py FB9968380096`,
   `exportadores.py 7F21C6232BBF`, `figuras.py A9BF79790169`, `jueces.py 14D372C9256C`,
   `metricas.py 39379C40E0B7`, `mundo_sintetico.py 0A0FE3EDEB72`,
   `oraculo.py DB0AE642666C`, `particiones.py E1AC8216BB0B`, `pav.py 70A759C18BE0`,
   `pipeline.py 7976764CF37F`, `roles_humanos.py A06A6C4053B3`.
4. **Los hallazgos CRITICO-01 y ALTO-02 se verificaron sobre el snapshot congelado**, de
   modo que no dependen de una revisión móvil.
5. Hallazgo derivado: el Excel publicado tiene **16 hojas**, pero el fuente actual declara
   **17 hojas obligatorias** (`HOJAS_OBLIGATORIAS` incluye ahora
   `CADENA_PROBABILISTICA`). **Los entregables y el código están desincronizados.**

Evidencia reproducible:

```powershell
cd PLATAFORMA_VALIDACION_EXPERIMENTAL_TESIS
Get-ChildItem engines\r08\*.py | Select-Object Name,Length,LastWriteTime | Sort-Object LastWriteTime -Descending
python -c "from engines.r08.exportadores import HOJAS_OBLIGATORIAS as H; print(len(H))"   # 17
python -c "from openpyxl import load_workbook; wb=load_workbook(r'..\BATCH3_1_ACTUALIZACION_V2\SPRINT_05_R08_DISCERNIMIENTO_SINTETICO\07_EXPORTACIONES\TRAZABILIDAD_R08_SINTETICO.xlsx',read_only=True); print(len(wb.sheetnames))"   # 16
```

Salida real: `17` y `16` respectivamente.

---

## 1. Metodología

Ejecuté verificaciones propias; no me apoyé en lo que dicen los informes. Comandos
principales (todos desde `PLATAFORMA_VALIDACION_EXPERIMENTAL_TESIS`):

| # | Verificación | Comando |
|---|---|---|
| 1 | Suite de pruebas | `python -m pytest tests/r08/test_nucleo_r08.py -q` |
| 2 | Corrida propia del pipeline + volcado de datos crudos | `python _audit_r08_dump.py` |
| 3 | Contraste de métricas contra `sklearn` (3000 casos) | `python _audit_metricas_diff.py` |
| 4 | Umbral: origen y meseta | `python _audit_umbral.py` |
| 5 | Fuga entre particiones, periodos y docentes | `python _audit_fuga.py` |
| 6 | Fragilidad del umbral y criterio PAV | `python _audit_fragilidad.py` |
| 7 | Robustez ante perturbación | `python _audit_robustez.py` |
| 8 | Reproducibilidad entre procesos | `python _audit_repro_snapshot.py` con 6 valores de `PYTHONHASHSEED` |
| 9 | Artefactos, figuras y hashes | `python _audit_artefactos.py` |
| 10 | Excel de trazabilidad | `python _audit_excel.py` |
| 11 | Figura F22 | `python _audit_f22.py` |
| 12 | CORP | `python _audit_corp.py` |

Mi corrida propia del pipeline arrojó, con la revisión viva:
AUC-ROC 0,8211 · Balanced Accuracy 0,8097 · MCC 0,6152 sobre 764 unidades evaluables de
TEST. Las cifras difieren de las publicadas (0,8059 / 0,7919 / 0,5794) porque la revisión
cambió (ver §0.1 y CRITICO-01).

---

## 2. Hallazgos

### CRITICO-01 — El resultado NO es reproducible entre procesos: la semilla declarada no gobierna a los jueces ni a los roles

**Severidad: CRITICO.** Bloquea la afirmación de reproducibilidad del experimento.

**Descripción.** `jueces.py` y `roles_humanos.py` derivan la semilla de cada agente a
partir de la función `hash()` de Python sobre una cadena:

```python
# engines/r08/jueces.py, JuezR08.__init__
self._semilla_base = semilla + (abs(hash(definicion.judge_id)) % 100000)

# engines/r08/roles_humanos.py, RolSimuladoR08.__init__
self._semilla_base = semilla + (abs(hash(definicion.rol_id)) % 100000)
```

En CPython 3 el valor de `hash()` para `str` está **aleatorizado por proceso**
(`PYTHONHASHSEED`). Por tanto la semilla efectiva de cada juez cambia en cada ejecución,
y con ella el error simulado, las probabilidades, los pesos del ensemble, el umbral y
todas las métricas — **aunque el argumento `semilla` sea idéntico**.

**Evidencia reproducible.**

```powershell
cd PLATAFORMA_VALIDACION_EXPERIMENTAL_TESIS
foreach ($s in 1,2,3,4,5,6) { $env:PYTHONHASHSEED="$s"; python _audit_repro_snapshot.py }
```

Salida real (extracto; se conserva lo esencial de las seis corridas):

```
PYTHONHASHSEED=1  semilla=20261208  semillas_jueces J1=20264375 J2=20266280 J3=20332588 J4=20313286 J5=20301613
   hash_resultado=c6b8475c096330f35d42ed747356a38a762d31d4ad4c35361f993615c21e0d70
   pesos=[0.20007089, 0.00838144, 0.00014244, 0.37935243, 0.41205280]  umbral=0.32877253
   auc=0.783227  ba=0.776927  mf1=0.771493

PYTHONHASHSEED=2  semilla=20261208  semillas_jueces J1=20360613 J2=20316996 J3=20359773 J4=20326158 J5=20331194
   hash_resultado=70af4e71f7475f90fac5aaaeb1cadbc8cb51e212fac4ee42a1dad4216209e4e1
   pesos=[0.20703043, 0.00720923, 0.00082345, 0.40095763, 0.38397925]  umbral=0.41784658
   auc=0.778541  ba=0.788439  mf1=0.785189

PYTHONHASHSEED=3  semilla=20261208
   hash_resultado=9d5147d27590ff05efe16f7000b2cf05633d2de36e8406443ef077c013956beb
   umbral=0.45266041  auc=0.807588  ba=0.800379  mf1=0.796064

PYTHONHASHSEED=4  semilla=20261208
   hash_resultado=049637ad8335587ded01436c299f24c7b9a227c3988c1e66339e4d2d12f80b66
   umbral=0.40223398  auc=0.821734  ba=0.800379  mf1=0.796064

PYTHONHASHSEED=5  semilla=20261208
   hash_resultado=9f7c1a73f9e7fb0c7c2eae96ab55c7efc08262acff410ced542463f2d9dcf8df
   umbral=0.41924900  auc=0.804123  ba=0.792732  mf1=0.788248

PYTHONHASHSEED=6  semilla=20261208
   hash_resultado=160818d6391aba2e7a5e6f1bffa2480ee411df400a71af7a76bd704616010ebe
   umbral=0.40484634  auc=0.820482  ba=0.804018  mf1=0.798911
```

En las seis corridas `semilla_declarada = 20261208` y `hash_referencia` es idéntico
(`fed4906447825a6dddbe992e49204f69bd5c5589ff26cada7ed33ead749f7201`), pero
`hash_resultado`, los pesos, el umbral y las métricas **difieren en todos los casos**.
El umbral varía entre 0,3288 y 0,4527; la BA entre 0,7769 y 0,8040.

El defecto se confirma también contra los artefactos publicados: reejecutando con la
misma semilla `20261208` obtengo `hash_resultado = 4e2c0232cf51665676b736064293d6d41fbf20ee67b6016a8c06b9b7997cb096`,
mientras el JSON publicado declara `af00e44a5ffb7ddd6ffae44d0aa16ac792018fce6dbba80801cad7793f4a12f8`.

**Qué conclusión invalida.** Invalida la reproducibilidad bit a bit del experimento y la
trazabilidad de las cifras publicadas: los números de `RESULTADOS_EXPERIMENTALES_SINTETICOS_R08.json`
no pueden regenerarse a partir del código y de la semilla declarada. También invalida
parcialmente la prueba `test_jueces_son_reproducibles`, que solo compara dos llamadas
**dentro del mismo proceso** (donde `hash()` es estable) y por eso no detecta el defecto.

**Resolución sugerida.** Sustituir `hash(definicion.judge_id)` por una derivación estable,
por ejemplo `int(hash_estable({"juez": definicion.judge_id, "semilla": semilla})[:12], 16)`,
en `jueces.py` y en `roles_humanos.py`. Añadir una prueba que ejecute el pipeline en un
**subproceso con `PYTHONHASHSEED` distinto** y exija `hash_resultado` idéntico. Regenerar
todos los artefactos publicados después de la corrección.

---

### ALTO-02 — Los servicios (4 roles) no aportan señal discriminante: la mitad de la arquitectura es inerte

**Severidad: ALTO.**

**Descripción.** La arquitectura se presenta como cinco jueces **más** cuatro roles
humanos simulados. Medido contra la referencia, los roles simulados producen una señal
sin capacidad discriminante, y dos de los cinco jueces tampoco discriminan.

**Evidencia reproducible.**

```powershell
cd PLATAFORMA_VALIDACION_EXPERIMENTAL_TESIS
python _audit_final.py
```

Salida real (señales evaluadas por CORP sobre la MISMA partición TEST, n=764):

```
senal                        auc       brier     ece
J1_IDENTIFICACION_CONTENIDO  0.663438  0.306858  0.266362
J2_PROCEDENCIA_EVIDENCIA     0.522659  0.332444  0.295989
J3_RELACIONES_COHERENCIA     0.479365  0.303845  0.235567
J4_CONDICIONES_NORMATIVAS    0.767192  0.283427  0.241971
J5_TEMPORALIDAD_CONTRADICCION_HITL 0.712361  0.292748  0.279147
ensemble_crudo               0.805949  0.286424  0.241627
ensemble_calibrado           0.804613  0.181289  0.086408
flujo_humano_simulado        0.5       0.457958  0.459947
```

- **`flujo_humano_simulado` tiene AUC exactamente 0,5**: el flujo de los cuatro roles
  simulados es equivalente al azar. Su Brier (0,4580) es **peor** que la constante trivial.
- **J3 tiene AUC 0,4794**, es decir **peor que el azar** (discrimina en sentido inverso).
- **J2 tiene AUC 0,5227**, prácticamente azar.
- Del ensemble, los pesos confirman el diagnóstico. Pesos publicados:
  `[0.17814724, 0.00524475, 0.0, 0.39796267, 0.41864533]` — **el peso de J3 es exactamente
  cero**, y J2 recibe 0,005.

La ablación del propio motor (en desarrollo) reconoce el problema:

```
jueces_que_aportan: ['J1_IDENTIFICACION_CONTENIDO', 'J4_CONDICIONES_NORMATIVAS']
jueces_sin_aporte_marginal: ['J2_PROCEDENCIA_EVIDENCIA', 'J3_RELACIONES_COHERENCIA',
                             'J5_TEMPORALIDAD_CONTRADICCION_HITL']
sin J5_... AUC=0.855688  contrib=-0.025244   <- excluir J5 MEJORA el AUC
sin J2_... AUC=0.830994  contrib=-0.000550   <- excluir J2 mejora levemente
sin J3_... AUC=0.830444  contrib= 0.0
```

**Qué conclusión invalida.** Invalida la afirmación de que la arquitectura de
"cinco jueces + ensemble ponderado + roles" aporte valor conjunto. El rendimiento del
ensemble se sostiene sobre **dos** jueces (J1 y J4); el resto es lastre, y uno de ellos
(J5) **degrada** el resultado. La comparación `flujo_humano_simulado` vs `ensemble` del
informe no es una comparación entre dos flujos con capacidad: es la comparación entre un
clasificador débil y el azar. Nótese que R08 corrigió el defecto H-03 de R07 (ningún juez
es una constante: `valores_distintos` van de 6 a 91) — pero **variar no es discriminar**.

**Resolución sugerida.** Rediseñar J2, J3 y J5 para que lean evidencias con relación real
con el estado latente, o reducirlos explícitamente. Reportar la ablación en TEST, no solo
en desarrollo, y no presentar el flujo de roles simulados como un flujo competente.

---

### ALTO-03 — El resultado del 75 % es un pico de anchura 1e-4: el umbral es inestable

**Severidad: ALTO.**

**Descripción.** La probabilidad del ensemble se concentra en una banda muy estrecha.
**312 de 764 unidades evaluables de TEST (40,8 %)** tienen `p_ensemble` dentro de
±0,01 del umbral. Un desplazamiento mínimo del umbral reasigna decenas de casos y
derrumba la métrica.

**Evidencia reproducible.**

```powershell
cd PLATAFORMA_VALIDACION_EXPERIMENTAL_TESIS
python _audit_fragilidad.py
```

Salida real:

```
=== FORMA DE LA CURVA BA(U) EN TEST ===
  U=0.700000  BA=0.727749
  U=0.710000  BA=0.781035
  U=0.713500  BA=0.809703
  U=0.713724  BA=0.809703      <- umbral publicado
  U=0.713900  BA=0.763476      <- +1,8e-4
  U=0.720000  BA=0.713450
  U=0.730000  BA=0.545430
  U=0.740000  BA=0.509282
  U=0.760000  BA=0.500000

  U -> U+1e-04 : BA 0.809703 -> 0.763476   | casos que cambian de clase: 47
  U -> U+1e-02 : BA 0.809703 -> 0.677897   | casos que cambian de clase: 229

=== DISTRIBUCION DE p_ensemble EN TEST ===
min(p)=0.357692 max(p)=0.751708 media=0.672512 desv=0.066051
percentiles 5-95: [0.532466, 0.729936]
valores de p en [U-0.01, U+0.01]: 312
```

El umbral publicado (0,71419918) cae en una **meseta de un solo candidato** entre 648
posibles en desarrollo. Es decir: el valor óptimo no está respaldado por una región
estable, sino por un punto.

**Qué conclusión invalida.** No invalida que el objetivo se alcance en el mundo sintético
— y de hecho el bootstrap agrupado da IC95 [0,7620 · 0,8181] con 1000 réplicas, cuyo límite
inferior supera 0,75. Pero **sí invalida presentar el 0,7919 como un rendimiento estable**:
es un valor que depende de una elección de umbral cuya vecindad inmediata produce
resultados muy distintos. El bootstrap **no captura esta incertidumbre**, porque remuestrea
manteniendo el umbral fijo. El IC95 publicado **subestima** la incertidumbre real del
resultado.

**Resolución sugerida.** Añadir un bootstrap que **re-seleccione el umbral dentro de cada
réplica** (o un análisis de sensibilidad publicado), y reportar el rango de BA sobre
umbrales vecinos. Declarar explícitamente que el IC95 condicional al umbral no incluye la
varianza de selección del umbral.

---

### MEDIO-04 — La partición de sensibilidad por docente no elimina la dependencia que dice eliminar

**Severidad: MEDIO.**

**Evidencia reproducible.**

```powershell
python _audit_corp.py
```

Salida real:

```
=== 6b. Particion de sensibilidad por docente ===
{ "unidad_agrupacion": "docente_sintetico_id",
  "n_docentes_compartidos_train_test": 85,
  "sin_docentes_compartidos": false,
  "n_asignaturas_compartidas_train_test": 245,
  "veredicto": "NO_CUMPLE" }
```

La partición se anuncia como la que "impide compartir docentes TRAIN/TEST", pero deja
**85 docentes compartidos** y **245 asignaturas compartidas**, y su propio veredicto es
`NO_CUMPLE`. La causa es que agrupa solo por el **docente primario**
(`sorted(...)[0]`), de modo que las unidades cuyo docente secundario coincide con el
primario de otra partición escapan al control.

**Qué conclusión invalida.** Invalida la afirmación de que existe una partición de
sensibilidad que controla la dependencia por docente. La partición principal sí controla
correctamente asignatura-periodo (0 grupos compartidos), pero **379 de 380 docentes de
TEST aparecen también en TRAIN**; la dependencia por docente queda sin controlar en todo
el experimento.

**Resolución sugerida.** Agrupar por **todos** los docentes de la unidad (componente
conexa del grafo unidad–docente), no solo por el primero. Publicar el resultado con
`veredicto` honesto o eliminar la partición si no cumple su función.

---

### MEDIO-05 — La figura F22 dibuja series de datos que no existen en el JSON canónico

**Severidad: MEDIO.** Afecta a la reproducibilidad de una figura publicada.

**Descripción.** `figuras.py` etiqueta cuatro series como "(filas)" tomando el IC del
bootstrap **agrupado** y sumándole ±0,002 de forma arbitraria, en vez de usar el IC de
filas calculado:

```python
# engines/r08/figuras.py (idéntico en el snapshot congelado, líneas 417-418 / 428-429)
ys.append(f"{metrica}\n(filas)")
los.append(info["ic95_inferior"] - 0.002)   # <- desplazamiento arbitrario
his.append(info["ic95_superior"] + 0.002)   # <- desplazamiento arbitrario
```

**Evidencia reproducible.**

```powershell
python _audit_f22.py
```

Salida real:

```
IC de filas REALES (única métrica publicada, auc_roc):
    {"ic95_inferior": 0.77202, "ic95_superior": 0.840789, ...}

IC que F22 DIBUJA como '(filas)' para auc_roc:
    inferior=0.768483 (real filas=0.772020)
    superior=0.838755 (real filas=0.840789)

ERROR introducido en la figura:
    en el limite inferior: -0.003537
    en el limite superior: -0.002034

Para balanced_accuracy / macro_f1 / mcc NO EXISTE IC de filas en el JSON.
```

`comparar_filas_vs_grupos` solo publica la comparación para `auc_roc`; para las otras tres
métricas **el dato de filas no existe** y la figura igualmente lo dibuja.

**Qué conclusión invalida.** Contradice la afirmación del encabezado de `figuras.py`
("Ninguna grafica usa valores supuestos") y debilita el argumento de superioridad del
bootstrap agrupado, que es justamente lo que F22 pretende mostrar visualmente.

**Resolución sugerida.** Graficar el IC de filas real para `auc_roc` y **omitir** la serie
"(filas)" para las métricas donde no fue calculada. Si se desea comparar todas, calcular
el bootstrap por filas para las cuatro métricas.

---

### MEDIO-06 — Entregables desincronizados con el código: 16 hojas publicadas frente a 17 declaradas

**Severidad: MEDIO.** Consecuencia directa de §0.1.

**Evidencia reproducible.**

```powershell
python -c "from engines.r08.exportadores import HOJAS_OBLIGATORIAS as H; print(len(H), H)"
python _audit_excel.py
```

Salida real:

```
obligatorias: 17
faltantes: ['CADENA_PROBABILISTICA']
n hojas (Excel publicado): 16
```

**Qué conclusión invalida.** Invalida la declaración de cierre de que los entregables
corresponden al código auditado. Cualquier lector que siga `10_PRESENTACION/EJEMPLO_NUMERICO_CADENA_PROBABILISTICA.md`
no encontrará esa hoja en el Excel.

**Resolución sugerida.** Regenerar el Excel con la revisión vigente y volver a sellar los
hashes. Verificar la coherencia `HOJAS_OBLIGATORIAS` vs hojas escritas como aserción de
prueba.

---

### BAJO-07 — El criterio del objetivo es más estricto que el enunciado, pero se comunica como "Balanced Accuracy"

**Severidad: BAJO** (el sesgo es conservador, no infla el resultado).

**Descripción.** `_evaluar_objetivo` exige **las tres** métricas a la vez
(`balanced_accuracy>=0.75` **y** `macro_f1>=0.75` **y** `auc_roc>=0.75`), mientras el
enunciado del objetivo es superar el 75 % de Balanced Accuracy. Es una decisión de diseño
defendible (más exigente), pero puede leerse como si el logro fuese exclusivamente de BA.

**Evidencia reproducible.**

```powershell
python _audit_robustez.py
```

Salida real:

```
El codigo exige ADEMAS macro_f1>=0.75 y auc_roc>=0.75 (los tres a la vez).
macrof1(U)= 0.806274     mcc(U)= 0.61524
auc(U)   = 0.821111      ba(U)  = 0.809703
```

Las tres condiciones se cumplen con holgura. **No hay inflación; hay rigor adicional.**

**Resolución sugerida.** Declararlo en el informe: "el objetivo se evalúa con tres
métricas conjuntas, más exigente que el enunciado de BA ≥ 0,75".

---

### BAJO-08 — El bootstrap por filas de la figura F22 y la comparación filas/grupos usan n_réplicas distintos

**Severidad: BAJO.**

**Descripción.** En `_audit_excel.py` / JSON: `comparacion_filas_vs_grupos` se ejecuta con
`min(500, n_replicas_bootstrap)` mientras el bootstrap principal usa 1000. La comparación
de anchos de intervalo se hace por tanto con distinto número de réplicas (500 vs 1000),
lo que introduce una diferencia espuria en el ancho.

**Evidencia reproducible.**

```
"ic95_agrupado": {..., "n_replicas_validas": 1000}   (bootstrap_agrupado_asignatura)
"ic95_filas":    {..., "n_replicas_validas": 500}    (comparacion_filas_vs_grupos)
```

Ambos anchos se comparan para concluir `LOS_METODOS_DIFIEREN` (diferencia 0,004811), pero
parte de esa diferencia puede deberse al número de réplicas.

**Resolución sugerida.** Igualar `n_replicas` en ambos lados de la comparación.

---

## 3. Verificaciones que PASAN

Declaro explícitamente lo que está bien construido. **No fabrico hallazgos donde no los hay.**

### 3.1 H-01 (circularidad) — CORREGIDO y verificado

Este era el defecto más grave de R07. **R08 lo corrige de verdad.**

- La firma del oráculo **no admite** probabilidades, predicciones ni decisiones:
  `verificar_firma_oraculo` → `firma_limpia: true`, `veredicto: PASA`, parámetros
  `['estados_latentes', 'semilla', 'version_generador']`.
- `verificar_independencia_de_salidas` sobre 4000 unidades: **`n_unidades_alteradas: 0`**,
  `referencia_invariante: true`, `PASA`. Forzar todos los flujos a constante no altera la
  etiqueta.
- **Medición independiente mía — el campo observable más predictivo es débil.** Sobre 3831
  unidades evaluables:

```
campo                AUC        n_con_valor
creditos             0.691907   3640
horas_semana         0.677618   3656
capacidad            0.536685   3642
inscritos            0.534894   3831
tipo_asignatura      0.5        3831
grupo / tipo_grupo / plan / programa / franja / prerrequisito / regla_aplicable / evento_oferta: 0.5
```

  Ningún campo observable predice la etiqueta con AUC alto. El máximo es 0,692 (créditos).
- **Ninguna regla simple reconstruye la etiqueta.** Medido:

```
creditos>0        exactitud=0.4377      capacidad>0      exactitud=0.4252
creditos>=2       exactitud=0.4388      horas_semana>=3  exactitud=0.4362
creditos>=3       exactitud=0.4401      grupo no nulo    exactitud=0.4239
plan no nulo      exactitud=0.4761      inscritos>0      exactitud=0.4250
clase mayoritaria (todo=0)             exactitud=0.5761
```

  **Todas las reglas simples son PEORES que la clase mayoritaria.** En R07 la regla
  `docentes > 0` reproducía el 97,94 %; aquí ninguna regla se acerca. La circularidad está
  rota.

### 3.2 H-02 (bootstrap de filas) — CORREGIDO y verificado

`metodo_remuestreo: "grupos_completos"`, **584 grupos** de los cuales **180** reúnen más
de una unidad (frente a 6 de 80 en R07). El agrupamiento es efectivo, no nominal. Se
conserva el vector de 1000 réplicas y se declara que el bootstrap **no es validación
externa**.

### 3.3 H-03 (jueces constantes) — CORREGIDO

Ningún juez es constante. `valores_distintos`: J1=30, J2=6, J3=49, J4=91, J5=30;
desviaciones entre 0,086 y 0,109. `veredicto_variacion: TODOS_LOS_JUECES_VARIAN`,
`jueces_sin_informacion: []`. Ninguna correlación entre jueces alcanza el umbral 0,85
(`pares_redundantes: []`). (Que **varíen** no implica que **discriminen**: eso es ALTO-02.)

### 3.4 H-04 (validación humana) — declarada como NO ejecutada, correctamente

Ver §3.9.

### 3.5 Umbral elegido SIN TEST — PASA (verificación crítica solicitada)

Verifiqué **el punto más importante del encargo** con tres comprobaciones independientes:

1. **Trazado en código**: `seleccionar_umbral_decision(y_desarrollo, ...)` donde
   `desarrollo = ids_por_particion["TRAIN"] + ids_por_partición["VALIDATION"]`. TEST no
   entra en la selección.
2. **Recalculé el umbral óptimo sobre TEST** (la trampa) y lo comparé:

```
umbral OPTIMO en TEST (trampa): 0.7136125   BA= 0.809703
umbral publicado (desarrollo) : 0.71419918  BA en TEST= 0.809703
```

   Son casi idénticos, lo que en principio es sospechoso. **Lo investigué y no es fuga:**
   de los 648 umbrales candidatos en desarrollo, **11 caen a menos de 1e-3 del óptimo de
   TEST**, y el mejor en desarrollo resultó ser también el mejor en TEST. Es coincidencia
   esperable, no contaminación.
3. **El código no lee TEST antes de fijar el umbral**: `construir_ensemble` recibe
   únicamente `y_desarrollo` y `p_desarrollo`; `datos_usados: "SOLO desarrollo (TRAIN + VALIDATION)"`.
   La selección del método de ensemble se hizo por AUC en desarrollo
   (E0=0,7290 · E1=0,8304 · E2=0,7902 · E3=0,8238 · E4=0,7666), sin consultar TEST.

**Veredicto: el umbral NO se eligió con TEST.** El experimento es válido en este punto.

### 3.6 PAV ajustado SOLO con TRAIN — PASA

`particion_ajuste: "TRAIN"`, `particion_evaluacion: "TEST"`. `n_ajuste = 2301` coincide
exactamente con el número de unidades TRAIN evaluables que conté. `ajustar_pav` **lanza
`ValueError`** si se le pasa otra partición. Conserva las abstenciones como `None` en vez
de inventar un valor.

### 3.7 PAV NO se presenta como mejora de AUC — PASA

Al contrario: PAV **empeora levemente** el AUC (`delta_auc = -0.025297`; 0,8211 → 0,7958)
y lo mejora en calibración (Brier 0,2816 → 0,1641; ECE 0,2374 → 0,0124). El motor declara
explícitamente la separación conceptual y advierte que presentar PAV como mejora de
discriminación "sería un error conceptual". **Conducta científicamente correcta y poco
frecuente.**

### 3.8 CORP es un procedimiento real — PASA

No es una curva renombrada. Verificado que publica: versión (`R08-CORP-1.0.0`),
identificador (`CORP_R08`), partición explícita, `auc_roc`, `auc_pr`, `brier_score`,
`log_loss`, `ece`, **descomposición de Brier** (Murphy), diagrama de confiabilidad con
intervalos de Wilson y marca de bins frágiles, matriz de confusión, **línea base de la
constante trivial** (prevalencia TRAIN = 0,425902), 4 supuestos, 3 limitaciones y hash
propio. La descomposición cuadra: Brier 0,306858 vs reconstruido 0,307685 (Δ=0,0008,
consistente con el uso de bins). Se evalúa sobre **8 señales en la MISMA partición**,
incluido el flujo humano simulado.

### 3.9 Honestidad sobre simulación y ausencia de participación humana — PASA

Verificado directamente en el JSON canónico:

- `declaraciones_prohibidas_no_emitidas` incluye `VALIDACION_HUMANA_REAL`,
  `VALIDACION_INSTITUCIONAL_REAL`, `INSTITUCIONALIZADO_VERIFICADO`, `R08_VALIDADO`, etc.
- `etiquetas_eticas`: `SIMULACION_NO_OPERATIVA`, `NO_VALIDO_PARA_PARTICIPANTES_REALES`,
  `NO_EQUIVALE_A_AUTORIZACION_ETICA_INSTITUCIONAL`,
  `NO_EQUIVALE_A_CONSENTIMIENTO_INFORMADO_REAL`.
- El contrato `DecisionRolSimuladoR08.__post_init__` **lanza excepción** si
  `es_evaluacion_humana_real` es verdadero: la afirmación falsa es imposible por diseño.
- Declaración explícita: *"Ninguna persona participo, acepto ni fue contactada."*
- **Busqué afirmaciones de participación humana real y NO encontré ninguna.** Ningún
  artefacto afirma que una persona participó, aceptó ni firmó.
- El JSON declara como limitación: *"La auditoria adversarial es independiente de METODO,
  no de MODELO: no hubo revision humana por pares."*

### 3.10 Otras verificaciones que PASAN

- **Fuga entre particiones — SIN HALLAZGO.** TRAIN=2400, VALIDATION=800, TEST=800;
  intersecciones `TRAIN&TEST = 0`, `TRAIN&VALIDATION = 0`, `VALIDATION&TEST = 0`.
  **0 grupos de dependencia compartidos** (partición por periodo::asignatura).
- **Fuga temporal — SIN HALLAZGO.** `inscritos` está marcada `POSTERIOR`; la guarda
  `verificar_guarda_temporal` recorre los campos que **cada uno de los 9 consumidores**
  declara y da `n_fallos: 0`, `veredicto: PASA`. `es_utilizable_como_predictor` es `False`
  para POSTERIOR. **Ningún juez ni rol lee `inscritos`.** Además `inscritos` tiene AUC
  0,5349 sobre la etiqueta: no hay señal filtrada por esa vía.
- **Exclusión de no binarizables — SIN HALLAZGO.** Los 36 casos excluidos (4,50 % de
  TEST: 19 INDETERMINADO, 10 FUERA_DE_COMPETENCIA, 7 CONTRADICTORIO) **se declaran** en
  `casos_evaluables` con su motivo, aparecen en la tabla por unidad con
  `es_evaluable_binario = False`, y se cuentan en gobernanza (800 unidades). El contrato
  `ReferenciaSinteticaR08` **impide por excepción** asignarles valor binario. **No se
  convierten en negativas.**
- **Desbalance (prevalencia 0,4385) — SIN HALLAZGO.** El 0,79 **no es artefacto**:
  Balanced Accuracy es robusta por construcción; la exactitud simple (0,8076) es similar y
  la clase mayoritaria daría exactamente 0,5. El desbalance no infla la métrica.
- **Métricas sobre las mismas muestras — SIN HALLAZGO.** Las 8 señales de CORP reportan
  el mismo n; `metricas_test_ensemble_crudo` n=764, `..._calibrado` n=764, bootstrap n=764
  unidades / 584 grupos.
- **Sin promediar escenarios — SIN HALLAZGO.** A alcanza (BA 0,7919); B (0,6559) y C
  (0,5817) **no alcanzan** y se publican sin alteración.
- **Métricas verificadas contra sklearn — SIN HALLAZGO.** 3000 casos aleatorios con
  distintas granularidades de empates:

```
auc_roc            max|delta| = 2.220e-16
brier_score        max|delta| = 1.665e-16
log_loss           max|delta| = 1.554e-15
mcc                max|delta| = 0.000e+00
balanced_accuracy  max|delta| = 0.000e+00
auc_pr             max|delta| = 6.667e-01  (diferencia de DEFINICION, ver nota)
```

  Nota sobre `auc_pr`: es la diferencia conocida entre *average precision* por
  interpolación escalonada (implementada) y la convención de `sklearn`. Aparece en casos
  mínimos (n=3) y **no afecta el argumento del experimento**, que se apoya en BA/AUC/F1.
- **Integridad de artefactos — SIN HALLAZGO.** Los **44 hashes** del manifiesto
  (9 datasets + JSON + Excel + 25 figuras) **coinciden todos**; 0 discrepancias. 25 figuras
  declaradas, 25 PNG en disco, ninguna ausente.
- **Coherencia informe ↔ JSON — SIN HALLAZGO.** Verifiqué el RESUMEN del Excel contra el
  JSON: AUC 0,805949274605991, BA 0,7918936784608426, Macro-F1 0,78704602234014, MCC
  0,5793696819606937, umbral 0,71419918 — **coincidencia exacta en las seis cifras**.
  El informe científico cita 0,7919 / 0,7870 / 0,8059, concordantes con el JSON.
- **El informe declara honestamente la dependencia del umbral.** Cita textual:
  *"El resultado del 75 % **depende** de esa selección"* y *"El escenario A es favorable por
  construccion. Su facilidad es una condicion declarada, no un logro del algoritmo."*
  También declara que **ninguna meta de calibración se alcanza** (Brier 0,1813 vs meta 0,15;
  ECE 0,0864 vs 0,05). **Es un informe inusualmente autocritico.**

---

## 4. Veredicto

### 4.1 ¿Bloquea algún hallazgo la afirmación de que el objetivo del 75 % se alcanzó?

**Respuesta: NO lo invalida, pero SÍ lo debilita sustancialmente. Distingo dos
afirmaciones que el informe mezcla:**

**(a) "El objetivo del 75 % se alcanzó en TEST sintético en el escenario A."**
**SOSTENIBLE.** La verificación crítica que usted me pidió —que el umbral no se eligió con
TEST— **PASA limpiamente** (§3.5). No hay fuga entre particiones (0 solapamientos, 0 grupos
compartidos), no hay fuga temporal (`inscritos` excluida y verificada), PAV se ajusta solo
con TRAIN, y el resultado se sostiene en tres métricas conjuntas. El IC95 agrupado
[0,7620 · 0,8181] tiene límite inferior por encima de 0,75. **Ningún hallazgo CRITICO
invalida esta afirmación.**

**(b) "El rendimiento es 0,7919 y el resultado es reproducible y estable."**
**NO SOSTENIBLE tal como está publicado.** Tres razones, en orden de gravedad:

1. **CRITICO-01:** el número publicado **no es reproducible**. Reejecutar con la misma
   semilla produce un resultado distinto en cada proceso. La cifra 0,7919 es **una
   realización entre muchas**: medidas en seis procesos, las BA van de 0,7769 a 0,8040 y
   los umbrales de 0,3288 a 0,4527. La afirmación "se alcanza el 75 %" sobrevive (se
   alcanzó en las 6 corridas), pero **el valor concreto no**.
2. **ALTO-03:** el resultado es un **pico de anchura 1e-4**. Un desplazamiento de 0,0001 en
   el umbral lleva la BA de 0,810 a 0,763; el 41 % de los casos están a ±0,01 del umbral. El
   IC95 publicado **no captura** esta varianza porque mantiene el umbral fijo.
3. **ALTO-02:** el rendimiento se apoya en **dos** jueces (J1, J4). J3 tiene AUC 0,479
   (peor que el azar) y peso exactamente 0; excluir J5 **mejora** el AUC. El flujo de los
   cuatro roles simulados tiene AUC **exactamente 0,5**. La arquitectura de "cinco jueces
   + roles" no funciona como tal: funciona como un ensemble de dos.

**Conclusión matizada y honesta.** El experimento **demuestra factibilidad técnica** —que
una arquitectura con referencia latente independiente puede superar el 75 % en un mundo
sintético con supuestos conocidos— y hace bien en no generalizar. Pero **no demuestra un
rendimiento estable, reproducible, ni que los nueve agentes aporten**. La afirmación
defendible es: *"en el escenario A, con umbral seleccionado en desarrollo, la arquitectura
alcanza el 75 %; el valor puntual no es reproducible entre procesos y es sensible al
umbral; el rendimiento se concentra en dos de los cinco jueces."*

### 4.2 Veredicto sobre la honestidad del experimento

**El experimento declara adecuadamente que es sintético y que NO es validación
institucional ni humana real. En este aspecto, R08 es ejemplar.**

- La denominación `RESULTADOS_EXPERIMENTALES_SINTETICOS_R08` está en el nombre del archivo,
  en el JSON, en el Excel y en el pie de **las 25 figuras**.
- `declaraciones_prohibidas_no_emitidas` (6 declaraciones) y `etiquetas_eticas`
  (4 etiquetas) se publican en el JSON y en el manifiesto.
- **La afirmación de participación humana es imposible por diseño**, no solo por
  declaración: el constructor de `DecisionRolSimuladoR08` lanza excepción si
  `es_evaluacion_humana_real` es verdadero.
- **Busqué afirmaciones de participación humana real y no encontré ninguna.** Se declara
  literalmente: *"Ninguna persona participo, acepto ni fue contactada."*
- El informe **declara sus fracasos**: las metas de calibración no se alcanzan, los
  escenarios B y C no llegan al 75 %, y el escenario A *"es favorable por construccion"*.
- El propio JSON reconoce que la auditoría es independiente de método y no de modelo.

**Las reservas no son de honestidad, son de precisión.** El experimento no exagera lo que
logró; **subestima su propia fragilidad** (ALTO-03) y **no detectó que sus cifras no son
reproducibles** (CRITICO-01). Un lector que acepte 0,7919 como un valor estable recibiría
una impresión más firme que la que los datos sostienen.

---

## 5. Resumen de hallazgos

| ID | Severidad | Hallazgo | ¿Bloquea el 75 %? |
|---|---|---|---|
| CRITICO-01 | **CRITICO** | Semilla de jueces/roles derivada de `hash()`: no reproducible entre procesos | No invalida el logro, invalida el valor publicado |
| ALTO-02 | **ALTO** | 3 de 5 jueces sin aporte (J3 AUC 0,479, peso 0); roles simulados AUC 0,5 | No; debilita la arquitectura |
| ALTO-03 | **ALTO** | Resultado = pico de 1e-4; 41 % de casos a ±0,01 del umbral; IC95 no lo captura | No; debilita la estabilidad |
| MEDIO-04 | MEDIO | Partición de sensibilidad deja 85 docentes compartidos; `NO_CUMPLE` | No |
| MEDIO-05 | MEDIO | F22 dibuja series "(filas)" inexistentes (±0,002 arbitrario) | No |
| MEDIO-06 | MEDIO | Excel con 16 hojas vs 17 declaradas; entregables desincronizados | No |
| BAJO-07 | BAJO | Criterio de objetivo (3 métricas) más estricto que el enunciado | No (conservador) |
| BAJO-08 | BAJO | Comparación filas/grupos con 500 vs 1000 réplicas | No |

**Verificaciones que PASAN (sin hallazgo):** circularidad H-01 · bootstrap H-02 · jueces
constantes H-03 · ausencia de participación humana H-04 · **umbral elegido sin TEST
(crítico)** · PAV solo con TRAIN · PAV no vendido como mejora de AUC · CORP procedimiento
real · fuga entre particiones · fuga temporal · no binarizables no convertidos · desbalance ·
mismas muestras · escenarios no promediados · métricas vs sklearn · 44 hashes ·
coherencia informe↔JSON · honestidad sobre simulación.

---

## 6. Los 3 hallazgos más importantes

1. **CRITICO-01 — El experimento no es reproducible.** `jueces.py` y `roles_humanos.py`
   derivan la semilla con `hash()` de `str`, aleatorizado por proceso. Con la misma semilla
   `20261208` obtuve **seis resultados distintos**: umbral entre 0,3288 y 0,4527, BA entre
   0,7769 y 0,8040, `hash_resultado` distinto en cada corrida. **El JSON publicado no puede
   regenerarse desde el código.** Corrección: derivar con `hash_estable` y añadir prueba en
   subproceso con `PYTHONHASHSEED` distinto.

2. **ALTO-02 — La mitad de la arquitectura es inerte.** El flujo de los cuatro roles
   simulados tiene **AUC exactamente 0,5**; J3 tiene **AUC 0,4794** (peor que el azar) y
   **peso exactamente 0**; J2 tiene 0,5227. La ablación del propio motor lo admite:
   solo J1 y J4 aportan, y **excluir J5 mejora el AUC** (0,8304 → 0,8557). El 75 % lo
   sostienen dos jueces, no nueve agentes.

3. **ALTO-03 — El resultado es un pico, no una meseta.** **312 de 764 casos (40,8 %)** de
   TEST están a ±0,01 del umbral. Un desplazamiento de **1e-4** hunde la BA de 0,810 a
   0,763. El umbral vive en una meseta de **un solo candidato** de 648. El IC95 agrupado
   [0,7620 · 0,8181], presentado como respaldo, **mantiene el umbral fijo y no incluye la
   varianza de su selección**.

---

## 7. Notas para el constructor

1. **Prioridad 1:** corregir CRITICO-01 y **regenerar todos los artefactos**. Mientras
   exista, cualquier cifra publicada es una realización irrepetible.
2. **Prioridad 2:** publicar el análisis de sensibilidad al umbral (ALTO-03) y decidir si
   J2/J3/J5 se rediseñan o se retiran (ALTO-02). Reportar la ablación en TEST.
3. Corregir F22 (MEDIO-05) y sincronizar el Excel (MEDIO-06).
4. **No toqué el código ni los artefactos**, conforme al encargo. Los scripts `_audit_*.py`
   y el snapshot `_audit_snapshot_r08/` son míos y pueden eliminarse; conviene conservarlos
   como evidencia de auditoría hasta que se apliquen las correcciones.
5. **Advertencia de proceso:** el motor cambió durante esta auditoría (§0.1). Si se
   modificó de nuevo después de las 00:05 del 2026-12-11, **este informe debe reejecutarse**:
   los hallazgos CRITICO-01 y ALTO-02 se verificaron sobre el snapshot congelado con los
   SHA-256 listados, y ALTO-02/ALTO-03 sobre la revisión viva de esa marca de tiempo.

---

*Fin del informe de auditoría adversarial R08.*
*Auditoría independiente de MÉTODO, no de MODELO. Sin revisión humana por pares.*
*Todos los resultados auditados son SINTÉTICOS y no constituyen validación institucional
ni humana real.*
