# The last daylight

The [material index](materials.md) identifies the families. This guide covers the stone, bronze, foliage and sky. Every graph is editable in Material Studio. All eight texture sources in this pass come from mathematical fields in `tools/gilding_fields.py`. No photographs, downloaded texture sets or external shader files are needed.

## Three checks at walking height

- Look along the foot of a column, then back across the paving. Cooler seams should survive in shade. In sunlight the iron bands should be visible through a much finer pattern of leached pits. Select an individual block in Stage to try a different pigment. To change the pits across the family, open Travertine in Material Studio.
- Face the control pedestals in the first court. The upper lip of a brass handle should read against its darker socket. With the **polish** response at 1, the metal shows a tighter highlight. The green oxide retains a softer reflection. For local recess fill, adjust the collar's **Diffuse return** or the **Apron bounce** light in Stage. Test from the opposite side before changing the whole Bronze family.
- Stand just inside the grille and look up to the left of the breach. The sun should sit above the masonry through a veil of bright air. Turn back through the opening to check the navy upper sky, the clouds and their falloff above the sea. Return to the bath to check that the interior remains blue.

## Surface fields

The atlas uses a 4 × 4 grid. Each cell contains the same periodic grain, normal and mask patterns. Only the small Return texture changes with the selected cell. A different return strength can therefore use the same mineral pattern. The single set of UVs also lets Kaiju evaluate the material at native ray hits.

| PNG source in Imports and Content | Dimensions | Contents |
| --- | --- | --- |
| Calcite | 1536² | Linear RGB with pressure bands, ochre deposits, silt and small voids |
| CalciteRelief | 1536² | Perturbed local normals from the same bedding and fissures |
| CalcitePores | 768² | Occlusion, roughness and substrate |
| Patina | 1024² | Linear RGB with hammered marks, drawn scratches and oxide blooms |
| PatinaRelief | 1024² | Perturbed local normals from scratches, hammered metal and pitting |
| PatinaPores | 512² | Occlusion, roughness and remaining metal |
| MyrtleGrain | 512² | Soft veins and scattered wax in leaf pigment |
| Cirrus | 768² | Single cloud field with filaments, dense vapour and illuminated margins |

The eight textures contain 32.5 MiB of texels when expanded to four bytes per pixel before mip levels. This is a calculation for the texture data alone. Use the export log for Kaiju's actual estimate across the entire project.

**Make a smoother capstone.** Lower roughness a little on the individual Stage instance. To soften the physical relief everywhere, increase the `depth` divisor in the Calcite branch of `material()` in `gilding_fields.py`. It raises the local normal's Z component before normalization. Rebuild the maps in a test copy. For a hand-painted replacement, paint a single repeating tile and repeat it across all 16 cells. Retain the 4 × 4 layout on every map except Cirrus.

**Bleach a new bronze casting.** Try the **Pigment multiplier** control first. The Patina map modulates the vertex gold with blue oxide. In the packed map red goes to occlusion, green multiplies roughness and blue multiplies metallic. The Studio node called `tooth` scales roughness by 1.23 for Bronze and 1.19 for Travertine. This keeps the usual inspector range useful while giving corroded areas a duller highlight. The packed maps average 2 × 2 neighbourhoods to keep pits from sparkling at a distance.

**Preserve the scale.** In `tools/craft.py`, `box_uv` projects a face along its dominant normal. Paired triangles share an island. The nominal span is 0.77 m on parts listed in `brass` and 1.64 m on other mineral surfaces. Oversized islands shrink to fit their atlas cell. Subdivide a very large face if it needs a finer grain. Preserve the explicit UVs on framed images, motion panels, apertures and streams. Rebuild the mesh and its baked lighting after UV changes.

**Check the ray path.** The Travertine and Bronze graphs each use four texture samples. Myrtle uses two. Follow the product chains from the vertex pigment through tint, albedo and the baked return. Keep the maps on UV0. After editing the graph, inspect `raySurface` in the palette audit, then check the instance count and dispatch in the native comparison. Some expressions work on screen but cannot be represented at a ray hit.

## Sky and light

**Attica** uses Aether, a two-sided opaque unlit material. The graph projects the current viewing direction onto a high sheet. Red in Cirrus controls fine strands, green controls cloud mass and blue identifies lit edges. Set **Cloud drift** to 0 to compare the same cloud shape. **Cloud layer** changes the sheet scale. **Cirrus amount** and **Cloud mass** independently control cover. A height fade clears the horizon. The **day** response trades some sky radiance for warmer scatter. Aegean remains a separate vertex-colour graph for distant silhouettes.

Keep the scene's shadows and sky aligned. In Lighting, the sun override starts at azimuth 43° and elevation 23°. Those values also live in Aether's **Sun** group. With angles a and e, the direction toward the sun is (−sin a cos e, sin e, −cos a cos e), approximately (−0.628, 0.391, −0.673). If retiming the sun, check the glint on the water and update the bake direction in `tools/lumen.py` too.

Edit Lighting separately from the Stage lights. The starting grade in `tools/vespers.lua` uses fixed exposure, ACES, warm direct sunlight and a cool hemisphere. Compare the opening in both directions before increasing bloom. A low warm fill near the collar lifts the contact metal. The cool bath fill has shadows disabled to avoid striping on the mosaic. The inspection spotlight casts the shutter silhouettes. For the Windows profile, test the bronze with ray reflections on and off. The roughness cutoff of 0.56 and reflection strength of 0.21 keep the oxidized ridges from flickering between two different responses. Adjust dynamic GI independently of **Diffuse return**.

## Regeneration

Use a closed project copy. Set `$k` to the matching Kaiju editor executable. Use Python with NumPy and Pillow. Back up artist edits in both Imports and Content first.

1. Run `& $k validate --project .`. Inspect the current source and imported map pairs. The generator rejects a pair whose bytes disagree. Matching hand-edited sources can still be replaced by the generator.
2. For the eight maps alone run `python tools/gilding.py $k . --skip-materials --skip-lighting`. Add `--skip-sky` to preserve Cirrus. The generator uses stable seeds for each field. It registers changed images through Kaiju's import planner, checks the Content IDs and reopens the asset records. `Evidence/Gilding/revisions.json` records map digests and graph checks.
3. To check the graph migration without regenerating images run `python tools/gilding.py $k . --skip-textures --skip-lighting`. Existing controls and response tracks are kept. Already migrated graphs are reopened and profiled. Edit subsequent graph changes in Studio. The full command without these flags also reapplies the Lighting recipe. Reserve `--bind` for isolated prototype scenes since it edits Attica and Vespers.
4. The separate `tools/smalt.py` recipe builds Opus and Hyalos. Run `python tools/smalt.py $k --project .` only when regenerating those source images. The script writes the inlay and relief maps, installs them and checks the graphs. The older `tools/minerals.py` retains the initial Return recipe for reference. It predates the current surface maps.
5. Run the [Studio and inspector checks](materials.md#verification). Open the saved meshes in Stage and in Play. Validate again and make a new web export before checking the browser. A previous export keeps its own copy of the cooked textures.
