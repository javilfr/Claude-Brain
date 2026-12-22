"""Sizing and model routing: `brain route`.

Three pieces, each the cheapest method that is exact enough
(docs/research/04-algorithms.md sections 1.2, 2.1, 2.2):

- ``classify``: deterministic rules that size a request (0 answer, 1 small
  task, 2 project, 3 programme) and name its family and task class. Over-process
  is the main waste, so the rules lean low: a question or a small edit is
  never sized 2 or 3, and a doubt between two sizes resolves to the smaller.
- ``suggest``: the model and effort for a role, delegated to
  ``engine/mlearn.suggest_arm`` over ``stats/ml.json``: the role default from
  memory/models.json until enough checked outcomes exist, then hierarchical
  discounted Thompson sampling restricted to safe arms (I-10).
- ``assign``: one option per task maximising quality within a budget, solved
  exactly by dynamic programming (a multiple-choice knapsack). ``cheap_first``
  is the cascade rule: try the cheaper option first only when it pays.
"""
from __future__ import annotations

import json
import random
import re
import unicodedata

from . import common as c
from . import mlearn

TIER_NAMES = {0: "0 answer", 1: "1 small task", 2: "2 project", 3: "3 programme"}


# ---------------------------------------------------------------- text
def _fold(text: str) -> str:
    """Lower case without accents, so dictated 'rapido' equals 'rápido'."""
    text = unicodedata.normalize("NFKD", text.lower())
    return "".join(ch for ch in text if not unicodedata.combining(ch))


def _tokens(text: str) -> list[str]:
    return re.findall(r"[a-z0-9]+", _fold(text))


def _close(a: str, b: str) -> bool:
    """Equal, or one edit apart (insert, delete, substitute or swap two
    neighbours) for words of five letters or more: dictation and typing slips."""
    if a == b:
        return True
    if min(len(a), len(b)) < 5 or abs(len(a) - len(b)) > 1:
        return False
    if len(a) == len(b):
        diff = [i for i in range(len(a)) if a[i] != b[i]]
        return len(diff) == 1 or (len(diff) == 2 and diff[1] == diff[0] + 1
                                  and a[diff[0]] == b[diff[1]] and a[diff[1]] == b[diff[0]])
    short, long_ = (a, b) if len(a) < len(b) else (b, a)
    i = 0
    while i < len(short) and short[i] == long_[i]:
        i += 1
    return short[i:] == long_[i + 1:]


def _phrase_at(tokens: list[str], pos: int, phrase: tuple[str, ...]) -> bool:
    return pos + len(phrase) <= len(tokens) and all(_close(tokens[pos + k], w) for k, w in enumerate(phrase))


def _vocab(spec: str) -> list[tuple[str, ...]]:
    """Phrases from a comma list, each once: a repeated word must not count twice."""
    return list(dict.fromkeys(tuple(p.split()) for p in spec.split(",") if p.strip()))


def _exact_hits(tokens: list[str], vocab: list[tuple[str, ...]]) -> list[tuple[str, ...]]:
    return [p for p in vocab if any(tuple(tokens[i:i + len(p)]) == p for i in range(len(tokens)))]


def _groups(tokens: list[str], vocab: list[tuple[str, ...]], gap: int = 2) -> int:
    """How many separate places name a deliverable: 'portfolio tracker web app'
    is one deliverable, not three."""
    spots = sorted(i for p in vocab for i in range(len(tokens)) if _phrase_at(tokens, i, p))
    count, last = 0, None
    for i in spots:
        if last is None or i - last > gap:
            count += 1
        last = i
    return count


def _hits(tokens: list[str], vocab: list[tuple[str, ...]]) -> list[tuple[str, ...]]:
    found = []
    for phrase in vocab:
        if any(_phrase_at(tokens, i, phrase) for i in range(len(tokens))):
            found.append(phrase)
    return found


# ---------------------------------------------------------------- vocabularies
FILLERS = set("ok okay vale please pls hey hi hola so bueno now ahora claude right alright then porfa favor por "
              "can could you puedes podrias lets let s just".split())

TRIGGERS = [  # (kind, phrases, how many words may follow the phrase; None = any)
    ("quick", _vocab("quick, rapido, rapida"), None),
    ("deep", _vocab("go deep, a fondo, deep dive"), None),
    ("new", _vocab("new project, nuevo proyecto"), None),
    ("learned", _vocab("what did you learn, what have you learned, what have you learnt, que has aprendido, que aprendiste"), 4),
    ("stop", _vocab("stop after this, para despues de esto, stop after"), 6),
    ("handover", _vocab("hand over, handover, new chat, nuevo chat, chat nuevo, pasa a un chat nuevo, prepara el relevo"), 6),
    ("revert", _vocab("go back, revert, roll back, rollback, vuelve atras, deshaz, revierte, vuelve a la version"), 8),
    ("status", _vocab("how much has this cost, how much has it cost, cuanto ha costado, cuanto llevamos gastado, "
                      "whats next, what s next, what is next, que sigue, que toca ahora, what do you need from me, "
                      "que necesitas de mi"), 3),
    ("consolidate", _vocab("consolidate, consolida, learning digest"), 3),
    ("doctor", _vocab("brain seems broken, brain is broken, el cerebro falla, brain doctor"), None),
    ("status", _vocab("status, estado, where are we, como vamos, how are we doing, whats the status, what s the status, what is the status, cual es el estado"), 4),
    ("resume", _vocab("start running, keep going, carry on, continue, continua, continuar, sigue, seguimos, empieza"), 6),
    ("resume", _vocab("resume"), 2),
    ("resume", _vocab("continue with, sigue con, pick up from where, pick up where, where we left, donde lo dejamos"), None),
    ("new", _vocab("adopt this repo, adopta este repo, adopta este repositorio"), None),
    ("setup", _vocab("set up, setup"), None),
]
# A message that begins like this goes on with the work, however much follows ("Continue. First tell me where we are, …"),
# unless the next word makes it something else: "Continue button is broken", "sigue sin funcionar", "sigue fallando".
GO_ON = _vocab("continue, go on, keep going, carry on, sigue, continua, seguimos")
NOT_GO_ON = re.compile(r"(?:buttons?|btn|link|page|screen|label|key|the|my|a|this|https?|sin|igual|mal|rot[oa]|en|\w+(?:ando|iendo|yendo))$")
SETUP_OK = set("this the project repo repository it here now el este proyecto repositorio todo everything".split())

