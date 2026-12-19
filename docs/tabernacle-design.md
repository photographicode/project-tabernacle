# Project Tabernacle — Design

Date: 2026-12-19. Status: draft for the user's approval.

## 1. Intent

A realistic 3D model of the wilderness Tabernacle and its courtyard, for the user's **personal study**. The user walks through it in first person (courtyard, Holy, Most Holy), clicks anything to read what it is and where the Bible describes it, and takes the structure apart layer by layer to see how Exodus 26 fits together. The high priest stands in the courtyard as a realistic person wearing the Exodus 28 garments, which can be removed one at a time.

Sources, in priority order: Exodus 25–30, 36–40 (New World Translation), then *Insight on the Scriptures* ("Tabernacle" and the per-item articles), then the B5 "Tabernacle and High Priest" chart as a layout reference. Where all three are silent, the builder makes a call, and section 11 marks it as one.

**Where the sources come from:**
- **B5 numbers (1–24) and verse lists:** the chart image the user supplied in the conversation.
- **Exodus and Insight:** read on jw.org and wol.jw.org. This is reading pages, not downloading files.

Two batches have been read already:
- Exodus 25–28, 30 and 38–40.
- These Insight articles: Tabernacle, Ark of the Covenant, Altar, Lampstand, Basin, Cherub and Breastpiece.

In M1, before the panels are written, the builder reads the remaining Insight entries: Ephod, Turban, High Priest, Loaves of Presentation, Propitiatory Cover, Incense Altar, Blue, Coccus and Cubit. Panels are never written from memory.

## 2. Goals

1. **Geometry from the text.** Every size the text gives comes from it. The cubit is 44.5 cm, the figure Insight and the NWT footnotes use. Info panels also show the 51.8 cm long cubit, but the geometry does not change.
2. **Walkthrough.** First-person walking with collision. Mouse-look plus WASD. Eye height 1.65 m. You start at the courtyard gate on the east.
3. **Overview mode.** An orbit camera outside, plus a jump-to list: Gate, Altar, Basin, Tent entrance, Holy, Most Holy, High priest.
4. **Study panels.** Click any item to see its name, B5 number, verses, size in cubits and meters, materials, and 2–4 sentences in the builder's own words.
5. **Labels.** A switch turns floating name tags on and off.
6. **Construction tools.**
   - Separate switches for sealskin, ram skin, goat hair, linen, frames and bars, veil, the two screens, and the courtyard hangings.
   - A cutaway, which removes the south half of the tent and courtyard.
   - A floor grid in which 1 square is 1 cubit, with a 10-cubit major line.
7. **Realistic rendering.** Physically based materials and custom shaders (section 8), on the realistic lighting described in section 9, and post-processing.
8. **High priest.** A realistic elderly bearded man in the full garments of Exodus 28. Each garment is a separate layer that can be switched off. The linen shorts are always on.
9. **Performance.** At least 60 fps at 2560×1440 in realistic mode on the user's RTX 3060 Ti. A Quality switch (High/Medium) lets it run on weaker machines that open the public link.
10. **Cinematic tour.** Added on 2026-12-19 at the user's request (section 15).
11. **Hosted on GitHub.** The project lives in a new public repo, `photographicode/project-tabernacle`, and is served on GitHub Pages so it opens from a link (section 16).

## 3. Non-goals

- The camp of Israel, the tribes and Levites, and any other people besides the high priest.
- Animals, a sacrifice in progress, and transport or packing of the tabernacle.
- The pillar of cloud or fire, Solomon's temple, and Herod's temple.
- Sound and music, VR, mobile, and multiplayer. There is no licensed music, so the cinematic tour runs silent. Ambient sound may be added later.
- A time-of-day slider. The scene is fixed at evening (section 9).

## 4. Anti-goals

These count as failure even if everything technically works:

