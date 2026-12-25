s=open('/tmp/nora/mk.py').read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a); s=s.replace(a,b)
# 12-14: only what the list says
r("jeg søger stillingen med vådområder i Ribe. Feltarbejde og planteplaner er en fast del af mit arbejde, og vand er det, jeg helst vil arbejde med.","jeg søger stillingen som landskabsarkitekt med fokus på vådområder i Ribe. Jeg kender både feltarbejde og planteplaner, og vand er det, jeg helst vil arbejde med.")
r("mit Pflanzplänen, HOAI und regelmäßiger Arbeit draußen.","und kenne Pflanzpläne, HOAI und die Arbeit im Gelände.") if "mit Pflanzplänen, HOAI und regelmäßiger Arbeit draußen." in s else None
r("Seit sechs Jahren arbeite ich in Bremen in diesem Beruf, und kenne","Seit sechs Jahren arbeite ich in Bremen in diesem Beruf und kenne")
r("plane mit Vectorworks und nach HOAI und bin auch gern draußen auf der Fläche.","plane mit Vectorworks und nach HOAI und kenne die Arbeit im Gelände.")
r("I draw planting plans in Vectorworks, model in Rhino and like being out in the field.","I know planting plans and field work, and I work with Vectorworks and Rhino.")
r("søger stillingen med klima. Jeg vil gerne arbejde med, hvordan en by lever med vand og vejr, og jeg er vant til både planteplaner og feltarbejde.","søger stillingen som landskabsarkitekt med fokus på klima. Jeg vil gerne arbejde med, hvordan en by lever med vand og vejr, og jeg kender både planteplaner og feltarbejde.")
r("Regenwasser zu planen, bevor es in den Kanal läuft, ist die Arbeit, die ich machen möchte.","Den Umgang mit Regenwasser zu planen, bevor es im Kanal verschwindet: Das ist die Arbeit, die ich machen möchte.")
r("Dänisch spreche ich auf dem Niveau B2","Dänisch spreche ich auf Niveau B2")
r("Pflanzpläne, HOAI und Vectorworks gehören zu meinem Alltag.","Pflanzpläne, HOAI und Vectorworks kenne ich gut.")
r("Pflanzpläne, HOAI und Vectorworks sind mein Alltag.","Pflanzpläne, HOAI und Vectorworks kenne ich gut.")
r("Jeg er vant til planteplaner og til at tegne i Vectorworks","Jeg kender planteplaner og Vectorworks")
r("Somebody there wants to find you again.","Your work stays in their drawer, not in the bin.")
r('"A garden historian\'s desk, in a green town."','"One of the two on the list that live from old gardens."')
r("Office every day, and three hours by train from everybody you know. Say out loud","Office every day, and in your own words three hours by train from everybody you know. Say out loud")
# 11: no dates in sentences
r("Send it before New Year, the desk there closes the list on 5 January.","Write it before the one for Bolig Nord. Of the two it is the better.")
r("Write it only when Vejle has gone out: both close on the same day.","Write it only when the one for Vejle has gone out.")
# 5: the sketch has no day
r(" The 28th is when their advertisement closes; no other day was named."," They named no day, so ask for one.")
r('sketch=dict(by="2026-12-28",line="a sketch of a schoolyard")','sketch=dict(line="a sketch of a schoolyard")')
# 8: Nordhavn has a letter too
r('''line="ask about the job"),lang="en",
 send="Hi Mette,''','''line="ask about the job",text="Hi Mette,''')
r('''whenever it suits you.\\n\\nNora",sendTo="Mette")''','''whenever it suits you.\\n\\nNora"),later="Write now, with or without a word from Mette. Six years are enough to try.",lang="en",
 send="Dear Nordhavn Studio,\\n\\nI am a landscape architect in Bremen with six years of practice, and I would like to be your next senior landscape architect. You ask for seven years. I would be glad to show you what is in my six: planting plans, field work, and projects drawn in Vectorworks and Rhino.\\n\\nMay I come and see you?\\n\\nKind regards,\\nNora")''')
r("and projects drawn in Vectorworks and Rhino","Vectorworks and Rhino")
# 6: the question after sending is a text of its own
import re
a=s.index("def sent("); b=s.index("# over"); s=s[:a]+s[a:b].replace(' send="',' ask="')+s[b:]
s=s.replace('def sent(id,c,head,why,watch,step,on,**k): j(id,c,0,head,why,watch,step,sent=on,**k)','FIT=iter([1,2,3,4])\ndef sent(id,c,head,why,watch,step,on,**k): j(id,c,0,head,why,watch,step,sent=on,fit=next(FIT),**k)')
s=s.replace("site/data/judged.json","TRIALS/looks/exam-35-jobs-studio-1-1798149788/user/jobs/site/data/judged.json")
open('/tmp/nora/mk.py','w').write(s)
