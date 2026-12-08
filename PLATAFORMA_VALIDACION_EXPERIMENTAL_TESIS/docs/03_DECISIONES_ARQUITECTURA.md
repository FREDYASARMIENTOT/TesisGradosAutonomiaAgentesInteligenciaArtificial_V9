# 03 — Decisiones de arquitectura y hallazgos que las obligan

**Proyecto:** Plataforma de Validación Experimental de Tesis
**Fecha:** 2026-12-07
**Estado:** vigente
**Idioma:** es-CO

Este documento registra las decisiones estructurales y, sobre todo, **los
hallazgos verificados del reconocimiento de V8 que las obligan**. Ninguna
decisión aquí se toma «porque la tecnología es conocida»: cada una responde a
una tensión medida en el material de origen.

---

## 0. Procedencia de la evidencia

Todo lo que sigue proviene de dos reconocimientos de **solo lectura** sobre
`D:\Proyectos\TesisGradosAutonomiaAgentesInteligenciaArtificial_V8`
(metodológico y técnico). Las clasificaciones usadas son:

- `EXISTE_Y_VERIFICADO` — comprobado por lectura o ejecución.
- `EXISTE_REQUIERE_ADAPTACION` — existe pero no sirve tal cual.
- `NO_EXISTE` — verificado como ausente.
- `NO_SE_PUDO_VERIFICAR` — declarado explícitamente, no se asumió.

Nada de V8 fue modificado.

---

## 1. Hallazgo que cambia el diseño: H-01 — la tensión con el alcance declarado

**Hallazgo `EXISTE_Y_VERIFICADO`.**
El diseño rector de V8 contiene, por escrito, la justificación de **no**
construir lo que este proyecto construye:

> «**Interfaz gráfica, panel de operaciones, tablero** … Un panel no produce
> ninguna medida del rector §8»
> «**Base de datos productiva** … El volumen es de 90 trayectorias y 30
> registros. Archivos versionados con hash bastan y son más auditables.»
> — `05_Arquitectura\ARQUITECTURA.md:439-440`

Y el documento de revisión adversarial del director señala:

> «El trabajo experimental debe poder ejecutarse sin construir una plataforma
> nueva»
> — `Revision_Adversarial_Diseno_Experimental_DAO_15ene2027.docx`, §12

### Decisión D-01: la plataforma se construye como producto separado y declara la tensión

**Decisión.** Se construye la plataforma, pero (a) en un directorio propio y
aislado, (b) sin tocar V8, y (c) con la tensión declarada de forma visible en
`docs/11_LIMITACIONES_CONOCIDAS.md`.

**Razón.** El objetivo del usuario es explícito y prevalece. A la vez, ocultar
que el diseño rector desaconseja esta vía produciría un producto
metodológicamente deshonesto. La plataforma debe poder **demostrar** que reduce
el trabajo experimental, no solo afirmarlo.

**Consecuencia de diseño.** Se incorpora como principio no funcional que la
plataforma debe ser capaz de ejecutar el recorrido completo **sin servicios
externos** (RNF-014). Si la plataforma no puede correr en local sin red, agrava
la tensión en lugar de resolverla.

**Requiere intervención del investigador:** sí, es una decisión de alcance
académico, no técnica. Queda registrada como `D-01` y no bloquea la
construcción.

---

## 2. Hallazgo que cambia el diseño: H-02 — el banco de R03 era decidible por construcción

**Hallazgo `EXISTE_Y_VERIFICADO`.**
El informe adversarial R03 (758 líneas, veredicto `BLOQUEA`) demuestra que el
banco sintético de la ronda vigente es **decidible por construcción**:

> «cualquier firma da I(clase;firma)/H = 1,000 y discordancia = 0,0000»
> — `ADV-R03-03`

Y que la corrección aplicada seguía siendo incompleta, con una dependencia
**11 veces mayor** que la declarada:

> `I(clase;disponibles)=0,5115` vs `I(clase;fenotipo)=0,0452`
> — `ADV2-R03-01` (CRÍTICA)

### Decisión D-02: la decidibilidad se verifica como puerta, no como informe

**Decisión.** La comprobación de decidibilidad (información mutua normalizada,
pureza por masa, fracción de pares discordantes, ventaja sobre azar) es una
**puerta de aceptación bloqueante** integrada en el motor, no un análisis
posterior. Un banco que incumpla los umbrales declarados **no se congela**.

