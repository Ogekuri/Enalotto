> [!CAUTION]
> ### 🚨 STRICTLY EXPERIMENTAL — PROOF OF CONCEPT (PRE-ALPHA)
> 
> ![Status: Proof of Concept](https://img.shields.io/badge/Status-Proof_of_Concept-red?style=flat-square) ![Stage: Pre-Alpha](https://img.shields.io/badge/Stage-Pre--Alpha-critical?style=flat-square) ![Maintenance: Personal Use Only](https://img.shields.io/badge/Scope-Personal_Use_Only-important?style=flat-square) ![Issues: Closed](https://img.shields.io/badge/Issues_%26_PRs-Not_Accepted-inactive?style=flat-square)
>
> **PLEASE READ CAREFULLY BEFORE USING THIS SOFTWARE:**
> 
> * **Very Early Stage:** This project is currently a raw **Proof of Concept (PoC)** in a **pre-alpha** state. It is nowhere near production-ready and may contain severe bugs, breaking changes, or incomplete logic.
> * **Personal Use Only:** This repository is developed, maintained, and shared strictly for **personal use**. 
> * **No Support or Feature Requests:** Please **do not** open issues, bug reports, or feature requests. They will not be addressed or accepted at this stage of development.
> * **No Warranty:** This software is provided **"AS IS"**, without warranty of any kind, express or implied. You may use it strictly for **testing and evaluation purposes** at your own sole risk.

# enalotto / lotto (0.2.0)

TODO: Update and complete this README.md following the TODO instructions.

TODO: Update the badges and descriptions in this section to reflect the final application's purpose and functionality, without changing the formatting or structure. Keep the menu sections as they are.

<p align="center">
  <img src="https://img.shields.io/badge/python-3.11%2B-3776AB?style=flat-square&logo=python&logoColor=white" alt="Python 3.11+">
  <img src="https://img.shields.io/badge/license-GPL--3.0-491?style=flat-square" alt="License: GPL-3.0">
  <img src="https://img.shields.io/badge/platform-Linux-6A7EC2?style=flat-square&logo=terminal&logoColor=white" alt="Platforms">
  <img src="https://img.shields.io/badge/docs-live-b31b1b" alt="Docs">
  <img src="https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/astral-sh/uv/main/assets/badge/v0.json" alt="uv">
</p>
<p align="center">
<strong>Dummy Enalotto Applications published on PyPI.</strong><br> A Python CLI application shipped as an Astral uv/uvx-installable tool with PyPI OIDC Trusted Publishing release automation. It provides management commands for upgrade, uninstall, and version reporting; an automatic new-version check throttled by an idle-time cache; self-upgrade from PyPI, with forced full reinstallation via <code>--force</code> or from the GitHub <code>develop</code> branch head via <code>--develop</code>; a dual-source version report (installed / PyPI / GitHub); the application command <code>execute</code>, which downloads the SuperEnalotto draw statistics, ranks the ninety numbers, and delivers the seven-number selection as a Pushover notification; and a JSON configuration CLI (<code>version_check:disable-version-check</code>, <code>pushover:token</code>, <code>pushover:user</code>, <code>pushover:priority</code>) with schema validation and atomic persistence.
</p>

<p align="center">
  <a href="#feature-highlights">Feature Highlights</a> | <a href="#quick-start">Quick Start</a> | <a href="#requirements">Requirements</a> | <a href="#users-guide">User's Guide</a> | <a href="#acknowledgments">Acknowledgments</a>
</p>

<p align="center">
🚧 <strong>STAGE:</strong> PRE-ALPHA 📝 - Proof-of-Concept 🏗️ 🚧<br> ⚠️ <strong>IMPORTANT NOTICE</strong>: Created with <a href="https://github.com/Ogekuri/PI-useReq"><strong>PI-useReq/pi-usereq</strong></a> 🤖✨ ⚠️
</p>

# Feature Highlights

TODO: Complete this section with a brief, easy-to-read paragraph. It must contain a bulleted list summarizing the main features of the application that provide the greatest value to the user.

- **Published on PyPI**: install with `uv tool install enalotto`, or run on-the-fly with `uvx enalotto`.
- **Draw selection with Pushover notification** (`execute`): downloads the delay and frequency statistics of the ninety SuperEnalotto numbers, ranks them, and pushes the seven-number selection to your device.
- **Dual-source version report** (`--ver` / `--version`): installed, latest PyPI, and latest GitHub versions in aligned columns.
- **Automatic new-version check** before every run, throttled by an idle-time cache so no redundant network calls are made.
- **Self-upgrade** from PyPI (`--upgrade`), with forced full re-download (`--force`) or from the GitHub `develop` branch head (`--develop`).
- **One-command removal** (`--uninstall`) — on non-Linux systems the exact manual command is printed instead.
- **Colored console notifications** (bright green for availability, bright red for errors) — hardcoded and not configurable.
- **Configuration CLI** (`--get`, `--set`, `--unset`, `--print`, `--info`, `--print-raw`) with schema validation and atomic persistence, covering the version-check switch and the Pushover credentials (`pushover:token`, `pushover:user`, `pushover:priority`).
- **Release automation**: a GitHub release for every version tag and OIDC Trusted Publishing to PyPI for `master` tags.

# Quick Start

TODO: Complete this section with a paragraph with the information needed for the immediate bring-up of the application to simplify first-time use. The described process must follow the flow: Installation -> Configuration -> Execution. Instructions must be clear and simple: OMIT all optional configuration details (which will go in the User's Guide).

1. **Install** the tool from PyPI:

   ```bash
   uv tool install enalotto
   ```

2. **Configure** — optional for the management commands (sensible defaults: bright green availability notes, bright red error notes) and required for `execute`, which delivers its result through Pushover: store your application token and user key, replacing the placeholders with your own values. Every option is described in the [User's Guide](#users-guide).

   ```bash
   enalotto --set pushover:token <TOKEN>
   enalotto --set pushover:user <USER>
   ```

3. **Execute**:

   ```bash
   enalotto --help
   enalotto --ver
   enalotto execute
   ```

# Requirements

TODO: Complete this section with a list of prerequisites necessary for installing, configuring, or running the application, including dependencies on third-party applications or external services.

- **Python >= 3.11**.
- **Astral `uv`** — required to install, upgrade, uninstall, or run the tool locally from the repository.
- **`git`** — required only to install the development source with `--develop`.
- **Network access** — outbound HTTPS to `pypi.org` (automatic version check, upgrades, `--ver` report), to `api.github.com` (latest-release query of the `--ver` report), Git access to `github.com` (install/upgrade source of the `--develop` channel), to `www.estrazioninumerilotto.com` (draw statistics downloaded by `execute`), and to `api.pushover.net` (notification delivered by `execute`).
- **Pushover account** — an application API token and a user (or group) key, each 30 ASCII alphanumeric characters, stored with `enalotto --set pushover:token <TOKEN>` and `enalotto --set pushover:user <USER>`; required only by `execute`.
- **Linux** — required for the `--upgrade` and `--uninstall` side effects; on any other platform the tool prints a warning and the exact manual command.
- **ANSI-capable terminal** — required for colored notifications.

# User's Guide

TODO: Complete this section with a description of detail in depth the installation, execution, and removal mechanisms of the application (Install/Uninstall). Include in this section all advanced configuration and customization aspects not described in the Quick Start.

## Install from PyPI (primary method)

```bash
uv tool install enalotto
```

Upgrade and uninstall:

```bash
enalotto --upgrade
uv tool uninstall enalotto
```

## Live execution with uvx (alternative method)

Run directly from PyPI without a prior installation:

```bash
uvx enalotto
uvx enalotto --ver
```

## Install and upgrade from GitHub (non-primary development channel)

A dedicated, non-primary distribution channel hosts intermediate and test releases on GitHub: `https://github.com/Ogekuri/Ogekuri/Enalotto`.

```bash
# Install from the GitHub develop branch head
uv tool install enalotto --reinstall --from git+https://github.com/Ogekuri/Ogekuri/Enalotto.git@develop

# Upgrade to the GitHub develop branch head
enalotto --upgrade --develop

# Forced full re-download and reinstallation variants
enalotto --upgrade --force
enalotto --upgrade --develop --force
```

`--upgrade --develop` always installs the head of the GitHub `develop` branch. The `--ver` report shows the GitHub release channel in the `Latest @ GitHub` row.

## Run locally from the repository

```bash
./scripts/enalotto.sh --help
```

The launcher resolves the repository root and delegates to `uv run --frozen --project <root> python -m enalotto`.

## Command reference

The full help screen (printed by `--help` or by running the tool with no arguments):

```text
Usage: enalotto [command] [options] (0.2.0)

Management Commands:
  execute     - Download draw statistics, rank the numbers, and notify via Pushover.
  --upgrade   - Reinstall enalotto on Linux; print manual command elsewhere.
  --uninstall - Uninstall enalotto on Linux; print manual command elsewhere.
  --ver       - Print the enalotto version.
  --version   - Print the enalotto version.
  --help      - Print the full help screen.

Configuration Commands:
  --get       - Print the value at Path as one JSON document.
  --set       - Parse Value into the schema type and persist it at Path.
  --unset     - Restore Path to its schema default and persist atomically.
  --print     - Print current values as a box-drawing tree, whole schema or at Path.
  --info      - Print parameter documentation with defaults, constraints, and examples.
  --print-raw - Print the exact bytes of the configuration JSON file.

Options:
  --develop   - With --upgrade: install from the GitHub development source.
  --force     - With --upgrade: force full re-download and reinstallation.
```

### Version report (`--ver` / `--version`)

Prints the three-row report with aligned version columns and always refreshes the source queries, bypassing the idle-time gate:

```text
Current Installed : X1.Y1.Z1
Latest @ PyPI     : X2.Y2.Z2
Latest @ GitHub   : X3.Y3.Z3
```

A failed source prints `unknown (<reason>)` in place of the version, with a bright red note naming that source. The GitHub row strips the `v` prefix from the latest release tag.

### `--upgrade` variants (Linux)

| Command | Executed command |
| --- | --- |
| `--upgrade` | `uv tool install enalotto --reinstall --refresh` |
| `--upgrade --force` | `uv tool install enalotto --force --reinstall --refresh` |
| `--upgrade --develop` | `uv tool install enalotto --reinstall --from git+https://github.com/Ogekuri/Ogekuri/Enalotto.git@develop` |
| `--upgrade --develop --force` | `uv tool install enalotto --force --reinstall --refresh --from git+https://github.com/Ogekuri/Ogekuri/Enalotto.git@develop` |

On non-Linux operating systems nothing is executed: the tool prints a warning and the matching manual command from the table. `--develop` and `--force` are accepted exclusively as `--upgrade` modifiers; any other combination falls back to the normal dispatch behavior.

### `--uninstall` (Linux)

```bash
enalotto --uninstall
```

Executes `uv tool uninstall enalotto` on Linux; on any other platform it prints a warning and the manual command `uv tool uninstall enalotto`.

### `execute` (draw selection and Pushover notification)

`execute` is the application command (`enalotto execute`, or `lotto execute` through the short-name executable). It downloads the two public SuperEnalotto statistics tables — current and historical maximum delay per number from `https://www.estrazioninumerilotto.com/numeri_ritardatari_superenalotto.php` and total plus recent (last 100 draws) frequency per number from `https://www.estrazioninumerilotto.com/frequenze_numeri_superenalotto.php` — ranks the ninety numbers, selects the seven with the highest rank, and delivers the selection as a Pushover message whose title is `Estrazione del <YYYY-MM-DD>` (local date) and whose message lists the numbers separated by single spaces in descending rank order (highest rank first; on equal ranks the smaller number comes first). Every HTTPS request has a hardcoded 10-second timeout.

```bash
enalotto execute
```

On success it prints the selection in the same rank order and one confirmation line on stdout and exits with code `0`:

```text
Selected numbers: 87 81 6 48 65 88 43
Pushover notification sent.
```

`execute` requires `pushover:token` and `pushover:user` to be set (see [Configuration](#configuration)); with an unset credential it exits with code `1` before any network access. Any failure — unset credentials, a failed or timed-out download, an incomplete statistics table, or a notification rejected by Pushover — exits with code `1`, prints one `Error: ...` diagnostic on stderr, and prints nothing on stdout, for example:

```text
Error: unset Pushover credentials: pushover:token, pushover:user; configure them with --set pushover:token <TOKEN>, --set pushover:user <USER>
```

Each validated table is also saved under `$HOME/.cache/enalotto/` as `numeri_ritardatari_superenalotto.csv` (number;current delay;historical maximum delay) and `frequenze_numeri_superenalotto.csv` (number;total frequency;frequency over the last 100 draws), one `number;value;value` line per number in ascending order; the previous copy is kept when a run fails. `execute` is a positional command: any command flag in the same invocation (for example `execute --help`) takes precedence and is dispatched as usual.

## Configuration

### Configuration file

The global configuration lives at `$HOME/.config/enalotto/config.json`. It is created as an empty JSON object on the first configuration command, contains only the entries that differ from the schema defaults, and every update is validated against the schema and persisted atomically (the previous file is preserved if any step fails).

### Configuration commands

Configuration paths are case-sensitive, colon-separated canonical tokens (`Section`, `Section:Parameter`); the schema defines the `version_check` section holding the `disable-version-check` Selection parameter and the `pushover` section holding the `token` and `user` String parameters plus the `priority` Selection parameter.

| Command | Behavior |
| --- | --- |
| `--get <Path>` | Prints the resolved value as one valid JSON document on stdout. |
| `--set <Path> <Value>` | Parses `Value` into the schema type, validates, and persists atomically. |
| `--unset <Path>` | Restores the targeted parameter or section to its schema default. |
| `--print [Path]` | Renders current values as a box-drawing tree with `[Path: <canonical path>]` section headings. |
| `--info [Path]` | Renders per-parameter type, constraints, description, default, and shell-valid `--set` / `--unset` examples. |
| `--print-raw` | Writes the exact bytes of the configuration JSON file to stdout. |

Examples:

```bash
enalotto --print
enalotto --info
enalotto --print-raw

# Read, change, and restore the automatic version-check switch.
enalotto --get version_check:disable-version-check
enalotto --set version_check:disable-version-check yes
enalotto --unset version_check:disable-version-check

# Store the Pushover delivery credentials used by execute, then read and restore them.
enalotto --set pushover:token <TOKEN>
enalotto --set pushover:user <USER>
enalotto --set pushover:priority -1
enalotto --get pushover:priority
enalotto --unset pushover:priority
enalotto --unset pushover
```

The `pushover` section drives the `execute` notification: `pushover:token` and `pushover:user` accept either the empty default (which keeps `execute` disabled) or exactly 30 ASCII alphanumeric characters, while `pushover:priority` is a Selection with allowed values `-2`, `-1`, `0` (default), and `1` — the emergency priority `2` is not supported. String parameters are listed by `--print` in a `Type | Value` table and documented by `--info` with a `Type | Constraint` table and a schema-valid `Set cmd` example; `--set` stores the operand verbatim after checking the constraint.

On any configuration failure the tool exits with code `1`, prints a diagnostic on stderr, and emits nothing on stdout.

### Notification colors (hardcoded)

Notification colors are not configurable: no CLI option, file, or environment variable can alter them. They are hardcoded in an embedded internal JSON document of the application:

- The new-version color is `bright_green` (ANSI SGR 92) and the error color is `bright_red` (ANSI SGR 91).
- `palette` maps every color token to its ANSI SGR prefix: `bright_green` (92), `bright_red` (91), `bright_yellow` (93), `bright_blue` (94), `bright_magenta` (95), `bright_cyan` (96), `bright_white` (97).

Both colors drive the automatic version-check notifications.

When the configuration switch `version_check:disable-version-check` is set to `yes`, the automatic check is skipped entirely (no request, no cache write); an absent, unreadable, malformed, or non-object configuration file keeps the check enabled.

# Documentation

TODO: Complete this section with all information that cannot be placed in the other sections due to requirement incompatibilities (e.g., architectural notes, design, etc.). Information must be well-organized into logical sub-sections (H2, H3), in the most appropriate order and following documentation best practices.

## Automatic version check

On every invocation the tool runs an online new-version check **before** argument parsing. The check is throttled by an idle-time cache:

- Cache file: `$HOME/.cache/enalotto/check_version_idle-time.json`.
- The HTTPS request to `https://pypi.org/pypi/enalotto/json` runs only when the cache file is absent or the cached idle-time has elapsed (2-second timeout).
- A successful check refreshes the cache with a 3600-second idle-delay; a failed check (HTTP 429, 503, timeout, network error) reports a bright red error note and backs off with an 86400-second idle-delay.
- `--ver` and `--version` bypass the gate and always query both sources (PyPI JSON API and `https://api.github.com/repos/Ogekuri/Ogekuri/Enalotto/releases/latest`), regardless of the `disable-version-check` value.

## Repository tooling scripts

| Script | Purpose |
| --- | --- |
| `scripts/enalotto.sh` | Local-run launcher delegating to `uv run --project <root> python -m enalotto`. |
| `scripts/build.sh` | Release packager: cleans the generated state, removes stale `dist/*.tar.gz`/`dist/*.whl`, builds `uv run --frozen --with build python -m build`, and verifies the produced sdist and wheel. |
| `scripts/clean.sh` | Removes every repository-internal execution-generated artifact and restores the canonical startup state. |
| `scripts/pre-release-check.sh` | Fail-fast release verification (syntax, compileall, pytest, out-of-tree build, artifact validation) with baseline-guarded cleanup. |

`scripts/clean.sh` removes `__pycache__/` and `*.egg-info/` at any depth, the `.pytest_cache/`, `.ruff_cache/`, `.mypy_cache/`, `build/`, and `.venv/` directories, and the `.coverage`/`.coverage.*` data files. It is idempotent (absent targets are a successful no-op), never touches tracked files, untracked user files, `$HOME` application data, or the versioned release artifacts in `dist/`, and never runs destructive git commands.

```bash
# Remove all execution-generated temporary artifacts
./scripts/clean.sh

# Build from the canonical cleaned state (also via clean.sh)
./scripts/build.sh
```

## Release automation

For every canonical version tag `vX.Y.Z` the release workflow (`.github/workflows/release-pypi.yml`) creates a GitHub release from the `dist/` artifacts present at the tagged commit and, when the tag belongs to `master`, publishes them to PyPI through OIDC Trusted Publishing. No build step runs inside the workflow; runners are pinned to `ubuntu-24.04`.

## Using this repository as a template

This repository doubles as the GitHub template [`Ogekuri/Ogekuri/Enalotto`](https://github.com/Ogekuri/Ogekuri/Enalotto) for new Astral-UV applications. Template initialization extracts a skeleton bundle into the working directory and resolves seven keywords (`%AUTHOR%`, `%DESCRIPTION%`, `%PROGRAM%`, `%SHORTNAME%`, `%SRCDIR%`, `%OWNER%`, `%REPOSITORY%`) across the repository files, then renames the skeleton script and package directories to the substituted names. The full procedure is specified in `usereq/docs/REQUIREMENTS.md`.

## Development and testing

```bash
# Run the unit-test suite
uv run pytest

# Full release-readiness verification (fail-fast, leaves no artifacts)
./scripts/pre-release-check.sh
```

The test suite covers the help screen, version report, management-command argv variants, the gated version check and its cache, the configuration CLI, the `execute` statistics acquisition, ranking, and Pushover delivery, the release-workflow contract, and the packaging artifacts.

# License

TODO: Review all information regarding the application's usage license.

This project is licensed under the **GNU General Public License v3.0 only** (SPDX identifier `GPL-3.0-only`), as declared in `pyproject.toml`. The full license text is available in the [`LICENSE`](LICENSE) file.

Copyright (c) Francesco Rolando.

# Acknowledgments

TODO: Complete with acknowledgments to the authors of the projects/programs from which the application was derived and/or drew inspiration.

- **[Astral](https://github.com/astral-sh/uv)** — for `uv` and `uvx`, the packaging and distribution backbone of this template.
- **[PI-useReq](https://github.com/Ogekuri/PI-useReq)** — the requirement-driven agentic workflow used to specify, implement, and document this repository.
- **[PyPA](https://github.com/pypa)** — for `build` and the Python packaging standards used by the release pipeline.
- **[Shields.io](https://shields.io)** — for the README badges.
