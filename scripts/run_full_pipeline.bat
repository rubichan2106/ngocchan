@echo off
setlocal
set "MACRO=%~1"
if "%MACRO%"=="" set "MACRO=macros/run_quick_test.mac"

set "PATH=C:\Program Files\Geant4-11.4\bin;%PATH%"

if exist "output\all_configs_summary.csv" del /f /q "output\all_configs_summary.csv"

echo ========================================================================
echo [1/2] Running Geant4 macro: %MACRO%
echo ========================================================================
if exist "Release\i131_room_sim.exe" (
    "Release\i131_room_sim.exe" "%MACRO%"
) else (
    "i131_room_sim.exe" "%MACRO%"
)
if errorlevel 1 (
    echo [ERROR] Geant4 execution failed!
    exit /b 1
)

echo.
echo ========================================================================
echo [2/2] Computing 48-hour integrated Effective Dose and generating report...
echo ========================================================================
python "scripts\calculate_48h_dose.py"
if errorlevel 1 (
    echo [ERROR] Python post-processing failed!
    exit /b 1
)
endlocal
