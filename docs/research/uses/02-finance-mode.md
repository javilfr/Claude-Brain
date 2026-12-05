# Finance mode: data sources, how LLMs fail, formulas, tax and regulatory lines

Written 2026-12-05 by worker W3. Not tax, legal or investment advice.

## Answer first (confidence: high on the measured failure numbers and data-source access, medium on tax details, low on rate limits that sources do not publish)
1. **Plain LLM answers fail on finance mainly in three ways: missing evidence, arithmetic done in prose, and contaminated backtests.** With retrieval, GPT-4-Turbo got FinanceBench wrong or did not answer on 81% of questions. Given the right evidence it got 85% right. Codex rose from 40.4 to 64.5 on FinQA when it wrote a program instead of reasoning in text. So the mode's levers are: fetch a dated primary source, compute in code, and check backtests for look-ahead.
2. **Most primary data needs no key.** SEC EDGAR, US Treasury Fiscal Data, World Bank, Eurostat, INE and Banco de España returned data or say so without a key. FRED, BEA and BLS v2 need a free registration. SEC requires a declared User-Agent and allows 10 requests a second.
3. **The tax framing has to be dated.** The Spanish savings-income scale is 19/21/23/27/30% from 1 Jan 2025 (Ley 7/2024), not the older 28% top rate. US long-term means held more than one year. The US wash-sale window is 30 days either side. Spain's equivalent is two months for listed securities and one year for unlisted.
4. **Regulatory line:** "advice" in both jurisdictions means personal recommendations to a client. The brain gives general information, scenarios and calculations, and never places a trade.

## Method and scope
- Two researcher passes (memos A and B in the session scratchpad, 2026-12-05) opened the pages below with a fetch tool. That tool returns a model-summarised view, so quotes are as relayed, not byte-checked. Items marked **[secondary]** come from a search summary or a non-official page.
- The lead (this file) recomputed the worked examples in code: the XIRR example gives 0.3733625335 with `kits/finance/fincheck.py money xirr`. The BLS CPI example gives 6.4544% (17.995/278.802), which is 6.5% at one decimal. Both are unit tests in `tests/test_fincheck.py`.
- Not reached: ECB Data Portal docs (HTTP 503), INE docs (503), OECD API explainer (403), investor.gov and FINRA alerts (403), S&P DJI index mathematics (403), SSRN (403), the US–Spain treaty PDF and the CNMV finfluencer guide (unreadable), and the AEAT 720/721 threshold pages (not opened).

## 1. Free primary data sources

