#!/usr/bin/env python3
## @file test_enalotto.py
# @brief HDT unit suite (Generator mode) covering TST-001..TST-044 for
#        the enalotto CLI, its release workflow, its
#        repository tooling scripts, and its packaging-artifact contract.
# @details HDT static-analysis artifact (section 7.1):
#          - UUTs and levels: L0 = management.is_linux,
#            management._management_entry, version_check._parse_version,
#            version_check._human_timestamp,
#            version_check._format_report_row, config.section,
#            config.prune_defaults, config.ParamSpec.accepts,
#            colors.notification_colors, ranking.normalize,
#            ranking.compute_ranks, ranking.select,
#            datasets.parse_statistics_table, pushover.build_form; L1 =
#            management.build_help_text, management.print_help,
#            management.cmd_upgrade, management.cmd_uninstall,
#            version_check._read_cache, version_check._write_cache,
#            version_check._gate_allows_request,
#            version_check._fetch_latest_pypi_version,
#            version_check._fetch_latest_github_version,
#            version_check.run_version_check,
#            version_check.run_version_report, config.validate_config,
#            config.handle_set, config.handle_get, config.handle_unset,
#            config_render.handle_print, config_render.handle_info,
#            datasets.fetch_delay_statistics,
#            datasets.fetch_frequency_statistics, pushover.send_notification,
#            execute.load_credentials, execute.cmd_execute; L2 =
#            core.main.
#          - External dependencies isolated: network (urlopen mocked,
#            responses routed by request URL for the statistics pages and
#            the Pushover endpoint), filesystem ($HOME redirected into
#            tmp_path), process spawn (subprocess.run mocked), wall clock
#            (tolerance-bounded assertions on the 3600/86400 second
#            deltas; the execute local date patched).
#          - Stale-schema rendering reproducer: `--print` and `--info`
#            render the schema-shaped tree from a configuration file
#            persisted by an older schema version (DES-010, TST-008;
#            REQ-019, REQ-023).
#          - Contract checks (TST-012..TST-015): action pins and job
#            topology of `.github/workflows/release-pypi.yml` versus the
#            Node24-or-later manifest (DES-015, CTN-010) plus the PyPI
#            trusted-publisher contract (DES-016, DES-017, DES-018); the
#            tracked workflow file is the read-only deterministic fixture.
#          - Packaging-artifact contract: embedded `Version`/`Classifier`
#            core metadata of the tracked `dist/` sdist and wheel versus
#            `pyproject.toml` (DES-016, DES-017, DES-042); the tracked
#            artifacts are the read-only deterministic fixtures.
#          - Release-tooling sandbox contracts (TST-016..TST-018,
#            TST-029): `scripts/build.sh`, `scripts/pre-release-check.sh`,
#            and `scripts/enalotto.sh` execute inside disposable
#            git sandboxes under tmp_path; uv provisions the build
#            tooling from the local uv cache; `VIRTUAL_ENV` is stripped
#            from the child environments.
#          - Execution plan (dev signal): `uv run pytest` from the project
#            root; CI gates L0 -> L1 -> L2 fail-fast outside test bodies.
# @note Bandit suppression policy (static-check gate DES-077..DES-081):
#       inline targeted suppressions only, each justified line-level
#       (Google_Python_Style_Guide 2.1.3-2.1.4): `# nosec B101` marks
#       pytest `assert` statements, the mandated assertion mechanism of
#       TST-001..TST-036 executed only under pytest; `# nosec B404` on
#       `import subprocess` and `# nosec B603 B607` on `subprocess.run`
#       sites mark controlled repository-local script launches or mocked
#       spawns with captured stdio (TST-003, TST-004, TST-033); no
#       untrusted input reaches any spawned process.
import email.message
import io
import json
import os
import re
import shutil
import subprocess  # nosec B404
import tarfile
import time
import tomllib
import urllib.error
import urllib.parse
import zipfile
from pathlib import Path
from unittest import mock

import pytest

from enalotto import (
    colors,
    config,
    config_render,
    core,
    datasets,
    execute,
    management,
    pushover,
    ranking,
    version_check,
)

## @brief PyPI endpoint oracle duplicated from the SRS (REQ-009, REQ-028)
#         to keep assertions independent from implementation constants.
EXPECTED_PYPI_ENDPOINT = (
    "https://pypi.org/pypi/enalotto/json"
)

## @brief GitHub endpoint oracle duplicated from the SRS (REQ-029).
EXPECTED_GITHUB_ENDPOINT = (
    "https://api.github.com/repos/Ogekuri/"
    "Ogekuri/Enalotto/releases/latest"
)

## @brief Delay statistics endpoint oracle duplicated from the SRS
#         (REQ-060).
EXPECTED_DELAY_ENDPOINT = (
    "https://www.estrazioninumerilotto.com/"
    "numeri_ritardatari_superenalotto.php"
)

## @brief Frequency statistics endpoint oracle duplicated from the SRS
#         (REQ-061).
EXPECTED_FREQUENCY_ENDPOINT = (
    "https://www.estrazioninumerilotto.com/"
    "frequenze_numeri_superenalotto.php"
)

## @brief Pushover messages endpoint oracle duplicated from the SRS
#         (REQ-072).
EXPECTED_PUSHOVER_ENDPOINT = "https://api.pushover.net/1/messages.json"

## @brief Hardcoded `execute` HTTPS timeout oracle in seconds (CTN-015).
EXPECTED_EXECUTE_TIMEOUT = 10

## @brief Synthetic schema-valid Pushover credentials (REQ-054); never
#         real secrets.
SYNTHETIC_TOKEN = "a" * 30
SYNTHETIC_USER = "g" + "b" * 29

## @brief Synthetic Pushover credentials with the default priority.
SYNTHETIC_CREDENTIALS = pushover.Credentials(
    SYNTHETIC_TOKEN, SYNTHETIC_USER, "0"
)

## @brief Synthetic Pushover credentials with priority `-2`.
SYNTHETIC_CREDENTIALS_WITH_PRIORITY_MINUS_TWO = pushover.Credentials(
    SYNTHETIC_TOKEN, SYNTHETIC_USER, "-2"
)

## @brief Golden rank-ordered selection of the synthetic ninety-number
#         statistics fixture (TST-042); derived once from the mandated
#         arithmetic and frozen as the end-to-end oracle (highest rank
#         first, REQ-071).
SYNTHETIC_SELECTION = [36, 72, 8, 44, 80, 16, 52]

## @brief Independent byte-exact help-screen oracle for TST-001 (REQ-001
#         template with the current version substituted into the `(x.y.z)`
#         slot; single version source `core.__version__`).
EXPECTED_HELP_TEXT = (
    "Usage: enalotto [command] [options] "
    f"({core.__version__})\n"
    "\n"
    "Management Commands:\n"
    "  execute     - Download draw statistics, rank the numbers, and notify"
    " via Pushover.\n"
    "  --upgrade   - Reinstall enalotto on Linux; print manual"
    " command elsewhere.\n"
    "  --uninstall - Uninstall enalotto on Linux; print manual"
    " command elsewhere.\n"
    "  --ver       - Print the enalotto version.\n"
    "  --version   - Print the enalotto version.\n"
    "  --help      - Print the full help screen.\n"
    "\n"
    "Configuration Commands:\n"
    "  --get       - Print the value at Path as one JSON document.\n"
    "  --set       - Parse Value into the schema type and persist it at"
    " Path.\n"
    "  --unset     - Restore Path to its schema default and persist"
    " atomically.\n"
    "  --print     - Print current values as a box-drawing tree, whole"
    " schema or at Path.\n"
    "  --info      - Print parameter documentation with defaults,"
    " constraints, and examples.\n"
    "  --print-raw - Print the exact bytes of the configuration JSON file.\n"
    "\n"
    "Options:\n"
    "  --develop   - With --upgrade: install from the GitHub development"
    " source.\n"
    "  --force     - With --upgrade: force full re-download and"
    " reinstallation."
)


@pytest.fixture
def isolated_home(tmp_path, monkeypatch):
    """@brief Redirect `$HOME` into a per-test temp directory.

    @details HDT isolation: version-check cache writes never touch the
             real user filesystem.
    @return {Path} The isolated home directory.
    """
    home = tmp_path / "home"
    home.mkdir()
    monkeypatch.setenv("HOME", str(home))
    return home


def _cache_file(home):
    """@brief Resolve the cache file path inside an isolated home.

    @param home {Path} Isolated home directory.
    @return {Path} Cache file path `home/.cache/enalotto/
            check_version_idle-time.json`.
    """
    return (
        home
        / ".cache"
        / "enalotto"
        / "check_version_idle-time.json"
    )


def _write_cache(home, idle_epoch):
    """@brief Seed an idle-time cache holding a four-field payload.

    @param home {Path} Isolated home directory.
    @param idle_epoch {float} `idle_time_epoch` value to persist.
    @return {None}
    """
    path = _cache_file(home)
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "last_check_epoch": int(idle_epoch) - 3600,
        "last_check_human": "1970-01-01T00:00:00Z",
        "idle_time_epoch": int(idle_epoch),
        "idle_time_human": "1970-01-01T00:00:00Z",
    }
    path.write_text(json.dumps(payload), encoding="utf-8")


def _write_config(home, payload_text):
    """@brief Seed the global configuration file inside an isolated home.

    @param home {Path} Isolated home directory.
    @param payload_text {str} Exact JSON text to persist.
    @return {Path} Configuration file path `home/.config/
            enalotto/config.json`.
    """
    path = home / ".config" / "enalotto" / "config.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(payload_text, encoding="utf-8")
    return path


def _mock_urlopen(payload):
    """@brief Build a patched `urlopen` returning one static payload.

    @param payload {dict} JSON payload returned for every request.
    @return {mock.MagicMock} Context-manager stand-in for urlopen.
    """
    urlopen = mock.MagicMock()
    response = urlopen.return_value.__enter__.return_value
    response.read.return_value = json.dumps(payload).encode("utf-8")
    return urlopen


def _mock_urlopen_by_url(payloads):
    """@brief Build a patched `urlopen` dispatching payloads by URL.

    @details Each call returns a context-manager response whose `read`
             emits the JSON payload mapped to the request URL; unknown
             URLs raise KeyError.
    @param payloads {dict[str, dict]} Mapping endpoint URL -> JSON payload.
    @return {mock.MagicMock} urlopen stand-in recording all calls.
    """

    def _respond(request, timeout):
        response = mock.MagicMock()
        response.__enter__.return_value.read.return_value = json.dumps(
            payloads[request.get_full_url()]
        ).encode("utf-8")
        return response

    urlopen = mock.MagicMock()
    urlopen.side_effect = _respond
    return urlopen


def test_no_args_prints_exact_help_and_runs_gated_check(
    isolated_home, capsys
):
    """@brief TST-001 no-args branch: exact help screen, gated check first.

    @details expected_output = EXPECTED_HELP_TEXT plus trailing newline;
            expected_exception = none.
    """
    with mock.patch.object(
        version_check, "run_version_check"
    ) as check_mock, mock.patch.object(
        version_check.urllib.request, "urlopen"
    ) as urlopen_mock:
        exit_code = core.main([])
    assert exit_code == 0  # nosec B101
    assert capsys.readouterr().out == EXPECTED_HELP_TEXT + "\n"  # nosec B101
    check_mock.assert_called_once_with(core.__version__, False)
    urlopen_mock.assert_not_called()


def test_help_flag_prints_exact_help(isolated_home, capsys):
    """@brief TST-001 `--help` branch: exact help screen on stdout.

    @details expected_output = EXPECTED_HELP_TEXT plus trailing newline;
            expected_exception = none.
    """
    with mock.patch.object(version_check, "run_version_check"):
        exit_code = core.main(["--help"])
    assert exit_code == 0  # nosec B101
    assert capsys.readouterr().out == EXPECTED_HELP_TEXT + "\n"  # nosec B101


def test_ver_report_prints_aligned_rows_despite_fresh_cache(
    isolated_home, capsys
):
    """@brief TST-002/TST-013: forced report bypasses the cache gate.

    @details expected_output = the exact three aligned rows (REQ-027) with
            mocked PyPI and GitHub payloads; both fetches run even with an
            unexpired cache file; cache refreshed 3600 s (REQ-031);
            expected_exception = none.
    """
    _write_cache(isolated_home, time.time() + 9999)
    urlopen_mock = _mock_urlopen_by_url(
        {
            EXPECTED_PYPI_ENDPOINT: {"info": {"version": "9.9.9"}},
            EXPECTED_GITHUB_ENDPOINT: {"tag_name": "v8.8.8"},
        }
    )
    with mock.patch.object(
        version_check.urllib.request, "urlopen", urlopen_mock
    ):
        exit_code = core.main(["--ver"])
    out = capsys.readouterr().out
    assert exit_code == 0  # nosec B101
    assert out == (  # nosec B101
        f"Current Installed : {core.__version__}\n"
        "Latest @ PyPI     : 9.9.9\n"
        "Latest @ GitHub   : 8.8.8\n"
    )
    assert urlopen_mock.call_count == 2  # nosec B101
    _assert_cache_fields(isolated_home, 3600)


def test_disable_version_check_yes_skips_gated_check(
    isolated_home, capsys
):
    """@brief TST-025: the disable switch suppresses the gated check.

    @details UUT: core.main (L1 composed). expected_output = exit 0, the
            exact help screen on stdout, zero urlopen calls, no cache
            file, and no run_version_check execution with
            `version_check:disable-version-check = yes` (REQ-042,
            REQ-043); expected_exception = none.
    """
    _write_config(
        isolated_home,
        '{"version_check": {"disable-version-check": "yes"}}\n',
    )
    assert config.version_check_disabled() is True  # nosec B101
    with mock.patch.object(
        version_check, "run_version_check"
    ) as check_mock, mock.patch.object(
        version_check.urllib.request, "urlopen"
    ) as urlopen_mock:
        exit_code = core.main([])
    assert exit_code == 0  # nosec B101
    assert capsys.readouterr().out == EXPECTED_HELP_TEXT + "\n"  # nosec B101
    check_mock.assert_not_called()
    urlopen_mock.assert_not_called()
    assert not _cache_file(isolated_home).exists()  # nosec B101


def test_disable_version_check_absent_or_malformed_keeps_check_enabled(
    isolated_home,
):
    """@brief TST-025/REQ-044: tolerant default keeps the check enabled.

    @details UUTs: core.main, config.version_check_disabled (L1
            composed). expected_output = run_version_check executed once
            per case (absent, malformed-JSON, non-object configuration)
            and version_check_disabled() False in every case
            (REQ-044); expected_exception = none.
    """
    with mock.patch.object(
        version_check, "run_version_check"
    ) as check_mock:
        exit_code = core.main([])
    assert exit_code == 0  # nosec B101
    check_mock.assert_called_once_with(core.__version__, False)
    assert config.version_check_disabled() is False  # nosec B101

    for broken_payload in ("{not json", "[]"):
        _write_config(isolated_home, broken_payload)
        with mock.patch.object(
            version_check, "run_version_check"
        ) as check_mock:
            core.main([])
        check_mock.assert_called_once_with(core.__version__, False)
        assert config.version_check_disabled() is False  # nosec B101


