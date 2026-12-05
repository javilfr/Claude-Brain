`pairs.py` is used by the nightly settlement report. It is correct but too slow on
the full day's data (about 200 000 amounts). Run the tests with
`python3 -m unittest discover -s tests` from this folder.