| Source | Key? | Documented limit | Example request | Citation |
|---|---|---|---|---|
| FRED (St. Louis Fed) | Yes. The key comes from a FRED user account | None on the pages opened | `https://api.stlouisfed.org/fred/series/observations?series_id=GNPCA&api_key=KEY&file_type=json` | https://fred.stlouisfed.org/docs/api/fred/series_observations.html : api_key is a "32 character alpha-numeric lowercase string, required" |
| BLS | v2: free key sent by email. v1: no key | v2 500 queries/day, 50 series, 20 years. v1 25/day, 25 series, 10 years | `https://api.bls.gov/publicAPI/v2/timeseries/data/CUUR0000SA0` | https://www.bls.gov/developers/api_faqs.htm (modified 30 Aug 2023): "You will receive an email from labstat@bls.gov with your registration key." |
| BEA | Yes. Sign-up with name and email | Not stated | not obtained | https://apps.bea.gov/api/signup/ : "provide your name …, a valid email address, and agree to the published terms of service" |
| US Treasury Fiscal Data | No | Not stated | `https://api.fiscaldata.treasury.gov/services/api/fiscal_service/v2/accounting/od/avg_interest_rates` | https://fiscaldata.treasury.gov/api-documentation/ : the API "does not require a user account or registration for a token" |
| SEC EDGAR (data.sec.gov) | No. A declared User-Agent is required | 10 requests/second | `https://data.sec.gov/api/xbrl/companyfacts/CIK0000320193.json`, `/submissions/CIK##########.json`, `/api/xbrl/frames/us-gaap/AccountsPayableCurrent/USD/CY2019Q1I.json` | https://www.sec.gov/search-filings/edgar-application-programming-interfaces (6 Jun 2024): "These APIs do not require any authentication or API keys"; https://www.sec.gov/about/webmaster-frequently-asked-questions (reviewed 20 Nov 2026): "our current maximum access rate is 10 requests per second" |
| ECB Data Portal | Not verified (docs returned 503) | Not verified | `https://data-api.ecb.europa.eu/service/data/EXR/D.USD.EUR.SP00.A?lastNObservations=1&format=csvdata` [unverified construction] | not reached |
| Eurostat | None stated | None stated. Full datasets can take "several minutes" | `https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/une_rt_m?geo=ES&sex=T&age=TOTAL&unit=PC_ACT&s_adj=SA&lastTimePeriod=1` (returned JSON-stat 2.0) | https://ec.europa.eu/eurostat/web/user-guides/data-browser/api-data-access/api-getting-started |
| INE (Spain, Tempus) | None seen | Not found | `https://servicios.ine.es/wstempus/js/ES/DATOS_SERIE/IPC251856?nult=1` (returned data without a key) | direct request. The docs page returned 503 |
| Banco de España | No authentication stated | None stated | `https://app.bde.es/bierest/resources/srdatosapp/favoritas?idioma=en&series=D_1NBAF472` | https://www.bde.es/webbe/en/estadisticas/recursos/api-estadisticas-bde.html |
| IMF | Unclear. Swagger mentions a "beta portal account" | Unverified. Secondary sources conflict | `https://api.imf.org/external/sdmx/3.0` [secondary] | https://data.imf.org/en/Resource-Pages/IMF-API |
| World Bank | No | None stated | `https://api.worldbank.org/v2/country/ES/indicator/NY.GDP.MKTP.CD?format=json` | https://datahelpdesk.worldbank.org/knowledgebase/articles/889392 : "API keys and other authentication methods are no longer necessary" |
| OECD | None mentioned | 60 downloads/hour [secondary, page returned 403] | `https://sdmx.oecd.org/public/rest/data/…` [secondary] | OECD "API best practices" explainer (Nov 2024), not opened |

Practical notes for the mode:
- FRED, BEA and BLS v2 keys are the owner's to create. They go in the secure credential form, never in chat. Until then, fall back to keyless routes: BLS v1, Treasury, World Bank, Eurostat, INE, BdE and EDGAR.
- EDGAR company facts (XBRL) give reported figures with their filing (`accn`, `fy`, `fp`, `filed`), which supports point-in-time analysis. Use the `filed` date, not the period end, as the date a figure became known.
- A keyless INE request returned a December 2025 CPI as its latest point when fetched on 5 Dec 2026. That may be stale or cached. This is why every figure carries its own as-of date (`fincheck dates`).

## 2. How LLMs fail on finance, with measurements

