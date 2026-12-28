# The sound of the watch

The three movements in **Dawn** share a small room of air. Nikos announces himself on plucked strings, the reed opens into a bowed resonance and a drop catches the beat. A map brings in Ione's struck porcelain. When the bells agree, the two phrases finally play in the same passage. The director then retires the recurring music. Give the last knocks room.

## Edit in Kaiju

1. Open the sanctuary Stage, select **Resonance** and expand **Acoustics**. Its five entity pickers are actual source pivots. Move a linked entity or select a different target to reposition the sound. Use **fall** for the opening channel, **mouth** for the swallow and **wheel** for the other outlet. A diversion fades one outlet down as the other starts. **surf** and **insects** locate the shore and tree.
2. Adjust **waterLevel**, **islandLevel**, **walkLevel**, **impactLevel**, **pipeLevel** and **scoreLevel** independently. Gains run from zero to one before listener distance and player volume. **waterRange** and **signalRange** use world metres. **repeatDelay** sets the quiet interval between starts of the automatic call. A map or machine can interrupt that interval.
3. Audition a WAV from **Content / Audio**. Use the corresponding Sound picker on **Acoustics** to replace one recording independently of the others. For example, **knock**, **reply** and **slow** refer to individual physical contacts. The distant improvisation is one clip. Retain individual contacts for caption and ripple synchronization. Save and reopen the Stage, then rebuild both targets.
4. For a quick A/B, set **waterLevel** to 0.19, swap the **mouth** link to the wheel and enter Play. Listen from the bath. Restore 0.41 and the original mouth link after testing. In an instrumented game the Audio Monitor lists the spatial cues as direct sounds. Music also uses spatial sound voices so the camera hears a location for each phrase.

### Playback limits

The mixer reserves five spatial voices for the continuous sounds, two for a score transition and up to seven for simultaneous one-shot effects. Another effect can replace the oldest one. This leaves two of the SDK’s 16 resampling lanes available. An early native test exposed a mixer crash during the deep throw at accelerated simulation speed. The revised limit held through the full native test.

## Source and packaging

**Imports/AudioMasters** contains three full-resolution stereo WAVs, 48 kHz PCM. **Dawn.wav** holds the score, **Island.wav** the water, shore and insects, and **Stone.wav** the footwear, mechanisms, pipe and pressure bell. The selection times, resampling, edits, reflected copies, tuned second bell and crossfaded loop boundaries are in **tools/audio_edit.py**. Run with Python 3 and NumPy from a working copy. It rewrites only the prepared 24 kHz mono WAVs in **Imports/Audio**. The 26 clips total 5,861,036 bytes before compression.

For a new content database, run the following from the project root with the editor closed.

    python tools/audio_edit.py
    python tools/audio_import.py C:\path\to\kaiju.exe

The import tool checks the headless session and project identity, verifies each import plan and records the assigned IDs in **tools/audio_fields.json**. It leaves matching existing files in place and stops on different content. For an alternate cut in an existing production project, import the new WAV under a unique name via Content and change its Stage picker. Preserve the original clip until the change is approved. The script does not update existing Stage bindings.

## Reproduce checks

From **src**, run **go test -v ./gameplay -run TestSanctuaryReel**. The test loads all 26 Content clips through Kaiju, moves the waterfall from the left to the right, then verifies silence outside its radius. From the project root with a web build, Python Playwright and Microsoft Edge installed, run **python tools/audio_browser.py**. This serves the local export and samples its WebAudio output with real menu clicks, movement, Escape and resume.

The files **Evidence/audio_roundtrip.jsonl** and **Evidence/audio_play_*.txt** come from the isolated Hydrophone test Stage on the same SDK. Its entity and content IDs belong to that copy. Through the headless Stage authoring API the test changed the water level from 0.41 to 0.19, replaced the mouth link with the wheel and changed the knock to the reply recording. It saved, reopened, read each value, restored all three and reopened again. Each state validated. Instrumented native Play reported the source moving from (5, 1, -4) to (2, 1, -4) and back, and the knock clip ID changed and returned. The measured gain was still fading in at the sampled frame. Kaiju automation performed the Stage edits. The manual GUI path remains unverified.

**Evidence/audio_mixer.txt** records the two-channel energy measurement. **Evidence/audio_browser.json** records sampled output peaks from the web export. Nonzero sample peaks confirm mixer output. They cannot verify the listener's physical speaker output or establish glitch-free playback on other devices.

## Credits and rights

All recordings were generated specifically for *Before You Wake* with OpenAI Sound. The original sound direction, cue arrangement, spatial mix, edits and source scripts were created for this project. No external recordings, music samples, performances or third-party sample packs were imported. Use of the generated recordings follows the terms of the account that created them. No additional sample-library license is bundled.
