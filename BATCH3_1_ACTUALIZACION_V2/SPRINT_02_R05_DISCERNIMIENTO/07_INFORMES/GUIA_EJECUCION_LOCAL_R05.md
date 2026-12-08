# GUÍA DE EJECUCIÓN LOCAL — R05 / SPRINT 02

**Proyecto:** `TesisGradosAutonomiaAgentesInteligenciaArtificial_V9`
**Aplicación:** `PLATAFORMA_VALIDACION_EXPERIMENTAL_TESIS`
**Fecha UTC:** 2026-12-08
**Idioma:** español de Colombia (es-CO)

> **Alcance.** Esta guía permite reproducir **todo** lo que el Sprint 2 afirma: la ejecución del
> algoritmo sobre las fuentes reales, la generación de los Excel con `ETAPA_TRAYECTORIA`, las
> pruebas y las verificaciones. Cada comando se ejecutó realmente antes de documentarlo.

---

## 1. Requisitos

| Elemento | Valor |
|---|---|
| Sistema | Windows 11 |
| Python | 3.14.0 |
| Intérprete | C:\Users\fredya.sarmiento\.dsh\dsh-runtimes\dsh-primary-runtime\dependencies\python\python.exe |
| Dependencias | `requirements.txt` (fastapi, uvicorn, pydantic, SQLAlchemy, numpy, scipy, pytest, **openpyxl**) |
| Puerto local | **8077**, enlace exclusivo a `127.0.0.1` |

`openpyxl` **ya está declarado** en `requirements.txt` (línea 27): no requiere instalación adicional
para la exportación.

---

## 2. Estructura de la ronda

```
D:\Proyectos\TesisGradosAutonomiaAgentesInteligenciaArtificial_V9\
├── BATCH3_1_ACTUALIZACION_V2\SPRINT_02_R05_DISCERNIMIENTO\
│   ├── 00_DIAGNOSTICO\        Diagnóstico, matriz R01–R04, arquitectura, contrato
│   ├── 01_CASO_ESTUDIO\       Inventario de fuentes
│   ├── 05_AUDITORIA\          Auditoría adversarial del diseño
│   ├── 06_EXPORTACIONES\      Excel generados + manifiestos  ← ENTREGABLE
│   ├── 07_INFORMES\           Informe ejecutivo, limitaciones, resultados
│   └── ESTADO_AVANCE_R05.md
└── PLATAFORMA_VALIDACION_EXPERIMENTAL_TESIS\
    ├── engines\discernment\   Núcleo general (11 módulos)
    ├── engines\trajectory\    Catálogo de 24 etapas
    ├── app\services\          Perfil, adaptador, ejecutor, exportación
    └── tests\                 Pruebas de aceptación y regresión
```

---

## 3. Verificación de la línea base

```powershell
cd D:\Proyectos\TesisGradosAutonomiaAgentesInteligenciaArtificial_V9\PLATAFORMA_VALIDACION_EXPERIMENTAL_TESIS

# Batería completa: debe dar 872 pasan, 0 fallan
python -m pytest -q
```

**Resultado esperado:** `872 passed`.

---

## 4. Verificación de las fuentes

Las fuentes están **en modo de solo lectura**. Su hash debe ser el mismo antes y después de
cualquier ejecución.

```powershell
cd D:\Proyectos\TesisGradosAutonomiaAgentesInteligenciaArtificial_V9

Get-FileHash '10_RefeConten\data 25-26\data 26\Oferta academica por 2026-1S.xlsx' -Algorithm SHA256
# Esperado: 47D76E679735F7E3C2E0B7470A3EA5E1EB4A4B61600ED8490800F6268846E1B0

Get-FileHash '10_RefeConten\data 25-26\data 26\Oferta academica por 2026-1E.xlsx' -Algorithm SHA256
# Esperado: 3902BE7614B63357AD7192CD8546ED890A22F85E1E90AA817F5F3BECC9701B43
```

---

## 5. Verificación de la independencia del núcleo

Esta es la comprobación **científica central**: que el núcleo no dependa del caso académico.

```powershell
cd PLATAFORMA_VALIDACION_EXPERIMENTAL_TESIS
python scripts\verificar_independencia_dominio.py
```

**Resultado esperado:**

