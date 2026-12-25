"""place.json for the app: where things lie. Points of the screen; mm on the table, x right, y towards the player, 0,0 below the eye."""
import json; from phone import *
def spot(x,y,turn=0,scale=1.): p=E.at(x,y); return dict(point=[x,y],mm=[round(p[0],2),round(-p[1],2)],turn=-turn,scale=scale)
def grid(cx,cy,turn,w=54,h=86):
    """the squares of the pocket card: middle of the whole 28 x 10 grid on the table"""
    x0,x1,y0,y1=9.2,9.2+40.5,17.,17+28*2.2+3.2; X,V=E.at(cx,cy); lx,lv=(x0+x1)/2-w/2,h/2-(y0+y1)/2; t=math.radians(turn); return dict(mm=[round(X+lx*math.cos(t)-lv*math.sin(t),2),round(-(V+lx*math.sin(t)+lv*math.cos(t)),2)],size=[40.5,64.8],turn=-turn,cell=[4.05,2.2],rows=[10,8,10],gap=1.6)
d=dict(phone=dict(matrix=E.matrix().round(6).tolist(),note='css: matrix3d of this 3x3 on one table plane, 1 css px = 1 mm; a card is 63.5 x 88.9 mm times its scale; turn in degrees, clockwise as css rotate()',
 hole=spot(92,163,1.5,.885),up=spot(148,161,-1,.885),mine=[spot(163,381,2.2,.93),spot(214,367.5,-1.6,.93)],shoe=dict(spot(253,172,184,.82),face=[292,118]),rack=spot(70,-6,2,.86),bet=spot(195,651),stack=spot(330,752),
 red=dict(point=[195,614],size=[352,236]),grid=grid(92,806,3)))
json.dump(d,open(HERE+'/place.json','w'),indent=1); print(json.dumps(d['phone'])[:900])
for n in (d['phone']['hole'],d['phone']['mine'][1]):
    q=E.matrix()@np.array(n['mm']+[1]); print(q[:2]/q[2],n['point'])
