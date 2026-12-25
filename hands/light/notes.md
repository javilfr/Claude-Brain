# Light: one lake in Blender, developed like a photograph

Wast Water, looking up the lake from its foot in low autumn light: Yewbarrow behind the pine, the head of the dale in the gap, the Screes on the right, everything set on true ground.

**Does well.** One light and one mirror for everything: the boathouse, the pine and the red jersey come back in the water without anybody drawing them, and the lake turns from mirror to window towards the feet by Fresnel's law alone. Stones: 36 ground shapes, 32,000 laid one by one into the lowest of a few places, nine colours of rock, pale when dry, dark at the water line. The name is really cut (V-section, 1,550 x 1,400 height field in slate), so the sun shades it as it shades the pebbles: words and world are one hand.

**Failed or only half good.**
- Heights are not to scale: the fells are 1.32 times too high and the view of them 1.25 times wider than the rest. True ones look like low hills on a phone. The boathouse (a real Lake District one) and the wood do not stand there, and the light favours the picture over the almanac.
- Cut-out photographs keep the light of their day. The larches and the boathouse agree with the sun; the skipper is a dark photograph whose clothes were recoloured, and his edge is a little hard at double size.
- The grass bank beside the boathouse is plain at double size, and the goosander sits flat on the water like the cut-out it is.
- It is a picture of the real, so some will call it a photograph. The slab, the set-out stones and the calm order carry the "made by hand".
- Flickr gives 1,024 pixels at most: no cut-out can stand larger than about a third of the screen.

**Computing.** Phone picture, 1170 x 2532, 18 samples and denoising: about 800 seconds in its quickest complete pass, on the shared machine (one to one and a half of four cores), up to 1,700 when it was full; pebbles, slab, fells and sky before that 60 to 90. The wide one was rendered at 0.6 of its size and enlarged, only the slab at full size. The whole attempt took over two hours instead of 45 minutes, most of it waiting for cores and at least five runs killed for memory.

**Keep.** world.py: pack_pebbles, carve, polar_terrain, sky_patch, caustics. scene.py: Mat, scatter, rock_material, water_material, card, reeds. key.py: key. bands.py whole. finish.py: develop.

**To know.**
- Order: tiles.py, key.py and cut.py, prep_cut.py, `world.py sky caus land slab peb` (dland, dpeb, dslab for the wide one), then run_rest.sh and run_join.sh. All places and sizes are in setting.py.
- 3 to 5 GB of memory for each run, and beside others such runs get killed. bands.py goes on where it stopped; LITE=1 halves it for parts where sky and fells are only mirrored.
- card() gives its own light: brightness is tied to the scene by EXPOSURE. Never light a photograph a second time.
- Low sun from behind the shoulder, 23 degrees high: from the side the Screes lay in shadow and the picture was dead.
- A lens with shift instead of a tilted camera, or the trees lean.
- cv2 here reads no EXR; Radiance HDR works.
- Sky: a 16k panorama (Poly Haven, CC0), mirrored so that its clouds are lit from the side of the sun. Colours of the fells take their pattern from Sentinel-2 (2016 mosaic, CC BY 4.0; later ones are non-commercial).
- Several photographs are CC BY-SA: whoever publishes the picture must name the authors (credits.json) and share it alike, or replace those cut-outs.
