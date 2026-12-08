# 11 — Limitaciones conocidas

**Proyecto:** Plataforma de Validación Experimental de Tesis
**Versión:** 0.1.0
**Fecha:** 2026-12-07

Este documento declara **lo que la plataforma no puede hacer, no hace o hace con
reservas**. Se escribe antes que las conclusiones a propósito: un instrumento
cuyos límites no están declarados produce hallazgos que no se sostienen.

---

## 1. Limitación estructural: la tensión de alcance (D-01)

**El diseño rector del proyecto de origen desaconseja construir esta plataforma.**

El documento `05_Arquitectura\ARQUITECTURA.md:439-440` de V8 excluye
explícitamente de su alcance la «interfaz gráfica, panel de operaciones,
tablero», con el argumento de que «un panel no produce ninguna medida»; y la
revisión adversarial del director
(`Revision_Adversarial_Diseno_Experimental_DAO_15ene2027.docx`, §12) señala que
«el trabajo experimental debe poder ejecutarse sin construir una plataforma
nueva».

**Qué significa esto para el uso de la plataforma.** La plataforma debe
**demostrar** que reduce el trabajo experimental, no afirmarlo. Si no lo
demuestra, la tensión no está resuelta y el instrumento es un costo, no un
aporte.

**Estado:** `REQUIERE_DECISION_DEL_INVESTIGADOR` (`REQ-03`). No es un defecto
técnico; es una decisión de alcance académico.

---

## 2. Limitaciones de datos

### 2.1 No hay resultados empíricos

La plataforma, en su versión 0.1.0, **no contiene ni produce resultados
empíricos**. Todos los datos de demostración son sintéticos y seudónimos.

| Aspecto | Estado |
|---|---|
| Evaluadores humanos reales | **0** |
| Datos personales reales usados | **Ninguno** (modo `SYNTHETIC_ONLY`) |
| Validación humana declarada | **Imposible** (bloqueada por G-10, G-16, G-21) |
| Autorización de datos reales | `REQUIERE_DECISION_DEL_INVESTIGADOR` (`REQ-01`) |

**Consecuencia dura:** ninguna afirmación de la plataforma puede presentarse
como hallazgo científico sobre el fenómeno real. La quinta categoría del
protocolo (`INSTITUCIONALIZADO_VERIFICADO`) **no aparece** en un banco
sintético; se sustituye por `SINTETICO_NO_INSTITUCIONAL` para que la confusión
sea imposible.

### 2.2 Datos personales en la fuente de V8

`RES_ECI_2026-1S_V1_diagnostico.xlsx` contiene **9.176 filas × 65 columnas** con
nombres de estudiantes, números de documento y datos de docentes **sin
redactar**. Es un riesgo de privacidad **mayor** que el ya remediado en V8
(`ADV-R03-01`).

**Estado:** `REQUIERE_DECISION_DEL_INVESTIGADOR`. La plataforma no lo usa y no
lo cargará sin autorización explícita.

### 2.3 El banco sintético es deliberadamente independiente

El generador produce una referencia **estadísticamente independiente del
fenotipo observable**, y verifica esa independencia antes de devolver el banco.
Eso es correcto metodológicamente, pero implica que:

- El banco **no reproduce** la estructura de dependencia de datos reales.
- Un AUC cercano a 0,45 en la demostración **no es un defecto**: es la
  consecuencia esperada de un banco sin señal inducida y de un ejecutor
  simulado con parámetros arbitrarios.
- Las cifras de la demostración **no son estimaciones** de nada.

---

## 3. Limitaciones del motor estadístico

### 3.1 La corrección de sesgo de la información mutua condicional es por permutación

`informacion_mutua_condicional_corregida` descuenta el sesgo de muestra finita
estimando por permutación. Es una corrección **empírica**, no una fórmula
cerrada. Con pocos estratos o pocas observaciones por estrato, la estimación del
sesgo es ruidosa.

**Sin esta corrección el control sería inservible:** con el estimador directo,
datos independientes por construcción daban 0,30–1,03 bits donde el protocolo
exige ≤ 0,05, es decir, **habría bloqueado todo banco válido**. El defecto se
detectó construyendo la plataforma y está documentado en
`tests/adversarial/test_controles.py::TestCorreccionDeSesgo`.

