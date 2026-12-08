# INFORME EJECUTIVO — SPRINT 02 / R05

**Proyecto:** `TesisGradosAutonomiaAgentesInteligenciaArtificial_V9`
**Sprint:** `SPRINT_02_R05_DISCERNIMIENTO_CONFIGURABLE`
**Ronda:** R05 — `R05_OFERTA_ACADEMICA` y `R05_ALGORITMO_GENERAL`
**Fecha UTC:** 2026-12-08
**Idioma:** español de Colombia (es-CO)

---

## 1. Qué se construyó

Un **algoritmo de discernimiento institucional** que no existía, en **dos versiones
deliberadamente separadas**:

| Versión | Identificador | Naturaleza |
|---|---|---|
| **A** | `R05_OFERTA_ACADEMICA` | Perfil especializado sobre el motor general |
| **B** | `R05_ALGORITMO_GENERAL` | Núcleo reutilizable, independiente del dominio |

El núcleo vive en `engines/discernment/` (11 módulos) y **no contiene una sola regla** de
asignaturas, docentes, grupos, periodos ni facultades. Esas características viven en el perfil
(`app/services/oferta_contratos.py`). La independencia **no se afirma: se verifica**, por análisis
sintáctico y por una prueba funcional de permutación de columnas.

---

## 2. Resultado científico principal

**El algoritmo se ejecutó sobre las fuentes reales** y produjo resultados medibles:

| Métrica | 2026-1S | 2026-1E |
|---|---:|---:|
| Registros procesados | **31.944** | **7.025** |
| Unidades de análisis | **4.274** | **2.123** |
| Eventos capturados | 59.836 | 29.722 |
| Fases ejecutadas por unidad | 14 | 14 |
| Fases omitidas declaradas | 9 | 9 |
| Unidades sin docente | 1.721 (40,3 %) | 1.292 (60,9 %) |
| Contradicciones detectadas | 3 | 0 |
| Fuente modificada | **No** | **No** |

**Total: 89.558 eventos** capturados sobre **6.397 unidades**.

---

## 3. Hallazgos que cambiaron el caso de estudio

### 3.1 Los cuatro conjuntos del diseño no existen

El encargo supone cuatro conjuntos (pregrado y posgrado × dos periodos). **La fuente no los provee
separados** y **no contiene columna de nivel académico**.

Peor aún: de «2026-1S no contiene marcas de posgrado» **no se sigue que sea pregrado** — se sigue
que **no se sabe**. Se declara así:

| Conjunto | Estado |
|---|---|
| Pregrado 2026-1S | **Parcial — derivado**: 241 unidades |
| Posgrado 2026-1S | **`NO_DISPONIBLE`**: 0 unidades con esa marca |
| Pregrado 2026-1E | **`NO_DISPONIBLE`**: 0 unidades con esa marca |
| Posgrado 2026-1E | **Parcial — derivado**: 1.992 unidades |

El **94,3 %** de las unidades de 2026-1S quedan `INDETERMINADO`. **No se generó ningún archivo que
aparente contener un conjunto ausente.**

### 3.2 Se resolvió una discrepancia histórica sin explicar

La última fila de cada fuente contiene `'Fecha y hora de impresión - '` en la **columna sin
encabezado resoluble**. Quien no la excluye cuenta un registro de más. Esto explica de forma
verificable el **31.945 frente a 31.944** y el **4.275 frente a 4.274** documentados entre rondas.

### 3.3 Tres unidades y ocho unidades reciben dos niveles distintos

Se detectó que **3 unidades en 2026-1S y 8 en 2026-1E** tienen filas con niveles discrepantes. Se
resuelven **a nivel de unidad** y se declaran `NIVEL_MIXTO`, excluyéndolas de las particiones por
nivel, para que una misma unidad no figure en dos.

---

## 4. Defectos reales encontrados y corregidos

Al ejecutar por primera vez aparecieron **tres defectos propios**, cada uno fijado con prueba de
regresión:

| Defecto | Síntoma medido | Corrección |
|---|---|---|
| Comparar **suma** de inscritos contra **máximo** de capacidad | **2.436** contradicciones espurias en 2026-1S, cuando el informe oficial reporta **5** | Comparación **fila a fila**: quedó en **3** y **0** |
| Alcance comodín equivocado (`comun` frente a `GENERAL`) | **Ninguna** regla se aplicaba; el resultado publicaba un diccionario vacío | Las reglas se aplican: 5 reglas activas con conteo medible |
| Contador de evidencias negativas sin condición | Siempre **cero**: código muerto que aparentaba medir | Mide evidencia negativa real y distinta de la ausencia |

**Verificación de coherencia con la fuente oficial:** las contradicciones detectadas (3 y 0) son del
mismo orden que las reportadas por el informe consolidado del CRM (5 y 0).

---

