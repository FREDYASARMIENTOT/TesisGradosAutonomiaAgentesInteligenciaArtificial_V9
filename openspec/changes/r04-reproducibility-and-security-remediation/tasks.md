# Tasks — r04-reproducibility-and-security-remediation

> **Orden de ejecución.** La remediación de privacidad (grupo 1) precede a cualquier
> publicación. Los grupos 2–6 son independientes entre sí una vez completado el 1.
> El grupo 7 cierra la ronda y requiere que el adversarial reejecute los controles.

## 1. Privacidad del repositorio (CRÍTICO — bloquea la publicación)

- [ ] 1.1 Inventariar todas las ubicaciones de datos personales en el árbol versionado y en el historial, sin reproducir sus valores en ningún artefacto
- [ ] 1.2 Rediseñar `verificar_sin_datos_reales.py` para que no contenga ningún valor personal, ni como patrón a eliminar
- [ ] 1.3 Implementar la lectura de fuentes autorizadas en memoria, con comparación por huella y sin persistir identificadores
- [ ] 1.4 Implementar el modo degradado declarado para cuando la fuente autorizada no esté disponible
- [ ] 1.5 Convertir la guarda en estrictamente de solo lectura y verificar su idempotencia en ejecuciones sucesivas
- [ ] 1.6 Mantener el control positivo (dato sintético plantado) y el control negativo (texto inocuo)
- [ ] 1.7 Ampliar el escaneo a todas las extensiones versionadas, con detección de binarios por intento de lectura
- [ ] 1.8 Añadir la verificación de ausencia de claves, `.env`, bóvedas y bases de datos en el control de versiones
- [ ] 1.9 Sustituir todos los fixtures de PII por datos completamente sintéticos en `tests/privacy/test_compuerta_privacidad.py` y en el resto de las suites
- [ ] 1.10 Escribir `docs/SECURITY_PRIVACY_REMEDIATION_V9.md` como informe redactado, sin exponer valores
- [ ] 1.11 Documentar el procedimiento de limpieza histórica, con comandos, impacto sobre clones y ramas, y coordinación con GitHub
- [ ] 1.12 Verificar que la guarda pasa sobre el árbol actual y que el árbol queda inalterado tras ejecutarla
- [ ] 1.13 Confirmar que ninguna operación destructiva de historial fue ejecutada

## 2. ADV-R04-08 — Reproducibilidad del diagnóstico

- [ ] 2.1 Localizar el comando y la salida citados en la sección 2.1 del informe de diagnóstico
- [ ] 2.2 Reejecutar el comando y registrar la salida real
- [ ] 2.3 Distinguir explícitamente filas brutas de Excel, registros útiles y filas de pie de impresión
- [ ] 2.4 Reescribir la causa raíz sin alterar la fuente de datos
- [ ] 2.5 Unificar la cifra de nulos y declarar a qué universo de filas corresponde cada valor
- [ ] 2.6 Publicar la salida real en el documento de enmienda, conservando el informe original intacto

## 3. ADV-R04-07 — Criterio de hipótesis nula

- [ ] 3.1 Localizar el código, los artefactos de la simulación nula y el origen real del umbral 0,20
- [ ] 3.2 Documentar numéricamente por qué el máximo crece con el número de réplicas y por qué el criterio es in-falsable
- [ ] 3.3 Definir el estadístico de contraste a priori y la distribución nula reproducible
- [ ] 3.4 Fijar el número de réplicas antes del análisis, justificándolo por el error de Monte Carlo admisible
- [ ] 3.5 Implementar el valor-p empírico con corrección y publicar su error de Monte Carlo
- [ ] 3.6 Registrar la semilla y el criterio de rechazo preespecificado
- [ ] 3.7 Reetiquetar el umbral 0,20 como convención de dominio, documentando su origen real
- [ ] 3.8 Publicar el vector de réplicas nulas y la semilla para permitir el recálculo independiente
- [ ] 3.9 Redactar el pre-registro del contraste y la enmienda que sustituye el criterio anterior
- [ ] 3.10 Declarar el resultado que el criterio correcto produce, sin ajustar los datos

