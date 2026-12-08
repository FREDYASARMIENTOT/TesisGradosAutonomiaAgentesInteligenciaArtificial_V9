# Evidencia de verificación local — Sprint 01

**Fecha:** 2026-12-08
**Entorno:** Windows 11 · Python 3.14.0 · OpenSpec 2.2.0
**URL verificada:** `http://127.0.0.1:8077`
**Puerto:** 8077 (loopback exclusivamente)

---

## 1. Arranque verificado

El arranque se ejecutó con el script real y se comprobó la salud por HTTP con contenido, no
sólo la existencia del proceso.

```
=== Plataforma de Validación Experimental de Tesis — arranque local ===
[INFO] Solicitud de arranque en 127.0.0.1:8077
[1/5] Verificando dependencias…      Dependencias OK.
[2/5] Comprobando el puerto 8077…    Puerto libre.
[3/5] Iniciando el backend…          Servicio escuchando en el puerto 8077 con PID 16824
[4/5] Comprobando la salud…          Backend saludable.
[5/5] Comprobando R03 2026-1E…

=== SERVICIO EN MARCHA ===
  URL          : http://127.0.0.1:8077
  Documentación: http://127.0.0.1:8077/docs
  PID          : 16824
  Versión      : 0.1.0
  Base de datos: sqlite
  R03 2026-1E  : disponible=True · periodo=2026-1E · verificación=CON_DISCREPANCIAS
```

**Nota sobre `CON_DISCREPANCIAS`:** el arranque informa este estado en lugar de `VERIFICADO`
porque la verificación de integridad del árbol completo detecta dos artefactos cuyo hash no
coincide con el manifiesto. Es el comportamiento correcto: el experimento es consultable,
pero su verificación no está limpia y el sistema lo dice. Ocultarlo habría sido el defecto.

---

## 2. Verificación HTTP con contenido

Ejecutada con `scripts/verificar_sprint01_http.py`. Cada comprobación exige **contenido
coherente** y lo contrasta con el artefacto de origen cuando aplica. Un endpoint que
responde 200 sin datos útiles cuenta como fallo.

```
RESULTADO: 20 PASA · 0 FALLA · 20 comprobaciones
```

| # | Prueba | Evidencia observada |
|---|---|---|
| 1 | Página principal sirve las vistas del experimento | contiene `vista-experimentos`, `vista-r03`, `panel-corp`, `data-vista=r03` |
| 2 | Health del backend con contenido | `estado=operativa version=0.1.0 bd=sqlite` |
| 3 | Estado del sistema con datos experimentales | `backend=operativo datos.disponible=True esquema_al_dia=True` |
| 4 | Endpoint de experimentos lista R03 2026-1E | 1 disponible · `periodo=2026-1E` · **22 candidatos descartados** |
| 5 | Estado de R03 identifica el experimento | `disponible=True identidad=True periodo=2026-1E verificacion=CON_DISCREPANCIAS` |
| 6 | Panel de R03 con particiones y métricas | 3 particiones · 3 métricas · `unidades=1065` |
| 7 | El panel declara que `test_ciego` es subconjunto de `test` | `test_ciego.subconjunto_de=test` |
| 8 | Métricas con intervalos de confianza | 2 intervalos (AUC bootstrap y sensibilidad Wilson/CP) |
| 9 | CORP publica curva coherente y descarta las incoherentes | **1 curva publicada, 2 descartadas**, `cobertura_no_clasificables=263` |
| 10 | CORP declara la definición binaria completa | positivo / negativo / no clasificables |
| 11 | CORP compara antes y después de calibrar | 3 particiones con ECE antes > después |
| 12 | Manifiesto publica los hashes declarados | 77 hashes · `id=SPRINT_03_SIMULACION_CORP_2026-1E_R02` |
| 13 | Integridad verifica el árbol completo por omisión | `verificados=74 de 77 · alterados=2 · no_reproducibles=1` |
| 14 | Integridad parcial no afirma integridad global | `es_completa=False intacto_global=None no_verificados=74` |
| 15 | Trazabilidad con inventario completo | 77 artefactos · esenciales 3/3 · 7 limitaciones |
| 16 | Inventario con uso y limitaciones por artefacto | 77 artefactos, todos con uso y limitaciones |
| 17 | Toda métrica declara su artefacto de origen | 3 métricas y 4 bloques, todos con artefacto |
| 18 | La leyenda sintética se propaga | contiene «DEMOSTRACIÓN SINTÉTICA — NO REPRESENTA VALIDACIÓN HUMANA REAL» |
| 19 | Recursos estáticos del módulo servidos | `app_r03.js` · 34.481 bytes |
| 20 | Estilos del sprint servidos | `estilos.css` · 9.827 bytes |

**Evidencia persistida:** `artifacts/audit/verificacion_sprint01_http.json`

---

## 3. Batería de pruebas

| Batería | Pasadas | Fallidas |
|---|---:|---:|
| Sprint 01 (`test_sprint01_r03_localhost.py`) | **84** | **0** |
| Completa (`tests/`) | **434** | **0** |
| Línea base (antes del sprint) | 350 | 0 |

**Sin regresiones.** Las 350 pruebas que existían antes siguen pasando; no se desactivó
ninguna ni se declaró ninguna excepción.

