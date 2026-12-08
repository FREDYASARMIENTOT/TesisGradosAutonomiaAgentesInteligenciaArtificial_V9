# ESTADO DE AVANCE — SPRINT 02 / R05

**Proyecto:** `TesisGradosAutonomiaAgentesInteligenciaArtificial_V9`
**Sprint:** `SPRINT_02_R05_DISCERNIMIENTO_CONFIGURABLE`
**Última actualización UTC:** 2026-12-08T20:15Z
**Idioma:** español de Colombia (es-CO)

> Documento de continuidad. Registra qué está hecho, qué está en curso, qué falta y con qué
> evidencia, para que el trabajo sea retomable sin depender del contexto de la conversación.

---

## 1. Resumen de estado

| Elemento | Estado |
|---|---|
| **Batería de pruebas** | **777 pasan, 0 fallan** (línea base 434; +343) |
| Cambio OpenSpec | **Válido en modo estricto** (`openspec validate --strict`) |
| Diagnóstico ETAPA 0 | **Completo** |
| Auditoría adversarial del diseño | **Completa** — veredicto `BLOQUEA`, corregido a `APRUEBA_CON_CONDICIONES` |
| Correcciones del auditor | **8 de 9 aplicadas**; 1 refutada con evidencia |
| Fuentes académicas | **Verificadas y sin modificar** (hash idéntico antes y después) |
| Histórico R01–R04 | **Intacto** |
| Commits y push | **0** |

---

## 2. Artefactos producidos

### 2.1 Diagnóstico y diseño

| Archivo | Contenido |
|---|---|
| `00_DIAGNOSTICO/DIAGNOSTICO_ALGORITMO_R05.md` | Línea base: git, batería, fuentes, motores, riesgos, decisiones elevadas |
| `00_DIAGNOSTICO/MATRIZ_COMPARACION_R01_R04.md` | Comparación de 14 ejes por ronda, 7 hallazgos de integridad, ejes no documentados |
| `00_DIAGNOSTICO/ARQUITECTURA_R05.md` | Separación de capas, 15 componentes, 23 fases, 24 etapas, 4 puertas |
| `00_DIAGNOSTICO/CONTRATO_DISCERNIMIENTO_R05.json` | Contrato de las dos versiones, invariantes, puertas, declaraciones prohibidas |
| `01_CASO_ESTUDIO/INVENTARIO_FUENTES_R05.md` | Inventario medido de las fuentes y estado de cada conjunto |
| `05_AUDITORIA/AUDITORIA_ADVERSARIAL_DISENO_R05.md` | Auditoría independiente y su resolución |

### 2.2 Cambio OpenSpec

`openspec/changes/sprint-02-r05-discernimiento-configurable/` con `proposal.md`, `design.md`,
`tasks.md` y **18 especificaciones** (15 capacidades nuevas + 3 modificadas).

### 2.3 Código

| Módulo | Propósito |
|---|---|
| `engines/discernment/` (10 archivos) | **Núcleo general** de discernimiento: contratos, evidencias, contraste, razonamiento, trayectoria, decisión, perfil, reglas, puertas |
| `engines/trajectory/` | Catálogo de 24 etapas y derivación desde eventos con evidencia |
| `app/services/oferta_contratos.py` | Perfil de dominio `R05_OFERTA_ACADEMICA` |
| `app/services/oferta_reader.py` | Adaptador de solo lectura con verificación de hash |
| `app/services/excel_trayectoria.py` | Exportación con `ETAPA_TRAYECTORIA` |
| `scripts/verificar_independencia_dominio.py` | Verificación intensional de independencia del dominio |

### 2.4 Pruebas

| Suite | Contenido |
|---|---|
| `tests/discernment/` (10 archivos) | Núcleo: contratos, evidencias, contraste, razonamiento, trayectoria, decisión, perfil, reglas, puertas, independencia |
| `tests/experimental/test_oferta_adaptador.py` | 33 pruebas del adaptador sobre fuentes reales |
| `tests/experimental/test_excel_trayectoria.py` | 14 pruebas de exportación |
| `tests/experimental/test_trayectoria_etapas.py` | 19 pruebas del catálogo y la derivación |

---

## 3. Hallazgos verificados de alto valor

### 3.1 La fila de pie de impresión explica las discrepancias históricas

La última fila de cada fuente contiene `'Fecha y hora de impresión - '` en la **columna índice 2** —
la misma que aparece sin encabezado resoluble (`Unnamed: 2`).

**Esto explica de forma verificable las discrepancias documentadas entre rondas:** 31.945 frente a
31.944 filas, y 4.275 frente a 4.274 unidades. Quien no la excluye cuenta un registro de más.

**Medición por dos métodos independientes** (28 columnas y 26 columnas), ambos convergen a
**4.274** unidades en 2026-1S al excluir el pie, y a 4.275 si no se excluye.

### 3.2 El nivel académico es derivado y mayormente indeterminado

| Fuente | Pregrado | Posgrado | Indeterminado | **Nivel mixto** |
|---|---:|---:|---:|---:|
| 2026-1S (unidades) | 241 | 0 | **4.030 (94,3 %)** | **3** |
| 2026-1E (unidades) | 0 | 1.992 | 123 (5,8 %) | **8** |

