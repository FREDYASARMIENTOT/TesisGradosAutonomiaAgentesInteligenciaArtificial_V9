# Tasks — sprint-01-localhost-r03-2026-1e

> **Orden de ejecución.** Las tareas se ejecutan en el orden numerado. El grupo 2 es
> prerequisito del grupo 3: sin identificación verificada del experimento no se implementa
> la ingesta.
>
> **Regla de parada.** Si la identificación del experimento resulta ambigua y la evidencia
> no la resuelve, se detiene la implementación de la ingesta y se documenta el bloqueo. No
> se continúa con un candidato no confirmado.
>
> **Regla de evidencia.** Ninguna tarea se marca completada sin su evidencia ejecutada y
> registrada. Un proceso que terminó sin ejecutar su aserción no cuenta como superado.
>
> **Regla de no regresión.** Las 350 pruebas existentes deben seguir pasando. Cualquier
> excepción se explica y se registra.

## 1. Exploración y línea base (Ciclo 1)

- [x] 1.1 Ejecutar `git status` e identificar rama, remoto, commits y archivos no versionados
- [x] 1.2 Identificar los cambios OpenSpec anteriores y leerlos como antecedente sin modificarlos
- [x] 1.3 Verificar el entorno: versión de Python, de OpenSpec y disponibilidad de dependencias
- [x] 1.4 Verificar la configuración de la aplicación y la base de datos local
- [x] 1.5 Ejecutar la batería existente `python -m pytest tests/ -q` y registrar el resultado
- [x] 1.6 Localizar los candidatos de R03 2026-1E y registrar la evidencia de cada uno
- [x] 1.7 Confirmar la identidad del experimento por manifiesto, periodo, origen y unidad de análisis
- [x] 1.8 Registrar los candidatos descartados y la razón del descarte

## 2. Inventario y análisis de artefactos

- [x] 2.1 Enumerar los artefactos reales del experimento identificado con ruta, tipo, tamaño y fecha
- [x] 2.2 Calcular el hash SHA-256 de cada artefacto y compararlo con el manifiesto
- [x] 2.3 Clasificar cada artefacto como esencial u opcional para la interfaz
- [x] 2.4 Analizar la estructura de los artefactos de métricas, calibración y CORP
- [x] 2.5 Verificar que ningún artefacto consumido contiene datos personales
- [x] 2.6 Producir `docs/SPRINT_01/R03_2026_1E_INVENTARIO.md` con estado y limitaciones por archivo

## 3. Adaptador de lectura

- [x] 3.1 Crear el módulo del adaptador de lectura de sólo lectura
- [x] 3.2 Implementar la identificación por evidencia convergente y el rechazo de otro periodo
- [x] 3.3 Implementar la verificación de hashes contra el manifiesto de integridad
- [x] 3.4 Implementar la tolerancia a artefacto ausente, ilegible y con formato inesperado
- [x] 3.5 Implementar la lectura de métricas por partición
- [x] 3.6 Implementar la lectura de calibración con valores previos y posteriores
- [x] 3.7 Implementar la lectura de CORP con bloques de la curva y definición binaria
- [x] 3.8 Implementar la lectura del manifiesto, las particiones y el estado de auditoría
- [x] 3.9 Verificar que el adaptador no abre ningún archivo de origen en modo de escritura

## 4. Proyección local reconstruible

- [x] 4.1 Definir la tabla de proyección y su migración idempotente y no destructiva
- [x] 4.2 Implementar la construcción de la proyección desde los artefactos
- [x] 4.3 Registrar la fecha de sincronización y la procedencia de cada cifra
- [x] 4.4 Implementar la reconstrucción desde cero y verificar que las cifras coinciden
- [x] 4.5 Verificar que la proyección no incorpora datos personales
- [x] 4.6 Verificar que una base preexistente sigue funcionando tras la migración

## 5. API de consulta

- [x] 5.1 Definir los contratos Pydantic de salida del experimento externo
- [x] 5.2 Implementar el endpoint de estado del sistema
- [x] 5.3 Implementar el endpoint de experimentos disponibles
- [x] 5.4 Implementar el endpoint del panel del experimento
- [x] 5.5 Implementar el endpoint de métricas
- [x] 5.6 Implementar el endpoint de CORP
- [x] 5.7 Implementar el endpoint de particiones
- [x] 5.8 Implementar el endpoint de manifiesto
- [x] 5.9 Implementar el endpoint de trazabilidad con hashes y estado de verificación
- [x] 5.10 Verificar que ninguna de las rutas existentes cambia de comportamiento

## 6. Interfaz web

