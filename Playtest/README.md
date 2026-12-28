# Native playtest

Run the full route against the saved entry Stage from the project root. Use a Kaiju editor built from the same checkout as the project SDK. Close the project in the editor before building from the command line. Python 3.10+ with its standard library is sufficient.

```powershell
python .\Playtest\run.py C:\path\to\kaiju.exe .\build\FirstWatch
```

The destination must be a fresh directory. Add `--stop night` to stop after the Night Court. Available stops are `bath`, `weigh`, `night`, `theatre`, `harbour`, `recovery` and `answer`.

The runner builds with `--ai-driver`, starts a private local instrumented game, confirms its game session and checkpoint capability, then runs `default.lua` seven times against the **same** paused process. Each call plays its own section with real key input. No object transforms, puzzle state, saved progress or camera pose are injected. Sections keep individual calls within Kaiju's 30-second wall-clock script limit. A slow machine can still time out. The driver starts at 20 fixed simulation ticks per second. This accelerates the test and gives a reproducible movement distance per key. The driver bypasses save files and preferences. Test actual persistence separately in a normal game.

Each section records PNGs and `checkpoints.json` with the camera matrices, tick and selected entity transforms. Ticks count from the start of that section. The matching JSON beside each section folder includes its final gameplay state. The runner refuses to overwrite an existing baseline. The native game log is `native.log`. The script returns a nonzero exit code on a failed assertion or failed CLI call.

The editor's **Run playtest** entry uses `default.json` and runs only the Bath section for quick inspector edits. Check the **pressure** checkpoint to compare grille travel when changing **Sluice grille → Device (Go) → Speed**. Calling the Lua script with no parameters also runs the Bath. Use the Python runner for a complete playthrough. A single-call `section="all"` mode is provided for unusually fast hosts. It omits all images except **pressure** because of Kaiju's limit on the number of captures per test.

## What it checks

- Bath collects the poppy, reads Nikos's request, tests mismatched collars and verifies gate movement and passage to the upper arcade.
- Weigh checks all three hints and resets at the landing, then drops the counterweight twice, checks the failed shallow throw, retrieves the weight, tests the deeper connection and takes the weight across the moving bridge.
- Night tests the lamp, incorrect and aligned shutters, the last tile and the valve.
- Theatre attempts the unbalanced and delayed pulses before completing the synchronized run.
- Harbour inspects both sides of the settlement and enters the recovery threshold.
- Recovery leaves the flower, taps twice and waits for the reply.
- Answer returns through the joint, checks the credits and verifies a fresh replay. The result under `value.watch` records the ending. The following `value.replay` shows the reset game.

The script deliberately plays a known route. A successful run measures the solution and input handling. Its duration does not estimate how long a first-time visitor spends exploring.


## The flower in flight

Run the separate close study on a fresh `--ai-driver` build. Use the default 60 Hz step here. The main regression runner sets its own 20 Hz step.

    & $editor test Playtest/petal.lua --project . --launch --checkpoints build/Flight --update-checkpoints

The [eight checkpoints](../Evidence/Thaw/Petal/frames) use a 1280 × 720 framebuffer. The test samples the falling object, the reverse view through the outlet, the splash and the pickup. It checks the direction switch across the joint, the surface height and inventory. A five-frame settle after F lets the presented frame show the empty surface. To inspect a different tilt or far silhouette on **Ten minutes**, save the change in a working copy and use a separate capture folder. Restore the Stage field and rerun.

