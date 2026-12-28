# Before You Wake · Thaw

[Play and controls](README.md) · [Art book](Evidence/Thaw/index.html) · [Opening, with sound](Evidence/Thaw/Opening/Opening.mp4) · [Working with the art](GARDEN.md) · [Spoilers](WALKTHROUGH.md)

![The fountain in WebGPU](Evidence/Thaw/High/01-waterfall.png)

## What changed

Look back from the first pair of collars. The mural on the wall of the bath shows two swallows carrying the same flower across a break in the plaster. Their wings turn up again on the engraved collars, the stamps, the cast shadow and the new title. At the opposite end of the court the movement of water is easier to follow against the darker bronze. The poppy has a larger silhouette at the distant inlet. It resumes its original size as the joint turns its fall into flight.

The planted edges now follow leaks, deep mortar lines and breaks in the paving. Yellow flags grow through the shallows, capers spill over the upper parapet, and the fig has worked its way down the wall of the pumping hall. The workshop has new bronze fittings, bearings and a pendant shade. After the pulse, look through the stand of cypress, then across the water to the galleries in the cliff. The glass and the cup at the last doorway have separate light and material controls.

The first title, controls, hints and address tiles use the same limited palette of blue glaze, warm slip and copper. The browser’s launch page draws its illustration from **Content/UI**. [Rebuild instructions](UI.md) cover the post-export styling step. Its original shortened label conflicted with the smoke tool’s loading prefix. The delivered label restores the standard wording. [Layout and missing-file tests](Evidence/Thaw/Cover/check.json) used Edge at 1680 × 945, 640 × 320 and 390 × 844. The portrait check covers the launch page only.

## Project and renderer

The project remains in **C:\Users\brent\Desktop\Kaiju Stuff\before_you_wake**. Open **Main** in the matching **kaiju-morning.exe**. The editor revision is `074826335b5a023c06fe11f9bc07aa028949948e`. The [managed SDK](engine.json) is `c3fd842273bd0e9727f3463f7a40fd71843e4bb9cafb7a6f264b76f0eb0b7909`. Both working copies used that SDK in **go.work**. The [live session](Evidence/Thaw/Opened.json) records the project, editor and pin. Go’s cache stayed on the R drive. Engine sources, the separate worktrees, Before-You-Wake.md and src/libs were left untouched.

The [source manifest](Evidence/Thaw/Delivered.json) lists every added and modified authoring path against the first pass. The main changes are **Content**, **Imports**, **src/gameplay**, **tools**, **Playtest**, the database index and the artist guides. Packaged files are in **build/Windows** and **build/web**. New evidence lives under **Evidence/Thaw** and the earlier joint experiments under **Evidence/Glass**. The original [first-pass record](PROOF.md) describes the unchanged audio sources and earlier authoring tests. [Credits and notices](CREDITS.md) cover both passes.

| Check | Entities | Components | Editable materials | Animations | Motion |
|---|---:|---:|---:|---:|---:|
| [Before this pass](Evidence/Thaw/Before.json) | 890 | 326 | 24/24 | 1 | 1 |
| [Installed from disk](Evidence/Thaw/Installed.json) | 1,631 | 853 | 47/47 | 2 | 4 |
| [Reopened live](Evidence/Thaw/Live.json) | 1,631 | 853 | 47/47 | 2 | 4 |

All three validations returned an empty issue list. No authoring exceptions were approved. The Stage was reopened and reframed on **Air - pollen** for handoff. The last editor save reordered resource tables and wrote the new default InletPose and DistantScale on 143 devices. The [comparison](Evidence/Thaw/StageComparison.json) resolves each resource to its ID, fills those two defaults and verifies that the complete normalized Stage has the same SHA-256 as the build source. [Stage structure](Evidence/Thaw/OpenStage.json) · [Editor](Evidence/Thaw/Editor-After.png) · [Final disk check](Evidence/Thaw/Final.json). Source validation checks saved fields. The following exercises test what a designer can actually change.

### Selected edit, save, reopen and restore exercises

The Workshop folders are isolated copies taken during production. Their intermediate counts differ from the final inventory. The trial edits are absent from the release.