**Razón.** En V8 el defecto se detectó **después** de ejecutar y publicar
resultados. El coste de detectarlo antes es una función pura; el coste de
detectarlo después fue invalidar una ronda completa.

**Umbrales vinculantes adoptados** (de `CONTROLES_DEGENERACION_R03.json` y
`PLAN_R03.md`), parametrizables y versionados:

| Control | Umbral | Origen |
|---|---:|---|
| `I(clase;firma)/H_clase` | ≤ 0,60 | `CONTROLES_DEGENERACION_R03.json:109` |
| `pureza_media_por_masa` | ≤ 0,80 | `:114` |
| `fraccion_pares_discordantes` | ≥ 0,30 | `:119` |
| `exceso_sobre_azar` | ≤ 0,20 | `:123` |
| `I(clase;fenotipo∣evidencia)` | ≤ 0,05 bits | `INFORME_..._R03.md:391` |
| n por categoría en `TEST` | ≥ 30 | `PLAN_R03.md:100` |
| permutación de etiquetas | AUC real > p95 del nulo | `CONTROLES_DEGENERACION_R03.json:84-91` |

**Valor inicial de réplicas de permutación: 2.000**, como en R03. La
especificación del usuario mencionaba 200 como configuración inicial; se adopta
2.000 por ser el valor **realmente ejecutado y verificado** en la ronda vigente,
y se deja parametrizable. Queda registrado como desviación consciente respecto
del texto de la especificación.

---

## 3. Hallazgo que cambia el diseño: H-03 — la disjunción por `unidad_id` es falsa

**Hallazgo `EXISTE_Y_VERIFICADO`.**
`ADV-R03-02`: «La disjunción de particiones propuesta es falsa: fuga por
asignatura». TRAIN∩TEST compartía la mediana de **291 asignaturas**;
**49,6 % de TRAIN (1.272 unidades)** estaba contaminado.

### Decisión D-03: la partición se construye por componentes conectados, no por filas

**Decisión.** El motor de particiones agrupa unidades por **componentes
conectados** de un grafo de relaciones (asignatura, docente y otras claves
declaradas) y asigna el **grupo completo** a una sola partición. Se reportan
explícitamente las intersecciones de **todas** las claves, no solo `unidad_id`.

**Razón.** Es exactamente el requisito RF-085 y la advertencia de la sección 9
de la especificación. V8 confirma empíricamente que el error es real y costoso.

**Consecuencia dura.** Si los componentes son demasiado grandes para producir
cuatro particiones útiles, el sistema **bloquea** y emite informe, en lugar de
declarar independencia. Nunca se declara independencia por el solo hecho de que
las intersecciones de `unidad_id` sean cero.

---

## 4. Hallazgo que cambia el diseño: H-04 — datos personales en claro en la fuente

**Hallazgo `EXISTE_Y_VERIFICADO`.**
`RES_ECI_2026-1S_V1_diagnostico.xlsx` contiene **9.176 filas × 65 columnas** con
`nombre_estudiante`, `numero_documento`, `profesor` y `documento_profesor`
**sin redactar**. Verificado por lectura directa de valores.

El propio informe R03 documenta la causa raíz:

> `ADV-R03-01` (CRÍTICA): «Fuga de datos personales reales en artefactos de
> R03» — 17 nombres + 17 documentos de docentes UR sin seudonimizar.
> Causa raíz en `perfilar_fuente_2026_1S.py` (`ADV-R03-13`).

### Decisión D-04: la privacidad es una compuerta de escritura, no una revisión posterior

**Decisión.** Ningún artefacto derivado se escribe sin pasar por un verificador
de PII que **bloquea la escritura**. El perfilador de datos **no puede** emitir
valores literales de columnas clasificadas como personales o sensibles. Los
datos de demostración de la plataforma son **sintéticos y seudónimos por
construcción**.

**Razón.** En V8 la fuga ocurrió al **generar un perfil**, es decir, en el
camino más transitado del sistema. La defensa debe estar en la ruta de
escritura, no en una auditoría trimestral.

**Consecuencia.** Se incorpora un **caso positivo de control**: las pruebas
incluyen datos personales deliberados y verifican que el sistema **los bloquea**.
Una prueba que solo verifica ausencia no demuestra que el control funcione.