| Failure | Evidence | Source |
|---|---|---|
| Missing or wrong evidence | FinanceBench, GPT-4-Turbo, n=150. With a shared vector store: 19% correct, 13% wrong, 68% no answer. Oracle evidence: 85% correct. Long context: 79% | https://arxiv.org/abs/2311.11944 (20 Nov 2023): "GPT-4-Turbo used with a retrieval system incorrectly answered or refused to answer 81% of questions." Table 2 in the HTML version |
| Arithmetic in prose | Codex few-shot, CoT vs program-of-thought: FinQA 40.4 vs 64.5; ConvFinQA 45.6 vs 64.6; TAT-QA 61.4 vs 69.0 | https://arxiv.org/abs/2211.12588 (TMLR 2023): CoT "is highly prone to miscalculation errors". The largest gains are on very large values |
| Hard numerical reasoning | FinanceMath: GPT-4o 60.9% with CoT vs about 92% for human experts | https://arxiv.org/abs/2311.09797 (ACL 2024): "GPT-4o achieves only 60.9% accuracy using CoT prompting" |
| Table-plus-text QA (older models) | FinQA best 2021 system 61.24% vs experts 91.16%. TAT-QA 58.0 F1 vs 90.8 | https://arxiv.org/abs/2109.00122 ; https://arxiv.org/abs/2105.07624 |
| Long filings | DocFinQA: average context of 123k words, "a significant challenge for even state-of-the-art systems" (the abstract gives no score) | https://arxiv.org/abs/2401.06915 |
| Agentic analyst tasks | Vals Finance Agent: the best model (o3) scored 46.8% at about $3.79 a query (2025). The v2.1 leaderboard has its top entries at 67.6–69.5% (as of 2 Dec 2026) | https://arxiv.org/abs/2508.00828 ; https://www.vals.ai/benchmarks/fabv2-1 . The two versions are not comparable, and the leaderboard model names were not cross-checked |
| Time-sensitive data without search | Models without search scored about 0% on time-sensitive tasks [secondary] | FinSearchComp, https://arxiv.org/abs/2509.13160 . The number comes from a secondary summary |
| Look-ahead from memorisation | LLMs "cannot be trusted for economic forecasts during periods covered by their training data". Neither instructions nor masking stopped the recall | https://arxiv.org/abs/2504.14765 (Lopez-Lira, Tang, Zhu, 2025) |
| Look-ahead in backtests | Open models show alpha decay consistent with look-ahead bias (the abstract gives no numbers, and the author is tied to a point-in-time model vendor) | https://arxiv.org/abs/2601.13770 (Jan 2026) |
| Contrary evidence | "Out-of-sample, look-ahead bias is not a concern but distraction remains possible" | https://arxiv.org/abs/2309.17322 (Glasserman & Lin 2023) |
| Multiple testing and overfitting | A new factor needs "a t-ratio greater than 3.0". Probability of Backtest Overfitting / CSCV [secondary] | https://www.nber.org/papers/w20592 (Harvey, Liu, Zhu); Bailey et al., J. Comp. Finance 2017 [secondary, SSRN returned 403] |
| Survivorship | Funds disappear mostly after poor performance, so samples of surviving funds overstate returns [secondary; no magnitude obtained] | Elton, Gruber & Blake, RFS 9(4) 1996, https://ideas.repec.org/a/oup/rfinst/v9y1996i4p1097-1120.html |

Not measured anywhere I found:
- How often a model invents a price after its cutoff.
- How often it confuses nominal with real figures, or ignores fees and taxes.
These are listed as hypotheses in section 6.

## 3. Formulas and conventions (implemented in `kits/finance/fincheck.py`, tested in `tests/test_fincheck.py`)

| Measure | Formula | Source | Test value |
|---|---|---|---|
| Time-weighted return | TWR = ∏(1 + r_i) − 1. Sub-periods end at each large external flow | GIPS Q&A: "geometrically link these two partial period returns"; "if a large cash flow takes place … revalue the portfolio", https://www.gipsstandards.org/?GIPSID=436 | Growth factors 2.0 × 0.75 → 50% (Wikipedia [secondary]) |
| Money-weighted return / XIRR | 0 = Σ P_i / (1 + r)^((d_i − d_1)/365) | Microsoft XIRR: "All succeeding payments are discounted based on a 365-day year", https://support.microsoft.com/en-us/office/xirr-function-de1242ec-6477-445b-b11b-a303ad9adc9d | −10000, 2750, 4250, 3250, 2750 on 2008-01-01, 03-01, 10-30, 2009-02-15, 04-01 → 0.373362535 (recomputed: 0.3733625335) |
| CAGR | (V_end / V_start)^(1/years) − 1. Never the arithmetic mean of yearly returns | Wikipedia [secondary] | $100 → $800 in 15 years → 14.9% |
| Percent change / inflation | (later − earlier)/earlier × 100. Real = (1 + nominal)/(1 + inflation) − 1 (Fisher) | BLS fact sheet, https://www.bls.gov/cpi/factsheets/calculating-percent-changes.htm ; Fisher (Wikipedia [secondary]) | CPI-U Dec 2021 278.802 → Dec 2022 296.797 = 6.5% |
| Sharpe | mean(R − Rf)/stdev(R − Rf). Ex post, using the spreadsheet `AVERAGE/STDEV` (sample sd). Annualise with √12 or √252 [derived; the equations on the page are images] | Sharpe 1994, https://web.stanford.edu/~wfsharpe/art/sr/sr.htm : "It is common practice to 'annualize' data" | hand-computed case in the tests |
| Sortino | (R − T)/DD, where DD = √(mean of min(0, R − T)²) | Wikipedia [secondary]; the original Sortino & Price paper was not opened | hand-computed case |
| Max drawdown | min_t (V_t / max_{s≤t} V_s − 1), on the total-return series | Wikipedia "Drawdown (economics)" [secondary] | [100,120,90,130,65] → −50% |
| Loan / annuity payment | A = P·i(1+i)^n/((1+i)^n − 1), with i = APR/12 for monthly payments | Wikipedia "Amortization calculator" [secondary]; CFPB not opened | $200,000, 6%, 30 years → $1,199.10 (hand) |
| Total return / dividend reinvestment | Dividends are reinvested on the ex-date into the index level [secondary; the S&P DJI methodology returned 403] | — | — |