| Tool | Evidence |
|---|---|
| Stage and Play | [Sluice grille](Evidence/Thaw/Workshop/ProofGarden/Grille/proof.json) went from 1.3 to 2.6 and back to 1.3 m/s. At tick 192 the grille rose 2.60 m and 1.30 m respectively from Y = 1.51. The inspector data was changed through Kaiju’s Stage automation. [Reopened inspector](Evidence/Thaw/Grille-live.png). |
| Stage and mesh sources | [Lavender placement](Evidence/Thaw/Workshop/Wilding/plant-roundtrip.json), [cornice](Evidence/Thaw/Workshop/Ruins/cornice_roundtrip.json), [cliff mesh](Evidence/Thaw/Workshop/Skerries/coast-mesh-roundtrip.json), [fittings](Evidence/Thaw/Workshop/Relics/relics-roundtrip.json) and [water](Evidence/Thaw/Workshop/Tides/WaterProof.md). |
| Material Studio | [All 47 graphs](Evidence/Thaw/Palette.json) opened and passed control and response checks. [Six graph edits and two texture checks](Evidence/Thaw/Workshop/ProofGarden/Gilding/studio-check.json). [Thirty import defaults](Evidence/Thaw/Defaults/placements.json) were checked on Stage meshes in a temporary preview, including an unused older marble default on a sample. Reopening restored the scene assignments. |
| Lighting and Animation | [Exposure](Evidence/Thaw/Workshop/ProofGarden/Lighting/roundtrip.json) went from 1.03 to 0.625 and back. [Meltemi](Evidence/Thaw/Workshop/ProofGarden/Meltemi.json) went from 3.3 to 5.25 and back. [Breeze](Evidence/Thaw/Workshop/ProofGarden/Breeze.json) went from 0.22 to 0.41 and back. |
| Motion and VFX | [All four tiles](Evidence/Thaw/Workshop/ProofGarden/Maps/verify.json) changed a shape’s X from 16 to 22 and back. [VFX verification](Evidence/Thaw/Workshop/LensStudy/FX.json) and [spray](Evidence/Thaw/Workshop/Tides/TideSpray.json). |
| UI Studio and input | [Watch](Evidence/Thaw/Workshop/ProofGarden/Interface/edits.json) changed THE SPRING WATCH to THE EARLY WATCH and back. [Seal](Evidence/Thaw/Workshop/ProofGarden/Interface/seal-roundtrip.json) and [input](Evidence/Thaw/Workshop/LensStudy/Interface/input.json) cover source art and bindings. |

The release packager identified 20 textures for compression review among 24 packaged texture sources. The library also includes eleven SVGs. [Binding audit](Evidence/Thaw/Bindings.json) locates the uses of all 35 inputs. Twenty are in material slots, four are Stage ceramic surfaces and eleven are UI sources. Kaiju’s automatic usage detection only recognizes a limited set of slot names. Custom fields like **relief**, **tideField** and **apron** and direct document bindings can appear as unknown. The project retains original encodings and dimensions. Compression review flags remain in the library. [Web catalog](Evidence/Thaw/Compression-web.json) · [Desktop catalog](Evidence/Thaw/Compression-windows.json).

## WebGPU

The Kaiju CLI exported the web build with the project closed. The supplied [smoke test](Evidence/Thaw/smoke.txt) served **build/web** over loopback. It checked startup, interaction, audio and resize. Edge reports the engine’s existing ScriptProcessorNode deprecation warning. The smoke test reported zero errors and an active stereo mixer. Additional [focus](Evidence/Thaw/UI-browser/checks.json), [layout](Evidence/Thaw/VellumWeb/evidence.json) and [button](Evidence/Thaw/VellumKeycaps/evidence.json) tests cover Escape, returning to the tab, pointer recapture and settings.

The Playwright context reported a visible page even after a switch. A separate [Edge tab test](Evidence/Thaw/RealTab/states.json) using an isolated headless profile confirmed the page was hidden and unfocused. Its simulation time stayed at 0.24 seconds throughout the two hidden samples. Returning showed the [pause menu](Evidence/Thaw/RealTab/return.png). A single click restored the pointer lock and simulation.

The [browser route](voyage.md) plays through credits and replay with mouse clicks and keyboard actions. High leaves the flower behind and returns for it. Low exercises hints, a room reset, both taps, a wrong pairing, a shallow launch, a misaligned shutter, drained individual bells, a tilted splitter, a mistimed pulse and a checkpoint reload. Each browser starts in a fresh profile. Telemetry observes progress. It does not set the camera, physics, inventory or puzzle state.

