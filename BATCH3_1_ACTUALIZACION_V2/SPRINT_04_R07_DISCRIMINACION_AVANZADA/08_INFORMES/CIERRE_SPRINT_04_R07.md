# CIERRE DEL SPRINT 04 / R07

**Repositorio:** `D:\Proyectos\TesisGradosAutonomiaAgentesInteligenciaArtificial_V9`
**Sprint:** `SPRINT_04_R07_DISCRIMINACION_AVANZADA`
**Rama:** `feature/sprint-03-r06-simulacion-evolucion`
**Commit base:** `34c2256dcefb9ca5ab3e885a50be399697c8f15a` (**sin cambios**)
**Fecha de cierre:** 2026-12-10 · **Idioma:** español de Colombia (es-CO)

---

## Estado final

```
R07_EJECUTADO_CON_DISCRIMINACION_PARCIAL
```

**Justificación del estado.** Se ejecutó el experimento completo en ambos escenarios y
periodos, con todas las verificaciones de independencia superadas. La discriminación es
alta en términos numéricos, pero **tautológica** en el escenario institucional: la
referencia es **97,94 %** reproducible por la regla `docentes>0` sobre el universo
completo. Por eso **no** se usa `R07_EJECUTADO_CON_DISCRIMINACION_UTIL`, que sugeriría
una capacidad predictiva que no está demostrada.

Ningún estado incluye `VALIDADO`.

---

## Resumen de ejecución

| Aspecto | 2026-1S | 2026-1E |
|---|---|---|
| Universo | 4.274 unidades | 2.123 unidades |
| Muestra | 100 | 100 |
| Referencia (pos/neg) | 58 / 42 | 38 / 62 |
| Coincidencia con autoridad | 0,42 | 0,62 |
| Estrategia | E1 mejor juez | E1 mejor juez |
| CV anidada | 0,971 | 0,960 |
| AUC TEST (una vez) | 1,000 | 1,000 |
| Escalamiento HITL | 0,09 | 0,14 |
| Fuente modificada | No | No |

**Benchmark sintético:** AUC **0,9986 / 0,9860 / 0,9659** (ruido 0,05 / 0,15 / 0,30).
Permutación: **0,496857** sobre 100 repeticiones → sin fuga.

*Cifras corregidas por la reconciliación científica (véase
`09_AUDITORIA/RECONCILIACION_CIENTIFICA_R07.md`). Se citaban 0,998 / 0,990 / 0,971 y
0,4969, de una corrida anterior con 30 permutaciones.*

---

## Verificaciones superadas

| Verificación | Resultado |
|---|---|
| Firma del oráculo sin predicciones | `PASA` |
| Argumentos prohibidos rechazados (11) | `TypeError` en todos |
| Prueba contrafactual | `PASA` |
| Guarda estructural de temporalidad (100 unidades) | `PASA`, 0 fallos |
| Determinismo de la trayectoria | `PASA` |
| Sin fuga entre particiones | `PASA` |
| Separación de escenarios | `PASA` |
| Permutación del benchmark | `PASA` |
| Hash de rúbrica idéntico entre periodos | `PASA` |
| Segunda evaluación del ciego | imposible por construcción |
| Autoridad institucional otorgada | ninguna |
| Integridad de la fuente | hash idéntico |
| R01–R06 intactas | `git status` sin cambios |

---

## Defectos detectados y corregidos

| # | Sev. | Defecto | Origen | Estado |
|---|---|---|---|---|
| D-01 | CRÍTICO | Referencia degenerada (100 pos / 0 neg) | Constructor | Resuelto |
| D-02 | CRÍTICO | La rúbrica consumía `inscritos` (POSTERIOR) | Auditoría A-01 | Resuelto |
| D-03 | ALTO | Documentación declaraba peso 1,5 para el uso | Auditoría A-02 | Resuelto |
| D-04 | MEDIO | Acta del ciego no ejercida | Auditoría A-03 | Resuelto |
| D-05 | MEDIO | `completitud_efectiva` devolvía 0,0 sin campos | Constructor | Resuelto |
| D-06 | MEDIO | Permutación medida en muestra → falso positivo | Constructor | Resuelto |

**Ningún hallazgo crítico queda abierto.**

---

## Pruebas

| Suite | Pasan | Fallan |
|---|---:|---:|
| `tests/r07` (nuevas) | **75** | 0 |
| Suites rápidas completas | **842** | 0 de código |
| Entorno (sandbox) | — | 4 fallos + 67 errores `PermissionError` |

Los fallos de entorno son **idénticos antes y después** de los cambios y provienen de la
restricción de escritura del sandbox en el directorio temporal, no del código.