- **Contradicting the text** to look better, or presenting a guess as Scripture. Every call is marked as one in its info panel.
- **Lifting JW artwork.** No artwork is traced or copied from the B5 chart or from jw.org into textures. The chart's numbers and verse lists are facts and may be used.
- **Copying Insight text** into the panels. Panels paraphrase and cite.
- **Looking official.** The repo is public, so it must not pass as a jw.org product. It uses no JW logos or branding. The README and About panel say "Independent, unofficial study model. Not affiliated with jw.org."
- **A stuttering walk.** Walking that drops below 60 fps fails, whatever it looks like.
- **Shipping a broken step.** The user should never have to debug anything. Each milestone is verified by the builder with screenshots before the user sees it.

## 5. Constraints

- **Hardware:** NVIDIA RTX 3060 Ti (8 GB), 2560×1440 display, Ryzen 9 5900X, 64 GB RAM, Windows 11 Pro.
- **Already installed:** Node 26.13, npm 11.20, Python 3.11, winget 1.30.
- **Not installed:** Blender.
- **Viewer browser:** Chrome or Edge, WebGL2.
- **Assets:** CC0 preferred. CC-BY is allowed only with an attribution line in an About panel. Every download is listed in section 12, and nothing is installed before the user approves this document.
- **Folder:** the whole project lives in this session's project folder. All paths are relative, including the launcher's, so the folder can be moved without breaking anything.

## 6. Approaches considered

| | Approach | Trade-offs | Verdict |
|---|---|---|---|
| A | **Blender (scripted, headless) + Three.js browser viewer** | Real cloth draping and a realistic MakeHuman (MPFB) human. Everything is scriptable and can be checked with preview renders. The face is the weak spot close up. Two toolchains. | **Chosen by the user** |
| B | Unreal Engine 5 + MetaHuman | Best realism by far (face, skin, global illumination). Tens of GB to install and an Epic account. The user would design the face. Garments need a cloth tool the builder can't drive, and the builder can barely see or iterate on the result. | Rejected |
| C | AI 3D generators (Meshy, Tripo) for the priest | Fast, good-looking figure. Garments come fused into one shell, so layer-by-layer dressing is impossible. Paid account. | Rejected |
| — | All-code Three.js (no Blender) | A realistic person isn't achievable by hand-coding geometry. | Ruled out by the user's choice of a realistic person |

## 7. Architecture

```
spec/tabernacle.json     single source of truth (section 7.1)
blender/                 Python scripts, run headless: blender -b -P <script>
  build_structure.py     frames, bars, pedestals, pillars, furniture from spec
  build_cloth.py         coverings, veil, screens, hangings: cloth-sim → baked static mesh
  build_priest.py        MPFB human + garments (cloth-sim, baked), cherub statues
  make_embroidery.py     cherub embroidery textures (section 8.4)
  export.py              → viewer/public/models/*.glb
  preview.py             Cycles/EEVEE preview renders for verification
viewer/                  Vite + three.js app
  walk / orbit controls, collision, raycast picking, UI panel, labels, grid
  runtime materials + shaders, lighting, post-processing
tools/check_scene.mjs    reads exported GLBs, asserts counts and sizes against the spec
Start Tabernacle.cmd     double-click launcher
```

### 7.1 The spec file

`spec/tabernacle.json` is the single source of truth for every item. Each entry has:

- `id`, `name`, `b5` (1–24 or null), and `verses`;
- `dims_cubits`, `material`, and `position_cubits` / `rotation`;
- `node` (the exact glTF node name);
- `layer` (the switch group it belongs to);
- `note` (panel text);
- `calls` (a list of the builder's interpretive calls on this item, shown in the panel as "Not stated in Scripture").

The Blender scripts build from the spec, and the viewer reads the same file for panels, labels and layer switches. Changing a number in one place updates both.

### 7.2 Export rules

- **Separate nodes.** Every layer-switchable thing is its own named node: each covering, each garment, the veil, each screen, the hangings, frames, and bars.
- **Cloth is baked.** Cloth simulations are applied to static meshes before export. The viewer runs no physics.
- **Repeated parts are instanced.** That covers the 48 frames, 100 silver pedestals, 65 copper pedestals and 60 courtyard pillars.
- **Two files.** `tabernacle.glb` holds the structure, courtyard, furniture and cloth. `priest.glb` holds the priest.

### 7.3 Self-check

`tools/check_scene.mjs` runs after every export and fails loudly if anything is off. It asserts:

| Item | Expected |
|---|---|
| Panel frames | 48 (20 north, 20 south, 8 west) |
| Bars | 5 per side |
| Silver pedestals | 100 (96 under frames, 4 under the veil pillars) |
| Tent entrance | 5 gold-overlaid pillars on copper pedestals |
| Veil | 4 pillars |
| Courtyard pillars | 60 (20 north, 20 south, 10 west, 10 east), on copper pedestals |
| Courtyard bounds | 44.5 × 22.25 m |
| Tent interior | 13.35 × 4.45 × 4.45 m |
| Tent outer frame footprint | 31 × 12 cubits, with 1-cubit-deep frames |
| Most Holy | a 10-cubit cube |
| Ark | 2.5 × 1.5 × 1.5 cubits |
| Table | 2 × 1 × 1.5 cubits |
| Incense altar | 1 × 1 × 2 cubits |
| Altar of burnt offering | 5 × 5 × 3 cubits |
| Breastpiece | 1 × 1 span |

It also checks that every spec item has a node and every layer has a node.

## 8. Look: materials and shaders

The user asked for shaders by name. Custom shader work goes where stock materials fall short.

### 8.1 Gold

Covers the frames, bars, pillars, Ark, cover, cherubs, table, incense altar, lampstand, bells, settings and plate.

- **Base:** a physically based metal with low roughness.
- **Hammered gold:** a custom detail shader with a fine hammer-dimple normal and roughness variation. It covers the hammered work: the cherubs, the cover and the lampstand.
- **Overlay gold:** a smoother finish with faint grain, for the wood overlaid with gold.

### 8.2 Silver and copper

Physically based metals, each with a slight tarnish layer driven by a curvature/AO mask. Silver covers the pedestals and the courtyard hooks, bands and caps. Copper covers the pedestals, the altar and the basin.

### 8.3 Linen

A custom procedural weave shader: a tiled micro-normal and roughness, plus fuzz/sheen for fibre. The courtyard hangings are plain white linen. The priest's robe uses a **checkered weave** variant (Ex 28:39).

### 8.4 Embroidered cherubs

These are the user's "paintings," and the main thing seen indoors. They appear on the linen covering (Ex 26:1) and the veil (Ex 26:31), in blue, purple and scarlet.

**How the artwork is made:**
1. The builder poses the 3D cherub figure (section 10.3) in profile with its wings spread.
2. `make_embroidery.py` renders it flat in Blender in the three thread colours.
3. The result is laid out as a repeating motif with a border pattern.
4. The script generates matching maps:
   - colour;
   - a stitch-direction (tangent) map;
   - height and normal maps for thread relief.

**Thread shader:** anisotropic highlights that follow stitch direction and sheen, so the embroidery glints as lamplight moves.

**Fallback:** a hand-drawn SVG motif, used if the render-to-motif method looks wrong.

**Cherub form:** Scripture gives no form for the tabernacle cherubs beyond wings and faces. The design is a human-like winged figure and is marked "artistic interpretation" in its panel.

### 8.5 Woven screens

The tent screen (Ex 26:36) and the courtyard gate screen (Ex 27:16) are woven, not embroidered, so they have no cherubs. They use the same thread materials, in a woven band and geometric design. The design is the builder's call.

### 8.6 Skins

- **Ram skins dyed red:** dark red leather with a hide grain normal.
- **Sealskins:** weathered grey-brown leather.

Both are colour calls.

### 8.7 Thread colours

The text does not give exact shades, so these are calls:

| Thread | Shade |
|---|---|
| Blue | deep violet-blue |
| Purple | reddish purple, per the NWT footnote at Ex 25:4 |
| Scarlet | coccus crimson |

### 8.8 Lamp flames

A custom animated flame shader: a noise-distorted teardrop with a blackbody colour ramp. Each flame drives its light's intensity with the same flicker signal, so the shadows breathe.

### 8.9 Altar fire, smoke and incense

- **Fire on the altar of burnt offering:** kept burning (Lev 6:13), with a rising smoke particle shader.
- **Incense altar:** a faint smoke thread rising inside the Holy.

### 8.10 Ground and sky

Procedural desert sand: dune noise, footprint-free, with a ripple normal. The sky is three.js's physical sky set to evening sun.

### 8.11 Water

The water in the copper basin: a reflective/refractive surface.

## 9. Lighting

### 9.1 Time of day

The scene is set at evening, when the lamps are lit (Ex 30:8; 27:21). The entrance faces east, so the sun sets behind the tent and the tent's shadow falls toward the gate.

### 9.2 Realistic mode (default)

**Outside:** low sun and sky light, with shadows.

**Inside the Holy,** there is no daylight; the light comes only from the 7 lamps:
- one or two shadow-casting point lights at the lampstand;
- six non-shadow lights with matching flicker.

**Gold under lamp-only light:** a metal with nothing to reflect renders near-black, which would kill the interior. To fix this, a reflection probe captures the lamp-lit interior (the embroidered linen, the other gold) into an environment map, and the gold inside reflects that.
- The capture refreshes when layer switches change what's visible, or when lamps are toggled.
- Outside, the gold reflects the sky.

**Most Holy:** near-black, as it was. A faint spill of lamplight comes through the veil's edges.

### 9.3 Study light mode

A switch that raises exposure and adds a soft fill light everywhere, including the Most Holy, so everything is readable.

### 9.4 Post-processing

Tone mapping (AgX or ACES), ambient occlusion, bloom on flames and fire, and anti-aliasing.

### 9.5 Layer-off lighting

When coverings are switched off, sunlight enters the tent naturally. The lights are real-time, so this works with no baking.

## 10. The high priest

### 10.1 Body

- **Base:** an MPFB 2.0.18 human, configured by script: male, elderly (age macro tuned until the preview reads as 60–80), and medium build.
- **Beard:** white, from the CC0 `bodyparts05` pack. Hair is CC0 white/grey, mostly hidden by the turban.
- **Skin:** MPFB enhanced skin, baked to colour, normal and roughness textures. The viewer adds a subsurface-scattering approximation (wrap lighting plus thickness tint) in a custom skin shader.
- **Pose:** a relaxed standing pose.

### 10.2 Garments

Each garment is modelled by script as a base mesh, draped on the body with Blender cloth simulation, baked, and exported as its own node. They are listed in the order they're worn; the switches remove them from the outside in.

1. **Linen shorts** (Ex 28:42). Always on.
2. **Checkered robe of fine linen** (Ex 28:39). Long-sleeved, ankle length.
3. **Sash** (Ex 28:39; 39:29). Woven from linen, blue, purple and scarlet.
4. **Blue sleeveless coat** (Ex 28:31–35). All blue, with a reinforced neck opening.
   - Hem: pomegranates of blue, purple and scarlet alternate with gold bells.
   - Count: 36 of each, the builder's call (the text gives none).
5. **Ephod and its woven belt** (Ex 28:6–8). Gold, blue, purple, scarlet and linen.
   - Two shoulder pieces, each with an onyx stone in a gold setting (Ex 28:9–12), engraved with six tribe names.
   - Twisted gold chains (Ex 28:14).
6. **Breastpiece of judgment** (Ex 28:15–30). One span (22.2 cm) square, folded double.
   - Four rows of three stones in gold settings, in the NWT order:
     - ruby, topaz, emerald;
     - turquoise, sapphire, jasper;
     - leshem, agate, amethyst;
     - chrysolite, onyx, jade.
   - Gold cords and rings, plus the blue cords to the ephod rings above the belt.
   - Stone colours are calls; leshem is unidentified.
   - The Urim and Thummim are mentioned in the panel only.
7. **Turban of fine linen** (Ex 28:39), with the **shining gold plate** on a blue cord at the front (Ex 28:36–37).
   - Engraving: the Hebrew text of the inscription (a call).
   - The panel gives the English: "Holiness belongs to Jehovah."

### 10.3 Placement and cherubs

- **Priest:** in the courtyard between the basin and the tent entrance, facing east toward the visitor. This is a call, loosely following B5.
- **Cherubs on the cover** (Ex 25:18–20): MPFB-based figures, posed facing each other, bowed toward the cover, with wings spread upward over it.
  - Sculpted wings, all converted to hammered gold.
  - Size and pose detail are the builder's call; the text gives none.
  - The same figure is the source for the embroidery motif (section 8.4).

## 11. Layout and interpretive calls

### 11.1 Stated in the text (used as is)

The furniture positions here also follow Insight.

- **Tent and Holy.** The tent is 30 × 10 × 10 cubits on the inside. The Holy is 20 × 10 cubits. The Most Holy is a 10-cubit cube behind the veil, which hangs under the clasps.
- **Holy furniture.**
  - The table is on the north side (Ex 26:35).
  - The lampstand is on the south, running parallel with the south wall (Ex 26:35; Insight).
  - The incense altar stands before the veil (Ex 30:6).
- **Courtyard.** The altar of burnt offering is before the tent entrance (Ex 40:6). The basin stands between the tent and the altar (Ex 30:18).
- **Courtyard pillars.** The courtyard is 100 × 50 cubits, with hangings 5 cubits high. The 60 pillars carry silver hooks, bands and caps on copper pedestals (Ex 27; 38:17). The gate screen is 20 cubits wide on 4 pillars, with 3 pillars on each side wing.
- **Panel frames.** Each frame is 10 × 1.5 cubits, built as an open frame per Insight. The linen behind them is visible.
- **Corner frames.** They are doubled up to the first ring (Ex 26:24), and each adds 0.5 cubit to the inside width.
- **Frame depth: 1 cubit.** This is derived, not stated. Insight explains the corner frames with Rashi's comment on Ex 26:23: 6 frames give 9 cubits, each corner frame adds 0.5 cubit inside, and the rest of each corner frame covers the end of a side wall. That only closes if the side walls are 1 cubit deep. The open-frame view still holds: each frame is two uprights with crosspieces, 1 cubit deep.
- **Bars.** There are 5 per side, and the middle bar runs end to end (Ex 26:26–28).
- **Linen covering.** 10 cloths of 28 × 4 cubits make two sets of five, joined by 50 blue loops and 50 gold clasps above the veil pillars (Ex 26:1–6). The cloth sizes are binding. How far it hangs follows from the 1-cubit frames:
  - The roof span is 12 cubits outside the frames.
  - That leaves 8 cubits hanging down each side, 2 cubits short of the ground. This fits Insight's "at least one cubit" short.
  - The back drop is whatever the 40-cubit length leaves after the roof, and the cloth simulation settles it.
- **Goat-hair covering.** 11 cloths of 30 × 4 cubits make sets of 5 and 6, with the sixth folded double at the front, and 50 copper clasps join them (Ex 26:7–13).
  - It hangs 9 cubits down each side, 1 cubit lower than the linen, which matches the 1-cubit overhang of Ex 26:13.
  - The extra half-cloth hangs at the back.
- **Lampstand.** It has 6 branches and 7 lamps. The cups shaped like almond flowers are 3 per branch, the same on all six, plus 4 on the stem. That count must be re-verified against Ex 25:33–34 in M1.
- **Showbread.** 12 loaves in two sets of six, with frankincense (Lev 24:5–7). Whether the sets are rows or stacks gets checked against the NWT wording in M1.
- **Ark.** Its poles stay in the rings (Ex 25:15). They run east–west, a call.

### 11.2 Calls (not stated; each marked in its panel)

| Item | Call |
|---|---|
| Tent position | The tent sits on the courtyard's centre line, with the Most Holy centred in the western 50 × 50-cubit square (a traditional view; B5's plan is similar). |
| Roof | Flat, with the modest cloth sag a cloth simulation gives (no ridge pole), consistent with B5. |
| Ram skins and sealskins | No size is given. Ram skins cover the roof and partway down. Sealskins reach the ground, with ropes and copper pins (Insight; Ex 27:19). |
| Courtyard pillars | 5 cubits tall, matching the hangings, and copper per Insight. |
| Tent entrance screen | 10 × 10 cubits. |
| Lampstand size | About 3 cubits tall and 2 cubits across the branches. One talent (34 kg) of gold supports a hollow hammered form of this scale. |
| Basin | No size is given. A copper bowl about 2.5 cubits across, on a stand about 2 cubits high, filled with water. |
| Furniture spacing | The positions of the table, lampstand and incense altar along the Holy. |
| Covering drops | Derived from the 1-cubit frame depth (section 11.1), not stated. Each panel says so. |