def test_ver_report_active_when_version_check_disabled(
    isolated_home, capsys
):
    """@brief TST-026/REQ-045: --ver stays active with the switch enabled.

    @details UUT: core.main (L1 composed). expected_output = exit 0, the
            exact three aligned rows (REQ-027) with mocked PyPI and
            GitHub payloads, both fetches executed, and the cache
            refreshed 3600 s (REQ-031) even with
            `version_check:disable-version-check = yes`;
            expected_exception = none.
    """
    _write_config(
        isolated_home,
        '{"version_check": {"disable-version-check": "yes"}}\n',
    )
    urlopen_mock = _mock_urlopen_by_url(
        {
            EXPECTED_PYPI_ENDPOINT: {"info": {"version": "9.9.9"}},
            EXPECTED_GITHUB_ENDPOINT: {"tag_name": "v8.8.8"},
        }
    )
    with mock.patch.object(
        version_check.urllib.request, "urlopen", urlopen_mock
    ):
        exit_code = core.main(["--ver"])
    out = capsys.readouterr().out
    assert exit_code == 0  # nosec B101
    assert out == (  # nosec B101
        f"Current Installed : {core.__version__}\n"
        "Latest @ PyPI     : 9.9.9\n"
        "Latest @ GitHub   : 8.8.8\n"
    )
    assert urlopen_mock.call_count == 2  # nosec B101
    _assert_cache_fields(isolated_home, 3600)


def test_upgrade_on_linux_executes_exact_uv_install(isolated_home):
    """@brief TST-003: `--upgrade` spawns the exact REQ-003 argv on Linux.

    @details expected_output = exit code 0, one subprocess.run call with
            UPGRADE_COMMAND, and UPGRADE_COMMAND equal to the literal
            REQ-003 string `uv tool install enalotto
            --reinstall --refresh`, the install-verb reinstallation that
            replaces the receipt and lifts an older exact version pin;
            expected_exception = none.
    """
    with (
        mock.patch.object(version_check, "run_version_check"),
        mock.patch.object(management, "is_linux", return_value=True),
        mock.patch.object(
            management.subprocess,
            "run",
            return_value=mock.Mock(returncode=0),
        ) as run_mock,
    ):
        exit_code = core.main(["--upgrade"])
    assert exit_code == 0  # nosec B101
    assert management.UPGRADE_COMMAND == [  # nosec B101
        "uv",
        "tool",
        "install",
        "enalotto",
        "--reinstall",
        "--refresh",
    ]
    run_mock.assert_called_once_with(management.UPGRADE_COMMAND, check=False)


def test_upgrade_develop_on_linux_executes_exact_uv_install(isolated_home):
    """@brief TST-014 (REQ-032): `--upgrade --develop` spawns exact argv.

    @details expected_output = exit code 0, one subprocess.run call with
            UPGRADE_DEVELOP_COMMAND, and UPGRADE_DEVELOP_COMMAND equal to
            the literal REQ-032 reinstall-from-git string;
            expected_exception = none.
    """
    with (
        mock.patch.object(version_check, "run_version_check"),
        mock.patch.object(management, "is_linux", return_value=True),
        mock.patch.object(
            management.subprocess,
            "run",
            return_value=mock.Mock(returncode=0),
        ) as run_mock,
    ):
        exit_code = core.main(["--upgrade", "--develop"])
    assert exit_code == 0  # nosec B101
    assert management.UPGRADE_DEVELOP_COMMAND == [  # nosec B101
        "uv",
        "tool",
        "install",
        "enalotto",
        "--reinstall",
        "--from",
        "git+https://github.com/Ogekuri/Ogekuri/Enalotto.git@develop",
    ]
    run_mock.assert_called_once_with(
        management.UPGRADE_DEVELOP_COMMAND, check=False
    )


def test_upgrade_force_on_linux_executes_exact_uv_install(isolated_home):
    """@brief TST-003 (REQ-035): `--upgrade --force` spawns exact argv.

    @details expected_output = exit code 0 and one subprocess.run call with
            UPGRADE_FORCE_COMMAND; expected_exception = none.
    """
    with (
        mock.patch.object(version_check, "run_version_check"),
        mock.patch.object(management, "is_linux", return_value=True),
        mock.patch.object(
            management.subprocess,
            "run",
            return_value=mock.Mock(returncode=0),
        ) as run_mock,
    ):
        exit_code = core.main(["--upgrade", "--force"])
    assert exit_code == 0  # nosec B101
    run_mock.assert_called_once_with(
        management.UPGRADE_FORCE_COMMAND, check=False
    )


def test_upgrade_develop_force_on_linux_executes_exact_uv_install(
    isolated_home,
):
    """@brief TST-003/TST-014 (REQ-036): forced develop argv executes.

    @details expected_output = exit code 0 and one subprocess.run call with
            UPGRADE_DEVELOP_FORCE_COMMAND; expected_exception = none.
    """
    with (
        mock.patch.object(version_check, "run_version_check"),
        mock.patch.object(management, "is_linux", return_value=True),
        mock.patch.object(
            management.subprocess,
            "run",
            return_value=mock.Mock(returncode=0),
        ) as run_mock,
    ):
        exit_code = core.main(
            ["--upgrade", "--develop", "--force"]
        )
    assert exit_code == 0  # nosec B101
    run_mock.assert_called_once_with(
        management.UPGRADE_DEVELOP_FORCE_COMMAND, check=False
    )


def test_uninstall_on_linux_executes_exact_uv_uninstall(isolated_home):
    """@brief TST-003: `--uninstall` spawns the exact REQ-005 argv on Linux.

    @details expected_output = exit code 0 and one subprocess.run call with
            UNINSTALL_COMMAND; expected_exception = none.
    """
    with (
        mock.patch.object(version_check, "run_version_check"),
        mock.patch.object(management, "is_linux", return_value=True),
        mock.patch.object(
            management.subprocess,
            "run",
            return_value=mock.Mock(returncode=0),
        ) as run_mock,
    ):
        exit_code = core.main(["--uninstall"])
    assert exit_code == 0  # nosec B101
    run_mock.assert_called_once_with(
        management.UNINSTALL_COMMAND, check=False
    )


def test_upgrade_on_non_linux_prints_manual_without_execution(
    isolated_home, capsys
):
    """@brief TST-004: non-Linux `--upgrade` prints warning, spawns nothing.

    @details expected_output = warning plus the REQ-003 manual command on
            stdout and zero subprocess spawns; expected_exception = none.
    """
    with (
        mock.patch.object(version_check, "run_version_check"),
        mock.patch.object(management, "is_linux", return_value=False),
        mock.patch.object(
            management.subprocess, "run"
        ) as run_mock,
    ):
        exit_code = core.main(["--upgrade"])
    out = capsys.readouterr().out
    assert exit_code == 0  # nosec B101
    assert "WARNING" in out  # nosec B101
    assert " ".join(management.UPGRADE_COMMAND) in out  # nosec B101
    run_mock.assert_not_called()


def test_upgrade_develop_on_non_linux_prints_manual_without_execution(
    isolated_home, capsys
):
    """@brief TST-014 (REQ-033): non-Linux develop upgrade prints manual.

    @details expected_output = warning plus the REQ-032 manual command on
            stdout and zero subprocess spawns; expected_exception = none.
    """
    with (
        mock.patch.object(version_check, "run_version_check"),
        mock.patch.object(management, "is_linux", return_value=False),
        mock.patch.object(
            management.subprocess, "run"
        ) as run_mock,
    ):
        exit_code = core.main(["--upgrade", "--develop"])
    out = capsys.readouterr().out
    assert exit_code == 0  # nosec B101
    assert "WARNING" in out  # nosec B101
    assert " ".join(management.UPGRADE_DEVELOP_COMMAND) in out  # nosec B101
    run_mock.assert_not_called()


def test_upgrade_force_on_non_linux_prints_manual_without_execution(
    isolated_home, capsys
):
    """@brief TST-004 (REQ-004/REQ-035): non-Linux forced upgrade manual.

    @details expected_output = warning plus the REQ-035 manual command on
            stdout and zero subprocess spawns; expected_exception = none.
    """
    with (
        mock.patch.object(version_check, "run_version_check"),
        mock.patch.object(management, "is_linux", return_value=False),
        mock.patch.object(
            management.subprocess, "run"
        ) as run_mock,
    ):
        exit_code = core.main(["--upgrade", "--force"])
    out = capsys.readouterr().out
    assert exit_code == 0  # nosec B101
    assert "WARNING" in out  # nosec B101
    assert " ".join(management.UPGRADE_FORCE_COMMAND) in out  # nosec B101
    run_mock.assert_not_called()


def test_upgrade_develop_force_on_non_linux_prints_manual_without_execution(
    isolated_home, capsys
):
    """@brief TST-004/TST-014 (REQ-033/REQ-036): forced develop manual.

    @details expected_output = warning plus the REQ-036 manual command on
            stdout and zero subprocess spawns; expected_exception = none.
    """
    with (
        mock.patch.object(version_check, "run_version_check"),
        mock.patch.object(management, "is_linux", return_value=False),
        mock.patch.object(
            management.subprocess, "run"
        ) as run_mock,
    ):
        exit_code = core.main(
            ["--upgrade", "--develop", "--force"]
        )
    out = capsys.readouterr().out
    assert exit_code == 0  # nosec B101
    assert "WARNING" in out  # nosec B101
    assert " ".join(management.UPGRADE_DEVELOP_FORCE_COMMAND) in out  # nosec B101
    run_mock.assert_not_called()


def test_develop_alone_falls_back_to_help_without_upgrade(
    isolated_home, capsys
):
    """@brief TST-014 (REQ-034): `--develop` alone dispatches no upgrade.

    @details expected_output = exact help screen and zero subprocess
            spawns; expected_exception = none.
    """
    with (
        mock.patch.object(version_check, "run_version_check"),
        mock.patch.object(management, "is_linux", return_value=True),
        mock.patch.object(
            management.subprocess, "run"
        ) as run_mock,
    ):
        exit_code = core.main(["--develop"])
    assert exit_code == 0  # nosec B101
    assert capsys.readouterr().out == EXPECTED_HELP_TEXT + "\n"  # nosec B101
    run_mock.assert_not_called()


def test_force_alone_falls_back_to_help_without_upgrade(
    isolated_home, capsys
):
    """@brief TST-014 (REQ-038): `--force` alone dispatches no upgrade.

    @details expected_output = exact help screen and zero subprocess
            spawns; expected_exception = none.
    """
    with (
        mock.patch.object(version_check, "run_version_check"),
        mock.patch.object(management, "is_linux", return_value=True),
        mock.patch.object(
            management.subprocess, "run"
        ) as run_mock,
    ):
        exit_code = core.main(["--force"])
    assert exit_code == 0  # nosec B101
    assert capsys.readouterr().out == EXPECTED_HELP_TEXT + "\n"  # nosec B101
    run_mock.assert_not_called()


def test_uninstall_on_non_linux_prints_manual_without_execution(
    isolated_home, capsys
):
    """@brief TST-004: non-Linux `--uninstall` prints warning, spawns none.

    @details expected_output = warning plus the REQ-005 manual command on
            stdout and zero subprocess spawns; expected_exception = none.
    """
    with (
        mock.patch.object(version_check, "run_version_check"),
        mock.patch.object(management, "is_linux", return_value=False),
        mock.patch.object(
            management.subprocess, "run"
        ) as run_mock,
    ):
        exit_code = core.main(["--uninstall"])
    out = capsys.readouterr().out
    assert exit_code == 0  # nosec B101
    assert "WARNING" in out  # nosec B101
    assert " ".join(management.UNINSTALL_COMMAND) in out  # nosec B101
    run_mock.assert_not_called()


def test_absent_cache_triggers_request_with_two_second_timeout(
    isolated_home, capsys
):
    """@brief TST-005: cache-miss -> one request, timeout 2, PyPI endpoint.

    @details expected_output = bright-green note for the newer 9.9.9
            version; request URL equals EXPECTED_PYPI_ENDPOINT and timeout
            equals 2 (REQ-009, REQ-028).
    """
    urlopen_mock = _mock_urlopen({"info": {"version": "9.9.9"}})
    with mock.patch.object(
        version_check.urllib.request, "urlopen", urlopen_mock
    ):
        version_check.run_version_check("0.0.0")
    urlopen_mock.assert_called_once()
    request = urlopen_mock.call_args[0][0]
    assert request.get_full_url() == EXPECTED_PYPI_ENDPOINT  # nosec B101
    assert urlopen_mock.call_args.kwargs["timeout"] == 2  # nosec B101
    out = capsys.readouterr().out
    assert "\033[92m" in out  # nosec B101
    assert "9.9.9" in out  # nosec B101


def test_unexpired_cache_skips_request(isolated_home, capsys):
    """@brief TST-005: gate closed -> zero requests, zero output.

    @details expected_output = empty stdout and no urlopen invocation;
            expected_exception = none.
    """
    _write_cache(isolated_home, time.time() + 9999)
    with mock.patch.object(
        version_check.urllib.request, "urlopen"
    ) as urlopen_mock:
        version_check.run_version_check("0.0.0")
    urlopen_mock.assert_not_called()
    assert capsys.readouterr().out == ""  # nosec B101


def test_expired_cache_triggers_request(isolated_home):
    """@brief TST-005 boundary: elapsed idle-time reopens the gate.

    @details expected_output = exactly one urlopen invocation; expected
            exception = none.
    """
    _write_cache(isolated_home, time.time() - 10)
    urlopen_mock = _mock_urlopen({"info": {"version": "0.0.1"}})
    with mock.patch.object(
        version_check.urllib.request, "urlopen", urlopen_mock
    ):
        version_check.run_version_check("0.0.0")
    urlopen_mock.assert_called_once()


def _assert_cache_fields(home, expected_delay):
    """@brief Assert the four-field cache shape and idle-time delta.

    @param home {Path} Isolated home directory.
    @param expected_delay {int} Expected idle-delay delta (3600/86400).
    @return {None}
    """
    cache = json.loads(
        _cache_file(home).read_text(encoding="utf-8")
    )
    assert set(cache) == {  # nosec B101
        "last_check_epoch",
        "last_check_human",
        "idle_time_epoch",
        "idle_time_human",
    }
    assert cache["idle_time_epoch"] == pytest.approx(  # nosec B101
        time.time() + expected_delay, abs=10
    )
    assert re.fullmatch(  # nosec B101
        r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z", cache["idle_time_human"]
    )


def test_newer_release_prints_green_and_writes_cache_3600(
    isolated_home, capsys
):
    """@brief TST-006: newer release -> bright green note, 3600 s cache.

    @details expected_output = bright-green message comparing available and
            installed versions; cache holds four fields with idle-time
            equal to check time plus 3600; expected_exception = none.
    """
    urlopen_mock = _mock_urlopen({"info": {"version": "9.9.9"}})
    with mock.patch.object(
        version_check.urllib.request, "urlopen", urlopen_mock
    ):
        version_check.run_version_check("0.0.0")
    out = capsys.readouterr().out
    assert "\033[92m" in out  # nosec B101
    assert "New version available: 9.9.9" in out  # nosec B101
    assert "(installed version: 0.0.0)" in out  # nosec B101
    _assert_cache_fields(isolated_home, 3600)


def test_equal_release_no_notification_but_cache_refreshed(
    isolated_home, capsys
):
    """@brief TST-006 boundary (A-04): up-to-date -> silent, cache + 3600.

    @details expected_output = empty stdout; cache refreshed with the
            standard idle-delay; expected_exception = none.
    """
    urlopen_mock = _mock_urlopen({"info": {"version": "0.0.0"}})
    with mock.patch.object(
        version_check.urllib.request, "urlopen", urlopen_mock
    ):
        version_check.run_version_check("0.0.0")
    assert capsys.readouterr().out == ""  # nosec B101
    _assert_cache_fields(isolated_home, 3600)