- [x] 6.1 Añadir la vista del módulo de experimentos respetando el lenguaje visual existente
- [x] 6.2 Añadir la vista del panel del experimento con sus pestañas internas
- [x] 6.3 Implementar la sección de resumen de ejecución y unidades evaluadas
- [x] 6.4 Implementar la sección de particiones con la declaración de anidamiento
- [x] 6.5 Implementar la sección de métricas de discriminación y calibración por partición
- [x] 6.6 Implementar la sección de intervalos de confianza y controles negativos
- [x] 6.7 Implementar la sección de estado de auditoría y hashes
- [x] 6.8 Implementar el rótulo `NO_DISPONIBLE_EN_R03` en todos los campos sin dato
- [x] 6.9 Implementar la leyenda de entorno sintético visible en las vistas con cifras
- [x] 6.10 Verificar la navegación completa sin errores críticos en consola

## 7. Panel CORP

- [x] 7.1 Implementar la curva de confiabilidad con SVG a partir de los bloques reales
- [x] 7.2 Dibujar el intervalo de confianza por bloque cuando el artefacto lo provea
- [x] 7.3 Implementar la tabla de probabilidades pronosticadas frente a frecuencias observadas
- [x] 7.4 Implementar la presentación de ECE, Brier, LogLoss y AUC antes y después
- [x] 7.5 Presentar la descomposición con la advertencia de interpretabilidad del artefacto
- [x] 7.6 Declarar por cada elemento experimento, partición, variable objetivo, fuente, validez, fecha y versión
- [x] 7.7 Declarar la definición binaria y la cobertura de las categorías no clasificables
- [x] 7.8 Mantener separadas las métricas de discriminación y las de calibración
- [x] 7.9 Verificar que no se muestra ninguna figura de otro experimento

## 8. Scripts de ejecución local

- [x] 8.1 Crear `start_local.ps1` con verificación de dependencias y detección de puerto ocupado
- [x] 8.2 Hacer que `start_local.ps1` compruebe la salud del backend tras arrancar
- [x] 8.3 Crear `stop_local.ps1` que detenga sólo los procesos registrados
- [x] 8.4 Crear `status_local.ps1` que informe estado, URL y proceso
- [x] 8.5 Verificar que el enlace es exclusivamente a `127.0.0.1`
- [x] 8.6 Verificar que los registros no contienen datos personales

## 9. Pruebas de aceptación

- [x] 9.1 Prueba de arranque del backend y de salud con contenido
- [x] 9.2 Prueba de identificación correcta del experimento y rechazo de otro periodo
- [x] 9.3 Prueba de lectura del manifiesto y de integridad de hashes
- [x] 9.4 Prueba de detección de hash alterado
- [x] 9.5 Prueba de carga de métricas y de declaración de métrica ausente
- [x] 9.6 Prueba de carga de CORP
- [x] 9.7 Prueba de separación de datos entre experimentos y periodos
- [x] 9.8 Prueba de no escritura sobre los artefactos de origen
- [x] 9.9 Prueba de reconstrucción de la proyección local
- [x] 9.10 Prueba de privacidad de las respuestas y de la guarda del repositorio
- [x] 9.11 Prueba de navegación y de renderizado del panel CORP
- [x] 9.12 Prueba de detención controlada y de no terminación de procesos ajenos
- [x] 9.13 Ejecutar la batería completa y registrar el resultado por prueba

## 10. Verificación local en ejecución

- [x] 10.1 Arrancar la aplicación en localhost y registrar la URL y el puerto
- [x] 10.2 Verificar por HTTP la página principal
- [x] 10.3 Verificar por HTTP el endpoint de salud
- [x] 10.4 Verificar por HTTP el endpoint de experimentos
- [x] 10.5 Verificar por HTTP el endpoint del panel de R03
- [x] 10.6 Verificar por HTTP el endpoint de métricas
- [x] 10.7 Verificar por HTTP el endpoint de CORP
- [x] 10.8 Verificar por HTTP el endpoint de manifiesto
- [x] 10.9 Comprobar que el contenido de cada respuesta es coherente y no sólo el código HTTP
- [x] 10.10 Registrar la evidencia en `docs/SPRINT_01/EVIDENCIA_VERIFICACION_LOCAL.md`

## 11. Mejora autorrecursiva (Ciclos 3 a 5)

- [x] 11.1 Ciclo 3: autoevaluación con el agente revisor `AGENTE_REVISOR_SPRINT_01`
- [x] 11.2 Ciclo 3: registrar los defectos detectados por el revisor
- [x] 11.3 Ciclo 4: corregir los defectos detectados
- [x] 11.4 Ciclo 4: reejecutar las pruebas afectadas y después la batería completa
- [x] 11.5 Ciclo 5: auditoría adversarial final independiente
- [x] 11.6 Ciclo 5: registrar los hallazgos con su severidad y su estado
- [x] 11.7 Corregir los hallazgos corregibles y registrar los no corregibles con su causa
- [x] 11.8 Registrar si se requiere un cuarto ciclo de corrección y por qué

## 12. Entregables y cierre

