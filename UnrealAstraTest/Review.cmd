@echo off
setlocal
set "UE=%ASTRA_UE%"
if not defined UE set "UE=%ProgramFiles%\Epic Games\UE_5.9\Engine"
if not exist "%UE%\Binaries\Win64\UnrealEditor.exe" (
    echo Set ASTRA_UE to the Unreal Engine 5.9 Engine directory.
    pause
    exit /b 1
)
start "" "%UE%\Binaries\Win64\UnrealEditor.exe" "%~dp0UnrealAstraTest.uproject" -game -windowed -ResX=1920 -ResY=1080 -ForceRes -NoSplash -NoScreenMessages -d3d12 -UnrealAstraTestReview -UnrealAstraTestStart=30.12 -NoSound
