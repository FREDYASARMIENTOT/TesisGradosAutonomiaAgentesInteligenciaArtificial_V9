# Proposal — r04-reproducibility-and-security-remediation

## Why

Dos hechos verificados bloquean hoy la publicación y el cierre metodológico de la
tesis.

**1. La guarda de privacidad del repositorio es ella misma el portador de los datos
personales que dice eliminar.** El archivo
`PLATAFORMA_VALIDACION_EXPERIMENTAL_TESIS/scripts/verificar_sin_datos_reales.py`
define, en sus tuplas `SUSTITUCIONES` y `PROHIBIDOS`, los valores personales
**literales** (nombre completo, número de documento y nombre de docente) que la
guarda debía erradicar. La causa raíz no es un ejemplo mal elegido: es que el diseño
de la guarda **requiere conocer los valores reales** para poder buscarlos. Ese diseño
es incompatible con un repositorio público.

Consecuencias verificadas en esta propuesta:

- El árbol de trabajo contiene PII en **1 archivo** versionado (el propio verificador).
- El **historial** contiene PII en **8 archivos** repartidos en dos commits
  (`29b583c` y `c5773ed`), ambos **ya publicados** en `origin/master` de un
  repositorio público de GitHub.
- La guarda **se reescribe a sí misma** al ejecutarse (viola el principio de solo
  lectura) y, al hacerlo, **destruye sus propios fixtures**: convierte
  `("PERSONA SINTETICA DE PRUEBA", "PERSONA SINTETICA DE PRUEBA")`, dejando la
  verificación posterior sin capacidad de detección. La segunda ejecución ya no
  protege nada.

**2. R04 cerró con veredicto `APRUEBA_CON_CONDICIONES` y sus condiciones siguen
abiertas.** La auditoría adversarial independiente
(`SPRINT_03_SIMULACION_CORP_2026-1S_R04/09_AUDITORIA_ADV_R04/AUDITORIA_FINAL_R04.md`)
dejó dos hallazgos ALTOS abiertos (ADV-R04-08 reproducibilidad del diagnóstico,
ADV-R04-07 criterio de hipótesis nula in-falsable), uno ALTO parcialmente cerrado
(ADV-R04-05 pruebas mutantes vacuos) y tres hallazgos nuevos (R3-R04-01 manifiesto no
estable, R3-R04-02 cifras desactualizadas, R3-R04-03 manifiesto y artefactos
regenerados). Un séptimo (R2-R04-12, nueve directorios vacíos) permanece abierto.

El defecto más grave es ADV-R04-07: el criterio `observado <= max(H0)` **no puede
rechazar la hipótesis nula**, porque el máximo de `B` réplicas es un estadístico de
orden extremo que crece sin cota con `B`. Aumentar el cómputo **blinda** el resultado
en lugar de contrastarlo. Aplicado el criterio correcto (valor-p empírico), el
resultado publicado de R04 es `p ≈ 0,61`: **no se rechaza H0**. El criterio defectuoso
ocultaba precisamente ese resultado.

Además, el umbral `0,20` **no se deriva de H0**: el propio artefacto
`SUSTENTO_UMBRAL_E1B_R04.json` publica como umbrales resultantes `0,753127`,
`0,310248` y `0,398309`. El `0,20` es una **convención de dominio heredada** de un
umbral de exactitud (`exceso_sobre_azar`), reutilizada por analogía numérica.

**Por qué ahora.** V9 es el proyecto principal y debe evolucionar mediante cambios
controlados. La ronda R04 es la evidencia histórica que debe cerrarse correctamente
antes de que R05 se construya sobre ella. Publicar V9 hoy expondría datos personales;
declarar R04 `APRUEBA` hoy sería una afirmación falsa.

## What Changes

Este cambio **no** reescribe R04 ni altera sus datos. Corrige el software, el
procedimiento y los documentos de V9, y produce el cierre adversarial de R04.

### Privacidad y seguridad del repositorio

- Rediseñar `verificar_sin_datos_reales.py` para que **no contenga ningún valor
  personal**, ni como patrón a buscar. La guarda consultará las fuentes autorizadas
  **en memoria** y usará esos identificadores solo para escanear, sin imprimirlos ni
  persistirlos.
