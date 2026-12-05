# Brief W4: router families for finance and personal requests

Worker chat (Opus, low effort). Read `CLAUDE.md`, `docs/plan/uses/MODES.md`, `engine/route.py`, `tests/test_route.py`, `evals/routing.jsonl` and how it is tested.

Today `engine/route.classify` has families software, data, knowledge, language, operations, career; "What is the S&P 500 PE ratio today?" routes to software, "Backtest a 60/40 portfolio since 2000" to tier 0 software.

## Deliver (commit and push often)
1. Add family `finance` (economy and investment, English and Spanish vocabulary: stocks, acciones, ETF, fund, fondo, portfolio, cartera, invest, invertir, inversión, dividends, mortgage, hipoteca, retirement, jubilación, pension, inflation, inflación, interest rate, tipos de interés, GDP, PIB, recession, bonds, bonos, crypto, bitcoin, taxes on gains, IRPF, budget, presupuesto, savings, ahorro, backtest, valuation, DCF, P/E, earnings, 10-K, Fed, ECB/BCE, S&P, Nasdaq, IBEX, real estate, alquiler vs comprar...) with task classes `finance.market` (macro and market questions), `finance.analysis` (company, fund, valuation), `finance.personal` (personal finance calculations, budget, mortgage, retirement, tax framing), `finance.backtest` (strategies, backtests), `finance.tool` (trackers, dashboards, calculators as software).
2. Add family `personal` (health, fitness, diet, travel, trip, viaje, recipes, receta, purchases, which to buy, relationships, learning a skill, study plan, learn) with classes `personal.advice`, `personal.learning`.
3. Verbs: "backtest", "calcula/calculate", "compare" must make a task, not tier 0. Keep the lean-low rule: questions stay tier 0.
4. Family precedence: a finance tool ("build me a portfolio tracker app") is family finance, class finance.tool, tier 2. Do not break existing families: every existing test and every line of `evals/routing.jsonl` must still pass.
5. Add at least 40 new lines to `evals/routing.jsonl` (finance and personal, ~40% Spanish) and tests in `tests/test_route.py`.

## Acceptance (run, paste output)
`python3 -m unittest tests.test_route -q && python3 -m unittest discover -s tests -q 2>&1 | tail -3 && python3 bin/brain doctor 2>&1 | tail -3`

Do not edit `CLAUDE.md`, `memory/`, `owner/`, `stats/`, `playbooks/`. No pull request. End with before/after examples and your branch name.
