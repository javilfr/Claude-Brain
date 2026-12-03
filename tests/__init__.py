"""The suite must not depend on the shell it is started from: a lead working
on the brain alone exports BRAIN_PROJECT=none, and four tests that detect a
project then failed, which settled three sound hires as failed (2026-12-03).
Tests that need the variable set it themselves."""
import os

os.environ.pop("BRAIN_PROJECT", None)