**Evidencia:** `docs/SPRINT_01/MATRIZ_PRUEBAS_SPRINT_01.md` (generado desde la ejecución real).

---

## 4. Verificación de integridad del experimento

```
profundo=True  es_completa=True  intacto_global=False
verificados=74  alterados=2  no_reproducibles=1  ausentes=0  no_declarados=0

ALTERADOS:
  RESULTADOS_PRUEBAS_R02.json                    (mtime 03:41:45, sello 03:41:38)
  10_PRUEBAS/RESULTADOS_PRUEBAS_SUBAGENTE_3_R02.json  (mtime 03:41:44, sello 03:41:38)
NO_REPRODUCIBLE:
  MANIFIESTO_INTEGRIDAD_R02.json  (declara su propio hash: 22.541 declarados vs 23.145 reales)
```

**Causa determinada por medición:** los dos artefactos alterados se escribieron **después**
de que el manifiesto los sellara. Es un defecto **heredado del experimento de origen**, no
del Sprint 01.

**Prueba de que la plataforma no causó esas alteraciones:** la prueba
`test_p12_la_ingesta_no_modifica_el_origen` recalcula los 77 hashes antes y después de una
ingesta completa (panel, CORP, trazabilidad, manifiesto e inventario) y compara. Los cuatro
conjuntos —verificados, alterados, ausentes, no reproducibles— son idénticos.

---

## 5. Privacidad verificada

| Comprobación | Resultado |
|---|---|
| Respuestas de la API sin datos personales | Verificado por recorrido estructural del JSON (sólo valores de tipo cadena) |
| Scripts sin credenciales ni correos | Verificado sobre el código de los tres scripts |
| Registros sin datos personales | Sólo marcas de tiempo, puerto, PID y versión |
| Guarda de privacidad del repositorio ejecutada | Se ejecuta y produce veredicto |
| Control positivo del detector | Incluido en la prueba: detecta un caso deliberado |

**Sobre los falsos positivos que produjo esta verificación.** La primera versión raspaba el
texto serializado buscando `\b\d{6,10}\b` y produjo tres falsos positivos seguidos:
`20261207` (semilla del bootstrap), `875395` (microsegundos de una marca ISO) y `359076`
(tamaño en bytes de un artefacto). El problema no era el patrón, sino inspeccionar texto
donde un número no tiene tipo ni contexto. La corrección fue **recorrer el JSON por
estructura** y examinar sólo valores de cadena. Se conserva el control positivo para que la
prueba no pase por vacío.

---

## 6. Solo lectura del origen

| Comprobación | Resultado |
|---|---|
| Apertura en modo binario de lectura | `r03_reader.py` abre con `"rb"` / `"r"`; verificado estáticamente |
| Ausencia de operaciones de escritura en el adaptador | Verificado: sin `open("w")`, `write_text`, `unlink`, `rmtree` |
| Hashes del árbol antes y después de la ingesta | Idénticos en los cuatro conjuntos |
| Cifras consultadas | Coinciden exactamente con el artefacto (sin aritmética intermedia) |

---

## 7. Detención controlada

```
=== Detención del servicio local ===
  Proceso registrado: PID 12188 · puerto 8077
  Deteniendo el proceso…
  Servicio detenido. El puerto 8077 quedó libre.
  Archivo de estado eliminado.
```

El ciclo arranque → estado → detención → rearranque se ejecutó completo y sin procesos
huérfanos. El script de detención verifica la identidad del proceso antes de terminar nada y
se niega si el identificador corresponde a un programa que no es del proyecto.

---

## 8. Lo que NO se pudo verificar

| # | Elemento | Razón |
|---|---|---|
| 1 | **Prueba visual en navegador** | El agente no dispone de navegador con interfaz gráfica. Se entregan el servidor, la URL y las 20 verificaciones HTTP con contenido. **La comprobación visual requiere la sesión del usuario.** |
| 2 | Composición visual de las figuras del experimento | Se acredita su huella y trazabilidad, no su contenido gráfico |
| 3 | Reproducción del cálculo estadístico original | La plataforma lee las cifras publicadas; no reejecuta el motor del experimento |
| 4 | Validación humana o institucional | No existe: el experimento es sintético |
| 5 | Ejecución en otro equipo | La ruta del origen es absoluta y específica de este equipo; sustituible con `PLATAFORMA_R03` |
| 6 | Integridad semántica del contenido | Se verifica que los archivos no cambiaron, no que sean metodológicamente correctos |
| 7 | Corrección de un tercero independiente | La auditoría y la revisión fueron hechas por agentes, no por una persona ni por un modelo independiente del constructor |

---

## 9. Conclusión de la verificación

La aplicación **arranca**, el backend **responde con contenido**, R03 2026-1E **se identifica
sin ambigüedad** y sus métricas y su evaluación CORP se **muestran con trazabilidad**, sin
escribir en el origen y sin inventar valores ausentes.

Los defectos encontrados durante el sprint —14 en total, entre la auditoría adversarial y la
revisión independiente— se corrigieron y cada uno quedó fijado con una prueba de regresión.
Los que no son corregibles desde esta plataforma —dos artefactos alterados y un manifiesto
autorreferente en el experimento de origen— se declaran con su causa medida en lugar de
ocultarse.
