# Following the water in Edge

Run from the project root after a complete web export. Install Python Playwright and Microsoft Edge on the test machine. Each invocation starts a fresh headless browser, serves only the local build over loopback on a temporary port, writes PNGs and a JSON report and shuts the server down. Run one profile at a time.

    python tools/voyage.py --height 1080 --quality 2 --seconds 9 --late-flower --replay --portraits --stride --output Evidence/NewHigh
    python tools/voyage.py --height 720 --quality 0 --seconds 10 --settings --mistakes --east --checkpoint --replay --stride --output Evidence/NewLow

Specify **--channel chrome** to use Chrome instead. For quick authoring passes set **--seconds 0** to omit the benchmarks. Use **--stop bath**, **--stop weigh**, **--stop night** or **--stop theatre** to rehearse a subset. **--web DIR** selects a separate export to test.

The browser opens **/?watch=1**. The game publishes a read-only snapshot for observation. The script sends ordinary mouse clicks and keyboard events through Playwright. Arrow keys set the gaze, WASD moves, and E, F and Q operate devices. Distance and heading feedback absorb variations in frame rate. The script neither writes game variables nor seeds saves. Its fast traversal assumes prior knowledge of the route.

The report records the available adapters, the default WebGPU vendor, resolution, quality, cold local startup, transfer sizes, errors, button presses, pose and progression at captures, WebAudio output and sampled frame intervals. **passed** is set only on normal completion with no observed browser errors. Read **failure** and open **failure.png** if it stops. A missed prompt may mean a layout change or unexpectedly coarse input on the test system. The named positions are near the corresponding route methods.

- **cold_to_kaiju_ready_s** runs from navigation to the loader’s ready state. The more conservative **cold_to_first_frame_s** waits for an actual game snapshot and two animation callbacks. Neither includes browser startup. Loopback transfer times do not predict public hosting.
- **compressed_payload_bytes** sums encoded gzip bodies actually fetched. **resources** also lists the launcher scripts. **bytes** and **sha256** identify the exact local files used for a run.
- The browser samples requestAnimationFrame spacing for each listed view after a short settling period. **p95_ms** uses the nearest-rank 95th percentile. These intervals include browser scheduling and display cadence. They do not directly measure GPU execution time. Measurements run in a headless session with read-only telemetry enabled.
- **runtimeHeapBytes** lists Chromium's sampled JavaScript heap usage and separate backing storage figures. GPU allocations and total process memory are outside the scope of these snapshots. **audio** reports the last available stereo output peak from Kaiju's WebAudio mixer when the image was taken.

## Spoilers for regression testing

The **--east** check tests the eastern bell alone and waits for it to drain. The optional mistake route reads all three hints, resets in the first court, tries the occupied swallow, listens to each workstation, reads the yeast and domino tiles, tries the shallow shaft, changes and reverses an unaligned shutter, and tests an unbalanced splitter and an unsynchronized pair before the successful pulse. The checkpoint test reloads after the first joint and confirms the room, flower, wheel and quality were retained. Replay checks that a new watch begins with repairs and inventory cleared. The settings test changes and restores the controls in pairs, resizes while paused and reacquires the pointer. Inspect the per-run report to see which checks actually completed.

## Reading the latest captures

[Release measurements and checks](THAW.md) use the illustrated launcher. **--portraits** adds reverse approaches to the mural, the grille from below, the far shore and the white seeds in front of the cypress. **--stride** measures four DAAD runs across the open joint, then the first crossing. The meter includes the time between inputs and the browser’s scheduling. The crossing is brief and sensitive to a single long frame. Check **intervals_ms** and **route** in the report before comparing these with settled samples.

To capture the opening with game sound, run **python tools/opening.py**. The recorder uses the game canvas and a parallel WebAudio output in a fresh local page. These recordings are separate from the timing runs. The saved MP4 in [the art book](Evidence/Thaw/index.html) is the 1080p take transcoded to 30 FPS H.264 with AAC stereo. Do not use the video frame rate to measure performance.

## First-pass measurements before Thaw

### 1280 × 720 · quality 0

Headless Edge 159.0.4402.78 used NVIDIA GeForce RTX 4080 SUPER with driver 32.0.16.2147. The WebGPU adapter identified itself as nvidia lovelace. On loopback, Kaiju reached ready in 2.80 s and the first observed game frame in 5.17 s. The compressed WebAssembly and game data totaled 52,047,354 bytes.

| View | Seconds | FPS | Mean ms | p95 ms | Max ms | JS heap MiB | Backing storage MiB |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Waterfall | 3.01 | 56.07 | 17.84 | 17.60 | 103.20 | 11.2 | 163.3 |
| Portal | 3.02 | 48.75 | 20.51 | 52.20 | 69.40 | 32.2 | 244.5 |
| Bridge | 3.01 | 55.43 | 18.04 | 17.60 | 51.50 | 32.6 | 226.1 |
| Shadow | 3.00 | 57.58 | 17.37 | 17.80 | 18.10 | 29.5 | 281.0 |
| Vent | 3.01 | 56.43 | 17.72 | 18.00 | 35.30 | 26.7 | 191.0 |

[Captures and report](Evidence/VoyageLow/report.json) · passed · 0 logged errors · 272.2 s elapsed · highest sampled WebAudio peak 0.292.

### 1920 × 1080 · quality 2

Headless Edge 159.0.4402.78 used NVIDIA GeForce RTX 4080 SUPER with driver 32.0.16.2147. The WebGPU adapter identified itself as nvidia lovelace. On loopback, Kaiju reached ready in 2.26 s and the first observed game frame in 3.61 s. The compressed WebAssembly and game data totaled 52,047,354 bytes.

| View | Seconds | FPS | Mean ms | p95 ms | Max ms | JS heap MiB | Backing storage MiB |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Waterfall | 3.01 | 55.90 | 17.89 | 18.20 | 70.10 | 22.8 | 144.0 |
| Portal | 3.02 | 30.43 | 32.87 | 54.20 | 124.50 | 56.5 | 139.9 |
| Bridge | 3.00 | 56.93 | 17.56 | 18.10 | 18.60 | 36.8 | 239.9 |
| Shadow | 3.00 | 56.99 | 17.55 | 18.20 | 18.60 | 41.7 | 286.4 |
| Vent | 3.00 | 56.57 | 17.68 | 18.20 | 35.00 | 41.2 | 192.6 |

[Captures and report](Evidence/VoyageHigh/report.json) · passed · 0 logged errors · 208.1 s elapsed · highest sampled WebAudio peak 0.227.

Both reports cover the same WebGPU export through credits and replay. The lower preset includes the mistake, settings and checkpoint exercises. The routes use brief, fixed-view samples, with other applications on the machine. The first 720p startup overlapped the end of another test. A slower device may show different bottlenecks. This was the available high-end GPU. Midrange performance remains unmeasured. All five 1080p samples fell short of 60 FPS. The 720p averages exceeded 30 FPS, but the live joint missed the 33.3 ms frame budget at p95. The 1080p route exercised the east-only bell, with the drain logged after the stroke.

### Taking the flower on the return walk

    python tools/voyage.py --height 720 --quality 1 --seconds 0 --late-flower --replay --output Evidence/LateFlower

The [Balanced run](Evidence/LateFlower/report.json) checked the return trip without sampling frame times. Walk past the basin on its east side, then face the water to collect the flower. The updated test steps clear of the doorway after the last crossing before turning to face the repaired courtyard.