WH_WORDS = set("what whats why how which who when where que por como cual cuales cuanto cuanta cuantos donde "
               "cuando quien explain explica explicame".split())
SELF = set("i my me mine im ive myself we our us mi mis me yo puedo debo deberia tengo mio nuestro nuestra".split())
LANG_NAMES = _vocab("spanish, english, japanese, espanol, ingles, japones, french, frances, german, aleman")
POLITE = set("can could would will puedes podrias".split())
QWORDS = set("what whats why how which who when where can could does do did is are should would will explain "
             "tell difference que por como cual cuales cuanto cuanta cuantos donde cuando quien puedo puedes es hay "
             "deberia explica explicame sabes vale merece".split())
CREATE = _vocab(
    "rebuild, redo, recreate, reconstruye, rehaz, rehacer, build, create, make, design, redesign, develop, write, draft, translate, research, investigate, implement, "
    "generate, produce, prepare, compose, program, scaffold, construct, port, migrate, convert, scrape, "
    "automate, deploy, release, ship, publish, launch, analyse, analyze, audit, summarise, summarize, outline, "
    "compile, train, plan, organise, organize, map out, want, need, would like, set up, "
    "construye, construir, crea, crear, creame, haz, hazme, hacer, disena, disenar, desarrolla, escribe, escribir, "
    "redacta, traduce, traducir, investiga, implementa, genera, prepara, monta, programa, automatiza, despliega, "
    "publica, lanza, analiza, audita, resumir, migra, convierte, planifica, planea, organiza, quiero, necesito, "
    "me gustaria, escribeme, redactame, write me, do a, do an, haz un, haz una, backtest, backtestea, calculate, calcula, calcular, calculame, compare, compara, tailor, adapta, find me, busca, buscame, encuentra, apply, aplica, track, negotiate, negocia")
EDIT = _vocab(
    "add, fix, change, update, rename, rewrite, remove, delete, move, replace, tweak, adjust, bump, edit, correct, "
    "swap, shorten, increase, decrease, polish, reword, tidy, clean, debug, align, center, centre, hide, "
    "install, configure, push, instala, instalar, configura, "
    "anade, agrega, anadir, arregla, corrige, cambia, actualiza, renombra, reescribe, quita, elimina, borra, mueve, "
    "reemplaza, sustituye, ajusta, sube, pon, ponle, edita, limpia, acorta, "
    "arreglalo, arreglala, quitalo, hazla, hazlos, check, revisa, review, extract, extrae, estimate, estima, solve, "
    "resuelve, resuelveme, dame, give me, merge, fusiona, rotate, protect, dockerise, dockerize, conecta, connect, "
    "reply, contesta, proofread, mejora, improve, put, mira, organizame, find, set, turn, pasa, make, "
    "outline, simulate, simula, predict, predice, screen, refactor, categorise, categorize")
RESEARCH = _vocab("research, investigate, investiga, compare, compara, find out, averigua, sources, fuentes")
SMALL = _vocab(
    "typo, typos, field, column, button, colour, color, label, title, heading, paragraph, sentence, link, icon, "
    "font, margin, padding, chart, graph, caption, line, word, comment, string, variable, docstring, version, "
    "tooltip, placeholder, favicon, spacing, logo, image, photo, footer, emoji, date, text, copy, slide, cell, row, "
    "dropdown, toggle, checkbox, quote, citation, badge, border, shadow, message, one, single, small, tiny, little, "
    "minor, quick, errata, campo, columna, boton, etiqueta, titulo, parrafo, frase, enlace, icono, fuente, margen, "
    "grafico, linea, palabra, comentario, imagen, foto, fecha, texto, mensaje, celda, fila, diapositiva, cita, "
    "pequeno, pequena, solo, these two, these three, estos dos, estas dos, estos tres, estas tres")
BIG = _vocab(
    "app, apps, application, website, site, webapp, platform, system, report, pipeline, dashboard, api, backend, "
    "game, course, book, knowledge base, database, brochure, deck, presentation, essay, thesis, strategy, tool, "
    "bot, agent team, library, extension, plugin, curriculum, study, edition, newsletter, portfolio, store, shop, "
    "guide, handbook, assignment, rubric, tarea, rubrica, aplicacion, web, sitio, plataforma, sistema, informe, juego, curso, libro, guia, "
    "base de conocimiento, folleto, presentacion, ensayo, herramienta, estrategia, estudio, edicion, tienda, dossier, "
    "manual, valuation, valoracion, dcf, cartera, landing page, calculator page, interactive page, script, "
    "spreadsheet, hoja de calculo, apuntes, ejercicios, exercises, proposal, propuesta, revision bibliografica, "
    "literature review, bilingual, bilingue, notebook, model, classifier, clasificador, tracker, map, mapa, "
    "screen european, knowledge base, all the pages, todos los textos, los textos de la web, jobs, empleos, "
    "ofertas de trabajo, ofertas de, data export, export, forecast, predice, predict, simulate, simula, themes, temas")
WHOLE = _vocab("whole, entire, all, every, complete, full, everything, todo, toda, todos, todas, entero, entera, "
               "completo, completa, from scratch, desde cero")
PROGRAMME = _vocab(
    "phases, phase, waves, wave, roadmap, milestones, multi week, multiweek, several weeks, several months, "
    "multi month, sprints, programme, "
    "end to end, entire platform, whole platform, fases, fase, oleadas, hoja de ruta, varias semanas, varios meses, hitos, "
    "plataforma completa, de principio a fin")
COMPLAINT = _vocab("broken, bug, bugs, crash, crashes, error, errors, wrong, missing, ugly, overlaps, overlap, cut off, "
                   "doesnt work, dont work, not working, dont load, doesnt load, wont load, not loading, too, roto, rota, falla, fallo, feo, fea, mal, falta, demasiado, "
                   "no funciona, no carga")

FIX_VERBS = _vocab("fix, arregla, arreglalo, arreglala, arreglarlo, arreglame, corrige, debug, find and fix, find why, "
                   "find out why, mira que pasa, quitalo, check the logs")
