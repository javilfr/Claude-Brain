## Q1
The service charges **40 cents/day**. With no env vars the profile defaults to `prod` (`loansvc/config.py:10`, used at `loansvc/config.py:24-27`), and the prod profile overrides the built-in 25 (`loansvc/config.py:13`) with 40 at `loansvc/settings_prod.py:4`.

## Q2
`compute_late_fee` in `loansvc/fees.py` does the arithmetic (`loansvc/fees.py:5`, multiplication and cap at `loansvc/fees.py:11-12`). `api.calculate_fee` (`loansvc/api.py:10-11`) is only a wrapper.

## Q3
It returns `{"ok": False, "error": "loan_not_found", "status": 404}`, so status 404 and error code `loan_not_found`. `LoanNotFound` is raised at `loansvc/storage.py:28` and turned into the response at `loansvc/api.py:27-28`.

## Q4
Two modules import `storage`:
- `loansvc/reports.py:2` (`from . import storage`)
- `loansvc/api.py:5` (`from .storage import Store`)

## Q5
At most **3** attempts. `MAX_RETRIES` is 5 by default (`loansvc/config.py:15`) and the prod profile doesn't override it (`loansvc/settings_prod.py:3-7`). `HARD_RETRY_CAP = 3` (`loansvc/retry.py:5`) caps it, and the limit is enforced at `loansvc/retry.py:11-13`. `Store.save_loan` calls this at `loansvc/storage.py:43`.

## Q6
**28 days**. `loansvc/models.py:30-31` decides it, returning `STUDENT_LOAN_DAYS`, which is defined at `loansvc/models.py:8`. It does not use the `LOAN_DAYS` config value of 14.
