"""pieces.json, credits.json, cells.json and PHONE_READY of the three views.  python3 notes.py"""
import json,os,sys
R='/tmp/cards/two/'
C,G='#fbf0d6','#f2bf4a'
NEXT={'card':'to the dealer’s ten cards','ten':'to the five signals of the hand'}
back={'says':'a charcoal plaque: Back to the table','over':1,'first':'rest'}
def word(view,ink=C,weight=500,align='left',lead=1.28,**forms):
    """x, baseline of the first line, width, size become x, top, width, size"""
    out={}
    for f,(x,y,w,z) in forms.items(): out[f]=[x if align=='left' else x-w,round(y-z*(.5+lead/2-.145),1),w,z]
    return dict(out,font='Besley',weight=weight,size=forms['phone'][3],colour=ink,align=align,lead=lead)
W={'card':dict(head=word('card',weight=800,phone=(20,652,350,19),desk=(984,276,420,32)),text=word('card',phone=(20,673,350,16),desk=(984,316,410,22)),rule=dict(word('card',ink=G,phone=(20,736,350,15),desk=(984,470,410,20)),style='italic'),
     deal=word('card',weight=700,phone=(20,783,180,15),desk=(984,566,300,21)),next=word('card',weight=600,align='right',phone=(374,805,200,15),desk=(1412,812,300,19))),
   'ten':dict(text=word('ten',phone=(20,708,350,16),desk=(968,44,450,19)),prev=word('ten',weight=600,phone=(20,797,170,15),desk=(1222,776,200,17)),next=dict(word('ten',weight=600,align='right',phone=(374,797,185,15),desk=(1422,806,200,17)))),
   'signals':dict(prev=word('signals',weight=600,phone=(20,1366,200,15),desk=(20,806,180,15)))}
N={2:'two of clubs',3:'three of diamonds',4:'four of spades',5:'five of hearts',6:'six of clubs',7:'seven of diamonds',8:'eight of spades',9:'nine of hearts',10:'ten of clubs',1:'ace of spades'}
b={int(k):round(v*100) for k,v in json.load(open('TRIALS/looks/exam-32-cards-studio-1-1798143635/user/cards/data/odds.json'))['bust'].items()}
P={'card':{'here':{'says':'a thin brass frame round the square under the finger','over':4,'first':'rest'},'tick':{'says':'a pencil tick: this one sits','over':2,'first':None},'ring':{'says':'a ring in red pencil: this one waits to come back','over':3,'first':None}},
   'ten':{'up-%d'%u:{'says':'the %s: the dealer breaks %d times in 100'%(N[u],b[u]),'over':2+i,'first':'lifted' if u==6 else 'rest'} for i,u in enumerate((2,3,4,5,6,7,8,9,10,1))},
   'signals':{'hand-'+n:{'says':s,'over':2+i,'first':'rest'} for i,(n,s) in enumerate((('hit','a finger taps the cloth behind the cards'),('stand','a flat hand waves above the cards'),('double','one finger beside the second bet'),('split','two fingers in a V beside the second bet'),('surrender','a finger draws a line across the cloth behind the bet')))}}
K={'card':{'phone':[60,700],'desk':[14,826]},'ten':{'phone':[60,700],'desk':[14,826]},'signals':{'phone':[60,700],'desk':[14,826]}}
CR=json.load(open('/tmp/cards/one/credits.json')) if os.path.exists('/tmp/cards/one/credits.json') else []
HAND=[{"what":"The hands: body, bones and skin (hand.py)","source":"https://github.com/makehumancommunity/mpfb2 and the MakeHuman system assets","author":"MakeHuman team","licence":"CC0 1.0","changed":"a man's targets, own poses, own light"},
 {"what":"The fine creases, knuckles and tendons on the back of the hands","source":"https://commons.wikimedia.org/wiki/File:Hand,_fingers_-_back.jpg","author":"Genusfotografen (Tomas Gunnarsson), Wikimedia Sverige","licence":"CC BY-SA 4.0","changed":"only its fine relief, laid over the drawn hand; name the author and the licence where the picture is public"}]
for v in P:
    os.makedirs(R+v+'/pieces',exist_ok=True); q={'keep':K[v],'back':back,**P[v],'words':W[v]}; json.dump(q,open(R+v+'/pieces/pieces.json','w'),ensure_ascii=False,indent=1); json.dump(CR+(HAND if v=='signals' else []),open(R+v+'/credits.json','w'),ensure_ascii=False,indent=1)
c={f:json.load(open(R+'try/cells-%s.json'%f)) for f in ('phone','desk')}; assert all(len(q)==280 for q in c.values()); json.dump(c,open(R+'card/cells.json','w'))
for v in P:
    for f in ('phone','desk'):
        d=R+v+'/pieces/'+f; need={n+'.rest.png' for n in P[v]}|{'back.rest.png'}|({n+'.lifted.png' for n in P[v]} if v=='ten' else set())
        ok=all(os.path.exists(R+v+q) for q in ('/%s.png'%f,'/ground/%s.png'%f)) and os.path.isdir(d) and need<=set(os.listdir(d)); print(v,f,'ready' if ok else 'not yet')
        if ok: open(R+v+'/%s_READY'%f.upper(),'w').close()