WORK_MARKERS = _vocab(  # a question that also asks for work done in this chat
    "check the logs, check it properly, run the numbers, hazme los numeros, show the numbers, show the calculation, "
    "con mis numeros, with my numbers, hazme el calculo, con fuentes, with sources, sources with dates, step by step, "
    "paso a paso, write it up, hazme un plan, make me a plan, help me negotiate, help me set, short version, "
    "find out why, read it and, i have coordinates")
FEATURE = _vocab(  # a feature added to an app that is a project of its own, not a bounded edit
    "user accounts, accounts, map, mapa, offline, sin conexion, editor, multiplayer, notifications, notificaciones, "
    "full text search, export and import, save and load, admin page, sign in with, api de, the api, bilingual, "
    "bilingue, sincronice, sync, procedurally, smarter")
ROUTINE = _vocab("automate, automatiza, routine, rutina, every night, every morning, cada noche, cada manana")
OPTIONS = _vocab("options, opciones, ideas, propose, propon, proponme, alternatives, alternativas")
BUILD_VERBS = _vocab("build, create, crea, construye, write, escribe, hazme, develop, desarrolla, add, anade, make, haz")
LANG_LONG = _vocab(  # writing that is a deliverable of its own, not one message
    "book, libro, manuscript, manuscrito, chapter, capitulo, novel, novela, speech, discurso, blog post, "
    "entrada de blog, article, articulo, newsletter, press release, nota de prensa, subtitles, subtitulos, contract, "
    "contrato, thesis, tesis, edition, edicion, guide, guia, website, web, bilingual, bilingue, folleto, brochure, "
    "rules, normas, report, informe, all the pages, todos los textos")
SHORT = _vocab("short, corto, corta, brief, breve, one line, una linea")
SUMMARISE = _vocab("summarise, summarize, resume, resumeme, resumir, haz un resumen, hazme un resumen")
THIS = {"this", "these", "este", "esta", "estos", "estas", "my", "mi", "mis"}
FORMAL = _vocab("landlord, casero, law, ley, legal, contract, contrato, lawyer, abogado, court, juzgado")
PLAN_WORDS = {"plan", "planifica", "planea", "planear", "planificar", "organizame", "organiza"}
STUDY_PLAN = _vocab("study plan, plan de estudio")
FAMILY_WORDS = {
    "language": _vocab("translate, translation, translated, traduce, traducir, traduccion, spanish, english, japanese, "
                       "espanol, ingles, japones, glossary, glosario, localise, localize, i18n, bilingual, bilingue, "
                       "an email, un correo, this email, este correo, email to, follow up email, reply, contesta, contestar, responder, whatsapp, message, "
                       "mensaje, proofread, grammar, gramatica, faltas, puntuacion, rewrite, reescribe, reword, redaccion, "
                       "wording, tone, tono, friendlier, speech, discurso, story, cuento, poem, poema, novel, novela, "
                       "blog post, post, entrada de blog, instagram, press release, nota de prensa, product descriptions, "
                       "headline, headlines, titular, eslogan, slogan, farewell card, birthday card, tarjeta, letter, "
                       "carta, complaint, reclamacion, subtitles, subtitulos, newsletter, plain words, year olds, french, "
                       "frances, german, aleman, practise my english, sounds native, en ingles, al ingles, into english, "
                       "in english, strings file"),
    "data": _vocab("data, datos, pipeline, csv, dataset, spreadsheet, excel, sql, etl, scrape, scraper, chart, graph, "
                   "plot, grafico, statistics, stats, analysis, analisis, analyse, analyze, analiza, quota, ingest, "
                   "table, tabla, metrics, sightings, observations, dashboard, survey, encuesta, responses, respuestas, "
                   "regression, regresion, sample size, participants, test estadistico, p values, forecast, predice, "
                   "export, watch, reloj, simulate, queue, tables, tablas, notebook"),
    "operations": _vocab("cron, scheduled, automation, automate, automatiza, routine, rutina, backup, copia de seguridad, "
                         "install, instala, instalar, my computer, mi ordenador, ordenador, mac, laptop, pc, windows, "
                         "daily, weekly, every morning, every day, cada dia, cada semana, reminder, recordatorio, "
                         "deploy, despliega, desplegar, vercel, ci, continuous integration, integracion continua, "
                         "configure, configura, domain, dominio, dns, https, ssl, server, servidor, docker, dockerise, "
                         "dockerize, environment, api key, secret, branches, ramas, merge, fusiona, github pages, "
                         "preview link, hosting, hook, raspberry pi, shortcut, logs, scheduled job, dependency updates, "
                         "protect main, private repository, repositorio privado, goes down, free tier, google drive, "
                         "google form, on boot, every night, cada noche, cada lunes, every monday, monthly email"),
    "knowledge": _vocab("research, investiga, investigacion, report, informe, essay, ensayo, memo, strategy, estrategia, "
                        "legal, law, ley, contract, contrato, brochure, folleto, deck, slides, presentation, "
                        "presentacion, document, documento, pdf, docx, course, curso, lesson, leccion, book, libro, "
                        "summary, resumen, assignment, rubric, rubrica, audit, article, articulo, chapter, capitulo, "
                        "cv, knowledge, conocimiento, notes, apuntes, paragraph, parrafo, sources, "
                        "fuentes, thesis, tesis, compare, compara, essay, swot, goals, objetivos, outline, talk, charla, "
                        "proposal, propuesta, association, asociacion, minutes, acta, apuntes, ejercicios, exercises, "
                        "notes, bibliographic, bibliografica, referencias, references, apa, cite, citar, rental contract, "
                        "landlord, casero, studies, estudios, news, noticias, elections, elecciones, history, historia, "
                        "theory, teoria, electoral, explain, explicame, explica, difference, diferencia, meaning, "
                        "photosynthesis, fotosintesis, fractions, fracciones, minutes, rubric, grants, ayudas, "
                        "subvenciones, lease, contrato de alquiler, supplements, vaccines, vacunas, policy, politica, brain, cerebro, ideas, "
                        "competitors, competidores, apps de notas, ai tools, content of"),
    "software": _vocab("app, apps, application, aplicacion, website, site, web, webapp, pwa, iphone, ios, android, api, "
                       "backend, frontend, code, bug, crash, react, button, boton, css, ui, screen, "
                       "pantalla, page, component, login, game, juego, minecraft, mod, repo, repository, branch, main, "
                       "typescript, javascript, html, database, extension, plugin, bot, agents, feature, field, fields, campo, "
                       "tests, dark mode, layout, font, python, cli, command line, script, scripts, program, programa, "
                       "codigo, library, package, function, commit, git, regex, formulario, form, filter, filtro, keyerror, py, js, ts, "
                       "undefined, null, exception, stack trace, unit tests, flask, django, fastapi, node, rust, golang, "
                       "java, kotlin, swift, service, microservice, endpoint, compiler, converter"),
}
FAMILY_WORDS["career"] = _vocab(
    "job, jobs, job search, job hunt, career, careers, resume, resumes, cv, cover letter, interview, interviews, recruiter, "
    "recruiters, hiring, hire me, linkedin, salary, offer letter, job offer, negotiate my offer, referral, networking, "
    "applications, apply to, job posting, postings, empleo, trabajo, busqueda de empleo, entrevista, entrevistas, curriculum, "
    "carta de presentacion, reclutador, oferta de trabajo, sueldo, salario, freelance, oposiciones, rejected me, "
    "negotiate, negocio, offer of, me han ofrecido, job offers, earn, cobra, rejected, rechazado")
