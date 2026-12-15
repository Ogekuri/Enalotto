# enalotto Requirements

## 1. Introduction

### 1.1 Document Rules
This document MUST follow these authoring rules (LLM-first, normative SRS):
- This document MUST be written and maintained in English.
- Use RFC 2119 keywords exclusively (MUST, MUST NOT, SHOULD, SHOULD NOT, MAY). Do not use "shall".
- In requirements sections, every bullet MUST be a requirement and MUST start with a unique, stable Requirement ID (e.g., **REQ-001**).
- Requirement IDs MUST be stable: never renumber, reuse, or repurpose an ID. Only the dedicated reorganization workflow may renumber and it MUST emit an old→new ID mapping.
- Requirement ID prefixes MUST be consistent; the prefixes PRJ (project functions), CTN (project constraints), DES (design/implementation mandates), REQ (functional behaviors), and TST (verification requirements) are defined here before first use.
- Each requirement MUST be atomic, single-sentence, and testable; target <= 35 words per requirement; split any compound behavior into separate IDs.
- Write for other LLM Agents and automated parsers (high semantic density; no filler).
- On every change to this document:
  - Keep the first line as a level-1 title beginning with `# `.
  - Do NOT add YAML front matter or in-document revision history; use git history / CHANGELOG.md for change tracking.

### 1.2 Project Scope
Project `enalotto`: a Python CLI application published on PyPI (`https://pypi.org/project/enalotto/`) and distributed as an Astral UV tool via `uv tool install enalotto` or executed on-the-fly via `uvx`; `git+https://github.com/Ogekuri/Ogekuri/Enalotto.git@develop` (the `develop` branch head) remains the optional development source of the `--upgrade --develop` variant; the repository doubles as the GitHub template `Ogekuri/Ogekuri/Enalotto` ("Dummy Enalotto Application", author Francesco Rolando).

Interface: text-only CLI in English; no GUI functionality is requested. Functional areas: management commands (`--help`, `--ver`, `--version`, `--upgrade`, `--uninstall`, with the `--develop` source modifier of `--upgrade`) independent from core logic; automatic online new-version check against PyPI throttled by an idle-time JSON cache; `--ver` dual-source report covering PyPI and GitHub; colored console notifications; the application command `execute` downloading the SuperEnalotto draw statistics, ranking the ninety numbers, and delivering the seven-number selection as a Pushover notification (REQ-056..REQ-076). Configurability: the Pushover delivery credentials and priority are schema state under `pushover:token`, `pushover:user`, and `pushover:priority` (REQ-053..REQ-055); version-check parameters (endpoint, timeout, and idle-delays) remain hardcoded constants and stay unexposed (CTN-008); the automatic online check itself is switchable through the schema parameter `version_check:disable-version-check` (REQ-042..REQ-045); the cache location derives from the `$HOME` environment variable; notification colors are hardcoded in the embedded internal color JSON of the dedicated module `colors.py` (REQ-040); a JSON configuration CLI (`--get`, `--set`, `--unset`, `--print`, `--info`, `--print-raw`) persists schema state at `$HOME/.config/enalotto/config.json`. No application project-local configuration layer exists. Performance constraints: HTTPS timeout of 2 seconds; cache gating avoids redundant network calls.

Component model: the CLI entry `src/enalotto/__main__.py` dispatches to management commands and core logic; a dedicated version-check component performs the HTTPS queries (PyPI JSON API for the gated check and the report, GitHub releases API for the report), cache persistence, and notification rendering before argument parsing; a dedicated application-command component acquires the draw statistics, ranks the numbers through pure functions, and delivers the Pushover notification; `scripts/enalotto.sh` wraps local execution. Repository tooling: `scripts/build.sh` packages the release into `dist/`, `scripts/clean.sh` removes every repository-internal execution-generated artifact so consecutive builds start from the identical state, and `scripts/pre-release-check.sh` verifies release readiness.

Keyword substitution mapping (skeleton initialization):

| Keyword | Resolved value |
| --- | --- |
| `%AUTHOR%` | Francesco Rolando |
| `%DESCRIPTION%` | Dummy Enalotto Application |
| `%PROGRAM%` | enalotto |
| `%SHORTNAME%` | lotto |
| `%SRCDIR%` | enalotto |
| `%OWNER%` | Ogekuri |
| `%REPOSITORY%` | Ogekuri/Enalotto |

