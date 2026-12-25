"""place.json and pieces/pieces.json for both views"""
import json,sys; sys.path.insert(0,'/tmp/cards/one/make')
import phone as p, desk as d, flat, math
from base import HERE
def spot(E,x,y,turn=0,scale=1.): X,V=E.at(x,y); return dict(point=[round(x,1),round(y,1)],mm=[round(X,2),round(-V,2)],turn=-turn,scale=scale)
def grid(V):
    x,y,turn,s=(tuple(V.GRID)+(1.,))[:4]; X0,V0=V.E.at(x,y); t=math.radians(turn); out=[]; k=s
    def on(cx,cy): a,b=(cx-flat.CARDW/2)*k,(flat.CARDH/2-cy)*k; X,W=X0+a*math.cos(t)-b*math.sin(t),V0+a*math.sin(t)+b*math.cos(t); u,w=V.E.see(X,W); return dict(mm=[round(X,2),round(-W,2)],point=[round(u,1),round(w,1)])
    for name,tab,x0 in flat.BLOCKS: out.append(dict(block=name.lower(),rows=list(tab),cols='2 3 4 5 6 7 8 9 10 A'.split(),middle=on(x0+5*flat.CW,flat.TOP+len(tab)*flat.CH/2),size=[round(10*flat.CW*k,2),round(len(tab)*flat.CH*k,2)],cell=[round(flat.CW*k,3),round(flat.CH*k,3)]))
    return dict(card=dict(**on(flat.CARDW/2,flat.CARDH/2),size=[flat.CARDW*k,flat.CARDH*k]),turn=-turn,blocks=out,count=on(3.4,5.4),note='three blocks beside each other, 10+8+10 rows of 10; size and cell in mm of the table; leave .07 of the cell for the ruled line; count = left edge and middle of its line')
def lip(V):
    x,y,turn,s=V.SHOE; X,W=V.E.at(x,y); t=math.radians(turn); u=(22+7)/2*s; q=V.E.see(X+u*math.cos(t),W+u*math.sin(t),16.5*s); return [round(q[0],1),round(q[1],1)]
def mouth(V):
    x,y,turn,s=V.SHOE; X,W=V.E.at(x,y); t=math.radians(turn); u=2*s; q=V.E.see(X+u*math.cos(t),W+u*math.sin(t),30*s); return dict(point=[round(q[0],1),round(q[1],1)],turn=-(turn+90),scale=s,note='the next card leaves here, over the lip; its own top edge points away from the player')
def ans(V):
    o={}
    for n,q in V.ANS.items(): X,W,tu=V.onarc(*q['at']); u=V.E.see(X,W); o[n]=dict(point=[round(u[0],1),round(u[1],1)],mm=[round(X,2),round(-W,2)],size=[q['w'],q['h']],turn=round(-tu,2))
    return o
place=dict(inks=flat.INKS)
place['phone']=dict(matrix=p.E.matrix().round(7).tolist(),hole=spot(p.E,92,168,1.5,.78),up=spot(p.E,142,166.5,-1,.78),mine=[spot(p.E,163,380,2.2,.93),spot(p.E,214,367,-1.6,.93)],shoe=mouth(p),lip=lip(p),rack=spot(p.E,*p.RACK),bet=spot(p.E,*p.BET),stack=spot(p.E,*p.STACK),red=dict(point=[195,612],size=[352,236],file='red.png'),answers=ans(p),grid=grid(p),band=[20,466,370,528])
place['desk']=dict(matrix=d.E.matrix().round(7).tolist(),hole=spot(d.E,*d.HOLE),up=spot(d.E,*d.UP),mine=[spot(d.E,*m) for m in d.MINE],shoe=mouth(d),lip=lip(d),rack=spot(d.E,*d.RACK),bet=spot(d.E,*d.BET),stack=spot(d.E,*d.STACK),red=dict(point=[1126,506],size=[420,260],file='red-desk.png'),answers=ans(d),grid=grid(d),band=[916,446,1336,592],wide=640,**{'from':275},dealer=dict(wide=500,**{'from':590}))
place['note']='matrix: 3x3 from the table (mm, x right, y towards the player, 0,0 straight below the eye) to points of the screen. A card is 63.5 x 88.9 mm times its scale; turn in degrees, clockwise, as css rotate(). In css: put a table plane of 1px = 1mm at 0,0 and give it matrix3d(a,d,0,g, b,e,0,h, 0,0,1,0, c,f,0,1) of [[a,b,c],[d,e,f],[g,h,1]].'
json.dump(place,open(HERE+'/place.json','w'),indent=1)
says=dict(hit='a green plaque on its printed place: Hit, one more card',stand='a red plaque: Stand, no more cards',double='a gold plaque: Double the bet for one card',split='two printed card places, a blue plaque on them when two cards are alike: Split',surrender='a violet plaque: Surrender, half the bet comes back',bet='my bet in its ring',stack='my run: one chip more for each right answer in a row',rack='the discard rack, fuller with every hand played',cuts='the hands that were wrong stand up out of the shoe and wait to be dealt again',chart='the pocket strategy card: opens the whole chart')
first=dict(hit='ready',stand='ready',double='ready',split='asleep',surrender='ready',bet='1',stack='4',rack='3',cuts='3',chart='rest'); over=dict(chart=1,rack=2,cuts=3,stack=3,bet=4,hit=3,stand=3,double=3,split=3,surrender=3)
P=dict(keep=dict(phone=[50,700],desk=[56,846]),lean=dict(phone=place['phone']['matrix'],desk=place['desk']['matrix'],note='every flat card lies in this one plane'))
for n in says: P[n]=dict(says=says[n],over=over[n],first=first[n])
q=place
P['words']=dict(
 line=dict(phone=[20,86,208],desk=[56,124,420],font='Besley',weight=500,size=13.5,desksize=20,colour='#f6ead0',align='left',most=34),
 say=dict(phone=[20,466,350],desk=[916,446,420],font='Besley',weight=600,size=19,desksize=28,colour='#f6ead0',align='center',deskalign='left',reason=dict(font='Besley',weight=500,size=15,desksize=18,lead=1.32)),
 count=dict(phone=[round(q['phone']['grid']['count']['point'][0],1),round(q['phone']['grid']['count']['point'][1]-8,1),112],desk=[round(q['desk']['grid']['count']['point'][0],1),round(q['desk']['grid']['count']['point'][1]-11,1),190],font='Besley',weight=700,style='italic',size=10.2,desksize=14.6,colour='#a3301f',align='left',turn=[p.GRID[2]*-1,d.GRID[2]*-1]),
 owed=dict(phone=[round(q['phone']['lip'][0]-68,1),round(q['phone']['lip'][1]-9,1),136],desk=[round(q['desk']['lip'][0]-90,1),round(q['desk']['lip'][1]-12,1),180],font='Besley',weight=700,size=14.4,desksize=19,colour='#fbf0d6',align='center',most=14),
 red=dict(font='Besley',weight=800,size=26,desksize=30,colour='#fff3da',reason=dict(weight=500,size=17,desksize=19,lead=1.35),inset=[22,20]))
import os; os.makedirs(HERE+'/pieces',exist_ok=True); json.dump(P,open(HERE+'/pieces/pieces.json','w'),indent=1)
print(place['phone']['lip'],place['desk']['lip'],place['phone']['grid']['blocks'][0]['middle'],place['desk']['grid']['count'])
