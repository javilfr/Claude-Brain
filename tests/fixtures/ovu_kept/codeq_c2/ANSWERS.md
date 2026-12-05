# Answers

## Q1
With no environment variables, the profile defaults to `prod` (`DEFAULTS["PROFILE"]`), and the prod override replaces the built-in 25 with **40 cents/day**. The 25 in `config.DEFAULTS` is not what is charged. Set at `loansvc/settings_prod.py:4`; profile choice at `loansvc/config.py:24`, merge at `loansvc/config.py:27`. (Built-in 25 is at `loansvc/config.py:13`, overridden.)

## Q2
`compute_late_fee` in `loansvc/fees.py` does the arithmetic (`days_late * DAILY_FEE_CENTS`, capped by `MAX_FEE_CENTS`): `loansvc/fees.py:10`. `api.calculate_fee` (`loansvc/api.py:11`) is only a wrapper.

## Q3
It returns `{"ok": False, "error": "loan_not_found", "status": 404}`, i.e. status 404, error code `loan_not_found`. `LoanNotFound` is raised in `loansvc/storage.py:28` and converted to the response in `loansvc/api.py:27-28`.

## Q4
Two modules import `storage`: `loansvc/api.py:5` (`from .storage import Store`) and `loansvc/reports.py:2` (`from . import storage`). `notifications.py` only mentions storage in a docstring (not an import); `cli.py` imports `api` and `reports`, not storage.

## Q5
At most **3** attempts. Default `MAX_RETRIES` is 5 (`loansvc/config.py:15`, not overridden in prod), but the limit is enforced in `loansvc/retry.py:11` as `min(wanted, HARD_RETRY_CAP)` with `HARD_RETRY_CAP = 3` at `loansvc/retry.py:5`; the loop is `loansvc/retry.py:13`.

## Q6
**28 days**, decided by `STUDENT_LOAN_DAYS = 28` (`loansvc/models.py:8`) returned for tier `student` in `loansvc/models.py:30-31` (`loan_days_for`). Other members get `LOAN_DAYS` (14).