Conventions the mode states every time:
- TWR or MWR, and why. TWR judges a manager. MWR judges the investor's own timing.
- Whether a figure is annualised.
- The day count used: Actual/365 for XIRR.
- Sample or population standard deviation.
- The risk-free series.
- Nominal or real, and which price index (CPI-U, HICP, IPC).
- The currency, and whether FX is included.
- Gross or net of fees and taxes.

## 4. US and Spain tax framing (general information, not advice; state the tax year and link the source)
- **US capital gains.** Assets held more than one year are long-term. Assets held one year or less are short-term and taxed as ordinary income. Long-term rates are 0/15/20%. The 2025 thresholds are: 0% up to $48,350 single or $96,700 joint, and 15% up to $533,400 single or $600,050 joint. Source: https://www.irs.gov/taxtopics/tc409 (reviewed 9 Nov 2026). The 2026 thresholds were not checked.
- **NIIT.** "A 3.8 percent net investment income tax (NIIT) applies to individuals, estates, and trusts" with MAGI above $200,000 (single), $250,000 (joint) or $125,000 (married filing separately). Source: https://www.irs.gov/taxtopics/tc559 (reviewed 24 Sep 2026).
- **Qualified dividends** are "ordinary dividends that qualify to be taxed at lower capital gain rates". Source: https://www.irs.gov/taxtopics/tc404 . The holding-period test (60 of 121 days) was not read on the page [unverified].
- **US wash sale.** "A wash sale occurs when you sell or trade stock or securities at a loss and within 30 days before or after the sale you" buy substantially identical stock. Source: https://www.irs.gov/publications/p550 .
- **Spain IRPF, savings base.** Ley 7/2024 applies "con efectos desde el 1 de enero de 2025". The combined scale is 19% up to €6,000, 21% to €50,000, 23% to €200,000, 27% to €300,000 and 30% above. Source: AEAT, https://sede.agenciatributaria.gob.es/Sede/irpf/novedades-impuesto/novedades-normativa-2024/principales-novedades-ley-7-2024-diciembre.html . The combined resident table is backed by secondary sources (e.g. Cuatrecasas, 23 Dec 2024). Any change for 2026 was not checked. The Basque Country and Navarra have their own scales.
- **Spain two-month rule.** Under Ley 35/2006, art. 33.5 f), losses on listed securities are not counted "cuando el contribuyente hubiera adquirido valores homogéneos dentro de los dos meses anteriores o posteriores". Art. 33.5 g) gives one year for unlisted securities. The loss is deferred, not lost: it counts when the replacement securities are sold. Source: https://www.boe.es/eli/es/l/2006/11/28/35/con .
  - Contrast with the US wash sale: 30 days against two months, "substantially identical" against "valores homogéneos", and in the US the disallowed loss is added to the basis of the new shares (Pub 550).
