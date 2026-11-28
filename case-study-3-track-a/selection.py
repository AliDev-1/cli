"""Documented test selection and per-test outcome recording for the experiment."""
import json
import os
from pathlib import Path
import pytest

records = []
excluded = []
def pytest_collection_modifyitems(config, items):
    if os.environ.get('CS3_INCLUDE_EXTERNAL') == '1':
        return
    keep = []
    remote = {"remote_httpbin", "httpbin_with_chunked_support",
              "_remote_httpbin_available", "_httpbin_with_chunked_support_available"}
    for item in items:
        reason = None
        if remote.intersection(getattr(item, "fixturenames", [])):
            reason = "public HTTPBin fixture"
        elif any(item.get_closest_marker(m) for m in ("requires_installation", "requires_process")):
            reason = "installation or external process marker"
        if reason:
            excluded.append({"nodeid": item.nodeid, "reason": reason})
        else:
            keep.append(item)
    removed = [i for i in items if i not in keep]
    items[:] = keep
    config.hook.pytest_deselected(items=removed)

def pytest_runtest_logreport(report):
    if report.when == "call" or report.failed or report.skipped:
        records.append({"nodeid": report.nodeid, "phase": report.when,
                        "outcome": report.outcome, "wasxfail": getattr(report, "wasxfail", None)})

def pytest_sessionfinish(session, exitstatus):
    path = Path(os.environ["CS3_RESULTS"])
    path.write_text(json.dumps({"exit_code": int(exitstatus), "outcomes": records, "excluded": excluded}, indent=2))
