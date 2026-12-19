# Project Tabernacle

A realistic 3D study model of the wilderness Tabernacle, its courtyard and the high priest. It is built from the measurements in Exodus 25–30 and 36–40.

> Independent, unofficial study model. Not affiliated with jw.org.

## Status

**M0: pipeline test.** This milestone proves that the riskiest parts work end to end, with no manual steps:
- a scripted, realistic elderly priest (MakeHuman/MPFB in Blender);
- a garment draped with cloth simulation;
- a linen covering draped over a mock-up of the panel frames;
- exported to glTF and shown in a browser viewer with layer switches.

M0 passed. The whole build runs headless in about a minute. At 1440p on an RTX 3060 Ti this small test scene renders well inside the 8 ms frame budget. There are no post-effects yet, so that is not a measure of the finished model.

| Priest (Cycles preview) | Linen over test frames |
|---|---|
| ![Priest, full figure](docs/img/m0_priest_full.png) | ![Linen covering over panel frames](docs/img/m0_linen_test.png) |
| ![Priest, portrait](docs/img/m0_priest_portrait.png) | ![Linen seen from inside](docs/img/m0_linen_inside.png) |

The coat is a test garment, not the finished blue robe of Exodus 28:31. The linen pattern is a placeholder for the embroidered cherubs.

The full design is in [docs/tabernacle-design.md](docs/tabernacle-design.md).

## How it is built

- `blender/`: Python scripts, run headless in Blender 5.2. They build the geometry, simulate the cloth and export GLB files.
- `viewer/`: a three.js + Vite browser viewer.
- `docs/`: the design and screenshots.

The MPFB add-on zip and the MakeHuman asset packs are downloaded into `vendor/downloads/`, which is not committed.

On Windows, unzip portable Blender 5.2.3 to a short path such as `C:\tools\blender-5.2.3` and add an empty `portable` folder next to `blender.exe`. Blender's own files go past the 260-character path limit when it sits in a deeply nested folder, and its core add-ons then fail to load.

```sh
BLENDER=/c/tools/blender-5.2.3/blender.exe   # wherever you unzipped it
# one-time: install MPFB 2.0.18 into Blender, then unpack the CC0 asset packs
"$BLENDER" -b -P blender/setup_mpfb.py
# build the M0 test scene (renders/m0/*.png, viewer/public/models/m0.glb)
"$BLENDER" -b -P blender/spike_m0.py
# run the viewer
npm --prefix viewer install
npm --prefix viewer run dev
```

## Sources

- **Primary text:** Exodus 25–30 and 36–40, New World Translation.
- **Construction details:** *Insight on the Scriptures*. Panel text paraphrases and cites; it does not copy.
- **Not stated in Scripture:** every interpretive call is marked as such in the viewer.
- **Units:** cubit = 44.5 cm.

## Credits

- [MakeHuman](http://www.makehumancommunity.org/) / MPFB 2 (GPL-3.0). The add-on is used to generate the human; it is not redistributed here.
- MakeHuman asset packs: system assets, skins02, bodyparts05, hair01, eyebrows01, eyelashes01. All CC0.
  - Beard "viking" by Rehman Polanski; skin "old eurasian male" by onlytheghosts; hair short02, eyebrow001, eyelashes01 and high-poly eyes from the MakeHuman team.
- [three.js](https://threejs.org/) (MIT) and [Vite](https://vite.dev/) (MIT).
