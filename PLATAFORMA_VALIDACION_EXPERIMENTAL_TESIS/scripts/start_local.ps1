<#
.SYNOPSIS
    Arranca la Plataforma de Validación Experimental de Tesis en localhost.

.DESCRIPTION
    Inicia el backend de la plataforma enlazado EXCLUSIVAMENTE a 127.0.0.1, comprueba su
    salud por HTTP real y deja registrado el proceso para poder detenerlo de forma
    controlada.

    Por qué el enlace es a 127.0.0.1 y no a 0.0.0.0: la plataforma no debe exponerse a la
    red local ni a internet. `0.0.0.0` escucharía en todas las interfaces y haría que el
    servicio fuera alcanzable desde cualquier equipo de la red. Este script rechaza
    cualquier host que no sea de loopback.

    La comprobación de salud no se limita a que el proceso exista: consulta el endpoint
    `/api/salud` y exige una respuesta con estado operativo. Un proceso vivo que no
    responde no es un arranque exitoso, y declararlo como tal ocultaría el fallo.

.PARAMETER Puerto
    Puerto de escucha. Por omisión 8077, que es el ya documentado por la plataforma.

.PARAMETER SinEspera
    No espera a que el servicio responda. Útil para automatización; en ese caso no se
    verifica la salud y el script lo advierte.

.EXAMPLE
    .\start_local.ps1
    Arranca en http://127.0.0.1:8077 y comprueba la salud.

.EXAMPLE
    .\start_local.ps1 -Puerto 8090
    Arranca en otro puerto si el 8077 estuviera ocupado.
#>

[CmdletBinding()]
param(
    [int]$Puerto = 8077,
    [switch]$SinEspera
)

$ErrorActionPreference = 'Stop'
Set-StrictMode -Version Latest

# --- Rutas del proyecto -----------------------------------------------------
# La raíz se deriva de la ubicación del propio script, de modo que el proyecto pueda
# moverse de carpeta sin editar nada.
$RaizApp    = Split-Path -Parent $MyInvocation.MyCommand.Path
$RaizProy   = Split-Path -Parent $RaizApp
$DirLogs    = Join-Path $RaizApp 'logs'
$ArchivoEstado = Join-Path $DirLogs 'servicio_local.json'
$LogServicio   = Join-Path $DirLogs 'servicio.log'
$LogArranque   = Join-Path $DirLogs 'arranque.log'

$Host_ = '127.0.0.1'   # Se usa un nombre distinto de $Host (variable automática de PowerShell).

function Escribir-Registro {
    param([string]$Mensaje, [string]$Nivel = 'INFO')
    $marca = (Get-Date).ToString('yyyy-MM-ddTHH:mm:ssK')
    $linea = "[$marca] [$Nivel] $Mensaje"
    Write-Host $linea
    if (-not (Test-Path $DirLogs)) { New-Item -ItemType Directory -Path $DirLogs -Force | Out-Null }
    # Los registros no incluyen datos personales ni credenciales: sólo marcas, puerto,
    # versión y errores. Es una condición del sprint, no una preferencia.
    Add-Content -Path $LogArranque -Value $linea -Encoding UTF8
}

function Probar-PuertoOcupado {
    param([int]$Numero)
    # Se comprueba si alguien ESCUCHA en el puerto, no si el puerto está "abierto": un
    # socket en escucha es la condición que impediría arrancar.
    $conexion = Get-NetTCPConnection -LocalPort $Numero -State Listen -ErrorAction SilentlyContinue
    if ($conexion) {
        $proceso = Get-Process -Id $conexion[0].OwningProcess -ErrorAction SilentlyContinue
        return @{
            Ocupado = $true
            Pid     = $conexion[0].OwningProcess
            Proceso = if ($proceso) { $proceso.ProcessName } else { 'desconocido' }
        }
    }
    return @{ Ocupado = $false }
}

function Verificar-Dependencias {
    # Se comprueba lo que el arranque realmente necesita: el intérprete y los paquetes que
    # la aplicación importa al iniciar. Comprobar la lista completa de requirements.txt
    # sería más lento y no aportaría: si un paquete sólo lo usan las pruebas, su ausencia
    # no impide arrancar.
    #
    # Nota sobre el manejo de errores: en PowerShell, la salida de error de un programa
    # nativo NO lanza una excepción aunque `$ErrorActionPreference` sea 'Stop'. Por eso la
    # ausencia del intérprete se detecta comprobando la existencia del comando con
    # `Get-Command`, y no envolviendo la invocación en try/catch: ese try/catch nunca
    # dispararía y el fallo pasaría inadvertido.
    $python = Get-Command 'python' -ErrorAction SilentlyContinue
    if (-not $python) {
        throw "No se encontró el intérprete 'python' en el PATH. Instale Python 3.14 o actívelo."
    }

    $importables = @('fastapi', 'uvicorn', 'sqlalchemy', 'pydantic', 'jinja2')
    $codigo = "import importlib;" +
              ($importables | ForEach-Object { "importlib.import_module('$_');" }) +
              "print('OK')"
    $salida = & python -c $codigo 2>&1
    if ($LASTEXITCODE -ne 0) {
        $texto = ($salida | Out-String)
        $encontrados = @()
        foreach ($paquete in $importables) {
            if ($texto -match "No module named '$paquete'") { $encontrados += $paquete }
        }
        if ($encontrados.Length -eq 0) {
            throw "Fallo al importar dependencias: $texto"
        }
        # Se devuelve un arreglo tipado, no `@()` sin más: con Set-StrictMode, devolver una
        # colección vacía sin tipo hace que `.Count` falle en el llamador, porque un
        # resultado vacío se convierte en `$null` y `$null.Count` no existe en modo estricto.
        return [string[]]$encontrados
    }
    return [string[]]@()
}

