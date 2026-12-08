# Tasks — sprint-02-r05-discernimiento-configurable

> **Orden de ejecución.** Los grupos 0–2 son habilitantes. Los grupos 3–5 pueden avanzar en paralelo
> una vez cerrado el grupo 2. El grupo 6 integra en el portal. El grupo 7 cierra con auditoría.
>
> **Línea base de no regresión:** 434 pruebas pasan, 0 fallan. Al terminar cada grupo debe seguir
> pasando la batería completa, incrementada.
>
> **Regla de evidencia:** una prueba que termina sin ejecutar su aserción no cuenta como superada.
> Toda tarea de verificación nombra el comando o el comportamiento observable que la demuestra.

## 0. Preparación y línea base

- [ ] 0.1 Verificar el estado inicial con `git status` y registrar que no hay cambios preparados; evidencia: salida del comando sin entradas en el índice
- [ ] 0.2 Ejecutar la batería completa y confirmar la línea base; evidencia: `python -m pytest -q` con 434 pasan, 0 fallan
- [ ] 0.3 Verificar el hash SHA-256 de las dos fuentes de oferta y registrarlo antes de cualquier lectura; evidencia: `Get-FileHash` de 2026-1S igual a `47d76e67…6e1b0` y de 2026-1E igual a `3902be76…01b43`
- [ ] 0.4 Crear la estructura de la ronda nueva en `BATCH3_1_ACTUALIZACION_V2\SPRINT_02_R05_DISCERNIMIENTO\` con sus subcarpetas, sin tocar las carpetas históricas; evidencia: `Test-Path` de cada subcarpeta y ausencia de escritura en las rutas de R01–R04
- [ ] 0.5 Añadir la configuración de pytest con marcadores por suite; evidencia: `python -m pytest -m statistical -q` ejecuta solo esa suite
- [ ] 0.6 Escribir el mapa de reutilización y deuda técnica derivado del diagnóstico; evidencia: `ARQUITECTURA_R05.md` con las funciones a reutilizar y los puntos de extensión
- [ ] 0.7 Poblar `configs/` con los documentos de configuración versionados en JSON de roles, skills, agentes, modelos, fases, reglas y workflows; evidencia: cada subcarpeta contiene al menos un documento válido y hay un lector que los parsea

## 1. Núcleo general de discernimiento

- [ ] 1.1 Declarar los contratos del núcleo en `engines/discernment/contratos.py` sin importar `domain` ni `app`; evidencia: `python scripts/verificar_dependencias.py` pasa
- [ ] 1.2 Implementar el modelo genérico de contenido y el modelo de evidencias sin campos del dominio académico; evidencia: prueba unitaria que construye ambos modelos desde un documento genérico
- [ ] 1.3 Implementar el motor de evidencias con extracción, procedencia y distinción entre evidencia ausente y evidencia negativa; evidencia: prueba con un caso de ausencia y otro de evidencia contraria que produce clasificaciones distintas
- [ ] 1.4 Implementar el motor de contraste entre evidencias y el motor de contradicciones con registro de ambas evidencias; evidencia: prueba que enfrenta dos evidencias contradictorias y verifica que la contradicción queda registrada con sus referencias
- [ ] 1.5 Implementar el motor de razonamiento con argumentos a favor y en contra y nivel de suficiencia; evidencia: prueba donde una unidad con objeción conserva su argumento en contra en la salida
- [ ] 1.6 Implementar el estimador probabilístico que alimenta la cadena sin sobrescribir ninguna probabilidad; evidencia: prueba que produce dos valores sucesivos y verifica que ambos se conservan
- [ ] 1.7 Implementar la trayectoria de las 23 fases con habilitación, deshabilitación y registro de omisión justificada; evidencia: prueba que deshabilita una fase y verifica el registro `NO_APLICA` con su justificación
- [ ] 1.8 Implementar el gestor de rúbricas y el motor de decisión con estado de discernimiento y justificación; evidencia: prueba que produce una decisión y verifica sus campos de trazabilidad completos
- [ ] 1.9 Implementar la verificación de independencia del dominio por análisis sintáctico; evidencia: la verificación pasa sobre el núcleo y falla al introducir deliberadamente un identificador del dominio académico
- [ ] 1.10 Implementar el contrato de perfil de dominio con validación de elementos obligatorios y versionado por hash; evidencia: prueba que carga un perfil incompleto y exige el rechazo indicando el elemento faltante
- [ ] 1.11 Ejecutar el núcleo sobre un perfil genérico sin relación con la oferta académica; evidencia: prueba de integración que completa la trayectoria y produce un resultado trazable

## 2. Motor de reglas, configuración y captura experimental

- [ ] 2.1 Implementar el evaluador determinista de reglas con prioridad, alcance y registro de aplicadas y descartadas; evidencia: prueba que evalúa dos veces el mismo contexto y obtiene el mismo resultado
- [ ] 2.2 Implementar la detección de contradicciones sobre el conjunto de reglas; evidencia: prueba con dos reglas de acciones incompatibles que exige el reporte, y prueba con un conjunto coherente que exige la declaración de ausencia de hallazgo
- [ ] 2.3 Implementar el registro de la versión de regla aplicada y el rechazo de su modificación silenciosa; evidencia: prueba que modifica una regla usada y verifica que la ejecución conserva la versión anterior
- [ ] 2.4 Crear la tabla `evento_experimental` con los campos del contrato y añadirla a `TABLAS_APPEND_ONLY`; evidencia: prueba que ejecuta `UPDATE` sobre un evento y espera el rechazo del disparador
- [ ] 2.5 Implementar el encadenamiento por hash de los eventos y su verificación de integridad; evidencia: prueba que altera un evento y verifica que la detección falla señalando el evento
- [ ] 2.6 Implementar el cargador idempotente de `configs/**` hacia la base de datos; evidencia: ejecutarlo dos veces seguidas no duplica entidades
- [ ] 2.7 Implementar el gestor de roles, skills, agentes, subagentes y modelos sobre las entidades existentes; evidencia: pruebas de alta, edición versionada y desactivación, verificando que una versión usada no se sobrescribe
- [ ] 2.8 Implementar la denegación por omisión del acceso a la bóveda y a fuentes sensibles; evidencia: prueba que registra un agente sin habilitación y verifica la denegación y el registro del intento
- [ ] 2.9 Implementar la validación que rechaza el almacenamiento de secretos en la configuración de modelos; evidencia: prueba que introduce una credencial y exige el rechazo sin persistencia
- [ ] 2.10 Implementar el diseñador de workflows con validación topológica, clonado y versionado; evidencia: prueba de workflow con transición a nodo inexistente que exige el rechazo, y prueba de clonado que verifica que el original permanece intacto
- [ ] 2.11 Añadir los campos nuevos de tabla al catálogo de migraciones; evidencia: `/api/salud/esquema` informa `PASA` sobre la base de trabajo persistente

## 3. Puertas heredadas y calibración

- [ ] 3.1 Implementar la puerta de línea base de la constante trivial junto a toda medida de calibración; evidencia: prueba que publica un ECE sin línea base y exige el fallo, y prueba con línea base presente que pasa
- [ ] 3.2 Implementar la puerta de calibrador degenerado con declaración `NO_CALIBRABLE` y publicación del AUC de la señal cruda; evidencia: prueba que ajusta un calibrador que colapsa a un bloque y verifica la declaración y el AUC crudo
- [ ] 3.3 Implementar la puerta de coherencia tipada del oráculo; evidencia: prueba que reproduce el defecto de comparar un valor serializado contra el valor nativo y exige su detección
- [ ] 3.4 Implementar la detección por análisis sintáctico de pruebas vacuamente verdaderas; evidencia: la verificación pasa sobre la batería y falla al introducir una prueba con retorno verdadero literal
- [ ] 3.5 Integrar el servicio de calibración que importa el motor PAV existente y configura sus parámetros sin reimplementarlo; evidencia: prueba que sustituye el motor por un doble y comprueba que se invoca
- [ ] 3.6 Verificar que el ajuste se restringe a entrenamiento y que no hay reajuste en la evaluación; evidencia: prueba que solicita ajuste con una partición no permitida y espera el rechazo, y prueba que compara el calibrador aplicado a cada partición
- [ ] 3.7 Verificar monotonía y no degeneración del calibrador; evidencia: prueba que recorre los bloques isotónicos y comprueba que ninguno decrece

## 4. Perfil de oferta académica y caso de estudio

- [ ] 4.1 Implementar el adaptador de entrada documental que identifica hoja, fila de encabezado y columnas por evidencia; evidencia: prueba sobre las dos fuentes reales que localiza la estructura sin nombres presupuestos
- [ ] 4.2 Implementar la protección de solo lectura con verificación de hash antes y después de la lectura; evidencia: prueba que verifica el hash de la fuente tras el procesamiento completo
- [ ] 4.3 Implementar la derivación del nivel académico con declaración explícita de que es derivado; evidencia: prueba que procesa una fuente sin columna de nivel y verifica que el artefacto declara la derivación y su regla
- [ ] 4.4 Implementar la determinación de la unidad de análisis y la resolución de la correspondencia fila → unidad; evidencia: prueba que verifica 31.944 filas asociadas a 4.274 unidades en 2026-1S y 7.025 filas a 2.123 unidades en 2026-1E
- [ ] 4.5 Implementar la seudonimización HMAC-SHA256 en memoria y el token de ausencia de docente distinto de todo seudónimo; evidencia: prueba que verifica que ningún nombre ni documento aparece en la salida y que la ausencia se distingue de una identidad
- [ ] 4.6 Implementar las reglas comunes y las específicas por nivel académico con su alcance; evidencia: prueba que aplica una regla específica a un registro de otro nivel y verifica que no se aplica
- [ ] 4.7 Implementar el perfil `R05_OFERTA_ACADEMICA` sobre el núcleo general; evidencia: prueba que ejecuta el perfil y verifica que el núcleo no se modifica y que el perfil declara su versión
- [ ] 4.8 Construir el inventario de los conjuntos con la declaración de los que la fuente no provee; evidencia: `INVENTARIO_FUENTES_R05.md` con el conteo por conjunto y `NO_DISPONIBLE` donde corresponda
- [ ] 4.9 Declarar `EVALUACION_HUMANA_NO_DISPONIBLE` sin simular personas reales; evidencia: prueba que consulta el estado de evaluación humana y verifica la declaración, y verificación de que no existe ningún flujo etiquetado como humano

## 5. Experimentación, calibración, CORP y comparación

- [ ] 5.1 Construir las particiones bloqueadas por unidad y verificar la ausencia de fuga; evidencia: prueba que recorre las particiones y comprueba que ninguna unidad aparece en dos, más prueba que fuerza una fuga y exige su detección
- [ ] 5.2 Ejecutar el discernimiento de R05-OFERTA sobre los conjuntos disponibles y capturar los eventos de cada fase; evidencia: artefacto de resultados con el conteo de eventos por fase y por unidad
- [ ] 5.3 Ajustar el calibrador isotónico con la partición de entrenamiento y registrar sus bloques; evidencia: artefacto de calibración con los bloques, sus observaciones y el número de valores distintos de la señal
- [ ] 5.4 Aplicar el calibrador a validación, prueba y prueba ciega sin reajustarlo; evidencia: artefacto que declara la partición de ajuste en cada aplicación y el mismo calibrador en todas
- [ ] 5.5 Medir la estabilidad del calibrador y registrar versión, semilla y parámetros; evidencia: artefacto de estabilidad con el número de réplicas, la semilla y el veredicto de invariancia
- [ ] 5.6 Ejecutar la evaluación CORP por partición y por evento reutilizando el motor existente; evidencia: artefacto CORP con las métricas por partición y la declaración de que el cálculo proviene del motor existente
- [ ] 5.7 Calcular los intervalos por remuestreo agrupado con semilla, réplicas y unidad de remuestreo registradas; evidencia: artefacto con los intervalos y reproducción con la misma semilla que devuelve la misma distribución
- [ ] 5.8 Producir la comparación entre la versión base y la versión ajustada del algoritmo; evidencia: artefacto comparativo con las métricas de ambas, sus intervalos y la declaración de si el diseño permite atribuir diferencias
- [ ] 5.9 Ejecutar el ciclo de automejoramiento con el criterio de aceptación congelado antes de la evaluación reservada; evidencia: `PLAN_MEJORA_RECURSIVA_R05.md` con el criterio fechado, los ocho pasos y el resultado declarado como demostrada, rechazada o no concluyente
- [ ] 5.10 Verificar que no se consultó la partición ciega para decidir mejoras; evidencia: prueba que intenta la consulta y espera el rechazo registrado

## 6. Exportación Excel, portal y trazabilidad

- [ ] 6.1 Implementar la exportación que conserva hojas, orden de columnas, registros, valores y formatos; evidencia: prueba que compara entrada y salida y verifica la coincidencia de hojas, columnas y número de registros
- [ ] 6.2 Implementar la columna `ETAPA_TRAYECTORIA` como última columna y única añadida; evidencia: prueba que inspecciona los encabezados y verifica la posición final y la ausencia de otras columnas nuevas
- [ ] 6.3 Implementar la derivación de la etapa desde el último evento con evidencia; evidencia: prueba con un registro sin eventos que exige `00_NO_INGRESADO`, y prueba con un registro detenido por validación que exige su estado de bloqueo
- [ ] 6.4 Implementar la marca de correspondencia ambigua sin etapa inventada; evidencia: prueba con una fila sin unidad resoluble que verifica que no recibe etapa de trayectoria
- [ ] 6.5 Generar las exportaciones de los conjuntos disponibles y sus manifiestos; evidencia: archivos `.xlsx` con su manifiesto declarando entrada, salida, periodo, nivel derivado, ronda, ejecución, conteos, distribución por etapa y hash
- [ ] 6.6 Verificar que la fuente no se modificó tras la exportación completa; evidencia: hash de la fuente idéntico al registrado en la tarea 0.3
- [ ] 6.7 Implementar el registro de rondas con los ocho identificadores diferenciados; evidencia: prueba que registra dos ejecuciones de nombre similar y verifica que se presentan por separado
- [ ] 6.8 Implementar el registro multi-ronda de forma aditiva preservando las constantes actuales; evidencia: las pruebas del Sprint 1 sobre identidad de R03 siguen pasando sin modificación
- [ ] 6.9 Extender la prueba de rechazo de periodo a cada ronda registrada; evidencia: para cada ronda, un candidato de otra ronda es rechazado y la prueba lo confirma
- [ ] 6.10 Implementar la consulta de prerrequisitos con sus cinco estados; evidencia: prueba que consulta un prerrequisito no documentado y verifica `NO_DOCUMENTADO` sin valor inferido
- [ ] 6.11 Implementar la trazabilidad por ronda, ejecución y registro con el detalle de cada paso; evidencia: prueba que reconstruye el recorrido de un registro y verifica la coincidencia con el último evento
- [ ] 6.12 Construir el selector de rondas R01–R05 en el portal y los módulos de configuración, ejecución, discernimiento, calibración, comparador, trayectoria, exportaciones y auditoría; evidencia: cada módulo carga sin error de consola y las vistas del Sprint 1 siguen operativas
- [ ] 6.13 Verificar la correspondencia entre la etapa del Excel y la trayectoria del portal; evidencia: prueba que lee una fila exportada, toma su registro y comprueba que la etapa coincide con los eventos
- [ ] 6.14 Verificar que `ETAPA_TRAYECTORIA` coincide con el último evento para la totalidad de los registros exportados; evidencia: verificación que recorre todas las filas y reporta cero divergencias, o las lista

## 7. Verificación, auditoría y cierre

- [ ] 7.1 Ejecutar la batería completa y confirmar que no hay regresión sobre la línea base; evidencia: `python -m pytest -q` con el conteo final y 0 fallos
- [ ] 7.2 Verificar el rechazo de pruebas vacuamente verdaderas sobre la batería completa; evidencia: la verificación informa cero pruebas vacuas y el conteo real de pruebas con aserción ejecutada
- [ ] 7.3 Ejecutar las pruebas de privacidad y verificar cero datos personales en artefactos y exportaciones; evidencia: barrido con control positivo sobre la totalidad del árbol generado
- [ ] 7.4 Verificar que los artefactos históricos R01–R04 conservan sus hashes; evidencia: verificación por ronda con el número de archivos verificados y los que no verifican, declarando las discrepancias preexistentes como tales
- [ ] 7.5 Ejecutar los controles positivos de las cuatro puertas heredadas; evidencia: cada puerta falla al reintroducirse su defecto y la prueba lo detecta
- [ ] 7.6 Levantar el servicio local y ejecutar la verificación HTTP con contenido; evidencia: verificación por red con el número de comprobaciones superadas y ninguna superada por código de éxito sin contenido
- [ ] 7.7 Ejecutar la auditoría adversarial por un agente distinto del constructor; evidencia: veredicto documentado con hallazgos por severidad, condiciones de levantamiento y declaración del alcance de la independencia
- [ ] 7.8 Corregir los hallazgos críticos y fijar cada uno con prueba de regresión; evidencia: cada defecto crítico tiene su prueba que falla al reintroducirse
- [ ] 7.9 Verificar que la auditoría no modificó el árbol auditado ni las fuentes; evidencia: hashes de los artefactos y de las fuentes idénticos a los registrados antes de la auditoría
- [ ] 7.10 Escribir el informe de resultados, el informe ejecutivo, las limitaciones y la guía de ejecución local; evidencia: `INFORME_RESULTADOS_R05.md`, `INFORME_EJECUTIVO_R05.md`, `LIMITACIONES_R05.md` y `GUIA_EJECUCION_LOCAL_R05.md` con cada cifra referenciada a su artefacto
- [ ] 7.11 Elaborar la matriz de los 24 criterios de aceptación con estado, evidencia, archivo de soporte, prueba ejecutada y limitación; evidencia: `CIERRE_SPRINT_02.md` con los 24 criterios sin ninguno declarado por la sola existencia de archivos
- [ ] 7.12 Validar el cambio OpenSpec en modo estricto; evidencia: `openspec validate sprint-02-r05-discernimiento-configurable --strict` sin errores
- [ ] 7.13 Verificar que no se ejecutó ningún commit ni push y que el trabajo permanece en el árbol; evidencia: `git log` sin entradas nuevas y `git status` con el trabajo sin preparar
- [ ] 7.14 Confirmar que el servicio local queda operativo en loopback; evidencia: `.\scripts\status_local.ps1` informa servicio operativo en `http://127.0.0.1:8077`

## Workflow follow-up

- Archivar el cambio OpenSpec una vez satisfechos los requisitos de revisión del proyecto.
- Verificar el resultado archivado y la promoción de las capacidades a las especificaciones base.
