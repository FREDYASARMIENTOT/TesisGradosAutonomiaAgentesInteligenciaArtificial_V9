# Tasks — r05-human-institutional-validation

> **Regla de parada.** Las tareas marcadas `[BLOQUEADA]` requieren una decisión del
> investigador y **no se ejecutan**. El resto del desarrollo técnico continúa en
> paralelo. Ninguna tarea de este cambio autoriza por sí misma el uso de datos
> personales, la designación de evaluadores ni la ejecución de experimentos con
> personas.

## 0. Preparación y dependencias

- [ ] 0.1 Confirmar el estado de archivo del cambio `r04-reproducibility-and-security-remediation` y declarar la dependencia si aún no está archivado
- [ ] 0.2 Verificar que las capacidades que R05 reutiliza existen y funcionan en el motor de V9, sin reimplementarlas
- [ ] 0.3 Registrar las decisiones pendientes D-01 a D-12 como registros `DECISION_PENDIENTE` con sus consecuencias
- [ ] 0.4 Confirmar por escrito que no se ejecutará ningún experimento que requiera autorizaciones inexistentes

## 1. Estructura de la ronda

- [ ] 1.1 Crear la estructura de `SPRINT_03_SIMULACION_CORP_2026-1S_R05` dentro de V9
- [ ] 1.2 Declarar R04 como línea base histórica, sin modificarlo ni reescribirlo
- [ ] 1.3 Documentar la comparabilidad con R04 y sus límites

## 2. Autorizaciones y gobierno de datos

- [ ] 2.1 `[BLOQUEADA]` Obtener autorización para evaluar con personas reales
- [ ] 2.2 `[BLOQUEADA]` Designar formalmente los evaluadores humanos
- [ ] 2.3 `[BLOQUEADA]` Obtener acceso formal a la bóveda de seudonimización
- [ ] 2.4 `[BLOQUEADA]` Obtener autorización para datos institucionales
- [ ] 2.5 `[BLOQUEADA]` Obtener la aprobación institucional que corresponda
- [ ] 2.6 Definir la ruta autorizada de la fuente y de la bóveda, sin versionar ninguna
- [ ] 2.7 Verificar que la ronda no fabrica la categoría `INSTITUCIONALIZADO_VERIFICADO` en ausencia de evidencia

## 3. Protocolo experimental

- [ ] 3.1 Definir el protocolo A/B/C con sus condiciones de aplicación y sus unidades comparables
- [ ] 3.2 Especificar los cuatro flujos y el estatus epistémico de cada uno
- [ ] 3.3 Establecer que el flujo humano no se constituye sin evaluadores reales
- [ ] 3.4 Definir el cegamiento y el procedimiento que lo verifica empíricamente
- [ ] 3.5 Predeclarar el umbral de desenmascaramiento y la conducta si se supera
- [ ] 3.6 Definir el procedimiento de fuga de etiqueta sobre el archivo de predicciones
- [ ] 3.7 Separar en archivos distintos la referencia humana, la institucional, la sintética y la predicción agéntica
- [ ] 3.8 Establecer la puerta de no circularidad como condición de entrada al análisis

## 4. Diseño estadístico

- [ ] 4.1 Implementar el cálculo de ICC desde un modelo de efectos aleatorios
- [ ] 4.2 Implementar el efecto de diseño con conglomerados de tamaño variable
- [ ] 4.3 Implementar el tamaño efectivo corregido por agrupamiento a dos niveles
- [ ] 4.4 Predeclarar la diferencia mínima detectable y la política ante subpotencia
- [ ] 4.5 Implementar el contraste de equivalencia (TOST) pareado con bootstrap de grupos
- [ ] 4.6 Implementar la corrección por comparaciones múltiples para los seis pares de flujos
- [ ] 4.7 Verificar que las comparaciones usan pruebas pareadas y no de muestras independientes
- [ ] 4.8 Implementar el contraste por valor-p empírico con error de Monte Carlo y semilla registrada
- [ ] 4.9 Publicar el vector de réplicas crudas y la semilla para permitir el recálculo independiente