Write-Host ''
Write-Host '=== Plataforma de Validación Experimental de Tesis — arranque local ===' -ForegroundColor Cyan
Escribir-Registro "Solicitud de arranque en ${Host_}:$Puerto"

# --- 1. Comprobación de host de loopback ------------------------------------
if ($Host_ -notin @('127.0.0.1', 'localhost', '::1')) {
    Escribir-Registro "Host rechazado: $Host_. La plataforma no se expone a la red." 'ERROR'
    throw "Sólo se permite enlazar a una dirección de loopback. Se recibió: $Host_"
}

# --- 2. Dependencias --------------------------------------------------------
Write-Host '[1/5] Verificando dependencias…'
$faltantes = @(Verificar-Dependencias)
if ($faltantes.Length -gt 0) {
    Escribir-Registro "Dependencias ausentes: $($faltantes -join ', ')" 'ERROR'
    Write-Host "  Faltan: $($faltantes -join ', ')" -ForegroundColor Red
    Write-Host '  Instale con: python -m pip install -r requirements.txt' -ForegroundColor Yellow
    exit 1
}
Write-Host '  Dependencias OK.' -ForegroundColor Green

# --- 3. Puerto --------------------------------------------------------------
Write-Host "[2/5] Comprobando el puerto $Puerto…"
$estadoPuerto = Probar-PuertoOcupado -Numero $Puerto
if ($estadoPuerto.Ocupado) {
    Escribir-Registro "Puerto $Puerto ocupado por PID $($estadoPuerto.Pid) ($($estadoPuerto.Proceso))" 'ERROR'
    Write-Host "  El puerto $Puerto está ocupado por PID $($estadoPuerto.Pid) ($($estadoPuerto.Proceso))." -ForegroundColor Red
    Write-Host '  No se terminará ese proceso: no lo inició este script.' -ForegroundColor Yellow
    Write-Host "  Elija otro puerto:  .\start_local.ps1 -Puerto 8090" -ForegroundColor Yellow
    exit 1
}
Write-Host '  Puerto libre.' -ForegroundColor Green

# --- 4. Arranque ------------------------------------------------------------
if (-not (Test-Path $DirLogs)) { New-Item -ItemType Directory -Path $DirLogs -Force | Out-Null }

Write-Host '[3/5] Iniciando el backend…'
# El proceso se lanza con su salida redirigida al registro del servicio. No se usan
# procesos ocultos sin documentar: el archivo de estado guarda su identificador y
# stop_local.ps1 lo utiliza para detenerlo.
#
# Por qué `cmd /c start /b` y no `Start-Process -RedirectStandardOutput`: cuando
# `Start-Process` redirige la salida, el proceso hijo **hereda los manejadores del padre**.
# Si el script se ejecuta desde una tubería —como hace la verificación automatizada—, el
# hijo mantiene abierta la tubería y el llamador se queda esperando indefinidamente aunque
# el script ya haya terminado. Es un bloqueo real que se observó durante el sprint: el
# puerto quedaba escuchando y el comando nunca retornaba. `start /b` desacopla el hijo de
# la tubería del padre y deja que la redirección la haga `cmd`, de modo que el script
# termina y el servicio sigue vivo.
$logServicioSalida = Join-Path $DirLogs 'servicio.log'
$logServicioError  = Join-Path $DirLogs 'servicio.err.log'
$lineaComando = "python -m uvicorn app.backend.main:app --host $Host_ --port $Puerto " +
                "1>> `"$logServicioSalida`" 2>> `"$logServicioError`""

$proceso = Start-Process -FilePath 'cmd.exe' `
    -ArgumentList @('/c', 'start', '/b', '/min', 'cmd.exe', '/c', $lineaComando) `
    -WorkingDirectory $RaizProy -PassThru -WindowStyle Hidden

# `Start-Process` devuelve el PID del `cmd` lanzador, no el de Python, porque `start`
# delega en un proceso nuevo. Se localiza el proceso de uvicorn real buscando al dueño del
# puerto: es la única identificación fiable, y es exactamente el proceso que hay que poder
# detener después.
$pidServicio = $null
for ($intento = 1; $intento -le 40; $intento++) {
    Start-Sleep -Milliseconds 500
    $escucha = Get-NetTCPConnection -LocalPort $Puerto -State Listen -ErrorAction SilentlyContinue
    if ($escucha) { $pidServicio = $escucha[0].OwningProcess; break }
}

