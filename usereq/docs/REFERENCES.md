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
    │   ├── datasets.py
    │   ├── execute.py
    │   ├── management.py
    │   ├── pushover.py
    │   ├── ranking.py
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

## `src/enalotto/config.py` (Python, 953L, 32 symbols)
> Imports: `json`, `os`, `re`, `sys`, `tempfile`, `dataclasses import dataclass`, `pathlib import Path`, `typing import Any`

| Symbol | Kind | Vis | Lines | Brief | Satisfies |
|---|---|---|---|---|---|
|`ParamSpec`|class|pub|43-106|Immutable schema descriptor of one configuration parameter.||
|`ParamSpec.constraints`|fn|pub|71-80|Constraints fragment rendered after the type label.||
|`ParamSpec.accepts`|fn|pub|81-96|Report whether a value satisfies the parameter constraint.|DES-089, REQ-054|
|`ParamSpec.set_example`|fn|pub|98-106|Resolve the schema-valid example rendered in `--info`.||
|`SectionSpec`|class|pub|108-133|Immutable schema descriptor of one fixed-schema section.||
|`SectionSpec.param`|fn|pub|122-133|Ordered parameter descriptors of the section.||
|`section`|fn|pub|252-266|Schema token to SectionSpec index for O(1) path resolution.|DES-010, DES-058|
|`ConfigError`|class|pub|267-275|Configuration error carrying a user-facing diagnostic.||
|`config_path`|fn|pub|276-290|Resolve the absolute global configuration file path.||
|`default_config`|fn|pub|291-304|Build the schema-default configuration payload.||
|`prune_defaults`|fn|pub|305-335|Prune default-equal entries from a validated payload.|REQ-049, REQ-050, REQ-051|
|`validate_config`|fn|pub|336-392|Validate a configuration payload against the schema.|REQ-049, REQ-052, REQ-054, DES-089|
|`_expected_values`|fn|priv|393-404|Render the accepted-value hint of one parameter.||
|`atomic_write_text`|fn|pub|405-456|Persist a UTF-8 text payload atomically (DES-014).|DES-014, REQ-066|
|`atomic_write_json`|fn|pub|457-472|Persist a validated payload atomically (DES-014).|DES-014|
|`ensure_bootstrapped`|fn|pub|473-498|Create missing directories and initialize the empty file.|DES-074, REQ-049|
|`_read_payload`|fn|priv|499-521|Read and parse the persisted configuration JSON document.||
|`load_strict`|fn|pub|522-536|Load and strictly validate the global configuration.||
|`load_display`|fn|pub|537-573|Load the schema-shaped display view of the configuration.|DES-010, TST-008, REQ-019, REQ-023|
|`version_check_disabled`|fn|pub|574-598|Report whether the automatic version check is disabled.|REQ-042, REQ-043, REQ-044|
|`resolve_segments`|fn|pub|599-645|Resolve a canonical configuration path against the schema.||
|`get_value`|fn|pub|646-679|Extract the resolved value at a path, defaulting absents.|REQ-052|
|`parse_value`|fn|pub|680-702|Parse a raw CLI operand into the schema type of `spec`.|REQ-017, REQ-054, DES-089|
|`set_value`|fn|pub|703-706|||
|`unset_value`|fn|pub|750-752||REQ-017, REQ-049, REQ-050, REQ-051, REQ-052|
|`operand_values`|fn|pub|783-787||REQ-018, REQ-049, REQ-050, REQ-051, REQ-052|
|`_usage_examples`|fn|priv|818-852|Build schema-valid usage examples for one config flag.||
|`_fail`|fn|priv|853-865|Report a configuration failure and yield the exit status.||
|`handle_get`|fn|pub|866-888|Execute `--get Path` (REQ-016).|REQ-016, REQ-052|
|`handle_set`|fn|pub|889-911|Execute `--set Path Value` (REQ-017, DES-014).|REQ-017, REQ-049, DES-014|
|`handle_unset`|fn|pub|912-933|Execute `--unset Path` (REQ-018, DES-014).|REQ-018, REQ-049, DES-014|
|`handle_print_raw`|fn|pub|934-953|Execute `--print-raw` (REQ-021).||

