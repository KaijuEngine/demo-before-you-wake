# Editing the coast

At the upper bridge look west through the arches towards the old salt road. At the theatre, stand near the outer edge after the pulse and look south past the bath. These sight lines show the settlement’s scale at two elevations. The two sets of lit panes are active devices. All surrounding masonry, strata and plants can move independently in Stage.

- In **Coast / The fault**, each stone brow pivots at the seaward edge of the roof beneath it. Set the origin just below the coping to hide seams. Keep the bottom clear of the upper row of windows. The sleeping gallery porticos have six panes per bay. Move those panes with the matching bay when rerouting the frontage.
- In **Coast / Stacks and sea arches**, the model faces local positive Z, with its waterline at the origin. Place it at Y = −3 m. The salt line, algae and iron stains are vertex colours. Where present, move the corresponding tide mesh and juniper with a stack to keep the surface accents aligned.
- **Coast / Intertidal** has separate rock and foam entities. Tide meshes should stay at Y = −3 m even when changing rock height. Their broken crescents trace the shallows.
- **Coast / The light well** contains the terraces and the stone shoulders framing Ione’s threshold. Keep the opening to the upper left clear for sunlight on the cup. The other sills and footings close the gap between the floors and the water when viewed from the sea.
- Use Material Studio to adjust stone colour, wetness, or indirect light. The islands and foam use the Aegean air material for a stable distant colour. The sky dome has its own graph.

The matching GLB edit sources are `tools/vista.py` and `tools/headlands.py`. The ridge control points, random seeds and dipping stone beds are editable there. In a closed project after regenerating `Imports/Vista.glb` and `Imports/Headlands.glb`, run `python tools/refresh.py PATH_TO_EDITOR . Vista Headlands --review` from the project root. Confirm that the changed parts keep their original names and material IDs. Repeat without `--review` to reimport, reopen the Stage and verify the two sight lines. Changing an artist’s placement in Stage does not require a mesh rebuild.
