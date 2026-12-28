# Water, air and reflected light

Start with **Flying water** in Main. The matching **Broken spring** hangs between the upper lip and Rain. **Mill race** and **Basin rings** are the alternate delivery stream and impact crown. Their `byw.device` roles control visibility, so keep those roles attached if you replace meshes. The four visible pieces are independent Stage meshes. **Aegean**, **Cold spring**, **Reservoir in the bronze rim** and **Caustic tracery** are also individually movable. Move each reflected-light piece with its matching coffer if you move the ceiling.

## Material Studio

| Graph | Applied to | What to adjust |
|---|---|---|
| Spring | Lip, jets, impact crown | Drift controls water speed, Coverage controls the body, White water masks the fine air strands and Chop moves the edges. Test the pressure response at 0, 0.5 and 1. |
| Windward | Plunge pool, basin, tumblers | Coverage and Roughness control visibility through the shallow water. Drift and White water follow the wind response. The glass stays still under its independent archive ripples. |
| Salt | Aegean | Scattered light fills submerged color and Sun glitter sets sparkle intensity. The wind response drives Drift and White water. Preserve the opaque surface so haze follows wave depth across the whole view. |
| Flecks | Underside of each bath coffer | Reflected light and Drift adjust the moving caustic projection. Test the spray response. For a useful Studio preview orbit beneath the mesh. |

All four graphs use ordinary Studio operations. Each samples one periodic field twice with opposite speeds or different scales. The response tracks are artist controls. Puzzle activity switches the attached surfaces and air effects. No renderer or ray setting drives a puzzle state. Sun glitter follows the authored afternoon bearing. If the sun moves significantly, update the two horizontal direction coefficients on the Sun Vector branch in Salt and Windward.

## VFX and flow

**Air - intake** carries SilverFall, with white threads drawn into the joint and a faster stream from the lip. **Air - spout** and **Air - wheel** carry SwallowJet along local +Z. Launching in this direction with downward acceleration produces a curved exit. **Air - basin** and **Air - spray** carry CisternSpray at the impact points. Its Splash, Veil, White churn and Prisms layers give the droplets, foam and mist separate lifetimes. All emitters bind their rate to Density through the VFX asset. The Stage component `byw.mist` exposes Cue, Delay and LowDensity. Keep the low-density multiplier above zero to preserve direction.

An outlet is a set of related Stage objects. Move the joint, seal, active aperture, stream and emission origin together. Rotate the horizontal stream along its local +Z and align the outlet emitter with it. Place its impact source separately. At the mill the delivered flow should strike the upper left bucket while the wheel turns counterclockwise. The bath crown should remain a little above the waterline. Test each pairing through Play, since the editor preview can show both streams and closed seals simultaneously.

## Rebuild sources

Geometry, vertex color, powder, foam and maps are original procedural assets. The seven meshes of `Imports/Tides.glb` come from `tools/tides.py`. Their UVs must bypass the stone atlas. In Spring, V measures time of flight. U from 0 to 1 wraps the body, 2 to 3 controls tapered breaking strands and 4 to 5 drives the crown. Windward reserves U below 1.2 for the drinking glasses. Salt uses metre-scaled UVs and vertex color for the shoals and deep channels. The near sea has denser tessellation than the horizon.

The two lossless 512 × 512 maps are generated in `tools/tide_studio.py`. Brine stores horizontal gradients in RG, wave height in B and focused light in A. The caustics come from periodic ray splats through a rippled interface. Runlets stores gradients, optical thickness and foam from directionally stretched turbulence. Retain alpha and linear sampling in both textures. The preserved source PNGs are under Imports.

Run these examples in PowerShell from the engine checkout with the project closed. Set `$p` to the project root and `$k` to the matching editor executable. Work on a copy when rebuilding. Use the regular editor to save artist changes. The recipes deliberately regenerate authored data and can replace hand edits.

```powershell
Push-Location "$p\tools"
python -c "import craft,tides; craft.glb('../Imports/Tides.glb',tides.build())"
Pop-Location
python "$p\tools\refresh.py" $k $p Tides --review
python "$p\tools\refresh.py" $k $p Tides
python "$p\tools\tide_studio.py" $k $p --update --spray
& $k validate --project $p
```

The Studio recipe preserves material IDs and creates missing maps. It retains existing imported maps. To change a field, regenerate its source PNG from `fields()`, then review and reimport that texture in Content. The `--spray` switch replaces only the three hydraulic VFX drafts using `tools/tide_spray.lua`. If regenerating all VFX from the general-purpose `fx.py` recipe, apply this hydraulic pass last. The optional `--proof` switch tests and restores Studio controls. With `--spray` it also round-trips the splash rate. Inspect the resulting `Evidence/Tides.json` and `Evidence/TideSpray.json`.

