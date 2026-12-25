cat head.py engine.py craft.py things.py tail.py > thread.py 2>/dev/null; sed -i '/^cv2.setNumThreads(1)$/!b' thread.py; python3 -m py_compile thread.py