FAMILY_WORDS["finance"] = _vocab(
    "stock, stocks, share price, acciones, accion, etf, etfs, fund, funds, fondo, fondos, index fund, fondo indexado, "
    "portfolio, cartera, portfolio tracker, investment portfolio, stock portfolio, invest, investing, investment, investments, invertir, inversion, inversiones, dividend, dividends, "
    "dividendos, mortgage, hipoteca, retirement, retire, jubilacion, jubilarme, pension, pensiones, inflation, inflacion, "
    "interest rate, interest rates, tipos de interes, tipo de interes, euribor, gdp, pib, recession, recesion, bond, bonds, "
    "bonos, crypto, bitcoin, ethereum, capital gains, plusvalias, irpf, taxes, impuestos, budget, presupuesto, savings, "
    "ahorro, ahorros, backtest, backtests, backtesting, valuation, valoracion, dcf, pe ratio, earnings, "
    "beneficios, 10 k, fed, ecb, bce, s p, s p 500, sp500, nasdaq, ibex, dow jones, real estate, inmobiliario, "
    "rent vs buy, rent or buy, alquiler vs comprar, alquilar o comprar, comprar o alquilar, alquiler, loan, prestamo, 60 40, rebalance, rebalancear, "
    "trading, ticker, returns, real return, rentabilidad, fees, comisiones, tax drag, finance, finanzas, financial, financiero, economy, economia, economic, economica, economicas, economico, market, markets, mercado, mercados")
FAMILY_WORDS["personal"] = _vocab(
    "health, salud, fitness, workout, entrenamiento, gym, gimnasio, diet, dieta, nutrition, nutricion, "
    "travel plan, travel itinerary, trip, viaje, viajar, vacation, vacaciones, holiday, itinerary, itinerario, recipe, recipes, receta, recetas, "
    "cook, cocinar, which to buy, which should i buy, que compro, cual compro, purchase, comprar, relationship, "
    "relationships, pareja, girlfriend, boyfriend, friendship, learn, aprender, study plan, plan de estudio, "
    "learn to, aprender a, guitar, guitarra, piano, sleep, dormir, marathon, maraton, meditation, "
    "robot vacuum, aspiradora, buy, compro, portatil, gift, gift ideas, regalo, cat, gato, dog, perro, vet, veterinario, "
    "headache, dolor de cabeza, dizziness, mareo, duele, rodilla, knee, stressed, estres, estresado, anxiety, ansiedad, "
    "novels, novelas, recommend, recomiendame, plant, plantar, balcony, balcon, garden, jardin, mould, moho, stain, "
    "mancha, sofa, dripping tap, grifo, shelf, estanteria, brake, frenar, birthday party, cumpleanos, boda, wedding, "
    "meal plan, shopping list, lista de la compra, visa, visado, dni, pasaporte, passport, neighbour, vecino, "
    "partido, rain, llover, llueve, tall, grams, gramos, flour, harina, daughter, hijo, "
    "hija, move to, mudarme, dibujar, draw, drawing, half marathon, "
    "media maraton, kids, ninos, cocinar, pollo, chicken, eiffel, lisbon, lisboa, asturias, urgent, "
    "worry, preocupar, advice, consejo, gimnasio, fuerza, strength, learn guitar")
FAMILY_ORDER = ("career", "finance", "language", "personal", "data", "operations", "knowledge", "software")
CLASS_WORDS = [  # (family, class, words) checked in order; first hit wins
    ("finance", "finance.backtest", _vocab("backtest, backtests, backtesting, backtestea, strategy, estrategia, rebalance, rebalancear, 60 40")),
    ("finance", "finance.personal", _vocab("mortgage, hipoteca, retirement, retire, jubilacion, jubilarme, pension, budget, "
                                           "presupuesto, savings, ahorro, ahorros, irpf, taxes, impuestos, capital gains, plusvalias, "
                                           "rent vs buy, alquiler vs comprar, alquilar o comprar, loan, prestamo, my, mi, mis")),
    ("finance", "finance.analysis", _vocab("valuation, valoracion, dcf, earnings, 10 k, company, empresa, fund, fondo, etf, "
                                           "stock, accion, acciones, analyse, analyze, analiza, analysis, compare, compara")),
    ("personal", "personal.learning", _vocab("learn, aprender, study plan, plan de estudio, course, curso, guitar, guitarra, piano, practice")),
    ("career", "career.document", _vocab("resume, cv, cover letter, curriculum, carta de presentacion")),
    ("career", "career.interview", _vocab("interview, interviews, entrevista, entrevistas, mock interview")),
    ("career", "career.offer", _vocab("negotiate my offer, job offer, offer letter, salary, sueldo, salario")),
    ("career", "career.search", _vocab("job search, job hunt, find jobs, find a job, postings, job posting, apply to, applications, "
                                         "busqueda de empleo, buscar trabajo, recruiter, linkedin, networking, referral")),
    ("data", "data.analysis", _vocab("chart, graph, plot, grafico, analyse, analyze, analysis, analisis, analiza, stats, statistics")),
    ("operations", "operations.local", _vocab("my computer, mi ordenador, ordenador, mac, laptop, pc, windows, install, instala, instalar, terminal")),
    ("knowledge", "knowledge.research", _vocab("research, investiga, investigacion, compare, compara, sources, fuentes, find out, legal, law, ley")),
    ("knowledge", "knowledge.audit", _vocab("audit, rubric, rubrica, assignment, grade, review against, audita")),
    ("knowledge", "knowledge.document", _vocab("deck, slides, brochure, folleto, pdf, docx, presentation, presentacion, letter, carta, cv")),
    ("software", "software.bugfix", COMPLAINT + _vocab("fix, arregla, debug, corrige")),
    ("software", "software.housekeeping", _vocab("clean up, cleanup, branches, gitignore, housekeeping, tidy, limpia")),
    ("software", "software.agents", _vocab("agent team, agents, subagents, agentes")),
    ("software", "software.ui", _vocab("design, redesign, colour, color, font, layout, css, button, spacing, polish, "
                                      "animation, dark mode, screen, icon, ui, looks, diseno, disena, boton, pantalla")),
]
CLASS_WORDS.append(("software", "software.release",
                    _vocab("deploy, release, push to main, ship, publish, vercel, despliega, publica, sube a main")))
