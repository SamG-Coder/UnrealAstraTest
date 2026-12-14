# Ridge

[Play Ridge in your browser](https://samg-coder.github.io/Ridge/)

Open the link in a current desktop Chrome or Edge window with hardware acceleration enabled. Allow the first load to complete, then click to begin. The car starts on a guided drive. Press W to take control.

| Control | Action |
| --- | --- |
| W A S D or arrows | Accelerate, turn and slow down |
| Space | Brake |
| Tab | Toggle the guided drive |
| C | Switch camera |
| 1 through 6 | Jump to a viewpoint on the route |
| P | Pause or resume |
| R | Return to the start |

The game runs locally in your browser with Unreal Engine 5.9, WebAssembly and WebGPU. The browser build uses Unreal’s mobile rendering paths and the meshes prepared for them. At the road split, stay on the main causeway. The side roads are scenery and traffic routes.

This repository distributes the packaged game. The Pages workflow reconstructs the web files from small, verified chunks and checks their SHA-256 digests before publishing. On hosts without isolation headers, the game’s service worker sets them and reloads the page on the first visit. Open the game in its own tab.

Unreal® Engine, Copyright 1998–2026, Epic Games, Inc. All rights reserved. Unreal® is a trademark or registered trademark of Epic Games, Inc. in the United States of America and elsewhere.
