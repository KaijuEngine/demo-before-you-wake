# Ione’s reliefs, water and air

## Ceramic diagrams

Each room has its own pressure map. Move the fired-clay parent in Stage to reposition the complete instrument. Its child mesh carries **Motion** and **byw.tile**. The child’s raised face points along local +Z. Keep Motion output set to **texture**, slot **0**, 512 × 256, with Autoplay off. The [pressure map guide](maps.md) lists the matching Motion FX assets, meshes, channels, editable pigments and test readings. It also explains how to refresh the four stills used in Stage.

## Water glass

The tumbler’s pivot is on the counter. Its child rings sit at local zero. On each archive knock **byw.ripples** expands the rings across the meniscus. Play the archive when adjusting **Duration** and **StartRadius**. The rings reset between taps. The tumbler, rings and address tablets are modeled in **tools/glaze.py** and kept as separate meshes in **Glaze.glb**. See [water, air and reflected light](water.md) for the Windward material, water bodies, stream controls and ceiling flecks.

## Particle systems

Open the six VFX assets in **Content/Particles**. The **Density** input controls births. Each Stage instance carries **byw.mist**. Set **Cue** to select a trigger, **Delay** for the offset in seconds and **LowDensity** for the lower quality preset. Preserve the emission axes when moving the effect. One cue may drive several independent emitters.

| Asset | Cue | Placement and timing |
|---|---|---|
| PineLight | pollen | Drifts along local +X at the windward openings. |
| SilverFall | intake | Place at the center of the intake. Silver threads descend from 2.18 m above the joint. |
| SwallowJet | spout or wheel | Aim local +Z along the exit stream. Gravity acts along local −Y. |
| CisternSpray | basin or spray | Place at the water impact for the pool or the mill. Inspect Splash, Veil, White churn and Prisms separately. |
| Keystone | dust | Two short layers loosen along the pivoting seam before the bridge opens. |
| MorningDown | seeds | Align the emission path across each seat row along local X. The six emitters span two sections of each row. Delays step by 0.45 seconds per row and 0.12 seconds between sectors. The --down option on tools/fx.py rebuilds just the seed effect. |

For reduced density, leave the **Density** binding on each rate. This preserves acceleration, duration and row timing. Dust and seed down have finite birth windows. Returning a mechanism to its initial state rearms its burst. The instrument and air controllers live in **src/gameplay/fx.go**.

## The breeze timeline

Open **Content/Particles/SeaBreeze.kanim** in Animation. Select **Air - pollen** as preview owner. The local particles follow the emitter’s relative X and Y translation and Z rotation. The updraft peaks at 0.22 m at frame 90 of the 30 fps grid, then drifts to −0.12 m at frame 240. Adjust loop speed or start offset on the Stage Animation Player.

## Rebuild and verify

Use an isolated copy with all editor changes saved and the project closed. Set `$k` to the matching editor and `$p` to the project root in PowerShell.

```powershell
python "$p\tools\fx.py" $k $p --verify
python "$p\tools\relief_maps.py" $k $p --verify
python "$p\tools\sea_breeze.py" $k $p --verify
& $k validate --project $p
```

- **fx.py** reopens the six effects, records their 1.5 s profiles and samples the theatre map. Verification changes the Pine pollen rate, saves, reopens, restores the original rate, and verifies it after another reopen. The report is **Evidence/FX.json**. The optional **--rebuild** replaces VFX edits from the recipes, including the hydraulic layers in **tools/tide_spray.lua**. Existing Motion assets stay untouched.
- **relief_maps.py** checks all four drawings in Motion FX. Inspect the captures and **Evidence/Maps/verify.json**. Only use its separate **--rebuild** switch to intentionally replace the Motion recipes. See [editing the maps](maps.md) for Stage binding and reimport.
- **sea_breeze.py** checks the saved Animation Player. When regenerating a new Stage, run the script after saving the emitter. Pass **--owner** if it has a different name. Verification changes and restores the updraft.

Compare authored stills against Play. Watch the alternate jets switch, lower the weight into each shaft, check the projected swallow and observe both bell arrivals. The authoring profiles measure individual effects. Use the actual game for frame timings.