The available desktop GPU was an **NVIDIA GeForce RTX 4080 SUPER**, driver 32.0.16.2147. Edge reported a non-fallback NVIDIA Lovelace adapter. The six gzip bodies total **135,490,856 bytes** (129.21 MiB). All nine web files total **135,597,847 bytes**. The decompressed game archive is 263,961,317 bytes. Local cold starts exclude browser startup and public-network latency. The browser columns show requestAnimationFrame intervals, including scheduling and presentation. The last two columns are sampled Chromium runtime heap usage and separate backing storage. Neither measures total process or GPU memory.

### High · 1920 × 1080 

Edge 159.0.4402.78 reached the loader’s ready signal in 3.34 s. The first game snapshot plus two browser animation callbacks took **6.48 s** from navigation. The [full session](Evidence/Thaw/High/report.json) took 277.6 s and logged zero errors. The highest sampled stereo output peak was 0.294.

| Scene | Frames | FPS | Mean ms | p95 ms | Worst ms | JS MiB | Backing MiB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Waterfall | 519 | 57.64 | 17.35 | 17.60 | 34.80 | 16.3 | 754.9 |
| Open joint | 510 | 56.63 | 17.66 | 17.60 | 34.90 | 30.8 | 878.5 |
| Sideways at the joint | 181 | 40.87 | 24.47 | 68.70 | 206.70 | 50.6 | 383.9 |
| First crossing | 35 | 32.78 | 30.51 | 68.80 | 154.70 | 57.7 | 370.0 |
| Moving bridge | 504 | 55.99 | 17.86 | 17.80 | 35.20 | 52.9 | 875.2 |
| Shadow | 521 | 57.86 | 17.28 | 17.50 | 18.50 | 21.7 | 728.9 |
| Seeds | 522 | 57.92 | 17.26 | 17.60 | 18.30 | 38.1 | 625.1 |

### Low · 1280 × 720 

Edge 159.0.4402.78 reached the loader’s ready signal in 3.35 s. The first game snapshot plus two browser animation callbacks took **6.51 s** from navigation. The [full session](Evidence/Thaw/Low/report.json) took 332.6 s and logged zero errors. The highest sampled stereo output peak was 0.382.

| Scene | Frames | FPS | Mean ms | p95 ms | Worst ms | JS MiB | Backing MiB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Waterfall | 580 | 57.94 | 17.26 | 17.50 | 18.40 | 11.3 | 637.5 |
| Open joint | 578 | 57.75 | 17.31 | 17.60 | 18.50 | 17.0 | 735.3 |
| Sideways at the joint | 197 | 50.34 | 19.87 | 51.50 | 69.20 | 30.5 | 899.6 |
| First crossing | 45 | 44.90 | 22.27 | 34.70 | 51.60 | 49.4 | 941.0 |
| Moving bridge | 563 | 56.28 | 17.77 | 17.50 | 139.00 | 17.6 | 665.8 |
| Shadow | 570 | 56.93 | 17.57 | 17.50 | 173.20 | 25.6 | 395.9 |
| Vent | 576 | 57.60 | 17.36 | 17.50 | 102.80 | 17.9 | 390.3 |

### Repeatability

These are additional passes on the same WASM, five data parts and launcher scripts. Only the loading page changed. The range in the lateral test is particularly sensitive to position and other work on the machine.

| Launch page | Quality | Sideways FPS | Sideways p95 ms | Crossing FPS | Crossing p95 ms |
|---|---|---:|---:|---:|---:|
| [Plain](Evidence/Thaw/PlainHigh.json) | High | 34.23 | 87.60 | 31.41 | 69.30 |
| [Plain](Evidence/Thaw/PlainLow.json) | Low | 51.38 | 51.60 | 36.37 | 34.60 |
| [FirstCover](Evidence/Thaw/FirstCoverHigh.json) | High | 41.50 | 68.60 | 32.76 | 51.70 |
| [FirstCover](Evidence/Thaw/FirstCoverLow.json) | Low | 42.16 | 52.60 | 44.59 | 36.00 |

The 60 FPS High and sustained 30 FPS Low targets remain unproven. The clearest weakness is lateral movement near the open arch. Short stalls can also occur when crossing a plane. The slower scenes vary with the exact path and system load. The machine was running the editor and other applications. A midrange desktop was unavailable. The frame measurements come directly from each live browser session.

