# Ione’s four pressure maps

Each master is a one-second Motion FX composition. Open a file in **Content/Maps** and scrub the timeline. The wave border draws in toward the inlet and the wet lines follow the raised slip. Set the **Inputs** below and seek to 1 second to inspect an instrument reading. The coordinates are logical pixels. Keep the 512 × 256 canvas and its UVs together.

| Stage face and channel | Motion drawing | Relief mesh | Readout |
|---|---|---|---|
| Pipe rubbing · 0 | FirstSpring | Maps.glb · tileface0 | Swallow feeds the pool. A pair of matching free sockets diverts water to the mill. |
| Two cisterns · 1 | Downstroke | Maps.glb · tileface1 | Drop depth and the position of the weight between the spout and the catch. |
| Wing map · 2 | Penumbra | Maps.glb · tileface2 | The two brass shutters, their projected wings and the valve. |
| Circulation · 3 | CommonMain | Glaze.glb · tileface | The two pulse arrivals, bypass and permanent latch. |

Move the parent clay bed to move a complete tablet. Its child carries the relief and the **Motion** and **byw.tile** components. To reassign a tablet, change its mesh, Motion asset ID, Stage texture and channel together. Each face is 1.60 × 0.80 m, points along local +Z and has 7,744 triangles. Keep **Output = texture**, **Slot = 0**, **Width = 512**, **Height = 256** and **Autoplay = off**. The Glaze graph exposes the map through its first sampler, baseMap. Its default dry tile is ColdSlip. Each placed map has its own saved still as a Stage texture override. In Play, the live Motion output takes over that slot.

## Edit the readout

Change Cobalt, FiredGold, Patina, Ivory, SocketInk, Ocher, Sun or Water in Motion FX to recolor the slip. Water also drives the drawing of the fine border. The beam uses warm yellow for that pigment. The physical sheen and the diffuse and emission response live in **Content/Glaze.material** in Material Studio.

- **FirstSpring** displays exactly one Source and one Outlet animal. Set SourceRam and OutletRam to 1 and the four other animal switches to 0 for a matched pair. Set Near, East and Busy to 0, Joint and Latch to 1, and Turn to 135. To inspect a mismatch, set OutletBee to 1, OutletRam and Latch to 0, Busy to 1 and Joint to 0.28. The stripe ends before the sealed collar.
- **Downstroke** uses Shortcut for the deep socket, Shallow for the other and Busy for the inspection lamp occupying the third channel. Exactly one is active. Drop and Lower show the two descents. Joint and Far trace the high and low arcs. To inspect a near miss, set Shallow, Lower, East and Far to 1, then set Drop, Shortcut, Joint, Busy and Latch to 0. In Play the normalized distance comes from the weight's position and linked equipment.
- **Penumbra** uses LeftRotation and RightRotation in clockwise degrees. With the lamp connected, Shortcut is 1. Near and Joint run to 0.48 with a turned shutter and to 1 when upright. East and West ink the corresponding halves. Aligned reveals the valve when the actual geometrical test passes, and Latch marks the open valve.
- **CommonMain** shows the near and long branches with Near and Far. Shortcut reveals the bypass and Joint gives its progress. East and West are the original Motion input names. East lights the upper mark for the first arrival at the west bell and West lights the lower mark for the second arrival at the east bell. Latch fires the three vents. Try Near and East at 1, Far at 0.56 and everything else at 0. Then set Far to 0 and the other six numeric controls to 1 for the held result.

Set **Approach**, **SweepSeconds** and **DisplayHz** on **byw.tile** to adjust the tracing distance, duration and update limit. Set Approach to zero to disable a new sweep on approach. Channel 3 always uses live progress. **Strike** sets the visible arrival threshold. The Watch controller owns the actual acceptable timing gap.

## Rebuild on an isolated copy

Artist edits in Motion FX persist without running these recipes. To refresh the four static previews after an edit, close the project and use the following commands from the game directory. Use a matching Kaiju editor. The bind pass keeps the existing body, transform, parent, tuning and Motion overrides.

```powershell
python tools/relief_maps.py $editor . --bind
& $editor validate --project .
```

The installer reads the saved drawings, captures a default state, imports a fresh preview only when pixels change, and writes **tools/relief_maps.json**. A fresh Stage compiled by **tools/sanctuary.py** reads the same IDs. New previews use a content hash so an earlier saved image is preserved. Use **--verify** on an isolated copy to capture start, trace, attempt and held poses. This edits the Glaze rectangle in Motion FX, saves, reopens, restores, saves and reopens again. The report and captures go in **Evidence/Maps**.

For an intentional redesign, change the centerlines in **tools/maps.py** and adjust the palm rings in that file. The fourth relief is in **tools/glaze.py**. The editable Motion pen strokes are assembled by **tools/relief_maps.lua**. Regenerate and reimport the matching GLB through the project’s mesh pipeline, keeping the submesh keys and full-rectangle UV0. Only use **--rebuild** on a design branch to replace the four Motion drawings from those recipes. This operation replaces hand edits. Keep the stable parameter names. The tests in **src/gameplay/relief_test.go** compile all four actual Motion assets with live readings.