RELEASE_VERBS = _vocab("deploy, release, ship, publish, launch, despliega, publica, lanza")
OBJECT_FAMILY = [(p, fam) for fam, spec in (
    ("software", "app, apps, application, aplicacion, website, site, webapp, web, platform, plataforma, sitio, api, "
                 "backend, game, juego, extension, plugin, bot, store, shop, tienda, tool, herramienta, cli, "
                 "command line, script, program, programa, library, package, service, converter"),
    ("knowledge", "report, informe, essay, ensayo, book, libro, brochure, folleto, deck, presentation, presentacion, "
                  "course, curso, guide, guia, handbook, manual, knowledge base, base de conocimiento, thesis, "
                  "strategy, estrategia, study, estudio, dossier, assignment, rubric, tarea, proposal, propuesta, "
                  "article, articulo, memo, minutes, acta, apuntes, study notes, swot"),
    ("career", "carta de presentacion, cover letter"),
    ("language", "newsletter, blog post, entrada de blog, speech, discurso, story, cuento, poem, poema, email, correo, "
                 "letter, carta, message, mensaje, press release, product descriptions, post, reply, eslogan, headline"),
    ("data", "pipeline, dashboard, database, dataset, spreadsheet"),
    ("career", "resume, cv, cover letter, curriculum, job search, jobs, job, interview, carta de presentacion, empleo, trabajo"),
) for p in _vocab(spec)]
DEFAULT_CLASS = {"finance": "finance.market", "personal": "personal.advice", "career": "career.search", "software": "software.feature", "data": "data.pipeline", "knowledge": "knowledge.longform",
                 "language": "language.translate", "operations": "operations.routine"}


# ---------------------------------------------------------------- classify
def _first_object_family(tokens: list[str]) -> str | None:
    """Family of the first deliverable named after the first action verb: in
    'make a learning app from the book' the app, not the book, is the work."""
    verbs = CREATE + EDIT
    start = next((i for i in range(len(tokens)) if any(_phrase_at(tokens, i, v) for v in verbs)), 0)
    for i in range(start, len(tokens)):
        for phrase, fam in OBJECT_FAMILY:
            exact = tuple(tokens[i:i + len(phrase)]) == phrase
            if exact or (min(map(len, phrase)) >= 7 and _phrase_at(tokens, i, phrase)):  # 'resumen' is not a 'resume'
                return fam
    return None


def _family_score(tokens: list[str], vocab: list[tuple[str, ...]]) -> float:
    """One point per word matched exactly, half a point per word matched only
    within one edit: 'tests' must not count as fully as 'tesis' (thesis)."""
    score = 0.0
    for phrase in vocab:
        exact = any(tuple(tokens[i:i + len(phrase)]) == phrase for i in range(len(tokens)))
        if exact:
            score += 1.0
        elif min(map(len, phrase)) >= 6 and any(_phrase_at(tokens, i, phrase) for i in range(len(tokens))):
            score += 0.5  # short words are too close to others ('nivel' and 'novel', 'corta' and 'carta')
    return score


def _family(tokens: list[str], manifest: dict) -> str:
    scores = {f: _family_score(tokens, FAMILY_WORDS[f]) for f in FAMILY_ORDER}
    if manifest.get("kit") == "jobsearch":
        scores["career"] += 1.5  # in a job-search project, ambiguous requests are about the search
    if _hits(tokens, _vocab("translate, traduce, traducir")):
        scores["language"] += 2
    bare = _family_score(tokens, _vocab("portfolio, cartera"))  # a designer's portfolio site is not finance
    # 'a proposal with budget' or 'tasks and budget' is not finance work
    bare += sum(1 for i, w in enumerate(tokens) if w in ("budget", "presupuesto")
                and i and tokens[i - 1] in ("with", "con", "and", "y", "a", "pedir", "for", "para"))
    obj = _first_object_family(tokens)
    port = _family_score(tokens, _vocab("portfolio, cartera"))
    scores["finance"] -= bare - port
    domain = [("finance", scores["finance"] - port)]
    if obj not in ("software", "data"):  # 'a game to learn capitals' or 'an app to fix my English' is software
        jobs = _family_score(tokens, _vocab("scheduled job, cron job"))  # a scheduled job is not a career
        domain += [("career", scores["career"] - jobs),("personal", scores["personal"]),
                   ("language", scores["language"] - _family_score(tokens, LANG_NAMES))]
    for fam, own in domain:
        if own >= 1:  # domain words are specific: they beat generic ones like 'compare' or 'report'
            scores[fam] += 1.5
    if obj:
        scores[obj] += 1.5
    if domain[0][1] >= 1 and obj in ("software", "data"):
        return "finance"  # a portfolio tracker app or budget dashboard is finance work (class finance.tool)
    if _exact_hits(tokens, _vocab("letter, carta")) and _exact_hits(tokens, FORMAL):
        scores["knowledge"] = max(scores["knowledge"], scores["language"] + 0.5)  # a formal letter is a document
    best = max(FAMILY_ORDER, key=lambda f: (scores[f], f == manifest.get("family"), -FAMILY_ORDER.index(f)))
    if scores[best] > 0:
        return best
    if manifest.get("kit") == "jobsearch":
        return "career"
    return manifest.get("family") if manifest.get("family") in FAMILY_ORDER else "software"


