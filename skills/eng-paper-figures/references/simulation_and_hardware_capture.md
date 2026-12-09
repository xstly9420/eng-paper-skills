# Simulation & Hardware Capture Protocol

Reproducible, journal-clean visual capture rules drawn from headless Abaqus 2026 CEL (`snow_cel_v1`), offscreen MuJoCo (`snow_v2`), and top robotics/cold-regions publication practices (*Science Robotics*, *IEEE T-RO*, *Cold Regions Sci. Technol.*).

---

## 1. Abaqus / Explicit / CEL Simulation Captures

1. **Always Script Headlessly (No Manual GUI Viewport Drift)**:
   - Drive viewport framing, display groups, contour limits, and `printToFile` (`PNG` `>= 1600×1050`) via reproducible Python scripts reading directly from finalized `.odb` files (`session.viewports[...]`), never touching solver geometry or `.odb` state.
2. **Strip UI Clutter & Enforce White/Light Paper Background**:
   - Turn off viewport triad overlays if redundant, title banners, date stamps, and state blocks unless a scale bar/legend is required; set `viewportBackgroundStyle = SOLID` white (`#FFFFFF`) for clean print integration.
3. **Eulerian Void/Air Filtering (`EVF`)**:
   - In Coupled Eulerian–Lagrangian (CEL) models, air/void Eulerian cells obscure the snow/soil surface. Build an explicit display group with `LeafFromElementVarRange` (`EVF_SNOW >= 0.50` or matching material volume fraction threshold) so only occupied terrain + rigid indenter/robot render cleanly.
4. **Pair Orthogonal Cross-Section (`Y=0`) and 3D Oblique Views**:
   - *Setup frame*: 3/4 isometric view with exterior mesh edges visible on refined core (`dx = 4 mm`) to prove mesh transition quality.
   - *Subsurface mechanics frame*: Active `Y=0` plane `View Cut` slicing directly through indenter centerline, hiding air, revealing internal hardening pressure bulb (`PEEQ`) or stress contours beneath spherical foot/wheel/track.
   - *Surface wake frame*: Uncut 3D oblique top-down view showing lateral extruded berm, residual rut depth, and frontal bow wave.
5. **Lock Colorbar Range & Placement Across All Compared Steps**:
   - Fix `contourLimits` across all related frames (`autoLimits=OFF`, e.g., `PEEQ ∈ [0, 1.500e4] Pa`) so identical colors mean identical stress/plastic strain across Stage 1 indentation and Stage 2 drag.
   - Follow [Crameri et al. (2020, *Nature Communications*)](https://doi.org/10.1038/s41467-020-19160-7): strictly avoid rainbow/`jet` colormaps (non-uniform lightness jumps create false contour edges and fail grayscale/CVD legibility); use perceptually uniform LUTs (`Viridis`, `Cividis`, `Batlow`) and position the colorbar outside geometry (`no occlusion`).
   - When pairing µCT / DEM / CEL micro-mechanics with macroscopic load curves, show representative cross-section density/porosity contours with normalized coordinates (`r/R`, `z/R`) or matched physical scale bars.

---

## 2. MuJoCo & Robotics Simulator Offscreen Rendering

1. **Scripted Offscreen Render (`Renderer`, Never Window Snips)**:
   - Use programmatic offscreen rendering (`mujoco.Renderer`, `>= 1600×1050`) at controlled simulation checkpoints so resolutions and viewpoints remain 100% reproducible.
2. **Camera & Lighting Parity for Ablations (`capOFF` vs. `capON`)**:
   - Lock exact camera dictionary (`azimuth`, `elevation`, `distance`, `lookat`), FOV, and lighting between baseline and proposed runs, and freeze the exact simulation timestamp `t*` (e.g., `t = 1.50 s`). Any camera shift exaggerates or hides posture differences and invalidates visual comparison.
3. **Real-Time Deformation / Sinkage Colormapping**:
   - Render surface height change (`Δz`) cleanly via high-contrast snow-to-rut shading (white undisturbed surface -> deepening blue gradient inside compacted grooves/footprints) plus ground contact shadows for 3D depth perception.
   - Set camera angle carefully (`~108°–112°` high lateral-oblique view for quadruped stance/trot) so all four feet, shin/calf capsules, and trailing footprint tracks remain simultaneously visible without front legs occluding rear legs.
4. **Strict Visual-vs.-Physics Integrity Disclosure**:
   - Run all mechanics at the paper's true solver step and mesh spacing (`dx = 4 mm`, `dt = 0.5 ms`).
   - If visual `hfield`/texture interpolation uses bilinear upsampling/smoothing (`2×` or `3×`) solely at capture time to avoid jagged pixel staircasing, keep zero changes to force/pose logs and explicitly disclose the exact smoothing factor in Methods / figure caption.

---

## 3. Hardware Rig, Robot & Field Photography / Filmstrips

1. **Clean Physical Background & Reference Anchors**:
   - Place physical testbeds against uniform matte backgrounds; keep cables, safety gantries, and calibration boards cleanly separated; include a physical **scale bar** (cm/mm) or known robot body length and **marked slope angle** (e.g., `8°` / `12°`).
2. **Time-Lapse Filmstrip Construction**:
   - *Discrete cropped strip* (preferred when footprints/terrain change over time): 4–6 equal-height horizontal frames read left-to-right; keep vertical alignment level on a single horizon line and label timestamps (`t = 0.0, 0.5, 1.0, 1.5 s`).
   - *Stroboscopic ghosted overlay* (best for single-gap jumps/stepping-stones against static background): composite fixed-`Δt` cutouts (`40–60%` opacity on early frames, `100%` on key landing/takeoff frames) plus plotted CoM trajectory line.
3. **Zoomed Foot–Terrain Insets & Gait-Phase Alignment**:
   - Pair wide gait shot with a zoomed contact inset (`dashed box -> callout line`) showing spherical-foot sinkage, berm pileup, or wheel-lug shear—matching the aspect ratio and viewing direction of simulation renders whenever possible for side-by-side comparison.
   - For multi-gait or obstacle sequences, place a slim synchronized gait-phase bar (`LF / RF / LH / RH` stance vs. swing) cleanly beneath the filmstrip or time-series traces so stance transitions stay unambiguous.

---

## 4. Visual QA Checklist (Inspect Every Saved Image Before Insertion)

- Resolution `>= 1600 px` wide for full-width/two-panel figures (`>= 1050 px` for single-column raster renders).
- Zero text truncation (`Δ`, `PEEQ`, negative minus signs), zero overlapping colorbar/subpanel letters, zero background gridlines bleeding through transparent legend boxes (use opaque white `#FFFFFF` backing boxes when placing labels over mesh grids).
- Same physical variable, units, and limits across every panel sharing a legend.
