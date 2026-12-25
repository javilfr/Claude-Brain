"""hookprobe.py <box>: one tiny chat with a helper; which hooks of an additional folder are run for the helper's calls"""
import subprocess, sys
from pathlib import Path
sys.path.insert(0, "BRAIN"); sys.dont_write_bytecode = True
from evals import run_whole as W
R = Path(sys.argv[1]); U = R / "user"
env = {**W.clean_env(), "HOME": str(R / "home"), "TMPDIR": str(R / "tmp"), "CLAUDE_CODE_TMPDIR": str(R / "tmp"), "CLAUDE_CODE_ADDITIONAL_DIRECTORIES_CLAUDE_MD": "1", "GH_TOKEN": "none", "GH_HOST": "github.invalid", "CLAUDE_CODE_PRINT_BG_WAIT_CEILING_MS": "0"}
env.pop("CLAUDE_CONFIG_DIR", None)
p = subprocess.run(["claude", "-p", "Probe: load the skill `probe` and do what it says.", "--output-format", "stream-json", "--verbose", "--model", "claude-haiku-5-5", "--max-turns", "12", "--max-budget-usd", "0.5",
    "--permission-mode", "dontAsk", "--allowedTools", "Bash,Agent,Skill,Read", "--add-dir", str(U / "proj"), "--add-dir", str(U / "Brain")], cwd=U, env=env, stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=100)
(R / "out.jsonl").write_text(p.stdout); print(p.returncode, p.stderr[-300:])
