# Camera and interface

Select **Nikos** in Stage. Keep **Is Main Camera** unchecked. The player component owns the primary viewpoint in Play. The Stage camera marker remains useful for composing the opening. Its local negative Z points forward. The project's Watch component resolves the player position, crossing and collision.

On **byw.player**, **WalkSpeed** is metres per second and **TurnSpeed** is degrees per second with arrow keys. Mouse sensitivity multiplies 0.105 degrees per pointer unit. The camera uses a vertical field of view. **ReducedMotion** removes step bob. The sight stays level when a joint changes heading. **Title**, **Letters** and **Interval** accept alternate UI content IDs. A blank field uses the ID in `src/gameplay/player_screens.go`.

## Controls

Click anywhere to capture the pointer and begin. Enter also works. Use WASD to walk. Look with the mouse or the arrows. E uses the nearest aligned device, F carries or drops, Q turns a collar, H asks for a hint, R resets the room and Tab hides or restores the HUD. Escape releases the pointer and pauses. Click a numbered, minus or plus keycap to adjust a setting. Hover to see its effect. Click outside the keycaps to resume. Changing tabs or losing the pointer pauses the watch.

| Pause key | Change |
| --- | --- |
| 1 / 2 | Lower or raise sensitivity |
| 3 / 4 | Narrow or widen the view |
| Minus / Equals | Lower or raise volume |
| 5 | Cycle High, Low, Balanced |
| 6 | Toggle reduced motion |
| 7 | Toggle sound captions |
| 8 twice | Start over and clear the checkpoint |
| Backspace | Disarm a pending restart |

Find the action bindings in **Settings → Input actions**. The Kaiju input map handles keyboard actions and trackpad pan. Pointer motion comes from Kaiju's window mouse delta because its action map has no mouse-axis binding. Update the on-screen key names in UI Studio when rebinding. Rebuild after changing bindings.

## UI Studio

* **Content/UI/Watch.kui** contains both title and credits. Preview the ending with `{"opening":false,"closing":true,"begin":"Click to play again"}`. The opening bird and closing cup use the same image frame. Preview the reflected light under the bird with `{"glints":true}`. The eight-second animation lives in the stylesheet under `reflect`. Reduced motion keeps the illustration still. The title's right side remains clear for the live view.
* **Content/UI/Letters.kui** is the reticle, interaction strip, caption strip and ceramic note. The text in Studio is sample copy. Watch supplies live text. Preserve each `bind` name and control type when changing the layout. At 640 × 360, aim for up to 65 characters per prompt, 80 per caption and 135 per note. Use the test script below to check wrapping.
* **Content/UI/Interval.kui** is the pause sheet. The labels provide Studio previews and live values. Preserve the button IDs, action names, help text and data-action fields. A button and its matching keyboard action use the same adjustment logic. `src/gameplay/player_interval.go` keeps the sheet open while settings change.

Save in UI Studio and rebuild normally. For a fresh project only, `python tools/ui_install.py PATH_TO_EDITOR` creates missing screens and links their IDs. Existing assets are opened and kept by default. Its optional `--replace` restores the three distributed designs from the Lua sources and discards local design edits.

## Cover and address artwork

Eleven original SVGs illustrate the three screens. There are no external fonts in the inscription. **FirstLight.svg** holds the two lines of lettering as individual vector contours. **Porcelain.svg** is the swallow stamp. **Glint.svg** catches light beneath the bird. **Threshold.svg** is the final cup and flower. **Seaward.svg** carries the olive branches, poppies, aqueduct, cliff and fading ink wash. **Tide.svg** is the small rule. To change the composition or the position of the type, open **Watch** in UI Studio and select the named image. Edit the paths in the corresponding SVG for finer changes.

For signed notes, **Intaglio.svg** carries the translucent flower and bird. **FiredSlip.svg** supplies the side borders. **Touch.svg** and **Sounding.svg** are the interaction and caption strips. **Bearing.svg** is the sight. Edit the source in **Content/UI** using the SVG editor selected in Kaiju. Save the SVG in place to preserve its asset ID. Keep the document self-contained. A matching copy of each original is in **Imports/Vellum**.

The note body and signature use two UI Studio labels. In a Device's **Text** field, separate the name from the sentence with at least three spaces on either side of a slash. An unsigned hint uses the plain card. Keep the letter bindings, plus the IDs on `instruction` and `sound`, when moving those panels. Their short and compact classes keep small prompts clear of the lower corners.

