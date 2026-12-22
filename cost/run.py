"""Module 7: run each task with two Claude Code setups, record cost and correctness.

    python3 cost/run.py            all runs (finished runs are skipped)
    python3 cost/run.py --table    print the table from saved results

Each run starts from the last commit before Module 7, in a separate worktree (../vbs-bench).
The recorded runs were made before cost/ was committed, so the agent could not find the
hidden tests. On a rerun they are in git history: check that the agent didn't read them.
"""
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
COST = REPO / "cost"
BENCH = REPO.parent / "vbs-bench"
BASE = "84d9ddcb1234669287832423a1dbf6413b10cfaf"  # main before Module 7
RESULTS = COST / "results"
TASKS = json.loads((COST / "tasks.json").read_text())
MODES = {"full": [], "safe": ["--safe-mode"]}
SUFFIX = " Add tests and run them with .venv/bin/pytest. Do not commit."
# Auto memory off, so one run can't leave notes for the next.
ENV = {**os.environ, "CLAUDE_CODE_DISABLE_AUTO_MEMORY": "1"}


def git(*args: str, cwd: Path = BENCH) -> str:
    return subprocess.run(["git", *args], cwd=cwd, check=True, capture_output=True, text=True).stdout


def reset(base: str) -> None:
    git("reset", "-q", "--hard", base)
    git("clean", "-fdxq", "-e", ".venv")


def claude(prompt: str, mode: str) -> dict:
    cmd = ["claude", *MODES[mode], "-p", prompt, "--model", "sonnet",
           "--permission-mode", "acceptEdits",
           "--allowedTools", "Bash(.venv/bin/pytest *)",
           "--output-format", "json"]
    r = subprocess.run(cmd, cwd=BENCH, env=ENV, capture_output=True, text=True,
                       stdin=subprocess.DEVNULL, timeout=1200)
    try:
        out = json.loads(r.stdout)
    except json.JSONDecodeError:
        sys.exit(f"claude returned no JSON:\n{r.stdout}\n{r.stderr}")
    if out.get("is_error"):
        sys.exit(f"claude reported an error, stopping: {out.get('result')}")
    return out


def pytest(*args: str) -> tuple[bool, str]:
    r = subprocess.run([".venv/bin/pytest", "-q", "-p", "no:cacheprovider", *args],
                       cwd=BENCH, capture_output=True, text=True)
    return r.returncode == 0, r.stdout + r.stderr


def grade(task: str, base: str) -> tuple[dict, str]:
    """Hidden tests, then the original tests as they are on main."""
    hidden = BENCH / "tests" / "test_acceptance_hidden.py"
    shutil.copy(COST / "acceptance" / f"test_{task}.py", hidden)
    ok_hidden, log1 = pytest(str(hidden))
    git("checkout", "-q", base, "--", "tests")
    names = ["test_wallet.py", "test_wallet_properties.py", "test_wallet_stateful.py"]
    if task != "fractional":  # that task changes the function test_odds.py calls
        names.append("test_odds.py")
    ok_old, log2 = pytest(*[f"tests/{n}" for n in names])
    return {"hidden_pass": ok_hidden, "existing_pass": ok_old}, log1 + "\n=== existing ===\n" + log2


def summary(out: dict) -> dict:
    u = out["usage"]
    return {"cost": out["total_cost_usd"], "turns": out["num_turns"],
            "seconds": round(out["duration_ms"] / 1000),
            "fresh": u["input_tokens"], "write": u["cache_creation_input_tokens"],
            "read": u["cache_read_input_tokens"], "output": u["output_tokens"]}


def table() -> None:
    print("| Task | Setup | Cost | Turns | Seconds | Cache write | Cache read | Output | Hidden tests | Existing tests |")
    print("|---|---|---|---|---|---|---|---|---|---|")
    totals = {m: [0.0, 0, 0] for m in MODES}
    for task in TASKS:
        for mode in MODES:
            f = RESULTS / f"{task}-{mode}.json"
            if not f.exists():
                continue
            s = json.loads(f.read_text())
            mark = lambda ok: "pass" if ok else "FAIL"
            print(f"| {task} | {mode} | ${s['cost']:.4f} | {s['turns']} | {s['seconds']} | {s['write']:,} | "
                  f"{s['read']:,} | {s['output']:,} | {mark(s['hidden_pass'])} | {mark(s['existing_pass'])} |")
            t = totals[mode]
            t[0] += s["cost"]
            t[1] += s["hidden_pass"] and s["existing_pass"]
            t[2] += 1
    print()
    for mode, (cost, passed, n) in totals.items():
        print(f"{mode}: ${cost:.4f} total, {passed}/{n} correct")


def main() -> None:
    base = BASE
    if not BENCH.exists():
        git("worktree", "add", "-q", "--detach", str(BENCH), base, cwd=REPO)
    if not (BENCH / ".git").is_file():
        sys.exit(f"{BENCH} exists but is not a git worktree; not touching it")
    if not (BENCH / ".venv").exists():
        (BENCH / ".venv").symlink_to(REPO / ".venv")
    RESULTS.mkdir(exist_ok=True)

    reset(base)
    ok, log = pytest("tests")
    if not ok:
        sys.exit("existing tests fail on main, fix that first:\n" + log)

    todo = [(t, m) for i, t in enumerate(TASKS)
            for m in (list(MODES) if i % 2 == 0 else list(MODES)[::-1])
            if not (RESULTS / f"{t}-{m}.json").exists()]
    for mode in {m: None for _, m in todo}:
        w = summary(claude("Reply with OK only.", mode))
        print(f"warm-up {mode}: ${w['cost']:.4f}, {w['fresh'] + w['write'] + w['read']:,} startup tokens", flush=True)

    for n, (task, mode) in enumerate(todo, 1):
        print(f"[{n}/{len(todo)}] {task} / {mode} ...", end=" ", flush=True)
        reset(base)
        out = claude(TASKS[task] + SUFFIX, mode)
        git("add", "-N", "--", ".", ":!.venv")
        patch = git("diff", base)
        result, log = grade(task, base)
        (RESULTS / f"{task}-{mode}.patch").write_text(patch)
        (RESULTS / f"{task}-{mode}.log").write_text(log)
        s = {**summary(out), **result, "raw": out}
        (RESULTS / f"{task}-{mode}.json").write_text(json.dumps(s, indent=2))
        print(f"${s['cost']:.4f}, hidden {'pass' if s['hidden_pass'] else 'FAIL'}, "
              f"existing {'pass' if s['existing_pass'] else 'FAIL'}", flush=True)
    reset(base)
    print()
    table()


if __name__ == "__main__":
    table() if "--table" in sys.argv else main()