if (-not $pidServicio) {
    Escribir-Registro "El servicio no llegó a escuchar en el puerto $Puerto" 'ERROR'
    Write-Host "  El servicio no llegó a escuchar en el puerto $Puerto." -ForegroundColor Red
    if (Test-Path $logServicioError) {
        Get-Content $logServicioError -Tail 25 | ForEach-Object { Write-Host "    $_" -ForegroundColor DarkYellow }
    }
    exit 1
}

$estado = [ordered]@{
    pid             = $pidServicio
    pid_lanzador    = $proceso.Id
    host            = $Host_
    puerto          = $Puerto
    url             = "http://${Host_}:$Puerto"
    iniciado_utc    = (Get-Date).ToUniversalTime().ToString('o')
    raiz_proyecto   = $RaizProy
    log_servicio    = $logServicioSalida
    log_error       = $logServicioError
    script_arranque = $MyInvocation.MyCommand.Path
}
$estado | ConvertTo-Json | Set-Content -Path $ArchivoEstado -Encoding UTF8
Escribir-Registro "Servicio escuchando en el puerto $Puerto con PID $pidServicio"

# --- 5. Salud ---------------------------------------------------------------
if ($SinEspera) {
    Write-Host '  Arrancado sin esperar. No se verificó la salud.' -ForegroundColor Yellow
    Write-Host "  URL: http://${Host_}:$Puerto"
    exit 0
}

Write-Host '[4/5] Comprobando la salud del backend…'
$urlSalud = "http://${Host_}:$Puerto/api/salud"
$saludable = $false
$detalle = $null
for ($intento = 1; $intento -le 30; $intento++) {
    Start-Sleep -Milliseconds 700
    # Se comprueba que el proceso de uvicorn siga vivo antes de exigirle respuesta: si
    # murió por un fallo de importación, esperar el plazo completo sólo retrasaría el
    # diagnóstico sin cambiar el resultado.
    if (-not (Get-Process -Id $pidServicio -ErrorAction SilentlyContinue)) {
        Escribir-Registro "El proceso $pidServicio terminó durante el arranque" 'ERROR'
        break
    }
    try {
        $respuesta = Invoke-RestMethod -Uri $urlSalud -TimeoutSec 3
        # No basta con que responda: se exige contenido coherente. Un 200 sin estado
        # operativo indicaría un servicio a medio arrancar.
        if ($respuesta.estado -eq 'operativa') {
            $saludable = $true
            $detalle = $respuesta
            break
        }
    } catch {
        # El servicio aún no escucha; se reintenta hasta agotar los intentos.
    }
}

if (-not $saludable) {
    Escribir-Registro 'El backend no respondió con estado operativo dentro del plazo' 'ERROR'
    Write-Host '  El backend NO respondió con estado operativo.' -ForegroundColor Red
    Write-Host '  Últimas líneas del registro del servicio:' -ForegroundColor Yellow
    if (Test-Path $LogServicio) { Get-Content $LogServicio -Tail 25 | ForEach-Object { Write-Host "    $_" } }
    if (Test-Path $logServicioError) {
        Get-Content $logServicioError -Tail 25 | ForEach-Object { Write-Host "    $_" -ForegroundColor DarkYellow }
    }
    Write-Host "  Detenga el proceso residual con: .\stop_local.ps1" -ForegroundColor Yellow
    Escribir-Registro 'Arranque declarado FALLIDO' 'ERROR'
    exit 1
}
Write-Host '  Backend saludable.' -ForegroundColor Green

# --- 6. Estado del experimento externo -------------------------------------
Write-Host '[5/5] Comprobando el experimento R03 2026-1E…'
$r03 = $null
try {
    $r03 = Invoke-RestMethod -Uri "http://${Host_}:$Puerto/api/r03/estado" -TimeoutSec 10
} catch {
    Write-Host '  No se pudo consultar el experimento externo.' -ForegroundColor Yellow
}

Write-Host ''
Write-Host '=== SERVICIO EN MARCHA ===' -ForegroundColor Green
Write-Host "  URL         : http://${Host_}:$Puerto"
Write-Host "  Documentación: http://${Host_}:$Puerto/docs"
Write-Host "  PID         : $pidServicio"
Write-Host "  Versión     : $($detalle.version)"
Write-Host "  Base de datos: $($detalle.base_datos)"
if ($r03) {
    $color = if ($r03.disponible) { 'Green' } else { 'Yellow' }
    Write-Host "  R03 2026-1E : disponible=$($r03.disponible) · periodo=$($r03.periodo) · verificación=$($r03.nivel_verificacion)" -ForegroundColor $color
}
Write-Host ''
Write-Host "  Detener con : .\stop_local.ps1"
Write-Host "  Estado con  : .\status_local.ps1"
Write-Host ''

Escribir-Registro "Arranque correcto. URL http://${Host_}:$Puerto · PID $pidServicio · v$($detalle.version)"
exit 0
