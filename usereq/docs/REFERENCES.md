# Files Structure
```
.
└── src
    ├── enalotto
    │   ├── __init__.py
    │   ├── __main__.py
    │   ├── colors.py
    │   ├── config_render.py
    │   ├── config.py
    │   ├── core.py
    │   ├── management.py
    │   └── version_check.py
    └── lotto
        ├── __init__.py
        ├── __main__.py
        └── core.py
```

## `src/enalotto/__init__.py` (Python, 18L, 0 symbols)
> Imports: `enalotto.core import main`

## `src/enalotto/__main__.py` (Python, 14L, 0 symbols)
> Imports: `sys`, `enalotto.core import main`

## `src/enalotto/colors.py` (Python, 67L, 2 symbols)
> Imports: `json`, `typing import Any`

| Symbol | Kind | Vis | Lines | Brief | Satisfies |
|---|---|---|---|---|---|
|`COLOR_CONFIG_JSON`|var|pub|23|Embedded internal JSON document with the hardcoded color configuration (REQ-040).||
|`notification_colors`|fn|pub|53-67|Ordered palette of color token to ANSI SGR prefix.|REQ-026, REQ-040, REQ-041|

## `src/enalotto/config.py` (Python, 811L, 28 symbols)
> Imports: `json`, `os`, `sys`, `tempfile`, `dataclasses import dataclass`, `pathlib import Path`, `typing import Any`

| Symbol | Kind | Vis | Lines | Brief | Satisfies |
|---|---|---|---|---|---|
|`ParamSpec`|class|pub|38-64|Immutable schema descriptor of one configuration parameter.||
|`ParamSpec.constraints`|fn|pub|57-64|Constraints fragment rendered after the type label.||
|`SectionSpec`|class|pub|66-91|Immutable schema descriptor of one fixed-schema section.||
|`SectionSpec.param`|fn|pub|80-91|Ordered parameter descriptors of the section.||
|`section`|fn|pub|141-155|Schema token to SectionSpec index for O(1) path resolution.|DES-010, DES-058|
|`ConfigError`|class|pub|156-164|Configuration error carrying a user-facing diagnostic.||
|`config_path`|fn|pub|165-179|Resolve the absolute global configuration file path.||
|`default_config`|fn|pub|180-193|Build the schema-default configuration payload.||
|`prune_defaults`|fn|pub|194-224|Prune default-equal entries from a validated payload.|REQ-049, REQ-050, REQ-051|
|`validate_config`|fn|pub|225-279|Validate a configuration payload against the schema.|REQ-049, REQ-052|
|`atomic_write_json`|fn|pub|280-333|Persist a validated payload atomically (DES-014).||
|`ensure_bootstrapped`|fn|pub|334-359|Create missing directories and initialize the empty file.|DES-074, REQ-049|
|`_read_payload`|fn|priv|360-382|Read and parse the persisted configuration JSON document.||
|`load_strict`|fn|pub|383-397|Load and strictly validate the global configuration.||
|`load_display`|fn|pub|398-434|Load the schema-shaped display view of the configuration.|DES-010, TST-008, REQ-019, REQ-023|
|`version_check_disabled`|fn|pub|435-459|Report whether the automatic version check is disabled.|REQ-042, REQ-043, REQ-044|
|`resolve_segments`|fn|pub|460-506|Resolve a canonical configuration path against the schema.||
|`get_value`|fn|pub|507-540|Extract the resolved value at a path, defaulting absents.|REQ-052|
|`parse_value`|fn|pub|541-560|Parse a raw CLI operand into the schema type of `spec`.||
|`set_value`|fn|pub|561-564|||
|`unset_value`|fn|pub|608-610||REQ-017, REQ-049, REQ-050, REQ-051, REQ-052|
|`operand_values`|fn|pub|641-645||REQ-018, REQ-049, REQ-050, REQ-051, REQ-052|
|`_usage_examples`|fn|priv|676-710|Build schema-valid usage examples for one config flag.||
|`_fail`|fn|priv|711-723|Report a configuration failure and yield the exit status.||
|`handle_get`|fn|pub|724-746|Execute `--get Path` (REQ-016).|REQ-016, REQ-052|
|`handle_set`|fn|pub|747-769|Execute `--set Path Value` (REQ-017, DES-014).|REQ-017, REQ-049, DES-014|
|`handle_unset`|fn|pub|770-791|Execute `--unset Path` (REQ-018, DES-014).|REQ-018, REQ-049, DES-014|
|`handle_print_raw`|fn|pub|792-811|Execute `--print-raw` (REQ-021).||

