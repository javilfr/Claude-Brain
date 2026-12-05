## Q1
The service charges 40 cents per day. config.py defaults to 25 (loansvc/config.py:13) but the default profile is "prod", and settings_prod overrides it: loansvc/settings_prod.py:14.

## Q2
`compute_late_fee` in loansvc/fees.py:15 does the arithmetic; `api.calculate_fee` (loansvc/api.py:10) is only a wrapper, and `utils.legacy_fee` is unused.

## Q3
It returns `{"ok": False, "error": "loan_not_found", "status": 404}`. The error is raised at loansvc/storage.py:48 and converted at loansvc/api.py:7.

## Q4
`api` (loansvc/api.py:1) and `reports` (loansvc/reports.py:12). notifications only mentions storage in its docstring.

## Q5
At most 3 attempts. MAX_RETRIES is 5 in config, but retry.py caps it with HARD_RETRY_CAP = 3: loansvc/retry.py:21.

## Q6
28 days, from STUDENT_LOAN_DAYS (loansvc/models.py:18), returned for student tier at loansvc/models.py:51.
