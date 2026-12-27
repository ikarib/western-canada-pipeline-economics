# Run from any directory. Restrict the dashboard to this machine.
$ErrorActionPreference = "Stop"
Push-Location $PSScriptRoot
try {
    $uv = Get-Command uv -ErrorAction SilentlyContinue
    if ($uv) { $runner = $uv.Source } else { $runner = (Resolve-Path "../tooling/uv.exe").Path }
    if (!(Test-Path "outputs/monthly.csv") -and !(Test-Path "data/synthetic/monthly.csv")) {
        & $runner run python -m pipeline_economics run-all --demo
        if ($LASTEXITCODE -ne 0) { throw "Could not prepare the demo." }
    }
    & $runner run streamlit run app.py --server.address=127.0.0.1
} finally {
    Pop-Location
}
