"""Characterize both public usage-rendering paths before extracting shared lookup."""
import argparse
import sys
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from httpie.cli.argparser import HTTPieArgumentParser, HTTPieHelpFormatter
from httpie.output.ui import rich_help


@pytest.mark.parametrize("renderer", ["formatter", "rich"])
@pytest.mark.parametrize("case", [
    "none", "unrelated", "empty", "string", "no-action", "option", "positional",
])
def test_usage_action_from_active_exception(monkeypatch, renderer, case):
    option = argparse.Action(["--choice", "-c"], "choice")
    positional = argparse.Action([], "url")
    action = positional if case == "positional" else option
    if case == "none":
        error = None
    elif case == "unrelated":
        error = ValueError(action, "bad")
    else:
        error = argparse.ArgumentError(action, "bad")
        if case == "empty":
            error.args = ()
        elif case == "string":
            error.args = ("not an action", "bad")
        elif case == "no-action":
            error.args = (None, "bad")

    captured = Mock()
    if renderer == "formatter":
        monkeypatch.setattr(argparse.RawDescriptionHelpFormatter, "add_usage", captured)
        formatter = HTTPieHelpFormatter(prog="http")

        def run():
            formatter.add_usage(None, [option, positional], [], None)
    else:
        captured.return_value = "HTTP USAGE"
        monkeypatch.setattr(rich_help, "to_usage", captured)
        parser = HTTPieArgumentParser(prog="http")
        parser.spec = {}
        parser.env = SimpleNamespace(rich_error_console=Mock())

        def run():
            parser.print_usage(None)

    if error is None:
        run()
        assert sys.exc_info()[1] is None
    else:
        try:
            raise error
        except Exception:
            run()
            assert sys.exc_info()[1] is error

    if renderer == "formatter":
        expected = [positional]
        if case in ("option", "positional"):
            expected.insert(0, action)
        captured.assert_called_once_with(None, expected, [], prefix="usage:\n    ")
    else:
        captured.assert_called_once_with(
            {}, whitelist={"--choice"} if case == "option" else set())
        parser.env.rich_error_console.print.assert_called_once()
