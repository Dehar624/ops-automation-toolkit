<#
.SYNOPSIS
    Processes a CSV list of user identities for safe account disabling or offboarding.

.DESCRIPTION
    Reads user identifiers from a CSV column, validates inputs, supports -WhatIf dry runs,
    and writes an audit log of every action taken.

.EXAMPLE
    .\Invoke-CsvAccountCleanup.ps1 -CsvPath .\sample-data\users-cleanup.sample.csv -IdentityColumn username -WhatIf
#>

[CmdletBinding(SupportsShouldProcess = $true)]
param (
    [Parameter(Mandatory = $true)]
    [ValidateScript({ Test-Path $_ -PathType Leaf })]
    [string]$CsvPath,

    [Parameter(Mandatory = $true)]
    [string]$IdentityColumn,

    [string]$LogPath = ".\account-cleanup.log",

    [switch]$DisableOnly
)

$rows = Import-Csv -Path $CsvPath

if (-not $rows) {
    Write-Warning "No records found in '$CsvPath'."
    return
}

if (-not ($rows[0].PSObject.Properties.Name -contains $IdentityColumn)) {
    throw "Column '$IdentityColumn' was not found in '$CsvPath'."
}

foreach ($row in $rows) {
    $target = ($row.$IdentityColumn).ToString().Trim()
    if ([string]::IsNullOrWhiteSpace($target)) { continue }

    $actionLabel = if ($DisableOnly) { "Disable account" } else { "Offboard/Remove account" }
    $timestamp   = Get-Date -Format "yyyy-MM-dd HH:mm:ss"

    if ($PSCmdlet.ShouldProcess($target, $actionLabel)) {
        # Replace this placeholder with your environment's cmdlet (e.g., Disable-ADAccount / Remove-ADUser)
        $entry = "[$timestamp] ACTION='$actionLabel' TARGET='$target' STATUS='Executed'"
        Write-Output $entry
        Add-Content -Path $LogPath -Value $entry
    }
    else {
        $entry = "[$timestamp] ACTION='$actionLabel' TARGET='$target' STATUS='WhatIf/Preview'"
        Write-Output $entry
    }
}