Assumptions (non-normative; reversible interpretations of unspecified details):
- **A-01** — The literal `(x.y.z)` in the help usage line is a runtime placeholder for the current installed version; all remaining help text is printed verbatim.
- **A-02** — The six configuration commands are documented in the help screen under a `Configuration Commands:` section; the former `Commands:` section ending with the literal `...` line is removed.
- **A-03** — Cache JSON key names are unspecified; the implementation MUST choose stable descriptive keys (e.g., `last_check_epoch`, `last_check_human`, `idle_time_epoch`, `idle_time_human`) and use them consistently.
- **A-04** — A successful check with no newer release prints no notification and refreshes the cache with the standard 3600-second idle-delay.
- **A-05** — On a failed check, the cache last-check timestamp records the failed attempt time and idle-time equals attempt time plus 86400 seconds.
- **A-06** — After the automatic version check, execution always continues with normal argument parsing, regardless of the check outcome.
- **A-07** — Version-check messages use English wording, preserving the user-request semantics "version available" versus "installed version".
- **A-08** — The HTTPS client uses the Python standard library; no third-party HTTP library is mandated.
- **A-09** — "Linux" detection MAY use `sys.platform == "linux"` or equivalent; all other platforms take the manual-command branch.
- **A-10** — No unit tests were explicitly requested; Section 4 defines verification procedures for downstream development.
- **A-11** — The console-script entry point names equal `%PROGRAM%` (`enalotto`, long name) and `%SHORTNAME%` (`lotto`, short name); both deploy the identical CLI dispatch, and the help usage line keeps the `%PROGRAM%` name verbatim.
- **A-12** — The renamed skeleton copy (`src/lotto/`) and the distributed application sources (`src/enalotto/`) coexist as prescribed by the user request.
- **A-13** — The GitHub breaking change rolling the `ubuntu-latest` label to Ubuntu 26.04 (October 19 - November 19, 2026) is mitigated by pinning the release-workflow runner to the explicit `ubuntu-24.04` label (behavior-preserving mitigation) instead of adopting `ubuntu-26.04`.
- **A-14** — `execute` is a positional command token (no `--` prefix) matching the requested `lotto execute` spelling; it is listed first under `Management Commands:` in the REQ-001 template, which grows by insertion only.
- **A-15** — The Pushover notification keeps the Italian draw wording (title `Estrazione del <date>`); every CLI stdout and stderr line stays English (PRJ-005).
- **A-16** — Priority `2` (emergency) is excluded because it mandates additional `retry` and `expire` delivery parameters outside the configuration schema.

## 2. Project Requirements

### 2.1 Project Functions
- **PRJ-001**: MUST provide the Python CLI application `enalotto`, published on PyPI, installable as an Astral UV tool via `uv` and executable on-the-fly via `uvx`.
- **PRJ-002**: MUST support local execution of the CLI through the launcher script `scripts/enalotto.sh`.
- **PRJ-003**: MUST provide text-based management commands `--help`, `--ver`, `--version`, `--upgrade`, and `--uninstall`, implemented independently from the core application logic.
- **PRJ-004**: MUST provide an automatic online new-version check that runs before CLI argument parsing and is throttled by an idle-time cache.
- **PRJ-005**: MUST provide a text-only CLI interface in English; no GUI functionality is required.
- **PRJ-006**: MUST provide configuration CLI commands `--get`, `--set`, `--unset`, `--print`, `--info`, and `--print-raw`, implemented additively without altering existing commands.
- **PRJ-007**: MUST provide `scripts/build.sh`, an executable Bash script generating the complete distribution package with the project's native build tooling into `dist/`.
- **PRJ-008**: MUST provide `scripts/pre-release-check.sh`, an executable Bash script performing the full release-readiness verification and leaving no generated artifacts in the repository.
- **PRJ-009**: MUST provide `scripts/clean.sh`, an executable Bash script removing every repository-internal execution-generated temporary artifact while preserving tracked content and release artifacts.
- **PRJ-011**: MUST provide the application command `execute` downloading the SuperEnalotto draw statistics, ranking the ninety numbers, and delivering the seven-number selection as a Pushover notification.

### 2.2 Project Constraints
- **CTN-001**: MUST initialize the repository by extracting `../skell.tgz` into the working directory, overwriting existing files and preserving empty directories.
- **CTN-002**: MUST replace all seven keywords mapped in Section 1.2 with their resolved values in: `README.md`, `pyproject.toml`, `uv.lock`, `src/skell/core.py`, `scripts/skell.sh`, `src/skell/__main__.py`.
- **CTN-003**: MUST rename `scripts/skell.sh` to `scripts/enalotto.sh` after keyword substitution.
- **CTN-004**: MUST rename the `src/skell` directory to `src/lotto` after keyword substitution.
- **CTN-005**: MUST generate application source files under `src/enalotto` following the pre-imposed skeleton schema.
- **CTN-006**: MUST hardcode the version-check HTTPS timeout to 2 seconds.
- **CTN-007**: MUST hardcode the standard idle-delay to 3600 seconds and the failure backoff idle-delay to 86400 seconds.
- **CTN-008**: MUST NOT expose configuration surfaces (CLI options or files) altering endpoint, timeout, or idle-delay values; the cache directory MUST derive from `$HOME`.
- **CTN-009**: MUST execute `--upgrade` and `--uninstall` side effects only on Linux, delegating to the installed `uv` command-line tool.
- **CTN-010**: MUST NOT set `FORCE_JAVASCRIPT_ACTIONS_TO_NODE24` or `ACTIONS_ALLOW_USE_UNSECURE_NODE_VERSION` in `.github/workflows/release-pypi.yml`.
- **CTN-011**: MUST NOT execute destructive git commands (`git clean -fdx`, `git reset --hard`) inside `scripts/build.sh`, `scripts/clean.sh`, or `scripts/pre-release-check.sh`.
- **CTN-012**: MUST validate `uv` availability in `scripts/enalotto.sh` before delegation and terminate non-zero with a diagnostic naming `uv` when missing.
- **CTN-013**: MUST delegate from `scripts/enalotto.sh` through `uv run --frozen --project`, never rewriting the tracked `uv.lock`.
- **CTN-015**: MUST hardcode the statistics endpoints, the Pushover endpoint, and the `execute` HTTP timeout of 10 seconds, exposing no configuration surface for them.

## 3. Requirements

