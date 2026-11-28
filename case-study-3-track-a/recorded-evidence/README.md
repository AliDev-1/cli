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


## Full-suite follow-up

[Unfiltered comparison](https://github.com/AliDev-1/cli/actions/runs/46129707838/job/140931963083) at `ad44071f361942e42ebabf95df36652afaaf4e94`: both versions recorded 1029 passed, 12 failed, 5 skipped and 4 xfailed, with zero deselections. The same twelve plugin-installation tests failed in both; no per-test outcome changed. Both focused runs passed 18 tests and both wheels built. `full-unfiltered-job.log` preserves the failure. This does not meet an all-tests-green claim; the failures remain unresolved.