### 3.2 El bootstrap por grupos es conservador

`tamano_efectivo()` reporta el tamaño efectivo como el **número de grupos
distintos**, no como una estimación de un modelo de efectos aleatorios. Es
deliberadamente conservador: sobreestima la pérdida de información. Un
intervalo de confianza amplio puede reflejar esta elección y no sólo la
incertidumbre real.

### 3.3 No se generan figuras

Las tablas del diagrama de confiabilidad son reproducibles y se devuelven por
API. **No se generan archivos PNG.** `matplotlib` está disponible en el entorno
pero no se ha integrado. Un informe con figuras requiere ese paso, que no está
hecho.

### 3.4 La agregación bayesiana supone independencia condicional

`agregar_bayes` multiplica razones de verosimilitud, lo que **supone** que las
señales son condicionalmente independientes. Cuando las fases comparten
evidencia —lo habitual— las señales están correlacionadas y el posterior resulta
sobreconfiado. La suposición se declara en la fórmula y en las advertencias, pero
**la plataforma no la verifica automáticamente**.

---

## 4. Limitaciones de la validación adversarial

### 4.1 Un control que no falla no es un control

Los controles se prueban con **casos positivos de fallo**: se construye un banco
deliberadamente decidible y se verifica que el control lo bloquea. Aun así:

| Control | Límite de lo que garantiza |
|---|---|
| Decidibilidad | Detecta dependencia firma-clase. No detecta dependencia por una variable no declarada como firma. |
| Circularidad | Depende de que «fenotipo» y «evidencia» estén correctamente identificados en los datos. Si la clasificación es errónea, el control mide otra cosa. |
| Fuga entre particiones | Sólo verifica las claves de bloqueo **declaradas**. Una entidad relacionada no declarada no se detecta. |
| Privacidad | Detecta por clasificación declarada y por patrón. Un dato personal atípico que no coincida con ningún patrón ni columna clasificada puede pasar. |
| Degeneración | Emite alertas; **no corrige nada**. Una alerta ignorada no protege. |

### 4.2 La detección de PII por patrón tiene falsos positivos y negativos

El detector marca cadenas de 6 a 10 dígitos en columnas cuyo nombre sugiere
identificación. Es deliberadamente agresivo porque la fuga real del proyecto de
origen ocurrió en una columna **no clasificada**. Eso implica que puede marcar
como sospechoso un valor legítimo; el sistema bloquea la escritura, no la
corrige en silencio.

### 4.3 La inmutabilidad depende del motor

Los disparadores append-only son de SQLite. **Migrar a otro motor exige
reimplementarlos** y volver a verificar que rechazan `UPDATE` y `DELETE`
(`verificar_append_only` sirve para eso). Sin esa verificación, «append-only»
sería una intención documentada, no una propiedad del sistema.

---

## 5. Limitaciones de seguridad

### 5.1 No hay autenticación ni autorización

`NO_IMPLEMENTADO`. La plataforma corre localmente en un solo puesto y no
distingue usuarios.

**Esto es bloqueante para cualquier despliegue en red.** Los doce actores de la
sección 5 de la especificación (investigador principal, curador, evaluadores A,
B y C, auditor adversarial…) **no están implementados como control de acceso**.

En particular, la restricción de que *un agente no puede aprobar su propia
evaluación adversarial* y de que *el adjudicador no puede intervenir antes de
que existan votos independientes* está garantizada por lógica de dominio
(probada), **no** por control de acceso. Un usuario con acceso directo a la API
puede invocar cualquier operación.

### 5.2 No hay cifrado en reposo

La base de datos SQLite no está cifrada. La seudonimización protege los
identificadores en los artefactos derivados, pero **quien tenga el archivo de
base de datos puede leerlo entero**.

### 5.3 La llave de seudonimización no tiene gestión de ciclo de vida

`ServicioSeudonimizacion.generar()` produce la llave con `os.urandom(32)`, pero
**no hay almacén de secretos, rotación ni respaldo**. Perder la llave impide
vincular tokens; filtrarla permite revertir la seudonimización por fuerza bruta
sobre el espacio de documentos.