## `src/enalotto/config_render.py` (Python, 521L, 18 symbols)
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
|`_build_info_section`|fn|priv|303-333|Build an `--info` node for one fixed-schema section.|REQ-019, DES-089|
|`_build_info_parameter`|fn|priv|334-336|||
|`build_print_root`|fn|pub|390-392||REQ-020, DES-089|
|`build_info_root`|fn|pub|432-464|Build the display root for `--info`.|DES-058|
|`_fail`|fn|priv|465-474|Report a rendering-command failure on stderr.||
|`handle_print`|fn|pub|475-499|Execute `--print [Path]` (REQ-019).||
|`handle_info`|fn|pub|500-521|Execute `--info [Path]` (REQ-020).||

## `src/enalotto/core.py` (Python, 90L, 1 symbols)
> Imports: `sys`, `enalotto import (`, `enalotto.execute import EXECUTE_COMMAND_TOKEN`

| Symbol | Kind | Vis | Lines | Brief | Satisfies |
|---|---|---|---|---|---|
|`main`|fn|pub|25-90|Execute the gated version check, then dispatch commands.|REQ-001, REQ-002, REQ-007, REQ-016, REQ-017, REQ-018, REQ-019, REQ-020, REQ-021, REQ-027, REQ-028, REQ-029, REQ-030, REQ-031, REQ-032, REQ-033, REQ-034, REQ-035, REQ-036, REQ-037, REQ-038, REQ-042, REQ-043, REQ-044, REQ-045, REQ-056, PRJ-006|

## `src/enalotto/datasets.py` (Python, 303L, 16 symbols)
> Imports: `http.client`, `os`, `re`, `urllib.error`, `urllib.request`, `html.parser import HTMLParser`, `pathlib import Path`, `enalotto import config`

| Symbol | Kind | Vis | Lines | Brief | Satisfies |
|---|---|---|---|---|---|
|`DatasetError`|class|pub|67-70|Transport failures converted into `DatasetError`.||
|`_TableRowCollector`|class|priv|71-138|Collect the stripped text of every cell of every table row.||
|`_TableRowCollector.__init__`|fn|priv|80-86|Initialize the collector with no rows.||
|`_TableRowCollector._close_cell`|fn|priv|87-92|Append the open cell, if any, to the open row.||
|`_TableRowCollector._close_row`|fn|priv|93-99|Append the open row, if any, to the collected rows.||
|`_TableRowCollector.handle_starttag`|fn|pub|100-103|||
|`_TableRowCollector.handle_endtag`|fn|pub|118-128|Close the open cell or row named by the end tag.||
|`_TableRowCollector.handle_data`|fn|pub|129-138|Accumulate text inside the open cell.||
|`parse_statistics_table`|fn|pub|139-191|Parse one statistics table into its number mapping.|REQ-062, REQ-063, DES-088|
|`_download`|fn|priv|192-211|GET one HTTPS document and decode it as UTF-8.|REQ-060, REQ-061, REQ-063, CTN-015|
|`cache_directory`|fn|pub|212-227|Resolve the absolute application cache directory from `$HOME`.|REQ-064, DES-007|
|`format_csv`|fn|pub|228-242|Render one validated table as the persisted CSV text.|REQ-065|
|`_persist`|fn|priv|243-261|Atomically replace one persisted dataset copy.|REQ-064, REQ-066|
|`_fetch`|fn|priv|262-277|Download, validate, and persist one statistics table.|REQ-060, REQ-061, REQ-064, REQ-066, DES-087|
|`fetch_delay_statistics`|fn|pub|278-291|Acquire the delay statistics table.|REQ-060, REQ-063, REQ-064, CTN-015|
|`fetch_frequency_statistics`|fn|pub|292-303|Acquire the frequency statistics table.|REQ-061, REQ-063, REQ-064, CTN-015|

## `src/enalotto/execute.py` (Python, 163L, 5 symbols)
> Imports: `sys`, `time`, `enalotto import config, datasets, pushover, ranking`

| Symbol | Kind | Vis | Lines | Brief | Satisfies |
|---|---|---|---|---|---|
|`load_credentials`|fn|pub|49-80|stdout line confirming the accepted notification (REQ-075).|REQ-058|
|`validate_credentials`|fn|pub|81-105|Reject credentials holding an unset token or user key.|REQ-059|
|`compose_notification`|fn|pub|106-121|Build the notification title and message (REQ-073).|REQ-073|
|`_local_date`|fn|priv|122-129|Render the local date of the notification title (REQ-073).||
|`cmd_execute`|fn|pub|130-163|Execute the application command `execute`.|PRJ-011, REQ-056, REQ-059, REQ-063, REQ-074, REQ-075, REQ-076, DES-085|