```
  Archivos analizados: 11
  Veredicto: PASA
    [PASA] nucleo_presente
    [PASA] sin_identificadores_del_dominio
    [PASA] sin_ordinales_de_columna
    [PASA] sin_importacion_del_dominio
```

**Control positivo** — con un núcleo deliberadamente acoplado **debe fallar**:

```powershell
# Crear un núcleo acoplado por índice de columna en una carpeta temporal
$tmp = Join-Path $env:TEMP 'nucleo_acoplado'
New-Item -ItemType Directory -Force -Path $tmp | Out-Null
@'
COLUMNA_ENTIDAD = 4
def leer(valores):
    return valores[COLUMNA_ENTIDAD]
'@ | Out-File -FilePath (Join-Path $tmp 'acoplado.py') -Encoding utf8

python scripts\verificar_independencia_dominio.py --nucleo $tmp
# Esperado: NO_CUMPLE, con la linea infractora senalada
```

---

## 6. Ejecución del algoritmo sobre las fuentes reales

```powershell
cd PLATAFORMA_VALIDACION_EXPERIMENTAL_TESIS

python -c @"
import sys; sys.path.insert(0, '.')
from app.services.oferta_reader import LectorOferta, localizar_fuentes
from app.services.r05_ejecutor import EjecutorR05Oferta

loc = localizar_fuentes()
for nombre, ruta in loc['encontradas'].items():
    periodo = '2026-1S' if '1S' in nombre else '2026-1E'
    lec = LectorOferta(ruta)
    res = EjecutorR05Oferta(lec, run_id=f'R05-{periodo}', periodo=periodo).ejecutar()
    d = res.como_diccionario()
    print(f\"{periodo}: unidades={d['unidades']} eventos={d['n_eventos']}\")
    print(f\"  decisiones={d['decisiones']}\")
    print(f\"  fuente no modificada: {lec.verificar_no_modificado()['veredicto']}\")
"@
```

**Resultado esperado:**

| Periodo | Unidades | Eventos | Fuente |
|---|---:|---:|---|
| 2026-1S | 4.274 | 59.836 | `PASA` |
| 2026-1E | 2.123 | 29.722 | `PASA` |

**Duración aproximada:** 70 segundos (2026-1S) y 10 segundos (2026-1E).

---

## 7. Generación de los Excel

```powershell
cd PLATAFORMA_VALIDACION_EXPERIMENTAL_TESIS

$salida = '..\BATCH3_1_ACTUALIZACION_V2\SPRINT_02_R05_DISCERNIMIENTO\06_EXPORTACIONES'

python -c @"
import sys; sys.path.insert(0, '.')
from app.services.oferta_reader import localizar_fuentes
from app.services.r05_exportacion import exportar_todo

loc = localizar_fuentes()
fuentes = {}
for nombre, ruta in loc['encontradas'].items():
    fuentes['2026-1S' if '1S' in nombre else '2026-1E'] = ruta

res = exportar_todo(r'$salida', fuentes=fuentes)
for periodo, d in res['resultados'].items():
    e = d['exportacion']
    print(f\"{periodo}: {e['registros_exportados']} registros, \"
          f\"{e['n_columnas_entrada']}->{e['n_columnas_salida']} columnas, \"
          f\"ultima='{e['encabezado_ultimo']}', \"
          f\"fuente_intacta={e['fuente_no_modificada']}\")
"@
```

**Resultado esperado:**

```
2026-1S: 31944 registros, 28->29 columnas, ultima='ETAPA_TRAYECTORIA', fuente_intacta=True
2026-1E: 7025 registros, 28->29 columnas, ultima='ETAPA_TRAYECTORIA', fuente_intacta=True
```

**Duración aproximada:** 4 minutos.

### Archivos producidos

| Archivo | Descripción |
|---|---|
| `OFERTA_2026_1S_R05_TRAZABILIDAD.xlsx` | Oferta 2026-1S con `ETAPA_TRAYECTORIA` |
| `OFERTA_2026_1E_R05_TRAZABILIDAD.xlsx` | Oferta 2026-1E con `ETAPA_TRAYECTORIA` |
| `*_MANIFIESTO.json` | Manifiesto verificable de cada exportación |
| `CATALOGO_ETAPAS_R05.json` | Las 24 etapas con su regla de derivación |

