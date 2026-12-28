# Release record · Before You Wake

## Scope and provenance

The supplied Before You Wake project was empty and passed baseline validation with no entities or materials. Its original managed SDK was behind the renderer checkout. Work proceeded on a separate copy, first testing the Bath, then building the sanctuary. The first Windows export against the Desktop path encountered an editor lock. The older attached editor on 87039467 showed a clean, empty Stage. It closed normally. The Windows release was rebuilt from the Desktop path and Main reopened under the matching editor. No game code went into the Kaiju engine. Unrelated .worktrees, Before-You-Wake.md and src/libs entries were left alone. Go's cache stayed on R:.

The final editor is **kaiju-morning.exe**, built from **074826335b5a023c06fe11f9bc07aa028949948e** with debug, editor, filedrop and rawsrc tags. The editor reports a modified checkout. [Desktop and WebAssembly module resolution](Evidence/SDK.json) points to the same SDK. The five sampled Windows, WebGPU and shared local shadow sources match the checkout byte for byte. The managed project selects SDK **c3fd842273bd0e9727f3463f7a40fd71843e4bb9cafb7a6f264b76f0eb0b7909** in engine.json and go.work. [Session](Evidence/Opened.json) · [opened Stage](Evidence/OpenStage.json) · [editor with the actual glazed map selected](Evidence/Editor.png).

