# Working in the sanctuary

Open **Main** and expand **Krene** in Stage. The saved scene is the working master. The camera marker **Nikos** looks down −Z into the first court. Distances use metres and Y is up. Keep **Is Main Camera** off on that marker. Its player component controls the primary camera in Play.

| Landmark | Approximate X, floor Y, Z | What to select |
| --- | --- | --- |
| Spring court | 0, 0, 5 | Spring collar, Wheel collar, Sluice grille, Arcade |
| Weigh House | −12, 5, −6 | Incline selector, shafts, Pitch, Pivoting main |
| Night Court | 10, 0, −30 | Night circuit, Inspection lamp, Quill 0 and Quill 1 |
| Pressure theatre | 12, 0, −15 | Eastern branch, Far outlet, Jump, Return |
| Olive and threshold | −5, 0, −1 and −32, 0, −4 | Released joint, Home, Recovery, Heating return |

Move a whole supported group in Stage or select its individual placements. A modeled assembly such as a column includes its flutes and carved details in one source part. When moving a wall, landing or stairway check the **Footing** components in its group. A footing defines an axis-aligned area with Width and Depth. Barrier blocks passage. Invisible helpers such as **Bridge deck** must move with their corresponding surfaces. Check the return walk too.

Read [Thaw](GARDEN.md) for the latest planting, animated wind, rebuilt sky volumes, mesh reimport and offline bounce workflow. See [the comparison book](Evidence/Thaw/index.html) for the current graphics.

## Directing the watch

The Stage reference **Watch** requires **byw.watch** on Nikos and **Acoustics** resolves the sound controller. Keep both references valid. GameHost launches the Stage and initializes services. The watch coordinates each device's authored starting pose, state and links. Keep unique Role strings on unique functional endpoints. Some roles, such as letter, describe a set of objects. The script references are in **src/gameplay/watch.go**, **journey.go**, **hydraulics.go** and **alignment.go**.

* **Device** exposes Role, Setting, Channel, Target, Mate, Reach, Speed, Energy, Radius, Mass, End and Text. Their meaning depends on Role. For collars, 0 means Swallow, 1 Ram and 2 Bee. Setting is the starting detent. Channel sets the requested symbol on a keyed socket. To change a note use Text. To slow the grille halve Speed from 1.3 to 0.65, run the Bath test and compare the pressure checkpoint.
* To reroute the incline, pick the shaft body and change Target to its new entry aperture. Set the weight’s Target to the new exit. Use entities with both Device and Portal. Turn local +Z on the outlet along the intended trajectory. The catch uses its authored centre, Radius and Energy. Check both shaft depths after changing the weight's Mass or the watch’s Gravity.
* To move the inspection path, change Target and Mate on **Night circuit**, relocate the actual lamp, receiver wall and shutter assembly together, and check the alignment with the valve. Each crank targets its own shutter. Speed on the shutter gives degrees per detent. ShadowTolerance belongs to Watch. The local shadow communicates the answer. The test uses geometry independently of screen pixels.
* To reroute the pressure shortcut, set **Eastern branch** Target and Mate to the two new apertures and reposition the accompanying channel meshes and crest markers. On Watch, Short, Long and Bypass are travel times in seconds. The stock values are 2.8, 5.2 and 2.88. Tolerance is 0.26. Keep the difference between Short and Bypass inside Tolerance and the long trip outside. Try a Bypass of 3.4 to check the failure state, then restore 2.88. AnswerDelay is the wait after the second tap.
* The released collar’s Target and Mate select the doorway. Keep portal links reciprocal for fixed pairs. The runtime controller reconnects the variable pairs. A fresh watch avoids carrying saved repairs into a test.

## Art and sound workspaces

| Work | Source and procedure |
| --- | --- |
| Stone, shoreline and landings | [Architecture](architecture.md) and the matching **Imports/*.glb** source models |
| Tree, grasses and flower | [Botany](botany.md) |
| PBR graphs, lighting and diffuse return | [Materials and bake](materials.md) |
| Offscreen view and crossing | [Portal components](portal.md) |
| Glazed maps, VFX and timeline | [Motion, VFX and Animation](fx.md) |
| Cue pickers, sound masters and edits | [Sound](audio.md) |
| Screens, input actions and player settings | [UI Studio](UI.md) |

The numbered model recipes and their placement code reside under **tools**. To replace a mesh, export a revised GLB to **Imports** under its current name. Keep the original submesh names, UVs, normals and vertex colours. Review the change through Content's reimport plan or **tools/refresh.py**. Check all instance overrides and validate afterwards. **tools/imports.py** is for new models only. It can rewrite its source GLB. **tools/sanctuary.py** and **tools/main.lua** are construction records. Running the generated authoring script replaces the entire Krene subtree. Use them only in a disposable project copy. Routine edits in Stage remain authoritative.

The joint texture and the ceramic map both use slot 0 on their own mesh instances. In Stage you will see static inserts, both potential streams and untriggered machinery. Compare with Play before changing visibility. Use [the capture index](THAW.md) for reference. Recheck **File → Validate authoring** and the disk validator after saving. Changes to components, settings or input actions require a new build.