**Regeneration is optional.** To rebuild the distributed screen designs on a closed copy of this project, run `python tools/vellum_install.py PATH_TO_EDITOR`. It overwrites all eleven source drawings and all three layouts with the masters in `tools/vellum_art.py` and `tools/vellum_screens.py`, then saves the layouts through UI Studio. The current screen IDs are preserved. For a backup restored without Kaiju's conversion cache, run a normal project build first. Preserve local art edits separately before regenerating. The `--art` flag regenerates only the illustrations.

## Lighting and persistence

High uses the authored Lighting profile. The Windows profile requests diffuse GI and a short reach for contact shadows, AO and reflections. Balanced disables ray tracing. Low also reduces cascade range and budget, and disables temporal AA on native. The inspection lamp's raster shadow stays enabled. After beam or shutter changes, verify both the mask and the valve in Low. Tuning lives in **Lighting → GI**, **Rays** and **Shadows**. Changes to a global profile do not propagate to the existing Windows snapshot. Review both.

Native saves use the per-user configuration directory under **BeforeYouWake**. On Windows this is `%APPDATA%\BeforeYouWake`. The files are `watch.bin` and `preferences.bin`. Web uses browser local storage under `byw.watch.v1` and `byw.preferences.v1`. Reuse the same host and port. Settings override the authored defaults once changed. Replay clears the watch and preserves preferences. Instrumented native runs skip persistent storage.

## Verification

Use the engine executable that built the project. All scripts require Python 3. The browser check uses Python Playwright and Edge.

* `python tools/ui_legibility.py PATH_TO_EDITOR` opens Letters in UI Studio, previews an unsaved long-text sample from 640 × 360 to 1920 × 1080 and records text bounds.
* On an **isolated copy**, `python tools/ui_roundtrip.py PATH_TO_EDITOR` changes the title's watch label, saves, reopens, restores and reopens again. See `Evidence/Interface/edits.json`.
* `python tools/ui_focus.py msedge --headed` runs against the latest web export and serves it on a temporary loopback port. It checks capture, movement, Escape, resize, quality, blur and tab return. Inspect the images under `Evidence/UI-browser`. The reported cadence uses animation callbacks over four seconds. It is independent of the renderer's GPU counters.
* From `src`, `go test ./gameplay -run TestPlayer` checks the crossing direction, diagonal velocity, checkpoint replacement, preferences and one-shot replay flag. `Evidence/Interface/WalkSpeed.json` records an isolated native test of the inspector field. At 60 Hz the same W input moved 2.453 m, then 1.227 m after halving WalkSpeed, then 2.453 m after restoring it.
* In a disposable copy, `python tools/vellum_reopen.py PATH_TO_EDITOR` changes the sun in the SVG, reloads it through Content and UI Studio, checks that the image changed, restores the original and verifies an identical PNG.
* `python tools/vellum_edge.py` checks the title, hint, replay confirmation and settings at four window sizes against an existing web export. It writes images to `Evidence/VellumWeb`.
* `kaiju test tools/vellum_test.lua --project . --launch --checkpoints Evidence/VellumNative --update-checkpoints` captures the native 60 Hz route from title to signed tile. Omit the update flag when comparing an existing approved reference set.
* `python tools/vellum_click.py` checks settings clicks, keyboard handoff, pointer recapture, cancellation and confirmed replay on a fresh Edge profile. For a timed sample of the animated reflection and its still alternative, add `--reflections` with Pillow 13 or later installed.
* `kaiju test tools/vellum_click.lua --project . --launch --checkpoints Evidence/VellumButtons --update-checkpoints` verifies clicks against the paused Vulkan game. Use a new reference directory or omit the update flag to retain a previous reference.

## Before the first frame in a browser

Kaiju generates the browser page with each web build. Run `python tools/spring.py` from the project root after exporting. The command embeds Seaward, Porcelain, Glint, FirstLight and Tide from **Content/UI** into **build/web/index.html**. The drawn sources are the same ones used by Watch. Edit the SVGs in the project and rerun the command. Page layout and the reduced-motion rule for the highlight live in **tools/spring.css**. Neither the game payload nor the loader’s script changes.

The progress element stays connected to Kaiju’s live byte counter. On **kaiju-ready** the page retains its art for two animation callbacks while WebGPU finishes its first render. It releases the overlay without adding a clock delay. The game then renders the interactive title through **Watch.kui**. Verify startup, 404 display and proportions with `python tools/spring_test.py`, then use the regular [browser route](voyage.md). The page test isolates the layout and deliberately fails the archive request in a second private test tab.

