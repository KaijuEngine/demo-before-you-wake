# Flora and sea stacks

All geometry and colours in these two packs were authored for Before You Wake. They contain no external meshes or textures. Each placement has a single pivot in metres. Select the object in Stage to move the entire plant. Use the Myrtle Material Studio graph for the foliage and the Travertine graph for the sea stacks. Change a material instance on the selected object to preserve the rest of the planting.

| Mesh | Source | Placement |
| --- | --- | --- |
| pine | Botany.glb | Mature umbrella pine, about 15 m wide. Bury the foot of the trunk slightly in a broad lintel. |
| poppy | Botany.glb | The stem base sits at the pivot. The bloom opens toward +Y and +Z. Preserve the existing entity and gameplay links when editing the flower. |
| cliff | Botany.glb | Partly submerge the blue-green base. Rotate and stagger the stacks to break repeated strata. |
| cypress | Grove.glb | 7.3 m upright. The dark side makes a good backdrop for spray and white seed down. |
| olive | Grove.glb | About 5 m across. The broad crown needs open sky. |
| fig | Grove.glb | Place on the floor against the wall. Roots spread about 2 m out along +Z. |
| caper | Grove.glb | Attach to an upper lip. Shoots hang 1.2 m below the pivot on the +Z face. |
| grass | Grove.glb | 0.5 m seed heads. Place small clumps at paving joints or the edge of a shallow pool. |

If you move a tree carrying a path barrier, its collision centre follows. Set Width and Depth in metres to fit the new trunk if you scale it.

## Change a silhouette

Use a copy of the project. Close the editor and run validation first. Geometry sources are in `tools/botany.py` and `tools/grove.py`. Change a seed, branch path, taper, leaf cluster count or palette in the appropriate function. A shared mesh edit changes every instance of that key. Keep the key to preserve placements. Colours are authored in sRGB and exported in linear RGB by `tools/craft.py`. Its light bake uses the new normals on every rebuild.

With Python and NumPy installed, run this example from the project root. Set `$editor` to the absolute path of the matching Kaiju executable. For the second pack substitute `grove` and `Grove.glb` in the commands.

```powershell
& $editor validate --project .
python -c "import sys; sys.path.insert(0,'tools'); import botany,craft; craft.glb('Imports/Botany.glb',botany.build())"
python tools/refresh.py $editor . Botany.glb --review
```

Review the proposed changes under `Evidence/reimports`. Expect the same submesh keys and material IDs. When satisfied, apply the revision, reopen Stage, and check the scale, silhouette and base contact from both approaches.

```powershell
python tools/refresh.py $editor . Botany.glb
& $editor validate --project .
```

The isolated mesh edit test in `Evidence/botany-roundtrip.txt` changed the pine seed from 1703 to 1207 and back. Each reimport was followed by a new Kaiju session. The saved Stage measured tree heights including the roots of 11.230 m, 10.939 m and 11.230 m. The poppy bounds and the identity of all three mesh placements remained unchanged.
