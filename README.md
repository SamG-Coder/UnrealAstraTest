# Unreal Astra Test

[Open the WebAssembly test](https://samg-coder.github.io/UnrealAstraTest/) · [Download for Windows](https://github.com/SamG-Coder/UnrealAstraTest/releases/latest) · [Open the Unreal project](UnrealAstraTest/)

This is a playable, single-route night driving test built in Unreal Engine 5.9. It follows an original car across a causeway and into the city. The traffic, trees, road, buildings and lighting run in the engine. The guided drive checks traffic on a fixed route and can overtake or brake. You can take the wheel at any point. Side streets and the exit ramp carry scenery and traffic. Free roaming is outside the test.

## Run the test

On Windows, extract the entire ZIP into a folder and open `UnrealAstraTest.exe`. Use `Drive.cmd` in the extracted folder to start at a standstill. The Windows build targets a DX12 GPU with Shader Model 6. It uses Lumen, Nanite, virtual shadow maps and temporal super resolution. The engine can use hardware ray tracing on compatible hardware.

For the web version, open the link in its own tab in desktop Chrome or Edge with WebGPU and hardware acceleration enabled. The first load downloads the scene and compiles shaders. Allow the page to reload once for cross-origin isolation. Click when it is ready. The browser uses Unreal’s WebGPU mobile deferred or forward rendering path and a reflection probe. Expect differences in shadows, reflections, fog, and antialiasing. Mobile performance is unverified.

| Keys | Action |
| --- | --- |
| W A S D or arrow keys | Take control, accelerate, steer and slow down |
| Space | Brake |
| Tab | Toggle guided driving |
| C | Cycle through four cameras |
| 1–6 | Go to a section of the route and resume guided driving |
| P | Pause or resume |
| R | Return to the beginning |
| Esc | Pause and release the mouse on Windows. Click back into the view or press Esc again to resume. In the browser, release the pointer |
| Alt + Enter | Toggle fullscreen on Windows |
| Alt + F4 | Close the Windows application |

The [Astra Drive comparison](https://github.com/SamG-Coder/SmartImposters-AstraDrive) uses the same scene in a standalone Vulkan renderer with NVIDIA DLSS Ray Reconstruction.

## Work with the project

The [project directory](UnrealAstraTest/) contains the C++ targets, Unreal assets, runtime data, Blender documents, generation scripts and stage preparation. Install Unreal Engine 5.9 and its Windows C++ build tools separately. The [build instructions](UnrealAstraTest/README.md) cover both platforms and the scene workflow. For a source-only checkout that skips the compiled web export, use a sparse clone.

```powershell
git clone --filter=blob:none --sparse https://github.com/SamG-Coder/UnrealAstraTest.git
cd UnrealAstraTest
git sparse-checkout set UnrealAstraTest
```

## Hosting

The Pages workflow reconstructs the released WebAssembly build from compressed chunks in `export/`, checking SHA-256 on each chunk and each completed file. It uploads only the web stage. To update it after building the project, run `python bundle.py UnrealAstraTest/Builds/Release/Wasm` and `node unpack.mjs` from this directory. Review changes to `export.json` and its referenced chunks before publishing.

Unreal® Engine, Copyright 1998–2026, Epic Games, Inc. All rights reserved. Unreal® is a trademark or registered trademark of Epic Games, Inc. in the United States of America and elsewhere.
