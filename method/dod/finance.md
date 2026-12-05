# Definition of done: Finance (economy and investment)

Read before delivering anything about markets, macro data, companies, funds, personal finance, portfolios, backtests or tax. Includes `data-analysis.md` for any analysis and `research-memo.md` for any memo. `FC` means `python3 <brain>/kits/finance/fincheck.py`. Background and sources: `docs/research/uses/02-finance-mode.md`.

## Every size
- [ ] Is every market or macro figure dated (as-of date) and sourced, preferably from a primary source (FRED, BLS, BEA, Treasury, SEC EDGAR, ECB, Eurostat, INE, Banco de España, IMF, World Bank, OECD)? No price, rate or index level from memory: fetch it or say it is not checked.
- [ ] Was every computed number produced by a tool (script, `FC money`), never by mental arithmetic?
- [ ] Are nominal and real, gross and net (fees, taxes, FX), and the currency stated wherever they change the answer?
- [ ] Are assumptions (return, inflation, horizon, rates) written next to the result, with a range or a sensitivity line where they drive it?
- [ ] Does tax or investment content say it is general information, not personalised advice, name the jurisdiction and tax year, and point to the official source (IRS, Agencia Tributaria, BOE)?
- [ ] Are risks and uncertainty stated, including "past performance does not guarantee future results" for any historical return?
- [ ] No trade, transfer, purchase or account change without the owner's yes in `NEEDS_YOU.md`.

## By size
| Size | Done also means | Check |
|---|---|---|
| Quick answer | Figures fetched this session with date and source, or labelled unchecked; the answer names what would change it | `FC dates answer.md` when saved |
| Analysis (company, fund, macro, personal finance) | One script rebuilds every number from saved raw data with the pull date; ratios match a second computation or the filing; assumptions table | `FC trace REPORT.md outputs/` and `FC dates REPORT.md` |
| Calculator or tool | Each formula matches a hand-checked case in a test (cite the source of the expected value); edge cases: zero rate, negative flows, leap years, no sign change | the project's tests, plus `FC money` cross-check of one case |
| Backtest | No look-ahead (signals use data up to the decision time only); survivorship-free or the bias named; costs, slippage and taxes included; out-of-sample or walk-forward period held back and reported apart; number of variants tried reported | `FC lookahead strategy.py prices.csv`, then `FC trace` on the report |
| Dashboard | Each tile shows its as-of date and source; the data refresh is scripted and its last run time visible; numbers match the analysis script | `FC trace` on an exported snapshot; screenshot at phone size |
| Memo | `research-memo.md` met; returns stated as TWR or MWR (say which), annualised or not (say which) | `FC dates memo.md` and `FC trace memo.md outputs/` where it reports computed figures |

## Conventions to get right
- TWR (geometric linking, judges the manager) versus MWR/XIRR (judges the investor's own timing); say which one is reported.
- CAGR = (end/begin)^(1/years) − 1; never an arithmetic mean of yearly returns as a growth rate.
- Sharpe: sample standard deviation of excess returns, annualised by √12 (monthly) or √252 (daily); state the risk-free series.
- Max drawdown on the total-return series (dividends reinvested), as a negative percentage with peak and trough dates.
- Real return = (1 + nominal)/(1 + inflation) − 1, with the price index named (CPI-U, HICP, IPC).
- Mortgages and annuities: PMT = P·r/(1 − (1+r)^−n) with r per period; state the day count and whether the rate is nominal or effective (TAE).