**Requiere intervención del investigador:** el uso de datos reales exige
autorización explícita. La plataforma arranca en modo `SYNTHETIC_ONLY` y no
habilita datos reales por defecto.

---

## 5. Hallazgo que cambia el diseño: H-05 — la quinta categoría es trivializable

**Hallazgo `EXISTE_Y_VERIFICADO`.** `ADV-R03-11`: la categoría
`INSTITUCIONALIZADO_VERIFICADO` es trivializable. `ADV-R03-08`: un predictor
constante alcanzaba **kappa binaria 1,0 coexistiendo con 204 discrepancias en
otras categorías**, porque la métrica excluía las categorías no binarias.

### Decisión D-05: ninguna métrica binaria se reporta sin su cobertura

**Decisión.** Toda métrica binaria viaja acompañada de un objeto `Cobertura`
con `n_total`, `n_evaluado`, `n_excluido`, `cobertura` y el desglose de
exclusiones por categoría. El motor **no puede** devolver un número sin esa
información: el contrato `ResultadoMetrica` la exige como campo obligatorio.

**Razón.** El defecto de ADV-R03-08 no fue un error de cálculo: fue un número
correcto presentado sin el contexto que lo volvía engañoso.

**Consecuencia.** `INSTITUCIONALIZADO_VERIFICADO` exige evidencia verificable de
uso real y autoridad competente. La compuerta del producto **impide** asignarla
solo porque el contenido parezca institucionalizable (patrón verificado en
`BATCH6\PRODUCTO\productor.py`, reutilizable).

---

## 6. Hallazgo que cambia el diseño: H-06 — V8 no tiene plataforma, y eso es una oportunidad

**Hallazgo `EXISTE_Y_VERIFICADO` (técnico).**

