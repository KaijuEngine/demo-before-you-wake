# Before You Wake

<img width="1920" height="1080" alt="image" src="https://github.com/user-attachments/assets/26efddfc-283a-4af4-aa72-2ed10464942a" />

**[Play in browser](https://kaijuengine.github.io/kaiju-web-games/Before%20You%20Wake/)**

*The spring watch · Municipal water service*

You are Nikos. After a winter under the rock, the first sound in the baths is running water. Follow it. The ceramic address tiles can be turned over. There is no countdown.

## Play

**Windows x64** — Open **build/Windows/game.exe** with **game.dat** beside it. High uses Vulkan with hardware ray effects on compatible devices. Balanced and Low use raster lighting when Baked is selected.

**WebGPU** — Run **python Play-Web.py** from this directory to start the local server and open the game in your default browser. To serve manually with Python 3, run the following in PowerShell.

    python -m http.server 8080 --bind 127.0.0.1 --directory build/web

Open the local game in a WebGPU-enabled browser (or local build) with graphics acceleration. Click inside the game for audio and pointer capture. Keep the server window open. Ctrl+C stops it. Keep all nine files together, including the five numbered data parts. Serve the .gz files as ordinary binary files, without an extra Content-Encoding header. The Kaiju launcher decompresses them.

## At the controls

| Action | Key |
| --- | --- |
| Walk and look | WASD and mouse, or arrows to look |
| Use, read, close a note, turn forward | E |
| Turn backward or test the east bell | Q |
| Pick up, carry, drop or seat | F |
| Ask for a hint | H, again for more help |
| Return to the room landing | R |
| Hide or show the display | Tab |
| Pause or release pointer | Escape |
| Start or resume | Click, or Enter on desktop |

In pause, **1/2** change sensitivity, **3/4** field of view, **−/=** volume, **5** quality, **6** reduced motion and **7** captions. Use **G** for global illumination. Press **8** twice for a new watch. Backspace cancels a pending restart.

Progress saves at milestones. Reloading resumes from a safe location. Completed repairs survive room resets. Windows uses %APPDATA%\BeforeYouWake. Web saves belong to the browser profile and origin, including its port. After the credits, click to replay.

## Open the project

The project root contains **database/project.json**. The entry Stage is **Content/Main.stage**. Use the matching editor from this checkout. From the project directory on the development machine run

    $project = (Get-Location).Path
    $editor = 'C:\Users\brent\Documents\git\kaijuoss\kaijuengine.com.exe'
    Start-Process -FilePath $editor -WorkingDirectory (Split-Path $editor) -ArgumentList ('-openproject="' + $project + '"')

To rebuild with the editor closed, keep the variables above and run from the Kaiju checkout.

    & $editor validate --project $project
    & $editor build --project $project --target web
    python "$project\tools\spring.py"
    & $editor build --project $project --target desktop --release

The Python step applies the project’s illustrated launch page to the exported **index.html**. It reuses the title’s SVG sources. The default export also plays without this step.

The desktop command writes **build/game.exe** and **build/game.dat**. After a successful release export copy both together into **build/Windows/**. The editor can replace the top-level executable during component discovery.

The managed SDK is pinned in **engine.json**. On a different workstation let Kaiju resolve the SDK and regenerate its machine-local **go.work** entry. This GI update uses Kaiju master `6dad80f04`. [The original release record](THAW.md) describes the earlier build.

## Global illumination

Press **Escape** and click the **G** button or press **G**. **Baked** is the default. **Real-time** traces diffuse light on supported desktop GPUs. Your choice is saved separately from quality. High keeps its other ray effects, including reflections, in both modes. Select Low or Balanced with Baked to avoid tracing rays.

The switch appears when both modes are available. On a desktop without real-time GI, the game keeps the baked field. WebGPU uses a separate baked field with vertex sampling. When the scene has no active reflection maps, the browser uses analytic sky reflections so it can skip per-pixel probe lookups. Assigning a global map or an active local map automatically restores the full reflection shader. If the adapter cannot hold it, the browser falls back to live lighting. Real-time GI requires a supported desktop GPU.

### Editing the lighting

- Open **Main** in Stage. Select **Nikos** and edit **RealTimeGI** to change the starting preference for a fresh player. Saved preferences take priority. Instrumented Play ignores saved preferences.
- In **Lighting → Bake**, the shared field belongs to Main with no platform selected. The Windows, Linux and macOS overrides enable sampling at strength 0.45. The WebGPU override uses a smaller field with the same strength. Windows keeps the real-time controls in **Lighting → GI**. Keep ray-traced diffuse off in the saved profile so the two methods do not overlap.
- The sun and five fixed lights are Mixed. The inspection beam stays live. Moving devices, water and the painted horizon use dynamic GI contribution. In Material Studio, the static Bake Output pins isolate the bake from changing pigments and emissions. Keep the response tracks on the surface outputs.
- After changing static geometry, lights or contributing materials, bake production again on Main with no platform selected. Use High, 1.35 m spacing, 32 MiB and seed 7. Baking enables sampling on that profile. Turn it back off on the unqualified profile and keep the desktop overrides enabled. For WebGPU, select the WebGPU override and bake production with High, 2.05 m spacing, 10 MiB, seed 7 and automatic sampling. Save Lighting and run **Check bake** for every target. Keep the referenced `database/gi/*.kgi` file together with `database/lighting.json`.

On a Windows GPU with real-time GI, run this regression from the project directory with the editor closed. It exercises the clickable control, the shortcut and a quality change, then restores the starting mode.

    & $editor test "$project\Playtest\gi.lua" --project $project --launch --checkpoints "$env:TEMP\BeforeYouWakeGI" --update-checkpoints

## Further reading

* [Artist’s guide](ATELIER.md) and [credits and licenses](CREDITS.md)
* [Before and after gallery](Evidence/Thaw/index.html), [latest build and measurements](THAW.md) and [lighting and garden notes](GARDEN.md)
* [First-pass build record](PROOF.md)
* [Native regression route](Playtest/README.md) and [browser regression route](voyage.md)

**Spoilers** — [Full walkthrough, including the final exchange](WALKTHROUGH.md). The test reports and captures also show solutions.
