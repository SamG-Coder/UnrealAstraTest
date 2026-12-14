# Unreal Astra Test

Open `UnrealAstraTest.uproject` with Unreal Engine 5.9. Press Play to see the scene. The C++ game mode builds the world at runtime on the engine's Entry map. The empty map in edit mode is expected.

## Windows

Install the Windows C++ toolchain for Unreal and Python 3.10 or later. From this directory in PowerShell, set `ASTRA_UE` to your installation's Engine directory if it differs.

```powershell
$env:ASTRA_UE = "$env:ProgramFiles\Epic Games\UE_5.9\Engine"
.\Build.ps1
.\Play.cmd
```

These launchers use the editor in game mode. `Drive.cmd` starts stationary under manual control. `Review.cmd` starts paused at the road split. Press P to resume. Use keys 1 to 6 to jump between the boulevard, bridge, fork, terrace, crossing and downtown.

To package the standalone executable without debug symbols, run the following from a short checkout path.

```powershell
.\Package.ps1 -Platform Win64
.\Builds\Release\Windows\UnrealAstraTest.exe -Drive
```

## Browser

Install the Wasm target for Unreal 5.9 and activate the compatible Emscripten SDK. The tested compiler was 6.0.10. Set the environment variables to your SDK directory, then package the same project.

```powershell
$env:WASM_EMSDK_ROOT = 'C:\emsdk'
$env:EMSDK = $env:WASM_EMSDK_ROOT
.\Package.ps1 -Platform Wasm
.\Builds\Release\Play_UnrealAstraTest.bat
```

Package.ps1 prepares a separate project in Builds/Work for each target. Supply `-Work` or `-Destination` for custom paths. Use new work and destination folders when removing or renaming an asset. The staging script copies only required runtime files, validates mesh stamps and builds the web template from the installed engine and Tools/Web. The web renderer uses a shorter light fade distance, a 64-pixel reflection probe and cooked fallback geometry. Serve only Builds/Release/Wasm. Keep Wasm-Debug and the SDK private. Opening index.html from the filesystem will not work.

## Edit the assets

- `Art/Causeway.blend` is the city layout. It links the 32 tower collections in `Art/Buildings.blend` and the nine traffic vehicles in `Art/Vehicles`. Keep these relative paths intact. `Art/Fastback.blend` contains the player car.
- The Blender documents and the Unreal meshes are parallel outputs of the authoring scripts. Changes made exclusively in a Blender document do not automatically update the exported data. Back up hand edits before regenerating.
- `Tools/highrise.py` constructs the window bays, structural fins, terraces, offices, balconies and roofs. `Tools/skyline.py` places the waterfront and skyline. `Tools/city.py` builds the layout, writes the Blender libraries, separates translucent overlays and exports the placement tables and vertex streams. Run it with [BlenderCLI](https://github.com/SamG-Coder/BlenderCLI) from a clean checkout.
- `Tools/coupe.py` creates the player car. `Tools/vehicle.py` takes one fleet name from the list in that file. `Tools/trees.mjs` takes a TreeGen checkout as its first argument. The tree exports and map textures are included. Building the release does not require downloading another asset pack.
- `Tools/materials.py` is an Unreal Editor Python script. The UE material and static mesh packages keep their existing internal content paths for asset references. `Tools/sound.py` makes the stereo driving mix and loop using NumPy and SciPy.

After geometry changes, rebuild the editor module and run the mesh bake. The commandlet compares the exported geometry against the accompanying MD5 stamps in Content/Data/Build. These files are build checksums. Opaque geometry is saved as Nanite meshes. Glass and glows load from the exported mesh data.

```powershell
.\Build.ps1
& "$env:ASTRA_UE\Binaries\Win64\UnrealEditor-Cmd.exe" "$PWD\UnrealAstraTest.uproject" -run=UnrealAstraTestBake -unattended -nop4 -nosplash -AllowCommandletRendering -RenderOffscreen -d3d12 -NoSound
python -m pip install numpy
python Tools/verify.py
```

The guided driver checks lead vehicles, predicts lane occupancy and brakes when the gap closes. Tab engages it from the current position. Each road lamp has its own light and each moving vehicle has its own beam. Distant lights fade by range. The nine traffic models and player car have separate translucent glazing attached to their bodies.

The verification script checks indices, material references, baked geometry, starting sight lines, pole and tree placement and parked window transforms and sampled vehicle clearances on the reference timeline. Results are in checks.json. These checks do not cover every manual steering input or every architectural intersection.

For six independent in-engine views, launch the Windows executable with `-UnrealAstraTestStills -windowed -ForceRes -ResX=2560 -ResY=1440`. It exits after the final image. The packaged version saves to `%LOCALAPPDATA%\UnrealAstraTest\Saved\Screenshots\UnrealAstraTestReview`.