* [Disk validation](Evidence/validate.json) and [live project.validate](Evidence/Live.json) passed with zero issues. Main contains 890 entities including 823 meshes, 11 effects, 6 lights, 2 references and a camera. There are 326 components, one animation, one Motion document and **24/24 editable materials**.
* [Material audit](Evidence/palette-audit.json) opened the graphs, exercised responses and checked instance properties. Ten palette families are placed. Fourteen converted import documents preserve source defaults. [Conversion record](Evidence/converted-materials.json).
* After the comparison builds and WebGPU export, the live editor saved Main. It reordered mesh and material index tables. [Expanded comparison](Evidence/Resave.json) confirms that every entity, reference, property and resolved asset ID matches the build input.
* Main changes are **Content/**, **Imports/**, **database/**, **engine.json**, **go.work**, **src/game_host/**, **src/gameplay/**, **Playtest/**, **tools/**, the project guides, **Notices/**, **Evidence/** and **build/**. Local machine caches are separate. No authoring exceptions were approved.

## Verification

[Go tests](Evidence/go-test.log) passed on Go 1.27.0. The [final editor release build](Evidence/FinalPackage.json) ran after saving Main. Its files are preserved together under **build/Windows** because the editor may replace **build/game.exe** while discovering components. The [Windows x64 release](Evidence/Release.json) opened a responsive game window and exited with code 0 after normal window close. Its working set after eight seconds was about 588 MiB. The full native route used the AI-driver build. [Seven sections](Evidence/Native/Final/README.md) ran against one process, reaching the [return and replay](Evidence/Native/Final/answer.json) in 162.06 simulated seconds before replay. [Rerun instructions](Playtest/README.md).

The [closed-project WebGPU export](Evidence/web.log) was copied byte for byte to **build/web**. [web_smoke.py](Evidence/smoke.txt) ran against the delivered directory on localhost, with click, movement, stereo WebAudio at 48 kHz and resize. Zero errors. Edge reported a ScriptProcessorNode deprecation warning. [Pointer, focus and tab-return test](Evidence/UI-browser/checks.json) verified capture, Escape, reacquisition, pause on blur and release on tab switching. The background probe itself still reported visible, so background throttling is unverified. [Audio test](Evidence/audio_browser.json) measured output, pause and resume.

Both [720p Low](Evidence/VoyageLow/report.json) and [1080p High](Evidence/VoyageHigh/report.json) completed the ordinary-control WebGPU route through the reply, return, credits and replay with zero logged errors. Click and keyboard actions drove the game. The test reads state with ?watch=1 to steer, time and assert results. Low exercised the bad pairing, graded hints, reset, settings, checkpoint reload, shallow miss, incorrect shutter, west-only and late pulses. High separately checked the east bell and drain. Elapsed automation times of 272.2 and 208.1 seconds include capture and sampling. First-time human solving time remains unmeasured.

A third [720p Balanced playthrough](Evidence/LateFlower/report.json) left the poppy beside the basin through all four puzzles, [retrieved it after synchronization](Evidence/LateFlower/25-late.png), and [walked back into the court](Evidence/LateFlower/29-morning.png) before credits and replay. The earlier High and Low test cameras turned back toward the nearby joint after crossing. The updated script takes several additional steps into the court.

## Compare the scenes

[Open the local comparison gallery](Evidence/Gallery.html)

The Stage and dedicated native pairs use matched camera poses. Web captures come from walking the route. Stage shows the saved placements before controllers resolve the outlets. The map has a dry insert there. The working view and flow appear in Play. See [additional angles, rays on and off, and test setups](Evidence/LightingPairs/README.md).

| View | Stage production | Native Play | WebGPU High | WebGPU Low |
| --- | --- | --- | --- | --- |
| Cascade | [Before Play](Evidence/LightingPairs/Stage/cascade.png) | [High](Evidence/LightingPairs/Native/sanctuary/frames/cascade-rays.png) | [Swallow](Evidence/VoyageHigh/01-waterfall.png) | [Swallow](Evidence/VoyageLow/01-waterfall.png) |
| Night Court | [Wall](Evidence/LightingPairs/Stage/valve.png) | [Revealed](Evidence/LightingPairs/Native/night/frames/valve.png) | [Shutters](Evidence/VoyageHigh/17-shutters.png) | [Silhouette](Evidence/VoyageLow/17-shadow.png) |
| Common Morning | [Dry](Evidence/LightingPairs/Stage/morning.png) | [Pulse](Evidence/LightingPairs/Native/theatre/frames/morning.png) | [Vents](Evidence/VoyageHigh/24-vent.png) | [Windows](Evidence/VoyageLow/24-vaults.png) |

[Joint view](Evidence/VoyageLow/07-portal.png) · [Recovery](Evidence/VoyageHigh/26-open.png) · [Cup](Evidence/VoyageLow/27-cup.png) · [Distant reply](Evidence/VoyageHigh/28-distant.png) · [Changed court](Evidence/Native/Final/answer/sun.png).

## Authoring checks

Tests used Kaiju's authoring workspaces and their automation APIs, including isolated copies and early rigs. They cover representative edits. A human did not manually exercise every inspector control. The restored production project is the editable source.

| Area | Edit and restoration |
| --- | --- |
| Stage and puzzle | [Grille inspector and Play](Evidence/Grille/README.md) on the Bath prototype. Speed 1.3 → 0.65 → 1.3. At the same tick the height changed from 2.788 to 2.149 m. The saved speed was checked after restoration. [Player speed](Evidence/Interface/WalkSpeed.json) moved 2.453 → 1.227 → 2.453 m on the same input. |
| Mesh | [Pine reimport and bounds](Evidence/botany-roundtrip.txt) changed the crown, then restored source geometry and size with instance links preserved. |
| Material and texture | [Studio bounce](Evidence/studio-roundtrip.json) 1 → 0.15 → 1. [Return texture](Evidence/texture-roundtrip.json) Inherit → Nearest → Inherit. |
| Motion FX and VFX | [Live authoring tests](Evidence/FX.json) FeederOuter radius 34 → 27 → 34. Pine pollen rate 6 → 4 → 6. [Production map selection](Evidence/Editor.png) shows CommonMain and texture output. |
| Timeline | [SeaBreeze](Evidence/Breeze-isolated.json) updraft 0.22 → 0.41 → 0.22 m. |
| Lighting | [Camera exposure](Evidence/Lighting/roundtrip.json) 1 → 0.625 → 1 on the isolated rig. |
| UI and actions | [Watch](Evidence/Interface/edits.json) THE SPRING WATCH → THE EARLY WATCH → THE SPRING WATCH. [Hint key](Evidence/Interface/input.json) H → K → H. |
| Sound | [Acoustics](Evidence/audio_roundtrip.jsonl) water gain 0.41 → 0.19 → 0.41, outlet link and tap cue swap, restore and reopen. [Stereo mixer](Evidence/audio_mixer.txt) checks 26 WAVs. This verifies cue editing and playback. WAV sample editing uses the saved source masters and edit script. |

## Performance and remaining limits

Edge 159.0.4402.78, WebGPU, NVIDIA GeForce RTX 4080 SUPER. The six files include **52,047,354 bytes** of compressed game data and WebAssembly. Cold first observed frame on loopback was 3.61 s at High and 5.17 s at Low. Short samples include browser scheduling. See [all frame intervals, memory and hardware notes](voyage.md).

| View | 1080p High FPS | p95 ms | 720p Low FPS | p95 ms |
| --- | ---: | ---: | ---: | ---: |
| Waterfall | 55.90 | 18.2 | 56.07 | 17.6 |
| Arcade joint | 30.43 | 54.2 | 48.75 | 52.2 |
| Moving bridge | 56.93 | 18.1 | 55.43 | 17.6 |
| Shadow | 56.99 | 18.2 | 57.58 | 17.8 |
| Synchronized vent | 56.57 | 18.2 | 56.43 | 18.0 |

The portal is the largest measured cost. The tested browser misses sustained 60 FPS at 1080p and has spikes beyond 33.3 ms at 720p. A midrange GPU was unavailable. The native active High portal averaged 18.53 ms with 19.99 ms wall p95. Native Low averaged 16.80 ms with 18.03 ms p95. [Native diagnostics](Evidence/LightingPairs/README.md) include separate GPU, wall, GI, ray and memory measurements. The active native observations come from instrumented Play.

High native dispatches hardware diffuse GI, reflections, contact shadows and AO on the test GPU. Directional and local shadows use raster maps. The [web diffuse bake](materials.md) computes first bounce from a sunlit plane. It does not model scene-wide multi-bounce transfer or fine occlusion between neighboring objects. The native path attenuates indirect light separately. Frame-by-frame leakage, shimmer, cascade transitions and cache invalidation across all hardware have not been exhaustively characterized.

Portal views are bounded, single-depth and can soften close to the plane. Ballistic flights integrate gravity and transport velocity through the configured exit. The poppy has a controlled exit speed and the return trough guides a failed weight home. The walkable route uses authored floors and barriers. Some route limits and the cast pattern's control vertices are in Go. Moving an entire room beyond its authored boundary or recutting a shutter can require corresponding code changes. Mouse motion reads Kaiju HID delta because the input map lacks a mouse-axis action. Keyboard look and the remaining gameplay controls use actions. No human pacing study, speaker listening test or independent art-quality review has been completed.



