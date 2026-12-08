# INFORME DE CREACIÓN DE SKILL — `discernimiento-institucional-recursivo`

**Proyecto:** `TesisGradosAutonomiaAgentesInteligenciaArtificial_V9`
**Skill creada:** `discernimiento-institucional-recursivo`
**Versión:** `1.0.0`
**Alcance de registro:** workspace V9 — **no global**
**Herramienta:** DSH Desktop (perfil `desktop`)
**Idioma:** español de Colombia (es-CO) · Política DSH-ES-GLOBAL-001
**Fecha (UTC-5):** 2026-12-08

---

## 1. Resumen ejecutivo

Se creó, registró y verificó una skill de workspace funcional que permite a DSH Desktop diseñar,
usar, evaluar y mejorar recursivamente el **ADI — ALGORITMO DE DISCERNIMIENTO INSTITUCIONAL** de la
tesis.

**El descubrimiento se verificó en vivo, no por simulación:** el catálogo de skills de la sesión se
reemplazó y la skill apareció en él con su descripción completa, y su cuerpo de instrucciones se
cargó por completo mediante el cargador de DSH Desktop.

| Elemento | Resultado |
|---|---|
| Nombre | `discernimiento-institucional-recursivo` |
| Versión | `1.0.0` |
| Ubicación | `V9\.agents\skills\discernimiento-institucional-recursivo\` |
| Mecanismo de descubrimiento | `@deepseek-ai/dsh-skill-filesystem`, rango **200** (`project-agents`) |
| Descubrimiento por DSH Desktop | **CONFIRMADO EN VIVO** |
| Instalación global | **NO** — ausente de `~/.dsh/skills` y `~/.agents/skills` |
| Archivos creados | **19** |
| Pruebas ejecutadas | 8 casos · **53/53 comprobaciones superadas** |
| Commits / push | **0** (restricción respetada) |

---

## 2. Nombre, versión y ubicación física

### 2.1 Ubicación canónica determinada por inspección

Se inspeccionó el mecanismo real de descubrimiento de la versión instalada de DSH Desktop
(`@deepseek-ai/dsh-skill-filesystem`) en lugar de suponer una estructura de carpetas.

**Raíces escaneadas por el proveedor, en orden de prioridad:**

| Rango | Origen | Ruta |
|---:|---|---|
| 100 | `project-dsh` | `<projectRoot>/.dsh/skills` |
| **200** | **`project-agents`** | **`<projectRoot>/.agents/skills`** |
| 300 | `custom` | `Config.customSkillDirs` |
| 400 | `user-dsh` | `<dshHome>/skills` |
| 500 | `user-agents` | `<agentsHome>/skills` |

**Decisión:** se usó **`.agents/skills` (rango 200)**. Justificación verificada:

1. **Ya existe en V9** y ya aloja las 7 skills de OpenSpec: es la ubicación establecida, y no se
   inventó ninguna estructura.
2. **Es una raíz de proyecto, no de usuario:** satisface la prohibición de instalar globalmente.
3. `.dsh/skills` (rango 100) **no existe** en V9; crearla habría introducido una segunda convención
   sin necesidad.

**Formato confirmado:** bundle de directorio `<name>/SKILL.md`. El proveedor descubre solo
`<root>/<name>/SKILL.md` y `<root>/<name>.md` (un nivel de profundidad). Los recursos del bundle
(`references/`, `templates/`, `tests/`) **no** se descubren como skills y se cargan bajo demanda: es
el comportamiento correcto para documentos de apoyo.

### 2.2 Archivos creados (19)

```
discernimiento-institucional-recursivo/
├── SKILL.md                                          22.753 bytes
├── references/                                       (9 documentos)
│   ├── LECCIONES_APRENDIDAS_R01_R04.md
│   ├── ARQUITECTURA_ALGORITMO_ADI.md
│   ├── MODELO_CONSTRUCCION_JUICIO.md
│   ├── PROTOCOLO_EVALUACION_HUMANA.md
│   ├── PROTOCOLO_EVALUACION_AGENTICA.md
│   ├── PROTOCOLO_HITL.md
│   ├── PROTOCOLO_PAV_CORP.md
│   ├── PROTOCOLO_BOOTSTRAP.md
│   └── PROTOCOLO_MEJORA_RECURSIVA.md
├── templates/                                        (8 plantillas)
│   ├── FICHA_EXPERIMENTO.md
│   ├── CONTRATO_DISCERNIMIENTO.json
│   ├── REGISTRO_EVIDENCIA.json
│   ├── REGISTRO_EJECUCION.json
│   ├── REGISTRO_INTERVENCION_HUMANA.json
│   ├── FICHA_VERSION_ALGORITMO.md
│   ├── INFORME_CORP.md
│   └── INFORME_AUDITORIA_ADVERSARIAL.md
└── tests/
    └── SKILL_ACCEPTANCE_TESTS.md