## `src/enalotto/management.py` (Python, 290L, 13 symbols)
> Imports: `subprocess  # nosec B404 - subprocess is the mandated uv ...`, `sys`, `enalotto.execute import EXECUTE_COMMAND_TOKEN`

| Symbol | Kind | Vis | Lines | Brief | Satisfies |
|---|---|---|---|---|---|
|`PROGRAM_NAME`|var|pub|14|Canonical program name used across help text and uv commands.||
|`UPGRADE_COMMAND`|var|pub|24|Exact `uv tool install` reinstallation argv executed on Linux by `--upgrade` without `--force` (REQ-003).||
|`UPGRADE_FORCE_COMMAND`|var|pub|40|Exact `uv tool install` argv executed on Linux by `--upgrade --force` (REQ-035).||
|`UPGRADE_DEVELOP_COMMAND`|var|pub|59|Exact upgrading `uv tool install` argv executed on Linux by `--upgrade --develop` without `--force` (REQ-032).||
|`UPGRADE_DEVELOP_FORCE_COMMAND`|var|pub|76|Exact `uv tool install` argv executed on Linux by `--upgrade --develop --force` (REQ-036).||
|`UNINSTALL_COMMAND`|var|pub|92|Exact `uv tool uninstall` argv executed on Linux by `--uninstall`.||
|`is_linux`|fn|pub|98-109|Flag column width keeping management help lines aligned.|CTN-009|
|`_management_entry`|fn|priv|110-120|Render one aligned help-screen entry line.|REQ-001, REQ-039|
|`_upgrade_command`|fn|priv|121-143|Select the exact upgrade argv for the requested variant.|REQ-003, REQ-032, REQ-035, REQ-036, REQ-037|
|`build_help_text`|fn|pub|144-227|Render the full help screen text (REQ-001 template).|REQ-001, REQ-039, REQ-057|
|`print_help`|fn|pub|228-238|Print the full help screen to stdout.|REQ-001, PRJ-005|
|`cmd_upgrade`|fn|pub|239-273|Upgrade the tool via `uv` on Linux.|REQ-003, REQ-004, REQ-032, REQ-033, REQ-035, REQ-036, REQ-037, CTN-009|
|`cmd_uninstall`|fn|pub|274-290|Uninstall the tool via `uv tool uninstall` on Linux.|REQ-005, REQ-006, CTN-009|

## `src/enalotto/pushover.py` (Python, 147L, 6 symbols)
> Imports: `http.client`, `json`, `urllib.error`, `urllib.parse`, `urllib.request`, `dataclasses import dataclass`, `typing import Any`

| Symbol | Kind | Vis | Lines | Brief | Satisfies |
|---|---|---|---|---|---|
|`Credentials`|class|pub|40-50|Pushover delivery credentials and priority (REQ-053).||
|`PushoverError`|class|pub|51-54|Pushover delivery failure carrying a user-facing diagnostic.||
|`build_form`|fn|pub|55-77|Encode the notification fields as a form-urlencoded body.|REQ-072|
|`_rejected_detail`|fn|priv|78-90|Render the reason list of a rejected JSON response.||
|`_http_error_detail`|fn|priv|91-108|Render the reason carried by an HTTP error response.||
|`send_notification`|fn|pub|109-147|POST one notification to Pushover and verify acceptance.|REQ-072, REQ-074, CTN-015|

## `src/enalotto/ranking.py` (Python, 163L, 4 symbols)
> Imports: `collections.abc import Mapping`, `dataclasses import dataclass`

