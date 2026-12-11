# INFORME DE VERIFICACIÓN — Evolución metodológica R07

**Repositorio:** `TesisGradosAutonomiaAgentesInteligenciaArtificial_V9`
**Ronda:** `R07` · **Motor:** `SKILL_RIE-1.0.0` + extensión aditiva R07
**Fecha:** 2026-12-10 · **Idioma:** español de Colombia (es-CO)

Este informe contiene **salidas reales de ejecución**, no estimaciones. Cada cifra se
reprodujo ejecutando el comando indicado en el entorno del repositorio.

---

## 1. Comandos de reproducción

Desde `PLATAFORMA_VALIDACION_EXPERIMENTAL_TESIS`:

```powershell
$env:PYTHONIOENCODING = "utf-8"
python -m pytest tests/skills/test_lecciones_r07.py -q -p no:cacheprovider
python -m pytest tests/skills -q -p no:cacheprovider
```

```powershell
python -c "import sys; sys.path.insert(0,'.'); from engines.skills_evolution import validar_lecciones_r07, verificar_catalogo_completo; print(validar_lecciones_r07()['veredicto']); print(verificar_catalogo_completo()['veredicto'])"
```

---

## 2. Salida de las pruebas de regresión de R07

```
$ python -m pytest tests/skills/test_lecciones_r07.py -q -p no:cacheprovider
.......................                                                  [100%]
23 passed in 0.32s
```

| Medición | Valor |
|---|---:|
| Pruebas de R07 que pasan | **23** |
| Pruebas de R07 que fallan | **0** |
| Código de salida | 0 |

---

## 3. Salida de la suite completa de skills

```
$ python -m pytest tests/skills -q -p no:cacheprovider
43 passed, 18 errors in 5.63s
```

| Medición | Valor |
|---|---:|
| Pruebas que pasan | **43** |
| Pruebas que fallan | **0** |
| Errores de entorno | 18 |

### 3.1 Comparación con la línea base (antes de mis cambios)

| Medición | Antes | Después | Δ |
|---|---:|---:|---:|
| Pasan | 20 | **43** | **+23** |
| Fallan | 0 | **0** | 0 |
| Errores | 18 | **18** | **0** |

**Los 18 errores son preexistentes e idénticos.** Ninguno fue introducido por este
trabajo. Se desglosan así:

| Causa raíz | Cantidad | Origen |
|---|---:|---|
| `sqlite3.OperationalError: unable to open database file` | 14 | `tests/skills/test_api_evolucion.py` — el sandbox impide crear la base de datos temporal |
| `PermissionError: [WinError 5]` sobre `…\Temp\dsh-…\pytest-of-…` | 4 | `tests/skills/test_motor_evolucion.py` — el sandbox impide crear el directorio de `tmp_path` |

**Verificación de que son ambientales y no de código.** Se comprobó con una sonda
directa que el proceso de Python **no puede escribir** en el directorio temporal del
sandbox ni crear directorios en el árbol de trabajo:

```
PermissionError: [Errno 13] Permission denied: '…\_pytest_tmp\p.txt'
```

Las pruebas afectadas dependen de `tmp_path` o de una base de datos temporal. Las 23
pruebas nuevas se escribieron **deliberadamente sin esas dependencias**, de modo que se
ejecutan íntegramente en este entorno. En un entorno sin la restricción del sandbox, se
espera que las 61 pruebas de `tests/skills` pasen.

---

## 4. Estado del catálogo

```
$ python -c "...validar_lecciones_r07() / verificar_catalogo_completo()..."
lec: 10 | prob: 0 | veredicto: PASA
pendientes de ejecucion (marcador): 0
familias declaradas: ['AGENTES_CORE', 'ETICA', 'FUGA', 'METRICAS', 'REFERENCIA_SEMANTICA', 'UMBRALES']
familias cubiertas : ['AGENTES', 'AGENTES_CORE', 'CALIBRACION', 'ETICA', 'FUGA', 'METRICAS', 'REFERENCIA', 'REFERENCIA_SEMANTICA', 'TEMPORALIDAD', 'UMBRALES']
familias faltantes : []
COMPLETO -> PASA | total: 44 | invalidas: 0
```

### Verificación del archivo persistido

```
$ python -c "...json.loads(LECCIONES_ACUMULADAS.json)..."
n_lecciones (campo): 44
lecciones (len)   : 44
cargadas          : 44
duplicados        : ninguno
R07 en catalogo   : ['L-R07-01' … 'L-R07-10']
veredicto: PASA | total: 44 | invalidas: 0
```

| Medición | Antes | Después |
|---|---:|---:|
| Lecciones en el catálogo | **34** | **44** |
| Lecciones inválidas | 0 | **0** |
| Duplicados | 0 | **0** |
| Veredicto | PASA | **PASA** |

**El campo `n_lecciones` del JSON coincide con el número real de registros (44),** lo que
mantiene la consistencia que la auditoría de R06 había señalado como rota
(discrepancia 32 vs 34 documentada en `DIAGNOSTICO_AUDITORIA_R06_R07.md` §3).

---

## 5. Veredicto

| Criterio de aceptación del encargo | Resultado |
|---|---|
| El catálogo valida sin lecciones inválidas y con las familias cubiertas | **CUMPLE** — 44/44 válidas, 0 familias faltantes |
| Las pruebas de regresión se ejecutan y pasan | **CUMPLE** — 23/23 pasan |
| Documentado en `11_EVOLUCION_METODOLOGICA/` | **CUMPLE** — 5 documentos |
| Cambios aditivos en `engines/skills_evolution/` | **CUMPLE** — `motor.py` y `lecciones.py` intactos |
| Sin inventar métricas | **CUMPLE** — 0 hashes inventados; 4 lecciones no concluyentes declaradas |
| Sin tocar rutas ajenas | **CUMPLE** — sólo las 3 zonas autorizadas |

**Estado: `R07_EVOLUCION_METODOLOGICA_COMPLETADA_PENDIENTE_APROBACION_HUMANA`**

La aprobación humana es el paso que **no corresponde al agente**: las diez lecciones son
metodológicamente críticas y ninguna puede promoverse sin la decisión explícita del
investigador.
