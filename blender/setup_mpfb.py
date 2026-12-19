"""Unpack the CC0 MakeHuman asset packs into MPFB's user data folder.

Run after the MPFB extension is installed:
    blender -b -P blender/setup_mpfb.py
"""
import glob
import os
import sys

import bpy  # noqa: F401  (needed so MPFB can initialise)

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
PACKS = os.path.join(ROOT, "vendor", "downloads", "mpfb_packs")

from bl_ext.user_default.mpfb.services.locationservice import LocationService  # noqa: E402
from bl_ext.user_default.mpfb.services.assetservice import AssetService  # noqa: E402

data_dir = LocationService.get_user_data()
os.makedirs(data_dir, exist_ok=True)
zips = sorted(glob.glob(os.path.join(PACKS, "*.zip")))
if not zips:
    sys.exit(f"No asset packs found in {PACKS}")
for z in zips:
    print("Unpacking", os.path.basename(z), "->", data_dir)
    AssetService.fix_and_extract_asset_pack_zip(z, data_dir)
AssetService.update_all_asset_lists()
print("MPFB user data:", data_dir)
print("mhclo files:", len(glob.glob(os.path.join(data_dir, "**", "*.mhclo"), recursive=True)))
