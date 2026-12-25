
# Hook markers (engine/hookstate.py) live in a temporary folder keyed by session
# id; tests reuse ids like "sess-1", so each test process gets its own folder.
import os as _os
import tempfile as _tempfile
_os.environ["BRAIN_HOOK_STATE"] = _tempfile.mkdtemp(prefix="brain-hookstate-")
_os.environ["BRAIN_WEEK"] = "off"   # no test asks the service how much of the week is used

# No test reaches a real server, and none lands what the chat that runs it has recorded: one that ran
# `checkpoint --push` with the program of this folder put a line on the brain's public main (22 December).
_os.environ["BRAIN_HANDS_OFF"] = _os.path.dirname(_os.path.dirname(_os.path.realpath(__file__)))
_n = int(_os.environ.get("GIT_CONFIG_COUNT") or 0)
for _n, _url in enumerate(("http", "ssh:", "git:", "git@"), _n):
    _os.environ[f"GIT_CONFIG_KEY_{_n}"], _os.environ[f"GIT_CONFIG_VALUE_{_n}"] = "url.file:///no-test-pushes/.pushInsteadOf", _url
_os.environ["GIT_CONFIG_COUNT"] = str(_n + 1)
_os.environ.pop("CLAUDE_CODE_REMOTE", None)  # engine/size.py: the settings of the chat that runs the tests are not theirs
