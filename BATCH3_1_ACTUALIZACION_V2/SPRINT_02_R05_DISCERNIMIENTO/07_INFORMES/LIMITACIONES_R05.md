# LIMITACIONES — R05 / SPRINT 02

**Proyecto:** `TesisGradosAutonomiaAgentesInteligenciaArtificial_V9`
**Ronda:** R05 — `R05_OFERTA_ACADEMICA` y `R05_ALGORITMO_GENERAL`
**Fecha UTC:** 2026-12-08
**Idioma:** español de Colombia (es-CO)

> **Principio rector.** Una limitación declarada es un resultado; una limitación oculta es un
> defecto. Cada limitación de este documento indica su **consecuencia** y, cuando corresponde, su
> **tratamiento**.

---

## 1. Limitaciones de la referencia

| ID | Limitación | Consecuencia |
|---|---|---|
| **L1** | **No hay evaluación humana real.** No existen evaluadores designados (`DP-12` no resuelta). | La comparación de flujos se reduce a los sintéticos y agénticos. **No puede compararse humano contra máquina.** |
| **L2** | **La referencia es sintética.** `Y_REFERENCIA_SINTETICA`. | Los aciertos y errores se miden contra una referencia construida por diseño, no contra verdad institucional. |
| **L3** | **No hay independencia de modelo.** El auditor opera sobre el mismo modelo que el constructor. | La independencia es **de método**, no de modelo. Se declara en cada informe. |
| **L4** | **No hay validación institucional.** La fuente es una fotografía de la oferta. | La categoría `INSTITUCIONALIZADO_VERIFICADO` **no se emite**. |

---

## 2. Limitaciones de la fuente

| ID | Limitación | Cifra medida | Consecuencia |
|---|---|---|---|
| **L5** | **Entre el 40 % y el 61 % de las unidades no declaran docente.** | 1.721/4.274 (40,3 %) en 2026-1S; 1.292/2.123 (60,9 %) en 2026-1E | Es una **ausencia estructural**, no un incumplimiento. Impide usar la relación docente como evidencia plena. |
| **L6** | **El nivel académico no es un campo de la fuente.** | 0 columnas de nivel | Debe derivarse del texto de `Nombre Area`. La derivación es una **inferencia declarada**, no un dato. |
| **L7** | **La mayoría de las unidades de 2026-1S queda sin nivel.** | 4.030/4.274 (**94,3 %**) | No puede afirmarse que 2026-1S sea «pregrado»: la mayoría de sus unidades no lo declara. |
| **L8** | **La derivación depende de la abreviatura textual.** | `ESP.` no coincide con `ESPECIALIZAC` | Un área abreviada de forma distinta queda `INDETERMINADO`. La heurística es sensible a la forma de escritura. |
| **L9** | **Unidades con nivel discrepante entre sus filas.** | 3 en 2026-1S; 8 en 2026-1E | Se declaran `NIVEL_MIXTO` y se excluyen de las particiones por nivel. |
| **L10** | **La fuente no provee los cuatro conjuntos del diseño.** | Posgrado 2026-1S y Pregrado 2026-1E: **0 unidades** | Se declaran `NO_DISPONIBLE`. **No se fabrican.** |
| **L11** | **La fuente es una fotografía, no un historial.** | Sin serie temporal | No contiene devoluciones, ajustes ni enmiendas que procesar. Las fases correspondientes se declaran `NO_APLICA`. |
| **L12** | **Columnas sin encabezado resoluble.** | `Unnamed: 2`, `Unnamed: 7` | No se les asigna significado. La columna `Unnamed: 2` aloja el pie de impresión. |

---

## 3. Limitaciones del algoritmo

| ID | Limitación | Tratamiento |
|---|---|---|
| **L13** | **La probabilidad producida es una señal de suficiencia de evidencia**, no una probabilidad calibrada contra verdad institucional. | Se declara en cada artefacto como `p_raw` de suficiencia. No se presenta como probabilidad de acierto. |
| **L14** | **Nueve fases no se ejecutan en esta ronda.** | Se declaran con su estado (`NO_APLICA` / `NO_DISPONIBLE`) y su motivo. **No se presentan como ejecutadas.** |
| **L15** | **El estado del discernimiento es mayoritariamente indeterminado.** | 4.033/4.274 unidades en 2026-1S. Es consecuencia de **L7**, no un defecto del motor. |
| **L16** | **No hay calibración PAV ni evaluación CORP en esta ronda.** | Dependen de una referencia con señal calibrable, que la fuente no provee. Se declaran no ejecutadas. |
| **L17** | **La independencia del dominio se demuestra estructural y funcionalmente**, no empíricamente. | Sin un segundo dominio real autorizado no puede afirmarse generalización empírica. |

---

## 4. Limitaciones de la exportación

| ID | Limitación | Tratamiento |
|---|---|---|
| **L18** | **`openpyxl` no es un copiador neutro.** | Conserva valores, estilos, formatos de número, rangos combinados y anchos. **Pierde** `xl/sharedStrings.xml`, `customXml/**` y `[trash]/**`, y el archivo crece. Se declara y se verifica el formato. |
| **L19** | **La etapa describe el avance del workflow, no un juicio institucional.** | `12_ESTIMACION_PROBABILIDAD` significa «el recorrido llegó hasta ahí», no «publicable». Las etapas 16 a 20 exigen dictamen, que no se emite. |
| **L20** | **Una fila sin unidad resuelta no recibe etapa.** | Sobre estas fuentes no ocurre (0 filas), pero el caso está cubierto y probado. |