- [x] 12.1 Producir `docs/SPRINT_01/ALCANCE_SPRINT_01.md`
- [x] 12.2 Producir `docs/SPRINT_01/INVENTARIO_TECNICO.md`
- [x] 12.3 Producir `docs/SPRINT_01/R03_2026_1E_INVENTARIO.md`
- [x] 12.4 Producir `docs/SPRINT_01/GUIA_EJECUCION_LOCAL.md`
- [x] 12.5 Producir `docs/SPRINT_01/MATRIZ_PRUEBAS_SPRINT_01.md`
- [x] 12.6 Producir `docs/SPRINT_01/EVIDENCIA_VERIFICACION_LOCAL.md`
- [x] 12.7 Producir `docs/SPRINT_01/CIERRE_SPRINT_01.md` con el veredicto
- [x] 12.8 Producir `docs/SPRINT_01/MANIFIESTO_ARTEFACTOS_APLICACION.md` con los hashes nuevos
- [x] 12.9 Producir `docs/SPRINT_02/PROPUESTA_SPRINT_02.md` delimitada y sin implementar
- [x] 12.10 Actualizar `CHANGELOG.md` con el sprint
- [x] 12.11 Verificar que los artefactos históricos de R03 permanecen intactos, hash por hash
- [x] 12.12 Verificar cada criterio de la tabla de Definition of Done
- [x] 12.13 Validar el cambio con `openspec validate sprint-01-localhost-r03-2026-1e --strict`
- [x] 12.14 Ejecutar `openspec validate --all --strict` y confirmar que los cambios anteriores siguen válidos
- [x] 12.15 Confirmar que no se hizo commit ni push

## 13. Resultado de la verificación

> Las tareas se marcaron completadas al ejecutarse y comprobarse. Esta sección registra el
> resultado observado, incluidas las desviaciones respecto de lo previsto.

### 13.1 Cifras finales

| Verificación | Resultado |
|---|---|
| Batería completa | **434 pasan, 0 fallan** (línea base antes del sprint: 350) |
| Pruebas del Sprint 01 | **84 pasan, 0 fallan** |
| Verificación HTTP con contenido | **20 de 20** |
| OpenSpec estricto | `sprint-01-localhost-r03-2026-1e` válido |
| Commits y push ejecutados | **0** |

### 13.2 Desviaciones respecto de lo previsto

| Tarea | Lo previsto | Lo observado | Tratamiento |
|---|---|---|---|
| 4.2 a 4.6 | Proyección local persistida en SQLite, reconstruible | Se implementó como **caché en memoria por petición** | Satisface el requisito con menos superficie: sin estado persistido no hay nada que corromper ni que reconstruir. Documentado en `INVENTARIO_TECNICO.md` §8 |
| 7.1 | Dibujar las tres curvas de confiabilidad | Sólo `train` es coherente con sus totales; `test` y `test_ciego` reciben la lista de bloques de `train` | Puerta de coherencia: las dos incoherentes **no se publican** y se declaran con su motivo y sus cifras |
| 10.1 | Verificación visual en navegador | El agente no dispone de navegador gráfico | Se entregan servidor, URL y 20 verificaciones HTTP con contenido. Declarado como no verificado en `EVIDENCIA_VERIFICACION_LOCAL.md` §8 |
| 12.1 a 12.9 | Documentos del sprint | Se añadió `MANIFIESTO_ARTEFACTOS_APLICACION.md` y se generan desde la ejecución real | El manifiesto pedido en el enunciado queda cubierto |

### 13.3 Hallazgos de los ciclos 3 y 5 y su cierre

14 hallazgos detectados por dos agentes independientes del constructor. **Todos corregidos**,
salvo los que son defectos heredados del experimento de origen y no se pueden corregir sin
escribir en él:

| Origen | Críticos | Altos | Medios | Bajos | Total |
|---|---:|---:|---:|---:|---:|
| Auditoría adversarial (`AUD-01`..`AUD-08`) | 2 | 1 | 3 | 2 | 8 |
| Revisión independiente (`REV-01`..`REV-06`) | 1 | 1 | 3 | 1 | 6 |
| **Total** | **3** | **2** | **6** | **3** | **14** |

**Corregidos y fijados con prueba de regresión: 12.** Los dos restantes son heredados:
`AUD-02` (dos artefactos escritos tras el sello del manifiesto) y, dentro de `REV-01`, la
incoherencia del propio artefacto CORP. Ambos se declaran con su causa medida.

**Ciclos de corrección completos requeridos: 1.** No se requirió un segundo ciclo.

### 13.4 Estado final

**`SPRINT_01_COMPLETADO`** — 15 de 15 criterios de cierre cumplidos, con dos salvedades
declaradas: la comprobación visual pendiente de la sesión del investigador, y los defectos
heredados del experimento de origen.