De «2026-1S no contiene marcas de posgrado» **no** se sigue «es pregrado»: se sigue que **no se
sabe**. Las 3 y 8 unidades con niveles discrepantes entre sus filas se declaran `NIVEL_MIXTO` y se
excluyen de toda partición por nivel, para que una misma unidad no figure en dos.

### 3.3 La ausencia de docente es estructural, no un incumplimiento

| Fuente | Unidades sin ningún docente | Porcentaje |
|---|---:|---:|
| 2026-1S | 1.721 de 4.274 | **40,3 %** |
| 2026-1E | 1.292 de 2.123 | **60,9 %** |

Entre el 40 % y el 61 % de las unidades no declaran docente. Tratarlo como incumplimiento
institucional sería exactamente el error que el encargo prohíbe.

---

## 4. Trabajo en curso

| Frente | Responsable | Estado |
|---|---|---|
| Núcleo de discernimiento | subagente `constructor-nucleo` | **En curso** — 10 módulos creados, 277 pruebas pasan; el subagente sigue ampliando |
| Validación de las 4 puertas | pendiente | Las puertas existen; falta verificar que **fallan** con el defecto real presente (condición `ADV-R05-03`) |

---

## 5. Trabajo pendiente, por etapa

### ETAPA 5 — Experimentación

- Ejecutar el discernimiento de R05-OFERTA sobre los conjuntos disponibles y capturar eventos
- Ajustar el calibrador PAV **solo con TRAIN** y registrar sus bloques
- Aplicar sin reajuste a VALIDATION, TEST y TEST_CIEGO
- Medir estabilidad y registrar semilla y parámetros
- Evaluar CORP por partición reutilizando el motor existente
- Calcular intervalos por remuestreo agrupado
- Producir la comparación entre versión base y ajustada
- Ejecutar el ciclo de automejoramiento con el criterio **congelado antes**

### ETAPA 6 — Plataforma

- Registro de rondas con **diez** identificadores diferenciados
- Registro multi-ronda **aditivo** (preservar constantes actuales de R03)
- Consulta de prerrequisitos con sus cinco estados
- Trazabilidad por ronda, ejecución y registro
- **Selector R01–R05** en el portal y los once módulos
- Exportaciones reales de los conjuntos disponibles
- Correspondencia entre etapa del Excel y trayectoria del portal

### ETAPA 7 — Verificación

- Cegamiento y su verificación; adjudicación de discrepancias
- Rutas alternativas y dependencias no satisfechas en workflows
- Correspondencia figura↔partición
- Prueba de **sabotaje de mutantes** (que el mutante falle al sabotear la función vigilada)
- Verificación de que las **cuatro puertas fallan** con el defecto real
- Extender `verificar_esquema` a **presencia de tablas y disparadores** (`ADV-R05-07`)
- Auditoría adversarial de la implementación
- Los 24 criterios `S2-01`..`S2-24` con su evidencia
- Informes: resultados, ejecutivo, limitaciones, guía de ejecución local, cierre

---

## 6. Condiciones de levantamiento del auditor y su estado

| ID | Condición | Estado |
|---|---|---|
| `ADV-R05-01` | Recalcular y publicar la cifra; retirar la afirmación de ambigüedad nula | **Refutada** con medición por dos métodos; causa raíz declarada |
| `ADV-R05-02` | Criterio con valores y agregación fijados antes; consumo desde el manifiesto; puerta de falsabilidad | **Diseño corregido**; implementación pendiente |
| `ADV-R05-03` | Las cuatro puertas deben fallar con el defecto real presente | **Pendiente** de verificación |
| `ADV-R05-04` | Verificación intensional con permutación de columnas | **Aplicada y probada** (13 pruebas, 6 controles positivos) |
| `ADV-R05-05` | Nivel a nivel de unidad; indeterminados declarados | **Aplicada y probada** (5 pruebas de regresión) |
| `ADV-R05-06` | Corregir la nota de `openpyxl` y verificar estilos | **Pendiente** |
| `ADV-R05-07` | Verificar presencia de tablas y disparadores | **Pendiente** |
| `ADV-R05-08` | Cerrar los seis huecos y unificar el conteo a diez | **Añadido a tareas**; implementación pendiente |
| `ADV-R05-09` | Citar ruta y comando | **Aplicada** (`openpyxl` está en `requirements.txt` línea 27) |

---

## 7. Reproducción del estado actual

```powershell
cd PLATAFORMA_VALIDACION_EXPERIMENTAL_TESIS

# Batería completa
python -m pytest -q                      # 777 passed

# Independencia del dominio del núcleo
python scripts/verificar_independencia_dominio.py

# Separación de capas
python scripts/verificar_dependencias.py

# Validación estricta del cambio
cd ..
openspec validate sprint-02-r05-discernimiento-configurable --strict

# Fuentes sin modificar
Get-FileHash '10_RefeConten\data 25-26\data 26\Oferta academica por 2026-1S.xlsx' -Algorithm SHA256
# Esperado: 47d76e679735f7e3c2e0b7470a3ea5e1eb4a4b61600ed8490800f6268846e1b0
```

---

**Fin del estado de avance.**
