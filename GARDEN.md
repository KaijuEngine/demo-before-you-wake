# Thaw · Working with the new art

Begin in **Main → Krene**. Select the mesh in Stage, adjust the placement and use the Shader properties for a local change. The shared Material Studio graph affects all its placements. The names below work in Stage search. The [art book](Evidence/Thaw/index.html) puts the two passes at the same camera positions. Its final pages contain puzzle solutions.

## Walking from the bath

| Landmark | Where to make a change |
| --- | --- |
| Shallows | Select **Cold spring**, **Decorative pool**, **Flying water** or **Ten minutes** independently. Follow [Water](water.md) for fluid direction, impact assets, reflection and caustics. Set DistantScale and InletPose for the approach to the ring. FloatPose and SettleTime control the landing. |
| Bath wall | The mural and its broken plaster boundary are built by **tools/fresco.py**. Adjust the artwork and wall separately. Keep the paint slightly in front of the repaired face. Check it from the opposite side of the fountain as well as in the water. |
| Archway | **Sluice grille** has a Speed in metres per second. Its plunger and clutch children rise with it. The stationary return pipes, runners and collision remain attached to the stone threshold. Keep 2.4 m clear between the guides. The source is **tools/capstan.py**. |
| Salt ledge | **Salt caper** has its pivot in the coping seam. Local +Z points out of the wall. **Caper blossom** is rooted at ground level. **Yellow flag** uses the folded leaves and curled petals from **tools/capparis.py** on the stems in **tools/wilding.py**. |
| High court | Keep the player’s line of sight between the shafts, catch, turning span and pine. The low doorways are separate from the stair tread and stringer modules. Use [Architecture](architecture.md) and [Coast](headlands.md) for the masonry, breach and sea cliffs. |
| Pump gallery | The shutter bearings come from **tools/meridian.py**. Keep their shoes outside the light cone. **Hammered bell** is the inspection table shade. **Pool of gold** is its light source. **Inspection lamp** is the puzzle spotlight. Check the swallow and its negative space from the paired handles. |
| Theatre | The bell plaque belongs to **Double chime**. The six **Air - seeds** emitters run in two groups of three. Each pair follows the local tangent of the curved seats. Delays increase by 0.45 s per row and 0.12 s between the two sectors. Preserve the density binding when shaping the plume in VFX. |
| Across the fault | **Drawn milk glass** uses Hyalos. The morning input is linked to the Illumination field on **byw.transom**. Its Watch link points to Nikos. Change RiseTime to retime the lamp behind the glass. The metal bezel, luminous disk, stand, shelf, cup, glass and pipe remain individually movable. |

**Ten minutes** starts over 30 metres away. A 2.55× silhouette and 32° tilt protect a few red pixels against the sky. At the instant it passes through the ring the mesh returns to its authored size. DistantScale = 1 keeps true scale throughout. The swept point, exit velocity and pickup radius are independent of this adjustment. [Eight Play frames](Evidence/Thaw/Petal/frames) follow the same flower from the inlet to the inventory.

### Wind, ground cover and performance

Open **Content/Particles/Meltemi.kanim** in Animation. Two relative rotation tracks let the wind move the tips without replacing the authored orientation. The cycle lasts 12 seconds. The **Sea breeze** and **Lee of the column** markers locate the two gusts. Each plant has a starting offset and playback speed. Preview the clip at the root, especially after changing the mesh pivot.

**byw.garden** exposes Range and WindRange. Range is in metres for Web Low. Balanced and High extend it by 1.44 and 2.15 respectively. A zero value keeps the mesh present. WindRange lets a distant clip rest. Reduced motion pauses the sway. The survey includes the exits of nearby working joints. These controls apply to small details. Leave the landmark trees, the puzzle pieces and all collision independent of the detail budget.

The main WebGPU view retains Kaiju's virtualized geometry. A walkable joint uses full source geometry in its smaller view so that motion past the arch changes fewer draw bindings. The conservative visibility region does not change the projection. The near spray stays with the main view. The stream meshes cross the opening in both. See [Joint views](portal.md).

### Tiles and type

