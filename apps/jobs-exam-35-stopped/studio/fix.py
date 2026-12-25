import json
c=json.load(open('site/data/credits.json'))[:-1]
c+=[dict(what='The map',by='© OpenStreetMap contributors, OpenMapTiles, OpenFreeMap; heights: Terrain Tiles (Mapzen, SRTM, GMTED2010, ETOPO1)',url='https://www.openstreetmap.org/copyright'),
 dict(what='The letters: Overlock',by='Dario Manuel Muhafara, SIL Open Font License',url='https://fonts.google.com/specimen/Overlock'),dict(what='Her handwriting: Delicious Handrawn',by='Agung Rohmat, SIL Open Font License',url='https://fonts.google.com/specimen/Delicious+Handrawn')]
c[-1]['by']='SIL Open Font License'
json.dump(c,open('site/data/credits.json','w'),ensure_ascii=False,indent=1)
p='site/js/views.js'; t=open(p).read(); t=t.replace("'Drawn after photographs and maps by:'","'Photographs, map and letters by:'"); open(p,'w').write(t)
p='.brain/project.json'; q=json.load(open(p)); q['project']['title']="Nora's Next Job"; q['family']='software'; q['stage']='build'; q['commands'].update(setup='',check_fast='node --test tests/*.mjs',check_full='bash tests/all.sh',run='node tools/build.mjs'); q['gates']=[dict(id='checks',kind='command',command='bash tests/all.sh')]; q['paths']['deliverables']=['site/']; json.dump(q,open(p,'w'),indent=2,ensure_ascii=False)
