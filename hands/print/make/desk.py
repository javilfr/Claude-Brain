import numpy as np
DESK=dict(w=1440,h=900,horizon=470,zenith=80,sky=(262,500),mirror=190,ground=590,ground_horizon=300,stone_size=.46,shallow=110,bank=(560,1445),
 shoreline=lambda x:722+62/(1+np.exp(-(x-620)/130))-34*np.clip((x-1080)/200,0,1)+4*np.sin(x/37)+2.5*np.sin(x/13),
 far=[('cloudL','cloud',1010,276,440,{}),('mt2','mt2',-14,110,1010,{'squash':.88}),('mt','margna',845,300,820,{'squash':.84}),('chaste','chaste',-30,330,660,{'squash':.88})],
 shore=[('t_spruceA','dark',640,475,190,{}),('t_birch','birch',716,475,150,{}),('t_arveA','dark',880,475,120,{}),('t_spruceA','dark',990,475,170,{'flip':True}),('t_larchD','larch',1060,478,150,{}),('hut','hut',735,494,112,{})],
 near=[('t_larchA','larch',1130,238,410,{}),('woman','woman',250,546,172,{}),('goos','goos',690,606,170,{}),('st_red','st_red',500,776,166,{}),('st_slate','st_slate',700,790,150,{'turn':-76}),('st_serp_r','st_serp',885,776,160,{'turn':14})],
 front=[],rings=[(520,640,66),(600,600,46),(668,570,32),(722,546,22),(764,528,14)],
 words=[dict(text='Stones',size=176,x=800,y=190,jitter=.7,facet=1.2),dict(text='Flick one low and flat.',size=30,x=812,y=238,facet=.12)])
