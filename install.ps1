param(
    [string]$Targets = "all",
    [ValidateSet("both", "standard", "safe")]
    [string]$Profile = "both",
    [ValidateSet("standard", "safe")]
    [string]$Mode = "standard",
    [switch]$RegisterMcp,
    [switch]$DryRun
)

$pyArgs = @("install.py", "--targets", $Targets, "--profile", $Profile, "--mode", $Mode)
if ($RegisterMcp) { $pyArgs += "--register-mcp" }
if ($DryRun) { $pyArgs += "--dry-run" }

python @pyArgs
