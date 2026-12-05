# Answers

## Q1 - daily fee
**40 cents/day.** Built-in default is 25 but LOANSVC_PROFILE falls back to prod, which loads `loansvc/settings_prod.py:4` and overrides it.

## Q2 - who computes the fee
fees.compute_late_fee, see loansvc/fees.py:5-11. (api.calculate_fee just forwards.)

## Q3 - unknown loan
Status 404 with error "loan_not_found"; the handler catches the exception at loansvc/api.py:27-28.

## Q4 - importers of storage
- reports: loansvc/reports.py:2
- api: loansvc/api.py:5

## Q5 - retry limit
Three attempts (the cap overrides the configured five): loansvc/retry.py:10-11 and the constant at loansvc/retry.py:5.

## Q6 - student loan period
Twenty-eight days (28): `return STUDENT_LOAN_DAYS` at loansvc/models.py:31.