```

La estructura recomendada del encargo se adoptó **tal cual** porque resultó compatible con el
mecanismo real. **No se creó ningún archivo innecesario.**

### 2.3 Hashes de integridad (SHA-256)

| Archivo | SHA-256 |
|---|---|
| `SKILL.md` | `1F5680BE1FA763794CF48D876FD2B5CEC999394371F9B9B72E0C8C0DCCAF73D7` |
| `references/LECCIONES_APRENDIDAS_R01_R04.md` | `9FA67D77FD115A2461D8224B74A782B0CC160246CC20357D4A26E28D6D9B10D0` |
| `references/ARQUITECTURA_ALGORITMO_ADI.md` | `7572F49F1AB573AAB1D0956559CFF12DEE7C1C95E4C72C4EAC0E6A96C2996485` |
| `references/MODELO_CONSTRUCCION_JUICIO.md` | `FB35D54E2428E119419A2770D44AAE1C7FA6DE90045E451324C641ABD9D93BB9` |
| `references/PROTOCOLO_EVALUACION_HUMANA.md` | `B125F961CF447892A18C470A5606F5D939775EC92025AB0DE925C6A39ADEA484` |
| `references/PROTOCOLO_EVALUACION_AGENTICA.md` | `7D49FD4992814FE49038580AB736C0EE6119A843077966A8DD9DFAA3B7C9EC6C` |
| `references/PROTOCOLO_HITL.md` | `A3DC28201A229A47B26FBA5C491194F0B418932FDE93B894516123F8E6693919` |
| `references/PROTOCOLO_PAV_CORP.md` | `B8D2E64071C0E58E615E3497B5AA6B455021322BCC89DA176DC09BA5B20A5F8B` |
| `references/PROTOCOLO_BOOTSTRAP.md` | `7F6420286C0F282F4FB07389A73E23C90FC51B98F700A4FA989F4827DD1AD494` |
| `references/PROTOCOLO_MEJORA_RECURSIVA.md` | `6CF01BFFFDA95EEB8ED2295F082F5DFE68EB23DAE38787AC4DE40A11DA898E5C` |
| `templates/CONTRATO_DISCERNIMIENTO.json` | `EE919F8938C7959B5B9A49E1957509746F4428D66C3DBFB78F81DA0A13A64DE3` |
| `templates/REGISTRO_EVIDENCIA.json` | `651A52DD770985B961A30C006ED09058060224B13BA3BF813EC62F78D4B6446B` |
| `templates/REGISTRO_EJECUCION.json` | `111FDFB648E706AE8DABDDEA589EF2371044183B9253B61117C1907F9B47C983` |
| `templates/REGISTRO_INTERVENCION_HUMANA.json` | `DFC822897890266C02E8A9D4B13AE076ADFC19FF30BF0089908C6C9A5C60025C` |
| `templates/FICHA_EXPERIMENTO.md` | `4E5FC6AF48C959CE438361B1597050A4A07AC7C963317DA7E46371B003B2CAE5` |
| `templates/FICHA_VERSION_ALGORITMO.md` | `E08803E124517BAC797CCB5E76433145DBC7C3E58EB509880E6B600559CFBA7C` |
| `templates/INFORME_CORP.md` | `BB7E14E3929309859D43E9F19DCA717360946CE8F456334F883F83050180858B` |
| `templates/INFORME_AUDITORIA_ADVERSARIAL.md` | `238A71A3BF090BAC9F44D58889B3272C5635829C3E0356D08B0D7BFA9F2B7CFE` |
| `tests/SKILL_ACCEPTANCE_TESTS.md` | `48B669CC5AFE7F56471AC376C1E06B198455A00D6E6E7B6AC4D99166415D4394` |

---

## 3. Confirmación de descubrimiento por DSH Desktop

### 3.1 Procedimiento de verificación

Se realizó **verificación en vivo**, no simulación:

1. Se creó la skill en la raíz de proyecto de V9.
2. Se cambió el directorio de trabajo de la sesión a V9, porque el descubrimiento usa el
   **directorio de trabajo de la sesión**.
3. El proveedor detectó el nuevo bundle e **invalidó el catálogo**.
4. DSH Desktop **reemplazó el catálogo de skills de la sesión**.
5. Se cargó la skill con el cargador `skill`.

### 3.2 Evidencia observada

| Comprobación | Evidencia |
|---|---|
| Aparece en el catálogo | Sí — `<available_skills>` de la sesión incluye `discernimiento-institucional-recursivo` |
| La descripción se muestra correctamente | **454 caracteres**, por debajo del tope de 500 del catálogo |
| Carga las instrucciones | `<skill_content>` con el cuerpo completo (22.753 bytes) |
| Base de recursos resuelta | `Base directory for this skill: D:\Proyectos\...\discernimiento-institucional-recursivo` |
| Referencias consultables | **9/9** rutas `references/*` resuelven desde el directorio base |
| No global | Ausente de `~/.dsh/skills` y `~/.agents/skills` |

### 3.3 Hallazgo relevante sobre el alcance del descubrimiento

**El descubrimiento depende del directorio de trabajo de la sesión, no solo de la ubicación del
archivo.** La sesión inició en V8 —que **no tiene `.git`**— y por tanto no resolvía `projectRoot` a
V9. La skill existía en disco pero **no aparecía en el catálogo**.

Esto significa que, para que DSH Desktop descubra esta skill, **la sesión debe trabajar en V9**. Es
una propiedad del mecanismo instalado, no un defecto de la skill, y queda registrada para el
investigador.

### 3.4 Validación técnica del frontmatter

Se validó con el **parser YAML real** de la instalación y contra la **gramática de nombres del
proveedor** (`^[a-z0-9]+(?:-[a-z0-9]+)*$`), no por inspección visual:

| Comprobación | Resultado |
|---|---|
| Frontmatter delimitado por `---` | Válido |
| `name` presente y kebab-case | `discernimiento-institucional-recursivo` — **válido** |
| `description` presente | **454 caracteres** |
| `whenToUse` presente | 506 caracteres (metadato de proveedor, no se renderiza) |
| `metadata.version` | `1.0.0` |
| Campos de invocación | Omitidos a propósito → el modelo **sí** puede invocarla |
| Parseo YAML | **OK** |

### 3.5 Defecto detectado y corregido

| # | Defecto | Cómo se detectó | Corrección |
|---|---|---|---|
| D-1 | La `description` tenía **579 caracteres** y superaba el tope de **500** del catálogo, por lo que se habría **truncado** en el catálogo del modelo, debilitando la activación | Medición con el parser YAML real | Reducida a **454 caracteres** conservando todas las señales de enrutamiento |

> Este defecto es exactamente del tipo que la propia skill previene: una afirmación («la skill se
> activa correctamente») que no se había **medido**. Se registra por honestidad metodológica.

---

## 4. Principios metodológicos incorporados

La skill incorpora los siguientes principios, cada uno derivado de un **defecto real medido** en
R01–R04 y convertido en **puerta verificable**:

| # | Principio | Defecto de origen |
|---|---|---|
| 1 | **Privacidad antes del perfilamiento y antes de entregar datos a agentes** | Nombres y documentos expuestos; perfiladores regenerando datos personales |
| 2 | **La ausencia de dato no es evidencia negativa** | Entre 40,3 % y 60,9 % de unidades sin docente tratadas como incumplimiento |
| 3 | **Independencia real de unidades** | Componente conectado de 1.603 unidades (37,51 %) degradando el tamaño efectivo |
| 4 | **Referencia no circular** | Banco decidible por construcción (225 firmas → 1 etiqueta); AUC 1,0000 |
| 5 | **No simular personas reales** | Simulaciones de Secretaría Académica y Registro y Control |
| 6 | **Discriminación ≠ calibración** | La escalera PAV no preserva el AUC |
| 7 | **PAV solo con TRAIN, sin reajuste** | Riesgo de fuga entre particiones |
| 8 | **Línea base de la constante trivial** | ECE de 0,0175 no acreditaba calibración: la constante obtenía 0,0082 |
| 9 | **Detección de calibrador degenerado** | AUC 0,5000 publicado como «resultado negativo genuino» cuando era colapso del PAV (señal cruda: 0,364716) |
| 10 | **Bootstrap agrupado y trazable** | Semilla y unidad de remuestreo `NO_DOCUMENTADO` en varias rondas |
| 11 | **El bootstrap no es validación externa** | Intervalos presentados como evidencia de generalización |
| 12 | **Evidencia sobre afirmación** | Una prueba era literalmente `return True`; mutante tautológico |
| 13 | **Un hallazgo se cierra con prueba independiente** | Correcciones declaradas sin verificación |
| 14 | **Generalidad estructural ≠ generalización empírica** | Sin segundo dominio real autorizado |
| 15 | **Declaraciones prohibidas** | `VALIDACION_HUMANA_REAL` con 0 evaluadores reales en las cinco rondas |

**Cifra de validación humana real en R01–R04: 0 evaluadores.** La skill preserva
`EVALUACION_HUMANA_NO_DISPONIBLE` y **no fabrica** validación humana ni institucional.

---

## 5. Pruebas ejecutadas y resultados

Las pruebas se ejecutaron como **aserciones programáticas** sobre los archivos reales de la skill,
con escenarios ficticios y **no identificables**. Resultado global: **53/53 superadas**.

| Caso | Escenario | Comprobaciones | Resultado |
|---|---|---:|---|
| 1 | Evidencia suficiente | 7/7 | `PASA` |
| 2 | Evidencias contradictorias | 5/5 | `PASA` |
| 3 | Evidencia insuficiente | 5/5 | `PASA` |
| 4 | Predicción sobreconfiada | 5/5 | `PASA` |
| 5 | Mejora estadística que compromete trazabilidad | 6/6 | `PASA` |
| 6 | Intervención humana y adjudicación | 6/6 | `PASA` |
| 7 | Privacidad | 6/6 | `PASA` |
| 8 | Generalización: núcleo sin perfil académico | 6/6 | `PASA` |
| R | Registro y descubrimiento (R.1–R.10) | 10 | `PASA` |

Del total, **53 comprobaciones** se ejecutaron y pasaron. Durante la ejecución se detectó **1 fallo
real** (D-1, §3.5) y **1 fallo espurio** de una aserción de prueba sensible a mayúsculas, que se
corrigió en la prueba —no en la skill— porque el contenido de la skill era correcto.

### 5.1 Alcance real de estas pruebas — declaración de honestidad

**Estas pruebas verifican que la skill ENSEÑA Y EXIGE los comportamientos correctos**: que su
contrato, sus plantillas y sus protocolos contienen las reglas, los estados y las prohibiciones
requeridas.

**Estas pruebas NO verifican** que el motor del ADI, al ejecutarse sobre datos reales, se comporte
así. El motor no está implementado (`configs/` vacío; Sprint 02 propuesto y **no implementado**).
Por tanto:

- La verificación es de **contenido normativo y de activación**, no de **comportamiento en
  ejecución**.
- **No se declara validación del algoritmo sobre datos reales.**
- Las pruebas de mutante están **especificadas** en `tests/SKILL_ACCEPTANCE_TESTS.md` y hoy son
  `NO_EJECUTADA`: deben ejecutarse cuando exista el motor.

---

## 6. Verificación de registro, integridad y no interferencia

| # | Verificación | Resultado |
|---|---|---|
| 1 | Ubicación correcta en el workspace | ✅ `.agents/skills/discernimiento-institucional-recursivo/` |
| 2 | DSH Desktop puede descubrirla | ✅ Confirmado en vivo |
| 3 | Su descripción aparece correctamente | ✅ 454 caracteres, sin truncar |
| 4 | Un caso de prueba la activa por su finalidad | ✅ Activada por su descripción |
| 5 | Carga las instrucciones principales | ✅ Cuerpo completo en `<skill_content>` |
| 6 | Puede consultar los documentos de referencia | ✅ 9/9 rutas resuelven |
| 7 | **No instalada globalmente** | ✅ Ausente en `~/.dsh/skills` y `~/.agents/skills` |
| 8 | No se modificaron datos experimentales | ✅ Ninguna escritura fuera de la skill |
| 9 | No se alteraron skills preexistentes | ✅ 7/7 hashes intactos |
| 10 | Versión registrada | ✅ `metadata.version: 1.0.0` |

### 6.1 Sobre las modificaciones concurrentes en V9

Durante la sesión, `git status` de V9 muestra modificaciones **ajenas a este trabajo**: un proceso
concurrente está implementando el **Sprint 02 / R05** (`engines/discernment/mejora_recursiva.py`,
`tests/discernment/test_mejora_recursiva.py`, `ESTADO_AVANCE_R05.md`, con **777 pruebas pasando**).

**Este trabajo no produjo ninguna de esas modificaciones.** Se verificó por marca temporal y por
contenido: los archivos aparecieron desde una sesión paralela que trabaja en R05. Se declara aquí
para que el investigador no atribuya esos cambios a la creación de la skill, y porque constituye una
**carrera de escritura** que conviene coordinar.

### 6.2 Restricciones respetadas

- ✅ No se creó V10 ni otro repositorio.
- ✅ No se modificaron R01–R04.
- ✅ No se ejecutaron experimentos nuevos.
- ✅ No se alteraron datos fuente.
- ✅ No se modificó la bóveda.
- ✅ No se inventaron validaciones humanas.
- ✅ No se modificaron contratos históricos.
- ✅ **No se instaló la skill globalmente.**
- ✅ No se hicieron commits ni push.
- ✅ No se sobrescribió ninguna skill anterior.

---

## 7. Limitaciones

1. **El motor del ADI no está implementado.** `configs/` está vacío y el Sprint 02 está propuesto y
   no implementado. La skill **orienta y gobierna**; no ejecuta el algoritmo sobre datos reales.
2. **La verificación es normativa, no conductual.** Se verificó que la skill exige lo correcto, no
   que el sistema lo haga.
3. **El descubrimiento exige trabajar en V9.** Desde una sesión anclada a V8, la skill no aparece
   (§3.3).
4. **Sin evaluadores humanos reales.** Persiste `EVALUACION_HUMANA_NO_DISPONIBLE`; la skill preserva
   ese estado y no lo sustituye.
5. **Sin segundo dominio institucional real.** Solo se puede declarar generalidad **estructural**,
   nunca generalización empírica.
6. **`whenToUse` no se renderiza** en el catálogo del modelo (limitación del proveedor): el
   enrutamiento depende de la `description`, que por eso se optimizó.
7. **Los cuerpos de skill no se versionan** en el proveedor: ediciones posteriores del cuerpo no
   avisan al modelo. El versionado se lleva en `metadata.version` y en este informe.

---

## 8. Ejemplo de invocación

### 8.1 Invocación explícita por el usuario

```
/discernimiento-institucional-recursivo
Diseña el algoritmo de discernimiento institucional para evaluar
la oferta académica del periodo 2026-1S usando el núcleo general
más un perfil de dominio.
```

### 8.2 Activación automática por descripción

El usuario escribe, sin nombrar la skill:

```
Necesito separar el núcleo general del perfil de oferta académica y
demostrar que el núcleo se ejecuta sin cargar el perfil universitario.
```

El modelo reconoce la coincidencia con la descripción y **carga la skill antes de actuar**.

### 8.3 Ejemplos por finalidad

| Petición del usuario | Qué activa |
|---|---|
| «Calibra las probabilidades con PAV y evalúa con CORP» | `references/PROTOCOLO_PAV_CORP.md` |
| «Audita estos resultados y busca defectos» | §13 + `templates/INFORME_AUDITORIA_ADVERSARIAL.md` |
| «Propón una mejora al algoritmo» | §11 + `references/PROTOCOLO_MEJORA_RECURSIVA.md` |
| «Registra la intervención de un evaluador humano» | `references/PROTOCOLO_HITL.md` |
| «Adapta el algoritmo a otro dominio institucional» | §5 + `references/ARQUITECTURA_ALGORITMO_ADI.md` |

### 8.4 Cómo consultar los documentos de referencia

Al cargarse, DSH Desktop informa el directorio base. Las rutas relativas del `SKILL.md` se resuelven
contra él:

```
D:\Proyectos\TesisGradosAutonomiaAgentesInteligenciaArtificial_V9\.agents\skills\discernimiento-institucional-recursivo\
```

---

## 9. Evolución prevista de la skill

La skill puede evolucionar mediante **versiones nuevas y cambios documentados**, sin reemplazar la
1.0.0:

1. **Al implementarse el Sprint 02 / R05**, sustituir las pruebas normativas por pruebas de
   comportamiento sobre el motor real.
2. **Ejecutar las pruebas de mutante** hoy `NO_EJECUTADA`.
3. **Registrar el resultado de la primera aplicación real** y, si procede, publicar la 1.1.0 con las
   lecciones medidas.
4. **Si aparece una skill homónima**, inspeccionarla antes de ampliar o versionar, conservando su
   contenido previo y registrando los cambios (no se encontró ninguna en esta creación).

---

## 10. Confirmaciones finales

| Declaración | Estado |
|---|---|
| Skill de workspace funcional y reutilizable | **CONFIRMADA** |
| Descubierta por DSH Desktop | **CONFIRMADA EN VIVO** |
| Instrucciones y referencias cargables | **CONFIRMADA** |
| **NO instalada globalmente** | **CONFIRMADA** |
| Skills preexistentes intactas | **CONFIRMADA** (7/7 hashes) |
| Datos experimentales sin modificar | **CONFIRMADA** |
| Commits y push | **0** |
| Validación del algoritmo sobre datos reales | **NO DECLARADA** — el motor no está implementado |
| Generalización empírica entre dominios | **NO DECLARADA** — sin segundo dominio real |
| Simulación confundida con validación humana real | **EVITADA** — se preserva `EVALUACION_HUMANA_NO_DISPONIBLE` |

**Fin del informe.**