def _has_domain(tokens: list[str]) -> bool:
    return any(_family_score(tokens, FAMILY_WORDS[f]) > 0 for f in FAMILY_ORDER) or bool(_first_object_family(tokens))


def _neutral_family(tokens: list[str]) -> str:
    """No domain word at all. A question about the asker's own life is
    personal ('what can I plant on my balcony?'), any other question is
    factual knowledge ('when did Spain join the EU?'); a task stays software,
    the commonest work."""
    first = tokens[0] if tokens else ""
    if first not in QWORDS and first not in WH_WORDS:
        return "software"
    return "personal" if SELF & set(tokens) else "knowledge"


def _task_class(tokens: list[str], family: str) -> str:
    for fam, cls, words in CLASS_WORDS:
        if fam == family and _hits(tokens, words):
            return cls
    return DEFAULT_CLASS[family]


def _question_kind(raw: str, tokens: list[str]) -> str | None:
    """'wh' for what/why/how/qué/cómo questions (answered even when they name
    a verb: 'how do I fix this?' asks for an explanation), 'polite' for
    can you/puedes requests (really a task when a verb follows), 'yesno' for
    other questions, None for statements."""
    first = tokens[0] if tokens else ""
    if first in WH_WORDS:
        return "wh"
    second = tokens[1] if len(tokens) > 1 else ""
    if (first in ("should", "deberia", "do", "does", "did")
            and second in ("i", "it", "you", "we", "they", "he", "she", "my", "this", "that", "there")) or \
            (first in ("is", "are", "was", "were") and second in ("it", "there", "this", "that", "the", "a", "my")):
        return "wh"  # 'should I move?', 'do I need a visa?' ask for an answer, not work
    if first in POLITE and (first in ("puedes", "podrias") or (len(tokens) > 1 and tokens[1] in ("you", "u"))):
        return "polite"
    s = raw.strip()
    if s.endswith("?") or s.startswith("¿") or first in QWORDS:
        return "yesno"
    return None


def _content(raw: str, tokens: list[str], manifest: dict) -> dict:
    """Size a request that is not a command phrase."""
    out = _content_size(raw, tokens, manifest)
    if out["family"] == "operations" and out["tier"] == 2 and not _hits(tokens, ROUTINE):
        out.update(tier=1, reason="an operation is one bounded change, done when observed running")
    return out


def _content_size(raw: str, tokens: list[str], manifest: dict) -> dict:
    family = _family(tokens, manifest)
    create, edit = _hits(tokens, CREATE), _hits(tokens, EDIT)
    small, big = _hits(tokens, SMALL), _hits(tokens, BIG)
    whole = [] if _hits(tokens, _vocab("todo el rato, every time")) else _exact_hits(tokens, WHOLE)
    programme = _exact_hits(tokens, PROGRAMME)
    fixing = _hits(tokens, FIX_VERBS)
    acts = bool(create or edit or fixing)
    q = _question_kind(raw, tokens)
    # "explain X and then rebuild it" asks for work after the answer (final review D11).
    then = next((i for i, w in enumerate(tokens) if w in ("then", "luego", "despues", "after", "afterwards")), None)
    if q in ("wh", "polite") and then is not None and (_hits(tokens[then:], CREATE) or _hits(tokens[then:], EDIT)):
        q = None
    worked = q in ("wh", "yesno") and bool(_hits(tokens, WORK_MARKERS))
    if worked:
        q = None  # 'should I rent or buy? run the numbers' asks for work
    if q == "wh" or (q == "yesno" and not acts):
        if not manifest.get("family") and not _has_domain(tokens):
            family = _neutral_family(tokens)
        return {"tier": 0, "family": family, "task_class": "answer", "reason": "a question"}
    if family in ("data", "language", "knowledge", "personal") and (fixing or _hits(tokens, COMPLAINT)) \
            and _family_score(tokens, FAMILY_WORDS["software"]) > 0:
        family = "software"  # 'the form data is not saved, fix it' is a software fix
    if family == "software" and _family_score(tokens, FAMILY_WORDS["operations"]) >= 1 and not (
            fixing or _hits(tokens, COMPLAINT) or _hits(tokens, BUILD_VERBS)):
        family = "operations"  # 'dockerise the API', 'set up my raspberry pi': work on running software
    cls = _task_class(tokens, family)
    if family == "finance" and _first_object_family(tokens) in ("software", "data"):
        cls = "finance.tool"  # 'build me a portfolio tracker app' is finance work delivered as software
    if cls == "software.release" and big and _hits(tokens, CREATE) != _hits(tokens, RELEASE_VERBS):
        cls = DEFAULT_CLASS["software"]  # 'build an app ... deployed on Vercel' is a feature build
    deliverables = {" ".join(p) for p in big}
    joins = sum(1 for w in tokens if w in ("and", "y", "plus")) + raw.count(",") + raw.count("+")
    several = len(deliverables) >= 3 and joins >= 2 and _groups(tokens, big) >= 3
    if acts and (programme or several or (create and _hits(tokens, _vocab("everything, entire platform")))):
        why = "multi-phase language" if programme else "several deliverables" if several else "everything"
        return {"tier": 3, "family": family, "task_class": cls, "reason": why}
    if fixing and not whole:
        return {"tier": 1, "family": family, "task_class": cls, "reason": "a fix is a bounded change"}
    if _exact_hits(tokens, SUMMARISE) and THIS & set(tokens) and not whole and not _hits(tokens, RESEARCH):
        return {"tier": 1, "family": family, "task_class": cls, "reason": "a summary of something given"}
    if PLAN_WORDS & set(tokens) and not _hits(tokens, STUDY_PLAN):
        return {"tier": 1, "family": family, "task_class": cls, "reason": "a plan is one written piece"}
    if family == "language" and acts and not programme:
        long_ = (whole or _hits(tokens, LANG_LONG)) and not _exact_hits(tokens, SHORT)
        return {"tier": 2 if long_ else 1, "family": family, "task_class": cls,
                "reason": "a long piece of writing" if long_ else "one piece of writing"}
    if _exact_hits(tokens, OPTIONS) or worked:
        return {"tier": 1, "family": family, "task_class": cls,
                "reason": "options to choose from" if not worked else "a question that asks for work in the chat"}
    if create:
        if (big or whole or _hits(tokens, RESEARCH)) and not (small and not big and not whole):
            return {"tier": 2, "family": family, "task_class": cls, "reason": "builds a whole deliverable"}
        if small:
            return {"tier": 1, "family": family, "task_class": cls, "reason": "one small piece"}
        return {"tier": 1, "family": family, "task_class": cls,
                "reason": "unsure between 1 and 2; chose 1, move up if it grows"}
    if edit:
        if (whole or _hits(tokens, FEATURE) or (big and _hits(tokens, _vocab("make, turn, write, escribe")))) and not small:
            return {"tier": 2, "family": family, "task_class": cls, "reason": "a change across a whole deliverable"}
        return {"tier": 1, "family": family, "task_class": cls, "reason": "a bounded edit"}
    if _hits(tokens, COMPLAINT):
        fam = family if family != "knowledge" else (manifest.get("family") or "software")
        return {"tier": 1, "family": fam, "task_class": _task_class(tokens, fam) if fam != "software" else "software.bugfix",
                "reason": "reports a problem to fix"}
    if worked:
        return {"tier": 1, "family": family, "task_class": cls, "reason": "a question that asks for work in the chat"}
    return {"tier": 0, "family": family, "task_class": "answer", "reason": "no task verb; answer or acknowledge"}


