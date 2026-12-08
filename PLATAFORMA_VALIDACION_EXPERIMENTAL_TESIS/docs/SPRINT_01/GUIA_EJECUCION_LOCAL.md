# Guía de ejecución local

**Aplicación:** Plataforma de Validación Experimental de Tesis
**Versión:** 0.1.0
**Entorno:** Windows 11 · Python 3.14 · sin Docker, sin nube, sin red

---

## 1. Arranque rápido

```powershell
cd D:\Proyectos\TesisGradosAutonomiaAgentesInteligenciaArtificial_V9\PLATAFORMA_VALIDACION_EXPERIMENTAL_TESIS
.\scripts\start_local.ps1
```

Abra **http://127.0.0.1:8077** y use el menú:

- **9. Experimentos** → pulse «Consultar experimentos». Verá R03 2026-1E.
- **10. Panel R03 2026-1E** → pulse «Cargar experimento» y recorra las pestañas
  **Resumen**, **Métricas**, **CORP** y **Trazabilidad**.

Documentación interactiva de la API: **http://127.0.0.1:8077/docs**

---

## 2. Comandos

| Acción | Comando |
|---|---|
| Iniciar | `.\scripts\start_local.ps1` |
| Detener | `.\scripts\stop_local.ps1` |
| Consultar estado | `.\scripts\status_local.ps1` |
| Iniciar en otro puerto | `.\scripts\start_local.ps1 -Puerto 8090` |
| Iniciar sin esperar la salud | `.\scripts\start_local.ps1 -SinEspera` |
| Forzar detención si la identidad no se confirma | `.\scripts\stop_local.ps1 -Forzar` |

Si PowerShell bloquea la ejecución de scripts:

```powershell
pwsh -NoProfile -ExecutionPolicy Bypass -File .\scripts\start_local.ps1
```

---

## 3. URL y puerto

| Propiedad | Valor |
|---|---|
| URL | `http://127.0.0.1:8077` |
| Host de enlace | `127.0.0.1` (loopback exclusivamente) |
| Puerto por omisión | `8077` |
| Documentación de la API | `http://127.0.0.1:8077/docs` |

El puerto `8077` es el que la plataforma ya documentaba en su `README.md`; no se introdujo
uno nuevo. El enlace es siempre a `127.0.0.1`: **no** se usa `0.0.0.0`, porque eso
expondría el servicio a cualquier equipo de la red local. El script rechaza explícitamente
cualquier host que no sea de loopback.

---

## 4. Qué comprueba el script de arranque

El arranque no se declara exitoso por el hecho de que el proceso exista. Cinco pasos:

1. **Dependencias.** Comprueba el intérprete y que los paquetes que la aplicación importa
   al iniciar estén disponibles. Si falta uno, informa cuál y no arranca un servicio que
   vaya a fallar.
2. **Puerto.** Detecta si alguien ya escucha en el puerto. Si está ocupado, **no termina el
   proceso ajeno**: informa qué proceso lo ocupa y sugiere otro puerto.
3. **Arranque.** Inicia el backend y localiza el identificador real del proceso.
4. **Salud.** Consulta `/api/salud` y **exige** `estado=operativa`. Un proceso vivo que no
   responde no es un arranque exitoso. Si falla, muestra las últimas líneas del registro e
   indica cómo detener el proceso residual.
5. **Experimento.** Consulta `/api/r03/estado` e informa si R03 2026-1E está disponible y
   verificado.

---

## 5. Registros y archivos de estado

| Archivo | Contenido |
|---|---|
| `scripts\logs\arranque.log` | Trazas del arranque: marcas de tiempo, puerto, versión, errores |
| `scripts\logs\servicio.log` | Salida estándar del servicio |
| `scripts\logs\servicio.err.log` | Salida de error del servicio |
| `scripts\logs\servicio_local.json` | Estado: PID, host, puerto, URL, ruta del proyecto |

Los registros **no contienen datos personales ni credenciales**: sólo marcas de tiempo,
puerto, versión y errores. Es una condición del sprint, y hay una prueba que lo verifica
sobre el código de los tres scripts.

---

## 6. Detención

```powershell
.\scripts\stop_local.ps1
```