def test_http_503_prints_red_and_backs_off_86400(isolated_home, capsys):
    """@brief TST-007: HTTP 503 -> bright red note, 86400 s backoff cache.

    @details expected_output = bright-red message carrying the 503 error;
            cache idle-time equals attempt time plus 86400; expected
            exception = none (handled internally).
    """
    headers = email.message.Message()
    http_error = urllib.error.HTTPError(
        EXPECTED_PYPI_ENDPOINT, 503, "Service Unavailable", headers, None
    )
    with mock.patch.object(
        version_check.urllib.request,
        "urlopen",
        mock.Mock(side_effect=http_error),
    ):
        version_check.run_version_check("0.0.0")
    out = capsys.readouterr().out
    assert "\033[91m" in out  # nosec B101
    assert "503" in out  # nosec B101
    _assert_cache_fields(isolated_home, 86400)


def test_timeout_failure_prints_red_and_backs_off_86400(
    isolated_home, capsys
):
    """@brief TST-007 error path: TimeoutError -> red note, 86400 backoff.

    @details expected_output = bright-red message carrying the timeout
            error; cache idle-time equals attempt time plus 86400.
    """
    with mock.patch.object(
        version_check.urllib.request,
        "urlopen",
        mock.Mock(side_effect=TimeoutError("timed out")),
    ):
        version_check.run_version_check("0.0.0")
    out = capsys.readouterr().out
    assert "\033[91m" in out  # nosec B101
    assert "timed out" in out  # nosec B101
    _assert_cache_fields(isolated_home, 86400)


def test_ver_report_marks_failed_pypi_source_unknown(
    isolated_home, capsys
):
    """@brief TST-013 (REQ-030/REQ-031): failed PyPI -> unknown row.

    @details expected_output = `unknown (HTTP Error 503: Service
            Unavailable)` in the PyPI row (REQ-030 reason rendering),
            populated GitHub row, bright red note naming PyPI; cache backs
            off 86400 s (PyPI outcome only); expected_exception = none
            (handled internally).
    """

    def _respond(request, timeout):
        if request.get_full_url() == EXPECTED_PYPI_ENDPOINT:
            raise urllib.error.HTTPError(
                EXPECTED_PYPI_ENDPOINT,
                503,
                "Service Unavailable",
                email.message.Message(),
                None,
            )
        response = mock.MagicMock()
        response.__enter__.return_value.read.return_value = json.dumps(
            {"tag_name": "v8.8.8"}
        ).encode("utf-8")
        return response

    urlopen_mock = mock.MagicMock()
    urlopen_mock.side_effect = _respond
    with mock.patch.object(
        version_check.urllib.request, "urlopen", urlopen_mock
    ):
        exit_code = core.main(["--ver"])
    out = capsys.readouterr().out
    assert exit_code == 0  # nosec B101
    assert (  # nosec B101
        "Latest @ PyPI     : unknown (HTTP Error 503: Service"
        " Unavailable)\n" in out
    )
    assert "Latest @ GitHub   : 8.8.8\n" in out  # nosec B101
    assert "\033[91m" in out  # nosec B101
    assert "@ PyPI" in out  # nosec B101
    _assert_cache_fields(isolated_home, 86400)


def test_ver_report_marks_failed_github_source_unknown(
    isolated_home, capsys
):
    """@brief TST-013 (REQ-030/REQ-031): failed GitHub -> unknown row.

    @details expected_output = populated PyPI row, `unknown (timed out)`
            in the GitHub row (REQ-030 reason rendering), bright red note
            naming GitHub; cache refreshed 3600 s (PyPI outcome only);
            expected_exception = none (handled internally).
    """

    def _respond(request, timeout):
        if request.get_full_url() == EXPECTED_GITHUB_ENDPOINT:
            raise TimeoutError("timed out")
        response = mock.MagicMock()
        response.__enter__.return_value.read.return_value = json.dumps(
            {"info": {"version": "9.9.9"}}
        ).encode("utf-8")
        return response

    urlopen_mock = mock.MagicMock()
    urlopen_mock.side_effect = _respond
    with mock.patch.object(
        version_check.urllib.request, "urlopen", urlopen_mock
    ):
        exit_code = core.main(["--ver"])
    out = capsys.readouterr().out
    assert exit_code == 0  # nosec B101
    assert "Latest @ PyPI     : 9.9.9\n" in out  # nosec B101
    assert "Latest @ GitHub   : unknown (timed out)\n" in out  # nosec B101
    assert "\033[91m" in out  # nosec B101
    assert "@ GitHub" in out  # nosec B101
    _assert_cache_fields(isolated_home, 3600)


## @brief Release workflow contract file exercised by TST-012 and
#         TST-015; its file name matches the pending PyPI trusted
#         publisher (DES-016).
RELEASE_WORKFLOW_PATH = (
    Path(__file__).resolve().parents[1]
    / ".github"
    / "workflows"
    / "release-pypi.yml"
)

## @brief Minimum major version per workflow action whose runtime is
#         Node24 or later (DES-015).
# @details `pypa/gh-action-pypi-publish` is a Docker action and declares
#          no JavaScript runtime; its entry keeps the manifest exhaustive
#          over every `uses:` pin of the release workflow.
NODE24_ACTION_MIN_MAJOR = {
    "actions/checkout": 5,
    "actions/attest-build-provenance": 4,
    "mikepenz/release-changelog-builder-action": 6,
    "softprops/action-gh-release": 3,
    "pypa/gh-action-pypi-publish": 1,
}

## @brief Node20 back-compat environment variables forbidden by CTN-010.
NODE20_FALLBACK_VARIABLES = (
    "FORCE_JAVASCRIPT_ACTIONS_TO_NODE24",
    "ACTIONS_ALLOW_USE_UNSECURE_NODE_VERSION",
)


def _release_workflow_pins():
    """@brief Extract every `uses:` pin from the release workflow.

    @details Reads `RELEASE_WORKFLOW_PATH` and applies the line pattern
            `uses:` plus one non-space token; returns pin tokens in
            declaration order. Complexity: O(L) over file lines L.
    @return {list[str]} Pin tokens in `owner/repo@version` form.
    """
    pattern = re.compile(r"\buses:\s*(\S+)")
    pins = []
    for line in RELEASE_WORKFLOW_PATH.read_text(
        encoding="utf-8"
    ).splitlines():
        match = pattern.search(line)
        if match:
            pins.append(match.group(1))
    return pins


@pytest.mark.parametrize(
    "pin", _release_workflow_pins(), ids=lambda pin: pin
)
def test_release_workflow_pin_is_node24_or_later(pin):
    """@brief TST-012 (DES-015): one pin satisfies the Node24 manifest.

    @details expected_output = none; expected_exception = AssertionError
            when the pin action is unlisted or its major version is below
            the Node24-or-later minimum major.
    @param pin {str} Workflow pin token `owner/repo@version`.
    """
    action, _, version = pin.partition("@")
    assert action in NODE24_ACTION_MIN_MAJOR, pin  # nosec B101
    version = version.removeprefix("release/")
    assert version.startswith("v"), pin  # nosec B101
    major = int(version[1:].split(".")[0])
    assert major >= NODE24_ACTION_MIN_MAJOR[action], pin  # nosec B101


def test_release_workflow_declares_node24_release_stack():
    """@brief TST-012 boundary: golden pin oracle for the migrated stack.

    @details expected_output = none; expected_exception = AssertionError
            when the declaration-order pin list differs from the
            build-free Node24 stack (three checkout pins,
            attest-build-provenance, changelog builder, gh-release, PyPI
            publisher).
    """
    assert _release_workflow_pins() == [  # nosec B101
        "actions/checkout@v5",
        "actions/checkout@v5",
        "actions/attest-build-provenance@v4",
        "mikepenz/release-changelog-builder-action@v6",
        "softprops/action-gh-release@v3",
        "actions/checkout@v5",
        "pypa/gh-action-pypi-publish@release/v1",
    ]


def test_release_workflow_has_no_node20_fallback_variables():
    """@brief TST-012 (CTN-010): Node20 opt-out variables stay unset.

    @details expected_output = none; expected_exception = AssertionError
            when any forbidden Node20 fallback or forced-runtime variable
            name occurs in the workflow text.
    """
    workflow_text = RELEASE_WORKFLOW_PATH.read_text(encoding="utf-8")
    for variable in NODE20_FALLBACK_VARIABLES:
        assert variable not in workflow_text, variable  # nosec B101


def _workflow_job_block(name):
    """@brief Extract one top-level job block from the release workflow.

    @details Returns the lines from the two-space-indented `  <name>:`
             header until the next job header (same indentation, `key:`
             form) or end of file. Complexity: O(L) over file lines L.
    @param name {str} YAML job key (e.g. `publish-pypi`).
    @return {str} Job block text including the header line.
    @throws {ValueError} If the header line is absent.
    """
    lines = RELEASE_WORKFLOW_PATH.read_text(encoding="utf-8").splitlines()
    header = f"  {name}:"
    start = lines.index(header)
    end = len(lines)
    for index in range(start + 1, len(lines)):
        if re.fullmatch(r"  [A-Za-z0-9_-]+:", lines[index]):
            end = index
            break
    return "\n".join(lines[start:end])


def test_release_workflow_file_matches_trusted_publisher_contract():
    """@brief TST-015 (DES-016): workflow file name matches the publisher.

    @details expected_output = none; expected_exception = AssertionError
            when the tracked workflow file is not `release-pypi.yml` or
            the legacy `release-uvx.yml` still exists.
    """
    assert RELEASE_WORKFLOW_PATH.name == "release-pypi.yml"  # nosec B101
    workflows_dir = RELEASE_WORKFLOW_PATH.parent
    assert not (workflows_dir / "release-uvx.yml").exists()  # nosec B101


def test_release_workflow_publish_job_is_oidc_master_only():
    """@brief TST-015 (DES-017): OIDC publish job gated on master tags.

    @details expected_output = none; expected_exception = AssertionError
            when the publish job lacks the master gate, the id-token
            permission, the tag checkout, or the PyPI trusted-publishing
            action pin.
    """
    block = _workflow_job_block("publish-pypi")
    assert "needs: [check-branch, release]" in block  # nosec B101
    assert "needs.check-branch.outputs.is_master == 'true'" in block  # nosec B101
    assert "id-token: write" in block  # nosec B101
    assert "actions/checkout" in block  # nosec B101
    assert "pypa/gh-action-pypi-publish@release/v1" in block  # nosec B101


def test_release_workflow_release_job_runs_for_every_tag():
    """@brief TST-015 (DES-018): release job runs for every canonical tag.

    @details expected_output = none; expected_exception = AssertionError
            when the release job carries a branch gate, misses the tag
            checkout or the GitHub release step, or still builds.
    """
    block = _workflow_job_block("release")
    assert "is_master" not in block  # nosec B101
    assert not re.search(r"^\s+if:", block, flags=re.MULTILINE)  # nosec B101
    assert "actions/checkout" in block  # nosec B101
    assert "softprops/action-gh-release" in block  # nosec B101
    assert "python -m build" not in block  # nosec B101


def test_release_workflow_publishes_committed_dist_artifacts():
    """@brief TST-021 (DES-042): release assets come from committed dist/.

    @details expected_output = none; expected_exception = AssertionError
            when the release job does not upload the committed `dist/`
            files (with fail-on-unmatched enforcement) or the publish job
            does not check out the tagged commit before publishing.
    """
    release_block = _workflow_job_block("release")
    publish_block = _workflow_job_block("publish-pypi")
    assert "subject-path: dist/*" in release_block  # nosec B101
    assert "files: dist/**/*" in release_block  # nosec B101
    assert "fail_on_unmatched_files: true" in release_block  # nosec B101
    assert "actions/checkout" in publish_block  # nosec B101


def test_release_workflow_runs_no_build_or_release_checks():
    """@brief TST-021 (DES-043): no build or build-preparatory step runs.

    @details expected_output = none; expected_exception = AssertionError
            when the workflow references `scripts/build.sh`,
            `scripts/pre-release-check.sh`, any package build command, or
            any build-preparatory toolchain setup step.
    """
    workflow_text = RELEASE_WORKFLOW_PATH.read_text(encoding="utf-8")
    assert "scripts/build.sh" not in workflow_text  # nosec B101
    assert "pre-release-check.sh" not in workflow_text  # nosec B101
    assert "python -m build" not in workflow_text  # nosec B101
    assert "Set up Python" not in workflow_text  # nosec B101
    assert "Set up uv" not in workflow_text  # nosec B101
    assert "setup-python" not in workflow_text  # nosec B101
    assert "setup-uv" not in workflow_text  # nosec B101


## @brief Packaging metadata file exercised by the PyPI classifier
#         acceptance contract; `project.classifiers` is core metadata
#         validated by the PyPI upload endpoint (DES-016, DES-017).
PYPROJECT_PATH = Path(__file__).resolve().parents[1] / "pyproject.toml"

## @brief Classifier literal rejected by the PyPI upload endpoint with
#         `400 Bad Request: is not a valid classifier` (defect evidence).
PYPI_REJECTED_CLASSIFIER = (
    "Topic :: Software Development :: Configuration Management"
)

## @brief Golden allowlist of PyPI-valid trove classifiers; every
#         `project.classifiers` entry MUST be a member in this order.
PYPI_VALID_CLASSIFIERS = (
    "Development Status :: 4 - Beta",
    "Environment :: Console",
    "Intended Audience :: Developers",
    "Programming Language :: Python :: 3.11",
    "Programming Language :: Python :: 3.12",
    "Topic :: Utilities",
)


def test_pyproject_classifiers_are_pypi_accepted():
    """@brief Packaging contract: every classifier uploads to PyPI.

    @details expected_output = none; expected_exception = AssertionError
            when the tracked `pyproject.toml` declares the PyPI-rejected
            classifier literal or any classifier outside the PyPI-valid
            golden allowlist. Parses the tracked file read-only (same
            contract-fixture strategy as the workflow tests above);
            complexity: O(C) over declared classifiers C.
    """
    metadata = tomllib.loads(PYPROJECT_PATH.read_text(encoding="utf-8"))
    classifiers = tuple(metadata["project"]["classifiers"])
    assert PYPI_REJECTED_CLASSIFIER not in classifiers  # nosec B101
    assert classifiers == PYPI_VALID_CLASSIFIERS  # nosec B101


## @brief Release-artifact directory exercised by the dist/ packaging
#         contract; `.github/workflows/release-pypi.yml` publishes the
#         tracked `dist/` files verbatim at the tagged commit (DES-042),
#         so their embedded core metadata is a release-blocking contract.
DIST_DIR = Path(__file__).resolve().parents[1] / "dist"


def _dist_artifact_paths():
    """@brief Collect the tracked release artifacts from dist/.

    @details Returns the first-level wheels (`*.whl`) and sdists
            (`*.tar.gz`) sorted by file name so assertions stay
            order-stable; every other dist/ entry is ignored. Read-only
            filesystem access. Complexity: O(A) over artifacts A.
    @return {List[Path]} Sorted artifact paths; empty when dist/ is
            absent.
    """
    if not DIST_DIR.is_dir():
        return []
    candidates = sorted(DIST_DIR.iterdir(), key=lambda item: item.name)
    return [
        item for item in candidates
        if item.is_file() and item.name.endswith((".whl", ".tar.gz"))
    ]


