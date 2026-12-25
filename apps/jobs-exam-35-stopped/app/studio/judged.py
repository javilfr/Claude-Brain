import json
J={}
def j(id,company,worth,head,why,watch,step,**k): J[id]=dict(company=company,worth=worth,head=head,why=why,watch=watch,step=step,**k)
j('marsk','Marsk',1,"The one that has everything you asked for",
 ["Wetlands is the job itself, not a line in the advertisement.","Two days at home, a town with its own station, and your German is enough where your Danish is not.","They ask for field work and four years. You have the one, and six of the other."],
 "Ribe is small. Go there once before you say yes, on a grey day.","Write it while you still have a calm day, and lead with the field work.",water="wetlands",
 lang="da",send="Kære Marsk\n\nJeg er landskabsarkitekt i Bremen med seks års erfaring, og jeg søger stillingen som landskabsarkitekt med fokus på vådområder i Ribe. Jeg kender både feltarbejde og planteplaner, og vand er det, jeg helst vil arbejde med.\n\nJeg taler dansk på B2-niveau og har tysk som modersmål. Jeg vil gerne komme forbi og se marsken sammen med jer.\n\nVenlig hilsen\nNora")
j('blau-gruen-partner','Blau Grün Partner',2,"Rain gardens, and you keep your tram",
 ["Planning for rainwater is water work, in the town where you already live.","Three days at home is the most anybody on the list offers.","The pay starts 1,000 euros above yours, and nothing has to be moved."],
 "It is the comfortable one. Ask in the first talk how much is design and how much is calculation.","Write to them, and name the rain gardens in the first line.",water="rain gardens",
 lang="de",send="Guten Tag,\n\nDen Umgang mit Regenwasser zu planen, bevor es im Kanal verschwindet: Das ist die Arbeit, die ich machen möchte. Ich bin Landschaftsarchitektin mit sechs Jahren Berufserfahrung in Bremen; Pflanzpläne, HOAI und Vectorworks kenne ich gut.\n\nGern zeige ich Ihnen in einem Gespräch, wie ich arbeite.\n\nMit freundlichen Grüßen\nNora")
j('city-of-vejle','City of Vejle',3,"A town that plans for its weather",
 ["Two days at home, and the Danish they ask for is the Danish you have.","They want three years. You bring six, so you can ask for more than the lowest pay.","A public employer with climate work in the title."],
 "The advertisement does not say how much of it is water. Ask that first.","Write it before the one for Bolig Nord. Of the two it is the better.",
 lang="da",send="Kære Vejle Kommune\n\nJeg er landskabsarkitekt i Bremen med seks års erfaring og søger stillingen som landskabsarkitekt med fokus på klima. Jeg vil gerne arbejde med, hvordan en by lever med vand og vejr, og jeg kender både planteplaner og feltarbejde.\n\nJeg taler dansk på B2-niveau.\n\nVenlig hilsen\nNora")
j('stadtgruen-kiel','Stadtgrün Kiel',4,"The quiet good one by the sea",
 ["Two days at home, and a city that lies on the sea.","They ask for German and a driving licence. You have both.","Nothing in the list asks for something you would have to explain."],
 "The pay starts 1,000 euros below yours. Aim for the middle of the range.","Write it in German, plain and short. It is a city office.",
 lang="de",send="Sehr geehrte Damen und Herren,\n\nich bewerbe mich als Landschaftsarchitektin bei Stadtgrün Kiel. Seit sechs Jahren arbeite ich in Bremen in diesem Beruf und kenne Pflanzpläne, HOAI und die Arbeit im Gelände. Einen Führerschein habe ich.\n\nÜber eine Einladung zu einem Gespräch freue ich mich.\n\nMit freundlichen Grüßen\nNora")
j('nordhavn-studio','Nordhavn Studio',5,"The best paid, and you know somebody inside",
 ["The highest pay of all 34, and English is enough.","One day at home, which is what you asked for.","Mette works there. One line from her is worth more than a perfect letter."],
 "They ask for seven years and you have six. Mette can tell you whether they count.","Ask Mette before you write a word to the studio.",
 message=dict(to="Mette",**{"from":"2026-12-24"},by="2027-01-02",line="ask about the job",text="Hi Mette,\n\nNordhavn is looking for a senior landscape architect and I am thinking about it. They ask for seven years, I have six. Do they mean that strictly? And would you want to work there again?\n\nA short call would be lovely, whenever it suits you.\n\nNora"),later="Write now, with or without a word from Mette. Six years are enough to try.",lang="en",
 send="Dear Nordhavn Studio,\n\nI am a landscape architect in Bremen with six years of practice, and I would like to be your next senior landscape architect. You ask for seven years. I would be glad to show you what is in my six: planting plans, field work, Vectorworks and Rhino.\n\nMay I come and see you?\n\nKind regards,\nNora")