### 3.1 Design and Implementation
- **DES-001**: MUST implement the application in Python with `pyproject.toml` packaging metadata compatible with `uv build`, `uv tool install`, and `uvx`.
- **DES-002**: MUST declare in `pyproject.toml` every package, module, and data file required for `.github/workflows/release-pypi.yml` to build a complete distributable package.
- **DES-003**: MUST expose exactly two console-script entry points, named `enalotto` and `lotto`, both invoking the CLI defined in `src/enalotto/__main__.py`.
- **DES-004**: MUST place application sources under `src/enalotto/` with the CLI entry in `__main__.py` and core logic in `core.py`, mirroring the skeleton layout.
- **DES-005**: MUST isolate management commands (`--help`, `--ver`, `--version`, `--upgrade`, `--uninstall`) from core logic in a dedicated module or clearly separated functions.
- **DES-006**: MUST isolate the online version check (HTTPS query, cache persistence, notification rendering) in a dedicated component invoked before argument parsing.
- **DES-007**: MUST store the cache file at `$HOME/.cache/enalotto/check_version_idle-time.json`, creating missing parent directories.
- **DES-008**: SHOULD render notifications with ANSI SGR colors: bright green for availability, bright red for errors.
- **DES-009**: SHOULD follow the proposed repository layout below (depth-limited; generated and virtual directories omitted).

```
.
├── .github/
│   └── workflows/
│       └── release-pypi.yml
├── README.md
├── pyproject.toml
├── uv.lock
├── scripts/
│   ├── build.sh
│   ├── clean.sh
│   ├── enalotto.sh
│   └── pre-release-check.sh
├── src/
│   ├── enalotto/
│   │   ├── __init__.py
│   │   ├── __main__.py
│   │   ├── colors.py
│   │   ├── config.py
│   │   ├── config_render.py
│   │   ├── core.py
│   │   ├── datasets.py
│   │   ├── execute.py
│   │   ├── management.py
│   │   ├── pushover.py
│   │   ├── ranking.py
│   │   └── version_check.py
│   └── lotto/
│       ├── __main__.py
│       └── core.py
├── tests/
│   └── test_enalotto.py
└── usereq/
    └── docs/
        └── REQUIREMENTS.md
```