## `src/enalotto/config_render.py` (Python, 505L, 18 symbols)
> Imports: `json`, `sys`, `unicodedata`, `dataclasses import dataclass, field`, `typing import Any`, `enalotto import colors, config`

| Symbol | Kind | Vis | Lines | Brief | Satisfies |
|---|---|---|---|---|---|
|`ConfigNode`|class|pub|38-59|Typed tree node of one real configuration element.||
|`display_width`|fn|pub|60-78|Measure the terminal display width of a string.||
|`format_table`|fn|pub|79-140|Render a rectangular box-drawing table (DES-013).|DES-013, DES-053, DES-054, DES-055, DES-056|
|`border`|fn|pub|103-115|Render one horizontal border line.|DES-013, DES-053, DES-054, DES-055, DES-056|
|`data_row`|fn|pub|116-127|Render one padded data row line.||
|`render_tree`|fn|pub|141-169|Render a node hierarchy with the canonical prefix algorithm.||
|`_emit_node`|fn|priv|170-174|||
|`_selection_rows`|fn|priv|205-217|Build `Sel \| Value` rows with exactly one active marker.||
|`_color_meaning`|fn|priv|218-236|Build the Meaning cell text for one enum token.|DES-010, REQ-042|
|`_build_print_section`|fn|priv|237-239|||
|`_build_print_parameter`|fn|priv|264-267|||
|`_build_info_section`|fn|priv|295-325|Build an `--info` node for one fixed-schema section.||
|`_build_info_parameter`|fn|priv|326-328|||
|`build_print_root`|fn|pub|374-376|||
|`build_info_root`|fn|pub|416-448|Build the display root for `--info`.|DES-058|
|`_fail`|fn|priv|449-458|Report a rendering-command failure on stderr.||
|`handle_print`|fn|pub|459-483|Execute `--print [Path]` (REQ-019).||
|`handle_info`|fn|pub|484-505|Execute `--info [Path]` (REQ-020).||

## `src/enalotto/core.py` (Python, 83L, 1 symbols)
> Imports: `sys`, `enalotto import (`

| Symbol | Kind | Vis | Lines | Brief | Satisfies |
|---|---|---|---|---|---|
|`main`|fn|pub|23-83|Execute the gated version check, then dispatch commands.|REQ-001, REQ-002, REQ-007, REQ-016, REQ-017, REQ-018, REQ-019, REQ-020, REQ-021, REQ-027, REQ-028, REQ-029, REQ-030, REQ-031, REQ-032, REQ-033, REQ-034, REQ-035, REQ-036, REQ-037, REQ-038, REQ-042, REQ-043, REQ-044, REQ-045, PRJ-006|

## `src/enalotto/management.py` (Python, 282L, 13 symbols)
> Imports: `subprocess  # nosec B404 - subprocess is the mandated uv ...`, `sys`