j('stadt-luebeck-gruenflaechen','Stadt Lübeck, Grünflächen',6,"Safe, near, 30 days off",
 ["Two days at home and pay that starts exactly at yours.","They ask for German and a driving licence. You have both.","Your own note says it: a city job, safe, 30 days off."],
 "The forms take longer than the letter. Begin with them.","Fill in the forms first, the letter is the short part.",forms=["Your degree certificate. They ask for a degree.","Your driving licence. They ask for that too.","Proof of German C1, if the forms want one. It is your first language.","Six years in Bremen, with dates, for the part about your work.","The letter. It is written, you only have to read it once more."],
 lang="de",send="Sehr geehrte Damen und Herren,\n\nhiermit bewerbe ich mich als Landschaftsarchitektin im Bereich Grünflächen. Ich habe sechs Jahre Berufserfahrung in Bremen, plane mit Vectorworks und nach HOAI und kenne die Arbeit im Gelände. Einen Führerschein habe ich.\n\nIch freue mich, wenn Sie mich zu einem Gespräch einladen.\n\nMit freundlichen Grüßen\nNora")
j('skov-studio','Skov Studio',7,"Forests instead of water",
 ["Two days at home and pay well above yours.","They ask for less Danish than you speak.","Three years wanted, six on your side."],
 "It is forest, not coast. Decide whether that is a no before you write.","Write it if forest can be your second love.",
 lang="da",send="Kære Skov Studio\n\nJeg er landskabsarkitekt i Bremen med seks års erfaring, og jeg vil gerne arbejde med skov hos jer i Odense. Planteplaner og feltarbejde kender jeg godt.\n\nJeg taler dansk på B2-niveau.\n\nVenlig hilsen\nNora")
j('polder-office','Polder Office',8,"Water all day, and English will do",
 ["Water is in the title.","One day at home, and nobody asks for Dutch.","Three years wanted, six on your side: that is your reason to ask for the upper half of the pay."],
 "The lowest pay is below what you earn. Do not accept less than 4,334 euros a month.","Write it in English and leave the pay for the talk.",water="water",
 lang="en",send="Dear Polder Office,\n\nI am a landscape architect in Bremen with six years of practice, and water is the part of the work I want to do every day. I know planting plans and field work, and I work with Vectorworks and Rhino.\n\nI would be glad to show you some of it.\n\nKind regards,\nNora")
j('fjord-falk','Fjord & Falk',9,"The people behind your harbour bath",
 ["Coastal parks, from the office that built the harbour bath you keep a photo of.","Danish, years and Vectorworks: you have all three.","The pay starts far above yours."],
 "Every day in the office. Ask for one at home in the first talk, not in the letter.","Begin the letter with the photo of the harbour bath. It is true and nobody else has it.",water="coastal parks",
 lang="da",send="Kære Fjord & Falk\n\nJeg har et billede af jeres havnebad, som jeg har gemt. Derfor skriver jeg.\n\nJeg er landskabsarkitekt i Bremen med seks års erfaring, tegner i Vectorworks og taler dansk på B2-niveau. Parker ved kysten er det, jeg helst vil lave.\n\nVenlig hilsen\nNora")
j('hav-hede','Hav & Hede',10,"Dunes, and far from everybody",
 ["Dunes: real coast, and your own exclamation mark.","German is enough, and the pay starts far above yours.","Four years wanted, six on your side."],
 "Office every day, and in your own words three hours by train from everybody you know. Say out loud whether you want that in February.","Sleep on the three hours first, then write.",water="dunes",
 lang="de",send="Guten Tag,\n\nich bin Landschaftsarchitektin in Bremen, seit sechs Jahren im Beruf, und möchte in den Dünen arbeiten. Pflanzpläne und die Arbeit im Gelände gehören zu dem, was ich kann. Deutsch ist meine Muttersprache, Dänisch spreche ich auf Niveau B2.\n\nGern komme ich nach Esbjerg.\n\nMit freundlichen Grüßen\nNora")
