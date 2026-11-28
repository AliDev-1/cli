"""Run identical tests and builds on baseline and current source trees."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time

root = Path.cwd()
out = root / "case-study-3-track-a/evidence-tests"
out.mkdir(exist_ok=True)
base = Path("/tmp/cs3-test-baseline")
subprocess.run(["git", "worktree", "add", "--detach", str(base),
                "5b604c37c6c67e18e7c3e9aee6c88a8c22b98345"], check=True)
testname = "test_usage_clone_regression.py"
shutil.copy(root / "tests" / testname, base / "tests" / testname)
env = dict(os.environ, PYTHONPATH=str(root / "case-study-3-track-a"))
def run(args, cwd, name):
    env["CS3_RESULTS"] = str(out / (name + ".json"))
    start = time.perf_counter()
    p = subprocess.run(args, cwd=cwd, env=env, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    (out / (name + ".log")).write_text(p.stdout)
    (out / (name + ".command.json")).write_text(json.dumps(dict(command=args,cwd=str(cwd),exit_code=p.returncode,seconds=time.perf_counter()-start), indent=2))
    print(name, "exit", p.returncode)
    print(p.stdout[-18000:])
    return p.returncode

run([sys.executable, "-m", "pip", "freeze"], root, "dependencies")
results = {}
for label, directory in [("baseline", base), ("refactored", root)]:
    install = run([sys.executable, "-m", "pip", "install", "--no-deps", "--no-build-isolation", "-e", "."], directory, label+"-install")
    focused = run([sys.executable, "-m", "pytest", "-o", "addopts=", "-q", "-p", "selection",
                   "tests/"+testname, "tests/test_cli_ui.py"], directory, label+"-focused")
    suite = run([sys.executable, "-m", "pytest", "-o", "addopts=", "-q", "--doctest-modules", "--disable-warnings", "-p", "selection",
                 "httpie", "tests"], directory, label+"-suite")
    build = run([sys.executable, "-m", "build", "--wheel", "--no-isolation", "--outdir", str(out/(label+"-wheel"))], directory, label+"-build")
    results[label] = dict(install=install, focused=focused, suite=suite, build=build)
a = json.loads((out/"baseline-suite.json").read_text())
b = json.loads((out/"refactored-suite.json").read_text())
key = lambda x: (x["nodeid"], x["phase"])
am = {key(x):x for x in a["outcomes"]}
bm = {key(x):x for x in b["outcomes"]}
changes = [dict(key=k,before=am.get(k),after=bm.get(k)) for k in sorted(am.keys() | bm.keys()) if am.get(k)!=bm.get(k)]
results["changed_outcomes"] = changes
(out/"comparison.json").write_text(json.dumps(results, indent=2))
print("FINAL COMPARISON", json.dumps(results))
sys.exit(1 if changes or any(v for k in ("baseline","refactored") for v in results[k].values()) else 0)