def _trigger(tokens: list[str]) -> tuple[str, list[str]] | None:
    pos = 0
    while pos < len(tokens) and tokens[pos] in FILLERS:
        pos += 1
    for kind, phrases, max_rest in TRIGGERS:
        for phrase in phrases:
            starts = {pos, 0} if not (kind in ("resume", "doctor") and max_rest is None) else set(range(len(tokens)))
            if kind in ("handover", "revert", "stop", "learned"):  # '..., go back' at the end
                starts.add(len(tokens) - len(phrase))
            for start in sorted(s for s in starts if s >= 0):
                if _phrase_at(tokens, start, phrase):
                    rest = tokens[start + len(phrase):]
                    if kind == "setup" and any(w not in SETUP_OK and w not in FILLERS for w in rest):
                        continue
                    if max_rest is not None and len(rest) > max_rest:
                        continue
                    return kind, rest
    for phrase in GO_ON:
        rest = tokens[pos + len(phrase):]
        if tokens[pos:pos + len(phrase)] == list(phrase) and not (rest and NOT_GO_ON.match(rest[0])):
            return "resume", rest
    return None


def classify(request: str, manifest: dict | None = None) -> dict:
    """{tier, family, task_class, reason} for a request in English or Spanish."""
    manifest = manifest or {}
    raw = request or ""
    tokens = _tokens(raw)
    recorded = manifest.get("tier", manifest.get("size", 2))
    recorded = recorded if isinstance(recorded, int) and 0 <= recorded <= 3 else 2
    fam_default = manifest.get("family") if manifest.get("family") in FAMILY_ORDER else None
    trig = _trigger(tokens)
    if trig:
        kind, rest = trig
        rest_raw = " ".join(rest) + ("?" if raw.strip().endswith("?") else "")
        fixed = {
            "resume": (recorded, "resume", f"resume at the recorded size {recorded}"),
            "setup": (recorded, "resume", f"set up: resume at the recorded size {recorded}"),
            "status": (0, "status", "status request"),
            "learned": (0, "learned", "asks what was learned"),
            "stop": (0, "stop", "finish the current item, then stop"),
            "handover": (1, "handover", "hand over to a new chat"),
            "revert": (1, "revert", "restore the last good version"),
            "consolidate": (1, "learned", "consolidate the lessons"),
            "doctor": (1, "doctor", "check the brain itself"),
        }
        if kind in fixed:
            tier, cls, why = fixed[kind]
            return {"tier": tier, "family": fam_default or _family(rest, manifest), "task_class": cls, "reason": why}
        inner = _content(rest_raw, rest, manifest) if rest else {
            "tier": 0, "family": fam_default or "software", "task_class": "answer", "reason": "empty request"}
        if kind == "quick":
            inner["tier"] = min(inner["tier"], 1)
            inner["reason"] = "'quick:' caps the size at 1; " + inner["reason"]
        elif kind == "deep":
            if inner["tier"] == 0:
                inner.update(tier=1, task_class="knowledge.research", family=inner["family"])
            inner["reason"] = "'go deep:' allows a researched answer; " + inner["reason"]
        elif kind == "new":
            inner["tier"] = 3 if inner["tier"] == 3 or _exact_hits(rest, PROGRAMME) else 2
            if inner["family"] == "operations" and _first_object_family(rest) == "software":
                inner["family"] = "software"  # a new app 'deployed on Vercel' is a software project
            if inner["task_class"] == "answer":
                inner["task_class"] = DEFAULT_CLASS[inner["family"]]
            inner["reason"] = "new project; " + inner["reason"]
        return inner
    return _content(raw, tokens, manifest)


# ---------------------------------------------------------------- suggest
def suggest(task_class: str, role: str = "auxiliary", family: str = "software", risk: str | None = "standard",
            tier: int | None = 1, has_check: bool = False, state: dict | None = None, cfg: dict | None = None,
            seed: int | None = None) -> dict:
    """{model, effort, explored, propensity, basis} for a role on a task.

    All learning lives in engine/mlearn.py; this wrapper only supplies the
    stored state and config and a seeded generator, so a seed reproduces the
    choice (I-13). Without a verifying check the answer is the role default."""
    cfg = cfg if cfg is not None else mlearn.config()
    state = state if state is not None else mlearn.load()
    return mlearn.suggest_arm(state, cfg, task_class, family, role, risk, tier, has_check, random.Random(seed))


def cheap_first(p_cheap: float, c_cheap: float, c_verify: float, c_strong: float) -> bool:
    """Cascade rule: trying the cheap option, checking it, and escalating on
    failure costs c_cheap + c_verify + (1 - p) c_strong in expectation; that
    beats going straight to the strong option when p > (c_cheap + c_verify) / c_strong."""
    if c_strong <= 0:
        return False
    return p_cheap > (c_cheap + c_verify) / c_strong


