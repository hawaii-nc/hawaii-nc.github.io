# First Light images

Everything in this folder was modelled, simulated and rendered for this site with the scripts in `tools/orbit/`. No photographs, stock
textures, downloaded models or third-party artwork were used.

- `film/`, `switch.webp`: the opening film. The giant's clouds and the moon's weather come from a small fluid simulation (`flow.py`, `advect.cpp`);
  the giant, its rings, the ocean moon and both suns are drawn by `far.cpp`; the two ships and the ice are modelled in code
  (`ship.py`, `near.py`) and rendered in Blender Cycles.
- `window.webp`, `window-p.webp`: inside the scout (`cabin.py`). The page in the notebook is drawn by `decals.py`.
- `dock.webp`, `dock-p.webp`, `suns.webp`, `suns-p.webp`: the docking rings and the double sunset (`views.py`).

Hull and panel lettering is set in Archivo (SIL Open Font License 1.1, see `assets/fonts/FONTS.md`).

The ships are original designs. Kōlea is the Pacific golden plover and Mōlī the Laysan albatross, both of which cross the open Pacific to Hawaiʻi.
