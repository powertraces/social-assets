# PowerTraces social assets

Images used in PowerTraces social media posts.

- `linkedin/<date of the week's Sunday>/` holds that week's LinkedIn images.
- `blog/<post slug>/cover.png` holds the cover image of that PowerTraces blog post (1920x800).
- `tools/render_brand.py` renders 1200x1200 post images in the PowerTraces brand: blue `#2350F5`, cream `#FFF6E5`, yellow `#FFC94A`, coral `#FF6F59`, Familjen Grotesk for headlines and JetBrains Mono for code, with the logo from `powertraces/powertraces` `assets/`. Edit the `P` dictionary and run `python3 tools/render_brand.py <out dir>` (needs Playwright and Chrome).
- `tools/fonts/` holds the fonts and their OFL licences.
- `tools/video3d_example.py` renders a short branded video (1080x1080, 30 fps) with original 3D characters from `tools/chars3d.js` (WebGL, drawn frame by frame, walk cycle, moods). Copy it for new videos. An 18 s video takes about 3 minutes to render.