## 5. Entrega visible: los Excel

**Dos archivos generados**, con todas las garantías verificadas **sobre el archivo real**:

| Garantía | 2026-1S | 2026-1E |
|---|---|---|
| Fuente no modificada | ✅ | ✅ |
| Formato conservado (estilos y anchos) | ✅ | ✅ |
| Columnas | 28 → **29** | 28 → **29** |
| Última columna | `ETAPA_TRAYECTORIA` | `ETAPA_TRAYECTORIA` |
| Columnas adicionales | **0** | **0** |
| Registros | **31.944** | **7.025** |
| Registros pendientes | **0** | **0** |
| Filas sin unidad resuelta | **0** | **0** |

### Distribución por etapa

| Etapa | 2026-1S | 2026-1E |
|---|---:|---:|
| `12_ESTIMACION_PROBABILIDAD` (discernido) | 289 | 6.581 |
| `22_INDETERMINADO` (nivel no sostenido) | 31.655 | 428 |
| `23_EVIDENCIA_INSUFICIENTE` | 0 | 16 |
| **Total** | **31.944** ✅ | **7.025** ✅ |

La distribución **suma exactamente los registros** y **distingue resultados**: no es un valor
constante repetido.

---

## 6. Control de versiones y GitHub

| Elemento | Resultado |
|---|---|
| Rama de trabajo | `feature/sprint-02-r05-discernimiento-configurable` |
| Commits | **9**, descriptivos y sin commits vacíos |
| Archivos publicados | **381** |
| **Excel publicados** | **0** |
| **Bóveda publicada** | **0** |
| Sincronización verificada | ✅ hash remoto = local (`03833f9f…`) |
| Estado | **0 adelante, 0 atrás** |
| Rama `master` remota | **Intacta** |

**Hallazgo de privacidad corregido:** `plataforma.db-shm` y `plataforma.db-wal` **estaban
versionados** pese a que el Sprint 1 los excluyó en `.gitignore` — porque `.gitignore` no excluye
archivos ya registrados. El `-wal` llegó a tener **4,89 MB** de contenido legible. Se retiraron del
índice **conservando las copias locales**.

**Protección añadida:** `.gitignore` ampliado (sin reemplazar) con cuatro secciones que excluyen
Excel, referencias, material criptográfico y datos locales. Verificado con `git check-ignore`: **44
Excel quedan ignorados y físicamente disponibles**.

---

## 7. Pruebas

| Concepto | Cantidad |
|---|---|
| Línea base (Sprint 1) | 434 |
| **Nuevas del Sprint 2** | **438** |
| **Total** | **872 pasan, 0 fallan** |

Incluyen **controles positivos** que fallan con el defecto presente: seis para la independencia del
dominio, tres de regresión de los defectos propios, y uno por cada una de las cuatro puertas
heredadas.

---

## 8. Lo que NO se declara

| Declaración | Motivo |
|---|---|
| `VALIDACION_HUMANA_REAL` | No hay evaluadores designados (`DP-12` no resuelta). Se declara `EVALUACION_HUMANA_NO_DISPONIBLE` |
| `VALIDACION_INSTITUCIONAL_REAL` | La fuente es una fotografía de la oferta, no un registro de uso |
| `INSTITUCIONALIZADO_VERIFICADO` | Sin evidencia institucional autorizada (`DP-11`) |
| `GENERALIZACION_EMPIRICA_ENTRE_DOMINIOS` | Sin segundo dominio real. Se demuestra **generalidad estructural y funcional** |
| `SUPERIORIDAD_DE_UN_FLUJO` | Sin diseño que permita atribuir la diferencia |

**Naturaleza de la referencia: `Y_REFERENCIA_SINTETICA`.** No hay referencia humana independiente.

---

## 8.1 Datos personales en el entregable — declaración obligatoria

**Los dos Excel exportados CONTIENEN datos personales.** Conservan las columnas `Doc.Profesor` y
`Nombre Profesor` de la fuente, porque el requisito exige preservar los registros y valores
originales. Medición sobre los archivos reales:

| Archivo | Filas con documento | Filas con nombre | Celdas (2 columnas) | Filas medidas |
|---|---:|---:|---:|---:|
| `OFERTA_2026_1S_R05_TRAZABILIDAD.xlsx` | 16.112 | 16.112 | 32.224 | 31.946 |
| `OFERTA_2026_1E_R05_TRAZABILIDAD.xlsx` | 5.192 | 5.192 | 10.384 | 7.027 |
| **Total** | **21.304** | **21.304** | **42.608** | — |

Las dos columnas personales describen a la **misma persona** en cada fila, de modo que el total de
celdas es el doble del número de filas afectadas. **21.304 filas** de las 38.969 exportadas
(54,7 %) llevan datos personales; el resto corresponde a unidades cuya fuente no declara docente.

