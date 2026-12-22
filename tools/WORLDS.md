# Building a world

Each world is a film-led page: a rendered camera move scrubbed by scroll, then the portfolio in a layout made for that world.
`assets/js/worlds.js` is the engine (read its header first), `assets/css/worlds.css` the shared base, `assets/js/film.js` the player.
Convergence (`assets/js/convergence.js`, `assets/css/convergence.css`, `assets/img/converge/`) is the finished reference for quality.

## The bar
Nathan's words: the old pages looked "like a student hand painted it" in "MS Paint". He rejected two earlier versions of Convergence because
the images were not high-res or cinematic enough, the lighting felt wrong, and there was no feeling in it. What passed: real geometry,
one clear light source, atmosphere with depth, a film grade, a slow confident camera, one idea per shot.
- Judge your own frames at full size and at 100% crop, next to real film stills in your memory. If it reads as a game from 2010, clay, plastic or a tech demo, it fails.
- Spend the effort on light, materials, scale cues and composition before adding more objects.
- Leave a calm area for the name and tagline in the opening frame. Text must stay readable over every frame it sits on.

## Original work only
No existing characters, costumes, ships, creatures, logos, game textures, UI, fonts, music or scenes from any film, game, show or comic, and no
lightly altered versions of them. The worlds have their own names, shapes and colours. Real places, public-domain and openly licensed data are fine.
Allowed sources: CC0 (Poly Haven, ambientCG), NASA, city open data, OFL fonts. List every source in `assets/img/<id>/CREDITS.md`.

## Render method that worked
- Full Blender download from download.blender.org (the pip `bpy` wheel lacks OSL). Headless Cycles on 4 CPU cores, low samples plus OpenImageDenoise with albedo and normal passes. Keep Blender, downloads and raw renders out of the repo.
- Look first: test stills at low resolution for the opening, middle and end, fix light and framing, then a low-res pass of the whole move, then final frames.
- Budget: about 41 rendered key frames per format at 1920x1080 and 900x1600, about 90 s each, then in-between frames from depth and motion to about 81. Interpolation ghosts on thin edges and fast movers, so check at 4x zoom, and render more real frames if it shows.
- Make the render script resumable (skip finished frames) and run it in the background. Do not run heavy tests beside it.
- Grade in a compositing pass (mist from depth, bloom, shafts, grain, colour), not only in the 3D scene.
- WebP, about 150-250 KB per wide frame. Whole wide set under 20 MB, tall set under 14 MB.

## What to deliver
- `assets/img/<id>/film/d/NNN.webp` (1920x1080) and `film/p/NNN.webp` (900x1600, framed for tall, not cropped)
- `assets/img/<id>/switch.webp` (1600 wide, the opening shot), section images, `CREDITS.md`
- `assets/js/w-<id>.js` and `assets/css/w-<id>.css`: hero copy, sections for work, projects and contact, menu tile (`.sm-<id>`), light touches of live overlay
- fonts in `assets/fonts/` (OFL, woff2, add to `FONTS.md`), scene scripts in `tools/<id>/`
- `review/<id>/`: `opening.jpg`, `middle.jpg`, `end.jpg`, `page.jpg` (full page), `desktop.mp4` and `phone.mp4` (scrolling the whole page, H.264, under 25 MB each). This folder is for review and is not merged.

Only touch your own world's files. If the engine, `worlds.css` or `index.html` needs a change, make it work around in your own files and report it.
Keep all of Nathan's text, facts, links and project photos as they are; never invent achievements. No pixel strips, stickers or sound-effect words.

## Checks before you call it done
1440x900, 1920x1080, 820x1180, 390x844 and 360x640: no sideways scroll, no overlapping text, nothing blank. No console errors. Keyboard focus visible.
Lite mode (`?theme=<id>` then the footer button) and `prefers-reduced-motion` both work. Case files open and are readable. Switching to and from the other universes works.
