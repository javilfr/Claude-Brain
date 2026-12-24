# Definition of done: Finance (economy and investment)

Read before delivering a backtest, a calculator, a dashboard, a memo, or an analysis of several parts about markets, macro data, companies, funds, portfolios, personal finance or tax. For a single question the `brain-finance` skill and the row "Quick answer" below are enough. Includes `data-analysis.md` for any analysis and `research-memo.md` for any memo. `FC` means `python3 <brain>/kits/finance/fincheck.py`. Free official data without a key (EDGAR, Treasury, Eurostat, INE, World Bank), with ready addresses, and US and Spanish tax rules with their dates: `docs/research/uses/02-finance-mode.md`. Its US limits are those of 2025: look up the year you need.

## Every size
- [ ] Is every market or macro figure dated (as-of date) and sourced, preferably from a primary source (FRED, BLS, BEA, Treasury, SEC EDGAR, ECB, Eurostat, INE, Banco de España, IMF, World Bank, OECD)? No price, rate or index level from memory: fetch it or say it is not checked.
- [ ] Are nominal and real, gross and net (fees, taxes, FX), and the currency stated wherever they change the answer?
- [ ] Are assumptions (return, inflation, horizon, rates) written next to the result, with a range or a sensitivity line where they drive it?
- [ ] Does tax or investment content say it is general information, not personalised advice, name the jurisdiction and tax year, and point to the official source (IRS, Agencia Tributaria, BOE)?
- [ ] Are risks and uncertainty stated, including "past performance does not guarantee future results" for any historical return?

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
Say beside the number which one it is:
- Returns: TWR (judges the manager) or MWR/XIRR (judges the investor's own timing), annualised or not. Yearly growth is CAGR, never the mean of yearly returns.
- Sharpe: the risk-free series, and whether the returns are monthly or daily.
- Drawdown: on total return (dividends reinvested), with the dates of peak and trough.
- Real return: the price index (CPI-U, HICP, IPC).
- Mortgages and annuities: nominal or effective rate (TAE), and the day count.

`FC money` computes TWR, XIRR, CAGR, drawdown, Sharpe, Sortino, payments and real returns. The rest is yours: `sharpe` takes returns as monthly unless you add `--periods 252` for daily ones, `payment` wants the rate per period, `mdd` prints positions instead of dates, `xirr` always counts 365 days, and nothing in it computes the TAE or annualises a TWR.
