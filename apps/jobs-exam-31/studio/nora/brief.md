# Brief: a page for Nora's job search

**His request, word for word:** "New project: a page for Nora's job search, the 34 jobs she saved are in data/jobs.json. In the morning she wants to see what to do today, and which ones are worth it and why, and each job gets its own page. When something changes I tell you here. It has to look like it was made for exactly this, full of detail but calm, and never vibe coded. Don't ask me anything, I open it on my phone when it's in main."

What he has said about looks before: far more detail in every part, calm as a whole, each area with a look of its own, true to the real thing it shows, never the generated look. Phone and computer each get a design of their own. It feels made by people; the first idea is questioned.

The data: TRIALS/looks/exam-31-jobs-studio-1-1798133544/user/jobs/data/jobs.json. Read all of it, her notes above all.

## Who looks
- Nora, landscape architect in Bremen, six years in the work. She wants water, coast or wetlands, a day or more at home, no less than 52,000 euros, a town with a train.
- **Phone:** upright in one hand, coffee in the other, about 7.40 in the last week of December, still dark outside (sunrise in Bremen 8.38), ten to thirty seconds. She wants first: what do I do today, for whom, until when. She would smile at something only her trade knows.
- **Computer:** evenings and Saturdays, sitting, minutes, while she writes the applications.
- He, who asked for it, opens it first on his phone, and judges it in two seconds.

## What is in the picture (choose at least ten that can truly be together)
1. A real place of her trade at the water: the salt marsh and tidal creeks at Ribe in the Danish Wadden Sea (55.33, 8.68, the dike, the Kammerslusen sluice), or the Weser in Bremen, or her own table with such a place on it.
2. What she does today, as a thing one taps: the **schoolyard sketch** Studio Weide in Hamburg wants by 28 December.
3. The **forms** for the city of Lübeck, due 27 December ("Forms, forms, forms").
4. The application for Grün hoch Drei, in her own street in Bremen, due 29 December.
5. How near the deadlines are, read off a real thing (a tide staff, pegs, a folding rule, whatever belongs there).
6. The **34 jobs** as 34 things of one kind, all different, those worth it known at a glance from the others: 26 open or running, 5 of them already sent or in talks; 3 refused, 1 missed.
7. The five that are out and unanswered or in talks: Oslo, Hamburg (Alster Plan), Malmö, Nijmegen, and Bergen with the talk on 29 December at 10:00 by video.
8. Tools of her trade as they are really used: triangular scale 1:200, tracing paper from the roll, a soft pencil, levelling staff, rubber boots, field book, planting plan.
9. What grows there: common reed (Phragmites), marram, sea lavender gone brown, salt-meadow grass, cotton grass; in winter colours that are still rich.
10. What lives there: barnacle geese by the thousand in winter, curlew, oystercatcher, a hare on the dike.
11. The footbridge she drew for Malmö; the harbour bath of Aarhus; the dunes at Esbjerg; the rain garden and the tram of Bremen; the red houses of Bryggen.
12. A regional train crossing flat land: she has no car.
13. Coffee, a lamp, a window, the hour.
14. Nora herself, doing something of her work, not posing. Nobody knows what she looks like: from behind, from above or only her hands.

**The name:** "Where next, Nora?"  **The line for today, on 24 December:** "Draw the schoolyard for Hamburg."  Under it or beside the things: "Then Lübeck's forms, by Sunday."

## What lives
- **It changes every day.** The picture needs places, still by nature, for real text: the line for today (up to 36 characters, in the largest type after the name) and up to three things to do, each with a line of up to 34 characters ("Send Lübeck the forms") and a small one of up to 40 ("due Sunday 27 December, 3 days left"). They must be read without zoom: 19 points and 14 points at least. In the picture you hand in, those lines stand there as for 24 December:
  1. Draw the schoolyard / Studio Weide, Hamburg, due Monday
  2. Send the forms / Stadt Lübeck, due Sunday
  3. Finish the letter / Grün hoch Drei, Bremen, due Tuesday
- Each of the three is one thing to tap. The things they stand on must not depend on a certain job: tomorrow another one stands there.
- Two more things to tap, each a thing in the picture with a plain word on it or by it: **"Worth it"** (leads to the jobs in order, with reasons) and **"All 34"** (where they are, on the map).
- Something shows how near the next deadline is.

## The other views (later, not now; so that you know where the picture leads)
- **Worth it, and why:** all open jobs side by side on one true scale: pay in euros against her 52,000, days at home, water or none. Strongest: Marsk in Ribe (wetlands, 2 days home, about 74,000 to 85,000, Danish or German), Blau Grün Partner in Bremen (rain gardens, 3 days home, 53,000 to 62,000), City of Vejle, Stadt Lübeck, Stadtgrün Kiel.
- **All 34 on the map:** Edinburgh to Berlin, Ghent to Trondheim, from Bremen by train.
- **The next four weeks:** the deadlines, day by day.
- **One job, 34 times:** each stands in its own real town, drawn from its real plan with its own water.

## Facts and photographs
Pay in euros is worked out with the rates in the file, months times twelve. Nothing else about Nora, the firms or their houses is known: invent none of it (no portraits, no logos, no quotes).
Sheets: /tmp/nora/ph/a/sheet-1.jpg (marsh 1-4, Bryggen 5-6, geese 7-9; best 1 and 8), /tmp/nora/ph/b/sheet-1.jpg (drawing board 1-3, reed 4-7, marram 8-11, sea lavender 12-15; best 3, 6, 9, 14). Commons answers slowly today (429): search the web once and give the pages to photos.js.
`node LOOK/town.js "55.3283,8.7620" <out> '{"wide":1600,"quick":true}'` draws the real Ribe in 19 seconds, `map.py` the whole region in 14; both work here. The machine has four cores and two colleagues work on it too: never more than one heavy process of yours at a time, and tries with px=1.
