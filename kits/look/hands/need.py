"""need.py: a fresh cloud machine has numpy and Pillow and none of the rest. Whoever draws fetches it with the first call, once, about twenty seconds."""
import fcntl, importlib, os, subprocess, sys
from importlib.util import find_spec
WHAT = dict(numpy='numpy', PIL='pillow', cv2='opencv-python-headless', scipy='scipy', numba='numba')


def need(**what):
    """need(module='package') -> after it the module can be imported"""
    gone = lambda: [p for m, p in what.items() if not find_spec(m)]
    if not gone():
        return
    home = os.path.join(os.path.expanduser('~'), '.cache', 'look')
    os.makedirs(home, exist_ok=True)
    with open(os.path.join(home, 'need.lock'), 'w') as f:
        fcntl.flock(f, fcntl.LOCK_EX)              # three who start at once fetch it once
        importlib.invalidate_caches()
        if gone():
            print('fetching', ', '.join(gone()), file=sys.stderr, flush=True)
            subprocess.run([sys.executable, '-m', 'pip', 'install', '-q', '--disable-pip-version-check', *gone()], check=True)
            importlib.invalidate_caches()


need(**WHAT)
