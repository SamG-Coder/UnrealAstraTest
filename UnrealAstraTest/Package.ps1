[CmdletBinding()]
param(
  [ValidateSet('Win64','Wasm')][string]$Platform='Win64',
  [string]$Engine=$(if($env:ASTRA_UE){$env:ASTRA_UE}else{"$env:ProgramFiles\Epic Games\UE_5.9\Engine"}),
  [string]$Work="$PSScriptRoot\Builds\Work",
  [string]$Destination="$PSScriptRoot\Builds\Release",
  [string]$Python='python'
)
$ErrorActionPreference='Stop'
$root=$PSScriptRoot
$project=Join-Path $Work "$Platform\UnrealAstraTest.uproject"
$uat=Join-Path $Engine 'Build\BatchFiles\RunUAT.bat'
if(!(Test-Path -LiteralPath $uat)){throw 'Set ASTRA_UE to the Engine directory for Unreal 5.9.'}
& $Python "$root\Tools\stage.py" $Platform $Work $Engine
if($LASTEXITCODE -ne 0){throw 'Unable to stage project'}
$opts=@('BuildCookRun', "-project=$project", "-platform=$Platform", '-clientconfig=Shipping','-build','-cook','-stage','-pak','-iostore','-package','-archive',"-archivedirectory=$Destination",'-unattended','-utf8output','-map=/Engine/Maps/Entry','-AdditionalCookerOptions=-unattended -nopause -nosplash -nullrhi')
if($Platform -eq 'Win64'){$opts+='-nodebuginfo';$opts+='-prereqs';$opts+='-compressed'}
& $uat @opts
if($LASTEXITCODE -ne 0){throw "$Platform package failed"}
if($Platform -eq 'Wasm'){
  & $Python "$Engine\Platforms\Wasm\Build\Tools\deploy\check_stage.py" "$Destination\Wasm"
  if($LASTEXITCODE -ne 0){throw 'Web release scan failed'}
}
