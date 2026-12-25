# One round of repairs on the pictures of Nora's Next Job

Read `/tmp/nora/brief.md` and `/tmp/nora/views.md` first (what it is and for whom). Everything is drawn by programs: `/tmp/nora/first/make` (first screen; `all.sh`, `compose.py`, `scene.py`) and `/tmp/nora/views/make` (the other views; `one.py <id> <form> [pixels]`, `views.py <view> <form>`, `kit.py`, `things.py`, `places.py`, `places2.py`, `all.sh`). How the page shows them today: `/tmp/nora/repair/*.png` (words set by the page; `…desk` is the computer). Two strangers looked at it and one used it on a phone and a computer. What follows is what stood in their way; how you solve it is yours. Keep the hand, the colours, the names of pieces and word places the page already uses; you may add new ones (tell their names and what they are for). The page is adapted by me, you touch nothing outside `/tmp/nora/first` and `/tmp/nora/views`.

## First screen (`first`, phone 390 x 844 and desk 1440 x 900, day and night)
1. Nora's face, her hands and the rear foot are stiff; hands do not really hold pencil and rule. She is who one looks at first.
2. The dark blots on the planks read as stains. They were meant as her wet boot prints and should be recognised at once, walking to where she kneels.
3. Letters, box and calendar do not lie in one perspective on the planks.
4. There is no way from here to the map (34 places on the coast): something belonging there that is seen as a map and can be tapped (piece `map`, state `rest`, word place `map`, on the phone at least 48 points high).
5. The box "Worth it" does not say which ones: word places for the names of the best two or three offices on or by its pegs (`best-1`, `best-2`, `best-3`; names up to 18 letters, at least 14 points on the phone).

## Map (`where`)
6. Phone: posts have no names and in Denmark they stand so close that a thumb takes the wrong one. The names of the towns must be readable, every town must be hit with a thumb (44 points), and the map ends in a straight line above a hatched strip. It may become longer than the screen or show the crowded coast larger; far Norway and England need little room. 30 towns, 34 jobs.
7. Computer: many posts stand far from their town, some of them on England or in the North Sea, with crossing lines. A job should stand where its town is; the crowded part (Denmark, Skåne, the Dutch and north German coast) needs a larger scale.

## Job pages (`job/<id>`, all 34, both forms)
8. The tree disc with rings and boards and the steps of the language stand there without a word: nobody knew they mean "6 years, they ask 5" and "German C1 asked, yours is native". Word places there: `years` (up to 26 letters, e.g. "they ask 5, you have 6") and `tongue` (up to 34 letters, e.g. "Danish B2 asked, you have B2").
9. The checklist of Lübeck has two boxes ticked though nothing is done: no ticks anywhere.
10. The line by train is equally long for 1 hour and for 27: its length should tell the hours, on one scale for all.
11. Below the place, pages feel like one template. For the jobs that are open and worth it, sent or in talks (18: worth 1–12 in `site/data/judged.json`, plus waterlinie, alster-plan, groenn-by, broen, kystnaer, studio-weide) one thing of its own, large, lying among the others, that belongs to that office, that place or her own note; where there is one already make it carry. Nothing invented about the job.
12. Potsdam (haus-der-gaerten), computer: the terraces are flat, and a harbour post stands in a garden.
13. At the foot of the page there is room for "Today" beside "All 34": word place `today`, for a thumb.

## A page for a job without a picture of its own (`job/new`, both forms, day and night)
He adds jobs by telling me; the page must be whole the same minute. Same world, same word places as the others, a stretch of that coast that is no particular town. What is drawn into the others must be pieces here: two marks on the pay scale (`low`, `high`, state `is`, with the bar between them if you can: `bar` in widths or drawn so that two ends suffice), the five days (`week`, states `0` to `5` for days at home), nothing about years, language, water or train that depends on the job. In its `pieces.json` say where 40 and 100 lie on the scale, for both forms.

## Four weeks and comparison
14. `weeks`: today and the coming Sunday do not weigh more than any other day; today's cell should be the one seen first.
15. `worth`, phone: under each name now stand signs for home, water and language, and the page wants to write the town and for the twelve best a short reason (up to 48 letters) too: the strip of sand is too narrow for it (146 points). Computer: the twelve best do not stand out from the rest; room for more air between them is welcome, the page may be taller than the screen.

Order: 1–7, 14, 15 and three job pages (marsk, stadt-luebeck-gruenflaechen, haus-der-gaerten) plus `new`, phone and desk by day, look at them yourself at full size, correct once. Then everything by day, then everything by night, with `all.sh` in the background, never more than three drawings at once (4 processors, 3 GB of memory free, 3 GB of disk free: delete your own intermediate files). Two pixels to a point as before, except the first screen on the phone: three.
Finish with a list: what changed, new names of pieces and word places, sizes of the views, what you left and why. Say when the days are all drawn by writing `/tmp/nora/views/days-done`, and the nights with `/tmp/nora/views/nights-done`; you may end your turn while the nights are drawn if they run by themselves (`setsid nohup`).