j('bolig-nord','Bolig Nord',11,"Solid, if the coast can wait",
 ["One day at home and pay well above yours.","The Danish they ask for is the Danish you have.","Three years wanted, six on your side."],
 "Housing, no word about water. It is the reasonable one, not the one you dream of.","Write it only when the one for Vejle has gone out.",
 lang="da",send="Kære Bolig Nord\n\nJeg er landskabsarkitekt i Bremen med seks års erfaring og søger stillingen i Aalborg. Jeg kender planteplaner og Vectorworks, og jeg vil gerne arbejde med de steder, folk går forbi hver dag.\n\nJeg taler dansk på B2-niveau.\n\nVenlig hilsen\nNora")
j('gruen-hoch-drei','Grün hoch Drei',12,"In your own street",
 ["Three days at home, and the other two in the street where you live.","They ask for three years and good German.","No move, no train, no new town."],
 "The pay starts 2,000 euros below yours, and there is no water in it. Name your number early.","A short letter is enough. You could carry it over.",
 lang="de",send="Guten Tag,\n\nich wohne in Ihrer Straße und bin Landschaftsarchitektin mit sechs Jahren Berufserfahrung. Pflanzpläne, HOAI und Vectorworks kenne ich gut.\n\nWenn Sie mögen, komme ich auf ein Gespräch vorbei.\n\nMit freundlichen Grüßen\nNora")
# perhaps
j('haus-der-gaerten','Haus der Gärten',20,"The one for your mother",
 ["You would tell your mother about it, and that counts.","Six years wanted, six on your side, and pay well above yours.","Your German is not a question here."],
 "Office every day, no water, and they want historic gardens. If you have none to show, it will be hard.","Look for one historic garden in your own work. If there is one, write.")
j('ooststroom','Ooststroom',21,"Good, if they can wait for your Dutch",
 ["Two days at home, and the middle of the pay is above yours.","Five years wanted, six on your side."],
 "They ask for Dutch B1 and you have A2. Green roofs, not water.","Ask in one line whether Dutch may follow within a year. Nijmegen allows it.")
j('studio-mol','Studio Mol',22,"Beautiful work, unsolved rent",
 ["Beautiful work, you say so yourself, and English is fine.","One day at home, four years wanted, six on your side."],
 "The pay starts below yours, in a city where you have no idea how to pay the rent.","Look at three rents first. That takes ten minutes and decides it.")
j('terra-nord','Terra Nord',23,"They pay the move",
 ["One day at home, your language, and they pay the move.","Two years wanted, so you would be the experienced one."],
 "The pay starts 5,000 euros below yours. Only the top of the range is a step up.","Write only if you would ask for 54,000 and mean it.")
j('tidewater-partners','Tidewater Partners',24,"The right coast, the wrong border",
 ["Coast, two days at home, and your English is enough."],
 "You would need a visa, they want somebody chartered, and the pay starts below yours.","Ask whether they pay for the visa. Without a yes, let it go.",water="coast")
# no
j('municipality-of-ghent','Municipality of Ghent',30,"The Dutch is out of reach",["Playgrounds and one day at home would be fine."],"They ask for Dutch C1 and you have A2. That is years, not weeks.","Let it go.")
j('parkwerk','Parkwerk',31,"Four days a week on site",["Good pay, and you liked that once."],"You wrote down that you do not want to be on site all week. This is four days of it, and none at home.","Let it go.")
j('freie-flaeche','Freie Fläche',32,"Competitions, so evenings",["Your language, and only two years wanted."],"Competitions are on your list of things you do not want, and even the top of the pay is below yours.","Let it go.")
j('groenbedrijf-zuid','Groenbedrijf Zuid',33,"Too little money, too much Dutch",["Two days at home."],"The pay starts 8,800 euros below yours, and they ask for Dutch B2.","Let it go without a bad conscience.")
j('bygd','Bygd',34,"Dark in winter. Very.",["One day at home, and villages are a good subject."],"They want Norwegian, the pay starts just below yours, and your own note says the rest.","Let it go.")
j('tuin-tijd','Tuin & Tijd',35,"A lovely job for somebody else",["One of the two on the list that live from old gardens."],"Historic gardens, Dutch B2, every day in the office, and the pay starts below yours.","Let it go.")
# moving
j('kystnaer','Kystnær',0,"Second talk. They want to see you again",
 ["Harbours, one day at home, and they take Danish as well as Norwegian.","Five years wanted, six on your side, and the pay starts above yours."],
 "Bergen is far from Bremen. Have one question about moving ready, so that they see you mean it.","Prepare three things: one harbour you admire, one drawing to share, one question for each of the three.",water="harbours",
 talk=dict(at="2026-12-29T10:00",line="by video, three people"))
