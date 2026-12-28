# Editing joints in Stage

Select **Arcade** and **Balcony** in the Bath. Their child or companion mesh named with a “joint” suffix is decorative. Select the flat opening carrying **Portal (Go)**. Use the gizmo to move that opening, the trim and the nearby walkable landing together. Keep the two walking surfaces flush with the bottoms of their openings. Avoid negative scales. Local +Z points towards the arriving player, +Y points up, and the pivot sits at the centre of the aperture.

- Set **Exit** on both openings to the opposite Stage entity. Each needs a Portal component. A blank link closes the opening. The watch controller reassigns the plumbing and recovery links at runtime in response to the collars. Use an independent pair to preview a different static connection.
- Enable **Walkable** on both sides for people. Keep both openings upright. The engine checks clearance at the jambs and sweeps the eye to prevent clipping the near plane. A small exit offset keeps a single step from crossing twice. A loose body uses its centre and keeps its rotated velocity.
- Set **Width** and **Height** to the full opening in metres after scaling. These drive both the physical bounds and projection. Match the dimensions across a pair for an undistorted view. Set **Clearance** to the desired walking margin on each edge.
- The opening uses an XY plane with top-left UV origin and the Beyond Material Studio graph. **Slot** is its zero-based texture slot, currently 0. Keep the sampler editable. The game binds a render texture to a private instance of this material in Play. The saved surface remains visible in Stage and while disconnected.
- **Pixels** limits the longer axis of each offscreen view to 64–1024 px. Use 768 for a walking joint and 128 for a water or light spout. Keep **Mill** live to at least 10 metres so it is visible from the collar. **Range** cuts off distant views in metres. **DistantHz** sets a refresh limit when a joint covers less than a tenth of the window. The limit applies to small spouts and stationary views of distant doors. Walkable doors update every frame as the eye moves relative to the opening. Set zero for a redraw every frame. The low browser preset caps newly opened walkable targets at 384 pixels on their long side. Web spouts and low-preset walkable targets omit a second sun shadow pass. The primary camera retains directional shadows and the inspection spotlight. Use the arcade checkpoint to inspect the change. Re-enter Play after changing the target dimensions.

A single asymmetric perspective camera projects through each visible, connected face. The exit plane clips geometry on the near side of the destination. The secondary view draws world geometry, excludes the live opening layer and UI, and uses one sunlight cascade. Looking through successive live views is intentionally unsupported. Back faces, out-of-range apertures and those outside the camera frustum do not request redraws. There is no separate wall-occlusion test.

Runtime and tests live in `src/gameplay/portal*.go`. Run `go test -count=1 -v portal.go portal_view.go portal_test.go` from that directory to check the transform, projection and refresh policy.

## Image and timing checks

At close range the secondary camera uses the portion of the opening visible to the player, plus a 14 mm filter margin. A temporary draw in local mesh coordinates covers that rectangle. This keeps the texture sharp through the last step while leaving the Stage mesh and its transform intact. Beyond decodes the texture to linear colour. Only the primary camera applies the film curve. Expect some shadow contrast change at the threshold because the secondary view uses one cascade and omits dynamic GI and ray histories.

These tests used the separate 890-entity Glassways copy. The original had a 320 px door. The revised Bath retained the sun and inspection lamp shadows, with unshadowed point fills. Two local point lights in the distant hall had caused repeated atlas draws through the open doorway. The timing improvements include both the lighting change and the portal revision. Results describe this test scene and may differ in the full release.

| Edge 159.0.4402.78 on RTX 4080 SUPER | Facing arch | Sideways steps | Within 0.7 m |
|---|---:|---:|---:|
| Original 1080p High | 29.7 / 69.3 | 12.6 / 156.0 | 18.7 / 104.6 |
| Revised 1080p High | 47.1 / 34.8 | 33.6 / 52.1 | 46.0 / 35.0 |
| Revised 720p Low | 56.7 / 17.6 | 33.3 / 35.3 | 52.6 / 34.7 |

Each cell gives browser FPS followed by p95 frame time in milliseconds. Separate cold starts used keyboard and mouse input. Both revised runs collected the poppy, tested a wrong pairing, raised the grille and crossed into the Weigh House. Native Play repeated the crossing at a fixed 20 Hz simulation rate, sampling every 16 cm.

The records below are relative to the project root.

- `Evidence/Glass/metrics.json` contains presentation measurements, adapter details and hashes. `Evidence/Glass/check-portal.json` records disk validation with 24 of 24 editable materials. `Evidence/Glass/portal-tests.log` records all seven passing tests.
- `Evidence/Glass/pixels1024-save.json` and `Evidence/Glass/pixels1024-reload.json` record the Stage field change. A web export exercised the higher setting. `Evidence/Glass/pixels768-save.json` and `Evidence/Glass/pixels768-reload.json` record restoration before the final native and browser runs.
- `Evidence/Glass/web-detail-before-after.png` compares the old and revised doorway. `Evidence/Glass/web-strip.png` and `Evidence/Glass/corrected-strip.png` follow the web and native crossings. Inspect `Evidence/Glass/web-29cm.png` and `Evidence/Glass/native-23cm.png` for edge coverage just before entry.
