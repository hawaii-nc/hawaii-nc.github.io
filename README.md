# Nathan Chong — Portfolio

My personal portfolio site: **https://hawaii-nc.github.io/**

Projects in robotics, autonomy, and embedded systems — NASA Armstrong flight software, UNLV NSF REU autonomous racing, satellite ground software, and lunar power systems.

## About This Site

Static site built with HTML / CSS / JavaScript and hosted on GitHub Pages. No build step — the repo root is the deployed site.

### Universes

Five universes, one portfolio. Every new visit lands in one of them at random; the **Universe** button in the header switches, and the choice sticks for the rest of the visit.

| Universe | What it is | Link |
|---|---|---|
| **Rebound** | Swinging through New York on a bright day with Cheeks, a hamster in a flight suit getting over a breakup | `?theme=swing` |
| **Neon Honolulu** | A rooftop landing pad over Honolulu a century from now, with a hacking mini-game | `?theme=neon` |
| **First Light** | Deep space, coming up on a star | `?theme=orbit` |
| **Homestead** | A block-built house at sunrise, then out the door into the valley | `?theme=home` |
| **Convergence** | Two New Yorks closing on each other until the spires touch | `?theme=converge` |

Older links (`?theme=spider`, `cyber`, `hail`, `craft`) open the universe that replaced each one.

Each one opens on a rendered camera move that plays as you scroll: WebP frames in `assets/img/<name>/film/` (`d` wide, `p` tall for phones), rendered in Blender. The worlds, characters and names are original. Sources for data, textures and photos are listed in each `assets/img/<name>/CREDITS.md`, fonts in `assets/fonts/FONTS.md`.

### How it fits together

- `index.html` holds every word on the page once (the sections marked "THE PAGE'S WORDS", and the case files in `CASES`), plus the map, the case-file pop-up and the universe switch. Without scripts it is a plain, readable page.
- Convergence has its own code: `assets/js/convergence.js`, `assets/js/cv-film.js`, `assets/css/convergence.css`.
- The other four share an engine (`assets/js/worlds.js`, `assets/js/film.js`, `assets/css/worlds.css`), and each adds its own `assets/js/w-<name>.js` and `assets/css/w-<name>.css`.
- The map is a 3D globe (`assets/js/globe.js`, NASA Blue Marble imagery) and falls back to a flat map where WebGL isn't available.
- **Lite mode** in the footer loads a quarter of the film frames. Reduced motion gets stills.
- `tools/WORLDS.md` explains how a world is built, and `tools/<name>/` holds the Blender scripts.

## Run Locally

Open `index.html` in a browser, or serve the folder with: python3 -m http.server 8000, then visit http://localhost:8000

## Links

- Live site: https://hawaii-nc.github.io/
- GitHub: https://github.com/hawaii-nc
- LinkedIn: https://www.linkedin.com/in/nathan-chong-378248346