## 4. ADV-R04-05 — Pruebas mutantes de roles

- [ ] 4.1 Localizar la sección vacua en los cinco `test_rol_f*` y documentar por qué no verifica comportamiento
- [ ] 4.2 Eliminar o reescribir esa sección para que ejecute una aserción de comportamiento
- [ ] 4.3 Implementar mutantes que alteren deliberadamente el comportamiento del motor
- [ ] 4.4 Extender las pruebas mutantes para cubrir las cinco pruebas de rol
- [ ] 4.5 Verificar que cada mutación se escribe de verdad en la copia temporal antes de ejecutar
- [ ] 4.6 Clasificar cada resultado en: detección por aserción, error inesperado, mutante no detectado o línea base intacta
- [ ] 4.7 Verificar que ningún `KeyError` se contabiliza como detección de comportamiento
- [ ] 4.8 Verificar que la línea base sigue pasando sin mutación

## 5. R3-R04-01 / R3-R04-03 — Manifiesto estable

- [ ] 5.1 Determinar exactamente qué archivos se modifican al ejecutar los runners
- [ ] 5.2 Clasificar los artefactos en productos deterministas y resultados temporales
- [ ] 5.3 Separar generación, verificación y sellado en operaciones distintas
- [ ] 5.4 Hacer que la verificación sea de solo lectura e incapaz de regenerar artefactos
- [ ] 5.5 Excluir del manifiesto los artefactos que los runners regeneran
- [ ] 5.6 Eliminar la no determinación de los artefactos inestables
- [ ] 5.7 Verificar que dos ejecuciones consecutivas de la verificación no producen discrepancias de hash
- [ ] 5.8 Verificar que ningún archivo temporal sobrescribe un artefacto sellado

## 6. R3-R04-02 y directorios vacíos

- [ ] 6.1 Recalcular desde los artefactos: hashes, archivos, documentos, unidades, actividades, intersecciones, métricas, número de pruebas y enmiendas
- [ ] 6.2 Corregir las cifras inconsistentes en los informes, sin editar a mano
- [ ] 6.3 Calificar `18/18` como resultado exclusivo del experimento C y publicar las coincidencias residuales de A y B
- [ ] 6.4 Instalar el recálculo verificable que impida la deriva de cifras entre informe y artefacto
- [ ] 6.5 Revisar los nueve directorios vacíos contra el diseño aprobado
- [ ] 6.6 Poblar los que el diseño exige, con sus artefactos reales
- [ ] 6.7 Eliminar los que no forman parte del diseño aprobado
- [ ] 6.8 Confirmar que no se creó ningún archivo vacío para simular completitud

## 7. Cierre adversarial de R04

- [ ] 7.1 Construir la matriz de cierre: hallazgo, estado anterior, corrección aplicada, prueba, resultado reproducido, responsable y estado final
- [ ] 7.2 Verificar que los informes de auditoría originales de R04 permanecen sin modificar
- [ ] 7.3 Producir el documento de cierre o enmienda de R04
- [ ] 7.4 Entregar los controles al agente adversarial independiente para su reejecución
- [ ] 7.5 Verificar que el agente adversarial no participó en la construcción ni aprueba sus propias correcciones
- [ ] 7.6 Evaluar cada condición de desbloqueo contra la evidencia reproducida
- [ ] 7.7 Declarar `APRUEBA` únicamente si todas las condiciones se verifican; en caso contrario conservar `APRUEBA_CON_CONDICIONES` y registrar los pendientes

## 8. Verificación final

- [ ] 8.1 Ejecutar la suite completa de pruebas y confirmar que no hay regresiones
- [ ] 8.2 Ejecutar la guarda de privacidad y confirmar veredicto conforme y árbol inalterado
- [ ] 8.3 Confirmar que la fuente Excel y la bóveda de seudonimización no fueron modificadas
- [ ] 8.4 Confirmar que no se realizó ningún commit ni push
- [ ] 8.5 Validar el cambio con `openspec validate --strict`
