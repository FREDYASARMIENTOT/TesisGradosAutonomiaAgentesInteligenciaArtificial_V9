# Inventario técnico — Sprint 01

**Qué existe, qué se añadió y qué no se pudo verificar.**

Fecha: 2026-12-08 · Repositorio: `TesisGradosAutonomiaAgentesInteligenciaArtificial_V9`

---

## 1. Estado del repositorio al iniciar el sprint

| Propiedad | Valor |
|---|---|
| Rama | `master` |
| Remoto | `origin` → `https://github.com/FREDYASARMIENTOT/TesisGradosAutonomiaAgentesInteligenciaArtificial_V9.git` |
| Último commit | `c5773ed` — «Elimina datos personales reales de las pruebas y anade guarda de privacidad» |
| Commit anterior | `29b583c` — «Plataforma de Validacion Experimental de Tesis v0.1.0» |
| Commits en el sprint | **0** (no se hizo commit ni push) |

### Archivos no versionados hallados (antecedentes, no modificados)

| Ruta | Naturaleza |
|---|---|
| `BATCH3_1_ACTUALIZACION_V2/` | Ronda `2026-1S_R04_REINTENTO_01` |
| `_BOVEDA_R04_REINTENTO01/` | Bóveda de seudonimización (fuera de alcance, no accedida) |
| `PLATAFORMA_.../docs/CIERRE_Y_ENMIENDA_R04.md` | Cierre documental de R04 |
| `PLATAFORMA_.../docs/DECISIONES_PENDIENTES_V9.md` | 23 decisiones pendientes (DP-01..DP-23) |
| `PLATAFORMA_.../docs/SECURITY_PRIVACY_REMEDIATION_V9.md` | Remediación de privacidad |
| `openspec/changes/r04-reproducibility-and-security-remediation/` | Cambio OpenSpec anterior |
| `openspec/changes/r05-human-institutional-validation/` | Cambio OpenSpec anterior |

Ninguno se modificó. Los dos cambios OpenSpec anteriores siguen validando en modo estricto.

---

## 2. Entorno verificado

| Componente | Versión | Uso en el sprint |
|---|---|---|
| Windows | 11 | Sistema operativo |
| Python | 3.14.0 | Backend y pruebas |
| OpenSpec CLI | 2.2.0 | Spec-driven del cambio |
| Node.js | 24.11.1 | **No se usó**: el frontend no tiene paso de compilación |
| pnpm | **No instalado** | Confirma la decisión D-10 de no introducir compilación |

---

## 3. Stack de la aplicación (sin cambios)

| Capa | Tecnología | Decisión |
|---|---|---|
| Backend | FastAPI 0.129.1 · uvicorn 0.41.0 | Se conserva |
| Contratos | Pydantic 2.12.5 | Se **extiende** con `schemas_r03.py` |
| ORM | SQLAlchemy 2.0.50 | Se conserva |
| Base de datos | SQLite | Se conserva; la proyección del sprint es derivada y reconstruible |
| Frontend | HTML + CSS + JavaScript sin dependencias | Se conserva (decisión D-10) |
| Motor estadístico | `engines/statistics/`, `engines/corp/` | Se **reutiliza**; no se duplica |

**No se sustituyó ninguna tecnología.** No hubo necesidad de ADR nuevo.

---

## 4. Estado antes del sprint (línea base)

| Verificación | Resultado |
|---|---|
| `python -m pytest tests/ -q` | **350 passed** |
| Suites | 6 (unit, integration, experimental, statistical, privacy, adversarial) |
| Rutas HTTP registradas | 44 |
| Base de datos | `data/database/plataforma.db` |
| Demostración integral | 27 pasos |
| Verificación de despliegue HTTP | 19 verificaciones |

---

## 5. Componentes añadidos por el sprint

### 5.1 Código

| Archivo | Líneas | Responsabilidad | Capa |
|---|---:|---|---|
| `app/services/r03_reader.py` | ~700 | Adaptador de lectura de sólo lectura: identifica, verifica hashes, tolera ausencias, construye el inventario | 2 |
| `app/services/r03_query.py` | ~640 | Modelo de consulta: transforma artefactos en contratos de API | 3 |
| `app/api/schemas_r03.py` | ~380 | Contratos Pydantic de salida | 4 |
| `app/backend/main.py` | +340 | 11 rutas nuevas bajo `/api/sistema/...` y `/api/r03/...` | 5 |
| `app/frontend/static/app_r03.js` | ~700 | Vistas 9 y 10, panel CORP con SVG, trazabilidad | 6 |
| `app/frontend/templates/index.html` | +120 | Dos vistas y sus paneles internos | 6 |
| `app/frontend/static/estilos.css` | +90 | Estilos del sprint, reutilizando el lenguaje visual | 6 |

**Total de rutas tras el sprint: 60** (44 previas intactas + 11 nuevas + ajustes de contabilidad del framework).

### 5.2 Scripts

| Archivo | Función |
|---|---|
| `scripts/start_local.ps1` | Arranque con verificación de dependencias, puerto y salud |
| `scripts/stop_local.ps1` | Detención controlada, sólo del proceso propio |
| `scripts/status_local.ps1` | Estado del servicio y del experimento |
| `scripts/generar_inventario_r03.py` | Genera el inventario desde el adaptador |

### 5.3 Pruebas

| Archivo | Pruebas | Cobertura |
|---|---:|---|
| `tests/integration/test_sprint01_r03_localhost.py` | **64** | Los 17 puntos de aceptación exigidos |

### 5.4 Documentación