def _artifact_core_metadata(path):
    """@brief Extract the RFC 822 core-metadata block of one artifact.

    @details Wheels expose `<name>-<version>.dist-info/METADATA`;
            sdists expose `<name>-<version>/PKG-INFO`; both header
            blocks are parsed with `email.message_from_string`.
            Read-only archive access. Complexity: O(S) over archive
            bytes S.
    @param path {Path} Release artifact ending in `.whl` or `.tar.gz`.
    @return {email.message.Message} Parsed core metadata exposing the
            `Version` header and the repeated `Classifier` headers.
    @throws {StopIteration} If the archive carries no core-metadata
            member (structurally invalid artifact, DES-033 contract).
    @throws {AssertionError} If the located PKG-INFO member is not an
            extractable regular file (defensive `Optional` narrowing).
    """
    if path.name.endswith(".whl"):
        with zipfile.ZipFile(path) as archive:
            member = next(
                name for name in archive.namelist()
                if name.endswith(".dist-info/METADATA")
            )
            text = archive.read(member).decode("utf-8")
    else:
        with tarfile.open(path, "r:gz") as archive:
            info = next(
                item for item in archive.getmembers()
                if item.isfile() and item.name.endswith("/PKG-INFO")
            )
            member_file = archive.extractfile(info)
            assert member_file is not None, "PKG-INFO must be extractable"  # nosec B101
            text = member_file.read().decode("utf-8")
    return email.message_from_string(text)


def test_dist_artifacts_metadata_match_pyproject_and_pypi_acceptance():
    """@brief Packaging contract: dist/ artifacts carry pyproject metadata.

    @details expected_output = none; expected_exception = AssertionError
            when dist/ lacks the sdist-plus-wheel publishing pair, any
            artifact embeds the PyPI-rejected classifier literal, or any
            artifact's embedded `Version`/`Classifier` core metadata
            diverges from the tracked `pyproject.toml` declarations
            (staleness the release workflow would publish verbatim;
            DES-017, DES-042). Parses the tracked artifacts read-only
            (same contract-fixture strategy as the pyproject test
            above); complexity: O(A*S) over artifacts A and bytes S.
    """
    metadata = tomllib.loads(PYPROJECT_PATH.read_text(encoding="utf-8"))
    expected_version = metadata["project"]["version"]
    expected_classifiers = tuple(metadata["project"]["classifiers"])
    artifacts = _dist_artifact_paths()
    wheels = [item for item in artifacts if item.name.endswith(".whl")]
    sdists = [item for item in artifacts if item.name.endswith(".tar.gz")]
    assert wheels, "dist/ must hold at least one wheel for publishing"  # nosec B101
    assert sdists, "dist/ must hold at least one sdist for publishing"  # nosec B101
    for artifact in artifacts:
        artifact_metadata = _artifact_core_metadata(artifact)
        classifiers = tuple(artifact_metadata.get_all("Classifier") or ())
        assert PYPI_REJECTED_CLASSIFIER not in classifiers  # nosec B101
        assert artifact_metadata["Version"] == expected_version  # nosec B101
        assert classifiers == expected_classifiers  # nosec B101


## @brief Repository tooling scripts exercised by TST-022 and TST-023;
#         resolved relative to this test file so the suite stays
#         location-independent.
CLEAN_SCRIPT_PATH = (
    Path(__file__).resolve().parents[1] / "scripts" / "clean.sh"
)
BUILD_SCRIPT_PATH = (
    Path(__file__).resolve().parents[1] / "scripts" / "build.sh"
)
PREFLIGHT_SCRIPT_PATH = (
    Path(__file__).resolve().parents[1] / "scripts" / "pre-release-check.sh"
)

## @brief Execution-generated paths seeded into the sandbox repository
#         (DES-046, DES-047, DES-048): tool caches, build intermediates,
#         the uv virtual environment, nested bytecode caches and package
#         metadata, and coverage data files.
SANDBOX_GENERATED_PATHS = (
    ".pytest_cache/CACHEDIR.TAG",
    ".ruff_cache/0.1.2/synthetic.log",
    ".mypy_cache/3.11/synthetic.json",
    "build/lib/synthetic_pkg.py",
    ".venv/pyvenv.cfg",
    "src/synthetic_pkg/__pycache__/synthetic_module.cpython-311.pyc",
    "src/enalotto.egg-info/PKG-INFO",
    ".coverage",
    ".coverage.host.12345.67890",
)

## @brief Content the cleaner MUST preserve (DES-050): one commit-tracked
#         file, one untracked user file, and one versioned `dist/` release
#         artifact.
SANDBOX_PRESERVED_PATHS = (
    "tracked.txt",
    "notes.txt",
    "dist/enalotto-0.0.0.tar.gz",
)


def _sandbox_git(repo, *args):
    """@brief Run one git command inside the sandbox repository.

    @details Passes throwaway committer identity options so the commit
             works without inheriting any developer git configuration.
    @param repo {Path} Sandbox repository root.
    @param args {tuple[str, ...]} Git argv executed after the repo flag.
    @return {None}
    """
    subprocess.run(  # nosec B603 B607
        ["git", "-C", str(repo), "-c", "user.name=dev",
         "-c", "user.email=dev@example.invalid", *args],
        check=True, capture_output=True,
    )


@pytest.fixture
def sandbox_repo(tmp_path):
    """@brief Create a disposable git repository seeded for TST-022.

    @details Lives under `tmp_path` in a directory whose name contains
             spaces (DES-044); carries the copied `scripts/clean.sh`, one
             commit-tracked file, one untracked user file, a `dist/`
             release artifact, and every generated path of
             `SANDBOX_GENERATED_PATHS`. The real repository is never
             touched.
    @param tmp_path {Path} pytest per-test temporary directory.
    @return {Path} The sandbox repository root.
    """
    repo = tmp_path / "sandbox repo with spaces"
    (repo / "scripts").mkdir(parents=True)
    shutil.copyfile(CLEAN_SCRIPT_PATH, repo / "scripts" / "clean.sh")
    (repo / "scripts" / "clean.sh").chmod(0o755)
    (repo / "tracked.txt").write_text("tracked content\n", encoding="utf-8")
    for relative in SANDBOX_GENERATED_PATHS:
        seeded = repo / relative
        seeded.parent.mkdir(parents=True, exist_ok=True)
        seeded.write_text("synthetic generated bytes\n", encoding="utf-8")
    (repo / "dist").mkdir(exist_ok=True)
    (repo / "dist" / "enalotto-0.0.0.tar.gz").write_text(
        "release artifact bytes\n", encoding="utf-8"
    )
    _sandbox_git(repo, "init", "-q")
    _sandbox_git(repo, "add", "tracked.txt")
    _sandbox_git(repo, "commit", "-qm", "sandbox init")
    (repo / "notes.txt").write_text(
        "untracked user content\n", encoding="utf-8"
    )
    return repo


def _run_sandbox_clean(repo):
    """@brief Execute the sandbox copy of `scripts/clean.sh`.

    @param repo {Path} Sandbox repository root used as the child cwd.
    @return {subprocess.CompletedProcess[str]} Completed run record.
    """
    return subprocess.run(  # nosec B603 B607
        ["bash", str(repo / "scripts" / "clean.sh")],
        check=False,
        cwd=str(repo), capture_output=True, text=True,
    )


def test_clean_script_removes_generated_paths_and_preserves_content(
    sandbox_repo,
):
    """@brief TST-022 (DES-045..DES-050): the first run cleans, never harms.

    @details expected_output = per-target cleanup log; expected_exception
            = AssertionError when the run exits non-zero, any generated
            path survives, or any tracked, untracked, or `dist/` content
            is deleted.
    @param sandbox_repo {Path} Seeded sandbox repository fixture.
    """
    result = _run_sandbox_clean(sandbox_repo)
    assert result.returncode == 0, result.stderr  # nosec B101
    for relative in SANDBOX_GENERATED_PATHS:
        assert not (sandbox_repo / relative).exists(), relative  # nosec B101
    for relative in SANDBOX_PRESERVED_PATHS:
        assert (sandbox_repo / relative).is_file(), relative  # nosec B101
    assert "==> [CLEAN] removed:" in result.stdout  # nosec B101
    assert "dist/ release artifacts preserved." in result.stdout  # nosec B101


def test_clean_script_second_run_is_removal_free_noop(sandbox_repo):
    """@brief TST-022 (DES-049): the second run is an idempotent no-op.

    @details expected_output = skip log only; expected_exception =
            AssertionError when the second run exits non-zero, removes
            anything, or does not report the absent targets as skipped.
    @param sandbox_repo {Path} Seeded sandbox repository fixture.
    """
    assert _run_sandbox_clean(sandbox_repo).returncode == 0  # nosec B101
    second = _run_sandbox_clean(sandbox_repo)
    assert second.returncode == 0, second.stderr  # nosec B101
    assert "==> [CLEAN] removed:" not in second.stdout  # nosec B101
    assert "absent, skipping:" in second.stdout  # nosec B101


def test_clean_script_static_contract():
    """@brief TST-022 (DES-044, DES-045): the static script contract holds.

    @details expected_output = none; expected_exception = AssertionError
            when the script is missing, not executable, syntactically
            invalid, not git-root-resolved, missing the toolchain gate,
            or carrying a destructive git command or a `dist/` removal
            target (CTN-011, DES-050).
    """
    assert CLEAN_SCRIPT_PATH.is_file()  # nosec B101
    assert os.access(CLEAN_SCRIPT_PATH, os.X_OK)  # nosec B101
    syntax = subprocess.run(  # nosec B603 B607
        ["bash", "-n", str(CLEAN_SCRIPT_PATH)],
        check=False,
        capture_output=True, text=True,
    )
    assert syntax.returncode == 0, syntax.stderr  # nosec B101
    text = CLEAN_SCRIPT_PATH.read_text(encoding="utf-8")
    assert "set -Eeuo pipefail" in text  # nosec B101
    assert "command -v git" in text  # nosec B101
    assert "rev-parse --show-toplevel" in text  # nosec B101
    assert "git clean" not in text  # nosec B101
    assert "git reset" not in text  # nosec B101
    assert "-path ./dist -prune" in text  # nosec B101
    assert not re.search(r"remove_target[^\n]*dist", text)  # nosec B101


def test_build_script_delegates_prebuild_cleanup_before_any_build_action():
    """@brief TST-023 (DES-051, CTN-011): build.sh delegates, never destroys.

    @details expected_output = none; expected_exception = AssertionError
            when `scripts/build.sh` does not invoke `scripts/clean.sh`
            after the toolchain loop and before the `dist/` stale-artifact
            removal and the build command, or when any of the three
            tooling scripts contains a destructive git command.
    """
    text = BUILD_SCRIPT_PATH.read_text(encoding="utf-8")
    toolchain_pos = text.index("for build_tool in git uv")
    clean_pos = text.index('bash "${SCRIPT_DIR}/clean.sh"')
    dist_pos = text.index("DIST_DIR=")
    # rindex anchors the real invocation, not the header-documentation
    # mention of the build command.
    build_pos = text.rindex("python -m build")
    assert toolchain_pos < clean_pos < dist_pos < build_pos  # nosec B101
    for script_path in (
        BUILD_SCRIPT_PATH, CLEAN_SCRIPT_PATH, PREFLIGHT_SCRIPT_PATH,
    ):
        script_text = script_path.read_text(encoding="utf-8")
        assert "git clean" not in script_text  # nosec B101
        assert "git reset --hard" not in script_text  # nosec B101


EXPECTED_PRINT_TREE_STALE_SCHEMA = 'Application_Configuration - Current configuration\n├── version_check - [Path: version_check] Online version check executed before argument parsing.\n│   └── disable-version-check = "no" (default)\n│       ╭─────┬───────╮\n│       │ Sel │ Value │\n│       ╞═════╪═══════╡\n│       │ [*] │ "no"  │\n│       ├─────┼───────┤\n│       │ [ ] │ "yes" │\n│       ╰─────┴───────╯\n└── pushover - [Path: pushover] Pushover delivery credentials used by the execute command.\n    ├── token = "" (default)\n    │   ╭────────┬───────╮\n    │   │ Type   │ Value │\n    │   ╞════════╪═══════╡\n    │   │ String │ ""    │\n    │   ╰────────┴───────╯\n    ├── user = "" (default)\n    │   ╭────────┬───────╮\n    │   │ Type   │ Value │\n    │   ╞════════╪═══════╡\n    │   │ String │ ""    │\n    │   ╰────────┴───────╯\n    └── priority = "0" (default)\n        ╭─────┬───────╮\n        │ Sel │ Value │\n        ╞═════╪═══════╡\n        │ [ ] │ "-2"  │\n        ├─────┼───────┤\n        │ [ ] │ "-1"  │\n        ├─────┼───────┤\n        │ [*] │ "0"   │\n        ├─────┼───────┤\n        │ [ ] │ "1"   │\n        ╰─────┴───────╯'

EXPECTED_INFO_TREE_STALE_SCHEMA = "Application_Configuration - Configuration schema and command reference\n├── version_check - [Path: version_check] Online version check executed before argument parsing.\n│   Full overwrite : --set version_check '{\"disable-version-check\":\"no\"}'\n│   Reset block : --unset version_check\n│   └── disable-version-check - [Selection: 2 allowed values] Disable the automatic online version check executed before argument parsing; --ver and --version stay active.\n│       Default : \"no\" (restored via: --unset version_check:disable-version-check)\n│       Set cmd : --set version_check:disable-version-check no\n│       Allowed Values:\n│       ╭───────┬─────────┬─────────╮\n│       │ Value │ Default │ Meaning │\n│       ╞═══════╪═════════╪═════════╡\n│       │ no    │ default │ -       │\n│       ├───────┼─────────┼─────────┤\n│       │ yes   │         │ -       │\n│       ╰───────┴─────────┴─────────╯\n└── pushover - [Path: pushover] Pushover delivery credentials used by the execute command.\n    Full overwrite : --set pushover '{\"token\":\"\",\"user\":\"\",\"priority\":\"0\"}'\n    Reset block : --unset pushover\n    ├── token - [String: empty or 30 ASCII alphanumeric characters] Pushover application API token identifying the sending application; empty leaves execute disabled.\n    │   Default : \"\" (restored via: --unset pushover:token)\n    │   Set cmd : --set pushover:token xxxxxxxxxxxxxxxxxxxxxxxxxxxxxx\n    │   Constraint:\n    │   ╭────────┬───────────────────────────────────────────╮\n    │   │ Type   │ Constraint                                │\n    │   ╞════════╪═══════════════════════════════════════════╡\n    │   │ String │ empty or 30 ASCII alphanumeric characters │\n    │   ╰────────┴───────────────────────────────────────────╯\n    ├── user - [String: empty or 30 ASCII alphanumeric characters] Pushover user or group key receiving the execute notification; empty leaves execute disabled.\n    │   Default : \"\" (restored via: --unset pushover:user)\n    │   Set cmd : --set pushover:user xxxxxxxxxxxxxxxxxxxxxxxxxxxxxx\n    │   Constraint:\n    │   ╭────────┬───────────────────────────────────────────╮\n    │   │ Type   │ Constraint                                │\n    │   ╞════════╪═══════════════════════════════════════════╡\n    │   │ String │ empty or 30 ASCII alphanumeric characters │\n    │   ╰────────┴───────────────────────────────────────────╯\n    └── priority - [Selection: 4 allowed values] Pushover message priority of the execute notification; emergency priority 2 is not supported.\n        Default : \"0\" (restored via: --unset pushover:priority)\n        Set cmd : --set pushover:priority 0\n        Allowed Values:\n        ╭───────┬─────────┬─────────╮\n        │ Value │ Default │ Meaning │\n        ╞═══════╪═════════╪═════════╡\n        │ -2    │         │ -       │\n        ├───────┼─────────┼─────────┤\n        │ -1    │         │ -       │\n        ├───────┼─────────┼─────────┤\n        │ 0     │ default │ -       │\n        ├───────┼─────────┼─────────┤\n        │ 1     │         │ -       │\n        ╰───────┴─────────┴─────────╯"


