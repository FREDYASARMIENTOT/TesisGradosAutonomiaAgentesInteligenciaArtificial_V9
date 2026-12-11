# GUÍA DE EJECUCIÓN R06

**Sprint:** `SPRINT_03_R06_SIMULACION_DECISIONES_Y_CALIBRACION`
**Idioma:** español de Colombia (es-CO)

---

## 1. Requisitos

| Elemento | Valor |
|---|---|
| Sistema | Windows 11 |
| Shell | PowerShell |
| Python | 3.14 (o el intérprete del entorno de trabajo) |
| Dependencias | `numpy`, `openpyxl`, `matplotlib`, `python-pptx`, `pytest` |
| Repositorio | `D:\Proyectos\TesisGradosAutonomiaAgentesInteligenciaArtificial_V9` |

Todas las rutas de esta guía son relativas a la raíz del repositorio salvo
indicación contraria.

---

## 2. Estructura de la ronda

```
BATCH3_1_ACTUALIZACION_V2\SPRINT_03_R06_SIMULACION_DECISIONES_Y_CALIBRACION\
  00_DISENO\           Diagnóstico, diseño, precondiciones, arquitectura, contrato
  01_SIMULADOR\        Configuración de roles y reglas
  02_ALGORITMO\        Perfiles R06_OFERTA_ACADEMICA y R06_ALGORITMO_GENERAL
  03_RESULTADOS\       Resultados de 2026-1S
  03_RESULTADOS_2026_1E\  Resultados de 2026-1E
  04_GRAFICAS\         PNG y código generador
  05_EXPORTACIONES\    Excel con etapa alcanzada y probabilidades por agente
  06_PRESENTACION\     PowerPoint y su generador
  07_INFORMES\         Informes ejecutivo, científico, limitaciones, cierre
  08_AUDITORIA\        Auditoría adversarial
```

---

## 3. Ejecución paso a paso

Todos los comandos se ejecutan desde:

```powershell
cd D:\Proyectos\TesisGradosAutonomiaAgentesInteligenciaArtificial_V9\PLATAFORMA_VALIDACION_EXPERIMENTAL_TESIS
```

### 3.1 Comprobar el estado del repositorio

```powershell
cd ..
git status --short
git rev-parse --abbrev-ref HEAD
```

**Esperado:** sin cambios en rutas de R01–R05; rama de trabajo del Sprint 02.

### 3.2 Verificar la integridad de las fuentes

```powershell
Get-FileHash -LiteralPath "..\10_RefeConten\data 25-26\data 26\Oferta academica por 2026-1S.xlsx" -Algorithm SHA256
Get-FileHash -LiteralPath "..\10_RefeConten\data 25-26\data 26\Oferta academica por 2026-1E.xlsx" -Algorithm SHA256
```

**Esperado:**
- 2026-1S → `47D76E679735F7E3C2E0B7470A3EA5E1EB4A4B61600ED8490800F6268846E1B0`
- 2026-1E → `3902BE7614B63357AD7192CD8546ED890A22F85E1E90AA817F5F3BECC9701B43`

### 3.3 Ejecutar el experimento — periodo 2026-1S

```powershell
python scripts\ejecutar_r06.py --periodo 2026-1S --muestra 240 --replicas-bootstrap 1000
```

Duración aproximada: **2 minutos**.

### 3.4 Ejecutar el experimento — periodo 2026-1E

```powershell
python scripts\ejecutar_r06.py --periodo 2026-1E --muestra 240 --replicas-bootstrap 1000 `
  --salida "..\BATCH3_1_ACTUALIZACION_V2\SPRINT_03_R06_SIMULACION_DECISIONES_Y_CALIBRACION\03_RESULTADOS_2026_1E"
