# Rebound: how the film was made

Everything here runs outside the repository, in `/root/w`, with a stock Blender 5.2.6. Nothing in this folder is loaded by the site.

1. `parse.py`, `geo.py`: the NYC 3-D Building Model and planimetric data, turned into a street frame (metres, +Y uptown along Sixth Avenue).
2. `styles.py`, `tiles.py`, `near.py`, `props.py`, `ground.py`, `city.py`, `shadow.py`: facades with real window openings near the route, street furniture, traffic, trees, roof details, and a shadow map of the whole district.
3. `scene_city.py`, `dress.py`: the Blender city.
4. `path.py`: the move. One pendulum, one pose function shared by every pass. `anim.py`: what Cheeks does along it.
5. `cheeks.py`, `sdf.py`, `ckbl.py`: Cheeks himself. Built per pose from distance fields, with about 110,000 strands of fur. `drone.py`: his companion.
6. `plate.py` (city), `envs.py` (light at his position), `herolayer.py` (Cheeks with alpha), `comp.py` (sky, haze, shafts of light, grade).
7. `stillpose.py`, `stillcam.py`, `stills.py`, `stillcomp.py`: the three quiet moments further down the page.
8. `pack.py`: WebP frames into `alternate/assets/img/swing/`.

`plates.sh` renders the city and `queue2.sh` everything after it, frame by frame. Both skip whatever is already done.
