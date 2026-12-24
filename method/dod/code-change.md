# Definition of done: Code change

For the reviewer, beside the requirements, and for an audit. Each item is yes or no, with evidence where it says so.

- [ ] For a bug: was the failure reproduced first (a failing check), and does the same check now pass?
- [ ] Does every requirement this change serves have a check that ran, with its evidence recorded?
- [ ] Is there a green recorded run on exactly this code: the whole suite by `BRAIN check smoke`, or the gates by `BRAIN release --run-gates`? The runs are listed in `.brain/log/gates.jsonl`.
- [ ] Is no test skipped, deleted or weakened, unless a requirement or a decision gives the reason?
- [ ] Are there no TODO stubs, placeholders or fake implementations in shipped code?
- [ ] Was every new library call or dependency checked against current documentation, and does it resolve?
- [ ] Does the diff touch only files a requirement explains?
- [ ] Does the report list behaviour changes from the diff, including small ones?