---

## 4.1 Limitación de privacidad del entregable — declaración corregida

| ID | Limitación | Tratamiento |
|---|---|---|
| **L28** | **Los Excel exportados CONTIENEN datos personales.** Conservan las columnas `Doc.Profesor` y `Nombre Profesor` de la fuente. Medido: **21.304 filas** con documento y nombre, de 38.969 exportadas (54,7 %); **42.608 celdas** en total, porque las dos columnas describen a la misma persona. | El requisito exige **conservar los registros y los valores originales**: seudonimizar esas columnas rompería la correspondencia con la fuente y haría el archivo inútil para su propósito. La protección **no** consiste en transformar el archivo, sino en **impedir su publicación**. |

**Corrección de una declaración previa.** Una versión anterior de esta limitación acotaba el riesgo
al «historial de Git» y afirmaba que «en el estado actual no hay ninguno». **Era inexacta:** los dos
Excel están físicamente en el árbol de trabajo. Una versión anterior del docstring de
`r05_exportacion.py` llegaba a afirmar que «ningún nombre ni documento de docente llega al archivo de
salida», lo cual era **falso**. La auditoría adversarial de la implementación lo refutó con
evidencia, y la afirmación se retira en lugar de matizarse: una garantía de privacidad declarada y no
cumplida induce a confiar en un control que no existe.

**Protección aplicada, y verificable:**

| Medida | Estado |
|---|---|
| El archivo **no se versiona** | ✅ Excluido por regla que cubre la carpeta completa |
| Git **no lo rastrea** | ✅ Verificado con `git ls-files --error-unmatch` |
| La comprobación es una **puerta** | ✅ `verificar_no_publicado` informa `PASA` o `NO_CUMPLE` |
| La cifra se **mide**, no se declara | ✅ `contar_datos_personales` recorre todas las filas |
| El manifiesto **publica el conteo** | ✅ Campo `privacidad` con la medición |
| Artefactos derivados **sin datos personales** | ✅ Manifiestos, eventos e informes verificados |

**Distinción que la declaración respeta:** una cosa es «presente en disco» y otra «versionado en
Git». Los Excel están **presentes** y **no versionados**. Los artefactos derivados están **limpios**.

---

## 5. Limitaciones estadísticas

| ID | Limitación | Tratamiento |
|---|---|---|
| **L21** | **La línea base histórica no es directamente comparable.** | R01 publicó AUC 1,0 por un banco decidible por diseño; R02 usó particiones traslapadas. **No se usan como línea base de mejora.** |
| **L22** | **No se ejecutó el contraste de mejora contra una versión anterior del algoritmo.** | El motor de mejora recursiva está construido y probado, pero sin referencia calibrable el contraste no es concluyente. |
| **L23** | **Las cifras de integridad de R04 original no se reutilizan.** | Derivaron a tres generaciones (203/238/259). Se usan las de R03 y R04 reintento, verificadas al 100 %. |

---

## 6. Limitaciones del proceso

| ID | Limitación | Tratamiento |
|---|---|---|
| **L24** | **Dos cambios OpenSpec permanecen sin archivar.** | `r04-...` y `r05-human-institutional-validation`. Pertenecen al investigador y **no se modifican**. |
| **L25** | **Dos rondas comparten la etiqueta «R05».** | Discernimiento (este sprint) y validación humana. Se mantienen **calificadas** por decisión previa del investigador. |
| **L26** | **El portal no incorpora todavía el selector R01–R05.** | Pendiente de la ETAPA 6. Los resultados son consultables por archivo y por API. |
| **L27** | **El historial de Git puede contener Excel con datos personales.** | Se verificó que **en el estado actual no hay ninguno**, pero el historial no se reescribe sin autorización adicional expresa. |

---

## 7. Lo que NO se declara, y por qué

| Declaración | Motivo de no emitirla |
|---|---|
| `VALIDACION_HUMANA_REAL` | Sin evaluadores humanos autorizados (`DP-12`) |
| `VALIDACION_INSTITUCIONAL_REAL` | La fuente es una fotografía de la oferta, no un registro de uso |
| `INSTITUCIONALIZADO_VERIFICADO` | Exige evidencia institucional autorizada (`DP-11`): **no se emite** |
| `GENERALIZACION_EMPIRICA_ENTRE_DOMINIOS` | Sin segundo dominio real: solo generalidad estructural y funcional |
| `SUPERIORIDAD_DE_UN_FLUJO` | Sin diseño que permita atribuir la diferencia |
| `MEJORA_ACEPTADA` (del ciclo recursivo) | Sin evaluación reservada concluyente |

---

## 8. Lo que queda `NO_DISPONIBLE`

| Elemento | Motivo |
|---|---|
| Conjunto **Posgrado 2026-1S** | La fuente no contiene marca alguna de posgrado |
| Conjunto **Pregrado 2026-1E** | La fuente no contiene marca alguna de pregrado |
| **Nivel académico** de 4.030 unidades de 2026-1S | La evidencia no lo sostiene |
| **Evaluación humana** | Sin evaluadores autorizados |
| **Dictamen institucional** | Sin autoridad competente definida en la fuente |
| **Disposición final de publicación** | Decisión institucional no disponible |
| **Calibración PAV y CORP** de esta ronda | Sin referencia calibrable |

---

**Fin de las limitaciones.** Ninguna se declara como defecto subsanable por más tiempo: son
propiedades medidas de la fuente y del diseño experimental, y se informan como tales.
