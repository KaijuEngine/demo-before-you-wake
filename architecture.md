# Masonry and hydraulic fittings

Each named Stage object references a mesh key. Move the object in Stage to adjust one instance. Open its stone graph in Material Studio for the surface treatment. Changing a mesh source affects every instance of that key after reimport. Keep the pivot and mesh key stable when making a new carving. The architectural source sets are original to this project and use no third-party scans or photographs.

## Working dimensions

The modules use metres, with +Y up. Decorative fronts face +Z. Local X runs across a facade. The silhouettes, fluting, inlays, mineral lines, brick lacing and chips are geometry or vertex colours. The small placement increments below keep wet seams and contact shadows aligned.

| Source | Mesh keys | Placement |
|---|---|---|
| Stone | column, arch, beamstone | Place 5 m columns on 5 m centres. The spring of the arch rests at the top of the column. A span rises another 2.5 m. The 65 cm deep cornice has its pivot halfway up. |
| Stone | wall, repair | 5 m square, centred, roughly 80 cm thick. Use repair sparingly where the brickwork replaced lost stone. Keep the mineral line low. |
| Stone | paving, mosaic, coffer | 5 m square, top at zero. Put the coffer above a passage, stars facing down. Its lowest moulding projects 42 cm below the pivot. |
| Masonry | pier, outcrop, rupture | A pier rises 10 m from its base. The fracture starts with a pier 2.5 m to its left. Its lip ends 2.5 m to the right and 3 m above the pivot. The outcrop shares the pine's root pivot. |
| Masonry | seat | Radius 8 m, 15° sweep, thickness 88 cm. The pivot sits at the centre of the theatre. Repeat by rotating around Y. Scale both horizontal axes by the desired tier radius divided by 8. |
| Masonry | tread, parapet, rill | A 3 m stair tread has an 18 cm rise and 36 cm run. The nose faces +Z. Repeat balustrade modules every metre. The 5 m drain runs along X. Leave an opening in the pavement to see its curved interior. |
| Fixtures | pedestal | At normal scale, dials sit at X ±.942, Y 1, Z .43. The tilt of the relief tile is −25° about X. Centre it at Y 1.43 and Z .01. |
| Fixtures | shelter, threshold | Place on the floor under the swallow or tall joint and give both pieces the same yaw. The openings are centred 2.1 m and 1.5 m above the floor respectively. |
| Fixtures | trough, bellbath | The 38 cm wide pressure channel runs from Z 0 to Z 1. Align the next segment to its far end. The inset stripe sits at Y .08, the rim at .25. The circular bowl has radius 1.06, basin floor .27 and rim .64. |

When moving a station, select the associated dial, relief, joint, water or interaction objects with it. Check nearby path and barrier extents after moving a wall or floor. Inspect the underside of an arcade and both sides of walkable joints in Play.

## Recut a mesh

Edit the matching generator under tools. Random wear is local to each source, so a changed seed only affects that family. The commands below rebuild the marine masonry set from the game root using Python with NumPy. Substitute stone or fixtures and use the matching capitalized GLB name for the other sets. Save and close the project before the reimport.

```powershell
python -c "import sys; sys.path.insert(0,'tools'); import craft, masonry; craft.glb('Imports/Masonry.glb',masonry.build())"
python tools/refresh.py $editor . Masonry --review
```

Set `$editor` to the full path of the Kaiju executable. Inspect the returned part keys, existing instances and material IDs in `Evidence/reimports/Masonry.glb.json` when a change is detected. After reviewing the plan, apply it and verify the project.

```powershell
python tools/refresh.py $editor . Masonry
& $editor validate --project .
```

The common exporter preserves authored UVs on the painting. For mineral meshes, follow the bake guide in [Materials](materials.md) after recutting. Preserve vertex colours, the alpha channel and UV0 when editing in an external mesh package. For a large change to the local up axis, recalculate that data from the new normals.

## Ruins and repairs

Use the key in the table to locate the matching function in `tools/ruins.py`. The placement recipe at the bottom of that file records the original layout. Adjust individual pieces in Stage.

| Mesh key | Pivot and fit |
|---|---|
| springedge, marineband | Each fits a 5 m bay. Mount the wave kerb on the floor with its back just inside the facing stone. Align the braided band above it with its lower edge at 3.85 m in the bath. |
| stucco | A 4.76 m panel of broken plaster with red rules and a painted wave. Overlap the visible stone by just a few millimetres. The irregular lower edge can expose an older repair underneath. |
| roof, capping, remnant | The double slope of tiles sheds water beyond the eave. Its glazed scallops project in both directions. Place each length at 5 m intervals. The lower cap and the broken attic fit the same bay. Check both ends at corners. |
| vertebra, fallen, debris, sprung | A snapped column drum, displaced lintel, spalled chips and lifted tesserae. Their pivots sit at the floor, with a little buried relief. Keep tall fragments out of walkways and away from collar handles. |
| acroterion | Fit the fractured cap between the surviving pier and the pine root bed. Preserve the open span beside the water intake. |
| corniche | Back of the third theatre tier. Centre on the same axis as the seats and rotate in 15° steps. The outer radius is 10.70 m. Leave the stair openings clear. |
| mensa | Marble footing and carved edge around a work surface. The upper edge is 93.8 cm above the pivot. Recovery uses 93% height to clear the polished slab. |
| colonnette, lunette, verge | The 4.896 m shaft supports the ceiling at the threshold. Centre the shell pediment over the glass arch, with its pivot at the arch head. The side cornices rest at 5 m. Move trailing plants with their supports. |

The carved spring bowl is `basin` in **Shore.glb**. Its source lives in `stone.basin()`. The nominal rim is 50 cm high, inner radius 1.40 m, with water at 36 cm. The installed bowl scales all three dimensions by 0.68. Its water and impact effects are separate objects.

## The First Crossing

Turn toward the back of the cold bath and select **The first crossing** in the painted wall group. The plaster spans three bays of the old repair and sits proud of the stone. One continuous skin keeps both flights and the central flower in register. Missing areas expose the underlying walls through physical openings. Check the contour at grazing angles before moving it.

* **Material Studio** opens **Intonaco**. Mineral tint multiplies the pigment. Lime roughness and Burnished ochre change the surface response. Diffuse return sets the small contribution used in shade. Preview Dampness at zero and one to compare dry plaster and condensation.
* **Source maps** point to **Parietal.png**, the 4096 × 1024 painting, and **Intaglio.png**, the 2048 × 512 tangent normal. Replace both slots together for a new design. Preserve the aspect ratio and painted UV0. The old groundwork shows through at the bevels.
* **Drawing** lives in `tools/fresco.py`. Edit `flight`, `bloom`, `breakers` and `sun` for the motifs. The 4000 × 1000 drawing grid starts at upper left. Each `frame` sets the origin, size, angle and optional reflection for a motif. `workshop` applies brush distortion, pigment wear, salt and relief. `plaster` controls the physical outline and openings.

To rebuild the painting on a closed copy, install Python with NumPy, OpenCV and Pillow. Keep a copy of any hand-painted changes first. The recipe refreshes the two original texture files and retains their project IDs. Use `--full` for 24-bit colour when preparing an external paint-over.

```powershell
python tools/fresco.py $editor
& $editor validate --project .
```

A new outline also needs a recut of **Fresco.glb**. Follow the reimport procedure above with the module `fresco` and the group `Fresco`. Keep the submesh name `diptych` and preserve UV0. Reopen Main and inspect the material override, paint alignment and edge contact before accepting the change.

