# Ops Automation Toolkit

A collection of reusable PowerShell and Python scripts for everyday sysadmin, IAM, and operations workflows—built with dry-run support (`-WhatIf` / `--dry-run`), sanitized sample data, and clear outputs.

## Repository Structure

```text
├── .gitignore
├── README.md
├── powershell/
│   ├── Invoke-CsvAccountCleanup.ps1
│   ├── Get-AdGroupAudit.ps1
│   └── sample-data/
│       ├── users-cleanup.sample.csv
│       └── ad-groups.sample.csv
└── python/
    ├── parse_auth_logs.py
    ├── host_health_check.py
    └── sample-data/
        └── sample_auth.log


Prerequisites
PowerShell: PowerShell 7+ or Windows PowerShell 5.1 (ActiveDirectory module required only when querying live AD instead of -SampleCsvPath).

Python: Python 3.10+ (uses standard library modules only; no external pip packages required).


Usage & Examples
PowerShell: CSV Account Cleanup (-WhatIf Preview)


.\powershell\Invoke-CsvAccountCleanup.ps1 `
    -CsvPath .\powershell\sample-data\users-cleanup.sample.csv `
    -IdentityColumn username `
    -WhatIf


PowerShell: AD Group Audit (Offline Sample Mode)


.\powershell\Get-AdGroupAudit.ps1 `
    -SampleCsvPath .\powershell\sample-data\ad-groups.sample.csv `
    -OutputCsv .\sample-ad-audit.csv


Python: Failed Authentication Log Parser


python python/parse_auth_logs.py python/sample-data/sample_auth.log --top 5


Python: Host Health Check


python python/host_health_check.py --path . --min-free-gb 10


Safety Notes
Always run destructive or state-changing scripts with -WhatIf or --dry-run first.

Keep real user exports, production logs, and secrets out of version control (covered by .gitignore).
