param(
    [string]$Macro = "macros/run_all_configs.mac",
    [string]$ScenarioId = "",
    [string]$Category = "experiment",
    [string]$Note = ""
)

$ErrorActionPreference = "Stop"

# Safety check BEFORE running Geant4: refuse to run if ScenarioId already exists in results/
if ($ScenarioId -ne "") {
    $projectRoot = Split-Path -Parent (Get-Location)
    $existingDest = Join-Path $projectRoot ("results\" + $ScenarioId)
    if (Test-Path $existingDest) {
        throw "Kich ban '$ScenarioId' da ton tai tai '$existingDest'! Hay dat ten ScenarioId moi de tranh ghi de."
    }
}

# Locate built executable
$exe = if (Test-Path ".\Release\i131_room_sim.exe") { ".\Release\i131_room_sim.exe" }
       elseif (Test-Path ".\i131_room_sim.exe") { ".\i131_room_sim.exe" }
       else { throw "Khong tim thay i131_room_sim.exe trong thu muc build!" }

# Ensure Geant4 DLLs are on PATH
$g4Bin = "C:\Program Files\Geant4-11.4\bin"
if (Test-Path $g4Bin) {
    $env:PATH = "$g4Bin;$env:PATH"
}

# Clean working staging folder build/output before fresh batch run
if (Test-Path ".\output\all_configs_summary.csv") {
    Remove-Item ".\output\all_configs_summary.csv" -Force
}
Remove-Item ".\output\config_*.csv" -Force -ErrorAction SilentlyContinue

Write-Host ">>> [1/3] Dang chay Geant4 macro: $Macro ..." -ForegroundColor Cyan
& $exe $Macro
if ($LASTEXITCODE -ne 0) { throw "Geant4 ket thuc voi ma loi $LASTEXITCODE" }

Write-Host "`n>>> [2/3] Dang tinh toan tong lieu 48 gio va xuat bao cao..." -ForegroundColor Cyan
python ".\scripts\calculate_48h_dose.py"
if ($LASTEXITCODE -ne 0) { throw "Python post-processing loi $LASTEXITCODE" }

if ($ScenarioId -ne "") {
    Write-Host "`n>>> [3/3] Dang luu tru kich ban khong ghi de vao results\$ScenarioId ..." -ForegroundColor Green
    $saveNote = if ($Note -ne "") { $Note } else { "Run from macro $Macro" }
    python "..\scripts\save_scenario.py" --id $ScenarioId --category $Category --note $saveNote --macro $Macro
    if ($LASTEXITCODE -ne 0) { throw "Luu tru kich ban loi $LASTEXITCODE" }
} else {
    Write-Host "`n[Luu y] Ket qua tam dang nam trong build\output\. De luu vinh vien khong ghi de, chay:" -ForegroundColor Yellow
    Write-Host "        python scripts\save_scenario.py --id S02_ten_kich_ban --category ... --note ""...""" -ForegroundColor Yellow
}
