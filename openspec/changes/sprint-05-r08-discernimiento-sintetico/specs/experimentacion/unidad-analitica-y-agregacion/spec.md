# Delta — unidad-analitica-y-agregacion

**Capacidad nueva.** Añadida por el change `sprint-05-r08-discernimiento-sintetico`.

---

## ADDED Requirements

### Requirement: La unidad analítica se construye desde registros de origen

El sistema SHALL construir la unidad analítica `u_i = (periodo, id_asignatura_sintetico,
grupo_sintetico)` consolidando registros de origen, y NO SHALL partir de una tabla ya agregada.

La clave compuesta SHALL ser inequívoca, estable durante toda la ejecución y verificable.

#### Scenario: La clave de unidad es única y estable

- **DADO** el conjunto de unidades consolidadas
- **CUANDO** se verifica la unicidad de la clave compuesta
- **ENTONCES** no existe ninguna clave duplicada y la verificación se publica

#### Scenario: Registros de origen de diez tipos

- **DADO** el mundo sintético
- **CUANDO** se enumera el origen de los registros
- **ENTONCES** existen registros de catálogo, grupos, oferta, capacidad, programación, asignación
  docente, espacios, requisitos curriculares, reglas y eventos

### Requirement: Cada registro de origen declara su procedencia

El sistema SHALL conservar en cada registro de origen: `registro_origen_id`, `tipo_fuente`,
`unidad_analisis_id` cuando aplique, `clave_natural_fuente`, `fecha_disponibilidad`,
`fecha_registro`, `valor`, `estado_evidencia`, `procedencia`, `hash_registro` y `version_fuente`.

#### Scenario: Ningún registro carece de procedencia

- **DADO** el conjunto de registros de origen
- **CUANDO** se verifica la completitud de los campos de procedencia
- **ENTONCES** todo registro declara fuente, fecha y hash

### Requirement: El agregador trata duplicados y multiplicidad de forma verificable

El módulo `R08_UNIT_AGGREGATOR` SHALL identificar duplicados exactos y semánticos, agrupar por la
clave de unidad, separar atributos únicos de multivaluados, conservar la cantidad de registros
originales y las fuentes de cada atributo, detectar contradicciones entre fuentes y registrar las
reglas de consolidación aplicadas.

El agregador NO SHALL eliminar filas originales.

#### Scenario: Los duplicados se cuentan, no se borran en silencio

- **DADO** un conjunto con duplicados exactos y semánticos
- **CUANDO** se ejecuta la agregación
- **ENTONCES** se publican `n_duplicados_exactos` y `n_duplicados_semanticos` y el número de
  registros originales se conserva

#### Scenario: Las contradicciones entre fuentes se detectan

- **DADO** dos registros de fuentes distintas que declaran valores incompatibles para la misma
  unidad
- **CUANDO** se consolida la unidad
- **ENTONCES** la contradicción se registra y `n_contradicciones` la refleja

### Requirement: La ausencia de dato permanece ausente

El agregador NO SHALL sustituir valores desconocidos por cero, promedio ni valor inferido.

Los valores ausentes SHALL permanecer ausentes y contarse en `n_campos_ausentes`.

#### Scenario: Un campo ausente no se convierte en cero

- **DADO** una unidad cuyo registro de origen no informa un campo
- **CUANDO** se consolida la unidad
- **ENTONCES** el campo permanece ausente y se contabiliza como ausente

### Requirement: La unidad consolidada conserva su linaje

La tabla de unidades consolidadas SHALL conservar al menos: `n_registros_origen`, `n_fuentes`,
`n_docentes_asignados`, `n_eventos`, `n_evidencias`, `n_contradicciones`, `n_campos_ausentes`,
`registros_agrupados`, `regla_agrupacion_aplicada` y `hash_unidad_consolidada`.

#### Scenario: Toda unidad consolidada es verificable

- **DADO** una unidad consolidada
- **CUANDO** se inspecciona su registro
- **ENTONCES** declara cuántos registros la originaron, de cuántas fuentes, con qué regla y con
  qué hash

### Requirement: La relación unidad–docente se conserva como relación

Cuando una unidad tenga más de un docente relacionado, el sistema SHALL conservar las relaciones
en una tabla separada y NO SHALL convertir la lista de docentes en un conteo para después tratar
ese conteo como identidad.

#### Scenario: Los docentes múltiples no colapsan en un número

- **DADO** una unidad con varios docentes asignados
- **CUANDO** se consolida
- **ENTONCES** existe una fila por relación unidad–docente en la tabla de relaciones, con
  `docente_sintetico_id`

### Requirement: Los identificadores de docente son sintéticos y estables

El sistema SHALL generar perfiles `DOC_SIM_0001…DOC_SIM_N` estables y distintos, con área,
elegibilidad, experiencia, disponibilidad, carga y confianza de evidencia simuladas.

Los perfiles NO SHALL contener nombres, correos, documentos ni identificadores personales reales.

#### Scenario: Ningún perfil contiene datos personales

- **DADO** el conjunto de perfiles sintéticos
- **CUANDO** se inspeccionan sus campos
- **ENTONCES** ninguno contiene nombre, correo o documento de persona alguna

#### Scenario: La muestra publicada procede del simulador

- **DADO** el informe de unidades
- **CUANDO** se publica una muestra de al menos 30 unidades
- **ENTONCES** cada fila de la muestra existe en la salida real de la ejecución y no fue
  construida para el informe
