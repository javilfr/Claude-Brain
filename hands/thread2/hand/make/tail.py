

def sheet(folder, px=1):
    """everything in this file on one small sheet: the test"""
    os.makedirs(folder, exist_ok=True); s = Sheet(390, 844, px, seed=2); s.sky(y1=200); s.cloud(20, 80, 130, 44); s.cloud(170, 70, 130, 26, 'veil', seed=2); s.cloud(300, 60, 70, 5, 'bank'); s.moon(350, 28, 11, .4); s.hills(200, 60); s.woods(230, 390, 204, 18); s.ground((200, 262))
    for i, k in enumerate(s.TREES): s.tree(k, 22 + i * 43, 250, 66, seed=i + 1)
    s.house(16, 330, 48, arch=True); s.house(140, 330, 44, 'brick', floors=2, seed=2); s.house(260, 330, 44, 'clap', roof='#a8573f', seed=3)
    for i, k in enumerate(('basil', 'rosemary', 'chives', 'thyme', 'mint', 'fern', 'geranium', 'lavender')): s.vessel(26 + i * 48, 420, [(9, 0), (13, 20), (14, 22)], ['#c0683f', '#e8dcc4', '#4f7d86'][i % 3]); s.plant(k, 26 + i * 48, 400, 36, seed=i)
    s.vessel(30, 470, [(9, 0), (15, 7), (17, 26)], '#f1ead9', handle=(.3, .85), band_=[(.6, .72, '#3a6a8a')]); s.bird(100, 470, 56); s.bird(180, 455, 60, pose='fly')
    for i, (x, y, a) in enumerate(s.branch([(230, 470), (290, 450), (380, 440)], 5, 2, twigs=4, leaves=8, size=9)): s.flower(x, y, 8, 5, seed=i, side=.2) if i % 2 else s.bud(x, y, 2.6, a)
    s.water([(0, 490), (390, 490), (390, 560), (0, 560)], 490, glints=9); s.ring(200, 530, 24); s.mirror(lambda t: t.area(ellipse(320, 497, 26, 6), '#b8432f'), 503, 14); s.area(ellipse(320, 497, 26, 6), '#b8432f', 'rim', form=.6)
    s.stones(560, 640, (7, 12), grit=False); [s.stone(k, 60 + i * 92, 610, 34, seed=i + 1) for i, k in enumerate(('slate', 'quartz', 'granite', 'plain'))]; s.grass(0, 390, 652, 16); s.reeds(340, 385, 650, 120, 6)
    for i, k in enumerate(('long', 'laid', 'satin', 'seed', 'knots')): s.area(ellipse(40 + i * 60, 690, 24, 18), ['#1d3f5c', '#4f8d96', '#d9d3a8'], 20, k, form=.4)
    for i, k in enumerate(('split', 'stem', 'cord', 'run', 'satin')): s.line(curve([(318, 670 + i * 9), (350, 664 + i * 9), (382, 672 + i * 9)]), 2., '#8a3b2c', k)
    try:
        from people import figure
        s.person(figure('stand', 40, 836, 110)); s.person(figure('walk', 92, 836, 110, hair='bob', build='woman'))
    except ImportError: print('people.py is not beside this file: no person')
    s.words('Thread & silk', font('Young Serif'), 34, 136, 760, ['#33607f', '#1d3f5c']); s.words('Small words stay calm from 14 points.', font('Alegreya', 600), 14, 138, 784, '#2c4557')
    from PIL import Image; p = s.piece(lambda t: t.flower(20, 20, 15, 5, '#d8432f'), 40, 40); Image.fromarray(p).save(os.path.join(folder, 'thread-piece.png')); s.save(os.path.join(folder, 'thread-sheet.png'))
    n = Sheet(195, 200, px, night=True); n.lamp(70, 150, 60); n.sky(y1=130); n.house(40, 160, 60, arch=True); n.ground((150, 204)); n.save(os.path.join(folder, 'thread-night.png'))


if __name__ == '__main__': sheet(sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.expanduser('~'), '.cache', 'look', 'thread'))
