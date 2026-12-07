"""Runtime hints must name the primary command, not the deprecated ``fpm`` alias.

H: the console script and the distribution are ``fnpm``; ``fpm`` remains only as a
deprecated alias. A hint that tells the user to run ``fpm install`` sends them to
the deprecated entry point.
Invariant: every "missing lockfile" hint produced by the CLI names ``fnpm install``.
"""

from __future__ import annotations

from pathlib import Path

import pytest
from click.testing import CliRunner

from fpm import cli as fpm_cli


@pytest.mark.parametrize("command", ["verify", "graph"])
def test_missing_lockfile_hint_names_the_primary_command(
    command: str, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.chdir(tmp_path)
    result = CliRunner().invoke(fpm_cli.cli, ["--json", command])

    assert result.exit_code != 0, result.output
    assert "fnpm install" in result.output
    assert "'fpm install'" not in result.output
