"""Reproduce the CPD experiment. Run from the repository root."""
import datetime
import json
import pathlib
import subprocess
import time
import xml.etree.ElementTree as ET

BASE = "5b604c37c6c67e18e7c3e9aee6c88a8c22b98345"
OUT = pathlib.Path("case-study-3-track-a/evidence")
OUT.mkdir(parents=True, exist_ok=True)
PMD = "/tmp/pmd-bin-7.29.0/bin/pmd"

def command(args, name):
    start = time.perf_counter()
    p = subprocess.run(args, text=True, capture_output=True)
    record = dict(command=args, exit_code=p.returncode, seconds=round(time.perf_counter()-start, 4),
                  utc=datetime.datetime.now(datetime.timezone.utc).isoformat())
    (OUT / (name + ".stdout")).write_text(p.stdout)
    (OUT / (name + ".stderr")).write_text(p.stderr)
    (OUT / (name + ".command.json")).write_text(json.dumps(record, indent=2))
    return p, record

baseline = pathlib.Path("/tmp/cs3-baseline")
subprocess.run(["git", "worktree", "add", "--detach", str(baseline), BASE], check=True)
p, _ = command([PMD, "--version"], "pmd-version")
print(p.stdout, p.stderr)
p, _ = command([PMD, "cpd", "--help"], "cpd-help")
print(p.stdout)
files = subprocess.check_output(["git", "ls-tree", "-r", "--name-only", BASE, "httpie/"], text=True).splitlines()
files = [f for f in files if f.endswith(".py")]
(OUT/"scope.json").write_text(json.dumps(dict(baseline=BASE, files=files, count=len(files)), indent=2))
print("Production Python files:", len(files))
results = []
for revision, root in [("baseline", baseline), ("current", pathlib.Path.cwd())]:
    variants = [("exact", []), ("identifiers", ["--ignore-identifiers"]),
                ("literals", ["--ignore-literals"]), ("both", ["--ignore-identifiers", "--ignore-literals"])]
    for threshold in [25, 50, 100]:
        for variant, flags in variants:
            if revision == "current" and variant != "exact":
                continue
            name = f"{revision}-{threshold}-{variant}"
            args = [PMD, "cpd", "--minimum-tokens", str(threshold), "--dir", str(root/"httpie"),
                    "--language", "python", "--format", "xml"] + flags
            p, meta = command(args, name)
            if p.returncode not in (0, 4):
                print(name, "ERROR", p.returncode, p.stderr)
                raise SystemExit(p.returncode)
            tree = ET.fromstring(p.stdout)
            local = lambda tag: tag.split("}")[-1]
            clones = []
            for dup in tree:
                if local(dup.tag) != "duplication":
                    continue
                locations = []
                fragment = ""
                for child in dup:
                    if local(child.tag) == "file":
                        loc = dict(child.attrib)
                        loc["path"] = str(pathlib.Path(loc["path"]).relative_to(root))
                        locations.append(loc)
                    elif local(child.tag) == "codefragment":
                        fragment = child.text
                clones.append(dict(tokens=int(dup.attrib["tokens"]), lines=int(dup.attrib["lines"]),
                                   locations=locations, fragment=fragment))
            errors = [e.attrib for e in tree.iter() if "error" in local(e.tag).lower()]
            result = dict(run=name, **meta, clusters=len(clones), clones=clones, errors=errors)
            results.append(result)
            print("\nRUN", name, "exit", p.returncode, "seconds", meta["seconds"],
                  "clusters", len(clones), "errors", errors)
            for i, clone in enumerate(clones, 1):
                print(json.dumps(dict(id=i, **clone), ensure_ascii=False))
            if p.stderr:
                print("STDERR:", p.stderr)
(OUT/"scan-results.json").write_text(json.dumps(results, indent=2))
print("SCAN COMPLETE")