- Convertir la guarda en **estrictamente de solo lectura**: no debe modificar el
  repositorio que audita.
- Sustituir todo fixture por datos **completamente sintéticos**, generados con la
  forma del dato real pero sin corresponder a ninguna persona.
- Mantener el **control positivo** (debe detectar un dato sintético plantado y fallar
  si no lo detecta) y el **control negativo** (no debe marcar texto inocuo).
- Escanear **todas las extensiones** de archivos versionados, detectando binarios por
  intento de lectura y no por lista de extensiones.
- Verificar que no existan claves, `.env`, bóvedas ni bases de datos en Git.
- Producir el informe redactado `docs/SECURITY_PRIVACY_REMEDIATION_V9.md` y el
  **procedimiento de limpieza histórica** (documentado, no ejecutado).

### Reproducibilidad y cierre de R04

- **ADV-R04-08**: reejecutar el comando del diagnóstico, publicar la salida real,
  reescribir la causa raíz y distinguir filas brutas de Excel, registros útiles y
  filas de pie de impresión.
- **ADV-R04-07**: sustituir `observado <= max(H0)` por un contraste preespecificado con
  estadístico definido a priori, distribución nula reproducible, número de réplicas
  fijado antes del análisis, valor-p empírico, semilla registrada, error de Monte
  Carlo y criterio de rechazo declarado. El umbral `0,20` pasa a declararse
  **convención de dominio**.
- **ADV-R04-05**: eliminar la sección vacua de los cinco `test_rol_f*` e implementar
  mutantes que alteren de verdad el comportamiento del motor, verificando que cada
  prueba de rol detecta una alteración real.
- **R3-R04-01 / R3-R04-03**: separar estrictamente generación, verificación (solo
  lectura) y sellado final del manifiesto.
- **R3-R04-02**: recalcular las cifras desde los artefactos y calificar `18/18` como
  resultado **exclusivo del experimento C**.
- **R2-R04-12**: poblar o eliminar los nueve directorios vacíos según el diseño
  aprobado, sin crear archivos vacíos para simular completitud.

### Cierre adversarial

- Producir la matriz hallazgo → estado anterior → corrección → prueba → resultado →
  responsable → estado final.
- Que un agente adversarial **independiente** reejecute los controles.
- Conservar `APRUEBA_CON_CONDICIONES` si las condiciones no se cumplen.

## Capabilities

### New Capabilities

- `seguridad/privacidad-repositorio`: la guarda que demuestra que el repositorio
  versionado no expone datos personales ni secretos, sin ser ella misma portadora de
  esos datos, y el procedimiento de limpieza histórica.
- `metodologia/reproducibilidad-experimental`: las condiciones que debe cumplir un
  resultado experimental para considerarse reproducible y auditable de forma
  independiente — contraste estadístico falsable, manifiesto estable, pruebas
  mutantes efectivas y coherencia entre informes y artefactos.

### Modified Capabilities

Ninguna. `openspec/specs/` está vacío: V9 se inicializó con OpenSpec pero sin
especificaciones base, por lo que no existe capacidad previa cuyos requisitos cambien.
Este cambio introduce las dos primeras.

## Impact

- **Código**: `scripts/verificar_sin_datos_reales.py` (rediseño completo),
  `tests/privacy/test_compuerta_privacidad.py` (fixtures sintéticos),
  `tests/adversarial/` (pruebas mutantes).
- **Documentos**: `docs/SECURITY_PRIVACY_REMEDIATION_V9.md` (nuevo),
  `README.md` y `CHANGELOG.md` (la descripción de la guarda deja de ser inexacta).
- **R04 (V8, histórico)**: se produce documentación de cierre y enmienda **sin
  sobrescribir** los informes de auditoría originales.
- **Historial Git y publicación**: la PII publicada en `origin/master` requiere
  limpieza de historial y coordinación con GitHub. **Se documenta y se prepara; no se
  ejecuta sin autorización expresa del investigador.**
- **Riesgo si no se aplica**: los datos personales de una persona real permanecen
  publicados en un repositorio público, y R04 sostiene un contraste estadístico
  in-falsable.
