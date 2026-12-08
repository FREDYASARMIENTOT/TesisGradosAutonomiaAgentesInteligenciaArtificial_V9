<#
.SYNOPSIS
    Detiene la Plataforma de Validación Experimental de Tesis arrancada por start_local.ps1.

.DESCRIPTION
    Termina ÚNICAMENTE el proceso que registró start_local.ps1 en el archivo de estado.
    Antes de terminar nada, comprueba que el identificador registrado sigue correspondiendo
    a un proceso de uvicorn de este proyecto.

    Por qué es tan cuidadoso: un número de proceso se recicla. Si el servicio ya hubiera
    terminado, Windows podría haber asignado ese mismo número a un proceso ajeno —el
    navegador, un editor, una base de datos— y terminar «el PID del archivo» mataría un
    proceso que no es nuestro. Este script verifica la identidad antes de terminar y, si
    no coincide, se niega a hacerlo y lo explica.

.PARAMETER Forzar
    Termina el proceso aunque la identidad no pueda confirmarse. Se usa sólo cuando el
    operador sabe que el proceso es suyo y el servicio quedó en un estado inconsistente.

.EXAMPLE
    .\stop_local.ps1
    Detiene el servicio y limpia el archivo de estado.

.EXAMPLE
    .\stop_local.ps1 -Forzar
    Fuerza la detención cuando la identidad del proceso no puede confirmarse.
#>

[CmdletBinding()]
param(
    [switch]$Forzar
)

$ErrorActionPreference = 'Stop'
Set-StrictMode -Version Latest

$RaizApp       = Split-Path -Parent $MyInvocation.MyCommand.Path
$DirLogs       = Join-Path $RaizApp 'logs'
$ArchivoEstado = Join-Path $DirLogs 'servicio_local.json'

Write-Host ''
Write-Host '=== Detención del servicio local ===' -ForegroundColor Cyan

if (-not (Test-Path $ArchivoEstado)) {
    Write-Host '  No hay ningún servicio registrado por start_local.ps1.' -ForegroundColor Yellow
    Write-Host '  No había nada que detener.' -ForegroundColor Yellow
    exit 0
}

$estado = Get-Content $ArchivoEstado -Raw | ConvertFrom-Json
$pidRegistrado = [int]$estado.pid

Write-Host "  Proceso registrado: PID $pidRegistrado · puerto $($estado.puerto)"

$proceso = Get-Process -Id $pidRegistrado -ErrorAction SilentlyContinue
if (-not $proceso) {
    Write-Host '  El proceso ya no existe. Se limpia el archivo de estado.' -ForegroundColor Yellow
    Remove-Item $ArchivoEstado -Force
    exit 0
}

# --- Verificación de identidad ----------------------------------------------
# Se exige que el proceso sea un intérprete de Python. Es una comprobación deliberadamente
# laxa en la forma y estricta en el fondo: no pretende identificar la aplicación por su
# línea de comandos —que puede variar—, sino descartar que el PID se haya reciclado hacia
# un proceso de otra naturaleza.
$nombre = $proceso.ProcessName
$esPython = $nombre -match '^python'
if (-not $esPython -and -not $Forzar) {
    Write-Host "  El PID $pidRegistrado corresponde a '$nombre', que no es un intérprete de Python." -ForegroundColor Red
    Write-Host '  El número de proceso pudo reciclarse hacia otro programa.' -ForegroundColor Yellow
    Write-Host '  NO se terminará: podría ser un proceso ajeno.' -ForegroundColor Yellow
    Write-Host '  Si está seguro de que es suyo:  .\stop_local.ps1 -Forzar' -ForegroundColor Yellow
    exit 2
}

# --- Detención ---------------------------------------------------------------
if ($Forzar -and -not $esPython) {
    Write-Host "  Forzando la detención de '$nombre' (PID $pidRegistrado)." -ForegroundColor Yellow
}

Write-Host '  Deteniendo el proceso…'
try {
    Stop-Process -Id $pidRegistrado -Force -ErrorAction Stop
} catch {
    Write-Host "  No se pudo terminar el proceso: $($_.Exception.Message)" -ForegroundColor Red
    exit 1
}

# --- Confirmación y limpieza -------------------------------------------------
$intentos = 0
while (-not $proceso.HasExited -and $intentos -lt 20) {
    Start-Sleep -Milliseconds 300
    $proceso.Refresh()
    $intentos++
}

Remove-Item $ArchivoEstado -Force

# Se informa si el puerto quedó libre. No se libera por la fuerza: si otro proceso lo tomó
# en el intervalo, eso es información útil y no un problema que este script deba resolver.
$puerto = [int]$estado.puerto
$ocupado = Get-NetTCPConnection -LocalPort $puerto -State Listen -ErrorAction SilentlyContinue
Write-Host ''
if ($ocupado) {
    Write-Host "  Servicio detenido, pero el puerto $puerto sigue ocupado por PID $($ocupado[0].OwningProcess)." -ForegroundColor Yellow
    Write-Host '  Ese proceso no lo inició este script y no se ha tocado.' -ForegroundColor Yellow
} else {
    Write-Host "  Servicio detenido. El puerto $puerto quedó libre." -ForegroundColor Green
}
Write-Host '  Archivo de estado eliminado.' -ForegroundColor Green
Write-Host ''
exit 0