## Windows

The [21 top-level Go tests](Evidence/Thaw/Tests.txt) and the seven-section [native regression route](Playtest/README.md) passed. [The last checkpoint](Evidence/Thaw/NativeRoute/answer.json) records the answered pipe, the credits and a fresh replay. The regression uses Kaiju’s AI driver with a fixed 20 Hz simulation step. [The flower study](Evidence/Thaw/Petal/diagnostics.json) uses 60 Hz. Separate [menu checks](Evidence/Thaw/NativeButtons/frames) exercise the pointer.

The Windows x64 release is **build/Windows/game.exe** with **game.dat** next to it. It launched from that directory, responded after eight seconds and exited normally with code 0. The [release record](Evidence/Thaw/Release.json) includes file hashes and the 798.7 MiB working-set sample at that time. The full native walkthrough and profiling used instrumented Play. 

### Advancing simulation

These [native samples](Evidence/Thaw/Active/diagnostics.json) cover 180 frames per view after warm-up. The player stands still while the world advances. GPU time and elapsed frame time are separate.

| View | Mean wall ms | p95 wall ms | Mean GPU ms | p95 GPU ms |
|---|---:|---:|---:|---:|
| Waterfall, 1080p High | 13.04 | 18.13 | 7.72 | 8.45 |
| Arcade, 1080p High | 18.58 | 19.66 | 7.59 | 7.61 |
| Arcade, 720p Low | 15.77 | 16.62 | 3.32 | 3.39 |

High reported about 42 MiB of acceleration structures for each view. This excludes other GPU allocations. The active samples have zero missed ray dispatches on High. Low uses the raster path.

### Light and shadow comparison

The [comparison book](Evidence/Thaw/index.html) puts the same camera on either side of an interactive divider. High dispatched ray-traced diffuse GI, contact shadows, AO and reflections at the [waterfall](Evidence/Thaw/Native/sanctuary/diagnostics.json), [valve](Evidence/Thaw/Native/night/diagnostics.json) and [theatre](Evidence/Thaw/Native/theatre/diagnostics.json) with 1,300, 1,224 and 1,316 instances respectively. Corresponding raster captures show no ray dispatch. The casts remain recognizable on the Low profile. The hardware pass adds reflected light along the jambs and the bell. The warm spot still makes the swallow by occlusion. The beam edge remains visible on the plaster.

The Stage cameras reproduce recorded native poses. The editor shows resting components, including uncoupled stream meshes, aperture covers and uninitialized window lighting. In Play the water switches outlets, the gates move, the valves change and the window rows light in order. The WebGPU captures come from independent walks. See [the bake notes](GARDEN.md) for the separate sun and diffuse return. Intermediate work revealed a substantial cost from repeatedly evaluating the sky around moving vegetation. The fixed sky visibility field removes that work during sway. A changed building or large tree needs a new sky bake.

### Limits

* The shore is deliberately angular. Individual facets on the near sea stacks and a hard foam edge are easiest to see in [the return view](Evidence/Thaw/NativeRoute/harbour/cliff.png). The [low shadow capture](Evidence/Thaw/Low/17-shadow.png) shows some stair stepping at the wing tips.
* WebGPU frame times remain variable during movement near a joint. Joint views have one level, a resolution cap and a single sun cascade. Very close views soften. Compare the seam at the last step in [the joint study](portal.md).
* The evidence includes wrong solutions, event timing, slow and fast presets, captures and selected shadow-cache readings. It does not cover every cascade boundary, plant shimmer or driver combination.
* The poppy’s far-end silhouette adjustment is intentional. See **Ten minutes** in [the inspector](Evidence/Thaw/Flower-live.png). The petal position and velocity cross the same joint. The exit controls the speed. The weight follows a constrained trough after a miss.
* Some room limits and the shutter control vertices remain in Go. Large changes to chamber boundaries or a recut silhouette can need corresponding changes. Mouse delta uses Kaiju HID. The other gameplay controls and keyboard look use input actions. See the [first release notes](PROOF.md) and [editing guide](ATELIER.md).
* An automated route is faster than a first visit. The intended 15–25 minute pace, individual audio judgments and art quality have no independent human test. Only Windows x64 and Edge WebGPU were exercised in this pass. Check the font attribution note in [credits](CREDITS.md) before distributing outside the project.

