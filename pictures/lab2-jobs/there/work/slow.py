import subprocess,time,os,json
UA='Mozilla/5.0 (compatible; reference sheet)'
T='https://upload.wikimedia.org/wikipedia/commons/thumb/'
C=json.load(open('work/ref/geese/credits.json'))
want=[]
def th(u,w):
    u=u.split('?')[0]; p=u.split('/commons/')[1]; return T+p+f'/{w}px-'+p.split('/')[-1]
want+= [('g00.jpg',th(C['00']['picture'],1920)),('g05.jpg',th(C['05']['picture'],1920)),('g04.jpg',th(C['04']['picture'],1280)),('g06.jpg',th(C['06']['picture'],1280))]
want+=[(n+'.html','https://commons.wikimedia.org/wiki/Category:'+c) for n,c in (('ribe','Ribe_Domkirke'),('bryg','Bryggen_(Bergen)'),('bryg2','Bryggen_in_Bergen'),('easel','Plein_air_painters'),('easel2','People_painting'),('easel3','Painters_at_work'),('lint','Sydtrafik'),('lint2','Alstom_Coradia_LINT_in_Denmark'),('ribest','Ribe_Station'),('ravi','Eric_Ravilious'),('stool','Artists_sketching'))]
t0=time.time();miss={}
while want and time.time()-t0<5400:
    n,u=want.pop(0)
    r=subprocess.run(['curl','-gsSL','-m','60','-A',UA,'-o','work/full/'+n+'.part','-w','%{http_code}',u],capture_output=True,text=True).stdout
    if r=='200': os.replace('work/full/'+n+'.part','work/full/'+n);print(n,'ok',flush=True)
    elif r in('404','400'): print(n,r,flush=True)
    else: miss[n]=miss.get(n,0)+1; want.append((n,u))
    time.sleep(9)
print('end',miss)