Use [Motion map editing](maps.md) to tune the four 512 × 256 fired surfaces. The back of each address tile has individually drawn lettering from **tools/ostraca.py**. When changing a request, change the text on its device and update the matching inscription source and mesh so the caption and fired text agree. Inspect both sides with the in-game interaction. **Watch**, **Interval** and **Letters** in UI Studio use the illustrated SVG files under **Content/UI**. See [UI](UI.md) for the relationship between the authored elements, bindings and keyboard or pointer controls.

## Light and surface colour

The sun comes from azimuth 43° at elevation 23°. Its direction is also in **tools/lumen.py**. The [finish guide](gilding.md) covers the pore, patina, normal and sky fields. [Material families](materials.md) documents the instance controls.

* The first offline pass traces 320 directions at each of 764,908 local surface samples with a reach of 0.85 m. The vertex pigment retains the small contact variations.
* The scene pass traces 1,280 cosine-weighted directions at 238,208 samples against a BVH of 1,772,633 triangles. A visible surface hit contributes reflected sunlight only if it faces the sun and the secondary visibility ray is clear. The direct beam at the receiving point stays out of this calculation. The 54 m gather and 82 m sunlight tests are in **tools/lumen.go**.
* Individual paving triangles select a return value through UV0 on **Return.png**. The tool preserves the borders while subdividing the upper surfaces. Other stationary pieces use per-placement bounce and tint. The placement data is in **tools/sunspots.json**, the custom floor meshes in **Imports/Lumen.glb**. The atlas compresses the warm diffuse contribution into 16 values. It does not preserve full spectral irradiance.
* Kaiju Lighting supplies a second, separate visibility field for the sky. **tools/zenith.lua** saves matching Stage and Stage/Windows overrides. Each covers two 48³ grids centred at (−6, 3, −11) with near width 58 m. This prevents each swaying stem from triggering CPU reconstruction of the surrounding sky field. Moving objects affect direct shadows, screen-space effects and supported ray effects. The fixed sky field holds the geometry at bake time.
* The Windows override retains hardware GI, reflections, AO and contact shadows on High. Choose Balanced for the live raster comparison. When editing exposure or GI, select the combined Stage and Windows scope. Edit the Stage override for the browser. Keep both in step when changing the sun.

## Reproducing the bake

Keep a copy of the current project. Use a closed design branch with the same managed SDK, Python, NumPy and Pillow. Run the commands from the project root in PowerShell. The model recipes rebuild the art-directed layout. **The Stage compiler replaces Krene.** Transfer artist changes to the relevant placement source before regenerating it. For an ordinary lighting-only adjustment, skip the geometry and Stage commands. Keep the existing editable Stage and use the last sky command after moving a large occluder.

    $k = 'C:\Users\brent\Documents\git\kaijuoss\kaiju-morning.exe'
    $game = (Get-Location).Path
    & $k validate --project $game
    python tools/lumen.py --rebuild --detail-rays 320 --world-rays 1280
    python tools/nursery.py $k
    python tools/sanctuary.py
    & $k run tools/main.lua --project $game --stage Main --allow-save --params '{"save":true}'
    python tools/sea_breeze.py $k $game
    & $k run tools/zenith.lua --project $game --allow-save
    & $k validate --project $game

Inspect each command's result before proceeding. Use 64 and 160 samples for a look-development pass. The model sources go into **build/Atelier** first. Finished files in **Imports** pass through Kaiju reimport. The importer checks the surviving mesh keys, assignments and graph IDs and refreshes the project mesh index. The stored GLBs, graph data, textures, clips and Motion assets ship with this project. Rebuilding the game does not require running the art scripts.

For a single addition, keep the existing family and submesh names, review the reimport and assign an appropriate editable Studio graph. After moving architecture, recheck the aperture and table shadows. For a static comparison camera use **python tools/study.py $k Review arch turn lamp paired roses**. The script creates temporary camera poses and saves its production captures under **Evidence/Review**. A saved Stage shows the resting instruments. Play is necessary to judge the live joint projection, rising gate, moving water, paper-thin shutter edges, changing glass and map state.