def test_print_and_info_render_schema_tree_from_stale_schema_file(
    isolated_home, capsys,
):
    """@brief Stale-schema reproducer: schema drift never blocks rendering.

    @details UUTs: config_render.handle_print, config_render.handle_info
            (L1 composed). expected_output = exit status 0 for both
            commands, the schema-shaped `Application_Configuration`
            golden trees on stdout, empty stderr, and a byte-identical
            configuration file; expected_exception = AssertionError.
            A file persisted by an older schema version (the removed
            Notifications section) is not schema-displayable (DES-010)
            and MUST NOT abort the schema-driven renderers: the golden
            schema-shaped output carrying the current `version_check`
            schema section is mandated (TST-008, REQ-019, REQ-042,
            REQ-023).
    @param isolated_home {Path} Fixture redirecting `$HOME` into tmp_path.
    @param capsys {pytest.CaptureFixture} Stdout/stderr capture.
    @return {None}
    """
    configuration_file = (
        isolated_home / ".config" / "enalotto" / "config.json"
    )
    configuration_file.parent.mkdir(parents=True, exist_ok=True)
    stale_payload = (
        '{"Notifications": {"new_version_color": "bright_green", '
        '"error_color": "bright_red"}}\n'
    )
    configuration_file.write_text(stale_payload, encoding="utf-8")

    assert config_render.handle_print(["--print"]) == 0  # nosec B101
    assert config_render.handle_info(["--info"]) == 0  # nosec B101

    captured = capsys.readouterr()
    assert captured.out == (  # nosec B101
        EXPECTED_PRINT_TREE_STALE_SCHEMA
        + "\n"
        + EXPECTED_INFO_TREE_STALE_SCHEMA
        + "\n"
    )
    assert captured.err == ""  # nosec B101
    assert configuration_file.read_text(encoding="utf-8") == stale_payload  # nosec B101


def test_version_check_parameter_config_cli_round_trip(
    isolated_home, capsys
):
    """@brief TST-010: canonical `version_check` paths round-trip.

    @details UUTs: config.handle_set, config.handle_get,
            config.handle_unset, config_render.handle_print (L1
            composed). expected_output = `--set` exits 0 silently,
            `--get` prints the JSON-quoted value, `--unset` exits 0
            silently restoring the schema default, an unknown path exits
            1 with an `Error: ` stderr diagnostic and empty stdout,
            version_check_disabled() tracks the stored value (REQ-042,
            REQ-043), and `--print` renders the parameter;
            expected_exception = none.
    """
    config.ensure_bootstrapped()
    assert config.handle_set(  # nosec B101
        ["--set", "version_check:disable-version-check", "yes"]
    ) == 0
    assert config.handle_get(  # nosec B101
        ["--get", "version_check:disable-version-check"]
    ) == 0
    assert capsys.readouterr().out == "\"yes\"\n"  # nosec B101
    assert config.version_check_disabled() is True  # nosec B101

    assert config.handle_unset(  # nosec B101
        ["--unset", "version_check:disable-version-check"]
    ) == 0
    assert config.handle_get(  # nosec B101
        ["--get", "version_check:disable-version-check"]
    ) == 0
    assert capsys.readouterr().out == "\"no\"\n"  # nosec B101
    assert config.version_check_disabled() is False  # nosec B101

    assert config.handle_get(["--get", "nosuchsection"]) == 1  # nosec B101
    captured = capsys.readouterr()
    assert captured.out == ""  # nosec B101
    assert captured.err.startswith("Error: ")  # nosec B101

    assert config_render.handle_print(["--print"]) == 0  # nosec B101
    assert "disable-version-check" in capsys.readouterr().out  # nosec B101


def test_set_persists_only_non_default_entries(isolated_home, capsys):
    """@brief TST-035 (REQ-049/REQ-050): default-equal entries never persist.

    @details UUTs: config.ensure_bootstrapped, config.handle_set,
            config.handle_get (L1 composed). expected_output = bootstrap
            initializes the empty JSON object `{}` (DES-074), `--set yes`
            persists only the non-default delta, `--set no` (the schema
            default) removes the persisted entry collapsing the file to
            `{}`, and `--get` still resolves both values; success writes
            print nothing on stdout; expected_exception = none.
    @param isolated_home {Path} Fixture redirecting `$HOME` into tmp_path.
    @param capsys {pytest.CaptureFixture} Stdout/stderr capture.
    """
    config.ensure_bootstrapped()
    configuration_file = (
        isolated_home / ".config" / "enalotto" / "config.json"
    )
    assert configuration_file.read_text(encoding="utf-8") == "{}\n"  # nosec B101

    assert config.handle_set(  # nosec B101
        ["--set", "version_check:disable-version-check", "yes"]
    ) == 0
    assert capsys.readouterr().out == ""  # nosec B101
    assert json.loads(configuration_file.read_text(encoding="utf-8")) == {  # nosec B101
        "version_check": {"disable-version-check": "yes"}
    }

    assert config.handle_set(  # nosec B101
        ["--set", "version_check:disable-version-check", "no"]
    ) == 0
    assert json.loads(configuration_file.read_text(encoding="utf-8")) == {}  # nosec B101
    assert config.handle_get(  # nosec B101
        ["--get", "version_check:disable-version-check"]
    ) == 0
    assert capsys.readouterr().out == "\"no\"\n"  # nosec B101


def test_unset_removes_restored_entries_and_empty_sections(isolated_home):
    """@brief TST-035 (REQ-051): `--unset` prunes restored default entries.

    @details UUTs: config.handle_unset, config.prune_defaults (L1
            composed). expected_output = unsetting the parameter removes
            the persisted entry, unsetting the whole section removes the
            emptied section, and every fully-default outcome collapses
            the persisted file to `{}`; expected_exception = none.
    @param isolated_home {Path} Fixture redirecting `$HOME` into tmp_path.
    """
    configuration_file = (
        isolated_home / ".config" / "enalotto" / "config.json"
    )
    _write_config(
        isolated_home,
        '{"version_check": {"disable-version-check": "yes"}}\n',
    )
    assert config.handle_unset(  # nosec B101
        ["--unset", "version_check:disable-version-check"]
    ) == 0
    assert json.loads(configuration_file.read_text(encoding="utf-8")) == {}  # nosec B101

    _write_config(
        isolated_home,
        '{"version_check": {"disable-version-check": "yes"}}\n',
    )
    assert config.handle_unset(["--unset", "version_check"]) == 0  # nosec B101
    assert json.loads(configuration_file.read_text(encoding="utf-8")) == {}  # nosec B101


def test_partial_payload_resolves_defaults_and_bootstraps_empty_object(
    isolated_home, capsys,
):
    """@brief TST-036 (REQ-052/DES-074): partial payloads act as defaults.

    @details UUTs: config.validate_config, config.handle_get,
            config.handle_set (L1 composed). expected_output = strict
            validation accepts `{}` and a partial section payload,
            `--get` resolves absent parameter and section entries to
            their schema defaults, and `--set` mutates a section missing
            from the file; expected_exception = none.
    @param isolated_home {Path} Fixture redirecting `$HOME` into tmp_path.
    @param capsys {pytest.CaptureFixture} Stdout/stderr capture.
    """
    config.validate_config({})
    config.validate_config({"version_check": {}})
    config.ensure_bootstrapped()
    configuration_file = (
        isolated_home / ".config" / "enalotto" / "config.json"
    )
    assert json.loads(configuration_file.read_text(encoding="utf-8")) == {}  # nosec B101

    assert config.handle_get(  # nosec B101
        ["--get", "version_check:disable-version-check"]
    ) == 0
    assert capsys.readouterr().out == "\"no\"\n"  # nosec B101
    assert config.handle_get(["--get", "version_check"]) == 0  # nosec B101
    assert (  # nosec B101
        capsys.readouterr().out
        == '{"disable-version-check": "no"}\n'
    )

    assert config.handle_set(  # nosec B101
        ["--set", "version_check:disable-version-check", "yes"]
    ) == 0
    assert json.loads(configuration_file.read_text(encoding="utf-8")) == {  # nosec B101
        "version_check": {"disable-version-check": "yes"}
    }


## @brief Repository root anchoring the file-level contract fixtures
#         (gitignore, launcher, README, pyproject) exercised next.
PROJECT_ROOT = Path(__file__).resolve().parents[1]

## @brief Launcher script contract target (TST-029, DES-076).
LAUNCHER_SCRIPT_PATH = PROJECT_ROOT / "scripts" / "enalotto.sh"

## @brief Restricted PATH excluding `uv` for the CTN-012 sandbox probe.
RESTRICTED_PATH = "/usr/bin:/bin"


def test_notification_colors_embedded_json_contract(
    isolated_home, capsys
):
    """@brief TST-011 (REQ-026/REQ-041): notifications use embedded JSON.

    @details UUTs: colors.notification_colors (L0),
            version_check.run_version_check (L1 composed).
            expected_output = the embedded JSON assigns bright_green and
            bright_red, the resolved ANSI SGR prefixes equal the 92/91
            literals, and the rendered availability and failure notes
            start with exactly those prefixes and end with the reset
            suffix; expected_exception = none.
    """
    embedded = json.loads(colors.COLOR_CONFIG_JSON)
    assert embedded["notifications"] == {  # nosec B101
        "new_version_color": "bright_green",
        "error_color": "bright_red",
    }
    prefixes = colors.notification_colors()
    assert prefixes == {  # nosec B101
        "new_version_color": "\033[92m",
        "error_color": "\033[91m",
    }
    with mock.patch.object(
        version_check.urllib.request,
        "urlopen",
        _mock_urlopen({"info": {"version": "9.9.9"}}),
    ):
        version_check.run_version_check("0.0.0")
    out = capsys.readouterr().out
    assert out.startswith(prefixes["new_version_color"])  # nosec B101
    assert out.endswith("\033[0m\n")  # nosec B101
    _cache_file(isolated_home).unlink()
    http_error = urllib.error.HTTPError(
        EXPECTED_PYPI_ENDPOINT,
        503,
        "Service Unavailable",
        email.message.Message(),
        None,
    )
    with mock.patch.object(
        version_check.urllib.request,
        "urlopen",
        mock.Mock(side_effect=http_error),
    ):
        version_check.run_version_check("0.0.0")
    out = capsys.readouterr().out
    assert out.startswith(prefixes["error_color"])  # nosec B101
    assert out.endswith("\033[0m\n")  # nosec B101


def test_print_tree_edges_match_schema_and_details_carry_owner_prefix(
    isolated_home,
):
    """@brief TST-009: rendered tree matches schema topology and prefixes.

    @details UUTs: config_render.build_print_root,
            config_render.render_tree (L1). expected_output = the
            edge-marked node count equals sections plus parameters from
            config.SCHEMA, every non-node line carries only
            continuation-prefix segments and never an edge marker, and
            every section heading embeds `[Path: <token>]`;
            expected_exception = none.
    """
    config.ensure_bootstrapped()
    payload = config.load_display()
    root = config_render.build_print_root(payload, None)
    lines = config_render.render_tree(root).split("\n")
    edge = re.compile(r"^(?:│   |    )*(?:├── |└── )")
    node_lines = [line for line in lines if edge.match(line)]
    expected_nodes = len(config.SCHEMA) + sum(
        len(section.params) for section in config.SCHEMA
    )
    assert len(node_lines) == expected_nodes  # nosec B101
    assert lines[0] == (  # nosec B101
        "Application_Configuration - Current configuration"
    )
    for section in config.SCHEMA:
        assert any(  # nosec B101
            f"[Path: {section.token}]" in line for line in node_lines
        )
    for line in lines[1:]:
        if not edge.match(line):
            assert re.match(r"^(?:│   |    )+", line)  # nosec B101
            assert not re.search(r"├── |└── ", line)  # nosec B101


def test_print_and_info_tables_follow_glyph_contract(
    isolated_home, capsys
):
    """@brief TST-024 (DES-053..DES-056): box-drawing glyph contract.

    @details UUTs: config_render.handle_print,
            config_render.handle_info (L1 composed). expected_output =
            every non-ASCII character belongs to the mandated table
            glyph set plus the tree last-child connector `└`, every
            glyph line matches the rounded-corner border grammar
            (top `╭─┬╮`, bottom `╰─┴╯`, double-line header separator
            `╞═╪╡`, single-line row separator `├─┼┤`, data rows `│...│`),
            and each border kind occurs; expected_exception = none.
    """
    config.ensure_bootstrapped()
    assert config_render.handle_print(["--print"]) == 0  # nosec B101
    assert config_render.handle_info(["--info"]) == 0  # nosec B101
    out = capsys.readouterr().out
    allowed = set("─│╭╮╰╯├┤┬┴┼═╞╪╡└")
    edge_line = re.compile(r"^(?:│   |    )*(?:├── |└── )")
    shape = re.compile(
        r"^(?:│   |    )*(╭[─┬]*╮|╰[─┴]*╯|╞[═╪]*╡|├[─┼]*┤|│.*)$"
    )
    borders = {"top": 0, "bottom": 0, "header": 0, "row": 0}
    for line in out.split("\n"):
        glyphs = {c for c in line if ord(c) > 127}
        assert glyphs <= allowed  # nosec B101
        if not glyphs or edge_line.match(line):
            continue
        assert shape.match(line)  # nosec B101
        stripped = re.sub(r"^(?:│   |    )*", "", line)
        if stripped.startswith("╭"):
            borders["top"] += 1
        elif stripped.startswith("╰"):
            borders["bottom"] += 1
        elif stripped.startswith("╞"):
            borders["header"] += 1
        elif stripped.startswith("├"):
            borders["row"] += 1
    assert all(count > 0 for count in borders.values())  # nosec B101


def test_gitignore_keeps_dist_traversable():
    """@brief TST-019 (DES-040): dist/ stays selectively re-includable.

    @details expected_output = `git check-ignore -v --no-index`
            resolves every probed `dist/` path to the `!dist/` or
            `!dist/**/*` re-include rule (last matching pattern),
            proving selective re-inclusion of versionable files;
            expected_exception = none.
    """
    gitignore = (PROJECT_ROOT / ".gitignore").read_text(encoding="utf-8")
    assert "!dist/" in gitignore  # nosec B101
    assert "!dist/**/*" in gitignore  # nosec B101
    for probe in ("dist/probe.whl", "dist/nested/probe.tar.gz"):
        result = subprocess.run(  # nosec B603 B607
            ["git", "-C", str(PROJECT_ROOT), "check-ignore",
             "-v", "--no-index", probe],
            check=False,
            capture_output=True,
            text=True,
        )
        fields = result.stdout.rstrip("\n").split("\t")
        assert len(fields) == 2, (probe, result.stdout, result.stderr)  # nosec B101
        assert "!dist/" in fields[0], (probe, result.stdout)  # nosec B101


def test_release_workflow_runs_on_pinned_ubuntu_2404():
    """@brief TST-020 (DES-041): every job pins ubuntu-24.04.

    @details expected_output = every `runs-on:` value equals
            `ubuntu-24.04` and no `ubuntu-latest` label occurs anywhere
            in the release workflow; expected_exception = none.
    """
    text = RELEASE_WORKFLOW_PATH.read_text(encoding="utf-8")
    runs_on = re.findall(r"^\s*runs-on:\s*(\S+)\s*$", text, re.MULTILINE)
    assert runs_on  # nosec B101
    assert set(runs_on) == {"ubuntu-24.04"}  # nosec B101
    assert "ubuntu-latest" not in text  # nosec B101


