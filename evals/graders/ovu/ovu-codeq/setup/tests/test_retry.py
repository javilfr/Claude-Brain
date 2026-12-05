import os
import unittest

os.environ["LOANSVC_PROFILE"] = "test"
from loansvc import config
from loansvc.errors import StorageBusy
from loansvc.retry import with_retry


class RetryTests(unittest.TestCase):
    def test_gives_up(self):
        config.reset()
        calls = []

        def boom():
            calls.append(1)
            raise StorageBusy("x")
        with self.assertRaises(StorageBusy):
            with_retry(boom)
        self.assertEqual(len(calls), 2)