## 12. Downloads (approval of this document approves these)

Nothing is installed until the user approves this document.

| What | From | Size | License |
|---|---|---|---|
| Blender 5.2.3 (newest release inside MPFB 2.0.18's tested range, which runs through 5.2) | winget `BlenderFoundation.Blender` → download.blender.org | about 400 MB download, about 1.3 GB installed | GPL |
| MPFB 2.0.18 add-on | extensions.blender.org (zip fallback: files.makehumancommunity.org) | unconfirmed; small | code license to confirm at install |
| MPFB asset packs: system assets, skins02 (natural male), bodyparts05 (beards, 6 MB), hair01, eyebrows01, eyelashes01 | static.makehumancommunity.org | unconfirmed; estimate under 500 MB total | all CC0 |
| npm: `three`, `vite`, `postprocessing` (pmndrs), `n8ao`, `@gltf-transform/core` (for the self-check) | npm registry | about 100 MB in node_modules | MIT |
| Optional: CC0 sand/leather/metal texture sets | polyhaven.com | about 50–200 MB | CC0 |

**Estimated total disk:** about 3 GB, including generated models and textures.

**Launch:** double-click `Start Tabernacle.cmd`. It serves the built viewer locally and opens it in the default browser. During development, `npm run dev` in `viewer/`.

## 13. Milestones

Each milestone ends with the builder's own screenshots and checks passing, then the user sees screenshots.

### M0 — Spike: prove the risky pipeline first

Builds a test scene and a minimal viewer:

- **Scene:** a headless MPFB elderly bearded man, one draped garment (the blue coat), and one draped covering (linen over a 3-frame mock-up).
- **Export:** baked and exported to GLB.
- **Viewer:** loads it with one working layer switch.

**Pass criteria:**
1. The whole thing runs from a script, with no clicking in Blender's UI.
2. In a preview render, the man reads as an elderly bearded man at walking distance (2–4 m).
3. The coat drapes without the body poking through at rest.
4. The GLB loads with the body and coat as separate nodes, and the switch works.
5. The scene renders in under 8 ms per frame at 1440p.

**Fallbacks:**
- If headless MPFB fails, run the same script with Blender's UI open (`blender -P`, still automated).
- If cloth sim fails, shape the garments with modelled folds instead.
- If the human doesn't read as realistic, **stop and return to the user** with the options: the mannequin, or the user shapes the human in MPFB's UI.

### M1 — Structure greybox and study tools

- Spec file, all structure and furniture as blockouts, courtyard, and the self-check.
- Walk and orbit modes, collision, jump list, info panels, labels, layer switches, cutaway, and cubit grid.

### M2 — Cloth and materials

- Draped coverings, veil, screens and hangings.
- Embroidery pipeline, metals, linen, skins, sand and sky.

### M3 — Light and shaders

- Evening sun, lamp flames and flicker, interior reflection probe, fire, smoke and incense.
- Post-processing, the study-light switch, and a performance pass to hold 60 fps.

### M4 — Furniture detail

- Lampstand with cups, knobs and blossoms; table with dishes and showbread; both altars with horns; the copper grating; basin with water.

### M5 — Priest and cherubs

- All garments of section 10.2, the cherub statues, and the final embroidery motif from the cherub.

### M5b — Cinematic

- The tour timeline, the film look, and photo mode (section 15).

### M6 — Polish

- Launcher, About and attribution panel, final checks against section 7.3, and a full walkthrough recorded as screenshots.

## 15. Cinematic mode (added 2026-12-19)

### 15.1 The tour

A "Watch the tour" button plays a camera flight of about 3 minutes, on a GSAP timeline (the same library the user's `watch-showcase` uses). It follows the path of a priest's service, east to west:

1. **Desert approach at sunset.** A slow crane down onto the courtyard.
2. **Gate screen.** The camera passes through.
3. **Altar of burnt offering.** Fire, smoke and heat haze.
4. **Copper basin.** The water reflects the sky.
5. **The high priest.** A slow orbit, with a focus pull from the breastpiece to his face.
6. **Tent entrance.** The screen parts.
7. **The Holy.** Lampstand, then table, then incense altar, by lamplight.
8. **The veil.** Study light fades in.
9. **Most Holy.** The Ark and cherubs.
10. **Construction reveal outside.** The coverings lift off one by one, in reverse order, and the frames and bars are shown.
11. **Closing.** A final aerial shot.

**On screen:** each stop shows a lower-third title with the item's name and verses.

**Controls:**
- Space pauses the tour.
- The arrow keys move to the previous or next stop.
- Esc drops you into walk mode at the camera's current spot.

### 15.2 The film look

**During the tour:**
- 2.39:1 letterbox bars.
- Depth of field (bokeh) with focus pulls.
- Soft light shafts through the gate and the tent door.
- Dust motes drifting in the Holy.
- Heat shimmer above the altar.
- A sun lens flare.
- A warm sunset colour grade, through a colour lookup table (LUT).
- Subtle film grain and vignette.
- Eased camera moves only, with no hard cuts.

**In walk mode:** the same grade, grain and light shafts stay on, with depth of field off. A "Cinematic look" switch turns them all off.

**Photo mode:** pauses the scene, frees the camera, and saves a PNG.

## 16. GitHub hosting (added 2026-12-19)

- **Repo:** `photographicode/project-tabernacle`, public. The viewer is served on GitHub Pages at `photographicode.github.io/project-tabernacle/`.
- **What is committed:** the source: `spec/`, `blender/`, `viewer/`, `tools/` and `docs/`.
- **What is never committed:** `vendor/` (Blender, MPFB and the asset packs), `node_modules/`, and raw renders.
- **Built models:** the GLBs and KTX2 textures are committed under `viewer/public/models/`. GitHub Pages does not serve Git LFS files, so LFS can't be used. Instead:
  - every file stays under 100 MB;
  - the whole site stays under 1 GB;
  - meshes are compressed with meshopt and textures as KTX2.
- **Deploy:** a GitHub Actions workflow builds the viewer and deploys it to Pages on every push to `main`.
- **Attribution:** an About panel and the README list the CC0 sources and MPFB (GPL-3.0; the add-on itself is not redistributed).

## 17. Left to the builder

- File and module layout inside `blender/` and `viewer/`.
- UI layout and styling, collision method, and level of detail (LOD) and instancing technique.
- Texture resolutions, shader implementation details, and particle systems.
- Panel wording, within the rules in sections 2 and 4.
- Every row in section 11.2 marked as the builder's call, within the stated bounds.