```

Duración aproximada: **25 segundos**.

### 3.5 Ejecutar las pruebas

```powershell
python -m pytest tests/r06 -q
```

### 3.6 Regenerar las gráficas

```powershell
cd "..\BATCH3_1_ACTUALIZACION_V2\SPRINT_03_R06_SIMULACION_DECISIONES_Y_CALIBRACION"
python 04_GRAFICAS\generar_graficas_r06.py
```

### 3.7 Regenerar la exportación Excel

Se regenera automáticamente al ejecutar el paso 3.3 o 3.4. Para omitirla en una
corrida rápida:

```powershell
python scripts\ejecutar_r06.py --periodo 2026-1S --muestra 240 --sin-excel
```

### 3.8 Regenerar la presentación

```powershell
cd "..\BATCH3_1_ACTUALIZACION_V2\SPRINT_03_R06_SIMULACION_DECISIONES_Y_CALIBRACION\06_PRESENTACION"
python generar_presentacion_r06.py
```

### 3.9 Ejecutar la auditoría adversarial

```powershell
cd ..\..\..\PLATAFORMA_VALIDACION_EXPERIMENTAL_TESIS
python scripts\auditoria_r06.py
```

---

## 4. Parámetros configurables

| Parámetro | Por defecto | Significado |
|---|---|---|
| `--periodo` | `2026-1S` | Periodo a ejecutar |
| `--muestra` | 240 | Tamaño objetivo de la muestra |
| `--replicas-bootstrap` | 1000 | Réplicas del bootstrap agrupado |
| `--salida` | `03_RESULTADOS` | Carpeta de resultados |
| `--sin-excel` | desactivado | Omite la exportación Excel |

### Semillas (fijas en el código)

| Semilla | Valor | Uso |
|---|---|---|
| Principal | `20260101` | Simulación y ajuste |
| Sensibilidad | `20260101`, `20260202`, `20260303` | Tres ejecuciones |
| Partición | `20260101` | Reparto TRAIN/VALIDATION/TEST |
| Bootstrap | `20260101` | Remuestreo |

---

## 5. Salidas esperadas

### 5.1 Resultados (13 archivos JSON por periodo)

| Archivo | Contenido |
|---|---|
| `METADATOS_R06.json` | Contexto, hashes, semillas, bitácora de los diez pasos |
| `PASO_01_UNIDAD_ANALITICA_R06.json` | Unidad, filas, unidades, distribución |
| `PASO_02_EVIDENCIAS_R06.json` | Evidencias por tipo y correspondencia de columnas |
| `RESULTADOS_SIMULACION_HUMANA_R06.json` | Decisiones por rol, desacuerdos, etapas |
| `RESULTADOS_JUECES_R06.json` | Probabilidades por juez y combinación |
| `PASO_06_PARTICIONES_R06.json` | Muestreo, particiones, verificación de no fuga |
| `RESULTADOS_PAV_R06.json` | Bloques, monotonía, métricas antes/después |
| `RESULTADOS_CORP_R06.json` | Informe CORP por juez |
| `RESULTADOS_BOOTSTRAP_R06.json` | Intervalos por métrica |
| `COMPARACION_FLUJOS_R06.json` | H-SIM, A-IA y H+A |
| `RESULTADOS_UNIDADES_R06.json` | Registro por unidad y ejemplo |
| `PASO_10_MEJORA_R06A.json` | Decisión sobre la mejora |
| `VERIFICACIONES_R06.json` | Trazabilidad, no circularidad, no fuga, integridad |

### 5.2 Exportación Excel (9 hojas)

| Hoja | Contenido |
|---|---|
| `1_REGISTRO_ETAPA` | Registro por unidad **con la etapa alcanzada** |
| `2_PROBABILIDADES_AGENTE` | **Probabilidades por agente y ponderación final** |
| `3_PONDERACION` | Pesos declarados de jueces y roles |
| `4_CALIBRACION_PAV` | Brier, ECE, Log Loss y AUC antes/después |
| `5_BLOQUES_ISOTONICOS` | Bloques con tamaño y frecuencia |
| `6_PREGRADO` | Unidades de pregrado |
| `7_POSGRADO` | Unidades de posgrado |
| `8_ETAPAS` | Distribución de etapas |
| `9_FLUJOS` | Comparación de los tres flujos |

### 5.3 Gráficas

16 PNG en `04_GRAFICAS\`, más el script generador y el catálogo.

### 5.4 Presentación

`06_PRESENTACION\PRESENTACION_R06_EXPERIMENTO_DISCERNIMIENTO_INSTITUCIONAL.pptx`
— 26 diapositivas con notas del expositor en todas.

---

## 6. Comprobaciones de integridad

### 6.1 La fuente no se modificó

```powershell
Get-FileHash -LiteralPath "..\10_RefeConten\data 25-26\data 26\Oferta academica por 2026-1S.xlsx" -Algorithm SHA256
```

Debe coincidir con el valor registrado en `METADATOS_R06.json`.

### 6.2 La referencia es independiente de los jueces

```powershell
python -c "import json,pathlib; d=json.loads(pathlib.Path(r'..\BATCH3_1_ACTUALIZACION_V2\SPRINT_03_R06_SIMULACION_DECISIONES_Y_CALIBRACION\03_RESULTADOS\VERIFICACIONES_R06.json').read_text(encoding='utf-8')); print(d['no_circularidad']['veredicto'])"
```

**Esperado:** `PASA`

### 6.3 No hay fuga entre particiones

```powershell
python -c "import json,pathlib; d=json.loads(pathlib.Path(r'..\BATCH3_1_ACTUALIZACION_V2\SPRINT_03_R06_SIMULACION_DECISIONES_Y_CALIBRACION\03_RESULTADOS\VERIFICACIONES_R06.json').read_text(encoding='utf-8')); print(d['no_fuga_particiones']['veredicto'], d['test_reservado']['veredicto'])"
```

**Esperado:** `PASA PASA`

---

## 7. Solución de problemas

| Síntoma | Causa probable | Solución |
|---|---|---|
| `FUENTE NO DISPONIBLE` | Ruta del Excel incorrecta o archivo ausente | Verificar con `Test-Path` la ruta exacta |
| `ErrorDeContrato: PAV sólo puede ajustarse con TRAIN o VALIDATION` | Intento de ajustar con TEST | Es una **protección**, no un fallo: usar TRAIN |
| `calibrador_degenerado` en la salida | Señal de entrada sin varianza | Revisar la varianza de los jueces con `scripts\_diag_varianza.py` |
| Log Loss muy alto | El calibrador emite 0 o 1 | Verificar la acotación de Laplace |
| Intervalos bootstrap muy anchos | Muestra pequeña | Es esperado; se declara como piloto |
| `ModuleNotFoundError: engines` | Ejecución desde una carpeta distinta | Ejecutar desde `PLATAFORMA_VALIDACION_EXPERIMENTAL_TESIS` |

---

## 8. Lo que NO debe hacerse

- **No** modificar las fuentes de `10_RefeConten`.
- **No** ajustar PAV, pesos ni umbrales con TEST.
- **No** ampliar la muestra para mejorar las métricas.
- **No** eliminar casos difíciles ni reasignar etiquetas.
- **No** presentar la simulación como validación humana o institucional.
- **No** ejecutar `git commit` ni `git push` sin autorización.
- **No** acceder a la bóveda de seudonimización.

---

## 9. Reproducibilidad

Misma semilla y mismos datos producen resultado idéntico. Los tres parámetros que
determinan el resultado son: la **semilla**, el **tamaño de muestra** y el
**periodo**. Cualquier comparación entre ejecuciones debe declarar los tres.