| Symbol | Kind | Vis | Lines | Brief | Satisfies |
|---|---|---|---|---|---|
|`Rank`|class|pub|38-58|Ranking record of one number.||
|`normalize`|fn|pub|59-82|Min-max normalize one series onto the per-mille scale.|REQ-067|
|`compute_ranks`|fn|pub|83-146|Compute the rank of every number from both statistics series.|REQ-067, REQ-068, REQ-069, REQ-070, DES-086|
|`select`|fn|pub|147-163|Select the numbers holding the highest ranks.|REQ-071|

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
| `CTN-009` | `src/enalotto/management.py#is_linux (L98-109)`, `src/enalotto/management.py#cmd_upgrade (L239-273)`, `src/enalotto/management.py#cmd_uninstall (L274-290)` |
| `CTN-015` | `src/enalotto/datasets.py#_download (L192-211)`, `src/enalotto/datasets.py#fetch_delay_statistics (L278-291)`, `src/enalotto/datasets.py#fetch_frequency_statistics (L292-303)`, `src/enalotto/pushover.py#send_notification (L109-147)` |
| `DES-007` | `src/enalotto/datasets.py#cache_directory (L212-227)`, `src/enalotto/version_check.py#_cache_path (L64-78)`, `src/enalotto/version_check.py#_gate_allows_request (L143-145)` |
| `DES-008` | `src/enalotto/version_check.py#_print_colored (L268-278)` |
| `DES-010` | `src/enalotto/config.py#section (L252-266)`, `src/enalotto/config.py#load_display (L537-573)`, `src/enalotto/config_render.py#_color_meaning (L218-236)` |
| `DES-013` | `src/enalotto/config_render.py#format_table (L79-140)`, `src/enalotto/config_render.py#border (L103-115)` |
| `DES-014` | `src/enalotto/config.py#atomic_write_text (L405-456)`, `src/enalotto/config.py#atomic_write_json (L457-472)`, `src/enalotto/config.py#handle_set (L889-911)`, `src/enalotto/config.py#handle_unset (L912-933)` |
| `DES-053` | `src/enalotto/config_render.py#format_table (L79-140)`, `src/enalotto/config_render.py#border (L103-115)` |
| `DES-054` | `src/enalotto/config_render.py#format_table (L79-140)`, `src/enalotto/config_render.py#border (L103-115)` |
| `DES-055` | `src/enalotto/config_render.py#format_table (L79-140)`, `src/enalotto/config_render.py#border (L103-115)` |
| `DES-056` | `src/enalotto/config_render.py#format_table (L79-140)`, `src/enalotto/config_render.py#border (L103-115)` |
| `DES-058` | `src/enalotto/config.py#section (L252-266)`, `src/enalotto/config_render.py#build_info_root (L432-464)` |
| `DES-074` | `src/enalotto/config.py#ensure_bootstrapped (L473-498)` |
| `DES-085` | `src/enalotto/execute.py#cmd_execute (L130-163)` |
| `DES-086` | `src/enalotto/ranking.py#compute_ranks (L83-146)` |
| `DES-087` | `src/enalotto/datasets.py#_fetch (L262-277)` |
| `DES-088` | `src/enalotto/datasets.py#parse_statistics_table (L139-191)` |
| `DES-089` | `src/enalotto/config.py#ParamSpec.accepts (L81-96)`, `src/enalotto/config.py#validate_config (L336-392)`, `src/enalotto/config.py#parse_value (L680-702)`, `src/enalotto/config_render.py#_build_info_section (L303-333)`, `src/enalotto/config_render.py#build_print_root (L390-392)` |
| `PRJ-005` | `src/enalotto/management.py#print_help (L228-238)` |
| `PRJ-006` | `src/enalotto/core.py#main (L25-90)` |
| `PRJ-011` | `src/enalotto/execute.py#cmd_execute (L130-163)` |
| `REQ-001` | `src/enalotto/core.py#main (L25-90)`, `src/enalotto/management.py#_management_entry (L110-120)`, `src/enalotto/management.py#build_help_text (L144-227)`, `src/enalotto/management.py#print_help (L228-238)` |
| `REQ-002` | `src/enalotto/core.py#main (L25-90)`, `src/enalotto/version_check.py#run_version_report (L345-416)` |
| `REQ-003` | `src/enalotto/management.py#_upgrade_command (L121-143)`, `src/enalotto/management.py#cmd_upgrade (L239-273)` |
| `REQ-004` | `src/enalotto/management.py#cmd_upgrade (L239-273)` |
| `REQ-005` | `src/enalotto/management.py#cmd_uninstall (L274-290)` |
| `REQ-006` | `src/enalotto/management.py#cmd_uninstall (L274-290)` |
| `REQ-007` | `src/enalotto/core.py#main (L25-90)`, `src/enalotto/version_check.py#run_version_check (L297-344)` |
| `REQ-008` | `src/enalotto/version_check.py#_read_cache (L79-95)`, `src/enalotto/version_check.py#_parse_version (L164-188)`, `src/enalotto/version_check.py#run_version_check (L297-344)` |
| `REQ-009` | `src/enalotto/version_check.py#_fetch_latest_pypi_version (L189-212)`, `src/enalotto/version_check.py#run_version_check (L297-344)` |
| `REQ-010` | `src/enalotto/version_check.py#_gate_allows_request (L143-145)`, `src/enalotto/version_check.py#run_version_check (L297-344)` |
| `REQ-011` | `src/enalotto/version_check.py#_gate_allows_request (L143-145)`, `src/enalotto/version_check.py#run_version_check (L297-344)` |
| `REQ-012` | `src/enalotto/version_check.py#run_version_check (L297-344)` |
| `REQ-013` | `src/enalotto/version_check.py#run_version_check (L297-344)` |
| `REQ-014` | `src/enalotto/version_check.py#run_version_check (L297-344)` |
| `REQ-015` | `src/enalotto/version_check.py#run_version_check (L297-344)` |
| `REQ-016` | `src/enalotto/config.py#handle_get (L866-888)`, `src/enalotto/core.py#main (L25-90)` |
| `REQ-017` | `src/enalotto/config.py#parse_value (L680-702)`, `src/enalotto/config.py#unset_value (L750-752)`, `src/enalotto/config.py#handle_set (L889-911)`, `src/enalotto/core.py#main (L25-90)` |
| `REQ-018` | `src/enalotto/config.py#operand_values (L783-787)`, `src/enalotto/config.py#handle_unset (L912-933)`, `src/enalotto/core.py#main (L25-90)` |
| `REQ-019` | `src/enalotto/config.py#load_display (L537-573)`, `src/enalotto/config_render.py#_build_info_section (L303-333)`, `src/enalotto/core.py#main (L25-90)` |
| `REQ-020` | `src/enalotto/config_render.py#build_print_root (L390-392)`, `src/enalotto/core.py#main (L25-90)` |
| `REQ-021` | `src/enalotto/core.py#main (L25-90)` |
| `REQ-023` | `src/enalotto/config.py#load_display (L537-573)` |
| `REQ-026` | `src/enalotto/colors.py#notification_colors (L53-67)`, `src/enalotto/version_check.py#run_version_check (L297-344)`, `src/enalotto/version_check.py#run_version_report (L345-416)` |
| `REQ-027` | `src/enalotto/core.py#main (L25-90)`, `src/enalotto/version_check.py#_format_report_row (L241-251)`, `src/enalotto/version_check.py#run_version_report (L345-416)` |
| `REQ-028` | `src/enalotto/core.py#main (L25-90)`, `src/enalotto/version_check.py#_fetch_latest_pypi_version (L189-212)`, `src/enalotto/version_check.py#run_version_report (L345-416)` |
| `REQ-029` | `src/enalotto/core.py#main (L25-90)`, `src/enalotto/version_check.py#_fetch_latest_github_version (L213-240)`, `src/enalotto/version_check.py#run_version_report (L345-416)` |
| `REQ-030` | `src/enalotto/core.py#main (L25-90)`, `src/enalotto/version_check.py#_unknown_value (L252-267)`, `src/enalotto/version_check.py#run_version_report (L345-416)` |
| `REQ-031` | `src/enalotto/core.py#main (L25-90)`, `src/enalotto/version_check.py#run_version_report (L345-416)` |
| `REQ-032` | `src/enalotto/core.py#main (L25-90)`, `src/enalotto/management.py#_upgrade_command (L121-143)`, `src/enalotto/management.py#cmd_upgrade (L239-273)` |
| `REQ-033` | `src/enalotto/core.py#main (L25-90)`, `src/enalotto/management.py#cmd_upgrade (L239-273)` |
| `REQ-034` | `src/enalotto/core.py#main (L25-90)` |
| `REQ-035` | `src/enalotto/core.py#main (L25-90)`, `src/enalotto/management.py#_upgrade_command (L121-143)`, `src/enalotto/management.py#cmd_upgrade (L239-273)` |
| `REQ-036` | `src/enalotto/core.py#main (L25-90)`, `src/enalotto/management.py#_upgrade_command (L121-143)`, `src/enalotto/management.py#cmd_upgrade (L239-273)` |
| `REQ-037` | `src/enalotto/core.py#main (L25-90)`, `src/enalotto/management.py#_upgrade_command (L121-143)`, `src/enalotto/management.py#cmd_upgrade (L239-273)` |
| `REQ-038` | `src/enalotto/core.py#main (L25-90)` |
| `REQ-039` | `src/enalotto/management.py#_management_entry (L110-120)`, `src/enalotto/management.py#build_help_text (L144-227)` |
| `REQ-040` | `src/enalotto/colors.py#notification_colors (L53-67)` |
| `REQ-041` | `src/enalotto/colors.py#notification_colors (L53-67)` |
| `REQ-042` | `src/enalotto/config.py#version_check_disabled (L574-598)`, `src/enalotto/config_render.py#_color_meaning (L218-236)`, `src/enalotto/core.py#main (L25-90)` |
| `REQ-043` | `src/enalotto/config.py#version_check_disabled (L574-598)`, `src/enalotto/core.py#main (L25-90)` |
| `REQ-044` | `src/enalotto/config.py#version_check_disabled (L574-598)`, `src/enalotto/core.py#main (L25-90)` |
| `REQ-045` | `src/enalotto/core.py#main (L25-90)` |
| `REQ-046` | `src/enalotto/version_check.py#_gate_allows_request (L143-145)`, `src/enalotto/version_check.py#run_version_check (L297-344)`, `src/enalotto/version_check.py#run_version_report (L345-416)` |
| `REQ-047` | `src/enalotto/version_check.py#_parse_version (L164-188)`, `src/enalotto/version_check.py#run_version_check (L297-344)` |
| `REQ-049` | `src/enalotto/config.py#prune_defaults (L305-335)`, `src/enalotto/config.py#validate_config (L336-392)`, `src/enalotto/config.py#ensure_bootstrapped (L473-498)`, `src/enalotto/config.py#unset_value (L750-752)`, `src/enalotto/config.py#operand_values (L783-787)`, `src/enalotto/config.py#handle_set (L889-911)`, `src/enalotto/config.py#handle_unset (L912-933)` |
| `REQ-050` | `src/enalotto/config.py#prune_defaults (L305-335)`, `src/enalotto/config.py#unset_value (L750-752)`, `src/enalotto/config.py#operand_values (L783-787)` |
| `REQ-051` | `src/enalotto/config.py#prune_defaults (L305-335)`, `src/enalotto/config.py#unset_value (L750-752)`, `src/enalotto/config.py#operand_values (L783-787)` |
| `REQ-052` | `src/enalotto/config.py#validate_config (L336-392)`, `src/enalotto/config.py#get_value (L646-679)`, `src/enalotto/config.py#unset_value (L750-752)`, `src/enalotto/config.py#operand_values (L783-787)`, `src/enalotto/config.py#handle_get (L866-888)` |
| `REQ-054` | `src/enalotto/config.py#ParamSpec.accepts (L81-96)`, `src/enalotto/config.py#validate_config (L336-392)`, `src/enalotto/config.py#parse_value (L680-702)` |
| `REQ-056` | `src/enalotto/core.py#main (L25-90)`, `src/enalotto/execute.py#cmd_execute (L130-163)` |
| `REQ-057` | `src/enalotto/management.py#build_help_text (L144-227)` |
| `REQ-058` | `src/enalotto/execute.py#load_credentials (L49-80)` |
| `REQ-059` | `src/enalotto/execute.py#validate_credentials (L81-105)`, `src/enalotto/execute.py#cmd_execute (L130-163)` |
| `REQ-060` | `src/enalotto/datasets.py#_download (L192-211)`, `src/enalotto/datasets.py#_fetch (L262-277)`, `src/enalotto/datasets.py#fetch_delay_statistics (L278-291)` |
| `REQ-061` | `src/enalotto/datasets.py#_download (L192-211)`, `src/enalotto/datasets.py#_fetch (L262-277)`, `src/enalotto/datasets.py#fetch_frequency_statistics (L292-303)` |
| `REQ-062` | `src/enalotto/datasets.py#parse_statistics_table (L139-191)` |
| `REQ-063` | `src/enalotto/datasets.py#parse_statistics_table (L139-191)`, `src/enalotto/datasets.py#_download (L192-211)`, `src/enalotto/datasets.py#fetch_delay_statistics (L278-291)`, `src/enalotto/datasets.py#fetch_frequency_statistics (L292-303)`, `src/enalotto/execute.py#cmd_execute (L130-163)` |
| `REQ-064` | `src/enalotto/datasets.py#cache_directory (L212-227)`, `src/enalotto/datasets.py#_persist (L243-261)`, `src/enalotto/datasets.py#_fetch (L262-277)`, `src/enalotto/datasets.py#fetch_delay_statistics (L278-291)`, `src/enalotto/datasets.py#fetch_frequency_statistics (L292-303)` |
| `REQ-065` | `src/enalotto/datasets.py#format_csv (L228-242)` |
| `REQ-066` | `src/enalotto/config.py#atomic_write_text (L405-456)`, `src/enalotto/datasets.py#_persist (L243-261)`, `src/enalotto/datasets.py#_fetch (L262-277)` |
| `REQ-067` | `src/enalotto/ranking.py#normalize (L59-82)`, `src/enalotto/ranking.py#compute_ranks (L83-146)` |
| `REQ-068` | `src/enalotto/ranking.py#compute_ranks (L83-146)` |
| `REQ-069` | `src/enalotto/ranking.py#compute_ranks (L83-146)` |
| `REQ-070` | `src/enalotto/ranking.py#compute_ranks (L83-146)` |
| `REQ-071` | `src/enalotto/ranking.py#select (L147-163)` |
| `REQ-072` | `src/enalotto/pushover.py#build_form (L55-77)`, `src/enalotto/pushover.py#send_notification (L109-147)` |
| `REQ-073` | `src/enalotto/execute.py#compose_notification (L106-121)` |
| `REQ-074` | `src/enalotto/execute.py#cmd_execute (L130-163)`, `src/enalotto/pushover.py#send_notification (L109-147)` |
| `REQ-075` | `src/enalotto/execute.py#cmd_execute (L130-163)` |
| `REQ-076` | `src/enalotto/execute.py#cmd_execute (L130-163)` |
| `TST-008` | `src/enalotto/config.py#load_display (L537-573)` |

