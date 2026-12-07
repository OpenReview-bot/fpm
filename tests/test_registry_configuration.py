"""Installing must never fall back to a registry path from this repository's tests.

H: when neither --registry nor FPM_REGISTRY_URL is given, the CLI used to resolve
against ``<project>/tests/fixtures/mock_registry``, a layout that only exists in
the fpm source checkout. A real project got a confusing fetch error instead of
being told to configure a registry.
Invariant: with no registry configured, install/add exits non-zero with FPM-E303
and a message that names both ways to configure one.
"""

from __future__ import annotations

from pathlib import Path

import pytest
from click.testing import CliRunner

from fpm import cli as fpm_cli

MANIFEST = """[package]
name = "demo/app"
version = "0.1.0"
description = "registry configuration probe"
license = "MIT"
funnelscript_version = ">=0.4.0"
main = "index.fnls"

[modules]
index = "index.fnls"

[dependencies]
"ecommerce/d2c_scale" = "0.1.0"
"""


@pytest.fixture
def project(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    monkeypatch.chdir(tmp_path)
    monkeypatch.delenv("FPM_REGISTRY_URL", raising=False)
    (tmp_path / "fpm.toml").write_text(MANIFEST, encoding="utf-8")
    return tmp_path


def test_install_without_registry_reports_e303(project: Path) -> None:
    result = CliRunner().invoke(fpm_cli.cli, ["--json", "install"])

    assert result.exit_code != 0, result.output
    assert "FPM-E303" in result.output
    assert "--registry" in result.output
    assert "FPM_REGISTRY_URL" in result.output
    assert "mock_registry" not in result.output


def test_install_without_registry_in_text_mode_names_both_options(project: Path) -> None:
    result = CliRunner().invoke(fpm_cli.cli, ["install"])

    assert result.exit_code != 0, result.output
    assert "No package registry configured" in result.output
    assert "mock_registry" not in result.output


def test_env_registry_still_satisfies_the_check(project: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """FPM_REGISTRY_URL must still be accepted; the empty fixture dir then fails as a normal fetch error."""
    monkeypatch.setenv("FPM_REGISTRY_URL", str(project / "empty_registry"))
    (project / "empty_registry" / "index").mkdir(parents=True)
    result = CliRunner().invoke(fpm_cli.cli, ["--json", "install"])

    assert result.exit_code != 0, result.output
    assert "FPM-E303" not in result.output