---

## Git

| Aspecto | Estado |
|---|---|
| Rama | `feature/sprint-03-r06-simulacion-evolucion` |
| HEAD | `34c2256` (sin cambios) |
| Commits realizados | **0** |
| Push realizados | **0** |
| R01–R06 modificadas | **Ninguna** |
| `10_RefeConten` modificado | **No** |
| `openspec/specs/**` modificado | **No** |
| `SPRINT_04_EVOLUCION_METODOLOGICA` modificado | **No** |
| Change `sprint-04-evolucion-skills-frontend` | **Sin tocar** |

**La publicación es decisión del investigador.** No se ejecutó `git commit` ni `git push`.

**Validación OpenSpec:** `Change 'sprint-04-r07-discriminacion-avanzada' is valid`
(55/58 tareas completas).

---

## Entregables generados

| Carpeta | Contenido | Estado |
|---|---|---|
| `00_DISENO` | 8 documentos de la fase de diseño | Completo |
| `01_ORACULO` | Contrato del oráculo, rúbrica, pruebas de independencia | Completo |
| `02_ALGORITMO` | Jueces, discriminador, estrategias, configuración | Completo |
| `03_DATASETS` | Manifiestos de reproducibilidad por periodo | Completo |
| `04_RESULTADOS` | Resultado completo y resumen por periodo | Completo |
| `05_ITERACIONES` | Iteración 0 y registro de correcciones | En informes |
| `06_GRAFICAS` | `datos_graficas.json` (series) | Parcial: sin PNG |
| `07_EXPORTACIONES` | Tabla de trazabilidad con etapa alcanzada | Completo |
| `08_INFORMES` | Ejecutivo, científico, limitaciones, matriz, cierre | Completo |
| `09_AUDITORIA` | Informe adversarial + resolución de hallazgos | Completo |
| `10_PRESENTACION` | PPTX con notas | **Pendiente** |
| `11_EVOLUCION_METODOLOGICA` | Catálogo 34→44, changelog, historial | Completo |

**Código:** 11 módulos de núcleo, 4 servicios de aplicación, 75 pruebas.
**Evolución:** 10 lecciones nuevas, 4 marcadas no concluyentes.

---

## Condiciones de parada evaluadas

**Ninguna condición de parada definitiva se activó.** Dos se activaron temporalmente y se
corrigieron con verificación:

1. **Fuga temporal** (A-01): la rúbrica consumía evidencia posterior. Corregida; se
   verificó que la guarda **detecta** el defecto al reintroducirlo.
2. **Clases degeneradas** (D-01): 100 positivos / 0 negativos. Corregido por **regla**
   (umbral y dimensiones esenciales), no alterando datos ni etiquetas.

---

## Lo que R07 demuestra

1. La causa raíz de R06 está **identificada y medida**: la referencia era un sorteo.
2. Corregir la referencia **restituye la posibilidad de discriminar**: las correlaciones
   juez–referencia pasan de ≈ 0 a 0,31–0,72.
3. La trayectoria institucional es **determinista dada la evidencia** (R06 cambiaba 30/30
   con la semilla).
4. La separación de constructos es **verificable por prueba** (C3 = 0,0).
5. El benchmark sintético **funciona** con no fuga verificada por 100 permutaciones.
6. El algoritmo **se abstiene y escala**; no adquiere autoridad institucional.

## Lo que R07 NO demuestra

- Que el algoritmo haya aprendido calidad institucional independiente.
- Que exista validación humana o institucional real.
- Que los resultados generalicen a otros dominios.
- Que un flujo sea superior a otro.
- Que R07 esté validado.

---

## Declaraciones prohibidas no emitidas

`VALIDACION_HUMANA_REAL` · `VALIDACION_INSTITUCIONAL_REAL` ·
`INSTITUCIONALIZADO_VERIFICADO` · `GENERALIZACION_EMPIRICA_ENTRE_DOMINIOS` ·
`SUPERIORIDAD_DE_UN_FLUJO` · `R07_VALIDADO`

---

## Siguientes pasos sugeridos

1. Generar el PPTX de presentación y las figuras PNG desde `datos_graficas.json`.
2. Recalcular el bootstrap **agrupado por asignatura o docente** (hoy es por filas).
3. Diseñar la validación humana real, hoy `EVALUACION_HUMANA_NO_DISPONIBLE`.
4. Construir el objetivo **independiente** de predicción de uso operativo, con su propia
   etiqueta y temporalidad.
5. Si se desea un AUC institucional interpretable, obtener una referencia **externa** que
   no se construya con las mismas evidencias que el modelo recibe.