- **DES-010**: MUST define one canonical in-code configuration schema covering sections, parameters, types, constraints, defaults, and descriptions, driving validation, default-delta pruning, path resolution, display, and documentation output.
- **DES-011**: MUST isolate the configuration subsystem (schema, validation, atomic persistence, CLI handlers, renderer) in dedicated modules under `src/enalotto/`.
- **DES-012**: MUST render `--print` and `--info` through one shared data-driven renderer emitting UTF-8 box-drawing trees from typed configuration nodes.
- **DES-013**: MUST produce every table through one measured-width formatter rendering rectangular box-drawing rows anchored to the owning parameter detail prefix.
- **DES-014**: MUST persist `--set` and `--unset` updates atomically via a same-directory temporary file, fsync, atomic replace, and prior-file preservation on any failure.
- **DES-015**: MUST pin every JavaScript action referenced by `.github/workflows/release-pypi.yml` to a major version whose declared runtime is Node24 or later.
- **DES-016**: MUST name the release workflow file `release-pypi.yml`, matching the pending PyPI trusted publisher (project `enalotto`, repository `Ogekuri/Ogekuri/Enalotto`, workflow `release-pypi.yml`).
- **DES-017**: MUST publish the `dist/` distributions present at the triggered tag commit to PyPI via OIDC Trusted Publishing through `pypa/gh-action-pypi-publish` granted `id-token: write`, only when the tag belongs to `master`.
- **DES-018**: MUST execute the GitHub release and PyPI publish jobs for every canonical version tag on any branch, gating only the PyPI publish job on the `master` branch check.
- **DES-019**: MUST keep `README.md` documenting PyPI installation as the primary method, an Astral uv/uvx alternative-installation section, and a dedicated non-primary section for installation from GitHub with the `--develop` upgrade.
- **DES-020**: MUST implement `scripts/build.sh` in Bash, resolving the repository root independently of the invocation directory and handling paths containing spaces.
- **DES-021**: MUST validate required build tooling (`git`, `uv`) before building and terminate non-zero when any required tool is missing.
- **DES-022**: MUST build distributions by executing `uv run --frozen --with build python -m build` from the repository root.
- **DES-023**: MUST remove from `dist/` every previously generated distribution artifact matching `*.tar.gz`, `*.tgz`, `*.whl`, or `*.zip` at any version before building, preserving every other file.
- **DES-024**: MUST terminate non-zero with a diagnostic when the build fails or when `dist/` lacks at least one sdist and one wheel.
- **DES-025**: MUST print a final summary listing every produced artifact found in `dist/`.
- **DES-026**: MUST implement `scripts/pre-release-check.sh` in Bash, resolving the repository root independently of the invocation directory and handling paths containing spaces.
- **DES-027**: MUST execute checks fail-fast, terminating non-zero on the first failed mandatory check with a diagnostic naming the failed check.
- **DES-028**: MUST validate the mandatory toolchain (`git`, `uv`) and treat any missing tool as a failed check.
- **DES-029**: MUST validate tracked shell scripts with `bash -n` and run ShellCheck on them when ShellCheck is installed.
- **DES-030**: MUST compile all tracked Python sources and test files with the project interpreter and treat any compilation error as a failed check.
- **DES-031**: MUST execute the complete pytest suite via `uv run pytest` and treat any test failure as a failed check.
- **DES-032**: MUST perform the complete build into a temporary output directory outside the repository, generating no build artifacts inside the repository tree.
- **DES-033**: MUST verify the built release artifacts exist and are structurally valid (readable sdist tarball and wheel archive) and treat any invalid artifact as a failed check.
- **DES-034**: MUST remove, on success and on failure, every artifact, cache, and temporary file generated by the execution, using trap-based exit and signal handling.
- **DES-035**: MUST terminate non-zero when final cleanup fails, even when all checks passed, and MUST NOT mask the original check outcome.
- **DES-036**: MUST restrict cleanup to paths generated by the execution and MUST NOT delete user files, tracked content, or pre-existing modifications.
- **DES-037**: MUST verify repository integrity at completion by comparing `git status --porcelain --ignored` output with the pre-execution baseline.
- **DES-038**: MUST print readable per-phase logs and a final summary reporting the overall outcome and the failed phase on any failure.
- **DES-040**: MUST preserve the `.gitignore` inverse exclude-then-include strategy and make `dist/` traversable so versionable files under it can be selectively re-included.
- **DES-041**: MUST pin the `runs-on` label of every job in `.github/workflows/release-pypi.yml` to the explicit label `ubuntu-24.04` and MUST NOT use the `ubuntu-latest` label.
- **DES-042**: MUST source every release-workflow artifact exclusively from the `dist/` files present at the tagged release commit, obtained by checking out that commit.
- **DES-043**: MUST NOT execute `scripts/build.sh`, `scripts/pre-release-check.sh`, or any build or build-preparatory step in the release workflow.
- **DES-044**: MUST implement `scripts/clean.sh` in Bash, resolving the repository root independently of the invocation directory and handling paths containing spaces.
- **DES-045**: MUST validate the required clean tooling (`git`) before removing and terminate non-zero naming any missing tool.
- **DES-046**: MUST remove every `__pycache__/` and `*.egg-info/` directory at any depth under the repository root.
- **DES-047**: MUST remove the `.pytest_cache/`, `.ruff_cache/`, `.mypy_cache/`, `build/`, and `.venv/` directories whenever present under the repository root.
- **DES-048**: MUST remove the coverage data files `.coverage` and `.coverage.*` whenever present under the repository root.
- **DES-049**: MUST treat every absent cleanup target as a successful no-op, terminate non-zero on any removal failure, and log each handled target with a final summary.
- **DES-050**: MUST restrict `scripts/clean.sh` removals to the enumerated generated paths and MUST NOT delete tracked files, untracked user files, `dist/` release artifacts, or `$HOME` application data.
- **DES-051**: MUST execute `scripts/clean.sh` from `scripts/build.sh` after toolchain validation and before every build action, terminating non-zero when the cleanup fails.
- **DES-052**: MUST guarantee that two consecutive `scripts/build.sh` executions perform the build from the identical generated-path startup state.
- **DES-053**: MUST draw every table the program prints using exclusively the characters `─`, `│`, `╭`, `╮`, `╰`, `╯`, `├`, `┤`, `┬`, `┴`, `┼`, `═`, `╞`, `╪`, `╡`.
- **DES-054**: MUST render table outer borders with rounded corners: `╭`/`╮` on the top border, `╰`/`╯` on the bottom border, `┬`/`┴` column junctions.
- **DES-055**: MUST separate each table header row from the content rows with the double-line border built from `╞`, `═`, `╪`, `╡`.
- **DES-056**: MUST separate consecutive table content rows with the single-line border built from `├`, `─`, `┼`, `┤`.
- **DES-057**: MUST declare `setuptools>=77.0.0` in the `pyproject.toml` build-system requires, without a `wheel` entry, keeping the PEP 639 license metadata buildable.
- **DES-058**: MUST expose schema section lookup through a public `config` API consumed by `config_render`, without accessing module-private schema indices.
- **DES-059**: MUST keep every README.md executed-command row byte-identical to the exact argv mandated by REQ-003, REQ-032, REQ-035, and REQ-036.
- **DES-060**: MUST keep README.md configuration and color documentation consistent with the canonical schema (REQ-042) and the hardcoded color policy (REQ-040, CTN-008).
- **DES-070**: MUST start every `README.md` top-level chapter (each section opened by an H1 `#` heading) with one or more `TODO:` notes as the chapter's first content, directly following the heading.
- **DES-071**: MUST keep every `README.md` chapter `TODO:` note as a completion instruction describing how to complete the chapter with the correct final data.
- **DES-072**: MUST NOT hard-wrap `README.md` prose; each paragraph, list-item, and blockquote text unit MUST occupy exactly one source line.
- **DES-073**: MUST limit `README.md` source line breaks to structural boundaries: headings, list items, table rows, fenced code lines, HTML block tags, self-contained HTML element lines, blockquote lines, and blank separators.
- **DES-074**: MUST initialize an absent configuration file as an empty JSON object holding no section or parameter entries.
- **DES-075**: MUST NOT constrain the color or the font of the content characters rendered inside table cells.
- **DES-076**: MUST bind the `scripts/enalotto.sh` launcher to the `enalotto` long-name CLI module (`python -m enalotto`).
- **DES-077**: MUST run a static source-code check among the initial verification phases of `scripts/pre-release-check.sh`, after the Python bytecode-compilation phase and before the build verifications.
- **DES-078**: MUST execute the static check with the exact syntax `cli-usereq static-check --prj-base <PROJECT BASE> >/dev/null`, discarding standard output.
- **DES-079**: MUST pass the repository root resolved by DES-026 as `<PROJECT BASE>`.
- **DES-080**: MUST treat a `cli-usereq` executable missing from PATH as a failed check terminating non-zero.
- **DES-081**: MUST treat any non-zero `cli-usereq static-check` exit status as a failed check.
- **DES-085**: MUST isolate the statistics acquisition, the ranking computation, and the Pushover delivery in dedicated modules under `src/enalotto/`, orchestrated by one dedicated command handler.
- **DES-086**: MUST implement the ranking as pure functions over in-memory statistics, performing no network, filesystem, or clock access.
- **DES-087**: MUST feed the ranking exclusively from the statistics downloaded by the current execution, never from a previously persisted dataset copy.
- **DES-088**: MUST parse each statistics table with the Python standard library HTML parser, selecting data rows structurally without depending on CSS class names.
- **DES-089**: MUST extend the canonical schema with a String parameter type constrained by a regular expression, driven by the existing validation, parsing, rendering, and documentation components.