# ---------------------------------------------------------------- assign
def assign(tasks: list[dict] | None, budget: int | None) -> dict:
    """Exact multiple-choice knapsack: one option per task, maximum total
    quality with total cost within budget.

    Dynamic programming over the Pareto front of (cost, quality) states: after
    each task only states that no other state beats on both cost and quality
    are kept. This is exact like the classic table over every budget unit, but
    its size follows the number of distinct useful totals rather than the
    budget, so token-sized budgets stay fast. When even the cheapest option of
    every task exceeds the budget, that cheapest assignment is returned with
    ``feasible`` false."""
    if not isinstance(tasks, list) or not tasks:
        raise ValueError('needs a non-empty "tasks" list')
    if not isinstance(budget, int) or isinstance(budget, bool) or budget < 0:
        raise ValueError("budget must be a non-negative integer")
    ids = []
    for pos, t in enumerate(tasks):
        opts = t.get("options") if isinstance(t, dict) else None
        tid = str(t.get("id", f"task-{pos + 1}")) if isinstance(t, dict) else f"task-{pos + 1}"
        if not isinstance(opts, list) or not opts:
            raise ValueError(f"task {tid} has no options")
        for o in opts:
            cost, q = o.get("cost"), o.get("quality")
            if not isinstance(cost, int) or isinstance(cost, bool) or cost < 0:
                raise ValueError(f"task {tid}: cost must be a non-negative integer")
            if not isinstance(q, (int, float)) or isinstance(q, bool):
                raise ValueError(f"task {tid}: quality must be a number")
        if tid in ids:
            raise ValueError(f"duplicate task id {tid}")
        ids.append(tid)
    # front: list of (cost, quality, back-pointer) sorted by cost; layers keep pointers.
    layers: list[list[tuple[int, float, int, int]]] = []
    front: list[tuple[int, float, int, int]] = [(0, 0.0, -1, -1)]
    for t in tasks:
        cand = []
        for si, (cost, q, _, _) in enumerate(front):
            for oi, o in enumerate(t["options"]):
                nc = cost + o["cost"]
                if nc <= budget:
                    cand.append((nc, q + float(o["quality"]), si, oi))
        cand.sort(key=lambda s: (s[0], -s[1], s[2], s[3]))
        pruned: list[tuple[int, float, int, int]] = []
        for s in cand:
            if not pruned or s[1] > pruned[-1][1] + 1e-12:
                pruned.append(s)
        layers.append(pruned)
        front = pruned
        if not front:
            break
    if not front:
        choice = {tid: dict(min(t["options"], key=lambda o: (o["cost"], -o["quality"])))
                  for tid, t in zip(ids, tasks)}
        return {"choice": choice, "cost": sum(o["cost"] for o in choice.values()),
                "quality": round(sum(float(o["quality"]) for o in choice.values()), 6), "feasible": False}
    picks = [0] * len(tasks)
    si = len(front) - 1  # highest quality, and the cheapest at that quality
    for layer in range(len(tasks) - 1, -1, -1):
        _, _, prev, oi = layers[layer][si]
        picks[layer] = oi
        si = prev
    choice = {tid: dict(t["options"][picks[k]]) for k, (tid, t) in enumerate(zip(ids, tasks))}
    return {"choice": choice, "cost": front[-1][0], "quality": round(front[-1][1], 6), "feasible": True}


# ---------------------------------------------------------------- cli
def cmd_route(args) -> int:
    proj = c.resolve_project(args.project)
    manifest = c.load_manifest(proj) if proj and c.is_managed(proj) else {}
    res = classify(args.request, manifest)
    if args.cls:
        res["task_class"] = args.cls
    if args.item:
        # One bounded item of a larger plan, run by its own builder session:
        # never more than size 2.
        res["tier"] = min(max(res["tier"], 1), 2)
        if res["task_class"] == "answer" and not args.cls:
            res["task_class"] = DEFAULT_CLASS.get(res["family"], "software.feature")
    role = args.role or ("auxiliary" if args.item else "main")
    try:
        c.role(role)
    except ValueError as e:
        print(str(e))
        return 2
    sug = suggest(res["task_class"], role, res["family"], args.risk, res["tier"], args.check, seed=args.seed)
    # The full id: a family name alone leaves the version to whoever starts the chat.
    model = ((c.read_json(c.BRAIN_ROOT / "memory" / "models.json", {}) or {}).get("default") or {}).get(sug["model"], sug["model"])
    res.update(role=role, **sug, model_id=model)
    if args.json:
        print(json.dumps(res, ensure_ascii=False))
        return 0
    kind = f"exploration, p={sug['propensity']}" if sug["explored"] else "not an exploration"
    print(f"size {TIER_NAMES[res['tier']]} | {res['family']} | {res['task_class']} | {role}: {model} {sug['effort']}")
    print(f"why: {res['reason']}; model basis: {sug['basis']}; {kind}")
    if args.item:
        print(f"when it is accepted: brain learn outcome --class {res['task_class']} --model {model} "
              f"--effort {sug['effort']}" + (f" --explored --propensity {sug['propensity']}" if sug["explored"] else "")
              + " --session <id> --item <name> --check --returned N")
    return 0


def register(sub) -> None:
    p = sub.add_parser("route", help="size a request and name the model and effort for it")
    p.add_argument("request")
    p.add_argument("--seed", type=int, help="seed for the Thompson draw (reproducible)")
    p.add_argument("--risk", choices=("trivial", "standard", "high", "one-way-door"), default="standard",
                   help="high (release, security, migration, data deletion) never tries a cheaper model")
    p.add_argument("--check", action="store_true", help="the task has a verifying check (needed to try a cheaper model)")
    p.add_argument("--item", action="store_true", help="one bounded item for an auxiliary chat: size at most 2, role auxiliary")
    p.add_argument("--role", help="role whose default is the baseline (main, auxiliary, builder, reviewer, ...)")
    p.add_argument("--class", dest="cls", help="task class, when the request's words do not say it (e.g. software.bugfix)")
    p.add_argument("--json", action="store_true")
    c.add_project_arg(p)
    p.set_defaults(func=cmd_route)