| Symbol | Kind | Vis | Lines | Brief | Satisfies |
|---|---|---|---|---|---|
|`PROGRAM_NAME`|var|pub|12|Canonical program name used across help text and uv commands.||
|`UPGRADE_COMMAND`|var|pub|22|Exact `uv tool install` reinstallation argv executed on Linux by `--upgrade` without `--force` (REQ-003).||
|`UPGRADE_FORCE_COMMAND`|var|pub|38|Exact `uv tool install` argv executed on Linux by `--upgrade --force` (REQ-035).||
|`UPGRADE_DEVELOP_COMMAND`|var|pub|57|Exact upgrading `uv tool install` argv executed on Linux by `--upgrade --develop` without `--force` (REQ-032).||
|`UPGRADE_DEVELOP_FORCE_COMMAND`|var|pub|74|Exact `uv tool install` argv executed on Linux by `--upgrade --develop --force` (REQ-036).||
|`UNINSTALL_COMMAND`|var|pub|90|Exact `uv tool uninstall` argv executed on Linux by `--uninstall`.||
|`is_linux`|fn|pub|96-107|Flag column width keeping management help lines aligned.|CTN-009|
|`_management_entry`|fn|priv|108-118|Render one aligned help-screen entry line.|REQ-001, REQ-039|
|`_upgrade_command`|fn|priv|119-141|Select the exact upgrade argv for the requested variant.|REQ-003, REQ-032, REQ-035, REQ-036, REQ-037|
|`build_help_text`|fn|pub|142-219|Render the full help screen text (REQ-001 template).|REQ-001, REQ-039|
|`print_help`|fn|pub|220-230|Print the full help screen to stdout.|REQ-001, PRJ-005|
|`cmd_upgrade`|fn|pub|231-265|Upgrade the tool via `uv` on Linux.|REQ-003, REQ-004, REQ-032, REQ-033, REQ-035, REQ-036, REQ-037, CTN-009|
|`cmd_uninstall`|fn|pub|266-282|Uninstall the tool via `uv tool uninstall` on Linux.|REQ-005, REQ-006, CTN-009|

## `src/enalotto/version_check.py` (Python, 416L, 14 symbols)
> Imports: `json`, `os`, `time`, `urllib.error`, `urllib.request`, `pathlib import Path`, `typing import Any`, `enalotto import colors`

| Symbol | Kind | Vis | Lines | Brief | Satisfies |
|---|---|---|---|---|---|
|`_cache_path`|fn|priv|64-78|Placeholder replacing the version of a failed report source|DES-007, CTN-008|
|`_read_cache`|fn|priv|79-95|Load the idle-time cache JSON document.|REQ-008|
|`_human_timestamp`|fn|priv|96-104|Format an epoch value as UTC ISO-8601.||
|`_write_cache`|fn|priv|105-108|||
|`_gate_allows_request`|fn|priv|143-145||REQ-010, REQ-011, REQ-046, DES-007|
|`_parse_version`|fn|priv|164-188|Parse a dotted version string into a comparable tuple.|REQ-008, REQ-047|
|`_fetch_latest_pypi_version`|fn|priv|189-212|GET the PyPI JSON payload and extract the latest version.|REQ-009, REQ-028, CTN-006|
|`_fetch_latest_github_version`|fn|priv|213-240|GET the latest GitHub release payload and extract its version.|REQ-029, CTN-006|
|`_format_report_row`|fn|priv|241-251|Render one report row with the label padded to 17 columns.|REQ-027|
|`_unknown_value`|fn|priv|252-267|Render the failed-source placeholder with its reason.|REQ-030|
|`_print_colored`|fn|priv|268-278|Print a message wrapped in an ANSI color prefix and reset.|DES-008|
|`_report_failure`|fn|priv|279-282|||
|`run_version_check`|fn|pub|297-344|Execute the gated (or forced) online version check on PyPI.|REQ-014, REQ-015, REQ-026, REQ-046, REQ-007, REQ-008, REQ-009, REQ-010, REQ-011, REQ-012, REQ-013, REQ-047|
|`run_version_report`|fn|pub|345-416|Execute the forced dual-source version report (`--ver`).|REQ-002, REQ-027, REQ-028, REQ-029, REQ-030, REQ-031, REQ-026, REQ-046|

## `src/lotto/__init__.py` (Python, 13L, 0 symbols)
> Imports: `.core import main`

## `src/lotto/__main__.py` (Python, 11L, 0 symbols)
> Imports: `sys`, `.core import main`

## `src/lotto/core.py` (Python, 15L, 1 symbols)

| Symbol | Kind | Vis | Lines | Brief | Satisfies |
|---|---|---|---|---|---|
|`main`|fn|pub|7-15|Core command dispatch and enalotto CLI runtime orchestration.||

---

## Requirement Traceability Index