> Estos archivos están **excluidos del control de versiones** por regla de `.gitignore`. Permanecen
> en disco, disponibles para el investigador, y **no se publican en GitHub**.

---

## 8. Verificación de los Excel generados

```powershell
cd PLATAFORMA_VALIDACION_EXPERIMENTAL_TESIS

python -c @"
import sys, openpyxl, glob, os
sys.path.insert(0, '.')
base = r'..\BATCH3_1_ACTUALIZACION_V2\SPRINT_02_R05_DISCERNIMIENTO\06_EXPORTACIONES'
for f in sorted(glob.glob(os.path.join(base, '*.xlsx'))):
    wb = openpyxl.load_workbook(f, read_only=True)
    ws = wb[wb.sheetnames[0]]
    print(os.path.basename(f))
    print('  col29:', repr(ws.cell(row=2, column=29).value))
    print('  col30:', repr(ws.cell(row=2, column=30).value))
    etapas = {}
    for row in ws.iter_rows(min_row=3, max_col=29, values_only=True):
        etapas[row[28]] = etapas.get(row[28], 0) + 1
    print('  etapas:', etapas)
    wb.close()
"@
```

**Resultado esperado:** `col29 = 'ETAPA_TRAYECTORIA'`, `col30 = None`, y una distribución con más de
un valor distinto cuya suma coincide con los registros del archivo.

---

## 9. Servicio local

```powershell
cd PLATAFORMA_VALIDACION_EXPERIMENTAL_TESIS

# Arrancar (verifica dependencias, puerto y salud CON contenido)
.\scripts\start_local.ps1

# Estado
.\scripts\status_local.ps1

# Detener
.\scripts\stop_local.ps1
```

**URL:** `http://127.0.0.1:8077` · Documentación: `http://127.0.0.1:8077/docs`

Enlace **exclusivo a loopback**: el script rechaza cualquier host que no sea `127.0.0.1`.

---

## 10. Verificación del control de versiones

```powershell
cd D:\Proyectos\TesisGradosAutonomiaAgentesInteligenciaArtificial_V9

# Ningun Excel versionado
git ls-files "*.xlsx"                    # debe estar vacio

# Las reglas de exclusion funcionan
git check-ignore -v "10_RefeConten/data 25-26/data 26/Oferta academica por 2026-1S.xlsx"
git check-ignore -v "_BOVEDA_R04_REINTENTO01/boveda_claves_rt01.bin"

# Los Excel siguen en disco
Get-ChildItem '10_RefeConten' -Recurse -Filter *.xlsx | Measure-Object

# Estado de sincronizacion
git branch -vv
git rev-list --left-right --count origin/feature/sprint-02-r05-discernimiento-configurable...HEAD
```

---

## 11. Qué NO hace esta guía

| Acción | Motivo |
|---|---|
| Publicar la aplicación en la nube | El servicio se enlaza **exclusivamente** a `127.0.0.1` |
| Copiar los Excel a GitHub | Están excluidos por regla y contienen datos personales |
| Modificar los archivos fuente | Se abren en modo binario de lectura; su hash se verifica |
| Reejecutar rondas históricas | R01–R04 son evidencia sellada y no se tocan |
| Emitir validación humana o institucional | No existen las autorizaciones requeridas |

---

## 12. Solución de problemas

| Síntoma | Causa probable | Solución |
|---|---|---|
| `FuenteNoDisponible` | La carpeta `10_RefeConten` no está en su ruta | Verificar que existe; **no renombrarla** |
| El puerto 8077 está ocupado | Otro proceso lo usa | `.\scripts\stop_local.ps1` o `start_local.ps1 -Puerto 8078` |
| `no such column` al escribir | Columna nueva sin registrar en migraciones | `python -c "from app.backend.migraciones import aplicar_migraciones; ..."` |
| La exportación tarda | 31.944 filas con verificación de formato | Es esperado: unos 4 minutos |
| `/api/salud/esquema` informa `NO_CUMPLE` | Falta una tabla o un disparador | Ejecutar el arranque, que aplica las migraciones |

---

**Fin de la guía.** Todos los comandos documentados se ejecutaron sobre este repositorio y su salida
es la que aquí se indica.