### Uncovered SRS Requirements (121)
`CTN-001`, `CTN-002`, `CTN-003`, `CTN-004`, `CTN-005`, `CTN-007`, `CTN-010`, `CTN-011`, `CTN-012`, `CTN-013`, `DES-001`, `DES-002`, `DES-003`, `DES-004`, `DES-005`, `DES-006`, `DES-009`, `DES-011`, `DES-012`, `DES-015`, `DES-016`, `DES-017`, `DES-018`, `DES-019`, `DES-020`, `DES-021`, `DES-022`, `DES-023`, `DES-024`, `DES-025`, `DES-026`, `DES-027`, `DES-028`, `DES-029`, `DES-030`, `DES-031`, `DES-032`, `DES-033`, `DES-034`, `DES-035`, `DES-036`, `DES-037`, `DES-038`, `DES-040`, `DES-041`, `DES-042`, `DES-043`, `DES-044`, `DES-045`, `DES-046`, `DES-047`, `DES-048`, `DES-049`, `DES-050`, `DES-051`, `DES-052`, `DES-057`, `DES-059`, `DES-060`, `DES-070`, `DES-071`, `DES-072`, `DES-073`, `DES-075`, `DES-076`, `DES-077`, `DES-078`, `DES-079`, `DES-080`, `DES-081`, `PRJ-001`, `PRJ-002`, `PRJ-003`, `PRJ-004`, `PRJ-007`, `PRJ-008`, `PRJ-009`, `REQ-022`, `REQ-048`, `REQ-053`, `REQ-055`, `TST-001`, `TST-002`, `TST-003`, `TST-004`, `TST-005`, `TST-006`, `TST-007`, `TST-009`, `TST-010`, `TST-011`, `TST-012`, `TST-013`, `TST-014`, `TST-015`, `TST-016`, `TST-017`, `TST-018`, `TST-019`, `TST-020`, `TST-021`, `TST-022`, `TST-023`, `TST-024`, `TST-025`, `TST-026`, `TST-027`, `TST-028`, `TST-029`, `TST-030`, `TST-031`, `TST-032`, `TST-035`, `TST-036`, `TST-038`, `TST-039`, `TST-040`, `TST-041`, `TST-042`, `TST-043`, `TST-044`

### Orphan `@satisfies` IDs (0)
None.
