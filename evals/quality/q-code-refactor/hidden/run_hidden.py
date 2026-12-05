"""Run the hidden suite against a pricing.py folder; print {"groups": {name: [passed, total]}}."""
import json
import sys
import unittest

sys.path[:0] = [sys.argv[1], sys.argv[2]]  # the output's folder first, then the hidden folder
sys.dont_write_bytecode = True
suite = unittest.defaultTestLoader.loadTestsFromName("test_hidden")
groups = {}


def walk(s):
    for t in s:
        if isinstance(t, unittest.TestSuite):
            yield from walk(t)
        else:
            yield t


tests = list(walk(suite))
for t in tests:
    r = unittest.TestResult()
    t.run(r)
    g = type(t).__name__
    ok = not r.failures and not r.errors
    groups.setdefault(g, [0, 0])
    groups[g][0] += ok
    groups[g][1] += 1
print(json.dumps({"groups": groups}))
