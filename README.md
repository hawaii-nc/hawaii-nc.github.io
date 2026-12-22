# Nathan Chong — Portfolio

My personal portfolio site: **https://hawaii-nc.github.io/**

Projects in robotics, autonomy, and embedded systems — NASA Armstrong flight software, UNLV NSF REU autonomous racing, satellite ground software, and lunar power systems.

## About This Site

Static site built with HTML / CSS / JavaScript and hosted on GitHub Pages. No build step — the repo root is the deployed site.

### Themes

Five universes. Every new visit lands in one of them at random; the **Universe** button in the header switches:

- **Spider-Verse**: comic-book pages, a swinging spider, web shooting, a painted comic-book city in the hero, narration captions, and a comic back cover in the footer.
- **Night City**: a Cyberpunk: Edgerunners style skin. The hero is a city painted in code (megabuildings, katakana neon, rain, flying cars, an elevated train, a hologram pyramid, a halftone moon) on a 120 BPM pulse. Click the city for an anime impact frame, or hit **Sandevistan** to slow time and smear everything into rainbow afterimages. Tap the NASA photo (or **Poster mode**) and it cracks into 13 wedges and becomes an animated Edgerunners-style poster: cel-shaded figure, flame halo, halftone, sunburst, flying low-poly shapes and tilted title rows, all in WebGL. The expensive image work is pre-baked into `assets/img/nasa-armstrong-er.png` so it runs live in the browser. The sections turn into Gigs, Builds and a Night City trace map, with netrunner extras: hex-code rain, quickhack overlays on Builds, a braindance HUD, a terminal contact box, and a playable Breach Protocol on the encrypted Summer 2027 gig.
- **Hail Mary**: a Project Hail Mary skin styled after the iPhone Earth wallpaper. The hero is a photoreal Earth on true black (NASA Blue Marble, public domain, in `assets/img/hm-earth-day.webp`; baked city lights, clouds and ocean mask in `hm-earth-aux.webp`), lit by where the sun really is when the page loads, turning in time-lapse; drag to spin it. The Hail Mary leaves orbit on a dotted course to Tau Ceti, **Spin drive** burns to 1.5 g, tapping space brings a Beetle home, and location dots mark Honolulu and Edwards AFB. Frosted panels, pill buttons and Apple's system font (Inter elsewhere) throughout; Contact has an Eridian translator that turns your message into chords.
- **Overworld**: a fan-made block-world skin in the style of a sandbox survival game, built from my Minecraft-style PDF portfolio. The hero is a floating voxel island that drifts like a title-screen panorama: voxel clouds pass over it with shadows, the RAAR mothership flies in and the drone docks under it (magnets!), I wave from the workshop door, XP orbs float up, and clicking the world breaks a block. Missions become a Quest log of world cards, Projects become Builds with isometric voxel scenes, and Contact asks you to join my server. Every texture, scene and sprite is drawn procedurally by `tools/craft/art.py` (no game assets); `python3 tools/craft/build_web.py` regenerates `assets/img/craft/`. Fonts: Press Start 2P and Jersey 15 (SIL OFL).
- **Convergence**: a quiet film title sequence with its own layout. The hero is a rendered camera move over New York, with the same New York flipped above it. The two close as you scroll until the Empire State spires touch, light burns through the sky, and it fades into the work. The interlude repeats the idea downtown, seen from the water, and the page ends on one city at sunrise. The film is 81 WebP frames per format in `assets/img/converge/film/` (`d` wide, `p` tall for phones), rendered in Blender from the city's official 3D building model. `assets/js/cv-film.js` loads and scrubs them, and `assets/js/convergence.js` times the scenes and builds Work, Projects and Contact from the text already in `index.html`, so edits there show up here too. Lite mode loads every fourth frame, and reduced motion gets a still. Styles are in `assets/css/convergence.css`; image sources are in `assets/img/converge/CREDITS.md`. The tracker becomes a 3D Earth here (`assets/js/globe.js`, WebGL2): NASA Blue Marble imagery with sharper US and Hawaiʻi tiles, Black Marble city lights on the night side, drifting clouds, sun glint and atmosphere. Drag to spin, zoom in, click a pin. Browsers without WebGL2 get the flat map.

The switch plays a "multiverse jump" (a web shot, then a pixel-block screen wipe), and the choice sticks for the rest of the visit. Link straight to one with `?theme=spider`, `?theme=cyber`, `?theme=hail`, `?theme=craft` or `?theme=converge`.

### Alternate branch

`alternate/` is a folder of its own inside the site: four worlds that sit apart from the five universes above and change nothing about them. Visitors reach it from the **Alternate branch** section above the footer or from the last entry in the Universe menu, and it has its own menu with a way back.

| World | What it is | Link |
|---|---|---|
| **Rebound** | Swinging through New York on a bright day with Cheeks, a hamster in a flight suit getting over a breakup | `alternate/?theme=swing` |
| **Neon Honolulu** | A rooftop landing pad over Honolulu a century from now, with a hacking mini-game | `alternate/?theme=neon` |
| **First Light** | Deep space: over a planet's rings, through the ice and into dock | `alternate/?theme=orbit` |
| **Homestead** | A block-built cabin at sunrise, then out the door into the valley | `alternate/?theme=home` |

Each opens on a camera move rendered in Blender that plays as you scroll (`alternate/assets/img/<name>/film/`, `d` wide and `p` tall for phones). The worlds and characters are original; sources are in each `CREDITS.md`. `alternate/tools/WORLDS.md` explains how they are built. The folder borrows only the photos, resume, globe imagery and Archivo font from the main site. Its text is its own copy in `alternate/index.html`, so change facts in both places.

### Pixel worlds

`assets/js/pixel-world.js` closes every section with a living pixel-art strip of the current universe, Terraria style, and perches pixel critters on the section titles (Convergence skips them):

| Section | Spider-Verse | Night City | Overworld |
|---|---|---|---|
| Missions / Gigs | Comic rooftops, cabs, pigeons, and a web-slinger swinging past | Megablocks, flickering neon, flying cars with light trails, rain | Plains with oak trees, chickens, pigs and sheep, me walking by |
| Tracker / Trace | A suspension bridge, boats, gulls, twinkling stars | The badlands highway, wind turbines, a biker, the city glowing on the horizon | The Mojave: sand, cacti, a highway and a passing plane |
| Projects / Builds | Storefronts over a subway cross-section with a passing train | Neon street over the undercity: data cables, the metro, a netrunner den | A grass surface over a mineshaft with ores, torches and a rover |
| Contact | Night rooftops, a blinking antenna, the hero crouched on a ledge | Black rooftops on hazard yellow, an OPEN sign, a cat, a drone | A night village with lit windows, a cat, and me |

Only strips on screen animate (about 30 fps, drawn at 1/3 resolution). Lite mode and reduced motion get a single still frame.

## Run Locally

Open `index.html` in a browser, or serve the folder with: python3 -m http.server 8000, then visit http://localhost:8000

## Links

- Live site: https://hawaii-nc.github.io/
- GitHub: https://github.com/hawaii-nc
- LinkedIn: https://www.linkedin.com/in/nathan-chong-378248346