## 5. Tratamiento del docente ausente

- [ ] 5.1 Recodificar la ausencia de docente como nivel propio, nunca como token de identidad
- [ ] 5.2 Reportar el efecto de la ausencia como covariable, sin imputar un docente plausible
- [ ] 5.3 Declarar la pérdida de poder asociada a las unidades sin docente
- [ ] 5.4 Ejecutar la prueba de sensibilidad con y sin esas unidades
- [ ] 5.5 Publicar la fragilidad si la conclusión se invierte

## 6. Umbrales, calibración y abstención

- [ ] 6.1 Congelar los umbrales en `VALIDATION` con su hash publicado antes de observar los datos de evaluación
- [ ] 6.2 Verificar que el umbral derivado cae dentro de la banda de indiferencia declarada
- [ ] 6.3 Definir la banda de indiferencia y la regla de abstención
- [ ] 6.4 Reportar la tasa de abstención de cada flujo
- [ ] 6.5 Ajustar el calibrador sólo en la partición de ajuste
- [ ] 6.6 Evaluar CORP fuera de muestra y ejecutar la prueba de estabilidad del calibrador
- [ ] 6.7 Informar expresamente que la calibración no es el desempeño de clasificación

## 7. Costos y eficiencia

- [ ] 7.1 Registrar tiempo humano y tiempo de máquina por flujo y por unidad, por separado
- [ ] 7.2 Registrar tokens, llamadas e intervención humana por flujo
- [ ] 7.3 Definir la función de conversión si se va a reportar un costo escalar
- [ ] 7.4 Publicar la comparación de eficiencia junto a la de exactitud

## 8. Ejecución

- [ ] 8.1 `[BLOQUEADA]` Ejecutar la evaluación humana A/B/C
- [ ] 8.2 `[BLOQUEADA]` Incorporar la evidencia institucional autorizada
- [ ] 8.3 Ejecutar los flujos no humanos sobre las unidades comunes
- [ ] 8.4 Congelar las predicciones antes de leer las etiquetas de referencia
- [ ] 8.5 Ejecutar los análisis predeclarados, sin añadir contrastes tras ver los datos

## 9. Auditoría adversarial independiente

- [ ] 9.1 Designar un agente auditor que no haya participado en la construcción
- [ ] 9.2 Verificar que el auditor no aprueba sus propias correcciones
- [ ] 9.3 Recalcular el valor-p desde las réplicas crudas, no desde los resúmenes
- [ ] 9.4 Recalcular ICC y efecto de diseño desde los datos crudos
- [ ] 9.5 Recalcular el TOST con bootstrap propio
- [ ] 9.6 Reejecutar la verificación de cegamiento y la prueba de estabilidad del calibrador
- [ ] 9.7 Verificar los hashes del manifiesto después de la última ejecución
- [ ] 9.8 Reproducir cada cifra del informe contra su artefacto
- [ ] 9.9 Declarar explícitamente lo que no pudo verificarse

## 10. Trazabilidad y cierre

- [ ] 10.1 Construir la cadena afirmación → artefacto → prueba → estado
- [ ] 10.2 Marcar `PENDIENTE_DE_SOPORTE` toda afirmación sin artefacto que la sustente
- [ ] 10.3 Verificar que ninguna afirmación sustantiva se apoya sólo en la referencia sintética
- [ ] 10.4 Publicar el resultado tal como se midió, incluido el desenlace nulo o contrario al esperado
- [ ] 10.5 Verificar que no se declara validación institucional sin evidencia autorizada
- [ ] 10.6 Verificar que no se declara superioridad del flujo híbrido sin medición
- [ ] 10.7 Validar el cambio con `openspec validate --strict`
