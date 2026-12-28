# Before You Wake · Stone, water and light

Select a mesh in Stage. Its **Material** points to the shared graph. Its **Shader** properties let you tune just this object. Open the asset in Material Studio and use **Gameplay** to audition a response from 0 to 1. Each graph also works at rest. To drive a response in play, bind its input to a component field on the object. Saving a graph and saving an instance override in Stage are separate operations.

| Material | What to look for | Response | Useful controls |
| --- | --- | --- | --- |
| Travertine | Cut stone, plaster, masonry | wetness | Pigment, roughness, diffuse return, grain, pores and relief |
| Bronze | Rings, machinery, finger grips | polish | Roughness, metallic, patina, etching and diffuse return |
| Myrtle | Two-sided foliage | thaw | Pigment, leaf veins, roughness and diffuse return |
| Opus | Mosaic panels | damp | Enamel, chisel marks, polish and sheen |
| Hyalos | Ribbed privacy glass | morning | Enamel, chisel marks and light behind the pane |
| Glaze | Ceramic instrument | read | Map in slot 0, pigment and glaze |
| Beyond | Joint aperture | transit | View in slot 0 and exposure |
| Spring | Streams | pressure | Drift, aeration, chop and coverage |
| Windward | Pools | wind | Drift, chop, glitter, reflected sky and coverage |
| Salt | Open sea | wind | Sky reflection, sun colour, glitter and scattered light |
| Flecks | Reflected water patterns | spray | Drift and reflected light |
| Aether | Attica sky dome | day | Sky radiance, horizon and zenith, sun angles and cloud layers |
| Aegean | Distant silhouettes | day | Vertex pigment and radiance |
| Windows | Vault lights | light | Vertex pigment and radiance |
| Inspection | Inspection beam | focus | Vertex pigment and radiance |

### A repair in the first court

1. Select **Spring collar** in Stage. Note its Bronze shader overrides. For a warmer recess, raise **Diffuse return** a little. For a worn grip, try **polish** in Material Studio. The response lowers roughness and raises metallic. Keep some contrast with the socket behind the grip.
2. Check the result at arm's length and from the bath entrance. If the pattern seems too strong on multiple fittings, inspect the family's **Surface maps** in Studio. [The finish guide](gilding.md) explains how to edit the maps and keep the hardware ray path.
3. Check **Glaze** in Play. The ceramic surface takes its moving map from the Motion component. **Beyond** takes its image from the offscreen camera. Keep the two on separate meshes with the full 0–1 range of UV0. Both use slot 0 and decode the display input from sRGB. A static preview cannot establish whether a live texture is updating.

### Light in the stone

The linear vertex colour holds the mineral or botanical pigment and local shelter. The **Diffuse return field** is a small image called `Return.png`. Each triangle addresses one of 16 warm irradiance values through UV0. **Diffuse return** scales that image at each instance. The graph multiplies it by pigment and instance tint before adding the result at the emission pin. Setting **Diffuse return** to zero isolates this term for comparison. Sky illumination, vertex occlusion, direct light, moving shadows and Windows dynamic GI remain active.

The starting estimate is a sunlit Lambertian apron. For a unit face normal n, its projected share of the lower hemisphere is (1 − n.y) / 2. With reflectance 0.53, cosine 0.76 and irradiance scale 0.68, the approximate first return is

    b = 0.53 × 0.76 × 0.68 × (1 − n.y) / 2

The scene bake adds the actual architecture. It traces shelter and light returned from surrounding surfaces. Upper paving faces store contact and cool shelter in vertex colour and choose a return cell per triangle. Repeated blocks use local vertex occlusion, with per-placement **Pigment multiplier** and **Diffuse return** from the world pass. Moving components retain a stable material as they turn. See [GARDEN.md](GARDEN.md) for the retained source geometry, rebaking and reimport sequence. Rebuild after moving a large occluder, altering the sun direction or tilting a baked placement. Review Stage overrides before regenerating anything.

### Import defaults

The untextured GLBs import with basic fallback materials. The `*_mat.material` files now contain independent Studio graphs. Their IDs and group memberships stay intact. Some earlier defaults read return from vertex alpha and use procedural mineral grain. Later copies inherit the Travertine graph in use at conversion. The Stage placements use the named families above. Assign the matching family explicitly when placing a new copy. The original conversion history is in `Evidence/converted-materials.json`. Additional conversions are recorded under `Evidence/Thaw`. Run `python tools/palette.py $k .` to reopen every material in Studio and compare the endpoints of its responses.

For a new untextured model, inspect the stock fallback first. From a closed project run `python tools/convert_imports.py $k . --group Model.glb --key stone` with the matching editor's absolute path in `$k`. The tool checks the stock basic shader, seeds the fallback with Studio source and uses Studio to compile, save and reopen it. Imported maps or a different shader require individual review. Check the result on the mesh in Stage.

To update geometry already in the project, use `python tools/refresh.py $k . Stone --review` after preparing the GLB in Imports. Read the plan under `Evidence/reimports`. Omit `--review` to apply a reviewed update. The tool checks the source revision, surviving mesh keys, fallback assignments, Studio file hashes, replacement bytes and Stage overrides. Resolve removed or renamed parts before proceeding.

### Verification

Run checks in a disposable project copy with the editor closed. Start with `& $k validate --project .`. Repeat it after the last save and compare the saved Stage with Play.

- `python tools/audit_palette.py $k .` opens every Studio document, validates it, samples three points of its response and checks exposed controls against placed shader properties. See `Evidence/palette-audit.json` for the per-asset results.
- `python tools/gilding_check.py $k .` edits and restores controls on Travertine, Bronze, Myrtle, Aether, Opus and Hyalos. It checks two texture filter settings in the asset inspector and reopens every change from disk. Results go to `Evidence/Gilding/studio-check.json`.
- `python tools/check_materials.py $k . --mesh "MODEL_ID#mesh=column"` temporarily changes the diffuse return control, restores the source revision and captures the imported column in Studio with two wetness settings. Replace MODEL_ID with the ID of Stone.glb. The evidence is in `Evidence/studio-roundtrip.json`, `stone-studio.png` and `stone-wet.png`. Run `python tools/check_texture.py $k .` to exercise the Return texture inspector.
- `python tools/compare_rays.py $k .` runs an instrumented native game on supported hardware. It compares raster and ray views at matched poses and checks dispatch and ray geometry. Samples cover 60 presented frames per view after settling. The simulation pauses during each stationary sample interval. See [lighting comparisons](Evidence/LightingPairs/README.md) for the camera poses and method. Use the interactive browser route for play performance.