def test_pyproject_build_system_requires_setuptools_77_without_wheel():
    """@brief TST-030 (DES-057): build-system floor matches PEP 639.

    @details expected_output = build-system requires contains exactly
            the `setuptools>=77.0.0` floor and `build>=1.0.0`, with no
            `wheel` entry; expected_exception = none.
    """
    metadata = tomllib.loads(PYPROJECT_PATH.read_text(encoding="utf-8"))
    requires = metadata["build-system"]["requires"]
    assert requires == ["setuptools>=77.0.0", "build>=1.0.0"]  # nosec B101


def test_pyproject_declares_dual_entry_points():
    """@brief TST-031 (DES-003, REQ-048): exactly two console-script
            entry points.

    @details expected_output = `project.scripts` maps exactly
            `enalotto` (long name) and `lotto`
            (short name) to the same `enalotto.__main__:main`
            CLI function; no other entry point exists;
            expected_exception = none.
    """
    metadata = tomllib.loads(PYPROJECT_PATH.read_text(encoding="utf-8"))
    assert metadata["project"]["scripts"] == {  # nosec B101
        "enalotto": "enalotto.__main__:main",
        "lotto": "enalotto.__main__:main",
    }


def test_readme_command_and_configuration_documentation_contract():
    """@brief TST-032 (DES-059/DES-060): README stays behavior-consistent.

    @details expected_output = README carries the exact REQ-003 upgrade
            argv and the REQ-032 develop argv, documents the
            `version_check:disable-version-check` parameter, and keeps
            no stale schema-empty or configurable-color claims;
            expected_exception = none.
    """
    text = (PROJECT_ROOT / "README.md").read_text(encoding="utf-8")
    assert (  # nosec B101
        "`uv tool install enalotto --reinstall --refresh`"
        in text
    )
    assert (  # nosec B101
        "`uv tool install enalotto --reinstall --from "
        "git+https://github.com/Ogekuri/Ogekuri/Enalotto.git@develop`"
        in text
    )
    assert "version_check:disable-version-check" in text  # nosec B101
    assert "currently defines no sections" not in text  # nosec B101
    assert "notification-color subsystem" not in text  # nosec B101


@pytest.mark.skipif(
    hasattr(os, "geteuid") and os.geteuid() == 0,
    reason="permission bits do not block the root user",
)
def test_cache_write_failure_does_not_abort_dispatch(
    isolated_home, capsys
):
    """@brief TST-027 (REQ-046): unwritable cache never aborts the CLI.

    @details UUT: core.main (L2). expected_output = with a read-only
            `$HOME/.cache` directory and a mocked newer PyPI release,
            the green note prints, the gated check returns normally,
            the help screen dispatches, and the exit code is 0 with no
            traceback; expected_exception = none.
    """
    cache_dir = isolated_home / ".cache"
    cache_dir.mkdir()
    cache_dir.chmod(0o500)
    try:
        with mock.patch.object(
            version_check.urllib.request,
            "urlopen",
            _mock_urlopen({"info": {"version": "9.9.9"}}),
        ):
            exit_code = core.main([])
    finally:
        cache_dir.chmod(0o700)
    assert exit_code == 0  # nosec B101
    out = capsys.readouterr().out
    assert "New version available: 9.9.9" in out  # nosec B101
    assert out.endswith(EXPECTED_HELP_TEXT + "\n")  # nosec B101


def test_parse_version_tolerates_non_integer_components(
    isolated_home, capsys
):
    """@brief TST-028 (REQ-047): tolerant leading-integer version parse.

    @details UUTs: version_check._parse_version (L0),
            version_check.run_version_check (L1 composed).
            expected_output = suffix components map to their leading
            integers, and a mocked `9.9.9rc1` release prints the green
            availability note comparing against `0.0.1` with a 3600 s
            cache refresh instead of the red failure note;
            expected_exception = none.
    """
    assert version_check._parse_version("0.0.7rc1") == (0, 0, 7)  # nosec B101
    assert version_check._parse_version("v2") == (2,)  # nosec B101
    assert version_check._parse_version("v1.2.x") == (1, 2, 0)  # nosec B101
    assert version_check._parse_version("") == (0,)  # nosec B101
    with mock.patch.object(
        version_check.urllib.request,
        "urlopen",
        _mock_urlopen({"info": {"version": "9.9.9rc1"}}),
    ):
        version_check.run_version_check("0.0.1")
    out = capsys.readouterr().out
    assert "New version available: 9.9.9rc1" in out  # nosec B101
    assert "(installed version: 0.0.1)" in out  # nosec B101
    assert "\033[91m" not in out  # nosec B101
    _assert_cache_fields(isolated_home, 3600)


def _copy_project_skeleton(target):
    """@brief Copy the build-relevant project tree into a sandbox.

    @details Copies `scripts/`, `src/`, packaging metadata, lock,
             README, LICENSE, and `.gitignore` into `target`, then
             initializes a git repository and stages every copied path
             so `git ls-files`-driven checks enumerate them.
    @param target {Path} Sandbox repository root (existing directory).
    @return {None}
    """
    for directory in ("scripts", "src"):
        shutil.copytree(PROJECT_ROOT / directory, target / directory)
    for name in (
        "pyproject.toml",
        "uv.lock",
        "README.md",
        "LICENSE",
        ".gitignore",
    ):
        shutil.copyfile(PROJECT_ROOT / name, target / name)
    _sandbox_git(target, "init", "-q")
    _sandbox_git(target, "add", "-A")


def _sandbox_environment():
    """@brief Build the child environment for sandboxed tooling runs.

    @details Copies the current environment minus `VIRTUAL_ENV`, so
             sandboxed `uv run` invocations always manage their own
             sandbox virtual environment.
    @return {dict[str, str]} Environment mapping for subprocess.run.
    """
    environment = dict(os.environ)
    environment.pop("VIRTUAL_ENV", None)
    return environment


def test_build_script_double_run_is_clean_and_idempotent(tmp_path):
    """@brief TST-016 (DES-021..DES-025, DES-052): two builds, one pair.

    @details expected_output = both sandboxed `scripts/build.sh` runs
            exit 0 with the `[CLEAN]` pre-build delegation logged, the
            seeded stale distribution artifact disappears, and `dist/`
            ends holding exactly one sdist and one wheel for the
            version declared in the sandbox `pyproject.toml`
            (`project.version` parsed with `tomllib`; artifact names
            are derived, never hardcoded, so version bumps cannot
            desynchronize the expectation); expected_exception = none.
            Isolation: disposable git sandbox under tmp_path; uv
            provisions build tooling from the local uv cache.
    @param tmp_path {Path} pytest per-test temporary directory.
    """
    repo = tmp_path / "build sandbox"
    repo.mkdir()
    _copy_project_skeleton(repo)
    stale = repo / "dist" / "enalotto-0.0.0.tar.gz"
    stale.parent.mkdir()
    stale.write_text("stale bytes\n", encoding="utf-8")
    environment = _sandbox_environment()
    first = subprocess.run(  # nosec B603 B607
        ["bash", str(repo / "scripts" / "build.sh")],
        check=False,
        capture_output=True,
        text=True,
        env=environment,
    )
    assert first.returncode == 0, first.stderr  # nosec B101
    second = subprocess.run(  # nosec B603 B607
        ["bash", str(repo / "scripts" / "build.sh")],
        check=False,
        capture_output=True,
        text=True,
        env=environment,
    )
    assert second.returncode == 0, second.stderr  # nosec B101
    for run in (first, second):
        assert "==> [CLEAN] project root:" in run.stdout  # nosec B101
    assert not stale.exists()  # nosec B101
    artifacts = sorted(
        item.name for item in (repo / "dist").iterdir() if item.is_file()
    )
    declared_version = tomllib.loads(
        (repo / "pyproject.toml").read_text(encoding="utf-8")
    )["project"]["version"]
    assert artifacts == [  # nosec B101
        f"enalotto-{declared_version}-py3-none-any.whl",
        f"enalotto-{declared_version}.tar.gz",
    ]


def _copy_project_with_dummy_tests(target):
    """@brief Copy the project skeleton plus a minimal dummy test suite.

    @details Replacement `tests/` payload for pre-release-check
             sandboxes: the inner `uv run pytest` phase executes only
             the dummy module, preventing suite recursion.
    @param target {Path} Sandbox repository root (existing directory).
    @return {None}
    """
    _copy_project_skeleton(target)
    (target / "tests").mkdir()
    (target / "tests" / "test_sandbox_dummy.py").write_text(
        "def test_sandbox_dummy():\n    assert True  # nosec B101\n", encoding="utf-8"
    )
    _sandbox_git(target, "add", "-A")


def test_pre_release_check_passes_and_leaves_clean_tree(tmp_path):
    """@brief TST-017 (DES-026..DES-038): full verification run.

    @details expected_output = the sandboxed
            `scripts/pre-release-check.sh` exits 0 reporting the success
            summary, and the sandbox `git status --porcelain --ignored`
            equals the pre-execution baseline after the trap-based
            cleanup; expected_exception = none.
    @param tmp_path {Path} pytest per-test temporary directory.
    """
    repo = tmp_path / "preflight sandbox"
    repo.mkdir()
    _copy_project_with_dummy_tests(repo)
    baseline = subprocess.run(  # nosec B603 B607
        ["git", "-C", str(repo), "status", "--porcelain", "--ignored"],
        check=False,
        capture_output=True,
        text=True,
    ).stdout
    result = subprocess.run(  # nosec B603 B607
        ["bash", str(repo / "scripts" / "pre-release-check.sh")],
        check=False,
        capture_output=True,
        text=True,
        env=_sandbox_environment(),
    )
    assert result.returncode == 0, result.stderr  # nosec B101
    assert "all pre-release checks passed" in result.stdout  # nosec B101
    final = subprocess.run(  # nosec B603 B607
        ["git", "-C", str(repo), "status", "--porcelain", "--ignored"],
        check=False,
        capture_output=True,
        text=True,
    ).stdout
    assert final == baseline  # nosec B101


def test_pre_release_check_failing_tool_reports_phase_and_cleans(tmp_path):
    """@brief TST-018 (DES-027/DES-034/DES-035): failing tool aborts clean.

    @details expected_output = with a failing `uv` shim first on a
            minimal PATH (no `BASH_ENV`, so the shim cannot be shadowed
            by shell startup files), the sandboxed
            `scripts/pre-release-check.sh` exits 1, the stderr
            diagnostic names the first failed phase
            (`python-bytecode-compilation`), the failure summary
            prints, and the sandbox `git status --porcelain --ignored`
            equals the pre-execution baseline;
            expected_exception = none.
    @param tmp_path {Path} pytest per-test temporary directory.
    """
    repo = tmp_path / "failing tool sandbox"
    repo.mkdir()
    _copy_project_with_dummy_tests(repo)
    baseline = subprocess.run(  # nosec B603 B607
        ["git", "-C", str(repo), "status", "--porcelain", "--ignored"],
        check=False,
        capture_output=True,
        text=True,
    ).stdout
    shim_dir = tmp_path / "shim bin"
    shim_dir.mkdir()
    shim = shim_dir / "uv"
    shim.write_text("#!/bin/sh\nexit 1\n", encoding="utf-8")
    shim.chmod(0o755)
    environment = {
        "PATH": str(shim_dir) + os.pathsep + RESTRICTED_PATH,
        "HOME": os.environ.get("HOME", str(repo)),
    }
    result = subprocess.run(  # nosec B603 B607
        ["bash", str(repo / "scripts" / "pre-release-check.sh")],
        check=False,
        capture_output=True,
        text=True,
        env=environment,
    )
    assert result.returncode == 1  # nosec B101
    assert (  # nosec B101
        "pre-release check failed: python-bytecode-compilation"
        in result.stderr
    )
    assert "pre-release verification FAILED" in result.stderr  # nosec B101
    final = subprocess.run(  # nosec B603 B607
        ["git", "-C", str(repo), "status", "--porcelain", "--ignored"],
        check=False,
        capture_output=True,
        text=True,
    ).stdout
    assert final == baseline  # nosec B101


@pytest.mark.skipif(
    shutil.which("git", path=RESTRICTED_PATH) is None,
    reason="git unavailable on the restricted PATH",
)
@pytest.mark.skipif(
    shutil.which("uv", path=RESTRICTED_PATH) is not None,
    reason="uv reachable on the restricted PATH",
)
def test_launcher_missing_uv_exits_nonzero(sandbox_repo):
    """@brief TST-029 (CTN-012): launcher validates uv before delegation.

    @details expected_output = executing the sandboxed launcher on a
            PATH without `uv` exits 1 with the stderr diagnostic
            `ERROR: Required tool not found: uv` and delegates to no
            runtime; expected_exception = none.
    """
    launcher = sandbox_repo / "scripts" / "enalotto.sh"
    shutil.copyfile(LAUNCHER_SCRIPT_PATH, launcher)
    launcher.chmod(0o755)
    result = subprocess.run(  # nosec B603
        [str(launcher), "--help"],
        check=False,
        capture_output=True,
        text=True,
        env={"PATH": RESTRICTED_PATH, "HOME": str(sandbox_repo)},
    )
    assert result.returncode == 1  # nosec B101
    assert "ERROR: Required tool not found: uv" in result.stderr  # nosec B101


def test_launcher_static_contract_uses_frozen_delegation():
    """@brief TST-029 (CTN-013, DES-076): frozen delegation to the long name.

    @details expected_output = the launcher guards the delegation with
            `command -v uv` and delegates through
            `uv run --frozen --project` so the tracked `uv.lock` is
            never rewritten, binding the `enalotto`
            long-name CLI module; expected_exception = none.
    """
    text = LAUNCHER_SCRIPT_PATH.read_text(encoding="utf-8")
    assert "command -v uv" in text  # nosec B101
    assert "run --frozen --project" in text  # nosec B101
    assert "python -m enalotto" in text  # nosec B101


## @brief Hand-computed ranking fixture (TST-040): number -> (current
#         delay, historical maximum delay).
RANKING_DELAYS = {1: (10, 20), 2: (20, 30), 3: (0, 40), 4: (5, 25)}

## @brief Hand-computed ranking fixture (TST-040): number -> (total
#         frequency, recent frequency).
RANKING_FREQUENCIES = {1: (100, 10), 2: (50, 5), 3: (80, 20), 4: (60, 0)}

## @brief Expected `(delay index, recent-frequency index, delay-gap index,
#         frequency-gap index, rank)` per number of the hand-computed
#         fixture, derived from REQ-067, REQ-068, REQ-069, and REQ-070
#         with integer floor
#         division.
EXPECTED_RANKS = {
    1: (500, 500, 500, 1000, 625),
    2: (1000, 250, 0, 166, 479),
    3: (0, 1000, 1000, 0, 250),
    4: (250, 0, 750, 666, 666),
}


def _synthetic_statistics_rows(kind):
    """@brief Build the deterministic ninety-number statistics fixture.

    @details Delay rows carry `(current delay, historical maximum)`;
             frequency rows carry `(total frequency, recent frequency)`;
             every value derives from the number through fixed modular
             arithmetic so the fixture is reproducible (TST-041).
    @param kind {str} `delay` or `frequency`.
    @return {list[tuple[int, int, int]]} `(number, first, second)` rows.
    """
    rows = []
    for number in range(1, 91):
        if kind == "delay":
            rows.append((number, (number * 7) % 50, 50 + (number * 3) % 40))
        else:
            rows.append(
                (number, 200 + (number * 11) % 100, (number * 5) % 20)
            )
    return rows


