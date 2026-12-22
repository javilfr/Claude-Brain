
# Hook markers (engine/hookstate.py) live in a temporary folder keyed by session
# id; tests reuse ids like "sess-1", so each test process gets its own folder.
import os as _os
import tempfile as _tempfile
_os.environ["BRAIN_HOOK_STATE"] = _tempfile.mkdtemp(prefix="brain-hookstate-")
_os.environ["BRAIN_WEEK"] = "off"   # no test asks the service how much of the week is used
