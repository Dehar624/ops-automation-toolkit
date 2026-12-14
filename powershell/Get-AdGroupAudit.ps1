<#
.SYNOPSIS
    Audits Active Directory security/distribution groups and exports membership details to CSV.

.DESCRIPTION
    Queries specified AD groups (or all groups matching a filter), counts active vs. disabled
    members, flags empty groups, and exports a clean audit report. Supports mock/sample CSV mode
    when testing outside a domain-joined machine.

.EXAMPLE
    .\Get-AdGroupAudit.ps1 -GroupFilter "IAM-*" -OutputCsv ".\ad-group-audit.csv"

.EXAMPLE
    .\Get-AdGroupAudit.ps1 -SampleCsvPath ".\sample-data\ad-groups.sample.csv"
#>

[CmdletBinding()]
param (
    [string]$GroupFilter = "*",

    [string]$SearchBase,

    [string]$OutputCsv = ".\ad-group-audit-report.csv",

    [ValidateScript({ Test-Path $_ -PathType Leaf })]
    [string]$SampleCsvPath
)

$results = [System.Collections.Generic.List[object]]::new()

if ($SampleCsvPath) {
    Write-Verbose "Running in offline sample mode using '$SampleCsvPath'."
    $sampleRows = Import-Csv -Path $SampleCsvPath

    foreach ($row in $sampleRows) {
        $memberCount   = [int]$row.MemberCount
        $disabledCount = [int]$row.DisabledMembers

        $results.Add([PSCustomObject]@{
            GroupName       = $row.GroupName
            GroupScope      = $row.GroupScope
            TotalMembers    = $memberCount
            DisabledMembers = $disabledCount
            IsEmpty         = ($memberCount -eq 0)
            AuditFlag       = if ($memberCount -eq 0) { "Empty Group" } elseif ($disabledCount -gt 0) { "Contains Disabled Users" } else { "OK" }
        })
    }
}
else {
    if (-not (Get-Module -ListAvailable -Name ActiveDirectory)) {
        throw "ActiveDirectory module is not installed. Use -SampleCsvPath to test offline."
    }

    Import-Module ActiveDirectory

    $adParams = @{ Filter = "Name -like '$GroupFilter'" }
    if ($SearchBase) { $adParams['SearchBase'] = $SearchBase }

    $groups = Get-ADGroup @adParams

    foreach ($group in $groups) {
        $members = @(Get-ADGroupMember -Identity $group.DistinguishedName -ErrorAction SilentlyContinue)
        $disabledUsers = 0

        foreach ($member in $members) {
            if ($member.objectClass -eq 'user') {
                $adUser = Get-ADUser -Identity $member.DistinguishedName -Properties Enabled -ErrorAction SilentlyContinue
                if ($adUser -and -not $adUser.Enabled) {
                    $disabledUsers++
                }
            }
        }

        $results.Add([PSCustomObject]@{
            GroupName       = $group.Name
            GroupScope      = $group.GroupScope
            TotalMembers    = $members.Count
            DisabledMembers = $disabledUsers
            IsEmpty         = ($members.Count -eq 0)
            AuditFlag       = if ($members.Count -eq 0) { "Empty Group" } elseif ($disabledUsers -gt 0) { "Contains Disabled Users" } else { "OK" }
        })
    }
}

$results | Format-Table -AutoSize
$results | Export-Csv -Path $OutputCsv -NoTypeInformation
Write-Output "Audit complete. Report saved to '$OutputCsv'."