**Corrección declarada.** Una versión anterior del código afirmaba que «ningún nombre ni documento
de docente llega al archivo de salida». **Era falso.** La auditoría adversarial de la implementación
lo refutó midiendo los archivos, y la afirmación se **retira** en lugar de matizarse.

**Por qué se conservan.** Seudonimizar esas columnas rompería la correspondencia con la fuente y
haría el archivo inútil para el investigador, que es su destinatario. La protección **no** es
transformar el archivo, sino **impedir su publicación**, y eso es verificable:

| Medida | Estado |
|---|---|
| Excluido del control de versiones | ✅ Regla que cubre la carpeta completa |
| Git no lo rastrea | ✅ Verificado |
| Comprobación automatizada | ✅ `verificar_no_publicado` + prueba de regresión |
| Cifra medida sobre el archivo completo | ✅ 21.304 celdas contadas, no estimadas |
| Artefactos derivados libres de datos personales | ✅ Manifiestos, eventos e informes |

---

## 8.2 Auditoría adversarial de la implementación

El auditor independiente emitió **`BLOQUEA`** con 10 hallazgos. El más grave fue el de los datos
personales, que **se confirmó con medición propia** y se corrigió. Los demás:

| ID | Severidad | Hallazgo | Estado |
|---|---|---|---|
| `ADV-IMP-01` | **CRÍTICA** | 21.304 celdas con datos personales y una afirmación falsa en el código | **Corregido**: afirmación retirada, medición añadida, puerta de no publicación |
| `ADV-IMP-02` | ALTA | El verificador de independencia es eludible | **Atendido**: se reconoce como guarda contra el acoplamiento ingenuo y se añade la prueba funcional real |
| `ADV-IMP-03` | ALTA | La prueba de conservación cubría 200 de 7.029 filas | **Corregido**: comparación por huella de todas las filas, más control positivo en la fila 5.000 |
| `ADV-IMP-04` | MEDIA | La prueba «funcional» no ejecutaba el núcleo real | **Corregido**: ahora usa `PerfilDominio` y `ContenidoGenerico` reales |
| `ADV-IMP-05` | MEDIA | `comparar_formato` no detectaba anchos alterados | **Corregido**: comparación simétrica por columna |
| `ADV-IMP-06` | MEDIA | Cuatro aserciones tautológicas sobre literales | **Corregido**: recorren el catálogo real |
| `ADV-IMP-07` | BAJA | Aserción que fijaba una coincidencia accidental | **Corregido**: la relación se declara y se explica |
| `ADV-IMP-08` | ALTA | El árbol cambió durante la auditoría; cifras desactualizadas | **Corregido**: cifra unificada tras congelar el árbol |
| `ADV-IMP-09` | MEDIA | L27 y la afirmación de seudonimización inexactas | **Corregido**: L28 la sustituye con la declaración precisa |
| `ADV-IMP-10` | BAJA | Prueba que verificaba presencia de texto, no la propiedad | **Corregido**: análisis sintáctico de todo el núcleo |

**Controles que resistieron la refutación** (15 verificados por el auditor con método propio): la
fuente no modificada, la conservación de valores en 4,3 millones de celdas, la unicidad de la columna
añadida, la ausencia de etapas vacías, la coherencia aritmética de los manifiestos, la ausencia total
de declaraciones de validación humana o institucional, y la limpieza de los artefactos de texto.

---

## 9. Limitaciones principales

1. **El nivel académico es derivado**, no un campo de la fuente. Su regla depende de la abreviatura
   textual y es sensible a ella.
2. **El 94,3 % de 2026-1S queda indeterminado**: la mayoría de sus unidades no puede atribuirse a un
   nivel con la evidencia disponible.
3. **No hay evaluadores humanos ni validación institucional**: la comparación de flujos se reduce a
   los flujos sintéticos y agénticos.
4. **La señal de probabilidad es de suficiencia de evidencia**, no una probabilidad calibrada contra
   verdad institucional. Así se declara en cada artefacto.
5. **Nueve fases no se ejecutan** en esta ronda (calibración, CORP, revisión humana, dictamen,
   devolución, revalidación, cierre, publicación, incertidumbre): se declaran con su estado y su
   motivo, no se fingen ejecutadas.

---

## 10. Estado

**Los componentes están construidos, probados y ejecutados sobre datos reales.** El algoritmo corre,
produce resultados medibles, exporta los Excel con la etapa por registro y el repositorio está
sincronizado de forma segura.

**No se declara `R05_VALIDADO`**: el cierre exige completar el portal con el selector R01–R05, la
auditoría adversarial de la implementación y la matriz de los 32 criterios con su evidencia.

---

**Fin del informe ejecutivo.** Cada cifra procede de una ejecución real y es reproducible con los
comandos documentados en la guía de ejecución local.
