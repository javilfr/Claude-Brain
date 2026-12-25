"""find.py: which drawn things of the finished programs stand by themselves: (s, x, y, size ...), using nothing but the hand and plain constants -> found.json"""
import ast, builtins, glob, json, os, sys
R='TRIALS/'; S='WORK/'
FILES={ 'closed':[R+'looks/exam-32-closed-studio-1-1798143635/studio/closed/two/make/things.py',R+'looks/exam-32-closed-studio-1-1798143635/studio/closed/three/make/things.py',R+'looks/exam-32-closed-studio-1-1798143635/studio/closed/three/make/extra.py',R+'looks/exam-32-closed-studio-1-1798143635/studio/closed/three/make/more.py',R+'looks/exam-32-closed-studio-1-1798143635/studio/closed/two/make/drawn.py',R+'looks/exam-32-closed-studio-1-1798143635/studio/closed/three/make/rides.py'],
 'jetty':[R+'looks/exam-35-jobs-studio-1-1798149788/tmproot/nora/first/make/scene.py',R+'looks/exam-35-jobs-studio-1-1798149788/tmproot/nora/views/make/things.py',R+'looks/exam-35-jobs-studio-1-1798149788/tmproot/nora/views/make/kit.py',R+'looks/exam-35-jobs-studio-1-1798149788/tmproot/nora/views/make/places2.py',R+'looks/exam-35-jobs-studio-1-1798149788/tmproot/nora/views/make/places.py'],
 'marsh':[R+'looks/exam-31-jobs-studio-1-1798133544/studio/nora/there/make/marsh.py',R+'looks/exam-31-jobs-studio-1-1798133544/studio/nora/towns/make/things.py',R+'looks/exam-31-jobs-studio-1-1798133544/studio/nora/views/make/grounds.py'],
 'beach':[R+'looks/exam-34-jobs-studio-1-1798149787/tmproot/nora/first/make/beach.py',R+'looks/exam-34-jobs-studio-1-1798149787/tmproot/nora/views/make/things.py'],
 'terrace':[R+'part/studio-part-1798152347-chat/user/archive/apps/plants/make/plants.py'],
 'cards':glob.glob(R+'looks/exam-32-cards-studio-1-1798143635/tmproot/cards/*/make/things.py')+glob.glob(R+'looks/exam-32-cards-studio-1-1798143635/tmproot/cards/two/*/things.py'),
 'cover':[S+'studio/one/make/things.py',S+'studio/one/make/wall.py',S+'studio/one/make/scene_.py'],
 'stones':glob.glob(S+'lab2/stones/**/make/*.py',recursive=True)[:12]}
API=set('area line after words person piece save child pull calm sky water wash figure people hand pose box oval curve tone ribbon mix rgb noise field Sheet join A G font held bent rounded'.split())|{'math','np','random','cv2','os','sys','json'}|set(dir(builtins))
out=[]; seen=set()
for app,fs in FILES.items():
    for f in fs:
        if not os.path.exists(f): continue
        src=open(f).read(); m=ast.parse(src); L=src.split('\n'); const={}; funcs={}
        for n in m.body:
            if isinstance(n,ast.Assign):
                for t in n.targets:
                    names=[t.id] if isinstance(t,ast.Name) else [e.id for e in t.elts if isinstance(e,ast.Name)] if isinstance(t,ast.Tuple) else []
                    try: ast.literal_eval(n.value); ok=True
                    except Exception: ok=False
                    for x in names: const[x]=(ok,'\n'.join(L[n.lineno-1:n.end_lineno]))
            elif isinstance(n,ast.FunctionDef): funcs[n.name]=n
        for name,n in funcs.items():
            a=[x.arg for x in n.args.args]
            if len(a)<4 or a[0] not in('s','b','t') or a[1:3]!=['x','y']: continue
            code='\n'.join(L[n.lineno-1:n.end_lineno]); bound=set(a)|{x.arg for x in n.args.kwonlyargs}|({n.args.kwarg.arg} if n.args.kwarg else set())
            for q in ast.walk(n):
                if isinstance(q,ast.Name) and isinstance(q.ctx,ast.Store): bound.add(q.id)
                elif isinstance(q,ast.arg): bound.add(q.arg)
                elif isinstance(q,ast.FunctionDef): bound.add(q.name)
            free={q.id for q in ast.walk(n) if isinstance(q,ast.Name) and isinstance(q.ctx,ast.Load)}-bound-API
            helpers={x for x in free if x in funcs}; consts={x for x in free if x in const}; other=free-helpers-consts
            key=(name,len(code))
            if key in seen: continue
            seen.add(key); out.append(dict(app=app,file=f,name=name,args=a[3:],chars=len(code),helpers=sorted(helpers),consts=sorted(consts),other=sorted(other),doc=(ast.get_docstring(n) or '')[:90],code=code,after='.after(' in code))
json.dump(out,open(S+'harvest/stock/found.json','w'),ensure_ascii=False,indent=0)
by={}
for o in out: by.setdefault(o['app'],[]).append(o)
for k,v in by.items(): print(k,len(v),' '.join(f"{o['name']}{'*' if o['after'] else ''}{'+' if o['helpers'] else ''}" for o in v)[:1500])
