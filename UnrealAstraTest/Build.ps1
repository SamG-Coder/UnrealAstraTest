param([string]$Engine=$(if($env:ASTRA_UE){$env:ASTRA_UE}else{"$env:ProgramFiles\Epic Games\UE_5.9\Engine"}))
$ErrorActionPreference='Stop'
& "$Engine\Build\BatchFiles\Build.bat" UnrealAstraTestEditor Win64 Development "-Project=$PSScriptRoot\UnrealAstraTest.uproject" -WaitMutex -NoHotReloadFromIDE -MaxParallelActions=6
exit $LASTEXITCODE
