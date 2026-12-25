#!/usr/bin/env python3
"""thread.py: a hand that embroiders. Every mark is a stitch of silk, lit from the upper left, raised a little, with its own shadow.

After James Hunter Smart's crewel and Chinese silk painting (long-and-short stitch): colour changes from thread to thread, never inside one, and thread follows the form.

GOOD FOR  birds, cats, fur and feathers after a photograph; flowers, herbs, leaves; trees, water, shores, stones; cottages; big words; night.
SPOILS  glass, steel, straight machines, crowds, a face larger than 60 points, photographs with hard shadows, anything under 12 points. A picture sewn edge to edge tires: leave a third as bare linen or quiet sky, words there.

    from thread import *
    s = Sheet(390, 844, px=2, seed=3)
    s.sky(y1=430)
    s.cloud(190, 250, 170, 60, seed=4)
    s.hills(430, 90, seed=2)
    s.woods(0, 390, 434, 24)
    s.ground((428, 850))
    s.house(60, 520, 90, 'stone', arch=True)
    s.tree('birch', 300, 540, 170)
    s.stones(700, 850, (4, 13))
    s.reeds(300, 390, 720, 200)
    s.words('Morning', font('Young Serif'), 60, 195, 110, '#1d3f5c', 'middle')
    s.save('a.png')

Points, y down. px=1 to try (2 to 12 s), px=2 or 3 to finish. Sew from back to front. Angles in degrees, 0 = right, 90 = down. A colour is '#hex', a list from shade to light, or f(x, y) -> colours for arrays.

ANYTHING
Sheet(w, h, px, seed, night, cloth=[colours top to bottom], light=(-1, -1))
s.area(shape, colour, along, stitch, w, length, form, pad, flat, vary)   the thing that carries a picture. shape: points, ellipse(x, y, a, b, deg), box(x, y, w, h), band(points, widths), a mask (m, x, y, w). along: None = the form decides, degrees, 'rim', 'out', or f(x, y). stitch: 'long' fur, land, cloth; 'laid' calm rows; 'satin' small smooth things; 'seed' speckle; 'knots'. form 0..1 swells it, pad lifts it, flat=1 smooths it
s.line(points, width, colour, stitch)    'split', 'stem', 'cord', 'run', 'satin'; width may be a list
s.limb(points, w0, w1, colours)          trunk, rope, handle. s.bar(x0, y0, x1, y1, w, colour) frame, beam
s.after(photo, x, y, w, flip, tones=26, warm, lift, pop, along=[(x, y, degrees, reach)], fine=[(u, v, r)], foot=False)   a cut-out picture (cutout() in world.py). fine = the eye, in parts of the picture: always give it. warm=.7 takes a blue cast out of black fur
s.words(text, font, size, x, y, colour, 'left'|'middle'|'right')   y = base line; colour may be a list from top to bottom
s.person(figure(...))                    from people.py. s.knots(x, y, r, colour)
s.piece(draw, w, h)                      what moves: draw(t) on an empty sheet, gives RGBA with its shadow
s.mirror(draw, y, h)                     what stands on the water, given back below y
s.lamp(x, y, reach, colour, k)           night only, before what it falls on

THINGS
sky(colours, y0, y1, sewn, stars, quiet=(x0, y0, x1, y1))   cloud(x, y, w, h, 'heap'|'veil'|'bank')   moon(x, y, r, full)
hills(y, h, place=(lat, lon, from, to), ridges, colours, haze)   true fells with place: compass degrees
woods(x0, x1, y, h, kinds)   tree(kind, x, y, h, colours)   s.TREES holds the kinds: oak summer blossom birch poplar cypress spruce larch pine
water(shape, hor, colours, clear, glints)   asks what is sewn above hor: call it after that. ring(x, y, r)
ground(shape or (y0, y1), colours)   grass(x0, x1, y, h)   reeds(x0, x1, y, h, n)
stones(y0, y1, (small, large), light, skip)   stone('slate'|'quartz'|'granite'|'plain', x, y, r)   pebble(x, y, r, colour)
branch(points, w0, w1, colours, twigs, leaves, leafs) -> places   flower(x, y, r, petals, colour, heart, side)   bud(x, y, r, a)   leaf(x, y, a, length, breadth, colour)   tuft(x, y, r, colours)
plant('basil'|'rosemary'|'chives'|'thyme'|'mint'|'fern'|'geranium'|'lavender', x, y, h)
vessel(x, y, [(half width, height), ...], colour, handle, band_)   pot, cup, jug, lamp
wall(shape, 'stone'|'brick'|'board'|'clap'|'plaster'|'tile'|'thatch')   window(x, y, w, h)   house(x, y, w, wall, colour, roof, floors, arch, side)
bird(x, y, w, colours, 'perch'|'fly')   any small bird; for one species use after()

MEASURES  thread .8 to 1.4 points; faces .5; under .6 it is noise. Large words from 40 points, small from 14. 26 tones for an animal. 80,000 to 280,000 stitches, 12 to 33 s at px=2.

WHAT LOOKS WRONG, AND WHY
Speckled pale things: dark furrows between white threads. Use flat=.6 or bar().
A beard on every face: shade sewn upright. Skin is level, fine, flat, two tones close together.
A flower like a button: petals that touch. The dark gap makes the petal.
A purple cat: black fur mirrors the sky. warm=.7.
Glued-on animals: no feet. Sew legs first, longer than needed, the body over them.
Noise behind words: stars, twigs, clouds. Keep quiet= free.
Night as a dimmed day: give it a light. One lamp, one window, one moon are enough.
"""