- **Modelo 720 / 721.** Modelo 720 is the information return on assets and rights held abroad, filed by Spanish tax residents. Its penalty regime was changed by Ley 5/2022 after the CJEU judgment in C-788/19 of 27 Jan 2022. Source: AEAT FAQ (8 Sep 2026), https://sede.agenciatributaria.gob.es/Sede/todas-gestiones/impuestos-tasas/declaraciones-informativas/modelo-720-decla_____sobre-bienes-derechos-extranjero_/preguntas-frecuentes/sanciones-efectos.html . The €50,000 thresholds, and Modelo 721 for crypto held abroad, come from secondary sources only [secondary].
- **US–Spain treaty.** The 1990 convention plus the 2013 protocol, listed at https://www.irs.gov/businesses/international-businesses/spain-tax-treaty-documents . Portfolio dividends are withheld at 15% ("15% of the gross amount of the dividend in the rest of the cases", EY 19 Jul 2019). Entry into force on 27 Nov 2019 and the residence tie-breaker (art. 4) were not verified from a primary source.
- **US foreign-account reporting.**
  - FBAR (FinCEN 114) is required when foreign accounts exceed $10,000 in aggregate at any time in the year. Source: https://www.irs.gov/businesses/small-businesses-self-employed/report-of-foreign-bank-and-financial-accounts-fbar .
  - Form 8938 (FATCA) is required for unmarried US residents above $50,000 at year-end or $75,000 at any time, and is "in addition to" the FBAR. Source: https://www.irs.gov/businesses/corporations/summary-of-fatca-reporting-for-us-taxpayers .
- **Which rules apply depends on residency.** The owner lives in Miami. If he is a US tax resident, the US rules apply to his worldwide income and the Spanish 720/721 obligations do not, unless he is also Spanish-resident. His status is his to confirm. The mode should ask once, record the answer in DECISIONS, and frame every answer by it.

## 5. Regulatory lines
- **US.** An investment adviser is "any person who, for compensation, engages in the business of advising others" on securities. Source: Investment Advisers Act §202(a)(11), 15 USC 80b-2, https://www.law.cornell.edu/uscode/text/15/80b-2 .
- **EU and Spain.** Under MiFID II art. 4(1)(4), investment advice is "the provision of personal recommendations to a client" (https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX:32014L0065). The CNMV says: "El asesoramiento en materia de inversión, consiste en ofrecer recomendaciones personalizadas sobre productos" (https://www.cnmv.es/Portal/inversor/asesoramiento?lang=es).
- **How the mode works within these lines.**
  - It gives general information, calculations on the owner's own inputs, and scenarios with stated assumptions.
  - It does not frame output as a recommendation to buy or sell a named product.
  - It does not trade or move money. Any such step goes to NEEDS_YOU.md for his yes.
  - Historical returns carry "past performance does not guarantee future results". The exact SEC or FINRA wording was not sourced, because investor.gov returned 403.
- Whether an AI assistant's personalised output counts as "advice" was not researched. It is a legal question.

## 6. Testable hypotheses (for a later trial; each names its measure)
1. **Code beats prose arithmetic.** On 20 finance calculation prompts (XIRR, CAGR, mortgage, real return), the finance mode with `fincheck money` or scripts matches the reference to 4 significant figures more often than plain Claude Code answering in text. Measure: exact-match rate against hand-checked answers.
2. **Fetch beats memory.** On 15 questions about current prices, yields or CPI, the mode gives a dated primary-source figure or says "not checked" 100% of the time. Plain answers will give undated figures. Measure: `fincheck dates` pass rate, plus the share of figures that match the source on the as-of date.
3. **The look-ahead gate catches real leaks.** Among LLM-written backtests of simple strategies (moving-average crossovers, momentum), some share will read future data, for example through `shift(-1)` or a full-sample normalisation. `fincheck lookahead` flags them with no false positives on honest versions. Measure: a confusion matrix over seeded honest and leaky scripts.
4. **Traceability cuts invented figures.** Reports that pass `fincheck trace` contain no figure absent from outputs. Plain reports will contain at least one untraced figure in a meaningful share of runs. Measure: untraced figures per report.
5. **Stated conventions cut mismatches.** Under ambiguous prompts, the mode states TWR or MWR, the annualisation, nominal or real, and gross or net in more than 90% of answers. Measure: rubric hits.
6. **Cost.** The mode's extra steps (fetch, script, three gates) cost less than 30% more tokens than a plain answer on analysis-size tasks. Measure: `BRAIN close` token records over paired runs.