El script termina **únicamente** el proceso que él mismo registró, y antes de terminar nada
comprueba que ese identificador siga correspondiendo a un proceso del proyecto. Un número
de proceso se recicla en Windows: si el servicio ya hubiera terminado, ese mismo número
podría pertenecer ahora al navegador o a un editor, y terminar «el PID del archivo» mataría
un proceso ajeno. Cuando la identidad no se puede confirmar, el script **se niega** y lo
explica; `-Forzar` existe para el caso en que el operador sabe que el proceso es suyo.

---

## 7. Si algo no funciona

| Síntoma | Causa probable | Qué hacer |
|---|---|---|
| «No se encontró el intérprete 'python'» | Python no está en el `PATH` | Instale Python 3.14 o actívelo |
| «Faltan: fastapi, uvicorn…» | Dependencias sin instalar | `python -m pip install -r requirements.txt` |
| «El puerto 8077 está ocupado por PID …» | Otro proceso lo usa | `.\scripts\start_local.ps1 -Puerto 8090` |
| «El backend NO respondió con estado operativo» | Fallo al importar | Revise `scripts\logs\servicio.err.log` |
| `status_local.ps1` dice «PROCESO AUSENTE» | El servicio murió | `.\scripts\stop_local.ps1` para limpiar, y rearranque |
| El panel dice que el experimento no está disponible | Los artefactos de origen no están accesibles | Verifique que el proyecto V8 existe en su ruta; ajuste `PLATAFORMA_R03` |

### Variable de entorno `PLATAFORMA_R03`

Permite apuntar a otra ubicación del experimento sin editar código:

```powershell
$env:PLATAFORMA_R03 = "D:\ruta\alterna\SPRINT_03_SIMULACION_CORP_2026-1E_R02"
.\scripts\start_local.ps1
```

---

## 8. Verificación de la instalación

```powershell
# 1. Guarda de privacidad del repositorio
python scripts\verificar_sin_datos_reales.py

# 2. Batería completa (434 pruebas)
python -m pytest tests/ -q

# 3. Pruebas del Sprint 01 (84 pruebas)
python -m pytest tests/integration/test_sprint01_r03_localhost.py -q

# 4. Inventario del experimento (regenera docs/SPRINT_01/R03_2026_1E_INVENTARIO.md)
python scripts\generar_inventario_r03.py

# 5. Verificación de integridad profunda, con el servicio en marcha
Invoke-RestMethod "http://127.0.0.1:8077/api/r03/integridad?profundo=true" |
  Select-Object -ExpandProperty integridad
```

---

## 9. Recorrido de uso recomendado

1. **Arranque** y comprobación de que la pantalla de inicio muestra el estado del servicio.
2. **Menú → 9. Experimentos** → «Consultar experimentos». Observe que R03 2026-1E aparece
   con su origen, su estado y su nivel de verificación, y que los candidatos descartados se
   publican con el motivo del descarte.
3. **Menú → 10. Panel R03 2026-1E** → «Cargar experimento».
4. **Pestaña Resumen.** Unidades evaluadas, particiones —nótese que `test_ciego` se declara
   como subconjunto de `test`— y los objetivos declarados antes de ejecutar.
5. **Pestaña Métricas.** Métricas por partición, intervalos de confianza, acuerdo entre
   evaluadores y métricas declaradas como no disponibles.
6. **Pestaña CORP.** La curva de confiabilidad con sus intervalos por bloque, la comparación
   antes y después de la calibración, la definición binaria y las advertencias.
7. **Pestaña Trazabilidad.** Verificación de integridad, inventario completo con hashes y
   las limitaciones declaradas.
8. **Botón «Verificar integridad (profunda)».** Recalcula los 77 hashes. Es la comprobación
   de que el origen no se modificó durante todo el recorrido.

---

## 10. Advertencia que no debe perderse de vista

> **El experimento R03 2026-1E es una demostración sintética.** Su referencia no es
> `Y_REAL`, sus evaluadores son actores simulados y su clase objetivo es una etiqueta de
> diseño, no un acto administrativo real.
>
> La plataforma muestra esta leyenda en toda vista que exponga cifras, y la propaga desde
> el propio manifiesto del experimento. **No se declara** `Y_REAL_DISPONIBLE`,
> `EVALUADORES_REALES_REGISTRADOS`, `CORP_REAL_EVALUADA` ni
> `CALIBRACION_INSTITUCIONAL_CONFIRMADA`.
