# Smaller web releases

The hosted edition uses the shared Go runtime in the parent folder. This optional post-export step is specific to the web release. It keeps the desktop build and artist assets unchanged. Use Python with NumPy and Node.js 18 or later.

1. Export the web release and run the illustrated launch page step in README.md.
2. From the game project, run the following commands in PowerShell. Choose a new staging directory for each run.

    ```powershell
    $stage = Join-Path $env:TEMP ("byw-" + [guid]::NewGuid())
    New-Item -ItemType Directory $stage
    Copy-Item build/web/wasm_exec.js $stage
    python tools/web_pack.py build/web "$stage/Before You Wake"
    python -m http.server 8080 --bind 127.0.0.1 --directory $stage
    ```

3. Open [the staged game](http://127.0.0.1:8080/Before%20You%20Wake/). Verify the title, audio and a joint crossing. When publishing, check the shared wasm_exec.js matches the exported copy. Copy the contents of the staged game directory into the corresponding site directory as a set. If using a web cache, refresh main.js and the data chunks together.

## How it works

Current Kaiju exports include lossless geometry packing. When the launcher contains a geometry recipe, the staging script checks the compressed chunks and Wasm header, preserves the exported binaries, and versions the launcher and download URLs together. Keep the shared Go runtime in the parent directory. WebGPU uses the smaller production probe field described in [Global illumination](../README.md#global-illumination).

### Legacy exports

The web archive includes the GLB models and corresponding Kaiju KVG1 streaming pages. The packer looks up exact 64-byte vertices in each mesh section. It writes vertex references and stores unmatched vertices unchanged. It also encodes 32-bit index buffers using differences and groups the matching byte positions before gzip. The original chunk lengths after inflation are preserved.

The generated launcher restores the data in place before Go opens the archive. The decoder uses a scratch buffer sized to the largest individual stream. The packer runs that same JavaScript decoder in Node and compares all reconstructed archive bytes by SHA-256 before writing the entry page. Keep web_unpack.js next to web_pack.py. The tool targets this project's current single-archive format and checks for incompatible launchers.

The comparison and browser reports are in [Evidence/WebFit](../Evidence/WebFit/index.html). Nine pairs cover the title through the upper arcade. Keep using the unmodified Kaiju export as input for future builds.