### 5.4 Sin autenticación, la auditoría no atribuye responsabilidad

La cadena de auditoría registra `actor` como texto libre. Sin autenticación, ese
campo **no es verificable**: cualquiera puede declarar ser otro.

---

## 6. Limitaciones funcionales declaradas

| Funcionalidad | Estado | Consecuencia práctica |
|---|---|---|
| Cargar datos reales desde CSV/XLSX | No implementado | Sólo se pueden generar bancos sintéticos |
| Editar el flujo arrastrando nodos | No implementado | El flujo se define por datos; el lienzo es informativo |
| Exportar a DOCX/PDF | No implementado | El documento se obtiene en Markdown |
| Generar figuras PNG | No implementado | Sólo tablas |
| MCP / A2A | Declarativo | La interoperabilidad se declara, no se ejecuta |
| Comparar más de dos flujos a la vez | No implementado | Contraste por pares |
| Detectar fortalezas por tipo de caso | No implementado | Sólo métricas agregadas |
| Autenticación / RBAC | No implementado | Ver §5.1 |
| Retención y eliminación de datos | No implementado | No hay política aplicada |
| Deriva objetivos específicos y justificación | No implementado | El documento cubre 5 de las 13 secciones |

---

## 7. Limitaciones metodológicas heredadas del proyecto de origen

La plataforma **mitiga** los defectos verificados en V8, pero no puede resolver
las decisiones que le corresponden al investigador:

| Asunto heredado | Estado en V8 | Qué hace la plataforma |
|---|---|---|
| `R-11`: `I(clase;fenotipo∣evidencia) = 0,5227 > 0,05` | CRÍTICA abierta | La bloquea como puerta; **no la resuelve** (`REQ-04`) |
| Contradicciones C-17/C-18 sobre la unidad de análisis | Sin resolver | Exige declararla antes de avanzar (G-02); **no elige por el investigador** |
| Ocho decisiones D1–D8 sin firma | Bloquean la ejecución | Registra el estado; **no firma** (`REQ-05`) |
| Pseudorreplicación (3,22 unidades/asignatura) | Declarada, no corregida | Bootstrap por grupos por defecto (D-08) |
| Cero evaluadores humanos reales | `R-02` CRÍTICA | Impide declarar validación humana (`REQ-02`) |
| BATCH 9 inexistente | Declarado como ausente | Prohibido referirse a él como existente (D-07) |
| Discrepancia de `n` no reconciliada (1.544 vs 1.143) | Sin reconciliar | Reporta cobertura explícita; **no reconcilia** |

---

## 8. Lo que la plataforma NO puede decidir

Estas decisiones son del investigador y ninguna lógica las puede sustituir:

| ID | Decisión | Por qué no puede automatizarse |
|---|---|---|
| `REQ-01` | Autorizar el uso de datos reales | Requiere base legal y responsabilidad institucional |
| `REQ-02` | Nombrar evaluadores humanos reales | La plataforma no puede fabricar personas |
| `REQ-03` | Resolver la tensión de alcance D-01 | Decisión académica frente al director |
| `REQ-04` | Rediseñar el generador de la referencia | Requiere juicio metodológico sobre el fenómeno |
| `REQ-05` | Firmar las decisiones D1–D8 de V8 | Autoridad del investigador |
| `REQ-06` | Reconciliar la unidad de análisis | Definición científica del objeto de estudio |

**La plataforma construye el instrumento para resolverlas; no las resuelve.**

---

## 9. Cómo reportar una limitación no declarada

Si al usar la plataforma se descubre un comportamiento que contradice este
documento, el hallazgo debe registrarse como un hallazgo adversarial con:

1. Código y severidad.
2. Evidencia reproducible (comando, entrada, salida).
3. Ubicación en el código.
4. Riesgo.
5. Corrección propuesta.
6. Prueba de aceptación que demuestre la corrección.

El formato es el que usa `engines/adversarial/controls.py:Hallazgo`, y existe
porque en el proyecto de origen los defectos graves se detectaron **después** de
publicar resultados, no antes.