def _statistics_html(rows, percentages=False):
    """@brief Render one synthetic statistics page.

    @details Data rows use `<td>` cells; header and footer text carry
             non-numeric cells that the parser must ignore; value cells
             optionally embed `&nbsp;` and parenthesized percentages like
             the frequency page (REQ-062).
    @param rows {list[tuple[int, int, int]]} `(number, first, second)`.
    @param percentages {bool} True decorates value cells with percentages.
    @return {str} HTML document text.
    """
    cells = []
    for number, first, second in rows:
        if percentages:
            first = f"{first}&nbsp;({first / 10:.2f}&nbsp;%)"
            second = f"{second}&nbsp;({second / 10:.2f}&nbsp;%)"
        cells.append(
            f'<tr><td class="numero">{number}</td>'
            f'<td class="ritardo">{first}</td>'
            f'<td class="ritardo">{second}</td></tr>'
        )
    header = (
        '<tr><td class="testa">NUMERO</td><td class="testa">VALORE</td>'
        '<td class="testa">VALORE 100</td></tr>'
    )
    return (
        '<html><head><meta charset="utf-8"></head><body>'
        "<h1>Statistiche SuperEnalotto</h1>"
        f'<table class="stats">{header}{"".join(cells)}</table>'
        "<p>Aggiornato 12 34 56</p></body></html>"
    )


def _mock_urlopen_body_by_url(bodies):
    """@brief Build a patched `urlopen` serving raw bodies by request URL.

    @param bodies {dict[str, bytes]} Mapping request URL -> response body;
           the Pushover entry maps to its JSON acceptance body.
    @return {mock.MagicMock} urlopen stand-in recording every call.
    @throws {KeyError} On a request URL absent from `bodies` (unexpected
            endpoint).
    """

    def _respond(request, timeout):
        response = mock.MagicMock()
        response.__enter__.return_value.read.return_value = bodies[
            request.get_full_url()
        ]
        return response

    urlopen = mock.MagicMock()
    urlopen.side_effect = _respond
    return urlopen


def _pushover_accepted_body():
    """@brief Build the Pushover JSON acceptance body (`status` 1).

    @return {bytes} Encoded JSON response.
    """
    return b'{"status":1,"request":"00000000-0000-0000-0000-000000000000"}'


def _execute_bodies(delay_rows=None, frequency_rows=None):
    """@brief Build the three-endpoint body map of a successful execute run.

    @details Delay and frequency pages derive from the synthetic fixture
             unless overridden (TST-042, TST-043).
    @param delay_rows {list[tuple[int, int, int]] | None} Delay rows.
    @param frequency_rows {list[tuple[int, int, int]] | None} Frequency rows.
    @return {dict[str, bytes]} Request URL -> response body.
    """
    return {
        EXPECTED_DELAY_ENDPOINT: _statistics_html(
            delay_rows
            if delay_rows is not None
            else _synthetic_statistics_rows("delay")
        ).encode("utf-8"),
        EXPECTED_FREQUENCY_ENDPOINT: _statistics_html(
            frequency_rows
            if frequency_rows is not None
            else _synthetic_statistics_rows("frequency"),
            percentages=True,
        ).encode("utf-8"),
        EXPECTED_PUSHOVER_ENDPOINT: _pushover_accepted_body(),
    }


def _configured_pushover_home(home, priority="1"):
    """@brief Seed the global configuration with synthetic Pushover settings.

    @param home {Path} Isolated home directory.
    @param priority {str} Priority token to persist.
    @return {Path} Configuration file path.
    """
    return _write_config(
        home,
        json.dumps(
            {
                "pushover": {
                    "token": SYNTHETIC_TOKEN,
                    "user": SYNTHETIC_USER,
                    "priority": priority,
                }
            }
        )
        + "\n",
    )


def _pushover_requests(urlopen_mock):
    """@brief Extract the requests aimed at the Pushover endpoint.

    @param urlopen_mock {mock.MagicMock} Recorded urlopen stand-in.
    @return {list[urllib.request.Request]} Pushover requests in call order.
    """
    return [
        call.args[0]
        for call in urlopen_mock.call_args_list
        if call.args[0].get_full_url() == EXPECTED_PUSHOVER_ENDPOINT
    ]


def test_normalize_min_max_scale_boundaries_and_constant_series():
    """@brief TST-040 (REQ-067): per-mille normalization with floor division.

    @details UUT: ranking.normalize (L0). expected_output = endpoints map
            to 0 and 1000, intermediate values floor-divide, a constant
            series maps every number to 0, and an empty series stays
            empty; expected_exception = none.
    """
    assert ranking.normalize({1: 1, 2: 2, 3: 4}) == {  # nosec B101
        1: 0,
        2: 333,
        3: 1000,
    }
    assert ranking.normalize({1: 7, 2: 7}) == {1: 0, 2: 0}  # nosec B101
    assert ranking.normalize({}) == {}  # nosec B101


def test_compute_ranks_matches_hand_computed_indexes():
    """@brief TST-040 (REQ-067, REQ-068, REQ-069, REQ-070): exact ranks.

    @details UUT: ranking.compute_ranks (L0). expected_output = every
            number carries the hand-computed delay, recent-frequency,
            delay-gap, and frequency-gap indexes and the rank derived
            from the mandated floor-divided mean; keys sorted ascending;
            expected_exception = none.
    """
    ranks = ranking.compute_ranks(RANKING_DELAYS, RANKING_FREQUENCIES)
    assert list(ranks) == [1, 2, 3, 4]  # nosec B101
    for number, expected in EXPECTED_RANKS.items():
        rank = ranks[number]
        assert (  # nosec B101
            rank.delay_index,
            rank.recent_frequency_index,
            rank.delay_gap_index,
            rank.frequency_gap_index,
            rank.value,
        ) == expected, number


def test_compute_ranks_constant_inputs_rank_every_number_equally():
    """@brief TST-040 boundary (REQ-067): constant inputs never divide by zero.

    @details UUT: ranking.compute_ranks (L0). expected_output = every
            index 0 and every rank `1000 // 4` for constant series;
            expected_exception = none.
    """
    ranks = ranking.compute_ranks({1: (7, 9), 2: (7, 9)}, {1: (3, 3), 2: (3, 3)})
    assert [rank.value for rank in ranks.values()] == [250, 250]  # nosec B101


def test_compute_ranks_rejects_mismatched_number_sets():
    """@brief TST-040 error path: mismatched statistics raise ValueError.

    @details UUT: ranking.compute_ranks (L0). expected_output = none;
            expected_exception = ValueError when the delay and frequency
            series cover different numbers.
    """
    with pytest.raises(ValueError):  # nosec B101
        ranking.compute_ranks({1: (1, 2)}, {2: (1, 2)})


def test_select_keeps_highest_ranks_and_breaks_ties_by_smaller_number():
    """@brief TST-040 (REQ-071): selection order, size, and tie-break.

    @details UUT: ranking.select (L0). expected_output = the hand-computed
            fixture yields `[4, 1]` for size 2 and `[4, 1, 2, 3]` for the
            default size (descending rank order, REQ-071), and two numbers
            sharing the top rank resolve to the smaller one first for
            size 1 and size 2; expected_exception = none.
    """
    ranks = ranking.compute_ranks(RANKING_DELAYS, RANKING_FREQUENCIES)
    assert ranking.select(ranks, 2) == [4, 1]  # nosec B101
    assert ranking.select(ranks) == [4, 1, 2, 3]  # nosec B101
    tied = ranking.compute_ranks(
        {1: (9, 20), 2: (9, 20), 3: (5, 10)},
        {1: (20, 1), 2: (20, 1), 3: (10, 5)},
    )
    assert tied[1].value == tied[2].value  # nosec B101
    assert ranking.select(tied, 1) == [1]  # nosec B101
    assert ranking.select(tied, 2) == [1, 2]  # nosec B101


def test_parse_statistics_table_extracts_leading_integers_from_all_rows():
    """@brief TST-041 (REQ-062): structural parse ignores headers and text.

    @details UUT: datasets.parse_statistics_table (L0). expected_output =
            the mapping holds ninety numbers keyed ascending with the
            leading integers of both value cells, ignoring the header
            row, the footer text, and the parenthesized percentages;
            expected_exception = none.
    """
    rows = _synthetic_statistics_rows("frequency")
    table = datasets.parse_statistics_table(
        _statistics_html(rows, percentages=True)
    )
    assert list(table) == list(range(1, 91))  # nosec B101
    assert table == {  # nosec B101
        number: (first, second) for number, first, second in rows
    }


@pytest.mark.parametrize(
    "rows, message",
    [
        (_synthetic_statistics_rows("delay")[:-1], "lacks numbers [90]"),
        ([], "lacks numbers"),
    ],
    ids=["missing-number", "empty-table"],
)
def test_parse_statistics_table_rejects_missing_numbers(rows, message):
    """@brief TST-043 (REQ-063): incomplete tables raise DatasetError.

    @details UUT: datasets.parse_statistics_table (L0). expected_output =
            none; expected_exception = DatasetError naming the missing
            numbers.
    @param rows {list[tuple[int, int, int]]} Incomplete fixture rows.
    @param message {str} Expected diagnostic fragment.
    """
    with pytest.raises(  # nosec B101
        datasets.DatasetError, match=re.escape(message)
    ):
        datasets.parse_statistics_table(_statistics_html(rows))


def test_parse_statistics_table_rejects_non_numeric_value_cell():
    """@brief TST-043 (REQ-063): a non-numeric value cell raises.

    @details UUT: datasets.parse_statistics_table (L0). expected_output =
            none; expected_exception = DatasetError naming the number
            holding the non-numeric cell.
    """
    html = _statistics_html(_synthetic_statistics_rows("delay")).replace(
        "<td class=\"ritardo\">7</td><td class=\"ritardo\">53</td>",
        "<td class=\"ritardo\">n.d.</td><td class=\"ritardo\">53</td>",
    )
    with pytest.raises(  # nosec B101
        datasets.DatasetError, match=r"non-numeric value cell for number 1"
    ):
        datasets.parse_statistics_table(html)


def test_fetch_statistics_downloads_parses_and_persists_copies(
    isolated_home,
):
    """@brief TST-041 (REQ-060, REQ-061, REQ-064, REQ-065, REQ-066): acquisition.

    @details UUTs: datasets.fetch_delay_statistics,
            datasets.fetch_frequency_statistics (L1). expected_output =
            each hardcoded endpoint is requested once with the 10-second
            timeout and the `enalotto` user agent, the parsed mapping
            holds ninety numbers, and both persisted copies under
            `$HOME/.cache/enalotto/` replace the stale content with one
            `number;value;value` line per number in ascending order;
            expected_exception = none.
    """
    cache_dir = isolated_home / ".cache" / "enalotto"
    cache_dir.mkdir(parents=True)
    for name in (
        datasets.DELAY_DATASET_FILE_NAME,
        datasets.FREQUENCY_DATASET_FILE_NAME,
    ):
        (cache_dir / name).write_text("stale\n", encoding="utf-8")
    bodies = {
        EXPECTED_DELAY_ENDPOINT: _statistics_html(
            _synthetic_statistics_rows("delay")
        ).encode("utf-8"),
        EXPECTED_FREQUENCY_ENDPOINT: _statistics_html(
            _synthetic_statistics_rows("frequency"), percentages=True
        ).encode("utf-8"),
    }
    urlopen_mock = _mock_urlopen_body_by_url(bodies)
    with mock.patch.object(
        datasets.urllib.request, "urlopen", urlopen_mock
    ):
        delays = datasets.fetch_delay_statistics()
        frequencies = datasets.fetch_frequency_statistics()
    assert datasets.HTTP_TIMEOUT_SECONDS == EXPECTED_EXECUTE_TIMEOUT  # nosec B101
    requested = [call.args[0] for call in urlopen_mock.call_args_list]
    assert [request.get_full_url() for request in requested] == [  # nosec B101
        EXPECTED_DELAY_ENDPOINT,
        EXPECTED_FREQUENCY_ENDPOINT,
    ]
    for call in urlopen_mock.call_args_list:
        assert call.kwargs["timeout"] == EXPECTED_EXECUTE_TIMEOUT  # nosec B101
        assert (  # nosec B101
            call.args[0].get_header("User-agent") == "enalotto"
        )
    assert delays == {  # nosec B101
        number: (first, second)
        for number, first, second in _synthetic_statistics_rows("delay")
    }
    assert frequencies == {  # nosec B101
        number: (first, second)
        for number, first, second in _synthetic_statistics_rows("frequency")
    }
    for name, kind in (
        (datasets.DELAY_DATASET_FILE_NAME, "delay"),
        (datasets.FREQUENCY_DATASET_FILE_NAME, "frequency"),
    ):
        expected_lines = [
            f"{number};{first};{second}"
            for number, first, second in _synthetic_statistics_rows(kind)
        ]
        assert (  # nosec B101
            (cache_dir / name).read_text(encoding="utf-8").splitlines()
            == expected_lines
        ), name


def test_fetch_statistics_failure_keeps_previous_copy_untouched(isolated_home):
    """@brief TST-043 (REQ-063, REQ-066): failed download preserves the copy.

    @details UUT: datasets.fetch_delay_statistics (L1). expected_output =
            none; expected_exception = DatasetError naming the endpoint,
            raised from a mocked URLError, while the previously persisted
            copy stays byte-identical and no temporary file remains.
    """
    cache_dir = isolated_home / ".cache" / "enalotto"
    cache_dir.mkdir(parents=True)
    previous = cache_dir / datasets.DELAY_DATASET_FILE_NAME
    previous.write_text("1;2;3\n", encoding="utf-8")
    with (
        mock.patch.object(
            datasets.urllib.request,
            "urlopen",
            mock.Mock(side_effect=urllib.error.URLError("connection refused")),
        ),
        pytest.raises(datasets.DatasetError, match=r"cannot download"),  # nosec B101
    ):
        datasets.fetch_delay_statistics()
    assert previous.read_text(encoding="utf-8") == "1;2;3\n"  # nosec B101
    assert [item.name for item in cache_dir.iterdir()] == [  # nosec B101
        datasets.DELAY_DATASET_FILE_NAME
    ]


def test_build_form_encodes_the_mandated_fields_in_order():
    """@brief TST-042 (REQ-072): form body carries the five fields verbatim.

    @details UUT: pushover.build_form (L0). expected_output = the decoded
            `application/x-www-form-urlencoded` body equals the ordered
            field list `token`, `user`, `title`, `message`, `priority`
            with text characters transmitted verbatim;
            expected_exception = none.
    """
    body = pushover.build_form(
        SYNTHETIC_CREDENTIALS_WITH_PRIORITY_MINUS_TWO,
        "Estrazione del 2026-12-15",
        "1 2 3",
    )
    assert body == (  # nosec B101
        f"token={SYNTHETIC_TOKEN}&user={SYNTHETIC_USER}"
        "&title=Estrazione+del+2026-12-15&message=1+2+3&priority=-2"
    ).encode("ascii")
    assert urllib.parse.parse_qs(body.decode("ascii")) == {  # nosec B101
        "token": [SYNTHETIC_TOKEN],
        "user": [SYNTHETIC_USER],
        "title": ["Estrazione del 2026-12-15"],
        "message": ["1 2 3"],
        "priority": ["-2"],
    }


