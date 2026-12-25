"""fn_static.py: which functions of the brain's own programs can be reached from a command, a hook or a tool's own start; tests do not count as users"""
import ast, os, re, json, collections, sys
W='WORK/wt-studio/'
py=[]; js=[]
for r,d,f in os.walk(W):
    d[:]=[x for x in d if x not in ('.git','node_modules','__pycache__')]
    for n in f:
        p=os.path.join(r,n)[len(W):]
        if p.startswith(('tests/','evals/','learning/','stats/','docs/')) : continue
        if n.endswith('.py') or p in ('bin/brain',) : py.append(p)
        elif n.endswith('.js'): js.append(p)
defs={}; refs=collections.defaultdict(set); mod=collections.defaultdict(set); size={}
class V(ast.NodeVisitor):
    def __init__(s,f): s.f=f; s.st=[]
    def fn(s,n):
        q='.'.join([*s.st,n.name]); k=(s.f,q); defs[k]=n.lineno; size[k]=(n.end_lineno or n.lineno)-n.lineno+1
        for x in n.decorator_list+n.args.defaults+[y for y in n.args.kw_defaults if y]: s.names(x, s.key())
        s.st.append(n.name); 
        for b in n.body: s.visit(b)
        s.st.pop()
    visit_FunctionDef=visit_AsyncFunctionDef=fn
    def visit_ClassDef(s,n): s.st.append(n.name); [s.visit(b) for b in n.body]; s.st.pop()
    def key(s): return (s.f,'.'.join(s.st)) if s.st else None
    def names(s,x,k):
        for y in ast.walk(x):
            nm = y.id if isinstance(y,ast.Name) else y.attr if isinstance(y,ast.Attribute) else y.value if isinstance(y,ast.Constant) and isinstance(y.value,str) and re.fullmatch(r'\w+',y.value) else None
            if nm: (refs[k] if k else mod[s.f]).add(nm)
    def generic_visit(s,n):
        k=s.key()
        nm = n.id if isinstance(n,ast.Name) else n.attr if isinstance(n,ast.Attribute) else n.value if isinstance(n,ast.Constant) and isinstance(n.value,str) and re.fullmatch(r'\w+',n.value) else None
        if nm: (refs[k] if k else mod[s.f]).add(nm)
        super().generic_visit(n)
for f in py:
    try: V(f).visit(ast.parse(open(W+f).read()))
    except SyntaxError as e: print('no parse',f,e)
by=collections.defaultdict(list)
for (f,q) in defs: by[q.split('.')[-1]].append((f,q))
# start: module level of everything (imported or started), then follow names; nested functions belong to their parent
todo=[k for f in py for n in mod[f] for k in by.get(n,[])]; seen=set()
while todo:
    k=todo.pop()
    if k in seen: continue
    seen.add(k)
    for n in refs[k]: todo+= [x for x in by.get(n,[]) if x not in seen]
dead=[k for k in defs if k not in seen and not k[1].split('.')[-1].startswith('__')]
print('python functions',len(defs),'never reached',len(dead),'lines',sum(size[k] for k in dead))
for k in sorted(dead): print('  ',k[0]+':'+str(defs[k]),k[1],size[k],'lines')
# js: a name used nowhere but where it is defined (all js of the kit and texts that call a file)
print('js files',len(js)); alltxt={f:open(W+f,errors='replace').read() for f in js if os.path.getsize(W+f)<200000}; n=0; CNT=collections.Counter(x for t in alltxt.values() for x in re.findall(r'[A-Za-z_$][\w$]*',t))
for f,t in alltxt.items():
    for m in re.finditer(r'(?:^|\n|;)\s*(?:async\s+)?(?:function\s+([A-Za-z_$][\w$]*)|(?:const|let)\s+([A-Za-z_$][\w$]*)\s*=\s*(?:async\s*)?(?:\([^)]*\)|[A-Za-z_$][\w$]*)\s*=>)',t):
        nm=m.group(1) or m.group(2); n+=1
        c=CNT[nm]
        if c<2: print('   js unused',f,nm)
print('js functions',n)
# files nobody names
W2=collections.Counter()
for r,d,f in os.walk(W):
    d[:]=[x for x in d if x not in ('.git','node_modules','__pycache__','stats','learning')]
    for x in f:
        if x.endswith(('.py','.js','.md','.json','.sh','.txt','.yml')) or x=='brain':
            q=os.path.join(r,x)
            if os.path.getsize(q)<400000: W2.update(set(re.findall(r'[\w-]+(?:\.[a-z]{2,4})?',open(q,errors='replace').read())))
for f in py+js:
    b=os.path.basename(f); s=b.rsplit('.',1)[0]
    if W2[b]+W2[s]<2: print('   file nobody names',f,W2[b],W2[s])