| Elemento | Estado en V8 |
|---|---|
| Backend / API / servidor | `NO_EXISTE` (0 coincidencias de fastapi/flask/uvicorn) |
| Frontend / build tooling | `NO_EXISTE` |
| Base de datos de aplicación | `NO_EXISTE` (solo SQLite efímero por corrida) |
| Autenticación / RBAC | `NO_EXISTE` |
| ORM / migraciones | `NO_EXISTE` (DDL embebido en scripts) |
| CI/CD, Docker, linting | `NO_EXISTE` (`08_QA\` está **vacío**) |
| Git | `NO_EXISTE` |
| Rutas absolutas incrustadas | **113** coincidencias en `.py` |
| `sys.path.insert` como import | `BATCH8_INTEGRACION\integracion.py:23-39` |
| Código | 315 `.py` / **72.365 líneas**, con duplicación masiva entre rondas |

Y a la vez, sí existe lógica algorítmica **verificada y reutilizable**:

| Componente | Estado | Evidencia |
|---|---|---|
| `06_Estadistica\scripts\estadistica_exacta.py` | `EXISTE_Y_VERIFICADO` — **ejecuté su verificador: 27 verificaciones OK, exit 0** | 958 líneas, 20 funciones públicas, sin scipy |
| `BATCH5\MODULO_PAV\pav.py` + `MODULO_CORP\corp.py` | `EXISTE_Y_VERIFICADO` | 30 pruebas propias |
| `BATCH7\AUDITOR\auditor.py` | `EXISTE_Y_VERIFICADO` | 19 pruebas, reglas A1–A8 |
| `BATCH3\PRIVACIDAD\servicio_cruce_identidad.py` | `EXISTE_Y_VERIFICADO` | HMAC-SHA256, 18 pruebas |
| `BATCH3\PRIVACIDAD\verificador_pii.py` | `EXISTE_Y_VERIFICADO` | 8 pruebas |
| `BATCH2\HITL\hitl.py` | `EXISTE_Y_VERIFICADO` | 1.162 líneas, log encadenado SHA-256 |
| `BATCH6\PRODUCTO\productor.py` | `EXISTE_Y_VERIFICADO` | 11 pruebas, compuerta de autoridad |
| `BATCH0\HASH\hash_canonico.py` | `EXISTE_Y_VERIFICADO` | 9 pruebas |

### Decisión D-06: reimplementación limpia, con contraste contra las referencias de V8

**Decisión.** El motor estadístico se implementa **limpio** en la plataforma,
pero se **contrasta numéricamente** contra los módulos verificados de V8 cuando
sea posible, y sus valores de referencia publicados (R, McNemar, Fisher,
Wilcoxon, Clopper-Pearson) se incorporan como pruebas.

**Razón.** Copiar módulos de V8 arrastraría 113 rutas absolutas, imports por
`sys.path` y duplicación. Reimplementar **sin contraste** desperdiciaría el
activo más valioso y verificable del proyecto. La ruta correcta es la tercera:
reimplementar con oráculo.

**Nota de honestidad.** `estadistica_exacta.py` reimplementa a mano lo que
`scipy` haría, decisión documentada en su cabecera (`:9-13`) porque el entorno
de V8 no tenía scipy. **El entorno actual sí tiene scipy 1.17.0**, por lo que en
esta plataforma esa restricción no aplica y puede usarse scipy como **segundo
oráculo independiente**.

---

## 7. Hallazgo que cambia el diseño: H-07 — no existe BATCH 9

**Hallazgo `EXISTE_Y_VERIFICADO`.** El lote máximo es `BATCH8_INTEGRACION`.
**BATCH 9 no existe** (tampoco BATCH4). Sólo existen una skill
`skill-rol-integracion-batch9-r03` y un inventario que declara su ausencia, con
3 filas y 0 coincidencias en la tabla `batch9_components`.

### Decisión D-07: no se declara ninguna integración inexistente

**Decisión.** Prohibido referirse a «BATCH 9» como componente existente. Toda
afirmación de integración en la documentación de esta plataforma debe apuntar a
un archivo real y verificable.

**Razón.** Es una instrucción explícita de la especificación (§14) y un riesgo
documental real ya materializado en V8.

---

## 8. Hallazgo que cambia el diseño: H-08 — el grafo de bloques de R03 tenía 644 bloques

**Hallazgo `EXISTE_Y_VERIFICADO`.** R03 usó `BLOQUEO_POR_ASIGNATURA_Y_DOCENTE`
con **644 bloques** sobre 1.544 unidades, semilla `20260103`, proporciones
60/15/15/10, y verificó **24 intersecciones = 0** (4 claves × 6 pares).

Sin embargo, persisten dos problemas declarados y **no resueltos**:

- `R-11 (CRÍTICA)`: `I(clase;fenotipo∣evidencia) = 0,5227 > 0,05`.
- **Pseudorreplicación**: 3,22 unidades por asignatura; los IC de
  Wilson/Clopper-Pearson suponen independencia y son demasiado estrechos.
- Discrepancia de `n` no reconciliada: 1.544 declarado vs 1.143 reportado.

### Decisión D-08: el bootstrap por grupos es la opción por defecto, no la excepción

**Decisión.** Cuando el diseño tenga agrupamiento declarado, los intervalos de
confianza se calculan por **bootstrap de grupos completos**. El bootstrap de
filas queda disponible pero emite advertencia explícita. `tamano_efectivo()`
reporta siempre nominal y efectivo.

**Razón.** El propio informe adversarial de V8 identificó la pseudorreplicación
como debilidad activa y no la corrigió. Incorporarla desde el diseño es más
barato que corregirla después.

---

## 9. Hallazgo que abre una decisión de datos: H-09 — cero resultados empíricos

**Hallazgo `EXISTE_Y_VERIFICADO`.** V8 tiene **0 resultados empíricos** por
diseño: el flujo humano no se ejecutó, no hay evaluadores humanos reales
(`R-02 CRÍTICA`), no hay `VERDAD_V1.csv`, no hay fiabilidades ni tasas base
empíricas, y el propio Excel de diagnóstico contiene la columna
`probabilidad_fiabilidad = "NO CALCULABLE — no existe juez ni p_declarada: el
experimento no se ejecutó"`.

### Decisión D-09: la plataforma arranca en modo sintético y no puede declarar validación humana

**Decisión.** El sistema diferencia explícitamente seis estados de evaluación y
**no permite** declarar validación humana cuando el número de evaluadores
humanos reales es cero. Los datos de demostración son sintéticos y están
marcados como tales de extremo a extremo.

**Razón.** Es la regla 6 de la especificación y refleja exactamente la realidad
verificada de V8.

**Requiere intervención del investigador:** nombrar evaluadores humanos reales
y autorizar datos reales son decisiones que la plataforma **no** puede tomar.

---

## 10. Decisión tecnológica (ADR resumido)

### Decisión D-10: Python 3.14 + FastAPI + SQLAlchemy + SQLite, frontend sin compilación

**Contexto.** El entorno verificado dispone de: Python **3.14.0**, FastAPI
0.129.1, SQLAlchemy 2.0.50, uvicorn 0.41.0, pydantic 2.12.5, numpy 2.4.2,
pandas 3.0.0, scikit-learn 1.8.0, scipy 1.17.0, pytest 9.0.3, matplotlib 3.10.8,
openpyxl 3.1.5, Jinja2 3.1.6. **Node v24.11.1 disponible; `pnpm` NO está
instalado.**

**Decisión.**

1. **Backend:** Python 3.14 + **FastAPI** + **uvicorn**. Razón: tipado con
   Pydantic en los contratos —que es exactamente lo que la especificación exige
   (§8, §19)—, OpenAPI automático para documentar los contratos API, y
   ejecución local sin infraestructura.
2. **Persistencia:** **SQLite** vía SQLAlchemy 2.0 con DDL versionado propio.
   Razón: RNF-014 exige demostración local sin servicios; la migración a
   PostgreSQL queda como ruta declarada, no como requisito.
3. **Motor estadístico:** numpy + scipy, como paquete **independiente** sin
   dependencias del dominio. Razón: RNF-006 exige separación estricta.
4. **Frontend:** HTML + CSS + JavaScript servido por el propio backend, **sin
   paso de compilación**. Razón: **`pnpm` no está instalado** y la
   especificación (§9) prohíbe introducir infraestructura sin necesidad
   demostrada. Un build de React exigiría instalar un gestor de paquetes
   ausente. Se cumple el requisito de interfaz operativa real sin esa
   dependencia.
5. **Pruebas:** **pytest**. Razón: sustituye al `unittest` de V8 y elimina los
   conteos hardcodeados de `verificar_todo.py:18-33`.
6. **Prohibido en la primera versión:** Docker, nube, base distribuida,
   colas externas. Razón: instrucción explícita §9 y RNF-014.

**Consecuencia verificable.** `pip install -r requirements.txt` + un comando
deben bastar para levantar la plataforma en Windows 11. Si eso no se cumple, la
decisión falla.

**Contraste con V8.** V8 fijaba `numpy 2.3.5` / `pandas 3.0.1` en un comentario
y no declaraba dependencias en ningún archivo. Esta plataforma declara
`requirements.txt` con versiones, cumpliendo RNF-005.

---

## 11. Resumen de decisiones

| ID | Decisión | Origen |
|---|---|---|
| D-01 | Producto separado; tensión de alcance declarada | H-01 |
| D-02 | Decidibilidad como puerta bloqueante | H-02 |
| D-03 | Particiones por componentes conectados | H-03 |
| D-04 | Privacidad como compuerta de escritura | H-04 |
| D-05 | Métrica binaria inseparable de su cobertura | H-05 |
| D-06 | Reimplementar con oráculo, no copiar | H-06 |
| D-07 | Prohibido declarar integraciones inexistentes (BATCH 9) | H-07 |
| D-08 | Bootstrap por grupos por defecto | H-08 |
| D-09 | Modo sintético; prohibido declarar validación humana sin humanos | H-09 |
| D-10 | Python + FastAPI + SQLite + frontend sin build | entorno verificado |

---

## 12. Decisiones que requieren al investigador

Estas **no** bloquean la construcción, pero la plataforma no puede tomarlas:

| ID | Decisión requerida |
|---|---|
| `REQ-01` | ¿Se autoriza el uso de datos reales? Con qué base de autorización. |
| `REQ-02` | Nombramiento de evaluadores humanos reales (A, B, adjudicador C). |
| `REQ-03` | Resolución de la tensión de alcance D-01 frente al director. |
| `REQ-04` | Rediseño del generador para resolver `R-11` (`I(clase;fenotipo∣evidencia)`). |
| `REQ-05` | Firma de las 8 decisiones D1–D8 pendientes en V8. |
| `REQ-06` | Reconciliación de la unidad de análisis (contradicciones C-17, C-18). |

La plataforma construye el **instrumento** para resolverlas; no las resuelve
por el investigador.