def test_send_notification_posts_form_and_accepts_status_one():
    """@brief TST-042 (REQ-072, REQ-074): accepted delivery posts once.

    @details UUT: pushover.send_notification (L1). expected_output = one
            POST to the Pushover endpoint with the mandated timeout and
            form body, no exception for `status` 1; expected_exception =
            none.
    """
    urlopen_mock = _mock_urlopen_body_by_url(
        {EXPECTED_PUSHOVER_ENDPOINT: _pushover_accepted_body()}
    )
    with mock.patch.object(pushover.urllib.request, "urlopen", urlopen_mock):
        pushover.send_notification(
            SYNTHETIC_CREDENTIALS, "Title", "Message"
        )
    urlopen_mock.assert_called_once()
    request = urlopen_mock.call_args.args[0]
    assert request.get_full_url() == EXPECTED_PUSHOVER_ENDPOINT  # nosec B101
    assert request.get_method() == "POST"  # nosec B101
    assert request.data == pushover.build_form(  # nosec B101
        SYNTHETIC_CREDENTIALS, "Title", "Message"
    )
    assert urlopen_mock.call_args.kwargs["timeout"] == EXPECTED_EXECUTE_TIMEOUT  # nosec B101
    assert pushover.HTTP_TIMEOUT_SECONDS == EXPECTED_EXECUTE_TIMEOUT  # nosec B101


@pytest.mark.parametrize(
    "body, message",
    [
        (
            (
                b'{"status":0,"errors":["user identifier is not a valid user"],'
                b'"request":"x"}'
            ),
            "rejected the notification: user identifier is not a valid user",
        ),
        (b"not json", "Pushover request failed"),
        (b'{"errors":[]}', "rejected the notification: unknown reason"),
    ],
    ids=["status-zero", "invalid-json", "missing-status"],
)
def test_send_notification_rejects_unaccepted_responses(body, message):
    """@brief TST-043 (REQ-074): non-accepted responses raise PushoverError.

    @details UUT: pushover.send_notification (L1). expected_output =
            none; expected_exception = PushoverError carrying the reason.
    @param body {bytes} Mocked Pushover response body.
    @param message {str} Expected diagnostic fragment.
    """
    urlopen_mock = _mock_urlopen_body_by_url(
        {EXPECTED_PUSHOVER_ENDPOINT: body}
    )
    with (
        mock.patch.object(pushover.urllib.request, "urlopen", urlopen_mock),
        pytest.raises(pushover.PushoverError, match=message),  # nosec B101
    ):
        pushover.send_notification(
            SYNTHETIC_CREDENTIALS, "Title", "Message"
        )


def test_send_notification_reports_http_error_status_and_errors():
    """@brief TST-043 (REQ-074): HTTP 400 renders the status and errors.

    @details UUT: pushover.send_notification (L1). expected_output =
            none; expected_exception = PushoverError naming `HTTP 400`
            and the JSON `errors` entries of the error body.
    """
    error = urllib.error.HTTPError(
        EXPECTED_PUSHOVER_ENDPOINT,
        400,
        "Bad Request",
        email.message.Message(),
        io.BytesIO(
            b'{"status":0,"errors":["application token is invalid"],'
            b'"request":"x"}'
        ),
    )
    with (
        mock.patch.object(
            pushover.urllib.request, "urlopen", mock.Mock(side_effect=error)
        ),
        pytest.raises(  # nosec B101
            pushover.PushoverError,
            match=r"HTTP 400 application token is invalid",
        ),
    ):
        pushover.send_notification(
            SYNTHETIC_CREDENTIALS, "Title", "Message"
        )


def test_pushover_parameters_round_trip_and_validate(isolated_home, capsys):
    """@brief TST-038 (REQ-053..REQ-055, REQ-058): pushover schema contract.

    @details UUTs: config.validate_config, config.handle_set,
            config.handle_get, config.handle_unset,
            execute.load_credentials (L1 composed).
            expected_output = absent entries resolve to the schema
            defaults, the three parameters round-trip through `--set`,
            `--get`, and `--unset`, only the non-default delta persists,
            and malformed credentials exit 1 with an `Error:` stderr
            diagnostic naming the constraint; expected_exception = none.
    """
    credentials = execute.load_credentials()
    assert credentials == pushover.Credentials("", "", "0")  # nosec B101
    config.validate_config(
        {"pushover": {"token": SYNTHETIC_TOKEN, "user": "", "priority": "1"}}
    )
    for bad in ("short", "a" * 31, "a" * 29 + "-", " " + "a" * 29):
        with pytest.raises(config.ConfigError, match="pushover:token"):  # nosec B101
            config.validate_config({"pushover": {"token": bad}})
    with pytest.raises(config.ConfigError, match="allowed values"):  # nosec B101
        config.validate_config({"pushover": {"priority": "2"}})

    assert config.handle_set(  # nosec B101
        ["--set", "pushover:token", SYNTHETIC_TOKEN]
    ) == 0
    assert config.handle_set(  # nosec B101
        ["--set", "pushover:user", SYNTHETIC_USER]
    ) == 0
    assert config.handle_set(["--set", "pushover:priority", "-2"]) == 0  # nosec B101
    assert capsys.readouterr().out == ""  # nosec B101
    assert execute.load_credentials() == pushover.Credentials(  # nosec B101
        SYNTHETIC_TOKEN, SYNTHETIC_USER, "-2"
    )
    assert config.handle_get(["--get", "pushover:priority"]) == 0  # nosec B101
    assert capsys.readouterr().out == '"-2"\n'  # nosec B101
    assert config.handle_get(["--get", "pushover:token"]) == 0  # nosec B101
    assert capsys.readouterr().out == json.dumps(SYNTHETIC_TOKEN) + "\n"  # nosec B101

    assert config.handle_set(["--set", "pushover:token", "abc"]) == 1  # nosec B101
    captured = capsys.readouterr()
    assert captured.out == ""  # nosec B101
    assert captured.err.startswith("Error: ")  # nosec B101
    assert "expected: empty or 30 ASCII alphanumeric characters" in captured.err  # nosec B101

    assert config.handle_set(["--set", "pushover:priority", "0"]) == 0  # nosec B101
    assert config.handle_unset(["--unset", "pushover"]) == 0  # nosec B101
    configuration_file = isolated_home / ".config" / "enalotto" / "config.json"
    assert json.loads(configuration_file.read_text(encoding="utf-8")) == {}  # nosec B101
    assert execute.load_credentials() == pushover.Credentials(  # nosec B101
        "", "", "0"
    )


def test_print_and_info_render_pushover_section_through_shared_renderer(
    isolated_home, capsys,
):
    """@brief TST-039 (DES-089, REQ-053): pushover section renders generically.

    @details UUTs: config_render.handle_print, config_render.handle_info
            (L1 composed). expected_output = both renderings carry the
            `pushover` section heading with its `[Path: pushover]` tag,
            the three parameter nodes with edge markers, String parameters
            documented through `Type | Constraint` tables, and only the
            mandated glyphs; expected_exception = none.
    """
    _configured_pushover_home(isolated_home)
    assert config_render.handle_print(["--print"]) == 0  # nosec B101
    assert config_render.handle_info(["--info"]) == 0  # nosec B101
    out = capsys.readouterr().out
    assert "pushover - [Path: pushover]" in out  # nosec B101
    assert 'token = ' + json.dumps(SYNTHETIC_TOKEN) in out  # nosec B101
    assert 'user = ' + json.dumps(SYNTHETIC_USER) in out  # nosec B101
    assert 'priority = "1" (custom | default: "0")' in out  # nosec B101
    assert "token - [String: empty or 30 ASCII alphanumeric characters]" in out  # nosec B101
    assert "Set cmd : --set pushover:token xxxxxxxxxxxxxxxxxxxxxxxxxxxxxx" in out  # nosec B101
    assert "│ String │ empty or 30 ASCII alphanumeric characters │" in out  # nosec B101
    assert "│ Type   │ Value" in out  # nosec B101
    for line in out.split("\n"):
        glyphs = {character for character in line if ord(character) > 127}
        assert glyphs <= set("─│╭╮╰╯├┤┬┴┼═╞╪╡└")  # nosec B101


def test_execute_dispatches_after_flags_and_help_wins(
    isolated_home, capsys
):
    """@brief TST-044 (REQ-056, REQ-057): dispatch and help precedence.

    @details UUT: core.main (L2). expected_output = `execute --help`
            prints the exact help screen listing `execute` first under
            Management Commands without touching the network, while a
            bare `execute` reaches the command handler with unset
            credentials (exit 1, no HTTPS request); expected_exception =
            none.
    """
    with (
        mock.patch.object(version_check, "run_version_check"),
        mock.patch.object(execute, "cmd_execute", return_value=0) as cmd_mock,
        mock.patch.object(
            datasets.urllib.request, "urlopen"
        ) as urlopen_mock,
    ):
        exit_code = core.main(["execute", "--help"])
        assert exit_code == 0  # nosec B101
        assert capsys.readouterr().out == EXPECTED_HELP_TEXT + "\n"  # nosec B101
        cmd_mock.assert_not_called()
        assert core.main(["execute"]) == 0  # nosec B101
    cmd_mock.assert_called_once_with()
    urlopen_mock.assert_not_called()


def test_execute_sends_selection_and_reports_on_stdout(
    isolated_home, capsys
):
    """@brief TST-042 (REQ-072, REQ-073, REQ-075): successful run.

    @details UUT: core.main (L2 composed). expected_output = exit 0, both
            statistics endpoints and then the Pushover endpoint requested
            once each with the 10-second timeout, the POST body carrying
            the configured credentials and priority, the title
            `Estrazione del 2026-12-15` and the golden selection message,
            the persisted copies written, and stdout equal to the
            selection line plus the confirmation line;
            expected_exception = none.
    """
    _configured_pushover_home(isolated_home, priority="1")
    urlopen_mock = _mock_urlopen_body_by_url(_execute_bodies())
    with (
        mock.patch.object(version_check, "run_version_check"),
        mock.patch.object(
            datasets.urllib.request, "urlopen", urlopen_mock
        ),
        mock.patch.object(pushover.urllib.request, "urlopen", urlopen_mock),
        mock.patch.object(execute, "_local_date", return_value="2026-12-15"),
    ):
        exit_code = core.main(["execute"])
    assert exit_code == 0  # nosec B101
    captured = capsys.readouterr()
    assert captured.err == ""  # nosec B101
    assert captured.out == (  # nosec B101
        "Selected numbers: 36 72 8 44 80 16 52\n"
        "Pushover notification sent.\n"
    )
    requested = [call.args[0] for call in urlopen_mock.call_args_list]
    assert [request.get_full_url() for request in requested] == [  # nosec B101
        EXPECTED_DELAY_ENDPOINT,
        EXPECTED_FREQUENCY_ENDPOINT,
        EXPECTED_PUSHOVER_ENDPOINT,
    ]
    for call in urlopen_mock.call_args_list:
        assert call.kwargs["timeout"] == EXPECTED_EXECUTE_TIMEOUT  # nosec B101
    notification = requested[2]
    assert notification.get_method() == "POST"  # nosec B101
    assert urllib.parse.parse_qs(notification.data.decode("ascii")) == {  # nosec B101
        "token": [SYNTHETIC_TOKEN],
        "user": [SYNTHETIC_USER],
        "title": ["Estrazione del 2026-12-15"],
        "message": ["36 72 8 44 80 16 52"],
        "priority": ["1"],
    }
    cache_dir = isolated_home / ".cache" / "enalotto"
    assert (cache_dir / datasets.DELAY_DATASET_FILE_NAME).is_file()  # nosec B101
    assert (cache_dir / datasets.FREQUENCY_DATASET_FILE_NAME).is_file()  # nosec B101


def test_execute_with_unset_credentials_fails_before_any_request(
    isolated_home, capsys
):
    """@brief TST-043 (REQ-059, REQ-076): unset credentials refuse the run.

    @details UUT: core.main (L2 composed). expected_output = with only the
            token configured, exit 1, one `Error:` stderr diagnostic
            naming `pushover:user` and its `--set` command but not
            `pushover:token`, empty stdout, and zero HTTPS requests;
            expected_exception = none.
    """
    _write_config(
        isolated_home,
        json.dumps({"pushover": {"token": SYNTHETIC_TOKEN}}) + "\n",
    )
    with (
        mock.patch.object(version_check, "run_version_check"),
        mock.patch.object(
            datasets.urllib.request, "urlopen"
        ) as datasets_urlopen,
        mock.patch.object(pushover.urllib.request, "urlopen") as pushover_urlopen,
    ):
        exit_code = core.main(["execute"])
    captured = capsys.readouterr()
    assert exit_code == 1  # nosec B101
    assert captured.out == ""  # nosec B101
    assert captured.err.startswith("Error: unset Pushover credentials: pushover:user")  # nosec B101
    assert "--set pushover:user <USER>" in captured.err  # nosec B101
    assert "pushover:token" not in captured.err  # nosec B101
    datasets_urlopen.assert_not_called()
    pushover_urlopen.assert_not_called()


@pytest.mark.parametrize(
    "scenario, diagnostic",
    [
        ("download-failure", "cannot download"),
        ("incomplete-table", "lacks numbers [90]"),
    ],
    ids=["download-failure", "incomplete-table"],
)
def test_execute_acquisition_failure_sends_nothing(
    isolated_home, capsys, scenario, diagnostic
):
    """@brief TST-043 (REQ-063, REQ-076): acquisition failures abort early.

    @details UUT: core.main (L2 composed). expected_output = exit 1, one
            `Error:` stderr diagnostic carrying the scenario fragment,
            empty stdout, and no Pushover request; expected_exception =
            none.
    @param scenario {str} `download-failure` or `incomplete-table`.
    @param diagnostic {str} Expected stderr fragment.
    """
    _configured_pushover_home(isolated_home)
    bodies = _execute_bodies(
        delay_rows=_synthetic_statistics_rows("delay")[:-1]
    )
    urlopen_mock = _mock_urlopen_body_by_url(bodies)
    if scenario == "download-failure":
        urlopen_mock.side_effect = urllib.error.URLError("connection refused")
    with (
        mock.patch.object(version_check, "run_version_check"),
        mock.patch.object(
            datasets.urllib.request, "urlopen", urlopen_mock
        ),
        mock.patch.object(pushover.urllib.request, "urlopen", urlopen_mock),
    ):
        exit_code = core.main(["execute"])
    captured = capsys.readouterr()
    assert exit_code == 1  # nosec B101
    assert captured.out == ""  # nosec B101
    assert captured.err.startswith("Error: ") and diagnostic in captured.err  # nosec B101
    assert _pushover_requests(urlopen_mock) == []  # nosec B101


def test_execute_rejected_notification_prints_no_selection(isolated_home, capsys):
    """@brief TST-043 (REQ-074, REQ-076): rejected delivery exits 1 silently.

    @details UUT: core.main (L2 composed). expected_output = with Pushover
            answering `status` 0, exit 1, one `Error:` stderr diagnostic
            carrying the rejection reason, empty stdout, and no persisted
            notification confirmation; expected_exception = none.
    """
    _configured_pushover_home(isolated_home)
    bodies = _execute_bodies()
    bodies[EXPECTED_PUSHOVER_ENDPOINT] = (
        b'{"status":0,"errors":["user identifier is not a valid user"],'
        b'"request":"x"}'
    )
    urlopen_mock = _mock_urlopen_body_by_url(bodies)
    with (
        mock.patch.object(version_check, "run_version_check"),
        mock.patch.object(
            datasets.urllib.request, "urlopen", urlopen_mock
        ),
        mock.patch.object(pushover.urllib.request, "urlopen", urlopen_mock),
        mock.patch.object(execute, "_local_date", return_value="2026-12-15"),
    ):
        exit_code = core.main(["execute"])
    captured = capsys.readouterr()
    assert exit_code == 1  # nosec B101
    assert captured.out == ""  # nosec B101
    assert captured.err == (  # nosec B101
        "Error: Pushover rejected the notification: "
        "user identifier is not a valid user\n"
    )
    assert len(_pushover_requests(urlopen_mock)) == 1  # nosec B101