j('studio-weide','Studio Weide',0,"First talk went well. Now the schoolyard",
 ["The first talk went well, and they are asking for work, not for papers.","HOAI, five years, German: you have all of it, and the pay starts above yours."],
 "Every day in the office, and Hamburg by train. Ask about one day at home when they make an offer, not before.","One sheet: where they run, where they sit, where the rain goes. They named no day, so ask for one.",
 sketch=dict(line="a sketch of a schoolyard"))
FIT=iter([1,2,3,4])
def sent(id,c,head,why,watch,step,on,**k): j(id,c,0,head,why,watch,step,sent=on,fit=next(FIT),**k)
sent('waterlinie','Waterlinie',"Sent, and read on the third",["Rivers, and two days at home: the closest to your wishes of those already sent.","Dutch B1 may follow within a year."],"The pay starts below yours. Read is not yet an answer.","Wait until it has closed, then ask once, kindly.","2026-12-01",water="rivers",lang="en",
 ask="Dear Waterlinie,\n\nOn 1 December I applied for the position as landscape architect for rivers. I am still very interested. Could you tell me when you expect to decide?\n\nKind regards,\nNora")
sent('alster-plan','Alster Plan',"Sent. Nothing to do but wait",["Three days at home, your language, and pay that starts above yours."],"No word about water in it.","Leave it alone until it has closed.","2026-12-14",lang="de",
 ask="Guten Tag,\n\nam 14. Dezember habe ich mich bei Ihnen als Landschaftsarchitektin beworben. Die Stelle interessiert mich weiterhin sehr. Können Sie mir sagen, wann Sie entscheiden?\n\nMit freundlichen Grüßen\nNora")
sent('groenn-by','Grønn By',"Sent. They may stumble over the language",["Two days at home, and pay that starts above yours."],"They ask for Norwegian or Swedish. Your Danish is close, but it is not what they wrote.","Ask once when it has closed, and offer to speak Danish.","2026-12-09",lang="da",
 ask="Kære Grønn By\n\nDen 9. december sendte jeg min ansøgning som landskabsarkitekt. Jeg er stadig meget interesseret. Kan I sige, hvornår I regner med at beslutte jer? Jeg taler gerne dansk med jer.\n\nVenlig hilsen\nNora")
sent('broen','Broen',"Sent, with the footbridge drawings",["Bridges and paths, and your drawings fit the subject."],"Even the top of the pay is below what you earn now, they want Swedish B1, and every day is in the office.","Ask once when it has closed. If they say no, it was not the one.","2026-12-12",lang="en",
 ask="Dear Broen,\n\nOn 12 December I sent you my application together with drawings of a footbridge. I am still interested. Could you tell me when you expect to decide?\n\nKind regards,\nNora")
# over
j('kante-landskab','Kante Landskab',0,"Closed on 23 December",["Your note says it pays less than you earn now. It does not: 38,000 kroner a month is about 61,000 euros a year."],"It was a junior post for up to two years of experience, so little is lost.","Look twice at Danish pay: it is given by the month.")
j('lindholm-ko','Lindholm & Ko',0,"Forgotten, and not a big loss",["Two days at home, in a city by the water."],"They wanted Swedish B2, and the pay started below yours.","Nothing to do. From now on the closing dates stand on your first screen.")
j('atelier-loop','Atelier Loop',0,"A no, on a Sunday",["The pay started below yours, and there was no water in it."],"A form letter says nothing about you.","Nothing to do here.")
j('fold','Fold',0,"A no, but they kept your portfolio",["Your work stays in their drawer, not in the bin."],"Competitions are on your list of things you do not want.","Nothing now. If they write, answer the same day.")
j('rand','Rand',0,"They stopped the project, not you",["Two talks: they were interested."],"The pay reached 50,400 euros at most, below yours.","Nothing now. One line in spring, in case the project comes back.",ended="the project was stopped")
json.dump(J,open(__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)), '../site/data/judged.json'),'w'),ensure_ascii=False,indent=1); print(len(J))