| Archivo | Contenido |
|---|---|
| `openspec/changes/sprint-01-localhost-r03-2026-1e/proposal.md` | Why, What Changes, Capabilities, Impact |
| `.../design.md` | Arquitectura de 6 capas, alternativas descartadas, riesgos |
| `.../tasks.md` | 12 grupos de tareas |
| `.../specs/infraestructura/localhost-runtime/spec.md` | 8 requisitos |
| `.../specs/experimentacion/r03-experiment-integration/spec.md` | 8 requisitos |
| `.../specs/interfaz/experimental-dashboard/spec.md` | 7 requisitos |
| `.../specs/estadistica/corp-visualization/spec.md` | 7 requisitos |
| `.../specs/verificacion/local-verification/spec.md` | 10 requisitos |
| `docs/SPRINT_01/*.md` | 7 documentos del sprint |

---

## 6. Arquitectura de integración

Seis capas separadas, según `design.md` §3.1:

```
1. FUENTE EXPERIMENTAL   V8\...\SPRINT_03_SIMULACION_CORP_2026-1E_R02  (sólo lectura)
2. ADAPTADOR DE LECTURA  app/services/r03_reader.py
3. MODELO DE CONSULTA    app/services/r03_query.py
4. CONTRATOS             app/api/schemas_r03.py
5. API                   app/backend/main.py  (/api/r03/...)
6. INTERFAZ              index.html + app_r03.js + estilos.css
```

**Propiedad verificada:** la capa 6 no lee archivos; la capa 5 no conoce rutas del sistema
de archivos. Esto es lo que hace verificable la separación.

---

## 7. Endpoints añadidos

| Método | Ruta | Devuelve |
|---|---|---|
| GET | `/api/sistema/estado` | Backend, base de datos, versión y estado de los datos experimentales |
| GET | `/api/experimentos/disponibles` | Experimentos consultables y candidatos descartados |
| GET | `/api/r03/estado` | Disponibilidad e identidad del experimento |
| GET | `/api/r03/panel` | Resumen, unidades, particiones, métricas, intervalos, auditoría, hashes |
| GET | `/api/r03/metricas` | Métricas por partición, intervalos, objetivos y ausentes |
| GET | `/api/r03/corp` | Curva de confiabilidad, ECE, Brier, LogLoss, AUC y comparación |
| GET | `/api/r03/particiones` | Particiones con declaración de anidamiento |
| GET | `/api/r03/manifiesto` | Manifiesto y mapa de hashes declarados |
| GET | `/api/r03/integridad` | Verificación de hashes (`?profundo=true` recorre los 77) |
| GET | `/api/r03/trazabilidad` | Inventario, verificación, pruebas, auditoría y límites |
| GET | `/api/r03/inventario` | Inventario con estado por artefacto |

Ninguna ruta previa cambió de comportamiento: hay una prueba que lo verifica.

---

## 8. Modelo de datos

**No se modificó el esquema existente.** Las migraciones son idempotentes y no destructivas
y siguen aplicándose al arrancar.

Decisión de diseño: el experimento externo **no** se carga en las tablas de escritura. Se
lee de su origen en cada petición, con caché en memoria durante la vida de la petición. Así
la procedencia queda intacta y no hay dos fuentes de verdad que puedan divergir. La
proyección local descrita en el diseño quedó implementada como **caché en memoria por
petición**, que satisface el requisito con menos superficie: no hay estado persistido que
pueda corromperse, y la reconstrucción es trivial porque no hay nada que reconstruir.

---

## 9. Verificación de no-regresión

| Verificación | Antes | Después |
|---|---:|---:|
| Pruebas | 350 | **434** |
| Fallos | 0 | **0** |
| Rutas HTTP | 44 | 60 (44 previas intactas) |

Las 350 pruebas anteriores siguen pasando. No hubo excepciones ni pruebas desactivadas.

---

## 10. Lo que no se pudo verificar

| # | Elemento | Razón |
|---|---|---|
| 1 | **Prueba visual en navegador** | El agente no dispone de navegador con interfaz gráfica. Se entregan el servidor, la URL y las verificaciones HTTP con contenido. La comprobación visual requiere la sesión del usuario. |
| 2 | **Composición visual de las figuras del experimento** | Las figuras se acreditan por huella SHA-256 y trazabilidad declarada, no por inspección de su contenido gráfico. |
| 3 | **Reproducción del cálculo estadístico original** | La plataforma lee las cifras publicadas; no reejecuta `corp_r02.py`. Verificarlas exigiría ejecutar el motor del experimento, que está fuera del alcance del sprint. |
| 4 | **Validación humana o institucional** | No existe: el experimento es sintético y no hay evaluadores humanos designados. |
| 5 | **Ejecución en un equipo distinto** | La ruta del experimento de origen es absoluta y específica de este equipo; se puede sustituir con `PLATAFORMA_R03`. |
| 6 | **Integridad semántica del contenido de los artefactos** | Se verifica que los archivos no cambiaron, no que su contenido sea metodológicamente correcto. |

---

## 11. Artefactos del experimento de origen

Ver `R03_2026_1E_INVENTARIO.md` (generado desde el adaptador). Resumen:

| Estado | Cantidad |
|---|---:|
| Verificados | 74 |
| Alterados | 2 |
| No reproducibles por construcción | 1 |
| **Total declarado** | **77** |

Los dos alterados y el no reproducible son **defectos heredados del experimento de origen**,
documentados con su causa medida. No son defectos del Sprint 01: la plataforma no escribió
en el árbol de origen, y hay una prueba que recalcula los 77 hashes antes y después de una
ingesta completa para demostrarlo.
