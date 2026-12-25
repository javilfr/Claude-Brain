import json
b={"at":"2026-12-25T07:50","zone":"Europe/Berlin","full":True,"do":[{"wait":2500}]}
v={"home":{**b,"go":"#/","full":False}}
I=dict(weide='studio-weide',nord='nordhavn-studio',lue='stadt-luebeck-gruenflaechen',kyst='kystnaer',ghent='municipality-of-ghent',marsk='marsk',worth='worth',weeks='weeks',where='where',sans='haus-der-gaerten',fjord='fjord-falk',water='waterlinie',rand='rand')
for k,i in I.items(): v[k]={**b,"go":"#/"+i}; v[k+'desk']={**b,"go":"#/"+i,"wide":True,"full":False}; v[k+'night']={**b,"go":"#/"+i,"dark":True}
v['homedesk']={**v['home'],"wide":True}; v['call']={**v['home'],"at":"2026-12-29T07:50"}; v['homenight']={**v['home'],"dark":True}
v['letter']={**v['marsk'],"full":False,"do":[{"wait":2500},{"run":"document.querySelector('.draft').click()"},{"wait":600}]}
v['sources']={**v['where'],"full":False,"do":[{"wait":2500},{"run":"[...document.querySelectorAll('button.w')].find(b=>b.textContent==='Sources').click()"},{"wait":900}]}
json.dump(v,open('/tmp/nora/views.json','w'))
