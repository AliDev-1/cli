# CPD selected clone evidence

Output of the scan script for the 25-token baseline, from [the same CPD job](https://github.com/AliDev-1/cli/actions/runs/46128900364/job/140929521259). JSON is indented for readability; values are unchanged. The 44-token repeated prefix is A2.

```text
RUN baseline-25-exact exit 4 seconds 0.9995 clusters 12 errors []
```

```json
{
  "id": 2,
  "tokens": 44,
  "lines": 5,
  "locations": [
    {
      "begintoken": "345",
      "column": "9",
      "endcolumn": "63",
      "endline": "63",
      "endtoken": "388",
      "line": "59",
      "path": "httpie/cli/argparser.py"
    },
    {
      "begintoken": "3031",
      "column": "9",
      "endcolumn": "63",
      "endline": "584",
      "endtoken": "3074",
      "line": "580",
      "path": "httpie/cli/argparser.py"
    }
  ],
  "fragment": "        _, exception, _ = sys.exc_info()\n        if (\n            isinstance(exception, argparse.ArgumentError)\n            and len(exception.args) >= 1\n            and isinstance(exception.args[0], argparse.Action)\n"
}
```

The current 25-token scan reports 11 clusters and does not include this prefix. See `cpd-parsed.json` for all returned spans.