| Requirement | Implementing Symbols |
|---|---|
| `CTN-006` | `src/enalotto/version_check.py#_fetch_latest_pypi_version (L189-212)`, `src/enalotto/version_check.py#_fetch_latest_github_version (L213-240)` |
| `CTN-008` | `src/enalotto/version_check.py#_cache_path (L64-78)` |
| `CTN-009` | `src/enalotto/management.py#is_linux (L96-107)`, `src/enalotto/management.py#cmd_upgrade (L231-265)`, `src/enalotto/management.py#cmd_uninstall (L266-282)` |
| `DES-007` | `src/enalotto/version_check.py#_cache_path (L64-78)`, `src/enalotto/version_check.py#_gate_allows_request (L143-145)` |
| `DES-008` | `src/enalotto/version_check.py#_print_colored (L268-278)` |
| `DES-010` | `src/enalotto/config.py#section (L141-155)`, `src/enalotto/config.py#load_display (L398-434)`, `src/enalotto/config_render.py#_color_meaning (L218-236)` |
| `DES-013` | `src/enalotto/config_render.py#format_table (L79-140)`, `src/enalotto/config_render.py#border (L103-115)` |
| `DES-014` | `src/enalotto/config.py#handle_set (L747-769)`, `src/enalotto/config.py#handle_unset (L770-791)` |
| `DES-053` | `src/enalotto/config_render.py#format_table (L79-140)`, `src/enalotto/config_render.py#border (L103-115)` |
| `DES-054` | `src/enalotto/config_render.py#format_table (L79-140)`, `src/enalotto/config_render.py#border (L103-115)` |
| `DES-055` | `src/enalotto/config_render.py#format_table (L79-140)`, `src/enalotto/config_render.py#border (L103-115)` |
| `DES-056` | `src/enalotto/config_render.py#format_table (L79-140)`, `src/enalotto/config_render.py#border (L103-115)` |
| `DES-058` | `src/enalotto/config.py#section (L141-155)`, `src/enalotto/config_render.py#build_info_root (L416-448)` |
| `DES-074` | `src/enalotto/config.py#ensure_bootstrapped (L334-359)` |
| `PRJ-005` | `src/enalotto/management.py#print_help (L220-230)` |
| `PRJ-006` | `src/enalotto/core.py#main (L23-83)` |
| `REQ-001` | `src/enalotto/core.py#main (L23-83)`, `src/enalotto/management.py#_management_entry (L108-118)`, `src/enalotto/management.py#build_help_text (L142-219)`, `src/enalotto/management.py#print_help (L220-230)` |
| `REQ-002` | `src/enalotto/core.py#main (L23-83)`, `src/enalotto/version_check.py#run_version_report (L345-416)` |
| `REQ-003` | `src/enalotto/management.py#_upgrade_command (L119-141)`, `src/enalotto/management.py#cmd_upgrade (L231-265)` |
| `REQ-004` | `src/enalotto/management.py#cmd_upgrade (L231-265)` |
| `REQ-005` | `src/enalotto/management.py#cmd_uninstall (L266-282)` |
| `REQ-006` | `src/enalotto/management.py#cmd_uninstall (L266-282)` |
| `REQ-007` | `src/enalotto/core.py#main (L23-83)`, `src/enalotto/version_check.py#run_version_check (L297-344)` |
| `REQ-008` | `src/enalotto/version_check.py#_read_cache (L79-95)`, `src/enalotto/version_check.py#_parse_version (L164-188)`, `src/enalotto/version_check.py#run_version_check (L297-344)` |
| `REQ-009` | `src/enalotto/version_check.py#_fetch_latest_pypi_version (L189-212)`, `src/enalotto/version_check.py#run_version_check (L297-344)` |
| `REQ-010` | `src/enalotto/version_check.py#_gate_allows_request (L143-145)`, `src/enalotto/version_check.py#run_version_check (L297-344)` |
| `REQ-011` | `src/enalotto/version_check.py#_gate_allows_request (L143-145)`, `src/enalotto/version_check.py#run_version_check (L297-344)` |
| `REQ-012` | `src/enalotto/version_check.py#run_version_check (L297-344)` |
| `REQ-013` | `src/enalotto/version_check.py#run_version_check (L297-344)` |
| `REQ-014` | `src/enalotto/version_check.py#run_version_check (L297-344)` |
| `REQ-015` | `src/enalotto/version_check.py#run_version_check (L297-344)` |
| `REQ-016` | `src/enalotto/config.py#handle_get (L724-746)`, `src/enalotto/core.py#main (L23-83)` |
| `REQ-017` | `src/enalotto/config.py#unset_value (L608-610)`, `src/enalotto/config.py#handle_set (L747-769)`, `src/enalotto/core.py#main (L23-83)` |
| `REQ-018` | `src/enalotto/config.py#operand_values (L641-645)`, `src/enalotto/config.py#handle_unset (L770-791)`, `src/enalotto/core.py#main (L23-83)` |
| `REQ-019` | `src/enalotto/config.py#load_display (L398-434)`, `src/enalotto/core.py#main (L23-83)` |
| `REQ-020` | `src/enalotto/core.py#main (L23-83)` |
| `REQ-021` | `src/enalotto/core.py#main (L23-83)` |
| `REQ-023` | `src/enalotto/config.py#load_display (L398-434)` |
| `REQ-026` | `src/enalotto/colors.py#notification_colors (L53-67)`, `src/enalotto/version_check.py#run_version_check (L297-344)`, `src/enalotto/version_check.py#run_version_report (L345-416)` |
| `REQ-027` | `src/enalotto/core.py#main (L23-83)`, `src/enalotto/version_check.py#_format_report_row (L241-251)`, `src/enalotto/version_check.py#run_version_report (L345-416)` |
| `REQ-028` | `src/enalotto/core.py#main (L23-83)`, `src/enalotto/version_check.py#_fetch_latest_pypi_version (L189-212)`, `src/enalotto/version_check.py#run_version_report (L345-416)` |
| `REQ-029` | `src/enalotto/core.py#main (L23-83)`, `src/enalotto/version_check.py#_fetch_latest_github_version (L213-240)`, `src/enalotto/version_check.py#run_version_report (L345-416)` |
| `REQ-030` | `src/enalotto/core.py#main (L23-83)`, `src/enalotto/version_check.py#_unknown_value (L252-267)`, `src/enalotto/version_check.py#run_version_report (L345-416)` |
| `REQ-031` | `src/enalotto/core.py#main (L23-83)`, `src/enalotto/version_check.py#run_version_report (L345-416)` |
| `REQ-032` | `src/enalotto/core.py#main (L23-83)`, `src/enalotto/management.py#_upgrade_command (L119-141)`, `src/enalotto/management.py#cmd_upgrade (L231-265)` |
| `REQ-033` | `src/enalotto/core.py#main (L23-83)`, `src/enalotto/management.py#cmd_upgrade (L231-265)` |
| `REQ-034` | `src/enalotto/core.py#main (L23-83)` |
| `REQ-035` | `src/enalotto/core.py#main (L23-83)`, `src/enalotto/management.py#_upgrade_command (L119-141)`, `src/enalotto/management.py#cmd_upgrade (L231-265)` |
| `REQ-036` | `src/enalotto/core.py#main (L23-83)`, `src/enalotto/management.py#_upgrade_command (L119-141)`, `src/enalotto/management.py#cmd_upgrade (L231-265)` |
| `REQ-037` | `src/enalotto/core.py#main (L23-83)`, `src/enalotto/management.py#_upgrade_command (L119-141)`, `src/enalotto/management.py#cmd_upgrade (L231-265)` |
| `REQ-038` | `src/enalotto/core.py#main (L23-83)` |
| `REQ-039` | `src/enalotto/management.py#_management_entry (L108-118)`, `src/enalotto/management.py#build_help_text (L142-219)` |
| `REQ-040` | `src/enalotto/colors.py#notification_colors (L53-67)` |
| `REQ-041` | `src/enalotto/colors.py#notification_colors (L53-67)` |
| `REQ-042` | `src/enalotto/config.py#version_check_disabled (L435-459)`, `src/enalotto/config_render.py#_color_meaning (L218-236)`, `src/enalotto/core.py#main (L23-83)` |
| `REQ-043` | `src/enalotto/config.py#version_check_disabled (L435-459)`, `src/enalotto/core.py#main (L23-83)` |
| `REQ-044` | `src/enalotto/config.py#version_check_disabled (L435-459)`, `src/enalotto/core.py#main (L23-83)` |
| `REQ-045` | `src/enalotto/core.py#main (L23-83)` |
| `REQ-046` | `src/enalotto/version_check.py#_gate_allows_request (L143-145)`, `src/enalotto/version_check.py#run_version_check (L297-344)`, `src/enalotto/version_check.py#run_version_report (L345-416)` |
| `REQ-047` | `src/enalotto/version_check.py#_parse_version (L164-188)`, `src/enalotto/version_check.py#run_version_check (L297-344)` |
| `REQ-049` | `src/enalotto/config.py#prune_defaults (L194-224)`, `src/enalotto/config.py#validate_config (L225-279)`, `src/enalotto/config.py#ensure_bootstrapped (L334-359)`, `src/enalotto/config.py#unset_value (L608-610)`, `src/enalotto/config.py#operand_values (L641-645)`, `src/enalotto/config.py#handle_set (L747-769)`, `src/enalotto/config.py#handle_unset (L770-791)` |
| `REQ-050` | `src/enalotto/config.py#prune_defaults (L194-224)`, `src/enalotto/config.py#unset_value (L608-610)`, `src/enalotto/config.py#operand_values (L641-645)` |
| `REQ-051` | `src/enalotto/config.py#prune_defaults (L194-224)`, `src/enalotto/config.py#unset_value (L608-610)`, `src/enalotto/config.py#operand_values (L641-645)` |
| `REQ-052` | `src/enalotto/config.py#validate_config (L225-279)`, `src/enalotto/config.py#get_value (L507-540)`, `src/enalotto/config.py#unset_value (L608-610)`, `src/enalotto/config.py#operand_values (L641-645)`, `src/enalotto/config.py#handle_get (L724-746)` |
| `TST-008` | `src/enalotto/config.py#load_display (L398-434)` |

