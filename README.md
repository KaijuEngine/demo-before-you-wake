# Before You Wake

<img width="1920" height="1080" alt="image" src="https://github.com/user-attachments/assets/26efddfc-283a-4af4-aa72-2ed10464942a" />

**[Play in browser](https://kaijuengine.github.io/kaiju-web-games/Before%20You%20Wake/)**

*The spring watch · Municipal water service*

You are Nikos. After a winter under the rock, the first sound in the baths is running water. Follow it. The ceramic address tiles can be turned over. There is no countdown.

## Play

**Windows x64** — Open **build/Windows/game.exe** with **game.dat** beside it. High uses Vulkan with hardware ray effects on compatible devices. Choose Balanced for raster lighting or Low for a shorter shadow range and reduced effects.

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

In pause, **1/2** change sensitivity, **3/4** field of view, **−/=** volume, **5** quality, **6** reduced motion and **7** captions. Press **8** twice for a new watch. Backspace cancels a pending restart.

Progress saves at milestones. Reloading resumes from a safe location. Completed repairs survive room resets. Windows uses %APPDATA%\BeforeYouWake. Web saves belong to the browser profile and origin, including its port. After the credits, click to replay.

## Open the project

The project root contains **database/project.json**. The entry Stage is **Content/Main.stage**. Use the matching editor from this checkout. From the project directory on the development machine run

    $project = (Get-Location).Path
    $editor = 'C:\Users\brent\Documents\git\kaijuoss\kaiju-morning.exe'
    Start-Process -FilePath $editor -WorkingDirectory (Split-Path $editor) -ArgumentList ('-openproject="' + $project + '"')

To rebuild with the editor closed, keep the variables above and run from the Kaiju checkout.

    & $editor validate --project $project
    & $editor build --project $project --target web
    python "$project\tools\spring.py"
    & $editor build --project $project --target desktop --release

The Python step applies the project’s illustrated launch page to the exported **index.html**. It reuses the title’s SVG sources. The default export also plays without this step.

The desktop command writes **build/game.exe** and **build/game.dat**. After a successful release export copy both together into **build/Windows/**. The editor can replace the top-level executable during component discovery.

The managed SDK is pinned in **engine.json**. On a different workstation let Kaiju resolve the SDK and regenerate its machine-local **go.work** entry. The editor build and matching SDK details are in [the release record](THAW.md).

## Further reading

* [Artist’s guide](ATELIER.md) and [credits and licenses](CREDITS.md)
* [Before and after gallery](Evidence/Thaw/index.html), [latest build and measurements](THAW.md) and [lighting and garden notes](GARDEN.md)
* [First-pass build record](PROOF.md)
* [Native regression route](Playtest/README.md) and [browser regression route](voyage.md)

**Spoilers** — [Full walkthrough, including the final exchange](WALKTHROUGH.md). The test reports and captures also show solutions.