### 3.2 Functions
- **REQ-001**: MUST print the verbatim English help screen (template below) when invoked with `--help` or with no arguments.

```
Usage: enalotto [command] [options] (x.y.z)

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

- **REQ-002**: MUST print for `--ver` and `--version` the three-row version report with aligned version columns, bypassing the idle-time gate and cache file.
- **REQ-003**: MUST execute `uv tool install enalotto --reinstall --refresh` when `--upgrade` runs on Linux without `--force`, upgrading the installed tool from PyPI even when its receipt pins an older exact version.
- **REQ-004**: MUST NOT execute any upgrade command on non-Linux operating systems; MUST print a warning and the manual command of REQ-003 or REQ-035 matching the requested variant instead.
- **REQ-005**: MUST execute `uv tool uninstall enalotto` when `--uninstall` runs on Linux.
- **REQ-006**: MUST NOT execute any uninstall command on non-Linux operating systems; MUST print a warning and the manual command of REQ-005 instead.
- **REQ-007**: MUST run the automatic version check before argument parsing on every invocation, subject to REQ-008 gating and REQ-043 suppression; `--ver` and `--version` bypass the gate.
- **REQ-008**: MUST perform the HTTPS request only when the cache file is absent or the current epoch is greater than or equal to the cached idle-time; otherwise skip the check.
- **REQ-009**: MUST query `https://pypi.org/pypi/enalotto/json` with a 2-second timeout whenever the check executes.
- **REQ-010**: MUST persist, after every executed check, a cache JSON containing four fields: last-check epoch, last-check human-readable, idle-time epoch, idle-time human-readable.
- **REQ-011**: MUST compute the idle-time epoch as the last-check epoch plus the applicable idle-delay: 3600 seconds on success, 86400 seconds on failure.
- **REQ-012**: MUST print a bright green message comparing the available PyPI version with the installed version when a newer PyPI version is found.
- **REQ-013**: MUST refresh the cache with the standard 3600-second idle-delay after every successful HTTPS check, regardless of comparison outcome (A-04).
- **REQ-014**: MUST print a bright red message reporting the encountered error for any failed HTTPS check (HTTP 429, 503, timeout, or network error).
- **REQ-015**: MUST write the cache with an idle-delay of 86400 seconds after any failed HTTPS check (A-05).
- **REQ-016**: MUST provide `--get Path` printing the resolved value as one valid JSON document on stdout without decoration, labels, or confirmations.
- **REQ-017**: MUST provide `--set Path Value` parsing Value into the schema type and atomically persisting the validated configuration containing only non-default entries.
- **REQ-018**: MUST provide `--unset Path` restoring the targeted parameter or section to its schema default and atomically persisting the pruned non-default configuration.
- **REQ-019**: MUST provide `--print [Path]` rendering current values as a box-drawing tree whose section headings carry `[Path: <canonical path>]`.
- **REQ-020**: MUST provide `--info [Path]` rendering per-parameter type, constraints, description, default, and complete shell-valid `--set` and `--unset` command examples.
- **REQ-021**: MUST provide `--print-raw` writing the exact bytes of the global configuration JSON file to stdout without reformatting or added text.
- **REQ-022**: MUST resolve configuration paths as case-sensitive, colon-separated canonical tokens and reject unknown or misplaced tokens with a stderr diagnostic.
- **REQ-023**: MUST exit 1 with a clear stderr diagnostic on any configuration CLI failure, emit valid output on stdout only, and print nothing on failure.
- **REQ-026**: MUST color version-check notifications with the ANSI prefixes from the embedded internal color JSON of the dedicated module `colors.py`.
- **REQ-027**: MUST format each `--ver` report row as `<label padded to 17 characters> : <version>`, rendering the labels `Current Installed`, `Latest @ PyPI`, and `Latest @ GitHub` with aligned version numbers.
- **REQ-028**: MUST fill the `Latest @ PyPI` report row with the latest version from `https://pypi.org/pypi/enalotto/json`.
- **REQ-029**: MUST fill the `Latest @ GitHub` report row with the latest release tag from `https://api.github.com/repos/Ogekuri/Ogekuri/Enalotto/releases/latest`, stripped of its `v` prefix.
- **REQ-030**: MUST print `unknown (<reason>)` in place of the version for a failed report source, `<reason>` naming the encountered error, plus a bright red note naming that source.
- **REQ-031**: MUST update the version-check cache from the report PyPI outcome only: 3600-second idle-delay on success, 86400-second idle-delay on failure.
- **REQ-032**: MUST execute `uv tool install enalotto --reinstall --from git+https://github.com/Ogekuri/Ogekuri/Enalotto.git@develop` when `--upgrade --develop` runs on Linux without `--force`.
- **REQ-033**: MUST NOT execute any develop-upgrade command on non-Linux operating systems; MUST print a warning and the manual command of REQ-032 or REQ-036 matching the requested variant instead.
- **REQ-034**: MUST interpret `--develop` exclusively as a source modifier of `--upgrade`, leaving every other argument combination to the existing dispatch behavior.
- **REQ-035**: MUST execute `uv tool install enalotto --force --reinstall --refresh` when `--upgrade --force` runs on Linux, forcing full re-download and reinstallation from PyPI.
- **REQ-036**: MUST execute `uv tool install enalotto --force --reinstall --refresh --from git+https://github.com/Ogekuri/Ogekuri/Enalotto.git@develop` when `--upgrade --develop --force` runs on Linux.
- **REQ-037**: MUST apply the `--force` option only to the `--force` variants of `--upgrade`; non-forced variants MUST execute their upgrading argv without `--force`.
- **REQ-038**: MUST interpret `--force` exclusively as an auxiliary modifier of `--upgrade`, leaving every other argument combination to the existing dispatch behavior.
- **REQ-039**: MUST list every implemented command flag in the `--help` screen under Management Commands or Configuration Commands, each with a one-line English description.
- **REQ-040**: MUST hold every notification color name and its ANSI SGR prefix in one embedded JSON document inside the dedicated module `src/enalotto/colors.py`.
- **REQ-041**: MUST assign the embedded JSON new-version color `bright_green` and error color `bright_red`, exposing both ANSI prefixes via `colors.notification_colors`.
- **REQ-042**: MUST define the canonical schema parameter `version_check:disable-version-check` as a Selection parameter with allowed values `no` and `yes` and schema default `no`.
- **REQ-043**: MUST skip the automatic version check entirely, executing no HTTPS request and no cache write, when `disable-version-check` is set to `yes`.
- **REQ-044**: MUST treat an absent, unreadable, malformed, or non-object configuration file as `disable-version-check` unset, keeping the REQ-007 check enabled.
- **REQ-045**: MUST keep the `--ver` and `--version` report active with its REQ-002 fetches and REQ-031 cache update regardless of the `disable-version-check` value.
- **REQ-046**: MUST treat version-check cache persistence as best effort: a failing cache write MUST NOT raise, print, or alter exit status and argument dispatch (refines REQ-010, A-06).
- **REQ-047**: MUST compare versions by tolerant tuple parsing: every dot-separated component contributes its leading integer digits; missing or non-numeric prefixes evaluate as zero.
- **REQ-048**: MUST execute the identical CLI dispatch of the `enalotto` entry point when invoked through the deployed `lotto` short-name executable.
- **REQ-049**: MUST keep the persisted configuration file containing exclusively schema entries whose current value differs from the schema default.
- **REQ-050**: MUST remove from the persisted configuration payload every parameter whose value equals its schema default before every configuration file write.
- **REQ-051**: MUST remove from the persisted configuration payload every section whose parameters all equal their schema defaults before every configuration file write.
- **REQ-052**: MUST treat schema-known sections and parameters absent from the configuration file as holding their schema default values.
- **REQ-053**: MUST define the canonical schema section `pushover` holding the parameters `token`, `user`, and `priority`.
- **REQ-054**: MUST define `pushover:token` and `pushover:user` as String parameters accepting either the empty schema default or exactly 30 ASCII alphanumeric characters.
- **REQ-055**: MUST define `pushover:priority` as a Selection parameter with allowed values `-2`, `-1`, `0`, and `1` and schema default `0`.
- **REQ-056**: MUST dispatch an argument list containing `execute` to the application command after every command flag, leaving argument lists without `execute` to the existing dispatch behavior.
- **REQ-057**: MUST list the `execute` command under Management Commands in the `--help` screen with a one-line English description.
- **REQ-058**: MUST read `pushover:token`, `pushover:user`, and `pushover:priority` from the global configuration, treating an absent configuration file as holding every schema default.
- **REQ-059**: MUST exit 1 with a stderr diagnostic naming each unset credential and perform no HTTPS request when `pushover:token` or `pushover:user` is empty.
- **REQ-060**: MUST download the delay statistics over HTTPS from `https://www.estrazioninumerilotto.com/numeri_ritardatari_superenalotto.php` with the hardcoded timeout.
- **REQ-061**: MUST download the frequency statistics over HTTPS from `https://www.estrazioninumerilotto.com/frequenze_numeri_superenalotto.php` with the hardcoded timeout.
- **REQ-062**: MUST parse each table into a mapping of every number from 1 to 90 to the leading integers of its two value cells, ignoring header rows and parenthesized percentages.
- **REQ-063**: MUST exit 1 with a stderr diagnostic when a download fails, times out, or yields a table missing any number from 1 to 90 or holding a non-numeric value cell.
- **REQ-064**: MUST persist the validated delay table at `$HOME/.cache/enalotto/numeri_ritardatari_superenalotto.csv` and the validated frequency table at `$HOME/.cache/enalotto/frequenze_numeri_superenalotto.csv`.
- **REQ-065**: MUST format each persisted table as one `number;value;value` line per number in ascending order.
- **REQ-066**: MUST replace any previously persisted copy atomically only after the downloaded table validates, leaving the previous copy untouched on failure.
- **REQ-067**: MUST normalize each ranking input to `1000 * (value - minimum) // (maximum - minimum)` over the ninety numbers, evaluating to 0 when the maximum equals the minimum.
- **REQ-068**: MUST compute the delay gap of each number as the highest current delay over all numbers minus the current delay of that number.
- **REQ-069**: MUST compute the frequency gap of each number as its normalized total frequency minus its normalized frequency over the last 100 draws.
- **REQ-070**: MUST compute the rank of each number as `(normalized delay + (1000 - normalized recent frequency) + normalized delay gap + normalized frequency gap) // 4`.
- **REQ-071**: MUST select the seven numbers holding the highest ranks in descending rank order, breaking ties by placing the smaller number first.
- **REQ-072**: MUST POST the selection to `https://api.pushover.net/1/messages.json` as the form-encoded fields `token`, `user`, `title`, `message`, and `priority` read from the configuration.
- **REQ-073**: MUST set the notification title to `Estrazione del <YYYY-MM-DD>` using the local date and the message to the selected numbers in descending rank order separated by single spaces.
- **REQ-074**: MUST exit 1 with a stderr diagnostic when the Pushover request fails, times out, or returns a JSON `status` different from 1.
- **REQ-075**: MUST print the selected numbers in descending rank order and one confirmation line on stdout, exiting 0 only after Pushover accepts the notification.
- **REQ-076**: MUST print nothing on stdout when `execute` exits 1.