### Uncovered SRS Requirements (112)
`CTN-001`, `CTN-002`, `CTN-003`, `CTN-004`, `CTN-005`, `CTN-007`, `CTN-010`, `CTN-011`, `CTN-012`, `CTN-013`, `DES-001`, `DES-002`, `DES-003`, `DES-004`, `DES-005`, `DES-006`, `DES-009`, `DES-011`, `DES-012`, `DES-015`, `DES-016`, `DES-017`, `DES-018`, `DES-019`, `DES-020`, `DES-021`, `DES-022`, `DES-023`, `DES-024`, `DES-025`, `DES-026`, `DES-027`, `DES-028`, `DES-029`, `DES-030`, `DES-031`, `DES-032`, `DES-033`, `DES-034`, `DES-035`, `DES-036`, `DES-037`, `DES-038`, `DES-040`, `DES-041`, `DES-042`, `DES-043`, `DES-044`, `DES-045`, `DES-046`, `DES-047`, `DES-048`, `DES-049`, `DES-050`, `DES-051`, `DES-052`, `DES-057`, `DES-059`, `DES-060`, `DES-070`, `DES-071`, `DES-072`, `DES-073`, `DES-075`, `DES-076`, `DES-077`, `DES-078`, `DES-079`, `DES-080`, `DES-081`, `PRJ-001`, `PRJ-002`, `PRJ-003`, `PRJ-004`, `PRJ-007`, `PRJ-008`, `PRJ-009`, `REQ-022`, `REQ-048`, `TST-001`, `TST-002`, `TST-003`, `TST-004`, `TST-005`, `TST-006`, `TST-007`, `TST-009`, `TST-010`, `TST-011`, `TST-012`, `TST-013`, `TST-014`, `TST-015`, `TST-016`, `TST-017`, `TST-018`, `TST-019`, `TST-020`, `TST-021`, `TST-022`, `TST-023`, `TST-024`, `TST-025`, `TST-026`, `TST-027`, `TST-028`, `TST-029`, `TST-030`, `TST-031`, `TST-032`, `TST-035`, `TST-036`

### Orphan `@satisfies` IDs (0)
None.
