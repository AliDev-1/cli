# Case Study 3 Track A evidence

Repository: HTTPie CLI 3.2.4. Discovery baseline: `5b604c37c6c67e18e7c3e9aee6c88a8c22b98345`.

- [Issue 1](https://github.com/AliDev-1/cli/issues/1)
- [Pull request 2](https://github.com/AliDev-1/cli/pull/2)
- [Production refactor](https://github.com/AliDev-1/cli/commit/f68522b560b0dd25f4a42212896b4cae5f4d1fc8)
- [Passing baseline/refactor comparison and CPD run](https://github.com/AliDev-1/cli/actions/runs/46128900364)
- Latest validation after test-style and workflow changes is on the PR checks tab.

## Reproduction

Use a clean checkout of the PR branch, Java 17, PMD 7.29.0 installed at `/tmp/pmd-bin-7.29.0`, and Python 3.9. Run:

```sh
python3 case-study-3-track-a/scan.py
python -m pip install -r case-study-3-track-a/requirements.txt
python -m pip install -c case-study-3-track-a/requirements.txt '.[test]'
python case-study-3-track-a/verify.py
```

The scripts create baseline worktrees under /tmp; use fresh directories for repeat runs. The workflow contains the complete install commands.

## Evidence and limits

`cpd-job.log` and `regression-job.log` are captured GitHub execution logs. `cpd-parsed.json` is parsed from the JSON lines emitted by the scan script, not the original XML. Original XML, per-command timings, per-test results, exclusions, dependency freeze and wheels are in the run's `track-a-cpd` and `track-a-tests` artifacts (subject to GitHub retention).

At 25/50/100 tokens the baseline has 12/1/0 clusters. Ignore-identifier and ignore-literal switches made no change for this Python lexer. After A2 extraction the counts are 11/1/0. A1/B1 remains because Track B's core.py patch is separate.

Both versions: 18 focused passes; 1,007 scoped suite passes, 4 skips, 4 expected failures, 35 deselected; both wheels build; no changed per-test outcomes. The selected scope excludes public HTTPBin and installation/process tests and is not an all-platform certification.

`initial-harness-failure.log` preserves a mistake in the newly added formatter test setup. It was fixed before production changes. `baseline-verified.log` records the corrected pre-refactor baseline. Existing product assertions were not weakened.

AI assistance was used to orchestrate CPD, review source, prepare tests and edit the report. CPD supplied Track A discovery, but this was not a blind independent human experiment. No human approval or merge is claimed.

The old upstream CI matrix and coverage workflow have separate environment failures; the study comparison must not be presented as proof that every inherited check passed.


## Final full-suite verification

[Final workflow](https://github.com/AliDev-1/cli/actions/runs/46130770908), head `6867e174dc50b00039b91cac8d84c47c7f2f0097`: CPD, scoped regression, and full-suite jobs all pass. Both baseline and refactored full suites: **1041 passed, 5 skipped, 4 xfailed, zero deselected**, no changed outcomes; 18 focused passes each; both wheels build. Code style also passes. Set `CS3_INCLUDE_EXTERNAL=1` when invoking verify.py in a fresh checkout to run without the scope exclusions.

`final-full-suite-job.log` and `final-scoped-job.log` record these final jobs. The first full comparison at `ad44071f361942e42ebabf95df36652afaaf4e94` had the same twelve plugin-installation failures on both versions (1029 passed, 5 skipped, 4 xfailed). Its `full-unfiltered-job.log` is preserved. Pinning pip to 24.0 resolved those failures without changing product code or existing test assertions. The separate diagnostic log records a successful standalone plugin install outside pytest. No all-platform or all-inherited-CI claim is made.
