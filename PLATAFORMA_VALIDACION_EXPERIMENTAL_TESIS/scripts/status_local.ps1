<#
.SYNOPSIS
    Informa el estado de la Plataforma de Validación Experimental de Tesis en localhost.

.DESCRIPTION
    Comprueba, sin modificar nada, si el servicio está en marcha, en qué URL responde, qué
    proceso lo atiende y si el experimento R03 2026-1E está disponible y verificado.

    La comprobación de salud consulta el endpoint real y valida el contenido, no sólo el
    código HTTP: un 200 sin estado operativo no es un servicio sano.

.EXAMPLE
    .\status_local.ps1
    Muestra el estado del servicio y del experimento externo.
#>

[CmdletBinding()]
param()

$ErrorActionPreference = 'Stop'
Set-StrictMode -Version Latest

$RaizApp       = Split-Path -Parent $MyInvocation.MyCommand.Path
$DirLogs       = Join-Path $RaizApp 'logs'
$ArchivoEstado = Join-Path $DirLogs 'servicio_local.json'

Write-Host ''
Write-Host '=== Estado del servicio local ===' -ForegroundColor Cyan

if (-not (Test-Path $ArchivoEstado)) {
    Write-Host '  Servicio: DETENIDO (no hay archivo de estado)' -ForegroundColor Yellow
    Write-Host '  Arranque con: .\start_local.ps1' -ForegroundColor Yellow
    Write-Host ''
    exit 1
}

$estado = Get-Content $ArchivoEstado -Raw | ConvertFrom-Json
$pidRegistrado = [int]$estado.pid
$url  = $estado.url
$host_ = $estado.host
$puerto = [int]$estado.puerto

$proceso = Get-Process -Id $pidRegistrado -ErrorAction SilentlyContinue
$vivo = $null -ne $proceso

Write-Host "  Archivo de estado : $ArchivoEstado"
Write-Host "  URL registrada    : $url"
Write-Host "  Puerto            : $puerto"
Write-Host "  Host de enlace    : $host_"
Write-Host "  PID registrado    : $pidRegistrado"
Write-Host "  Iniciado (UTC)    : $($estado.iniciado_utc)"
Write-Host "  Proceso vivo      : $vivo"
if ($vivo) { Write-Host "  Nombre del proceso: $($proceso.ProcessName)" }

# El enlace a loopback es una condición del sprint; se verifica en cada consulta de estado
# para que una configuración equivocada no pase inadvertida.
if ($host_ -notin @('127.0.0.1', 'localhost', '::1')) {
    Write-Host "  ADVERTENCIA: el host '$host_' NO es de loopback. La plataforma no debe exponerse." -ForegroundColor Red
}

# --- Salud por HTTP ----------------------------------------------------------
$saludable = $false
if ($vivo) {
    try {
        $salud = Invoke-RestMethod -Uri "$url/api/salud" -TimeoutSec 5
        if ($salud.estado -eq 'operativa') {
            $saludable = $true
            Write-Host ''
            Write-Host '  Backend           : OPERATIVO' -ForegroundColor Green
            Write-Host "  Versión           : $($salud.version)"
            Write-Host "  Base de datos     : $($salud.base_datos)"
            Write-Host "  Proyectos         : $($salud.n_proyectos)"
            Write-Host "  Experimentos      : $($salud.n_experimentos)"
        } else {
            Write-Host "  Backend           : responde pero sin estado operativo" -ForegroundColor Yellow
        }
    } catch {
        Write-Host ''
        Write-Host '  Backend           : NO RESPONDE' -ForegroundColor Red
        Write-Host "  Detalle           : $($_.Exception.Message)" -ForegroundColor DarkYellow
    }
} else {
    Write-Host ''
    Write-Host '  Backend           : PROCESO AUSENTE' -ForegroundColor Red
    Write-Host '  El proceso registrado ya no existe. Limpie con: .\stop_local.ps1' -ForegroundColor Yellow
}

# --- Experimento externo -----------------------------------------------------
if ($saludable) {
    Write-Host ''
    Write-Host '  --- Experimento R03 2026-1E ---'
    try {
        $r03 = Invoke-RestMethod -Uri "$url/api/r03/estado" -TimeoutSec 15
        $color = if ($r03.disponible) { 'Green' } else { 'Yellow' }
        Write-Host "  Disponible        : $($r03.disponible)" -ForegroundColor $color
        Write-Host "  Identidad         : confirmada=$($r03.identidad_confirmada)"
        Write-Host "  Periodo           : $($r03.periodo)"
        Write-Host "  Origen            : $($r03.origen_escenario)"
        Write-Host "  Nivel verificación: $($r03.nivel_verificacion)"
        Write-Host "  Modo de acceso    : $($r03.modo)"
        Write-Host "  Motivo            : $($r03.motivo)"
    } catch {
        Write-Host '  No se pudo consultar el experimento externo.' -ForegroundColor Yellow
        Write-Host "  Detalle           : $($_.Exception.Message)" -ForegroundColor DarkYellow
    }

    try {
        $integridad = Invoke-RestMethod -Uri "$url/api/r03/integridad" -TimeoutSec 60
        $i = $integridad.integridad
        Write-Host ''
        Write-Host '  --- Integridad de artefactos esenciales ---'
        Write-Host "  Verificados       : $($i.verificados)"
        $colorAlt = if (($i.alterados | Measure-Object).Count -gt 0) { 'Red' } else { 'Green' }
        Write-Host "  Alterados         : $(($i.alterados | Measure-Object).Count)" -ForegroundColor $colorAlt
        Write-Host "  No reproducibles  : $(($i.no_reproducibles | Measure-Object).Count)"
        Write-Host "  Ausentes          : $(($i.ausentes | Measure-Object).Count)"
        Write-Host "  Íntegro           : $($i.integro)"
    } catch {
        Write-Host '  No se pudo verificar la integridad.' -ForegroundColor Yellow
    }
}

Write-Host ''
if ($saludable) {
    Write-Host '  RESULTADO: SERVICIO OPERATIVO' -ForegroundColor Green
    Write-Host "  Abra: $url"
    exit 0
} else {
    Write-Host '  RESULTADO: SERVICIO NO OPERATIVO' -ForegroundColor Red
    Write-Host '  Revisar: .\logs\servicio.log y .\logs\servicio.err.log'
    exit 1
}