## 4. Test Requirements
- **TST-001**: MUST verify REQ-001 and REQ-039 by running the CLI with no arguments and with `--help`; pass iff stdout equals the 3.2 template with `(x.y.z)` replaced by the current version.
- **TST-002**: MUST verify REQ-002 by invoking `--ver` and asserting the three-row aligned report prints and the fetches execute even with an unexpired cache file.
- **TST-003**: MUST verify REQ-003, REQ-005, REQ-032, REQ-035, and REQ-036 on Linux (or a mocked platform) by asserting the exact PyPI reinstallation lifting receipt pins, forced PyPI, develop, forced develop, and uninstall `uv` command strings execute.
- **TST-004**: MUST verify REQ-004, REQ-006, and REQ-033 by simulating a non-Linux platform and asserting no `uv` subprocess spawns while the warnings and manual commands print.
- **TST-005**: MUST verify REQ-007, REQ-008, and REQ-009 with a mocked PyPI endpoint: absent cache triggers one request; unexpired cache triggers none; timeout equals 2 seconds.
- **TST-006**: MUST verify REQ-010, REQ-011, REQ-012, and REQ-013 by mocking a newer-release response; pass iff bright green output prints and the cache holds four fields with idle-time equal to check time plus 3600.
- **TST-007**: MUST verify REQ-014 and REQ-015 by mocking an HTTP 503 response; pass iff a bright red error message prints and cache idle-time equals attempt time plus 86400.
- **TST-008**: MUST verify `--print` and `--info` against complete golden outputs of the schema-shaped tree: the `Application_Configuration` root with every schema section and stale-schema tolerance.
- **TST-009**: MUST verify tree structural invariants and table alignment: real-node edges match schema topology and every detail line carries its owner prefix.
- **TST-010**: MUST verify the configuration CLI with isolated `$HOME` by asserting unknown paths are rejected with exit 1 and a stderr diagnostic, canonical `version_check` paths round-trip through `--get`, `--set`, and `--unset`, and `--print`, `--info`, and `--print-raw` emit schema-consistent outputs.
- **TST-011**: MUST verify REQ-026 and REQ-041 by asserting the version-check notifications render with the hardcoded bright green and bright red ANSI prefixes from the embedded color JSON.
- **TST-012**: MUST verify DES-015 and CTN-010 by parsing `.github/workflows/release-pypi.yml` and asserting every `uses:` pin meets the Node24-or-later runtime constraint with no fallback variable present.
- **TST-013**: MUST verify REQ-027 through REQ-031 with mocked PyPI and GitHub payloads: exact aligned rows, `unknown (<reason>)` rows plus red notes on failures, and cache deltas driven only by the PyPI outcome.
- **TST-014**: MUST verify REQ-032, REQ-033, REQ-034, REQ-036, and REQ-038 by asserting the exact develop argv variants on Linux, the warning and matching manual command on non-Linux, and no upgrade dispatch for `--develop` or `--force` alone.
- **TST-015**: MUST verify DES-016, DES-017, and DES-018 by parsing `.github/workflows/release-pypi.yml` and asserting the OIDC publish job with `id-token: write` runs only for `master` tags while the release job runs for every tag.
- **TST-016**: MUST verify DES-021, DES-022, DES-023, DES-024, DES-025, and DES-052 by executing `./scripts/build.sh` twice; pass iff both runs exit 0, both start from the identical cleaned startup state, `dist/` holds exactly one sdist and one wheel, and stale artifacts do not accumulate.
- **TST-017**: MUST verify DES-026 through DES-038 by executing `./scripts/pre-release-check.sh`; pass iff exit code is 0 and `git status --porcelain --ignored` equals the pre-execution baseline.
- **TST-018**: MUST verify DES-027, DES-034, and DES-035 in an isolated repository copy with an injected failing tool; pass iff exit code is non-zero, the diagnostic names the failed phase, and no generated artifacts remain.
- **TST-019**: MUST verify DES-040 with `git check-ignore -v --no-index`; pass iff `dist/` stays traversable so any versionable file under it can be selectively re-included through the `!dist/` and `!dist/**/*` rules.
- **TST-020**: MUST verify DES-041 by parsing `.github/workflows/release-pypi.yml` and asserting every `runs-on` value equals `ubuntu-24.04` and no `ubuntu-latest` label remains.
- **TST-021**: MUST verify DES-042 and DES-043 by parsing `.github/workflows/release-pypi.yml`; pass iff the release and publish jobs check out the tag and consume the `dist/` artifacts present at the tagged commit, and no build, `scripts/build.sh`, `scripts/pre-release-check.sh`, or build-preparatory step executes.
- **TST-022**: MUST verify DES-044 through DES-050 by executing `scripts/clean.sh` twice in a sandbox repository seeded with generated paths, a tracked file, an untracked user file, and `dist/` content; pass iff the first run removes every generated path, the preserved content survives both runs, and the second run exits 0 as a removal-free no-op.
- **TST-023**: MUST verify DES-051 and CTN-011 by parsing `scripts/build.sh`, `scripts/clean.sh`, and `scripts/pre-release-check.sh`; pass iff the pre-build cleanup delegates to `scripts/clean.sh` before the `dist/` stale-artifact removal and no destructive git command appears in any of the three scripts.
- **TST-024**: MUST verify DES-053, DES-054, DES-055, and DES-056 by asserting every program-generated table line uses only the mandated glyphs with rounded corners, the double-line header separator, and single-line row separators.
- **TST-025**: MUST verify REQ-042, REQ-043, and REQ-044 in an isolated `$HOME` by asserting the gated check performs no `urlopen` call and no cache write when `disable-version-check` is `yes`, and executes when the parameter holds the default or the configuration file is absent or malformed.
- **TST-026**: MUST verify REQ-045 by asserting `--ver` fetches PyPI and GitHub and refreshes the cache even when `disable-version-check` is `yes`.
- **TST-027**: MUST verify REQ-046 with an unwritable cache directory in an isolated `$HOME`: the CLI still dispatches, exits 0, and prints no traceback.
- **TST-028**: MUST verify REQ-047 with a mocked PyPI version carrying a non-integer suffix (e.g. `9.9.9rc1`): no error note prints and comparison uses leading integers.
- **TST-029**: MUST verify CTN-012, CTN-013, and DES-076 against `scripts/enalotto.sh`: a `uv`-less PATH exits non-zero with a diagnostic and the delegation argv contains `--frozen` and the long-name module target.
- **TST-030**: MUST verify DES-057 by parsing `pyproject.toml`: build-system requires contains `setuptools>=77.0.0` and no `wheel` entry.
- **TST-031**: MUST verify DES-003 and REQ-048 by parsing `pyproject.toml`: `project.scripts` declares exactly the `enalotto` and `lotto` entry points, both mapping to `enalotto.__main__:main`.
- **TST-032**: MUST verify DES-059 and DES-060 by parsing `README.md`: upgrade rows match the mandated argv and no schema-empty or configurable-color claims remain.
- **TST-035**: MUST verify REQ-049, REQ-050, and REQ-051 in an isolated `$HOME` by asserting `--set` of a default value removes the persisted entry, `--unset` removes restored entries, and fully-default sections disappear from the file.
- **TST-036**: MUST verify REQ-052 and DES-074 by asserting bootstrap initializes an empty JSON object, strict validation accepts partial payloads, and `--get` resolves absent entries to schema defaults.
- **TST-038**: MUST verify REQ-053, REQ-054, REQ-055, and REQ-058 in an isolated `$HOME` by round-tripping the `pushover` parameters through `--get`, `--set`, and `--unset`, rejecting malformed credentials with exit 1, and resolving absent entries to defaults.
- **TST-039**: MUST verify DES-089 and REQ-053 by asserting `--print` and `--info` render the `pushover` section with its three parameters through the shared tree renderer and the table glyph contract.
- **TST-040**: MUST verify REQ-067, REQ-068, REQ-069, REQ-070, and REQ-071 with a fixed statistics fixture by asserting the exact normalized indexes, ranks, and rank-ordered selection, including a constant input and a rank tie.
- **TST-041**: MUST verify REQ-060 through REQ-066 with mocked HTTPS responses by asserting both endpoints are requested with the 10-second timeout, the parsed mapping holds ninety numbers, and both persisted copies match the mandated format.
- **TST-042**: MUST verify REQ-072, REQ-073, and REQ-075 by mocking the HTTPS endpoints and the local date, asserting the exact Pushover form fields with the rank-ordered message, the stdout lines, and exit 0.
- **TST-043**: MUST verify REQ-059, REQ-063, REQ-074, and REQ-076 by asserting exit 1, an `Error:` stderr diagnostic, empty stdout, and no Pushover request for unset credentials, failed downloads, incomplete tables, and rejected notifications.
- **TST-044**: MUST verify REQ-056 and REQ-057 by asserting `execute` dispatches the application command while `execute --help` prints the help screen listing `execute` under Management Commands.
